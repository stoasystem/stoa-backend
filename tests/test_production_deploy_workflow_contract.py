"""Contract for the direct production delivery workflow.

deploy-production.yml is the only workflow, and the only route to production,
so its gates are pinned here.
"""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
from typing import Any

import pytest
from workflow_helpers import WorkflowLoader, reads_secrets
import yaml


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "deploy-production.yml"

DEPLOY_ROLE = "arn:aws:iam::562923011260:role/stoa-github-backend-deploy"
REGION = "eu-central-2"
FUNCTIONS = ("stoa-api", "stoa-weekly-report")
SHA_PINNED = re.compile(r"^[^@]+@[0-9a-f]{40}$")


def _workflow() -> tuple[str, dict[str, Any]]:
    raw = WORKFLOW_PATH.read_text(encoding="utf-8")
    workflow = yaml.load(raw, Loader=WorkflowLoader)
    assert isinstance(workflow, dict)
    return raw, workflow


def _steps(job: dict[str, Any]) -> list[dict[str, Any]]:
    steps = job["steps"]
    assert isinstance(steps, list)
    assert all(isinstance(step, dict) for step in steps)
    return steps


def _run_steps(job: dict[str, Any]) -> list[str]:
    return [step["run"] for step in _steps(job) if isinstance(step.get("run"), str)]


def test_deploys_only_on_pushes_to_main_and_serialises_runs() -> None:
    _, workflow = _workflow()
    assert workflow["on"] == {"push": {"branches": ["main"]}}
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["concurrency"] == {
        "group": "backend-production-deploy",
        "cancel-in-progress": False,
    }


def test_deployment_is_gated_behind_lint_and_the_full_test_suite() -> None:
    _, workflow = _workflow()
    jobs = workflow["jobs"]
    assert list(jobs) == ["verify", "deploy"]
    assert jobs["deploy"]["needs"] == "verify"

    gate = jobs["verify"]
    assert gate.get("permissions") is None
    assert gate.get("environment") is None
    commands = " ".join(_run_steps(gate))
    assert "uv sync --frozen --extra dev" in commands
    assert "ruff check" in commands
    assert "pytest" in commands


def test_gate_checks_out_the_siblings_the_cross_repo_tests_resolve() -> None:
    _, workflow = _workflow()
    checkouts = {
        step["with"].get("repository", "stoasystem/stoa-backend"): step["with"]
        for step in _steps(workflow["jobs"]["verify"])
        if isinstance(step.get("uses"), str) and "actions/checkout@" in step["uses"]
    }
    # Without the siblings in place these tests fail at collection, not on merit.
    assert {name: value["path"] for name, value in checkouts.items()} == {
        "stoasystem/stoa-backend": "stoa-backend",
        "stoasystem/stoa-frontend": "stoa-frontend",
        "stoasystem/stoa-infra": "stoa-infra",
    }


def test_uv_is_pinned_so_the_locked_export_stays_reproducible() -> None:
    _, workflow = _workflow()
    pins = [
        step["with"]
        for job in workflow["jobs"].values()
        for step in _steps(job)
        if isinstance(step.get("uses"), str) and "setup-uv@" in step["uses"]
    ]
    assert len(pins) == 2
    # requirements.txt is compared against a fresh export whose bytes differ
    # between uv releases, so an unpinned uv breaks provenance verification.
    for pin in pins:
        assert pin == {"version": "0.11.16", "enable-cache": False}


def test_only_the_deploy_job_can_obtain_aws_credentials() -> None:
    raw, workflow = _workflow()
    jobs = workflow["jobs"]
    assert jobs["verify"].get("permissions") is None
    assert jobs["deploy"]["permissions"] == {"contents": "read", "id-token": "write"}
    # No GitHub environment: stoa-github-backend-deploy trusts only the subject
    # repo:stoasystem/stoa-backend:ref:refs/heads/main (narrowed from the whole
    # organisation on 2026-10-02, #82). Declaring an environment rewrites the
    # OIDC subject to :environment:<name> and the role stops being assumable.
    assert "environment" not in jobs["deploy"]
    assert raw.count("id-token") == 1
    assert not reads_secrets(workflow)
    assert "aws-access-key-id" not in raw


def test_every_action_is_pinned_to_an_immutable_commit() -> None:
    _, workflow = _workflow()
    uses = [
        step["uses"]
        for job in workflow["jobs"].values()
        for step in _steps(job)
        if isinstance(step.get("uses"), str)
    ]
    assert uses
    for reference in uses:
        assert SHA_PINNED.match(reference), reference


def test_package_is_built_natively_so_the_boot_smoke_test_runs() -> None:
    _, workflow = _workflow()
    deploy = workflow["jobs"]["deploy"]
    assert deploy["runs-on"] == "ubuntu-24.04-arm"
    commands = " ".join(_run_steps(deploy))
    # A skipped smoke test would ship a package whose imports were never proven.
    assert "--skip-smoke" not in commands
    assert "--skip-install" not in commands


def test_provenance_is_verified_before_credentials_are_configured() -> None:
    _, workflow = _workflow()
    steps = _steps(workflow["jobs"]["deploy"])
    names = [step.get("name") for step in steps]
    verify = names.index("Verify Lambda dist provenance")
    credentials = next(
        index
        for index, step in enumerate(steps)
        if isinstance(step.get("uses"), str)
        and "configure-aws-credentials" in step["uses"]
    )
    assert verify < credentials
    assert steps[credentials]["with"] == {
        "role-to-assume": DEPLOY_ROLE,
        "aws-region": REGION,
    }


def test_mutation_is_bounded_to_the_two_known_functions() -> None:
    _, workflow = _workflow()
    commands = " ".join(_run_steps(workflow["jobs"]["deploy"]))
    assert "--dry-run" in commands
    assert "aws lambda wait function-updated" in commands
    assert "aws lambda publish-version" in commands
    # Card 134: each published version carries the deploy's label for the health page.
    assert '--description "$release_label"' in commands
    assert "aws lambda update-alias" in commands
    referenced = set(re.findall(r"stoa-(?:api|weekly-report)", commands))
    assert referenced == set(FUNCTIONS)
    assert not re.search(r"\b(?:aws\s+cloudformation|cdk)\s+(?:deploy|destroy)", commands)


def test_preflight_does_not_print_lambda_configuration() -> None:
    _, workflow = _workflow()
    commands = " ".join(_run_steps(workflow["jobs"]["deploy"]))
    # Dry-run UpdateFunctionCode returns Environment.Variables, including
    # AUTHORIZATION_AUDIT_ACTIVE_KEY. Keep CI logs to function names only.
    assert "--dry-run" in commands
    assert "--query FunctionName" in commands


def test_every_run_step_is_valid_bash() -> None:
    _, workflow = _workflow()
    for job in workflow["jobs"].values():
        for command in _run_steps(job):
            subprocess.run(
                ["bash", "-n"],
                input=command,
                text=True,
                check=True,
                capture_output=True,
            )


# Stands in for `aws`: logs each call, answers as Lambda would, and fails the wait
# for the function named in $STUCK.
_FAKE_AWS = """#!/usr/bin/env bash
echo "$2 $3 $*" >> calls.log
function_name=""; previous=""
for argument in "$@"; do
  if [ "$previous" = "--function-name" ]; then function_name="$argument"; fi
  previous="$argument"
done
case "$2" in
  publish-version) echo 7 ;;
  wait) [ "$function_name" != "${STUCK:-}" ] ;;
  get-function-configuration) echo "Failed FunctionError it-did-not-start" ;;
esac
"""


def _release(tmp_path: Path, stuck: str = "") -> tuple[subprocess.CompletedProcess[str], list[str]]:
    """Run the alias step itself, and return the Lambda calls it made in order."""
    _, workflow = _workflow()
    [step] = [
        step
        for step in _steps(workflow["jobs"]["deploy"])
        if step.get("name") == "Point production aliases at the new versions"
    ]
    fake = tmp_path / "bin" / "aws"
    fake.parent.mkdir()
    fake.write_text(_FAKE_AWS, encoding="utf-8", newline="\n")
    fake.chmod(0o755)
    script = (
        'export PATH="$PWD/bin:$PATH" GITHUB_SHA=0123456789abcdef HEAD_MESSAGE="A change"\n'
        f'export STUCK="{stuck}"\n' + step["run"]
    )
    result = subprocess.run(
        ["bash"], input=script.encode(), cwd=tmp_path, capture_output=True, timeout=60
    )
    calls = (tmp_path / "calls.log").read_text(encoding="utf-8").splitlines()
    return (
        subprocess.CompletedProcess(
            result.args, result.returncode, result.stdout.decode(), result.stderr.decode()
        ),
        calls,
    )


def test_no_alias_moves_before_every_new_version_is_ready(tmp_path: Path) -> None:
    """A version published with SnapStart cannot be called while it is Pending (#828)."""
    result, calls = _release(tmp_path)
    assert result.returncode == 0, result.stderr
    kinds = [call.split()[0] for call in calls]
    assert [kind for kind in kinds if kind != "get-alias"] == (
        ["publish-version"] * 5 + ["wait"] * 5 + ["update-alias"] * 5
    )
    for call in calls:
        if call.startswith("wait"):
            assert call.startswith("wait published-version-active ")
            assert "--qualifier 7" in call
        if call.startswith("update-alias"):
            assert "--function-version 7" in call


def test_a_version_that_never_gets_ready_leaves_every_alias_where_it_was(tmp_path: Path) -> None:
    result, calls = _release(tmp_path, stuck="stoa-api")
    assert result.returncode == 1
    assert not [call for call in calls if call.startswith("update-alias")]
    assert "stoa-api version 7 did not become ready" in result.stderr
    assert "it-did-not-start" in result.stderr
    [described] = [call for call in calls if call.startswith("get-function-configuration")]
    # The whole configuration would print the environment, and its keys.
    assert "--query [State, StateReasonCode, StateReason]" in described


def test_old_snapshots_are_deleted_only_after_the_release_and_only_warn() -> None:
    _, workflow = _workflow()
    steps = _steps(workflow["jobs"]["deploy"])
    names = [step.get("name") for step in steps]
    prune = names.index("Delete old stoa-api snapshots")
    assert prune > names.index("Verify live production release")
    # No `if:`: a release that failed its check deletes nothing.
    assert "if" not in steps[prune]
    assert steps[prune]["continue-on-error"] is True
    assert "scripts/prune_snapshot_versions.py" in steps[prune]["run"]
    assert "::warning" in steps[prune]["run"]


def test_the_live_release_is_verified_after_the_aliases_move() -> None:
    _, workflow = _workflow()
    steps = _steps(workflow["jobs"]["deploy"])
    names = [step.get("name") for step in steps]
    aliases = names.index("Point production aliases at the new versions")
    verify = names.index("Verify live production release")
    assert verify == aliases + 1
    command = steps[verify]["run"]
    assert "scripts/verify_live_release.py" in command
    assert "--phase post-deploy" in command
    # Compared against this run's own build, not only against its commit.
    assert "--local-dist dist" in command
    assert '"$(git rev-parse HEAD)"' in command
    # A failed check must fail the run, not be waved through.
    assert "continue-on-error" not in steps[verify]
    assert "|| true" not in command


def test_the_curriculum_seed_is_compared_after_the_release_and_only_warns() -> None:
    """stoa-backend#355: a table that lags the code is a warning, never a failure."""
    _, workflow = _workflow()
    steps = _steps(workflow["jobs"]["deploy"])
    names = [step.get("name") for step in steps]
    verify = names.index("Verify live production release")
    compare = names.index("Compare curriculum seed with the table")
    assert compare == verify + 1
    step = steps[compare]
    assert step["continue-on-error"] is True
    command = step["run"]
    assert "scripts/check_curriculum_seed.py" in command
    assert "set -e" not in command and "set -euo" not in command
    assert "::warning" in command
    # It reads the stamp through the script and writes nothing.
    assert not re.search(r"\baws\s+dynamodb\b", command)


def test_the_release_record_is_kept_whatever_the_check_found() -> None:
    _, workflow = _workflow()
    steps = _steps(workflow["jobs"]["deploy"])
    names = [step.get("name") for step in steps]
    verify = names.index("Verify live production release")
    summary = steps[names.index("Publish release record to run summary")]
    upload = steps[names.index("Upload release record")]
    assert names.index("Publish release record to run summary") > verify
    assert names.index("Upload release record") > verify
    assert summary["if"] == "always()"
    assert upload["if"] == "always()"
    assert "actions/upload-artifact@" in upload["uses"]
    assert upload["with"]["retention-days"] == 90
    # A re-run attempt uploads its own record instead of colliding with the first.
    assert "github.run_attempt" in upload["with"]["name"]
    assert upload["with"]["path"] == "${{ runner.temp }}/release-record/"


def test_loader_rejects_duplicate_workflow_keys() -> None:
    with pytest.raises(yaml.constructor.ConstructorError, match="duplicate key: permissions"):
        yaml.load("permissions: {}\npermissions: {}\n", Loader=WorkflowLoader)


def test_secrets_check_ignores_comments_but_not_expressions() -> None:
    commented = "jobs:\n  a:\n    # Reads two files; no network, no secrets. Runs.\n    steps: []\n"
    reading = "jobs:\n  a:\n    steps:\n      - run: echo ${{ secrets.TOKEN }}\n"
    assert not reads_secrets(yaml.load(commented, Loader=WorkflowLoader))
    assert reads_secrets(yaml.load(reading, Loader=WorkflowLoader))

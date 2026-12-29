#!/usr/bin/env python3
"""Delete old published versions of stoa-api that still hold a SnapStart snapshot.

Every deploy publishes a version, and a Python snapshot is billed until its version
is deleted (#828). This keeps the newest `KEEP` that can serve and every version an
alias sends traffic to, and deletes the others. A version that never started is no
way back, so it takes no place among the kept ones and is deleted too.

Two kinds are never touched. A version without a snapshot costs nothing to keep, and
the last one from before SnapStart stays as a way back. A version this pipeline did
not publish belongs to CloudFormation, which may still roll an alias back to it and
deletes its own old ones.

The deploy pipeline runs it after the release is live and verified. Without
`--dry-run` it deletes; Lambda itself refuses to delete a version an alias names.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Mapping, Sequence
import json
import re
import subprocess
import sys
from typing import Any

FUNCTION = "stoa-api"
REGION = "eu-central-2"
KEEP = 5
# How the pipeline describes each version it publishes: the commit, then its title.
PUBLISHED_HERE = re.compile(r"[0-9a-f]{8} ")

Runner = Callable[[Sequence[str]], str]


class PruneError(RuntimeError):
    """The versions or aliases could not be read, so nothing more is deleted."""


def _aws_cli(args: Sequence[str]) -> str:
    try:
        return subprocess.run(list(args), check=True, capture_output=True, text=True).stdout
    except subprocess.CalledProcessError as exc:
        # stderr names the failing call and error code, never the environment.
        raise PruneError(f"{' '.join(args[:3])} failed: {exc.stderr.strip()}") from exc


def _read(run: Runner, call: str, query: str, *options: str) -> Any:
    # The CLI follows every page. The query leaves the environment out: it holds keys.
    raw = run([
        "aws", "lambda", call,
        "--function-name", FUNCTION,
        *options,
        "--region", REGION,
        "--query", query,
        "--output", "json",
    ])
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise PruneError(f"{call} returned malformed JSON") from exc


def _read_list(run: Runner, call: str, query: str) -> list[Any]:
    parsed = _read(run, call, query)
    if not isinstance(parsed, list):
        raise PruneError(f"{call} returned {type(parsed).__name__}, not a list")
    return parsed


def served_versions(run: Runner) -> set[str]:
    """Every version some alias sends traffic to, weighted ones included."""
    aliases = _read_list(
        run,
        "list-aliases",
        "Aliases[].{name: Name, version: FunctionVersion,"
        " weights: RoutingConfig.AdditionalVersionWeights}",
    )
    served: set[str] = set()
    names: set[str] = set()
    for alias in aliases:
        names.add(alias["name"])
        served.add(alias["version"])
        served.update(alias["weights"] or {})
    if "production" not in names:
        raise PruneError("stoa-api has no production alias; not deleting anything")
    return served


def versions_with_a_snapshot(run: Runner) -> list[str]:
    """The versions this pipeline published with a snapshot."""
    listed = _read_list(
        run,
        "list-versions-by-function",
        "Versions[].{version: Version, apply_on: SnapStart.ApplyOn, label: Description}",
    )
    return [item["version"] for item in listed if _holds_a_snapshot(item)]


def _holds_a_snapshot(item: Mapping[str, Any]) -> bool:
    return (
        item["version"].isdecimal()
        and item["apply_on"] == "PublishedVersions"
        and PUBLISHED_HERE.match(item["label"] or "") is not None
    )


def state_of(run: Runner, version: str) -> str:
    state = _read(run, "get-function-configuration", "State", "--qualifier", version)
    if not isinstance(state, str):
        raise PruneError(f"version {version} has no state")
    return state


def to_delete(states: Mapping[str, str], served: set[str], keep: int = KEEP) -> list[str]:
    """The versions to delete, oldest first, from the state of each one."""
    oldest_first = sorted(states, key=int)
    # Pending: its snapshot is still being taken. It is neither counted nor deleted.
    pending = {version for version in oldest_first if states[version] == "Pending"}
    can_serve = [
        version for version in oldest_first if states[version] not in ("Pending", "Failed")
    ]
    kept = set(can_serve[-keep:]) | pending | served
    return [version for version in oldest_first if version not in kept]


def prune(run: Runner = _aws_cli, *, dry_run: bool = False) -> list[str]:
    """Delete the old versions and return them."""
    states = {version: state_of(run, version) for version in versions_with_a_snapshot(run)}
    doomed = to_delete(states, served_versions(run))
    deleted: list[str] = []
    for version in doomed:
        # Read again for each: a rollback may have moved an alias meanwhile.
        if version in served_versions(run):
            continue
        if not dry_run:
            run([
                "aws", "lambda", "delete-function",
                "--function-name", FUNCTION,
                "--qualifier", version,
                "--region", REGION,
            ])
        deleted.append(version)
    return deleted


def main(argv: Sequence[str] | None = None, *, run: Runner = _aws_cli) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="list the versions, delete none")
    args = parser.parse_args(argv)
    try:
        deleted = prune(run, dry_run=args.dry_run)
    except PruneError as exc:
        print(f"Old snapshots were not deleted: {exc}", file=sys.stderr)
        return 1
    verb = "Would delete" if args.dry_run else "Deleted"
    print(f"{verb} {len(deleted)} old {FUNCTION} versions: {', '.join(deleted) or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

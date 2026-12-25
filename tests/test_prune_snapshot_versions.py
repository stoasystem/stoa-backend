"""Which old `stoa-api` versions a deploy deletes, and which it never touches (#828)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "prune_snapshot_versions.py"
_spec = importlib.util.spec_from_file_location("prune_snapshot_versions", SCRIPT)
assert _spec is not None and _spec.loader is not None
prune_script = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = prune_script
_spec.loader.exec_module(prune_script)


class FakeLambda:
    """`plain` versions from before SnapStart, `snapshots` after it, and the aliases."""

    def __init__(self, *, plain: range, snapshots: range, aliases: dict[str, Any]) -> None:
        self.versions: dict[str, str | None] = {"$LATEST": "PublishedVersions"}
        self.versions.update({str(number): "None" for number in plain})
        self.versions.update({str(number): "PublishedVersions" for number in snapshots})
        self.aliases = aliases
        self.moves: dict[str, Any] = {}
        self.states: dict[str, str] = {}
        self.labels: dict[str, str] = {}
        self.deleted: list[str] = []
        self.calls: list[list[str]] = []

    def run(self, args: list[str]) -> str:
        self.calls.append(list(args))
        assert args[args.index("--function-name") + 1] == "stoa-api"
        if args[2] == "list-aliases":
            answer = [
                {"name": name, "version": version, "weights": weights}
                for name, (version, weights) in self.aliases.items()
            ]
            # What happens between this read and the next one.
            self.aliases = {**self.aliases, **self.moves}
            return json.dumps(answer)
        if args[2] == "list-versions-by-function":
            return json.dumps(
                [
                    {
                        "version": version,
                        "apply_on": on,
                        "label": self.labels.get(version, "0123abcd A change"),
                    }
                    for version, on in self.versions.items()
                ]
            )
        if args[2] == "get-function-configuration":
            version = args[args.index("--qualifier") + 1]
            return json.dumps(self.states.get(version, "Active"))
        if args[2] == "delete-function":
            self.deleted.append(args[args.index("--qualifier") + 1])
            return ""
        raise AssertionError(f"unexpected call {args}")


def _lambda(**changes: Any) -> FakeLambda:
    shape: dict[str, Any] = {
        "plain": range(530, 590),
        "snapshots": range(590, 600),
        "aliases": {"production": ("599", None), "staging": ("535", None)},
    }
    return FakeLambda(**{**shape, **changes})


def test_the_newest_five_snapshots_and_every_plain_version_stay() -> None:
    fake = _lambda()
    assert prune_script.prune(fake.run) == ["590", "591", "592", "593", "594"]
    assert fake.deleted == ["590", "591", "592", "593", "594"]


def test_a_version_any_alias_sends_traffic_to_stays() -> None:
    fake = _lambda(
        aliases={"production": ("591", {"592": 0.1}), "staging": ("590", None)}
    )
    assert prune_script.prune(fake.run) == ["593", "594"]


def test_an_alias_that_moves_back_meanwhile_keeps_its_version() -> None:
    fake = _lambda()
    fake.moves = {"production": ("592", None)}
    assert prune_script.prune(fake.run) == ["590", "591", "593", "594"]


def test_versions_are_ordered_as_numbers() -> None:
    states = dict.fromkeys(["1000", "998", "999", "9"], "Active")
    assert prune_script.to_delete(states, set(), keep=2) == ["9", "998"]


def test_versions_that_never_started_take_no_place_among_the_five() -> None:
    """A run of failed deploys must not push out the last release that worked."""
    fake = _lambda()
    fake.states = dict.fromkeys(["595", "596", "597", "598"], "Failed")
    assert prune_script.prune(fake.run) == ["590", "595", "596", "597", "598"]


def test_a_version_whose_snapshot_is_still_being_taken_stays() -> None:
    fake = _lambda(aliases={"production": ("598", None)})
    fake.states = {"599": "Pending"}
    assert prune_script.prune(fake.run) == ["590", "591", "592", "593"]


@pytest.mark.parametrize("label", ["", "SnapStart trial, no alias"])
def test_a_version_the_pipeline_did_not_publish_stays(label: str) -> None:
    """CloudFormation publishes its own, and may roll an alias back to it."""
    fake = _lambda()
    fake.labels = {"591": label}
    assert prune_script.prune(fake.run) == ["590", "592", "593", "594"]


def test_nothing_is_deleted_with_five_snapshots_or_fewer() -> None:
    assert prune_script.prune(_lambda(snapshots=range(595, 600)).run) == []


def test_every_deletion_names_a_version() -> None:
    """Without one, `delete-function` deletes the function."""
    fake = _lambda()
    prune_script.prune(fake.run)
    for call in fake.calls:
        if call[2] == "delete-function":
            assert call[call.index("--qualifier") + 1].isdecimal()
        else:
            assert "Environment" not in call[call.index("--query") + 1]


def test_a_dry_run_lists_and_deletes_nothing(capsys: pytest.CaptureFixture[str]) -> None:
    fake = _lambda()
    assert prune_script.main(["--dry-run"], run=fake.run) == 0
    assert fake.deleted == []
    assert "Would delete 5 old stoa-api versions: 590, 591, 592, 593, 594" in capsys.readouterr().out


@pytest.mark.parametrize("aliases", [{}, {"staging": ("535", None)}])
def test_without_a_production_alias_nothing_is_deleted(aliases: dict[str, Any]) -> None:
    fake = _lambda(aliases=aliases)
    assert prune_script.main([], run=fake.run) == 1
    assert fake.deleted == []


def test_a_denied_read_deletes_nothing(capsys: pytest.CaptureFixture[str]) -> None:
    def denied(_args: list[str]) -> str:
        raise prune_script.PruneError("aws lambda list-aliases failed: AccessDeniedException")

    assert prune_script.main([], run=denied) == 1
    assert "AccessDeniedException" in capsys.readouterr().err

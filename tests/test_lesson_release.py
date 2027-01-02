"""A release that is cut off anywhere is finished by the same call again (#786).

A release is several writes, and a function can be killed after any of them. Each
scenario here is first run whole, then once per write: killed right after that
write and called again by another person. Whatever the write, students must end up
reading exactly what the pointer names, as the uninterrupted run leaves it, with
one manifest and one audit entry for the release.

The overlap tests do the same with a second person's whole release in place of the
kill. Everything runs through `curriculum_ops_service` against the shared table
double.
"""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from typing import Any

import pytest

from fakes.dynamodb import FakeTable, transaction_canceled
from test_curriculum_publish_projection import LESSON_ID, OPERATOR, _approved, _exercise, _payload

from scripts import seed_practice
from stoa.db import table as db_table
from stoa.db.repositories import curriculum_ops_repo, practice_repo
from stoa.rule_violation import RuleViolation
from stoa.services import curriculum_analytics_service, curriculum_ops_service, lesson_release
from stoa.services.curriculum_errors import CurriculumErrorCode

OTHER = {**OPERATOR, "sub": "operator-2"}


class Killed(BaseException):
    """The process is gone: no `except Exception` on the way sees it."""


class CutTable(FakeTable):
    """A table that calls `after_write` once, right after write number `cut_at`."""

    writes = 0
    cut_at: int | None = None
    after_write: Callable[[], None] | None = None

    def _wrote(self) -> None:
        self.writes += 1
        if self.writes == self.cut_at and self.after_write is not None:
            act, self.after_write = self.after_write, None
            act()

    def put_item(self, **kwargs: Any) -> Any:
        result = super().put_item(**kwargs)
        self._wrote()
        return result

    def update_item(self, **kwargs: Any) -> Any:
        result = super().update_item(**kwargs)
        self._wrote()
        return result

    def delete_item(self, **kwargs: Any) -> Any:
        result = super().delete_item(**kwargs)
        self._wrote()
        return result

    def transact_write_items(self, **kwargs: Any) -> Any:
        result = super().transact_write_items(**kwargs)
        self._wrote()
        return result

    def arm(self, cut_at: int, act: Callable[[], None]) -> None:
        self.writes, self.cut_at, self.after_write = 0, cut_at, act


@pytest.fixture
def signals(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    seen: list[tuple[str, str]] = []
    monkeypatch.setattr(
        curriculum_analytics_service,
        "record_publish_event",
        lambda version, *, operation: seen.append((version["version_id"], operation)),
    )
    return seen


@pytest.fixture
def table(signals: list[tuple[str, str]]) -> CutTable:
    table = CutTable()
    table.seed(*seed_practice.seed_rows())
    db_table.install(table)
    return table


def _kill() -> None:
    raise Killed


# -- what is stored ---------------------------------------------------------------------


def _pointer() -> dict[str, Any]:
    return curriculum_ops_repo.get_pointer(LESSON_ID) or {}


def _live() -> str | None:
    return lesson_release.current(LESSON_ID).version_id


def _student_rows(table: FakeTable) -> dict[tuple[str, str], dict[str, Any]]:
    """The lesson, its exercises and their lookups, without the release that wrote them.

    An exercise's content hash covers its manifest id, so it goes too; the practice
    reads in `_assert_students_read` hold every row to its own hash."""
    released = ("manifest_id", "challenge_content_hash", "challenge_version")
    return {
        key: {name: value for name, value in row.items() if name not in released}
        for key, row in deepcopy(table.rows).items()
        if key[0] in ("PRACTICE", practice_repo.CHALLENGE_POINTER_PK) and LESSON_ID in key[1]
    }


def _rows_of(table: FakeTable, partition: str) -> list[dict[str, Any]]:
    return [row for key, row in table.rows.items() if key[0] == f"{partition}#{LESSON_ID}"]


def _assert_students_read(version_id: str | None, exercises: list[str]) -> None:
    lesson = practice_repo.get_lesson(LESSON_ID)
    assert [row["challenge_id"] for row in practice_repo.get_challenges(LESSON_ID)] == exercises
    if version_id is None:
        assert lesson is None
        return
    assert lesson is not None
    assert lesson["version_id"] == version_id
    assert lesson["manifest_id"] == _pointer()["manifest_id"]
    for exercise_id in exercises:
        challenge = practice_repo.get_challenge(exercise_id)
        assert challenge is not None and challenge["version_id"] == version_id


# -- the scenarios ----------------------------------------------------------------------

type Call = Callable[[dict[str, Any]], dict[str, Any]]


def _publish_call(version_id: str, expected: str | None) -> Call:
    return lambda user: curriculum_ops_service.publish(
        LESSON_ID, version_id, user, expected_published_version_id=expected, reason="ready"
    )


def _rollback_call(version_id: str, expected: str | None) -> Call:
    return lambda user: curriculum_ops_service.rollback(
        LESSON_ID, version_id, user, expected_published_version_id=expected, reason="wrong key"
    )


def _withdraw_call(expected: str) -> Call:
    return lambda user: curriculum_ops_service.withdraw(
        LESSON_ID, user, expected_published_version_id=expected, reason="a twin"
    )


def _first(table: CutTable) -> str:
    """v1 with exercises 1 and 2, live."""
    version_id = _approved(_payload(_exercise(1), _exercise(2)))
    _publish_call(version_id, None)(OPERATOR)
    return version_id


def _second() -> str:
    """v2, approved: exercise 1 changed, 2 gone, 3 new."""
    return _approved(_payload(_exercise(1, "4/4"), _exercise(3)))


def _new_lesson(table: CutTable) -> Call:
    return _publish_call(_approved(_payload(_exercise(1), _exercise(2))), None)


def _replacement(table: CutTable) -> Call:
    first = _first(table)
    return _publish_call(_second(), first)


def _rollback(table: CutTable) -> Call:
    first, second = _first(table), _second()
    _publish_call(second, first)(OPERATOR)
    return _rollback_call(first, second)


def _withdrawal(table: CutTable) -> Call:
    return _withdraw_call(_first(table))


def _restoration(table: CutTable) -> Call:
    first = _first(table)
    _withdraw_call(first)(OPERATOR)
    return _rollback_call(first, None)


SCENARIOS = {
    "publish-a-new-lesson": (_new_lesson, "publish", "publish", "published"),
    "publish-a-replacement": (_replacement, "publish", "publish", "published"),
    "roll-back": (_rollback, "rollback", "publish", "published"),
    "withdraw": (_withdrawal, "withdraw", "withdraw", "archived"),
    "restore-after-withdrawal": (_restoration, "rollback", "publish", "published"),
}


@pytest.mark.parametrize("name", SCENARIOS)
def test_a_release_cut_off_after_any_write_is_finished_by_the_same_call(
    table: CutTable, signals: list[tuple[str, str]], name: str
) -> None:
    prepare, operation, signal, state = SCENARIOS[name]
    call = prepare(table)
    before = deepcopy(table.rows)
    signals.clear()

    table.writes = 0
    whole = call(OPERATOR)
    writes = table.writes
    expected_rows = _student_rows(table)
    live = _live()
    subject = live or whole["withdrawnVersionId"]
    exercises = [row["challenge_id"] for row in practice_repo.get_challenges(LESSON_ID)]
    assert signals == [(subject, signal)]
    assert writes >= 6

    for cut_at in range(1, writes + 1):
        table.rows.clear()
        table.rows.update(deepcopy(before))
        signals.clear()
        manifests, audits = (len(_rows_of(table, kind)) for kind in MANIFESTS_AND_AUDITS)
        table.arm(cut_at, _kill)
        with pytest.raises(Killed):
            call(OPERATOR)

        call(OTHER)

        where = f"cut after write {cut_at} of {writes}"
        assert _live() == live, where
        assert lesson_release.current(LESSON_ID).finished, where
        assert _student_rows(table) == expected_rows, where
        _assert_students_read(live, exercises)
        stored = curriculum_ops_repo.get_version(LESSON_ID, subject)
        assert stored is not None and stored["state"] == state, where
        if live is not None:
            manifest = lesson_release.current(LESSON_ID).manifest()
            assert stored["published_at"] == manifest["created_at"], where
        else:
            assert stored["archive_reason"] == "a twin", where
        assert len(_rows_of(table, "CURRICULUM_AUDIT")) == audits + 1, where
        entry = max(_rows_of(table, "CURRICULUM_AUDIT"), key=lambda row: row["created_at"])
        assert entry["operation"] == operation, where
        assert (entry["from_state"], entry["to_state"]) == _audited_states(name), where
        assert len(_rows_of(table, "CURRICULUM_MANIFEST")) == manifests + (live is not None), where
        if live is not None:
            manifest = lesson_release.current(LESSON_ID).manifest()
            assert manifest["created_by"] == "operator-1", where
            assert manifest["operation"] == operation, where
        # Never counted twice; missing only when cut off between the entry and the count.
        assert len(signals) <= 1, where

        # And the call a third time is a repeat of a finished release: nothing is written.
        finished = deepcopy(table.rows)
        assert call(OPERATOR)["idempotent"] is True, where
        assert table.rows == finished, where


MANIFESTS_AND_AUDITS = ("CURRICULUM_MANIFEST", "CURRICULUM_AUDIT")


def _audited_states(name: str) -> tuple[str, str]:
    return {
        "publish-a-new-lesson": ("approved", "published"),
        "publish-a-replacement": ("approved", "published"),
        "roll-back": ("published", "published"),
        "withdraw": ("published", "archived"),
        "restore-after-withdrawal": ("archived", "published"),
    }[name]


def test_the_audit_names_who_finished_and_the_manifest_who_started(table: CutTable) -> None:
    call = _replacement(table)
    table.arm(1, _kill)
    with pytest.raises(Killed):
        call(OPERATOR)

    answer = call(OTHER)

    assert answer["idempotent"] is False
    assert lesson_release.current(LESSON_ID).manifest()["created_by"] == "operator-1"
    entry = max(_rows_of(table, "CURRICULUM_AUDIT"), key=lambda row: row["created_at"])
    assert entry["operation"] == "publish" and entry["actor_id"] == "operator-2"


def test_a_repeat_is_not_held_to_todays_checks(table: CutTable, monkeypatch) -> None:
    """The content rules or an assignment may have changed since the first attempt."""
    call = _replacement(table)
    table.arm(1, _kill)
    with pytest.raises(Killed):
        call(OPERATOR)
    with monkeypatch.context() as patch:

        def refuse(*args: Any, **kwargs: Any) -> None:
            raise RuleViolation(CurriculumErrorCode.VALIDATION_FAILED)

        patch.setattr(curriculum_ops_service, "_validate_publish_ready", refuse)
        assert call(OPERATOR)["status"] == "published"

    live = _live()
    assert live is not None
    table.arm(1, _kill)
    with pytest.raises(Killed):
        _withdraw_call(live)(OPERATOR)
    table.seed(
        {
            "PK": "ASSIGNMENT#a1",
            "SK": "META",
            "entity_type": "learning_assignment",
            "lesson_id": LESSON_ID,
            "status": "assigned",
        }
    )
    assert _withdraw_call(live)(OPERATOR)["status"] == "withdrawn"
    _assert_students_read(None, [])


def test_a_pointer_from_before_the_mark_counts_as_finished(table: CutTable) -> None:
    first = _first(table)
    assert "unfinished_release" not in _pointer()
    del table.rows[("PRACTICE", f"LESSON#{LESSON_ID}")]
    before = deepcopy(table.rows)

    assert _publish_call(first, None)(OPERATOR)["idempotent"] is True

    assert table.rows == before


def test_a_new_draft_leaves_an_unfinished_release_unfinished(table: CutTable) -> None:
    call = _new_lesson(table)
    table.arm(1, _kill)
    with pytest.raises(Killed):
        call(OPERATOR)

    curriculum_ops_service.create_lesson_draft(_payload(_exercise(5)), OPERATOR)

    assert not lesson_release.current(LESSON_ID).finished
    call(OPERATOR)
    _assert_students_read(_live(), [f"{LESSON_ID}-q01", f"{LESSON_ID}-q02"])


def test_a_release_that_cannot_finish_does_not_block_the_rollback_that_mends_it(
    table: CutTable,
) -> None:
    first = _first(table)
    second = _second()
    table.arm(1, _kill)
    with pytest.raises(Killed):
        _publish_call(second, first)(OPERATOR)

    _rollback_call(first, second)(OTHER)

    _assert_students_read(first, [f"{LESSON_ID}-q01", f"{LESSON_ID}-q02"])
    assert lesson_release.current(LESSON_ID).finished
    # The second was live all the same: it is on record, and shows as replaced.
    stored = curriculum_ops_repo.get_version(LESSON_ID, second)
    assert stored is not None and lesson_release.shown_state(stored, first) == "superseded"
    entries = [
        (row["operation"], row["version_id"], row["reason"])
        for row in sorted(_rows_of(table, "CURRICULUM_AUDIT"), key=lambda row: row["created_at"])
        if row["operation"] in ("publish", "rollback")
    ]
    assert entries[1:] == [("publish", second, "ready"), ("rollback", first, "wrong key")]


def test_a_withdrawal_cut_off_and_then_replaced_is_on_record(table: CutTable) -> None:
    first, second = _first(table), _second()
    table.arm(1, _kill)
    with pytest.raises(Killed):
        _withdraw_call(first)(OPERATOR)

    _publish_call(second, None)(OTHER)

    _assert_students_read(second, [f"{LESSON_ID}-q01", f"{LESSON_ID}-q03"])
    stored = curriculum_ops_repo.get_version(LESSON_ID, first)
    assert stored is not None
    assert (stored["state"], stored["archive_reason"]) == ("archived", "a twin")
    withdrawals = [
        row["reason"]
        for row in _rows_of(table, "CURRICULUM_AUDIT")
        if row["operation"] == "withdraw"
    ]
    assert withdrawals == ["a twin"]
    assert "withdrawal_reason" not in _pointer()


# -- overlaps ---------------------------------------------------------------------------


def _overlap_publish(first: str, second: str, third: str) -> Call:
    return lambda user: curriculum_ops_service.publish(
        LESSON_ID, third, user, expected_published_version_id=_live()
    )


def _overlap_rollback(first: str, second: str, third: str) -> Call:
    return lambda user: curriculum_ops_service.rollback(
        LESSON_ID, first, user, expected_published_version_id=_live(), reason="back"
    )


def _overlap_withdraw(first: str, second: str, third: str) -> Call:
    return lambda user: _withdraw_call(str(_live()))(user)


@pytest.mark.parametrize("slow", ["publish", "withdraw"])
@pytest.mark.parametrize(
    "other",
    [_overlap_publish, _overlap_rollback, _overlap_withdraw],
    ids=["publish", "rollback", "withdraw"],
)
def test_a_release_overtaken_after_any_write_leaves_what_the_pointer_names(
    table: CutTable, slow: str, other: Callable[[str, str, str], Call]
) -> None:
    first, second = _first(table), _second()
    third = _approved(_payload(_exercise(4)))
    call = _publish_call(second, first) if slow == "publish" else _withdraw_call(first)
    exercises = {first: ("01", "02"), second: ("01", "03"), third: ("04",), None: ()}
    before = deepcopy(table.rows)
    table.writes = 0
    call(OPERATOR)
    writes = table.writes
    overtaken = 0

    for cut_at in range(1, writes + 1):
        table.rows.clear()
        table.rows.update(deepcopy(before))
        refused: list[RuleViolation] = []

        def overtake() -> None:
            try:
                other(first, second, third)(OTHER)
            except RuleViolation as violation:
                refused.append(violation)

        table.arm(cut_at, overtake)
        call(OPERATOR)
        overtaken += not refused

        live = _live()
        where = f"{slow} overtaken after write {cut_at} of {writes}, live {live}"
        assert lesson_release.current(LESSON_ID).finished, where
        _assert_students_read(live, [f"{LESSON_ID}-q{number}" for number in exercises[live]])
        lookups = {
            key[1].removeprefix("CHALLENGE#")
            for key in table.rows
            if key[0] == practice_repo.CHALLENGE_POINTER_PK and LESSON_ID in key[1]
        }
        assert lookups == {f"{LESSON_ID}-q{number}" for number in exercises[live]}, where
        states = {
            version["version_id"]: version["state"]
            for version in curriculum_ops_repo.list_versions(LESSON_ID)
        }
        if live is None:
            withdrawn = _pointer()["withdrawn_version_id"]
            assert states[withdrawn] == "archived", where
        else:
            assert states[live] == "published", where
        moved = second if slow == "publish" else first
        if moved not in (live, _pointer().get("withdrawn_version_id")):
            # Overtaken, it still has the state its release gave it.
            assert states[moved] == ("published" if slow == "publish" else "archived"), where
        ids = [row["event_id"] for row in _rows_of(table, "CURRICULUM_AUDIT")]
        assert len(ids) == len(set(ids)), where
    # A withdrawal overtaking a withdrawal has nothing live to take offline.
    assert overtaken == (0 if slow == "withdraw" and other is _overlap_withdraw else writes)


def test_the_same_publish_sent_twice_at_once_is_one_release(table: CutTable, monkeypatch) -> None:
    first, second = _first(table), _second()
    call = _publish_call(second, first)
    start = curriculum_ops_repo.start_release
    manifests = len(_rows_of(table, "CURRICULUM_MANIFEST"))

    def beaten(*args: Any, **kwargs: Any) -> None:
        monkeypatch.setattr(curriculum_ops_repo, "start_release", start)
        call(OTHER)
        start(*args, **kwargs)

    monkeypatch.setattr(curriculum_ops_repo, "start_release", beaten)

    assert call(OPERATOR)["idempotent"] is True

    assert _live() == second
    assert len(_rows_of(table, "CURRICULUM_MANIFEST")) == manifests + 1


def test_the_same_withdrawal_sent_twice_at_once_is_one_withdrawal(
    table: CutTable, monkeypatch
) -> None:
    call = _withdrawal(table)
    start = curriculum_ops_repo.start_withdrawal

    def beaten(**kwargs: Any) -> None:
        monkeypatch.setattr(curriculum_ops_repo, "start_withdrawal", start)
        call(OTHER)
        start(**kwargs)

    monkeypatch.setattr(curriculum_ops_repo, "start_withdrawal", beaten)

    assert call(OPERATOR)["idempotent"] is True
    assert _refusals(table) == []
    _assert_students_read(None, [])


def _interrupt(monkeypatch: pytest.MonkeyPatch, name: str, act: Callable[[], Any]) -> None:
    """Run `act` whole, once, just before the next call of a repository write."""
    write = getattr(curriculum_ops_repo, name)

    def interrupted(*args: Any, **kwargs: Any) -> Any:
        monkeypatch.setattr(curriculum_ops_repo, name, write)
        act()
        return write(*args, **kwargs)

    monkeypatch.setattr(curriculum_ops_repo, name, interrupted)


def test_two_calls_replacing_a_cut_off_release_leave_the_state_the_pointer_gives(
    table: CutTable, monkeypatch
) -> None:
    """The slower one read the version before the other moved the pointer."""
    first, second = _first(table), _second()
    table.arm(1, _kill)
    with pytest.raises(Killed):
        _publish_call(second, first)(OPERATOR)

    withdraw = _withdraw_call(second)
    _interrupt(monkeypatch, "put_released_version", lambda: withdraw(OTHER))
    withdraw(OPERATOR)

    stored = curriculum_ops_repo.get_version(LESSON_ID, second)
    assert stored is not None
    assert (stored["state"], stored["archive_reason"]) == ("archived", "a twin")

    _rollback_call(second, None)(OPERATOR)
    table.arm(1, _kill)
    with pytest.raises(Killed):
        withdraw(OPERATOR)
    restore = _rollback_call(second, None)
    _interrupt(monkeypatch, "put_released_version", lambda: restore(OTHER))
    restore(OPERATOR)

    stored = curriculum_ops_repo.get_version(LESSON_ID, second)
    assert stored is not None
    assert stored["state"] == "published" and "archive_reason" not in stored
    _assert_students_read(second, [f"{LESSON_ID}-q01", f"{LESSON_ID}-q03"])


def test_a_slow_publish_keeps_the_reason_of_the_withdrawal_that_overtook_it(
    table: CutTable, monkeypatch
) -> None:
    first, second = _first(table), _second()
    withdraw = _withdraw_call(second)
    _interrupt(monkeypatch, "put_released_version", lambda: withdraw(OTHER))

    _publish_call(second, first)(OPERATOR)

    stored = curriculum_ops_repo.get_version(LESSON_ID, second)
    assert stored is not None
    assert (stored["state"], stored["archive_reason"]) == ("archived", "a twin")
    _assert_students_read(None, [])


def test_a_restore_after_a_cut_off_withdrawal_is_audited_as_from_archived(table: CutTable) -> None:
    first = _first(table)
    table.arm(1, _kill)
    with pytest.raises(Killed):
        _withdraw_call(first)(OPERATOR)
    assert _refused(_publish_call(first, None)) is CurriculumErrorCode.NOT_APPROVED

    _rollback_call(first, None)(OPERATOR)

    states = {
        row["operation"]: (row.get("from_state"), row["to_state"])
        for row in _rows_of(table, "CURRICULUM_AUDIT")
    }
    assert states["withdraw"] == ("published", "archived")
    assert states["rollback"] == ("archived", "published")


def test_a_cut_off_rollback_that_was_replaced_says_when_its_version_was_last_live(
    table: CutTable,
) -> None:
    first, second = _first(table), _second()
    _publish_call(second, first)(OPERATOR)
    table.arm(1, _kill)
    with pytest.raises(Killed):
        _rollback_call(first, second)(OPERATOR)
    went_live = lesson_release.current(LESSON_ID).manifest()["created_at"]

    _rollback_call(second, first)(OPERATOR)

    stored = curriculum_ops_repo.get_version(LESSON_ID, first)
    assert stored is not None and stored["published_at"] == went_live


def test_a_release_that_came_in_between_is_on_record_though_the_same_version_is_live(
    table: CutTable, monkeypatch
) -> None:
    """Taken offline and brought back, the version is live by another release."""
    first, second = _first(table), _second()
    _publish_call(second, first)(OPERATOR)

    def away_and_back() -> None:
        _withdraw_call(second)(OTHER)
        table.arm(1, _kill)
        with pytest.raises(Killed):
            _rollback_call(second, None)(OTHER)

    _interrupt(monkeypatch, "start_release", away_and_back)
    _rollback_call(first, second)(OPERATOR)

    rollbacks = [
        row["version_id"]
        for row in _rows_of(table, "CURRICULUM_AUDIT")
        if row["operation"] == "rollback"
    ]
    assert sorted(rollbacks) == sorted([first, second])
    _assert_students_read(first, [f"{LESSON_ID}-q01", f"{LESSON_ID}-q02"])


def test_an_id_taken_at_the_last_moment_stays_with_the_lesson_that_took_it(
    table: CutTable, monkeypatch
) -> None:
    first, second = _first(table), _second()
    lookup = (practice_repo.CHALLENGE_POINTER_PK, f"CHALLENGE#{LESSON_ID}-q03")
    taken = {
        "PK": lookup[0],
        "SK": lookup[1],
        "target_pk": "PRACTICE",
        "target_sk": "CHALLENGE#another#q03",
    }
    check = curriculum_ops_repo.assert_exercise_ids_available

    def taken_after(*args: Any, **kwargs: Any) -> None:
        check(*args, **kwargs)
        if lesson_release.current(LESSON_ID).version_id == second:
            table.rows[lookup] = dict(taken)

    monkeypatch.setattr(curriculum_ops_repo, "assert_exercise_ids_available", taken_after)

    code = _refused(_publish_call(second, first))

    assert code is CurriculumErrorCode.EXERCISE_ID_CONFLICT
    assert table.rows[lookup] == taken
    assert not lesson_release.current(LESSON_ID).finished


def test_the_rows_to_retire_are_read_consistently(table: CutTable) -> None:
    """One a slower release wrote a moment ago, missed here, would stay for good."""
    call = _replacement(table)
    table.requests.clear()
    call(OPERATOR)
    reads = [
        request
        for operation, request in table.requests
        if operation == "query" and "IndexName" not in request
    ]
    assert reads and all(request.get("ConsistentRead") is True for request in reads)


# -- beside code from before lesson_release ----------------------------------------------


def _older_code_moves_the_pointer(table: CutTable, version_id: str | None) -> None:
    """As the code before #786 did: the version and manifest, and no release mark."""
    pointer = table.rows[(f"CURRICULUM_POINTER#{LESSON_ID}", "META")]
    if version_id is None:
        pointer["withdrawn_version_id"] = pointer.pop("published_version_id")
        del pointer["manifest_id"]
        return
    manifest_id = f"manifest_older_{version_id}"
    pointer.update(published_version_id=version_id, manifest_id=manifest_id)
    table.rows[(f"CURRICULUM_MANIFEST#{LESSON_ID}", f"MANIFEST#{manifest_id}")] = {
        "PK": f"CURRICULUM_MANIFEST#{LESSON_ID}",
        "SK": f"MANIFEST#{manifest_id}",
        "public_id": LESSON_ID,
        "manifest_id": manifest_id,
        "operation": "publish",
        "lesson_version_id": version_id,
        "created_at": "2026-12-24T00:00:00+00:00",
    }


@pytest.mark.parametrize("slow", ["publish", "withdraw"])
def test_a_release_stops_when_older_code_publishes_in_between(table: CutTable, slow: str) -> None:
    first = _first(table)
    second, third = _second(), _approved(_payload(_exercise(4)))
    call = _publish_call(second, first) if slow == "publish" else _withdraw_call(first)
    before: dict[tuple[str, str], dict[str, Any]] = {}

    def older() -> None:
        _older_code_moves_the_pointer(table, third)
        before.update(_student_rows(table))

    table.arm(2, older)
    call(OPERATOR)

    assert _live() == third
    assert before and _student_rows(table) == before


@pytest.mark.parametrize("live", [True, False], ids=["publish", "withdraw"])
def test_what_older_code_cut_off_over_an_unfinished_release_can_be_finished(
    table: CutTable, live: bool
) -> None:
    """The mark on the pointer is the earlier release's, and cannot finish this one."""
    first, second = _first(table), _second()
    table.arm(1, _kill)
    with pytest.raises(Killed):
        _publish_call(second, first)(OPERATOR)
    third = _approved(_payload(_exercise(4)))
    _older_code_moves_the_pointer(table, third if live else None)
    call = _publish_call(third, second) if live else _withdraw_call(second)

    assert call(OTHER)["idempotent"] is False

    assert lesson_release.current(LESSON_ID).finished
    if live:
        _assert_students_read(third, [f"{LESSON_ID}-q04"])
    else:
        _assert_students_read(None, [])
        stored = curriculum_ops_repo.get_version(LESSON_ID, second)
        assert stored is not None and stored["state"] == "archived"
    assert call(OTHER)["idempotent"] is True


# -- a busy table -----------------------------------------------------------------------


@pytest.mark.parametrize("reason", ["TransactionConflict", "ThrottlingError"])
def test_a_write_the_table_was_too_busy_for_is_tried_again(
    table: CutTable, monkeypatch, reason: str
) -> None:
    """Every write of a draft and its release is turned away once."""
    real = table.transact_write_items
    turned_away: list[str] = []

    def busy_once(**kwargs: Any) -> Any:
        wanted = repr(kwargs["TransactItems"])
        if wanted not in turned_away:
            turned_away.append(wanted)
            raise transaction_canceled(["None"] * (len(kwargs["TransactItems"]) - 1) + [reason])
        return real(**kwargs)

    monkeypatch.setattr(curriculum_ops_repo.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(table, "transact_write_items", busy_once)

    version_id = _approved(_payload(_exercise(1), _exercise(2)))
    assert _pointer()["draft_version_id"] == version_id
    _publish_call(version_id, None)(OPERATOR)

    assert turned_away
    assert lesson_release.current(LESSON_ID).finished
    _assert_students_read(version_id, [f"{LESSON_ID}-q01", f"{LESSON_ID}-q02"])


# -- restoring and refusing -------------------------------------------------------------


def _refusals(table: FakeTable) -> list[tuple[str, str]]:
    return [
        (row["operation"], row["reason"])
        for row in _rows_of(table, "CURRICULUM_AUDIT")
        if row["operation"].endswith("_refused")
    ]


def _refused(call: Call) -> CurriculumErrorCode:
    with pytest.raises(RuleViolation) as violation:
        call(OPERATOR)
    return violation.value.code


def test_a_restored_lesson_is_published_again_and_no_longer_withdrawn(table: CutTable) -> None:
    first = _first(table)
    _withdraw_call(first)(OPERATOR)
    assert lesson_release.current(LESSON_ID).withdrawn_version_id == first

    _rollback_call(first, None)(OPERATOR)

    current = lesson_release.current(LESSON_ID)
    assert current.version_id == first and current.withdrawn_version_id is None
    stored = curriculum_ops_repo.get_version(LESSON_ID, first)
    assert stored is not None
    assert stored["state"] == "published" and "archive_reason" not in stored
    _assert_students_read(first, [f"{LESSON_ID}-q01", f"{LESSON_ID}-q02"])


def test_a_withdrawn_lesson_whose_ids_were_taken_is_not_restored(table: CutTable) -> None:
    first = _first(table)
    _withdraw_call(first)(OPERATOR)
    taken = {**_payload(_exercise(1)), "publicLessonId": "zap-another-lesson"}
    draft = curriculum_ops_service.create_lesson_draft(taken, OPERATOR)["versionId"]
    curriculum_ops_service.submit_review("zap-another-lesson", draft, OPERATOR)
    curriculum_ops_service.approve("zap-another-lesson", draft, OPERATOR)
    curriculum_ops_service.publish(
        "zap-another-lesson", draft, OPERATOR, expected_published_version_id=None
    )

    code = _refused(_rollback_call(first, None))

    assert code is CurriculumErrorCode.EXERCISE_ID_CONFLICT
    assert _refusals(table) == [("rollback_refused", "exercise_id_conflict")]
    assert _live() is None
    challenge = practice_repo.get_challenge(f"{LESSON_ID}-q01")
    assert challenge is not None and challenge["lesson_id"] == "zap-another-lesson"


def test_an_id_taken_after_the_check_leaves_the_release_unfinished_and_mendable(
    table: CutTable, monkeypatch
) -> None:
    first = _first(table)
    second = _second()
    start = curriculum_ops_repo.start_release
    lookup = (practice_repo.CHALLENGE_POINTER_PK, f"CHALLENGE#{LESSON_ID}-q03")

    def taken_first(*args: Any, **kwargs: Any) -> None:
        start(*args, **kwargs)
        table.rows[lookup] = {
            "PK": lookup[0], "SK": lookup[1], "target_sk": "CHALLENGE#another#q03",
        }

    monkeypatch.setattr(curriculum_ops_repo, "start_release", taken_first)
    assert _refused(_publish_call(second, first)) is CurriculumErrorCode.EXERCISE_ID_CONFLICT
    monkeypatch.setattr(curriculum_ops_repo, "start_release", start)

    assert not lesson_release.current(LESSON_ID).finished
    assert _refusals(table) == [("publish_refused", "exercise_id_conflict")]
    _rollback_call(first, second)(OPERATOR)
    _assert_students_read(first, [f"{LESSON_ID}-q01", f"{LESSON_ID}-q02"])
    assert table.rows[lookup]["target_sk"] == "CHALLENGE#another#q03"


def test_a_lesson_whose_live_version_is_not_stored_is_not_taken_offline(table: CutTable) -> None:
    first = _first(table)
    del table.rows[(f"CURRICULUM_VERSION#{LESSON_ID}", f"VERSION#{first}")]
    before = deepcopy(table.rows)

    code = _refused(_withdraw_call(first))

    assert code is CurriculumErrorCode.CURRICULUM_VERSION_NOT_FOUND
    assert table.rows == before


@pytest.mark.parametrize("reason", ["TransactionConflict", "ThrottlingError"])
def test_a_busy_table_is_not_reported_as_another_version_going_live(
    table: CutTable, monkeypatch, reason: str
) -> None:
    call = _replacement(table)
    with monkeypatch.context() as patch:

        def busy(**kwargs: Any) -> None:
            raise transaction_canceled(["None", reason])

        patch.setattr(table, "transact_write_items", busy)
        with pytest.raises(db_table.TableUnavailable):
            call(OPERATOR)

    assert _refusals(table) == []
    assert call(OPERATOR)["status"] == "published"


def test_every_refusal_is_audited_and_changes_nothing_else(table: CutTable, monkeypatch) -> None:
    first = _first(table)
    second = _second()
    draft = curriculum_ops_service.create_lesson_draft(_payload(_exercise(4)), OPERATOR)["versionId"]
    before = deepcopy(table.rows)

    codes = [
        _refused(_publish_call(draft, first)),
        _refused(_publish_call(second, "lessonv_other")),
        _refused(_rollback_call(draft, first)),
        _refused(_rollback_call(second, None)),
        _refused(_withdraw_call(second)),
    ]

    expected = [
        ("publish_refused", "not_approved"),
        ("publish_refused", "stale_pointer"),
        ("rollback_refused", "rollback_target_not_publishable"),
        ("rollback_refused", "stale_pointer"),
        ("withdraw_refused", "stale_pointer"),
    ]
    assert [code.value for code in codes] == [reason for _, reason in expected]
    assert sorted(_refusals(table)) == sorted(expected)
    with monkeypatch.context() as patch:

        def unfit(*args: Any, **kwargs: Any) -> None:
            raise RuleViolation(CurriculumErrorCode.VALIDATION_FAILED)

        patch.setattr(curriculum_ops_service, "_validate_publish_ready", unfit)
        _refused(_publish_call(second, first))
        patch.setattr(curriculum_ops_repo, "list_active_assignment_refs", lambda public_id: [{}])
        _refused(_withdraw_call(first))
    with monkeypatch.context() as patch:

        def stale(**kwargs: Any) -> None:
            raise curriculum_ops_repo.StalePointerError("stale")

        patch.setattr(curriculum_ops_repo, "start_withdrawal", stale)
        _refused(_withdraw_call(first))
    expected += [
        ("publish_refused", "validation_failed"),
        ("withdraw_refused", "active_assignments_block_archive"),
        ("withdraw_refused", "stale_pointer"),
    ]
    assert sorted(_refusals(table)) == sorted(expected)
    changed = {key for key, row in table.rows.items() if before.get(key) != row}
    assert {key[0] for key in changed} == {f"CURRICULUM_AUDIT#{LESSON_ID}"}


def test_a_replaced_version_shows_superseded_after_a_rollback_too(table: CutTable) -> None:
    first, second = _first(table), _second()
    _rollback_call(second, first)(OPERATOR)  # approved, never published: put live by rollback
    _rollback_call(first, second)(OPERATOR)

    stored = curriculum_ops_repo.get_version(LESSON_ID, second)
    assert stored is not None and stored["state"] == "published"
    assert lesson_release.shown_state(stored, _live()) == "superseded"

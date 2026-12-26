"""What opening a help request reads, and what happens when one of the reads fails (#839).

The detail used to read every answer of the student whole, one read after
another. It now reads the answer rollups and the wrong answers' few fields,
beside the messages, the replies and the asked records.
"""

from __future__ import annotations

import threading
from datetime import datetime
from typing import Any

import pytest
from fakes import student_evidence as fake_evidence
from fakes.dynamodb import FakeTable

from stoa.db.repositories import asked_knowledge_repo, practice_repo, user_repo
from stoa.services import help_requests, learning_session, student_evidence
from test_ai_helped_stars import MIXED, _evidence
from test_chat_help_request_lifecycle import REQUEST, STUDENT, TEACHER, _client, _dispatch_to
from test_chat_help_request_lifecycle import table as table  # noqa: F401 - the fixture
from test_error_causes import ADDS_DENOMINATORS

WRITES = ("put_item", "update_item", "delete_item", "transact_write_items")


def _get(**params: str) -> Any:
    return _client(TEACHER).get(f"/teachers/me/help-requests/{REQUEST}", params=params)


def _answer(table: FakeTable, n: int, **fields: Any) -> None:
    table.seed(
        {
            "PK": f"ATTEMPTS#{STUDENT}",
            "SK": f"ATTEMPT#a{n:02d}",
            "attempt_id": f"a{n:02d}",
            "student_id": STUDENT,
            "challenge_id": f"c{n}",
            "created_at": f"2026-11-{n:02d}T10:00:00+00:00",
            "prompt": "a long exercise",
            **fields,
        }
    )


# -- the wrong answers, read for their causes alone ------------------------------------------


def test_the_wrong_answers_are_read_without_the_right_ones_and_the_exercises(
    table: FakeTable,
) -> None:
    _answer(table, 1, correct=True)
    _answer(table, 2, correct=False, error_cause=ADDS_DENOMINATORS)
    _answer(table, 3)  # says nothing: not right, as the mistakes count it

    rows = practice_repo.list_wrong_answers(STUDENT)

    assert [row["attempt_id"] for row in rows] == ["a02", "a03"]
    (request,) = (request for operation, request in table.requests if operation == "query")
    names = request["ExpressionAttributeNames"]
    assert sorted(names.values()) == sorted(practice_repo.WRONG_ANSWER_FIELDS)
    assert request["ProjectionExpression"].split(", ") == list(names)
    assert request["ConsistentRead"] is True


def test_every_page_of_the_wrong_answers_is_read(table: FakeTable) -> None:
    """A page can hold right answers only: empty after the filter, and not the last."""
    for n in range(1, 7):
        _answer(table, n, correct=n < 6)
    table.page_item_cap = 2

    assert [row["attempt_id"] for row in practice_repo.list_wrong_answers(STUDENT)] == ["a06"]


def test_the_causes_are_the_same_from_the_wrong_answers_alone() -> None:
    attempts = [
        {
            "attempt_id": f"a{n:02d}",
            "challenge_id": f"c{n}",
            "correct": n % 5 == 0,
            "created_at": f"2026-11-{n:02d}T10:00:00+00:00",
            **({"error_cause": ADDS_DENOMINATORS} if n % 2 else {}),
            **({"self_reported": True} if n % 7 == 0 else {}),
        }
        for n in range(1, 30)
    ]
    whole = fake_evidence.evidence(STUDENT, attempts=attempts)
    light = fake_evidence.evidence(STUDENT, attempts=attempts).read_all(("wrong_answers",))

    assert light.recent_error_causes == whole.recent_error_causes
    assert light.source.reads == ["wrong_answers"]
    # Every answer read whole already: nothing more is read.
    both = fake_evidence.evidence(STUDENT, attempts=attempts).read_all(("attempts",))
    assert both.recent_error_causes == whole.recent_error_causes
    assert both.source.reads == ["attempts"]


# -- opening the request ---------------------------------------------------------------------


@pytest.mark.parametrize("marked", [True, False])
def test_opening_reads_no_answer_whole_and_writes_nothing(
    table: FakeTable, marked: bool
) -> None:
    """Even for a student whose rollups are not marked complete: the marker is not the teacher's."""
    _dispatch_to(table, TEACHER)
    answer = {"correct": True, "lesson_id": "l1", "unit_id": "u1"}
    _answer(table, 1, **answer)
    _answer(table, 2, correct=False, error_cause=ADDS_DENOMINATORS, lesson_id="l1", unit_id="u1")
    stored = [
        row for (pk, sk), row in table.rows.items()
        if pk == f"ATTEMPTS#{STUDENT}" and sk.startswith("ATTEMPT#")
    ]
    for row in fake_evidence.rollup_rows(STUDENT, stored, complete=marked):
        table.seed(row)
    table.requests.clear()
    before = {operation: table.calls[operation] for operation in WRITES}

    response = _get()

    assert response.status_code == 200, response.text
    assert response.json()["commonErrorCause"]["count"] == 1
    whole = [
        request
        for operation, request in table.requests
        if operation == "query"
        and f"ATTEMPTS#{STUDENT}" in str(_values(request["KeyConditionExpression"]))
        and "ATTEMPT#" in _values(request["KeyConditionExpression"])
        and "ProjectionExpression" not in request
    ]
    assert whole == []
    assert {operation: table.calls[operation] for operation in WRITES} == before


def _values(condition: Any) -> list[Any]:
    if not hasattr(condition, "get_expression"):
        return [condition]
    return [v for value in condition.get_expression()["values"] for v in _values(value)]


@pytest.mark.parametrize("view", ["full", "live"])
def test_the_reads_run_at_the_same_time(
    table: FakeTable, monkeypatch: pytest.MonkeyPatch, view: str
) -> None:
    """Each waits until the others have started: one after another, none would finish.

    The evidence is read on the request's own thread, where it can read its own
    partitions side by side too; on a reading thread it would read them in turn.
    """
    _dispatch_to(table, TEACHER)
    _answer(table, 1, correct=False, error_cause=ADDS_DENOMINATORS)
    all_started = threading.Barrier(4 if view == "full" else 3, timeout=10)
    threads: dict[str, str] = {}

    def together(owner: Any, name: str) -> None:
        real = getattr(owner, name)

        def read(*args: Any, **kwargs: Any) -> Any:
            threads[name] = threading.current_thread().name
            all_started.wait()
            return real(*args, **kwargs)

        monkeypatch.setattr(owner, name, read)

    together(learning_session, "history")
    together(help_requests, "replies")
    together(asked_knowledge_repo, "list_for_conversation")
    if view == "full":
        together(student_evidence.StudentEvidence, "read_all")

    response = _get(view=view)

    assert response.status_code == 200, response.text
    if view == "full":
        assert response.json()["commonErrorCause"]["count"] == 1
        assert not threads["read_all"].startswith("table-read")


@pytest.mark.parametrize("view", ["full", "live"])
@pytest.mark.parametrize("read", ["student", "messages", "replies"])
def test_the_request_does_not_open_without_its_student_messages_or_replies(
    table: FakeTable, monkeypatch: pytest.MonkeyPatch, read: str, view: str
) -> None:
    _dispatch_to(table, TEACHER)

    class Unreadable(RuntimeError):
        pass

    def fail(*args: Any, **kwargs: Any) -> Any:
        raise Unreadable(read)

    if read == "student":
        real = user_repo.get_user

        def get_user(user_id: str, *args: Any, **kwargs: Any) -> Any:
            return fail() if user_id == STUDENT else real(user_id, *args, **kwargs)

        monkeypatch.setattr(user_repo, "get_user", get_user)
    elif read == "messages":
        monkeypatch.setattr(learning_session, "history", fail)
    else:
        monkeypatch.setattr(help_requests, "replies", fail)

    with pytest.raises(Unreadable, match=read):
        _get(view=view)


def test_the_request_opens_without_the_asked_records(
    table: FakeTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    _dispatch_to(table, TEACHER)

    def fail(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("asked records unavailable")

    monkeypatch.setattr(asked_knowledge_repo, "list_for_conversation", fail)

    response = _get()

    assert response.status_code == 200, response.text
    assert response.json()["weakTopics"] == []
    assert response.json()["askedStars"] == []


@pytest.mark.parametrize("failing", ["progress", "star_quiz_outcomes", "attempt_rollups"])
def test_the_cause_is_told_when_only_the_stars_cannot_be_judged(
    table: FakeTable, monkeypatch: pytest.MonkeyPatch, failing: str
) -> None:
    _dispatch_to(table, TEACHER)
    facts = {**MIXED, "attempts": [*MIXED["attempts"], _wrong()]}
    fake_evidence.install(monkeypatch, _evidence(**facts, failing=[failing]))

    detail = _get().json()

    assert detail["aiHelpedStars"] == []
    assert detail["commonErrorCause"]["count"] == 1


def test_the_cause_is_told_when_the_curriculum_cannot_be_read(
    table: FakeTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    _dispatch_to(table, TEACHER)

    class Unreadable(student_evidence.Content):
        @property
        def catalog(self) -> Any:
            raise RuntimeError("curriculum unavailable")

    known = _evidence(attempts=[_wrong()])
    known.content = Unreadable(locale="de")
    fake_evidence.install(monkeypatch, known)

    detail = _get().json()

    assert detail["aiHelpedStars"] == []
    assert detail["commonErrorCause"]["count"] == 1


def _wrong() -> dict[str, Any]:
    return {
        "attempt_id": "wrong",
        "challenge_id": "l4-c2",
        "correct": False,
        "created_at": datetime(2026, 1, 4).isoformat() + "+00:00",
        "error_cause": ADDS_DENOMINATORS,
    }

"""The exercise a help request was asked from, on the teacher's detail.

The student's question keeps the exercise's id on its message row
(`practice_challenge_id`, #449); the rest - its wording, its topic, what the
student answered and how often - is read when the teacher opens the request.

Rows, dispatch and the authorization facts are real, over the shared table
double (see test_chat_help_request_lifecycle.py).
"""

from __future__ import annotations

from typing import Any

import pytest
from fakes import student_evidence as fake_evidence
from fakes.dynamodb import FakeTable
from fakes.learning_session import seed_message

from stoa.db.repositories import practice_repo
from stoa.services import learning_session, teacher_help_prep
from test_chat_help_request_lifecycle import CONV, CREATED, REQUEST, STUDENT, TEACHER, _client, _dispatch_to
from test_chat_help_request_lifecycle import table as table  # noqa: F401 - the fixture

BEFORE = "2026-09-28T11:40:00+00:00"
LATER = "2026-09-28T11:50:00+00:00"
AFTER = "2026-09-28T12:10:00+00:00"

CATALOG: dict[str, Any] = {
    "subjects": [{"id": "math", "name": "Mathematics", "order": 0}],
    "topics": [{"id": "t1", "subjectId": "math", "title": "Fractions", "order": 0}],
    "units": [{"id": "u1", "subjectId": "math", "topicId": "t1", "title": "Reducing", "order": 1}],
    "lessons": [],
}


# ── the rules ───────────────────────────────────────────────────────────────


def _message(
    message_id: str, created_at: str, challenge_id: str | None, role: str = "student"
) -> learning_session.Message:
    return learning_session.Message(
        id=message_id,
        conversation_id=CONV,
        student_id=STUDENT,
        role=role,  # type: ignore[arg-type]
        content="Frage",
        created_at=created_at,
        practice_challenge_id=challenge_id,
    )


def test_the_exercise_is_the_last_one_asked_about_before_asking_for_a_teacher() -> None:
    messages = [
        _message("m1", BEFORE, "c1"),
        _message("m2", LATER, "c2"),
        # A follow-up asked away from the exercise does not hide it.
        _message("m3", LATER, None),
        _message("m4", AFTER, "c3"),
    ]

    assert teacher_help_prep.exercise_asked_from(messages, asked_at=CREATED) == "c2"
    assert teacher_help_prep.exercise_asked_from(messages, asked_at=None) == "c3"
    assert teacher_help_prep.exercise_asked_from([messages[2], messages[3]], asked_at=CREATED) is None


def test_the_answers_are_those_given_before_asking_oldest_first() -> None:
    answers = [
        {"attempt_id": "c", "created_at": AFTER},
        {"attempt_id": "b", "created_at": LATER},
        {"attempt_id": "a", "created_at": BEFORE},
    ]

    given = teacher_help_prep.answers_before(answers, asked_at=CREATED)

    assert [row["attempt_id"] for row in given] == ["a", "b"]


# ── the detail ──────────────────────────────────────────────────────────────


def _exercise(table: FakeTable, challenge_id: str = "c1") -> None:
    exercise = practice_repo.version_challenge(
        {
            "PK": "PRACTICE",
            "SK": f"CHALLENGE#l1#01#{challenge_id}",
            "entity_type": "practice_challenge",
            "challenge_id": challenge_id,
            "lesson_id": "l1",
            "unit_id": "u1",
            "topic_id": "t1",
            "subject_id": "mathematics",
            "grade_level": "6",
            "type": "short_answer",
            "prompt": "Kürze 12/18.",
            "correct_answer": "2/3",
            "explanation": "Durch 6 teilen.",
            "translations": {"en": {"prompt": "Reduce 12/18."}},
        }
    )
    table.seed(exercise, practice_repo.challenge_pointer(exercise))


def _answer(table: FakeTable, n: int, created_at: str, answer: Any, challenge_id: str = "c1") -> None:
    table.seed(
        {
            "PK": f"ATTEMPTS#{STUDENT}",
            "SK": f"ATTEMPT#a{n}",
            "attempt_id": f"a{n}",
            "student_id": STUDENT,
            "challenge_id": challenge_id,
            "submitted_answer": answer,
            "correct": False,
            "prompt": "Kürze 12/18.",
            "created_at": created_at,
        }
    )


def _ask(table: FakeTable, challenge_id: str | None = "c1") -> None:
    extra = {"practice_challenge_id": challenge_id} if challenge_id else {}
    seed_message(
        table,
        conversation_id=CONV,
        role="student",
        message_id="m1",
        student_id=STUDENT,
        content="Warum geht das nicht?",
        created_at=LATER,
        **extra,
    )


@pytest.fixture
def opened(table: FakeTable, monkeypatch: pytest.MonkeyPatch) -> FakeTable:
    """A request the teacher may open; they read English."""
    fake_evidence.install(
        monkeypatch, fake_evidence.evidence(STUDENT, catalog=CATALOG, exercises={}, locale="en")
    )
    _dispatch_to(table, TEACHER)
    table.rows[(f"USER#{TEACHER}", "PROFILE")]["preferred_language"] = "en"
    return table


def _detail(**params: str) -> dict[str, Any]:
    response = _client(TEACHER).get(f"/teachers/me/help-requests/{REQUEST}", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def test_the_detail_carries_the_exercise_in_the_teachers_language(opened: FakeTable) -> None:
    _exercise(opened)
    _ask(opened)
    _answer(opened, 1, LATER, "4/6")
    _answer(opened, 2, BEFORE, "6/9")
    _answer(opened, 3, AFTER, "2/3")  # after asking for a teacher
    _answer(opened, 4, BEFORE, "7", challenge_id="c2")

    assert _detail()["practiceContext"] == {
        "source": "practice",
        "subjectId": "math",
        "gradeLevel": "6",
        "topicId": "t1",
        "unitId": "u1",
        "lessonId": "l1",
        "challengeId": "c1",
        "challengePrompt": "Reduce 12/18.",
        "topic": "Fractions",
        "studentAnswer": "4/6",
        "attempts": 2,
        # Nothing records whether a hint was opened.
        "hintViewed": None,
    }


def test_an_exercise_not_answered_yet_says_so(opened: FakeTable) -> None:
    _exercise(opened)
    _ask(opened)

    context = _detail()["practiceContext"]

    assert (context["studentAnswer"], context["attempts"]) == (None, 0)


def test_an_answer_of_several_parts_is_written_out(opened: FakeTable) -> None:
    _exercise(opened)
    _ask(opened)
    _answer(opened, 1, BEFORE, ["A", "C"])

    assert _detail()["practiceContext"]["studentAnswer"] == "A, C"


def test_a_conversation_not_asked_from_an_exercise_has_none_and_reads_no_answers(
    opened: FakeTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    _ask(opened, None)
    monkeypatch.setattr(practice_repo, "list_answers_to", _unavailable)

    assert _detail()["practiceContext"] is None


def test_an_exercise_that_is_gone_is_left_out(opened: FakeTable) -> None:
    _ask(opened)

    assert _detail()["practiceContext"] is None


@pytest.mark.parametrize("read", ["get_challenge", "list_answers_to"])
def test_the_request_opens_without_it_when_a_read_fails(
    opened: FakeTable, monkeypatch: pytest.MonkeyPatch, read: str
) -> None:
    _exercise(opened)
    _ask(opened)
    monkeypatch.setattr(practice_repo, read, _unavailable)

    detail = _detail()

    assert detail["practiceContext"] is None
    assert detail["firstQuestion"]["messageId"] == "m1"


def test_the_poll_reads_neither_the_exercise_nor_the_answers(
    opened: FakeTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    _exercise(opened)
    _ask(opened)
    calls: list[str] = []
    for read in ("get_challenge", "list_answers_to"):
        monkeypatch.setattr(practice_repo, read, lambda *_a, **_k: calls.append("read"))

    assert _detail(view="live")["practiceContext"] is None
    assert calls == []


def test_only_this_exercises_answers_come_back_and_without_their_snapshots(table: FakeTable) -> None:
    _answer(table, 1, BEFORE, "6/9")
    _answer(table, 2, BEFORE, "7", challenge_id="c2")
    _answer(table, 3, LATER, "4/6")
    table.page_item_cap = 1

    rows = practice_repo.list_answers_to(STUDENT, "c1")

    assert [row["attempt_id"] for row in rows] == ["a1", "a3"]
    request = next(request for operation, request in table.requests if operation == "query")
    assert "prompt" not in request["ExpressionAttributeNames"].values()
    assert request["ProjectionExpression"].split(", ") == list(request["ExpressionAttributeNames"])


def _unavailable(*_args: Any, **_kwargs: Any) -> Any:
    raise RuntimeError("table unavailable")

"""Which subject a question asked for no subject counts under (#731).

A session opened from the star map's home has no subject (#729), and its
answers take up any subject. Each of its new questions counts under the
subject of the first star its answer named that belongs to one; with none, under
no subject ("general"), never as math. Decided 2026-12-12 on #731: read as the
rows are, nothing written back, so a question asked before the change counts
this way too.

The student's activity, the learning profile, the weekly report's entries and
the weak topics all count it so. A session opened for a subject, and every old
record, count as before.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest

from fakes import student_evidence as fake_evidence
from fakes.help_requests import seed_request
from fakes.learning_session import seed_conversation, seed_message
from stoa.routers import adaptive, parents, students
from stoa.services import (
    adaptive_learning_service,
    curriculum_service,
    learning_profile_service,
    student_activity,
    weak_topics,
)
from stoa.services.student_activity import SubjectCounts

NOW = datetime(2026, 11, 26, 15, 0, tzinfo=UTC)
WEEK = student_activity.zurich_week(NOW)
STUDENT = "student-home"

CATALOG = {
    "subjects": [{"id": "math", "order": 0}, {"id": "english", "order": 1}],
    "topics": [
        {"id": "brueche", "subjectId": "mathematics", "title": "Brüche", "order": 0},
        {"id": "tenses", "subjectId": "english", "title": "Zeitformen", "order": 1},
    ],
    "units": [
        {"id": "brueche-u2", "subjectId": "mathematics", "topicId": "brueche", "title": "Brüche rechnen", "order": 0},
        {"id": "past-simple-u1", "subjectId": "english", "topicId": "tenses", "title": "Past Simple", "order": 1},
    ],
    "lessons": [],
}


def _evidence() -> Any:
    return fake_evidence.evidence(STUDENT, catalog=CATALOG, now=NOW)


def _session(
    table: Any,
    conversation_id: str,
    *answers: list[dict[str, Any]],
    subject: str | None = None,
    started: str = "2026-11-24T10:00:00+00:00",
) -> None:
    """A session opened for `subject` (None: none), one new question per entry
    of `answers`, each naming those knowledge points."""
    seed_conversation(
        table, conversation_id=conversation_id, student_id=STUDENT, subject=subject, now=started
    )
    for number, points in enumerate(answers):
        seed_message(
            table,
            conversation_id=conversation_id,
            role="assistant",
            message_id=f"{conversation_id}-a{number}",
            student_id=STUDENT,
            content="So geht es.",
            created_at=f"2026-11-24T10:{number + 1:02d}:00+00:00",
            structured={"kind": "answer", "answer": "So geht es.", "knowledgePoints": points},
        )


ENGLISH_STAR = {"name": "Past Simple", "unitId": "past-simple-u1"}
MATH_STAR = {"name": "Brüche rechnen", "unitId": "brueche-u2"}
FREE = {"name": "Unregelmässige Verben", "unitId": None}


# ── The rule ─────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("stored", "named", "counted"),
    [
        # A session opened for a subject counts there, whatever its answer named.
        ("physics", ["english"], "physics"),
        ("Mathematik", [], "math"),
        # An old record with a subject nobody teaches still counts as math.
        ("chemistry", ["english"], "math"),
        # No subject: the first star that belongs to one.
        (None, ["english", "math"], "english"),
        ("", [None, "chemistry", "mathematics"], "math"),
        ("  ", ["physics"], "physics"),
        # No subject and no star of one: no subject, not math.
        (None, [], None),
        (None, [None, "chemistry"], None),
    ],
)
def test_a_question_counts_under_its_session_s_subject_else_its_first_star_s(
    stored: object, named: list[object], counted: str | None
) -> None:
    assert curriculum_service.asked_subject(stored, named) == counted


def test_old_records_without_a_subject_still_count_as_math() -> None:
    assert curriculum_service.counted_subject(None) == "math"
    assert curriculum_service.counted_subject("") == "math"


# ── The student's activity ───────────────────────────────────────────────────


def test_a_home_question_counts_under_the_subject_of_the_star_its_answer_named(fake_table) -> None:
    _session(
        fake_table,
        "home",
        [ENGLISH_STAR],  # an English question
        [FREE, MATH_STAR, ENGLISH_STAR],  # the first star with a subject is math
        [FREE],  # no star at all
        [],  # no knowledge point at all
    )
    _session(fake_table, "scoped", [ENGLISH_STAR], subject="physics")

    counts = student_activity.counts(STUDENT, WEEK, evidence=_evidence())

    assert counts.by_subject == {
        "english": SubjectCounts(1, 1, 0),
        "math": SubjectCounts(1, 1, 0),
        # A session opened for physics stays physics, whatever it named.
        "physics": SubjectCounts(1, 1, 0),
        # Named no star of any subject: under no subject, last.
        None: SubjectCounts(2, 2, 0),
    }
    assert list(counts.by_subject)[-1] is None
    assert counts.new_questions == 5


def test_a_help_request_of_a_home_session_counts_under_its_newest_question_s_subject(fake_table) -> None:
    _session(fake_table, "home", [MATH_STAR], [ENGLISH_STAR])
    _session(fake_table, "free", [FREE])
    for conversation_id in ("home", "free"):
        # A request of a session with no subject stores an empty one.
        seed_request(
            fake_table,
            conversation_id=conversation_id,
            student_id=STUDENT,
            status="pending",
            asked_at="2026-11-24T11:00:00+00:00",
            subject="",
        )

    counts = student_activity.counts(STUDENT, WEEK, evidence=_evidence())

    assert counts.by_subject == {
        "english": SubjectCounts(1, 0, 1),
        "math": SubjectCounts(1, 0, 0),
        None: SubjectCounts(1, 0, 1),
    }


def test_the_week_s_entry_of_a_home_session_takes_its_first_question_s_subject(fake_table) -> None:
    _session(fake_table, "home", [ENGLISH_STAR], [MATH_STAR])
    _session(fake_table, "free", [FREE], started="2026-11-24T09:00:00+00:00")
    _session(fake_table, "scoped", [ENGLISH_STAR], subject="math", started="2026-11-24T08:00:00+00:00")

    entries = student_activity.activities(STUDENT, WEEK, evidence=_evidence(), locale="de")

    assert [(entry.id, entry.subject) for entry in entries] == [
        ("home", "english"),
        ("free", None),
        ("scoped", "math"),
    ]


# ── The learning profile ─────────────────────────────────────────────────────


def test_the_profile_counts_a_home_question_under_its_subject_and_the_rest_as_general(fake_table) -> None:
    _session(fake_table, "home", [ENGLISH_STAR], [FREE])

    profile = learning_profile_service.build_learning_profile(
        student_id=STUDENT, questions=[], evidence=_evidence(), locale="de"
    )

    rows = {item["subject"]: item for item in profile["subjectActivity"]}
    assert list(rows) == ["math", "physics", "german", "english", None]
    assert (rows["english"]["questionCount"], rows["math"]["questionCount"]) == (1, 0)
    assert rows[None] == {
        "subject": None,
        "label": "Allgemein",
        "rolloutState": None,
        "questionCount": 1,
        "aiResolvedCount": 1,
        "teacherEscalationCount": 0,
        "feedbackAverage": None,
    }
    # The readers' contracts carry it.
    for model in (parents.LearningSubjectActivity, students.LearningSubjectActivity):
        assert model.model_validate(rows[None]).subject is None
    assert adaptive.MemorySubjectActivity.model_validate(rows[None]).subject is None


def test_the_profile_has_no_general_line_when_every_question_has_a_subject(fake_table) -> None:
    _session(fake_table, "home", [ENGLISH_STAR])

    profile = learning_profile_service.build_learning_profile(
        student_id=STUDENT, questions=[], evidence=_evidence(), locale="de"
    )

    assert None not in [item["subject"] for item in profile["subjectActivity"]]


# ── The weak topics ──────────────────────────────────────────────────────────


def _asked(*names: str, subject: str | None, unit_ids: list[str]) -> dict[str, Any]:
    record = {
        "entity_type": "asked_knowledge_points",
        "knowledge_points": list(names),
        "unit_ids": unit_ids,
        "created_at": "2026-11-24T10:01:00+00:00",
    }
    if subject is not None:
        record["subject"] = subject
    return record


def _weak(*records: dict[str, Any]) -> list[tuple[str | None, str]]:
    found = weak_topics.for_student(_evidence(), list(records), locale="de")
    return sorted(((topic.subject, topic.topic_id) for topic in found), key=lambda item: (item[0] or "", item[1]))


def test_a_free_name_of_a_home_question_counts_under_the_star_the_same_answer_named() -> None:
    assert _weak(
        _asked("Past Simple", "Unregelmässige Verben", subject="", unit_ids=["past-simple-u1"])
    ) == [("english", "past-simple-u1"), ("english", "unregelmässige verben")]


def test_a_free_name_of_a_home_question_beside_no_star_counts_under_no_subject() -> None:
    assert _weak(_asked("Unregelmässige Verben", subject="", unit_ids=[])) == [
        (None, "unregelmässige verben")
    ]
    # A star is the curriculum's subject's, with or without a session subject.
    assert _weak(_asked("Brüche rechnen", subject="", unit_ids=["brueche-u2"])) == [
        ("math", "brueche-u2")
    ]


def test_an_old_record_without_a_subject_still_counts_as_math() -> None:
    # A question row of the retired flow is no Ask record of a home session.
    row = {"question_id": "q1", "knowledge_points": ["Kopfrechnen"], "created_at": "2026-11-24T10:01:00+00:00"}
    assert _weak(row) == [("math", "kopfrechnen")]
    # An Ask record of a scoped session keeps its session's subject.
    assert _weak(_asked("Satzbau", subject="german", unit_ids=["past-simple-u1"])) == [
        ("german", "satzbau")
    ]


def test_a_weak_topic_with_no_subject_is_listed_but_has_no_memory_snapshot() -> None:
    weak = weak_topics.for_student(
        _evidence(), [_asked("Unregelmässige Verben", subject=None, unit_ids=[])], locale="de"
    )

    listed = [learning_profile_service.weak_topic_response(topic) for topic in weak]
    assert [topic["subject"] for topic in listed] == [None]
    for model in (parents.LearningWeakTopic, students.LearningWeakTopic, adaptive.MemoryWeakTopic):
        assert model.model_validate(listed[0]).subject is None
    snapshots = adaptive_learning_service._build_memory_snapshots(  # noqa: SLF001
        student=_evidence(), weak=weak, subject=None
    )
    assert snapshots == []

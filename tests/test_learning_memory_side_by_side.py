"""The learning memory reads its rows at the same time, and each kind of them once (#834).

`GET /adaptive/parents/me/children/{id}/progress` took about 2.5 s in
production for a student with a long history: it walked the student's whole
`GSI-StudentId` partition for the retired questions, the Ask records, the
sessions, and the assignments twice, one walk after another, then read each
weak topic's exercises one topic at a time. `test_student_history_reads` holds
that its answer is the one the owners' own reads give, and
`test_memory_summary_reads` that it is the one main gave.
"""

from __future__ import annotations

import threading
from typing import Any

import pytest

import test_memory_summary_reads as memory
from stoa.db.repositories import adaptive_learning_repo, ai_teacher_tools_repo
from stoa.services import adaptive_learning_service as service
from stoa.services import curriculum_service, student_history

STUDENT = memory.STUDENT


def _assignment(number: int, status: str) -> dict[str, Any]:
    return {
        "PK": f"ASSIGNMENT#a{number:03d}",
        "SK": "META",
        "assignment_id": f"a{number:03d}",
        "entity_type": adaptive_learning_repo.ASSIGNMENT_ENTITY,
        "student_id": STUDENT,
        "created_at": f"2026-10-{1 + number % 28:02d}T{number % 24:02d}:00:00+00:00",
        "status": status,
        "source_type": "curriculum_exercise",
        "source_id": f"exercise-{number}",
        "topic_ids": [],
    }


def test_the_parent_is_shown_the_assignments_the_list_shows(monkeypatch: pytest.MonkeyPatch) -> None:
    """At most the list's hundred, none archived, out of the one read the memory is judged from."""
    table = memory._table(monkeypatch, memory.SMALL)
    statuses = ("assigned", "archived", "completed", "started", "skipped")
    table.seed(*(_assignment(n, statuses[n % 5]) for n in range(180)))

    signal = service.parent_progress_signal(STUDENT, memory.PARENT_USER)
    listed = service.list_assignments(student_id=STUDENT, user=memory.PARENT_USER)["items"]

    assert len(listed) == adaptive_learning_repo.LIST_LIMIT
    active = [item for item in listed if item["status"] in {"assigned", "started", "recommended"}]
    completed = [item for item in listed if item["status"] == "completed"]
    assert signal["assignedPracticeCount"] == len(active) > 5
    assert signal["completedPracticeCount"] == len(completed) > 5
    assert signal["assignments"] == active[:5]
    assert signal["completedAssignments"] == completed[:5]


def test_the_long_reads_wait_for_each_other_only_at_the_end(monkeypatch: pytest.MonkeyPatch) -> None:
    """Three walks that each go on only once all three have begun: one after another would time out."""
    memory._table(monkeypatch, memory.SMALL)
    begun = threading.Barrier(3, timeout=20)

    def meeting(read: Any) -> Any:
        def met(*args: Any, **kwargs: Any) -> Any:
            begun.wait()
            return read(*args, **kwargs)

        return met

    monkeypatch.setattr(student_history, "_walk", meeting(student_history._walk))
    monkeypatch.setattr(
        adaptive_learning_repo, "list_assignments", meeting(adaptive_learning_repo.list_assignments)
    )
    monkeypatch.setattr(
        ai_teacher_tools_repo, "list_drafts", meeting(ai_teacher_tools_repo.list_drafts)
    )

    summary = service.get_memory_summary(student_id=STUDENT, user=memory.TEACHER_USER)

    assert summary["weakTopics"]


def test_only_those_who_manage_assignments_wait_for_the_drafts(monkeypatch: pytest.MonkeyPatch) -> None:
    memory._table(monkeypatch, memory.SMALL)
    asked: list[str] = []
    monkeypatch.setattr(
        ai_teacher_tools_repo, "list_drafts", lambda **kwargs: asked.append(kwargs["student_id"]) or []
    )

    service.parent_progress_signal(STUDENT, memory.PARENT_USER)
    service.get_memory_summary(student_id=STUDENT, user=memory.STUDENT_USER)
    assert asked == []

    service.get_memory_summary(student_id=STUDENT, user=memory.TEACHER_USER)
    assert asked == [STUDENT]


def test_assignments_that_cannot_be_read_fail_the_page(monkeypatch: pytest.MonkeyPatch) -> None:
    memory._table(monkeypatch, memory.SMALL)

    def broken(**_kwargs: Any) -> Any:
        raise RuntimeError("assignments")

    monkeypatch.setattr(adaptive_learning_repo, "list_assignments", broken)

    with pytest.raises(RuntimeError, match="assignments"):
        service.parent_progress_signal(STUDENT, memory.PARENT_USER)


def test_from_the_first_shelf_that_fails_on_there_are_no_exercises(monkeypatch: pytest.MonkeyPatch) -> None:
    def read(_subject: str, topic: str) -> list[dict[str, Any]]:
        if topic == "b":
            raise RuntimeError("shelf")
        return [{"id": f"{topic}-{n}"} for n in range(3)]

    monkeypatch.setattr(curriculum_service, "topic_exercise_reader", lambda **_kwargs: read)

    found = service._first_exercises([("math", "a"), ("math", "b"), ("math", "c")])

    assert found == {
        ("math", "a"): [{"id": "a-0"}, {"id": "a-1"}],
        ("math", "b"): [],
        ("math", "c"): [],
    }
    assert service._first_exercises([]) == {}


def test_the_topics_exercises_are_read_at_the_same_time(monkeypatch: pytest.MonkeyPatch) -> None:
    begun = threading.Barrier(3, timeout=20)

    def read(_subject: str, topic: str) -> list[dict[str, Any]]:
        begun.wait()
        return [{"id": topic}]

    monkeypatch.setattr(curriculum_service, "topic_exercise_reader", lambda **_kwargs: read)
    topics = [("math", "a"), ("math", "b"), ("physics", "a")]

    # One after another, the first would wait for the others in vain and give nothing.
    assert service._first_exercises(topics) == {topic: [{"id": topic[1]}] for topic in topics}

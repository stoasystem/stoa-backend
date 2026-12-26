"""What the weak topics of a question's answer cost to read (#830).

The student waits for them while the question is sent. They used to take three
long reads one after another: every answer, then the student index twice, once
for question rows of the retired flow and once for the Ask records. Now the
answers and the Ask records are read side by side, each once, and of the
records only the days that count.
"""

from __future__ import annotations

import threading
from typing import Any

import pytest
import time_machine

from fakes.ask_question import STUDENT
from fakes.published_curriculum import ReadCountingTable, curriculum_rows
from stoa.db import table as db_table
from stoa.db.repositories import asked_knowledge_repo, practice_repo
from stoa.services import adaptive_learning_service, curriculum_cache

NOW = "2026-12-20T12:00:00+00:00"


class RecordingTable(ReadCountingTable):
    """Which index, or the table itself, each query was sent to."""

    def __init__(self) -> None:
        super().__init__()
        self.queries: list[str] = []

    def query(self, **kwargs: Any) -> dict[str, Any]:
        self.queries.append(str(kwargs.get("IndexName") or "table"))
        return super().query(**kwargs)


def _asked(number: int, name: str, at: str) -> dict[str, Any]:
    put = asked_knowledge_repo.record_put(
        conversation_id=f"conv-{number}",
        message_id=f"answer-{number}",
        student_id=STUDENT,
        subject="math",
        points=[(name, None)],
        asked_at=at,
    )
    assert put is not None
    return put["Put"]["Item"]


def _wrong(number: int, name: str, at: str) -> dict[str, Any]:
    return {
        "PK": f"ATTEMPTS#{STUDENT}",
        "SK": f"ATTEMPT#{number}",
        "attempt_id": str(number),
        "student_id": STUDENT,
        "challenge_id": f"exercise-{number}",
        "subject_id": "math",
        "topic_id": name,
        "correct": False,
        "created_at": at,
    }


@pytest.fixture
def table() -> RecordingTable:
    table = RecordingTable()
    table.seed(*curriculum_rows(0.05))
    table.seed({**curriculum_cache.STAMP_KEY, "stamp": "seed"})
    db_table.install(table)
    curriculum_cache.current()
    return table


def _labels() -> list[str]:
    with time_machine.travel(NOW, tick=False):
        topics = adaptive_learning_service.weak_topics(STUDENT, locale="de")
    return [topic["label"] for topic in topics]


def test_the_student_index_and_the_answers_are_each_read_once(table: RecordingTable) -> None:
    table.seed(
        _wrong(1, "Zahlentrick", "2026-12-01T10:00:00+00:00"),
        _asked(1, "Rechentrick", "2026-12-02T10:00:00+00:00"),
    )
    table.queries.clear()

    assert _labels() == ["Zahlentrick", "Rechentrick"]
    assert table.queries.count("GSI-StudentId") == 1
    assert table.queries.count("table") == 1


def test_ask_records_older_than_the_window_are_not_read(table: RecordingTable) -> None:
    """90 days before `NOW` is 2026-09-21 12:00: the whole day is read, the rule cuts the hour."""
    table.seed(
        _asked(1, "Neu", "2026-12-19T10:00:00+00:00"),
        _asked(2, "Gerade noch", "2026-09-21T12:00:00.500000+00:00"),
        _asked(3, "Gerade nicht mehr", "2026-09-21T11:59:59+00:00"),
        *(_asked(10 + day, f"Alt {day}", f"2026-08-{day:02d}T10:00:00+00:00") for day in range(1, 29)),
    )
    table.reset_reads()

    assert _labels() == ["Neu", "Gerade noch"]
    # The three on or after the window's first day, none of the 28 before it.
    assert [
        rows for (_op, _read, caller), rows in table.rows_scanned.items() if "adaptive_learning" in caller
    ] == [3], table.report()


def test_the_two_long_reads_run_at_the_same_time(
    table: RecordingTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    both = threading.Barrier(2, timeout=10)

    def meeting(read: Any) -> Any:
        def reads(*args: Any, **kwargs: Any) -> Any:
            both.wait()
            return read(*args, **kwargs)

        return reads

    monkeypatch.setattr(practice_repo, "list_attempts", meeting(practice_repo.list_attempts))
    monkeypatch.setattr(
        asked_knowledge_repo, "list_for_student", meeting(asked_knowledge_repo.list_for_student)
    )
    table.seed(_asked(1, "Zahlentrick", "2026-12-02T10:00:00+00:00"))

    # A read waiting for the other to finish would break the barrier.
    assert _labels() == ["Zahlentrick"]


@pytest.mark.parametrize(
    ("owner", "read"),
    [
        (practice_repo, "list_attempts"),
        (asked_knowledge_repo, "list_for_student"),
        (curriculum_cache, "current"),
    ],
)
def test_a_read_that_fails_is_raised_and_never_taken_for_no_weak_topics(
    table: RecordingTable, monkeypatch: pytest.MonkeyPatch, owner: Any, read: str
) -> None:
    """The caller decides what an answer without them is; it must be told."""

    def fails(*_args: Any, **_kwargs: Any) -> Any:
        raise RuntimeError("table unavailable")

    monkeypatch.setattr(owner, read, fails)

    with pytest.raises(RuntimeError, match="table unavailable"):
        _labels()

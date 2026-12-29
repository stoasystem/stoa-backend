"""An assignment is in its lesson's list exactly while it still uses the lesson (#805).

Archiving and withdrawing a lesson ask that list. A row missing from it lets a
lesson go that a student is still working on; one left in it blocks the lesson
for good.
"""

from __future__ import annotations

import pytest

from stoa.db.repositories import account_deletion_repo, adaptive_learning_repo, curriculum_ops_repo

STUDENT = "student-1"


@pytest.fixture
def table(fake_table):
    fake_table.seed(
        {
            **account_deletion_repo.account_fence_key(STUDENT),
            "user_id": STUDENT,
            "status": "active",
            "generation": 1,
            "version": 1,
        }
    )
    return fake_table


def _assign(assignment_id: str = "a-1", **fields: object) -> dict:
    item = {
        "assignment_id": assignment_id,
        "student_id": STUDENT,
        "lesson_id": "l-1",
        "status": "assigned",
        "created_at": "2026-12-24T10:00:00Z",
        **fields,
    }
    adaptive_learning_repo.put_assignment(item)
    return item


def _using(lesson_id: str = "l-1") -> list[object]:
    return [row["assignment_id"] for row in curriculum_ops_repo.list_active_assignment_refs(lesson_id)]


@pytest.mark.parametrize("status", ["recommended", "assigned", "started"])
def test_an_assignment_still_to_do_uses_its_lesson_and_no_other(table, status) -> None:
    _assign(status=status)
    table.calls.clear()

    assert _using() == ["a-1"]
    assert _using("l-2") == []
    assert table.calls == {"query": 2}


def test_an_automated_assignment_is_listed_too(table) -> None:
    adaptive_learning_repo.put_assignment_if_absent(
        {"assignment_id": "a-1", "student_id": STUDENT, "lesson_id": "l-1",
         "status": "recommended", "created_at": "2026-12-24T10:00:00Z"}
    )

    assert _using() == ["a-1"]


@pytest.mark.parametrize("status", ["completed", "skipped", "archived"])
def test_finishing_an_assignment_takes_it_out_in_the_same_write(table, status) -> None:
    _assign()

    adaptive_learning_repo.update_assignment("a-1", {"status": status}, expected_status="assigned")

    assert _using() == []
    row = table.rows[("ASSIGNMENT#a-1", "META")]
    assert row["status"] == status
    assert not {"listing", "listed_at"} & set(row)


def test_starting_an_assignment_keeps_it_and_other_changes_leave_the_list_alone(table) -> None:
    _assign()

    adaptive_learning_repo.update_assignment("a-1", {"status": "started"})
    adaptive_learning_repo.update_assignment("a-1", {"note": "x"})

    assert _using() == ["a-1"]


def test_a_status_change_lists_an_active_row_written_before_the_list(table) -> None:
    _assign()
    row = table.rows[("ASSIGNMENT#a-1", "META")]
    row.pop("listing"), row.pop("listed_at")
    assert _using() == []

    adaptive_learning_repo.update_assignment("a-1", {"status": "started"})

    assert _using() == ["a-1"]


def test_a_refused_change_leaves_the_assignment_listed(table) -> None:
    _assign()

    adaptive_learning_repo.update_assignment("a-1", {"status": "archived"}, expected_status="started")

    assert _using() == ["a-1"]


def test_an_assignment_without_a_lesson_is_in_no_list(table) -> None:
    _assign(lesson_id=None)

    assert "listing" not in table.rows[("ASSIGNMENT#a-1", "META")]

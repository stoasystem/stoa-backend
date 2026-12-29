"""The dashboard, the learning profile and the learning memory walk a student's index once.

Each went through all of the student's `GSI-StudentId` partition once per kind
of row, one read after another. `student_history.read_beside` walks it once.
These tests hold the two halves of that: how much is read, and that the answer
is, for every student here, the one the owners' own reads give - which is what
`student_history.for_student` still makes.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta
from typing import Any

import boto3
import pytest
import time_machine
from boto3.dynamodb.conditions import ConditionExpressionBuilder
from botocore.exceptions import ClientError
from moto import mock_aws

from fakes import student_index_rows
from fakes.dynamodb import DEFAULT_INDEXES, FakeTable
from fakes.published_curriculum import curriculum_rows
from stoa.db import table as db_table
from stoa.db.repositories import asked_knowledge_repo, question_repo
from stoa.services import (
    adaptive_learning_service,
    curriculum_cache,
    help_requests,
    learning_session,
    student_history,
)
from test_curriculum_reads import PARENT, READ_AT, SMALL, STUDENT, _client

NOW = datetime.fromisoformat(READ_AT)
PAGES = {
    "summary": ("parent", f"/parents/me/children/{STUDENT}/summary"),
    "profile": ("parent", f"/parents/me/children/{STUDENT}/learning-profile"),
    "own_profile": ("student", f"/students/{STUDENT}/learning-profile"),
    "progress": ("parent", f"/adaptive/parents/me/children/{STUDENT}/progress"),
    "own_memory": ("student", "/adaptive/students/me/memory"),
}
#: The learning memory also walks the index for the assignments, which it wants whole (#834).
WALKS = {"progress": 2, "own_memory": 2}

#: Every shape of history the walk could answer differently.
STUDENTS: dict[str, dict[str, int]] = {
    "every kind of row": {"questions": 40, "asked": 30},
    "nothing at all": {"attempts": 0, "sessions": 0, "others": 0},
    "practice only": {"sessions": 0},
    "conversations only": {"attempts": 0, "sessions": 60},
    "more than 500 questions": {"questions": 640, "sessions": 5, "attempts": 5},
    "more than 500 named": {"asked": 640, "sessions": 5, "attempts": 5},
}


class Table(FakeTable):
    """The shared double, recording which partition each query page read, and failing on demand."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.partitions: list[str] = []
        self.walks: Counter[str] = Counter()
        self.failing = ""

    def query(self, **kwargs: Any) -> dict[str, Any]:
        built = ConditionExpressionBuilder().build_expression(kwargs["KeyConditionExpression"], True)
        partition = f"{kwargs.get('IndexName', '')}:{next(iter(built.attribute_value_placeholders.values()))}"
        with self.lock:
            self.partitions.append(partition)
            if "ExclusiveStartKey" not in kwargs:
                self.walks[partition] += 1
        if self.failing and self.failing in partition:
            raise ClientError({"Error": {"Code": "ThrottlingException", "Message": "slow"}}, "Query")
        return super().query(**kwargs)


CURRICULUM = curriculum_rows(SMALL)
LESSONS = [row for row in CURRICULUM if str(row["SK"]).startswith("LESSON#")]


def _rows(**student: int) -> list[dict[str, Any]]:
    return [
        *CURRICULUM,
        {
            "PK": f"USER#{STUDENT}",
            "SK": "PROFILE",
            "user_id": STUDENT,
            "role": "student",
            "account_status": "active",
        },
        *student_index_rows.reports(PARENT, STUDENT),
        *student_index_rows.rows(STUDENT, LESSONS, now=NOW, **student),
    ]


def _table(rows: list[dict[str, Any]], **kwargs: Any) -> Table:
    table = Table(**kwargs)
    table.seed(*rows)
    db_table.install(table)
    curriculum_cache.forget()
    return table


@pytest.fixture(autouse=True)
def _frozen():
    with time_machine.travel(READ_AT, tick=False):
        yield
    curriculum_cache.forget()


def _ask(page: str) -> tuple[int, Any]:
    who, path = PAGES[page]
    response = _client(who).get(path)
    return response.status_code, response.json() if response.status_code == 200 else response.text


def _by_the_owners_reads(monkeypatch: pytest.MonkeyPatch, page: str) -> tuple[int, Any]:
    """The page as it is without the walk: every owner makes its own read."""
    with monkeypatch.context() as patched:
        patched.setattr(
            student_history,
            "read_beside",
            lambda evidence: student_history.for_student(evidence.student_id),
        )
        return _ask(page)


@pytest.mark.parametrize("page", PAGES)
def test_a_page_reads_each_partition_of_the_student_once(page: str) -> None:
    table = _table(_rows(questions=20, asked=20), page_item_cap=100)

    assert _ask(page)[0] == 200

    walks = WALKS.get(page, 1)
    assert table.walks[f"GSI-StudentId:{STUDENT}"] == walks
    assert table.walks[f":ATTEMPTS#{STUDENT}"] == 1
    assert table.walks[f":PROGRESS#{STUDENT}"] == 1
    # More than one page of the index, and none of them twice in one walk.
    on_index = sum(1 for row in table.rows.values() if "student_id" in row and "created_at" in row)
    pages = -(-(on_index - 1) // 100)
    assert table.partitions.count(f"GSI-StudentId:{STUDENT}") == walks * pages
    assert pages > 1


@pytest.mark.parametrize("page_item_cap", [None, 37], ids=["whole pages", "short pages"])
@pytest.mark.parametrize("student", STUDENTS)
def test_the_answer_is_the_one_the_owners_reads_give(
    monkeypatch: pytest.MonkeyPatch, student: str, page_item_cap: int | None
) -> None:
    _table(_rows(**STUDENTS[student]), page_item_cap=page_item_cap)

    for page in PAGES:
        status, answer = _ask(page)
        assert status == 200
        assert (status, answer) == _by_the_owners_reads(monkeypatch, page), page
        assert "Geheime Frage" not in str(answer)


@pytest.mark.parametrize("page_rows", [500, 10], ids=["same pages", "pages of the walk shorter"])
@pytest.mark.parametrize(
    "student",
    [
        {"asked": 40, "questions": 40, "others": 600, "sessions": 40},
        {"asked": 40, "questions": 40, "others": 150, "sessions": 10},
        {"others": 700, "sessions": 2},
        {"asked": 800},
    ],
    ids=["past every budget", "past the questions' only", "few sessions far back", "many named"],
)
def test_past_an_owner_s_page_budget_the_owner_s_answer_stands(
    monkeypatch: pytest.MonkeyPatch, student: dict[str, int], page_rows: int
) -> None:
    """The questions stop after ten pages, the other two after 25; so does the walk's answer."""
    _table(_rows(attempts=20, **student), page_item_cap=20)
    if page_rows != 500:
        # Only the reads of 1 MB pages are compared here: the questions' pages are the walk's.
        monkeypatch.setattr(student_history, "PAGE_ROWS", page_rows)
    walked = student_history.StudentHistory(STUDENT, student_history._walk(STUDENT))
    own = student_history.for_student(STUDENT)

    def keys(rows: list[dict[str, Any]]) -> list[tuple[str, str]]:
        return [(row["PK"], row["SK"]) for row in rows]

    if page_rows == 500:
        assert keys(walked.questions()) == keys(own.questions())
    assert keys(walked.asked()) == keys(own.asked())
    assert keys(walked.newest_sessions(5)) == keys(own.newest_sessions(5))
    assert walked.help_requests().keys() == own.help_requests().keys()
    for days in (7, 90):
        week = walked.sessions_between(NOW - timedelta(days=days), NOW)
        assert week.answers == own.sessions_between(NOW - timedelta(days=days), NOW).answers


def test_a_walk_that_does_not_end_answers_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    _table(_rows(questions=10, asked=10), page_item_cap=20)
    expected = {page: _ask(page) for page in PAGES}
    monkeypatch.setattr(student_history, "WALK_PAGE_BUDGET", 2)

    assert student_history._walk(STUDENT) is None
    assert {page: _ask(page) for page in PAGES} == expected


@pytest.mark.parametrize("failing", ["GSI-StudentId", "ATTEMPTS#", "PROGRESS#", "PRACTICE", "GSI-ParentId"])
@pytest.mark.parametrize("page", PAGES)
def test_a_read_that_fails_fails_the_page_as_it_did(
    monkeypatch: pytest.MonkeyPatch, page: str, failing: str
) -> None:
    table = _table(_rows(questions=5))
    table.failing = failing

    answered = _ask(page)
    curriculum_cache.forget()

    assert answered == _by_the_owners_reads(monkeypatch, page)
    # Only the dashboard reads the weekly reports.
    assert answered[0] == (200 if failing == "GSI-ParentId" and page != "summary" else 500)


def _preview() -> dict[str, Any]:
    return adaptive_learning_service.preview_assignment_automation_batch(
        student_id=STUDENT, policy={}, user={"sub": "teacher-1", "role": "teacher"}
    )


@pytest.mark.parametrize("student", STUDENTS)
def test_the_teacher_s_preview_walks_the_index_once_per_whole_kind(
    monkeypatch: pytest.MonkeyPatch, student: str
) -> None:
    """The history, and the assignments and the drafts, which it wants whole (#834)."""
    table = _table(_rows(**STUDENTS[student]))

    preview = _preview()

    assert table.walks[f"GSI-StudentId:{STUDENT}"] == 3
    monkeypatch.setattr(
        student_history,
        "read_beside",
        lambda evidence: student_history.for_student(evidence.student_id),
    )
    assert preview == _preview()


@pytest.mark.parametrize("failing", ["GSI-StudentId", "ATTEMPTS#", "PROGRESS#", "PRACTICE"])
def test_a_read_that_fails_fails_the_preview(failing: str) -> None:
    _table(_rows(questions=5)).failing = failing

    with pytest.raises(ClientError):
        _preview()


def test_a_failed_walk_is_not_read_again() -> None:
    table = _table(_rows())
    table.failing = "GSI-StudentId"

    assert _ask("summary")[0] == 500
    assert table.partitions.count(f"GSI-StudentId:{STUDENT}") == 1


def _moto_table(rows: list[dict[str, Any]]) -> Any:
    client = boto3.client("dynamodb", region_name="eu-central-2")
    names = {"PK", "SK"} | {name for index in DEFAULT_INDEXES.values() for name in index if name}
    client.create_table(
        TableName="stoa-test",
        BillingMode="PAY_PER_REQUEST",
        KeySchema=[
            {"AttributeName": "PK", "KeyType": "HASH"},
            {"AttributeName": "SK", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": name, "AttributeType": "S"} for name in sorted(names)
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": name,
                "KeySchema": [
                    {"AttributeName": attribute, "KeyType": kind}
                    for attribute, kind in zip(index, ("HASH", "RANGE"), strict=True)
                    if attribute
                ],
                "Projection": {"ProjectionType": "ALL"},
            }
            for name, index in DEFAULT_INDEXES.items()
        ],
    )
    table = boto3.resource("dynamodb", region_name="eu-central-2").Table("stoa-test")
    with table.batch_writer() as batch:
        for row in rows:
            batch.put_item(Item=row)
    return table


def test_the_fields_the_walk_carries_are_enough(monkeypatch: pytest.MonkeyPatch) -> None:
    """The double hands back whole rows; moto applies the projection and the filter."""
    with mock_aws():
        db_table.install(_moto_table(_rows(questions=40, asked=30, attempts=80)))
        curriculum_cache.forget()

        walk = student_history._walk(STUDENT)
        assert walk is not None
        carried = walk.rows()
        assert carried
        assert not any("content" in row or "prompt" in row or "title" in row for row in carried)
        assert not any("answer" in (row.get("structured") or ()) for row in carried)
        assert not any(row["PK"].startswith("ATTEMPTS#") for row in carried)
        assert {row.get("role") for row in carried} == {None, "assistant"}
        for page in PAGES:
            answered = _ask(page)
            assert answered[0] == 200
            assert answered == _by_the_owners_reads(monkeypatch, page), page


def test_the_questions_pages_are_the_walk_s() -> None:
    """What makes the walk's first ten pages the questions' ten: the same `Limit`."""
    table = _table(_rows())
    question_repo.list_questions_by_student(STUDENT, limit=student_history.QUESTION_LIMIT)
    student_history._walk(STUDENT)

    limits = [request["Limit"] for operation, request in table.requests if operation == "query"]
    assert limits == [500, 500]
    # The other bounds the walk's answers are held to.
    assert student_history.WALK_PAGE_BUDGET <= help_requests._SCAN_PAGE_LIMIT
    assert asked_knowledge_repo.READ_PAGE_BUDGET <= student_history.WALK_PAGE_BUDGET
    assert learning_session.STUDENT_LIST_PAGE_BUDGET <= student_history.WALK_PAGE_BUDGET

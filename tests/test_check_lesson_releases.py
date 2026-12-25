"""The read-only comparison run before `lesson_release` is deployed (#786)."""

from __future__ import annotations

import json
from copy import deepcopy
from types import SimpleNamespace
from typing import Any

import boto3
import pytest

from fakes.dynamodb import FakeTable
from test_curriculum_publish_projection import (
    LESSON_ID,
    OPERATOR,
    _approved,
    _exercise,
    _payload,
    _publish,
    install_seeded_table,
)

from scripts import check_lesson_releases as releases
from stoa.db import table as db_table
from stoa.db.repositories import practice_repo
from stoa.services import curriculum_ops_service

Q1, Q2 = f"{LESSON_ID}-q01", f"{LESSON_ID}-q02"
LESSON_KEY = ("PRACTICE", f"LESSON#{LESSON_ID}")
ROW_1 = ("PRACTICE", f"CHALLENGE#{LESSON_ID}#{Q1}")
LOOKUP_1 = (practice_repo.CHALLENGE_POINTER_PK, f"CHALLENGE#{Q1}")
POINTER = (f"CURRICULUM_POINTER#{LESSON_ID}", "META")


@pytest.fixture
def table(monkeypatch: pytest.MonkeyPatch) -> FakeTable:
    return install_seeded_table(monkeypatch)


@pytest.fixture
def live(table: FakeTable) -> str:
    return _publish(_payload(_exercise(1), _exercise(2)))


def _found(table: FakeTable) -> dict[str, int]:
    return dict(releases.check(table).counts)


def test_whole_releases_and_the_seed_show_no_difference_and_nothing_is_written(
    table: FakeTable, capsys: pytest.CaptureFixture[str]
) -> None:
    first = _publish(_payload(_exercise(1), _exercise(2)))
    second = _publish(_payload(_exercise(1, "4/4"), _exercise(3)), expected=first)
    curriculum_ops_service.rollback(
        LESSON_ID, first, OPERATOR, expected_published_version_id=second, reason="back"
    )
    _approved(_payload(_exercise(5)))
    table.page_item_cap = 7
    before = deepcopy(table.rows)

    assert releases.run(table) == 0

    out = capsys.readouterr().out
    assert "Lessons with a live version: 1, with 2 exercises" in out
    assert "Differences: 0" in out and "[READ ONLY]" in out
    assert table.rows == before

    curriculum_ops_service.withdraw(
        LESSON_ID, OPERATOR, expected_published_version_id=first, reason="gone"
    )
    assert _found(table) == {}


def test_rows_never_written_are_found(table: FakeTable, live: str) -> None:
    del table.rows[LESSON_KEY], table.rows[ROW_1], table.rows[LOOKUP_1]
    assert _found(table) == {"lesson row missing": 1, "exercise rows missing": 1}


def test_rows_of_the_version_before_are_found(table: FakeTable, live: str) -> None:
    second = _approved(_payload(_exercise(1, "4/4")))
    table.rows[POINTER]["published_version_id"] = second

    report = releases.check(table)

    assert dict(report.counts) == {"other version": 1, "extra exercise rows": 1}
    assert any(live in line and Q1 in line for line in report.findings)
    assert any(line.startswith("extra exercise rows") and Q2 in line for line in report.findings)


def test_a_lesson_half_taken_offline_is_found(table: FakeTable, live: str) -> None:
    pointer = table.rows[POINTER]
    pointer["withdrawn_version_id"] = pointer.pop("published_version_id")
    del pointer["manifest_id"], table.rows[ROW_1]

    report = releases.check(table)

    assert dict(report.counts) == {"offline but readable": 1, "lookup without a row": 1}
    assert f"2 rows left, was {live}" in report.text()


def test_rows_of_a_release_without_any_pointer_are_found(table: FakeTable, live: str) -> None:
    del table.rows[POINTER]
    assert _found(table) == {"offline but readable": 1}


def test_a_wrong_lookup_a_missing_version_and_an_unfinished_release_are_found(
    table: FakeTable, live: str
) -> None:
    table.rows[LOOKUP_1]["target_sk"] = next(
        key[1] for key in table.rows if key[0] == "PRACTICE" and key[1].startswith("CHALLENGE#br")
    )
    table.rows[POINTER]["unfinished_release"] = "manifest_1"
    assert _found(table) == {"lookup wrong": 1, "release unfinished": 1}

    del table.rows[(f"CURRICULUM_VERSION#{LESSON_ID}", f"VERSION#{live}")]
    assert _found(table) == {"version missing": 1, "release unfinished": 1}


def test_the_report_names_no_content(table: FakeTable, live: str) -> None:
    del table.rows[LESSON_KEY]
    text = releases.check(table).text()
    assert "Berechne" not in text and "Brüche addieren" not in text


def test_a_lookup_left_behind_by_a_cut_off_second_release_is_found(
    table: FakeTable, live: str
) -> None:
    """The row was written again under another manifest, its lookup was not."""
    row = {**table.rows[ROW_1], "manifest_id": "manifest_2"}
    table.rows[ROW_1] = practice_repo.version_challenge(row)
    assert practice_repo.get_challenge(Q1) is None

    assert _found(table) == {"lookup wrong": 1}


def test_a_real_table_is_read_on_the_session_it_was_opened_with(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in ("AWS_PROFILE", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.delenv(name, raising=False)
    session = boto3.Session("verified", "secret", region_name="eu-central-2")
    resource = session.resource("dynamodb")
    calls: list[tuple[str, dict[str, Any]]] = []

    def answer(params: dict[str, Any], model: Any, context: Any, **_: Any) -> Any:
        body = json.loads(params["body"])
        calls.append((model.name, body))
        parsed: dict[str, Any] = {"ResponseMetadata": {"HTTPStatusCode": 200}, "Items": []}
        if model.name == "BatchGetItem":
            parsed["Responses"] = {}
        elif body.get("IndexName"):
            parsed["Items"] = [{"PK": {"S": "CURRICULUM_POINTER#l1"}}]
        return SimpleNamespace(status_code=200), parsed

    def no_default(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("read on the default credentials")

    monkeypatch.setattr(db_table, "_resource", no_default)
    resource.meta.client.meta.events.register("before-call.dynamodb", answer)

    report = releases.check(*releases.tables(resource, "stoa-main"))

    assert report.total == 0
    assert [name for name, _ in calls] == ["Query"] * 4 + ["BatchGetItem"]
    assert "CURRICULUM_POINTER#l1" in json.dumps(calls[-1][1])

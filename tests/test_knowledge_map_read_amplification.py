"""Card 133: what the student home page costs in DynamoDB round trips.

`GET /practice/knowledge-map/stars` read the whole `PRACTICE` partition - four
paged queries, two thousand lessons in production - on every request, though
the curriculum is the same for every student. It is kept per container now
(`curriculum_cache`) and asked after with one `GetItem` of the catalog stamp.

The counts are pinned exactly, in both directions, as in
`test_admin_user_list_read_amplification.py`.
"""

from __future__ import annotations

from typing import Any

import pytest
from fakes.dynamodb import FakeTable

from stoa.db import table as db_table
from stoa.db.repositories import practice_repo
from stoa.services import curriculum_cache, curriculum_snapshot_store
from test_curriculum_publish_projection import (
    LESSON_ID,
    _exercise,
    _payload,
    _publish,
    install_seeded_table,
)
from test_curriculum_reads import SMALL, STUDENT, _client, _get, _table

#: The profile, read by the authorization dependency and by the reader's locale.
PROFILE_READS = 2
#: Subjects, topics, units and lessons.
CURRICULUM_QUERIES = 4
#: Progress, the answer rollups (`ATTEMPTS#`, `SK begins_with ROLLUP#`, card 135),
#: star quiz outcomes and the cards' due times: one query each, side by side.
STUDENT_QUERIES = 4
#: A student without the rollup marker: the answers are read whole as well, one
#: more query of `ATTEMPTS#`. This student has no answers, so the rollups agree
#: and the marker is written: the fence read and one transaction.
UNMARKED_STUDENT_QUERIES = STUDENT_QUERIES + 1
MARKER_FENCE_READS = 1
MARKER_WRITES = 1
STAMP_READS = 1


def _partition(condition: Any) -> str | None:
    expression = condition.get_expression()
    if expression["operator"] == "=" and getattr(expression["values"][0], "name", "") == "PK":
        return str(expression["values"][1])
    for value in expression["values"]:
        if hasattr(value, "get_expression"):
            found = _partition(value)
            if found:
                return found
    return None


def _round_trips(table: Any, ask: Any) -> tuple[dict[str, int], list[str]]:
    """What one request asked the table: calls by operation, and the partitions queried."""
    table.calls.clear()
    table.requests.clear()
    ask()
    queried = [
        _partition(request["KeyConditionExpression"])
        for operation, request in table.requests
        if operation == "query"
    ]
    return dict(table.calls), [str(pk) for pk in queried]


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    now = [1000.0]
    monkeypatch.setattr(curriculum_cache, "_clock", lambda: now[0])
    return now


def _stars(lesson: dict[str, Any]) -> Any:
    return lambda: _get("stars_around", lesson)


def test_stars_read_the_curriculum_once_and_then_only_the_stamp(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    table, lesson = _table(monkeypatch, SMALL)

    cold, cold_queried = _round_trips(table, _stars(lesson))
    warm, warm_queried = _round_trips(table, _stars(lesson))

    assert cold == {
        "get_item": PROFILE_READS + STAMP_READS + MARKER_FENCE_READS,
        "query": CURRICULUM_QUERIES + UNMARKED_STUDENT_QUERIES,
        "transact_write_items": MARKER_WRITES,
    }
    assert cold_queried.count("PRACTICE") == CURRICULUM_QUERIES
    assert cold_queried.count("ATTEMPTS#student-1") == 2
    assert warm == {"get_item": PROFILE_READS + STAMP_READS, "query": STUDENT_QUERIES}
    assert "PRACTICE" not in warm_queried
    assert sorted(warm_queried) == sorted(
        f"{prefix}#student-1" for prefix in ("PROGRESS", "ATTEMPTS", "QUIZ", "REVIEW")
    )
    rollups, dues = (
        next(
            request
            for operation, request in table.requests
            if operation == "query" and _partition(request["KeyConditionExpression"]) == pk
        )
        for pk in ("ATTEMPTS#student-1", "REVIEW#student-1")
    )
    assert "ROLLUP#" in str(rollups["KeyConditionExpression"].get_expression()["values"][1].get_expression()["values"][1])
    assert rollups["ConsistentRead"] is True
    assert sorted(dues["ExpressionAttributeNames"].values()) == ["PK", "SK", "due_at", "lesson_id"]


def test_the_answer_is_the_same_from_the_kept_curriculum(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    _table_, lesson = _table(monkeypatch, SMALL)
    assert _get("stars_around", lesson) == _get("stars_around", lesson)
    assert _get("catalog", lesson) == _get("catalog", lesson)


def _retitle(table: Any, lesson: dict[str, Any], title: str) -> None:
    row = dict(table.rows[("PRACTICE", f"LESSON#{lesson['lesson_id']}")])
    row["title"] = title
    table.seed(row)


def _title(lesson: dict[str, Any]) -> str:
    catalog = _get("catalog", lesson)
    return next(item["title"] for item in catalog["lessons"] if item["id"] == lesson["lesson_id"])


def test_a_new_stamp_is_read_on_the_next_request(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    """What a publish writes: the next request reads the curriculum again."""
    table, lesson = _table(monkeypatch, SMALL)
    table.seed({**curriculum_cache.STAMP_KEY, "stamp": "v1"})
    _get("catalog", lesson)
    _retitle(table, lesson, "Neu veröffentlicht")

    held, held_queried = _round_trips(table, lambda: _title(lesson))
    assert "PRACTICE" not in held_queried
    assert _title(lesson) != "Neu veröffentlicht"

    table.seed({**curriculum_cache.STAMP_KEY, "stamp": "v2"})
    _calls, queried = _round_trips(table, lambda: _title(lesson))
    assert queried.count("PRACTICE") == CURRICULUM_QUERIES
    assert _title(lesson) == "Neu veröffentlicht"


def test_nothing_is_kept_past_its_ttl(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    """A writer that writes no stamp is seen once the TTL has passed."""
    table, lesson = _table(monkeypatch, SMALL)
    _get("catalog", lesson)
    _retitle(table, lesson, "Ohne Stempel")

    clock[0] += curriculum_cache.UNSTAMPED_TTL - 1
    assert _title(lesson) != "Ohne Stempel"
    clock[0] += 1
    assert _title(lesson) == "Ohne Stempel"


def test_under_a_stamp_the_stored_copy_bounds_a_writer_without_one(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    """#669: past `STAMPED_TTL` a container takes the stored copy again, not the
    partition; a writer that writes no stamp is seen once that copy is `MAX_AGE` old."""
    wall = [1_800_000_000.0]
    monkeypatch.setattr(curriculum_cache, "_wall", lambda: wall[0])
    table, lesson = _table(monkeypatch, SMALL)
    table.seed({**curriculum_cache.STAMP_KEY, "stamp": "v1"})
    _get("catalog", lesson)
    _retitle(table, lesson, "Ohne Stempel")

    clock[0] += curriculum_cache.STAMPED_TTL
    _calls, queried = _round_trips(table, lambda: _title(lesson))
    assert "PRACTICE" not in queried
    assert _title(lesson) != "Ohne Stempel"

    clock[0] += curriculum_cache.STAMPED_TTL
    wall[0] += curriculum_snapshot_store.MAX_AGE
    assert _title(lesson) == "Ohne Stempel"


def test_a_preview_reader_always_reads_the_table(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    table, lesson = _table(monkeypatch, SMALL)
    _get("catalog", lesson)

    def preview() -> None:
        response = _client("teacher").get("/practice/curriculum/catalog?includePreview=true")
        assert response.status_code == 200, response.text

    # Its exercise counts also read every lesson's challenges, as before.
    rounds = [_round_trips(table, preview)[1].count("PRACTICE") for _ in range(2)]
    assert rounds[0] == rounds[1] > CURRICULUM_QUERIES


def test_a_kept_catalog_cannot_be_changed_by_its_reader(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    from stoa.services import curriculum_service

    _table(monkeypatch, SMALL)
    first = curriculum_service.list_catalog(locale="de")
    first["lessons"][0]["title"] = "verändert"
    first["units"].clear()
    second = curriculum_service.list_catalog(locale="de")
    assert second["lessons"][0]["title"] != "verändert"
    assert second["units"]


def test_lessons_without_an_index_are_read_with_the_curriculum_and_kept(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    """A lesson row written before the exercise index: its challenges once, not per request."""
    table, lesson = _table(monkeypatch, SMALL)
    unindexed = [
        row
        for (pk, sk), row in table.rows.items()
        if pk == "PRACTICE" and sk.startswith("LESSON#") and row.get("unit_id") == lesson["unit_id"]
    ]
    assert unindexed
    for row in unindexed:
        table.seed({key: value for key, value in row.items() if key != "exercise_index"})

    def challenge_queries() -> int:
        return sum(
            1
            for operation, request in table.requests
            if operation == "query"
            and "CHALLENGE#" in str(request["KeyConditionExpression"].get_expression()["values"][1].get_expression()["values"][1])
        )

    _round_trips(table, _stars(lesson))
    assert challenge_queries() == len(unindexed)
    _round_trips(table, _stars(lesson))
    assert challenge_queries() == 0


def test_a_read_side_by_side_is_metered_for_its_request() -> None:
    from stoa.db import read_metering

    with read_metering.measuring() as meter:
        seen = curriculum_cache.run_all([read_metering._meter.get for _ in range(4)])
    assert seen == [meter] * 4


def test_a_worker_reads_a_table_of_its_own_never_the_shared_resource(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The boto3 resource is not thread safe: a worker never touches the request's."""
    import threading

    import boto3

    from stoa.db import table as db_table
    from stoa.db.repositories import practice_repo

    shared = boto3.session.Session(
        aws_access_key_id="test", aws_secret_access_key="test", region_name="eu-central-2"
    ).resource("dynamodb").Table("stoa-main")
    monkeypatch.setattr(shared.meta.client, "query", _refuse_the_shared_resource)
    db_table.install(shared)
    own = FakeTable()
    own.seed(
        {"PK": "PROGRESS#student-1", "SK": "LESSON#a", "order": 2},
        {"PK": "ATTEMPTS#student-1", "SK": "ATTEMPT#a"},
    )
    built: list[tuple[str, str]] = []

    def new_worker_table(name: str) -> FakeTable:
        built.append((name, threading.current_thread().name))
        return own

    monkeypatch.setattr(db_table, "_new_worker_table", new_worker_table)
    monkeypatch.setattr(db_table, "_worker_tables", threading.local())

    assert curriculum_cache.thread_table() is None
    _here, first, second = curriculum_cache.run_all(
        [
            lambda: None,
            lambda: curriculum_cache.with_table(practice_repo.get_progress, "student-1"),
            lambda: curriculum_cache.with_table(practice_repo.list_attempts, "student-1"),
        ]
    )

    assert [row["SK"] for row in first] == ["LESSON#a"]
    assert [row["SK"] for row in second] == ["ATTEMPT#a"]
    assert built and all(name == "stoa-main" for name, _thread in built)
    assert all(thread != threading.main_thread().name for _name, thread in built)
    assert own.calls["query"] >= 2


def _refuse_the_shared_resource(**_request: Any) -> Any:
    raise AssertionError("a worker read through the shared resource")


def _published_table(monkeypatch: pytest.MonkeyPatch) -> Any:
    table = install_seeded_table(monkeypatch)
    table.seed(
        {
            "PK": "USER#student-1",
            "SK": "PROFILE",
            "user_id": "student-1",
            "role": "student",
            "account_status": "active",
            "grade": "Grade 6",
        }
    )
    return table


def _practice_set_ids() -> list[str]:
    response = _client("student").get(
        "/practice/knowledge-map/stars", params={"subjectId": "math", "around": "brueche-brueche-kuerzen-addieren-und-subtrahieren"}
    )
    assert response.status_code == 200, response.text
    focus = next(star for star in response.json()["stars"] if star["unitId"] == "brueche-brueche-kuerzen-addieren-und-subtrahieren")
    return [item["lessonId"] for item in focus["practiceSets"]]


def test_a_published_lesson_is_seen_at_once_by_every_container(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    """The clock stands still: only the stamp the publish writes can show the lesson."""
    table = _published_table(monkeypatch)
    assert LESSON_ID not in _practice_set_ids()
    other_container = curriculum_cache._kept

    _publish(_payload(_exercise(1)))

    stamp = table.get_item(Key=dict(curriculum_cache.STAMP_KEY))["Item"]
    assert stamp["entity_type"] == curriculum_cache.STAMP_ENTITY
    monkeypatch.setattr(curriculum_cache, "_kept", other_container)
    assert LESSON_ID in _practice_set_ids()


def test_a_publish_stands_when_its_stamp_cannot_be_written(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    table = _published_table(monkeypatch)
    real_put = db_table.put

    def refuse_the_stamp(**request: Any) -> Any:
        if request["Item"]["PK"] == curriculum_cache.STAMP_KEY["PK"]:
            raise db_table.TableUnavailable("stamp")
        return real_put(**request)

    monkeypatch.setattr(curriculum_cache.db_table, "put", refuse_the_stamp)

    _publish(_payload(_exercise(1)))

    assert "Item" not in table.get_item(Key=dict(curriculum_cache.STAMP_KEY))
    assert table.get_item(Key={"PK": "PRACTICE", "SK": f"LESSON#{LESSON_ID}"}).get("Item")
    assert LESSON_ID in _practice_set_ids()


#: The whole sky (`MAP_PARTITIONS`): the stars' reads and the study days and
#: lightings (`ACTIVITY#`), one query each, side by side.
SKELETON_QUERIES = STUDENT_QUERIES + 1


def test_the_skeleton_reads_every_stars_gap_evidence_in_the_same_queries(
    monkeypatch: pytest.MonkeyPatch, clock: list[float]
) -> None:
    """Wrong answers and lost star quizzes on many stars cost no query of their own (#762).

    They come out of the answer rollups and the star quiz outcomes the sky
    already reads, so the count does not grow with the stars that carry them.
    """
    table, _lesson = _table(monkeypatch, SMALL)
    retired = {
        row["unit_id"]
        for row in table.rows.values()
        if str(row.get("SK", "")).startswith("UNIT#") and row.get("rollout_state") == "archived"
    }
    lessons = sorted(
        (
            row
            for row in table.rows.values()
            if str(row.get("SK", "")).startswith("LESSON#")
            and row.get("unit_id")
            and row["unit_id"] not in retired
        ),
        key=lambda row: str(row["lesson_id"]),
    )
    by_unit = {str(row["unit_id"]): row for row in lessons}
    gaps = sorted(by_unit)[:6]
    assert len(gaps) == 6
    for index, unit_id in enumerate(gaps):
        practice_repo.put_attempt(
            STUDENT,
            f"wrong-{index}",
            "x",
            False,
            lesson_id=str(by_unit[unit_id]["lesson_id"]),
            unit_id=unit_id,
        )
        practice_repo.put_star_quiz_loss(
            STUDENT, unit_id=unit_id, quiz_id=f"q{index}", lost_at="2026-12-01T10:00:00+00:00"
        )

    def skeleton() -> Any:
        return _get("star_map_skeleton", _lesson)

    _round_trips(table, skeleton)  # marks the rollups and opens the lighting ledger
    calls, queried = _round_trips(table, skeleton)
    sky = skeleton()

    assert calls == {"get_item": PROFILE_READS + STAMP_READS, "query": SKELETON_QUERIES}
    assert sorted(queried) == sorted(
        f"{prefix}#{STUDENT}" for prefix in ("PROGRESS", "ATTEMPTS", "ACTIVITY", "QUIZ", "REVIEW")
    )
    stars = {star["unitId"]: star for star in sky["stars"]}
    assert {unit_id: stars[unit_id]["wrongAnswers"] for unit_id in gaps} == dict.fromkeys(gaps, 1)
    assert all(stars[unit_id]["starQuizLost"] for unit_id in gaps)
    assert sum(star["wrongAnswers"] for star in sky["stars"]) == len(gaps)

"""Several reads at once, and nothing about it for the caller to get wrong (#820).

The real boto3 table is used here, answered just before it would send: what these
tests are about - which session, which table, which thread - is what a double hides.
"""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import boto3
import pytest
from boto3.dynamodb.conditions import Key
from botocore.awsrequest import AWSResponse
from fakes.dynamodb import FakeTable

from stoa import aws, config
from stoa.db import read_metering
from stoa.db import table as db_table

READS = 5
ROUNDS = 4
REQUESTS = 4


class _Raw:
    def __init__(self, body: bytes) -> None:
        self._body = body

    def stream(self, **_kwargs: Any) -> list[bytes]:
        return [self._body]


@pytest.fixture
def sessions(monkeypatch: pytest.MonkeyPatch) -> list[boto3.Session]:
    """Every boto3 session made; each answers a read with the key it asked for."""
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    made: list[boto3.Session] = []
    real = boto3.Session

    def answer(request: Any, **_kwargs: Any) -> AWSResponse:
        asked = json.loads(request.body)
        if "RequestItems" in asked:
            [(name, wanted)] = asked["RequestItems"].items()
            body: dict[str, Any] = {"Responses": {name: wanted["Keys"]}}
        else:
            [key] = asked["ExpressionAttributeValues"].values()
            body = {
                "Items": [{"PK": key, "SK": {"S": asked["TableName"]}}],
                "ConsumedCapacity": {"TableName": "t", "CapacityUnits": 2.0},
            }
        return AWSResponse(request.url, 200, {}, _Raw(json.dumps(body).encode()))

    def session(*args: Any, **kwargs: Any) -> boto3.Session:
        built = real(*args, **kwargs)
        built.events.register("before-send.dynamodb.*", answer)
        made.append(built)
        return built

    monkeypatch.setattr(boto3, "Session", session)
    monkeypatch.setattr(boto3.session, "Session", session)
    db_table.install(None)
    return made


def _together(read: Callable[[int], Any]) -> list[Any]:
    """`READS` reads that are all under way before any of them goes on.

    One at a time: several at once could each hold some of the reading threads
    while waiting for the rest.
    """
    started = threading.Barrier(READS, timeout=10)

    def one(index: int) -> Any:
        started.wait()
        return read(index)

    return db_table.side_by_side([lambda index=index: one(index) for index in range(READS)])


def _query(index: int) -> tuple[object, Any]:
    target: Any = db_table.table()
    return target, target.query(KeyConditionExpression=Key("PK").eq(f"P#{index}"))["Items"][0]


def test_reads_at_once_share_one_session_and_no_table(sessions) -> None:
    results = _together(_query)

    assert [row["PK"] for _table, row in results] == [f"P#{index}" for index in range(READS)]
    assert len(sessions) == 1
    clients = {id(table.meta.client) for table, _row in results}
    assert len({id(table) for table, _row in results}) == len(clients) == READS
    assert results[0][0] is db_table.table()


def test_a_reading_thread_keeps_its_table_for_the_next_read(sessions) -> None:
    built: list[object] = []
    new_resource = db_table._new_resource

    def counted() -> Any:
        built.append(None)
        return new_resource()

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(db_table, "_new_resource", counted)
        for _ in range(ROUNDS):
            _together(_query)

    # Threads that kept nothing would build one each, every round.
    assert len(built) <= db_table.READING_THREADS + 1 < ROUNDS * (READS - 1)
    assert len(sessions) == 1


def test_the_gateways_own_reads_use_the_threads_table_too(sessions) -> None:
    def read(index: int) -> tuple[Any, Any]:
        condition = Key("PK").eq(f"P#{index}")
        [row] = db_table.rows("query", KeyConditionExpression=condition)
        [found] = db_table.get_many([{"PK": f"P#{index}", "SK": "S"}])
        return row["PK"], found

    used: list[tuple[int, int]] = []
    resource = db_table._resource

    def seen() -> Any:
        found = resource()
        used.append((threading.get_ident(), id(found)))
        return found

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(db_table, "_resource", seen)
        results = _together(read)

    assert results == [(f"P#{index}", (f"P#{index}", "S")) for index in range(READS)]
    assert len({thread for thread, _ in used}) == len({found for _, found in used}) == READS


def test_an_installed_real_table_is_read_by_name_on_each_thread(sessions) -> None:
    installed = aws.from_session(
        lambda session: session.resource("dynamodb", region_name="eu-central-2").Table("other")
    )
    db_table.install(installed)

    results = _together(_query)

    assert [row["SK"] for _table, row in results] == ["other"] * READS
    assert [table is installed for table, _row in results] == [True] + [False] * (READS - 1)


def test_a_double_is_shared_as_it_is() -> None:
    double = FakeTable()
    db_table.install(double)

    assert _together(lambda _index: db_table.table()) == [double] * READS


def test_a_failed_read_is_handed_back_in_its_place() -> None:
    broken = ValueError("one of them")

    def read(index: int) -> int:
        if index in (0, 3):
            raise broken
        return index

    assert _together(read) == [broken, 1, 2, broken, 4]


def test_reads_inside_a_reading_thread_run_there_one_after_another() -> None:
    def nested(_index: int) -> list[int]:
        return db_table.side_by_side([threading.get_ident for _ in range(3)])

    here, *others = _together(nested)

    assert len(set(here)) > 1
    assert all(len(set(threads)) == 1 for threads in others)


def test_what_is_read_beside_a_request_is_metered_for_it(sessions) -> None:
    config.install(config.settings().model_copy(update={"dynamodb_read_metering": True}))

    with read_metering.measuring() as meter:
        _together(_query)

    assert (meter.calls("Query"), meter.units("Query")) == (READS, READS * 2.0)


def test_requests_that_read_first_at_the_same_moment_share_the_threads(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pools: list[ThreadPoolExecutor] = []

    def slow_to_build(*args: Any, **kwargs: Any) -> ThreadPoolExecutor:
        time.sleep(0.02)
        pools.append(ThreadPoolExecutor(*args, **kwargs))
        return pools[-1]

    # The requests wait for each other, their reads for nothing: together they are
    # more than the reading threads.
    arrived = threading.Barrier(REQUESTS, timeout=10)

    def request() -> list[Any]:
        arrived.wait()
        return db_table.side_by_side([lambda index=index: index for index in range(READS)])

    monkeypatch.setattr(db_table, "ThreadPoolExecutor", slow_to_build)
    with ThreadPoolExecutor(max_workers=REQUESTS) as requests:
        reads = [requests.submit(request) for _ in range(REQUESTS)]
        assert [read.result() for read in reads] == [list(range(READS))] * REQUESTS

    assert len(pools) == 1

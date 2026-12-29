"""Card 002 gap #10: the open analytics write path is charged and bounded.

`/analytics/events` is reachable without a token by design. What was missing is a
price: any caller could put unbounded rows of unbounded size into the single table,
and the only thing that separated one caller from another was a `sessionId` the
caller minted.
"""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import pytest
import time_machine
from fastapi import FastAPI
from fastapi.testclient import TestClient

from dynamodb_expression_assertions import assert_expression_placeholders_closed

from stoa.db import table as db_table
from stoa import config
from stoa.observability import analytics_store
from stoa.routers import analytics


NOW = datetime(2026, 9, 20, 12, 0, 30, tzinfo=UTC)


class _AnalyticsTable:
    """Counter-honest table double: ADD accumulates, and the expression is checked."""

    def __init__(self, *, update_fails: bool = False) -> None:
        self.counters: dict[tuple[str, str], int] = {}
        self.puts: list[dict[str, Any]] = []
        self.update_calls: list[dict[str, Any]] = []
        self.update_fails = update_fails

    def update_item(self, **kwargs: Any) -> dict[str, Any]:
        self.update_calls.append(kwargs)
        assert_expression_placeholders_closed({"Update": kwargs})
        if self.update_fails:
            raise RuntimeError("counter unavailable")
        key = (kwargs["Key"]["PK"], kwargs["Key"]["SK"])
        increment = int(kwargs["ExpressionAttributeValues"][":one"])
        self.counters[key] = self.counters.get(key, 0) + increment
        return {"Attributes": {"count": Decimal(self.counters[key])}}

    def put_item(self, *, Item: dict[str, Any]) -> dict[str, Any]:
        self.puts.append(Item)
        return {}


class _StubRequest:
    """The two attributes the source derivation is allowed to look at."""

    def __init__(self, peer: str, headers: dict[str, str] | None = None) -> None:
        self.client = type("_Peer", (), {"host": peer})()
        self.headers = headers or {}


class _StatsTable:
    """The statistics table (card 134): where an admitted event's row goes."""

    def __init__(self) -> None:
        self.puts: list[dict[str, Any]] = []

    def put_item(self, *, Item: dict[str, Any], **_kwargs: Any) -> dict[str, Any]:
        self.puts.append(Item)
        return {}

    def update_item(self, **_kwargs: Any) -> dict[str, Any]:
        return {}


@pytest.fixture(autouse=True)
def _one_minute() -> Any:
    """Every request of a test falls in one counting window.

    The limit counts per whole minute, so by the real clock a test that posts
    several times is let through whenever the minute turns between two posts.
    """
    with time_machine.travel(NOW, tick=False):
        yield


@pytest.fixture(autouse=True)
def stats() -> Any:
    fake = _StatsTable()
    analytics_store.install(fake)
    yield fake
    analytics_store.install(None)


@pytest.fixture
def table(monkeypatch: pytest.MonkeyPatch) -> _AnalyticsTable:
    fake = _AnalyticsTable()
    db_table.install(fake)
    return fake


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
    return TestClient(app)


def _event(**overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "name": "user_login",
        "payload": {"durationMs": 412, "ok": True},
        "path": "/login",
        "sessionId": "5f1d1c1e-0b2a-4a1f-8f6e-2b0c9d7e4a31",
        "createdAt": "2026-09-20T12:00:30.000Z",
    }
    body.update(overrides)
    return body


def _counter_keys(table: _AnalyticsTable) -> set[str]:
    return {key[0] for key in table.counters}


def _tuned(**overrides: Any) -> Any:
    return config.settings().model_copy(update=overrides)


# ---------------------------------------------------------------------------
# The route still answers what it always answered
# ---------------------------------------------------------------------------


def test_未认证的调用仍然被接受并写一行(table: _AnalyticsTable, stats: _StatsTable) -> None:
    response = _client().post("/analytics/events", json=_event())

    assert response.status_code == 202, response.text
    assert response.json() == {"status": "accepted"}
    assert table.puts == []
    assert len(stats.puts) == 1
    assert stats.puts[0]["name"] == "user_login"
    assert stats.puts[0]["sid"] == "5f1d1c1e-0b2a-4a1f-8f6e-2b0c9d7e4a31"


# ---------------------------------------------------------------------------
# Negative control: the shipped default must not stand in normal usage's way
# ---------------------------------------------------------------------------


def test_出厂额度放行一整个窗口的正常用量(table: _AnalyticsTable) -> None:
    """One source may spend its whole configured window allowance without a refusal.

    A limit that refuses ordinary traffic is not a limit, it is an outage; the 39
    `trackEvent` call sites in the web client share one source address behind a
    school's NAT, so the allowance has to hold the aggregate, not one browser.
    """
    request = _StubRequest("198.51.100.7")

    for _ in range(config.settings().analytics_ingest_max_events_per_window):
        analytics.admit_analytics_event(request, now=NOW, table=table)

    assert sum(table.counters.values()) == config.settings().analytics_ingest_max_events_per_window

    with pytest.raises(Exception) as refusal:
        analytics.admit_analytics_event(request, now=NOW, table=table)
    assert getattr(refusal.value, "status_code", None) == 429


# ---------------------------------------------------------------------------
# The bucket is the observed source, not anything the caller chose
# ---------------------------------------------------------------------------


def test_分桶按网关观测到的地址_换sessionId换不来新额度(
    table: _AnalyticsTable, stats: _StatsTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    config.install(_tuned(analytics_ingest_max_events_per_window=2))
    client = _client()

    statuses = [
        client.post("/analytics/events", json=_event(sessionId=f"session-{index}")).status_code
        for index in range(3)
    ]

    assert statuses == [202, 202, 429]
    assert len(_counter_keys(table)) == 1
    assert len(stats.puts) == 2


def test_不同来源地址各自计数(table: _AnalyticsTable) -> None:
    analytics.admit_analytics_event(_StubRequest("198.51.100.7"), now=NOW, table=table)
    analytics.admit_analytics_event(_StubRequest("203.0.113.9"), now=NOW, table=table)

    assert len(_counter_keys(table)) == 2
    assert set(table.counters.values()) == {1}


def test_窗口滚过之后重新放行(
    table: _AnalyticsTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    config.install(_tuned(analytics_ingest_max_events_per_window=1))
    request = _StubRequest("198.51.100.7")
    later = datetime.fromtimestamp(
        NOW.timestamp() + config.settings().analytics_ingest_window_seconds, tz=UTC
    )

    analytics.admit_analytics_event(request, now=NOW, table=table)
    with pytest.raises(Exception):
        analytics.admit_analytics_event(request, now=NOW, table=table)
    analytics.admit_analytics_event(request, now=later, table=table)

    assert len(table.counters) == 2


# ---------------------------------------------------------------------------
# Refusal costs the caller the same, and is charged before the row is written
# ---------------------------------------------------------------------------


def test_超额时拒绝且不写事件行(
    table: _AnalyticsTable, stats: _StatsTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    config.install(_tuned(analytics_ingest_max_events_per_window=1))
    client = _client()

    assert client.post("/analytics/events", json=_event()).status_code == 202
    refused = client.post("/analytics/events", json=_event())

    assert refused.status_code == 429
    assert refused.json()["detail"]["code"] == "analytics_ingest_rate_limited"
    assert refused.headers["retry-after"] == str(config.settings().analytics_ingest_window_seconds)
    assert len(stats.puts) == 1


def test_计数器写不进去时拒绝而不是放行(stats: _StatsTable, monkeypatch: pytest.MonkeyPatch) -> None:
    broken = _AnalyticsTable(update_fails=True)
    db_table.install(broken)

    response = _client().post("/analytics/events", json=_event())

    assert response.status_code == 429
    assert broken.puts == []
    assert stats.puts == []


# ---------------------------------------------------------------------------
# One request cannot become one very large row
# ---------------------------------------------------------------------------


def test_白名单里的载荷原样存下(table: _AnalyticsTable, stats: _StatsTable) -> None:
    _client().post(
        "/analytics/events",
        json=_event(name="checkout_started", payload={"plan": "free", "mode": "hosted"}),
    )

    assert stats.puts[0]["props"] == {"plan": "free", "mode": "hosted"}


def test_嵌套结构与超长字符串与白名单外字段都被挡在行外(
    table: _AnalyticsTable, stats: _StatsTable
) -> None:
    payload: dict[str, Any] = {
        "nested": {"a": 1},
        "listed": [1, 2, 3],
        "plan": "x" * 500,
        "mode": {"a": 1},
    }
    payload.update({f"key{index}": index for index in range(50)})

    _client().post("/analytics/events", json=_event(name="checkout_started", payload=payload))

    assert stats.puts[0]["props"] == {"plan": "x" * 64}


def test_浮点数仍然转成Decimal(table: _AnalyticsTable, stats: _StatsTable) -> None:
    _client().post(
        "/analytics/events",
        json=_event(name="login_authenticated", payload={"msSinceSubmit": 0.1}),
    )

    assert stats.puts[0]["props"]["msSinceSubmit"] == Decimal("0.1")


# ---------------------------------------------------------------------------
# The counter write itself
# ---------------------------------------------------------------------------


def test_计数写的是带TTL的固定窗口行(table: _AnalyticsTable) -> None:
    analytics.admit_analytics_event(_StubRequest("198.51.100.7"), now=NOW, table=table)

    call = table.update_calls[0]
    window = int(NOW.timestamp()) - int(NOW.timestamp()) % config.settings().analytics_ingest_window_seconds
    assert call["Key"]["PK"].startswith("SOURCEWINDOW#ANALYTICS-EVENTS#")
    assert call["Key"]["SK"] == f"WINDOW#{window}"
    assert call["ExpressionAttributeValues"][":expires"] == (
        window + 2 * config.settings().analytics_ingest_window_seconds
    )
    assert call["ReturnValues"] == "UPDATED_NEW"

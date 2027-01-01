"""An agent links and unlinks a parent and a student through an operator call."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from test_operator_calls import (
    _assert_no_secrets,
    _audit_rows,
    _business_rows_added,
    _call,
    _rows,
    _seed_account,
)

from stoa.db.repositories import parent_link_repo
from stoa.operator_calls import catalog
from stoa.services import current_relationship, usage_period


REASON = "Linked to the wrong child."
PAIR = {"parentAccountNumber": "p26-0001", "studentAccountNumber": "S26-0001"}


def _in(days: int) -> str:
    return (usage_period.zurich_today(None) + timedelta(days=days)).isoformat()


def _link(*, dry: bool, **fields) -> dict:
    return _call("link_parent_student", {**PAIR, "dryRun": dry, **fields})


def _unlink(*, dry: bool, **fields) -> dict:
    return _call("unlink_parent_student", {**PAIR, "reason": REASON, "dryRun": dry, **fields})


def _current() -> bool:
    return current_relationship.judge("parent-1", "student-1").is_current


def _events(table) -> list[dict]:
    return [row for (pk, _), row in table.rows.items() if pk == "SECURITY_AUDIT#student-1"]


@pytest.fixture
def family(fake_table):
    """A parent with a period, and a student with none of its own; not linked."""
    _seed_account(fake_table, "parent-1", "parent", "P26-0001", usage_period_ends_at=_in(30))
    _seed_account(fake_table, "student-1", "student", "S26-0001")
    return fake_table


def test_only_ending_a_link_is_destructive() -> None:
    assert catalog.OPERATIONS_BY_NAME["link_parent_student"].destructive is False
    assert catalog.OPERATIONS_BY_NAME["unlink_parent_student"].destructive is True


def test_a_dry_run_link_shows_the_period_it_lends_and_writes_nothing(family) -> None:
    before = _rows(family)
    answer = _link(dry=True)
    period = answer["result"]["studentUsagePeriod"]

    assert period["before"]["state"] == "none"
    assert period["after"] == {
        "endsOn": _in(30),
        "state": "active",
        "paidBy": "parent",
        "parentId": "parent-1",
    }
    assert period["changes"] is True
    assert not _business_rows_added(family, before)
    assert not _current()
    _assert_no_secrets(answer, family)


def test_a_real_link_is_current_and_names_the_operator(family) -> None:
    rehearsed = _link(dry=True)["result"]["studentUsagePeriod"]["after"]
    result = _link(dry=False)["result"]

    assert _current()
    account = _call("get_account", {"accountNumber": "S26-0001"})["result"]
    assert account["usagePeriod"]["effective"] == rehearsed
    row = parent_link_repo.get_parent_side_link("parent-1", "student-1")
    assert row["created_by"] == catalog.OPERATOR_ACTOR_ID
    assert row["link_updated_at"] == result["linkVersion"]
    (event,) = _events(family)
    assert (event["event_type"], event["actor_id"]) == (
        "parent_link_assigned",
        catalog.OPERATOR_ACTOR_ID,
    )


@pytest.mark.parametrize("dry", [True, False])
def test_what_is_stored_refuses_a_link_in_both_runs(family, link_rows, dry) -> None:
    link_rows.link("parent-1", "student-1")
    assert _link(dry=dry)["error"]["code"] == "link_already_active"

    fresh = datetime.now(UTC).isoformat()
    link_rows.link("parent-1", "student-1", status="pending", stamp=fresh)
    assert _link(dry=dry)["error"]["code"] == "link_request_pending"

    link_rows.link("parent-1", "student-1", student_side_status="rejected")
    assert _link(dry=dry)["error"]["code"] == "link_already_exists"


@pytest.mark.parametrize("dry", [True, False])
def test_an_account_not_activated_is_refused(fake_table, dry) -> None:
    _seed_account(fake_table, "parent-1", "parent", "P26-0001", account_status="invited")
    _seed_account(fake_table, "student-1", "student", "S26-0001")
    before = _rows(fake_table)
    error = _link(dry=dry)["error"]
    assert error["code"] == "account_state_invalid"
    assert "P26-0001 is invited" in error["message"]
    assert not _business_rows_added(fake_table, before)


def test_an_account_being_deleted_is_refused_in_the_dry_run_too(family) -> None:
    family.rows[("USER#student-1", "ACCOUNT_FENCE")]["status"] = "deleting"
    assert _link(dry=True)["error"]["code"] == "account_state_invalid"


def test_swapped_and_unknown_numbers_are_refused(family) -> None:
    swapped = _link(dry=True, parentAccountNumber="S26-0001", studentAccountNumber="P26-0001")
    assert swapped["error"]["code"] == "account_role_mismatch"
    unknown = _link(dry=True, studentAccountNumber="S26-9999")
    assert unknown["error"]["code"] == "account_not_found"


def test_a_dry_run_unlink_shows_the_access_lost_and_writes_nothing(family, link_rows) -> None:
    link_rows.link("parent-1", "student-1")
    before = _rows(family)
    result = _unlink(dry=True)["result"]
    assert result["studentUsagePeriod"]["before"]["state"] == "active"
    assert result["studentUsagePeriod"]["after"]["state"] == "none"
    assert result["linkVersion"]
    assert not _business_rows_added(family, before)
    assert _current()


def test_a_real_unlink_needs_the_version_and_then_links_again(family, link_rows) -> None:
    link_rows.link("parent-1", "student-1")
    assert _unlink(dry=False)["error"]["code"] == "expected_link_version_required"
    stale = _unlink(dry=False, expectedLinkVersion="2026-01-01T00:00:00+00:00")
    assert stale["error"]["code"] == "link_revoke_conflict"
    assert _current()

    version = _unlink(dry=True)["result"]["linkVersion"]
    assert _unlink(dry=False, expectedLinkVersion=version)["ok"]
    assert not _current()
    (event,) = _events(family)
    assert (event["event_type"], event["reason_code"]) == ("parent_link_revoked", REASON)
    assert _audit_rows(family)[-1]["action"] == "unlink_parent_student"

    assert _unlink(dry=True)["error"]["code"] == "link_not_open"
    assert _link(dry=False)["ok"]
    assert _current()


def test_a_suspended_parent_or_a_half_open_link_can_still_be_closed(family, link_rows) -> None:
    family.rows[("USER#parent-1", "PROFILE")]["account_status"] = "suspended"
    link_rows.link("parent-1", "student-1", student_side_status="rejected")
    version = _unlink(dry=True)["result"]["linkVersion"]
    assert _unlink(dry=False, expectedLinkVersion=version)["ok"]
    assert current_relationship.open_link("parent-1", "student-1") is None

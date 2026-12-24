"""Nothing in `src/stoa` scans the table unless it is listed here with its reason (#805).

A scan reads the whole table, whatever it is looking for: it gets slower with
every row anyone writes, and one that has a page budget fails outright once the
table outgrows it. Archiving a lesson was days from that when #805 found it.
Read by key, or give the rows a list on GSI-Listing (`stoa.db.listing_index`).

This finds `x.scan(...)`, a call handed the word "scan" (`db_table.pages("scan")`,
`rows`, a module's own `_page`), and every call, in the same module, of a private
helper that does either. A listed function that no longer scans fails as stale.

Reasons:
- job: a scheduled job whose work is to look at every row.
- one_off: a backfill or its check, run by an operator; no request calls it.
- until_backfilled: runs only while the list's backfill marker is missing.
- billing: payments are frozen; convert these before they reopen.
- one_page: a request reads a single bounded page of the table, never all of it.
- no_scan: a helper that can scan, whose callers here only query.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "stoa"

type Function = ast.FunctionDef | ast.AsyncFunctionDef

REVIEWED: dict[str, str] = {
    "db/repositories/curriculum_analytics_repo.py::_scan_rows": "until_backfilled",
    "db/repositories/curriculum_analytics_repo.py::list_metrics": "until_backfilled",
    "db/repositories/moderation_repo.py::list_cases": "until_backfilled",
    "db/repositories/report_repo.py::_list_reports_for_admin_scan": "until_backfilled",
    "db/repositories/report_repo.py::list_recovery_jobs": "until_backfilled",
    "db/repositories/report_repo.py::list_reports_for_admin": "until_backfilled",
    "services/security_audit_retention.py::due_events": "until_backfilled",
    "db/repositories/notification_repo.py::list_all_events": "one_off",
    "db/repositories/notification_repo.py::list_all_push_tokens": "one_off",
    "services/help_requests.py::list_all": "one_off",
    "services/owner_registry_sweep.py::scan_pages": "job",
    "db/repositories/report_repo.py::_scan": "one_page",
    "db/repositories/report_repo.py::_scan_support_handoff_delivery_summaries": "one_page",
    "db/repositories/report_repo.py::list_support_handoff_delivery_summaries": "one_page",
    "db/repositories/question_repo.py::_pages": "no_scan",
    "db/repositories/question_repo.py::list_by_student": "no_scan",
    "services/subscription_service.py::_find_parent_id_for_provider_object": "billing",
    "services/subscription_service.py::_handle_verified_provider_event": "billing",
    "services/subscription_service.py::_last_observed_provider_event": "billing",
    "services/subscription_service.py::_list_requests": "billing",
    "services/subscription_service.py::_subscription_scan": "billing",
    "services/subscription_service.py::_webhook_readiness": "billing",
    "services/subscription_service.py::get_provider_readiness": "billing",
    "services/subscription_service.py::list_admin_billing": "billing",
    "services/subscription_service.py::list_admin_requests": "billing",
    "services/subscription_service.py::list_parent_requests": "billing",
    "services/subscription_service.py::process_signed_billing_event": "billing",
}


def _called(node: ast.Call) -> str:
    return node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")


def _hands_over_scan(node: ast.Call) -> bool:
    given = [*node.args, *(keyword.value for keyword in node.keywords)]
    options = [
        option
        for value in given
        for option in ([value.body, value.orelse] if isinstance(value, ast.IfExp) else [value])
    ]
    return any(isinstance(option, ast.Constant) and option.value == "scan" for option in options)


def _calls(function: Function) -> Iterator[ast.Call]:
    return (node for node in ast.walk(function) if isinstance(node, ast.Call))


def scanning(source: str) -> set[str]:
    """The functions of one module that scan, themselves or through its private helpers."""
    functions = [
        node
        for node in ast.walk(ast.parse(source))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    found = {
        function.name
        for function in functions
        if any(
            (isinstance(call.func, ast.Attribute) and call.func.attr == "scan")
            or _hands_over_scan(call)
            for call in _calls(function)
        )
    }
    while True:
        helpers = {name for name in found if name.startswith("_")}
        more = {
            function.name
            for function in functions
            if any(_called(call) in helpers for call in _calls(function))
        }
        if more <= found:
            return found
        found |= more


def test_every_scan_is_reviewed() -> None:
    found = {
        f"{path.relative_to(SOURCE).as_posix()}::{name}"
        for path in sorted(SOURCE.rglob("*.py"))
        for name in scanning(path.read_text(encoding="utf-8"))
    }

    assert found - set(REVIEWED) == set(), "a new table scan: read by key or list the rows"
    assert set(REVIEWED) - found == set(), "no longer scans: take it off the list"


def test_the_gate_sees_each_way_to_scan() -> None:
    source = """
def direct(table): return table.scan()
def pages(): return db_table.pages("scan", table=t)
def keyword(): return read_all(how="scan")
def either(read): return db_table.pages("query" if read else "scan")
def _helper(): return db_table.rows("scan")
def _middle(): return _helper()
def through(): return _middle()
def query(read): return db_table.pages("query", table=t) if read == "scan" else None
"""
    assert scanning(source) == {
        "direct", "pages", "keyword", "either", "_helper", "_middle", "through"
    }

"""Nothing in `src/stoa` scans the table unless it is listed here with its reason (#805).

A scan reads the whole table, whatever it is looking for: it gets slower with
every row anyone writes, and one that has a page budget fails outright once the
table outgrows it. Archiving a lesson was days from that when #805 found it.
Read by key, or give the rows a list on GSI-Listing (`stoa.db.listing_index`).

This finds any mention of a `.scan` attribute or of the exact word "scan" as a
value (an argument, a default, a variable), in a function or at module level, and
every function that calls, in the same module, a private helper with one. The
table gateway itself is left out. A listed function that no longer scans fails as
stale. Entries are by function: a second scan inside a listed one is not seen.

Reasons:
- job: a scheduled job whose work is to look at every row.
- one_off: a backfill or its check, run by an operator; nothing in `src/stoa` may name it.
- until_backfilled: runs only while the list's backfill marker is missing.
- billing: payments are frozen; convert these before they reopen.
- no_caller: nothing calls it, so nothing in `src/stoa` may name it.
- no_scan: a helper that can scan, whose callers here only query.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "stoa"

# Where every read passes through, and where what it read is counted.
GATEWAY = {"db/table.py", "db/read_metering.py"}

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
    "db/repositories/report_repo.py::_scan": "no_caller",
    "db/repositories/report_repo.py::_scan_support_handoff_delivery_summaries": "no_caller",
    "db/repositories/report_repo.py::list_support_handoff_delivery_summaries": "no_caller",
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


def _mentions_scan(node: ast.AST) -> bool:
    if isinstance(node, ast.Attribute):
        return node.attr == "scan"
    return isinstance(node, ast.Constant) and node.value == "scan"


def _without_types(tree: ast.Module) -> ast.Module:
    """The module without its annotations: `Literal["query", "scan"]` reads nothing."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node.returns = None
        elif isinstance(node, ast.arg):
            node.annotation = None
    return tree


def _outside_functions(tree: ast.AST) -> Iterator[ast.AST]:
    for child in ast.iter_child_nodes(tree):
        if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield child
            yield from _outside_functions(child)


def _calls(function: Function) -> Iterator[ast.Call]:
    return (node for node in ast.walk(function) if isinstance(node, ast.Call))


def scanning(source: str) -> set[str]:
    """The functions of one module that scan, themselves or through its private helpers."""
    tree = _without_types(ast.parse(source))
    functions = [
        node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    found = {
        function.name for function in functions if any(map(_mentions_scan, ast.walk(function)))
    }
    if any(map(_mentions_scan, _outside_functions(tree))):
        found.add("<module>")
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
        if path.relative_to(SOURCE).as_posix() not in GATEWAY
        for name in scanning(path.read_text(encoding="utf-8"))
    }

    assert found - set(REVIEWED) == set(), "a new table scan: read by key or list the rows"
    assert set(REVIEWED) - found == set(), "no longer scans: take it off the list"


def test_a_scan_no_request_may_make_is_named_nowhere() -> None:
    unused = {
        entry.split("::")[1]
        for entry, reason in REVIEWED.items()
        if reason in {"one_off", "no_caller"} and not entry.split("::")[1].startswith("_")
    }
    named = {
        f"{path.relative_to(SOURCE).as_posix()}: {name}"
        for path in SOURCE.rglob("*.py")
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
        for name in [
            node.id if isinstance(node, ast.Name)
            else node.attr if isinstance(node, ast.Attribute)
            else node.name if isinstance(node, ast.alias)
            else ""
        ]
        if name in unused
    }

    assert named == set(), "reviewed as called by nothing here"


def test_the_gate_sees_each_way_to_scan() -> None:
    source = """
def direct(table): return table.scan()
def pages(): return db_table.pages("scan", table=t)
def keyword(): return read_all(how="scan")
def either(read): return db_table.pages("query" if read else "scan")
def variable(indexed):
    read = "query" if indexed else "scan"
    return db_table.rows(read)
def default(read="scan"): return db_table.rows(read)
def bound(table): return partial(table.scan)
def splat(): return db_table.rows(**{"read": "scan"})
def _helper(): return db_table.rows("scan")
def _middle(): return _helper()
def through(): return _middle()
def query(read: Literal["query", "scan"]) -> Literal["scan"]: return db_table.pages("query")
"""
    assert scanning(source) == {
        "direct", "pages", "keyword", "either", "variable", "default", "bound", "splat",
        "_helper", "_middle", "through",
    }
    assert scanning('ROWS = db_table.rows("scan")') == {"<module>"}
    assert scanning('class A:\n    read = lambda self: db_table.rows("scan")') == {"<module>"}

import pytest

from stoa.services import help_requests, teacher_dispatch_service
from fakes.dynamodb import FakeTable, as_stored as _as_stored


QUESTION = _as_stored({
    "question_id": "question-1",
    "student_id": "student-1",
    "subject": "math",
    "status": "escalated",
    "version": 1,
})


TEACHERS = _as_stored([
    {
        "user_id": "teacher-low-load",
        "dispatch_seen_at": "2026-06-15T10:04:00+00:00",
        "role": "teacher",
        "account_status": "active",
        "version": 7,
        "account_fence_generation": 3,
        "subjects": ["math"],
        "dispatch_availability": "available",
        "active_session_count": 0,
        "max_active_sessions": 2,
        "recent_sla_bucket": "within_target",
        "last_dispatched_at": "2026-06-15T08:00:00+00:00",
    },
    {
        "user_id": "teacher-busy",
        "dispatch_seen_at": "2026-06-15T10:04:00+00:00",
        "role": "teacher",
        "account_status": "active",
        "version": 8,
        "account_fence_generation": 4,
        "subjects": ["math"],
        "dispatch_availability": "available",
        "active_session_count": 2,
        "max_active_sessions": 2,
    },
    {
        "user_id": "teacher-german",
        "dispatch_seen_at": "2026-06-15T10:04:00+00:00",
        "role": "teacher",
        "account_status": "active",
        "version": 9,
        "account_fence_generation": 5,
        "subjects": ["german"],
        "dispatch_availability": "available",
        "active_session_count": 0,
        "max_active_sessions": 2,
    },
    {
        "user_id": "teacher-paused",
        "dispatch_seen_at": "2026-06-15T10:04:00+00:00",
        "role": "teacher",
        "account_status": "active",
        "version": 10,
        "account_fence_generation": 6,
        "subjects": ["math"],
        "dispatch_availability": "paused",
    },
])


def test_dispatch_planner_ranks_eligible_and_explains_refusals():
    plan = teacher_dispatch_service.plan_dispatch(
        QUESTION,
        TEACHERS,
        now="2026-06-15T10:05:00+00:00",
    )

    assert plan["status"] == "ready"
    assert plan["selected"][0]["teacherId"] == "teacher-low-load"
    refusals = {item["teacherId"]: item["refusalCode"] for item in plan["refused"]}
    assert refusals["teacher-busy"] == "max_active_sessions"
    assert refusals["teacher-german"] == "subject_mismatch"
    assert refusals["teacher-paused"] == "not_available"


@pytest.mark.parametrize("subject", [None, "", "Alchemy"])
def test_a_request_with_no_subject_taught_goes_to_any_teacher_with_one(subject):
    """#729: asked from the star map's home, a request names no subject; it is
    offered to every teacher who teaches some subject, not refused by all."""
    question = {**QUESTION, "subject": subject}
    no_capability = {**TEACHERS[0], "user_id": "teacher-no-subject", "subjects": []}

    plan = teacher_dispatch_service.plan_dispatch(
        question,
        [*TEACHERS, no_capability],
        now="2026-06-15T10:05:00+00:00",
    )

    assert plan["status"] == "ready"
    assert {item["teacherId"] for item in plan["selected"]} == {"teacher-low-load", "teacher-german"}
    refusals = {item["teacherId"]: item["refusalCode"] for item in plan["refused"]}
    assert "subject_mismatch" not in refusals.values()
    assert refusals["teacher-no-subject"] == "missing_subject_capability"


def test_a_request_for_a_subject_still_goes_only_to_its_teachers():
    """A stored subject spelling is read as its canonical id."""
    plan = teacher_dispatch_service.plan_dispatch(
        {**QUESTION, "subject": "Deutsch"},
        TEACHERS,
        now="2026-06-15T10:05:00+00:00",
    )

    assert [item["teacherId"] for item in plan["selected"]] == ["teacher-german"]
    refusals = {item["teacherId"]: item["refusalCode"] for item in plan["refused"]}
    assert refusals["teacher-low-load"] == "subject_mismatch"


def test_dispatch_planner_rejects_inactive_deleting_and_implicit_availability():
    profiles = [
        {
            **TEACHERS[0],
            "user_id": "teacher-inactive",
            "account_status": "inactive",
        },
        {
            **TEACHERS[0],
            "user_id": "teacher-deleting",
            "account_status": "deletion_pending",
        },
        {
            key: value
            for key, value in {
                **TEACHERS[0],
                "user_id": "teacher-missing-availability",
            }.items()
            if key != "dispatch_availability"
        },
    ]

    plan = teacher_dispatch_service.plan_dispatch(QUESTION, profiles)

    assert plan["selected"] == []
    refusals = {item["teacherId"]: item["refusalCode"] for item in plan["refused"]}
    assert refusals["teacher-inactive"] == "inactive_account"
    assert refusals["teacher-deleting"] == "inactive_account"
    assert refusals["teacher-missing-availability"] == "not_available"


def _scans_since(table: FakeTable, already_seen: int) -> list[dict]:
    """The scan requests of one walk, so two walks are not read as one."""
    return [call for name, call in table.requests if name == "scan"][already_seen:]


def _help_row(conversation_id: str, **overrides: object) -> dict:
    return {
        "PK": f"CONV#{conversation_id}",
        "SK": "HELP",
        "entity_type": "help_request",
        "conversation_id": conversation_id,
        "escalation_request_id": conversation_id,
        "student_id": "student-1",
        "subject": "math",
        "escalation_status": "pending",
        "escalated_at": "2026-06-15T10:00:00+00:00",
        "version": 1,
        **overrides,
    }


def _help_request_walk(*rows: dict) -> tuple[list[dict], list[dict]]:
    """Every help request on a table whose pages hold one row each, and its scans."""
    table = FakeTable(page_item_cap=1)
    table.seed(*rows)
    found = help_requests.list_all(table=table)
    return found, _scans_since(table, 0)


def test_the_help_request_scan_continues_after_a_sparse_filtered_page():
    """A page whose rows the filter all drops must not end the walk.

    `Limit` counts rows read, so the first page here is one unrelated row and no
    match at all - the shape that made `/admin/users` answer an empty list forever.
    The teachers are no longer found by a scan at all (#609,
    `test_teacher_online_dispatch.py`).
    """
    # The conversation row sorts before its help request and is filtered out.
    requests, request_scans = _help_request_walk(
        {"PK": "CONV#conv-1", "SK": "CONV", "entity_type": "conversation"},
        _help_row("conv-1"),
    )

    assert [item["conversation_id"] for item in requests] == ["conv-1"]
    assert len(request_scans) > 1, "a filtered-empty page has to be followed, not accepted"
    assert all("ExclusiveStartKey" in call for call in request_scans[1:])


def test_the_help_request_scan_continues_after_a_business_rejected_page():
    """A page whose rows pass the filter but fail the business rule, likewise.

    The rejected row below matches `entity_type = help_request` exactly, so only
    the business rule can turn it down - which is the branch this test is about.
    """
    # A deletion tombstone left in a request's place is no request.
    requests, request_scans = _help_request_walk(
        _help_row("conv-0-rejected", status="deleted", owner_deletion_generation=2),
        _help_row("conv-eligible"),
    )

    assert [item["conversation_id"] for item in requests] == ["conv-eligible"]
    assert len(request_scans) > 1
    assert all("ExclusiveStartKey" in call for call in request_scans[1:])

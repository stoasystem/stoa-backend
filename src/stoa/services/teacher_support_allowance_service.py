"""Exact-once teacher-support case admission under Zurich-week scopes."""

from __future__ import annotations

import logging

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum
import hashlib
import struct
from typing import Any
from uuid import uuid4

from stoa.db import table as db_table
from stoa.db.repositories import (
    parent_link_repo,
    security_audit_repo,
    user_repo,
    weekly_counter,
)
from stoa.models.allowance import TeacherSupportScope, ZurichWeek
from stoa.models.billing import BillingPlanId
from stoa.services.account_errors import AccountErrorCode, AccountViolation
from stoa.services import allowance_service, paid_entitlement_service


ADMISSION_SCHEMA_VERSION = "teacher_support_admission.v1"
COUNTER_SCHEMA_VERSION = "teacher_support_counter.v1"
_CASE_KINDS = frozenset({"question", "conversation"})

# How a teacher helps, as the student chose it (#480). Each way is its own
# weekly figure and its own counter (#482): spending one never uses the other.
# The same words as `help_requests.MODES`, which imports this module.
TEXT = "text"
CLASSROOM = "classroom"
MODES = (TEXT, CLASSROOM)

# Where a student's teacher-support allowance comes from.
#
# `paid_grant` is a parent's purchase, which is the only source this service had.
# Payments are frozen and STOA assigns accounts rather than selling them, so no
# grant can be created and the feature was unreachable for every student on the
# platform - the refusal even told them to go and buy it.
SUPPORT_SOURCE_PAID_GRANT = "paid_grant"
SUPPORT_SOURCE_ASSIGNED = "assigned"

# What an assigned student gets each Zurich week when nobody has said otherwise:
# text answers, and online classrooms beside them.
ASSIGNED_WEEKLY_TEACHER_SUPPORT_CASES = 7
ASSIGNED_WEEKLY_CLASSROOM_CASES = 2

# Where an administrator's raised figure is kept, one row per student.
ASSIGNED_ALLOWANCE_SK = "TEACHER_SUPPORT_ALLOWANCE"
ASSIGNED_ALLOWANCE_SCHEMA_VERSION = "teacher_support_assigned_allowance.v1"
# A ceiling on what can be stored, so a bad write cannot become an open budget.
ASSIGNED_WEEKLY_CASES_MAXIMUM = 200

type AdmissionOperation = dict[str, Any]
type PersistCase = Callable[[tuple[AdmissionOperation, ...]], bool]
# An admission also hands over the accounts whose fences must hold beside the
# beneficiary's - the granting parent's - for the caller to write behind
# (`db_table.fenced(..., also=fences)`), since only it sends the transaction.
type PersistAdmission = Callable[
    [tuple[AdmissionOperation, ...], Mapping[str, int]], bool
]


class TeacherSupportAdmissionDisposition(StrEnum):
    ADMITTED = "admitted"
    REPLAYED = "replayed"
    PLAN_DENIED = "plan_denied"
    LIMIT_EXCEEDED = "limit_exceeded"
    IDEMPOTENCY_CONFLICT = "idempotency_conflict"
    RETRYABLE = "retryable"


@dataclass(frozen=True, slots=True)
class TeacherSupportCaseAdmission:
    support_case_id: str
    support_scope_id: str
    beneficiary_id: str
    plan_id: BillingPlanId
    week_identity: str
    window_start: datetime
    window_end: datetime
    post_admission_count: int
    limit: int
    admitted_at: datetime


@dataclass(frozen=True, slots=True)
class TeacherSupportAdmissionResult:
    disposition: TeacherSupportAdmissionDisposition
    admission: TeacherSupportCaseAdmission | None = None


class TeacherSupportRefundDisposition(StrEnum):
    REFUNDED = "refunded"
    ALREADY_REFUNDED = "already_refunded"
    NOT_ADMITTED = "not_admitted"
    IDEMPOTENCY_CONFLICT = "idempotency_conflict"
    RETRYABLE = "retryable"


@dataclass(frozen=True, slots=True)
class TeacherSupportRefundResult:
    disposition: TeacherSupportRefundDisposition
    # The Zurich week the case belongs to, when there is one: a refund goes
    # back there, which is the current week only if the week has not turned.
    week_identity: str | None = None


def current_week_identity(observed_at: datetime | None = None) -> str:
    """The Zurich week a case spent at ``observed_at`` would be counted in."""
    return weekly_counter.zurich_week(_aware(observed_at, "observed_at")).identity


@dataclass(frozen=True, slots=True)
class _ResolvedScope:
    beneficiary_id: str
    parent_id: str
    plan_id: BillingPlanId
    plan_version: int
    allowance_version: int
    grant_version: int
    subscription_id_digest: str
    grant_id: str
    support_scope: TeacherSupportScope
    # The counter of `mode`: the text one is the scope's own id, as it was
    # before there were two ways, so a week under way keeps its row.
    support_scope_id: str
    # The weekly figure of `mode`.
    limit: int
    grant: dict[str, object]
    # What authorizes the pair now: a current link, or an assigned allowance.
    relationship_source: str = paid_entitlement_service.RELATIONSHIP_SOURCE_LINK
    support_source: str = SUPPORT_SOURCE_PAID_GRANT
    # Only an assigned scope carries this; a paid admission is not held to a
    # profile version (#510).
    student_profile_version: int | None = None
    # Present when an administrator has raised this student's weekly figure.
    assigned_allowance_version: int | None = None
    mode: str = TEXT
    # Both weekly figures of the source, by mode; `limit` is the one of `mode`.
    weekly: Mapping[str, int] = field(default_factory=dict)


def _for_mode(scope: _ResolvedScope, mode: str) -> _ResolvedScope | None:
    """The scope a case of this mode is counted in, or None when the source has none.

    The source decides both figures: a plan without classrooms does not borrow
    the assigned ones.
    """
    figure = scope.weekly.get(mode, 0)
    if figure <= 0:
        return None
    if mode == TEXT:
        return replace(scope, mode=TEXT, limit=figure)
    return replace(
        scope, mode=mode, limit=figure, support_scope_id=_mode_scope_id(mode, scope.support_scope_id)
    )


def _mode_scope_id(mode: str, support_scope_id: str) -> str:
    """The counter of a mode other than text, beside the scope's own."""
    if mode == TEXT:
        return support_scope_id
    return _domain_digest(b"stoa.teacher-support.mode-scope.v1", mode, support_scope_id)



logger = logging.getLogger(__name__)

class _DependencyFailure(RuntimeError):
    pass


def _required_text(value: object, field: str, *, maximum: int = 200) -> str:
    if (
        not isinstance(value, str)
        or value != value.strip()
        or not 1 <= len(value) <= maximum
    ):
        raise ValueError(f"{field} is invalid")
    return value


def _stored_integer(value: object) -> int | None:
    """Normalize a stored number; DynamoDB returns every number as Decimal."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, Decimal) and value == value.to_integral_value():
        return int(value)
    return None


def _positive_integer(value: object, field: str) -> int:
    parsed = _stored_integer(value)
    if parsed is None or parsed <= 0:
        raise ValueError(f"{field} is invalid")
    return parsed


def _stored_nonnegative_integer(value: object, field: str) -> int:
    parsed = _stored_integer(value)
    if parsed is None or parsed < 0:
        raise _DependencyFailure(f"{field} is malformed")
    return parsed


def _digest(value: object, field: str) -> str:
    text = _required_text(value, field, maximum=64)
    if len(text) != 64 or any(character not in "0123456789abcdef" for character in text):
        raise ValueError(f"{field} is invalid")
    return text


def _frame(value: str) -> bytes:
    encoded = value.encode("utf-8")
    return struct.pack(">I", len(encoded)) + encoded


def _domain_digest(domain: bytes, *values: str) -> str:
    framed = bytearray(domain)
    for value in values:
        framed.extend(_frame(value))
    return hashlib.sha256(bytes(framed)).hexdigest()


def _mapping(value: object) -> dict[str, object] | None:
    if value is None:
        return None
    if not isinstance(value, Mapping) or any(not isinstance(key, str) for key in value):
        raise _DependencyFailure("teacher-support dependency returned malformed data")
    return dict(value)


def _strong_get(table: object, key: Mapping[str, str]) -> dict[str, object] | None:
    getter = getattr(table, "get_item", None)
    if not callable(getter):
        raise _DependencyFailure("teacher-support persistence is unavailable")
    try:
        response = getter(Key=dict(key), ConsistentRead=True)
    except Exception:
        raise _DependencyFailure("teacher-support persistence is unavailable") from None
    response_map = _mapping(response)
    return _mapping((response_map or {}).get("Item"))


def _aware(value: datetime | None, field: str) -> datetime:
    observed = value or datetime.now(timezone.utc)
    if observed.tzinfo is None or observed.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return observed


def _timestamp(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat()


def _parse_timestamp(value: object, field: str) -> datetime:
    text = _required_text(value, field)
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise _DependencyFailure(f"{field} is malformed") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise _DependencyFailure(f"{field} is malformed")
    return parsed


def _case_key(case_kind: str, support_case_id: str) -> dict[str, str]:
    identity = _domain_digest(
        b"stoa.teacher-support.case.v1",
        case_kind,
        support_case_id,
    )
    return {"PK": f"TEACHER_SUPPORT_CASE#{identity}", "SK": "ADMISSION"}


def _granting_parent(
    beneficiary: str,
    *,
    table: object,
) -> tuple[str | None, dict[str, object] | None]:
    """The first current parent of this student that actually holds a grant."""
    for verdict in paid_entitlement_service.beneficiary_parents(beneficiary):
        grant = _mapping(
            paid_entitlement_service.get_active_beneficiary_grant(
                verdict.parent_id,
                beneficiary,
                table=table,
            )
        )
        if grant is not None:
            return verdict.parent_id, grant
    return None, None


def _resolve_scope(
    beneficiary_id: str,
    *,
    table: object,
) -> _ResolvedScope | None:
    """The allowance this student has, whoever it came from.

    A parent's purchase still wins where one exists, because it is the wider
    budget and it is the one the grant rows are fenced against. Where there is
    none - which today is every student, payments being frozen - the student
    has the figures they were assigned. The source carries both weekly figures,
    text and classroom; `_for_mode` picks the one a case is counted against,
    so a plan without classrooms never falls through to the assigned ones.
    """
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    student = _active_student(beneficiary)
    if student is None:
        return None
    paid = _resolve_paid_scope(beneficiary, student, table=table)
    if paid is not None:
        return paid
    return _resolve_assigned_scope(beneficiary, student, table=table)


def _active_student(beneficiary: str) -> dict[str, object] | None:
    """The student's profile, when it is an active student's; read once per scope."""
    try:
        student = _mapping(user_repo.get_user(beneficiary))
    except Exception:
        raise _DependencyFailure("student entitlement is unavailable") from None
    if (
        student is None
        or student.get("user_id") != beneficiary
        or student.get("role") != "student"
        or student.get("account_status") != "active"
    ):
        return None
    return student


def paid_grant_applies(student_id: str, *, table: object | None = None) -> bool:
    """Whether a parent's purchase, not the assigned figures, sets this student's week.

    Raises ``ValueError`` when that cannot be read right now.
    """
    beneficiary = _required_text(student_id, "student_id")
    try:
        student = _active_student(beneficiary)
        return student is not None and (
            _resolve_paid_scope(beneficiary, student, table=table or db_table.table())
            is not None
        )
    except _DependencyFailure:
        raise ValueError("teacher-support source is temporarily unavailable") from None


def assigned_weekly_cases(student: Mapping[str, object] | None) -> int:
    """The figure to use for this student, read off their own allowance row."""
    if student is None:
        return ASSIGNED_WEEKLY_TEACHER_SUPPORT_CASES
    stored = _stored_integer(student.get("weekly_cases"))
    if stored is None or stored < 0 or stored > ASSIGNED_WEEKLY_CASES_MAXIMUM:
        return ASSIGNED_WEEKLY_TEACHER_SUPPORT_CASES
    return stored


def assigned_weekly_classroom_cases(row: Mapping[str, object] | None) -> int:
    """The classroom figure off the same row; a row written before #482 has none."""
    stored = None if row is None else _stored_integer(row.get("weekly_classroom_cases"))
    if stored is None or stored < 0 or stored > ASSIGNED_WEEKLY_CASES_MAXIMUM:
        return ASSIGNED_WEEKLY_CLASSROOM_CASES
    return stored


def _valid_figure(value: object, name: str) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or not 0 <= value <= ASSIGNED_WEEKLY_CASES_MAXIMUM
    ):
        raise ValueError(f"{name} is out of range")
    return value


# ── The assigned figure, as an administrator sets it ──────────────────────────


@dataclass(frozen=True, slots=True)
class AssignedWeeklyCases:
    """A student's assigned weekly figure and where it comes from."""

    weekly_cases: int
    # `administrator` once somebody has set it, `default` until then.
    source: str
    # The version of the row it was read from; None while there is none.
    state_version: int | None
    # Online classrooms a week, beside the text answers in `weekly_cases`.
    weekly_classroom_cases: int = ASSIGNED_WEEKLY_CLASSROOM_CASES


class AssignedCasesDisposition(StrEnum):
    WRITTEN = "written"
    # Somebody else replaced the figure between this read and this write; theirs stands.
    VERSION_CONFLICT = "version_conflict"


@dataclass(frozen=True, slots=True)
class AssignedCasesWrite:
    disposition: AssignedCasesDisposition
    # The version written, when it was.
    state_version: int | None = None


def _assigned_allowance_key(student_id: str) -> dict[str, str]:
    return {"PK": f"USER#{student_id}", "SK": ASSIGNED_ALLOWANCE_SK}


def read_assigned_weekly_cases(
    student_id: str, *, table: object | None = None
) -> AssignedWeeklyCases:
    """The student's assigned weekly figure, read strongly off their own row.

    The same row and the same fallback the admission reads, so what an
    administrator is shown is what the student may spend.
    """
    student = _required_text(student_id, "student_id")
    stored = _strong_get(table or db_table.table(), _assigned_allowance_key(student))
    return AssignedWeeklyCases(
        weekly_cases=assigned_weekly_cases(stored),
        source="administrator" if stored else "default",
        state_version=None if stored is None else _stored_integer(stored.get("state_version")),
        weekly_classroom_cases=assigned_weekly_classroom_cases(stored),
    )


def set_assigned_weekly_cases(
    student_id: str,
    weekly_cases: int,
    *,
    weekly_classroom_cases: int | None = None,
    actor_id: str,
    expected_version: int | None = None,
    now: datetime | None = None,
    table: object | None = None,
) -> AssignedCasesWrite:
    """Replace the student's weekly figures, under the version they were read at.

    ``weekly_cases`` is the text answers; ``weekly_classroom_cases`` the online
    classrooms, kept as stored when not given. Two administrators changing the
    same student at once cannot both believe they set it: the first write may
    only create the row, every later one only replace the version it read. The
    admission fences that same version, so a case is never spent against a
    figure replaced between reading and writing.

    ``expected_version`` is the version the caller was shown, 0 when there was no
    row: a row at any other version is a conflict, and nothing is written.
    """
    student = _required_text(student_id, "student_id")
    _valid_figure(weekly_cases, "weekly_cases")
    if weekly_classroom_cases is not None:
        _valid_figure(weekly_classroom_cases, "weekly_classroom_cases")
    target = table or db_table.table()
    key = _assigned_allowance_key(student)
    previous = _strong_get(target, key)
    stored_version = (
        0 if previous is None else (_stored_integer(previous.get("state_version")) or 0)
    )
    if expected_version is not None and expected_version != stored_version:
        return AssignedCasesWrite(AssignedCasesDisposition.VERSION_CONFLICT)
    if weekly_classroom_cases is None and previous is not None:
        kept = _stored_integer(previous.get("weekly_classroom_cases"))
        weekly_classroom_cases = (
            kept if kept is not None and 0 <= kept <= ASSIGNED_WEEKLY_CASES_MAXIMUM else None
        )
    next_version = stored_version + 1
    condition: dict[str, object] = (
        {"ConditionExpression": "attribute_not_exists(PK)"}
        if previous is None
        else {
            "ConditionExpression": "state_version = :expected",
            "ExpressionAttributeValues": {":expected": next_version - 1},
        }
    )
    try:
        db_table.put(
            table=target,
            Item={
                **key,
                "entity_type": "teacher_support_assigned_allowance",
                "schema_version": ASSIGNED_ALLOWANCE_SCHEMA_VERSION,
                "student_id": student,
                "weekly_cases": weekly_cases,
                **(
                    {"weekly_classroom_cases": weekly_classroom_cases}
                    if weekly_classroom_cases is not None
                    else {}
                ),
                "state_version": next_version,
                "updated_at": _timestamp(_aware(now, "now")),
                "updated_by": actor_id,
            },
            **condition,
        )
    except db_table.WriteRefused:
        return AssignedCasesWrite(AssignedCasesDisposition.VERSION_CONFLICT)
    return AssignedCasesWrite(AssignedCasesDisposition.WRITTEN, next_version)


def _administered_student(student_id: str, table: object) -> str:
    """The id, once it names a student account; the same refusals for a read and a write.

    Answering "7, by default" for an id that is not an account made "look it up,
    then change it" contradict itself, so the read refuses exactly as the write does.
    """
    profile = user_repo.get_user(student_id, table=table)
    if not profile:
        raise AccountViolation(AccountErrorCode.ACCOUNT_NOT_FOUND)
    if str(profile.get("role") or "") != "student":
        raise AccountViolation(AccountErrorCode.ACCOUNT_NOT_A_STUDENT)
    return student_id


def read_administered_weekly_cases(
    student_id: str, *, table: object | None = None
) -> AssignedWeeklyCases:
    """What an administrator is shown for one student: the figure the admission reads."""
    target = table or db_table.table()
    return read_assigned_weekly_cases(_administered_student(student_id, target), table=target)


def administer_weekly_cases(
    student_id: str,
    weekly_cases: int,
    *,
    weekly_classroom_cases: int | None = None,
    actor_id: str,
    actor_role: str,
    expected_version: int | None = None,
    now: datetime | None = None,
    table: object | None = None,
) -> int:
    """An administrator sets this student's weekly figures; returns the version written.

    ``weekly_classroom_cases`` left out keeps the classroom figure as it was.
    Refuses an id that is not a student account, and a write that lost to a
    concurrent administrator or to ``expected_version`` (their figure stands). A figure that was written
    leaves one durable administrator event naming who set what.
    """
    target = table or db_table.table()
    student = _administered_student(student_id, target)
    written = set_assigned_weekly_cases(
        student,
        weekly_cases,
        weekly_classroom_cases=weekly_classroom_cases,
        actor_id=actor_id,
        expected_version=expected_version,
        now=now,
        table=target,
    )
    if written.disposition is AssignedCasesDisposition.VERSION_CONFLICT:
        raise AccountViolation(AccountErrorCode.ALLOWANCE_VERSION_CONFLICT)
    if written.state_version is None:
        raise ValueError("a written figure has a version")
    security_audit_repo.append_event(
        student,
        {
            "event_id": f"event_{uuid4().hex}",
            "event_type": "teacher_support_allowance_set",
            "actor_id": actor_id,
            "actor_role": actor_role,
            "target_id": student,
            "target_type": "account",
            "action": "set_teacher_support_allowance",
            "created_at": _timestamp(_aware(now, "now").replace(microsecond=0)),
            "reason_code": "teacher_support_allowance_set",
            "evidence_reference": (
                f"weekly_cases={weekly_cases};"
                + (
                    f"weekly_classroom_cases={weekly_classroom_cases};"
                    if weekly_classroom_cases is not None
                    else ""
                )
                + f"state_version={written.state_version}"
            ),
        },
        table=target,
    )
    return written.state_version


_UNREAD: Any = object()


def _assigned_allowance_row_key(beneficiary: str) -> dict[str, str]:
    return {"PK": f"USER#{beneficiary}", "SK": ASSIGNED_ALLOWANCE_SK}


def _assigned_scope_id(beneficiary: str) -> str:
    # Stable per student: raising the figure must not start the week over, and
    # the receipt that already spent a case must keep pointing at this scope.
    return _domain_digest(b"stoa.teacher-support.scope.v1", SUPPORT_SOURCE_ASSIGNED, beneficiary)


def _resolve_assigned_scope(
    beneficiary: str,
    student: Mapping[str, object],
    *,
    table: object,
    raised: dict[str, object] | None = _UNREAD,
) -> _ResolvedScope | None:
    """The allowance a student has by being a student here, with no parent in it.

    Anchored on the student alone: their profile has to say they are an active
    student, and that profile's version is fenced at admission so a change made
    between reading and writing cannot slip through. The account fence is not
    added here - the case repository already contributes it, and one transaction
    cannot target the same row twice.
    """
    try:
        profile_version = _positive_integer(student.get("version"), "version")
    except ValueError:
        return None

    if raised is _UNREAD:
        raised = _strong_get(table, _assigned_allowance_row_key(beneficiary))
    allowance_version: int | None = None
    if raised is not None:
        if raised.get("entity_type") != "teacher_support_assigned_allowance" or raised.get(
            "schema_version"
        ) != ASSIGNED_ALLOWANCE_SCHEMA_VERSION:
            raise _DependencyFailure("assigned allowance row is malformed")
        allowance_version = _positive_integer(raised.get("state_version"), "state_version")
    limit = assigned_weekly_cases(raised)
    classroom = assigned_weekly_classroom_cases(raised)
    if limit <= 0 and classroom <= 0:
        return None

    support_scope_id = _assigned_scope_id(beneficiary)
    return _ResolvedScope(
        beneficiary_id=beneficiary,
        parent_id="",
        # What the student is actually on. The source is recorded separately, so
        # nothing here reads as a purchase that did not happen.
        plan_id=BillingPlanId.FREE_TRIAL,
        plan_version=1,
        allowance_version=1,
        grant_version=1,
        subscription_id_digest=_domain_digest(
            b"stoa.teacher-support.assigned.v1", beneficiary
        ),
        grant_id=_domain_digest(b"stoa.teacher-support.assigned-grant.v1", beneficiary),
        support_scope=TeacherSupportScope.PER_BENEFICIARY,
        support_scope_id=support_scope_id,
        limit=limit,
        grant={},
        relationship_source=SUPPORT_SOURCE_ASSIGNED,
        support_source=SUPPORT_SOURCE_ASSIGNED,
        student_profile_version=profile_version,
        assigned_allowance_version=allowance_version,
        weekly={TEXT: limit, CLASSROOM: classroom},
    )


def _resolve_paid_scope(
    beneficiary: str,
    student: Mapping[str, object],
    *,
    table: object,
) -> _ResolvedScope | None:
    try:
        parent_id, grant = _granting_parent(beneficiary, table=table)
    except Exception:
        raise _DependencyFailure("paid grant resolution is unavailable") from None
    if parent_id is None or grant is None:
        return None
    try:
        plan_id = BillingPlanId(_required_text(grant.get("plan_id"), "plan_id"))
        plan_version = _positive_integer(grant.get("plan_version"), "plan_version")
        allowance_version = _positive_integer(
            grant.get("allowance_version"), "allowance_version"
        )
        grant_version = _positive_integer(grant.get("grant_version"), "grant_version")
        subscription_digest = _digest(
            grant.get("subscription_id_digest"), "subscription_id_digest"
        )
        if (
            grant.get("parent_id") != parent_id
            or grant.get("beneficiary_id") != beneficiary
            or grant.get("grant_status") != "active"
        ):
            return None
        budget = allowance_service.plan_allowance_budget(
            plan_id,
            allowance_version=allowance_version,
        )
    except ValueError:
        return None
    if budget.teacher_support_scope is TeacherSupportScope.NONE:
        return None

    # Every plan counts for one child (#482 removed the shared Family scope).
    grant_values = (
        parent_id,
        beneficiary,
        subscription_digest,
        str(grant_version),
        str(plan_version),
    )
    scope_values = grant_values
    grant_id = _domain_digest(
        b"stoa.teacher-support.grant.v1",
        *grant_values,
    )
    support_scope_id = _domain_digest(
        b"stoa.teacher-support.scope.v1",
        budget.teacher_support_scope.value,
        *scope_values,
    )
    return _ResolvedScope(
        beneficiary_id=beneficiary,
        parent_id=parent_id,
        plan_id=plan_id,
        plan_version=plan_version,
        allowance_version=allowance_version,
        grant_version=grant_version,
        subscription_id_digest=subscription_digest,
        grant_id=grant_id,
        support_scope=budget.teacher_support_scope,
        support_scope_id=support_scope_id,
        limit=budget.teacher_support_text_cases,
        grant=grant,
        relationship_source=paid_entitlement_service.RELATIONSHIP_SOURCE_LINK,
        weekly={
            TEXT: budget.teacher_support_text_cases,
            CLASSROOM: budget.teacher_support_classroom_cases,
        },
    )


def _grant_condition_operations(
    scope: _ResolvedScope,
) -> tuple[tuple[AdmissionOperation, ...], dict[str, int]]:
    """The conditions an admission is made under, and the parent fence beside them.

    A paid admission is held to the grant row as it is now and to the accounts
    the grant was made for: the parent's account fence generation the grant
    recorded (the student's fence comes from the case repository), both
    profiles still an active parent and an active student, and the two link
    rows. It is not held to any profile version. Every profile write moves
    `version`, a password sign-in included (`user_repo.record_sign_in`), so
    holding the grant to the versions it recorded stopped paid teacher help at
    the first sign-in after the grant (#510). Nothing else the paid scope uses
    is read from either profile, so their role and status are all there is to
    assert.
    """
    if scope.support_source == SUPPORT_SOURCE_ASSIGNED:
        return _assigned_condition_operations(scope), {}
    grant = scope.grant
    parent_generation = _positive_integer(
        grant.get("parent_account_fence_generation"),
        "parent_account_fence_generation",
    )
    _positive_integer(
        grant.get("student_account_fence_generation"),
        "student_account_fence_generation",
    )
    common_values: dict[str, object] = {
        ":active": "active",
        ":parent_id": scope.parent_id,
        ":beneficiary_id": scope.beneficiary_id,
        ":plan_id": str(scope.plan_id),
        ":plan_version": scope.plan_version,
        ":allowance_version": scope.allowance_version,
        ":grant_version": scope.grant_version,
        ":subscription_id_digest": scope.subscription_id_digest,
    }
    return (
        {
            "ConditionCheck": {
                "Key": {
                    "PK": f"PAID_GRANT#{scope.parent_id}",
                    "SK": f"BENEFICIARY#{scope.beneficiary_id}",
                },
                "ConditionExpression": (
                    "grant_status=:active AND parent_id=:parent_id "
                    "AND beneficiary_id=:beneficiary_id AND plan_id=:plan_id "
                    "AND plan_version=:plan_version "
                    "AND allowance_version=:allowance_version "
                    "AND grant_version=:grant_version "
                    "AND subscription_id_digest=:subscription_id_digest"
                ),
                "ExpressionAttributeValues": common_values,
            }
        },
        {
            "ConditionCheck": {
                "Key": {"PK": f"USER#{scope.parent_id}", "SK": "PROFILE"},
                "ConditionExpression": "#role=:parent_role AND #status=:active",
                "ExpressionAttributeNames": {
                    "#role": "role",
                    "#status": "account_status",
                },
                "ExpressionAttributeValues": {
                    ":parent_role": "parent",
                    ":active": "active",
                },
            }
        },
        _student_profile_condition(scope, None),
        *_relationship_conditions(scope),
    ), {scope.parent_id: parent_generation}


def _assigned_condition_operations(
    scope: _ResolvedScope,
) -> tuple[AdmissionOperation, ...]:
    """What an assigned allowance is fenced against: the student, and nothing else.

    There is no parent, no grant row and no relationship to fence. The student's
    account fence is deliberately absent - the case repository contributes it,
    and a transaction cannot target the same row twice.
    """
    version = scope.student_profile_version
    if version is None:
        raise _DependencyFailure("assigned scope carries no student profile version")
    operations: list[AdmissionOperation] = [_student_profile_condition(scope, version)]
    if scope.assigned_allowance_version is not None:
        # The figure was raised by somebody. Fence the row it was raised on, so a
        # change made between reading it and spending a case cannot slip past.
        # Every write raises the version, so the version alone holds both
        # figures; the text one is asserted too, as it was before #482. A row
        # written before #482 has no classroom figure to assert.
        text = scope.mode == TEXT
        operations.append(
            {
                "ConditionCheck": {
                    "Key": {
                        "PK": f"USER#{scope.beneficiary_id}",
                        "SK": ASSIGNED_ALLOWANCE_SK,
                    },
                    "ConditionExpression": (
                        "#version=:version AND weekly_cases=:cases" if text else "#version=:version"
                    ),
                    "ExpressionAttributeNames": {"#version": "state_version"},
                    "ExpressionAttributeValues": {
                        ":version": scope.assigned_allowance_version,
                        **({":cases": scope.limit} if text else {}),
                    },
                }
            }
        )
    else:
        # Nobody has raised it. That has to still be true at admission, or the
        # limit spent against was not the one in force.
        operations.append(
            {
                "ConditionCheck": {
                    "Key": {
                        "PK": f"USER#{scope.beneficiary_id}",
                        "SK": ASSIGNED_ALLOWANCE_SK,
                    },
                    "ConditionExpression": "attribute_not_exists(PK)",
                }
            }
        )
    return tuple(operations)


def _student_profile_condition(
    scope: _ResolvedScope, student_profile_version: int | None
) -> AdmissionOperation:
    """The relationship is not mirrored onto the profile; the link rows carry it.

    The version is fenced only when one is given: an assigned admission gives the
    one it read, a paid admission none (see `_grant_condition_operations`).
    """
    expression = "#role=:student_role AND #status=:active"
    names = {"#role": "role", "#status": "account_status"}
    values: dict[str, object] = {":student_role": "student", ":active": "active"}
    if student_profile_version is not None:
        expression += " AND #version=:version"
        names["#version"] = "version"
        values[":version"] = student_profile_version
    return {
        "ConditionCheck": {
            "Key": {"PK": f"USER#{scope.beneficiary_id}", "SK": "PROFILE"},
            "ConditionExpression": expression,
            "ExpressionAttributeNames": names,
            "ExpressionAttributeValues": values,
        }
    }


def _relationship_conditions(scope: _ResolvedScope) -> tuple[AdmissionOperation, ...]:
    """Fence both rows of the link that authorizes the grant: still active."""
    if scope.support_source == SUPPORT_SOURCE_ASSIGNED:
        return ()
    return (
        _link_condition(
            key=parent_link_repo.parent_side_key(scope.parent_id, scope.beneficiary_id),
            scope=scope,
        ),
        _link_condition(
            key=parent_link_repo.student_side_key(scope.beneficiary_id, scope.parent_id),
            scope=scope,
        ),
    )


def _link_condition(
    *,
    key: dict[str, str],
    scope: _ResolvedScope,
) -> AdmissionOperation:
    """The link rows carry no version; `transition_link` refuses a same-status move,
    so any change to the relationship necessarily takes `status` off `active`.
    `relationship` is asserted because only a child link pays for a beneficiary."""
    return {
        "ConditionCheck": {
            "Key": key,
            "ConditionExpression": (
                "#entity_type=:entity_type AND parent_id=:parent_id "
                "AND student_id=:student_id AND relationship=:relationship "
                "AND #status=:active"
            ),
            "ExpressionAttributeNames": {
                "#entity_type": "entity_type",
                "#status": "status",
            },
            "ExpressionAttributeValues": {
                ":entity_type": parent_link_repo.ENTITY_TYPE,
                ":parent_id": scope.parent_id,
                ":student_id": scope.beneficiary_id,
                ":relationship": paid_entitlement_service.BENEFICIARY_RELATIONSHIP,
                ":active": parent_link_repo.STATUS_ACTIVE,
            },
        }
    }


def _admission_from_item(item: Mapping[str, object]) -> TeacherSupportCaseAdmission:
    try:
        if (
            item.get("entity_type") != "teacher_support_admission"
            or item.get("schema_version") != ADMISSION_SCHEMA_VERSION
        ):
            raise _DependencyFailure("teacher-support admission is malformed")
        return TeacherSupportCaseAdmission(
            support_case_id=_required_text(
                item.get("support_case_id"), "support_case_id"
            ),
            support_scope_id=_digest(
                item.get("support_scope_id"), "support_scope_id"
            ),
            beneficiary_id=_required_text(
                item.get("beneficiary_id"), "beneficiary_id"
            ),
            plan_id=BillingPlanId(
                _required_text(item.get("plan_id"), "plan_id")
            ),
            week_identity=_required_text(
                item.get("week_identity"), "week_identity", maximum=8
            ),
            window_start=_parse_timestamp(item.get("window_start"), "window_start"),
            window_end=_parse_timestamp(item.get("window_end"), "window_end"),
            post_admission_count=_stored_nonnegative_integer(
                item.get("post_admission_count"), "post_admission_count"
            ),
            limit=_positive_integer(item.get("limit"), "limit"),
            admitted_at=_parse_timestamp(item.get("admitted_at"), "admitted_at"),
        )
    except ValueError as exc:
        raise _DependencyFailure("teacher-support admission is malformed") from exc


def _classify_existing(
    item: Mapping[str, object],
    *,
    support_case_id: str,
    case_kind: str,
    beneficiary_id: str,
) -> TeacherSupportAdmissionResult:
    try:
        admission = _admission_from_item(item)
        exact = (
            admission.support_case_id == support_case_id
            and admission.beneficiary_id == beneficiary_id
            and item.get("case_kind") == case_kind
        )
    except _DependencyFailure:
        logger.warning("Teacher-support admission deferred", exc_info=True)
        return TeacherSupportAdmissionResult(
            TeacherSupportAdmissionDisposition.RETRYABLE
        )
    return TeacherSupportAdmissionResult(
        (
            TeacherSupportAdmissionDisposition.REPLAYED
            if exact
            else TeacherSupportAdmissionDisposition.IDEMPOTENCY_CONFLICT
        ),
        admission if exact else None,
    )


def _read_counter(
    target: object, scope: _ResolvedScope, week: ZurichWeek
) -> weekly_counter.Counter | None:
    """The scope's counter for `week`, with the fields only this service writes checked.

    The shape every counter shares is `weekly_counter`'s to check.
    """
    try:
        counter = weekly_counter.read(
            weekly_counter.CASES, scope.support_scope_id, week, table=target
        )
    except weekly_counter.CounterUnavailable as exc:
        raise _DependencyFailure(str(exc)) from None
    return _checked_counter(scope, counter)


def _checked_counter(
    scope: _ResolvedScope, counter: weekly_counter.Counter | None
) -> weekly_counter.Counter | None:
    if counter is None:
        return None
    item = counter.item
    assigned = scope.support_source == SUPPORT_SOURCE_ASSIGNED
    if (
        item.get("support_scope") != scope.support_scope.value
        or item.get("plan_id") != str(scope.plan_id)
        or item.get("plan_version") != scope.plan_version
        or item.get("allowance_version") != scope.allowance_version
        # A plan's figure is fixed, so a counter carrying a different one is a
        # damaged row. An assigned figure is not fixed: an administrator can
        # raise it, and comparing it here would turn the week's own counter into
        # "malformed" the moment they did - a 503 for the student, mid-week.
        or (not assigned and item.get("limit") != scope.limit)
    ):
        raise _DependencyFailure("teacher-support counter is malformed")
    if counter.count("admitted_cases") > scope.limit and not assigned:
        # Lowering an assigned figure below what the week already spent is a
        # refusal for the rest of the week, not a damaged row. Under a fixed plan
        # figure it is damage.
        raise _DependencyFailure("teacher-support counter is malformed")
    return counter


def _spent(target: object, scope: _ResolvedScope, week: ZurichWeek) -> int:
    """How many cases the scope has spent in `week`; what both reads report."""
    counter = _read_counter(target, scope, week)
    return 0 if counter is None else counter.count("admitted_cases")


def admit_teacher_support_case(
    *,
    support_case_id: str,
    case_kind: str,
    beneficiary_id: str,
    persist_case: PersistAdmission,
    mode: str = TEXT,
    observed_at: datetime | None = None,
    table: object | None = None,
) -> TeacherSupportAdmissionResult:
    """Persist the first durable case and its weekly debit in one transaction.

    The case is counted against the weekly figure of ``mode`` (#482); a source
    whose figure for it is zero refuses it ``PLAN_DENIED``.
    ``persist_case(operations, fences)`` must write the supplied allowance
    operations and the durable case mutation behind the beneficiary's account
    fence and the fences in ``fences`` (the granting parent's), in one
    transaction.
    """
    case_id = _required_text(support_case_id, "support_case_id")
    kind = _required_text(case_kind, "case_kind", maximum=20)
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    if kind not in _CASE_KINDS:
        raise ValueError("case_kind is invalid")
    if mode not in MODES:
        raise ValueError("mode is invalid")
    if not callable(persist_case):
        raise ValueError("persist_case is required")
    observed = _aware(observed_at, "observed_at")
    target = table or db_table.table()
    receipt_key = _case_key(kind, case_id)

    try:
        existing = _strong_get(target, receipt_key)
    except _DependencyFailure:
        logger.warning("Teacher-support admission deferred", exc_info=True)
        return TeacherSupportAdmissionResult(
            TeacherSupportAdmissionDisposition.RETRYABLE
        )
    if existing is not None:
        return _classify_existing(
            existing,
            support_case_id=case_id,
            case_kind=kind,
            beneficiary_id=beneficiary,
        )
    week = weekly_counter.zurich_week(observed)
    identity = week.identity
    # Resolved once per attempt, not once per call. The scope carries the
    # versions this admission fences, so a scope read before somebody changed
    # the student's figure can only ever be refused - and refused four times in
    # a row reaches the student as a 503 for something an administrator did to
    # help them.
    def attempt() -> TeacherSupportAdmissionResult:
        try:
            source = _resolve_scope(beneficiary, table=target)
        except _DependencyFailure:
            logger.warning("Teacher-support admission deferred", exc_info=True)
            return TeacherSupportAdmissionResult(
                TeacherSupportAdmissionDisposition.RETRYABLE
            )
        scope = None if source is None else _for_mode(source, mode)
        if scope is None:
            return TeacherSupportAdmissionResult(
                TeacherSupportAdmissionDisposition.PLAN_DENIED
            )
        try:
            existing = _strong_get(target, receipt_key)
            if existing is not None:
                return _classify_existing(
                    existing,
                    support_case_id=case_id,
                    case_kind=kind,
                    beneficiary_id=beneficiary,
                )
            counter = _read_counter(target, scope, week)
        except _DependencyFailure:
            logger.warning("Teacher-support admission deferred", exc_info=True)
            return TeacherSupportAdmissionResult(
                TeacherSupportAdmissionDisposition.RETRYABLE
            )
        admitted_cases = 0 if counter is None else counter.count("admitted_cases")
        if admitted_cases >= scope.limit:
            return TeacherSupportAdmissionResult(
                TeacherSupportAdmissionDisposition.LIMIT_EXCEEDED
            )

        post_count = admitted_cases + 1
        effect_id = _domain_digest(
            b"stoa.teacher-support.effect.v1",
            kind,
            case_id,
            beneficiary,
        )
        receipt = {
            **receipt_key,
            "entity_type": "teacher_support_admission",
            "schema_version": ADMISSION_SCHEMA_VERSION,
            "support_case_id": case_id,
            "case_kind": kind,
            "effect_id": effect_id,
            "beneficiary_id": beneficiary,
            # `parent_id` is the key of GSI-ParentId, and DynamoDB refuses an
            # empty string for an index key outright. An assigned allowance has
            # no parent, so the attribute is absent rather than empty - which is
            # also the honest record: there is no parent in this admission.
            **({"parent_id": scope.parent_id} if scope.parent_id else {}),
            "plan_id": str(scope.plan_id),
            "plan_version": scope.plan_version,
            "allowance_version": scope.allowance_version,
            "grant_id": scope.grant_id,
            "support_scope": scope.support_scope.value,
            "support_scope_id": scope.support_scope_id,
            "mode": scope.mode,
            "week_identity": identity,
            "window_start": _timestamp(week.window_start),
            "window_end": _timestamp(week.window_end),
            "post_admission_count": post_count,
            "limit": scope.limit,
            "state_version": 1,
            "admitted_at": _timestamp(observed),
        }
        counter_operation = weekly_counter.write(
            weekly_counter.CASES,
            scope.support_scope_id,
            week,
            counter,
            counts={"admitted_cases": post_count},
            fields={
                "support_scope": scope.support_scope.value,
                "plan_id": str(scope.plan_id),
                "plan_version": scope.plan_version,
                "allowance_version": scope.allowance_version,
                "grant_id": scope.grant_id,
                "limit": scope.limit,
            },
            at=observed,
        )
        conditions, fences = _grant_condition_operations(scope)
        operations = (
            *conditions,
            {
                "Put": {
                    "Item": receipt,
                    "ConditionExpression": (
                        "attribute_not_exists(PK) AND attribute_not_exists(SK)"
                    ),
                }
            },
            counter_operation,
        )
        if not _persisted(
            lambda written: persist_case(written, fences), tuple(operations), what="case"
        ):
            raise weekly_counter.CounterConflict()
        return TeacherSupportAdmissionResult(
            TeacherSupportAdmissionDisposition.ADMITTED,
            _admission_from_item(receipt),
        )

    return weekly_counter.retry(
        attempt,
        exhausted=TeacherSupportAdmissionResult(TeacherSupportAdmissionDisposition.RETRYABLE),
    )


def refund_teacher_support_case(
    *,
    support_case_id: str,
    case_kind: str,
    beneficiary_id: str,
    reason: str,
    persist_refund: PersistCase,
    observed_at: datetime | None = None,
    table: object | None = None,
) -> TeacherSupportRefundResult:
    """Give an admitted case back, once, to the week it was taken from (#86).

    The admission run backwards. The receipt is marked refunded under its own
    version, and the counter of the receipt's week - not the current week - is
    lowered by one under the same compare-and-set an admission writes it with,
    so a refund and an admission racing for one counter cannot both win.

    One attempt: ``persist_refund`` is called exactly once and must commit the
    caller's own writes in the same transaction. A write that did not commit
    returns ``RETRYABLE``, and the caller - whose own writes were built from a
    read of its own - reads again and calls again, under `weekly_counter.retry`,
    so a refused write is never followed by the same stale one. A case that was
    never admitted, or was already refunded, is still handed over as a check on
    what was seen, so the caller's row moves commit either way.
    """
    case_id = _required_text(support_case_id, "support_case_id")
    kind = _required_text(case_kind, "case_kind", maximum=20)
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    refund_reason = _required_text(reason, "reason", maximum=40)
    if kind not in _CASE_KINDS:
        raise ValueError("case_kind is invalid")
    if not callable(persist_refund):
        raise ValueError("persist_refund is required")
    observed = _aware(observed_at, "observed_at")
    target = table or db_table.table()
    receipt_key = _case_key(kind, case_id)

    retryable = TeacherSupportRefundResult(TeacherSupportRefundDisposition.RETRYABLE)
    try:
        receipt = _strong_get(target, receipt_key)
    except _DependencyFailure:
        logger.warning("Teacher-support refund deferred", exc_info=True)
        return retryable

    if receipt is None:
        seen = _refund_seen_check(receipt_key, "attribute_not_exists(PK)")
        if _persisted(persist_refund, (seen,), what="refund"):
            return TeacherSupportRefundResult(TeacherSupportRefundDisposition.NOT_ADMITTED)
        return retryable
    if (
        receipt.get("beneficiary_id") != beneficiary
        or receipt.get("case_kind") != kind
        or receipt.get("support_case_id") != case_id
    ):
        logger.error("Teacher-support refund refused: the receipt names another case")
        return TeacherSupportRefundResult(TeacherSupportRefundDisposition.IDEMPOTENCY_CONFLICT)
    if receipt.get("refunded_at"):
        seen = _refund_seen_check(receipt_key, "attribute_exists(refunded_at)")
        if _persisted(persist_refund, (seen,), what="refund"):
            return TeacherSupportRefundResult(
                TeacherSupportRefundDisposition.ALREADY_REFUNDED,
                str(receipt.get("week_identity") or "") or None,
            )
        return retryable

    try:
        admission = _admission_from_item(receipt)
        receipt_version = _positive_integer(receipt.get("state_version"), "state_version")
        # The receipt's own week, not the current one: a case goes back to the
        # week it was taken from.
        week = weekly_counter.zurich_week(admission.window_start)
        if (
            week.identity != admission.week_identity
            or week.window_end != admission.window_end
        ):
            raise _DependencyFailure("teacher-support receipt names no Zurich week")
        counter = weekly_counter.read(
            weekly_counter.CASES, admission.support_scope_id, week, table=target
        )
        if counter is None:
            raise _DependencyFailure("teacher-support counter is missing for a receipt")
        admitted = counter.count("admitted_cases")
        if admitted < 1:
            raise _DependencyFailure("teacher-support counter has no case to give back")
    except (_DependencyFailure, weekly_counter.CounterUnavailable, ValueError):
        # A receipt with no case on its counter is damage, not a race: the
        # refund waits for a repair rather than inventing a count.
        logger.error("Teacher-support refund refused on damaged rows", exc_info=True)
        return retryable

    operations = (
        {
            "Put": {
                "Item": {
                    **receipt,
                    "refunded_at": _timestamp(observed),
                    "refund_reason": refund_reason,
                    "state_version": receipt_version + 1,
                },
                "ConditionExpression": (
                    "state_version = :receipt_version "
                    "AND attribute_not_exists(refunded_at)"
                ),
                "ExpressionAttributeValues": {":receipt_version": receipt_version},
            }
        },
        # Under its version only: the version goes up on every write, so a
        # counter still at the version read still holds the count read.
        weekly_counter.write(
            weekly_counter.CASES,
            admission.support_scope_id,
            week,
            counter,
            counts={"admitted_cases": admitted - 1},
            at=observed,
        ),
    )
    if _persisted(persist_refund, operations, what="refund"):
        return TeacherSupportRefundResult(
            TeacherSupportRefundDisposition.REFUNDED,
            admission.week_identity,
        )
    return retryable


def _refund_seen_check(key: Mapping[str, str], condition: str) -> AdmissionOperation:
    return {"ConditionCheck": {"Key": dict(key), "ConditionExpression": condition}}


def _persisted(
    persist: PersistCase, operations: tuple[AdmissionOperation, ...], *, what: str
) -> bool:
    try:
        return bool(persist(operations))
    except Exception:
        # A contended transaction is expected and the caller retries it, but
        # swallowing the reason left the student a 503 and nobody a cause.
        logger.warning("Teacher-support %s did not commit", what, exc_info=True)
        return False


def get_teacher_support_projection(
    *,
    beneficiary_id: str,
    observed_at: datetime | None = None,
    table: object | None = None,
) -> dict[str, object]:
    """The exact case counts of the beneficiary's week, text first, then classroom.

    The top-level counts are the text answers, as they were before #482;
    ``classroom`` carries the online classrooms. A way the source has no
    figure for counts zero of zero.
    """
    observed = _aware(observed_at, "observed_at")
    target = table or db_table.table()
    try:
        source = _resolve_scope(beneficiary_id, table=target)
    except _DependencyFailure:
        raise ValueError("teacher-support projection is temporarily unavailable") from None
    if source is None:
        raise ValueError("teacher support is not included in the active plan")
    week = weekly_counter.zurich_week(observed)
    counts: dict[str, tuple[int, int]] = {}
    try:
        for mode in MODES:
            scope = _for_mode(source, mode)
            counts[mode] = (0, 0) if scope is None else (_spent(target, scope, week), scope.limit)
    except _DependencyFailure:
        raise ValueError("teacher-support projection is temporarily unavailable") from None
    text_admitted, text_limit = counts[TEXT]
    classroom_admitted, classroom_limit = counts[CLASSROOM]
    return {
        "schemaVersion": "teacher_support_projection.v1",
        "planId": str(source.plan_id),
        "supportScope": source.support_scope.value,
        "weekIdentity": week.identity,
        "admittedCases": text_admitted,
        "remainingCases": text_limit - text_admitted,
        "limit": text_limit,
        "classroom": {
            "admittedCases": classroom_admitted,
            "remainingCases": max(classroom_limit - classroom_admitted, 0),
            "limit": classroom_limit,
        },
    }


_NOT_INCLUDED: dict[str, object] = {
    "canRequest": False,
    "blockedReason": "teacher_support_not_included",
    "remainingCases": 0,
    "weeklyCases": 0,
    "resetsAt": None,
}


def get_student_teacher_support_standing(
    *,
    beneficiary_id: str,
    observed_at: datetime | None = None,
    table: object | None = None,
) -> dict[str, object]:
    """Whether a request made now would be admitted, way by way, and when a spent week is whole again.

    Read the way admission reads it: the same scope, the same Zurich week, the
    same counter. ``text`` and ``classroom`` answer for each way (#482); the
    top-level fields are the text one, which is what a request without a way
    asks for. A refusal is named by the code the request route answers it
    with, so the button and the refusal cannot disagree. A way the student
    does not have has no reset to wait for. Raises ``ValueError`` when the
    allowance cannot be read right now.
    """
    observed = _aware(observed_at, "observed_at")
    target = table or db_table.table()
    week = weekly_counter.zurich_week(observed)
    standings: dict[str, dict[str, object]] = {}
    try:
        source, rows = _standing_source(beneficiary_id, week, table=target)
        scopes = {mode: None if source is None else _for_mode(source, mode) for mode in MODES}
        wanted = [
            weekly_counter.key(weekly_counter.CASES, scope.support_scope_id, week)
            for scope in scopes.values()
            if scope is not None
        ]
        if any(_pair(key) not in rows for key in wanted):
            rows = {**rows, **_strong_get_many(target, wanted)}
        for mode in MODES:
            scope = scopes[mode]
            if scope is None:
                standings[mode] = dict(_NOT_INCLUDED)
                continue
            admitted = _spent_from(rows, scope, week)
            # An administrator may lower the figure below what the week already spent.
            remaining = max(scope.limit - admitted, 0)
            standings[mode] = {
                "canRequest": remaining > 0,
                "blockedReason": None if remaining else "teacher_support_allowance_exhausted",
                "remainingCases": remaining,
                "weeklyCases": scope.limit,
                "resetsAt": _timestamp(week.window_end),
            }
    except _DependencyFailure:
        raise ValueError("teacher-support standing is temporarily unavailable") from None
    return {**standings[TEXT], "text": standings[TEXT], "classroom": standings[CLASSROOM]}


def _pair(key: Mapping[str, str]) -> tuple[str, str]:
    return (key["PK"], key["SK"])


def _strong_get_many(
    table: object, keys: list[dict[str, str]]
) -> dict[tuple[str, str], dict[str, object] | None]:
    """Each key's row read strongly in one batch; a key with no row maps to None."""
    try:
        found = db_table.get_many(keys, table=table, consistent=True)
    except Exception:
        raise _DependencyFailure("teacher-support persistence is unavailable") from None
    return {_pair(key): _mapping(found.get(_pair(key))) for key in keys}


def _standing_source(
    beneficiary_id: str, week: ZurichWeek, *, table: object
) -> tuple[_ResolvedScope | None, dict[tuple[str, str], dict[str, object] | None]]:
    """`_resolve_scope` for the standing, with the rows it already read by key.

    A student with no paid grant has the assigned allowance, whose row and both
    counters are known by the student's id alone: one batch reads all three
    (card 133). The admission keeps `_resolve_scope`.
    """
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    student = _active_student(beneficiary)
    if student is None:
        return None, {}
    paid = _resolve_paid_scope(beneficiary, student, table=table)
    if paid is not None:
        return paid, {}
    allowance_key = _assigned_allowance_row_key(beneficiary)
    scope_id = _assigned_scope_id(beneficiary)
    rows = _strong_get_many(
        table,
        [
            allowance_key,
            *(
                weekly_counter.key(weekly_counter.CASES, _mode_scope_id(mode, scope_id), week)
                for mode in MODES
            ),
        ],
    )
    scope = _resolve_assigned_scope(
        beneficiary, student, table=table, raised=rows.pop(_pair(allowance_key))
    )
    return scope, rows


def _spent_from(
    rows: Mapping[tuple[str, str], dict[str, object] | None],
    scope: _ResolvedScope,
    week: ZurichWeek,
) -> int:
    """`_spent`, from a counter row already read."""
    key = weekly_counter.key(weekly_counter.CASES, scope.support_scope_id, week)
    item = rows.get(_pair(key))
    try:
        counter = (
            None
            if item is None
            else weekly_counter.validate(
                weekly_counter.CASES, item, scope_id=scope.support_scope_id, week=week
            )
        )
    except weekly_counter.CounterUnavailable as exc:
        raise _DependencyFailure(str(exc)) from None
    checked = _checked_counter(scope, counter)
    return 0 if checked is None else checked.count("admitted_cases")


__all__ = [
    "AssignedCasesDisposition",
    "AssignedCasesWrite",
    "AssignedWeeklyCases",
    "CLASSROOM",
    "MODES",
    "TEXT",
    "TeacherSupportAdmissionDisposition",
    "TeacherSupportAdmissionResult",
    "TeacherSupportRefundDisposition",
    "TeacherSupportRefundResult",
    "TeacherSupportCaseAdmission",
    "admit_teacher_support_case",
    "administer_weekly_cases",
    "current_week_identity",
    "get_student_teacher_support_standing",
    "paid_grant_applies",
    "get_teacher_support_projection",
    "read_administered_weekly_cases",
    "read_assigned_weekly_cases",
    "refund_teacher_support_case",
    "set_assigned_weekly_cases",
]

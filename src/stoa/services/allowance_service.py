"""Zurich-week token budgets, conditional admission, and safe projections."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import struct
from typing import Any

from stoa.db.repositories import allowance_repo
from stoa.db.repositories.weekly_counter import zurich_week
from stoa.models.allowance import (
    AllowanceReservation,
    LOCKED_BUDGETS,
    MAX_EXACT_COUNT,
    PlanAllowanceBudget,
)
from stoa.models.billing import BillingPlanId


def _required_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    return value.strip()


def _exact_count(value: object, field: str, *, positive: bool = False) -> int:
    minimum = 1 if positive else 0
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or not minimum <= value <= MAX_EXACT_COUNT
    ):
        raise ValueError(f"{field} is invalid")
    return value


def _aware(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return value


def _frame(value: str) -> bytes:
    encoded = value.encode("utf-8")
    return struct.pack(">I", len(encoded)) + encoded


def _domain_digest(domain: bytes, *values: str) -> str:
    framed = bytearray(domain)
    for value in values:
        framed.extend(_frame(value))
    return hashlib.sha256(bytes(framed)).hexdigest()


def _effect_digest(beneficiary_id: str, effect_id: str) -> str:
    return _domain_digest(
        b"stoa.allowance.effect.v1",
        _required_text(beneficiary_id, "beneficiary_id"),
        _required_text(effect_id, "effect_id"),
    )


def _provider_digest(kind: str, value: str) -> str:
    return _domain_digest(
        b"stoa.allowance.provider-coordinate.v1",
        kind,
        _required_text(value, kind),
    )


def week_identity(observed_at: datetime) -> str:
    """The Zurich week `observed_at` falls in, as allowances name it: `2026-W13`."""
    return zurich_week(observed_at).identity


def plan_allowance_budget(
    plan_id: BillingPlanId | str,
    *,
    allowance_version: int,
) -> PlanAllowanceBudget:
    """Return the exact locked D-19 budget for one canonical plan."""
    try:
        plan = (
            plan_id
            if isinstance(plan_id, BillingPlanId)
            else BillingPlanId(_required_text(plan_id, "plan_id"))
        )
    except ValueError as exc:
        raise ValueError("plan_id is not a canonical billing plan") from exc
    version = _exact_count(
        allowance_version, "allowance_version", positive=True
    )
    input_tokens, output_tokens, text_cases, classroom_cases, scope = LOCKED_BUDGETS[plan]
    return PlanAllowanceBudget(
        planId=plan,
        inputTokens=input_tokens,
        outputTokens=output_tokens,
        teacherSupportTextCases=text_cases,
        teacherSupportClassroomCases=classroom_cases,
        teacherSupportScope=scope,
        allowanceVersion=version,
    )


def reserve_token_allowance(
    *,
    beneficiary_id: str,
    effect_id: str,
    plan_id: BillingPlanId | str,
    allowance_version: int,
    input_tokens: int,
    max_output_tokens: int,
    observed_at: datetime | None = None,
    account_fence_generation: int | None = None,
    table: object | None = None,
) -> allowance_repo.ReservationResult:
    """Resolve the calendar/budget first, then conditionally reserve both dimensions."""
    observed = _aware(
        observed_at or datetime.now(timezone.utc),
        "observed_at",
    )
    week = zurich_week(observed)
    budget = plan_allowance_budget(
        plan_id, allowance_version=allowance_version
    )
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    effect = _effect_digest(beneficiary, effect_id)
    requested_input = _exact_count(input_tokens, "input_tokens")
    requested_output = _exact_count(max_output_tokens, "max_output_tokens")
    return allowance_repo.reserve_allowance(
        beneficiary_id=beneficiary,
        effect_id=effect,
        week=week,
        budget=budget,
        input_tokens=requested_input,
        output_tokens=requested_output,
        observed_at=observed,
        account_fence_generation=account_fence_generation,
        table=table,
    )


def held_by_an_earlier_attempt(
    result: allowance_repo.ReservationResult,
    *,
    plan_id: BillingPlanId | str,
    allowance_version: int,
) -> AllowanceReservation | None:
    """The reservation an effect already has, when it was only asked for other counts.

    A retry may be counted by other models than its first attempt was, and so
    ask for more or less. It then goes on with what is held. Under another plan
    or allowance version the conflict stands.
    """
    held = result.reservation
    if (
        result.disposition is not allowance_repo.ReservationDisposition.IDEMPOTENCY_CONFLICT
        or held is None
        or str(held.plan_id) != str(plan_id)
        or held.allowance_version != allowance_version
    ):
        return None
    return held


def record_provider_usage(
    *,
    beneficiary_id: str,
    effect_id: str,
    provider_request_id: str,
    model_id: str,
    input_tokens: int,
    output_tokens: int,
    cache_write_input_tokens: int = 0,
    cache_read_input_tokens: int = 0,
    observed_at: datetime | None = None,
    table: object | None = None,
) -> allowance_repo.ProviderUsageResult:
    """Record provider-reported counts without retaining raw provider coordinates.

    `input_tokens` is every input token the reply read; the cache counts are
    how many of them the provider wrote to and read from its cache (#442).
    """
    observed = _aware(
        observed_at or datetime.now(timezone.utc),
        "observed_at",
    )
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    return allowance_repo.record_provider_usage(
        beneficiary_id=beneficiary,
        effect_id=_effect_digest(beneficiary, effect_id),
        provider_request_id_digest=_provider_digest(
            "provider_request_id", provider_request_id
        ),
        model_id_digest=_provider_digest("model_id", model_id),
        input_tokens=_exact_count(input_tokens, "input_tokens"),
        output_tokens=_exact_count(output_tokens, "output_tokens"),
        cache_write_input_tokens=_exact_count(
            cache_write_input_tokens, "cache_write_input_tokens"
        ),
        cache_read_input_tokens=_exact_count(cache_read_input_tokens, "cache_read_input_tokens"),
        observed_at=observed,
        table=table,
    )


def finalize_token_allowance(
    *,
    beneficiary_id: str,
    effect_id: str,
    technical_validation_passed: bool,
    safety_check_passed: bool,
    durable_result_stored: bool,
    stable_replay_readable: bool,
    finalized_at: datetime | None = None,
    table: object | None = None,
) -> allowance_repo.FinalizationResult:
    """Finalize actual provider counts only after all D-22 delivery gates pass."""
    finalized = _aware(
        finalized_at or datetime.now(timezone.utc),
        "finalized_at",
    )
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    return allowance_repo.finalize_allowance(
        beneficiary_id=beneficiary,
        effect_id=_effect_digest(beneficiary, effect_id),
        technical_validation_passed=technical_validation_passed,
        safety_check_passed=safety_check_passed,
        durable_result_stored=durable_result_stored,
        stable_replay_readable=stable_replay_readable,
        finalized_at=finalized,
        table=table,
    )


def restore_user_allowance(
    *,
    beneficiary_id: str,
    effect_id: str,
    technical_validation_passed: bool,
    safety_check_passed: bool,
    durable_result_stored: bool,
    stable_replay_readable: bool,
    restored_at: datetime | None = None,
    table: object | None = None,
) -> allowance_repo.FinalizationResult:
    """Restore an undelivered user reservation without erasing provider cost."""
    restored = _aware(
        restored_at or datetime.now(timezone.utc),
        "restored_at",
    )
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    return allowance_repo.restore_allowance(
        beneficiary_id=beneficiary,
        effect_id=_effect_digest(beneficiary, effect_id),
        technical_validation_passed=technical_validation_passed,
        safety_check_passed=safety_check_passed,
        durable_result_stored=durable_result_stored,
        stable_replay_readable=stable_replay_readable,
        restored_at=restored,
        table=table,
    )


def release_unknown_cost_allowance(
    *,
    beneficiary_id: str,
    effect_id: str,
    released_at: datetime | None = None,
    table: object | None = None,
) -> allowance_repo.ReleaseResult:
    """Restore a reservation with no usage evidence, its cost at the ceiling."""
    released = _aware(
        released_at or datetime.now(timezone.utc),
        "released_at",
    )
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    return allowance_repo.release_unknown_cost(
        beneficiary_id=beneficiary,
        effect_id=_effect_digest(beneficiary, effect_id),
        released_at=released,
        table=table,
    )


def week_exhausted(
    *,
    beneficiary_id: str,
    plan_id: BillingPlanId | str,
    allowance_version: int,
    observed_at: datetime,
    table: object | None = None,
) -> bool:
    """Whether the week `observed_at` falls in has nothing left to reserve.

    Finalized and still-reserved tokens both count as used; either dimension
    reaching its budget is enough. A week that is not yet exhausted may still
    refuse a reservation, which asks for the request's own size.
    """
    observed = _aware(observed_at, "observed_at")
    budget = plan_allowance_budget(plan_id, allowance_version=allowance_version)
    counter = allowance_repo.get_allowance_counter(
        beneficiary_id=_required_text(beneficiary_id, "beneficiary_id"),
        week=zurich_week(observed),
        table=table,
    )
    values: dict[str, object] = {} if counter is None else counter
    used_input = _exact_count(
        values.get("finalized_input_tokens", 0), "finalized_input_tokens"
    ) + _exact_count(values.get("reserved_input_tokens", 0), "reserved_input_tokens")
    used_output = _exact_count(
        values.get("finalized_output_tokens", 0), "finalized_output_tokens"
    ) + _exact_count(values.get("reserved_output_tokens", 0), "reserved_output_tokens")
    return used_input >= budget.input_tokens or used_output >= budget.output_tokens


def week_allowance_version(
    *,
    beneficiary_id: str,
    plan_id: BillingPlanId | str,
    observed_at: datetime,
    table: object | None = None,
) -> int:
    """The allowance version a new question in this week is charged under (#512).

    The week's counter keeps the plan and budget it was last charged under, at
    a version, and refuses a reservation that brings a different plan at the
    same version. A question under the counter's plan carries its version; one
    under another plan (the student's plan changed inside the week) carries the
    next, which moves the counter to the new plan's budget and keeps everything
    already used this week. The first question of a week carries 1.
    """
    observed = _aware(observed_at, "observed_at")
    counter = allowance_repo.get_allowance_counter(
        beneficiary_id=_required_text(beneficiary_id, "beneficiary_id"),
        week=zurich_week(observed),
        table=table,
    )
    if counter is None:
        return 1
    version = _exact_count(counter["allowance_version"], "allowance_version", positive=True)
    budget = plan_allowance_budget(plan_id, allowance_version=version)
    same = (
        counter["plan_id"] == str(budget.plan_id)
        and counter["budget_input_tokens"] == budget.input_tokens
        and counter["budget_output_tokens"] == budget.output_tokens
    )
    return version if same else version + 1


def _used_percent(used: int, budget: int) -> float:
    return round((used / budget) * 100, 4)


def get_allowance_projection(
    *,
    beneficiary_id: str,
    plan_id: BillingPlanId | str,
    allowance_version: int,
    observed_at: datetime | None = None,
    viewer_role: str,
    table: object | None = None,
) -> dict[str, Any]:
    """Project remaining allowance for parents or exact content-free evidence for admins."""
    role = _required_text(viewer_role, "viewer_role")
    if role not in {"parent", "admin"}:
        raise ValueError("allowance projection requires parent or admin viewer")
    observed = _aware(
        observed_at or datetime.now(timezone.utc),
        "observed_at",
    )
    beneficiary = _required_text(beneficiary_id, "beneficiary_id")
    week = zurich_week(observed)
    budget = plan_allowance_budget(
        plan_id, allowance_version=allowance_version
    )
    try:
        counter = allowance_repo.get_allowance_counter(
            beneficiary_id=beneficiary,
            week=week,
            table=table,
        )
    except Exception:
        raise ValueError("allowance projection is temporarily unavailable") from None

    counter_values: dict[str, object] = {} if counter is None else counter
    finalized_input = _exact_count(counter_values.get("finalized_input_tokens", 0), "finalized_input_tokens")
    finalized_output = _exact_count(counter_values.get("finalized_output_tokens", 0), "finalized_output_tokens")
    reserved_input = _exact_count(counter_values.get("reserved_input_tokens", 0), "reserved_input_tokens")
    reserved_output = _exact_count(counter_values.get("reserved_output_tokens", 0), "reserved_output_tokens")
    input_used = finalized_input + reserved_input
    output_used = finalized_output + reserved_output
    input_remaining = max(0, budget.input_tokens - input_used)
    output_remaining = max(0, budget.output_tokens - output_used)
    identity = week.identity
    projection: dict[str, Any] = {
        "schemaVersion": "allowance_projection.v1",
        "beneficiaryId": beneficiary,
        "planId": str(budget.plan_id),
        "allowanceVersion": budget.allowance_version,
        "weekIdentity": identity,
        "window": {
            "start": week.window_start.isoformat(),
            "end": week.window_end.isoformat(),
        },
        "input": {
            "budgetTokens": budget.input_tokens,
            "remainingTokens": input_remaining,
            "usedPercent": _used_percent(input_used, budget.input_tokens),
        },
        "output": {
            "budgetTokens": budget.output_tokens,
            "remainingTokens": output_remaining,
            "usedPercent": _used_percent(output_used, budget.output_tokens),
        },
    }
    if role == "parent":
        return projection

    try:
        evidence = allowance_repo.list_provider_usage_evidence(
            beneficiary_id=beneficiary,
            week_identity=identity,
            table=table,
        )
    except Exception:
        raise ValueError("allowance projection is temporarily unavailable") from None
    projection.update(
        {
            "exactUsage": {
                "finalizedInputTokens": finalized_input,
                "finalizedOutputTokens": finalized_output,
                "reservedInputTokens": reserved_input,
                "reservedOutputTokens": reserved_output,
            },
            "providerCost": {
                "inputTokens": _exact_count(
                    counter_values.get("provider_cost_input_tokens", 0),
                    "provider_cost_input_tokens",
                ),
                "outputTokens": _exact_count(
                    counter_values.get("provider_cost_output_tokens", 0),
                    "provider_cost_output_tokens",
                ),
            },
            "providerEvidence": [
                item.model_dump(mode="json", by_alias=True) for item in evidence
            ],
        }
    )
    return projection


__all__ = [
    "finalize_token_allowance",
    "get_allowance_projection",
    "plan_allowance_budget",
    "record_provider_usage",
    "reserve_token_allowance",
    "restore_user_allowance",
    "week_exhausted",
    "week_identity",
]

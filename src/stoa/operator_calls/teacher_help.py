"""How many teacher-help requests a student has each week: read it, and set it.

The figure the request route itself goes by: the student's weekly cases, how
many this Zurich week has admitted, and when the week starts over, read the way
admission reads them (`teacher_support_allowance_service`). Text answers at the
top level, online classrooms under `classroom` (#482: two weekly allowances). Beside it, the two
other things that decide whether a request made now is taken: the account's
status and the student's effective usage period.

Setting the figures mirrors the console's `PUT /admin/teacher-support/allowances/{id}`
through the same service, which writes the console's account event. A dry run only
reads, and a real run needs the version the dry run showed.
"""

from __future__ import annotations

from typing import Any

from stoa.db import table as db_table
from stoa.db.repositories import account_deletion_repo, user_repo
from stoa.operator_calls import accounts, catalog
from stoa.operator_calls.catalog import (
    GetTeacherHelpAllowanceArguments,
    SetTeacherHelpAllowanceArguments,
)
from stoa.operator_calls.outcome import OperatorCallRefused, Outcome
from stoa.services import teacher_support_allowance_service as allowance
from stoa.services import usage_period
from stoa.services.account_errors import AccountErrorCode, AccountViolation


def _student(number: str, *, table: object) -> tuple[str, dict[str, Any]]:
    """The student id and profile behind a number; refused for anyone else."""
    account_id = accounts.account_id_by_number(number, table=table)
    profile = user_repo.get_user(account_id, table=table) if account_id else None
    if not profile or account_deletion_repo.is_deletion_tombstone(profile):
        raise AccountViolation(AccountErrorCode.ACCOUNT_NOT_FOUND)
    if str(profile.get("role") or "") != "student":
        raise AccountViolation(AccountErrorCode.ACCOUNT_NOT_A_STUDENT)
    return account_id, dict(profile)


def get_teacher_help_allowance(arguments: GetTeacherHelpAllowanceArguments) -> Outcome:
    table = db_table.table()
    number = arguments.accountNumber.strip().upper()
    student_id, profile = _student(number, table=table)
    try:
        standing = allowance.get_student_teacher_support_standing(
            beneficiary_id=student_id, table=table
        )
        included = any(
            standing[mode]["blockedReason"] != "teacher_support_not_included"
            for mode in allowance.MODES
        )
        projection = (
            allowance.get_teacher_support_projection(beneficiary_id=student_id, table=table)
            if included
            else None
        )
        assigned = allowance.read_administered_weekly_cases(student_id, table=table)
    except ValueError:
        raise OperatorCallRefused(
            "temporarily_unavailable",
            f"The teacher-help allowance of {number} cannot be read right now; try again.",
            target_type="account",
            target_id=student_id,
        ) from None
    period = usage_period.effective_for_student(student_id, profile=profile, table=table)
    account_status = str(profile.get("account_status") or "")

    # Why a request made now would be refused, in the order the route checks.
    account_blocked: list[str] = []
    if account_status != "active":
        account_blocked.append("account_not_active")
    if not usage_period.allows_new_usage(period):
        account_blocked.append("usage_period_ended")

    def blocked_for(mode: str) -> list[str]:
        reason = standing[mode]["blockedReason"]
        return [*account_blocked, *([str(reason)] if reason else [])]

    blocked = blocked_for(allowance.TEXT)
    classroom_blocked = blocked_for(allowance.CLASSROOM)
    classroom_counts = projection["classroom"] if projection else {"admittedCases": 0}

    return Outcome(
        {
            "accountNumber": number,
            "userId": student_id,
            "accountStatus": account_status,
            "usagePeriod": {
                "endsOn": period.ends_on.isoformat() if period.ends_on else None,
                "state": period.state.value,
            },
            "weekIdentity": projection["weekIdentity"] if projection else None,
            "weeklyCases": standing["weeklyCases"],
            "usedCases": projection["admittedCases"] if projection else 0,
            "remainingCases": standing["remainingCases"],
            "resetsAt": standing["resetsAt"],
            # Where the weekly figure comes from: a parent's purchase (its plan)
            # or the figure assigned to the student, by default or by an administrator.
            "planId": projection["planId"] if projection else None,
            "assignedWeeklyCases": {
                "weeklyCases": assigned.weekly_cases,
                "weeklyClassroomCases": assigned.weekly_classroom_cases,
                "source": assigned.source,
            },
            "canRequestNow": not blocked,
            "blockedReasons": blocked,
            # Online classrooms, counted apart from the text answers above.
            "classroom": {
                "weeklyCases": standing["classroom"]["weeklyCases"],
                "usedCases": classroom_counts["admittedCases"],
                "remainingCases": standing["classroom"]["remainingCases"],
                "canRequestNow": not classroom_blocked,
                "blockedReasons": classroom_blocked,
            },
        },
        "account",
        student_id,
        f"week:{projection['weekIdentity'] if projection else '-'};"
        f"used:{projection['admittedCases'] if projection else 0}",
    )


EXPECTED_VERSION_REQUIRED = "expected_version_required"


def _used_this_week(student_id: str, *, table: object) -> dict[str, int | None]:
    """Cases admitted this week by way; None for a way whose figure is 0, which counts none."""
    standing = allowance.get_student_teacher_support_standing(
        beneficiary_id=student_id, table=table
    )
    included = {
        mode: standing[mode]["blockedReason"] != "teacher_support_not_included"
        for mode in allowance.MODES
    }
    if not any(included.values()):
        return dict.fromkeys(allowance.MODES)
    projection = allowance.get_teacher_support_projection(beneficiary_id=student_id, table=table)
    used = {
        allowance.TEXT: projection["admittedCases"],
        allowance.CLASSROOM: projection["classroom"]["admittedCases"],
    }
    return {mode: used[mode] if included[mode] else None for mode in allowance.MODES}


def set_teacher_help_allowance(arguments: SetTeacherHelpAllowanceArguments) -> Outcome:
    dry = arguments.dryRun
    reason = arguments.reason.strip()
    table = db_table.table()
    number = arguments.accountNumber.strip().upper()
    student_id, _ = _student(number, table=table)

    def refuse(code: str, why: str) -> OperatorCallRefused:
        return OperatorCallRefused(
            code,
            f"{'Would be refused' if dry else 'Refused'}: student {number}. {why} "
            f"Nothing {'would be' if dry else 'was'} changed.",
            target_type="account",
            target_id=student_id,
            evidence=f"reason:{reason}",
        )

    if arguments.expectedVersion is None and not dry:
        raise refuse(
            EXPECTED_VERSION_REQUIRED,
            "A real run passes the version the dry run showed as expectedVersion.",
        )
    try:
        before = allowance.read_administered_weekly_cases(student_id, table=table)
        paid = allowance.paid_grant_applies(student_id, table=table)
        used = _used_this_week(student_id, table=table)
    except ValueError:
        raise refuse(
            "temporarily_unavailable",
            "The teacher-help allowance cannot be read right now; try again.",
        ) from None
    version = before.state_version or 0
    conflict = "The figures changed since they were read. Run the dry run again."
    if arguments.expectedVersion is not None and arguments.expectedVersion != version:
        raise refuse(AccountErrorCode.ALLOWANCE_VERSION_CONFLICT.value, conflict)

    text = before.weekly_cases if arguments.weeklyCases is None else arguments.weeklyCases
    classroom = (
        before.weekly_classroom_cases
        if arguments.weeklyClassroomCases is None
        else arguments.weeklyClassroomCases
    )

    def view(text_cases: int, classroom_cases: int) -> dict[str, object]:
        figures = {allowance.TEXT: text_cases, allowance.CLASSROOM: classroom_cases}
        left = {
            mode: None if paid or spent is None else max(figures[mode] - spent, 0)
            for mode, spent in used.items()
        }
        return {
            "weeklyCases": text_cases,
            "weeklyClassroomCases": classroom_cases,
            "remainingCases": left[allowance.TEXT],
            "remainingClassroomCases": left[allowance.CLASSROOM],
        }

    shift = (
        f"text answers {before.weekly_cases} to {text}, online classrooms "
        f"{before.weekly_classroom_cases} to {classroom} a week"
    )
    note = (
        " A parent's purchase sets this student's week, so these figures do not apply "
        "while it stands."
        if paid
        else ""
    )
    facts: dict[str, object] = {
        "accountNumber": number,
        "userId": student_id,
        "appliesNow": not paid,
        "before": {
            **view(before.weekly_cases, before.weekly_classroom_cases),
            "source": before.source,
            "version": version,
        },
    }
    after = {**view(text, classroom), "source": "administrator"}
    evidence = (
        f"weekly_cases={before.weekly_cases}->{text};"
        f"weekly_classroom_cases={before.weekly_classroom_cases}->{classroom};reason:{reason}"
    )
    if dry:
        return Outcome(
            {
                "dryRun": True,
                "summary": (
                    f"Would set student {number}: {shift}.{note} Pass "
                    f"expectedVersion={version} to do it. Nothing was changed."
                ),
                **facts,
                "after": after,
            },
            "account",
            student_id,
            f"would_set:{evidence}",
        )

    try:
        written = allowance.administer_weekly_cases(
            student_id,
            text,
            weekly_classroom_cases=classroom,
            actor_id=catalog.OPERATOR_ACTOR_ID,
            actor_role="operator",
            expected_version=version,
            table=table,
        )
    except AccountViolation as exc:
        if exc.code is not AccountErrorCode.ALLOWANCE_VERSION_CONFLICT:
            raise
        raise refuse(AccountErrorCode.ALLOWANCE_VERSION_CONFLICT.value, conflict) from exc
    return Outcome(
        {
            "dryRun": False,
            "summary": f"Set student {number}: {shift}.{note}",
            **facts,
            "after": {**after, "version": written},
        },
        "account",
        student_id,
        evidence,
    )

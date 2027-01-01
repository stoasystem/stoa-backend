"""The parent-student link operations an agent may run: link and unlink.

Each mirrors an admin console route - `POST /admin/users/parent-links` and
`POST /admin/parent-links/revoke` - by calling the same service with the same
rules: an administrator's link starts active and asks nobody to confirm, both
accounts must be active to be linked, and a link whose account is no longer
usable can still be closed. The console's account event is written too, naming
`operator:agent_mcp`.

A link is data visibility, and a parent's usage period reaches its current
children. So both operations answer with the student's effective usage period
before and after, judged by the service's own rule over the parents the student
would have. A dry run writes nothing but the audit row of every operator call.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from stoa.db import table as db_table
from stoa.db.repositories import account_deletion_repo, parent_link_repo, user_repo
from stoa.operator_calls import accounts, catalog
from stoa.operator_calls.account_event import record_account_event
from stoa.operator_calls.catalog import LinkParentStudentArguments, UnlinkParentStudentArguments
from stoa.operator_calls.outcome import OperatorCallRefused, Outcome
from stoa.operator_calls.usage_periods import effective_view
from stoa.services import current_relationship, parent_link_service, usage_period
from stoa.services.account_errors import AccountErrorCode
from stoa.services.parent_link_service import ParentLinkErrorCode


ROLE_MISMATCH = "account_role_mismatch"
EXPECTED_LINK_VERSION_REQUIRED = "expected_link_version_required"

_BLOCKED = {
    ParentLinkErrorCode.LINK_ALREADY_ACTIVE: "They are already linked.",
    ParentLinkErrorCode.LINK_REQUEST_PENDING: (
        "A link request between them is still waiting for the other side's answer; it "
        "has to be answered or expire first."
    ),
    ParentLinkErrorCode.LINK_ALREADY_EXISTS: (
        "A link is stored whose two sides disagree. Close it with unlink_parent_student "
        "if one side is active, then link them again."
    ),
}


@dataclass(frozen=True, slots=True)
class _Pair:
    """A parent and a student named by number, and how a refusal about them reads."""

    dry: bool
    parent_number: str
    student_number: str
    parent_id: str
    student_id: str
    parent: Mapping[str, Any]
    student: Mapping[str, Any]

    @property
    def evidence(self) -> str:
        return f"parent-link:{self.parent_id}->{self.student_id}"

    @property
    def named(self) -> dict[str, object]:
        return {
            "parent": {"accountNumber": self.parent_number, "userId": self.parent_id},
            "student": {"accountNumber": self.student_number, "userId": self.student_id},
        }

    def refuse(self, code: str, why: str) -> OperatorCallRefused:
        return OperatorCallRefused(
            code,
            f"{'Would be refused' if self.dry else 'Refused'}: parent {self.parent_number} "
            f"and student {self.student_number}. {why} "
            f"Nothing {'would be' if self.dry else 'was'} changed.",
            target_type="account",
            target_id=self.student_id,
            evidence=self.evidence,
        )


def _profile(number: str, role: str, *, table: object) -> tuple[str, Mapping[str, Any]]:
    account_id = accounts.account_id_by_number(number, table=table)
    profile = user_repo.get_user(account_id, table=table) if account_id else None
    if not profile or account_deletion_repo.is_deletion_tombstone(profile):
        raise OperatorCallRefused(
            AccountErrorCode.ACCOUNT_NOT_FOUND.value,
            f"Refused: there is no account {number}. Nothing was changed.",
        )
    if str(profile.get("role") or "") != role:
        raise OperatorCallRefused(
            ROLE_MISMATCH,
            f"Refused: account {number} is not a {role} account. Nothing was changed.",
            target_type="account",
            target_id=account_id,
        )
    return account_id, profile


def _pair(
    arguments: LinkParentStudentArguments | UnlinkParentStudentArguments, *, table: object
) -> _Pair:
    parent_number = arguments.parentAccountNumber.strip().upper()
    student_number = arguments.studentAccountNumber.strip().upper()
    parent_id, parent = _profile(parent_number, current_relationship.ROLE_PARENT, table=table)
    student_id, student = _profile(student_number, current_relationship.ROLE_STUDENT, table=table)
    return _Pair(
        dry=arguments.dryRun,
        parent_number=parent_number,
        student_number=student_number,
        parent_id=parent_id,
        student_id=student_id,
        parent=parent,
        student=student,
    )


def _usage_change(pair: _Pair, *, linked: bool, table: object) -> dict[str, object]:
    """The student's effective period now, and with this parent linked or not."""
    now = current_relationship.parents_of(pair.student_id, table=table)
    others = [verdict for verdict in now if verdict.parent_id != pair.parent_id]
    after = (
        [
            *others,
            current_relationship.Verdict(
                current_relationship.Standing.CURRENT, pair.parent_id, pair.student_id
            ),
        ]
        if linked
        else others
    )
    before_view, after_view = (
        effective_view(
            usage_period.effective_for_student(
                pair.student_id,
                profile=pair.student,
                parents=parents,
                parent_profiles={pair.parent_id: pair.parent},
                table=table,
            )
        )
        for parents in (now, after)
    )
    return {"before": before_view, "after": after_view, "changes": before_view != after_view}


def _usage_sentence(change: Mapping[str, Any]) -> str:
    def said(view: Mapping[str, Any]) -> str:
        return f"{view['endsOn']} ({view['state']})" if view["endsOn"] else "none"

    if not change["changes"]:
        return f"The student's effective usage period stays {said(change['after'])}."
    return (
        f"The student's effective usage period goes from {said(change['before'])} "
        f"to {said(change['after'])}."
    )


def link_parent_student(arguments: LinkParentStudentArguments) -> Outcome:
    table = db_table.table()
    pair = _pair(arguments, table=table)

    for number, account_id, profile, role in (
        (pair.parent_number, pair.parent_id, pair.parent, current_relationship.ROLE_PARENT),
        (pair.student_number, pair.student_id, pair.student, current_relationship.ROLE_STUDENT),
    ):
        if not current_relationship.usable_account(profile, account_id, role):
            raise pair.refuse(
                AccountErrorCode.ACCOUNT_STATE_INVALID.value,
                f"Account {number} is {profile.get('account_status') or 'in no known state'}; "
                "only active accounts are linked, so an invited one is activated first.",
            )
        try:
            account_deletion_repo.require_active_account_fence(account_id, table=table)
        except account_deletion_repo.AccountDeletionConflict as exc:
            raise pair.refuse(
                AccountErrorCode.ACCOUNT_STATE_INVALID.value,
                f"Account {number} is being deleted or cannot be written.",
            ) from exc

    blocked = parent_link_service.assignment_blocker(pair.parent_id, pair.student_id, table=table)
    if blocked is not None:
        raise pair.refuse(blocked.value, _BLOCKED[blocked])

    usage = _usage_change(pair, linked=True, table=table)
    if pair.dry:
        return Outcome(
            {
                "dryRun": True,
                "summary": (
                    f"Would link parent {pair.parent_number} and student {pair.student_number}, "
                    "active at once: the parent would see the student's learning data. "
                    f"{_usage_sentence(usage)} Nothing was changed."
                ),
                **pair.named,
                "studentUsagePeriod": usage,
            },
            "account",
            pair.student_id,
            f"would_link:{pair.evidence}",
        )

    try:
        link = parent_link_service.assign_link(
            parent_id=pair.parent_id,
            student_id=pair.student_id,
            actor_id=catalog.OPERATOR_ACTOR_ID,
        )
    except parent_link_repo.ParentLinkConflict as exc:
        raise pair.refuse(
            ParentLinkErrorCode.LINK_ALREADY_EXISTS.value,
            "The link or one of the accounts changed while it was written. Run the dry "
            "run again.",
        ) from exc
    record_account_event(
        target_id=pair.student_id,
        event_type="parent_link_assigned",
        action="assign_parent_link",
        reason_code=str(link["relationship"]),
        evidence=pair.evidence,
    )
    return Outcome(
        {
            "dryRun": False,
            "summary": (
                f"Linked parent {pair.parent_number} and student {pair.student_number}. "
                f"{_usage_sentence(usage)}"
            ),
            **pair.named,
            "linkVersion": link["link_updated_at"],
            "studentUsagePeriod": usage,
        },
        "account",
        pair.student_id,
        pair.evidence,
    )


def unlink_parent_student(arguments: UnlinkParentStudentArguments) -> Outcome:
    table = db_table.table()
    pair = _pair(arguments, table=table)
    reason = arguments.reason.strip()

    if not pair.dry and arguments.expectedLinkVersion is None:
        raise pair.refuse(
            EXPECTED_LINK_VERSION_REQUIRED,
            "A real run passes the linkVersion the dry run showed as expectedLinkVersion.",
        )
    link = current_relationship.open_link(pair.parent_id, pair.student_id, table=table)
    if link is None:
        raise pair.refuse(
            ParentLinkErrorCode.LINK_NOT_OPEN.value, "There is no active link between them."
        )
    version = link.version or ""
    if arguments.expectedLinkVersion is not None and arguments.expectedLinkVersion != version:
        raise pair.refuse(
            ParentLinkErrorCode.LINK_REVOKE_CONFLICT.value,
            "The link changed since it was read. Run the dry run again.",
        )

    usage = _usage_change(pair, linked=False, table=table)
    if pair.dry:
        return Outcome(
            {
                "dryRun": True,
                "summary": (
                    f"Would end the link of parent {pair.parent_number} and student "
                    f"{pair.student_number}: the parent would no longer see the student's "
                    f"learning data. {_usage_sentence(usage)} Pass the linkVersion as "
                    "expectedLinkVersion to do it. Nothing was changed."
                ),
                **pair.named,
                "linkVersion": version,
                "studentUsagePeriod": usage,
            },
            "account",
            pair.student_id,
            f"would_unlink:{pair.evidence}",
        )

    try:
        closed = current_relationship.revoke(
            pair.parent_id, pair.student_id, actor_id=catalog.OPERATOR_ACTOR_ID, table=table
        )
    except parent_link_repo.ParentLinkConflict as exc:
        raise pair.refuse(
            ParentLinkErrorCode.LINK_REVOKE_CONFLICT.value,
            "The link changed while it was being closed. Run the dry run again.",
        ) from exc
    if closed is None:
        raise pair.refuse(
            ParentLinkErrorCode.LINK_NOT_OPEN.value, "There is no active link between them."
        )
    record_account_event(
        target_id=pair.student_id,
        event_type="parent_link_revoked",
        action="revoke_parent_link",
        reason_code=reason,
        evidence=pair.evidence,
    )
    return Outcome(
        {
            "dryRun": False,
            "summary": (
                f"Ended the link of parent {pair.parent_number} and student "
                f"{pair.student_number}. {_usage_sentence(usage)}"
            ),
            **pair.named,
            "linkVersion": closed.version,
            "studentUsagePeriod": usage,
        },
        "account",
        pair.student_id,
        pair.evidence,
    )

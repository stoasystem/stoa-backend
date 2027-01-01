"""The console's one row per administrator write against an account, named for the operator."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from stoa.db.repositories import security_audit_repo
from stoa.operator_calls import catalog


def record_account_event(
    *, target_id: str, event_type: str, action: str, reason_code: str, evidence: str
) -> None:
    security_audit_repo.append_event(
        target_id,
        {
            "event_id": f"event_{uuid4().hex}",
            "event_type": event_type,
            "actor_id": catalog.OPERATOR_ACTOR_ID,
            "actor_role": "operator",
            "target_id": target_id,
            "target_type": "account",
            "action": action,
            "created_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
            "reason_code": reason_code[:200],
            "evidence_reference": evidence[:400],
        },
    )

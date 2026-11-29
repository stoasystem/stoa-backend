"""Whether a student may ask by voice: one switch per student (#476, part of #469; #722).

Off until someone turns it on. The student may change their own, and so may
any parent currently in a relationship with them; it is one value, and the
last change wins. Every change is recorded - who, when, the new value - and
that record is the consent.

It is read as stored: a student with no linked parent may turn it on
themselves, and a switch a parent left on stays on after that parent is no
longer linked, until the student or another parent turns it off (#722, the
user's decision of 2026-11-29; before, it counted as on only while a parent
was linked).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from stoa.db.repositories import voice_question_consent_repo
from stoa.services.current_relationship import Verdict


@dataclass(frozen=True, slots=True)
class VoiceQuestionSwitch:
    """The switch as a parent sees it. `changed_by`/`changed_at` are unset until the first change."""

    allowed: bool
    changed_by: str | None = None
    changed_at: str | None = None


class RelationshipNotCurrent(RuntimeError):
    """The parent asked on a relationship that no longer holds."""


class AccountNotWritable(RuntimeError):
    """The student's own change was refused: their account is being deleted."""


def _switch(row: dict[str, Any] | None) -> VoiceQuestionSwitch:
    if row is None:
        return VoiceQuestionSwitch(allowed=False)
    return VoiceQuestionSwitch(
        allowed=row.get("allowed") is True,
        changed_by=str(row.get("changed_by") or "") or None,
        changed_at=str(row.get("changed_at") or "") or None,
    )


def for_parent(student_id: str, *, table: Any | None = None) -> VoiceQuestionSwitch:
    """The switch for a parent already authorized on this child: as stored, off if never set."""
    return _switch(voice_question_consent_repo.get_state(student_id, table=table))


def set_by_parent(
    relationship: Verdict,
    allowed: bool,
    *,
    now: str | None = None,
    table: Any | None = None,
) -> VoiceQuestionSwitch:
    """Record one parent's change, conditioned on the relationship they were authorized on."""
    if not relationship.is_current or not relationship.version:
        raise RelationshipNotCurrent("relationship is not current")
    try:
        row = voice_question_consent_repo.record_change(
            student_id=relationship.student_id,
            parent_id=relationship.parent_id,
            allowed=allowed,
            changed_at=now or datetime.now(UTC).isoformat(),
            change_id=uuid4().hex,
            relationship_version=relationship.version,
            table=table,
        )
    except voice_question_consent_repo.VoiceConsentConflict as exc:
        raise RelationshipNotCurrent(str(exc)) from exc
    return _switch(row)


def set_by_student(
    student_id: str,
    allowed: bool,
    *,
    now: str | None = None,
    table: Any | None = None,
) -> VoiceQuestionSwitch:
    """Record the student's own change (#722). `AccountNotWritable` when their account is closing."""
    try:
        row = voice_question_consent_repo.record_student_change(
            student_id=student_id,
            allowed=allowed,
            changed_at=now or datetime.now(UTC).isoformat(),
            change_id=uuid4().hex,
            table=table,
        )
    except voice_question_consent_repo.VoiceConsentConflict as exc:
        raise AccountNotWritable(str(exc)) from exc
    return _switch(row)


def allowed_for_student(student_id: str, *, table: Any | None = None) -> bool:
    """Whether the student may ask by voice now: the switch as it stands, off if never set."""
    row = voice_question_consent_repo.get_state(student_id, table=table)
    return row is not None and row.get("allowed") is True

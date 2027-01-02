"""The "something happened" entry: one happening in, everything it means out.

`happened` looks up what the happening's kind tells, to whom, in which words and
under which fixed id, and hands that to the bell (`_bell.create_event`), which
fans out to realtime and push, and to the email channel (`_email`) for the three
kinds that also go out by email: an offer to a teacher, a request waiting while
a teacher is away (#866) and a weekly report (#687). It never raises to the caller: a failure is logged with the
happening's event type and the exception type only, never its text, which can
carry a student's content (#79).

`happened` hands back nothing, except for a weekly report: its service records
on the report what became of the email, so it is told (`EmailResult`).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from typing import Any, overload

from stoa.aws import Kind
from stoa.db.dynamodb import stored_int
from stoa.db.repositories import account_deletion_repo, notification_repo
from stoa.services import (
    curriculum_service,
    learning_profile_service,
    message_catalog,
)
from stoa.services.email_unsubscribe import EmailKind
from stoa.services.notifications import _bell, _email, _preferences
from stoa.services.notifications._email import EmailOutcome, EmailResult
from stoa.services.notifications._common import (
    ROLE_MESSAGE_STORED_LOCALE,
    ROLE_MESSAGES,
    best_effort_disabled,
    recipient_locale,
    safe_text,
)
from stoa.services.notifications._happenings import (
    Happening,
    HelpOfferClosed,
    HelpOffered,
    HelpRequestExpired,
    HelpWaitsForAwayTeacher,
    ModerationCaseOpened,
    ModerationCaseUpdated,
    SubscriptionRequestChanged,
    TeacherPausedAfterLapse,
    TeacherReplied,
    TeacherTookHelpRequest,
    WeeklyReportReady,
)

logger = _bell.logger

#: A teacher gets at most one email about a waiting request in this long (#866).
WAITING_EMAIL_INTERVAL = timedelta(hours=1)


@overload
def happened(happening: WeeklyReportReady) -> EmailResult: ...
@overload
def happened(happening: Happening) -> None: ...
def happened(happening: Happening) -> EmailResult | None:
    """Tell everyone a happening concerns, on every channel it goes out on; never raises."""
    try:
        return _HANDLERS[type(happening)](happening)
    except Exception as exc:  # noqa: BLE001 - best effort by contract
        logger.warning(
            "Best-effort notification failed: event_type=%s error=%s",
            getattr(happening, "event_type", None),
            type(exc).__name__,
        )
        if isinstance(happening, WeeklyReportReady):
            return EmailResult(EmailOutcome.FAILED, exc)
        return None


def _role_message_text(message_key: str, params: Mapping[str, Any]) -> dict[str, Any]:
    """The `create_event` arguments for a role message, its stored text in English."""
    title, summary = ROLE_MESSAGES[message_key](params, ROLE_MESSAGE_STORED_LOCALE)
    return {
        "title": title,
        "summary": summary,
        "message_key": message_key,
        "message_params": dict(params),
    }


def _teacher_took(happening: TeacherTookHelpRequest) -> None:
    """The student hears a teacher took their chat help request (#65), once.

    For the classroom it tells the student to enter it (#480).
    """
    conversation = happening.conversation
    student_id = str(conversation.get("student_id") or "")
    request_id = str(conversation.get("escalation_request_id") or "")
    locale = recipient_locale(student_id)
    _bell.create_event_safe(
        recipient_id=student_id,
        recipient_role="student",
        event_type=happening.event_type,
        target_type="conversation",
        target_id=str(conversation.get("conversation_id") or ""),
        title=message_catalog.text("teacher_help.takeover.title", locale),
        summary=message_catalog.text(
            "teacher_help.takeover.summary_classroom"
            if happening.mode == "classroom"
            else "teacher_help.takeover.summary",
            locale,
        ),
        metadata={
            "request_id": request_id,
            "teacher_id": happening.teacher_id,
            "mode": happening.mode,
        },
        actor_id=happening.teacher_id,
        actor_role="teacher",
        owner_id=student_id,
        account_fence_generation=conversation.get("account_fence_generation"),
        event_id=happening.event_id,
    )


def _teacher_replied(happening: TeacherReplied) -> None:
    """The student hears a teacher answered in their conversation (#65), once per reply.

    A reply never takes the request (#479): the take-over was its own happening.
    """
    conversation = happening.conversation
    student_id = str(conversation.get("student_id") or "")
    locale = recipient_locale(student_id)
    _bell.create_event_safe(
        recipient_id=student_id,
        recipient_role="student",
        event_type=happening.event_type,
        target_type="conversation",
        target_id=str(conversation.get("conversation_id") or ""),
        title=message_catalog.text("teacher_help.reply.title", locale),
        summary=message_catalog.text("teacher_help.reply.summary", locale),
        metadata={
            "request_id": str(conversation.get("escalation_request_id") or ""),
            "teacher_id": happening.teacher_id,
        },
        actor_id=happening.teacher_id,
        actor_role="teacher",
        owner_id=student_id,
        account_fence_generation=conversation.get("account_fence_generation"),
        event_id=happening.event_id,
    )


def _request_expired(happening: HelpRequestExpired) -> None:
    """The student hears their request for a teacher expired (#87), once.

    It says the week's case came back only when it went back into the current
    week: a request that crossed into a new week returns its case to the week
    it was asked in, which the student can no longer use.
    """
    conversation = happening.conversation
    student_id = str(conversation.get("student_id") or "")
    request_id = str(conversation.get("escalation_request_id") or "")
    locale = recipient_locale(student_id)
    _bell.create_event_safe(
        recipient_id=student_id,
        recipient_role="student",
        event_type=happening.event_type,
        target_type="conversation",
        target_id=str(conversation.get("conversation_id") or ""),
        title=message_catalog.text("teacher_help.expired.title", locale),
        summary=message_catalog.text(
            "teacher_help.expired.summary_returned"
            if happening.case_returned
            else "teacher_help.expired.summary",
            locale,
        ),
        metadata={"request_id": request_id},
        actor_role="system",
        owner_id=student_id,
        account_fence_generation=conversation.get("account_fence_generation"),
        event_id=happening.event_id,
    )


def _help_offered(happening: HelpOffered) -> None:
    """The teacher hears a chat help request waits for them (#141).

    Every offer, the first and each re-offer, leaves one bell notification,
    which the teacher cannot switch off, and - unless they switched it off -
    one reminder email. Both are in the teacher's own language and name the
    subject and nothing of the student. Neither ever fails the offer: a failed
    send is logged with its exception type only.

    A ``standing`` offer is one made again to a teacher who let it lapse,
    because nobody else is free (#391). It stays open until the request
    expires, so its notification says the request still waits for them rather
    than naming minutes, and no email is sent: they had one with the first.
    """
    conversation = happening.conversation
    teacher_id = happening.teacher_id
    request_id = str(conversation.get("escalation_request_id") or "")
    locale = recipient_locale(teacher_id)
    subject_name = learning_profile_service.subject_name(conversation.get("subject"), locale)
    summary = (
        message_catalog.text("teacher_help.dispatched.summary_standing", locale, subject=subject_name)
        if happening.standing
        else message_catalog.text(
            "teacher_help.dispatched.summary",
            locale,
            subject=subject_name,
            minutes=happening.accept_minutes,
        )
    )
    metadata: dict[str, Any] = {
        "request_id": request_id,
        "dispatch_id": happening.dispatch_id,
        "deadline_at": happening.deadline_at,
    }
    # Kept so a closed offer's summary can still name it (#455).
    subject_id = curriculum_service.subject_id(conversation.get("subject"))
    if subject_id:
        metadata["subject"] = subject_id
    if happening.standing:
        metadata["standing"] = True
    _bell.create_event_safe(
        recipient_id=teacher_id,
        recipient_role="teacher",
        event_type=happening.event_type,
        target_type="question",
        target_id=request_id,
        title=message_catalog.text("teacher_help.dispatched.title", locale),
        summary=summary,
        metadata=metadata,
        actor_role="system",
        # The request is the student's: their account's deletion takes this with it.
        owner_id=str(conversation.get("student_id") or ""),
        account_fence_generation=conversation.get("account_fence_generation"),
        event_id=happening.event_id,
    )
    if happening.standing or best_effort_disabled():
        return
    # Sent whether or not the bell row was new: the email has its own record,
    # so a retry whose bell row was already stored still sends a missing email
    # and never a second one.
    try:
        status = _dispatch_reminder_email(
            happening, subject_name=subject_name, request_id=request_id, locale=locale
        )
    except Exception as exc:  # noqa: BLE001 - best effort by contract
        logger.warning("dispatch_reminder_email_failed error=%s", type(exc).__name__)
        return
    if status not in {None, _email.ACCEPTED}:
        logger.warning("dispatch_reminder_email_failed status=%s", status)


def _dispatch_reminder_email(
    happening: HelpOffered, *, subject_name: str, request_id: str, locale: str
) -> str | None:
    """The reminder email of one offer, unless the teacher switched it off; None when not tried."""
    recipient = _dispatch_email_address(happening.teacher_id)
    if recipient is None:
        return None
    student_id, generation = _request_owner(happening.conversation)
    message = _email.dispatch_reminder_message(
        subject_name=subject_name,
        request_id=request_id,
        minutes=happening.accept_minutes,
        locale=locale,
    )
    return _email.send_once(
        kind=EmailKind.DISPATCH_REMINDER,
        happening_id=happening.event_id,
        owner_id=student_id,
        generation=generation,
        recipient_user_id=happening.teacher_id,
        recipient=recipient,
        subject=message.subject,
        html=message.html,
        locale=locale,
        # Bounded well inside the request's 29 seconds (`aws.DISPATCH_REMINDER_SES_CONFIG`).
        ses_kind=Kind.SES_DISPATCH_REMINDER,
    )


def _dispatch_email_address(teacher_id: str) -> str | None:
    """Where a teacher's emails about requests go; None when switched off or without an address."""
    if not _preferences.dispatch_email_enabled(teacher_id):
        return None
    from stoa.db.repositories import user_repo

    recipient = safe_text((user_repo.get_user(teacher_id) or {}).get("email"))
    if not recipient:
        logger.warning("dispatch_reminder_email_skipped reason=no_address")
        return None
    return recipient


def _request_owner(conversation: Mapping[str, Any]) -> tuple[str, int]:
    """The student a request is about, whose the send record of its email is, and their generation."""
    student_id = str(conversation.get("student_id") or "")
    generation = stored_int(conversation.get("account_fence_generation"))
    if generation is None or generation <= 0:
        generation = account_deletion_repo.require_active_account_fence(student_id)["generation"]
    return student_id, generation


def _help_waits(happening: HelpWaitsForAwayTeacher) -> None:
    """A teacher who is away hears that a request they could take waits (#866).

    Told again on every sweep while that is so: the bell row is stored the
    first time, and the email goes out once, at the first telling that finds
    the teacher without one of these in the last `WAITING_EMAIL_INTERVAL`. The
    bell follows the teacher's preferences; the email has the dispatch
    reminder's switch and unsubscribe link. Both are in the teacher's own
    language and name the subject and nothing of the student.
    """
    if best_effort_disabled():
        return
    conversation = happening.conversation
    teacher_id = happening.teacher_id
    locale = recipient_locale(teacher_id)
    subject_name = learning_profile_service.subject_name(conversation.get("subject"), locale)
    if notification_repo.get_event(happening.event_id) is None:
        request_id = str(conversation.get("escalation_request_id") or "")
        _bell.create_event_safe(
            recipient_id=teacher_id,
            recipient_role="teacher",
            event_type=happening.event_type,
            # Opens the teacher's workspace: the request is not offered to them.
            target_type="question",
            target_id=request_id,
            title=message_catalog.text("teacher_help.waiting.title", locale),
            summary=message_catalog.text(
                "teacher_help.waiting.summary", locale, subject=subject_name
            ),
            metadata={"request_id": request_id},
            actor_role="system",
            # The request is the student's: their account's deletion takes this with it.
            owner_id=str(conversation.get("student_id") or ""),
            account_fence_generation=conversation.get("account_fence_generation"),
            event_id=happening.event_id,
        )
    status = _waiting_request_email(happening, subject_name=subject_name, locale=locale)
    if status not in {None, _email.ACCEPTED}:
        logger.warning("waiting_request_email_failed status=%s", status)


def _waiting_request_email(
    happening: HelpWaitsForAwayTeacher, *, subject_name: str, locale: str
) -> str | None:
    """The email of one waiting request; None when not tried now."""
    teacher_id = happening.teacher_id
    student_id, generation = _request_owner(happening.conversation)
    if _email.decided(
        happening_id=happening.event_id, owner_id=student_id, generation=generation
    ):
        return None
    recipient = _dispatch_email_address(teacher_id)
    if recipient is None:
        return None
    now = datetime.fromisoformat(happening.now)
    if not notification_repo.claim_waiting_email(
        teacher_id,
        emailed_at=now.isoformat(),
        unless_after=(now - WAITING_EMAIL_INTERVAL).isoformat(),
        expires_at=int((now + WAITING_EMAIL_INTERVAL).timestamp()),
    ):
        return None
    message = _email.waiting_request_message(subject_name=subject_name, locale=locale)
    return _email.send_once(
        kind=EmailKind.DISPATCH_REMINDER,
        happening_id=happening.event_id,
        owner_id=student_id,
        generation=generation,
        recipient_user_id=teacher_id,
        recipient=recipient,
        subject=message.subject,
        html=message.html,
        locale=locale,
        ses_kind=Kind.SES_DISPATCH_REMINDER,
    )


def _teacher_paused(happening: TeacherPausedAfterLapse) -> None:
    """The teacher hears they were paused for an offer they let lapse (#472).

    One bell notification in the teacher's own language, which they cannot
    switch off; it names nothing of the request or the student, only why and
    how to come back. One per lapsed offer: its id is the offer's.
    """
    teacher_id = happening.teacher_id
    locale = recipient_locale(teacher_id)
    _bell.create_event_safe(
        recipient_id=teacher_id,
        recipient_role="teacher",
        event_type=happening.event_type,
        target_type="teacher_availability",
        target_id=teacher_id,
        title=message_catalog.text("teacher_dispatch.paused.title", locale),
        summary=message_catalog.text(
            "teacher_dispatch.paused.summary", locale, minutes=happening.accept_minutes
        ),
        metadata={"dispatch_id": happening.dispatch_id},
        actor_role="system",
        owner_id=teacher_id,
        event_id=happening.event_id,
    )


def _offer_closed(happening: HelpOfferClosed) -> None:
    _bell.close_teacher_help_offer(
        dispatch_id=happening.dispatch_id, state=happening.state, now=happening.now
    )


def _moderation_opened(happening: ModerationCaseOpened) -> None:
    # Addressed to the admin role rather than to one administrator, so there is
    # no reader whose language this could be written in: each admin is shown it
    # in theirs (#108).
    case = happening.case
    _bell.create_event_safe(
        recipient_id=None,
        recipient_role="admin",
        event_type=happening.event_type,
        target_type="moderation_case",
        target_id=str(case.get("case_id") or ""),
        **_role_message_text("moderation.created", {"severity": case.get("severity", "medium")}),
        metadata={
            "question_id": case.get("question_id"),
            "reason": case.get("reason"),
            "owner_id": happening.owner_id,
            "privacy_generation": happening.privacy_generation,
        },
        actor_id=happening.actor_id,
        actor_role=happening.actor_role,
        owner_id=happening.owner_id,
        account_fence_generation=happening.privacy_generation,
        event_id=happening.event_id,
    )


def _moderation_updated(happening: ModerationCaseUpdated) -> None:
    case = happening.case
    # A case moderation opened itself (#139) has no person to tell.
    if not case.get("reporter_id") or case.get("reporter_role") in {"admin", "system"}:
        return
    reporter_id = str(case["reporter_id"])
    locale = recipient_locale(reporter_id)
    _bell.create_event_safe(
        recipient_id=reporter_id,
        recipient_role=str(case.get("reporter_role") or "student"),
        event_type=happening.event_type,
        target_type="moderation_case",
        target_id=str(case.get("case_id") or ""),
        title=message_catalog.text("moderation.update.title", locale),
        summary=message_catalog.text(
            "moderation.update.summary",
            locale,
            status=case.get("status", "updated"),
        ),
        metadata={
            "question_id": case.get("question_id"),
            "status": case.get("status"),
            "owner_id": happening.owner_id,
            "privacy_generation": happening.privacy_generation,
        },
        actor_id=happening.actor_id,
        actor_role=happening.actor_role,
        owner_id=happening.owner_id,
        account_fence_generation=happening.privacy_generation,
        event_id=happening.event_id,
    )


def _subscription_changed(happening: SubscriptionRequestChanged) -> None:
    request = happening.request
    owner_id = str(
        request.get("student_id") or request.get("parent_id") or happening.recipient_id or ""
    )
    locale = recipient_locale(happening.recipient_id)
    _bell.create_event_safe(
        recipient_id=happening.recipient_id,
        recipient_role=happening.recipient_role,
        event_type=happening.event_type,
        target_type="subscription_request",
        target_id=str(request.get("request_id") or ""),
        title=message_catalog.text("subscription.update.title", locale),
        summary=message_catalog.text(
            "subscription.update.summary",
            locale,
            status=request.get("status", "updated"),
        ),
        metadata={
            "requested_tier": request.get("requested_tier"),
            "request_type": request.get("request_type"),
            "status": request.get("status"),
        },
        actor_id=happening.actor_id,
        actor_role=happening.actor_role,
        owner_id=owner_id,
        account_fence_generation=request.get("account_fence_generation"),
        event_id=happening.event_id,
    )


def _weekly_report_ready(happening: WeeklyReportReady) -> EmailResult:
    """The parent gets the weekly report by email, once, unless they unsubscribed (#363).

    Only by email: no bell row, no realtime, no push. A parent who switched it
    off still has the report in STOA; the report service records that.
    """
    if not _preferences.weekly_report_email_enabled(happening.parent_id):
        return EmailResult(EmailOutcome.UNSUBSCRIBED)
    status = _email.send_once(
        kind=EmailKind.WEEKLY_REPORT,
        happening_id=happening.event_id,
        owner_id=happening.student_id,
        generation=happening.generation,
        recipient_user_id=happening.parent_id,
        recipient=happening.parent_email,
        subject=happening.subject,
        html=happening.html,
        locale=recipient_locale(happening.parent_id),
        ses_kind=Kind.SES_NOTIFICATION,
    )
    if status == _email.ACCEPTED:
        return EmailResult(EmailOutcome.SENT)
    return EmailResult(EmailOutcome.FAILED, RuntimeError(status))


_HANDLERS: dict[type, Callable[[Any], Any]] = {
    TeacherTookHelpRequest: _teacher_took,
    TeacherReplied: _teacher_replied,
    HelpRequestExpired: _request_expired,
    HelpOffered: _help_offered,
    TeacherPausedAfterLapse: _teacher_paused,
    HelpWaitsForAwayTeacher: _help_waits,
    HelpOfferClosed: _offer_closed,
    ModerationCaseOpened: _moderation_opened,
    ModerationCaseUpdated: _moderation_updated,
    SubscriptionRequestChanged: _subscription_changed,
    WeeklyReportReady: _weekly_report_ready,
}

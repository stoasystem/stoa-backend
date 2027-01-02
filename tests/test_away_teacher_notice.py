"""Teachers who are away are told that a student waits for one (#866).

Over the shared table double with the real sweep, planner, bell, only-once
ledger and account fences; only SES is a recorder. A request nobody could be
offered is told to the teachers who could take it if they had STOA open, once
each, by bell and by email, and the email at most once an hour per teacher.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from typing import Any

import pytest
from fakes.dynamodb import FakeTable

from stoa import aws, config
from stoa.aws import Kind
from stoa.db import table as db_table
from stoa.db.repositories import account_deletion_repo
from stoa.jobs import dispatch_reconciler
from stoa.services import (
    away_teacher_notice,
    help_requests,
    message_catalog,
    notifications,
    teacher_dispatch_service,
)

NOW = datetime(2027, 1, 2, 9, 0, tzinfo=timezone.utc)
STUDENT = "student-866"
TEACHER = "teacher-866"


def at(minutes: float = 0) -> str:
    return (NOW + timedelta(minutes=minutes)).isoformat()


class RecordingSes:
    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []

    def send_email(self, **kwargs: Any) -> dict[str, Any]:
        self.sent.append(kwargs)
        return {"MessageId": f"ses-{len(self.sent)}"}

    def recipients(self) -> list[str]:
        return [mail["Destination"]["ToAddresses"][0] for mail in self.sent]


@pytest.fixture
def table() -> Iterator[FakeTable]:
    built = FakeTable()
    db_table.install(built)
    config.install(
        config.settings().model_copy(
            update={
                "stoa_enable_best_effort_notifications": True,
                "notification_email_sender": "noreply@stoa.test",
                "app_base_url": "https://app.stoa.test",
            }
        )
    )
    built.seed(*account(STUDENT, role="student"))
    yield built
    db_table.install(None)
    aws.install(None)


@pytest.fixture
def ses(table: FakeTable) -> RecordingSes:
    recorder = RecordingSes()
    aws.install({Kind.SES_DISPATCH_REMINDER: recorder})
    return recorder


def account(
    user_id: str,
    *,
    role: str = "teacher",
    availability: str = "available",
    subjects: tuple[str, ...] = ("math",),
    locale: str = "de",
    **more: Any,
) -> list[dict[str, Any]]:
    profile = {
        "PK": f"USER#{user_id}",
        "SK": "PROFILE",
        "entity_type": "user_profile",
        "user_id": user_id,
        "role": role,
        "account_status": "active",
        "version": 1,
        "email": f"{user_id}@stoa.test",
        "preferred_locale": locale,
        "created_at": "2026-01-01T00:00:00+00:00",
        **account_deletion_repo.account_listing_fields({"created_at": "2026-01-01T00:00:00+00:00"}),
    }
    if role == "teacher":
        profile.update(dispatch_subjects=list(subjects), dispatch_availability=availability)
    profile.update(more)
    fence = {
        **account_deletion_repo.account_fence_key(user_id),
        "entity_type": "account_fence",
        "status": "active",
        "generation": 1,
    }
    return [profile, fence]


def asked(conversation_id: str = "c-1", *, minutes: float = -10, **overrides: Any) -> dict[str, Any]:
    record: dict[str, Any] = {
        **help_requests.key(conversation_id),
        "entity_type": help_requests.ENTITY_TYPE,
        "conversation_id": conversation_id,
        "escalation_request_id": conversation_id,
        "student_id": STUDENT,
        "owner_id": STUDENT,
        "account_fence_generation": 1,
        "version": 1,
        "escalated": True,
        "escalation_status": "pending",
        "escalated_at": at(minutes),
        "created_at": at(minutes),
        "updated_at": at(minutes),
        "subject": "math",
        "escalation_message": "Ich heisse Mia und verstehe Brüche nicht",
    }
    record.update(overrides)
    record.update(help_requests.index_fields(record))
    return record


def sweep(minutes: float = 0) -> None:
    help_requests.sweep(now=at(minutes))
    away_teacher_notice.tell_away_teachers(now=at(minutes))


def bells(table: FakeTable, teacher_id: str | None = None) -> list[dict[str, Any]]:
    return [
        row
        for row in table.rows.values()
        if row.get("event_type") == "teacher_help_waiting"
        and teacher_id in {None, row.get("recipient_id")}
    ]


def test_a_teacher_who_is_away_is_told_once_by_bell_and_email(table, ses) -> None:
    table.seed(*account(TEACHER), asked())

    sweep()
    for minutes in (5, 70, 140):
        sweep(minutes)

    [bell] = bells(table)
    assert (bell["recipient_id"], bell["status"]) == (TEACHER, "created")
    # The target the teacher's app already opens as the workspace.
    assert (bell["target_type"], bell["target_id"]) == ("question", "c-1")
    assert ses.recipients() == [f"{TEACHER}@stoa.test"]


def test_the_request_stays_open_and_goes_to_the_teacher_who_comes_back(table, ses) -> None:
    table.seed(*account(TEACHER), asked())

    sweep()
    record = help_requests.get("c-1")
    assert record["dispatch_status"] == "no_candidate"
    assert "dispatched_teacher_id" not in record

    teacher_dispatch_service.record_teacher_seen(TEACHER, now=at(5))
    sweep(5)

    assert help_requests.get("c-1")["dispatched_teacher_id"] == TEACHER
    assert len(bells(table)) == 1


def test_a_request_asked_just_now_is_not_told_yet(table, ses) -> None:
    table.seed(*account(TEACHER), asked(minutes=-2))

    sweep()
    assert bells(table) == [] and ses.sent == []

    sweep(5)
    assert len(bells(table)) == 1 and len(ses.sent) == 1


@pytest.mark.parametrize(
    "profile",
    [
        {"availability": "paused"},
        {"subjects": ("physics",)},
        {"availability": ""},
        {"account_status": "suspended"},
        {"dispatch_active_count": 3},
        {"role": "student"},
    ],
    ids=["paused", "other_subject", "never_set_up", "suspended", "full", "not_a_teacher"],
)
def test_a_teacher_who_could_not_take_it_is_not_told(table, ses, profile) -> None:
    table.seed(*account("teacher-other", **profile), asked())

    sweep()

    assert bells(table) == [] and ses.sent == []


def test_a_teacher_being_deleted_is_not_told(table, ses) -> None:
    profile, fence = account(TEACHER)
    table.seed(profile, {**fence, "status": "deleting"}, asked())

    sweep()

    assert bells(table) == [] and ses.sent == []


def test_a_request_without_a_subject_is_told_to_a_teacher_of_any(table, ses) -> None:
    table.seed(*account("teacher-physics", subjects=("physics",)), asked(subject=""))

    sweep()

    assert [bell["recipient_id"] for bell in bells(table)] == ["teacher-physics"]


def test_a_teacher_paused_for_letting_the_offer_lapse_is_not_told(table, ses) -> None:
    offered = asked(
        minutes=-30,
        dispatch_status="dispatched",
        dispatched_teacher_id=TEACHER,
        dispatch_id="d-1",
        dispatch_deadline_at=at(-1),
    )
    table.seed(*account(TEACHER), *account("teacher-away"), offered)
    teacher_dispatch_service.record_teacher_seen(TEACHER, now=at(-1))

    sweep()

    assert [bell["recipient_id"] for bell in bells(table)] == ["teacher-away"]
    assert ses.recipients() == ["teacher-away@stoa.test"]


@pytest.mark.parametrize("field", ["previous_dispatch_teacher_ids", help_requests.DECLINED_FIELD])
def test_a_teacher_who_had_the_request_is_not_told_of_it_again(table, ses, field) -> None:
    table.seed(*account(TEACHER), asked(**{field: [TEACHER]}))

    sweep()

    assert bells(table) == [] and ses.sent == []


def test_a_request_on_a_live_offer_bothers_nobody_who_is_away(table, ses) -> None:
    table.seed(*account("teacher-here"), *account("teacher-away"), asked())
    teacher_dispatch_service.record_teacher_seen("teacher-here", now=at())

    sweep()

    assert help_requests.get("c-1")["dispatched_teacher_id"] == "teacher-here"
    assert bells(table) == []


def test_a_standing_offer_still_tells_the_teachers_who_are_away(table, ses) -> None:
    """It is held by a teacher who let it lapse once, only because nobody else was free."""
    standing = asked(
        dispatch_status="dispatched",
        dispatched_teacher_id="teacher-slow",
        dispatch_id="d-2",
        dispatch_deadline_at=at(600),
        dispatch_fallback=True,
    )
    table.seed(*account("teacher-slow"), *account("teacher-away"), standing)

    sweep()

    assert [bell["recipient_id"] for bell in bells(table)] == ["teacher-away"]


@pytest.mark.parametrize(
    "ended",
    [
        {"escalation_status": "withdrawn"},
        {"escalation_status": "expired"},
        {"escalation_status": "in_progress", "teacher_id": "teacher-x"},
    ],
    ids=["withdrawn", "expired", "taken"],
)
def test_a_request_that_ended_since_the_list_was_read_is_told_to_nobody(
    table, ses, monkeypatch, ended
) -> None:
    waiting = asked(dispatch_status="no_candidate")
    table.seed(*account(TEACHER), {**waiting, **ended})
    monkeypatch.setattr(help_requests, "list_open", lambda **_kwargs: [waiting])

    away_teacher_notice.tell_away_teachers(now=at())

    assert bells(table) == [] and ses.sent == []


def test_it_stops_between_two_teachers_when_the_request_is_taken_back(table, ses, monkeypatch) -> None:
    table.seed(*account("teacher-a"), *account("teacher-b"), asked(dispatch_status="no_candidate"))
    tell = notifications.happened
    told: list[str] = []

    def withdrawn_after_the_first(happening: Any) -> None:
        tell(happening)
        told.append(happening.teacher_id)
        table.rows[("CONV#c-1", "HELP")]["escalation_status"] = "withdrawn"

    monkeypatch.setattr(notifications, "happened", withdrawn_after_the_first)

    away_teacher_notice.tell_away_teachers(now=at())

    assert len(told) == 1 and len(bells(table)) == 1


def test_an_email_switched_off_leaves_the_bell(table, ses) -> None:
    table.seed(*account(TEACHER), asked())
    notifications.update_preferences(TEACHER, {}, dispatch_email=False)

    sweep()

    assert len(bells(table)) == 1
    assert ses.sent == []
    assert (f"USER#{TEACHER}", "WAITING_EMAIL") not in table.rows


def test_a_teacher_gets_one_of_these_emails_an_hour(table, ses) -> None:
    """Both requests reach the bell at once; the second email waits out the hour."""
    table.seed(*account(TEACHER), asked("c-1"), asked("c-2", minutes=-9))

    sweep()
    assert len(bells(table)) == 2 and len(ses.sent) == 1
    sweep(55)
    assert len(ses.sent) == 1
    sweep(60)
    assert len(ses.sent) == 2
    sweep(120)
    assert len(bells(table)) == 2 and len(ses.sent) == 2


def test_the_held_back_email_is_not_sent_once_the_request_is_taken_back(table, ses) -> None:
    table.seed(*account(TEACHER), asked("c-1"), asked("c-2", minutes=-9))
    sweep()

    for conversation_id in ("c-1", "c-2"):
        table.rows[(f"CONV#{conversation_id}", "HELP")]["escalation_status"] = "withdrawn"
    sweep(60)

    assert len(ses.sent) == 1


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
def test_it_is_in_the_teachers_language_and_names_nothing_of_the_student(table, ses, locale) -> None:
    table.seed(*account(TEACHER, locale=locale), asked())

    sweep()

    [bell], [mail] = bells(table), ses.sent
    subject_name = message_catalog.text("subject.math", locale)
    assert bell["title"] == message_catalog.text("teacher_help.waiting.title", locale)
    assert bell["summary"] == message_catalog.text(
        "teacher_help.waiting.summary", locale, subject=subject_name
    )
    simple = mail["Content"]["Simple"]
    assert simple["Subject"]["Data"] == message_catalog.text("teacher_help.waiting.email.subject", locale)
    assert subject_name in simple["Body"]["Html"]["Data"]
    assert "https://app.stoa.test/teacher" in simple["Body"]["Html"]["Data"]
    assert {header["Name"] for header in simple["Headers"]} >= {"List-Unsubscribe"}
    written = json.dumps([bell["title"], bell["summary"], bell["metadata"], mail], default=str)
    assert "Mia" not in written and STUDENT not in written and "ß" not in written


# ── the teacher's weekly hours (#872) ───────────────────────────────────────


def slot(day: object, start: object, end: object) -> dict[str, Any]:
    return {"dayOfWeek": day, "startTime": start, "endTime": end}


# NOW is a Saturday, 09:00 UTC: 10:00 in Zurich in winter.
@pytest.mark.parametrize(
    ("hours", "told"),
    [
        ([], True),
        ([slot("saturday", "10:00", "12:00")], True),
        ([slot("saturday", "08:00", "10:00")], False),
        ([slot("saturday", "09:00", "09:30")], False),
        ([slot("friday", "10:00", "12:00")], False),
        ([slot("friday", "10:00", "12:00"), slot("Saturday", "9:30", "24:00")], True),
        # Older rows count the days from Sunday, 0.
        ([slot("6", "10:00", "12:00")], True),
        ([slot(6, "10:00", "12:00")], True),
        ([slot("5", "10:00", "12:00")], False),
        # A row nobody can read is left out; with nothing else there are no hours.
        ([slot("someday", "10:00", "12:00"), slot("friday", "10:00", "12:00")], False),
        ([slot("someday", "10:00", "12:00"), slot("friday", "late", "12:00"), "x"], True),
        ([slot("7", "10:00", "12:00"), slot("friday", "22:00", "01:00")], True),
    ],
)
def test_hours_say_when_a_teacher_who_is_away_may_be_told(table, ses, hours, told) -> None:
    table.seed(*account(TEACHER, weekly_availability=hours), asked())

    sweep()

    assert (len(bells(table)), len(ses.sent)) == ((1, 1) if told else (0, 0))


def test_a_request_still_waiting_when_the_hours_begin_is_told_then_once(table, ses) -> None:
    hours = [slot("saturday", "11:00", "12:00")]
    table.seed(*account(TEACHER, weekly_availability=hours), asked())

    sweep()
    assert bells(table) == [] and ses.sent == []

    for minutes in (60, 65, 125):
        sweep(minutes)
    assert len(bells(table)) == 1 and len(ses.sent) == 1


def test_an_email_held_back_for_the_hour_is_not_sent_after_the_hours_end(table, ses) -> None:
    hours = [slot("saturday", "10:00", "10:30")]
    table.seed(
        *account(TEACHER, weekly_availability=hours), asked("c-1"), asked("c-2", minutes=-9)
    )

    sweep()
    sweep(60)

    assert len(bells(table)) == 2 and len(ses.sent) == 1


@pytest.mark.parametrize(
    ("now", "told"),
    [
        # 16:00 to 17:00 on a Monday: 15:00 UTC in winter, 14:00 UTC in summer.
        ("2027-03-22T15:30:00+00:00", True),
        ("2027-03-22T14:30:00+00:00", False),
        ("2027-03-29T14:30:00+00:00", True),
        ("2027-03-29T15:30:00+00:00", False),
    ],
)
def test_hours_are_zurich_time_in_summer_and_winter(table, ses, now, told) -> None:
    hours = [slot("monday", "16:00", "17:00")]
    table.seed(
        *account(TEACHER, weekly_availability=hours),
        asked(
            dispatch_status="no_candidate",
            escalated_at=(datetime.fromisoformat(now) - timedelta(hours=1)).isoformat(),
        ),
    )

    away_teacher_notice.tell_away_teachers(now=now)

    assert len(bells(table)) == int(told)


def test_hours_do_not_keep_an_online_teacher_from_being_offered(table, ses) -> None:
    hours = [slot("monday", "16:00", "17:00")]
    table.seed(*account(TEACHER, weekly_availability=hours), asked())
    teacher_dispatch_service.record_teacher_seen(TEACHER, now=at())

    sweep()

    assert help_requests.get("c-1")["dispatched_teacher_id"] == TEACHER


def test_the_teacher_accounts_are_read_only_while_a_request_waits(table, ses, monkeypatch) -> None:
    table.seed(*account(TEACHER))
    monkeypatch.setattr(
        away_teacher_notice.user_repo,
        "list_teacher_account_ids",
        lambda **_kwargs: pytest.fail("nobody waits"),
    )

    sweep()


def test_the_job_tells_them_after_the_sweep_and_survives_a_failure(monkeypatch, caplog) -> None:
    calls: list[str] = []

    def swept() -> dict[str, Any]:
        calls.append("sweep")
        return {"reassigned": 0, "generatedAt": at()}

    def failing() -> None:
        calls.append("tell")
        raise RuntimeError("dynamo is having a day")

    monkeypatch.setattr(help_requests, "sweep", swept)
    monkeypatch.setattr(away_teacher_notice, "tell_away_teachers", failing)

    assert dispatch_reconciler.handler({}, None)["status"] == "completed"
    assert calls == ["sweep", "tell"]
    assert "Telling teachers who are away failed" in caplog.text

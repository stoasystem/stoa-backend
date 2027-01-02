"""Tell the teachers who are away that a student waits for one (#866).

A request is offered only to a teacher who is online (#472), and only an offer
told a teacher anything. With nobody online no teacher heard of the request,
and it expired after a day. Run after each sweep: a request that has waited
`WAIT_BEFORE_TELLING` with nobody new to offer it to is told to every teacher
who would be offered it if they had STOA open.

Telling is not offering. The request stays as it is, and the sweep offers it to
whoever comes back. Who could take it is asked of the dispatch planner, so a
paused teacher, one of another subject or one at their limit is left alone. A
teacher who already had the request offered is too: they were told then.

A teacher who gave weekly hours is told only inside them, Zurich time (#872);
outside them nothing is counted as told, so a request still waiting when the
hours begin is told then. The hours say nothing about offers.

Once per request and teacher, the channels and the hourly limit on the email
are the notification package's (`notifications.HelpWaitsForAwayTeacher`).
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from stoa.db import table as db_table
from stoa.db.repositories import account_deletion_repo, user_repo
from stoa.services import help_requests, notifications, teacher_dispatch_service

#: Long enough that a teacher who only reloads the page is not written to.
WAIT_BEFORE_TELLING = timedelta(minutes=3)

_ZURICH = ZoneInfo("Europe/Zurich")
_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
_DAY_MINUTES = 24 * 60


def tell_away_teachers(*, now: str | None = None, table: Any | None = None) -> None:
    """Tell every teacher who is away about each request waiting for one; safe to run again."""
    timestamp = now or datetime.now(timezone.utc).isoformat()
    store: Any = table or db_table.table()
    waiting = [
        record
        for record in help_requests.list_open(table=store)
        if _waits_for_nobody(record, timestamp)
    ]
    if not waiting:
        # The usual case: the teacher accounts are not read.
        return
    profiles = [
        profile for profile in _teacher_profiles(store) if _within_hours(profile, timestamp)
    ]
    for record in waiting:
        conversation_id = str(record.get("conversation_id") or "")
        for teacher_id in _away_teachers(record, profiles, timestamp):
            # The student may have taken it back, or a teacher taken it, since.
            current = help_requests.get(conversation_id, table=store)
            if current is None or not _waits_for_nobody(current, timestamp):
                break
            notifications.happened(
                notifications.HelpWaitsForAwayTeacher(
                    conversation=current, teacher_id=teacher_id, now=timestamp
                )
            )


def _waits_for_nobody(record: Mapping[str, Any], now: str) -> bool:
    """Asked a few minutes ago, and the last sweep had nobody new to offer it to.

    A standing offer counts: its teacher let the request lapse once already and
    it is theirs only because nobody else was free (#391).
    """
    if help_requests.stored_status(record) != help_requests.PENDING or record.get("teacher_id"):
        return False
    if record.get("dispatch_status") != "no_candidate" and not record.get("dispatch_fallback"):
        return False
    asked = teacher_dispatch_service.parse_timestamp(record.get("escalated_at"))
    moment = teacher_dispatch_service.parse_timestamp(now)
    return asked is not None and moment is not None and moment - asked >= WAIT_BEFORE_TELLING


def _teacher_profiles(table: Any) -> list[dict[str, Any]]:
    """Every teacher's profile as the planner reads one, those not seen for days among them.

    `teacher_dispatch_service.list_teacher_profiles` lists only the accounts
    with a heartbeat row, which the table drops after a day.
    """
    ids = user_repo.list_teacher_account_ids(table=table)
    rows = db_table.get_many(
        (key for teacher_id in ids for key in _keys(teacher_id)), table=table, consistent=True
    )
    profiles: list[dict[str, Any]] = []
    for teacher_id in ids:
        profile, fence, seen = (rows.get((key["PK"], key["SK"])) for key in _keys(teacher_id))
        if profile is None or fence is None or fence.get("status") != "active":
            continue
        profiles.append(
            {
                **profile,
                "account_fence_generation": fence.get("generation"),
                "dispatch_seen_at": (seen or {}).get("seen_at"),
            }
        )
    return profiles


def _keys(teacher_id: str) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    return (
        {"PK": f"USER#{teacher_id}", "SK": "PROFILE"},
        account_deletion_repo.account_fence_key(teacher_id),
        {"PK": f"USER#{teacher_id}", "SK": user_repo.TEACHER_SEEN_SK},
    )


def _away_teachers(
    record: Mapping[str, Any], profiles: list[dict[str, Any]], now: str
) -> list[str]:
    """Who is refused the request only because they are away: refused for it, and not if they were here."""
    had_it = {
        str(teacher_id)
        for teacher_id in (
            record.get("dispatched_teacher_id"),
            *(record.get("previous_dispatch_teacher_ids") or ()),
            *(record.get(help_requests.DECLINED_FIELD) or ()),
        )
        if teacher_id
    }
    request = {**record, "previous_dispatch_teacher_ids": sorted(had_it)}
    refused = teacher_dispatch_service.plan_dispatch(request, profiles, now=now)["refused"]
    away = {item["teacherId"] for item in refused if item["refusalCode"] == "not_online"}
    as_if_here = [
        {**profile, "dispatch_seen_at": now} for profile in profiles if profile.get("user_id") in away
    ]
    selected = teacher_dispatch_service.plan_dispatch(request, as_if_here, now=now)["selected"]
    return [str(item["teacherId"]) for item in selected]


def _within_hours(profile: Mapping[str, Any], now: str) -> bool:
    """Whether the teacher may be told now: always without weekly hours, else only inside one of them.

    A row that cannot be read is left out, and hours of which none can be read
    count as none given.
    """
    rows = profile.get("weekly_availability") or profile.get("weeklyAvailability")
    slots = [
        slot for row in (rows if isinstance(rows, list) else ()) if (slot := _slot(row)) is not None
    ]
    moment = teacher_dispatch_service.parse_timestamp(now)
    if not slots or moment is None:
        return not slots
    local = moment.astimezone(_ZURICH)
    minute = local.hour * 60 + local.minute
    return any(day == local.weekday() and start <= minute < end for day, start, end in slots)


def _slot(row: object) -> tuple[int, int, int] | None:
    """One row as (weekday from Monday 0, first minute, end minute); the editor saves none that ends before it starts."""
    if not isinstance(row, Mapping):
        return None
    day = _weekday(row.get("dayOfWeek"))
    start, end = _minute(row.get("startTime")), _minute(row.get("endTime"))
    if day is None or start is None or end is None or end <= start:
        return None
    return day, start, end


def _weekday(value: object) -> int | None:
    """Monday is 0. Rows are saved with the day's name; older ones with a number whose 0 is Sunday."""
    text = str(value).strip().lower()
    if text in _WEEKDAYS:
        return _WEEKDAYS.index(text)
    return (int(text) - 1) % 7 if text in {"0", "1", "2", "3", "4", "5", "6"} else None


def _minute(value: object) -> int | None:
    """`HH:MM` as the minute of the day; 24:00 is the day's end."""
    match = re.fullmatch(r"([0-9]{1,2}):([0-9]{2})(?::[0-9]{2})?", str(value).strip())
    if match is None:
        return None
    hour, minute = int(match[1]), int(match[2])
    total = hour * 60 + minute
    return total if minute < 60 and total <= _DAY_MINUTES else None

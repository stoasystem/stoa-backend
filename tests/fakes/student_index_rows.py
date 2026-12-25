"""A made-up student with every kind of row the student index holds, at any size.

The rows are written out as the table stores them, so the same student can be
put on any double, or on moto, and read by any version of the code.
"""

from __future__ import annotations

import random
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

type Row = dict[str, Any]

_REQUEST_STATES = ("pending", "in_progress", "resolved", "withdrawn", "expired")
_SUBJECTS = ("mathematics", "physics", "german", "", None)


def rows(
    student_id: str,
    lessons: Sequence[Mapping[str, Any]],
    *,
    now: datetime,
    attempts: int = 60,
    sessions: int = 30,
    questions: int = 0,
    asked: int = 0,
    others: int = 20,
    days: int = 120,
    bulk: int = 40,
    seed: int = 1,
) -> list[Row]:
    """The student's rows over the last `days` days, newest and oldest mixed.

    `sessions` conversations with four messages each, some with a help request
    in every state, some with what their answer named; `asked` more records of
    that kind; `questions` of the retired flow; `others` rows of kinds no page
    here reads. `lessons` are curriculum lesson rows the answers are about.
    `bulk` is the length of the long texts.
    """
    pick = random.Random(seed)
    text = "Lorem ipsum "[: max(1, bulk)] * max(1, bulk // 12)

    def moment(within: int = days) -> datetime:
        return now - timedelta(seconds=pick.randrange(60, within * 86400))

    def written(at: datetime) -> str:
        # As the writers of different years stored it.
        style = pick.randrange(8)
        if style == 0:
            return at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        return at.astimezone(UTC).isoformat()

    out: list[Row] = []
    for n in range(attempts):
        lesson = pick.choice(lessons)
        at = written(moment())
        exercise = f"{lesson['lesson_id']}-e{pick.randrange(4)}"
        row: Row = {
            "PK": f"ATTEMPTS#{student_id}",
            "SK": f"ATTEMPT#a{n:05d}",
            "attempt_id": f"a{n:05d}",
            "student_id": student_id,
            "user_id": student_id,
            "challenge_id": exercise,
            "subject_id": lesson["subject_id"],
            "topic_id": lesson["topic_id"],
            "lesson_id": lesson["lesson_id"],
            "unit_id": lesson["unit_id"] if n % 9 else "",
            "correct": pick.random() < 0.6,
            "created_at": at,
            "prompt": text,
            "options": [{"id": "a", "text": text}],
        }
        if n % 7 == 0:
            row["asked_ai"] = True
        if n % 31 == 0:
            row["self_reported"] = True
        out.append(row)
    for n, lesson in enumerate(lessons[:12]):
        out.append(
            {
                "PK": f"PROGRESS#{student_id}",
                "SK": f"LESSON#{lesson['lesson_id']}",
                "entity_type": "practice_progress",
                "student_id": student_id,
                "lesson_id": lesson["lesson_id"],
                "subject_id": lesson["subject_id"],
                "topic_id": lesson["topic_id"],
                "unit_id": lesson["unit_id"],
                "status": "completed",
                "completed_at": (now - timedelta(days=n, hours=1)).isoformat(),
            }
        )
    for n in range(sessions):
        out.extend(_session(student_id, n, lessons, pick, moment(), written, now, text))
    for n in range(asked):
        out.append(_asked(student_id, f"more{n:04d}", "k", lessons, pick, written(moment())))
    for n in range(questions):
        at = written(moment())
        question: Row = {
            "PK": f"QUESTION#q{n:04d}",
            "SK": "META",
            "question_id": f"q{n:04d}",
            "student_id": student_id,
            "subject": pick.choice(_SUBJECTS[:3]),
            "status": "ai_answered",
            "content": text,
            "knowledge_points": [f"Altes Thema {pick.randrange(6)}"],
            "created_at": at,
        }
        if n % 5:
            question["entity_type"] = "question"
        if n % 3 == 0:
            question["student_feedback"] = Decimal(1 + pick.randrange(5))
        if n % 4 == 0:
            question["topic_seeds"] = [
                {"subject": "math", "topic_id": f"seed-{n % 5}", "label": f"Saat {n % 5}", "last_seen_at": at}
            ]
        if n % 11 == 0:
            question["source"] = "conversation_escalation"
        out.append(question)
    for n in range(others):
        out.append(
            {
                "PK": f"USAGE_EVENT#{n:05d}",
                "SK": "META",
                "entity_type": "usage_event",
                "student_id": student_id,
                "subject": "math",
                "status": "settled",
                "created_at": written(moment()),
            }
        )
    return out


def _session(student_id, n, lessons, pick, started, written, now, text) -> list[Row]:
    conversation_id = f"conv-{n:04d}"
    pk = f"CONV#{conversation_id}"
    subject = pick.choice(_SUBJECTS)
    record: Row = {
        "PK": pk,
        "SK": "CONV",
        "entity_type": "conversation",
        "conversation_id": conversation_id,
        "student_id": student_id,
        "owner_id": student_id,
        "title": f"Geheime Frage {n}",
        "created_at": written(started),
        "updated_at": written(started),
    }
    if subject is not None:
        record["subject"] = subject
    out = [record]
    for number in range(4):
        # A session goes on for days: an answer of this week in last week's session.
        at = min(started + timedelta(minutes=number, days=number * (n % 4)), now)
        message: Row = {
            "PK": pk,
            "SK": f"MSG#{n:04d}-{number}",
            "entity_type": "conversation_message",
            "message_id": f"{n:04d}-{number}",
            "conversation_id": conversation_id,
            "student_id": student_id,
            "role": "assistant" if number % 2 else "student",
            "content": f"Geheime Frage {n} {text}",
            "created_at": written(at),
        }
        if number % 2:
            points: list[Any] = [{"name": "Freier Name"}, {"unitId": pick.choice(lessons)["unit_id"]}]
            message["structured"] = pick.choice(
                [
                    {"kind": "answer", "answer": text, "knowledgePoints": points},
                    {"kind": "answer", "answer": text},
                    {"kind": "followUp", "answer": text},
                    None,
                    "unlesbar",
                ]
            )
        out.append(message)
    if n % 3 == 0:
        asked_at = written(started + timedelta(minutes=5))
        request: Row = {
            "PK": pk,
            "SK": "HELP",
            "entity_type": "help_request",
            "conversation_id": conversation_id,
            "student_id": student_id,
            "escalated": True,
            "escalation_status": _REQUEST_STATES[(n // 3) % 5],
            "escalation_message": f"Geheime Frage {n}",
            "escalated_at": asked_at,
            "created_at": asked_at,
        }
        if subject is not None:
            request["subject"] = subject
        if n % 21 == 0:
            request |= {"status": "deleted", "owner_deletion_generation": 2}
        out.append(request)
    if n % 2 == 0:
        named = _asked(student_id, conversation_id, "m", lessons, pick, written(started))
        if n % 14 == 0:
            named["status"] = "deleted"
        out.append(named)
    return out


def _asked(student_id, conversation_id, message_id, lessons, pick, at) -> Row:
    subject = pick.choice(_SUBJECTS)
    row: Row = {
        "PK": f"CONV#{conversation_id}",
        "SK": f"KNOWLEDGE#{message_id}",
        "entity_type": "asked_knowledge_points",
        "conversation_id": conversation_id,
        "message_id": message_id,
        "student_id": student_id,
        "knowledge_points": [f"Thema {pick.randrange(9)}", pick.choice(lessons)["title"]],
        "unit_ids": [pick.choice(lessons)["unit_id"]],
        "created_at": at,
    }
    if subject is not None:
        row["subject"] = subject
    return row


def reports(parent_id: str, student_id: str) -> list[Row]:
    """The parent's weekly report of this child."""
    return [
        {
            "PK": "REPORT#r1",
            "SK": "SUMMARY",
            "report_id": "r1",
            "parent_id": parent_id,
            "student_id": student_id,
            "week_start": "2026-11-09",
            "status": "email_sent",
            "summary": "Eine ruhige Woche.",
            "created_at": "2026-11-16T06:00:00+00:00",
        }
    ]

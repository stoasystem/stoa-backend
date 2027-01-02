"""The review loop.

Answering a question anywhere in the platform schedules when it should come
back; this collects the ones whose time has come and presents them with enough
of the question to attempt again.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timezone
from typing import Any

from stoa.db import table as db_table
from stoa.db.repositories import practice_repo, review_repo
from stoa.models.practice import DEFAULT_CHALLENGE_TYPE
from stoa.services import (
    exercise_localization,
    exercise_passage,
    grid_drawing,
    message_catalog,
    review_scheduler,
    student_evidence,
)

logger = logging.getLogger(__name__)

DEFAULT_DUE_LIMIT = 20
#: How many cards past the first page are looked up at a time: one batch read's keys.
LOOKUP_CHUNK = db_table.BATCH_GET_KEY_LIMIT


def _text(value: Any) -> str:
    return str(value) if value not in (None, "") else ""


def record_answer(
    *,
    student_id: str,
    challenge: Mapping[str, Any],
    correct: bool,
    answered_at: datetime | None = None,
) -> dict[str, Any] | None:
    """Fold an answer into the question's schedule.

    A failure here must not cost the student their answer, which is already
    recorded, so the schedule is best-effort.
    """
    challenge_id = _text(challenge.get("challenge_id"))
    if not challenge_id:
        return None
    now = answered_at or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    try:
        # Answering is study, whatever the answer was, and the streak is the
        # reason a student comes back to clear a review.
        practice_repo.record_study_day(
            student_id,
            now.astimezone(student_evidence.ZURICH).date().isoformat(),
            kind="practice",
            at=now.isoformat(),
        )
    except Exception:  # noqa: BLE001
        logger.warning("Study day not recorded", exc_info=True)

    try:
        stored = review_repo.get_card(student_id, challenge_id)
        state = (
            review_repo.state_from_item(stored, now=now)
            if stored
            else review_scheduler.new_card(now=now)
        )
        updated = review_scheduler.review(
            state, review_scheduler.grade_for_answer(correct=correct), now=now
        )
        return review_repo.save_card(
            student_id,
            challenge_id,
            updated,
            lesson_id=_text(challenge.get("lesson_id")),
            subject_id=_text(challenge.get("subject_id")),
            topic_id=_text(challenge.get("topic_id")),
        )
    except Exception:  # noqa: BLE001
        logger.warning("Review schedule update failed", exc_info=True)
        return None


def _reason(card: Mapping[str, Any], *, now: datetime, locale: str) -> dict[str, Any] | None:
    """Why this card is due, or None when the stored row cannot say.

    A card written before its schedule was stored in full has no stability to
    estimate recall from; its recall is reported as unknown rather than read
    off the scheduler's fallback, which would call every such card forgotten.
    """
    try:
        state = review_repo.state_from_item(card, now=now)
        if card.get("stability") in (None, ""):
            state = replace(state, last_reviewed_at=None)
        reason = review_scheduler.review_reason(state, now=now)
    except Exception:  # noqa: BLE001
        logger.warning("Review reason unavailable", exc_info=True)
        return None
    return {
        "daysOverdue": reason.days_overdue,
        "retrievability": reason.retrievability,
        "targetRetention": reason.target_retention,
        "latestWrong": reason.latest_wrong,
        "band": reason.band,
        "bandLabel": (
            message_catalog.text(f"review.band.{reason.band}", locale) if reason.band else None
        ),
    }


def _askable(
    cards: Sequence[dict[str, Any]], limit: int
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """The first `limit` of these cards whose question still exists, each with it.

    A question withdrawn from the curriculum is never answered again, so its
    card is never rescheduled and stays at the front for good: the page is cut
    after such cards are passed over, not before. The first page is looked up on
    its own, which is all most students need, then a hundred cards at a time.
    Each look-up is at most two batch reads, so N due cards cost at most
    2 * (1 + ceil((N - limit) / 100)) of them, and half that when what is passed
    over was withdrawn with its pointer.
    """
    found: list[tuple[dict[str, Any], dict[str, Any]]] = []
    start, size = 0, limit
    while start < len(cards) and len(found) < limit:
        chunk = cards[start : start + size]
        challenges = practice_repo.get_challenges_by_id(
            _text(card.get("challenge_id")) for card in chunk
        )
        found.extend(
            (card, challenge)
            for card in chunk
            if (challenge := challenges.get(_text(card.get("challenge_id"))))
        )
        start, size = start + size, LOOKUP_CHUNK
    return found[:limit]


def due_review(
    *,
    student_id: str,
    now: datetime | None = None,
    limit: int = DEFAULT_DUE_LIMIT,
    unit_id: str | None = None,
    locale: str = "de",
) -> dict[str, Any]:
    """The questions waiting for this student, with the content to attempt them,
    in `locale` where a question has a translation.

    At most `limit`, soonest due first, of the cards that can be asked: on a
    star the map shows, as `review_summary` counts them, and with a question
    that is still in the curriculum.
    """
    moment = now or datetime.now(timezone.utc)
    evidence = student_evidence.for_student(student_id, locale=locale, now=moment)
    selected: tuple[dict[str, Any], ...] | None = None
    if unit_id:
        # Before the page is cut, not after: a knowledge point whose cards sort
        # behind a fuller one would otherwise hand back an empty session while
        # its badge on the map says there is work. Placed by the star map's own
        # rule (`StudentEvidence.card_unit`), so the two numbers agree.
        selected = evidence.due_cards_in(unit_id)

    items: list[dict[str, Any]] = []
    for card, challenge in _askable(
        evidence.due_cards_on_stars if selected is None else selected, limit
    ):
        challenge_id = _text(card.get("challenge_id"))
        shown = exercise_localization.localized(challenge, locale)
        items.append(
            {
                "challengeId": challenge_id,
                "lessonId": _text(card.get("lesson_id")) or _text(challenge.get("lesson_id")),
                "subjectId": _text(card.get("subject_id")) or _text(challenge.get("subject_id")),
                "topicId": _text(card.get("topic_id")) or _text(challenge.get("topic_id")),
                "prompt": _text(shown.get("prompt")),
                **({"passage": passage} if (passage := exercise_passage.shown(challenge)) else {}),
                "options": [str(option) for option in (shown.get("options") or [])],
                **(
                    {"figure": grid_drawing.render(challenge), "grid": grid_drawing.client_grid(challenge)}
                    if grid_drawing.is_one(challenge)
                    else ({"figure": shown["figure"]} if shown.get("figure") else {})
                ),
                **({"optionFigures": shown["option_figures"]} if shown.get("option_figures") else {}),
                # The same default as the lesson stage, from the same
                # definition: a question with no stored type must be the same
                # kind of question on both pages (#124).
                "type": _text(challenge.get("type")) or DEFAULT_CHALLENGE_TYPE,
                "dueAt": _text(card.get("due_at")),
                "lapses": review_repo.as_int(card.get("lapses")),
                "reps": review_repo.as_int(card.get("reps")),
                "reason": _reason(card, now=moment, locale=locale),
            }
        )

    return {
        "items": items,
        # For a selected unit this is the whole set, the number the map shows as
        # its reviewDue. Neither counts a question the curriculum no longer
        # lists; where the lesson rows cannot tell, or are a moment behind, a
        # question may still be counted that `_askable` then finds gone.
        # Unselected, it stays the page count it has always been.
        "dueCount": len(items) if selected is None else len(selected),
        "generatedAt": moment.astimezone(timezone.utc).isoformat(),
    }


def review_summary(
    *, student_id: str, now: datetime | None = None, locale: str = "de"
) -> dict[str, Any]:
    """How much is waiting, without the cost of loading the questions.

    Counted as the star map counts it (`StudentEvidence.review_schedule`), so
    a reminder never calls for a review no star offers. `locale` changes none
    of the numbers: it picks the catalog the student's star map has built.
    """
    evidence = student_evidence.for_student(student_id, locale=locale, now=now)
    try:
        schedule = evidence.read_all(("review_due",)).review_schedule
    except Exception:  # noqa: BLE001
        logger.warning("Review summary unavailable", exc_info=True)
        return {"dueCount": 0, "scheduledCount": 0, "nextDueAt": ""}

    return {
        "dueCount": schedule.due,
        "scheduledCount": schedule.scheduled,
        "nextDueAt": schedule.next_due_at,
    }

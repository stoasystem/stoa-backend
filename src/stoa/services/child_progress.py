"""How far a child has come, for their parent: the student's home, read by somebody else.

The student sees their stars per subject, the next one, their streak and what
is due for review. This puts the same facts together for a linked parent and
judges nothing itself:

- **Stars, the next star and reviews due** are the star map's
  (`knowledge_map_service.knowledge_map`), so a parent and their child read the
  same numbers. Only the subjects the child takes, or has a star lit in.
- **Weeks** are Zurich weeks (`student_activity.zurich_week`): the stars whose
  lighting was recorded in them (`knowledge_mastery_service.lit_between`, which
  the weekly report uses), the lessons finished and the days with some work.

Reading writes nothing to the child's rows: a lighting is still recorded, and
celebrated, on the student's own next visit. The lighthouses are left out: only
the student's own profile carries them (`lighthouse_targets`).
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import timedelta
from typing import Any

from stoa.services import knowledge_map_service, knowledge_mastery_service, student_activity
from stoa.services.student_evidence import ZURICH, StudentEvidence

#: How many weeks are sent, this one included (PRD 3.4: the past four weeks).
WEEKS = 4
#: How many of the latest lightings are sent.
RECENTLY_LIT = 5


def for_parent(
    evidence: StudentEvidence,
    *,
    student_grade: str | None = None,
    chosen_subject_ids: Sequence[str] = (),
) -> dict[str, Any]:
    """The child's progress, as `GET /parents/me/children/{id}/learning-progress` sends it.

    `student_grade` and `chosen_subject_ids` are the child's profile's, as the
    star map takes them. Names are in the evidence's language.
    """
    sky = knowledge_map_service.knowledge_map(
        evidence,
        view="skeleton",
        student_grade=student_grade,
        chosen_subject_ids=chosen_subject_ids,
        record_lightings=False,
    )
    subject_of_topic = {nebula["topicId"]: nebula["subjectId"] for nebula in sky["nebulae"]}
    stars_of: dict[str, list[dict[str, Any]]] = {}
    for star in sky["stars"]:
        stars_of.setdefault(subject_of_topic.get(star["nebulaId"], ""), []).append(star)

    weeks = _weeks(evidence)
    return {
        "studyStreak": evidence.study_streak,
        "practisedToday": evidence.practised_today,
        "reviewDue": sum(star["reviewDue"] for star in sky["stars"]),
        "subjects": [
            _subject(galaxy, stars_of.get(galaxy["subjectId"], []))
            for galaxy in sky["galaxies"]
            if galaxy["total"] and (galaxy["enrolled"] or galaxy["lit"])
        ],
        "weeks": weeks,
        "recentlyLit": _recently_lit(evidence, sky["stars"], subject_of_topic),
    }


def _subject(galaxy: dict[str, Any], stars: Sequence[dict[str, Any]]) -> dict[str, Any]:
    following = next((star for star in stars if star["recommendation"]), None)
    return {
        "subjectId": galaxy["subjectId"],
        "lit": galaxy["lit"],
        "inProgress": sum(1 for star in stars if star["state"] == "in_progress"),
        "total": galaxy["total"],
        "next": (
            {
                "unitId": following["unitId"],
                "title": following["name"],
                "started": following["state"] == "in_progress",
            }
            if following
            else None
        ),
    }


def _weeks(evidence: StudentEvidence) -> list[dict[str, Any]]:
    """The last `WEEKS` Zurich weeks, oldest first; the last one is still running."""
    weeks: list[dict[str, Any]] = []
    week = student_activity.zurich_week(evidence.now)
    for _ in range(WEEKS):
        first = week.start.astimezone(ZURICH).date()
        weeks.append(
            {
                "weekStart": first.isoformat(),
                "starsLit": len(
                    knowledge_mastery_service.lit_between(evidence, week.start, week.end)
                ),
                "lessonsCompleted": len(evidence.completions_between(week.start, week.end)),
                "studyDays": evidence.days_studied_between(first, first + timedelta(days=7)),
            }
        )
        week = student_activity.zurich_week(week.start - timedelta(hours=1))
    return weeks[::-1]


def _recently_lit(
    evidence: StudentEvidence,
    stars: Sequence[dict[str, Any]],
    subject_of_topic: dict[str, str],
) -> list[dict[str, Any]]:
    """The latest lightings, newest first. A backfilled one has no moment of its own."""
    facts = evidence.lit_facts
    lit = [
        (fact.lit_at, star)
        for star in stars
        if star["state"] == "lit"
        and (fact := facts.get(star["unitId"])) is not None
        and fact.lit_at
        and fact.source is not knowledge_mastery_service.LitSource.BACKFILLED
    ]
    lit.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "unitId": star["unitId"],
            "title": star["name"],
            "subjectId": subject_of_topic.get(star["nebulaId"], ""),
            "litAt": lit_at,
        }
        for lit_at, star in lit[:RECENTLY_LIT]
    ]

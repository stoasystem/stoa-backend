"""Per-unit learning state: what the star map draws a knowledge point as.

The judgement is the one decided in stoasystem/stoa-frontend#9: a unit is
**lit** when every one of its active lessons is completed *and* every exercise
under those lessons has been answered right at least once - or when the
student has passed its star quiz (stoa-frontend#475, #165), which keeps it lit
whatever its lessons say afterwards. Completing the
lessons is not enough on its own - a student can finish a lesson with a wrong
answer, and a unit that lit on lesson completion alone would claim knowledge
the evidence does not support.

**The `state` here is still derived, not persisted.** This judges from the
content as it stands, so adding an active lesson to a unit a student has
already lit - or turning an archived one back on - drops that unit back to
`in_progress` and takes a point off their subject's count. What #71 persists is
the *lighting fact* beside it (`LitFact`): once a unit has lit, `litAt` and
`litAtSource` stay, so the first lighting can be celebrated exactly once even
though the drawn state may move again.

A lesson marked `extension` - a practice set of a question type that deepens a
knowledge point, such as a proof - does not count for lighting: a unit lights
from its core lessons, and its extension lessons are practice beside it. A unit
whose every lesson is an extension lights from all of them.

The states are ordered: lit > in_progress > ready. A prerequisite never locks
(stoa-frontend ADR 0004, #125): every knowledge point can be learnt, and one
whose stated prerequisites are not all lit yet carries their ids beside its
state (`unlit_prerequisite_ids`) so the map can say what to learn first.

The core here is a pure function over facts the caller has already read, and
the readers (`unit_states`, `skill_states`) take them from one
`student_evidence.StudentEvidence` per request. That is deliberate: this service is the shared one (#57) behind the read model
(#59) and anything else that needs the same judgement, and a pure core can be
tested without standing up a table double. Eight defects in this repository
have come from doubles that were more permissive than DynamoDB; the ones that
never need a double cannot join them.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence, Set as AbstractSet
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from stoa.services import curriculum_service

if TYPE_CHECKING:
    from stoa.services.student_evidence import RightAnswers, StudentEvidence


class LearningState(StrEnum):
    """The three states a knowledge point is drawn in (#9 point 3, #125)."""

    LIT = "lit"
    IN_PROGRESS = "in_progress"
    READY = "ready"


class LitSource(StrEnum):
    """Where a stored lighting came from (#9 point 3).

    `observed` means this lighting became true while the ledger was already
    open, so it is a real first lighting and may be celebrated. `backfilled`
    means it was already true when the ledger opened: history, not an event.
    `quiz` means the student passed the star quiz (#165): written when the
    quiz is passed, and celebrated like an observed one.
    """

    OBSERVED = "observed"
    BACKFILLED = "backfilled"
    QUIZ = "quiz"


@dataclass(frozen=True, slots=True)
class LitFact:
    """One lighting, as it is kept for this student."""

    unit_id: str
    lit_at: str
    source: LitSource
    acknowledged: bool = False


def resolve_lit_facts(
    *,
    lit_unit_ids: Iterable[str],
    stored: Mapping[str, LitFact],
    ledger_open: bool,
    now: str,
) -> tuple[dict[str, LitFact], tuple[LitFact, ...]]:
    """Every lighting this student owns, and the ones first seen just now. Pure.

    A lighting already recorded keeps the time and the source it was written
    with: #9 says a lighting never goes out, and rewriting it would move the
    moment and bring a celebration back after it was confirmed.

    `ledger_open` is the whole distinction between the two sources. Before the
    ledger exists nothing can be known about when a unit lit, so everything
    already lit is `backfilled`; afterwards a lighting that was not there last
    time is one that happened since.
    """
    facts = dict(stored)
    fresh: list[LitFact] = []
    source = LitSource.OBSERVED if ledger_open else LitSource.BACKFILLED
    for unit_id in lit_unit_ids:
        if not unit_id or unit_id in facts:
            continue
        fact = LitFact(unit_id=unit_id, lit_at=now, source=source)
        facts[unit_id] = fact
        fresh.append(fact)
    return facts, tuple(fresh)


def unacknowledged_lit(
    facts: Mapping[str, LitFact], *, among: Iterable[str] | None = None
) -> tuple[str, ...]:
    """Lightings this student saw happen and has not confirmed yet. Pure.

    Only `observed` and `quiz` ones. A backfilled lighting is never in here,
    whatever the student has or has not confirmed, so an account that arrives
    with a hundred lit knowledge points gets no celebrations rather than a hundred.
    """
    visible = None if among is None else frozenset(among)
    chosen = [
        fact
        for fact in facts.values()
        if fact.source in (LitSource.OBSERVED, LitSource.QUIZ)
        and not fact.acknowledged
        and (visible is None or fact.unit_id in visible)
    ]
    return tuple(fact.unit_id for fact in sorted(chosen, key=lambda f: (f.lit_at, f.unit_id)))


@dataclass(frozen=True, slots=True)
class NextLesson:
    lesson_id: str
    title: str


@dataclass(frozen=True, slots=True)
class SkillMastery:
    """One skill point under a knowledge point: lit or not (#58)."""

    skill_id: str
    unit_id: str
    lit: bool
    #: A question type that deepens the knowledge point; it does not count for
    #: lighting the unit.
    extension: bool = False
    #: Whether the student knows what the skill's next practice needs. Not a
    #: lock: the star map names `missing_unit_ids`, the units holding the
    #: knowledge points not mastered yet, and the practice stays open.
    ready: bool = True
    missing_unit_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class UnitMastery:
    """One knowledge point, as the star map needs it."""

    unit_id: str
    topic_id: str
    subject_id: str
    state: LearningState
    #: Completed active lessons over active lessons, 0..1. 0 when there are none.
    progress: float
    #: Active exercises not yet answered right. 0 does not imply lit on its own.
    unmet_exercises: int
    lesson_count: int
    lessons_done: int
    next_lesson: NextLesson | None
    #: Stated prerequisites not lit yet, in the order stated; empty once this
    #: unit is lit. Advice for the map, never a lock (#125).
    unlit_prerequisite_ids: tuple[str, ...] = ()


def core_lessons(lessons: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """The lessons a unit lights from: all but its extensions, or all if every one is."""
    return [lesson for lesson in lessons if not lesson.get("extension")] or list(lessons)


def star_quiz_exercises(unit_id: str, evidence: StudentEvidence) -> list[list[str]]:
    """The exercises a star quiz may ask: per core lesson, in course order (#165).

    The same lessons and exercises that light the unit the ordinary way, so
    passing the quiz stands in for exactly what it replaces.
    """
    content = evidence.content
    lessons = [lesson for lesson in content.lessons if str(lesson.get("unitId") or "") == unit_id]
    return [content.exercise_ids(str(lesson.get("id") or "")) for lesson in core_lessons(lessons)]


def _lesson_exercise_ids(
    lessons: Sequence[Mapping[str, Any]],
    exercises_by_lesson: Mapping[str, Sequence[str]],
) -> list[str]:
    found: list[str] = []
    for lesson in lessons:
        found.extend(exercises_by_lesson.get(str(lesson.get("id") or ""), ()))
    return found


def judge_unit(
    *,
    unit: Mapping[str, Any],
    lessons: Sequence[Mapping[str, Any]],
    exercises_by_lesson: Mapping[str, Sequence[str]],
    completed_lesson_ids: frozenset[str],
    exercises_answered_right: frozenset[str],
) -> UnitMastery:
    """One unit's state from facts already read. Pure; no I/O.

    `lessons` are the unit's **active** lessons only - the caller filters, the
    same way the student catalog does, so a draft or archived lesson can never
    hold a unit back or light it.
    """
    unit_id = str(unit.get("id") or "")
    core = core_lessons(lessons)
    extension = [] if len(core) == len(lessons) else [
        lesson for lesson in lessons if lesson.get("extension")
    ]
    lesson_count = len(core)
    done = [lesson for lesson in core if str(lesson.get("id") or "") in completed_lesson_ids]
    lessons_done = len(done)

    exercise_ids = _lesson_exercise_ids(core, exercises_by_lesson)
    unmet = [item for item in exercise_ids if item not in exercises_answered_right]

    every_lesson_done = lesson_count > 0 and lessons_done == lesson_count
    every_exercise_right = not unmet
    progress = (lessons_done / lesson_count) if lesson_count else 0.0

    if every_lesson_done and every_exercise_right:
        state = LearningState.LIT
    elif lessons_done:
        # Only a finished lesson starts a star: answers given in review or Ask
        # alone left 158 of a test student's 159 stars "in progress" at 0 %.
        state = LearningState.IN_PROGRESS
    else:
        state = LearningState.READY

    # The core first, then what deepens it.
    remaining = [
        lesson for lesson in (*core, *extension)
        if str(lesson.get("id") or "") not in completed_lesson_ids
    ]
    next_lesson = (
        NextLesson(str(remaining[0].get("id") or ""), str(remaining[0].get("title") or ""))
        if remaining
        else None
    )

    return UnitMastery(
        unit_id=unit_id,
        topic_id=str(unit.get("topicId") or ""),
        subject_id=str(unit.get("subjectId") or ""),
        state=state,
        progress=progress,
        unmet_exercises=len(unmet),
        lesson_count=lesson_count,
        lessons_done=lessons_done,
        next_lesson=next_lesson,
    )


def judge_skills(
    *,
    unit_id: str,
    skill_ids: Sequence[str],
    skills_by_exercise: Mapping[str, Sequence[str]],
    exercises_answered_right: frozenset[str],
    already_lit: frozenset[str] = frozenset(),
) -> list[SkillMastery]:
    """One unit's skill points from facts already read. Pure; no I/O.

    #9 point 12: one right answer on any exercise carrying the skill lights it,
    and it only goes forwards. `already_lit` carries a lighting that was earned
    under content that has since changed, so moving an exercise out of a unit
    cannot take back evidence the student produced.

    The unit's own learning state does not read this; `judge_unit` is unchanged.
    """
    lit_now = {
        skill
        for exercise_id, skills in skills_by_exercise.items()
        if exercise_id in exercises_answered_right
        for skill in skills
    }
    return [
        SkillMastery(
            skill_id=skill_id,
            unit_id=unit_id,
            lit=skill_id in already_lit or skill_id in lit_now,
        )
        for skill_id in skill_ids
    ]


def skill_readiness(
    *,
    lessons_by_skill: Mapping[str, Sequence[Mapping[str, Any]]],
    exercises_by_lesson: Mapping[str, Sequence[Mapping[str, Any]]],
    exercises_answered_right: frozenset[str],
) -> dict[str, tuple[bool, bool, tuple[str, ...]]]:
    """Per skill: whether it is an extension, whether the student is ready for its
    next practice, and the units holding what is missing. Pure; no I/O.

    The next practice is the skill's first lesson, in lesson order, with an
    exercise not yet answered right. It is ready when every knowledge point it
    states in `requiresPoints` is mastered: every core exercise of that point
    answered right at least once. A point no core exercise practises cannot be
    shown, so it never counts as missing.
    """
    point_exercises: dict[str, list[str]] = {}
    point_unit: dict[str, str] = {}
    lessons = {
        str(lesson.get("id") or ""): lesson
        for found in lessons_by_skill.values()
        for lesson in found
    }
    for lesson_id, exercises in exercises_by_lesson.items():
        lesson = lessons.get(lesson_id)
        if lesson is None or lesson.get("extension"):
            continue
        for exercise in exercises:
            point = str(exercise.get("knowledge_point") or "")
            if point:
                point_exercises.setdefault(point, []).append(str(exercise.get("id") or ""))
                point_unit.setdefault(point, str(lesson.get("unitId") or ""))
    mastered = {
        point for point, ids in point_exercises.items()
        if all(item in exercises_answered_right for item in ids)
    }

    out: dict[str, tuple[bool, bool, tuple[str, ...]]] = {}
    for skill, skill_lessons in lessons_by_skill.items():
        ordered = sorted(
            skill_lessons,
            key=lambda lesson: (int(lesson.get("order") or 0), str(lesson.get("id") or "")),
        )
        extension = bool(ordered) and all(lesson.get("extension") for lesson in ordered)
        upcoming = next(
            (
                lesson for lesson in ordered
                if any(
                    str(e.get("id") or "") not in exercises_answered_right
                    for e in exercises_by_lesson.get(str(lesson.get("id") or ""), ())
                )
            ),
            None,
        )
        needed = [str(p) for p in (upcoming or {}).get("requiresPoints") or ()]
        missing = [p for p in needed if p in point_exercises and p not in mastered]
        units = tuple(dict.fromkeys(point_unit[p] for p in missing))
        out[skill] = (extension, not missing, units)
    return out


def unit_states(evidence: StudentEvidence) -> dict[str, UnitMastery]:
    """Every unit's state for one student, keyed by unit id.

    Reads three facts of the evidence - the lessons finished, the exercises
    answered right, the star quizzes passed - and nothing else.
    """
    content = evidence.content
    units = content.units
    lessons = content.lessons

    lessons_by_unit: dict[str, list[Mapping[str, Any]]] = {}
    for lesson in lessons:
        lessons_by_unit.setdefault(str(lesson.get("unitId") or ""), []).append(lesson)

    exercises_by_lesson = {
        str(lesson.get("id") or ""): content.exercise_ids(str(lesson.get("id") or ""))
        for lesson in lessons
    }

    completed = evidence.completed_lesson_ids
    answered_right = evidence.answered_right
    passed_quiz = evidence.star_quiz_passed

    judged = {
        str(unit.get("id") or ""): judge_unit(
            unit=unit,
            lessons=lessons_by_unit.get(str(unit.get("id") or ""), []),
            exercises_by_lesson=exercises_by_lesson,
            completed_lesson_ids=completed,
            exercises_answered_right=answered_right,
        )
        for unit in units
    }
    # A star whose quiz was passed is lit, and stays lit; its lessons, its
    # progress and its next lesson are still what the student has done.
    judged = {
        unit_id: replace(state, state=LearningState.LIT) if unit_id in passed_quiz else state
        for unit_id, state in judged.items()
    }
    # A unit lights whether or not anything was supposed to come first, so
    # what is lit is settled before any prerequisite is read.
    lit = {unit_id for unit_id, state in judged.items() if state.state is LearningState.LIT}
    learnable = {unit_id for unit_id, state in judged.items() if state.lesson_count > 0}
    return {
        unit_id: (
            state
            if state.state is LearningState.LIT
            else replace(
                state,
                unlit_prerequisite_ids=_unlit_prerequisite_ids(
                    unit, unit_id=unit_id, lit=lit, learnable=learnable
                ),
            )
        )
        for unit in units
        for unit_id, state in [(str(unit.get("id") or ""), judged[str(unit.get("id") or "")])]
    }


def _unlit_prerequisite_ids(
    unit: Mapping[str, Any],
    *,
    unit_id: str,
    lit: AbstractSet[str],
    learnable: AbstractSet[str],
) -> tuple[str, ...]:
    """This unit's stated prerequisites that are not lit yet (#56, #125).

    Only a stated relation counts, never a unit's position in an order. A
    prerequisite the catalog does not hold, or one with no active lesson, can
    never be lit, so naming it would flag this unit for ever: it is left out.
    """
    stated = unit.get("prerequisiteUnitIds")
    if not isinstance(stated, list | tuple):
        return ()
    return tuple(
        item
        for item in dict.fromkeys(str(entry or "") for entry in stated)
        if item and item != unit_id and item in learnable and item not in lit
    )


def skill_states(evidence: StudentEvidence) -> dict[str, SkillMastery]:
    """Every skill point's state for one student, keyed by skill id.

    Taking the data only; the judgement is `judge_skills`.
    """
    content = evidence.content
    units = content.units
    lessons = content.lessons

    skills_by_unit = curriculum_service.skill_ids_by_unit()
    skills_by_exercise: dict[str, dict[str, list[str]]] = {}
    lessons_by_skill: dict[str, list[Mapping[str, Any]]] = {}
    exercises_by_lesson: dict[str, list[Mapping[str, Any]]] = {}
    for lesson in lessons:
        unit_id = str(lesson.get("unitId") or "")
        lesson_id = str(lesson.get("id") or "")
        for entry in content.exercises(lesson_id):
            skills = [str(skill) for skill in entry.get("skills") or () if skill]
            skills_by_exercise.setdefault(unit_id, {})[str(entry["id"])] = skills
            exercises_by_lesson.setdefault(lesson_id, []).append(
                {"id": str(entry["id"]), "knowledge_point": entry.get("knowledge_point")}
            )
            for skill in skills:
                mine = lessons_by_skill.setdefault(skill, [])
                if lesson not in mine:
                    mine.append(lesson)

    answered_right = evidence.answered_right
    readiness = skill_readiness(
        lessons_by_skill=lessons_by_skill,
        exercises_by_lesson=exercises_by_lesson,
        exercises_answered_right=answered_right,
    )

    states: dict[str, SkillMastery] = {}
    for unit in units:
        unit_id = str(unit.get("id") or "")
        exercises = skills_by_exercise.get(unit_id, {})
        # A skill point appears once an active exercise trains it. A skill is
        # registered before its exercises are published (#106), and until then
        # nothing could light it: every student would see a speck that stays dark.
        trained = {skill for skills in exercises.values() for skill in skills}
        for judged in judge_skills(
            unit_id=unit_id,
            skill_ids=[skill for skill in skills_by_unit.get(unit_id, []) if skill in trained],
            skills_by_exercise=exercises,
            exercises_answered_right=answered_right,
        ):
            extension, ready, missing = readiness.get(judged.skill_id, (False, True, ()))
            states[judged.skill_id] = replace(
                judged, extension=extension, ready=ready, missing_unit_ids=missing
            )
    return states


def lit_unit_ids(states: Iterable[UnitMastery]) -> frozenset[str]:
    return frozenset(item.unit_id for item in states if item.state is LearningState.LIT)


def mostly_with_ai(right: RightAnswers) -> bool:
    """Whether more than half of a star's right answers came after asking AI (#451). Pure.

    Exactly half is not "mostly"; a star with nothing answered right is not
    either. The one place this threshold is decided.
    """
    return right.asked_ai * 2 > right.independent + right.asked_ai


def lit_between(evidence: StudentEvidence, start: datetime, end: datetime) -> tuple[str, ...]:
    """The stars whose lighting was recorded in `[start, end)`, in the catalog's order (#450).

    A lighting is recorded the next time the star map is drawn (#71), so one
    earned at the very end of a week can land in the next. A `backfilled`
    lighting is history rather than an event: its moment is when the ledger
    opened, so it is in no window.
    """
    facts = evidence.lit_facts
    return tuple(
        unit_id
        for unit in evidence.content.units
        if (fact := facts.get(unit_id := str(unit.get("id") or ""))) is not None
        and fact.source is not LitSource.BACKFILLED
        and (moment := _lit_moment(fact.lit_at)) is not None
        and start <= moment < end
    )


def _lit_moment(raw: str) -> datetime | None:
    try:
        moment = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)


def lit_mostly_with_ai(evidence: StudentEvidence) -> tuple[str, ...]:
    """The lit stars whose right answers came mostly after asking AI (#451).

    In the catalog's order. Lit is the star map's judgement (`unit_states`), so
    a star lit by its quiz counts too, judged on whatever it was answered right
    by. For showing a teacher only: it never changes whether a star is lit.
    """
    states = unit_states(evidence)
    counts = evidence.right_answers_by_unit
    return tuple(
        unit_id
        for unit in evidence.content.units
        if (unit_id := str(unit.get("id") or "")) in counts
        and (state := states.get(unit_id)) is not None
        and state.state is LearningState.LIT
        and mostly_with_ai(counts[unit_id])
    )

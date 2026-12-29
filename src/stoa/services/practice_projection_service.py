"""Typed answer-free previews and attempt-gated practice result projections."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
import json
from typing import Any

from stoa.models.practice import (
    DEFAULT_CHALLENGE_TYPE,
    CurriculumLessonPreview,
    GridDrawing,
    DirectionalHintTemplateId,
    HintNonDerivabilityDecision,
    LegacyAnswerState,
    PracticeAttemptResult,
    PracticeChallengePreview,
    PracticeExercisePreview,
    PracticeLessonPreview,
    PracticeMistake,
    PrivilegedPracticeAnswer,
)
from stoa.db.repositories import practice_repo
from stoa.services import (
    curriculum_names,
    exercise_localization,
    exercise_passage,
    grid_drawing,
    lesson_sections,
    locale_service,
    message_catalog,
)


DIRECTIONAL_HINT_POLICY_VERSION = "practice-directional-hints-v1"
PRACTICE_SUBMITTED_ANSWER_MAX_BYTES = 4096
PRACTICE_SUBMITTED_ANSWER_MAX_DEPTH = 1
PRACTICE_SUBMITTED_ANSWER_MAX_ITEMS = 50
LEGACY_ANSWER_UNKNOWN_MESSAGE = "当时提交的答案未保存"
DIRECTIONAL_HINT_TEMPLATES: dict[str, str] = {
    DirectionalHintTemplateId.REVIEW_PROBLEM_STRUCTURE.value: (
        "Identify what the problem gives you and which operation it asks for."
    ),
    DirectionalHintTemplateId.CHECK_EACH_STEP.value: (
        "Check each step against the rule named in the question."
    ),
    DirectionalHintTemplateId.REPRESENT_BEFORE_SOLVING.value: (
        "Represent the given relationships before you calculate."
    ),
}


def normalize_submitted_answer(value: object) -> str | list[str]:
    """Return a bounded JSON-safe answer without changing its visible bytes."""
    if isinstance(value, str):
        normalized: str | list[str] = value
        item_count = 1
    elif isinstance(value, list):
        if PRACTICE_SUBMITTED_ANSWER_MAX_DEPTH < 1 or any(
            isinstance(child, list) for child in value
        ):
            raise ValueError("submitted answer exceeds the depth bound")
        if any(not isinstance(child, str) for child in value):
            raise ValueError("submitted answer uses an unsupported value type")
        normalized = list(value)
        item_count = len(normalized)
    else:
        raise ValueError("submitted answer uses an unsupported value type")
    if item_count > PRACTICE_SUBMITTED_ANSWER_MAX_ITEMS:
        raise ValueError("submitted answer exceeds the item bound")
    encoded = json.dumps(
        normalized,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    if len(encoded) > PRACTICE_SUBMITTED_ANSWER_MAX_BYTES:
        raise ValueError("submitted answer exceeds the serialized byte bound")
    return normalized


def build_mistake_projection(
    attempt: Mapping[str, Any], *, names: curriculum_names.Names | None = None
) -> PracticeMistake:
    """Project a recorded wrong answer or an explicit legacy unknown.

    `subjectId` is the canonical subject id, empty for a subject the platform
    does not teach. `topic` is the knowledge point as `names` calls it in the
    reader's language, empty when the curriculum does not know it or no names
    are given - never the stored id (#662).
    """
    # Read here, not at import: the curriculum service builds its previews
    # through this module.
    from stoa.services import curriculum_service

    challenge_id = attempt.get("challenge_id")
    if not isinstance(challenge_id, str) or not challenge_id.strip():
        raise ValueError("mistake row has no challenge identity")
    raw_id = attempt.get("SK") or attempt.get("attempt_id") or challenge_id
    if not isinstance(raw_id, str) or not raw_id.strip():
        raise ValueError("mistake row has no stable identity")

    answer_key = next(
        (key for key in ("submitted_answer", "student_answer") if key in attempt),
        None,
    )
    if answer_key is None:
        answer = None
        answer_state = LegacyAnswerState.UNKNOWN_LEGACY
        message = LEGACY_ANSWER_UNKNOWN_MESSAGE
    else:
        stored = attempt[answer_key]
        answer = (
            GridDrawing.model_validate(grid_drawing.client_drawing(stored))
            if isinstance(stored, Mapping)
            else normalize_submitted_answer(stored)
        )
        answer_state = LegacyAnswerState.RECORDED
        message = None

    return PracticeMistake(
        id=raw_id,
        challengeId=challenge_id,
        subjectId=curriculum_service.subject_id(attempt.get("subject_id")) or "",
        topic=(
            names.name(
                names.resolve(
                    attempt.get("topic_id"),
                    unit_id=attempt.get("unit_id"),
                    lesson_id=attempt.get("lesson_id"),
                )
            )
            if names is not None
            else None
        )
        or "",
        prompt=str(attempt.get("prompt") or ""),
        yourAnswer=answer,
        answerState=answer_state,
        message=message,
        createdAt=str(attempt.get("created_at") or ""),
    )


def _dump(model: Any) -> dict[str, Any]:
    return model.model_dump(by_alias=True, exclude_none=True)


def build_challenge_preview(raw: Mapping[str, Any], locale: str = "de") -> dict[str, Any]:
    """Copy only fields approved for a pre-attempt challenge response, in `locale`
    where the exercise has a translation."""
    shown = exercise_localization.localized(raw, locale)
    return _dump(
        PracticeChallengePreview(
            challengeId=raw["challenge_id"],
            lessonId=raw["lesson_id"],
            unitId=raw.get("unit_id"),
            subjectId=raw.get("subject_id"),
            gradeLevel=raw.get("grade_level"),
            topicId=raw.get("topic_id"),
            topic=shown.get("topic_title"),
            difficulty=raw.get("difficulty"),
            type=raw.get("type") or DEFAULT_CHALLENGE_TYPE,
            prompt=shown["prompt"],
            passage=exercise_passage.shown(raw),
            options=shown.get("options"),
            figure=_figure(raw, shown),
            optionFigures=shown.get("option_figures"),
            grid=grid_drawing.client_grid(raw) if grid_drawing.is_one(raw) else None,
            hintAvailable=approved_directional_hint(raw) is not None,
        )
    )


def _figure(raw: Mapping[str, Any], shown: Mapping[str, Any]) -> str | None:
    """The figure a student sees: a grid drawing's grid drawn by the backend
    (`grid_drawing.render`), else the exercise's own in their language."""
    if grid_drawing.is_one(raw):
        return grid_drawing.render(raw)
    figure = shown.get("figure")
    return figure if isinstance(figure, str) else None


def _lesson_title(raw: Mapping[str, Any], locale: str) -> str:
    """The lesson's title in `locale`, else its id."""
    return curriculum_names.for_reader(locale, rows=[raw]).name(raw["lesson_id"]) or raw["lesson_id"]


def build_lesson_preview(
    raw: Mapping[str, Any],
    challenges: list[Mapping[str, Any]],
    status: str = "available",
    locale: str = "de",
) -> dict[str, Any]:
    """Build a lesson from answer-free challenge projections only."""
    return _dump(
        PracticeLessonPreview(
            id=raw["lesson_id"],
            unitId=raw.get("unit_id", ""),
            subjectId=raw["subject_id"],
            gradeLevel=raw.get("grade_level", ""),
            topicId=raw["topic_id"],
            title=_lesson_title(raw, locale),
            topic=raw.get("topic_title", ""),
            difficulty=raw.get("difficulty", "practice"),
            status=status,
            estimatedMinutes=raw.get("estimated_minutes", 10),
            sections=lesson_sections.localized(raw.get("sections"), locale),
            challenges=[PracticeChallengePreview.model_validate(item) for item in challenges],
        )
    )


def build_exercise_preview(raw: Mapping[str, Any], locale: str = "de") -> dict[str, Any]:
    """Copy only fields approved for student curriculum exercise responses, in
    `locale` where the exercise has a translation."""
    shown = exercise_localization.localized(raw, locale)
    return _dump(
        PracticeExercisePreview(
            id=raw["challenge_id"],
            lessonId=raw["lesson_id"],
            subjectId=_subject_key(raw["subject_id"]),
            topicId=raw["topic_id"],
            type=raw.get("type") or DEFAULT_CHALLENGE_TYPE,
            prompt=shown["prompt"],
            passage=exercise_passage.shown(raw),
            choices=shown.get("options"),
            figure=_figure(raw, shown),
            optionFigures=shown.get("option_figures"),
            grid=grid_drawing.client_grid(raw) if grid_drawing.is_one(raw) else None,
            difficulty=raw.get("difficulty", "practice"),
            estimatedMinutes=_as_int(raw.get("estimated_minutes", 5)),
            skills=raw.get("skills", []),
            rolloutState=_content_state(raw),
            source=raw.get("source", "practice_backfill"),
        )
    )


def build_curriculum_lesson_preview(
    raw: Mapping[str, Any], exercises: Sequence[Mapping[str, Any]], locale: str = "de"
) -> dict[str, Any]:
    """Build answer-free curriculum detail, including all nested exercises."""
    return _dump(
        CurriculumLessonPreview(
            id=raw["lesson_id"],
            subjectId=_subject_key(raw["subject_id"]),
            gradeLevel=raw.get("grade_level", raw.get("grade_band", "")),
            unitId=raw.get("unit_id", ""),
            topicId=raw["topic_id"],
            title=_lesson_title(raw, locale),
            objective=raw.get("objective", raw.get("description", "")),
            difficulty=raw.get("difficulty", "practice"),
            estimatedMinutes=_as_int(raw.get("estimated_minutes", 10)),
            rolloutState=_content_state(raw),
            exerciseCount=len(exercises),
            source=raw.get("source", "practice_backfill"),
            prerequisiteLessonIds=raw.get("prerequisite_lesson_ids", []),
            sections=lesson_sections.localized(raw.get("sections"), locale),
            exercises=[PracticeExercisePreview.model_validate(item) for item in exercises],
            nextStep=raw.get("next_step", ""),
        )
    )


def build_attempt_result(
    recorded_attempt: Mapping[str, Any] | None,
) -> PracticeAttemptResult:
    """Build an answer-bearing result from one complete immutable receipt only."""
    receipt = dict(recorded_attempt or {})
    required_text = (
        "attempt_id",
        "student_id",
        "challenge_id",
        "challenge_version",
        "challenge_content_hash",
        "standard_answer",
        "explanation",
        "correct_feedback",
        "incorrect_feedback",
        "feedback",
        "subject_id",
        "topic_id",
        "lesson_id",
        "created_at",
    )
    if any(not isinstance(receipt.get(field), str) or not receipt[field].strip() for field in required_text):
        raise ValueError("a complete immutable attempt receipt is required")
    content_hash = receipt["challenge_content_hash"]
    if (
        len(content_hash) != 64
        or receipt["challenge_version"] != f"sha256:{content_hash}"
        or type(receipt.get("correct")) is not bool
        or not ({"submitted_answer", "student_answer"} & receipt.keys())
    ):
        raise ValueError("a complete immutable attempt receipt is required")
    expected_feedback = (
        receipt["correct_feedback"]
        if receipt["correct"]
        else receipt["incorrect_feedback"]
    )
    if receipt["feedback"] != expected_feedback:
        raise ValueError("a complete immutable attempt receipt is required")
    next_challenge_id = receipt.get("next_challenge_id")
    if next_challenge_id is not None and not isinstance(next_challenge_id, str):
        raise ValueError("a complete immutable attempt receipt is required")
    correct = receipt["correct"]
    correct_options = receipt.get("correct_options")
    standard_drawing = receipt.get("standard_drawing")
    return PracticeAttemptResult.from_recorded_attempt(
        receipt,
        challengeId=receipt["challenge_id"],
        correct=correct,
        standardAnswer=receipt["standard_answer"],
        correctOptions=(
            [int(index) for index in correct_options]
            if isinstance(correct_options, list) and correct_options
            else None
        ),
        standardDrawing=(
            GridDrawing.model_validate(grid_drawing.client_drawing(standard_drawing))
            if isinstance(standard_drawing, Mapping)
            else None
        ),
        explanation=receipt["explanation"],
        feedback=receipt["feedback"],
        nextChallengeId=next_challenge_id,
        retryAllowed=not correct,
        attemptsRemaining=0 if correct else 2,
    )


def answer_feedback(
    challenge: Mapping[str, Any], locale: str, *, rule: str | None = None
) -> tuple[str, str]:
    """The exercise's feedback for a right and for a wrong answer.

    Pass the exercise as the reader sees it (`exercise_localization.localized`),
    so feedback written for their language is used. An exercise that brings no
    feedback of its own gets the catalog's default in `locale` (#128); before,
    that default was German for every reader.

    For a wrong answer with no feedback of the exercise's own (#565): `rule`,
    the `error_causes` rule that explained this answer, gets that rule's line
    (`48/72` is told to reduce the fraction); otherwise an exercise whose key
    holds a digit is told to check its working, and any other - vocabulary,
    reading, a concept question - gets the line that fits every subject.
    """
    if challenge.get("incorrect_feedback"):
        incorrect = str(challenge["incorrect_feedback"])
    elif rule is not None:
        incorrect = message_catalog.text(f"practice.feedback.{rule}", locale)
    elif _asks_for_a_number(challenge):
        incorrect = message_catalog.text("practice.feedback.incorrect_calculation", locale)
    else:
        incorrect = message_catalog.text("practice.feedback.incorrect", locale)
    return (
        str(
            challenge.get("correct_feedback")
            or message_catalog.text("practice.feedback.correct", locale)
        ),
        incorrect,
    )


def _asks_for_a_number(challenge: Mapping[str, Any]) -> bool:
    """Whether the exercise's key holds a digit: a result to work out, as
    opposed to a word, a sentence or a statement to pick.

    A choose-several exercise is picking, whatever its options say, and a
    drawing is no calculation: both get the line that fits every subject
    (#593, #594)."""
    if challenge.get("type") in {"multi_select", "grid_drawing"}:
        return False
    key = challenge.get("correct_answer", challenge.get("answer_key"))
    return any(character.isdigit() for character in str(key or ""))


def build_privileged_answer(challenge: Mapping[str, Any]) -> PrivilegedPracticeAnswer:
    """Project only the explicit teacher/admin pre-attempt answer contract.

    The preview shows the exercise as stored, so its feedback is the stored one
    and the default is the one in the stored language.
    """
    correct_feedback, incorrect_feedback = answer_feedback(
        challenge, locale_service.DEFAULT_LOCALE
    )
    standard_answer = challenge.get("correct_answer", challenge.get("answer_key"))
    return PrivilegedPracticeAnswer(
        challengeId=challenge["challenge_id"],
        standardAnswer=str(standard_answer or "No standard answer is available."),
        explanation=str(
            challenge.get("explanation")
            or "Compare the solution method with the standard answer."
        ),
        correctFeedback=correct_feedback,
        incorrectFeedback=incorrect_feedback,
    )


def approved_directional_hint(challenge: Mapping[str, Any]) -> str | None:
    """Render only a reviewed constant selected by an exact content-bound decision."""
    if any(
        field in challenge
        for field in ("hint", "hint_approved", "directional_hint_parameters")
    ):
        return None
    raw_template_id = challenge.get("directional_hint_template_id")
    raw_decision = challenge.get("hint_non_derivability_decision")
    if not isinstance(raw_template_id, str) or not isinstance(raw_decision, Mapping):
        return None
    try:
        template_id = DirectionalHintTemplateId(raw_template_id)
        decision = HintNonDerivabilityDecision.model_validate(raw_decision)
    except (TypeError, ValueError):
        return None
    if decision.approved_at.utcoffset() is None:
        return None
    content_hash = practice_repo.canonical_challenge_content_hash(dict(challenge))
    version = f"sha256:{content_hash}"
    if (
        decision.template_id is not template_id
        or decision.challenge_version != version
        or decision.content_hash != content_hash
        or decision.policy_version != DIRECTIONAL_HINT_POLICY_VERSION
        or challenge.get("challenge_content_hash") != content_hash
        or challenge.get("challenge_version") != version
    ):
        return None
    return DIRECTIONAL_HINT_TEMPLATES.get(template_id.value)


# What a practice row's `status` says about the student, not about rollout:
# `_lesson_status` answers `completed` or `available`, the lesson preview defaults
# to `available`, and the seeded topics carry `available`. A `status` holding one of
# these is not a rollout state and must not hide the row; any other `status`
# (`draft`, `archived`) is the lifecycle state the rollout contract lists for lessons
# and exercises, and still governs visibility.
PRACTICE_AVAILABILITY_STATUSES = frozenset({"available", "completed"})


def content_state(raw: Mapping[str, Any]) -> str:
    """A content row's rollout state: what publishing wrote, else its lifecycle
    `status`, else active. A student-availability `status` is not a state."""
    for key in ("rollout_state", "content_state"):
        if raw.get(key):
            return str(raw[key]).lower()
    status = str(raw.get("status") or "").lower()
    if status and status not in PRACTICE_AVAILABILITY_STATUSES:
        return status
    return "active"


def _content_state(raw: Mapping[str, Any]) -> str:
    return content_state(raw)


def _subject_key(subject_id: Any) -> str:
    # `curriculum_service` reads this module, so it is imported where used.
    from stoa.services import curriculum_service

    return curriculum_service.subject_key(subject_id)


def _as_int(value: Any, default: int = 0) -> int:
    return default if value is None else int(value)

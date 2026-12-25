"""Internal curriculum authoring workflow service."""

from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from stoa.db.repositories import curriculum_ops_repo, practice_repo
from stoa.models.practice import DEFAULT_CHALLENGE_TYPE
from stoa.services import (
    answer_judging,
    curriculum_analytics_service,
    curriculum_cache,
    curriculum_names,
    curriculum_service,
    curriculum_translations,
    error_causes,
    exercise_localization,
    exercise_passage,
    grid_drawing,
    lesson_sections,
    multi_select,
)
from stoa.rule_violation import RuleViolation
from stoa.services.curriculum_errors import CurriculumErrorCode
from stoa.services.curriculum_issues import Issue, IssueCode


AUTHOR_CAPABILITY = "curriculum_author"
REVIEWER_CAPABILITY = "curriculum_reviewer"
PUBLISHER_CAPABILITY = "curriculum_publisher"
MIGRATION_OPERATOR_CAPABILITY = "migration_operator"
CURRICULUM_CAPABILITIES = {
    AUTHOR_CAPABILITY,
    REVIEWER_CAPABILITY,
    PUBLISHER_CAPABILITY,
    MIGRATION_OPERATOR_CAPABILITY,
}
REVIEWABLE_STATES = {"draft", "changes_requested"}
PUBLISHABLE_STATES = {"approved"}
ROLLBACK_STATES = {"approved", "published", "superseded", "archived"}

LESSON_FIELD_ALIASES = {
    "title": "title",
    "titles": "titles",
    "order": "order",
    "objective": "objective",
    "description": "description",
    "subject_id": "subject_id",
    "subjectId": "subject_id",
    "topic_id": "topic_id",
    "topicId": "topic_id",
    "unit_id": "unit_id",
    "unitId": "unit_id",
    "grade_level": "grade_level",
    "gradeLevel": "grade_level",
    "difficulty": "difficulty",
    "estimated_minutes": "estimated_minutes",
    "estimatedMinutes": "estimated_minutes",
    "language": "language",
    "locale": "language",
    "sections": "sections",
    "objectives": "objectives",
    "examples": "examples",
    "formulas": "formulas",
    "media_references": "media_references",
    "mediaReferences": "media_references",
    "tags": "tags",
    "prerequisites": "prerequisite_lesson_ids",
    "prerequisiteLessonIds": "prerequisite_lesson_ids",
    "prerequisite_lesson_ids": "prerequisite_lesson_ids",
    "locale_metadata": "locale_metadata",
    "localeMetadata": "locale_metadata",
    "extension": "extension",
    "requires_points": "requires_points",
    "requiresPoints": "requires_points",
}

#: The longest prompt, explanation or answer an exercise or its translation may hold,
#: as CurriculumExerciseDraftRequest allows.
MAX_EXERCISE_TEXT = 2000

#: Feedback an author writes for one exercise; without it the default applies.
MAX_FEEDBACK_LENGTH = 500

EXERCISE_FIELD_ALIASES = {
    "exercise_id": "exercise_id",
    "exerciseId": "exercise_id",
    "challenge_id": "exercise_id",
    "challengeId": "exercise_id",
    "prompt": "prompt",
    "type": "type",
    "difficulty": "difficulty",
    "order": "order",
    "answer_key": "answer_key",
    "answerKey": "answer_key",
    "correct_answer": "answer_key",
    "correctAnswer": "answer_key",
    "accepted_answers": "accepted_answers",
    "acceptedAnswers": "accepted_answers",
    "answers_unordered": "answers_unordered",
    "answersUnordered": "answers_unordered",
    "correct_options": "correct_options",
    "correctOptions": "correct_options",
    "grid": "grid",
    "checks": "checks",
    "solutions": "solutions",
    "options": "options",
    "choices": "options",
    "translations": "translations",
    "correct_feedback": "correct_feedback",
    "correctFeedback": "correct_feedback",
    "incorrect_feedback": "incorrect_feedback",
    "incorrectFeedback": "incorrect_feedback",
    "knowledge_point": "knowledge_point",
    "knowledgePoint": "knowledge_point",
    "passage": "passage",
    "figure": "figure",
    "option_figures": "option_figures",
    "optionFigures": "option_figures",
    "option_error_causes": "option_error_causes",
    "optionErrorCauses": "option_error_causes",
    "hint": "hint",
    "hints": "hints",
    "explanation": "explanation",
    "skills": "skills",
    "tags": "tags",
    "media_references": "media_references",
    "mediaReferences": "media_references",
}


def list_worklist(status: str | None = None, limit: int = 100) -> dict[str, Any]:
    def shown(version: dict[str, Any], published: dict[str, str]) -> bool:
        if not status:
            return True
        return _effective_state(version, published.get(str(version.get("public_id")))) == status

    rows = curriculum_ops_repo.list_worklist(want=limit, keep=shown)
    items = [
        _lesson_version_response(
            version, rows.published_version_ids.get(str(version.get("public_id")))
        )
        for version in rows.versions
    ]
    # The filter reads the state the console is shown, so `published` lists
    # only what is live and `superseded` what a later publish replaced.
    if status:
        items = [item for item in items if item["state"] == status]
    items = items[:limit]
    return {"items": items, "count": len(items)}


def preview_lesson(public_id: str, version_id: str) -> dict[str, Any]:
    version = _existing_version(public_id, version_id)
    pointer = curriculum_ops_repo.get_pointer(public_id) or {}
    published_version_id = pointer.get("published_version_id")
    return _lesson_version_response(
        version,
        published_version_id if isinstance(published_version_id, str) else None,
        include_content=True,
    )


def create_lesson_draft(payload: dict[str, Any], user: dict[str, Any]) -> dict[str, Any]:
    _require_capability(user, AUTHOR_CAPABILITY)
    public_id = _clean_id(payload.get("public_lesson_id") or payload.get("publicLessonId"))
    lesson = _lesson_payload(public_id, payload)
    exercises = _exercise_payloads(public_id, payload.get("exercises") or [])
    _validate_publish_ready(lesson, exercises, level="draft")

    now = _now()
    version_id = f"lessonv_{uuid4().hex}"
    version: curriculum_ops_repo.CurriculumItem = {
        "public_id": public_id,
        "version_id": version_id,
        "content_type": "lesson_bundle",
        "state": "draft",
        "review_state": None,
        "lesson": lesson,
        "exercises": exercises,
        "created_by": _actor_id(user),
        "updated_by": _actor_id(user),
        "created_at": now,
        "updated_at": now,
    }
    curriculum_ops_repo.put_version(version)
    curriculum_ops_repo.put_pointer(
        {
            "public_id": public_id,
            "draft_version_id": version_id,
            "updated_by": _actor_id(user),
            "updated_at": now,
        }
    )
    _audit(public_id, user, "create_draft", None, "draft", version_id, None)
    return _version_response(version, include_content=True)


def patch_lesson_draft(
    public_id: str,
    version_id: str,
    payload: dict[str, Any],
    user: dict[str, Any],
) -> dict[str, Any]:
    _require_capability(user, AUTHOR_CAPABILITY)
    version = _existing_version(public_id, version_id)
    _require_state(version, REVIEWABLE_STATES, CurriculumErrorCode.DRAFT_NOT_EDITABLE)

    updated = deepcopy(version)
    updated["lesson"] = _patch_lesson(public_id, updated.get("lesson") or {}, payload)
    updated["exercises"] = _patch_exercises(
        public_id,
        updated.get("exercises") or [],
        payload,
    )
    _validate_skills(updated["lesson"], updated["exercises"])
    updated["updated_by"] = _actor_id(user)
    updated["updated_at"] = _now()
    curriculum_ops_repo.put_version(updated)
    _audit(public_id, user, "patch_draft", version["state"], updated["state"], version_id, None)
    return _version_response(updated, include_content=True)


def validation_preview(public_id: str, version_id: str, user: dict[str, Any]) -> dict[str, Any]:
    _require_capability(user, AUTHOR_CAPABILITY, REVIEWER_CAPABILITY, PUBLISHER_CAPABILITY)
    version = _existing_version(public_id, version_id)
    issues = _validation_issues(
        version.get("lesson") or {},
        version.get("exercises") or [],
        level="publish",
    )
    blocking = [issue for issue in issues if issue["severity"] == "blocking"]
    return {
        "publicLessonId": public_id,
        "versionId": version_id,
        "status": "valid" if not blocking else "invalid",
        "publishReady": not blocking,
        "issues": issues,
        "issueCount": len(issues),
    }


def diff_lesson_versions(
    public_id: str,
    from_version_id: str,
    to_version_id: str,
    user: dict[str, Any],
) -> dict[str, Any]:
    _require_capability(user, REVIEWER_CAPABILITY, PUBLISHER_CAPABILITY)
    from_version = _existing_version(public_id, from_version_id)
    to_version = _existing_version(public_id, to_version_id)
    changes = _diff_dicts("lesson", from_version.get("lesson") or {}, to_version.get("lesson") or {})
    changes.extend(
        _diff_exercises(
            from_version.get("exercises") or [],
            to_version.get("exercises") or [],
        )
    )
    return {
        "publicLessonId": public_id,
        "fromVersionId": from_version_id,
        "toVersionId": to_version_id,
        "changes": changes,
        "changeCount": len(changes),
    }


def audit_lesson(public_id: str, user: dict[str, Any], limit: int = 50) -> dict[str, Any]:
    _require_capability(user, REVIEWER_CAPABILITY, PUBLISHER_CAPABILITY)
    bounded_limit = max(1, min(int(limit), 100))
    events = curriculum_ops_repo.list_audit_events(public_id, limit=bounded_limit)
    return {
        "publicLessonId": public_id,
        "items": [_audit_response(event) for event in events],
        "count": len(events),
        "nextToken": None,
    }


def submit_review(public_id: str, version_id: str, user: dict[str, Any]) -> dict[str, Any]:
    _require_capability(user, AUTHOR_CAPABILITY)
    version = _existing_version(public_id, version_id)
    _require_state(version, REVIEWABLE_STATES, CurriculumErrorCode.NOT_REVIEWABLE)
    _validate_publish_ready(version["lesson"], version.get("exercises") or [], level="review")
    updated = _with_state(version, "in_review", user, review_state="pending")
    curriculum_ops_repo.put_version(updated)
    _audit(public_id, user, "submit_review", version["state"], "in_review", version_id, None)
    return _version_response(updated, include_content=True)


def approve(public_id: str, version_id: str, user: dict[str, Any]) -> dict[str, Any]:
    _require_capability(user, REVIEWER_CAPABILITY)
    version = _existing_version(public_id, version_id)
    _require_state(version, {"in_review"}, CurriculumErrorCode.NOT_IN_REVIEW)
    _validate_publish_ready(version["lesson"], version.get("exercises") or [], level="publish")
    updated = _with_state(version, "approved", user, review_state="approved")
    curriculum_ops_repo.put_version(updated)
    _audit(public_id, user, "approve", version["state"], "approved", version_id, None)
    return _version_response(updated, include_content=True)


def request_changes(
    public_id: str,
    version_id: str,
    user: dict[str, Any],
    reason: str,
) -> dict[str, Any]:
    _require_capability(user, REVIEWER_CAPABILITY)
    version = _existing_version(public_id, version_id)
    _require_state(version, {"in_review"}, CurriculumErrorCode.NOT_IN_REVIEW)
    updated = _with_state(version, "changes_requested", user, review_state="changes_requested")
    updated["review_note"] = reason
    curriculum_ops_repo.put_version(updated)
    _audit(public_id, user, "request_changes", version["state"], "changes_requested", version_id, reason)
    return _version_response(updated, include_content=True)


def publish(
    public_id: str,
    version_id: str,
    user: dict[str, Any],
    *,
    expected_published_version_id: str | None,
    reason: str | None = None,
) -> dict[str, Any]:
    _require_capability(user, PUBLISHER_CAPABILITY)
    version = _existing_version(public_id, version_id)
    _require_state(version, PUBLISHABLE_STATES, CurriculumErrorCode.NOT_APPROVED)
    _validate_publish_ready(version["lesson"], version.get("exercises") or [], level="publish")
    pointer = curriculum_ops_repo.get_pointer(public_id) or {}
    if pointer.get("published_version_id") == version_id:
        return {
            "status": "published",
            "idempotent": True,
            "manifest": {"manifestId": pointer.get("manifest_id")},
            "version": _version_response(version),
        }
    try:
        curriculum_ops_repo.assert_exercise_ids_available(version)
    except curriculum_ops_repo.ExerciseIdConflictError as exc:
        _audit(
            public_id,
            user,
            "publish_refused",
            version["state"],
            version["state"],
            version_id,
            "exercise_id_conflict",
        )
        raise RuleViolation(CurriculumErrorCode.EXERCISE_ID_CONFLICT) from exc

    now = _now()
    manifest = _manifest(public_id, version, pointer, user, now, reason)
    curriculum_ops_repo.put_manifest(manifest)
    try:
        pointer = curriculum_ops_repo.set_published_pointer(
            public_id=public_id,
            version_id=version_id,
            manifest_id=manifest["manifest_id"],
            expected_published_version_id=expected_published_version_id,
            actor_id=_actor_id(user),
            updated_at=now,
        )
    except curriculum_ops_repo.StalePointerError as exc:
        _audit(public_id, user, "publish_refused", version["state"], version["state"], version_id, "stale_pointer")
        raise RuleViolation(CurriculumErrorCode.STALE_POINTER) from exc

    curriculum_ops_repo.put_published_projection(version, manifest)
    curriculum_cache.touch_catalog_stamp()
    updated = _with_state(version, "published", user)
    updated["published_at"] = now
    curriculum_ops_repo.put_version(updated)
    curriculum_analytics_service.record_publish_event(updated, operation="publish")
    _audit(public_id, user, "publish", version["state"], "published", version_id, reason)
    return {
        "status": "published",
        "idempotent": False,
        "manifest": _manifest_response(manifest),
        "pointer": _pointer_response(pointer),
        "version": _version_response(updated),
    }


def rollback(
    public_id: str,
    version_id: str,
    user: dict[str, Any],
    *,
    expected_published_version_id: str | None,
    reason: str,
) -> dict[str, Any]:
    _require_capability(user, PUBLISHER_CAPABILITY)
    version = _existing_version(public_id, version_id)
    _require_state(version, ROLLBACK_STATES, CurriculumErrorCode.ROLLBACK_TARGET_NOT_PUBLISHABLE)
    try:
        curriculum_ops_repo.assert_exercise_ids_available(version)
    except curriculum_ops_repo.ExerciseIdConflictError as exc:
        raise RuleViolation(CurriculumErrorCode.EXERCISE_ID_CONFLICT) from exc
    pointer = curriculum_ops_repo.get_pointer(public_id) or {}
    now = _now()
    manifest = _manifest(public_id, version, pointer, user, now, reason, operation="rollback")
    curriculum_ops_repo.put_manifest(manifest)
    try:
        pointer = curriculum_ops_repo.set_published_pointer(
            public_id=public_id,
            version_id=version_id,
            manifest_id=manifest["manifest_id"],
            expected_published_version_id=expected_published_version_id,
            actor_id=_actor_id(user),
            updated_at=now,
        )
    except curriculum_ops_repo.StalePointerError as exc:
        raise RuleViolation(CurriculumErrorCode.STALE_POINTER) from exc
    curriculum_ops_repo.put_published_projection(version, manifest)
    curriculum_cache.touch_catalog_stamp()
    curriculum_analytics_service.record_publish_event(version, operation="publish")
    published_version_id = pointer.get("published_version_id")
    if not isinstance(published_version_id, str):
        raise RuntimeError("invalid curriculum published pointer")
    _audit(public_id, user, "rollback", published_version_id, version_id, version_id, reason)
    return {
        "status": "rolled_back",
        "manifest": _manifest_response(manifest),
        "pointer": _pointer_response(pointer),
    }


def archive(public_id: str, version_id: str, user: dict[str, Any], *, reason: str) -> dict[str, Any]:
    _require_capability(user, PUBLISHER_CAPABILITY)
    version = _existing_version(public_id, version_id)
    pointer = curriculum_ops_repo.get_pointer(public_id) or {}
    if pointer.get("published_version_id") == version_id:
        # Archiving leaves what students read in place; `withdraw` takes it offline.
        _audit(
            public_id,
            user,
            "archive_refused",
            "published",
            "published",
            version_id,
            "live_version_blocks_archive",
        )
        raise RuleViolation(CurriculumErrorCode.LIVE_VERSION_BLOCKS_ARCHIVE)
    refs = curriculum_ops_repo.list_active_assignment_refs(public_id)
    if refs:
        _audit(
            public_id,
            user,
            "archive_refused",
            version.get("state"),
            version.get("state"),
            version_id,
            "active_assignments_block_archive",
        )
        raise RuleViolation(CurriculumErrorCode.ACTIVE_ASSIGNMENTS_BLOCK_ARCHIVE)
    updated = _with_state(version, "archived", user)
    updated["archive_reason"] = reason
    curriculum_ops_repo.put_version(updated)
    curriculum_cache.touch_catalog_stamp()
    curriculum_analytics_service.record_publish_event(updated, operation="archive")
    _audit(public_id, user, "archive", version.get("state"), "archived", version_id, reason)
    return _version_response(updated)


def withdraw(
    public_id: str,
    user: dict[str, Any],
    *,
    expected_published_version_id: str,
    reason: str,
) -> dict[str, Any]:
    """Take a live lesson offline: students no longer see it or its exercises.

    For a lesson that should not exist any more, such as a practice set whose
    exercises live on in another lesson (#742). Its live version is archived; the
    exercise ids are freed. What students did with it stays: answers, review cards
    (a card whose exercise is gone is no longer offered) and progress."""
    _require_capability(user, PUBLISHER_CAPABILITY)
    pointer = curriculum_ops_repo.get_pointer(public_id) or {}
    live = pointer.get("published_version_id")
    if live != expected_published_version_id:
        raise RuleViolation(CurriculumErrorCode.STALE_POINTER)
    version = _existing_version(public_id, expected_published_version_id)
    if curriculum_ops_repo.list_active_assignment_refs(public_id):
        _audit(
            public_id,
            user,
            "withdraw_refused",
            "published",
            "published",
            expected_published_version_id,
            "active_assignments_block_archive",
        )
        raise RuleViolation(CurriculumErrorCode.ACTIVE_ASSIGNMENTS_BLOCK_ARCHIVE)
    now = _now()
    try:
        removed = curriculum_ops_repo.withdraw_published_projection(
            public_id=public_id,
            expected_published_version_id=expected_published_version_id,
            actor_id=_actor_id(user),
            updated_at=now,
        )
    except curriculum_ops_repo.StalePointerError as exc:
        raise RuleViolation(CurriculumErrorCode.STALE_POINTER) from exc
    updated = _with_state(version, "archived", user)
    updated["archive_reason"] = reason
    curriculum_ops_repo.put_version(updated)
    curriculum_cache.touch_catalog_stamp()
    curriculum_analytics_service.record_publish_event(updated, operation="withdraw")
    _audit(public_id, user, "withdraw", "published", "archived", expected_published_version_id, reason)
    return {
        "status": "withdrawn",
        "withdrawnVersionId": expected_published_version_id,
        "removedExercises": removed,
    }


def _existing_version(public_id: str, version_id: str) -> dict[str, Any]:
    version = curriculum_ops_repo.get_version(public_id, version_id)
    if not version:
        raise RuleViolation(CurriculumErrorCode.CURRICULUM_VERSION_NOT_FOUND)
    return version


def _lesson_payload(public_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    return named_lesson({
        "lesson_id": public_id,
        "title": str(payload.get("title") or "").strip(),
        **({"titles": payload["titles"]} if "titles" in payload else {}),
        "objective": str(payload.get("objective") or payload.get("description") or "").strip(),
        "description": str(payload.get("description") or payload.get("objective") or "").strip(),
        "subject_id": _clean_id(payload.get("subject_id") or payload.get("subjectId")),
        "topic_id": _clean_id(payload.get("topic_id") or payload.get("topicId")),
        "unit_id": str(payload.get("unit_id") or payload.get("unitId") or "").strip(),
        "grade_level": str(payload.get("grade_level") or payload.get("gradeLevel") or "").strip(),
        "difficulty": str(payload.get("difficulty") or "practice").strip(),
        "estimated_minutes": int(payload.get("estimated_minutes") or payload.get("estimatedMinutes") or 10),
        "language": str(payload.get("language") or payload.get("locale") or "neutral").strip(),
        "prerequisite_lesson_ids": _normalized_ids(
            payload.get("prerequisite_lesson_ids")
            or payload.get("prerequisiteLessonIds")
            or payload.get("prerequisites")
        ),
        **_lesson_order(payload.get("order")),
        **_lesson_readiness(payload),
    })


def named_lesson(lesson: dict[str, Any]) -> dict[str, Any]:
    """The lesson with its names in agreement (#661).

    `titles` holds its name in each language it has one in
    (`curriculum_names.normalized_titles`); `title` is the German one, the
    same as `titles["de"]`. When both are given `title` wins; a lesson that
    gives only `titles` takes its German name as `title`. A lesson without
    `titles` is left as it is, so a manifest written before #661 normalizes
    as it did and its migration id does not change. A language the lesson has
    no name in is shown in German; the migration dry run lists it
    (`missingTitleLocales`).
    """
    if "titles" not in lesson:
        return lesson
    given = curriculum_names.normalized_titles(lesson["titles"])
    german = str(lesson.get("title") or "").strip() or given.get("de", "")
    titles = curriculum_names.normalized_titles(given, german=german)
    named = {**lesson, "titles": titles}
    if german:
        named["title"] = german
    if not titles:
        named.pop("titles")
    return named


def lesson_missing_locales(lesson: dict[str, Any]) -> list[str]:
    """The languages the lesson has no name in, which a reader sees in German."""
    return curriculum_names.missing_locales(
        curriculum_names.normalized_titles(lesson.get("titles"), german=lesson.get("title"))
    )


def _lesson_readiness(payload: dict[str, Any]) -> dict[str, Any]:
    """Whether the lesson only deepens its unit, and which knowledge points come
    before it. Both are left out of a lesson that states neither, so the seeded
    lessons and every lesson authored before them stay as they were."""
    out: dict[str, Any] = {}
    if payload.get("extension"):
        out["extension"] = True
    points = _normalized_ids(payload.get("requires_points") or payload.get("requiresPoints"))
    if points:
        out["requires_points"] = points
    return out


def _lesson_order(value: Any) -> dict[str, int]:
    """Where the lesson sits among its star's lessons. Without one it reads as 0
    and sorts ahead of every seeded lesson, which number theirs from 1."""
    if value is None or value == "":
        return {}
    return {"order": int(value)}


def _normalized_ids(value: Any) -> list[str]:
    if not isinstance(value, list | tuple):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _exercise_payloads(public_id: str, exercises: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized = []
    for index, exercise in enumerate(exercises, start=1):
        exercise_id = _clean_id(
            exercise.get("exercise_id")
            or exercise.get("exerciseId")
            or exercise.get("challenge_id")
            or exercise.get("challengeId")
            or f"{public_id}-exercise-{index}"
        )
        answer_key = exercise.get("answer_key") or exercise.get("answerKey") or exercise.get("correct_answer")
        item = {
            "exercise_id": exercise_id,
            "challenge_id": exercise_id,
            "lesson_id": public_id,
            "prompt": str(exercise.get("prompt") or "").strip(),
            "type": str(exercise.get("type") or DEFAULT_CHALLENGE_TYPE).strip(),
            "difficulty": str(exercise.get("difficulty") or "practice").strip(),
            "order": int(exercise.get("order") or index),
            "answer_key": str(answer_key or "").strip(),
            "correct_answer": str(answer_key or "").strip(),
            "explanation": str(exercise.get("explanation") or "").strip(),
            "skills": exercise.get("skills") or [],
        }
        for source, target in EXERCISE_FIELD_ALIASES.items():
            if source in exercise and exercise[source] is not None and target not in item:
                item[target] = exercise[source]
        for rich_field in ["hint", "hints", "tags", "media_references"]:
            if rich_field in exercise:
                item[rich_field] = exercise[rich_field]
        for field in ("correct_feedback", "incorrect_feedback"):
            text = str(item.get(field) or "").strip()[:MAX_FEEDBACK_LENGTH]
            if text:
                item[field] = text
            else:
                item.pop(field, None)
        accepted = _accepted_answers(
            exercise.get("accepted_answers", exercise.get("acceptedAnswers"))
        )
        if accepted:
            item["accepted_answers"] = accepted
        else:
            item.pop("accepted_answers", None)
        # A key whose solutions may come in any order (`answer_judging`); only
        # `true` says so, and a row that does not say so carries no field.
        if item.get(answer_judging.UNORDERED_FIELD) is True:
            item[answer_judging.UNORDERED_FIELD] = True
        else:
            item.pop(answer_judging.UNORDERED_FIELD, None)
        options = _options(exercise.get("options", exercise.get("choices")))
        if options:
            item["options"] = options
        else:
            item.pop("options", None)
        authored_key = item.pop(multi_select.FIELD, None)
        if authored_key not in (None, []):
            item[multi_select.FIELD] = multi_select.normalize_key(authored_key)
        key = multi_select.correct_options(item) if multi_select.is_one(item) else None
        if key is not None:
            # The key is the set; `correct_answer` is what a reader is shown of it.
            item["answer_key"] = item["correct_answer"] = multi_select.answer_text(options, key)
        for field in (grid_drawing.GRID_FIELD, grid_drawing.CHECKS_FIELD, grid_drawing.SOLUTIONS_FIELD):
            if item.get(field) in (None, [], {}):
                item.pop(field, None)
        grid_drawing.normalize(item)
        drawn = grid_drawing.first_solution_text(item) if grid_drawing.is_one(item) else None
        if drawn:
            # The checks judge; `correct_answer` writes out the first solution.
            item["answer_key"] = item["correct_answer"] = drawn
        passage = exercise_passage.normalize(exercise.get(exercise_passage.FIELD))
        if passage is not None:
            item[exercise_passage.FIELD] = passage
        else:
            item.pop(exercise_passage.FIELD, None)
        figure = str(exercise.get("figure") or "").strip()
        if figure:
            item["figure"] = figure
        else:
            item.pop("figure", None)
        option_figures = exercise.get("option_figures", exercise.get("optionFigures"))
        if isinstance(option_figures, list | tuple) and any(str(f or "").strip() for f in option_figures):
            item["option_figures"] = [str(f or "").strip() for f in option_figures]
        else:
            item.pop("option_figures", None)
        causes = error_causes.normalize(error_causes.authored(exercise))
        if causes:
            item[error_causes.FIELD] = causes
        else:
            item.pop(error_causes.FIELD, None)
        translations = exercise_localization.normalize_translations(exercise.get("translations"))
        for text in translations.values():
            # A translated feedback is held to the stored one's length.
            for field in ("correct_feedback", "incorrect_feedback"):
                if field in text:
                    text[field] = text[field][:MAX_FEEDBACK_LENGTH]
                    if not text[field]:
                        del text[field]
        if translations:
            item["translations"] = translations
        else:
            item.pop("translations", None)
        normalized.append(item)
    return normalized


def _options(value: Any) -> list[str]:
    """The options of a choice exercise, in their order; empty for a typed answer."""
    if not isinstance(value, list | tuple):
        return []
    return [str(item).strip() for item in value if item is not None and str(item).strip()]


def _accepted_answers(value: Any) -> list[str]:
    """Other writings of the key that also count; stripped, de-duplicated, bounded."""
    if not isinstance(value, list | tuple):
        return []
    accepted: list[str] = []
    for raw in value:
        text = "" if raw is None else str(raw).strip()
        text = text[: answer_judging.MAX_ACCEPTED_ANSWER_LENGTH]
        if text and text not in accepted:
            accepted.append(text)
    return accepted[: answer_judging.MAX_ACCEPTED_ANSWERS]


def _validate_publish_ready(
    lesson: dict[str, Any],
    exercises: list[dict[str, Any]],
    *,
    level: str,
) -> None:
    issues = _validation_issues(lesson, exercises, level=level)
    blocking = [issue["field"] for issue in issues if issue["severity"] == "blocking"]
    if blocking:
        raise _validation_failed(blocking)


def _with_state(
    version: dict[str, Any],
    state: str,
    user: dict[str, Any],
    *,
    review_state: str | None = None,
) -> dict[str, Any]:
    updated = dict(version)
    updated["state"] = state
    if review_state is not None:
        updated["review_state"] = review_state
    updated["updated_by"] = _actor_id(user)
    updated["updated_at"] = _now()
    return updated


def _require_state(version: dict[str, Any], allowed: set[str], refusal: CurriculumErrorCode) -> None:
    if version.get("state") not in allowed:
        raise RuleViolation(refusal, internal_detail=f"state={version.get('state')}")


def _require_capability(user: dict[str, Any], *allowed: str) -> None:
    granted = curriculum_capabilities(user)
    if not granted.intersection(allowed):
        raise RuleViolation(
            CurriculumErrorCode.CURRICULUM_CAPABILITY_REQUIRED,
            internal_detail=f"required one of {sorted(allowed)}",
        )


def curriculum_capabilities(user: dict[str, Any]) -> set[str]:
    # ``get_current_user`` constructs this one top-level map from Actor.current_grants.
    # Nested claims/profile/metadata/permissions/scopes are never consulted.
    capabilities = user.get("capabilities")
    if not isinstance(capabilities, dict):
        return set()
    return {
        str(capability)
        for capability, status in capabilities.items()
        if status is True or str(status).lower() == "granted"
    } & CURRICULUM_CAPABILITIES


def _coerce_capabilities(value: Any) -> set[str]:
    if value is None:
        return set()
    if isinstance(value, str):
        return {item.strip() for item in value.replace(",", " ").split() if item.strip()}
    if isinstance(value, dict):
        granted = set()
        for key, state in value.items():
            if state is True or str(state).lower() in {"active", "enabled", "granted", "allow"}:
                granted.add(str(key))
        return granted
    if isinstance(value, list | tuple | set):
        granted = set()
        for item in value:
            if isinstance(item, dict):
                granted.update(_coerce_capabilities(item))
            else:
                granted.add(str(item))
        return granted
    return set()


def _patch_lesson(public_id: str, current: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    lesson = dict(current)
    lesson["lesson_id"] = public_id
    raw_patch = payload.get("lesson")
    patch: dict[str, Any] = raw_patch if isinstance(raw_patch, dict) else payload
    for source, target in LESSON_FIELD_ALIASES.items():
        if source in patch and patch[source] is not None:
            lesson[target] = patch[source]
    # Names given only in `titles` rename the lesson in German too.
    given = curriculum_names.normalized_titles(patch.get("titles"))
    if "de" in given and patch.get("title") is None:
        lesson["title"] = given["de"]
    lesson = named_lesson(lesson)
    if "estimated_minutes" in lesson:
        lesson["estimated_minutes"] = int(lesson["estimated_minutes"])
    if "order" in lesson:
        lesson["order"] = int(lesson["order"])
    stated = {key: current[key] for key in ("extension", "requires_points") if key in current}
    for source, target in (("extension", "extension"), ("requires_points", "requires_points"),
                           ("requiresPoints", "requires_points")):
        if source in patch:
            stated[target] = patch[source]
    lesson.pop("extension", None)
    lesson.pop("requires_points", None)
    lesson.update(_lesson_readiness(stated))
    return lesson


def _patch_exercises(
    public_id: str,
    current: list[dict[str, Any]],
    payload: dict[str, Any],
) -> list[dict[str, Any]]:
    if "exercises" in payload:
        return _exercise_payloads(public_id, payload.get("exercises") or [])

    exercises = [dict(item) for item in current]
    operations = payload.get("exerciseOperations") or payload.get("exercise_operations") or []
    for operation in operations:
        if not isinstance(operation, dict):
            continue
        action = str(operation.get("op") or operation.get("action") or "").lower()
        exercise_id = operation.get("exerciseId") or operation.get("exercise_id")
        if action == "add":
            exercises.extend(_exercise_payloads(public_id, [operation.get("exercise") or operation]))
        elif action == "remove" and exercise_id:
            exercises = [item for item in exercises if item.get("exercise_id") != exercise_id]
        elif action == "update" and exercise_id:
            exercises = [
                _merge_exercise(public_id, item, operation.get("exercise") or operation)
                if item.get("exercise_id") == exercise_id
                else item
                for item in exercises
            ]
        elif action == "reorder":
            order = operation.get("exerciseIds") or operation.get("exercise_ids") or []
            order_index = {str(item): index + 1 for index, item in enumerate(order)}
            for item in exercises:
                if item.get("exercise_id") in order_index:
                    item["order"] = order_index[item["exercise_id"]]

    return _renumber_exercises(public_id, exercises)


def _merge_exercise(
    public_id: str,
    current: dict[str, Any],
    patch: dict[str, Any],
) -> dict[str, Any]:
    merged = dict(current)
    for source, target in EXERCISE_FIELD_ALIASES.items():
        if source in patch and patch[source] is not None:
            merged[target] = patch[source]
    return _exercise_payloads(public_id, [merged])[0]


def _renumber_exercises(public_id: str, exercises: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ordered = sorted(exercises, key=lambda item: int(item.get("order") or 9999))
    for index, item in enumerate(ordered, start=1):
        item["order"] = index
        item["lesson_id"] = public_id
    return ordered


def _validation_issues(
    lesson: dict[str, Any],
    exercises: list[dict[str, Any]],
    *,
    level: str,
) -> list[dict[str, Any]]:
    issues = []
    for key in ["lesson_id", "title", "objective", "subject_id", "topic_id", "grade_level"]:
        if not lesson.get(key):
            issues.append(_validation_issue(key, Issue.of(IssueCode.LESSON_FIELD_MISSING)))
    issues.extend(_attribution_issues(lesson))
    issues.extend(_lesson_prerequisite_issues(lesson))
    issues.extend(
        _validation_issue(field, issue)
        for field, issue in lesson_sections.issues(lesson.get("sections"))
    )
    if level in {"review", "publish"} and not exercises:
        issues.append(_validation_issue("exercises", Issue.of(IssueCode.EXERCISE_REQUIRED)))
    seen_exercise_ids: set[object] = set()
    for index, exercise in enumerate(exercises):
        exercise_id = exercise.get("exercise_id")
        if exercise_id and exercise_id in seen_exercise_ids:
            issues.append(
                _validation_issue(
                    f"exercises[{index}].exercise_id",
                    Issue.of(IssueCode.EXERCISE_ID_REPEATED),
                )
            )
        seen_exercise_ids.add(exercise_id)
    if level == "publish":
        for index, exercise in enumerate(exercises, start=1):
            for key in ["exercise_id", "prompt", "difficulty", "answer_key", "explanation"]:
                if not exercise.get(key):
                    issues.append(
                        _validation_issue(
                            f"exercises[{index - 1}].{key}",
                            Issue.of(IssueCode.EXERCISE_FIELD_MISSING),
                        )
                    )
    for index, exercise in enumerate(exercises):
        issues.extend(
            _validation_issue(f"exercises[{index}].{field}", issue)
            for field, issue in _choice_issues(exercise)
        )
        options = exercise.get("options") if isinstance(exercise.get("options"), list) else None
        issues.extend(
            _validation_issue(f"exercises[{index}].figure", issue)
            for issue in exercise_localization.figure_issues(exercise, options)
        )
        issues.extend(
            _validation_issue(f"exercises[{index}].{exercise_passage.FIELD}", issue)
            for issue in exercise_passage.issues(exercise)
        )
        issues.extend(
            _validation_issue(f"exercises[{index}].{field}", issue)
            for field, issue in exercise_localization.translation_issues(
                exercise, max_text=MAX_EXERCISE_TEXT
            )
        )
        issues.extend(
            _validation_issue(f"exercises[{index}].{field}", issue)
            for field, issue in error_causes.issues(exercise)
        )
    issues.extend(_skill_issues(lesson, exercises))
    return issues


def _choice_issues(exercise: dict[str, Any]) -> list[tuple[str, Issue]]:
    """What is wrong with how an exercise is answered: a grid drawing's grid,
    checks and solutions (`grid_drawing`), else its options (`_option_issues`)."""
    if grid_drawing.is_one(exercise):
        found = [*grid_drawing.issues(exercise), *multi_select.stray_issues(exercise)]
        if exercise.get("options"):
            found.append(("options", Issue.of(IssueCode.OPTIONS_WITHOUT_CHOICE)))
        return found
    return [*grid_drawing.stray_issues(exercise), *_option_issues(exercise)]


def _option_issues(exercise: dict[str, Any]) -> list[tuple[str, Issue]]:
    """A choice exercise offers at least two different options, one of them its key;
    a choose-several one (`multi_select`) a set of them, maybe as hotspots in its figure."""
    options = exercise.get("options")
    if multi_select.is_one(exercise):
        found = multi_select.issues(exercise)
        if isinstance(options, list) and len(
            {answer_judging.normalize_answer(option) for option in options}
        ) != len(options):
            found.append(("options", Issue.of(IssueCode.OPTIONS_READ_THE_SAME)))
        return found
    stray = multi_select.stray_issues(exercise)
    if exercise.get("type") != "multiple_choice":
        return [*stray, ("options", Issue.of(IssueCode.OPTIONS_WITHOUT_CHOICE))] if options else stray
    if not isinstance(options, list) or len(options) < 2:
        return [*stray, ("options", Issue.of(IssueCode.TOO_FEW_OPTIONS))]
    if len({answer_judging.normalize_answer(option) for option in options}) != len(options):
        return [*stray, ("options", Issue.of(IssueCode.OPTIONS_READ_THE_SAME))]
    key = str(exercise.get("answer_key") or "")
    if key and key not in options:
        return [*stray, ("answer_key", Issue.of(IssueCode.ANSWER_NOT_AN_OPTION))]
    return stray


def _attribution_issues(lesson: dict[str, Any]) -> list[dict[str, Any]]:
    """A lesson belongs to the unit it names, and inherits that unit's topic and subject."""
    unit_id = str(lesson.get("unit_id") or "").strip()
    if not unit_id:
        return [_validation_issue("unit_id", Issue.of(IssueCode.UNIT_MISSING))]
    unit = curriculum_ops_repo.get_practice_unit(unit_id)
    if unit is None:
        return [_validation_issue("unit_id", Issue.of(IssueCode.UNIT_UNKNOWN))]
    issues = []
    if str(unit.get("topic_id") or "") != str(lesson.get("topic_id") or ""):
        issues.append(_validation_issue("topic_id", Issue.of(IssueCode.TOPIC_NOT_THE_UNITS)))
    if not curriculum_service.same_subject(unit.get("subject_id", ""), lesson.get("subject_id", "")):
        issues.append(_validation_issue("subject_id", Issue.of(IssueCode.SUBJECT_NOT_THE_UNITS)))
    return issues


def _lesson_prerequisite_issues(lesson: dict[str, Any]) -> list[dict[str, Any]]:
    references = _normalized_ids(lesson.get("prerequisite_lesson_ids"))
    if not references:
        return []
    lesson_id = str(lesson.get("lesson_id") or "")
    known = {str(item.get("lesson_id") or ""): item for item in practice_repo.get_lessons()}
    reason = None
    for reference in references:
        related = known.get(reference)
        if reference == lesson_id or related is None:
            reason = IssueCode.PREREQUISITE_UNKNOWN
            break
        if str(related.get("unit_id") or "") != str(lesson.get("unit_id") or "") and str(
            related.get("topic_id") or ""
        ) != str(lesson.get("topic_id") or ""):
            reason = IssueCode.PREREQUISITE_UNRELATED
            break
    if reason is None:
        graph = {
            known_id: _normalized_ids(item.get("prerequisite_lesson_ids"))
            for known_id, item in known.items()
        }
        graph[lesson_id] = references
        if _closes_a_cycle(graph, lesson_id):
            reason = IssueCode.PREREQUISITE_CYCLE
    if reason is None:
        return []
    return [_validation_issue("prerequisite_lesson_ids", Issue.of(reason))]


def _closes_a_cycle(graph: dict[str, list[str]], start: str) -> bool:
    """Whether `start` is reachable from its own prerequisites."""
    seen: set[str] = set()
    pending = list(graph.get(start, []))
    while pending:
        current = pending.pop()
        if current == start:
            return True
        if current in seen:
            continue
        seen.add(current)
        pending.extend(graph.get(current, []))
    return False


def _skill_issues(
    lesson: dict[str, Any],
    exercises: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Every skill must be in the vocabulary and owned by this lesson's unit (#58).

    Belonging is checked the same way the lesson's own topic and subject are:
    a skill that names another unit would put the same skill point under two
    stars, which stoa-frontend#9 point 12 rules out.
    """
    unit_id = str(lesson.get("unit_id") or "")
    issues: list[dict[str, Any]] = []
    for index, exercise in enumerate(exercises):
        raw = exercise.get("skills") or []
        if not isinstance(raw, list | tuple):
            issues.append(_validation_issue(f"exercises[{index}].skills", Issue.of(IssueCode.SKILLS_NOT_A_LIST)))
            continue
        for skill in raw:
            owner = curriculum_translations.skill_unit_id(str(skill))
            if owner is None:
                issues.append(
                    _validation_issue(
                        f"exercises[{index}].skills",
                        Issue.of(IssueCode.SKILL_UNKNOWN, skill=skill),
                    )
                )
            elif unit_id and owner != unit_id:
                issues.append(
                    _validation_issue(
                        f"exercises[{index}].skills",
                        Issue.of(
                            IssueCode.SKILL_IN_ANOTHER_UNIT, skill=skill, unit=owner, lesson_unit=unit_id
                        ),
                    )
                )
    return issues


def _validate_skills(lesson: dict[str, Any], exercises: list[dict[str, Any]]) -> None:
    issues = _skill_issues(lesson, exercises)
    if issues:
        raise _validation_failed(list(dict.fromkeys(issue["field"] for issue in issues)))


def _validation_failed(fields: list[str]) -> RuleViolation:
    """The draft has a blocking issue in `fields`; the validation report says what (#112)."""
    return RuleViolation(CurriculumErrorCode.VALIDATION_FAILED, fields=fields)


def _validation_issue(field: str, issue: Issue) -> dict[str, Any]:
    """One line of the validation report: the field, the problem's code and its sentence.

    The console translates by `code` and `params` (#112); `message` is the
    English sentence for a client that does not know the code.
    """
    return {
        "severity": "blocking",
        "field": field,
        "code": issue.code.value,
        "params": issue.values,
        "message": issue.message(),
        "hint": "Provide this field before submitting or publishing the draft.",
    }


def _diff_dicts(prefix: str, before: dict[str, Any], after: dict[str, Any]) -> list[dict[str, Any]]:
    changes = []
    for key in sorted(set(before) | set(after)):
        if key in {"PK", "SK", "entity_type"}:
            continue
        if before.get(key) != after.get(key):
            changes.append(
                {
                    "path": f"{prefix}.{key}",
                    "type": "modified" if key in before and key in after else "added" if key in after else "removed",
                    "before": before.get(key),
                    "after": after.get(key),
                }
            )
    return changes


def _diff_exercises(before: list[dict[str, Any]], after: list[dict[str, Any]]) -> list[dict[str, Any]]:
    before_by_id = {_exercise_id(item): item for item in before}
    after_by_id = {_exercise_id(item): item for item in after}
    changes = []
    for exercise_id in sorted(set(before_by_id) | set(after_by_id)):
        if exercise_id not in before_by_id:
            changes.append({"path": f"exercises.{exercise_id}", "type": "added", "after": after_by_id[exercise_id]})
        elif exercise_id not in after_by_id:
            changes.append({"path": f"exercises.{exercise_id}", "type": "removed", "before": before_by_id[exercise_id]})
        else:
            changes.extend(_diff_dicts(f"exercises.{exercise_id}", before_by_id[exercise_id], after_by_id[exercise_id]))
    return changes


def _exercise_id(item: dict[str, Any]) -> str:
    exercise_id = item.get("exercise_id")
    if not isinstance(exercise_id, str) or not exercise_id:
        raise RuntimeError("invalid curriculum exercise")
    return exercise_id


def _manifest(
    public_id: str,
    version: dict[str, Any],
    pointer: dict[str, Any],
    user: dict[str, Any],
    now: str,
    reason: str | None,
    *,
    operation: str = "publish",
) -> dict[str, Any]:
    return {
        "manifest_id": f"manifest_{uuid4().hex}",
        "public_id": public_id,
        "operation": operation,
        "lesson_version_id": version["version_id"],
        "exercise_version_ids": [
            {
                "exercise_id": item["exercise_id"],
                "version_id": version["version_id"],
                "order": item["order"],
            }
            for item in version.get("exercises") or []
        ],
        "previous_published_version_id": pointer.get("published_version_id"),
        "created_by": _actor_id(user),
        "created_at": now,
        "reason": reason,
    }


def _audit(
    public_id: str,
    user: dict[str, Any],
    operation: str,
    from_state: str | None,
    to_state: str | None,
    version_id: str | None,
    reason: str | None,
) -> None:
    curriculum_ops_repo.append_audit_event(
        public_id,
        {
            "event_id": f"event_{uuid4().hex}",
            "public_id": public_id,
            "version_id": version_id,
            "operation": operation,
            "from_state": from_state,
            "to_state": to_state,
            "reason": reason,
            "actor_id": _actor_id(user),
            "actor_role": user.get("role"),
            "actor_capabilities": sorted(curriculum_capabilities(user)),
            "created_at": _now(),
        },
    )


def _version_response(version: dict[str, Any], *, include_content: bool = False) -> dict[str, Any]:
    response = {
        "publicLessonId": version.get("public_id"),
        "versionId": version.get("version_id"),
        "state": version.get("state"),
        "reviewState": version.get("review_state"),
        "updatedAt": version.get("updated_at"),
        "updatedBy": version.get("updated_by"),
    }
    if include_content:
        response["lesson"] = version.get("lesson") or {}
        response["exercises"] = version.get("exercises") or []
    return response


def _lesson_version_response(
    version: dict[str, Any],
    published_version_id: str | None,
    *,
    include_content: bool = False,
) -> dict[str, Any]:
    """A version as the console sees it next to its lesson's live version (#111).

    `publishedVersionId` is the lesson's pointer, which the console sends back as
    `expectedPublishedVersionId`. The state is read against it rather than stored:
    the live version is `published` whatever state it was rolled back from, and a
    version that was published and has since been replaced is `superseded`. The
    stored rows keep the state they were last written with, so nothing is migrated."""
    response = _version_response(version, include_content=include_content)
    response["state"] = _effective_state(version, published_version_id)
    response["publishedVersionId"] = published_version_id
    return response


def _effective_state(version: dict[str, Any], published_version_id: str | None) -> Any:
    stored = version.get("state")
    # A lesson without a live version has nothing to be replaced by.
    if published_version_id is None:
        return stored
    if version.get("version_id") == published_version_id:
        return "published"
    if stored == "published":
        return "superseded"
    return stored


def _pointer_response(pointer: dict[str, Any]) -> dict[str, Any]:
    return {
        "publicLessonId": pointer.get("public_id"),
        "publishedVersionId": pointer.get("published_version_id"),
        "manifestId": pointer.get("manifest_id"),
        "updatedAt": pointer.get("updated_at"),
    }


def _manifest_response(manifest: dict[str, Any]) -> dict[str, Any]:
    return {
        "manifestId": manifest.get("manifest_id"),
        "lessonVersionId": manifest.get("lesson_version_id"),
        "previousPublishedVersionId": manifest.get("previous_published_version_id"),
        "operation": manifest.get("operation"),
    }


def _audit_response(event: dict[str, Any]) -> dict[str, Any]:
    return {
        "eventId": event.get("event_id"),
        "publicLessonId": event.get("public_id"),
        "versionId": event.get("version_id"),
        "operation": event.get("operation"),
        "fromState": event.get("from_state"),
        "toState": event.get("to_state"),
        "reason": event.get("reason"),
        "actorId": event.get("actor_id"),
        "actorRole": event.get("actor_role"),
        "actorCapabilities": event.get("actor_capabilities") or [],
        "createdAt": event.get("created_at"),
    }


def _actor_id(user: dict[str, Any]) -> str:
    return str(user.get("sub") or user.get("username") or "unknown")


def _clean_id(value: Any) -> str:
    cleaned = str(value or "").strip()
    if not cleaned:
        raise _validation_failed(["id"])
    return cleaned


def _now() -> str:
    return datetime.now(UTC).isoformat()

"""Curriculum catalog projections built from existing practice content, and
the one entry point for subject ids (#354): the alias table, the supported
subjects, and how a subject is read, compared and refused."""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from decimal import Decimal
from typing import Any

from stoa.db.repositories import curriculum_ops_repo, practice_repo
from stoa.services import curriculum_cache, curriculum_names, practice_projection_service
from stoa.services import curriculum_translations, message_catalog
from stoa.services.practice_errors import PracticeErrorCode, PracticeViolation

# ── Subject ids ───────────────────────────────────────────────────────────
#
# The one place a subject id is read (#317, #354). `math` is canonical: every
# response, profile and conversation says it. The content rows keep the key
# they were seeded with (`mathematics`), and the progress and answer rows copy
# it, so stored values are normalised when read rather than migrated.

# Every subject the platform teaches, with its rollout mark and how the answer
# model is told to treat it. The `label` is for the model's prompt
# (`learning_profile_service.subject_prompt_context`); a reader is shown the
# message catalog's `subject.<id>` (#637, #662).
SUPPORTED_SUBJECTS: dict[str, dict[str, str]] = {
    "math": {
        "label": "Mathematics",
        "rollout_state": "active",
        "prompt_focus": "Use step-by-step mathematical reasoning and keep the student doing the thinking.",
    },
    "physics": {
        "label": "Physics",
        "rollout_state": "foundation",
        "prompt_focus": "Explain concepts with simple physical intuition, units, and step-by-step reasoning.",
    },
    "german": {
        "label": "German",
        "rollout_state": "foundation",
        "prompt_focus": "Treat this as language learning: correct, explain grammar or wording, and give examples.",
    },
    "english": {
        "label": "English",
        "rollout_state": "foundation",
        "prompt_focus": "Treat this as language learning: correct, explain grammar or wording, and give examples.",
    },
}

# Other spellings of a supported subject, lowercased. Matched after trimming
# and lowercasing, so `Mathematik` and ` MATHEMATICS ` are found here too.
_SUBJECT_ALIASES = {
    "mathematics": "math",
    "mathematik": "math",
    "physik": "physics",
    "deutsch": "german",
    "englisch": "english",
}


def subject_id(value: object) -> str | None:
    """The canonical id of a subject the platform teaches, else None.

    Nothing unknown is guessed: `chemistry`, a blank or a number is None, not
    `math`. A caller that has to have a subject refuses (`require_subject`);
    one that only compares uses `subject_key`.
    """
    if not isinstance(value, str):
        return None
    text = value.strip().lower()
    text = _SUBJECT_ALIASES.get(text, text)
    return text if text in SUPPORTED_SUBJECTS else None


def subject_key(value: object) -> str:
    """What two subject values are compared by: the canonical id when known,
    else the stored text trimmed and lowercased, so an unknown value still
    matches only itself."""
    return subject_id(value) or str(value if value is not None else "").strip().lower()


def readable_subject(stored: object) -> str:
    """A stored subject as a client reads it back: the canonical id, else the
    stored text unchanged, so a value written before writes were checked can
    still be seen and corrected."""
    return subject_id(stored) or str(stored if stored is not None else "")


def counted_subject(stored: object) -> str:
    """The subject a stored record is counted under in learning aggregates:
    the canonical id, with no subject and an unknown one counted as math.

    Only for tallies over old records (weak topics, activity, memory), where a
    record has to land in some bucket and math is the subject the platform
    teaches in full. Nothing a client writes and no prompt goes through here.
    An Ask question of a session opened for no subject is not an old record:
    it is counted by `asked_subject`.
    """
    return subject_id(stored) or "math"


def asked_subject(stored: object, named: Iterable[object] = ()) -> str | None:
    """The subject one Ask question is counted under (#731), or None for none.

    `stored` is the subject its session was opened for; a session that has one
    counts there (`counted_subject`). A session opened for no subject (#729:
    asked from the star map's home) stores none, and each of its questions
    counts under the subject of the first star its answer named that belongs
    to one: `named` are those stars' subjects, in the order the answer named
    them. With none, the question counts under no subject, which a reader is
    shown as "general" (`activity.subject.unknown`), never as math.

    Every session opened before #729 stored a subject, so nothing counted from
    one changes.
    """
    if stored is not None and not (isinstance(stored, str) and not stored.strip()):
        return counted_subject(stored)
    return next((canonical for value in named if (canonical := subject_id(value))), None)


def filed_subjects(catalog: Mapping[str, Any]) -> dict[str, object]:
    """The subject each unit and topic of a student catalog is filed under, by
    id, as stored; a unit's first."""
    subjects: dict[str, object] = {}
    for key in ("units", "topics"):
        for row in catalog.get(key) or ():
            if isinstance(row, Mapping) and row.get("id"):
                subjects.setdefault(str(row["id"]), row.get("subjectId"))
    return subjects


def same_subject(stored: object, requested: object) -> bool:
    return subject_key(stored) == subject_key(requested)


def require_subject(value: object, *, field: str) -> str:
    """The canonical id of a subject a client is writing; anything else is
    refused with `subject_unknown`, naming the request field."""
    canonical = subject_id(value)
    if canonical is None:
        raise PracticeViolation(PracticeErrorCode.SUBJECT_UNKNOWN, fields=[field])
    return canonical


def require_subjects(values: Iterable[object], *, field: str) -> list[str]:
    """Each subject of a list a client is writing, canonical and each once."""
    return list(dict.fromkeys(require_subject(value, field=field) for value in values))


VISIBLE_STATES = {"active"}
PREVIEW_ROLES = {"admin", "teacher"}


def list_catalog(
    *,
    subject_id: str | None = None,
    grade_level: str | None = None,
    rollout_state: str | None = None,
    include_preview: bool = False,
    locale: str = "de",
    lesson_rows: Sequence[Mapping[str, Any]] | None = None,
    snapshot: curriculum_cache.Snapshot | None = None,
) -> dict[str, Any]:
    """The catalog: subjects, topics, units and lessons, each kind read once.

    The student view comes from the kept curriculum (`curriculum_cache`), or
    from `snapshot` when the caller holds one; a preview reader's is read now.
    `lesson_rows` are every lesson row (`practice_repo.get_lessons()`) when the
    caller has already read them for something else.
    """
    if include_preview or lesson_rows is not None:
        return _catalog(
            subject_id=subject_id,
            grade_level=grade_level,
            rollout_state=rollout_state,
            include_preview=include_preview,
            locale=locale,
            subject_rows=practice_repo.get_subjects(),
            topic_rows=practice_repo.get_topics(subject_id),
            unit_rows=practice_repo.get_all_units(),
            lesson_rows=practice_repo.get_lessons() if lesson_rows is None else lesson_rows,
            challenges=lambda lesson_id: practice_repo.get_challenges(lesson_id),
        )
    rows = snapshot if snapshot is not None else curriculum_cache.current()
    key = ("catalog", subject_id, grade_level, rollout_state, locale)
    built = rows.once(
        key,
        lambda: _catalog(
            subject_id=subject_id,
            grade_level=grade_level,
            rollout_state=rollout_state,
            include_preview=False,
            locale=locale,
            subject_rows=rows.subjects,
            topic_rows=[
                topic for topic in rows.topics
                if not subject_id or same_subject(topic.get("subject_id", ""), subject_id)
            ],
            unit_rows=rows.units,
            lesson_rows=rows.lessons,
            challenges=lambda lesson_id: _kept_or_read(rows, lesson_id),
        ),
    )
    return _handed_out(built)


def _kept_or_read(rows: curriculum_cache.Snapshot, lesson_id: str) -> list[dict[str, Any]]:
    kept = rows.lesson_challenges(lesson_id)
    return practice_repo.get_challenges(lesson_id) if kept is None else kept


def _handed_out(catalog: Mapping[str, Any]) -> dict[str, Any]:
    """A kept catalog as a caller may change it without changing what is kept."""
    return {
        key: [dict(item) if isinstance(item, Mapping) else item for item in value]
        if isinstance(value, list)
        else value
        for key, value in catalog.items()
    }


def _catalog(
    *,
    subject_id: str | None,
    grade_level: str | None,
    rollout_state: str | None,
    include_preview: bool,
    locale: str,
    subject_rows: Iterable[Mapping[str, Any]],
    topic_rows: Iterable[Mapping[str, Any]],
    unit_rows: Iterable[Mapping[str, Any]],
    lesson_rows: Iterable[Mapping[str, Any]],
    challenges: Callable[[str], list[dict[str, Any]]],
) -> dict[str, Any]:
    topic_rows, unit_rows, lesson_rows = list(topic_rows), list(unit_rows), list(lesson_rows)
    names = curriculum_names.for_reader(locale, rows=[*topic_rows, *unit_rows, *lesson_rows])
    subjects = [
        _build_subject(subject, locale)
        for subject in sorted(subject_rows, key=lambda item: _as_int(item.get("order", 0)))
        if _subject_matches(subject, subject_id, grade_level)
        and _matches_state(subject, rollout_state, include_preview)
        and subject_key(subject.get("subject_id", "")) in SUPPORTED_SUBJECTS
    ]
    topics = [
        _build_topic(topic, names)
        for topic in sorted(topic_rows, key=lambda item: _as_int(item.get("order", 0)))
        if _topic_matches(topic, subject_id, grade_level) and _matches_state(topic, rollout_state, include_preview)
    ]
    units = [
        _build_unit(unit, names)
        for unit in sorted(_all_units(topics, unit_rows), key=lambda item: (subject_key(item.get("subject_id", "")), item.get("topic_id", ""), _as_int(item.get("order", 0))))
        if _matches_state(unit, rollout_state, include_preview)
    ]
    lessons = [
        _build_lesson(lesson, exercise_count=_exercise_count(lesson, include_preview, challenges), names=names)
        for lesson in sorted(lesson_rows, key=lambda item: (item.get("topic_id", ""), item.get("unit_id", ""), _as_int(item.get("order", 0))))
        if _lesson_matches(lesson, subject_id, grade_level) and _matches_state(lesson, rollout_state, include_preview)
    ]

    return {
        "subjects": subjects,
        "topics": topics,
        "units": units,
        "lessons": lessons,
        "rolloutSubjects": sorted(SUPPORTED_SUBJECTS),
        "includePreview": include_preview,
        "source": "practice_backfill",
    }


def get_lesson_detail(
    lesson_id: str,
    *,
    include_preview: bool = False,
    locale: str = "de",
) -> dict[str, Any] | None:
    lesson = practice_repo.get_lesson(lesson_id)
    if not lesson or not _is_visible(lesson, include_preview):
        return None

    exercises = [
        practice_projection_service.build_exercise_preview(exercise, locale)
        for exercise in _active_exercises_for_lesson(lesson_id, include_preview)
    ]
    return practice_projection_service.build_curriculum_lesson_preview(lesson, exercises, locale=locale)


def list_exercises(
    *,
    lesson_id: str | None = None,
    subject_id: str | None = None,
    topic_id: str | None = None,
    difficulty: str | None = None,
    rollout_state: str | None = None,
    include_preview: bool = False,
    locale: str = "de",
) -> dict[str, Any]:
    raw_items = practice_repo.get_all_challenges(lesson_id=lesson_id, subject_id=subject_id, topic_id=topic_id)
    return _exercise_list(
        raw_items,
        difficulty=difficulty,
        rollout_state=rollout_state,
        include_preview=include_preview,
        locale=locale,
    )


def _exercise_list(
    raw_items: list[dict[str, Any]],
    *,
    difficulty: str | None,
    rollout_state: str | None,
    include_preview: bool,
    locale: str,
) -> dict[str, Any]:
    items = [
        practice_projection_service.build_exercise_preview(item, locale)
        for item in sorted(raw_items, key=lambda challenge: (challenge.get("lesson_id", ""), _as_int(challenge.get("order", 0))))
        if _matches_state(item, rollout_state, include_preview)
        and (difficulty is None or str(item.get("difficulty", "")).lower() == difficulty.lower())
    ]
    return {"items": items, "count": len(items)}


#: How many of a topic's exercises one read of its shelf asks for, when the
#: caller wants only the first few (#513).
TOPIC_EXERCISE_PAGE = 10


def topic_exercise_reader(
    *, include_preview: bool = False, locale: str = "de", first: int | None = None
) -> Callable[[str, str], list[dict[str, Any]]]:
    """`read(subject_id, topic_id)`: what `list_exercises` lists for that
    subject and topic - its `first` items, when given.

    A topic's exercises are read through its shelf in GSI-TopicShelf, in the
    order `list_exercises` lists them, so the first few are a page of reads
    however many exercises the topic or the curriculum holds (#513). A learning
    memory with a dozen weak topics read every exercise row once per topic
    before (#496), then every exercise row once.

    Without a topic there is no shelf: every exercise is read, once, on the
    first such call, and filtered as `get_all_challenges` filters them.
    """
    loaded: list[dict[str, Any]] | None = None

    def visible(item: dict[str, Any], subject_id: str) -> bool:
        return (not subject_id or same_subject(item.get("subject_id", ""), subject_id)) and (
            _matches_state(item, None, include_preview)
        )

    def read(subject_id: str, topic_id: str) -> list[dict[str, Any]]:
        nonlocal loaded
        if topic_id:
            raw_items: list[dict[str, Any]] = []
            page_size = None if first is None else max(first, TOPIC_EXERCISE_PAGE)
            for item in practice_repo.topic_challenges(topic_id, page_size=page_size):
                if not visible(item, subject_id):
                    continue
                raw_items.append(item)
                if first is not None and len(raw_items) >= first:
                    break
        else:
            if loaded is None:
                loaded = practice_repo.get_all_challenges()
            raw_items = [item for item in loaded if visible(item, subject_id)]
        items = _exercise_list(
            raw_items,
            difficulty=None,
            rollout_state=None,
            include_preview=include_preview,
            locale=locale,
        )["items"]
        return items if first is None else items[:first]

    return read


def skill_unit_ids(*, subject_id: str | None = None) -> dict[str, str]:
    """Every skill in the vocabulary mapped to the one unit it hangs under (#58).

    A skill claimed by two units is refused rather than resolved: merging the
    per-subject maps would silently keep the last one, and the star map would
    then draw the same skill point under two stars.
    """
    found: dict[str, str] = {}
    for subject, skills in curriculum_translations.SKILL_UNITS.items():
        if subject_id and subject_key(subject) != subject_key(subject_id):
            continue
        for skill_id, unit_id in skills.items():
            if found.get(skill_id, unit_id) != unit_id:
                raise ValueError(f"skill {skill_id} is declared under more than one unit")
            found[skill_id] = unit_id
    return found


def list_skills(*, subject_id: str | None = None, locale: str = "de") -> dict[str, Any]:
    """The skill vocabulary, named in the requested locale."""
    names = curriculum_names.for_reader(locale)
    items = [
        {
            "id": skill_id,
            "subjectId": subject_key(subject),
            "unitId": unit_id,
            "name": names.name(skill_id) or skill_id,
        }
        for subject, skills in curriculum_translations.SKILL_UNITS.items()
        if not subject_id or subject_key(subject) == subject_key(subject_id)
        for skill_id, unit_id in skills.items()
    ]
    return {"items": items, "count": len(items)}


def skill_ids_by_unit(*, subject_id: str | None = None) -> dict[str, list[str]]:
    """The skills each unit owns, in vocabulary order."""
    by_unit: dict[str, list[str]] = {}
    for skill_id, unit_id in skill_unit_ids(subject_id=subject_id).items():
        by_unit.setdefault(unit_id, []).append(skill_id)
    return by_unit


def can_preview(user: dict[str, Any]) -> bool:
    return str(user.get("role", "")).lower() in PREVIEW_ROLES


def _all_units(
    topics: list[dict[str, Any]], unit_rows: Iterable[Mapping[str, Any]] | None = None
) -> list[dict[str, Any]]:
    """The units of these topics, topic by topic, from one read of the unit rows.

    Read once per topic before, all 237 rows each time: 27 reads per catalog
    with the knowledge base published (#496)."""
    by_topic: dict[Any, list[dict[str, Any]]] = {}
    for unit in practice_repo.get_all_units() if unit_rows is None else unit_rows:
        by_topic.setdefault(unit.get("topic_id"), []).append(unit)
    units: list[dict[str, Any]] = []
    for topic in topics:
        units.extend(by_topic.get(topic["id"], ()))
    return units


def _exercise_count(
    lesson: dict[str, Any],
    include_preview: bool,
    challenges: Callable[[str], list[dict[str, Any]]] | None = None,
) -> int:
    """From the lesson's own exercise index where it has one; a preview reader also
    sees exercises not yet live, which only the challenge rows know of."""
    index = practice_repo.indexed_exercises(lesson)
    if index is not None and not include_preview:
        return len(index)
    return len(
        [
            challenge
            for challenge in (challenges or practice_repo.get_challenges)(lesson["lesson_id"])
            if _is_visible(challenge, include_preview)
        ]
    )


def _active_exercises_for_lesson(lesson_id: str, include_preview: bool) -> list[dict[str, Any]]:
    return [
        challenge
        for challenge in practice_repo.get_challenges(lesson_id)
        if _is_visible(challenge, include_preview)
    ]


def _build_subject(raw: dict[str, Any], locale: str) -> dict[str, Any]:
    """A subject the platform teaches (the caller keeps only those), named by
    the message catalog's `subject.<id>` in the reader's language, not by the
    `name` its row stores (#662)."""
    canonical = subject_key(raw["subject_id"])
    return {
        "id": canonical,
        "name": message_catalog.text(f"subject.{canonical}", locale),
        "description": raw.get("description", ""),
        "gradeLevels": raw.get("grade_levels", []),
        "language": raw.get("language", _subject_language(raw["subject_id"])),
        "rolloutState": _content_state(raw),
        "order": _as_int(raw.get("order", 0)),
    }


def _build_topic(raw: dict[str, Any], names: curriculum_names.Names) -> dict[str, Any]:
    return {
        "id": raw["topic_id"],
        "subjectId": subject_key(raw["subject_id"]),
        "gradeLevel": raw.get("grade_level", raw.get("grade_band", "")),
        "title": names.name(raw["topic_id"]) or raw["topic_id"],
        "description": raw.get("description", ""),
        "rolloutState": _content_state(raw),
        "order": _as_int(raw.get("order", 0)),
        **_placement(raw, "radius"),
    }


def _placement(raw: dict[str, Any], *extra: str) -> dict[str, Any]:
    """The offline layout's coordinates, when the row has been given them (#60).

    Absent until the layout script has run, and the read model falls back to
    its own arrangement — so a row without them is not an error, it is a map
    that has not been laid out yet.
    """
    placed: dict[str, Any] = {}
    for key in ("x", "y", *extra):
        value = raw.get(key)
        if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool):
            placed[key] = float(value)
    version = raw.get("layout_version")
    if isinstance(version, str) and version:
        placed["layoutVersion"] = version
    return placed


def _build_unit(raw: dict[str, Any], names: curriculum_names.Names) -> dict[str, Any]:
    return {
        "id": raw["unit_id"],
        "subjectId": subject_key(raw["subject_id"]),
        "gradeLevel": raw.get("grade_level", raw.get("grade_band", "")),
        "topicId": raw["topic_id"],
        "title": names.name(raw["unit_id"]) or raw["unit_id"],
        "description": raw.get("description", ""),
        "rolloutState": _content_state(raw),
        "order": _as_int(raw.get("order", 0)),
        "prerequisiteUnitIds": _prerequisite_unit_ids(raw),
        **_placement(raw),
    }


def _prerequisite_unit_ids(raw: dict[str, Any]) -> list[str]:
    value = raw.get("prerequisite_unit_ids")
    if not isinstance(value, list | tuple):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def get_prerequisites(subject_id: str) -> dict[str, list[str]]:
    """The unit prerequisite graph of one subject, one entry per unit of that subject."""
    subject = subject_key(subject_id)
    return {
        str(unit.get("unit_id") or ""): _prerequisite_unit_ids(unit)
        for unit in curriculum_ops_repo.list_practice_units()
        if subject_key(str(unit.get("subject_id") or "")) == subject
        and str(unit.get("unit_id") or "")
    }


def _build_lesson(
    raw: dict[str, Any], *, exercise_count: int, names: curriculum_names.Names
) -> dict[str, Any]:
    return {
        "id": raw["lesson_id"],
        "subjectId": subject_key(raw["subject_id"]),
        "gradeLevel": raw.get("grade_level", raw.get("grade_band", "")),
        "unitId": raw.get("unit_id", ""),
        "topicId": raw["topic_id"],
        "title": names.name(raw["lesson_id"]) or raw["lesson_id"],
        "objective": raw.get("objective", raw.get("description", "")),
        "difficulty": raw.get("difficulty", "practice"),
        "estimatedMinutes": _as_int(raw.get("estimated_minutes", 10)),
        "rolloutState": _content_state(raw),
        "exerciseCount": exercise_count,
        "source": raw.get("source", "practice_backfill"),
        **_readiness(raw),
    }


def _readiness(raw: dict[str, Any]) -> dict[str, Any]:
    """A lesson that only deepens its unit, and the knowledge points that come
    before it; absent on a lesson that states neither."""
    out: dict[str, Any] = {}
    if raw.get("extension"):
        out["extension"] = True
    points = [str(item) for item in raw.get("requires_points") or () if str(item).strip()]
    if points:
        out["requiresPoints"] = points
    return out


def _build_exercise(raw: dict[str, Any]) -> dict[str, Any]:
    """Compatibility wrapper; student curriculum projections are always answer-free."""
    return practice_projection_service.build_exercise_preview(raw)


def _subject_matches(raw: dict[str, Any], subject_id: str | None, grade_level: str | None) -> bool:
    if subject_id and subject_key(raw.get("subject_id", "")) != subject_key(subject_id):
        return False
    return _grade_matches(raw, grade_level)


def _topic_matches(raw: dict[str, Any], subject_id: str | None, grade_level: str | None) -> bool:
    if subject_id and subject_key(raw.get("subject_id", "")) != subject_key(subject_id):
        return False
    return _grade_matches(raw, grade_level)


def _lesson_matches(raw: dict[str, Any], subject_id: str | None, grade_level: str | None) -> bool:
    if subject_id and subject_key(raw.get("subject_id", "")) != subject_key(subject_id):
        return False
    return _grade_matches(raw, grade_level)


def _grade_matches(raw: dict[str, Any], grade_level: str | None) -> bool:
    if not grade_level:
        return True
    grade_values = raw.get("grade_levels") or [raw.get("grade_level", raw.get("grade_band", ""))]
    return grade_level in grade_values


def visible_to_students(raw: dict[str, Any]) -> bool:
    """Whether the student catalog shows this subject, topic, unit or lesson row:
    not archived, not in preview."""
    return _is_visible(raw, include_preview=False)


def _is_visible(raw: dict[str, Any], include_preview: bool) -> bool:
    state = _content_state(raw)
    return include_preview or state in VISIBLE_STATES


def _matches_state(raw: dict[str, Any], rollout_state: str | None, include_preview: bool) -> bool:
    if not _is_visible(raw, include_preview):
        return False
    return rollout_state is None or _content_state(raw) == rollout_state.lower()


def _content_state(raw: dict[str, Any]) -> str:
    """The rollout state of a content row, read the same way the practice projection reads it.

    The seeded topics carry `status: "available"`, the practice domain's
    student-facing availability; read as a rollout state it hid every seeded topic,
    and every unit under them, from the student catalog while `includePreview`
    showed all five. A lifecycle `status` (`draft`, `archived`) still hides a row.
    """
    return practice_projection_service.content_state(raw)


def _subject_language(subject_id: str) -> str:
    subject = subject_key(subject_id)
    if subject == "german":
        return "de"
    if subject == "english":
        return "en"
    return "neutral"


def _as_int(value: Any, default: int = 0) -> int:
    if value is None:
        return default
    if isinstance(value, Decimal):
        return int(value)
    return int(value)

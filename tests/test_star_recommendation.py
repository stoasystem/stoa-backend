"""Which star the map recommends: the one that follows the student (#164, stoa-frontend#474).

Against the pure `build_map`, as the rest of the read model's tests are. Per
subject, at most one, only in a subject the student takes:

1. a star in progress, the one with the latest evidence (ties: earlier in the
   course), whatever its prerequisites and year - `in_progress`;
2. else the current planet (#813): that of this subject's latest lighting,
   or the planet a detour to a prerequisite left; its first unlit star within
   a year of the student's, in route order;
3. else after the latest lighting - this subject's own, or another subject's
   whose successor is here (ties: furthest in the course; this subject's own
   over another's): its successor on the frontier, else the next frontier star
   after it in the course, wrapping round; since #813 by the student's year
   first, a star two or more years below only with evidence of a gap;
4. else by the student's year (#310) - `grade`, else the first frontier
   star - `start`.

What 2, 3 and 4 pick yields to an unlit prerequisite within reach, then lands
on the first unlit star of its planet's route that is within reach (#813).
Evidence does not jump the queue: it opens stars below the student's year.
`after_lit` is said only of a star that builds on the latest lighting, else
`start`. The frontier is what is not lit and has every prerequisite lit.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.db import table as db_table
from stoa.services import knowledge_map_service as km
from stoa.services import knowledge_mastery_service as mastery

LIT = mastery.LearningState.LIT
READY = mastery.LearningState.READY
IN_PROGRESS = mastery.LearningState.IN_PROGRESS


def judged(
    unit_id: str,
    state: mastery.LearningState,
    *,
    subject_id: str = "math",
    unlit: tuple[str, ...] = (),
) -> mastery.UnitMastery:
    return mastery.UnitMastery(
        unit_id=unit_id,
        topic_id="t-" + subject_id,
        subject_id=subject_id,
        state=state,
        progress=1.0 if state is LIT else 0.0,
        unmet_exercises=0,
        lesson_count=1,
        lessons_done=1 if state is LIT else 0,
        next_lesson=None,
        unlit_prerequisite_ids=unlit,
    )


def unit(unit_id: str, order: int, *, subject_id: str = "math", before: list[str] | None = None) -> dict[str, Any]:
    return {
        "id": unit_id,
        "subjectId": subject_id,
        "topicId": "t-" + subject_id,
        "title": unit_id,
        "order": order,
        "prerequisiteUnitIds": before or [],
    }


def fact(unit_id: str, lit_at: str, source: mastery.LitSource = mastery.LitSource.OBSERVED) -> mastery.LitFact:
    return mastery.LitFact(unit_id=unit_id, lit_at=lit_at, source=source)


def build(
    units: list[dict[str, Any]],
    states: dict[str, mastery.UnitMastery],
    *,
    facts: list[mastery.LitFact] = (),
    evidence: dict[str, str] | None = None,
    enrolled: frozenset[str] = frozenset({"math", "physics"}),
) -> dict[str, Any]:
    subjects = sorted({item["subjectId"] for item in units})
    return km.build_map(
        subject_id="math",
        catalog={
            "subjects": [{"id": sid, "name": sid, "order": index} for index, sid in enumerate(subjects)],
            "topics": [
                {"id": "t-" + sid, "subjectId": sid, "title": sid, "order": 0} for sid in subjects
            ],
            "units": units,
            "lessons": [],
        },
        unit_states=states,
        review_due_by_unit={},
        streak_days=0,
        score=0,
        enrolled_subject_ids=enrolled,
        lit_facts={item.unit_id: item for item in facts},
        last_evidence_by_unit=evidence or {},
    )


def recommended(result: dict[str, Any], subject_id: str = "math") -> list[tuple[str, dict]]:
    subject_of = {item["topicId"]: item["subjectId"] for item in result["nebulae"]}
    return [
        (star["unitId"], star["recommendation"])
        for star in result["stars"]
        if star["recommendation"] and subject_of[star["nebulaId"]] == subject_id
    ]


# ── 1. what is in progress ───────────────────────────────────────────────────


def test_the_star_in_progress_with_the_latest_evidence_is_recommended() -> None:
    result = build(
        [unit("a", 0), unit("b", 1), unit("c", 2)],
        {"a": judged("a", IN_PROGRESS), "b": judged("b", IN_PROGRESS), "c": judged("c", READY)},
        evidence={"a": "2026-11-01T10:00:00+00:00", "b": "2026-11-01T11:00:00+00:00"},
    )

    assert recommended(result) == [
        ("b", {"source": "system", "reason": "in_progress", "relatedUnitId": None})
    ]


def test_in_progress_ties_go_to_the_earlier_star_in_the_course() -> None:
    same = "2026-11-01T10:00:00+00:00"
    result = build(
        [unit("a", 0), unit("b", 1)],
        {"a": judged("a", IN_PROGRESS), "b": judged("b", IN_PROGRESS)},
        evidence={"a": same, "b": same},
    )

    assert [item for item, _ in recommended(result)] == ["a"]


def test_a_star_in_progress_is_recommended_even_behind_an_unlit_prerequisite() -> None:
    result = build(
        [unit("a", 0), unit("b", 1, before=["a"])],
        {"a": judged("a", READY), "b": judged("b", IN_PROGRESS, unlit=("a",))},
        evidence={"b": "2026-11-01T10:00:00+00:00"},
    )

    assert recommended(result) == [
        ("b", {"source": "system", "reason": "in_progress", "relatedUnitId": None})
    ]


# ── 2. after the latest lighting ─────────────────────────────────────────────


def test_after_a_lighting_its_successor_on_the_frontier_comes_first() -> None:
    result = build(
        [unit("a", 0), unit("b", 1), unit("c", 2, before=["a"])],
        {"a": judged("a", LIT), "b": judged("b", READY), "c": judged("c", READY)},
        facts=[fact("a", "2026-11-01T10:00:00+00:00")],
    )

    assert recommended(result) == [
        ("c", {"source": "system", "reason": "after_lit", "relatedUnitId": "a"})
    ]


def test_of_several_successors_the_earliest_in_the_course_is_taken() -> None:
    result = build(
        [unit("a", 0), unit("d", 3, before=["a"]), unit("c", 2, before=["a"])],
        {"a": judged("a", LIT), "c": judged("c", READY), "d": judged("d", READY)},
        facts=[fact("a", "2026-11-01T10:00:00+00:00")],
    )

    assert [item for item, _ in recommended(result)] == ["c"]


def test_a_successor_off_the_frontier_is_passed_over_for_the_next_in_the_course() -> None:
    # `c` follows `a` but also needs `x`, which is not lit: not on the frontier.
    result = build(
        [unit("a", 0), unit("x", 1), unit("b", 2), unit("c", 3, before=["a", "x"])],
        {
            "a": judged("a", LIT),
            "x": judged("x", LIT),
            "b": judged("b", READY),
            "c": judged("c", READY, unlit=("y",)),
        },
        facts=[fact("a", "2026-11-01T11:00:00+00:00"), fact("x", "2026-11-01T10:00:00+00:00")],
    )

    assert recommended(result) == [
        ("b", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_finishing_late_in_the_course_does_not_send_the_student_back_to_the_start() -> None:
    """The case that opened #164: trigonometry done, integers recommended."""
    result = build(
        [unit("integers", 0), unit("fractions", 1), unit("trigonometry", 2), unit("vectors", 3)],
        {
            "integers": judged("integers", READY),
            "fractions": judged("fractions", READY),
            "trigonometry": judged("trigonometry", LIT),
            "vectors": judged("vectors", READY),
        },
        facts=[fact("trigonometry", "2026-11-01T10:00:00+00:00")],
    )

    assert recommended(result) == [
        ("vectors", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_at_the_end_of_the_course_it_wraps_round_to_the_start() -> None:
    result = build(
        [unit("a", 0), unit("b", 1), unit("c", 2)],
        {"a": judged("a", READY), "b": judged("b", READY), "c": judged("c", LIT)},
        facts=[fact("c", "2026-11-01T10:00:00+00:00")],
    )

    assert recommended(result) == [
        ("a", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_the_latest_lighting_decides_whatever_its_place() -> None:
    result = build(
        [unit("a", 0), unit("b", 1), unit("c", 2), unit("d", 3)],
        {"a": judged("a", LIT), "b": judged("b", READY), "c": judged("c", LIT), "d": judged("d", READY)},
        facts=[fact("a", "2026-11-01T12:00:00+00:00"), fact("c", "2026-11-01T10:00:00+00:00")],
    )

    assert recommended(result) == [
        ("b", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_lightings_at_the_same_moment_go_to_the_furthest_in_the_course() -> None:
    same = "2026-11-01T10:00:00+00:00"
    result = build(
        [unit("a", 0), unit("b", 1), unit("c", 2), unit("d", 3)],
        {"a": judged("a", LIT), "b": judged("b", READY), "c": judged("c", LIT), "d": judged("d", READY)},
        facts=[fact("a", same), fact("c", same)],
    )

    assert recommended(result) == [
        ("d", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_a_backfilled_lighting_counts_too() -> None:
    result = build(
        [unit("a", 0), unit("b", 1), unit("c", 2)],
        {"a": judged("a", READY), "b": judged("b", LIT), "c": judged("c", READY)},
        facts=[fact("b", "2026-10-01T10:00:00+00:00", mastery.LitSource.BACKFILLED)],
    )

    assert [item for item, _ in recommended(result)] == ["c"]


# ── 2b. a lighting in another subject ────────────────────────────────────────


def _two_subjects(math_lit_at: str, physics_lit_at: str) -> dict[str, Any]:
    # Physics `p1` is a prerequisite of math `m3`.
    return build(
        [
            unit("m1", 0),
            unit("m2", 1),
            unit("m3", 2, before=["p1"]),
            unit("p1", 0, subject_id="physics"),
        ],
        {
            "m1": judged("m1", LIT),
            "m2": judged("m2", READY),
            "m3": judged("m3", READY),
            "p1": judged("p1", LIT, subject_id="physics"),
        },
        facts=[fact("m1", math_lit_at), fact("p1", physics_lit_at)],
    )


def test_a_later_lighting_in_another_subject_leads_to_its_successor_here() -> None:
    result = _two_subjects("2026-11-01T10:00:00+00:00", "2026-11-01T11:00:00+00:00")

    assert recommended(result) == [
        ("m3", {"source": "system", "reason": "after_lit", "relatedUnitId": "p1"})
    ]


def test_at_the_same_moment_this_subjects_own_lighting_wins() -> None:
    same = "2026-11-01T10:00:00+00:00"
    result = _two_subjects(same, same)

    assert recommended(result) == [
        ("m2", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_another_subjects_lighting_with_nothing_here_does_not_count() -> None:
    result = build(
        [unit("m1", 0), unit("m2", 1), unit("p1", 0, subject_id="physics")],
        {"m1": judged("m1", READY), "m2": judged("m2", READY), "p1": judged("p1", LIT, subject_id="physics")},
        facts=[fact("p1", "2026-11-01T11:00:00+00:00")],
    )

    assert recommended(result) == [
        ("m1", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


# ── 3. where to start ────────────────────────────────────────────────────────


def test_nothing_lit_starts_at_the_first_star_on_the_frontier() -> None:
    result = build(
        [unit("a", 0, before=["z"]), unit("b", 1), unit("z", 2)],
        {"a": judged("a", READY, unlit=("z",)), "b": judged("b", READY), "z": judged("z", READY)},
    )

    assert recommended(result) == [
        ("b", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


# ── what is not recommended ──────────────────────────────────────────────────


def test_a_subject_the_student_does_not_take_has_no_recommendation() -> None:
    result = build(
        [unit("a", 0), unit("b", 1)],
        {"a": judged("a", READY), "b": judged("b", READY)},
        enrolled=frozenset(),
    )

    assert recommended(result) == []


def test_a_fully_lit_subject_recommends_nothing() -> None:
    result = build(
        [unit("a", 0)],
        {"a": judged("a", LIT)},
        facts=[fact("a", "2026-11-01T10:00:00+00:00")],
    )

    assert recommended(result) == []


def test_each_subject_has_at_most_one() -> None:
    result = build(
        [unit("m1", 0), unit("m2", 1), unit("p1", 0, subject_id="physics"), unit("p2", 1, subject_id="physics")],
        {
            "m1": judged("m1", READY),
            "m2": judged("m2", READY),
            "p1": judged("p1", READY, subject_id="physics"),
            "p2": judged("p2", READY, subject_id="physics"),
        },
    )

    assert [item for item, _ in recommended(result, "math")] == ["m1"]
    assert [item for item, _ in recommended(result, "physics")] == ["p1"]


# ── the evidence it reads ────────────────────────────────────────────────────


def test_the_latest_evidence_is_an_answer_or_a_finished_lesson_never_a_self_report(monkeypatch) -> None:
    from fakes.dynamodb import FakeTable

    from stoa.services import student_evidence

    table = FakeTable()
    table.seed(
        {"PK": "ATTEMPTS#s1", "SK": "ATTEMPT#1", "unit_id": "a", "created_at": "2026-11-01T09:00:00+00:00", "correct": False},
        {"PK": "ATTEMPTS#s1", "SK": "ATTEMPT#2", "unit_id": "a", "created_at": "2026-11-01T08:00:00+00:00", "correct": True},
        {"PK": "ATTEMPTS#s1", "SK": "ATTEMPT#3", "unit_id": "b", "created_at": "2026-11-01T12:00:00+00:00", "self_reported": True},
        {"PK": "PROGRESS#s1", "SK": "LESSON#l1", "lesson_id": "l1", "unit_id": "b", "status": "completed", "completed_at": "2026-11-01T10:00:00+00:00"},
        {"PK": "PROGRESS#s1", "SK": "LESSON#l2", "lesson_id": "l2", "unit_id": "c", "status": "in_progress", "completed_at": "2026-11-01T11:00:00+00:00"},
    )
    db_table.install(table)

    assert student_evidence.for_student("s1").last_activity_by_unit == {
        "a": "2026-11-01T09:00:00+00:00",
        "b": "2026-11-01T10:00:00+00:00",
    }


def test_a_subject_taken_under_its_other_name_is_taken() -> None:
    """Progress rows say `mathematics`, the galaxy says `math`: the same subject."""
    result = build(
        [unit("a", 0), unit("b", 1)],
        {"a": judged("a", IN_PROGRESS), "b": judged("b", READY)},
        enrolled=frozenset({"mathematics"}),
    )

    assert [galaxy["enrolled"] for galaxy in result["galaxies"]] == [True]
    assert [item for item, _ in recommended(result)] == ["a"]


# ── 3. where to start, by the student's year group (#310) ────────────────────
#
# A course whose chapters carry a year, one star each unless said otherwise:
# t6 (year 6), t7 (year 7), t9a and t9b (year 9), and t-none with no year.


def _graded_unit(unit_id: str, topic_id: str, order: int, before: list[str] | None = None) -> dict[str, Any]:
    return {
        "id": unit_id,
        "subjectId": "math",
        "topicId": topic_id,
        "title": unit_id,
        "order": order,
        "prerequisiteUnitIds": before or [],
    }


def build_graded(
    grade: str | None,
    *,
    topics: list[tuple[str, str]] = (("t6", "grade_6_primary"), ("t7", "grade_7_secondary"),
                                     ("t9a", "grade_9_secondary"), ("t9b", "grade_9_secondary")),
    units: list[dict[str, Any]] | None = None,
    lessons: list[dict[str, Any]] = (),
    states: dict[str, mastery.UnitMastery] | None = None,
    facts: list[mastery.LitFact] = (),
    evidence: dict[str, str] | None = None,
) -> dict[str, Any]:
    units = units if units is not None else [
        _graded_unit(f"{topic_id}-s1", topic_id, 0) for topic_id, _ in topics
    ]
    states = states if states is not None else {
        item["id"]: judged(item["id"], READY) for item in units
    }
    return km.build_map(
        subject_id="math",
        catalog={
            "subjects": [{"id": "math", "name": "math", "order": 0}],
            "topics": [
                {"id": topic_id, "subjectId": "math", "title": topic_id, "order": index,
                 "gradeLevel": grade_level}
                for index, (topic_id, grade_level) in enumerate(topics)
            ],
            "units": units,
            "lessons": list(lessons),
        },
        unit_states=states,
        review_due_by_unit={},
        streak_days=0,
        score=0,
        enrolled_subject_ids=frozenset({"math"}),
        lit_facts={item.unit_id: item for item in facts},
        last_evidence_by_unit=evidence or {},
        student_grade=grade,
    )


def by_grade(unit_id: str) -> tuple[str, dict]:
    return (unit_id, {"source": "system", "reason": "grade", "relatedUnitId": None})


def by_start(unit_id: str) -> tuple[str, dict]:
    return (unit_id, {"source": "system", "reason": "start", "relatedUnitId": None})


def test_a_new_student_in_year_9_starts_at_the_first_star_of_year_9() -> None:
    assert recommended(build_graded("grade_9_secondary")) == [by_grade("t9a-s1")]


def test_a_year_with_no_chapter_of_its_own_starts_at_the_latest_year_before_it() -> None:
    # Year 8 has no chapter: year 7 is the latest before it. Not where the
    # student's year group starts, so not said to be (#813).
    assert recommended(build_graded("grade_8_secondary")) == [by_start("t7-s1")]


def test_the_first_star_of_that_year_is_taken_not_the_last_chapter_of_it() -> None:
    result = build_graded(
        "grade_9_secondary",
        units=[
            _graded_unit("t6-s1", "t6", 0),
            _graded_unit("t9a-s1", "t9a", 0),
            _graded_unit("t9a-s2", "t9a", 1),
            _graded_unit("t9b-s1", "t9b", 0),
        ],
    )
    assert recommended(result) == [by_grade("t9a-s1")]


def test_the_star_by_year_need_not_be_on_the_frontier() -> None:
    """A prerequisite is advice, not a lock (ADR 0004); the client draws the path."""
    units = [_graded_unit("t6-s1", "t6", 0), _graded_unit("t9a-s1", "t9a", 0, before=["t6-s1"])]
    result = build_graded(
        "grade_9_secondary",
        topics=[("t6", "grade_6_primary"), ("t9a", "grade_9_secondary")],
        units=units,
        states={"t6-s1": judged("t6-s1", READY), "t9a-s1": judged("t9a-s1", READY, unlit=("t6-s1",))},
    )
    assert recommended(result) == [by_grade("t9a-s1")]


def test_a_star_is_the_year_of_its_earliest_practice_set_before_its_chapters() -> None:
    """The live mathematics chapters all say year 6; their practice sets say the year
    of the knowledge points in them, which is what a star's year is."""
    units = [_graded_unit("a", "t6", 0), _graded_unit("b", "t6", 1), _graded_unit("c", "t6", 2)]
    lessons = [
        {"id": "a-1", "unitId": "a", "gradeLevel": "grade_5_primary"},
        {"id": "b-1", "unitId": "b", "gradeLevel": "grade_secondary_ii"},
        {"id": "b-2", "unitId": "b", "gradeLevel": "grade_9_secondary"},
        {"id": "c-1", "unitId": "c", "gradeLevel": ""},
    ]
    result = build_graded(
        "grade_9_secondary", topics=[("t6", "grade_6_primary")], units=units, lessons=lessons
    )
    assert recommended(result) == [by_grade("b")]
    # c says nothing in its sets and takes its chapter's year 6; a is year 5.
    assert recommended(
        build_graded("grade_6_primary", topics=[("t6", "grade_6_primary")], units=units, lessons=lessons)
    ) == [by_grade("c")]


def test_lower_secondary_with_no_year_given_starts_at_its_first_year() -> None:
    assert recommended(build_graded("grade_secondary_i")) == [by_grade("t7-s1")]


def test_upper_secondary_starts_at_the_latest_year_the_sky_has() -> None:
    """#419: a Gymnasium student is older than every chapter here, not unplaced;
    the star is not of their year, so it is `start` (#813)."""
    assert recommended(build_graded("grade_secondary_ii")) == [by_start("t9a-s1")]


def test_a_legacy_spelling_the_profile_can_read_counts_as_its_year() -> None:
    assert recommended(build_graded("Grade 6")) == [by_grade("t6-s1")]


@pytest.mark.parametrize("grade", [None, "", "   ", "14", "6. Klasse", "grade_10_secondary"])
def test_no_readable_year_starts_where_it_always_has(grade: str | None) -> None:
    assert recommended(build_graded(grade)) == [by_start("t6-s1")]


def test_a_year_before_every_chapter_starts_where_it_always_has() -> None:
    assert recommended(build_graded("grade_3_primary")) == [by_start("t6-s1")]


def test_a_subject_with_no_year_anywhere_starts_where_it_always_has() -> None:
    result = build_graded("grade_9_secondary", topics=[("t-none", ""), ("t-also-none", "")])
    assert recommended(result) == [by_start("t-none-s1")]


def test_a_star_in_progress_comes_before_the_year() -> None:
    states = {
        "t6-s1": judged("t6-s1", IN_PROGRESS),
        "t7-s1": judged("t7-s1", READY),
        "t9a-s1": judged("t9a-s1", READY),
        "t9b-s1": judged("t9b-s1", READY),
    }
    assert [item for item, _ in recommended(build_graded("grade_9_secondary", states=states))] == ["t6-s1"]
    assert recommended(build_graded("grade_9_secondary", states=states)) == recommended(
        build_graded(None, states=states)
    )


def test_a_lighting_comes_before_the_year() -> None:
    states = {
        "t6-s1": judged("t6-s1", LIT),
        "t7-s1": judged("t7-s1", READY),
        "t9a-s1": judged("t9a-s1", READY),
        "t9b-s1": judged("t9b-s1", READY),
    }
    facts = [fact("t6-s1", "2026-11-01T10:00:00+00:00")]
    # The lighting still decides (`after_lit`), but since #813 among the stars
    # near the student's year: t7 is two years below year 9 (HarmoS 9 and 11).
    with_year = recommended(build_graded("grade_9_secondary", states=states, facts=facts))
    assert with_year == [("t9a-s1", {"source": "system", "reason": "start", "relatedUnitId": None})]
    assert recommended(build_graded(None, states=states, facts=facts)) == [
        ("t7-s1", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


# ── 4. the year after a lighting, and the route of a planet (#813) ───────────
#
# The stars are real ones, so their planet and its route come from
# `constellation_zones.json`; their years come from the practice sets given
# here (HarmoS years, as the map reads them). Year 11 is `grade_9_secondary`,
# year 12 upper secondary.

#: math-plane-shapes, year 3 throughout.
PLANE = ("geometrie-ebene-figuren-und-vielecke", "geometrie-koerper-ansichten-und-netze",
         "geometrie-lage-richtung-und-koordinaten")
#: math-functions-basics: years 10, 10, 11, 11.
FUNCTIONS = ("gleichungen-funktionsbegriff-und-darstellungen", "gleichungen-lineare-funktionen",
             "gleichungen-quadratische-funktionen", "gleichungen-umgekehrt-proportionale-funktionen")
#: math-quadratics: years 9, 10, 10, 10, 11.
QUADRATICS = ("gleichungen-rechnen-mit-polynomen", "gleichungen-binomische-formeln-und-faktorisieren",
              "gleichungen-bruchterme-und-bruchgleichungen", "zahlen-rechnen-mit-quadratwurzeln",
              "gleichungen-quadratische-gleichungen")
#: english-travel: years 12, 12, 5, 8, 12, 8, 8, 10.
TRAVEL = ("englisch-unterwegs-bahnreisen-und-seereisen", "englisch-unterwegs-kulturelle-vielfalt-und-austausch",
          "englisch-unterwegs-laender-sprachen-und-umgangsformen", "englisch-unterwegs-orte-in-der-stadt-und-wege",
          "englisch-unterwegs-reisen-planen-und-sehenswuerdigkeiten", "englisch-unterwegs-verkehrsmittel-und-schulweg",
          "englisch-unterwegs-von-ausfluegen-und-ferien-erzaehlen", "englisch-alltag-von-frueher-erzaehlen")
YEAR_CODE = {3: "grade_1_primary", 5: "grade_3_primary", 8: "grade_6_primary", 9: "grade_7_secondary",
             10: "grade_8_secondary", 11: "grade_9_secondary", 12: "grade_secondary_ii"}
YEARS = {
    **dict(zip(TRAVEL, (12, 12, 5, 8, 12, 8, 8, 10))),
    # Stars on no planet, for the prerequisites alone.
    "p9": 9, "t10": 10, "r11": 11, "s12": 12, "o11": 11, "x5": 5,
    **{unit_id: 3 for unit_id in PLANE},
    **dict(zip(FUNCTIONS, (10, 10, 11, 11))),
    **dict(zip(QUADRATICS, (9, 10, 10, 10, 11))),
}


def build_routed(
    grade: str | None,
    course: tuple[str, ...],
    states: dict[str, mastery.LearningState],
    *,
    facts: list[mastery.LitFact] = (),
    evidence: dict[str, str] | None = None,
    wrong: dict[str, int] | None = None,
    lost: frozenset[str] = frozenset(),
    unlit: dict[str, tuple[str, ...]] | None = None,
    lit_before: dict[str, tuple[str, ...]] | None = None,
) -> dict[str, Any]:
    """One chapter holding `course` in that order; every star not in `states` is ready.

    `unlit` gives a star its unlit prerequisites, which keep it off the frontier;
    `lit_before` its prerequisites that are lit.
    """
    unlit = unlit or {}
    lit_before = lit_before or {}
    units = [
        _graded_unit(
            unit_id, "t", index,
            before=[*unlit.get(unit_id, ()), *lit_before.get(unit_id, ())],
        )
        for index, unit_id in enumerate(course)
    ]
    return km.build_map(
        subject_id="math",
        catalog={
            "subjects": [{"id": "math", "name": "math", "order": 0}],
            "topics": [{"id": "t", "subjectId": "math", "title": "t", "order": 0, "gradeLevel": ""}],
            "units": units,
            "lessons": [
                {"id": unit_id + "-1", "unitId": unit_id, "gradeLevel": YEAR_CODE[YEARS[unit_id]]}
                for unit_id in course
            ],
        },
        unit_states={
            unit_id: judged(unit_id, states.get(unit_id, READY), unlit=unlit.get(unit_id, ()))
            for unit_id in course
        },
        review_due_by_unit={},
        streak_days=0,
        score=0,
        enrolled_subject_ids=frozenset({"math"}),
        lit_facts={item.unit_id: item for item in facts},
        last_evidence_by_unit=evidence or {},
        student_grade=grade,
        wrong_answers_by_unit=wrong,
        star_quiz_lost=lost,
    )


def unlit_before_on_its_route(result: dict[str, Any], unit_id: str) -> list[str]:
    state = {star["unitId"]: star["state"] for star in result["stars"]}
    zone = next(zone for zone in result["zones"] if unit_id in zone["unitIds"])
    route = zone["unitIds"]
    return [item for item in route[: route.index(unit_id)] if state[item] != "lit"]


def test_after_a_lighting_the_next_star_is_not_two_years_below_the_student() -> None:
    """The ticket's case: a year 11 student lights the quadratic equations and was
    sent to year 3, the course order having run out of stars after it."""
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (*PLANE, *FUNCTIONS, lit), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
    )
    [(unit_id, recommendation)] = recommended(result)
    assert YEARS[unit_id] >= 11 - 1
    assert recommendation == {"source": "system", "reason": "start", "relatedUnitId": None}
    assert unit_id == FUNCTIONS[0]


def test_a_star_two_years_below_is_still_recommended_with_evidence_of_a_gap() -> None:
    lit = QUADRATICS[-1]
    for gap in ({"wrong": {PLANE[0]: 2}}, {"lost": frozenset({PLANE[0]})}):
        result = build_routed(
            "grade_9_secondary", (*PLANE, *FUNCTIONS, lit), {lit: LIT},
            facts=[fact(lit, "2026-12-01T10:00:00+00:00")], **gap,
        )
        assert [item for item, _ in recommended(result)] == [PLANE[0]]


def test_with_nothing_near_the_students_year_left_the_next_is_the_nearest_below() -> None:
    """Only year 3 is left to a year 11 student: that is where they go, not nowhere."""
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (*PLANE, lit), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
    )
    assert recommended(result) == [
        (PLANE[0], {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_a_new_student_lands_on_the_first_unlit_star_of_the_route() -> None:
    """Year 11's first star is the third on its planet; the two before it are year 10.
    The landing is not where year 11 starts, so the reason says only `start`."""
    result = build_routed("grade_9_secondary", FUNCTIONS, {})
    [(unit_id, recommendation)] = recommended(result)
    assert unit_id == FUNCTIONS[0]
    assert recommendation["reason"] == "start"
    assert unlit_before_on_its_route(result, unit_id) == []


def test_after_a_lighting_the_recommendation_lands_on_the_first_unlit_star_of_its_route() -> None:
    lit = FUNCTIONS[2]
    result = build_routed(
        "grade_9_secondary", FUNCTIONS, {lit: LIT}, facts=[fact(lit, "2026-12-01T10:00:00+00:00")]
    )
    [(unit_id, recommendation)] = recommended(result)
    assert unit_id == FUNCTIONS[0]
    assert recommendation == {"source": "system", "reason": "start", "relatedUnitId": None}
    assert unlit_before_on_its_route(result, unit_id) == []


def test_without_a_year_the_recommendation_still_lands_on_the_first_unlit_star() -> None:
    lit = FUNCTIONS[2]
    result = build_routed(None, FUNCTIONS, {lit: LIT}, facts=[fact(lit, "2026-12-01T10:00:00+00:00")])
    assert [item for item, _ in recommended(result)] == [FUNCTIONS[0]]


def test_landing_passes_over_stars_two_years_below_the_student() -> None:
    """Where the two rules meet, the year wins: an upper secondary student on the
    quadratics planet is not sent back to its year 9 first star."""
    lit = QUADRATICS[2]
    result = build_routed(
        "grade_secondary_ii", QUADRATICS, {lit: LIT}, facts=[fact(lit, "2026-12-01T10:00:00+00:00")]
    )
    [(unit_id, _)] = recommended(result)
    assert unit_id == QUADRATICS[-1]
    assert unlit_before_on_its_route(result, unit_id) == list(QUADRATICS[:2]) + [QUADRATICS[3]]


def test_you_were_last_here_is_unchanged_below_the_year_and_behind_unlit_stars() -> None:
    """stoa-frontend#474: the star in progress is recommended wherever it is."""
    result = build_routed(
        "grade_9_secondary", (*PLANE, *FUNCTIONS), {PLANE[1]: IN_PROGRESS},
        evidence={PLANE[1]: "2026-12-01T10:00:00+00:00"},
    )
    assert recommended(result) == [
        (PLANE[1], {"source": "system", "reason": "in_progress", "relatedUnitId": None})
    ]


def test_a_star_near_the_year_is_recommended_off_the_frontier_before_one_far_below() -> None:
    """With one star lit, most stars of a year 11 student's own years wait for a
    prerequisite: a prerequisite is advice (ADR 0004), the year is not."""
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (*PLANE, *FUNCTIONS, lit), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
        unlit={unit_id: (PLANE[0],) for unit_id in FUNCTIONS},
    )
    assert recommended(result) == [
        (FUNCTIONS[0], {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_a_star_within_a_year_comes_before_one_further_ahead() -> None:
    """A year 9 student: the year 11 star next in the course waits for the year 9 one."""
    lit = PLANE[0]
    result = build_routed(
        "grade_7_secondary", (lit, QUADRATICS[-1], QUADRATICS[0]), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
    )
    assert [item for item, _ in recommended(result)] == [QUADRATICS[0]]


# ── review of #813: an upper limit, prerequisites within reach, evidence, reason


def test_landing_passes_over_stars_more_than_a_year_above_the_student() -> None:
    """english-travel begins with two year 12 stars: a year 5 student stays on the year 5 one."""
    result = build_routed("grade_3_primary", TRAVEL, {})
    assert recommended(result) == [by_grade(TRAVEL[2])]


def test_with_nothing_within_reach_on_the_route_the_picked_star_stays() -> None:
    """A year 9 student lit the first year 8 star; what comes before it on the
    route is year 12 or year 5, so the next year 8 one is where they go."""
    lit = TRAVEL[3]
    result = build_routed(
        "grade_7_secondary", TRAVEL, {lit: LIT}, facts=[fact(lit, "2026-12-01T10:00:00+00:00")]
    )
    assert [item for item, _ in recommended(result)] == [TRAVEL[5]]


def test_a_star_off_the_frontier_gives_way_to_its_unlit_prerequisite_within_reach() -> None:
    """r11 waits for t10, which waits for p9: a year 11 student goes to t10, not
    r11, and not on to p9, two years below."""
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (lit, "r11", "t10", "p9"), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
        unlit={"r11": ("t10",), "t10": ("p9",)},
    )
    assert recommended(result) == [
        ("t10", {"source": "system", "reason": "start", "relatedUnitId": None})
    ]


def test_the_students_own_year_comes_before_the_year_above() -> None:
    """s12 is next in the course, o11 after it, both waiting for something two years below."""
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (lit, "s12", "o11", "p9"), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
        unlit={"s12": ("p9",), "o11": ("p9",)},
    )
    assert [item for item, _ in recommended(result)] == ["o11"]


def test_a_star_with_evidence_of_a_gap_keeps_its_place_on_the_route() -> None:
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (*PLANE, lit), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")], wrong={PLANE[1]: 3},
    )
    assert [item for item, _ in recommended(result)] == [PLANE[1]]


def test_grade_is_said_only_of_a_star_in_the_students_year() -> None:
    assert recommended(build_routed("grade_9_secondary", FUNCTIONS[2:], {})) == [by_grade(FUNCTIONS[2])]
    assert recommended(build_routed("grade_9_secondary", FUNCTIONS, {}))[0][1]["reason"] == "start"


# ── second review of #813: evidence opens only what is below; true reasons


@pytest.mark.parametrize("gap", [{"lost": frozenset({QUADRATICS[-1]})}, {"wrong": {QUADRATICS[-1]: 1}}])
def test_evidence_does_not_lift_the_year_limit_upwards(gap: dict[str, Any]) -> None:
    """A year 8 student tried the year 11 quadratic equations and lost: still not
    recommended while year 9 is open, its prerequisites unlit."""
    lit = TRAVEL[3]
    result = build_routed(
        "grade_6_primary", (lit, QUADRATICS[-1], QUADRATICS[0], PLANE[0]), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
        unlit={QUADRATICS[-1]: (QUADRATICS[0],), QUADRATICS[0]: (PLANE[0],)}, **gap,
    )
    assert [item for item, _ in recommended(result)] == [QUADRATICS[0]]


def test_a_star_with_evidence_still_gives_way_to_its_prerequisite_within_reach() -> None:
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (lit, "o11", "t10", "p9"), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
        unlit={"o11": ("t10",), "t10": ("p9",)}, wrong={"o11": 2},
    )
    assert [item for item, _ in recommended(result)] == ["t10"]


def test_a_star_that_does_not_follow_the_lighting_is_not_said_to() -> None:
    """Course order, not a successor: `start`, naming no star."""
    lit = QUADRATICS[-1]
    result = build_routed(
        "grade_9_secondary", (*PLANE, *FUNCTIONS, lit), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
    )
    assert recommended(result) == [by_start(FUNCTIONS[0])]


def test_a_successor_that_stays_where_it_is_follows_the_lighting() -> None:
    lit = FUNCTIONS[0]
    result = build_routed(
        "grade_9_secondary", FUNCTIONS, {lit: LIT}, facts=[fact(lit, "2026-12-01T10:00:00+00:00")],
        lit_before={FUNCTIONS[2]: (lit,)},
    )
    # FUNCTIONS[2] builds on the star just lit, but lands on FUNCTIONS[1], first
    # unlit on the route, which does not: `start`.
    assert recommended(result) == [by_start(FUNCTIONS[1])]
    alone = build_routed(
        "grade_9_secondary", (lit, FUNCTIONS[2]), {lit: LIT},
        facts=[fact(lit, "2026-12-01T10:00:00+00:00")], lit_before={FUNCTIONS[2]: (lit,)},
    )
    assert recommended(alone) == [
        (FUNCTIONS[2], {"source": "system", "reason": "after_lit", "relatedUnitId": lit})
    ]


# ── the current planet first (#813, decided by the product owner) ────────────
#
# The current planet is that of the star lit last in the subject. While it has
# an unlit star within reach of the student's year, the next step is there, in
# route order; a star still gives way to its prerequisite within reach, and
# after that detour the student goes back to the planet they left.

T0 = "2026-12-01T10:00:00+00:00"
T1 = "2026-12-01T11:00:00+00:00"


def test_the_planet_of_the_last_lighting_is_finished_first() -> None:
    """The course order would go on to the quadratics; the functions planet still
    has a year 11 star."""
    lit = FUNCTIONS[2]
    result = build_routed(
        "grade_9_secondary", (lit, QUADRATICS[4], FUNCTIONS[3]), {lit: LIT}, facts=[fact(lit, T0)]
    )
    assert recommended(result) == [by_start(FUNCTIONS[3])]


def test_stars_out_of_reach_on_the_planet_are_skipped_not_waited_for() -> None:
    lit = TRAVEL[2]
    result = build_routed("grade_3_primary", (*TRAVEL, "x5"), {lit: LIT}, facts=[fact(lit, T0)])
    assert [item for item, _ in recommended(result)] == ["x5"]


COURSE = (QUADRATICS[1], QUADRATICS[2], FUNCTIONS[0], FUNCTIONS[1], FUNCTIONS[2])


def test_the_next_star_on_the_planet_gives_way_to_a_prerequisite_on_another() -> None:
    lit = FUNCTIONS[0]
    result = build_routed(
        "grade_9_secondary", COURSE, {lit: LIT}, facts=[fact(lit, T0)],
        unlit={FUNCTIONS[1]: (QUADRATICS[1],), QUADRATICS[2]: (QUADRATICS[1],)},
    )
    assert recommended(result) == [by_start(QUADRATICS[1])]


def test_after_the_detour_the_student_goes_back_to_the_planet_they_left() -> None:
    """The prerequisite lit, its own planet's next star comes first in the course
    and builds on it too: the student still goes back to the functions."""
    result = build_routed(
        "grade_9_secondary", COURSE, {FUNCTIONS[0]: LIT, QUADRATICS[1]: LIT},
        facts=[fact(FUNCTIONS[0], T0), fact(QUADRATICS[1], T1)],
        lit_before={FUNCTIONS[1]: (QUADRATICS[1],), QUADRATICS[2]: (QUADRATICS[1],)},
    )
    assert recommended(result) == [
        (FUNCTIONS[1], {"source": "system", "reason": "after_lit", "relatedUnitId": QUADRATICS[1]})
    ]


def test_a_lighting_on_another_planet_that_was_no_detour_moves_the_student_there() -> None:
    result = build_routed(
        "grade_9_secondary", COURSE, {FUNCTIONS[0]: LIT, QUADRATICS[1]: LIT},
        facts=[fact(FUNCTIONS[0], T0), fact(QUADRATICS[1], T1)],
    )
    assert [item for item, _ in recommended(result)] == [QUADRATICS[2]]


def test_evidence_on_another_planet_waits_for_the_current_one() -> None:
    """Chosen: evidence opens a star below the year, it does not jump the queue;
    once the planet is done, the star is a candidate like any within reach."""
    lit = FUNCTIONS[2]
    result = build_routed(
        "grade_9_secondary", (lit, QUADRATICS[3], FUNCTIONS[3]), {lit: LIT}, facts=[fact(lit, T0)],
        lost=frozenset({QUADRATICS[3]}),
    )
    assert [item for item, _ in recommended(result)] == [FUNCTIONS[3]]


def test_in_progress_still_comes_before_the_current_planet() -> None:
    lit = FUNCTIONS[2]
    result = build_routed(
        "grade_9_secondary", (lit, QUADRATICS[4], FUNCTIONS[3]), {lit: LIT, QUADRATICS[4]: IN_PROGRESS},
        facts=[fact(lit, T0)], evidence={QUADRATICS[4]: T1},
    )
    assert [item for item, _ in recommended(result)] == [QUADRATICS[4]]


def test_a_star_landing_took_first_on_the_prerequisites_planet_is_a_detour_too() -> None:
    """The functions need QUADRATICS[2]; landing took QUADRATICS[1] first. Lit,
    that one is no prerequisite of anything on the functions planet, yet the
    student is still on their way back there."""
    result = build_routed(
        "grade_9_secondary", (*QUADRATICS[1:4], FUNCTIONS[0], FUNCTIONS[1]),
        {FUNCTIONS[0]: LIT, QUADRATICS[1]: LIT},
        facts=[fact(FUNCTIONS[0], T0), fact(QUADRATICS[1], T1)],
        unlit={FUNCTIONS[1]: (QUADRATICS[2],)},
    )
    # Still the prerequisite next, not QUADRATICS[3] for its own sake.
    assert [item for item, _ in recommended(result)] == [QUADRATICS[2]]
    done = build_routed(
        "grade_9_secondary", (*QUADRATICS[1:4], FUNCTIONS[0], FUNCTIONS[1]),
        {FUNCTIONS[0]: LIT, QUADRATICS[1]: LIT, QUADRATICS[2]: LIT},
        facts=[fact(FUNCTIONS[0], T0), fact(QUADRATICS[1], T1), fact(QUADRATICS[2], "2026-12-01T12:00:00+00:00")],
        lit_before={FUNCTIONS[1]: (QUADRATICS[2],)},
    )
    assert recommended(done) == [
        (FUNCTIONS[1], {"source": "system", "reason": "after_lit", "relatedUnitId": QUADRATICS[2]})
    ]


# What makes a lighting a detour, one condition at a time. The student lit
# FUNCTIONS[0], then QUADRATICS[1]; whether QUADRATICS[1] was a detour decides
# between going back to the functions and going on with the quadratics.

AFTER_DETOUR = (QUADRATICS[1], QUADRATICS[2], FUNCTIONS[0], FUNCTIONS[1], FUNCTIONS[2], "t10", "p9")


def _detour_case(**kwargs: Any) -> dict[str, Any]:
    states = {FUNCTIONS[0]: LIT, QUADRATICS[1]: LIT, **kwargs.pop("states", {})}
    facts = [fact(FUNCTIONS[0], T0), fact(QUADRATICS[1], T1), *kwargs.pop("facts", [])]
    return build_routed("grade_9_secondary", AFTER_DETOUR, states, facts=facts, **kwargs)


def test_a_detour_counts_through_a_chain_of_prerequisites() -> None:
    """QUADRATICS[1] leads to FUNCTIONS[1] only through t10: still a detour, so
    the student finishes the way back (t10) rather than the quadratics."""
    result = _detour_case(
        lit_before={"t10": (QUADRATICS[1],)}, unlit={FUNCTIONS[1]: ("t10",)},
    )
    assert [item for item, _ in recommended(result)] == ["t10"]


def test_a_chain_through_a_star_out_of_reach_is_no_detour() -> None:
    """Through p9, two years below a year 11 student: no way back to keep."""
    result = _detour_case(
        lit_before={"p9": (QUADRATICS[1],)}, unlit={FUNCTIONS[1]: ("p9",)},
    )
    assert [item for item, _ in recommended(result)] == [QUADRATICS[2]]


def test_leading_to_a_star_already_lit_on_the_older_planet_is_no_detour() -> None:
    """QUADRATICS[1] builds towards FUNCTIONS[1], but that one is lit: nothing
    waits on the functions for it, so the student stays with the quadratics."""
    result = _detour_case(
        states={FUNCTIONS[1]: LIT},
        facts=[fact(FUNCTIONS[1], "2026-12-01T10:30:00+00:00")],
        lit_before={FUNCTIONS[1]: (QUADRATICS[1],)},
    )
    assert [item for item, _ in recommended(result)] == [QUADRATICS[2]]

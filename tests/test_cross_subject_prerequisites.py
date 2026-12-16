"""Prerequisites between mathematics and physics (stoa-backend#752, stoa-frontend#826).

A physics star may need a mathematics star ("Trigonometrie" before "Wellen")
and the map draws that line, but it must not bend either subject's own course:
the mastery of a star is what it was without the edge, and so is the star each
subject recommends. The edges themselves live in a hand-reviewed file beside
the star file, because a re-import rewrites the star file.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from stoa.services import knowledge_base_catalog as catalog
from stoa.services import knowledge_mastery_service as mastery
from test_star_recommendation import LIT, READY, build, fact, judged, recommended, unit

# ── the recommendation keeps each subject's course ───────────────────────────


def _sky(*, across: bool, math_lit: bool = False) -> dict[str, Any]:
    """Math m1 → m2; physics p1 → p2; with `across`, p2 also needs math m2."""
    m2_state = LIT if math_lit else READY
    return build(
        [
            unit("m1", 0),
            unit("m2", 1, before=["m1"]),
            unit("p1", 0, subject_id="physics"),
            unit("p2", 1, subject_id="physics", before=["p1", *(["m2"] if across else [])]),
        ],
        {
            "m1": judged("m1", LIT),
            "m2": judged("m2", m2_state),
            "p1": judged("p1", LIT, subject_id="physics"),
            "p2": judged(
                "p2", READY, subject_id="physics",
                unlit=("m2",) if across and not math_lit else (),
            ),
        },
        facts=[fact("m1", "2026-11-01T10:00:00+00:00"), fact("p1", "2026-11-01T09:00:00+00:00")],
    )


@pytest.mark.parametrize("subject", ["math", "physics"])
def test_an_unlit_prerequisite_in_another_subject_changes_no_recommendation(subject: str) -> None:
    assert recommended(_sky(across=True), subject) == recommended(_sky(across=False), subject)


def test_the_star_waiting_on_another_subject_is_still_recommended_in_its_own() -> None:
    assert recommended(_sky(across=True), "physics") == [
        ("p2", {"source": "system", "reason": "after_lit", "relatedUnitId": "p1"})
    ]


def test_the_cross_subject_prerequisite_is_drawn_and_reported_unlit() -> None:
    result = _sky(across=True)

    assert {"from": "m2", "to": "p2"} in result["prerequisites"]
    p2 = next(star for star in result["stars"] if star["unitId"] == "p2")
    assert p2["unlitPrerequisiteIds"] == ["m2"]


def test_an_unlit_prerequisite_in_its_own_subject_still_keeps_a_star_back() -> None:
    result = build(
        [unit("p1", 0, subject_id="physics"), unit("p2", 1, subject_id="physics", before=["p1"])],
        {
            "p1": judged("p1", READY, subject_id="physics"),
            "p2": judged("p2", READY, subject_id="physics", unlit=("p1",)),
        },
    )

    assert [item for item, _ in recommended(result, "physics")] == ["p1"]


# ── mastery is the star's own ────────────────────────────────────────────────


def _states(*, across: bool) -> dict[str, mastery.UnitMastery]:
    units = [
        {"id": "m2", "topicId": "t-math", "subjectId": "math", "prerequisiteUnitIds": []},
        {"id": "p2", "topicId": "t-physics", "subjectId": "physics",
         "prerequisiteUnitIds": ["m2"] if across else []},
    ]
    lessons = [{"id": "lm", "unitId": "m2", "title": "lm"}, {"id": "lp", "unitId": "p2", "title": "lp"}]
    exercises = {"lm": ["em"], "lp": ["ep1", "ep2"]}
    content = SimpleNamespace(units=units, lessons=lessons, exercise_ids=lambda lesson_id: exercises[lesson_id])
    evidence = SimpleNamespace(
        content=content,
        completed_lesson_ids=frozenset({"lp"}),
        answered_right=frozenset({"ep1"}),
        star_quiz_passed=frozenset(),
    )
    return mastery.unit_states(evidence)


def test_a_cross_subject_prerequisite_changes_no_stars_mastery() -> None:
    with_edge, without = _states(across=True), _states(across=False)

    for unit_id in ("m2", "p2"):
        a, b = with_edge[unit_id], without[unit_id]
        assert (a.state, a.progress, a.unmet_exercises, a.lessons_done) == (
            b.state, b.progress, b.unmet_exercises, b.lessons_done
        )
    assert with_edge["p2"].unlit_prerequisite_ids == ("m2",)


# ── the reviewed file ────────────────────────────────────────────────────────

STARS = {
    "geometrie-trigonometrie": {"subject_id": "mathematics", "prerequisites": []},
    "physik-schall-wellen": {"subject_id": "physics", "prerequisites": ["physik-schall-schwingungen"]},
    "physik-schall-schwingungen": {"subject_id": "physics", "prerequisites": []},
    "englisch-verben-das-passiv": {"subject_id": "english", "prerequisites": []},
}


def _edge(unit_id: str, requires: str, reason: str = "Wellen werden mit Sinus beschrieben.") -> dict[str, str]:
    return {"unit": unit_id, "requires": requires, "reason": reason}


def test_a_physics_star_may_need_a_mathematics_star() -> None:
    assert catalog.cross_subject_problems([_edge("physik-schall-wellen", "geometrie-trigonometrie")], STARS) == []


@pytest.mark.parametrize(
    ("edge", "problem"),
    [
        (_edge("physik-schall-schwingungen", "physik-schall-wellen"), "must join"),
        (_edge("englisch-verben-das-passiv", "geometrie-trigonometrie"), "must join"),
        (_edge("physik-schall-wellen", "geometrie-nirgends"), "both ends"),
        (_edge("physik-schall-wellen", "geometrie-trigonometrie", reason=" "), "no reason"),
    ],
)
def test_a_cross_subject_edge_outside_the_rules_is_refused(edge: dict[str, str], problem: str) -> None:
    problems = catalog.cross_subject_problems([edge], STARS)

    assert len(problems) == 1 and problem in problems[0]


def test_the_same_cross_subject_edge_twice_is_refused() -> None:
    edge = _edge("physik-schall-wellen", "geometrie-trigonometrie")

    assert ["stated twice" in p for p in catalog.cross_subject_problems([edge, edge], STARS)] == [True]


def test_the_committed_cross_subject_prerequisites_keep_the_rules() -> None:
    stars = {unit_id: star for unit_id, star in (catalog._stars_data().get("stars") or {}).items()}

    assert catalog.cross_subject_problems(catalog.cross_subject_prerequisites(), stars) == []


def test_the_stars_carry_their_cross_subject_prerequisites_after_their_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(catalog, "_stars_data", lambda: {"stars": STARS})
    monkeypatch.setattr(
        catalog, "_cross_subject_data",
        lambda: {"prerequisites": [_edge("physik-schall-wellen", "geometrie-trigonometrie")]},
    )

    drawn = {star["unit_id"]: star["prerequisites"] for star in catalog.units()}

    assert drawn["physik-schall-wellen"] == ["physik-schall-schwingungen", "geometrie-trigonometrie"]
    assert drawn["geometrie-trigonometrie"] == []

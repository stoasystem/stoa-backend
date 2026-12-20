"""The constellation zones of the learning network (#753).

The zone table is the only place that says which stars go together, so it has to
cover every star the seed writes exactly once; the order between zones is worked
out from the stars' prerequisites, and it is meant to have no loop.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from scripts import seed_practice
from stoa.services import constellation_zones as zones
from stoa.services import curriculum_service
from stoa.services import knowledge_map_service as km
from stoa.services import knowledge_mastery_service as mastery


def _seeded_units() -> list[dict[str, Any]]:
    """Every live star the seed writes: the ZAP stars and the knowledge base's."""
    units = [unit for build in seed_practice.TOPIC_BUILDERS for unit in build()[1]]
    units.extend(seed_practice.knowledge_base_rows(live=True)[2])
    return units


def _seeded_edges() -> list[dict[str, str]]:
    return [
        {"from": before, "to": unit["unit_id"]}
        for unit in _seeded_units()
        for before in unit.get("prerequisite_unit_ids") or ()
    ]


#: The loops the seed's prerequisites make between zones today, listed on #753
#: for a decision on how to cut them. The goal is none; until it is decided this
#: pins them, so a new loop fails here and so does a loop that is gone.
LOOPS_AWAITING_DECISION = [
    [
        "math-integers", "math-measures", "math-shapes", "math-fractions",
        "math-number-systems", "math-equations", "math-plane-geometry",
    ],
    ["math-statistics", "math-probability"],
    [
        "english-food", "english-verbs", "english-word-classes", "english-daily-school",
        "english-me-health", "english-nature-science", "english-sentences",
    ],
    ["physics-forces", "physics-motion-energy", "physics-heat"],
]


def test_every_seeded_star_is_in_exactly_one_zone() -> None:
    seeded = [unit["unit_id"] for unit in _seeded_units()]
    listed = Counter(unit_id for zone in zones.zones() for unit_id in zone["units"])

    assert sorted(set(seeded) - set(listed)) == []
    assert sorted(set(listed) - set(seeded)) == []
    assert [unit_id for unit_id, count in listed.items() if count > 1] == []


def test_a_zone_holds_only_stars_of_its_own_subject() -> None:
    subject = {
        unit["unit_id"]: curriculum_service.subject_key(unit["subject_id"])
        for unit in _seeded_units()
    }

    strays = [
        (zone["id"], unit_id)
        for zone in zones.zones()
        for unit_id in zone["units"]
        if subject[unit_id] != zone["subjectId"]
    ]

    assert strays == []


def test_every_zone_has_a_unique_id_and_a_name_in_each_language() -> None:
    ids = [zone["id"] for zone in zones.zones()]

    assert len(ids) == len(set(ids)) == 41
    for zone in zones.zones():
        assert {locale: bool(zone["names"].get(locale)) for locale in zones.LOCALES} == {
            locale: True for locale in zones.LOCALES
        }, zone["id"]


def test_the_zone_order_has_no_loops_but_the_ones_awaiting_a_decision() -> None:
    assert zones.cycles(zones.dependencies(_seeded_edges())) == LOOPS_AWAITING_DECISION


def test_a_zone_comes_before_another_when_one_of_its_stars_is_a_prerequisite() -> None:
    edges = [
        # integers -> fractions, twice: one zone edge.
        {"from": "zahlen-zahlenraum-bis-20", "to": "brueche-u1"},
        {"from": "zahlen-u1", "to": "brueche-u2"},
        # Inside one zone, and to a star in no zone: no zone edge.
        {"from": "zahlen-u1", "to": "zahlen-u2"},
        {"from": "zahlen-u1", "to": "not-a-star"},
    ]

    assert zones.dependencies(edges) == [{"from": "math-integers", "to": "math-fractions"}]


def test_a_loop_between_zones_is_found_and_a_chain_is_not() -> None:
    chain = [{"from": "math-integers", "to": "math-fractions"}]
    loop = [*chain, {"from": "math-fractions", "to": "math-integers"}]

    assert zones.cycles(chain) == []
    assert zones.cycles(loop) == [["math-integers", "math-fractions"]]


def _ready(unit_id: str, topic_id: str) -> mastery.UnitMastery:
    return mastery.UnitMastery(
        unit_id=unit_id,
        topic_id=topic_id,
        subject_id="math",
        state=mastery.LearningState.READY,
        progress=0.0,
        unmet_exercises=0,
        lesson_count=1,
        lessons_done=0,
        next_lesson=None,
    )


def test_the_star_map_sends_every_zone_with_its_stars_years_and_order() -> None:
    sky = km.build_map(
        subject_id="math",
        catalog={
            "subjects": [{"id": "math", "name": "Mathematik", "order": 0}],
            "topics": [
                {"id": "zahlen", "subjectId": "math", "title": "Zahlen", "order": 0},
                {"id": "brueche", "subjectId": "math", "title": "Brüche", "order": 1},
            ],
            "units": [
                {"id": "zahlen-zahlenraum-bis-20", "topicId": "zahlen", "order": 0},
                {"id": "zahlen-u1", "topicId": "zahlen", "order": 1},
                {
                    "id": "brueche-u1", "topicId": "brueche", "order": 0,
                    "prerequisiteUnitIds": ["zahlen-u1"],
                },
            ],
            "lessons": [
                {"unitId": "zahlen-zahlenraum-bis-20", "gradeLevel": "grade_1_primary"},
                {"unitId": "zahlen-u1", "gradeLevel": "grade_4_primary"},
                {"unitId": "zahlen-u1", "gradeLevel": "grade_6_primary"},
            ],
        },
        unit_states={
            "zahlen-zahlenraum-bis-20": _ready("zahlen-zahlenraum-bis-20", "zahlen"),
            "zahlen-u1": _ready("zahlen-u1", "zahlen"),
            "brueche-u1": _ready("brueche-u1", "brueche"),
        },
        review_due_by_unit={},
        streak_days=0,
        score=0,
        enrolled_subject_ids=frozenset({"math"}),
    )

    by_id = {zone["zoneId"]: zone for zone in sky["zones"]}
    assert [zone["zoneId"] for zone in sky["zones"]] == [zone["id"] for zone in zones.zones()]
    assert by_id["math-integers"] == {
        "zoneId": "math-integers",
        "subjectId": "math",
        "names": {
            "de": "Zahlen, Rechnen und Logik",
            "en": "Numbers, arithmetic and logic",
            "fr": "Nombres, calcul et logique",
            "it": "Numeri, calcolo e logica",
        },
        # In the table's order; a star's year is its earliest practice set's.
        "unitIds": ["zahlen-zahlenraum-bis-20", "zahlen-u1"],
        "years": {"from": 3, "to": 6},
    }
    # A star with no year of its own takes none; a zone with no star on the map is empty.
    assert by_id["math-fractions"]["unitIds"] == ["brueche-u1"]
    assert by_id["math-fractions"]["years"] is None
    assert by_id["physics-heat"]["unitIds"] == []
    assert sky["zoneDependencies"] == [{"from": "math-integers", "to": "math-fractions"}]

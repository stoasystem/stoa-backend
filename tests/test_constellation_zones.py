"""The constellation zones of the learning network (#753).

The zone table is the only place that says which stars go together, so it has to
cover every star the seed writes exactly once; the order between zones is worked
out from the stars' prerequisites, and it is meant to have no loop.
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any

from scripts import seed_practice
from stoa.services import constellation_zones as zones
from stoa.services import curriculum_service
from stoa.services import knowledge_map_service as km
from stoa.services import knowledge_mastery_service as mastery


def _seeded_units() -> list[dict[str, Any]]:
    """Every live star the seed writes."""
    return [
        row for row in seed_practice.seed_rows(knowledge_base="live")
        if row["SK"].startswith("UNIT#") and row.get("rollout_state") != seed_practice.RETIRED
    ]


def _seeded_edges() -> list[dict[str, str]]:
    return [
        {"from": before, "to": unit["unit_id"]}
        for unit in _seeded_units()
        for before in unit.get("prerequisite_unit_ids") or ()
    ]


#: The loops the seed's prerequisites make between zones today. The goal is none.
#: Mathematics was re-cut on #753 (one idea per zone, at most three school years)
#: and has none; English and physics were only cut finer (2026-12-22). This pins the loops, so
#: a new one fails here and so does one that is gone.
LOOPS_AWAITING_DECISION = [
    [
        "english-food", "english-verbs", "english-word-classes", "english-daily-school", "english-home",
        "english-me-health", "english-nature-science", "english-sentences",
    ],
    ["physics-forces", "physics-motion-energy"],
    ["physics-work-energy", "physics-heat"],
]

#: How many school years a zone may span (#753: one idea per zone).
MOST_YEARS_IN_A_ZONE = 3


def test_no_math_zone_spans_more_than_three_school_years() -> None:
    years = json.loads(
        (Path(__file__).parent / "fixtures" / "math_star_school_years_753.json").read_text(encoding="utf-8")
    )["starSchoolYears"]
    wide = {}
    for zone in zones.zones():
        if zone["subjectId"] != "math":
            continue
        known = [years[unit_id] for unit_id in zone["units"] if unit_id in years]
        assert known, zone["id"]
        if max(known) - min(known) > MOST_YEARS_IN_A_ZONE:
            wide[zone["id"]] = (min(known), max(known))

    assert wide == {}


def test_no_placeholder_star_is_left_on_the_map() -> None:
    live = {unit["unit_id"] for unit in _seeded_units()}

    assert live & set(seed_practice.MERGED_STARS) == set()
    assert set(seed_practice.MERGED_STARS.values()) <= live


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

    assert len(ids) == len(set(ids)) == 70
    for zone in zones.zones():
        assert {locale: bool(zone["names"].get(locale)) for locale in zones.LOCALES} == {
            locale: True for locale in zones.LOCALES
        }, zone["id"]


def test_no_zone_holds_more_than_eight_stars() -> None:
    """A zone's name can only say what is in it while it holds little (2026-12-22)."""
    assert {zone["id"]: len(zone["units"]) for zone in zones.zones() if len(zone["units"]) > 8} == {}


def test_a_zone_lists_a_star_after_the_ones_it_builds_on() -> None:
    before = _seeded_edges()
    wrong = [
        (zone["id"], edge["from"], edge["to"])
        for zone in zones.zones()
        for edge in before
        if edge["from"] in zone["units"] and edge["to"] in zone["units"]
        and zone["units"].index(edge["from"]) > zone["units"].index(edge["to"])
    ]

    assert wrong == []


def test_the_zone_order_has_no_loops_but_the_ones_awaiting_a_decision() -> None:
    assert zones.cycles(zones.dependencies(_seeded_edges())) == LOOPS_AWAITING_DECISION


def test_a_zone_comes_before_another_when_one_of_its_stars_is_a_prerequisite() -> None:
    edges = [
        # numbers to 1000 -> fractions and decimals, twice: one zone edge.
        {"from": "zahlen-zahlenraum-bis-20", "to": "zahlen-rechnen-mit-dezimalzahlen"},
        {"from": "zahlen-stellenwerte-und-zahlensysteme", "to": "zahlen-rechnen-mit-dezimalzahlen"},
        # Inside one zone, and to a star in no zone: no zone edge.
        {"from": "zahlen-zahlenraum-bis-20", "to": "zahlen-stellenwerte-und-zahlensysteme"},
        {"from": "zahlen-stellenwerte-und-zahlensysteme", "to": "not-a-star"},
    ]

    assert zones.dependencies(edges) == [{"from": "math-counting-to-1000", "to": "math-fractions-decimals"}]


def test_a_loop_between_zones_is_found_and_a_chain_is_not() -> None:
    chain = [{"from": "math-counting-to-1000", "to": "math-fractions-decimals"}]
    loop = [*chain, {"from": "math-fractions-decimals", "to": "math-counting-to-1000"}]

    assert zones.cycles(chain) == []
    assert zones.cycles(loop) == [["math-counting-to-1000", "math-fractions-decimals"]]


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
                {"id": "zahlen-einmaleins-und-teilen", "topicId": "zahlen", "order": 1},
                {
                    "id": "brueche-brueche-und-dezimalzahlen-verstehen", "topicId": "brueche", "order": 0,
                    "prerequisiteUnitIds": ["zahlen-einmaleins-und-teilen"],
                },
            ],
            "lessons": [
                {"unitId": "zahlen-zahlenraum-bis-20", "gradeLevel": "grade_1_primary"},
                {"unitId": "zahlen-einmaleins-und-teilen", "gradeLevel": "grade_4_primary"},
                {"unitId": "zahlen-einmaleins-und-teilen", "gradeLevel": "grade_6_primary"},
            ],
        },
        unit_states={
            "zahlen-zahlenraum-bis-20": _ready("zahlen-zahlenraum-bis-20", "zahlen"),
            "zahlen-einmaleins-und-teilen": _ready("zahlen-einmaleins-und-teilen", "zahlen"),
            "brueche-brueche-und-dezimalzahlen-verstehen": _ready("brueche-brueche-und-dezimalzahlen-verstehen", "brueche"),
        },
        review_due_by_unit={},
        streak_days=0,
        score=0,
        enrolled_subject_ids=frozenset({"math"}),
    )

    by_id = {zone["zoneId"]: zone for zone in sky["zones"]}
    assert [zone["zoneId"] for zone in sky["zones"]] == [zone["id"] for zone in zones.zones()]
    assert by_id["math-counting-to-1000"] == {
        "zoneId": "math-counting-to-1000",
        "subjectId": "math",
        "names": {
            "de": "Zahlen bis 1000: Stellenwert, Plus und Minus",
            "en": "Numbers to 1000: place value, adding and subtracting",
            "fr": "Nombres jusqu'à 1000 : valeur de position, addition et soustraction",
            "it": "Numeri fino a 1000: valore posizionale, addizione e sottrazione",
        },
        "unitIds": ["zahlen-zahlenraum-bis-20"],
        "years": {"from": 3, "to": 3},
    }
    # A star's year is its earliest practice set's.
    assert by_id["math-times-divide"]["unitIds"] == ["zahlen-einmaleins-und-teilen"]
    assert by_id["math-times-divide"]["years"] == {"from": 6, "to": 6}
    # A star with no year of its own takes none; a zone with no star on the map is empty.
    assert by_id["math-fractions-decimals"]["unitIds"] == ["brueche-brueche-und-dezimalzahlen-verstehen"]
    assert by_id["math-fractions-decimals"]["years"] is None
    assert by_id["physics-heat"]["unitIds"] == []
    assert sky["zoneDependencies"] == [{"from": "math-times-divide", "to": "math-fractions-decimals"}]

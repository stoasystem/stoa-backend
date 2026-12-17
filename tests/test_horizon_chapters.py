"""The horizon chapters of the learning network (#754).

A horizon chapter has names and the zones it sits on, and nothing else: the
star map sends it in `horizonChapters`, and no other read changes because it
is there. The real list waits for review on #754, so the reads are checked
with a list made up here.
"""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest
import time_machine

from stoa.services import constellation_zones
from stoa.services import horizon_chapters as horizon
from test_curriculum_reads import READ_AT, ROUTES, SMALL, _get, _table

NAMES = {
    "de": "Fourier-Analyse",
    "en": "Fourier analysis",
    "fr": "Analyse de Fourier",
    "it": "Analisi di Fourier",
}

#: Made up for the tests: one chapter on its own subject's zones, one across
#: mathematics and physics.
TABLE: dict[str, Any] = {
    "chapters": [
        {
            "id": "horizon-math-fourier-analysis",
            "subjectId": "math",
            "names": NAMES,
            "zoneIds": ["math-functions", "math-sequences"],
        },
        {
            "id": "horizon-physics-signal-processing",
            "subjectId": "physics",
            "names": {
                "de": "Signalverarbeitung",
                "en": "Signal processing",
                "fr": "Traitement du signal",
                "it": "Elaborazione dei segnali",
            },
            "zoneIds": ["physics-waves-sound-light", "math-functions"],
        },
    ]
}

SENT = [
    {
        "chapterId": "horizon-math-fourier-analysis",
        "subjectId": "math",
        "names": NAMES,
        "zoneIds": ["math-functions", "math-sequences"],
    },
    {
        "chapterId": "horizon-physics-signal-processing",
        "subjectId": "physics",
        "names": TABLE["chapters"][1]["names"],
        "zoneIds": ["physics-waves-sound-light", "math-functions"],
    },
]

STAR_MAPS = {"star_map", "star_map_skeleton", "star_map_math"}


def _with(chapter: dict[str, Any]) -> dict[str, Any]:
    return {"chapters": [{**TABLE["chapters"][0], **chapter}]}


def test_the_table_in_the_repository_is_well_formed() -> None:
    # `chapters()` checks every rule; an empty list is well formed too.
    assert horizon.chapters() == horizon.parse(
        json.loads(horizon.CHAPTERS_FILE.read_text(encoding="utf-8"))
    )


def test_a_chapter_is_sent_with_its_names_and_the_zones_it_sits_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(horizon, "chapters", lambda: horizon.parse(TABLE))

    assert horizon.for_map() == SENT
    assert horizon.chapter_ids() == {
        "horizon-math-fourier-analysis",
        "horizon-physics-signal-processing",
    }


@pytest.mark.parametrize(
    ("chapter", "complaint"),
    [
        ({"id": "fourier-analysis"}, "must start with 'horizon-'"),
        ({"subjectId": "chemistry"}, "no zone has subject"),
        ({"names": {**NAMES, "it": ""}}, "no name in it"),
        ({"zoneIds": []}, "one or more distinct zones"),
        ({"zoneIds": ["math-functions", "math-functions"]}, "one or more distinct zones"),
        ({"zoneIds": ["math-calculus"]}, "'math-calculus' is no zone"),
        # Across subjects only between mathematics and physics.
        ({"zoneIds": ["english-culture"]}, "'english-culture' is a zone of 'english'"),
    ],
)
def test_a_chapter_that_breaks_a_rule_is_refused(chapter: dict[str, Any], complaint: str) -> None:
    with pytest.raises(horizon.HorizonChapterTableError, match=complaint):
        horizon.parse(_with(chapter))


def test_a_chapter_id_is_never_a_zone_s_or_another_chapter_s() -> None:
    twice = {"chapters": [TABLE["chapters"][0], TABLE["chapters"][0]]}

    with pytest.raises(horizon.HorizonChapterTableError, match="already taken"):
        horizon.parse(twice)
    # No zone id starts with the prefix, so a lighthouse id says which it is.
    assert [
        z["id"] for z in constellation_zones.zones() if z["id"].startswith(horizon.ID_PREFIX)
    ] == []


#: Reads beyond the curriculum reads' that mastery and recommendations show in.
MORE_ROUTES = {
    "progress": ("student", "/practice/curriculum/progress"),
    "stars_around_a_chapter": (
        "student",
        "/practice/knowledge-map/stars?subjectId=math&around=horizon-math-fourier-analysis",
    ),
}


def _responses(monkeypatch: pytest.MonkeyPatch, table: dict[str, Any]) -> dict[str, Any]:
    monkeypatch.setattr(horizon, "chapters", lambda: horizon.parse(table))
    _table_, lesson = _table(monkeypatch, SMALL)
    monkeypatch.setitem(ROUTES, "progress", MORE_ROUTES["progress"])
    monkeypatch.setitem(ROUTES, "stars_around_a_chapter", MORE_ROUTES["stars_around_a_chapter"])
    with time_machine.travel(READ_AT, tick=False):
        return json.loads(json.dumps({name: _get(name, lesson) for name in ROUTES}))


def test_no_read_but_the_star_map_s_chapters_changes_with_chapters_there(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Practice, mastery and recommendations: chapters have no stars, so nothing counts them."""
    without = _responses(monkeypatch, {"chapters": []})
    with_ = _responses(monkeypatch, copy.deepcopy(TABLE))

    for name in STAR_MAPS:
        assert without[name].pop("horizonChapters") == [], name
        assert with_[name].pop("horizonChapters") == SENT, name
    assert with_ == without
    # The star map names no chapter anywhere else: no star, no recommendation, no zone.
    for name in STAR_MAPS:
        assert "horizon-" not in json.dumps(with_[name]), name
    # Asked for the stars around a chapter, the map answers as for any id it does not have.
    assert "horizon-" not in json.dumps(with_["stars_around_a_chapter"])

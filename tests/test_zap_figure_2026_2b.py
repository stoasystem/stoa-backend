"""ZAP1 2026-2b, the figure task between batch 3 and batch 4 (#596): the manifest
as it will be migrated.

`fixtures/zap_figure_2026_2b_596.json` is built by `scripts/zap_figure_2026_2b.py`,
which draws the shadow from a table of what is cut out of the fence and takes
the key from the same table. This file takes the finished manifest and nothing
else:

- the key is worked out a second time from the figure as the student sees it:
  the way each slat's drawn shadow lies gives the map from fence to ground, each
  light shape in the shadow is carried back through it onto the fence, named by
  its outline, and compared with the shape drawn in the field it lands in;
- the manifest goes through a real migration into a table double - dry run,
  apply, review, publish - and the exercise is answered there in four languages,
  with the sets a student picks who misreads the shadow among the wrong ones.
"""

from __future__ import annotations

from copy import deepcopy
from itertools import combinations
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pytest

from fakes.dynamodb import FakeTable
from scripts import seed_practice, zap_figure_2026_2b
from stoa.db import table as db_table
from stoa.db.repositories import curriculum_ops_repo, practice_repo
from stoa.services import (
    answer_recording,
    curriculum_analytics_service,
    curriculum_migration_service,
    curriculum_ops_service,
    figure_svg,
    multi_select,
    practice_projection_service,
)

FIXTURES = Path(__file__).parent / "fixtures"
MANIFEST_PATH = FIXTURES / "zap_figure_2026_2b_596.json"
MANIFEST = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
[LESSON] = MANIFEST["lessons"]
[EXERCISE] = LESSON["exercises"]
EXERCISE_ID = "kb-zap-stoa-zap1-2026-2b-v1"
LOCALES = ("de", "en", "fr", "it")
SVG = "{http://www.w3.org/2000/svg}"
OPERATOR = {
    "sub": "migration-operator-1",
    "role": "admin",
    "capabilities": {
        curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY: "granted",
        curriculum_ops_service.REVIEWER_CAPABILITY: "granted",
        curriculum_ops_service.PUBLISHER_CAPABILITY: "granted",
        curriculum_ops_service.AUTHOR_CAPABILITY: "granted",
    },
}

Pt = tuple[float, float]
#: A map of the page: (x, y) -> (a*x + b*y + e, c*x + d*y + f).
Affine = tuple[float, float, float, float, float, float]


# ── reading the figure ───────────────────────────────────────────────────────


def _polygon(element: ET.Element) -> list[Pt]:
    pairs = [pair.split(",") for pair in element.attrib["points"].split()]
    return [(float(x), float(y)) for x, y in pairs]


def _affine(pairs: list[tuple[Pt, Pt]]) -> Affine:
    """The map that carries three points onto three others."""
    (p1, q1), (p2, q2), (p3, q3) = pairs
    det = (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p3[0] - p1[0]) * (p2[1] - p1[1])
    rows = []
    for axis in (0, 1):
        u1, u2, u3 = q1[axis], q2[axis], q3[axis]
        first = ((u2 - u1) * (p3[1] - p1[1]) - (u3 - u1) * (p2[1] - p1[1])) / det
        second = ((p2[0] - p1[0]) * (u3 - u1) - (p3[0] - p1[0]) * (u2 - u1)) / det
        rows.append((first, second, u1 - first * p1[0] - second * p1[1]))
    return (rows[0][0], rows[0][1], rows[1][0], rows[1][1], rows[0][2], rows[1][2])


def _apply(m: Affine, p: Pt) -> Pt:
    return (m[0] * p[0] + m[1] * p[1] + m[4], m[2] * p[0] + m[3] * p[1] + m[5])


def _near(p: Pt, q: Pt, by: float = 0.02) -> bool:
    return abs(p[0] - q[0]) <= by and abs(p[1] - q[1]) <= by


def _name(outline: list[Pt]) -> str:
    """What a shape standing on the fence is: by its corners, and for a triangle by
    where its tip is (y grows down the page)."""
    if len(outline) == 3:
        ys = sorted(y for _, y in outline)
        assert ys[2] - ys[0] > 10
        if ys[1] - ys[0] > 10 and ys[2] - ys[1] < 0.1:
            return "up"  # one corner above a level base
        assert ys[2] - ys[1] > 10 and ys[1] - ys[0] < 0.1
        return "down"
    if len(outline) == 4:
        xs, ys = sorted(x for x, _ in outline), sorted(y for _, y in outline)
        for values in (xs, ys):  # two corners on each of two lines, both ways
            assert values[1] - values[0] < 0.1 and values[3] - values[2] < 0.1
        assert xs[2] - xs[1] == pytest.approx(ys[2] - ys[1], abs=0.2) and xs[2] - xs[1] > 10
        return "square"
    assert len(outline) >= 12
    cx = sum(x for x, _ in outline) / len(outline)
    cy = sum(y for _, y in outline) / len(outline)
    radii = [math.hypot(x - cx, y - cy) for x, y in outline]
    assert max(radii) - min(radii) < 0.2
    return "circle"


class Fence:
    """The figure parsed: slats, their shadows with the light shapes, and the fields."""

    def __init__(self, svg: str) -> None:
        self.root = ET.fromstring(svg)
        self.by_id = {e.attrib["id"]: e for e in self.root.iter() if "id" in e.attrib}
        self.slats = sorted(
            (name for name in self.by_id if name.startswith("slat-")),
            key=lambda name: min(x for x, _ in _polygon(self.by_id[name])),
        )
        self.hotspots = [e for e in self.root.iter() if "data-choice" in e.attrib]

    def ground_map(self, slat: str) -> Affine:
        """The map from the standing slat to its shadow, read off three corners:
        the two feet, where the shadow starts, and the point of the slat, whose
        shadow is the corner of the shadow farthest from the fence."""
        standing = _polygon(self.by_id[slat])
        lying = _polygon(self.by_id[slat.replace("slat", "shadow")])
        ground = max(y for _, y in standing)
        feet = sorted(p for p in standing if p[1] == ground)
        assert len(feet) == 2
        # The shadow starts at the feet: both are corners of it, and its nearest ones.
        assert sorted(p for p in lying if p[1] == min(y for _, y in lying)) == feet
        tip = min(standing, key=lambda p: p[1])
        far = max(lying, key=lambda p: p[1])
        mapping = _affine([(feet[0], feet[0]), (feet[1], feet[1]), (tip, far)])
        # The whole shadow is the slat under that one map.
        for corner in standing:
            assert any(_near(_apply(mapping, corner), other) for other in lying)
        return mapping

    def cut(self) -> dict[str, str]:
        """Field number -> the shape cut out there, read off the shadow."""
        frames = {
            self.number(hotspot): self.frame(hotspot) for hotspot in self.hotspots
        }
        found: dict[str, str] = {}
        for slat in self.slats:
            mapping = self.ground_map(slat)
            back = _affine([(_apply(mapping, p), p) for p in ((0.0, 0.0), (100.0, 0.0), (0.0, 100.0))])
            number = slat.split("-")[1]
            holes = [e for name, e in self.by_id.items() if name.startswith(f"hole-{number}-")]
            assert holes
            for hole in holes:
                assert hole.attrib["fill"] == "#ffffff"
                standing = [_apply(back, p) for p in _polygon(hole)]
                cx = sum(x for x, _ in standing) / len(standing)
                cy = sum(y for _, y in standing) / len(standing)
                [field] = [
                    name for name, (x0, y0, x1, y1) in frames.items() if x0 < cx < x1 and y0 < cy < y1
                ]
                # The whole shape lies in its field, clear of the frame.
                x0, y0, x1, y1 = frames[field]
                assert all(x0 + 2 < x < x1 - 2 and y0 + 2 < y < y1 - 2 for x, y in standing)
                assert field not in found
                found[field] = _name(standing)
        assert set(found) == set(frames)
        return found

    def number(self, hotspot: ET.Element) -> str:
        return "".join(text.text or "" for text in hotspot.iter(f"{SVG}text"))

    def frame(self, hotspot: ET.Element) -> tuple[float, float, float, float]:
        """x0, y0, x1, y1 of a field's dashed frame."""
        [rect] = [r for r in hotspot.findall(f"{SVG}rect") if "stroke-dasharray" in r.attrib]
        x, y = float(rect.attrib["x"]), float(rect.attrib["y"])
        return (x, y, x + float(rect.attrib["width"]), y + float(rect.attrib["height"]))

    def drawn(self) -> dict[str, str]:
        """Field number -> the shape drawn into it."""
        found = {}
        for hotspot in self.hotspots:
            shapes = [
                child for child in hotspot
                if child.tag != f"{SVG}text" and "stroke-dasharray" not in child.attrib
            ]
            [shape] = shapes
            if shape.tag == f"{SVG}circle":
                name = "circle"
            elif shape.tag == f"{SVG}rect":
                assert shape.attrib["width"] == shape.attrib["height"]
                name = "square"
            else:
                name = _name(_polygon(shape))
                assert name in ("up", "down")
            x0, y0, x1, y1 = self.frame(hotspot)
            if shape.tag == f"{SVG}circle":
                centre = (float(shape.attrib["cx"]), float(shape.attrib["cy"]))
            elif shape.tag == f"{SVG}rect":
                centre = (
                    float(shape.attrib["x"]) + float(shape.attrib["width"]) / 2,
                    float(shape.attrib["y"]) + float(shape.attrib["height"]) / 2,
                )
            else:
                points = _polygon(shape)
                centre = (sum(x for x, _ in points) / 3, sum(y for _, y in points) / 3)
            assert x0 < centre[0] < x1 and y0 < centre[1] < y1
            found[self.number(hotspot)] = name
        return found

    def place(self, field: str) -> tuple[int, int]:
        """(column, row) of a field among the fields, from the left and from the top."""
        frames = {self.number(hotspot): self.frame(hotspot) for hotspot in self.hotspots}
        columns = sorted({frame[0] for frame in frames.values()})
        rows = sorted({frame[1] for frame in frames.values()})
        return (columns.index(frames[field][0]), rows.index(frames[field][1]))


FENCE = Fence(EXERCISE["figure"])
_TURNED = {"up": "down", "down": "up"}


def _key() -> set[str]:
    return {EXERCISE["options"][index] for index in EXERCISE["correctOptions"]}


def _indices(fields: set[str]) -> list[int]:
    return sorted(EXERCISE["options"].index(field) for field in fields)


# ── the key, a second time ───────────────────────────────────────────────────


def test_the_shadow_falls_forwards_and_keeps_left_and_right() -> None:
    """What the question says of the shadow is what is drawn: it starts at the
    slat's feet, a level line of the fence keeps its length and direction, and
    what is higher on the slat lies farther down the page."""
    assert len(FENCE.slats) == 3
    maps = [FENCE.ground_map(slat) for slat in FENCE.slats]
    for a, b, c, d, _e, _f in maps:
        assert (a, c) == pytest.approx((1, 0), abs=1e-3)  # one step to the right stays one
        assert d < -0.5  # one step up the slat goes down the page, not much shortened
        assert abs(b) < abs(d)  # and leans less than it reaches
    # One sun: the three shadows lie the same way.
    for other in maps[1:]:
        assert other[:4] == pytest.approx(maps[0][:4], abs=1e-3)
    # The shadows lie in the order of their slats and do not touch.
    shadows = [_polygon(FENCE.by_id[slat.replace("slat", "shadow")]) for slat in FENCE.slats]
    for left, right in zip(shadows, shadows[1:], strict=False):
        for y in range(int(min(p[1] for p in left)) + 1, int(max(p[1] for p in left))):
            assert _span(left, y)[1] + 10 < _span(right, y)[0]


def _span(polygon: list[Pt], y: float) -> tuple[float, float]:
    """The leftmost and rightmost point of a polygon's outline at height `y`."""
    xs = []
    for (x1, y1), (x2, y2) in zip(polygon, [*polygon[1:], polygon[0]], strict=True):
        if min(y1, y2) <= y <= max(y1, y2) and y1 != y2:
            xs.append(x1 + (x2 - x1) * (y - y1) / (y2 - y1))
    return (min(xs), max(xs))


def test_the_key_is_the_fields_whose_drawn_shape_is_the_one_its_shadow_shows() -> None:
    cut, drawn = FENCE.cut(), FENCE.drawn()
    assert set(cut) == set(drawn) == set(EXERCISE["options"])
    assert {field for field in cut if cut[field] == drawn[field]} == _key()
    # Three slats of three fields, each field with one shape cut out.
    assert len(cut) == 9
    # No shape looks like another one in the shadow: every wrong field is wrong by its
    # kind or by a triangle's direction, which the question says counts.
    for field in set(cut) - _key():
        assert cut[field] != drawn[field]


def test_the_shape_cut_out_of_a_field_is_what_the_explanation_says() -> None:
    """Each field's line says where in the shadow to look, what is cut out and, when
    the field is wrong, what was drawn."""
    cut, drawn = FENCE.cut(), FENCE.drawn()
    german = {
        "circle": "ein Kreis",
        "square": "ein Quadrat",
        "up": "ein Dreieck mit der Spitze nach oben",
        "down": "ein Dreieck mit der Spitze nach unten",
    }
    where = ("Am weitesten vom Zaun", "In der Mitte", "Am nächsten beim Zaun")
    lines = EXERCISE["explanation"].split("\n")
    assert len(lines) == 2 + len(cut)
    for field, line in zip(EXERCISE["options"], lines[1:-1], strict=True):
        _column, row = FENCE.place(field)
        assert line.startswith(f"Feld {field}: {where[row]} zeigt der Schatten ")
        said = f"Dorthin gehört also {german[cut[field]]}"
        if field in _key():
            assert line.endswith(f"{said}, wie gezeichnet.")
        else:
            assert line.endswith(f"{said}; gezeichnet ist {german[drawn[field]]}.")


def _misreadings() -> dict[str, set[str]]:
    """The fields a student picks who reads the shadow in one wrong way throughout."""
    cut, drawn = FENCE.cut(), FENCE.drawn()
    at = {FENCE.place(field): field for field in cut}
    columns, rows = max(c for c, _ in at) + 1, max(r for _, r in at) + 1

    def picked(expects: dict[str, str]) -> set[str]:
        return {field for field in drawn if drawn[field] == expects[field]}

    return {
        # the shadow copied as it looks, only moved up: top stays top, tips as seen
        "moved, not folded": picked({
            field: _TURNED.get(cut[at[(c, rows - 1 - r)]], cut[at[(c, rows - 1 - r)]])
            for (c, r), field in at.items()
        }),
        # the right places, but every triangle as it looks in the shadow
        "tips as seen": picked({field: _TURNED.get(cut[field], cut[field]) for field in cut}),
        # the kind of shape only, whichever way a triangle points
        "kind only": {
            field for field in cut
            if cut[field] == drawn[field] or {cut[field], drawn[field]} == {"up", "down"}
        },
        # left and right swapped
        "mirrored": picked({field: cut[at[(columns - 1 - c, r)]] for (c, r), field in at.items()}),
    }


def test_a_student_who_misreads_the_shadow_picks_another_set() -> None:
    misreadings = _misreadings()
    for name, fields in misreadings.items():
        assert fields != _key(), name
    # Each misreading is rewarded somewhere, so the exercise tells them apart.
    for name in ("moved, not folded", "tips as seen", "mirrored"):
        assert misreadings[name] - _key(), name


# ── the manifest as a whole ──────────────────────────────────────────────────


def test_the_manifest_is_what_the_builder_builds() -> None:
    assert MANIFEST_PATH.read_text(encoding="utf-8") == zap_figure_2026_2b.rendered()


def test_it_is_one_choose_several_exercise_of_the_original() -> None:
    assert EXERCISE["exerciseId"] == EXERCISE_ID
    assert EXERCISE["type"] == multi_select.TYPE
    assert EXERCISE["tags"] == ["zap", "ZAP1 2026 · 2b"]
    assert EXERCISE["order"] == 1


def test_batch_3_keeps_its_exercises_and_does_not_hold_this_one() -> None:
    """This exercise has a practice set of its own: no lesson and no exercise of
    batch 3, whose drafts are under review, is named here."""
    batch3 = json.loads((FIXTURES / "zap_figure_batch3_596.json").read_text(encoding="utf-8"))
    lessons = {lesson["publicLessonId"] for lesson in batch3["lessons"]}
    exercises = {e["exerciseId"] for lesson in batch3["lessons"] for e in lesson["exercises"]}
    assert len(exercises) == 18
    assert LESSON["publicLessonId"] not in lessons
    assert EXERCISE_ID not in exercises


def test_hotspots_and_options_match_one_to_one() -> None:
    figure = EXERCISE["figure"]
    assert figure_svg.figure_issues(figure) == []
    assert not figure_svg.has_text(figure)  # one figure serves four languages
    options = EXERCISE["options"]
    assert figure_svg.hotspots(figure) == [multi_select.letter(index) for index in range(len(options))]
    for hotspot in FENCE.hotspots:
        index = ord(hotspot.attrib["data-choice"]) - ord("A")
        # What is written at the hotspot is the option's own name.
        assert FENCE.number(hotspot) == options[index]
    # A 44 px target round each hotspot in a figure 360 px wide.
    width = float(FENCE.root.attrib["viewBox"].split()[2])
    centres = []
    for hotspot in FENCE.hotspots:
        x0, y0, x1, y1 = FENCE.frame(hotspot)
        centres.append(((x0 + x1) / 2, (y0 + y1) / 2))
    for p, q in combinations(centres, 2):
        assert max(abs(p[0] - q[0]), abs(p[1] - q[1])) * 360 / max(width, 360) >= 44
    key = EXERCISE["correctOptions"]
    assert 2 <= len(key) < len(options) <= multi_select.MAX_OPTIONS
    assert key == sorted(set(key))
    # The key is no row and no column of fields.
    places = [FENCE.place(options[index]) for index in key]
    assert len({column for column, _ in places}) > 1 and len({row for _, row in places}) > 1


def test_the_four_texts_are_whole_and_say_the_same() -> None:
    assert set(EXERCISE["translations"]) == {"en", "fr", "it"}
    right = [EXERCISE["options"][index] for index in EXERCISE["correctOptions"]]
    wrong = [option for option in EXERCISE["options"] if option not in right]
    select_all = {"de": "Wähle alle aus.", "en": "Select all of them.",
                  "fr": "Sélectionne-les toutes.", "it": "Selezionale tutte."}
    for locale in LOCALES:
        text = EXERCISE if locale == "de" else EXERCISE["translations"][locale]
        assert text.get("options", EXERCISE["options"]) == EXERCISE["options"]
        for field in ("prompt", "explanation"):
            assert 40 <= len(text[field]) <= 2000
            assert "{" not in text[field] and "}" not in text[field]
        # The question names no field and gives no count of right ones away.
        assert not re.search(r"\d", text["prompt"])
        assert text["prompt"].endswith(select_all[locale])
        # The explanation: the rule, one line for each field, then the right fields.
        lines = text["explanation"].split("\n")
        assert len(lines) == 2 + len(EXERCISE["options"])
        assert not re.search(r"\d", lines[0])
        for field, line in zip(EXERCISE["options"], lines[1:-1], strict=True):
            assert re.findall(r"\d+", line) == [field]
        assert re.findall(r"\d+", lines[-1]) == right
        # Each language gives the same verdict on each field: its wrong lines are the ones
        # that go on after a semicolon to say what was drawn instead.
        assert [option for option, line in zip(EXERCISE["options"], lines[1:-1], strict=True)
                if ";" in line] == wrong
    assert "ß" not in EXERCISE["prompt"] + EXERCISE["explanation"]
    french = EXERCISE["translations"]["fr"]
    assert not re.search(r" [?!:;]", french["prompt"] + french["explanation"])


def test_the_new_practice_set_is_named_in_four_languages() -> None:
    skills = json.loads(
        (Path(__file__).parents[1] / "src" / "stoa" / "services" / "knowledge_base_skills.json").read_text(encoding="utf-8")
    )
    assert LESSON["publish"] is False
    titles = skills["practiceSets"][LESSON["publicLessonId"]]
    assert set(titles) == set(LOCALES)
    assert LESSON["lesson"]["titles"] == titles
    [skill] = EXERCISE["skills"]
    assert skills["skills"][skill]["unit"] == LESSON["lesson"]["unitId"]
    assert LESSON["publicLessonId"] == skill + "--zap-2"
    # The star's first ZAP set, which holds 2026-2a, comes just before it.
    first = skills["practiceSets"][skill + "--zap"]
    assert all(titles[locale].startswith(first[locale]) for locale in LOCALES)
    assert LESSON["lesson"]["order"] == 532


# ── migrated and answered ────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def migrated() -> FakeTable:
    """The manifest in a seeded table double: dry run, apply, review, publish. Once
    for the module: seeding the knowledge base takes a while."""
    table = FakeTable()
    table.seed(*seed_practice.seed_rows(knowledge_base=seed_practice.knowledge_base_live_mode([])))
    db_table.install(table)
    record = curriculum_analytics_service.record_publish_event
    curriculum_analytics_service.record_publish_event = lambda *a, **k: None  # type: ignore[assignment]
    try:
        planned = curriculum_migration_service.dry_run(deepcopy(MANIFEST), OPERATOR)
        assert planned["summary"]["errors"] == 0, [row["validationIssues"] for row in planned["rows"]]
        assert planned["publishReady"]
        [row] = planned["rows"]
        # A practice set of its own: a new lesson, not a new version of an existing one.
        assert row["action"] == "create"
        assert not (row["validationIssues"] or row["conflicts"] or row["missingTitleLocales"])
        applied = curriculum_migration_service.apply_migration(
            planned["migrationId"], deepcopy(MANIFEST), planned["confirmationToken"], OPERATOR
        )
        [row] = applied["rows"]
        lesson_id, version_id = row["publicLessonId"], row["versionId"]
        # Applied as a draft: nothing is live before a person publishes.
        assert (curriculum_ops_repo.get_pointer(lesson_id) or {}).get("published_version_id") is None
        assert practice_repo.get_challenge(EXERCISE_ID) is None
        curriculum_ops_service.submit_review(lesson_id, version_id, OPERATOR)
        curriculum_ops_service.approve(lesson_id, version_id, OPERATOR)
        curriculum_ops_service.publish(lesson_id, version_id, OPERATOR, expected_published_version_id=None)
        return table
    finally:
        curriculum_analytics_service.record_publish_event = record  # type: ignore[assignment]
        db_table.install(None)


@pytest.fixture
def published(migrated: FakeTable) -> FakeTable:
    """The migrated table behind the repositories for this test (the suite gives
    every test an empty one by default)."""
    db_table.install(migrated)
    return migrated


def test_the_published_exercise_is_right_only_for_exactly_its_key(published: FakeTable) -> None:
    challenge = practice_repo.get_challenge(EXERCISE_ID)
    assert challenge is not None
    key = EXERCISE["correctOptions"]
    count = len(EXERCISE["options"])
    assert multi_select.correct_options(challenge) == key
    others = [index for index in range(count) if index not in key]
    near_misses = [
        key[:-1],  # one missing
        key[1:],
        *([*key, other] for other in others),  # one extra, each wrong field in turn
        [*key[1:], others[-1]],  # one swapped
        others,  # the wrong ones
        list(range(count)),  # all
        *(_indices(fields) for fields in _misreadings().values()),
    ]
    for locale in LOCALES:
        assert answer_recording.judge(challenge, list(reversed(key)), locale=locale).correct is True
        for picked in near_misses:
            assert picked and sorted(picked) != key
            assert answer_recording.judge(challenge, picked, locale=locale).correct is False, picked
        shown = practice_projection_service.build_challenge_preview(challenge, locale)
        assert figure_svg.hotspots(shown["figure"]) == [multi_select.letter(i) for i in range(count)]
        assert len(shown["options"]) == count
        text = EXERCISE if locale == "de" else EXERCISE["translations"][locale]
        assert shown["prompt"] == text["prompt"]

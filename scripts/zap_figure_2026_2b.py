#!/usr/bin/env python3
"""Build the migration manifest of the one ZAP figure task that fell between
batch 3 and batch 4: ZAP1 2026-2b (#596, handed over by #597).

The original has the student draw the missing symbols into a fence whose shadow
is given. Cut-out shapes under a sheared shadow do not fit the drawing grid of
batch 4, so the task becomes a `multi_select` exercise with hotspots (#593): a
fence of three slats seen from the front, its shadow on the ground with the
cut-out shapes in it, and in every dashed field of the fence the shape somebody
has drawn there. The student picks the fields that were filled in correctly.
The original was not at hand, only a one-line summary and a description of its
figure: the adaptation takes the kind of task and nothing else, and the fence,
the shapes and the proposal are new (the adaptation rule of 2026-11-12 in #106).

No key is written down. What is cut out of the fence (`CUT`) draws the shadow;
the proposal is made from it by the mistakes a student makes (`PROPOSED`); the
key is where the proposal equals what is cut out, and each text is filled in
from that. `tests/test_zap_figure_2026_2b.py` works the key out again from the
finished figure by mapping the drawn shadow back onto the fence.

    python scripts/zap_figure_2026_2b.py            # write the manifest
    python scripts/zap_figure_2026_2b.py --check    # fail if the file is not what this builds
    python scripts/zap_figure_2026_2b.py --report   # how the key was decided

The manifest is a practice set of its own, so batch 3's manifest and its drafts
stay as they are. It is for `dry_run_curriculum_migration`; the lesson is
`"publish": false`. Nothing here reads or writes a table.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.zap_figure_batch3 import (  # noqa: E402
    MINUTES_PER_EXERCISE,
    QUESTION_TYPES,
    SKILLS,
    STARS,
    _exercise,
)
from scripts.zap_figure_batch3_figures import (  # noqa: E402
    INK,
    MIN_HOTSPOT_GAP,
    FigureTask,
    _letter,
    _n,
    _points,
    _svg,
)
from scripts.zap_figure_batch3_texts import LOCALES, finish, listing  # noqa: E402

MANIFEST = ROOT / "tests" / "fixtures" / "zap_figure_2026_2b_596.json"
ORIGINAL = "2026-2b"
#: The practice set: the second ZAP set of the star that holds 2026-2a, the
#: same fence and shadow as a one-choice task.
UNIT = "geometrie-koerper-darstellen-projektionen-schraegbilder"
QUESTION_TYPE = "darstellen"
PART = 2
LESSON_ID = f"{UNIT}--{QUESTION_TYPE}--zap-{PART}"

# ── what is cut out, and what was drawn ──────────────────────────────────────

CIRCLE, SQUARE, UP, DOWN = "circle", "square", "up", "down"
#: What is cut out of each slat, left to right, each from the top down.
CUT: tuple[tuple[str, str, str], ...] = (
    (UP, CIRCLE, SQUARE),
    (CIRCLE, DOWN, UP),
    (SQUARE, UP, DOWN),
)
SLATS, LEVELS = len(CUT), len(CUT[0])


def _as_seen(shape: str) -> str:
    """A shape the way it looks in the shadow, which lies folded down."""
    return {UP: DOWN, DOWN: UP}.get(shape, shape)


def _right(slat: int, level: int) -> str:
    return CUT[slat][level]


def _unfolded(slat: int, level: int) -> str:
    """Copied off the shadow as if it were only moved down: the place and the
    shape's direction both taken as they look."""
    return _as_seen(CUT[slat][LEVELS - 1 - level])


def _unturned(slat: int, level: int) -> str:
    """The right place, but the shape's direction as it looks in the shadow."""
    return _as_seen(CUT[slat][level])


def _other_side(slat: int, level: int) -> str:
    """Read off the shadow of the slat on the other side."""
    return CUT[SLATS - 1 - slat][level]


#: How the shape in each field was arrived at, slat by slat, from the top down.
PROPOSED = (
    (_right, _right, _other_side),
    (_unfolded, _unturned, _right),
    (_right, _right, _unfolded),
)


def proposal() -> tuple[tuple[str, ...], ...]:
    drawn = tuple(
        tuple(PROPOSED[slat][level](slat, level) for level in range(LEVELS)) for slat in range(SLATS)
    )
    for slat in range(SLATS):
        for level in range(LEVELS):
            mistaken = PROPOSED[slat][level] is not _right
            if mistaken == (drawn[slat][level] == CUT[slat][level]):
                raise ValueError(f"the mistake in slat {slat + 1}, field {level + 1} gives the right shape")
    return drawn


def field_number(slat: int, level: int) -> int:
    """Fields are numbered slat by slat, as the task is solved: each from the top down."""
    return slat * LEVELS + level + 1


def fields() -> list[tuple[int, int]]:
    """(slat, level) of the fields in the order of their numbers."""
    return [(slat, level) for slat in range(SLATS) for level in range(LEVELS)]


# ── the figure ───────────────────────────────────────────────────────────────

LEFT, TOP = 34, 12
SLAT_WIDTH, SLAT_GAP = 60, 34
#: A slat is a board `BOARD` high with a point `POINT` high on top.
BOARD, POINT = 162, 20
FIELD, FIELD_STEP = 46, 54
#: The ground line on the page: the slats stand on it, the shadow starts at it.
GROUND = TOP + BOARD + POINT
#: A point `h` above the ground throws its shadow `LEAN * h` to the right and
#: `REACH * h` towards the viewer, which is down the page.
LEAN, REACH = 0.3, 0.85
SHADOW_FILL, LIGHT = "#1a1a1a", "#ffffff"

Point = tuple[float, float]


def _slat_left(slat: int) -> float:
    return LEFT + slat * (SLAT_WIDTH + SLAT_GAP)


def _centre(slat: int, level: int) -> Point:
    """The middle of a field: across the page, and how high above the ground."""
    return (_slat_left(slat) + SLAT_WIDTH / 2, FIELD_STEP * (LEVELS - 1 - level) + FIELD_STEP / 2)


def _outline(shape: str, centre: Point) -> list[Point]:
    """A shape round `centre`, as (across, height above the ground)."""
    x, h = centre
    if shape == CIRCLE:
        return [
            (x + 14 * math.cos(2 * math.pi * step / 24), h + 14 * math.sin(2 * math.pi * step / 24))
            for step in range(24)
        ]
    if shape == SQUARE:
        return [(x - 13, h - 13), (x + 13, h - 13), (x + 13, h + 13), (x - 13, h + 13)]
    if shape == UP:
        return [(x - 15, h - 12), (x + 15, h - 12), (x, h + 14)]
    if shape == DOWN:
        return [(x - 15, h + 12), (x + 15, h + 12), (x, h - 14)]
    raise ValueError(shape)


def _standing(point: Point) -> Point:
    """Where a point of the fence is drawn."""
    return (point[0], GROUND - point[1])


def _shadow(point: Point) -> Point:
    """Where the shadow of a point of the fence is drawn."""
    return (point[0] + LEAN * point[1], GROUND + REACH * point[1])


def _drawn_shape(shape: str, centre: Point) -> str:
    look = f'fill="#bdbdbd" {INK} stroke-width="2" stroke-linejoin="round"'
    x, y = _standing(centre)
    if shape == CIRCLE:
        return f'<circle cx="{_n(x)}" cy="{_n(y)}" r="14" {look}/>'
    if shape == SQUARE:
        return f'<rect x="{_n(x - 13)}" y="{_n(y - 13)}" width="26" height="26" {look}/>'
    return f'<polygon points="{_points([_standing(p) for p in _outline(shape, centre)])}" {look}/>'


def figure() -> tuple[str, tuple[Point, ...]]:
    """The figure and where its hotspots are."""
    drawn = proposal()
    body = ""
    for slat in range(SLATS):
        left = _slat_left(slat)
        board = [
            (left, 0), (left + SLAT_WIDTH, 0), (left + SLAT_WIDTH, BOARD),
            (left + SLAT_WIDTH / 2, BOARD + POINT), (left, BOARD),
        ]
        body += (
            f'<polygon id="shadow-{slat + 1}" points="{_points([_shadow(p) for p in board])}" '
            f'fill="{SHADOW_FILL}" stroke="{SHADOW_FILL}" stroke-width="1" stroke-linejoin="round"/>'
        )
        for level in range(LEVELS):
            hole = [_shadow(p) for p in _outline(CUT[slat][level], _centre(slat, level))]
            body += (
                f'<polygon id="hole-{slat + 1}-{level + 1}" points="{_points(hole)}" fill="{LIGHT}"/>'
            )
        body += (
            f'<polygon id="slat-{slat + 1}" points="{_points([_standing(p) for p in board])}" '
            f'fill="#e9e9e9" {INK} stroke-width="1.5" stroke-linejoin="round"/>'
        )
    centres = []
    for index, (slat, level) in enumerate(fields()):
        centre = _centre(slat, level)
        x, y = _standing(centre)
        number = field_number(slat, level)
        body += (
            f'<g data-choice="{_letter(index)}" id="field-{number}">'
            f'<rect x="{_n(x - FIELD / 2)}" y="{_n(y - FIELD / 2)}" width="{FIELD}" height="{FIELD}" '
            f'fill="{LIGHT}" {INK} stroke-width="1" stroke-dasharray="4 3"/>'
            f"{_drawn_shape(drawn[slat][level], centre)}"
            f'<text x="{_n(_slat_left(slat) - 10)}" y="{_n(y + 4)}" font-size="12" '
            f'text-anchor="middle" fill="currentColor">{number}</text></g>'
        )
        centres.append((x, y))
    width = _slat_left(SLATS - 1) + SLAT_WIDTH + LEAN * (BOARD + POINT) + 10
    height = GROUND + REACH * (BOARD + POINT) + 12
    return _svg(round(width), round(height), body), tuple(centres)


# ── the texts ────────────────────────────────────────────────────────────────

#: locale -> (prompt, explanation); `{fields}` is one line for each field and
#: `{ok}` the right fields, both filled in from the key.
TEXTS: dict[str, tuple[str, str]] = {
    "de": (
        "Das Bild zeigt von vorn einen Gartenzaun aus drei Latten und seinen Schatten. Die Sonne "
        "steht hinter dem Zaun, darum fällt der Schatten nach vorn auf den Boden. Aus jeder Latte "
        "sind drei Formen ausgesägt: oben, in der Mitte und unten. Durch diese Löcher scheint die "
        "Sonne, darum sind die Formen im dunklen Schatten hell, aber schräg verzogen: Ein Kreis wird "
        "zum Oval, ein Quadrat zu einem schiefen Viereck, ein Dreieck zu einem schiefen Dreieck. Am "
        "Zaun selbst sind die Löcher nicht gezeichnet. Mia hat in jedes gestrichelte Feld die Form "
        "gezeichnet, die sie dort vermutet. Ein Feld ist richtig, wenn die Form stimmt und richtig "
        "herum steht (bei einem Dreieck: Spitze nach oben oder Spitze nach unten). Welche "
        "nummerierten Felder hat Mia richtig ausgefüllt? Wähle alle aus.",
        "Der Schatten jeder Latte beginnt an ihrem Fuss und liegt wie umgeklappt auf dem Boden: Was "
        "unten aus der Latte gesägt ist, liegt im Schatten nahe beim Zaun; was oben ausgesägt ist, "
        "liegt am weitesten vom Zaun entfernt. Darum zeigt ein Dreieck, dessen Spitze an der Latte "
        "nach oben zeigt, im Schatten mit der Spitze vom Zaun weg. Im Bild sieht der Schatten darum "
        "aus wie auf den Kopf gestellt: Was an der Latte oben ist, liegt im Bild ganz unten, und die "
        "Spitze eines solchen Dreiecks zeigt im Bild nach unten. Jedes Feld liest du im Schatten seiner eigenen Latte ab.\n"
        "{fields}\n"
        "Richtig sind also die Felder {ok}.",
    ),
    "en": (
        "The picture shows a garden fence made of three slats, seen from the front, and its shadow. "
        "The sun is behind the fence, so the shadow falls forwards onto the ground. Three shapes are "
        "cut out of each slat: at the top, in the middle and at the bottom. The sun shines through "
        "these holes, so the shapes show up bright in the dark shadow, but skewed: a circle becomes "
        "an oval, a square becomes a slanted four-sided shape, a triangle becomes a lopsided "
        "triangle. The holes are not drawn on the fence itself. Mia has drawn into each dashed field "
        "the shape she thinks is cut out there. A field is right when the shape is correct and the "
        "right way up (for a triangle: pointing up or pointing down). Which numbered fields has Mia "
        "filled in correctly? Select all of them.",
        "Each slat's shadow starts at its foot and lies on the ground as if folded down: what is cut "
        "out at the bottom of the slat lies near the fence in the shadow; what is cut out at the top "
        "lies farthest from the fence. So a triangle that points up on the slat points away from "
        "the fence in the shadow. In the picture the shadow therefore looks upside down: what is at "
        "the top of the slat is at the very bottom of the picture, and the tip of such a triangle "
        "points down in the picture. Read each field off the shadow of its own slat.\n"
        "{fields}\n"
        "So fields {ok} are right.",
    ),
    "fr": (
        "L'image montre, vue de devant, une clôture de jardin formée de trois lattes, ainsi que son "
        "ombre. Le soleil est derrière la clôture, l'ombre tombe donc vers l'avant sur le sol. Dans "
        "chaque latte, trois formes sont découpées : en haut, au milieu et en bas. Le soleil passe "
        "par ces trous, c'est pourquoi les formes sont claires dans l'ombre foncée, mais déformées "
        "en biais : un cercle devient un ovale, un carré devient un quadrilatère penché, un triangle "
        "devient un triangle penché. Sur la clôture elle-même, les trous ne sont pas dessinés. Mia a "
        "dessiné dans chaque case en traitillé la forme qui, d'après elle, y est découpée. Une case "
        "est juste si la forme est la bonne et qu'elle est dans le bon sens (pour un triangle : "
        "pointe en haut ou pointe en bas). Quelles cases numérotées Mia a-t-elle remplies "
        "correctement ? Sélectionne-les toutes.",
        "L'ombre de chaque latte commence à son pied et repose sur le sol comme si elle était "
        "rabattue : ce qui est découpé en bas de la latte se trouve près de la clôture dans l'ombre ; "
        "ce qui est découpé en haut se trouve le plus loin de la clôture. Un triangle qui pointe vers "
        "le haut sur la latte a donc, dans l'ombre, la pointe tournée du côté opposé à la clôture. "
        "Sur l'image, l'ombre paraît donc à l'envers : ce qui est en haut de la latte se trouve tout "
        "en bas de l'image, et la pointe d'un tel triangle est tournée vers le bas de l'image. "
        "Chaque case se lit dans l'ombre de sa propre latte.\n"
        "{fields}\n"
        "Les cases justes sont donc {ok}.",
    ),
    "it": (
        "L'immagine mostra, visto da davanti, uno steccato da giardino fatto di tre assi e la sua "
        "ombra. Il sole è dietro lo steccato, perciò l'ombra cade in avanti sul terreno. In ogni "
        "asse sono ritagliate tre forme: in alto, al centro e in basso. Il sole passa attraverso "
        "questi buchi, perciò nell'ombra scura le forme sono chiare, ma deformate di sbieco: un "
        "cerchio diventa un ovale, un quadrato diventa un quadrilatero inclinato, un triangolo "
        "diventa un triangolo inclinato. Sullo steccato stesso i buchi non sono disegnati. Mia ha "
        "disegnato in ogni casella tratteggiata la forma che secondo lei è ritagliata lì. Una "
        "casella è giusta se la forma è quella corretta ed è nel verso giusto (per un triangolo: "
        "punta in alto o punta in basso). Quali caselle numerate ha riempito correttamente Mia? "
        "Selezionale tutte.",
        "L'ombra di ogni asse comincia al suo piede e giace sul terreno come ribaltata: ciò che è "
        "ritagliato in basso nell'asse si trova nell'ombra vicino allo steccato; ciò che è "
        "ritagliato in alto si trova nel punto più lontano dallo steccato. Perciò un triangolo che "
        "sull'asse ha la punta in alto, nell'ombra ha la punta rivolta dalla parte opposta allo "
        "steccato. Nell'immagine l'ombra appare quindi capovolta: ciò che è in alto nell'asse si "
        "trova in fondo all'immagine, e la punta di un tale triangolo è rivolta verso il basso "
        "dell'immagine. Ogni casella si legge nell'ombra della propria asse.\n"
        "{fields}\n"
        "Le caselle giuste sono quindi {ok}.",
    ),
}

#: locale -> the sentences about one field: what its slat's shadow shows, then
#: the verdict when it was filled in rightly and when wrongly.
FIELD_LINE = {
    "de": (
        "Feld {number}: {where} zeigt der Schatten {seen}. Dorthin gehört also {cut}",
        ", wie gezeichnet.",
        "; gezeichnet ist {drawn}.",
    ),
    "en": (
        "Field {number}: {where} the shadow shows {seen}. So {cut} belongs there",
        ", as drawn.",
        "; {drawn} is drawn.",
    ),
    "fr": (
        "Case {number} : {where} l'ombre montre {seen}. Il faut donc {cut}",
        ", comme dessiné.",
        " ; c'est {drawn} qui est dessiné.",
    ),
    "it": (
        "Casella {number}: {where} l'ombra mostra {seen}. Serve quindi {cut}",
        ", come disegnato.",
        "; è disegnato {drawn}.",
    ),
}
#: The words of those sentences; `where` from the top field of a slat down.
WORDS: dict[str, dict[str, Any]] = {
    "de": {
        "where": ("Am weitesten vom Zaun", "In der Mitte", "Am nächsten beim Zaun"),
        "seen": {
            CIRCLE: "ein Oval", SQUARE: "ein schiefes Viereck",
            UP: "ein Dreieck mit der Spitze vom Zaun weg",
            DOWN: "ein Dreieck mit der Spitze zum Zaun hin",
        },
        "cut": {
            CIRCLE: "ein Kreis", SQUARE: "ein Quadrat",
            UP: "ein Dreieck mit der Spitze nach oben", DOWN: "ein Dreieck mit der Spitze nach unten",
        },
    },
    "en": {
        "where": ("farthest from the fence,", "in the middle,", "nearest to the fence,"),
        "seen": {
            CIRCLE: "an oval", SQUARE: "a slanted four-sided shape",
            UP: "a triangle pointing away from the fence",
            DOWN: "a triangle pointing towards the fence",
        },
        "cut": {
            CIRCLE: "a circle", SQUARE: "a square",
            UP: "a triangle pointing up", DOWN: "a triangle pointing down",
        },
    },
    "fr": {
        "where": ("le plus loin de la clôture,", "au milieu,", "le plus près de la clôture,"),
        "seen": {
            CIRCLE: "un ovale", SQUARE: "un quadrilatère penché",
            UP: "un triangle, pointe à l'opposé de la clôture",
            DOWN: "un triangle, pointe vers la clôture",
        },
        "cut": {
            CIRCLE: "un cercle", SQUARE: "un carré",
            UP: "un triangle pointe en haut", DOWN: "un triangle pointe en bas",
        },
    },
    "it": {
        "where": ("più lontano dallo steccato,", "al centro,", "più vicino allo steccato,"),
        "seen": {
            CIRCLE: "un ovale", SQUARE: "un quadrilatero inclinato",
            UP: "un triangolo con la punta opposta allo steccato",
            DOWN: "un triangolo con la punta verso lo steccato",
        },
        "cut": {
            CIRCLE: "un cerchio", SQUARE: "un quadrato",
            UP: "un triangolo con la punta in alto", DOWN: "un triangolo con la punta in basso",
        },
    },
}


def _field_line(locale: str, slat: int, level: int, drawn: str) -> str:
    words = WORDS[locale]
    cut = CUT[slat][level]
    shadow, as_drawn, otherwise = FIELD_LINE[locale]
    return (shadow + (as_drawn if drawn == cut else otherwise)).format(
        number=field_number(slat, level),
        where=words["where"][level],
        seen=words["seen"][cut],
        cut=words["cut"][cut],
        drawn=words["cut"][drawn],
    )


# ── the task and the manifest ────────────────────────────────────────────────


def task() -> dict[str, Any]:
    """The task ready for the manifest: its figure, its key and its four texts."""
    drawn = proposal()
    svg, centres = figure()
    order = fields()
    options = tuple(str(field_number(slat, level)) for slat, level in order)
    correct = tuple(
        index for index, (slat, level) in enumerate(order) if drawn[slat][level] == CUT[slat][level]
    )
    checked = FigureTask("zaun-schatten", ORIGINAL, svg, options, correct, {}, centres)
    if checked.hotspot_gap() < MIN_HOTSPOT_GAP:
        raise ValueError("two fields are too close to tap apart")
    if not 2 <= len(correct) < len(options):
        raise ValueError("a choose-several task needs several right options, and not all of them")
    texts = {}
    for locale in LOCALES:
        prompt, explanation = TEXTS[locale]
        lines = [_field_line(locale, slat, level, drawn[slat][level]) for slat, level in order]
        texts[locale] = {
            "prompt": finish(prompt, locale),
            "explanation": finish(
                explanation.format(
                    ok=listing([options[index] for index in correct], locale), fields="\n".join(lines)
                ),
                locale,
            ),
        }
    return {"key": checked.key, "original": ORIGINAL, "figure": svg, "options": list(options),
            "correct": list(correct), "texts": texts}


def build() -> dict[str, Any]:
    skills = json.loads(SKILLS.read_text(encoding="utf-8"))
    star = json.loads(STARS.read_text(encoding="utf-8"))["stars"][UNIT]
    skill = f"{UNIT}--{QUESTION_TYPE}"
    if skills["skills"][skill]["unit"] != UNIT:
        raise ValueError(f"{skill} is not a skill of {UNIT}")
    titles = skills["practiceSets"][LESSON_ID]
    exercises = [_exercise(task(), f"kb-zap-stoa-zap1-{ORIGINAL}-v1", 1, skill)]
    return {
        "source": {
            "sourceId": "zap1-figure-task-2026-2b",
            "sourceVersion": "2026-11-28",
            "sourceType": "manifest",
        },
        "operatorNote": (
            "ZAP1 2026-2b (#596, handed over by #597): the task of drawing the missing symbols into "
            "a fence from its shadow, adapted as one choose-several exercise with hotspots in a "
            "practice set of its own; new figure, key computed by scripts/zap_figure_2026_2b.py. "
            "A draft for review: the lesson is publish false."
        ),
        "lessons": [{
            "publicLessonId": LESSON_ID,
            "publish": False,
            "lesson": {
                "title": titles["de"],
                "titles": dict(titles),
                "objective": star["description"],
                "description": star["description"],
                "subjectId": star["subject_id"],
                "topicId": star["topic_id"],
                "unitId": UNIT,
                "gradeLevel": "grade_6_primary",
                "difficulty": "practice",
                "estimatedMinutes": max(5, MINUTES_PER_EXERCISE * len(exercises)),
                "language": "de",
                "order": 500 + QUESTION_TYPES.index(QUESTION_TYPE) * 10 + PART,
                "extension": True,
                "requiresPoints": [],
                "tags": ["zap"],
            },
            "exercises": exercises,
        }],
    }


def rendered() -> str:
    return json.dumps(build(), ensure_ascii=False, indent=1) + "\n"


def report() -> str:
    """How the key was decided, for a reader checking the exercise."""
    drawn = proposal()
    lines = ["field  slat  level  cut out  drawn    how it was drawn  verdict"]
    for slat, level in fields():
        verdict = "right" if drawn[slat][level] == CUT[slat][level] else "wrong"
        lines.append(
            f"{field_number(slat, level):5}  {slat + 1:4}  {level + 1:5}  {CUT[slat][level]:7}  "
            f"{drawn[slat][level]:7}  {PROPOSED[slat][level].__name__.strip('_'):16}  {verdict}"
        )
    made = task()
    lines.append(f"right: {', '.join(made['options'][index] for index in made['correct'])}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="fail if the manifest file is out of date")
    parser.add_argument("--report", action="store_true", help="print how the key was decided")
    args = parser.parse_args(argv)
    if args.report:
        sys.stdout.write(report())
        return 0
    text = rendered()
    if args.check:
        if not MANIFEST.exists() or MANIFEST.read_text(encoding="utf-8") != text:
            print(f"{MANIFEST.relative_to(ROOT)} is not what scripts/zap_figure_2026_2b.py builds")
            return 1
        return 0
    MANIFEST.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {MANIFEST.relative_to(ROOT)}: 1 exercise")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

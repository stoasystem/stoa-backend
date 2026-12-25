"""The usual letters of a value that a prompt asks for in words (stoa-backend#772).

- **the size of a vector**: `|F|=6 N` for a force, `|E|` for a field strength, `|p|` for a
  momentum. Without its bars the name is judged like any other (`without_bars`), so `|F_G|` is
  no spring force;
- **the size of a complex number**: `|z|=5`, `|3+4i|=5`, and `|z1+z2|=20` or `|12+16i|=20` for
  the size of a sum. Another number between the bars is not left out;
- **the greatest or least value of a law** the prompt gives in letters of its own: `h=20`,
  `h_max=20` and `h(2)=20` for `$h=-5t^{2}+20t$`. The value has to be the greatest one of that
  law, or the law's value at that place;
- **a coordinate of a vertex**: `y_S=4`, `y_V=4`, and `f(3)=4` where the axis is at 3.
"""

from __future__ import annotations

from collections.abc import Iterator
import re

from stoa.services import formula_form, worded_form, written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?"


def _question(prompt: str) -> str:
    return re.sub(r"[{}]", "", written_form.question(prompt)).replace(" = ", "=")


# --- the size of a vector ---------------------------------------------------------------------

# What is asked for, and the first letter of its names. The first that fits counts.
_VECTORS = (
    (re.compile(r"\bkraftstoss\b"), "IJ"),
    (re.compile(r"feldstärke\b"), "E"),
    (re.compile(r"flussdichte\b"), "B"),
    (re.compile(r"flussänderung\b"), "Φφ"),
    (re.compile(r"impuls(?:es|änderung)?\b"), "p"),
    (re.compile(r"geschwindigkeit\b"), "vu"),
    (re.compile(r"beschleunigung\b"), "ag"),
    (re.compile(r"kraft\b"), "FNRT"),
    (re.compile(r"\bbetrag der steigung\b"), "mka"),
)
_SIZE = re.compile(r"\s*\|\s*([ΔΔ∆△]?)\s*([^\W\d_])((?:_?\w{1,8})?)\s*\|\s*=(\s*[^-−–\s].*)")


def without_bars(submitted: str, prompt: str) -> list[str]:
    """`|F|=6 N` as `F=6 N`, where a force is asked for. Read as typed, with its capitals."""
    size = _SIZE.fullmatch(submitted)
    if size is None:
        return []
    question = _question(prompt)
    letters = next((letters for asked, letters in _VECTORS if asked.search(question)), "")
    change, letter, index, value = size.groups()
    if letter not in letters:
        return []
    if letters == "Φφ" or change and re.search(r"änderung\b", question):
        return [value.strip()]
    return [] if change else [f"{letter}{index}={value}"]


_CHANGE_OF_FLUX = re.compile(r"△ ?φ=(.+)")


# --- the size of a complex number ---------------------------------------------------------------

_SIZE_OF_ONE = re.compile(r"\bbetrag der komplexen zahl \$([^$]+)\$")
_SIZE_OF_BOTH = re.compile(r"\bbetrag ihrer (summe|differenz)\b")
_COMPLEX = re.compile(r"[\d.+\- i]*\d[\d.+\- i]*|i")


def _complex(text: str) -> complex | None:
    """The value of `3+4i` or of `3+4i+9+12i`."""
    plain = text.replace(" ", "").replace("−", "-")
    if not _COMPLEX.fullmatch(text) or not re.fullmatch(
        r"[+-]?(?:\d+(?:\.\d+)?i?|i)(?:[+-](?:\d+(?:\.\d+)?i?|i))*", plain
    ):
        return None
    total = 0j
    for sign, number, unit in re.findall(r"([+-]?)(\d+(?:\.\d+)?)?(i?)", plain):
        if number or unit:
            total += (-1 if sign == "-" else 1) * float(number or 1) * (1j if unit else 1)
    return total


def _complex_size(answer: str, prompt: str) -> Iterator[str]:
    said = re.fullmatch(r"\|([^|=]+)\|=([^-].*)", answer)
    if said is None or "komplexe" not in prompt.lower():
        return
    question = _question(prompt)
    one, both = _SIZE_OF_ONE.search(question), _SIZE_OF_BOTH.search(question)
    given = [value for formula in re.findall(r"\$([^$]+)\$", prompt) if (value := _complex(formula)) is not None]
    if one is not None:
        wanted, names = _complex(one.group(1)), r"z"
    elif both is not None and len(given) == 2:
        less = both.group(1) == "differenz"
        wanted = given[0] - given[1] if less else given[0] + given[1]
        names = r"z|([a-z])_?1{}\1_?2".format("-" if less else r"\+")
    else:
        return
    if re.fullmatch(names, said.group(1)) or wanted is not None and _complex(said.group(1)) == wanted:
        yield said.group(2)


# --- the greatest value of a law -------------------------------------------------------------------

_LAW = re.compile(r"\$\s*([A-Za-z])\s*=([^$=]+)\$")
_GREATEST = re.compile(r"\b(grösste|maximale|höchste)[nr]? (?!stelle)|\b(kleinste|minimale|tiefste)[nr]? (?!stelle)")
_ASKS_WHERE = re.compile(r"\bwann\b|\b(?:nach|für|bei|in|an|zu) w(?:ie|elche)|\bwie lange\b")


def _values(term: str, letter: str, places: tuple[str, ...]) -> list[float] | None:
    text = re.sub(rf"(?<=[\d)]) ?(?={letter}(?![a-z]))", "·", term)
    found = [
        formula_form.angle_value(re.sub(rf"(?<![a-z]){letter}(?![a-z])", f"({place})", text))
        for place in places
    ]
    return None if any(value is None for value in found) else [value for value in found if value is not None]


def _vertex(term: str, letter: str) -> tuple[float, float, bool] | None:
    """Where a quadratic term has its greatest or least value, that value, and whether it is
    the greatest; none for any other term."""
    values = _values(term, letter, ("0", "1", "2", "3"))
    if values is None:
        return None
    zero, one, two, three = values
    square = (two - 2 * one + zero) / 2
    linear = one - zero - square
    if abs(square) < 1e-9 or abs(9 * square + 3 * linear + zero - three) > 1e-9:
        return None
    at = -linear / (2 * square)
    return at, square * at * at + linear * at + zero, square < 0


def _typed(formula: str) -> str:
    text = re.sub(r"\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1/\2)", re.sub(r"\\left|\\right|\\,|\s", "", formula))
    return re.sub(r"\\(?:cdot|times)", "·", text).replace("−", "-").replace("{", "(").replace("}", ")").lower()


def _last_number(sides: str) -> float | None:
    last = re.match(rf"\s*({_NUMBER}(?:/[1-9]\d*)?)(?![\d.·/])", sides.rpartition("=")[2])
    return None if last is None else float(worded_form.number(last.group(1)))


def _greatest_of_a_law(answer: str, prompt: str) -> Iterator[str]:
    question = _question(prompt)
    laws = [(name.lower(), _typed(term)) for name, term in _LAW.findall(prompt)]
    asked = _GREATEST.search(question)
    if len(laws) != 1 or asked is None or _ASKS_WHERE.search(question):
        return
    name, term = laws[0]
    variables = set(re.findall(r"[a-z]", term))
    if name in "yf" or len(variables) != 1 or re.search(rf"\${variables.copy().pop()}\$", question):
        return
    said = re.fullmatch(rf"{name}(?:_?(max|min)|\(({_NUMBER})\))?=(.+)", answer)
    if said is None or (value := _last_number(said.group(3))) is None:
        return
    letter = variables.pop()
    if said.group(2) is not None:
        at = _values(term, letter, (said.group(2),))
        if at is not None and abs(at[0] - value) < 1e-9:
            yield said.group(3)
        return
    vertex = _vertex(term, letter)
    greatest = asked.group(1) is not None
    if vertex is not None and vertex[2] is greatest and abs(vertex[1] - value) < 1e-9 and (
        said.group(1) in {None, "max" if greatest else "min"}
    ):
        yield said.group(3)


# --- the vertex -------------------------------------------------------------------------------------

_ASKS_VERTEX = re.compile(r"\$([xy])\$-koordinate des scheitel(?:punkt)?e?s\b")
_ZERO = re.compile(r"\(\s*(-?\d+(?:\.\d+)?)\s*[,;|]\s*0\s*\)")
_FUNCTION = re.compile(r"\$\s*(?:y|f\s*\(x\))\s*=([^$=]+)\$")


def _axis(prompt: str) -> float | None:
    """Where the axis of the prompt's one parabola is."""
    functions = _FUNCTION.findall(prompt)
    if len(functions) == 1 and (vertex := _vertex(_typed(functions[0]), "x")) is not None:
        return vertex[0]
    zeros = set(map(float, _ZERO.findall(prompt)))
    return sum(zeros) / 2 if not functions and len(zeros) == 2 else None


def _coordinate(answer: str, prompt: str) -> Iterator[str]:
    asked = _ASKS_VERTEX.search(_question(prompt))
    if asked is None:
        return
    named = re.fullmatch(rf"{asked.group(1)}_?[sv]=(.+)", answer)
    if named is not None:
        yield named.group(1)
    at = re.fullmatch(rf"[fy]\(({_NUMBER})\)=(.+)", answer)
    if at is not None and asked.group(1) == "y" and (axis := _axis(prompt)) is not None and (
        abs(axis - float(at.group(1))) < 1e-9
    ):
        yield at.group(2)


def readings(answer: str, prompt: str) -> Iterator[str]:
    """What a normalized answer says without the name it gives the value; `prompt` is the German one."""
    if len(answer) > _LONGEST:
        return  # and no number too great for a `float`
    flux = _CHANGE_OF_FLUX.fullmatch(answer)
    if flux is not None and re.search(r"flussänderung\b", _question(prompt)):
        yield flux.group(1)
    yield from _complex_size(answer, prompt)
    yield from _greatest_of_a_law(answer, prompt)
    yield from _coordinate(answer, prompt)

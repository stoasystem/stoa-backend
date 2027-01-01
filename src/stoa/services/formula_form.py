"""Right answers written the way a solution is (#772, the fourteenth sample).

`readings` gives what a normalized answer says without the working around it:

- **the formula** between the asked name and the result (`P=W/t=2500 W`, `A=g·h/2=10·6/2=30 cm²`).
  A calculation with numbers is still checked, and so is a formula of values the prompt gives
  (`A=g·h=30` is wrong where `g·h` is 60);
- **π** in a calculation, where the prompt says to work with 3.14 (`9π=28.26`);
- **an angle function** of plain angles that comes to the result (`tan 45°=1`, `22+20·sin(30°)=32`);
- **`Δ`** before the letter of a change or a difference (`ΔR=4 Ω`);
- **the size of a difference of vectors** (`|a-b|=5`), **the distance** from a point to a line by
  its letter or its perpendicular, **the shunt** by its index (`R_s`), **`u_n`** for a sequence;
- **a noun after a term** (`2x-3 Kinder`), **half an hour** in words, **`≈`** in an estimate, a
  calculation for any of several values (`9;9-3=6`), a percentage of a value with its unit
  (`40%·360°=144°`), and a quadrant by its Roman number or its ordinal.

What a reading leaves is judged like any other answer, by its name and its unit.
"""

from __future__ import annotations

import ast
import math
import re
from collections.abc import Iterable, Iterator
from fractions import Fraction

from stoa.services import asked_form, asked_name, worded_form

_LONGEST = 100
_LETTER = r"[^\W\d_]"
_NAME = re.compile(rf"{_LETTER}(?:_?\w{{1,3}})?")
_RESULT = re.compile(r"(-?\d+(?:\.\d+)?(?:/\d+)?)(?: ?([^\d=]\S*(?: \S+)?))?")
# One way to read each sign, so that a long answer takes no longer than its length.
_FORMULA_SIGNS = re.compile(rf"(?:[^\W_]|(?<={_LETTER})_(?=\w)|[.+\-·*:/()^√ ])+")
_OPERATOR = re.compile(r"[+\-·*:/^√]|\d ?[^\W\d_]|[^\W\d_] [^\W\d_]")


def _is_formula(part: str, prompt: str) -> bool:
    """Whether a part of a chain is a formula in letters, and no value with its unit."""
    if not re.search(_LETTER, part) or not _FORMULA_SIGNS.fullmatch(part):
        return False
    if not _OPERATOR.search(part):
        # `U·I` as `UI`; `AB` is a segment where the prompt has such.
        return re.fullmatch(rf"{_LETTER}{{2,3}}", part) is not None and not re.search(r"[A-Z]{2}", prompt)
    value = re.match(r"-?\d+(?:\.\d+)? ?(?=[^\W\d_])", part)
    return value is None or asked_form.unit_written(part[value.end() :]) is None and "/" not in part


def _given_values(prompt: str) -> dict[str, float | None]:
    """The numbers a prompt gives its letters; none for a letter it gives twice."""
    values: dict[str, float | None] = {}
    plain = re.sub(r"[${}]|\\,", "", prompt)
    for name, number in re.findall(
        rf"(?<![^\W_])({_LETTER}(?:_?\w)?) ?= ?(-?\d+(?:[.,]\d+)?)(?![\d.,]*\d|\s?\\|\^|[a-z]?\^)", plain
    ):
        name = name.replace("_", "").lower()
        value = float(number.replace(",", "."))
        values[name] = value if values.get(name, value) == value else None
    return values


_RUN = re.compile(r"(?<![A-Za-z\\])[A-Z]{1,5}(?![A-Za-z_])")
_CENTRE = re.compile(r"\bkreis(?:es)? um \$([A-Z])\$|\bkreis mit (?:dem )?mittelpunkt \$([A-Z])\$", re.IGNORECASE)
_RADIUS_GIVEN = re.compile(r"\bradius (?:von )?\$?(\d+(?:[.,]\d+)?)(?![\d.,]*\d)", re.IGNORECASE)
_ON_THE_CIRCLE = re.compile(
    r"\bberührt den kreis (?:im punkt|in) \$([A-Z])\$|\b(?:sehne|durchmesser|radius) \$([A-Z]{2})\$"
    r"|\$([A-Z])\$ liegt auf dem kreis|\$([A-Z]{2})\$ ist (?:ein|der) (?:radius|durchmesser)",
    re.IGNORECASE,
)


def _segments(prompt: str) -> dict[str, float | None]:
    """The lengths a prompt gives its segments (`$AD=4$`, and `OA` for a point `$A$` of the circle
    around `$O$`), and none for the other ones between two of its points. Empty without segments."""
    formulas = " ".join(re.findall(r"\$([^$]+)\$", prompt))
    runs = _RUN.findall(formulas)
    if not any(len(run) > 1 for run in runs):
        return {}
    points = {letter.lower() for run in runs for letter in run}
    lengths: dict[str, float | None] = {a + b: None for a in points for b in points if a != b}
    given = {name: value for name, value in _given_values(prompt).items() if name in lengths}
    centre, radius = _CENTRE.search(prompt), _RADIUS_GIVEN.search(prompt)
    if centre is not None and radius is not None:
        around = (centre.group(1) or centre.group(2)).lower()
        for found in _ON_THE_CIRCLE.findall(prompt):
            for point in "".join(found).lower().replace(around, ""):
                given.setdefault(around + point, float(radius.group(1).replace(",", ".")))
    for name, value in given.items():
        lengths[name] = lengths[name[::-1]] = value
    return lengths


def _worth(formula: str, values: dict[str, float | None], segments: dict[str, float | None]) -> float | None:
    """What a formula comes to with the prompt's numbers; none where one of them is missing."""
    unknown = False

    def length(match: re.Match[str]) -> str:
        nonlocal unknown
        value = segments[match.group(0)]
        unknown = unknown or value is None
        return f"({value})"

    if segments:
        formula = re.sub(
            r"(?<![^\W_])[a-z]{2}(?![^\W_])",
            lambda match: length(match) if match.group(0) in segments else match.group(0), formula,
        )
        if unknown:
            return None
    names = {name.replace("_", "") for name in re.findall(rf"{_LETTER}(?:_\w{{1,3}})?", formula)}
    if not names <= values.keys() | {"π"} or any(values.get(name, 1) is None for name in names):
        return None
    text = re.sub(
        rf"{_LETTER}(?:_\w{{1,3}})?",
        lambda match: f"({math.pi if match.group(0) == 'π' else values[match.group(0).replace('_', '')]})",
        formula,
    )
    text = re.sub(r"(?<=[\d)]) ?(?=\()", "·", text)
    value = worded_form.value_of(text.replace("*", "·"))
    return None if value is None else float(value)


# Base times height, which is not yet the area of a triangle.
_TRIANGLE = re.compile(r"\b(?:fläche|flächeninhalt)\b.*(?:dreieck|\\triangle)", re.IGNORECASE)
_TWO_SIDES = re.compile(rf"{_LETTER} ?[·*]? ?{_LETTER}")


_PLACE_FOLLOWS = re.compile(r"\d.* (?:bei|für|wenn|at|for|when|if|pour|en|quand|lorsque|si|per|in|con|quando|se) [a-z]=")


def _without_formula(answer: str, prompts: list[str]) -> Iterator[str]:
    name, *parts = answer.split("=")
    if len(parts) < 2 or not _NAME.fullmatch(name) or not asked_name.is_the_letter_of(name, prompts[0]):
        return
    if _PLACE_FOLLOWS.search("=".join(parts)):
        return  # `k=1 bei x=1`: a place is no part of a formula
    result = _RESULT.fullmatch(parts[-1])
    formulas = [part for part in parts[:-1] if _is_formula(part, prompts[0])]
    if result is None or not formulas or re.search(r"[+*()]|(?<!\^)-", result.group(2) or ""):
        return
    if _TRIANGLE.search(_question(prompts[0])) and any(map(_TWO_SIDES.fullmatch, formulas)):
        return
    values, segments = _given_values(prompts[0]), _segments(prompts[0])
    result_value = worded_form.number(result.group(1)) if not result.group(1).endswith("/0") else Fraction(0)
    said = abs(float(result_value))
    for formula in formulas:
        if not re.search(_LETTER, re.sub("sin|cos|tan|π|(?<![a-z])pi(?![a-z])", "", formula)):
            # Nothing but numbers: `20·sin(π/3)` is not 10.
            value = angle_value(_PI_SPELLED.sub("π", formula))
            if value is None or abs(value - float(result_value)) > 0.007 * abs(value):
                return
            continue
        worth = _worth(formula, values, segments)
        if worth is None:
            continue
        if not worth or not said:
            if worth or said:
                return
            continue
        # The prompt may give a value in another unit, so a power of ten makes no difference.
        power = math.log10(abs(worth) / said)
        if abs(power - round(power)) > 0.003:
            return
    yield "=".join((name, *(part for part in parts if part not in formulas)))


_PI = re.compile(r"\\pi\s*(?:\\approx|=|≈)\s*(3[.,]14\d*)|π\s*[≈=]\s*(3[.,]14\d*)")


def _with_pi(answer: str, prompts: list[str]) -> Iterator[str]:
    given = _PI.search(prompts[0])
    if given is None or "π" not in answer or "=" not in answer:
        return
    text = re.sub(r"(?<=[\d)]) ?(?=π)", "·", answer)
    text = re.sub(r"(?<=π) ?(?=[\d(])", "·", text)
    if not re.search(r"[^\W\d_π]\s?π|π\s?[^\W\d_]", text):
        yield text.replace("π", (given.group(1) or given.group(2)).replace(",", "."))


_FUNCTION = re.compile(r"(sin|cos|tan) ?(-?(?:\d+(?:\.\d+)?|π)°?(?:/\d+)?)(?![\d.°])")
_FUNCTIONS = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "root": math.sqrt}
_HIGHEST_POWER = 12
# `sin(45°)`, `sin 45°` with the angle, which may be a calculation itself.
_ANY_FUNCTION = re.compile(r"(?:sin|cos|tan) ?(?:\([^()]*\)|-?[\d.]+°?|π)")
_PLAIN = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
          ast.Div: lambda a, b: a / b}


def angle_value(text: str, given: dict[tuple[str, str], str] | None = None) -> float | None:
    """The value of a calculation with sines, cosines and tangents. `given` are the rounded
    ones a prompt says to work with: `("sin", "37")` for `sin 37° = 0.6`."""

    def of(node: ast.expr) -> float:
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            base, power = of(node.left), of(node.right)
            if abs(power) not in range(_HIGHEST_POWER + 1) or abs(base) > 1e6 or power < 0 and not base:
                raise ValueError(text)
            return base ** int(power)
        if isinstance(node, ast.BinOp) and type(node.op) in _PLAIN:
            return _PLAIN[type(node.op)](of(node.left), of(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -of(node.operand)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1:
            return _FUNCTIONS[node.func.id](of(node.args[0]))
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float):
            return float(node.value)
        raise ValueError(text)

    plain = text
    for (function, angle), value in (given or {}).items():
        plain = re.sub(rf"{function} ?(?:\({angle}°\)|{angle}°)", f"({value})", plain)
    plain = _FUNCTION.sub(r"\1(\2)", plain).replace("^", "**")
    plain = re.sub(r"(\d+(?:\.\d+)?)°", rf"(\1*{math.pi}/180)", plain).replace("π", f"({math.pi})")
    plain = re.sub(r"√(\d+(?:\.\d+)?)", r"root(\1)", plain).replace("√(", "root(")
    plain = re.sub(r"(?<=[\d)]) ?(?=\(|sin|cos|tan|root)", "*", plain.replace("·", "*").replace(":", "/"))
    try:
        return of(ast.parse(plain.strip(), mode="eval").body)
    except (SyntaxError, ValueError, KeyError, ArithmeticError):
        return None


_PI_SPELLED = re.compile(r"(?<![^\W\d_])pi(?![^\W\d_])")
_GIVEN_FUNCTION = re.compile(r"\\(sin|cos|tan)\s*(\d+)\s*\^\s*\{?\\circ\}?\s*=\s*(\d+(?:\.\d+)?)(?![\d.]|\\)")


def _of_the_other_angle(calculation: str, prompt: str) -> bool:
    """Whether each function is the prompt's own of the angle that makes 90° with its angle:
    `cos 60°` where the prompt has `$\\sin 30^{\\circ}$`."""
    others = {"sin": "cos", "cos": "sin"}
    used = re.findall(r"(sin|cos|tan) ?\(?(\d+)°", calculation)
    return bool(used) and len(used) == len(re.findall("sin|cos|tan", calculation)) and all(
        re.search(rf"\\{others.get(function, 'none')}\s*{90 - int(angle)}\s*\^", prompt) for function, angle in used
    )


def _angle_function(answer: str, prompts: list[str]) -> Iterator[str]:
    # `sen` in Italian.
    said = _PI_SPELLED.sub("π", re.sub(r"\bsen(?=[ (\dπ-])", "sin", answer))
    named = re.fullmatch(r"(?:([^\W\d_](?:_?\w)?)=)?(.+)=([^=]+)", said)
    if named is None:
        return
    name, calculation, last = named.groups()
    result = _VALUE.fullmatch(last)
    used = set(re.findall(r"sin|cos|tan", calculation))
    if result is None or result.group(1).endswith("/0") or not used:
        return
    given = {(function, angle): number for function, angle, number in _GIVEN_FUNCTION.findall(prompts[0])}
    shown = set(re.findall(r"\\(sin|cos|tan)\b", prompts[0]))
    for angle in {angle for _function, angle in given}:
        sine, cosine = given.get(("sin", angle)), given.get(("cos", angle))
        if sine and cosine and float(cosine):
            # `tan 37°` where the prompt gives `sin 37° = 0.6, cos 37° = 0.8`.
            given.setdefault(("tan", angle), f"{sine}/{cosine}")
            shown.add("tan")
    works = re.search(r"\d ?[+\-·*/:] ?\(?-?\d", _ANY_FUNCTION.sub("1", calculation))
    # `tan 45°` is 1 too, but no working for `cos 0°`; `22+20·sin(30°)` works a height out.
    if not (
        used <= shown or works and _of_the_other_angle(calculation, prompts[0]) if shown else works
    ):
        return
    value = float(worded_form.number(result.group(1)))
    if all(
        any(worth is not None and abs(worth - value) < 1e-9 for worth in (angle_value(side), angle_value(side, given)))
        for side in calculation.split("=")
    ):
        yield (f"{name}=" if name else "") + last


_ANGLE = r"(-?\d+(?:\.\d+)?)(?:°| ?grad| degrees?| degrés?| gradi)?"
_ANGLE_AFTER_FUNCTION = re.compile(
    rf"(sin|cos|tan) ?\(?([a-zα-ω])\)?=([^;,]+)(?:; ?|, | ?⇒ ?)(?:(\2)=)?{_ANGLE}"
)
_INVERSE = re.compile(rf"(?:arc ?|a)?(sin|cos|tan)(\^-1)? ?\(?([^()]+|[^()]*\([^()]*\)[^()]*)\)={_ANGLE}")


def _angle_of_function(answer: str, prompts: list[str]) -> Iterator[str]:
    """`cos(φ)=0;φ=90°` and `arccos(0)=90°` where an angle is asked for."""
    if not re.search(r"winkel", _question(prompts[0]), re.IGNORECASE):
        return
    steps = _ANGLE_AFTER_FUNCTION.fullmatch(answer)
    inverse = None if steps is not None else _INVERSE.fullmatch(answer)
    if steps is not None:
        function, _letter, values, name, angle = steps.groups()
    elif inverse is not None and (answer.startswith("a") or inverse.group(2)):
        function, _power, values, angle = inverse.groups()
        name = None
        if not (0 if function == "cos" else -90) <= float(angle) <= (180 if function == "cos" else 90):
            return
    else:
        return
    if function == "tan" and float(angle) % 180 == 90:
        return
    value = _FUNCTIONS[function](math.radians(float(angle)))
    if all((worth := angle_value(side)) is not None and abs(worth - value) < 5e-3 for side in values.split("=")):
        yield f"{name}={angle}°" if name else f"{angle}°"


_CHANGE = re.compile(
    r"\bnimmt\b.*\b(?:zu|ab)\b|änder(?!ungsrate)|\bgedehnt\b|zunahme|abnahme|differenz(?!enverfahren)|unterschied|verlänger"
    r"|verkürz|um wie ?viele?\b[^?]*\bverkleiner|werden frei\b|wird frei\b|geh(?:t|en)\b[^?]*\bverloren\b|benachbart|bindungsenergie",
    re.IGNORECASE,
)


def _change(answer: str, prompts: list[str]) -> Iterator[str]:
    match = re.fullmatch(rf"[△δ] ?(({_LETTER}(?:_?\w{{1,4}})?)=.+)", answer)
    question = _question(prompts[0])
    if match is not None and _CHANGE.search(question) and (
        asked_name.is_the_letter_of(match.group(2), prompts[0])
        or match.group(2) == "e" and re.search(r"\b[kM]?eV\b", question) is not None
    ):
        yield match.group(1)


def _question(prompt: str) -> str:
    asking = [part for part in re.split(r"(?<=[.?!])\s+(?=[A-ZÄÖÜ(])", prompt) if "?" in part]
    return asking[-1] if asking else prompt


_SIZE_OF = re.compile(r"\bbetrag von \$([^$]+)\$", re.IGNORECASE)


def _size(answer: str, prompts: list[str]) -> Iterator[str]:
    match = re.fullmatch(r"(\|{1,2})([^|=]+)\1=([^=]+)", answer)
    asked = _SIZE_OF.search(_question(prompts[0]))
    if match is not None and asked is not None and (
        re.sub(r"\\vec|[{}\s]", "", asked.group(1)).lower() == match.group(2).replace(" ", "")
    ):
        yield match.group(3)


_POINT_TO_LINE = re.compile(r"\babstand de[sr] punkte?s \$([A-Z])\$ von der geraden\b", re.IGNORECASE)


def _distance(answer: str, prompts: list[str], written: frozenset[str]) -> Iterator[str]:
    name, equals, value = answer.partition("=")
    point = _POINT_TO_LINE.search(_question(prompts[0]))
    if not equals or point is None:
        return
    if name == "d":
        if "D" not in written and not re.search(r"\$[^$]*(?<![\\A-Za-z])d(?![A-Za-z])", prompts[0]):
            yield value
    elif len(name) == 2 and any(
        ends.lower() in {name, name[::-1]} and point.group(1) in ends
        for ends in re.findall(r"\$([A-Z]{2})\s*\\perp", prompts[0])
    ):
        yield value


_INDICES = (
    (re.compile(r"\bnebenwiderstand|\bshunt", re.IGNORECASE), "s sh p par n"),
    (re.compile(r"\bvorwiderstand", re.IGNORECASE), "v s"),
)


def _resistor(answer: str, prompts: list[str]) -> Iterator[str]:
    match = re.fullmatch(r"r_?([a-z]{1,3})=([^=]+)", answer)
    if match is None or re.search(rf"\bR_?\{{?{match.group(1)}\b", prompts[0], re.IGNORECASE):
        return
    if any(asks.search(_question(prompts[0])) and match.group(1) in said.split() for asks, said in _INDICES):
        yield match.group(2)


_ASKS_NTH = re.compile(r"\$n\$-te (?:Glied|Zahl)\b", re.IGNORECASE)


def _sequence(answer: str, prompts: list[str]) -> Iterator[str]:
    match = re.fullmatch(r"([aub])_?(?:n|\{n\})=([^=]*\bn\b[^=]*)", answer)
    if match is not None and _ASKS_NTH.search(prompts[0]) and not re.search(r"\b[aub]_", prompts[0]):
        yield match.group(2)


#: `im 4. Monat`, `die 6. Reihe`.
_ITS_PLACE = re.compile(r"\b(\d+)\. (?:Monat|Woche|Tag|Jahr|Reihe|Stufe|Figur|Runde|Schritt)\b")


_WITH_A_PLACE = re.compile(r"([a-z])_?(\d+)=([^=;]+)")


def _is_at_another_place(answer: str, prompt: str) -> bool:
    """Whether `y_4=60` is given for `$y$` at `$t=5$`, or `y_2=5;y_4=-3` where the value at 4 is 5."""
    items = [_WITH_A_PLACE.fullmatch(item.strip()) for item in answer.split(";")]
    if not all(items) or re.search(r"\$[^$]*[A-Za-z]_", prompt):
        return False
    said = [item.groups() for item in items if item]
    letter = said[0][0]
    models = re.findall(rf"\$\s*({letter}(?:\s*\(x\))?)\s*=([^$=]*[a-z][^$=]*)\$", prompt, re.IGNORECASE)
    if not models and not re.search(rf"\$\s*{letter}\s*\$", prompt, re.IGNORECASE) or any(name != letter for name, _at, _value in said):
        return False
    if len(said) > 1:
        # `y_1` and `y_2` may be the first and the second value.
        if {at for _name, at, _value in said} == {"1", "2"} or len(models) != 1 or not re.search(r"\bx\b|\dx", models[0][1]):
            return False
        formula = re.sub(r"\^\{(\d+)\}", r"^\1", re.sub(r"\s|\\left|\\right", "", models[0][1]))
        if not re.fullmatch(r"[\dx+\-^().]+", formula):
            return False
        for _name, at, value in said:
            worth = angle_value(re.sub(r"(?<=[\d)])x", f"*({at})", formula).replace("x", f"({at})"))
            if worth is not None and re.fullmatch(r"-?\d+(?:\.\d+)?", value) and abs(worth - float(value)) > 1e-9:
                return True
        return False
    question = _question(prompt)
    places = {at for other, at in re.findall(r"\$\s*([a-z])\s*=\s*(-?\d+(?:\.\d+)?)\s*\$", question) if other != letter}
    if not places:
        return False
    # The value the prompt gives for another place, or for a point, is the first; the asked one is the second.
    second = re.search(rf"\$\s*{letter}\s*=\s*-?\d+(?:\.\d+)?\s*\$|\bdurch (?:den punkt )?\$?\(-?\d", prompt, re.IGNORECASE)
    return said[0][1] not in places | ({"2"} if second else set())


def names_its_place(answer: str, prompt: str) -> bool:
    """Whether an answer calls the `n`th value of a sequence `n` (`n=2n+1`) or the one of another
    place (`a_1=2n+1`), which is false."""
    if (named := re.fullmatch(r"[a-z]_?\(?(\d+)\)?=.*", answer)) is not None and not re.search(r"\$[^$]*_", prompt):
        # An ordinal's point ends no sentence.
        place = _ITS_PLACE.findall(re.split(r"(?<=[.?!])(?<!\d\.)\s+(?=[A-ZÄÖÜ(])", prompt)[-1])
        if len(place) == 1 and place[0] != named.group(1):
            return True  # `a_1=130` for the 4th month
    if _is_at_another_place(answer, prompt):
        return True
    if answer.startswith(("χ=", "chi=")) and "\\chi^{2}" in prompt.replace(" ", "") and not re.search(r"\\chi(?!\s*\^)", prompt):
        return True  # `χ=18` for `$\\chi^{2}$`
    return re.fullmatch(r"(?:n|[a-z]_?\(?\d+\)?)=.*\bn\b.*", answer) is not None and _ASKS_NTH.search(prompt) is not None


_NUMBER_OF = re.compile(
    r"\b(?:anzahl(?: der)?|number of(?: the)?|nombre (?:de |d'|des )|numero (?:di|dei|delle|degli)) ?([^\W\d_]{3,})",
    re.IGNORECASE,
)


def _term_and_noun(answer: str, prompts: list[str]) -> Iterator[str]:
    term, _, noun = answer.rpartition(" ")
    if not re.fullmatch(r"(?=.*[+\-·*/])(?=.*[a-z])[\da-z+\-·*/() ^.]+", term):
        return
    if any(noun == found.lower() for prompt in prompts for found in _NUMBER_OF.findall(prompt.replace("’", "'"))):
        yield term


_HALF_AN_HOUR = re.compile(
    r"(?:(?:um |by |d'|di )?(?:einer? )?halbe?r? stunde|(?:by )?(?:half an hour|a half hour|half hour)"
    r"|(?:d')?(?:une )?demi[- ]heure|(?:di )?(?:una )?(?:mezz'ora|mezza ora))"
)


def _half_an_hour(answer: str, _prompts: list[str]) -> Iterator[str]:
    if _HALF_AN_HOUR.fullmatch(answer.replace("’", "'")):
        yield "0.5 h"


def _estimate(answer: str, prompts: list[str]) -> Iterator[str]:
    if "≈" in answer and re.search(r"\bschätze\b", prompts[0], re.IGNORECASE):
        yield re.sub(r" ?≈ ?", "=", answer).removeprefix("=")


_VALUE = re.compile(rf"({worded_form.NUMBER})([^=]*)")
_ITEM = re.compile(r"(?:([^\W\d_](?:_?\d)?)=)?([^=]+)=([^=]+)")


def _each_worked_out(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`-3·(-4)=12;-5·2=-10` as `12;-10` and `9;9-3=6` as `9;6`, if each calculation is right."""
    items = re.split(r";|,(?=[^,;=]+=)", answer)
    if len(items) < 2 or "=" not in answer:
        return
    values = []
    for item in items:
        worked = _ITEM.fullmatch(item.strip())
        if worked is None or not re.search(r"[\d)] ?[+\-·*:/(]", worked.group(2)):
            values.append(item.strip())
            continue
        result = _VALUE.fullmatch(worked.group(3))
        value: Fraction | None = worded_form.value_of(worked.group(2).replace("*", "·"))
        if result is None or result.group(1).endswith("/0") or value != worded_form.number(result.group(1)):
            return
        values.append((f"{worked.group(1)}=" if worked.group(1) else "") + worked.group(3))
    if values != items:
        yield ";".join(values)


# `40%·360°=144°`: a percentage of a value with its unit.
_SHARE = re.compile(r"(\d+(?:\.\d+)?)% ?· ?(\d+(?:\.\d+)?) ?([^\d=·:+*/()-]+)=(\d+(?:\.\d+)?) ?([^\d=]+)")
_SHARE_AFTER = re.compile(r"(\d+(?:\.\d+)?) ?([^\d=·:+*/()%-]+)·(\d+(?:\.\d+)?%)=(.+)")


def _share(answer: str, _prompts: list[str]) -> Iterator[str]:
    match = _SHARE.fullmatch(_SHARE_AFTER.sub(r"\3·\1 \2=\4", answer))
    if match is None:
        return
    share, whole, of, part, unit = match.groups()
    if of.strip() == unit.strip() and Fraction(share) * Fraction(whole) == 100 * Fraction(part):
        yield f"{part}{'' if unit == '°' else ' '}{unit}"


_ASKS_QUADRANT = re.compile(r"\bin welchem quadranten liegt\b", re.IGNORECASE)
_QUADRANT = re.compile(
    r"(?:(?:im|in the|in|dans le|nel|der|the|le|il) )?(?:quadrant(?:en|e)? (?=(?:[1-4]|i{1,3}|iv)$))?"
    r"(?:(i{1,3}|iv)\.?|([1-4]) ?(?:\.|st|nd|rd|th|ers?|e|ème|°|º)?|([^\W\d_]+))(?: ?quadrant(?:en|e)?)?"
)
_ORDINALS = {
    word: str(number)
    for number, words in enumerate((
        "erster ersten first premier primo", "zweiter zweiten second deuxième secondo",
        "dritter dritten third troisième terzo", "vierter vierten fourth quatrième quarto",
    ), start=1)
    for word in words.split()
}


def _quadrant(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _QUADRANT.fullmatch(answer)
    if match is None or not _ASKS_QUADRANT.search(_question(prompts[0])):
        return
    roman, digit, word = match.groups()
    said = str(("i", "ii", "iii", "iv").index(roman) + 1) if roman else digit or _ORDINALS.get(word)
    if said is not None:
        yield said


_RULES = (
    _without_formula, _with_pi, _angle_function, _angle_of_function, _change, _size, _resistor, _sequence,
    _term_and_noun, _half_an_hour, _estimate, _each_worked_out, _share, _quadrant,
)


def readings(answer: str, prompts: Iterable[str], written: frozenset[str] = frozenset()) -> Iterator[str]:
    """What a normalized answer says without its working. The first prompt is the German one
    every exercise is stored in; `written` are the answer's names as they were typed."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)
    yield from _distance(answer, asked, written)

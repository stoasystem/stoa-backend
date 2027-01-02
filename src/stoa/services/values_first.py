"""What a pupil works out first, and then the asked value (stoa-backend#772).

- **a negative factor without brackets**: `-10·-10=100;100·-10=-1000`; steps parted by a comma;
- **a part first**: `3/4=18;1/4=6;6·4=24`; **the root of an equation first**: `3x=9;x=3;y=1`, `x^2=4;x=±2`;
- **both letters first**: `x=2;y=-3;x+y=-1`; **a helper of the pupil's own**: `12k=36;k=3;AB=15`;
- **a product that stays the same**: `xy=-12;y=3`; **a function in another form**: `(x-3)^2+1;1`;
- **a logarithm, a conversion, a proportion**: `log_2(16)=4;2^4=16`, `8·50=400;400 cm=4 m`,
  `U_2/60=230/1150;U_2=12`; **a square of a power of ten below**: `4·10^14/(1·10^7)^2=4`;
- **an angle by its cosine**: `cos(A)=1/2;A=60°`, `arccos(0.5)=60°`, `cos(60°)=1/2`;
- **a slope by its formula**: `m=b/a=5/5=1`; **a difference of two sides**: `AB-AC=7-5=2`.

Every step has to be true. What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from fractions import Fraction
import math
import re

from stoa.services import formula_form, solution_form, steps_to_value, working_form, written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?"
_RATIO = rf"{_NUMBER}(?:/[1-9]\d*)?"
_parts = steps_to_value._parts


def _worth(term: str, values: dict[str, str]) -> float | None:
    """What a term comes to with a value for each of its letters."""
    letters = "".join(values)
    text = re.sub(rf"(?<=[\d){letters}]) ?(?=[{letters}(])", "·", term)
    return formula_form.angle_value(re.sub(f"[{letters}]", lambda letter: f"({values[letter.group(0)]})", text))


def _holds(equation: str, values: dict[str, str]) -> bool:
    worths = [_worth(side, values) for side in equation.split("=")]
    return len(worths) > 1 and None not in worths and all(
        abs(worth - worths[0]) < 1e-9 * max(1, abs(worth)) for worth in worths  # type: ignore[operator, arg-type]
    )


def _nudged(values: dict[str, str]) -> Iterator[dict[str, str]]:
    for letter, value in values.items():
        for by in ("+1.37", "-0.83"):
            yield values | {letter: f"{value}{by}"}


def _says_something(equation: str, values: dict[str, str]) -> bool:
    """Whether an equation is true for these values, and not for just any."""
    return _holds(equation, values) and not all(_holds(equation, others) for others in _nudged(values))


def _is_true(calculation: str) -> bool:
    """`7-5=2`: a calculation of plain numbers, and right."""
    sides = calculation.split("=")
    return len(sides) > 1 and re.search(r"[\d)] ?[+\-·:/^]", sides[0]) is not None and working_form._same(sides)


# --- how a calculation is written -----------------------------------------------------------------

def _bare_negative_factor(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`-10·(-10)=100` of `-10·-10=100`."""
    said = re.sub(r"(?<=[\d)]) ?([·:*]) ?(-\d+(?:\.\d+)?)(?![\d.^])", r"\1(\2)", answer)
    if said != answer:
        yield said


def _steps_by_a_comma(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`2·(-6)=-12;-12:(-4)=3` of the same with a comma or a word between."""
    said = re.sub(r" ?, ?(?=[-(]?\d)| (?:und|and|et|e) ?(?=\(?-)", ";", answer)
    steps = said.split(";")
    if said != answer and 2 <= len(steps) <= 6 and all(map(_is_true, steps)):
        yield said


def _with_squares_below(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`g=4 m/s2` of `g=4·10^14/(1·10^7)^2=4 m/s2`."""
    said = re.fullmatch(
        rf"((?:[a-z](?:_?\w)?=)?)({_NUMBER}(?:·10\^\(?-?\d{{1,2}}\)?)?)[/:]\(((?:{_NUMBER}·)?10\^\(?-?\d{{1,2}}\)?)\)\^2"
        rf"=({_NUMBER}(?:·10\^\(?-?\d{{1,2}}\)?)?)((?: [^\W\d_]\S*)?)", answer,
    )
    if said is None:
        return
    name, above, below, result, unit = said.groups()
    values = [working_form._powers_of_ten(side) for side in (above, below, result)]
    if None not in values and values[1] and values[0] == values[2] * values[1] ** 2:  # type: ignore[operator]
        yield f"{name}{result}{unit}"


_LOG_ABOVE = re.compile(r"\^\{? ?\\log_\{?(\d+)\}? ?\{?\(?(\d+)")


def _logarithm_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`16` of `log_2(16)=4;2^4=16` and of `2^(log_2(16))=2^4=16`."""
    given = _LOG_ABOVE.search(prompts[0])
    if given is None:
        return
    base, number = map(int, given.groups())
    power = round(math.log(number) / math.log(base)) if base > 1 and number else -1
    if power < 0 or base**power != number:
        return
    log = rf"log_?{base} ?\(?{number}\)?"
    steps = [re.sub(log, str(power), step.replace(f"({log})", log)).split("=") for step in answer.split(";")]
    steps = [[re.sub(r"\((\d+)\)", r"\1", side) for side in sides] for sides in steps]
    if re.search(log, answer) and len(steps) <= 3 and all(len(sides) > 1 and working_form._same(sides) for sides in steps) and (
        f"{base}^{power}" in steps[-1]
    ):
        yield steps[-1][-1]


def _converted_at_the_end(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`4 m` of `8·50=400;400 cm=4 m` and of `8·50=400 cm;4 m`."""
    *steps, last = _parts(answer)
    if not 1 <= len(steps) <= 4:
        return
    size = rf"({_NUMBER}) ?([^\W\d_]+)"
    whole = re.fullmatch(rf"(?:{size}=)?{size}", last)
    before = re.fullmatch(rf"(.+)=({_NUMBER})(?: ?([^\W\d_]+))?", steps[-1])
    if whole is None or before is None or not all(map(_is_true, [*steps[:-1], f"{before.group(1)}={before.group(2)}"])):
        return
    amount, unit, result, asked = whole.groups()
    if amount is None:
        amount, unit = before.group(2), before.group(3)
    if unit is None or amount != before.group(2) or before.group(3) not in {None, unit}:
        return
    kinds = [written_form._UNITS.get(written_form._unit(each) or "") for each in (unit, asked)]
    if None in kinds or kinds[0][0] != kinds[1][0]:  # type: ignore[index]
        return
    if Fraction(amount) * kinds[0][1] == Fraction(result) * kinds[1][1]:  # type: ignore[index]
        yield f"{result} {asked}"


# --- a value on the way ---------------------------------------------------------------------------

def _part_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`6·4=24` of `3/4=18;1/4=6;6·4=24`."""
    steps = _parts(answer)
    shares = [step for step in steps if re.fullmatch(r"\d{1,4}/[1-9]\d{0,3}=\d+(?:\.\d+)?(?: [^\W\d_]+\.?)?", step)]
    rest = steps[len(shares) :]
    if not shares or not rest or len(steps) > 6 or steps[: len(shares)] != shares or not working_form.are_parts_of_one(shares, prompts[0]):
        return
    values = {re.split(r"[= ]", share)[1] for share in shares}
    if any(solution_form._uses(value, rest[0]) for value in values) and all(
        _is_true(re.sub(r"(?<=\d) [^\W\d_]+$", "", step)) for step in rest
    ):
        yield rest[-1]


_MEETING = re.compile(r"\bwie gross ist die \$([xy])\$-koordinate des schnittpunkts der geraden \$([^$=]+=[^$=]+)\$ und \$([^$=]+=[^$=]+)\$")
_TERM_ASKED = re.compile(r"\bes gilt \$([^$=]+=[^$=]+)\$(?: und \$([^$=]+=[^$=]+)\$)?\. berechne \$([^$=]*x[^$=]*y[^$=]*)\$")


def _both_letters_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`1` of `3x=9;x=3;y=1` and of `x=3;3-2=1`, where two lines meet; `-1` of `x=2;y=-3;x+y=-1`."""
    text = written_form.low(prompts[0])
    lines, term = _MEETING.search(text), _TERM_ASKED.search(text)
    *before, last = _parts(answer)
    if not (lines or term) or not 1 <= len(before) <= 5:
        return
    roots = {found.group(1): found.group(2) for step in before if (found := re.fullmatch(rf"([xy])=(?:[^=a-z]+=)*({_RATIO})", step))}
    chained = [step for step in before if re.fullmatch(r"[xy]=[^=a-z]+=.+", step)]
    if any(not working_form._same(step.split("=")[1:]) for step in chained):
        return
    left, *sides = last.split("=")
    if lines is not None:
        letter, other = lines.group(1), "y" if lines.group(1) == "x" else "x"
        if set(roots) != {other} or left != letter and not (sides and _is_true(last)):
            return
        sides = sides if left == letter else [left, *sides]
        equations, result = lines.groups()[1:], sides[-1] if sides else ""
        values = {other: roots[other], letter: result}
    elif term is not None:
        asked = solution_form._plain(term.group(3))
        if set(roots) != {"x", "y"} or left.replace(" ", "") != asked and not _is_true(last) or not sides:
            return
        sides = sides if left.replace(" ", "") == asked else [left, *sides]
        equations, result, values = [each for each in term.groups()[:2] if each], sides[-1], roots
        worth = _worth(asked, roots)
        said = formula_form.angle_value(result)
        if worth is None or said is None or abs(worth - said) > 1e-9:
            return
    if re.fullmatch(_RATIO, result) is None or len(sides) > 1 and not working_form._same(sides):
        return
    if all(_says_something(solution_form._plain(equation), values) for equation in equations) and all(
        _says_something(step, values) for step in before
    ):
        yield result


def _equation_then_both_roots(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`x=2;x=-2` of `x^2-4=0;x=2;x=-2`, `x=±2` of `x^2=4;x=±2`."""
    steps = _parts(answer)
    at = next((at for at, step in enumerate(steps) if re.match(r"x(?:_?[12])?=(?!.*x)", step)), 0)
    equations, said = steps[:at], steps[at:]
    if not 1 <= len(equations) <= 4 or len(said) > 2:
        return
    both = re.fullmatch(rf"x(?:_?1_?[,/]?_?2)?=±({_RATIO})", said[0]) if len(said) == 1 else None
    found = [re.fullmatch(rf"x(?:_?[12])?=({_RATIO})", root) for root in said]
    roots = [both.group(1), f"-{both.group(1)}"] if both else [root.group(1) for root in found if root]
    if len(roots) != 2 or roots[0] == roots[1] or any("x" not in equation for equation in equations):
        return
    if all(_says_something(equation, {"x": root}) for equation in equations for root in roots):
        yield ";".join(f"x={root}" for root in roots)


def _own_unknown_then_a_side(answer: str, prompts: list[str]) -> Iterator[str]:
    """`AB=15` of `12k=36;k=3;AB=15`, where the prompt has no `k`."""
    *equations, solution, last = _parts(answer) if answer.count(";") > 1 else ("", "", "")
    solved = re.fullmatch(rf"([a-z])=({_RATIO})", solution)
    if solved is None or not re.fullmatch(r"[a-z]{2}=.+", last) or not 1 <= len(equations) <= 4:
        return
    letter, value = solved.groups()
    if any(re.search(rf"(?<![A-Za-z\\]){letter}(?![A-Za-z])", formula, re.IGNORECASE) for formula in re.findall(r"\$([^$]+)\$", prompts[0])):
        return
    if all(set(re.findall(r"[a-z]", each)) == {letter} and _says_something(each, {letter: value}) for each in equations):
        yield last


_INVERSE = re.compile(
    rf"\b([a-z])\$? ist umgekehrt proportional zu \$?([a-z])\b\$?\. für \$?\2 ?= ?({_NUMBER})\$? ist \$?\1 ?= ?({_NUMBER})"
)


def _same_product(answer: str, prompts: list[str]) -> Iterator[str]:
    """`y=3` of `xy=-12;y=3` and of `y=-12/x;y=3`."""
    given = _INVERSE.search(written_form.low(prompts[0]))
    first, *rest = _parts(answer)
    if given is None or len(rest) != 1:
        return
    y, x, at, value = given.groups()
    product = Fraction(at) * Fraction(value)
    said = re.fullmatch(rf"(?:k=)?(?:{x} ?·?{y}|{y} ?·?{x})=({_NUMBER})|{y}=({_NUMBER})[/:]{x}|k=({_NUMBER})", first)
    if said is not None and Fraction(next(filter(None, said.groups()))) == product and re.match(rf"{y}=", rest[0]):
        yield rest[0]


_LEAST_OF = re.compile(r"\b(?:kleinste|grösste|minimal|maximal)n?(?: |\w)*wert (?:von|der funktion) \$(?:y|f\(x\)) ?= ?([^$=]+)\$")


def _another_form_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`1` of `y=(x-3)^2+1;y=1`, where the first is the function of the prompt."""
    given = _LEAST_OF.search(written_form.question(prompts[0]))
    first, *rest = _parts(answer)
    if given is None or len(rest) != 1:
        return
    term = re.sub(r"^(?:y|f\(x\))=", "", first)
    value = re.fullmatch(rf"(?:(?:y|f\(x\)|y_?(?:min|max|s))=)?({_NUMBER})", rest[0])
    if value is None or "x" not in term or "=" in term:
        return
    function = solution_form._plain(given.group(1))
    for place in ("0", "1", "-2.5", "7"):
        wanted, said = solution_form._worth(function, "x", place), solution_form._worth(term, "x", place)
        if wanted is None or said is None or abs(wanted - said) > 1e-9:
            return
    yield value.group(1)


def _proportion_first(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`U_2=12` of `U_2/60=230/1150;U_2=12`."""
    *equations, last = _parts(answer)
    solved = re.fullmatch(rf"([a-z]_?\d)=({_RATIO})((?: [^\W\d_]\S*)?)", last)
    if solved is None or not 1 <= len(equations) <= 4:
        return
    name, value, unit = solved.groups()
    plain = [re.sub(rf"(?<![a-z\d]){name}(?!\d)", "x", equation) for equation in equations]
    if all(set(re.findall(r"[a-z_]", each)) == {"x"} and _says_something(each, {"x": value}) for each in plain):
        yield f"{name}={value}{unit}"


# --- names with their working ---------------------------------------------------------------------

_ANGLE_ASKED = re.compile(r"\bwie gross ist \$\\angle ([a-z])\$")
_OF_THE_ANGLE = re.compile(rf"(sin|cos|tan) ?\(?∠?([a-z])\)?=([^;,a-z]+)[;,] ?(?:∠?\2=)?({_NUMBER})(?:°| grad)?")
_BACK = re.compile(rf"(?:∠?([a-z])=)?(?:arc ?(sin|cos|tan)|(sin|cos|tan)\^-1) ?\(([^a-z=]+)\)=({_NUMBER})(?:°| grad)?")
_FORWARD = re.compile(rf"(sin|cos|tan) ?\(?({_NUMBER})°\)?=([^a-z;]+)")


def _angle_by_its_function(answer: str, prompts: list[str]) -> Iterator[str]:
    """`60°` of `cos(A)=1/2;A=60°`, `arccos(0.5)=60°` and `cos(60°)=1/2` for `$\\angle A$`."""
    asked = _ANGLE_ASKED.search(written_form.question(prompts[0]))
    if asked is None:
        return
    if said := _OF_THE_ANGLE.fullmatch(answer):
        function, letter, sides, angle = said.groups()
    elif said := _BACK.fullmatch(answer):
        letter, one, other, sides, angle = said.groups()
        function = one or other
    elif said := _FORWARD.fullmatch(answer):
        function, angle, sides = said.groups()
        letter = None
    else:
        return
    if letter not in {None, asked.group(1)} or not 0 < float(angle) < 180 or function == "tan" and float(angle) == 90:
        return
    worth = formula_form._FUNCTIONS[function](math.radians(float(angle)))
    if all((value := formula_form.angle_value(side)) is not None and abs(value - worth) < 5e-3 for side in sides.split("=")):
        yield f"{angle}°"


def _slope_by_its_formula(answer: str, prompts: list[str]) -> Iterator[str]:
    """`1` of `m=b/a=5/5=1` for the asymptotes of a hyperbola with `$a=5$`, `$b=5$`."""
    if not re.search(r"\bsteigung der asymptoten\b", written_form.question(prompts[0])):
        return
    given = formula_form._given_values(prompts[0])
    said = re.fullmatch(r"(?:\|?m\|?=)?b/a=([^a-z;]+)", answer)
    if said is None or not given.get("a") or given.get("b") is None:
        return
    sides, fraction = said.group(1).split("="), f"{given['b']:g}/{given['a']:g}"
    if working_form._same([fraction, *sides]) and (len(sides) == 1 or sides[0].replace(":", "/") == fraction):
        yield sides[-1]


_BY_HOW_MUCH = re.compile(r"\bum wie ?viel(?:e \S+)? ist der umfang\b.*\b(?:grösser|kleiner|länger|kürzer)\b")


def _difference_of_sides(answer: str, prompts: list[str]) -> Iterator[str]:
    """`2` of `AB-AC=7-5=2`, where the prompt gives both sides and asks for a difference."""
    said = re.fullmatch(r"([a-z]{2}) ?- ?([a-z]{2})=(.+)", answer)
    if said is None or not _BY_HOW_MUCH.search(written_form.question(prompts[0])):
        return
    lengths = formula_form._segments(prompts[0])
    one, other = (lengths.get(name) for name in said.groups()[:2])
    *sides, last = said.group(3).split("=")
    result = re.fullmatch(rf"({_NUMBER})(?: ?[^\W\d_]+)?", last)
    if one is not None and other is not None and result is not None and working_form._same(
        [f"{one:g}-{other:g}", *sides, result.group(1)]
    ):
        yield last


def is_a_perimeter(answer: str, prompt: str) -> bool:
    """`U=2` where the question is by how much one perimeter is greater than another."""
    return re.match(r"[up](?:_?\w{1,3})?=", answer) is not None and _BY_HOW_MUCH.search(written_form.question(prompt)) is not None


_RULES = (
    _bare_negative_factor, _steps_by_a_comma, _with_squares_below, _logarithm_first, _converted_at_the_end, _part_first,
    _both_letters_first, _equation_then_both_roots, _own_unknown_then_a_side, _same_product, _another_form_first, _proportion_first,
    _angle_by_its_function, _slope_by_its_formula, _difference_of_sides,
)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

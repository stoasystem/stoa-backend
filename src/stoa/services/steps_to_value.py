"""More right working in front of a value (stoa-backend#772).

- **a derivative set to zero**: `A'(x)=10-2x=0;x=5` for `$A(x)=x(10-x)$`;
- **a product that is zero**: `x(x+4)=0;x=0;x=-4`; **a fraction reduced first**: `(x-2)/(x+2)=2/6=1/3`;
- **joined by a word**: `BC²=64 also BC=8`; **with the sums the prompt gives**: `c²=(a+b)²-2ab=49-24=25`;
- **the factors first**: `x=5;y=5;xy=25`, `25 bei x=5`; **a power of a function**: `2cos²(60°)-1=-1/2`;
- **a complex sum first**: `4+6i;6`; **a fraction above**: `3·4^(3/2)=24`.

Every side and every step has to be true. What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import asked_words, formula_form, solution_form, working_form, written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?"
_RATIO = rf"{_NUMBER}(?:/[1-9]\d*)?"


def _parts(answer: str) -> list[str]:
    return [step.strip() for step in re.split(r";|, | ?(?:→|⇒) ?", solution_form._TYPED_ARROW.sub(" ⇒ ", answer))]


_OF_ANOTHER_LETTER = re.compile(r"\$\s*([A-EG-Z])\s*\(x\)\s*=")


def _derivative_by_its_letter(answer: str, prompts: list[str]) -> Iterator[str]:
    """`10-2x=0;x=5` of `A'(x)=10-2x=0;x=5`."""
    letters = set(_OF_ANOTHER_LETTER.findall(prompts[0]))
    if len(letters) != 1 or re.search(r"\$[^$]*f\s*\(x\)", prompts[0]):
        return
    letter = letters.pop()
    said = re.fullmatch(rf"{letter.lower()}'\(x\)=(.+)", answer)
    if said is not None:
        prompt = re.sub(rf"(?<![A-Za-z]){letter}(?='?\s*\(x\))", "f", prompts[0])
        yield from asked_words._zero_of_the_derivative(f"f'(x)={said.group(1)}", [prompt])


def _proportional(one: str, other: str, letter: str) -> bool:
    """Whether one term is always the same multiple of another one."""
    ratios = []
    for at in ("7", "11", "-13", "0.5"):
        first, second = solution_form._worth(one, letter, at), solution_form._worth(other, letter, at)
        if not first or not second:
            return False
        ratios.append(first / second)
    return all(abs(ratio - ratios[0]) < 1e-9 * abs(ratios[0]) for ratio in ratios)


_EQUATION = re.compile(r"\bgleichung \$([^$=]*x[^$=]*)= ?0\$")


def _product_is_zero(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x=0;x=-4` of `x(x+4)=0;x=0;x=-4`, where the product is the prompt's left side."""
    given = _EQUATION.search(written_form.low(prompts[0]))
    product, *roots = _parts(answer)
    said = re.fullmatch(r"([^=]*\([^=]*)=0", product)
    values = [re.fullmatch(rf"x(?:_?[12])?=({_RATIO})", root) for root in roots]
    if given is None or said is None or len(roots) != 2 or not all(values):
        return
    if _proportional(said.group(1), solution_form._plain(given.group(1)), "x") and all(
        solution_form.holds(product, "x", value.group(1)) for value in values if value
    ):
        yield ";".join(f"x={value.group(1)}" for value in values if value)


_REDUCE_THEN = re.compile(r"\bKürze \$([^$=]+)\$\. Welchen Wert hat der (?:Bruchterm|Term|Bruch) für \$([a-z]) ?= ?(-?\d+)\$\?")


def _reduced_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`1/3` of `(x-2)/(x+2)=2/6=1/3` and of `(x-2)/(x+2);1/3`."""
    asked = _REDUCE_THEN.search(prompts[0])
    term, *sides = re.split(r"[=;]", answer)
    if asked is None or not sides or len(sides) > 4:
        return
    given, letter, at = solution_form._plain(asked.group(1)), asked.group(2), asked.group(3)
    if re.search(rf"(?<![a-z]){letter}(?![a-z])", term) is None:
        return
    for value in ("7", "11", "-13", at):
        wanted, said = solution_form._worth(given, letter, value), solution_form._worth(term, letter, value)
        if wanted is None or said is None or abs(wanted - said) > 1e-9:
            return
    if working_form._same([f"{said:.12g}", *(side for side in sides)]) or all(
        (worth := formula_form.angle_value(side)) is not None and abs(worth - said) < 1e-9 for side in sides
    ):
        yield sides[-1].strip()


def _joined_by_a_word(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`BC²=64;BC=8` of `BC²=64 also BC=8`."""
    said = re.sub(r"[,;]? (?:also|so|dann|then|donc|puis|quindi|poi) (?=[a-z]{2}=)|(?<=[;,]) ?(?:also|so|dann|then|donc|puis|quindi|poi) (?=[a-z]{2}=)", ";", answer)
    if said != answer:
        yield said.replace(",;", ";").replace(";;", ";")


_SUM_AND_PRODUCT = re.compile(r"\$a ?\+ ?b ?= ?(\d+)\$ und \$ab ?= ?(\d+)\$")


def _two_letters(term: str, a: float, b: float) -> float | None:
    text = re.sub(r"(?<=[\d)a-z]) ?(?=[ab(])", "·", term)
    return formula_form.angle_value(text.replace("a", f"({a:.12f})").replace("b", f"({b:.12f})"))


def _by_sum_and_product(answer: str, prompts: list[str]) -> Iterator[str]:
    """`c²=(a+b)²-2ab=49-24=25`, where the prompt gives `$a+b$` and `$ab$` and asks for `$a^{2}+b^{2}$`."""
    given = _SUM_AND_PRODUCT.search(prompts[0])
    if given is None or not re.search(r"\bwie gross ist \$(?:c\^\{?2\}? ?= ?)?a\^\{?2\}? ?\+ ?b\^\{?2\}?\$", written_form.question(prompts[0])):
        return
    total, product = map(int, given.groups())
    sides = answer.removeprefix("c^2=").split("=")
    terms = [side for side in sides if re.search("[ab]", side)]
    numbers = sides[len(terms) :]
    if not terms or terms != sides[: len(terms)] or not numbers or not all(re.fullmatch(r"[ab\d ()+\-·^]+", term) for term in terms):
        return
    for a, b in ((2, 5), (3, 11), (1, 7)):
        if any((worth := _two_letters(term, a, b)) is None or abs(worth - a * a - b * b) > 1e-6 for term in terms):
            return
    if working_form._same([str(total**2 - 2 * product), *numbers]):
        yield numbers[-1]


_GREATEST_PRODUCT = re.compile(r"\berfüllen \$x ?\+ ?y ?= ?(\d+)\$\. wie gross ist der grösste wert von \$xy\$")


def _factors_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`xy=25` of `x=5;y=5;xy=25`, `x=y=5;xy=25` and `25 bei x=5`, where `$x+y=10$`."""
    asked = _GREATEST_PRODUCT.search(written_form.low(prompts[0]))
    if asked is None:
        return
    total = float(asked.group(1))
    place = re.fullmatch(rf"(?:x ?·?y=)?({_NUMBER}) (?:bei|für|at|for|when|pour|en|per|con) ([xy])=({_NUMBER})", answer)
    both = re.fullmatch(rf"(?:x=({_NUMBER})[;,] ?y=({_NUMBER})|x=y=({_NUMBER}))[;,] ?x ?·? ?y=(.+)", answer)
    if place is not None:
        x, value = float(place.group(3)), place.group(1)
        if abs(x * (total - x) - float(value)) < 1e-9:
            yield value
    elif both is not None:
        x, y = (float(both.group(one) or both.group(3)) for one in (1, 2))
        if abs(x + y - total) < 1e-9 and working_form._same([f"{x:g}·{y:g}", *both.group(4).split("=")]):
            yield both.group(4).rpartition("=")[2]


def _power_of_a_function(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`2cos²60°-1=-1/2` of `2cos²(60°)-1=-1/2`."""
    said = re.sub(r"(?<=\d)·?(sin|cos|tan)\^2 ?\((\d+°)\)", r"\1^2\2", answer)
    said = re.sub(r"(sin|cos|tan)\^2 ?\((\d+°)\)", r"\1^2\2", said)
    if said != answer:
        yield said


_IMAGINARY_OF = re.compile(r"\b(real|imaginär)teil von \$([^$]*i[^$]*)\$")


def _complex_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`6` of `(1+2i)+(3+4i)=4+6i;6`, where each side is the number whose part is asked for."""
    asked = _IMAGINARY_OF.search(written_form.question(prompts[0]))
    first, _, last = answer.rpartition(";")
    if asked is None or not first or "i" not in first or re.fullmatch(_NUMBER, last.strip()) is None:
        return
    given = working_form._complex_value(solution_form._plain(asked.group(2)))
    values = [working_form._complex_value(side) for side in first.split("=")]
    if given is not None and all(value is not None and abs(value - given) < 1e-9 for value in values):
        yield last.strip()


def _fraction_above(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`T_B=24 h` of `T_B=3·4^(3/2)=24 h`."""
    said = re.fullmatch(rf"((?:[a-z](?:_?[a-z\d])?=)?)([^a-z=]*\^(?:\(\d+/\d+\)|\d\.5)[^a-z=]*=(?:[^a-z=]+=)*)({_NUMBER})((?: [^\W\d_]\S*)?)", answer)
    if said is None:
        return
    name, sides, result, unit = said.groups()
    worth = [working_form._power_value(side) for side in (*sides.rstrip("=").split("="), result)]
    if None not in worth and all(abs(value - worth[0]) < 1e-9 * max(1, abs(value)) for value in worth):  # type: ignore[operator]
        yield f"{name}{result}{unit}"


_RULES = (
    _derivative_by_its_letter, _product_is_zero, _reduced_first, _joined_by_a_word, _by_sum_and_product, _factors_first,
    _power_of_a_function, _complex_first, _fraction_above,
)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

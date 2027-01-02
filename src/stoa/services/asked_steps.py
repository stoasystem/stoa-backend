"""Right working towards the asked value, in the letters of the prompt (stoa-backend#772).

- **the term made simpler**: `2(a+3)=8` where the prompt's fraction is `2(a+3)` and `$a=1$`;
- **the unknown first**: `5x=170;x=34;2·34+20=88` for `$\\angle 1=2x+20^{\\circ}$`;
- **two named values, one of them worked out**: `AC=8;AB=√(36+64)=10`;
- **a size divided**: `d=|-30|/5=6`; **a ratio in letters**: `c/a=3/5` for the eccentricity;
- **the place, then the value there**: `x=2;f(2)=-3` for the least value of `$f$`;
- **a percentage after its number**: `80·30%=24`;
- **parts up to the whole**: `2/3=24;1/3=12;3/3=36`, and what is worked out from there;
- **powers of ten step by step**: `5·10^-6·400=2·10^-3;2·10^-3·0.5=0.001`;
- **roots multiplied**: `2·√10·√(1/10)=2`, and `π` as `√10` where the prompt takes `$\\pi^{2}=10$`.

Every side and every step has to be true. What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import formula_form, solution_form, worded_form, working_form, written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?"
# A number and its unit, which is no letter of a term (`2x-5`).
_RESULT = re.compile(
    rf"({_NUMBER}(?:/[1-9]\d*)?)((?: ?(?:°|grad|[kcdm]?m(?:\^?[23]|/s(?:\^?2)?)?|km/h|ms|s|min|h|k?[njwg]|v|a|ω|k?hz|pa|fr\.?))?)"
)


_SIMPLER_FIRST = re.compile(
    r"\bVereinfache zuerst und berechne dann(?: den Wert)?:? \$([^$=]+)\$ für \$([a-z]) ?= ?(-?\d+|\\frac\{\d+\}\{\d+\})\$\."
)


def _made_simpler_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`2(a+3)=2·4=8`: the first side is worth what the prompt's term is, for any `a`."""
    asked = _SIMPLER_FIRST.search(prompts[0])
    term, *sides = answer.split("=")
    if asked is None or not sides or not re.search(rf"(?<![a-z]){asked.group(2)}(?![a-z])", term):
        return
    given, letter, at = solution_form._plain(asked.group(1)).replace(":", "/"), asked.group(2), solution_form._plain(asked.group(3))
    for value in ("7", "11", "-13", at):
        wanted, said = solution_form._worth(given, letter, value), solution_form._worth(term, letter, value)
        if wanted is None or said is None or abs(wanted - said) > 1e-9:
            return
    if working_form._same([f"{said:.12g}", *sides]):
        yield sides[-1]


_IN_AN_UNKNOWN = re.compile(r"\$(\\angle ?\w+|[A-Z]{1,3})\s*=\s*([^$=]*(?<![a-z\\])x(?![a-z])[^$=]*)\$")


def _unknown_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """`5x=170;x=34;2·34+20=88`, where the last step is the asked quantity's own term at this `x`."""
    steps = [step.strip() for step in re.split(r";|, | ?(?:→|⇒) ?", solution_form._TYPED_ARROW.sub(" ⇒ ", answer))]
    if not 2 <= len(steps) <= 8:
        return
    *equations, solution, last = steps
    solved = re.fullmatch(rf"x=({_NUMBER})", solution)
    term, *sides = last.split("=")
    question = written_form.sentence_asked(prompts[0])
    laws = [law for name, law in _IN_AN_UNKNOWN.findall(prompts[0]) if re.search(rf"\$\s*{re.escape(name)}\s*\$", question)]
    if solved is None or not sides or len(laws) != 1:
        return
    at = solved.group(1)
    law = solution_form._plain(re.sub(r"\^\{?\\circ\}?", "", laws[0]))
    written = re.sub(r"[ ·°]", "", term)
    if written not in {law.replace("·", ""), re.sub(r"x", at, law).replace("·", ""), re.sub(r"x", f"({at})", law).replace("·", "")}:
        return
    if "x" not in term and "·" not in term and re.search(r"\dx", law) and "(" not in term:
        return  # `234+20`
    worth, result = solution_form._worth(law, "x", at), _RESULT.fullmatch(sides[-1])
    if worth is None or result is None or not working_form._same([f"{worth:.12g}", *sides[:-1], result.group(1)]):
        return
    if all(
        "x" in step and not step.startswith("x=") and solution_form.holds(step.replace("°", ""), "x", at)
        and not solution_form.holds(step.replace("°", ""), "x", f"{at}+1")
        for step in equations
    ):
        yield sides[-1]


_NAMED = re.compile(r"([^\W\d_][^\W\d]?(?:_?\d)?'?)=(.+)")


def _some_worked_out(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`AC=8;AB=√(36+64)=10` as `AC=8;AB=10`."""
    items = [_NAMED.fullmatch(item.strip()) for item in answer.split(";")]
    if not 2 <= len(items) <= 6 or "=" not in "".join(item.group(2) for item in items if item):
        return
    found = []
    for item in items:
        if item is None:
            return
        sides = item.group(2).split("=")
        # `6:3/4` is meant as six by three quarters.
        by_a_fraction = [re.sub(r":(\d+/[1-9]\d*)", r":(\1)", side) for side in sides]
        if len(sides) > 1 and not working_form._same(sides) and not working_form._same(by_a_fraction):
            return
        found.append(f"{item.group(1)}={sides[-1]}")
    yield ";".join(found)


def _sizes_worked_out(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`d=|3·0+4·0-30|/√(3²+4²)=6` as `d=6`."""
    said = re.fullmatch(r"((?:[a-z]=)?)(.*\|[^|]*\d[^|]*\|.*)", answer)
    if said is None or len(said.group(2).split("=")) < 2:
        return

    def size(match: re.Match[str]) -> str:
        worth = formula_form.angle_value(match.group(1))
        return "?" if worth is None else f"({abs(worth):.12g})"

    sides = [re.sub(r"\|([^|]+)\|", size, side) for side in said.group(2).split("=")]
    if "|" not in "".join(sides) and not sides[-1].startswith("(") and working_form._same(sides):
        yield said.group(1) + sides[-1]


def _eccentricity(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"(?:e=)?c[/:]a=(.+)", answer)
    if said is not None and "exzentrizität" in written_form.question(prompts[0]) and working_form._same(sides := said.group(1).split("=")):
        yield f"e={sides[-1]}"


_PLACE = r"-?(?:\d+(?:\.\d+)?)? ?π?(?:/\d+)?°?"


def _place_then_value(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x=2;f(2)=-3` and `2x-4=0;x=2;y=-3` as the value of the function at this place."""
    steps = [step.strip() for step in re.split(r";|, | ?(?:→|⇒) ?", solution_form._TYPED_ARROW.sub(" ⇒ ", answer))]
    if not 2 <= len(steps) <= 8 or not solution_form._GREATEST.search(written_form.question(prompts[0])):
        return
    *equations, solution, value = steps
    solved = re.fullmatch(rf"x=({_PLACE})", solution)
    said = re.fullmatch(r"(?:[fy]\(([^()]+)\)|y)=(.+)", value)
    if solved is None or said is None or said.group(1) not in {None, solved.group(1)}:
        return
    if all(
        "x" in step and not step.startswith("x=") and solution_form.holds(step, "x", solved.group(1))
        and not solution_form.holds(step, "x", f"{solved.group(1)}+0.37")
        for step in equations
    ):
        yield f"y({solved.group(1)})={said.group(2)}"


_PI_SQUARED_IS_TEN = re.compile(r"\\pi\s*\^\s*\{?2\}?\s*=\s*10(?![\d.,]*\d)")


def _product_of_roots(answer: str, prompts: list[str]) -> Iterator[str]:
    """`T=2·√10·√(1/10)=2 s`, and `T=2π·√(1/10)=2 s` with the prompt's `π`."""
    said = re.fullmatch(r"((?:[a-z]=)?)([^a-z=]*√[^=]*=.+)", re.sub(r"(?<![a-z])pi(?![a-z])", "π", answer))
    if said is None:
        return
    *sides, last = said.group(2).split("=")
    result = _RESULT.fullmatch(last)
    if result is None or len(re.findall("√", sides[0])) < 2 and "π" not in sides[0]:
        return
    if "π" in "".join(sides):
        if not _PI_SQUARED_IS_TEN.search(prompts[0]):
            return
        sides = [re.sub(r"(?<=[\d)]) ?·? ?π ?·?|π ?·?", lambda _pi: "·√(10)·", side).strip("·") for side in sides]
    sides = [side.replace(")√", ")·√") for side in sides]
    if worded_form.value_of(result.group(1)) is not None and working_form._same([*sides, result.group(1)]):
        yield said.group(1) + last


def _written_otherwise(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`80·30%` as `80·30/100`, and the result `10^-3` as `1·10^-3`."""
    turned = re.sub(r"(?<![\d.·:/^%])(\d+(?:\.\d+)?)·(\d+(?:\.\d+)?)%(?![·:/^])", r"\1·\2/100", answer)
    turned = re.sub(r"(?<==)(?=10\^-?\d)", "1·", turned)
    if turned != answer and "=" in answer:
        yield turned


def _solved_and_on(answer: str, prompts: list[str]) -> Iterator[str]:
    """`9x=180;x=20;4x=80;180-80=100`: on from the pupil's own unknown in more than one step."""
    steps = [step.strip() for step in re.split(r";|, | ?(?:→|⇒) ?", solution_form._TYPED_ARROW.sub(" ⇒ ", answer))]
    at = next((place for place, step in enumerate(steps) if re.fullmatch(rf"[a-z]={_NUMBER}", step)), 0)
    if not 1 <= at <= len(steps) - 3 or len(steps) > 8:
        return
    letter, _, value = steps[at].partition("=")
    if any(re.search(rf"(?<![A-Za-z\\]){letter}(?![A-Za-z])", formula, re.IGNORECASE) for formula in re.findall(r"\$([^$]+)\$", prompts[0])):
        return

    def of_the_letter(step: str) -> bool:
        return set(re.findall(r"[a-z]", step)) == {letter} and solution_form.holds(step, letter, value) and not all(
            solution_form.holds(step, letter, f"{value}{by}") for by in ("+1", "-1")
        )

    if not all(of_the_letter(equation) for equation in steps[:at]):
        return
    known = [value]
    for step in steps[at + 1 :]:
        if not (of_the_letter(step) or any(solution_form._uses(one, step) for one in known) and working_form._same(step.split("="))):
            return
        known.append(step.rpartition("=")[2])
    *_others, last = steps
    if re.fullmatch(_NUMBER, known[-1]) and not re.search("[a-z]", last) and solution_form._uses(known[-2], last):
        yield known[-1]


_PART = re.compile(r"(\d{1,3})/([1-9]\d{0,2})=(\d+(?:\.\d+)?)")


def _parts_to_the_whole(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`3/8=9;1/8=3;8/8=24;24:2·3=36`: parts of one whole, the whole, and on from it."""
    steps = [step.strip() for step in re.split(r";|, | ?(?:→|⇒) ?", answer)]
    whole = None
    for at, step in enumerate(steps[:8]):
        part = _PART.fullmatch(step)
        if part is None or part.group(1) == "0":
            return
        size = worded_form.number(part.group(3)) / worded_form.number(f"{part.group(1)}/{part.group(2)}")
        if whole not in {None, size}:
            return
        whole = size
        if part.group(1) != part.group(2):
            continue
        known, rest = part.group(3), steps[at + 1 :]
        for later in rest:
            if later.count("=") < 1 or not solution_form._uses(known, later) or not working_form._same(later.split("=")):
                return
            known = later.rpartition("=")[2]
        if at and len(rest) <= 4:
            yield known
        return


def _powers_step_by_step(answer: str, _prompts: list[str]) -> Iterator[str]:
    steps = [step.strip() for step in re.split(r";|, | ?(?:→|⇒) ?", answer)]
    if not 2 <= len(steps) <= 6 or "10^" not in answer:
        return
    known = None
    for step in steps:
        *sides, last = step.split("=")
        result = re.fullmatch(r"([\d.·^-]+)((?: [^\W\d_]\S*)?)", last)
        worth = [working_form._powers_of_ten(side) for side in (*sides, result.group(1))] if result is not None and sides else [None]
        if None in worth or len(set(worth)) != 1 or known is not None and not re.match(rf"{re.escape(known)}(?![\d.])|.*·{re.escape(known)}$", sides[0]):
            return
        known, unit = result.group(1), result.group(2)  # type: ignore[union-attr]
    yield f"{known}{unit}"


_RULES = (
    _written_otherwise, _solved_and_on, _parts_to_the_whole, _powers_step_by_step,
    _made_simpler_first, _unknown_first, _some_worked_out, _sizes_worked_out, _eccentricity, _place_then_value, _product_of_roots,
)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

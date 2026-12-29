"""Right working that ends in the asked value, in the ways the explanations write it (stoa-backend#772).

- **a result in scientific notation**: `2·10^-6·40=8·10^-5`;
- **roots in a calculation**: `(1/2)²+(√3/2)²=1`;
- **a binary number**: `1101=8+4+1=13`;
- **a probability worked out**: `P(A)=1-1/5=4/5`;
- **percentages step by step**: `40%=20; 10%=5; 100%=50`, `10%=20` of 200;
- **the value of a sine first**: `sin(30°)=0.5; 0.4·0.5·0.5=0.1`;
- **an inequality solved**: `0.15x≥3; x≥20`;
- **a calculation with `i`**: `(2-i)²=4-4i+i²=3-4i`, `2i/2=i`;
- **the size of a vector**: `|a-b|=√25=5`; **`2*pi`** as `2π`;
- **an angle called `x`**: `x=90-65=25` for `$\\angle P$`.

Every side and every step has to be true. What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from fractions import Fraction
import math
import re

from stoa.services import formula_form, solution_form, worded_form, written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?(?:/[1-9]\d*)?"


def _same(sides: list[str]) -> bool:
    """Whether some calculations of plain numbers, roots and functions all come to the same."""
    exact = [worded_form.value_of(side) for side in sides]
    if None not in exact:
        return len(set(exact)) == 1
    worth = [formula_form.angle_value(side) for side in sides]
    return None not in worth and all(abs(value - worth[0]) < 1e-9 * max(1, abs(worth[0])) for value in worth)


_SCIENTIFIC = re.compile(r"-?\d+(?:\.\d+)?·10\^\(?-?\d+\)?")


def _powers_of_ten(side: str) -> Fraction | None:
    """What a product of numbers and powers of ten comes to, `6·10^23·3.2·10^-11`."""
    factors = [re.fullmatch(r"(10\^\(?(-?\d{1,3})\)?)|\d+(?:\.\d+)?", factor.strip()) for factor in side.split("·")]
    if not all(factors):
        return None
    return math.prod(
        (Fraction(10) ** int(factor.group(2)) if factor.group(2) else Fraction(factor.group(0)) for factor in factors if factor),
        start=Fraction(1),
    )


def _scientific_result(answer: str, _prompts: list[str]) -> Iterator[str]:
    *calculation, last = [side.strip() for side in answer.split("=")]
    result = re.match(_SCIENTIFIC, last)
    if not calculation or result is None or not re.fullmatch(r"(?: ?[^\W\d_]\S*)?", last[result.end() :]):
        return
    for worth in (worded_form.value_of, _powers_of_ten):
        exact = [worth(side) for side in (*calculation, result.group(0))]
        if None not in exact and len(set(exact)) == 1:
            yield last
            return


def _times_pi(answer: str, _prompts: list[str]) -> Iterator[str]:
    if (said := re.sub(r"(?<=[\d)]) ?· ?pi(?![a-z])", "π", answer)) != answer:
        yield said  # `2*pi`


_SIZE_WORKED_OUT = re.compile(r"(\|[^|=]+\|)=(.+)=([^=]+)")


def _size_worked_out(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`|a-b|=√25=5` as `|a-b|=5`."""
    said = _SIZE_WORKED_OUT.fullmatch(answer)
    if said is not None and _same([*said.group(2).split("="), said.group(3)]):
        yield f"{said.group(1)}={said.group(3)}"


def _with_roots(answer: str, _prompts: list[str]) -> Iterator[str]:
    *calculation, last = answer.split("=")
    if "√" in answer and calculation and re.fullmatch(_NUMBER, last) and re.search(r"\d\)?(?:\^2)? ?[+\-·]", calculation[0]) and (
        _same([*calculation, last])
    ):
        yield last


_BINARY = re.compile(r"\(?([01]{2,})\)?(?:_?\(?2\)?|_2)?=(.+)")


def _binary(answer: str, prompts: list[str]) -> Iterator[str]:
    said, question = _BINARY.fullmatch(answer), prompts[0]
    if said is None or "inärzahl" not in question or "Zehnersystem" not in question:
        return
    given = re.findall(r"\b[01]{2,}\b", question)
    # `1101_2` ends in the 2 of its system.
    number = said.group(1)
    if len(given) == 1 and number == given[0] and _same([str(int(number, 2)), *said.group(2).split("=")]):
        yield str(int(number, 2))


_CHANCE = re.compile(r"(p\([a-z]\))=([^=]+)=([^=]+)")


def _chance_worked_out(answer: str, _prompts: list[str]) -> Iterator[str]:
    said = _CHANCE.fullmatch(answer)
    if said is not None and _same([said.group(2), said.group(3)]):
        yield f"{said.group(1)}={said.group(3)}"


_PERCENT_IS = re.compile(r"(\d+(?:\.\d+)?) ?%=(\d+(?:\.\d+)?)((?: [^\W\d_]+\.?|°)?)")


def _of_the_given_whole(ratio: Fraction | None, prompt: str) -> str | None:
    """The one percentage of a prompt, where 100 % at this ratio is a number it gives, or the
    360° of a pie chart."""
    asked = set(re.findall(r"(\d+(?:\.\d+)?)(?:\s|\\,)*\\?%", prompt))
    if ratio is None or len(asked) != 1:
        return None
    rest = re.sub(r"\d+(?:\.\d+)?(?:\s|\\,)*\\?%", " ", prompt)
    wholes = {Fraction(re.sub(r"[ '’]", "", number)) for number in re.findall(r"\d+(?:[ '’]\d{3})*(?:\.\d+)?", rest)}
    if re.search(r"kreisdiagramm[\s\S]*winkel", prompt.lower()):
        wholes.add(Fraction(360))
    return asked.pop() if ratio * 100 in wholes else None


def _percent_by_percent(answer: str, prompts: list[str]) -> Iterator[str]:
    """Back to the whole from the part the prompt gives, `40 % sind 20`, or on to the part it asks
    for, `10%=20` of 200. A calculation may go on from there: `10%=36;36·4=144`."""
    parts = [part.strip() for part in re.split(r";|, |→|⇒", answer)]
    steps = [step for step in map(_PERCENT_IS.fullmatch, parts) if step]
    if not steps or len(parts) > 6 or any(_PERCENT_IS.fullmatch(part) is None for part in parts[: len(steps)]):
        return
    ratios = {worded_form.value_of(f"{step.group(2)}/{step.group(1)}") for step in steps}
    if len(ratios) != 1:
        return
    ratio = ratios.pop()
    given = re.search(r"(\d+(?:\.\d+)?) ?\\?%([^?]*?)\bsind (?:genau )?(\d+(?:\.\d+)?)\b", prompts[0])
    back = given is not None and ratio == worded_form.value_of(f"{given.group(3)}/{given.group(1)}")
    wanted = "100" if back else _of_the_given_whole(ratio, prompts[0])
    last, rest = steps[-1], parts[len(steps) :]
    if wanted is None:
        return
    if not rest and last.group(1) == wanted:
        yield last.group(2) + last.group(3)
    elif rest and "%" not in "".join(rest) and re.match(rf"(?:\d+·)?{re.escape(last.group(2))}(?![\d.])[^=]", rest[0]):
        yield ";".join(rest)


_FUNCTION_FIRST = re.compile(rf"((?:sin|cos|tan) ?(?:\([^()=;]+\)|\d+°))=({_NUMBER})(?:; ?|, )([^;]+=[^;]+)")


def _function_first(answer: str, _prompts: list[str]) -> Iterator[str]:
    said = _FUNCTION_FIRST.fullmatch(answer.replace("pi", "π"))
    if said is None:
        return
    function, value, rest = said.groups()
    if _same([function, value]) and re.search(rf"(?<![\d.]){re.escape(value)}(?![\d.])", rest.partition("=")[0]):
        yield rest


_AT_LEAST = re.compile(r"(.+)(?:; ?|, | ?⇒ ?)(([a-z])(≥|≤|>=|<=)(\d+(?:\.\d+)?)(?: [^\W\d_]+)?)")


def _inequality_solved(answer: str, _prompts: list[str]) -> Iterator[str]:
    """The last line of an inequality, where the ones before it have the very same solutions."""
    said = _AT_LEAST.fullmatch(answer)
    if said is None:
        return
    before, last, letter, sign, bound = said.groups()
    beyond, short = ("+1", "-1") if sign in {"≥", ">="} else ("-1", "+1")
    steps = [step.strip().replace(">=", "≥").replace("<=", "≤") for step in before.split(";")]
    if len(steps) <= 6 and all(
        re.search(r"[≥≤]", step) and set(re.findall(r"[a-z]", step)) == {letter}
        and solution_form.holds(step, letter, bound)
        and solution_form.holds(step, letter, bound + beyond)
        and not solution_form.holds(step, letter, bound + short)
        for step in steps
    ):
        yield last


_ASKS_ANGLE_AT = re.compile(r"\$\\angle\s*[A-Z]'?\$")


def _angle_as_x(answer: str, prompts: list[str]) -> Iterator[str]:
    question = written_form.question(prompts[0])
    asked = [formula for formula in re.findall(r"\$[^$]+\$", prompts[0]) if formula.lower() in question]
    if (
        answer.startswith("x=")
        and ";" not in answer
        and len(asked) == 1
        and _ASKS_ANGLE_AT.fullmatch(asked[0])
        and not re.search(r"\$[^$]*(?<![A-Za-z\\])x(?![A-Za-z])[^$]*\$", prompts[0])
    ):
        yield answer[2:]


_COMPLEX = re.compile(r"[\d.i+\-·/:()^]+")
_COMPLEX_PART = re.compile(r"\d+(?:\.\d+)?|[i+\-·/:()^]")


def _complex_value(text: str) -> complex | None:
    """What a calculation with `i` comes to: numbers, `i`, `+ - · /`, brackets and small powers."""
    said = text.replace(" ", "")
    if not _COMPLEX.fullmatch(said) or len(said) > 60:
        return None
    parts = _COMPLEX_PART.findall(said)
    if "".join(parts) != said:
        return None
    at = 0

    def ahead() -> str:
        return parts[at] if at < len(parts) else ""

    def factor() -> complex:
        nonlocal at
        part = ahead()
        at += 1
        if part == "(":
            value = total()
            if ahead() != ")":
                raise ValueError(text)
            at += 1
        elif part == "i":
            value = 1j
        else:
            value = complex(float(part))  # an operator is no number: ValueError
        if ahead() == "^":
            power = parts[at + 1] if at + 1 < len(parts) else ""
            if power not in {"2", "3", "4"}:
                raise ValueError(text)
            at += 2
            product = value
            for _ in range(int(power) - 1):
                product *= value
            value = product
        return value

    def product() -> complex:
        nonlocal at
        value = factor()
        while ahead() and ahead() not in "+-)":
            if ahead() in ("/", ":"):
                at += 1
                value /= factor()
                if ahead() not in ("", "+", "-", ")", "·", "/", ":"):
                    raise ValueError(text)  # `1/2i` may be meant either way
                continue
            if ahead() == "·":
                at += 1
            value *= factor()
        return value

    def total() -> complex:
        nonlocal at
        value: complex = 0
        sign = 1
        if ahead() in ("+", "-"):
            sign = -1 if ahead() == "-" else 1
            at += 1
        value = sign * product()
        while ahead() in ("+", "-"):
            sign = -1 if ahead() == "-" else 1
            at += 1
            value += sign * product()
        return value

    try:
        value = total()
    except (ValueError, ArithmeticError):
        return None
    return value if at == len(parts) else None


def _with_i(answer: str, prompts: list[str]) -> Iterator[str]:
    """`(2-i)²=4-4i+i²=3-4i`, where the prompt gives an expression with `i`."""
    if "i" not in answer or re.search(r"\$[^$]*(?<![a-zA-Z\\])i(?![a-zA-Z])[^$]*\$", prompts[0]) is None:
        return
    last = ""
    for step in re.split(r";|, |→|⇒", answer):  # `(1+i)²=2i; 2i/2=i`
        *calculation, last = [side.strip() for side in step.split("=")]
        if not calculation or not re.search(r"[\di)] ?[+\-·/:(^]", calculation[-1]):
            return
        values = [_complex_value(side) for side in (*calculation, last)]
        if None in values or any(abs(value - values[0]) >= 1e-9 for value in values):  # type: ignore[operator]
            return
    yield last


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What normalized working comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in (_times_pi, _size_worked_out, _scientific_result, _with_roots, _binary, _chance_worked_out, _percent_by_percent, _function_first,
                 _inequality_solved, _angle_as_x, _with_i):
        yield from rule(answer, asked)

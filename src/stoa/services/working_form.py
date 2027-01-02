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
- **a division in scientific notation**: `(4.8·10^-17)/(1.6·10^-19)=300`; `v²=4·10^10; v=2·10^5`;
- **a product with a function**: `10 sin 30°=5`; **a power with a fraction above**: `(2³)^(2/3)=2²=4`;
- **two values, each worked out**: `BF=10+3=13; EC=10-3=7`;
- **parts of a whole**: `1/3=16; 2/3=32` of 48, `9=10%; 36=40%` of 90;
- **the form first**: `(-3)^4; n=4`, `-7.2·10^8; 0.8`;
- **an angle called `x`**: `x=90-65=25` for `$\\angle P$`.

Every side and every step has to be true. What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

import ast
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


def _plain_or_powers(side: str) -> Fraction | None:
    """The value of a product of powers of ten, or of one such product by another."""
    above, by, below = side.replace(":", "/").partition("/")
    parts = [part.strip() for part in ((above, below) if by else (above,))]
    if any("(" in part[1:-1].replace("^(", "^") for part in parts):
        return None
    if by and not below.strip().startswith("("):
        parts[1] = f"({parts[1]})" if "·" not in parts[1] else ""  # `4/2·10^3` is no quotient of the two
    worth = [_powers_of_ten(re.sub(r"^\((.*)\)$", r"\1", part)) for part in parts]
    if None in worth or by and not worth[1]:
        return None
    return worth[0] / worth[1] if by else worth[0]  # type: ignore[operator]


def _scientific_quotient(answer: str, _prompts: list[str]) -> Iterator[str]:
    root = re.fullmatch(rf"([a-z])\^2=({_SCIENTIFIC.pattern})(?:;|, | ?⇒ ?)(\1=({_SCIENTIFIC.pattern}|\d+(?:\.\d+)?).*)", answer)
    if root is not None:
        square, value = _powers_of_ten(root.group(2)), _powers_of_ten(root.group(4))
        if square is not None and value is not None and value * value == square:
            yield root.group(3)
        return
    *calculation, last = [side.strip() for side in answer.split("=")]
    result = re.fullmatch(r"(\d+(?:\.\d+)?)((?: ?[^\W\d_]\S*)?)", last)
    if not calculation or len(calculation) > 4 or result is None or "10^" not in calculation[0] or not re.search("[/:]", calculation[0]):
        return
    worth = [_plain_or_powers(side) for side in (*calculation, result.group(1))]
    if None not in worth and len(set(worth)) == 1:
        yield last


def _times_a_function(answer: str, _prompts: list[str]) -> Iterator[str]:
    said = re.sub(r"(?<=\d) ?(?=(?:sin|cos|tan) ?[(\d])", "·", answer)
    if said != answer:
        yield said


def _power_value(text: str) -> float | None:
    """The value of a calculation with fractions above, and cube roots."""

    def of(node: ast.expr) -> float:
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            base, power = of(node.left), of(node.right)
            if not 0 < base < 1e6 or abs(power) > 12:
                raise ValueError(text)
            return base**power
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            return of(node.left) * of(node.right)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            return of(node.left) / of(node.right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -of(node.operand)
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float):
            return float(node.value)
        raise ValueError(text)

    plain = re.sub(r"∛(?:\((\d+)\)|(\d+))", r"(\1\2**(1/3))", text).replace("^", "**").replace("·", "*").replace(":", "/")
    try:
        return of(ast.parse(plain.strip(), mode="eval").body)
    except (SyntaxError, ValueError, ArithmeticError, RecursionError):
        return None


def _fraction_above(answer: str, prompts: list[str]) -> Iterator[str]:
    """`∛8=2;2^2=4` and `(2^3)^(2/3)=2^2=4`, where the prompt has a power with a fraction above."""
    if not re.search(r"\^\{?-?\\frac", prompts[0]) or not re.search(r"[∛^]", answer):
        return
    steps = [[side.strip() for side in step.split("=")] for step in answer.split(";")]
    if len(steps) > 5 or any(not 2 <= len(sides) <= 6 for sides in steps):
        return
    for sides in steps:
        worth = [_power_value(side) for side in sides]
        if None in worth or any(abs(value - worth[0]) > 1e-9 * max(1, abs(value)) for value in worth):  # type: ignore[operator]
            return
    if re.fullmatch(_NUMBER, steps[-1][-1]):
        yield steps[-1][-1]


_NAMED_CALCULATION = re.compile(r"([^\W\d_][^\W\d]?(?:_?\d)?'?)=([^=]*\d ?[+\-·:/] ?[^=]*)=([^=]+)")


def _each_worked_out(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`BF=10+3=13;EC=10-3=7` as `BF=13;EC=7`."""
    items = [_NAMED_CALCULATION.fullmatch(item.strip()) for item in answer.split(";")]
    if len(items) < 2 or not all(items):
        return
    if all(item is not None and _same([item.group(2), item.group(3)]) for item in items):
        yield ";".join(f"{item.group(1)}={item.group(3)}" for item in items if item)


def _numbers_in(prompt: str) -> set[Fraction]:
    return {Fraction(re.sub(r"[ '’]", "", number)) for number in re.findall(r"\d+(?:[ '’]\d{3})*(?:\.\d+)?", prompt)}


_PART_IS = re.compile(r"(\d{1,4}/[1-9]\d{0,3})=(\d+(?:\.\d+)?)((?: [^\W\d_]+\.?)?)")
_IS_PERCENT = re.compile(r"(?:(\d+(?:\.\d+)?) ?%=(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)=(\d+(?:\.\d+)?) ?%)")


# A fraction that stands alone in the prompt: `$\frac{3}{4}$ der Fläche`, `3/4`, `einen Drittel`.
_FRACTION_GIVEN = re.compile(
    r"\$\\[dt]?frac\{?(\d{1,4})\}?\{?([1-9]\d{0,3})\}?\$|(?<![\d/.$])(\d{1,2})/([1-9]\d?)(?![\d/.$]| ?=)"
    r"|\b(?:(eine?n?|zwei|drei|vier|fünf) )?(hälfte|drittel|viertel|fünftel|sechstel|achtel|zehntel)\b",
    re.IGNORECASE,
)
_ABOVE = {"zwei": 2, "drei": 3, "vier": 4, "fünf": 5}
_BELOW = {"hälfte": 2, "drittel": 3, "viertel": 4, "fünftel": 5, "sechstel": 6, "achtel": 8, "zehntel": 10}
# Where a fraction is a number of its own, or the half of a game: no share of anything.
_NO_SHARE = re.compile(
    r"\bbruch\b|\berweiter|\bgleichnamig|nenner\b|\bzähler\b|brechzahl|wahrscheinlichkeit|\bganze zahlen\b|\bzahlen \$|\blücke\b"
    r"|\buhr ist viertel\b|\berdmasse\b|\b(?:ersten|zweiten|linken|rechten) hälfte\b|\bhälfte verkürzt\b|^(?:berechne|rechne:?) \$(?!\\frac\{\d+\}\{\d+\}\$ von)",
    re.IGNORECASE,
)


_SHARE_OF = re.compile(r"^Berechne \$\\frac\{\d+\}\{\d+\}\$ von \$?(\d+(?:\.\d+)?)\$?\.?\s*$")


_PERCENT_GIVEN = re.compile(r"(?<![\d.])(\d{1,2}) ?%")


def _shares_given(prompt: str) -> set[Fraction]:
    if _NO_SHARE.search(prompt):
        return set()
    return {
        Fraction(_ABOVE.get(many.lower(), 1), _BELOW[part.lower()]) if part else Fraction(int(a or c), int(b or d))
        for a, b, c, d, many, part in _FRACTION_GIVEN.findall(prompt)
    } | {Fraction(percent) / 100 for percent in _PERCENT_GIVEN.findall(prompt)}  # `1/4=20` of 80 for 25%


def _denominators(prompt: str) -> set[int]:
    """The denominators of the shares as the prompt writes them, `16` for `4/16`."""
    if _NO_SHARE.search(prompt):
        return set()
    return {_BELOW[part.lower()] if part else int(b or d) for _, b, _, d, _, part in _FRACTION_GIVEN.findall(prompt)}


def are_parts_of_one(shares: list[str], prompt: str, *, last_is_asked: bool = False) -> bool:
    """Whether `3/4=18` and `1/4=6` are parts of one whole, which the prompt gives, or a part of it:
    all have the denominator of a share in the prompt. `5850/234=100` is no part of 4.
    Where the last is the answer and the whole is not given, it is the whole or one before it is given."""
    fractions = _shares_given(prompt)
    parts = [share for share in map(_PART_IS.fullmatch, shares) if share]
    below = {int(share.group(1).partition("/")[2]) for share in parts}
    if len(parts) != len(shares) or len(below) != 1 or not below <= _denominators(prompt) | {share.denominator for share in fractions}:
        return False
    said = [worded_form.number(share.group(1)) for share in parts]
    if any(share == 0 or share > 1 and share not in fractions for share in said):
        return False  # `8/3` of something is asked for nowhere, `7/4` is
    wholes = {worded_form.number(share.group(2)) / worded_form.number(share.group(1)) for share in parts}
    if len(wholes) != 1:
        return False
    whole, plain = wholes.pop(), _numbers_in(_FRACTION_GIVEN.sub(" ", prompt))
    if (of := _SHARE_OF.search(prompt)) is not None:
        return whole == Fraction(of.group(1))  # `1/16=24` is no part of the 96 of `$\frac{4}{16}$ von 96`
    if whole in plain:
        return True
    if last_is_asked and said[-1] != 1:
        fractions &= set(said[:-1])
    if any(fraction * whole in plain for fraction in fractions):
        return True
    # From 1/6 to 5/6 of the tank it is 434 - 418 kg.
    return any(
        (more - less) * whole == most - least
        for more in fractions for less in fractions if more > less for most in plain for least in plain
    )


def _part_by_part(answer: str, prompts: list[str]) -> Iterator[str]:
    """`1/3=16;2/3=32` of the 48 the prompt gives, and `9=10%;36=40%` where the percentage of its 36
    is asked for: every part is of the same whole."""
    items = [item.strip() for item in re.split(r";|, |→|⇒", answer)]
    if len(items) > 6:
        return
    parts = [_PART_IS.fullmatch(item) for item in items]
    if all(parts):
        if are_parts_of_one(items, prompts[0], last_is_asked=True) and (last := parts[-1]) is not None:
            yield last.group(2) + last.group(3)
        return
    shares = [_IS_PERCENT.fullmatch(item) for item in items]
    if not all(shares) or re.search(r"\bwie viele? prozent\b", written_form.question(prompts[0])) is None:
        return
    pairs = [(Fraction(share.group(1) or share.group(4)), Fraction(share.group(2) or share.group(3))) for share in shares if share]
    if any(not percent for percent, _size in pairs):
        return
    ratios, given = {size / percent for percent, size in pairs}, _numbers_in(prompts[0])
    percent, size = pairs[-1]
    if len(ratios) == 1 and ratios.pop() * 100 in given and size in given and percent != 100:
        yield f"{shares[-1].group(1) or shares[-1].group(4)}%"  # type: ignore[union-attr]


_WRITES_AS_POWER = re.compile(r"\bSchreibe \$([^$]+)\$ als Potenz \$a\^\{?n\}?\$")
_WRITES_SCIENTIFIC = re.compile(r"\bSchreibe \$([^$]+)\$ in der Form \$a ?\\(?:times|cdot) ?10\^\{?n\}?\$")


def _form_first(answer: str, prompts: list[str]) -> Iterator[str]:
    """What follows the form the prompt wants first: `(-3)^4;n=4`, `-7.2·10^8;-7.2+8=0.8`."""
    form, _, rest = re.sub(r"^([^;,]+), ", r"\1;", answer).partition(";")
    if not rest:
        return
    power, scientific = _WRITES_AS_POWER.search(prompts[0]), _WRITES_SCIENTIFIC.search(prompts[0])
    if power is not None:
        factors = [re.sub(r"[()\s]", "", factor) for factor in re.split(r"\\times|\\cdot", power.group(1))]
        said = re.fullmatch(r"(\(-\d+\)|\d+)\^\(?(\d+)\)?", form)
        if said is not None and set(factors) == {said.group(1).strip("()")} and int(said.group(2)) == len(factors):
            yield rest.strip()
    elif scientific is not None and re.fullmatch(_SCIENTIFIC, form):
        given = re.sub(r"\\,|\s", "", scientific.group(1))
        size = abs(Fraction(form.partition("·")[0]))
        if re.fullmatch(r"-?\d+(?:\.\d+)?", given) and 1 <= size < 10 and (
            _powers_of_ten(form.lstrip("-")) == abs(Fraction(given)) and form.startswith("-") == given.startswith("-")
        ):
            yield rest.strip()


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What normalized working comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in (_times_pi, _size_worked_out, _scientific_result, _with_roots, _binary, _chance_worked_out, _percent_by_percent, _function_first,
                 _inequality_solved, _angle_as_x, _with_i, _scientific_quotient, _times_a_function, _fraction_above,
                 _each_worked_out, _part_by_part, _form_first):
        yield from rule(answer, asked)

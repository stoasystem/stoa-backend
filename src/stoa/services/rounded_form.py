"""A calculation whose result is rounded, where the exercise asks for that (#772, the twentieth sample).

`5·sin(60°)=4.3 m`, `4.33≈4.3` and `5·1.73:2=4.325≈4.3` are `4.3` where the prompt says to round to
one decimal: every side is worked out and has to round to the stated result. `4.2≈4.3` and
`5·1.73/2=4.325≈4.4` stay wrong. A number alone is rounded with `≈`, not with `=`. The result is
judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import math
import re

from stoa.services import formula_form, written_form

_LONGEST = 100
# Read with its capitals: `5 Runden`, `Eine Runde auf der Laufbahn` are laps.
_ASKS_ROUNDED = re.compile(
    r"\bgerundet\b|(?<!ohne )\brunden\b|\bauf 0[.,]0*1 genau\b|(?:^|[.?!:(]\s*)Runde (?:auf\b|(?:\S+ ){1,3}auf (?:Zehn|Hundert|Tausend)\w*er\b)"
)
_DECIMALS = re.compile(r"\bauf (eine|zwei|drei|vier|\d) (?:dezimal|nachkomma|stellen? nach|kommastelle)")
_WHOLE_TENS = re.compile(
    r"\bauf (?:ganze )?(zehner|hunderter|tausender) gerundet\b"
    r"|\brunde (?:\S+ ){1,3}auf (zehner|hunderter|tausender|zehntausender|hunderttausender)\b"
)
_COUNTS = {"eine": 1, "zwei": 2, "drei": 3, "vier": 4}
_TENS = {"zehner": 10, "hunderter": 100, "tausender": 1000, "zehntausender": 10_000, "hunderttausender": 100_000}

_NAME = re.compile(r"[^\W\d_](?:_?\w{1,3})?")
_NUMBER = re.compile(r"-?\d+(?:\.(\d+))?")
_RESULT = re.compile(r"(-?\d+(?:\.\d+)?)(?: ?([^\W\d_][^\d=≈]*|[%°Ω]))?")
_GIVEN_ROOT = re.compile(r"\\sqrt\s*\{?(\d+)\}?\s*(?:\\approx|≈|=)\s*(\d+[.,]\d+)")
_GIVEN_PI = re.compile(r"(?:\\pi|π)\s*(?:\\approx|≈|=)\s*(\d+[.,]\d+)")
_ROOT = re.compile(r"√(?:\((\d+(?:\.\d+)?)\)|(\d+(?:\.\d+)?))")


def _half_a_step(prompt: str, key: str) -> float | None:
    """Half of the last place asked for: 0.05 for one decimal."""
    text = written_form.low(prompt)
    if not _ASKS_ROUNDED.search(prompt) or re.search(r"\büberschlage\b|\bschätze\b.* runde ", text):
        return None
    tens = _WHOLE_TENS.search(text)
    if tens is not None:
        return _TENS[tens.group(1) or tens.group(2)] / 2
    exact = re.search(r"\bauf 0[.,](0*1) genau\b", text)
    if exact is not None:
        return 0.5 / 10 ** len(exact.group(1))
    decimals = _DECIMALS.search(text)
    if decimals is not None:
        said = decimals.group(1)
        return 0.5 / 10 ** (_COUNTS.get(said) or int(said))
    shown = _NUMBER.fullmatch(key.strip())
    return None if shown is None else 0.5 / 10 ** len(shown.group(1) or "")


def _to_be_rounded(prompt: str, result: float, half: float) -> set[float]:
    """The numbers a prompt says to round that come to the result: 846300 for 850000."""
    if half < 5:
        return set()
    numbers = {float(re.sub(r"\D", "", number)) for number in re.findall(r"\d+(?:[ '’\u00a0\u202f]\d{3})*", re.sub(r"\\,", " ", prompt))}
    return {number for number in numbers if number != result and abs(number - result) <= half}


def _values(side: str, prompt: str) -> list[float]:
    """What a calculation comes to, exactly and with the rounded values the prompt gives."""
    roots = {root: value.replace(",", ".") for root, value in _GIVEN_ROOT.findall(prompt)}
    pi = _GIVEN_PI.search(prompt)
    found = []
    for given in (False, True):
        text = _ROOT.sub(
            lambda root: "({})".format(
                (given and roots.get(root.group(1) or root.group(2)))
                or f"{math.sqrt(float(root.group(1) or root.group(2))):.12f}"
            ),
            side.replace("÷", ":"),
        )
        if given and pi is not None:
            text = re.sub(r"(?<=[\d)]) ?π", "·π", text).replace("π", f"({pi.group(1).replace(',', '.')})")
        text = re.sub(r"(?<=[\d)]) ?x ?(?=[\d(])", "·", text)
        text = re.sub(r"(?<=[\d)]) ?(?=π)|(?<=π) ?(?=[\d(])", "·", text)
        value = formula_form.angle_value(text)
        if value is not None and math.isfinite(value):
            found.append(value)
    return found


def readings(answer: str, prompts: Iterable[str], key: str) -> Iterator[str]:
    """The stated result of a normalized answer, if every side before it rounds to it. The first
    prompt is the German one, `key` the author's answer as it is stored."""
    prompt = next(iter(prompts), "")
    if len(answer) > _LONGEST or not re.search("[=≈]", answer):
        return
    half = _half_a_step(prompt, key)
    if half is None:
        return
    parts = re.split(r"([=≈])", answer)
    sides, signs = parts[::2], parts[1::2]
    name = ""
    if len(sides) > 2 and _NAME.fullmatch(sides[0]) and signs[0] == "=":
        name = f"{sides[0]}="
        sides, signs = sides[1:], signs[1:]
    stated = _RESULT.fullmatch(sides[-1])
    if stated is None:
        return
    result, unit = float(stated.group(1)), stated.group(2)
    given = _to_be_rounded(prompt, result, half)
    if given and _NUMBER.fullmatch(sides[0]) and float(sides[0]) not in given:
        return  # `12400≈12000` for 12345
    before: list[float] = []
    for at, side in enumerate(sides[:-1]):
        with_unit = _RESULT.fullmatch(side)
        # `4.33 m≈4.3 m`: the same unit, or none.
        plain = with_unit.group(1) if with_unit and with_unit.group(2) in {None, unit} else side
        number = _NUMBER.fullmatch(plain)
        values = _values(plain, prompt)
        if not any(abs(value - result) <= half + 1e-9 for value in values):
            return
        if number is not None:
            if signs[at] == "=" and float(plain) != result:
                return
            # What stands between is right to its own last place.
            if before and min(abs(value - float(plain)) for value in before) > 0.5 / 10 ** len(number.group(1) or "") + 1e-9:
                return
        before = before or values
    yield name + sides[-1]

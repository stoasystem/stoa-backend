"""The value of a function, and what else its author works out on the way (stoa-backend#772).

- **a function at a place**: `K(10)=650` and `A(2)=4·2=8`, where the author's own explanation has
  the very same name for the asked value. Another place (`A(3)`) or function (`K'(10)`) is none,
  and a value the prompt gives is not the asked one. `F` is not `f`: names are read as typed;
- **a definite integral** as `F(b)-F(a)`, with the limits of the asked integral or of the one the
  author works out, and the way as `s(7)` for the first seven seconds;
- **the size of a number**: `|-4|=4`, `A=|8-12|=4` for an area or a distance;
- **a temperature** in `°C` where the prompt has degrees Celsius and asks for degrees;
- **a binary number** before its value in base 10: `1011+110=10001=17`;
- **all of them**: `alle 5` where the question is how many of five.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import asked_form, formula_form, worded_form, written_form

_LONGEST = 160
_FORMULA = re.compile(r"\$([^$]+)\$")
_PLACE = r"\((-?(?:[\d.π/]+|ln\([\d.]+\)))\)"
_VALUE_AT = re.compile(rf"([A-Za-z]'*){_PLACE}")
_DIFFERENCE = re.compile(rf"([A-Za-z]'*){_PLACE}-\1{_PLACE}")
_INTEGRAL = re.compile(
    r"\\int_(?:\{([^{}]+)\}|(\w))\^(?:\{((?:[^{}]|\{[^{}]*\})+)\}|(\w))"
)


def _plain(formula: str) -> str:
    """A formula as it is typed, with its capitals and without its spaces."""
    text = re.sub(r"\\!|\\left|\\right|\\,|\s", "", formula)
    text = re.sub(r"\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", text)
    text = text.replace("\\pi", "π").replace("\\ln", "ln").replace("−", "-").replace("–", "-")
    text = re.sub(r"(?<![A-Za-z])pi(?![A-Za-z])", "π", re.sub(r"[’′´]", "'", text))
    text = re.sub(r"\bln(\d+(?:\.\d+)?)", r"ln(\1)", text)
    return re.sub(r"\((ln\([\d.]+\))\)", r"(\1)", text)


def _typed(answer: str) -> str:
    """A piece of an answer, whose comma between two digits is a decimal one."""
    return _plain(re.sub(r"(?<=\d),(?=\d)", ".", answer))


def _question(prompt: str) -> str:
    """The question with its capitals."""
    asking = [part for part in re.split(r"(?<=[.?!])\s+(?=[A-ZÄÖÜ(])", prompt) if "?" in part]
    return asking[-1] if asking else prompt


_ASKS_VALUE = re.compile(r"\b(?:[Ww]ie gross (?:ist|muss)|[Bb]erechne|[Bb]estimme|[Ww]as ist) \$([^$=]+)\$")
_ASKS_A_WAY = re.compile(r"\b[Ww]ie viele (?:Meter|Kilometer|m|km) (?:legt|fährt|geht|läuft)\b")
_IN_THE_FIRST = re.compile(r"\bin den (?:ersten )?(\d+) (?:Sekunden|Minuten|Stunden) zurück\b")


def _limits(formula: str) -> tuple[str, str] | None:
    found = _INTEGRAL.findall(formula)
    if len(found) != 1:
        return None
    low, low_one, high, high_one = found[0]
    return _plain(low or low_one), _plain(high or high_one)


def _names(keys: list[str], prompt: str, explanation: str) -> tuple[set[str], set[str]]:
    """What the asked value may be called, and what else the author says it is equal to."""
    question = _question(prompt)
    direct = [_plain(formula) for formula in _ASKS_VALUE.findall(question)]
    same: set[str] = set()
    limits: set[tuple[str, str]] = set()
    for formula in _FORMULA.findall(explanation):
        *sides, last = map(_plain, formula.split("="))
        if not sides or last.rstrip(".") not in keys:
            continue
        same |= {side for side in sides if _VALUE_AT.fullmatch(side) or _DIFFERENCE.fullmatch(side)}
        if (between := _limits(formula.split("=")[0])) is not None:
            limits.add(between)
    given = {_plain(formula).partition("=")[0] for formula in _FORMULA.findall(prompt) if "=" in formula}
    asked = [formula for formula in direct if _VALUE_AT.fullmatch(formula)]
    if asked:
        if asked[-1][0] == "f" and "$F$ ist" in prompt and "tammfunktion von $f" in prompt:
            same.add(f"F'{asked[-1][1:]}")
        return {asked[-1]}, same
    if len(direct) == 1 and (between := _limits(_ASKS_VALUE.findall(question)[0])) is not None:
        limits = {between}
    names = same - given
    if len(limits) == 1 and not any("F" in formula for formula in _FORMULA.findall(prompt)):
        low, high = limits.copy().pop()
        names.add(f"F({high})-F({low})")
        if _ASKS_A_WAY.search(question) and low == "0":
            names |= {f"s({high})", f"s({high})-s(0)"}
    if _ASKS_A_WAY.search(question) and (time := _IN_THE_FIRST.search(question)) is not None:
        names |= {f"s({time.group(1)})", f"s({time.group(1)})-s(0)"}
    # `h=35` for `h(10)=35`, not `f=2` for a derivative or for the function itself.
    letters = {name[0] for name in names if _VALUE_AT.fullmatch(name) and "'" not in name} - set("fgF")
    return names | (letters - given), same


def without_name(submitted: str, keys: Iterable[str], prompt: str, explanation: str) -> list[str]:
    """`K(10)=1000-600+250=650` as `1000-600+250=650`. Read as typed, with its capitals."""
    if len(submitted) > _LONGEST or not re.match(r"\s*[A-Za-z]\s*['’′´(=]", submitted):
        return []
    first, *rest = submitted.split("=")
    names, same = _names([_typed(key) for key in keys], prompt, explanation)
    if _typed(first) not in names or not rest:
        return []
    while len(rest) > 1 and _typed(rest[0]) in same:
        rest = rest[1:]
    return ["=".join(rest).strip()]


def names_the_other_function(submitted: str, prompt: str) -> bool:
    """Whether `F(2)=1` is given for `$f(2)$`, where `$F$` is an antiderivative of `$f$`."""
    said = re.match(r"\s*([fF])\s*(['’′´]*)\s*(?:\([^=]*\)\s*)?=", submitted)
    asked = re.search(r"\$([fF])('*)\s*(?:\\!|\\left|\s)*\(", _question(prompt))
    return said is not None and asked is not None and "tammfunktion" in prompt and (
        said.group(1) != asked.group(1) and len(said.group(2)) == len(asked.group(2))
    )


# --- the size of a number ------------------------------------------------------------------------

_ASKS_SIZE = re.compile(r"fläche|\binhalt\b|\bbetrag\b|abstand|entfern|unterschied|differenz")
_SIZE = re.compile(r"(?:^|(?<==))\|([\d.+\-·*/() ]+)\|=(?=(-?\d+(?:\.\d+)?)(?![\d.]))")


def _size(answer: str, prompt: str) -> Iterator[str]:
    said = _SIZE.search(answer)
    if said is None or not _ASKS_SIZE.search(written_form.question(prompt)):
        return
    value = formula_form.angle_value(said.group(1))
    if value is not None and abs(abs(value) - float(said.group(2))) < 1e-9:
        yield answer[: said.start()] + answer[said.end() :]


# --- degrees Celsius -----------------------------------------------------------------------------

_CELSIUS = re.compile(r"((?:[^=]+=)?-?\d+(?:\.\d+)?) ?([^\d=]+)")


def _celsius(answer: str, prompt: str) -> Iterator[str]:
    said = _CELSIUS.fullmatch(answer)
    if (
        said is not None
        and re.search(r"grad celsius|°c\b", prompt, re.IGNORECASE)
        and re.search(r"\bwie viele grad\b", written_form.question(prompt))
        and asked_form.unit_written(said.group(2)) == "°c"
    ):
        yield f"{said.group(1)}°"


# --- binary numbers ------------------------------------------------------------------------------

_BINARY = re.compile(
    r"(?:([01]+)\+([01]+)=)?\(?([01]+)\)?(?:_?2)?(?:=| ?[;,] ?)(?:(?:also|so|donc|quindi|dunque) )?(\d+)"
)


def _binary(answer: str, prompt: str) -> Iterator[str]:
    said = _BINARY.fullmatch(answer)
    if said is None or "inärzahl" not in prompt or "ehnersystem" not in prompt:
        return
    first, second, binary, decimal = said.groups()
    given = sorted(re.findall(r"\b[01]{2,}\b", prompt))
    wanted = str(sum(int(number, 2) for number in given))
    # `10001_2` ends in the 2 of its system, not in a digit of the number.
    if str(int(binary, 2)) == decimal == wanted and (first is None or sorted((first, second)) == given):
        yield decimal


# --- all of them -----------------------------------------------------------------------------------

_ALL = re.compile(
    r"(?:alle|all(?: of the)?|(?:tou(?:te)?s )?les|tutt[ie] (?:e |ed )?(?:[ei] |gli |le )?) ?([^\W_]+)((?: [^\W\d_]+)*)"
)
_OF_A_RANGE = re.compile(r"\bwie viele der (?:\w+ )?zahlen von \$?(-?\d+)\$? bis \$?(-?\d+)\$?")
_OF_SO_MANY = re.compile(r"\bwie viele der (\w+) ")


def _all_of_them(answer: str, prompt: str) -> Iterator[str]:
    said, question = _ALL.fullmatch(answer), written_form.question(prompt)
    if said is None:
        return
    between, of = _OF_A_RANGE.search(question), _OF_SO_MANY.search(question)
    if between is not None:
        many = int(between.group(2)) - int(between.group(1)) + 1
    elif of is not None and (value := worded_form.whole_number(of.group(1))) is not None:
        many = value
    else:
        return
    number = said.group(1) if said.group(1).isdigit() else str(worded_form.whole_number(said.group(1)))
    if number == str(many):
        yield f"{number}{said.group(2)}"


def readings(answer: str, prompt: str) -> Iterator[str]:
    """What a normalized answer says without its working; `prompt` is the German one."""
    if len(answer) > _LONGEST:
        return
    for rule in (_size, _celsius, _binary, _all_of_them):
        yield from rule(answer, prompt)

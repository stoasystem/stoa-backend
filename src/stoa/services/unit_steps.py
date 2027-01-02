"""A value written in one unit and then in another (stoa-backend#772).

`U=10^-4 V=0.1 mV` is right, `U=10^-3 V=0.1 mV` and `U=10^5 kg=0.1 mV` are not: every value
with a unit in a chain of `=` has to be the same one. Units are read as typed, for `mW` is not
`MW`; one that is no unit as it stands (`KW`) is read in any case that makes it one.
"""

from __future__ import annotations

from collections.abc import Iterator
from fractions import Fraction
from functools import lru_cache
import math
import re

from stoa.services import asked_form, working_form, worded_form

_LONGEST = 120
# Powers of metre, kilogram, second, ampere and kelvin, and the size in them.
_Worth = tuple[tuple[int, ...], float]
_UNITS: dict[str, _Worth] = {
    "m": ((1, 0, 0, 0, 0), 1), "g": ((0, 1, 0, 0, 0), 1e-3), "s": ((0, 0, 1, 0, 0), 1), "A": ((0, 0, 0, 1, 0), 1),
    "K": ((0, 0, 0, 0, 1), 1), "N": ((1, 1, -2, 0, 0), 1), "J": ((2, 1, -2, 0, 0), 1), "W": ((2, 1, -3, 0, 0), 1),
    "V": ((2, 1, -3, -1, 0), 1), "Ω": ((2, 1, -3, -2, 0), 1), "C": ((0, 0, 1, 1, 0), 1), "F": ((-2, -1, 4, 2, 0), 1),
    "T": ((0, 1, -2, -1, 0), 1), "Wb": ((2, 1, -2, -1, 0), 1), "Pa": ((-1, 1, -2, 0, 0), 1), "Hz": ((0, 0, -1, 0, 0), 1),
    "eV": ((2, 1, -2, 0, 0), 1.602176634e-19), "l": ((3, 0, 0, 0, 0), 1e-3), "L": ((3, 0, 0, 0, 0), 1e-3),
}
_ALONE: dict[str, _Worth] = {
    "min": ((0, 0, 1, 0, 0), 60), "h": ((0, 0, 1, 0, 0), 3600), "d": ((0, 0, 1, 0, 0), 86400), "t": ((0, 1, 0, 0, 0), 1e3),
}
_PREFIXES = {"": 1.0, "p": 1e-12, "n": 1e-9, "μ": 1e-6, "m": 1e-3, "c": 1e-2, "d": 1e-1, "h": 1e2, "k": 1e3, "M": 1e6, "G": 1e9}
_SYMBOLS = {f"{prefix}{unit}": (dimension, size * by) for unit, (dimension, size) in _UNITS.items() for prefix, by in _PREFIXES.items()}
_SYMBOLS |= _ALONE | {f"{prefix}Wh": ((2, 1, -2, 0, 0), 3600 * _PREFIXES[prefix]) for prefix in ("", "k", "M", "G")}
_FOLDED: dict[str, list[str]] = {}
for _symbol in _SYMBOLS:
    _FOLDED.setdefault(_symbol.lower(), []).append(_symbol)
_SUPERSCRIPTS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
_FACTOR = re.compile(r"([^\W\d_]+)(?:\^?\(?(-?\d)\)?)?")


@lru_cache(maxsize=1024)
def _unit(text: str) -> tuple[_Worth, ...]:
    """What a unit may be, `km/h` too; empty where it is none."""
    found: list[_Worth] = [((0, 0, 0, 0, 0), 1.0)]
    for at, part in enumerate(re.split(r"/", text)):
        for factor in re.split(r"[·* ]", part.strip("() ")):
            said = _FACTOR.fullmatch(factor)
            if said is None:
                return ()
            symbol = said.group(1).replace("µ", "μ").replace("Ω", "Ω")
            named = asked_form.unit_written(symbol.lower()) or ""  # `Kilowatt`
            symbols = [symbol] if symbol in _SYMBOLS else _FOLDED.get(symbol.lower()) or _FOLDED.get(named.lower(), [])
            power = int(said.group(2) or 1) * (-1 if at else 1)
            found = [
                (tuple(one + other * power for one, other in zip(dimension, _SYMBOLS[each][0], strict=True)), size * _SYMBOLS[each][1] ** power)
                for dimension, size in found for each in symbols
            ]
            if not found or len(found) > 16:
                return ()
    return tuple(found)


_SIDE = re.compile(r"(-?[\d(][\d.·:/()+\-^ ]*?) ?([^\W\d_(].*)?")
_NAMED = re.compile(r"\s*(?:([^\W\d_](?:_?\{?\w{1,4}\}?)?'?)\s*=)?([^=]+=.+)")


def _typed(text: str) -> str:
    """A side with a point for the decimal comma, `·` for every times sign and `^` for a power."""
    text = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", lambda found: "^" + found.group(0).translate(_SUPERSCRIPTS), text)
    text = re.sub(r"(?<=\d),(?=\d)", ".", text.replace("−", "-").replace("’", "'").replace("'", ""))
    text = re.sub(r"(?<=\d)[eE]([+-]?\d{1,2})(?![\w.])", r"·10^\1", text).replace("^+", "^")  # `6e3`
    return re.sub(r"(?<=\d)\s*[×*xX⋅]\s*(?=\d)|\s*·\s*", "·", text).strip().rstrip(".")


def _as_float(worth: Fraction) -> float:
    try:
        return float(worth)
    except OverflowError:
        return math.inf  # `10^999`, as great as no value of an exercise


def _values(submitted: str) -> tuple[str, list[tuple[float, str]], str] | None:
    """The name, every value with its unit, and the last side as typed."""
    named = _NAMED.fullmatch(submitted) if len(submitted) <= _LONGEST else None
    if named is None or ";" in submitted:
        return None
    sides = [side.strip() for side in named.group(2).split("=")]
    values = []
    for side in sides:
        said = _SIDE.fullmatch(_typed(side))
        if said is None:
            continue
        number = said.group(1).strip()
        worth = working_form._powers_of_ten(number.lstrip("-"))
        if worth is not None and number.startswith("-"):
            worth = -worth
        if worth is None:
            worth = worded_form.value_of(number)
        if worth is not None:
            values.append((_as_float(worth), said.group(2) or ""))
    return (named.group(1) or "", values, sides[-1]) if values and _SIDE.fullmatch(_typed(sides[-1])) else None


def _agree(submitted: str, prompt: str) -> bool | None:
    """Whether every value with its unit in a chain is the last one; none where there is nothing to
    compare."""
    read = _values(submitted)
    if read is None or len(read[1]) < 2:
        return None
    *before, (last, unit) = read[1]
    wanted = asked_form.asked_units(prompt)
    if not unit and len(wanted) == 1:
        unit = next(iter(wanted))  # `U=10^-4 V=0.1` in mV
    ends = _unit(unit) if unit else ()
    if not ends:
        return None
    compared = False
    for value, written in before:
        units = _unit(written) if written else ()
        if not units:
            continue  # a formula, `20 f`, or a calculation in the unit of the result
        if any(
            dimension == other and abs(value * size - last * by) <= 0.01 * abs(last * by)
            for dimension, size in units for other, by in ends
        ):
            compared = compared or written != unit
            continue
        same_kind = any(dimension == other for dimension, _size in units for other, _by in ends)
        # `G=10 m=50 N` is ten times the mass: a letter after a plain number may be a quantity.
        if same_kind and not _is_a_letter_of(written, prompt) or len(written) > 1 or _powers(submitted):
            return False
        return None
    return True if compared else None


def _powers(submitted: str) -> bool:
    return re.search(r"10(?:\^|[⁰¹²³⁴⁵⁶⁷⁸⁹⁻])", submitted) is not None


def _is_a_letter_of(written: str, prompt: str) -> bool:
    return len(written) == 1 and re.search(rf"\$[^$]*(?<![A-Za-z\\]){re.escape(written)}(?![A-Za-z])[^$]*\$", prompt) is not None


def is_converted_wrongly(submitted: str, prompt: str) -> bool:
    """`P=6·10^3 W=60000 W`, `U=10^5 kg=0.1 mV`."""
    return _agree(submitted, prompt) is False and (_values(submitted) or ("",))[0] != ""


def readings(submitted: str, prompt: str) -> Iterator[str]:
    """`U=0.1 mV` of `U=0.0001 V=0.1 mV`."""
    if _agree(submitted, prompt) and (read := _values(submitted)) is not None:
        yield f"{read[0]}={read[2]}" if read[0] else read[2]



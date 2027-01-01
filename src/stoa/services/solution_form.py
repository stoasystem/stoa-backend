"""Right answers written with the way to them or the prompt's own words (#772, the eighteenth sample).

`readings` gives what a normalized answer says without what stands around the result:

- **steps**: `24+7=31;31-10=21` is `21`, `3x=21 => x=7` is `x=7`, if every step is right;
- **the condition the prompt gives**: `y=21 für x=10`, `y(10)=21`, `-5 für x=5`; not another one;
- **the prompt's own names**: the unknown the author lists before a calculation (`x=28:4=7`),
  a side of the rhombus or square (`AB=7`), the point a quantity belongs to (`v_B`), the size
  of a vector without a name (`|v|=5`), the change of a letter (`Δy=3`) and the coordinate of
  a vector (`v_y=-3`), the greatest common divisor in every language (`GCF=4`);
- **for each**: `7 Kinder pro Gruppe`, `11.50 Fr. pro Kind`, where the question asks for one;
- **the value of a function** at its greatest or smallest one (`f(0)=0`), and **a term made
  simpler** before its value (`x-1=4` for `$x=5$`), both worked out;
- **the letters of a school book**: `F_x` for a horizontal component, `a_z`, `a_n`, `a_c` for a centripetal acceleration, `i` for
  the distance of two fringes, `s(3)=120` for `$s=40t$` after 3 hours, `a+b=(1;1)`;
- **an exact value** written another way: `√(2-√3)/2` for `(√6-√2)/4`;
- **what is rounded** before the result (`3.84≈3.8`), a decimal before its fraction
  (`-0.25=-1/4`), a part `des Kreises`, a weight `42 kg schwer`;
- **the prompt's own words** once more: `34 Blätter Papier`, `50 Schüler` for the size of a sample,
  `10% jedes Mal`, `8%=0.08`, `2+3=5` for the other part of 5; and one name for both values (`AC=14;AC=6`).

What a reading leaves is judged like any other answer. `is_another` finds what is not the answer
though its number is: `3.050` for three significant figures, `a=(1;1)` where `$a+b$` is asked,
`A=30%` for class B, `13 Stunden` for a time of day; `is_on_the_other_axis` finds `x=2` for `y=2`.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from fractions import Fraction
import math
import re

from stoa.services import asked_form, formula_form, worded_form, written_form

_LONGEST = 160
_MOST_STEPS = 10
_NUMBER = r"-?\d+(?:\.\d+)?"


def _low(prompt: str) -> str:
    return re.sub(r"[{}]", "", written_form.low(prompt)).replace(" = ", "=")


def _question(prompt: str) -> str:
    return re.sub(r"[{}]", "", written_form.question(prompt)).replace(" = ", "=")


# `3x=21 => x=7`, `3x=21 -> x=7`: the arrow as a keyboard has it.
_TYPED_ARROW = re.compile(r" ?(?<![<>=\-])(?:={1,2}|-{1,2})> ?")


# --- steps ------------------------------------------------------------------------------------------

_NEXT_STEP = re.compile(
    r" ?(?:;|, |,(?=√)|→|⇒)(?: ?(?:also|dann|so|then|donc|puis|quindi|poi) )? ?"
    r"| (?:und|and|et|e|also|dann|so|then|donc|puis|quindi|poi) ?(?=[\d(√])"
)
_WORKS = re.compile(r"[\d)]\^\(?-?\d|√\(?\d|[\d)] ?[+\-·:/] ?[\d(]|[\d)%] ?[^\W\d_]* ?[+\-·:/] ?[\d(]")


# `25 x 4`: between two numbers an x is the times sign.
_TIMES_X = re.compile(r"(?<=[\d)]) ?x ?(?=[\d(])")
_DIVISION = re.compile(r"(\d+(?:\.\d+)?/\d+(?:\.\d+)?)=(\d+(?:\.\d+)?|\d+/[1-9]\d*)((?: [^\W\d_]+[23]?)?)")


def _result(calculation: str, prompts: list[str]) -> list[str]:
    """The result of a calculation that is right, `28/4=7` and `85.8/2=42.9` too."""
    division = _DIVISION.fullmatch(calculation)
    if division is not None:
        given, result, unit = division.groups()
        right = not given.endswith("/0") and worded_form.number(given) == worded_form.number(result)
        return [result + unit] if right else []
    # `8% von 120=9.6`: a percentage is part of a calculation only there.
    return list((worded_form if "%·" in calculation else written_form).calculated(calculation, prompts))


# `C(6,2)`, whose comma is a point once the answer is normalized.
_BINOMIAL = re.compile(r"(?<![a-z])c\((\d{1,2})[.,;] ?(\d{1,2})\)")


def _worked_binomial(said: re.Match[str]) -> str:
    return f"{math.comb(int(said.group(1)), int(said.group(2)))}·1"


def _steps(answer: str, prompts: list[str]) -> Iterator[str]:
    said = worded_form.part_of(_TIMES_X.sub("·", answer.replace("÷", ":")))  # `8% von 120=9.6;…`
    said = _BINOMIAL.sub(_worked_binomial, said)  # `C(6,2)=15;C(6,3)=20;15+20=35`
    # `180°-120°=60°;90°-60°=30°`: every number of an angle has its sign.
    degrees = "°" in said and not re.search(r"sin|cos|tan|'", said)
    if degrees:
        said = said.replace("°", "")
    steps = [step.strip() for step in _NEXT_STEP.split(said)]
    if not 2 <= len(steps) <= _MOST_STEPS:
        return
    results = []
    for step in steps:
        if not _WORKS.search(step.partition("=")[0]):
            return
        found = _result(step, prompts)
        if not found:
            # `31-10=21 karten`: the noun of the last step.
            plain = re.fullmatch(rf"([^=]+=(?:[^=]+=)*{_NUMBER}) ([^\W\d_]+)", step)
            if plain is None or step is not steps[-1] or not _result(plain.group(1), prompts):
                return
            found = [step.rpartition("=")[2]]
        results.append(found[0])
    yield f"{results[-1]}°" if degrees and answer.endswith("°") else results[-1]


_BETWEEN_STEPS = re.compile(
    r"\s*(?:;|,\s|→|⇒|[=-]>|\n)\s*(?:(?:dann|also|then|so|donc|puis|quindi|poi)\s+)?"
    r"|\s+(?:und|and|et|e|dann|also|then|so|donc|puis|quindi|poi)\s+"
)
_NAMES_FIRST = re.compile(r"(?!(?:sin|cos|tan)\b)[^\W\d_][^=;]*=|[|∠][^=;]+=")
_DERIVATIVE = re.compile(r"f'\(x\)=(.+)")
_PI_TYPED = re.compile(r"(?<![a-z])pi(?![a-z])")


def _is_the_derivative(term: str, prompt: str) -> bool:
    """Whether a term is the derivative of the prompt's `f(x)`, by its slope at some places."""
    function = re.search(r"\$\s*f\s*\(x\)\s*=([^$=]+)\$", prompt)
    if function is None:
        return False
    near = 1e-4
    for place in (0.5, 1, 2):
        before, after = (_worth(_plain(function.group(1)), "x", f"{place + by:.4f}") for by in (-near, near))
        slope = _worth(term, "x", str(place))
        if before is None or after is None or slope is None or abs((after - before) / (2 * near) - slope) > 1e-4 * max(1, abs(slope)):
            return False
    return True


def _is_right_with_pi(step: str) -> bool:
    """`4π/12π=1/3` and `4π·5:2=10π`: every side comes to the same."""
    sides = _PI_TYPED.sub("π", step).split("=")
    if "π" not in sides[0] or not re.search(r"[·/:+\-]", sides[0]):
        return False
    for below in (r"/\1π", r"/(\1π)"):  # `4π/12π` is meant as `4π/(12π)`
        worths = [_exact_worth(re.sub(r"/(\d+) ?π", below, side)) for side in sides]
        if None not in worths and all(_is_true(worths[0], "=", worth) for worth in worths[1:]):
            return True
    return False


def _is_right_step(step: str, prompts: list[str]) -> bool:
    said = _BINOMIAL.sub(_worked_binomial, worded_form.part_of(_TIMES_X.sub("·", step.replace("÷", ":"))))
    if "=" not in said:
        return False
    if _PI_TYPED.search(said) or "π" in said:
        return _is_right_with_pi(said)
    if (derivative := _DERIVATIVE.fullmatch(said)) is not None:
        return _is_the_derivative(derivative.group(1), prompts[0])
    if "°" in said and not re.search(r"sin|cos|tan|'", said):
        said = said.replace("°", "")
    if _WORKS.search(said.partition("=")[0]) and _result(said, prompts):
        return True
    worth = [formula_form.angle_value(side) for side in said.split("=")]
    return re.search(r"sin|cos|tan|√", said) is not None and None not in worth and all(
        _is_true(worth[0], "=", value) for value in worth[1:]
    )


def after_steps(submitted: str, prompts: Iterable[str], normalize: Callable[[str], str]) -> str | None:
    """`U=3·8=24` of `2·4=8; U=3·8=24`: what follows as it was typed, where it begins with a name
    and every step before it is a right calculation without one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(submitted) > _LONGEST:
        return None
    start = 0
    for count, end in enumerate(_BETWEEN_STEPS.finditer(submitted)):
        if count == _MOST_STEPS or not _is_right_step(normalize(submitted[start : end.start()]), asked):
            return None
        start = end.end()
        if _NAMES_FIRST.match(submitted, start) is not None:
            return submitted[start:]
    return None


def _last_step(answer: str, prompts: list[str]) -> Iterator[str]:
    """`400/300=1.33` of `127+273=400;27+273=300;400/300=1.33`: the last calculation, where all
    before it are right and it goes on with what one of them comes to. It may be rounded."""
    *steps, last = [step.strip() for step in _NEXT_STEP.split(_TIMES_X.sub("·", answer))]
    if not 1 <= len(steps) <= _MOST_STEPS or not _WORKS.search(re.split("[=≈]", last)[0]) or not re.search("[=≈]", last):
        return
    if all(_is_right_step(step, prompts) for step in steps) and any(
        _uses(step.rpartition("=")[2].rstrip("°"), last) for step in steps
    ):
        yield last


_LOG = re.compile(r"log_?(\d{1,3})(?:\((\d{1,9})\)| (\d{1,9}))")


def _with_logs(answer: str, prompts: list[str]) -> Iterator[str]:
    """`log_2(16)-log_2(4)=4-2=2`, and `log_2(16)=4;log_2(4)=2;4-2=2`: the logarithms the prompt has,
    worked out."""
    given = set(re.findall(r"\\log_\{?(\d+)\}? ?\(?(\d+)", prompts[0]))
    found = [(base, one or other) for base, one, other in _LOG.findall(answer)]
    if not found or not set(found) <= given:
        return

    def worked(match: re.Match[str]) -> str:
        base, number = int(match.group(1)), int(match.group(2) or match.group(3))
        power = round(math.log(number) / math.log(base)) if base > 1 and number else -1
        return str(power) if power >= 0 and base**power == number else match.group(0)

    *steps, last = [step.strip() for step in _NEXT_STEP.split(answer)]
    if len(steps) > _MOST_STEPS or not re.search(r"[\d)] ?[+\-·:/] ?(?:\d|log)", last):
        return
    for step in steps:
        logarithm, _, value = step.partition("=")
        if _LOG.fullmatch(logarithm) is None or _LOG.sub(worked, logarithm) != value:
            return
    said = "=".join(dict.fromkeys(_LOG.sub(worked, last).split("=")))  # `4-2=4-2=2`
    if "log" not in said and "=" in said and _result(said, prompts):
        yield said.rpartition("=")[2]


_POWER_IN_LOG = re.compile(r"log_?(\d{1,2})\(\(?(\d{1,2})\^\(?(-?\d{1,2})\)?\)?\)=(-?\d+)")
_LOG_OF_A_FRACTION = re.compile(r"\\log_\{?(\d+)\}? ?(?:\\left)?\(?\\frac\{?1\}?\{?(\d+)\}?")


def _log_by_its_power(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x=log_2(1/8)=-3` with a letter of the pupil's own, and `log_2(2^-3)=-3`."""
    named = re.fullmatch(r"([a-z])=(log_?\d.*=.+)", answer)
    if named is not None and re.search(rf"\$[^$]*(?<![A-Za-z\\]){named.group(1)}(?![A-Za-z])", prompts[0]) is None:
        yield named.group(2)
    said = _POWER_IN_LOG.fullmatch(named.group(2) if named else answer)
    given = _LOG_OF_A_FRACTION.search(prompts[0])
    if said is not None and given is not None and said.group(1) == said.group(2) == given.group(1) and (
        said.group(3) == said.group(4) and int(said.group(3)) < 0
        and int(given.group(1)) ** -int(said.group(3)) == int(given.group(2))
    ):
        yield said.group(4)


def _chosen(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`4C2=6;6/16=3/8` as `C(4,2)=6;6/16=3/8`."""
    said = re.sub(r"(?<![\w.])(\d{1,2}) ?c ?(\d{1,2})(?![\w.])", r"c(\1,\2)", answer)
    if said != answer:
        yield said


def _uses(value: str, step: str) -> bool:
    """Whether a calculation has a value in it, before its result."""
    return re.search(rf"(?<![\d.]){re.escape(value)}(?!\.?\d)", re.split("[=≈]", step)[0]) is not None


_SIGN = re.compile(r"([=<>≤≥])")
_SOLVED = re.compile(rf"(?:([a-z])=)?({_NUMBER}(?:/[1-9]\d*)?)")


def _is_true(left: float | None, sign: str, right: float | None) -> bool:
    if left is None or right is None:
        return False
    if abs(left - right) < 1e-9:
        return sign in "=≤≥"
    return sign in ("<≤" if left < right else ">≥")


def holds(step: str, letter: str, value: str) -> bool:
    """Whether an equation, `c^2=9+16=25` too, or an inequality is true for a value of its letter."""
    parts = _SIGN.split(step)
    signs = parts[1::2]
    if not signs or (len(signs) > 1 and set(signs) != {"="}) or len(signs) > _MOST_STEPS:
        return False
    sides = [_worth(side.strip(), letter, value) for side in parts[::2]]
    return all(_is_true(left, sign, right) for left, sign, right in zip(sides, signs, sides[1:], strict=False))


def _solves(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`3x=21;x=7`: the way to the solution of an equation, where every step before it holds for
    this value."""
    # `ac^2=36;ac=6`, `ω^2=4;ω=2`: a side or a Greek letter is the unknown.
    side = re.search(rf"[;,→⇒] ?([a-z]{{2}}|[α-ω])={_NUMBER}(?:/[1-9]\d*)?$", answer)
    if side is not None and side.group(1) != "π":
        name = side.group(1)
        others = re.sub(rf"(?<![a-z]){name}(?![a-z])|sin|cos|tan", "", answer)
        if not re.search(r"[a-zα-ω]", others.replace("π", "")):
            plain = re.sub(rf"(?<![a-z]){name}(?![a-z])", "x", answer)
            yield from (name + found[1:] for found in _solves(plain, _prompts))
        return
    *steps, last = [step.strip() for step in re.split(
        r" ?(?:;|, |→|⇒|\|) ?(?:(?:also|dann|so|then|donc|puis|quindi|poi) )?"
        r"| (?:und|and|et|e|also|so|dann|then|donc|puis|quindi|poi) (?=[a-z]=)", answer
    )]
    solved = _SOLVED.fullmatch(last)
    if solved is None or not 1 <= len(steps) <= _MOST_STEPS:
        return
    letters = set(re.findall(r"[a-z]", re.sub("sin|cos|tan", "", "".join(steps))))
    if len(letters) != 1 or solved.group(1) not in {None, *letters}:
        return
    letter = letters.pop()  # the prompt's, or the one a pupil gives the unknown
    for step in steps:
        if letter not in step or _SOLVED.fullmatch(step):
            return  # `x=3;x=7` has two solutions
        value = solved.group(2)
        # `x=x` holds for every number, and is no step.
        if not holds(step, letter, value) or all(holds(step, letter, f"{value}{by}") for by in ("+1", "-1")):
            return
    yield f"{letter}={solved.group(2)}"


def _solved_then(answer: str, prompts: list[str]) -> Iterator[str]:
    """`4x=80` and `4·20=80` after `9x=180;x=20`: what comes of the pupil's own unknown, a letter
    the prompt does not have."""
    steps = [step.strip() for step in re.split(r" ?(?:;|, |→|⇒) ?(?:(?:also|dann|so|then|donc|puis|quindi|poi) )?", answer)]
    if not 3 <= len(steps) <= _MOST_STEPS:
        return
    *equations, solution, last = steps
    solved = _SOLVED.fullmatch(solution)
    if solved is None or solved.group(1) is None or _SOLVED.fullmatch(last):
        return
    letter, value = solved.groups()
    if any(re.search(rf"(?<![A-Za-z\\]){letter}(?![A-Za-z])", formula, re.IGNORECASE) for formula in re.findall(r"\$([^$]+)\$", prompts[0])):
        return
    for equation in equations:
        if set(re.findall(r"[a-z]", re.sub("sin|cos|tan", "", equation))) != {letter} or _SOLVED.fullmatch(equation) or (
            not holds(equation, letter, value) or all(holds(equation, letter, f"{value}{by}") for by in ("+1", "-1"))
        ):
            return
    result = last.rpartition("=")[2]
    if re.fullmatch(rf"{_NUMBER}(?:/[1-9]\d*)?", result) is None or last.count("=") > 3:
        return
    if set(re.findall(r"[a-z]", last)) == {letter} and holds(last, letter, value) and not all(
        holds(last, letter, f"{value}{by}") for by in ("+1", "-1")
    ) or _uses(value, last) and _WORKS.search(last.partition("=")[0]) and _result(last, prompts):
        yield result


_FOCUS_FROM_VERTEX = re.compile(r"\bwie weit ist der brennpunkt vom scheitel entfernt\b")


def _half_the_parameter(answer: str, prompts: list[str]) -> Iterator[str]:
    """`2p=16;p=8;p/2=4` for the distance of the focus from the vertex."""
    if not _FOCUS_FROM_VERTEX.search(_question(prompts[0])):
        return
    *steps, last = [step.strip() for step in re.split(r";|, |→|⇒", answer)]
    said = re.fullmatch(rf"(?:p/2=)?(?:({_NUMBER})/2=)?({_NUMBER})", last)
    if said is None or not last.startswith("p/2=") and (said.group(1) is None or not steps):
        return
    half = float(said.group(2))
    times = {"2p": 4, "p": 2}
    if said.group(1) is not None and float(said.group(1)) != 2 * half:
        return
    for step in steps:
        given = re.fullmatch(rf"(2 ?p|p)=({_NUMBER})", step)
        if given is None or float(given.group(2)) != times[given.group(1).replace(" ", "")] * half:
            return
    yield said.group(2)


_MULTIPLE_OF = re.compile(r"\bdas wievielfache von \$([^$]+)\$ ist \$([^$]+)\$")


def _multiple_of(answer: str, prompts: list[str]) -> Iterator[str]:
    """`n_2=2n_1` where the question is how many times `$n_1$` is `$n_2$`."""
    asked = _MULTIPLE_OF.search(_question(prompts[0]))
    said = re.fullmatch(rf"([^=]+)=({_NUMBER}(?:/[1-9]\d*)?) ?·? ?([^=\d·][^=·]*)", answer)
    if asked is None or said is None:
        return
    first, second = (name.replace("_", "").replace(" ", "") for name in asked.groups())
    if second == said.group(1).replace("_", "").strip() and first == said.group(3).replace("_", "").strip():
        yield said.group(2)


def _degrees_in_a_list(answer: str, prompts: list[str]) -> Iterator[str]:
    """`90°;120` where the first of two questions is about an angle in degrees."""
    items = [item.strip() for item in re.split(";" if ";" in answer else r", |(?<=°),", answer)]
    questions = [part for part in re.split(r"(?<=[.?!]) ", _low(prompts[0])) if "?" in part]
    if len(items) < 2:
        return
    without = list(items)
    asked = re.findall(r"\$([^$]+)\$", _question(prompts[0]))
    if len(asked) == len(items) and all(re.match(r"\\angle\b", formula) for formula in asked):
        questions = ["winkel in grad"] * len(items)  # `32;64°` for `$\\angle ADB$ und $\\angle AOB$`
    if len(items) == 2 and re.search(r"\bwie gross sind (?:der|die) \w*winkel und (?:der |die )?\w*winkel\b.*\bin grad\b", _low(prompts[0])):
        questions = ["winkel in grad"] * 2  # the complement and the supplement
    if len(items) != len(questions):
        return
    for at, item in enumerate(items):
        angle = re.fullmatch(rf"({_NUMBER}) ?(?:°|grad|degrees?|degrés?|gradi)", item)
        if angle is not None and re.search(r"winkel\w*\b.*\bin grad\b", questions[at]):
            without[at] = angle.group(1)
    if without != items:
        yield ";".join(without)


_ROUNDS_ONE = re.compile(r"\brunde \$?\d+(?:[.,]\d+)?\$? auf (?:(eine|1|zwei|2|drei|3) (?:dezimal|nachkomma|komma)stellen?|(zehntel|hundertstel))\b")


def _too_exact(submitted: str, prompt: str) -> bool:
    """`3.80` for `Runde 3.84 auf eine Dezimalstelle`."""
    asked = _ROUNDS_ONE.search(_low(prompt))
    if asked is None:
        return False
    places = {"eine": 1, "zwei": 2, "drei": 3, "zehntel": 1, "hundertstel": 2}
    said = next(filter(None, asked.groups()))
    numbers = re.findall(r"\d+(?:[.,](\d+))?", submitted)
    return bool(numbers) and len(numbers[-1]) > (places.get(said) or int(said))


# --- the condition the prompt gives ---------------------------------------------------------------------

_CONDITION = re.compile(
    rf"(.+?),? (?:für|bei|wenn|for|at|when|if|pour|quand|lorsque|si|per|quando|se|con) ([a-z])=({_NUMBER})"
)
_VALUE_AT = re.compile(rf"([a-z])\(({_NUMBER})\)=(.+)")
_CONDITION_FIRST = re.compile(rf"([a-z])=({_NUMBER});(.+)")


def _is_given(letter: str, value: str, prompt: str) -> bool:
    """Whether the question gives a letter just this value: `Bestimme $y$ für $x = 10$`."""
    question = _question(prompt)
    given = set(re.findall(rf"\${letter} ?= ?({_NUMBER})\$", question))
    if not given and re.search(rf"schnittpunkt[^.?]* mit der \${'y' if letter == 'x' else 'x'}\$-achse", question):
        given = {"0"}
    return letter in "xyt" and given == {value}


def _condition(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _CONDITION.fullmatch(answer)
    if said is not None:
        if _is_given(said.group(2), said.group(3), prompts[0]) and not said.group(1).startswith(f"{said.group(2)}="):
            yield said.group(1)
        return
    said = _VALUE_AT.fullmatch(answer)
    if said is not None and said.group(1) in "yf" and "$y" in prompts[0] and _is_given("x", said.group(2), prompts[0]):
        yield f"y={said.group(3)}"
    said = _CONDITION_FIRST.fullmatch(answer)
    if said is not None and said.group(3).startswith("y=") and said.group(1) == "x" and (
        _is_given("x", said.group(2), prompts[0]) and re.search(r"\$y\$", _question(prompts[0]))
    ):
        yield said.group(3)


# --- the prompt's own names --------------------------------------------------------------------------------

def _authors_name(
    answer: str, prompts: list[str], by_author: frozenset[tuple[str, ...]]
) -> Iterator[str]:
    name, _, calculation = answer.partition("=")
    if (name.replace("_", ""),) in by_author and "=" in calculation:
        for result in _result(calculation, prompts):
            yield f"{name}={result}"
    if re.fullmatch(r"\d [a-z]", name) and "=" in calculation:
        for result in _result(calculation, prompts):
            yield f"{name}={result}"  # `2a=2·5=10`, right where the author lists `2a=10`


_ASKS_SIDE = re.compile(r"\bwie lang ist (?:seine|die|eine) seite(?:nlänge)?\b|\bberechne (?:seine|die) seitenlänge\b")
_EQUAL_SIDES = re.compile(
    r"\$([A-Z])([A-Z])([A-Z])([A-Z])\$ ist ein (?:Rhombus|Quadrat)|(?:Rhombus|Quadrats?) \$([A-Z])([A-Z])([A-Z])([A-Z])\$"
)


def _side(answer: str, prompts: list[str]) -> Iterator[str]:
    figure = _EQUAL_SIDES.search(prompts[0])
    names = re.match(r"(?:[a-z]{2}=)+", answer)
    if figure is None or names is None or not _ASKS_SIDE.search(_question(prompts[0])):
        return
    corners = "".join(filter(None, figure.groups())).lower()
    sides = {corners[at] + corners[(at + 1) % 4] for at in range(4)}
    if all(name in sides or name[::-1] in sides for name in names.group(0)[:-1].split("=")):
        yield answer[names.end() :]


def _at_the_point(answer: str, prompts: list[str], written: frozenset[str]) -> Iterator[str]:
    """`v_B=1.8` and `E_pB=1.1` where the question asks for the value at `$B$`."""
    question = written_form.sentence_asked(prompts[0])
    points = set(re.findall(r"\$([A-Z])\$", question))
    said = re.fullmatch(r"([a-z][a-z]{0,3}?|[a-z]_[a-z]{1,3}?)[_,]{0,2}([a-z])=(.+)", answer)
    if len(points) != 1 or said is None or "?" not in question:
        return
    point = points.pop()
    if said.group(2) == point.lower() and any(name.endswith(point) for name in written) and re.search(
        rf"\b(?:[Bb]eim Punkt|[Ii]m Punkt|Stelle|[Ii]n|[Bb]ei) \${point}\$", question
    ):
        yield f"{said.group(1)}={said.group(3)}"


_SIZE_WITHOUT_A_NAME = re.compile(r"\bbetrag (?:des|eines) (?:normalen|richtungs|orts)?vektors \$?\(")
_SIZES = re.compile(r"\bsumme der beträge der komplexen zahlen (\S+) und (\S+?)[?. ]")


def _sizes(answer: str, prompts: list[str]) -> Iterator[str]:
    question = _question(prompts[0])
    size = re.fullmatch(r"(\|{1,2})[a-z]\1=([^-].*)", answer)
    if size is not None and _SIZE_WITHOUT_A_NAME.search(question):
        yield size.group(2)
    numbers = _SIZES.search(question.replace("$", "") + " ")
    if numbers is not None:
        first, second = numbers.groups()
        for a, b in ((first, second), (second, first)):
            if answer.replace(" ", "").startswith(f"|{a}|+|{b}|="):
                yield answer.partition("=")[2]


_DIFFERENCE = re.compile(r"\bdifferenz \$([a-z])\([^()]*\) ?- ?\1\([^()]*\)\$")
_COORDINATE = re.compile(r"\$([xyz])\$-koordinate (?:dieses|des) vektors\b(?: \$([a-z])=)?")


def _change_of(answer: str, prompts: list[str]) -> Iterator[str]:
    question = _question(prompts[0])
    named, own = _COORDINATE.search(question), re.fullmatch(r"([a-z])_?([xyz])=(.+)", answer)
    if named is not None and own is not None and own.group(1, 2) == (named.group(2), named.group(1)):
        yield own.group(3)  # `a_y=-2` for `$a=(3, -2, 1)$`
    said = re.fullmatch(r"(?:([△δ]) ?|v_?)([a-z])=(.+)", answer)
    if said is None:
        return
    change = _DIFFERENCE.search(question)
    if said.group(1) and change is not None and change.group(1) == said.group(2):
        yield said.group(3)
    coordinate = _COORDINATE.search(question)
    if coordinate is not None and coordinate.group(1) == said.group(2):
        yield said.group(3)


_DIVISORS = (
    (re.compile(r"\bgrösste\w* gemeinsame\w* teiler\b|\bggt\b"), frozenset("ggt gcf hcf gcd pgcd mcd".split())),
    (re.compile(r"\bkleinste\w* gemeinsame\w* vielfache\w*|\bkgv\b"), frozenset("kgv lcm ppcm mcm".split())),
)


def _divisor(answer: str, prompts: list[str]) -> Iterator[str]:
    name, equals, value = answer.partition("=")
    asked = [names for asks, names in _DIVISORS if asks.search(_question(prompts[0]))]
    if equals and len(asked) == 1 and name.replace(".", "") in asked[0]:
        yield value


_IN_THIS_ORDER = re.compile(r"\bzuerst (?:die|der|das) (\w+), dann (?:die|der|das) (\w+)")


def _by_their_places(answer: str, prompts: list[str]) -> Iterator[str]:
    """`v_A=12;v_B=6` where the prompt starts the first asked for in `$A$`, the second in `$B$`."""
    said = re.fullmatch(r"([a-z])_?([a-z])=([^=;]+);\1_?([a-z])=([^=;]+)", answer)
    text = _low(prompts[0])
    order = _IN_THIS_ORDER.search(text)
    unknowns = re.fullmatch(r"x=([^=;]+);y=([^=;]+)", answer)
    if unknowns is not None and order is not None and not re.search(r"\$[^$]*[xy]", text):
        yield ";".join(unknowns.groups())
    if said is None or order is None:
        return
    places = [re.search(rf"\b{who}\b[^.$]* in \$([a-z])\$", text) for who in order.groups()]
    values = {said.group(2): said.group(3), said.group(4): said.group(5)}
    if all(places) and len(values) == 2 and set(values) == {place.group(1) for place in places if place}:
        yield ";".join(values[place.group(1)] for place in places if place)


def _named_list(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`a: 12 km/h, b: 6 km/h` with a semicolon between."""
    if re.fullmatch(r"[^\W\d_]{3,} ?[:=] ?[^:=,;]+(?:, [^\W\d_]{3,} ?[:=] ?[^:=,;]+)+", answer):
        yield answer.replace(", ", ";")


# --- for each ---------------------------------------------------------------------------------------------------

_FOR_EACH = re.compile(
    r"(-?\d[^=;]*?)(?: ?/ ?| (?:pro|je|per|par|al|alla|in jede[rm]|für jede[sn]?|für eine?n?|in each|in every|for each"
    r"|for one|dans chaque|pour chaque|à chaque|pour une?|in ogni|a ogni|per ogni|per un[oa]?) )([^\W\d_][\w ]*)"
)
# What the German question asks for each of, or for one of: `in jeder Gruppe`, `kostet ein Etui`.
_ASKS_FOR_EACH = (
    re.compile(r"\b(?:jede[rsnm]?|pro) (?!tag|woche|monat|jahr|stunde|minute|sekunde|mal\b)([^\W\d_]+)"),
    re.compile(r"\b(?:kostet|wiegt|enthält)\b(?:[^?]* für)? (?:eine?|1) ([^\W\d_]+)"),
    re.compile(r"\bist eine? ([^\W\d_]+)\b[^?]* (?:lang|breit|hoch|schwer|teurer|billiger)\b"),
)
_ON_CONDITION = re.compile(r"\b(?:wenn|falls|damit|sodass)\b[^?]*")
# `bei 5 Würfelchen pro Kante` is given.
_GIVEN_RATE = re.compile(r"\d[\d.,]* ?[^\s\d]+ pro [^\W\d_]+")
_EACH_TIME = re.compile(r"(.*\d.*?) (?:jedes mal|each time|every time|(?:à )?chaque fois|ogni volta)")
_ONE = r"(?:jede[rsnm]?|eine?[nrsm]?|1|each|every|one|an?|chaque|une?|ogni|un[oa]?)"
_A_RATE = re.compile(r"/|\b(?:pro|per|par|al|all|hz)\b")


def _for_each(answer: str, prompts: list[str]) -> Iterator[str]:
    time = _EACH_TIME.fullmatch(answer)
    if time is not None and re.search(r"\bjedes mal\b", _question(prompts[0])):
        yield time.group(1)
    said = _FOR_EACH.fullmatch(answer)
    if said is None or _A_RATE.search(said.group(1)):
        return
    value, noun = said.groups()
    unit = asked_form.unit_written(noun)
    german, *translated = [written_form.SUCH.sub("", _question(prompt).replace("d'un", "un")) for prompt in prompts]
    german = _GIVEN_RATE.sub("", _ON_CONDITION.sub("", german))
    asked = {found for asks in _ASKS_FOR_EACH for found in asks.findall(german)}
    if not asked:
        return
    for question in translated:
        asked |= set(re.findall(rf"\b{_ONE}[ '](\w+(?: \w+)?)", question))
    if any(
        noun == thing or thing.startswith(f"{noun} ") or unit is not None and asked_form.unit_written(thing) == unit
        for thing in asked
    ):
        yield value.strip()


# --- functions and terms ---------------------------------------------------------------------------------------

def _plain(formula: str) -> str:
    """A LaTeX formula of numbers and one letter as it is typed."""
    text = re.sub(r"\\left|\\right|\\,|\s", "", formula)
    text = re.sub(r"\\[dt]?frac\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", r"((\1)/(\2))", text)
    text = re.sub(r"\\(?:cdot|times)", "·", text).replace("\\pi", "π").replace("−", "-")
    return re.sub(r"\\(sin|cos|tan)", r"\1", text).replace("{", "(").replace("}", ")")


def _worth(term: str, letter: str, value: str) -> float | None:
    """What a term comes to with a value for its one letter."""
    text = re.sub(rf"(?<=[\d)π]) ?(?={letter}(?![a-z]))|(?<=[\d)]) ?(?=π)", "·", term)
    text = re.sub(rf"(?<![a-z]){letter}(?![a-z])", f"({value})", text)
    text = re.sub(r"(?<=\))(?=[\dπ(])", "·", text)
    return formula_form.angle_value(text)


_GREATEST = re.compile(r"\b(?:grösste|kleinste)[nr]? (?:funktions)?wert\b|\b(?:maximum|minimum|maximalwert|minimalwert)\b")
_FUNCTION = re.compile(r"\$\s*(?:y|f\s*\(x\))\s*=([^$=]+)\$")


# `270°`, `3π/2`, `-π/2`.
_PLACE_OF_X = r"-?(?:\d+(?:\.\d+)?)? ?(?:π|pi)?(?:/\d+)?°?"
_INTERVAL = re.compile(rf"\[\s*({_NUMBER})\s*[;,]\s*({_NUMBER})\s*\]")


def _greatest(answer: str, prompts: list[str]) -> Iterator[str]:
    # `-4 bei x=-1`, `y=-4 (x=-1)`
    answer = re.sub(
        rf"(?:[fy](?:\(x\))?=)?({_NUMBER}) ?(?:(?:bei|für|at|for|when|pour|en|quand|per|in|con|quando) x=({_PLACE_OF_X})"
        rf"|\(x=({_PLACE_OF_X})\))",
        lambda match: f"y({match.group(2) or match.group(3)})={match.group(1)}", answer,
    )
    said = re.fullmatch(rf"[fy]\(([^()=]+)\)=((?:[^=]+=)*({_NUMBER}(?:/\d+)?))", answer)
    functions = _FUNCTION.findall(prompts[0])
    if said is None or len(functions) != 1 or not _GREATEST.search(_question(prompts[0])):
        return
    place = re.sub(r"(?<![a-z])pi(?![a-z])", "π", said.group(1)).replace(" π", "π")
    function = _plain(re.sub(r"\\(sin|cos|tan)\s*([a-z])(?![a-z])", r"\\\1(\2)", functions[0]))
    if not re.fullmatch(r"[-\d.π/· ]+°?", place) or "°" in place and not re.search(r"\\(?:sin|cos|tan)", functions[0]) or said.group(3).endswith("/0"):
        return
    interval = _INTERVAL.search(prompts[0].replace("−", "-"))
    at = formula_form.angle_value(place)
    if interval is not None and at is not None and not float(interval.group(1)) <= at <= float(interval.group(2)):
        return  # `f(-2)=-2` for the least value on `[0; 2]`
    value = _worth(function, "x", place)
    if value is None or abs(value - float(worded_form.number(said.group(3)))) > 1e-9:
        return
    if "lokale" in _question(prompts[0]):
        # `f(2)=2` is as great as the local maximum `f(-1)=2`, and none itself.
        around = [_worth(function, "x", f"({place}){step}") for step in ("+0.001", "-0.001")]
        if any(near is None for near in around) or len({near > value for near in around if near is not None}) > 1:
            return
    yield said.group(2)  # `1-3=-2` of `f(1)=1-3=-2`, still to be right itself


_SIMPLER = re.compile(
    r"\b[Vv]ereinfache\b[^$]*\$([^$=]+)\$ und (?:bestimme|berechne)[^$]*\bWert für \$([a-z])\s*=\s*(-?\d+)\$"
)


def _made_simpler(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = _SIMPLER.search(prompts[0])
    term, equals, result = answer.partition("=")
    if asked is None or not equals or not re.search(rf"(?<![a-z]){asked.group(2)}(?![a-z])", term):
        return
    given, letter, at = _plain(asked.group(1)).replace(":", "/"), asked.group(2), asked.group(3)
    for value in ("7", "11", "-13", at):
        wanted, said = _worth(given, letter, value), _worth(term, letter, value)
        if wanted is None or said is None or abs(wanted - said) > 1e-9:
            return
    yield result


# --- the letters of a school book, exact values --------------------------------------------------------------------

_CENTRIPETAL = re.compile(r"\bzentripetalbeschleunigung\b")
_FRINGES = re.compile(r"\babstand der mitten zweier benachbarter\b[^?]* streifen\b")


_QUOTIENT = re.compile(
    rf"\(?([fy])\(({_NUMBER})\)-\1\(({_NUMBER})\)\)?(?:[/:](?:\(({_NUMBER})-\(?({_NUMBER})\)?\)|(\d+(?:\.\d+)?)))?=(.+)"
)


def _quotient_of_differences(answer: str, prompts: list[str]) -> Iterator[str]:
    """`(f(2)-f(1))/(2-1)=3` for the average rate of change between the prompt's places, worked out."""
    said = _QUOTIENT.fullmatch(answer)
    functions = _FUNCTION.findall(prompts[0])
    if said is None or len(functions) != 1 or "mittlere änderungsrate" not in _question(prompts[0]):
        return
    _name, end, start, above, below, width, rest = said.groups()
    places = set(re.findall(rf"\$x\s*=\s*({_NUMBER})\$", prompts[0]))
    if end == start or not places or not places <= {end, start} or (above is not None and (above, below) != (end, start)):
        return
    formula = _plain(functions[0])
    values = [_worth(formula, "x", place) for place in (end, start)]
    by = float(end) - float(start)
    if None in values or abs(by - (by if above is not None else float(width or 1))) > 1e-9:
        return
    rate = (values[0] - values[1]) / by
    if all((worth := formula_form.angle_value(side)) is not None and abs(worth - rate) < 1e-9 for side in rest.split("=")):
        yield rest.rpartition("=")[2]


def _book_letter(answer: str, prompts: list[str], written: frozenset[str]) -> Iterator[str]:
    question = _question(prompts[0])
    said = re.fullmatch(r"a_?(?:z|zp|n|c|r|rad)=(.+)", answer)
    if said is not None and not any(name.startswith("A") for name in written) and _CENTRIPETAL.search(question):
        yield f"a={said.group(1)}"
    induced = re.fullmatch(r"u_?i=(.+)", answer)
    if induced is not None and re.search(r"\binduzierte spannung\b", question):
        yield f"u={induced.group(1)}"
    force = re.fullmatch(r"f_?(.{1,2})=(.+)", answer)
    component = re.search(r"\b(waagrechte|horizontale|senkrechte|vertikale) komponente\b", question)
    if force is not None and component is not None and "komponente in n?" in question and (
        force.group(1) in ("xh" if component.group(1) in {"waagrechte", "horizontale"} else "yv")
    ):
        yield f"f={force.group(2)}"  # `F_x`
    if answer.startswith("i=") and "I" not in written and _FRINGES.search(question):
        yield answer[2:]


_LAW = re.compile(r"\$([A-Za-z])\s*=([^$=]+)\$")


def _at_a_time(answer: str, prompts: list[str]) -> Iterator[str]:
    """`s(3)=120` for `$s=40t$` where the question is about 3 hours: worked out."""
    said = re.fullmatch(rf"([a-z])\(({_NUMBER})\)=((?:[^=]+=)*({_NUMBER})(?: [^=\d]+)?)", answer)
    laws = _LAW.findall(prompts[0])
    if said is None or len(laws) != 1 or laws[0][0].lower() != said.group(1):
        return
    term = _plain(laws[0][1])
    variables = set(re.findall(r"[a-z]", re.sub("sin|cos|tan", "", term)))
    if len(variables) != 1 or not re.search(rf"(?<![\d.]){re.escape(said.group(2))}(?![\d.])", _question(prompts[0])):
        return
    value = _worth(term, variables.pop(), said.group(2))
    if value is not None and abs(value - float(worded_form.number(said.group(4)))) < 1e-9:
        yield f"{said.group(1)}={said.group(3)}"


_COMBINATION = re.compile(r"\bkoordinaten von \$([a-z]) ?([+-]) ?([a-z])\$")


def _combined(answer: str, prompts: list[str]) -> Iterator[str]:
    """`a+b=(1;1)` for the vector `$a+b$`."""
    asked = _COMBINATION.search(_question(prompts[0]))
    name, equals, value = answer.partition("=")
    if asked is not None and equals:
        first, sign, second = asked.groups()
        if name.replace(" ", "") in {first + sign + second, *([second + sign + first] if sign == "+" else [])}:
            yield value.strip()


_ASKS_FUNCTION = re.compile(r"\$\\(sin|cos|tan)\s*(\d+)\s*\^\s*\{?\\circ\}?\$")


def _root_value(text: str) -> float | None:
    """The value of a calculation with roots of whole numbers and of such calculations."""
    if not re.fullmatch(r"[\d+\-·*:/()√^ ]{2,60}", text) or "√" not in text:
        return None
    plain = re.sub(r"√(\d+)", r"√(\1)", text.replace(":", "/"))
    for _ in range(4):
        inner = re.search(r"√\(([^()√]*)\)", plain)
        if inner is None:
            break
        under = formula_form.angle_value(inner.group(1))
        if under is None or under < 0:
            return None
        before = "·" if re.search(r"[\d)] ?$", plain[: inner.start()]) else ""
        plain = f"{plain[: inner.start()]}{before}{math.sqrt(under):.15f}{plain[inner.end() :]}"
    return None if "√" in plain else formula_form.angle_value(plain)


_EXACT = re.compile(r"(?:sin|cos|tan|[\d.+\-·*:/()√π°^ ]){1,60}")


def _exact_worth(text: str) -> float | None:
    """The value of a calculation that may have roots, `π` and angle functions in it."""
    text = re.sub(r"(?<![a-z])pi(?![a-z])", "π", text.strip())
    if not _EXACT.fullmatch(text):
        return None
    return _root_value(text) if "√" in text else formula_form.angle_value(text)


def is_worth_another(answer: str, key: str, prompt: str) -> bool:
    """Whether a calculation in front of an exact value or of a term does not come to it:
    `1+1=2√2`, where 2 is no result and `√2` no unit, and `2+1=3ab`."""
    if "=" not in answer or re.search("[=;]", key + answer.replace("=", "")):
        return False
    sides = [side for side in answer.split("=") if re.search(r"[\d)°] ?[+\-·*:/^x(]|√|sin|cos|tan", side)]
    if re.search("[√π]", key):
        wanted = _exact_worth(key)
        worths = [_exact_worth(side) for side in sides]
        return wanted is not None and any(worth is not None and abs(worth - wanted) > 0.005 for worth in worths)
    letters = set(re.findall(r"[^\W\d_]", key))
    in_formulas = re.sub(r"\\[a-z]+", "", " ".join(re.findall(r"\$([^$]+)\$", prompt)))
    if not letters or not letters <= set(re.findall(r"[^\W\d_]", in_formulas)) or re.search(r"[^\W\d_]{3}", key):
        return False
    # The `x` of `y=2x-5` is no times sign.
    return any(worded_form.value_of(side) is not None for side in sides if not letters & set(side))


def _comes_to(answer: str, key: str) -> Iterator[str]:
    """`4·sin(45°)=2√2`: every side is worth what the author's exact value is."""
    *before, last = re.sub(r"(?<![a-z])pi(?![a-z])", "π", answer).split("=")
    if not before or not re.search("[√π]", key) and "π" not in "".join(before) or (wanted := _exact_worth(key)) is None:
        return
    for below in (r"/\1π", r"/(\1π)"):  # `2π/4π` is meant as `2π/(4π)`
        worths = [_exact_worth(re.sub(r"/(\d+) ?π", below, side)) for side in (*before, last)]
        if all(worth is not None and abs(worth - wanted) < 1e-9 for worth in worths):
            yield last.strip()
            return


def _exactly(answer: str, prompts: list[str], key: str) -> Iterator[str]:
    """`sin 15°=…` for `$\\sin 15^{\\circ}$`, and a value with roots equal to the author's."""
    question = _question(prompts[0])
    if not re.search(r"\bexakten wert\b", question) or "√" not in key:
        return
    asked = _ASKS_FUNCTION.search(prompts[0])
    said = re.fullmatch(r"(sin|cos|tan) ?\(?(\d+)°\)?=(.+)", answer)
    if asked is not None and said is not None and said.groups()[:2] == asked.groups():
        yield said.group(3)
    worth, wanted = _root_value(answer), _root_value(key)
    if answer != key and worth is not None and wanted is not None and abs(worth - wanted) < 1e-12:
        yield key


_FALSE = frozenset("falsch false faux fausse falso falsa".split())
_TRUE = frozenset("wahr true vrai vraie vero vera".split())


def _truth(answer: str, prompts: list[str]) -> Iterator[str]:
    if answer in _FALSE | _TRUE and re.search(r"\bwelche[rn] wahrheitswert\b", _question(prompts[0])):
        yield "1" if answer in _TRUE else "0"


_ABOUT_A_SEQUENCE = re.compile(r"folge\b|\bglied|\bjede weitere\b")
_ASKS_TOGETHER = re.compile(r"\bsumme\b|\bzusammen\b")
_FIRST_ONES = re.compile(r"\bersten (\d+)\b")
_WHICH_ONE = re.compile(r"\b(\d+)\. ?(?=[^\W\d_])")
_SUM_AND_PRODUCT = re.compile(r"\bsumme und (?:ihr )?produkt\b")


def _ordinals_joined(prompt: str) -> str:
    """`6. Reihe` as `6.Reihe`, for no sentence ends there."""
    return re.sub(r"(\d\.) (?=(?:und|Reihe|Glied|Term|Zahl|Tag|Woche|Monat|Jahr|Stufe|Figur)\b)", r"\1", prompt)


def _of_another_place(submitted: str, prompt: str) -> bool:
    """Whether `a_1=30` names another term than the sixth one asked for, or one term for a sum."""
    question = _question(_ordinals_joined(prompt))
    if (named := re.match(r"\s*([A-Za-z])\s*_?\s*\{?(\d+)\}?\s*=", submitted)) is not None:
        if re.search(r"\bwie gross ist (?:die differenz der arithmetischen|der quotient der geometrischen) folge\b", question):
            return named.group(1) in "abu"  # `a_1=4` for the common difference
        if (one := re.search(r"\bwie gross ist die (erste|zweite|dritte) zahl ?\?", question)) is not None:
            return named.group(2) != str(("erste", "zweite", "dritte").index(one.group(1)) + 1)
        if (last := re.search(r"\bwie gross ist diese summe für \$?n=(\d+)\b", question)) is not None:
            return named.group(1) in "sS" and named.group(2) != last.group(1)
    said = re.match(r"\s*([abuS])\s*_?\s*\{?(\d+)\}?\s*=", submitted)
    if said is None or not _ABOUT_A_SEQUENCE.search(_low(prompt)) or re.search(r"[abs]_?\d", question):
        return False
    letter, place = said.groups()
    if _ASKS_TOGETHER.search(question):
        first = _FIRST_ONES.search(question)
        return letter != "S" or first is None or first.group(1) != place
    asked = set(_WHICH_ONE.findall(question))
    return letter != "S" and len(asked) == 1 and place not in asked


_ONE_OF_SOME = re.compile(r"\b(?:Klasse|Säule|Sektor|Balken|Kategorie|Gruppe) \$?([A-Z])\$?(?![\w+])(?! ?\+)")
_PLACES_AND_VALUES = re.compile(r"\bgraph|\bgeraden?\b|funktion|\$[^$]*[xy]", re.IGNORECASE)


def _of_another_one(submitted: str, prompt: str) -> bool:
    """Whether `A=30%` names another class, bar or sector than the `B` asked for."""
    said = re.match(r"\s*([A-Za-z])\s*=", submitted)
    asked = _ONE_OF_SOME.findall(written_form.sentence_asked(prompt))
    if said is None or not asked or said.group(1).upper() == asked[-1]:
        return False
    # A small letter may be a name of the pupil's own: `f=3` for a factor.
    others = set(re.findall(r"(?<![^\W\d_])[A-Z](?![^\W\d_])", prompt)) | {
        letter for letter in "ABCDEFGH" if letter < asked[-1]
    }
    return said.group(1).upper() in others or said.group(1) in "ABCDE"


def is_on_the_other_axis(answer: str, by_author: frozenset[tuple[str, ...]], prompt: str) -> bool:
    """Whether `x=2` is given for the author's `y=2`, or `x=2x+1` for `y=2x+1`."""
    if re.fullmatch(r"x=[^;y]*", answer) is None:
        return False
    return ("y",) in by_author and ("x",) not in by_author and _PLACES_AND_VALUES.search(prompt) is not None


_HOURS_LONG = re.compile(r"\s*\d+(?:[.,:]\d+)?\s*(?:Stunden?|Std\.?|hours?|hrs?\.?)\s*", re.IGNORECASE)


_NAMES_A_FORCE = re.compile(r"\s*\|?\s*F(?:_?\w{1,6})?\s*\|?\s*=")
_NO_FORCE = re.compile(
    r"\b(?:\w*feldstärke|\w*flussdichte|\w*flussänderung|\w*impulse?s|kraftstoss|\w*geschwindigkeit|\w*wellenlänge)\b"
)


def names_another_length(submitted: str, prompt: str, locale: str | None) -> bool:
    """Whether `h=16 cm` or `l=16 cm` is given for a width; `l` is a width in French and Italian."""
    said = re.match(r"\s*([hHlL])\s*=", submitted)
    return said is not None and re.search(r"\bwie breit ist\b", _question(prompt)) is not None and (
        said.group(1) in "hH" or locale not in {"fr", "it"}
    )


_LIKE_VALUES = re.compile(
    r"\balle (?:\w+ )?(?:werte|zahlen|lösungen)\b|\bwelche (?:\w+ ){0,2}(?:werte|zahlen)\b|\bwelche dieser zahlen\b"
    r"|\b(?:beiden|mehrere) (?:lösungen|antworten|werte)\b"
)


_TWO_THINGS = re.compile(
    r"\breihenfolge\b(?! beliebig)|\bder reihe nach\b|\bzuerst\b|\$[a-z]\$(?:(?:-| und)[^.?]*|, )\$[a-z]\$"
    r"|\(x ?[;,|] ?y\)|\$x\$; \$y\$|(?<!-)\bkoordinaten (?:von|hat|des)\b|\bkoeffizient\w* [^.?]*\bund\b"
)


def names_two_alike(answer: str, key: str, by_author: frozenset[tuple[str, ...]], prompt: str) -> bool:
    """Whether `m=-3;m=-1` gives one letter to values of two things, `$m$ und die $x$-Koordinate`.
    Two values of one unknown have one name, and `k=3+1;k=4` is one value worked out."""
    if ";" not in key:
        return False
    items = [re.match(r"([a-z]{1,2})=", item) for item in re.split(r" ?(?:;|, ?(?=[a-z]{1,2}=)| (?:und|and|et|e) ) ?", answer)]
    if len(items) < 2 or not all(items) or len({item.group(1) for item in items if item}) > 1:
        return False
    name = items[0].group(1) if items[0] else ""
    text = _low(prompt)
    return (name,) * len(items) not in by_author and _LIKE_VALUES.search(text) is None and _TWO_THINGS.search(text) is not None


def gives_a_length_in_degrees(answer: str, prompt: str) -> bool:
    """`7°;40` for the length of `$A'B'$` and the size of `$\\angle A'$`."""
    items = answer.split(";")
    if len(items) < 2 or "°" not in answer:
        return False
    question = written_form.question(prompt)
    asked = [formula for formula in re.findall(r"\$([^$]+)\$", prompt.replace("’", "'")) if f"${formula.lower()}$" in question]
    asked = list(dict.fromkeys(asked))[-len(items) :]
    return len(asked) == len(items) and any(
        item.strip().endswith("°") and re.fullmatch(r"[A-Z]'?[A-Z]'?", formula.replace(" ", ""))
        for item, formula in zip(items, asked, strict=True)
    )


def _names_a_force(submitted: str, prompt: str) -> bool:
    """Whether `F=0.05 T` is given for a flux density, a momentum, a speed or a wavelength."""
    question = _question(prompt)
    asked = _NO_FORCE.search(question)
    return _NAMES_A_FORCE.match(submitted) is not None and asked is not None and "$f" not in question and (
        asked.group(0) == "kraftstoss" or re.search(r"\w*kr[aä]ft(?:e|en)?\b", question[: asked.start()]) is None
    )


def is_another(submitted: str, key: str, prompt: str) -> bool:
    """Whether an answer has the right numbers but says another thing with them."""
    if _of_another_one(submitted, prompt) or _names_a_force(submitted, prompt):
        return True
    if _HOURS_LONG.fullmatch(submitted) and re.search(
        r"\bwie ?viel uhr\b|\bwelche uhrzeit\b|\bwie spät ist\b", _question(prompt)
    ):
        return True  # `13 Stunden` is no time of day
    if _of_another_place(submitted, prompt) or _too_exact(submitted, prompt):
        return True
    turned = re.match(r"\s*[Pp]\s*=([^=;]+);\s*[Ss]\s*=", submitted)
    if turned is not None and _SUM_AND_PRODUCT.search(_question(prompt)):
        first, _, second = key.partition(";")
        return first.strip() != second.strip() and turned.group(1).strip() == first.strip()  # `P=5; S=6`
    asked = _COMBINATION.search(_question(prompt))
    if asked is not None and (named := re.match(r"\s*([A-Za-z])\s*=?\s*\(", submitted)):
        return named.group(1) not in "xy"
    if re.search(r"\bwie lang ist die (?:haupt|neben)achse\b", _question(prompt)) and re.match(r"\s*[abAB]\s*=", submitted):
        return True  # `a=10`, half of it, for the axis `2a`
    if re.search(r"\bauf \w+ signifikante ziffern\b", _low(prompt)):
        numbers = re.findall(r"\d+(?:[.,]\d+)?", submitted)
        return bool(numbers) and numbers[-1].replace(",", ".") != key and numbers[-1].replace(",", ".").rstrip("0") == key.rstrip("0")
    return False


# --- the rest ------------------------------------------------------------------------------------------------------

def _rounded(answer: str, prompts: list[str]) -> Iterator[str]:
    given, about, result = answer.partition("≈")
    if about and re.search(rf"\brunde \$?{re.escape(given.strip())}\$?(?![\d.])", _low(prompts[0])):
        yield result.strip()


def _decimal_first(answer: str, _prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"((?:[a-z]=)?)(-?\d+\.\d+)=(-?\d+/\d+)", answer)
    if said is not None and not said.group(3).endswith("/0") and (
        worded_form.number(said.group(2)) == worded_form.number(said.group(3))
    ):
        yield said.group(1) + said.group(3)


def _of_the_whole(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"(.+?) (?:des|der|of the|du|de la|del|della|dei|degli|delle) ([^\W\d_]+)", answer)
    if said is not None and said.group(2) != "the" and written_form.asks(
        prompts, rf"\b(?:ganzen|whole|full|intero) {said.group(2)}\b|\b{said.group(2)} (?:entier|intero)\b"
        # `Welcher Anteil aller Guetzli`
        rf"|\b(?:anteil|bruchteil) aller {said.group(2)}\b|\b(?:fraction|part) (?:of all the|of all|de tou(?:te)?s les) {said.group(2)}\b"
        rf"|\bfrazione di tutt[ie] (?:i|gli|le) {said.group(2)}\b"
    ):
        yield said.group(1)


_OF_ALL = (
    r"(?:aller|der|des|of all the|of all|of the|de l'ensemble des|de tou(?:te)?s les|des|du|de la"
    r"|di tutt[ei] (?:le|i|gli)|delle|della|dei|degli|del)"
)
_PERCENT = r"(?:%| ?(?:prozent|percent|per cent|pour ?cent|per ?cento))"


def _share_of_all(answer: str, prompts: list[str]) -> Iterator[str]:
    """`30% der spenden` for `Wie viel Prozent aller Spenden`: the same whole."""
    said = re.fullmatch(rf"(\d+(?:\.\d+)?){_PERCENT} {_OF_ALL} ([^\W\d_]+)", answer)
    if said is not None and written_form.asks(
        prompts, rf"\b(?:prozent|percent(?:age)?|pour ?cent|pourcentage|percentuale) {_OF_ALL} {said.group(2)}\b"
    ):
        yield f"{said.group(1)}%"


def _weight(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.sub(r"(?<=\d )(kg|g|t)s\b", r"\1", answer)
    if written_form.asks(prompts[:1], r"\bwie schwer\b|\bwie ?viele? (?:kilogramm|gramm|kg|g|tonnen|t) wiegt\b"):
        said = re.sub(r" (?:schwer|heavy|lourde?|pesante)$", "", said)
    if said != answer:
        yield said


_FUNCTION_ASKED = re.compile(r"\b(?:berechne|bestimme) im kopf \$\\(sin|cos|tan) \\?(\w+)\$")
_SQUARE_OF_ONE = re.compile(r"(sin|cos|tan)\^2\(([a-zα-ω])\)=(.+)")


def _function(answer: str, prompts: list[str]) -> Iterator[str]:
    """`sin φ=0.8` for `Berechne im Kopf $\\sin \\varphi$`, and `sin²(θ)=1` as `sin²θ=1`."""
    square = _SQUARE_OF_ONE.fullmatch(answer)
    if square is not None:
        yield f"{square.group(1)}^2{square.group(2)}={square.group(3)}"
    asked = _FUNCTION_ASKED.search(_question(prompts[0]))
    said = re.fullmatch(r"(sin|cos|tan) ?\(?([^\W\d_])\)?=(.+)", answer)
    if asked is not None and said is not None and said.group(1) == asked.group(1) and (
        said.group(2) == {"varphi": "φ", "phi": "φ", "theta": "θ", "alpha": "α", "beta": "β"}.get(asked.group(2), asked.group(2))
    ):
        yield said.group(3)


def _scalar_product(answer: str, prompts: list[str]) -> Iterator[str]:
    """`a.b=0` for `$a\\cdot b$`."""
    said = re.fullmatch(r"([a-z]) ?\. ?([a-z])=(.+)", answer)
    if said is not None and re.search(rf"\${said.group(1)} ?\\cdot {said.group(2)}\$", _question(prompts[0])):
        yield f"{said.group(1)}·{said.group(2)}={said.group(3)}"


def _percent_as_decimal(answer: str, prompts: list[str]) -> Iterator[str]:
    """`8%=8/100=0.08`, where just this percentage is to be written as a decimal."""
    given, *sides = answer.split("=")
    asked = re.search(r"\bschreibe \$?(\d+(?:\.\d+)?) ?\\?%\$? als dezimal", _low(prompts[0]))
    if asked is None or given != f"{asked.group(1)}%" or not sides or not re.fullmatch(_NUMBER, sides[-1]):
        return
    if all(worded_form.value_of(side) == worded_form.value_of(given) for side in sides):
        yield sides[-1]


_SAME_NAME = re.compile(r"([a-z]{2})=([^=;]+?)(?:;| (?:oder|or|ou|o|oppure|und|and|et|e) )\1=([^=;]+)")


def _same_name(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`AC=14;AC=6` as `AC=14;6`."""
    said = _SAME_NAME.fullmatch(answer)
    if said is not None:
        yield f"{said.group(1)}={said.group(2)};{said.group(3)}"


_NO_MATERIAL = frozenset("chaque leurs cette autres their these every other queste questo altre altri jeder andere".split())
_MATERIAL = re.compile(r"(\d+) ([^\W\d_]+)( (?:of |de |di |d')?[^\W\d_]+)")


def _material(answer: str, prompts: list[str]) -> Iterator[str]:
    """`34 Blätter Papier` as `34 Blätter`, where the prompt gives `52 Blätter Papier` and no
    other ones, and asks how many `Blätter`."""
    said = _MATERIAL.fullmatch(answer)
    if said is None:
        return
    number, noun, of = said.groups()
    material = of.split(" ")[-1].removeprefix("d'")
    if (
        noun in {"von", "of", "de", "di"}
        or asked_form.unit_written(noun) is not None  # `7697 Tonnen Abfall` of which one part is asked for
        or len(material) < 5
        or material in _NO_MATERIAL
    ):
        return
    for prompt in prompts:
        # In German two nouns, not `7 Blumen rot`; elsewhere with `of`, `de`, `di`.
        german = re.search(rf"\d {noun}{of}\b", prompt, re.IGNORECASE)
        if german is None or not (re.match(r" (?:of |de |di |d')", of) or re.search(r"\d [A-ZÄÖÜ]\w+ [A-ZÄÖÜ]", german.group(0))):
            continue
        if len(re.findall(rf"\b{material}\b", _low(prompt))) != 1:
            continue  # `22 Personen Schrauben und 10 Muttern herstellen`
        given = re.findall(rf"\b{noun}\b((?: (?:of |de |di |d')?[^\W\d_]+)?)", _low(prompt).replace(_question(prompt), ""))
        if set(given) == {of} and re.search(rf"\b(?:wie viele|how many|combien de|quanti|quante) {noun}\b(?!{of})", _question(prompt)):
            yield f"{number} {noun}"


def _sample(answer: str, prompts: list[str]) -> Iterator[str]:
    """`50 Schüler` for the size of a sample of them."""
    said = re.fullmatch(r"(\d+) ([^\W\d_][\w ]*[^\W\d_]{3})", answer)
    if said is None or not re.search(r"\bwie gross ist der stichprobenumfang\b", _question(prompts[0])):
        return
    if asked_form.unit_written(said.group(2)) is not None:
        return
    for prompt in prompts:
        for number, counted in re.findall(r"\b(\d+) ([^\W\d_]+(?: [^\W\d_]+){0,2})", _low(prompt)):
            if number == said.group(1):
                continue  # `werden 50 ausgewählt`
            words, nouns = said.group(2).split(), counted.split()
            if words[-1] in {"und", "and"}:
                continue
            starts = (0, 2) if len(nouns) == 3 and nouns[1] in {"und", "and", "et", "e"} else (0,)
            if any(
                len(nouns) >= at + len(words)
                and all(re.fullmatch(rf"{word}n?", noun) for word, noun in zip(words, nouns[at:], strict=False))
                for at in starts
            ):
                yield said.group(1)
                return


_ROOTS_TOGETHER = re.compile(
    r"x_?([12])\+x_?(?!\1)[12]=([^=;]+?)(?:;|, | (?:und|and|et|e) )x_?([12])(?:·| ?)x_?(?!\3)[12]=([^=;]+)"
)


def _of_the_roots(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x1+x2=5;x1·x2=6` where the sum and the product of the roots are asked for."""
    said = _ROOTS_TOGETHER.fullmatch(answer)
    if said is not None and _SUM_AND_PRODUCT.search(_question(prompts[0])):
        yield f"{said.group(2)};{said.group(4)}"


_TWO_TERMS = re.compile(r"\bsumme aus dem (\d+)\.und dem (\d+)\.glied\b")


def _two_terms(answer: str, prompts: list[str]) -> Iterator[str]:
    """`a_1+a_4=8` for the sum of the first and the fourth term."""
    asked = _TWO_TERMS.search(_question(_ordinals_joined(prompts[0])))
    said = re.fullmatch(r"a_?(\d+)\+a_?(\d+)=(.+)", answer)
    if asked is not None and said is not None and set(said.groups()[:2]) == set(asked.groups()):
        yield said.group(3)


_GIVEN_LETTER = re.compile(r"\$([a-z])\s*=\s*(-?(?:\d+(?:\.\d+)?|\\frac\{\d+\}\{\d+\}))\$")
_TERM = re.compile(r"[\da-z+\-·()^. ]+")


def _term_at(term: str, values: dict[str, str]) -> Fraction | None:
    """What a term comes to with a value for each of its letters."""
    text = re.sub(r"[a-z]", lambda letter: f"({values.get(letter.group(0), letter.group(0))})", term)
    return worded_form.value_of(text)


def _simplified(answer: str, prompts: list[str]) -> Iterator[str]:
    """`3xy^2=6` and `3xy^2;6` for a term in `$x$` and `$y$` that is the same one and comes to 6
    at the prompt's values."""
    if re.search(r"\bvereinfache\b", _low(prompts[0])):
        answer = re.sub(r" ?(?:;|, ) ?", "=", answer, count=1)
    if "=" not in answer:
        return
    term, *between, result = answer.split("=")
    terms = [formula for formula in re.findall(r"\$([^$]+)\$", prompts[0]) if "=" not in formula and re.search("[a-z]", formula)]
    given = {letter: _plain(value) for letter, value in _GIVEN_LETTER.findall(prompts[0])}
    if (
        len(terms) != 1 or not given or not _TERM.fullmatch(term) or not re.search("[a-z]", term)
        or not re.fullmatch(_NUMBER, result) or "berechne" not in _low(prompts[0])
    ):
        return
    asked = _plain(terms[0])
    if set(re.findall("[a-z]", asked)) != given.keys() or not set(re.findall("[a-z]", term)) <= given.keys():
        return
    # Two terms that agree this often are the same one.
    places = [{letter: str(at + 7 * at * index + 2) for index, letter in enumerate(given)} for at in (1, 2, 3, 5)]
    if any((value := _term_at(term, at)) is None or value != _term_at(asked, at) for at in (*places, given)):
        return
    if all(worded_form.value_of(side) == worded_form.number(result) for side in between) and (
        _term_at(term, given) == worded_form.number(result)
    ):
        yield result


_NOT_THIS = (
    r"(?:(?:ist |is |est |è )?(?:ungleich|nicht(?: gleich)?|not(?: equal to)?|unequal to|different from|différente? de|diverso da)"
    r"|muss ungleich|does not equal|must (?:not equal|be different from)|doit être différente? de|deve essere divers[oa] da"
    r"|n'est pas(?: égale? à)?|non è(?: uguale a)?|darf nicht(?: gleich)?|(?:cannot|can't|must not) be(?: equal to)?"
    r"|ne (?:peut|doit) pas être(?: égale? à)?|non (?:può|deve) essere(?: uguale a)?)"
)
_ALL_BUT = (
    r"(?:(?:für |for |pour |per )?(?:alle|all|tous|toutes|tutti|tutte)((?: [^\W\d_]+){0,4})|LETTER)"
    r",? (?:ausser|except(?: for)?|but|sauf|excepté|tranne|eccetto|salvo)"
)
_ONLY_SOME = re.compile(r"\b(?:ganze|natürliche|positive|negative|integer|whole|natural|entier|naturel|positif|inter|natural|positiv)")


def _is_unequal_there(step: str, letter: str, value: str) -> bool:
    """Whether the two sides of `m-1≠0` are the same for just this value."""
    left, sign, right = step.partition("≠")
    if not sign or set(re.findall(r"[a-z]", step)) != {letter}:
        return False
    same = [_is_true(*(_worth(left, letter, at), "=", _worth(right, letter, at))) for at in (value, f"{value}+1", f"{value}-1")]
    return same == [True, False, False]


def _unequal(answer: str, key: str) -> Iterator[str]:
    """`m ist ungleich 1` and `alle ausser 1` for the author's `m≠1`."""
    wanted = re.fullmatch(r"\s*([a-z])\s*≠\s*(\d+)\s*", key)
    if wanted is None:
        return
    letter, value = wanted.groups()
    if re.fullmatch(rf"{letter} {_NOT_THIS} {value}(?: sein)?", answer):
        yield f"{letter}≠{value}"
    *steps, last = [step.strip() for step in re.split(r";|, |→|⇒", answer)]
    if steps and last == f"{letter}≠{value}" and len(steps) <= _MOST_STEPS and all(
        _is_unequal_there(step, letter, value) for step in steps
    ):
        yield last  # `m-1≠0;m≠1`
    but = re.fullmatch(rf"{_ALL_BUT.replace('LETTER', letter)} (?:{letter}=)?{value}", answer)
    if but is not None and not _ONLY_SOME.search(but.group(1) or "") and not (
        set(re.findall(r"\b[a-z]\b", but.group(1) or "")) - {letter, "i"}
    ):
        yield f"{letter}≠{value}"


_TWO_PARTS = re.compile(r"\bzerlege (\d+) in zwei teile\. ein teil ist (\d+)\b")
_CHECKED = re.compile(r"\bmit einer malrechnung\b.*\bergebnis von \$?(\d+) ?(?::|\\div) ?(\d+)\b")
_THREE_NUMBERS = re.compile(r"(\d+)([+·])(\d+)=(\d+)")


def _missing_part(answer: str, prompts: list[str]) -> Iterator[str]:
    """`2+3=5` for the part that 5 has beside 2, and `6·6=36` for 36:6 checked by a
    multiplication: the other two numbers are the prompt's."""
    text = _low(prompts[0])
    left, equals, right = _TIMES_X.sub("·", answer).partition("=")
    if equals and re.fullmatch(r"\d+", left):
        left, right = right, left
    said = _THREE_NUMBERS.fullmatch(f"{left}={right}")
    for sign, asked in (("+", _TWO_PARTS.search(text)), ("·", _CHECKED.search(text))):
        if said is None or asked is None or said.group(2) != sign:
            continue
        first, second, whole = int(said.group(1)), int(said.group(3)), int(said.group(4))
        total, given = map(int, asked.groups())
        if whole == total == (first + second if sign == "+" else first * second) and given in {first, second}:
            yield str(second if first == given else first)


_ANGLED = re.compile(r"(?:an? )?(right|acute|obtuse)[ -](?:angled(?: triangle)?|angle triangle)")


def _angled(answer: str, prompts: list[str]) -> Iterator[str]:
    """`right angled` and `a right-angled triangle`, where the kind of triangle is asked for."""
    said = _ANGLED.fullmatch(answer)
    if said is not None and written_form.asks(prompts, r"\bwas für ein dreieck\b|\bkind of triangle\b"):
        yield f"{said.group(1)}-angled"


_RULES = (
    _solves, _last_step, _with_logs, _log_by_its_power, _chosen, _solved_then, _half_the_parameter, _multiple_of, _degrees_in_a_list,
    _missing_part, _angled, _of_the_roots, _two_terms, _simplified,
    _function, _scalar_product, _percent_as_decimal, _same_name, _material, _sample,
    _steps, _condition, _side, _sizes, _change_of, _quotient_of_differences, _divisor, _by_their_places, _named_list, _for_each,
    _greatest, _made_simpler, _rounded, _decimal_first, _of_the_whole, _share_of_all, _weight,
    _at_a_time, _combined, _truth,
)


def readings(
    answer: str,
    prompts: Iterable[str],
    by_author: frozenset[tuple[str, ...]] = frozenset(),
    written: frozenset[str] = frozenset(),
    key: str = "",
) -> Iterator[str]:
    """What a normalized answer says without what stands around it. The first prompt is the
    German one; `by_author` are the names the author gives the value, `written` the answer's
    names as they were typed, `key` the author's answer."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    answer = _TYPED_ARROW.sub(" ⇒ ", answer)
    for rule in _RULES:
        yield from rule(answer, asked)
    yield from _authors_name(answer, asked, by_author)
    yield from _at_the_point(answer, asked, written)
    yield from _book_letter(answer, asked, written)
    yield from _exactly(answer, asked, key)
    yield from _unequal(answer, key)
    yield from _comes_to(answer, key.lower())


_A_POINT = re.compile(r"\s*([A-Z]['’′]*)\s*=?\s*\(\s*([-−]?\d+)\s*,\s*([-−]?\d+)\s*\)\s*")


def named_point(submitted: str) -> list[str]:
    """`B'(6, 3)` as `B'(6; 3)`. Read as typed: normalized, `6,3` is a decimal."""
    point = _A_POINT.fullmatch(submitted)
    return [] if point is None else [f"{point.group(1)}({point.group(2)}; {point.group(3)})"]

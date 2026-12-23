"""An answer that holds the right value and writes more around it (stoa-backend#772).

`asked_form` leaves out what a prompt asks for and `worded_form` reads what is said in
words. This module reads what a pupil writes around or instead of the plain value:

- **the equals sign first**: `= 4` goes on from the prompt's own calculation;
- **a mixed number**: `35 1/2` is `35.5` and `71/2`, unless the prompt wants a fraction or a
  decimal or shows that very mixed number;
- **a solution set**: `L={1; 2}` where solutions are asked for;
- **a root** as LaTeX or in words: `2\\sqrt{2}`, `2 Wurzel 2` are `2√2`;
- **a calculation with units** that is true: `150 g + 150 g = 300 g`, `2 t = 2000 kg`,
  `360° : 60° = 6`, `20/80 = 25%`; a false one, or one with another unit, stays wrong;
- **`≈` for `=`**, where the prompt works with a rounded value;
- **the time of day** with its preposition, where a time of day is asked for;
- **the words of the question**: `noch 45 Sekunden`, `3 mehr`, `6 übrig`, `7 each`, each only
  where the prompt asks for that;
- **a direction** the question names: `30 m nach Osten`, not another one;
- **a remainder**: `45 : 6 = 7 Rest 3`, if it is true;
- **the box** of the prompt and **the person** the question is about: `□ = 330`, `Nico: 151.40`;
- **the asked thing first**: `Summe = 12`, `Ecken: 8; Kanten: 12`, by the prompt's words. The
  values are put in the prompt's order, so exchanged names stay wrong;
- **a list joined by `und`** where the prompt asks for a semicolon;
- **a time in two units** however each is written (`1 Tag 18 h`), **francs** with their sign
  before or after, **Schüler:innen** in every spelling, a **bracket** around a fraction.

Every reading is judged like an answer, so none makes another value right. Answers come
normalized (`answer_judging.normalize_answer`).
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from fractions import Fraction
import math
import re

from stoa.services import asked_form, worded_form

_SENTENCE = re.compile(r"(?<=[.?!])\s+")


def _low(prompt: str) -> str:
    return " ".join(prompt.lower().replace("’", "'").replace("ß", "ss").split())


def _asks(prompts: list[str], pattern: str) -> bool:
    """Whether a pattern is in the question itself of any prompt, not in what is given."""
    return any(re.search(pattern, _question(prompt)) for prompt in prompts)


def _question(prompt: str) -> str:
    """The sentence with the question mark, or the last that is no remark in brackets."""
    sentences = [part for part in _SENTENCE.split(_low(prompt)) if part]
    asking = [part for part in sentences if "?" in part]
    plain = [part for part in sentences if not part.startswith("(")]
    return (asking or plain or [""])[-1]


# --- the plain value with a sign around it -------------------------------------------------

_BRACKETED_FRACTION = re.compile(r"(-?)\((-?)(\d+)(?:/(\d+)\)|\)/(\d+))")
# `2/(-3)`, `2/-3`: the sign of a fraction under its bar.
_NEGATIVE_BELOW = re.compile(r"(?:^|(?<=[;=]))(\d+)/(?:\(-(\d+)\)|-(\d+))(?=$|;)")
# `(-3);(-7)`, `x=(-3)`.
_BRACKETED_NEGATIVE = re.compile(r"(?:^|(?<=[;=]))\((-\d+(?:\.\d+)?)\)(?=$|;)")
# `BF=13, EC=7`: between two named values a comma parts them.
_BETWEEN_NAMED = re.compile(r" ?, ?(?=(?:∠ ?)?[^\W\d_][\w']*=)")
# `64°;42'` for the angle `$a^{\circ}b'$`.
_DEGREES_AND_MINUTES = re.compile(r"((?:[a-z]=)?\d+)°?;((?:[a-z]=)?\d+)'?")
_ARTICLE_OF_PERCENT = re.compile(r"(?:il |l'|les |the |die )(?=-?\d+(?:\.\d+)?%$)")


def _signs(answer: str, _prompts: list[str]) -> Iterator[str]:
    if answer.startswith("="):
        yield answer[1:]
    yield _ARTICLE_OF_PERCENT.sub("", answer)
    fraction = _BRACKETED_FRACTION.fullmatch(answer)
    if fraction is not None and not (fraction.group(1) and fraction.group(2)):
        sign, inner, numerator, inside, outside = fraction.groups()
        yield f"{sign or inner}{numerator}/{inside or outside}"
    yield _NEGATIVE_BELOW.sub(
        lambda match: f"-{match.group(1)}/{match.group(2) or match.group(3)}", answer
    )
    yield _BRACKETED_NEGATIVE.sub(r"\1", answer)
    yield _BETWEEN_NAMED.sub(";", answer)
    parts = _DEGREES_AND_MINUTES.fullmatch(answer)
    if parts is not None and any("'" in prompt and "circ" in prompt for prompt in _prompts):
        yield f"{parts.group(1)};{parts.group(2)}"


# --- mixed numbers -------------------------------------------------------------------------

_MIXED = re.compile(r"(?:^|(?<=[;=]))(-?)(\d{1,4}) (\d{1,3})/(\d{1,3})(?=$|[;°%]| [^\W\d])")
_WANTS_ANOTHER_FORM = re.compile(
    r"dezimal|\bbruch\b|brüche\b|decimal|décimal|\bfraction|frazione|unecht", re.IGNORECASE
)
_SHOWN_MIXED = re.compile(r"(\d+)\s*\\[dt]?frac\s*\{(\d+)\}\{(\d+)\}|(\d+) (\d+)/(\d+)")


def _mixed(answer: str, prompts: list[str]) -> Iterator[str]:
    if not _MIXED.search(answer) or any(map(_WANTS_ANOTHER_FORM.search, prompts)):
        return
    shown = {
        tuple(filter(None, match.groups()))
        for prompt in prompts
        for match in _SHOWN_MIXED.finditer(prompt)
    }
    values = [match.groups() for match in _MIXED.finditer(answer)]
    if any(
        value[1:] in shown
        or value[1] == "0"
        or not 0 < int(value[2]) < int(value[3])
        or math.gcd(int(value[2]), int(value[3])) > 1
        for value in values
    ):
        return

    def value_of(match: re.Match[str]) -> Fraction:
        return Fraction(int(match.group(2)) * int(match.group(4)) + int(match.group(3)),
                        int(match.group(4)))

    yield _MIXED.sub(lambda match: f"{match.group(1)}{value_of(match)}", answer)
    if all(1000 % int(value[3]) == 0 for value in values):
        yield _MIXED.sub(lambda match: f"{match.group(1)}{float(value_of(match)):g}", answer)


# --- solution sets ---------------------------------------------------------------------------

_SET = re.compile(r"(?:(?:l|s|x)=|x∈|x ∈ ?)?\{([^{}]+)\}")
_ASKS_SOLUTIONS = (
    r"\blöse\b|\blösung|\bfür welche|\bwelche (?:\w+ )?(?:zahl|werte)|\bsolve\b|\bsolution"
    r"|\bgleichung|\bungleichung"
)


def _solution_set(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _SET.fullmatch(answer)
    if match is None or any(map(asked_form.counts_things, prompts)):
        return
    if any(re.search(_ASKS_SOLUTIONS, _low(prompt)) for prompt in prompts):
        yield match.group(1)


# --- roots -------------------------------------------------------------------------------------

_LATEX_ROOT = re.compile(r"\\sqrt ?(?:\{(\w+(?:\.\d+)?)\}|(\d))")
_ROOT_WORD = re.compile(
    r"(?:^|(?<=[\d=] )|(?<==))(?:(?:die |the |la )?(?:quadrat)?wurzel(?: aus| von)?|(?:the )?"
    r"(?:square )?root(?: of)?|(?:la )?racine(?: carrée)?(?: de)?|(?:la )?radice(?: quadrata)?"
    r"(?: di)?) (?=\d+(?:$|;))"
)


def _roots(answer: str, _prompts: list[str]) -> Iterator[str]:
    said = _LATEX_ROOT.sub(lambda match: f"√{match.group(1) or match.group(2)}", answer)
    if said != answer:
        yield said.replace("$", "").strip()
    said = _ROOT_WORD.sub("√", answer)
    if said != answer:
        yield re.sub(r"(?<=\d) (?=√)", "", said)


# --- calculations with units ---------------------------------------------------------------------

#: A unit and how much it is of the first one of its kind.
_UNITS: dict[str, tuple[str, Fraction]] = {
    unit: (kind, Fraction(size))
    for kind, sizes in {
        "length": "mm 1 cm 10 dm 100 m 1000 km 1000000",
        "area": "mm2 1 cm2 100 dm2 10000 m2 1000000 ha 10000000000 km2 1000000000000",
        "volume": "mm3 1 cm3 1000 ml 1000 cl 10000 dl 100000 dm3 1000000 l 1000000 hl 100000000 "
        "m3 1000000000",
        "mass": "mg 1 g 1000 kg 1000000 t 1000000000",
        "time": "s 1 min 60 h 3600 d 86400",
        "money": "chf 1",
        "angle": "° 1",
    }.items()
    for unit, size in zip(sizes.split()[::2], sizes.split()[1::2], strict=True)
}
_DAYS = frozenset("d j gg tag tage tagen day days jour jours giorno giorni".split())
_NUMBER_WITH_UNIT = re.compile(r"(\d+(?:\.\d+)?) ?([^\W\d_]+[23]?|°)")
#: What two values of one kind divided come to.
_RATIO = "ratio"
_LONGEST_CALCULATION = 80
_NUMBER = r"-?\d+(?:\.\d+)?(?:/\d+)?"


def _unit(word: str) -> str | None:
    return "d" if word in _DAYS else asked_form.unit_written(word)


def _calculated(answer: str, prompts: list[str]) -> Iterator[str]:
    if len(answer) > _LONGEST_CALCULATION:
        return
    parts = re.sub(r"\bfr\.", "fr", answer.replace("÷", ":")).split("=")
    result = re.fullmatch(rf"({_NUMBER})(.*)", parts[-1])
    # `48÷2` and `20/80=0.25=25%`: each side has to come to the result.
    if len(set(parts)) < max(2, len(parts)) or result is None or result.group(1).endswith("/0"):
        return
    number, rest = Fraction(result.group(1)), result.group(2).strip()
    said = _unit(rest) if rest else None
    for side in parts[:-1]:
        value = _worth(side)
        if value is None:
            return
        amount, kind = value
        if kind is None:
            if not (amount == number or (rest == "%" and amount * 100 == number)):
                return
        elif kind == _RATIO:
            if rest or amount != number:
                return
        elif said is None or said not in _UNITS or _UNITS[said][0] != kind:
            return
        elif amount != number * _UNITS[said][1]:
            return
    if len(parts) == 2 and _worth(parts[0]) == (number, None) and re.fullmatch(_NUMBER, parts[0]):
        return  # `5=5`
    yield parts[-1]


# How two units with a rate go together: `340 m/s · 3 s` are metres.
_RATES = {
    ("m/s", "·", "s"): "m", ("s", "·", "m/s"): "m", ("m", ":", "s"): "m/s", ("m", ":", "m/s"): "s",
    ("km/h", "·", "h"): "km", ("h", "·", "km/h"): "km", ("km", ":", "h"): "km/h",
    ("km", ":", "km/h"): "h",
}
_WITH_RATE = re.compile(
    r"(\d+(?:\.\d+)?) ?([^\W\d_]+(?:/[hs])?) ?([·:]) ?(\d+(?:\.\d+)?) ?([^\W\d_]+(?:/[hs])?)"
    r"=(\d+(?:\.\d+)?) ?([^\W\d_]+(?:/[hs])?)"
)


def _with_rate(answer: str, _prompts: list[str]) -> Iterator[str]:
    match = _WITH_RATE.fullmatch(answer.replace("÷", ":"))
    if match is None:
        return
    a, first, sign, b, second, result, unit = match.groups()
    if _RATES.get((first, sign, second)) != unit or (sign == ":" and not Fraction(b)):
        return
    value = Fraction(a) * Fraction(b) if sign == "·" else Fraction(a) / Fraction(b)
    if value == Fraction(result):
        yield f"{result} {unit}"


_REST = r"(?:rest|remainder|reste|resto|r)"
_WITH_REST = re.compile(rf"(\d+):(\d+)=(\d+) {_REST} ?(\d+)")
_QUOTIENT_AND_REST = re.compile(rf"(?:quotient|quoziente)?[ :=]*(\d+)[;,] ?{_REST}[ :=]*(\d+)")


def _rest(answer: str, prompts: list[str]) -> Iterator[str]:
    """`45 : 6 = 7 Rest 3` and `Quotient 7; Rest 3` where both are asked for."""
    if not re.search(r"\brest\b|\bübrig", _low(prompts[0])):
        return
    match = _WITH_REST.fullmatch(answer.replace("÷", ":"))
    if match is not None:
        whole, by, quotient, rest = map(int, match.groups())
        if rest < by and whole == by * quotient + rest:
            yield f"{quotient};{rest}"
            yield f"{quotient} rest {rest}"
        return
    match = _QUOTIENT_AND_REST.fullmatch(answer)
    if match is not None:
        yield f"{match.group(1)};{match.group(2)}"


def _worth(side: str) -> tuple[Fraction, str | None] | None:
    """What a side of a calculation comes to, and the kind of its unit: `2·150 g` is
    `(300000, "mass")`; `None` where the units do not go together."""
    kinds: set[str] = set()
    known = True

    def number(match: re.Match[str]) -> str:
        nonlocal known
        unit = _unit(match.group(2))
        if match.group(2) == "x":
            return match.group(0)
        if unit is None or unit not in _UNITS:
            known = False
            return match.group(0)
        kinds.add(_UNITS[unit][0])
        return f"({Fraction(match.group(1)) * _UNITS[unit][1]})"

    plain = _NUMBER_WITH_UNIT.sub(number, side)
    if not known or len(kinds) > 1 or not re.fullmatch(r"[\d.+\-·:/() x]+", plain):
        return None
    value = worded_form.value_of(plain)
    if value is None or not kinds:
        return None if value is None else (value, None)
    # A sum has the unit in every term, a product once; two of a kind divided have none.
    terms = re.split(r" ?[+\-] ?", side)
    counts = [len([m for m in _NUMBER_WITH_UNIT.finditer(term) if m.group(2) != "x"])
              for term in terms]
    if set(counts) == {1} and not re.search(r"[:/] ?\(?\d+(?:\.\d+)? ?[^\W\d_°]", side):
        return value, kinds.pop()
    if counts == [2] and re.fullmatch(r"[^:/·x]+[:/][^:/·x]+", side):
        return value, _RATIO
    return None


_WORKS_ROUNDED = re.compile(
    r"\bungefähr\b|\brund(?:e|en|et)?\b|\bgerundet\b|\\approx|≈|\babout\b", re.IGNORECASE
)


def _about(answer: str, prompts: list[str]) -> Iterator[str]:
    if "≈" in answer[1:] and any(map(_WORKS_ROUNDED.search, prompts)):
        yield re.sub(r" ?≈ ?", "=", answer)


# --- times --------------------------------------------------------------------------------------------

_ASKS_CLOCK = r"\bum (?:wie ?viel uhr|welche (?:uhr)?zeit)|\bwann\b|\bwelche uhrzeit"
_CLOCK = re.compile(
    r"(?:um |at |à |alle ore |alle |ore )?(\d{1,2})(?:([:.])| ?(?:h|uhr) ?)(\d{1,2})(?: ?(?:uhr|h))?"
)
_TWO_TIMES = re.compile(
    r"(\d+) ([^\W\d_]+)(?:,? |,? (?:und|and|et|e) )(\d+) ([^\W\d_]+)"
)


_LONG = {"d": "tage", "h": "stunden", "min": "minuten", "s": "sekunden"}


def _times(answer: str, prompts: list[str]) -> Iterator[str]:
    clock = _CLOCK.fullmatch(answer)
    if clock is not None and _asks(prompts, _ASKS_CLOCK) and int(clock.group(3)) < 60:
        hour, point, minute = clock.groups()
        yield f"{hour}{point or ':'}{minute}"
        if point != ".":  # `8.20` is `8.2` by now, no longer to be told from `8:02`
            yield f"{hour}.{int(minute):02}"
    two = _TWO_TIMES.fullmatch(answer)
    if two is not None:
        first, second = _unit(two.group(2)), _unit(two.group(4))
        if (first, second) in {("d", "h"), ("h", "min"), ("min", "s")}:
            yield f"{two.group(1)} {first} {two.group(3)} {second}"
            yield f"{two.group(1)} {_LONG[first]} {two.group(3)} {_LONG[second]}"
            if two.group(1) == "1" and first == "d":
                yield f"1 tag {two.group(3)} stunden"
    days = re.fullmatch(r"(-?\d+(?:\.\d+)?) (d|j|gg)", answer)
    if days is not None:
        # Every exercise is stored in German.
        yield f"{days.group(1)} tage"


# --- the words of the question ----------------------------------------------------------------------------

_SAID_WITH = (
    (
        r"\bnoch\b|\bfehl(?:t|en)\b|\bbis\b(?! ?(?:\$|\d|zur\b|zum\b|und\b))|\bhelfen\b|\bzusätzlich", r"noch |encore |ancora |another ",
        r" (?:more|noch|de plus|in più)",
    ),
    (r"\bmehr\b(?! als \$?\d)", "", r" (?:mehr|more|de plus|in più)"),
    (r"\bweniger\b(?! als \$?\d)", "", r" (?:weniger|less|fewer|de moins|in meno)"),
    (
        r"\bübrig\b|\bbleib(?:t|en)\b",
        r"(?:es bleiben |es bleibt |il (?:en )?reste |ne restano |restano |ne resta )",
        r" (?:übrig|left|left over|restants?|restantes?|rimasti|rimaste|rimanenti)",
    ),
    (r"\bjede[rsnm]?\b|\bje\b|\bpro\b", r"je |jeweils ", r" (?:each|chacune?|ciascun[oa]|je)"),
    (r"\bfür wie ?viele|\bwie lange?\b", r"für |for |pendant |per ", ""),
)


def _question_words(answer: str, prompts: list[str]) -> Iterator[str]:
    for asks, before, after in _SAID_WITH:
        if not _asks(prompts[:1], asks):
            continue
        said = re.sub(rf"^(?:{before})(?=\d)", "", answer) if before else answer
        if said == answer and after:
            # Last, or right after the number: `3 boutons de plus`, `45 more seconds`.
            said = re.sub(rf"(?<=[\w.])(?:{after})$|(?<=\d)(?:{after})(?= )", "", answer, count=1)
        if said != answer:
            yield said


# `30 m nach Osten`: the direction the question itself names, in any of its words.
_DIRECTIONS = {
    word: number
    for number, words in enumerate((
        "nach norden|nördlich|north|northwards|to the north|au nord|vers le nord|a nord|verso nord",
        "nach süden|südlich|south|southwards|to the south|au sud|vers le sud|a sud|verso sud",
        "nach osten|östlich|east|eastwards|to the east|à l'est|vers l'est|a est|verso est",
        "nach westen|westlich|west|westwards|to the west|à l'ouest|vers l'ouest|a ovest|verso ovest",
        "nach rechts|right|to the right|à droite|vers la droite|a destra|verso destra",
        "nach links|left|to the left|à gauche|vers la gauche|a sinistra|verso sinistra",
        "nach oben|up|upwards|vers le haut|in alto|verso l'alto",
        "nach unten|down|downwards|vers le bas|in basso|verso il basso",
    ))
    for word in words.split("|")
}
_DIRECTED = re.compile(rf"(\S.*?) ({'|'.join(sorted(_DIRECTIONS, key=len, reverse=True))})")


def _direction(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _DIRECTED.fullmatch(answer)
    if match is None:
        return
    question = _question(prompts[0])
    asked = {number for word, number in _DIRECTIONS.items() if re.search(rf"\b{word}\b", question)}
    if asked == {_DIRECTIONS[match.group(2)]}:
        yield match.group(1)


# The preposition of `Bei welchem Bild?`, `In welchem Fall?` in the reader's language.
_ASKS_WHERE = r"\b(?:bei|in|auf|an) welche[mrn]\b"
_WHERE = re.compile(
    r"(?:(?:beim|bei|im|in der|in|am|an|auf dem|auf der|auf|nella|nello|nel|alla|al|sulla|sul|dans"
    r"|sur|à|au|on|at) (?:der |dem |the |la |le |il |l')?|(?:nell|all|sull)')(?=\S)"
)


def _where(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _WHERE.match(answer)
    if match is not None and _asks(prompts[:1], _ASKS_WHERE):
        yield answer[match.end() :]


# --- the asked thing first ------------------------------------------------------------------------------------

_NAMED_ITEM = re.compile(r"([^\W\d_][^=:;\d]*?)(?: ?[=:] ?| (?=-?\d))([^=:;]+)")
_BOX = re.compile(r"□|\\square|\\Box")
_ASKED_THING = (
    r"\b(?:ist|sind|beträgt|berechne|bestimme|is|are|calculate|find|determine|est|sont|calcule"
    r"|trouve|détermine|è|sono|calcola|trova|determina)(?: dann)? "
    r"(?:(?:der|die|das|den|the|le|la|il|lo) |l')?{}(?![\w-])"
)


def _box(answer: str, prompts: list[str]) -> Iterator[str]:
    """`□=330` where the number in the one box is asked for."""
    if answer.startswith("□=") and re.search(
        r"□|\\square|kästchen|gehört|fehl", _question(prompts[0])
    ) and any(len(_BOX.findall(re.sub(r"[^$]*\?", "", prompt))) <= 1 for prompt in prompts):
        yield answer[2:]


def _whose(answer: str, prompts: list[str]) -> Iterator[str]:
    """`Nico=151.4 fr` to `How much money does Nico get?`: the one person in the question."""
    match = re.fullmatch(r"([^\W\d_]{3,}) ?[=:] ?(\d[^=:;]*)", answer)
    if match is None or _asks(prompts[:1], r"\bum wie viel|\bals\b"):
        return  # `Um wie viel ist Nicos Varianz grösser als Leas?`
    for prompt in prompts[1:]:
        # Only in German do other nouns have a capital.
        asking = [part for part in _SENTENCE.split(" ".join(prompt.split())) if "?" in part]
        people = set(re.findall(r"(?<=[^.?!:«] )[A-ZÀ-Ü][a-zà-ü]{2,}\b", asking[-1])) if asking else set()
        if {name.lower() for name in people} == {match.group(1)} and not re.search(
            rf"wie viele? {match.group(1)}", _low(prompts[0])
        ):
            yield match.group(2)


def _asked_thing(answer: str, prompts: list[str]) -> Iterator[str]:
    items = [_NAMED_ITEM.fullmatch(item.strip()) for item in answer.split(";")]
    if not all(items):
        return
    named = [(item.group(1), item.group(2)) for item in items if item]
    if any(len(name) < 3 for name, _value in named):
        return
    if len(named) == 1:
        name, value = named[0]
        # `höchstens 5` says something else than `Summe: 5`.
        if re.search(r"[=:]", answer) and _asks(prompts, _ASKED_THING.format(re.escape(name))):
            yield value
        return
    for prompt in prompts:
        orders = set()
        for sentence in {_question(prompt), *_SENTENCE.split(_low(prompt))}:
            found = [[m.start() for m in re.finditer(rf"\b{re.escape(name)}\b", sentence)]
                     for name, _value in named]
            # Each once, so that the sentence has one order of them.
            if all(len(places) == 1 for places in found) and len({p[0] for p in found}) == len(named):
                orders.add(tuple(sorted(range(len(named)), key=lambda index: found[index][0])))
        if len(orders) == 1:
            yield ";".join(named[index][1] for index in orders.pop())


_CHANCE_OF = re.compile(r"p\((?:x=)?([^\W\d_][^()=]+)\)=(.+)")


def _chance(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(Kopf)=0.5` to `die Wahrscheinlichkeit für Kopf`."""
    match = _CHANCE_OF.fullmatch(answer)
    if match is not None and _asks(
        prompts, rf"(?:für|of|de|d'|di|that|dass) ?(?:\w+ )?{re.escape(match.group(1))}(?![\w-])"
    ) and _asks(prompts, r"wahrscheinlichkeit|probab"):
        yield match.group(2)


# --- lists, money, people, units ---------------------------------------------------------------------------------

_ASKS_SEMICOLON = re.compile(r"semikolon|strichpunkt", re.IGNORECASE)
_JOINS = re.compile(r"(?<=\S) (?:und|and|et|e) ?(?=-?[\d(√]|(?:chf|fr\.?) \d|[^\W\d_]\w?=)")
_FRANCS = re.compile(r"(?:chf|s?fr\.?) (\d+(?:\.\d+)?)|(\d+(?:\.\d+)?) (?:chf|s?fr\.?)")
_PEOPLE = re.compile(r"(\d+ [^\W\d_]{4,})[*·:/_]innen")
_PEOPLE_TWICE = re.compile(r"(\d+) (\w{4,}?)(innen)? (?:und|/) ?(\w{4,}?)(innen)?")
_NEWTON_METRES = re.compile(
    r"(-?\d+(?:\.\d+)?) (?:n·m|newton·?-?(?:meter|metern|metres|meters|mètres?)"
    r"|newton (?:metres|meters|mètres?|metri|metro))"
)


def _lists(answer: str, prompts: list[str]) -> Iterator[str]:
    if any(map(_ASKS_SEMICOLON.search, prompts)):
        yield _JOINS.sub(";", answer)


def _other_words(answer: str, prompts: list[str]) -> Iterator[str]:
    francs = _FRANCS.fullmatch(answer)
    if francs is not None:
        yield f"{francs.group(1) or francs.group(2)} franken"
        yield f"{francs.group(1) or francs.group(2)} fr"
    people = _PEOPLE.fullmatch(answer)
    if people is not None:
        yield people.group(1)
        yield f"{people.group(1)}innen"
    twice = _PEOPLE_TWICE.fullmatch(answer)
    if twice is not None and twice.group(2) == twice.group(4) and (
        bool(twice.group(3)) != bool(twice.group(5))
    ):
        yield f"{twice.group(1)} {twice.group(2)}"
    work = _NEWTON_METRES.fullmatch(answer)
    if work is not None and not any(re.search(r"\bnm\b|nanomet", prompt) for prompt in prompts):
        yield f"{work.group(1)} nm"


_RULES = (
    _signs, _mixed, _solution_set, _roots, _calculated, _with_rate, _rest, _about, _times,
    _question_words, _direction, _where, _box, _whose, _asked_thing, _chance, _lists, _other_words,
)


def readings(answer: str, prompts: Iterable[str]) -> list[str]:
    """What a normalized answer says without what is written around it; never the answer
    itself. The first prompt is the German one every exercise is stored in."""
    asked = list(dict.fromkeys(prompts)) or [""]
    found: dict[str, None] = {}
    for rule in _RULES:
        found.update(dict.fromkeys(rule(answer, asked)))
    found.pop(answer, None)
    return list(found)

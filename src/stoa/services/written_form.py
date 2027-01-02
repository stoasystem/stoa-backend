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
  before or after, **Schüler:innen** in every spelling, a **bracket** around a fraction;
- **a logarithm** or **a common multiple** that is true: `log2(8) = 3`, `kgV(4,6) = 12`;
- **two steps** where the prompt asks for both and both are right: `3x+4=22; x=6`;
- **the prompt's own word** for all it counts: `35 rote Blumen`, not `35 gelbe Blumen`;
- **money**: `40-6=CHF 34`, `10 Fr. 80 Rp.`, `1.50 Fr. pro Setzling` where the price of one is
  asked for;
- **the value of the variable** (`pour x=3`) and **the period** (`0.16 kWh pro Tag`) asked for;
- **radians** written out, where the author lists `rad`;
- **the asked angle** by its name in the question: `Zentriwinkel = 120°`, `angolo = 81°`;
- **a part of a unit** as a prompt writes it (`12/5 of a litre`), and **a number after its
  letter**: `x·2-5` is `2x-5`;
- **how many times**: `8x`, `×9`, `mal 9`, `2-mal; 1.25-mal`;
- **a binomial coefficient** in a calculation that is true: `C(8,2)=28`, `C(4,2)·2^2=24`; `A(7,3)=210` too;
- **the numbers** of the prompt's questions: `(1) 16; (2) 12`;
- **the words next to a gap**: `malte ich` for `Gestern ___ ich.`, not `malte er`;
- **the dimension** asked for (`35 m hoch`) and **a times sign** before a letter (`5+5*i`);
- **how far** something is (`30 m entfernt`, `30 m from the square`) and **where** a curve rests
  (`bei y=2`), by the question's own place and axis;
- **the event** of the question: `P(rot, blau)`, `P(RB)`, `P(defekt)`, `P(K1|R)`, not the other
  way round;
- **a chance** of more or less than a number (`P(X>7)`) or of a colour by its letter (`P(R)`), and
  **the word that says which ones** without its noun: `12 rote`, not `12 blaue`;
- **a weight** as `W` for English and `P` for French and Italian readers;
- **a fraction** for a decimal key, where the prompt does not ask for the decimal.

Every reading is judged like an answer, so none makes another value right. Answers come
normalized (`answer_judging.normalize_answer`).
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from decimal import Decimal
from fractions import Fraction
import math
import re

from stoa.services import asked_form, asked_name, worded_form

_SENTENCE = re.compile(r"(?<=[.?!])(?<!\bi\.e\.)(?<!\be\.g\.)\s+")


def _low(prompt: str) -> str:
    return " ".join(prompt.lower().replace("’", "'").replace("ß", "ss").split())


def _asks(prompts: list[str], pattern: str) -> bool:
    """Whether a pattern is in the question itself of any prompt, not in what is given."""
    return any(re.search(pattern, _question(prompt)) for prompt in prompts)


def _question(prompt: str) -> str:
    """The sentence with the question mark, or the last that is no remark in brackets."""
    # `damit sie 96 Fr. einnimmt?`: the dot ends no sentence.
    prompt = re.sub(r"\bFr\.\s(?=[a-zäöüàéè\d?])", "Fr ", prompt)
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
    parts = re.sub(r"\bfr\.", "fr", worded_form.part_of(answer).replace("÷", ":")).split("=")
    result = re.fullmatch(rf"({_NUMBER})(.*)", parts[-1])
    # `48÷2` and `20/80=0.25=25%`: each side has to come to the result.
    if len(set(parts)) < max(2, len(parts)) or result is None or result.group(1).endswith("/0"):
        return
    number, rest = worded_form.number(result.group(1)), result.group(2).strip()
    if rest[:1] in {"^", "·"}:
        return  # `2^1=2^3`: the last side is no result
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
    if (size := re.fullmatch(r"\|([\d.+\-·:/() ]+)\|", side)) is not None:
        value = worded_form.value_of(size.group(1))  # `|6-2|`
        return None if value is None else (abs(value), None)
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
    if not kinds and re.search(r"[\^√]", side) and re.fullmatch(r"[\d.+\-·:/() x^√]+", side):
        value = worded_form.value_of(side)  # `100^2-3^2`
        return None if value is None else (value, None)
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

_ASKS_CLOCK = r"\bum (?:wie ?viel uhr|welche (?:uhr)?zeit)|\bwann\b|\bwelche uhrzeit|\bwie ?viel uhr ist\b"
_CLOCK = re.compile(
    r"(?:um |at |à |alle ore |alle |ore )?(\d{1,2})(?:([:.])| ?(?:h|uhr) ?)(\d{1,2})(?: ?(?:uhr|h))?"
)
_TWO_TIMES = re.compile(
    r"(\d+) ([^\W\d_]+)(?:,? |,? (?:und|and|et|e) )(\d+) ([^\W\d_]+)"
)


# `7:52 am`; a time after noon has another number in every key.
_ENGLISH_TIME = re.compile(
    r"(?P<daily>every evening,? )?(?:at )?(?P<time>.+?)(?P<later>(?: (?:every evening|in the evening|p\.?m\.?))*)"
)
# `1h30`, `1 h 30 min` where minutes are asked for: it counts where the author lists the time so.
_HOURS_AND_MINUTES = re.compile(
    r"(\d{1,2}) ?(?:h|std\.?|stunden?|hours?|heures?|or[ae]) ?(\d{1,2})(?: ?min\.?)?"
)
_BEFORE_NOON = re.compile(r"(0?[1-9]|1[01])([:.])(\d{1,2}) ?a\.?m\.?")
_IN_THE_YEAR = re.compile(
    r"(?:(?:im|das) jahre?|jahr|(?:in )?the year|year|en l'an|l'an|(?:dans )?l'année|année|en"
    r"|nell'anno|l'anno|anno|nel) (\d{3,4})"
)


_LONG = {"d": "tage", "h": "stunden", "min": "minuten", "s": "sekunden"}


def _times(answer: str, prompts: list[str]) -> Iterator[str]:
    clock = _CLOCK.fullmatch(answer)
    if clock is not None and _asks(prompts, _ASKS_CLOCK) and int(clock.group(3)) < 60:
        hour, point, minute = clock.groups()
        yield f"{hour}{point or ':'}{minute}"
        if point != ".":  # `8.20` is `8.2` by now, no longer to be told from `8:02`
            yield f"{hour}.{int(minute):02}"
    morning = _BEFORE_NOON.fullmatch(answer)
    if morning is not None and _asks(prompts, rf"{_ASKS_CLOCK}|\bwie spät ist es\b") and "24-stunden" not in _low(prompts[0]) and (
        not _asks(prompts[:1], r"\babends?\b|\bnachmittags?\b")
    ):
        yield "".join(morning.groups())
    if "mit englischen wörtern" in _low(prompts[0]) and _asks(prompts[:1], rf"(?:{_ASKS_CLOCK}).*\bjeden abend\b"):
        evening = _ENGLISH_TIME.fullmatch(answer)
        if evening is not None:
            yield evening.group("time")
    long = _HOURS_AND_MINUTES.fullmatch(answer)
    if long is not None and int(long.group(2)) < 60 and _asks(prompts[:1], r"\bwie viele minuten\b"):
        yield f"{long.group(1)} h {int(long.group(2))} min"
    year = _IN_THE_YEAR.fullmatch(answer)
    if year is not None and _asks(prompts[:1], r"\bin welchem jahr\b"):
        yield year.group(1)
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
    (
        r"\binsgesamt\b|\bzusammen\b",
        r"(?:insgesamt|zusammen|total:?|a total of|altogether|in total|in all|en tout|au total|un total de"
        r"|in tutto|in totale|un totale di) ",
        r" (?:insgesamt|zusammen|total|altogether|in total|in all|en tout|au total|in tutto|in totale)",
    ),
    (r"(?<!\bfasse )\bzusammen\b(?!\) )", r"(?:together|ensemble|insieme) ", r" (?:together|ensemble|insieme)"),
    (r"\bjede[rsnm]?\b|\bje\b|\bpro\b", r"je |jeweils ", r" (?:each|chacune?|ciascun[oa]|je)"),
    (r"\bfür wie ?viele|\bwie lange?\b", r"für |for |pendant |pour |per ", ""),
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


_TOWARDS = {
    word: number
    for number, words in enumerate((
        "norden|nord", "süden|süd|sud", "osten|est", "westen|ouest|ovest", "rechts|droite|destra", "links|gauche|sinistra",
        "oben|haut|alto", "unten|bas|basso",
    ))
    for word in words.split("|")
}


def direction_of(words: str) -> int | None:
    """The number of a direction, the same one for `westlich`, `nach Westen`, `Westen` and `west`."""
    return _DIRECTIONS.get(words, _TOWARDS.get(words))


def directions_asked(prompt: str) -> list[int]:
    """The directions a question names, in its order."""
    asked = re.sub(r"\$[^$]*\$", "$", _question(prompt))  # not `\\left(`
    words = "|".join(sorted(_DIRECTIONS, key=len, reverse=True))
    return [_DIRECTIONS[word] for word in re.findall(rf"\b(?:{words})\b", asked)]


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


# `pour x=3`, where the question asks at which value of the variable.
_ASKS_WHICH_VALUE = (
    r"\ban welcher stelle\b|\b(?:für|bei) welche[mns] (?:wert von )?\$"
    r"|\b(?:wo liegt|wie lautet|bestimme|berechne) (?:die|eine) (?:\w+ )?nullstelle\b"
)
_AT_VALUE = re.compile(
    r"(?:für|bei|wenn|for|at|when|if|pour|en|si|quand|per|in|se|quando) (?=([^\W\d_])=)"
)


def _at_value(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _AT_VALUE.match(answer)
    if match is None or not _asks(prompts[:1], _ASKS_WHICH_VALUE):
        return
    # The variable of `f(x)`, or the one named by itself.
    if re.search(rf"\({match.group(1)}\)|\${match.group(1)}(?:\$|-)", _low(prompts[0])):
        yield answer[match.end() :]


_AT_PLACE = re.compile(r"(?:bei|at|à|en|a|in) (?=(?:([a-z])=)?-?\d)")


def _where_it_rests(answer: str, prompts: list[str]) -> Iterator[str]:
    """`bei y=2` for the middle line of a sine curve, `bei 9` for a zero."""
    match = _AT_PLACE.match(answer)
    found = re.search(r"\bwo liegt die (gleichgewichtslage|nullstelle)\b", _question(prompts[0]))
    if match is not None and found is not None and match.group(1) in {
        None, "y" if found.group(1) == "gleichgewichtslage" else "x"
    }:
        yield answer[match.end() :]


_AWAY = re.compile(r"(-?\d+(?:\.\d+)? ?[^\W\d_]+)((?: [^\W\d_]\S*)*?)( entfernt| away| distante?| lontan[oa]| éloignée?)?")
_AWAY_FROM = re.compile(r" (?:away |entfernt |distante? |lontan[oa] |éloignée? )?((?:vom|von|from|de|du|d'|da|dal|dalla|dallo|dai) ?.+)")
_ASKS_HOW_FAR = re.compile(r"\bwie (?:viele (?:kilo|zenti|milli)?meter|viele k?m|viele einheiten|weit)\b.*\bentfernt\b")
_LENGTHS = frozenset("mm cm dm m km le".split())


def _how_far(answer: str, prompts: list[str]) -> Iterator[str]:
    """`30 m entfernt`, `30 m from the square`, where the question asks how far it is from there."""
    said = _AWAY.fullmatch(re.sub(r"^(?:à|a) (?=\d)", "", answer))
    if said is None or not (said.group(2) or said.group(3)) or not _ASKS_HOW_FAR.search(_question(prompts[0])):
        return
    length, start, _away = said.groups()
    unit = length.lstrip("-0123456789. ")
    if asked_form.unit_written(unit) not in _LENGTHS and not (
        re.fullmatch(r"einheit(?:en)?|units?|unités?|unità", unit) and "viele einheiten" in _question(prompts[0])
    ):
        return
    if start and start != " away":
        place = _AWAY_FROM.fullmatch(start)
        if place is None:
            return
        # `vom Dorfplatz entfernt?`, `from the square now?`, `à combien de mètres de la place`.
        there = re.escape(place.group(1))
        asked = (
            rf"\b{there} entfernt\b|\b(?:k?m|\w*m[eè]tres?|\w*meters?|\w*metri|distance|trova|unités|unità) {there}(?![\w'-])"
            rf"|\bdista\b[^?]* {there} ?[?(]"
        )
        # `is the boat from the harbour in a straight line?`, `se trouve-t-il du port ?`
        asked += (
            rf"|\bis the \w+ {there} in a straight line ?\?|\btrouve(?:-t-(?:il|elle))? {there} ?\?"
            rf"|\bsi trova (?:il |la |l')\w+ {there} ?\?"
        )
        if place.group(1).startswith("from "):
            asked += rf"|\b{there}(?: now)? ?[?(]"
        if not any(re.search(asked, _question(prompt).replace("$", "")) for prompt in prompts):
            return
    yield length


# `0.16 kWh pro Tag`, where the question asks how much it is a day.
_PERIODS = {
    "sekunde": ("sekunde|second|seconde|secondo|s", "sekündlich"),
    "minute": ("minute|minuto|min", "minütlich"),
    "stunde": ("stunde|hour|heure|ora|h", "stündlich"),
    "tag": ("tag|day|jour|giorno|d", "täglich"),
    "woche": ("woche|week|semaine|settimana", "wöchentlich"),
    "monat": ("monat|month|mois|mese", "monatlich"),
    "jahr": ("jahr|year|an|année|anno", "jährlich"),
}
_EACH = r"(?:pro|je|am|im|in der|per|an?|par|al)"
#: `12 km/h pro Stunde`, `440 Hz pro Sekunde`: a rate already.
_A_RATE = re.compile(r"/ ?[^\W\d]|\b(?:pro|per|par|al|all|hz)\b")


def _each_period(answer: str, prompts: list[str]) -> Iterator[str]:
    question = _question(prompts[0])
    for german, (names, adverb) in _PERIODS.items():
        # `bei 40 Stück pro Tag` is given; `wie viele Tage` is another question.
        if re.search(rf"\bwie ?viele {german}", question) or not re.search(
            rf"\b(?:pro|je) {german}\b|\b{adverb}(?:e[nrs]?)?\b",
            re.sub(rf"\d[\d.,]* ?[^\s\d]+ (?:pro|je) {german}\b", "", question),
        ) and not re.search(
            rf"\b{german}(?:e?s|en)?(?:gewinn|einnahmen?|umsatz|verdienst|lohn|kosten|verbrauch)\b", question
        ) and not re.search(rf"\bin einem {german}\b|\bin einer {german}\b", question) and not (
            # `täglich $x$ km`, where the question is `$x$`.
            (daily := re.search(rf"\b(?:{adverb}|pro {german}) \$([a-z])\$", prompts[0], re.IGNORECASE))
            and f"${daily.group(1)}$" in question
        ):
            continue
        said = re.fullmatch(rf"((?:chf |fr\.? ?)?-?\d.*?) ?(?:/ ?|\b{_EACH} |\ball')(?:{names})", answer)
        if said is not None and _A_RATE.search(said.group(1)) is None:
            yield said.group(1)


# --- the asked thing first ------------------------------------------------------------------------------------

_NAMED_ITEM = re.compile(r"([^\W\d_][^=:;\d]*?)(?: ?[=:] ?| (?=-?\d))([^=:;]+)")
_BOX = re.compile(r"□|\\square|\\Box")
_ASKED_THING = (
    r"\b(?:ist|sind|beträgt|berechne|bestimme|is|are|calculate|find|determine|est|sont|calcule"
    r"|trouve|détermine|è|sono|calcola|trova|determina)(?: dann)? "
    r"(?:lung[ao] |la longueur d(?:e |u )|the length of |die länge |la lunghezza del(?:la )?)?"
    r"(?:(?:der|die|das|den|the|le|la|il|lo|seinen?|ihren?|its|son|sa|il suo|la sua) |l')?{}(?![\w-])"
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


# `Ist $-2a$ grösser, antworte 1, kleiner $-1$`: each word has its number.
_CODED = re.compile(r"\bgrösser, antworte 1, kleiner \$?-1\b")
_CODES = {
    word: code
    for code, words in {
        "1": "grösser|larger|greater|bigger|plus grand|maggiore",
        "-1": "kleiner|smaller|less|plus petit|minore",
        "0": "gleich|equal|égal|uguale",
    }.items()
    for word in words.split("|")
}


def _asked_thing(answer: str, prompts: list[str]) -> Iterator[str]:
    items = [_NAMED_ITEM.fullmatch(item.strip()) for item in answer.split(";")]
    if not all(items):
        return
    named = [(item.group(1), item.group(2)) for item in items if item]
    if any(len(name) < 3 for name, _value in named):
        return
    if len(named) > 1 and all(direction_of(name) is not None for name, _value in named) and (
        directions_asked(prompts[0]) or "neuen koordinaten" in _question(prompts[0])
    ):
        return  # `Osten`, `Norden` of the axes: `question_form` reads the directions asked for
    if len(named) == 1:
        name, value = named[0]
        if _CODED.search(_question(prompts[0])):
            if _CODES.get(name) == value:
                yield value  # not `larger: -1`
            return
        # `höchstens 5` says something else than `Summe: 5`.
        if re.search(r"[=:]", answer) and _asks(prompts, _ASKED_THING.format(re.escape(name))):
            yield value
        return
    for prompt in prompts:
        orders = set()
        # What is given is not asked for: `Umfang=9; Breite=6` where only one of them is in the question.
        asking = " ".join(
            {_question(prompt), *(part for part in _SENTENCE.split(_low(prompt)) if "?" in part or part.startswith("("))}
        )
        if len({re.search(rf"\b{re.escape(name)}\b", asking) is None for name, _value in named}) > 1:
            continue
        for sentence in {_question(prompt), *_SENTENCE.split(_low(prompt))}:
            found = [[m.start() for m in re.finditer(rf"\b{re.escape(name)}\b", sentence)]
                     for name, _value in named]
            # Each once, so that the sentence has one order of them.
            if all(len(places) == 1 for places in found) and len({p[0] for p in found}) == len(named):
                orders.add(tuple(sorted(range(len(named)), key=lambda index: found[index][0])))
        if len(orders) == 1:
            yield ";".join(named[index][1] for index in orders.pop())


_AN_ANGLE = frozenset({"winkel", "angle", "angolo"})
_ANGLE_WORD = re.compile(r"\b\w*winkel\b|\bangle\b|\bangolo\b")


def _asked_angle(answer: str, prompts: list[str]) -> Iterator[str]:
    """`Mittelpunktswinkel=81°`, `angolo=81°`: the one angle in the question, by its name there
    or as an angle only. `Aussenwinkel` is another one than the `Innenwinkel` asked for."""
    name, equals, value = answer.replace(":", "=", 1).partition("=")
    name = name.strip()
    asked = _question(prompts[0])
    if (
        equals
        and name in _AN_ANGLE
        and re.search(r"\bum wie viele grad schlägt (?:er|sie|es)\b[^?]*\baus ?\?", asked)
    ):
        yield value.strip()  # the angle a pointer moves by
        return
    if (
        equals
        and name in _AN_ANGLE
        and re.search(r"\bwie viele grad (?:hat|misst|beträgt)\b", asked)
        and re.search(r"winkel|\\angle", _low(prompts[0]))
        and not re.search(r"\bum wie ?viel|summe\b|\bzusammen\b|differenz|unterschied|temperatur|\bsich\b", asked)
    ):
        yield value.strip()  # `Wie viele Grad misst jeder Teil?`
        return
    if (
        not equals
        or not _ANGLE_WORD.search(name)
        or len(_ANGLE_WORD.findall(asked)) != 1
        or not re.search(r"\bwie gross ist\b|\bberechne\b|\bbestimme\b|\bwie viele grad\b", asked)
        or re.search(r"\bum wie ?viel|\bsumme\b|\w+summe\b|\bzusammen\b|\baddieren\b|\bcos\b|\bsin\b|\btan\b", asked)
        or not asked_name.may_be_degrees(prompts[0])
    ):
        return
    if name in _AN_ANGLE or _asks(prompts, rf"\b{re.escape(name)}(?![\w-])"):
        yield value.strip()


_CHANCE_OF = re.compile(r"p\((?:x=)?([^\W\d_][^()=]+)\)=(.+)")


# `P(Kopf)` is not the chance that both coins show heads.
_ANOTHER_EVENT = re.compile(
    r"\b(?:und|andere|beide|zwei|zweimal|dreimal|nicht|kein\w*|mindestens|höchstens|both|two|twice|not|no|deux|aucune?|due|nessun\w*"
    r"|at least|at most|au moins|au plus|almeno|al massimo)\b"
)


_NOT_SO = re.compile(r"(?:nicht|not|non|pas) ([^\W\d_]+)")


def _denied(event: str, questions: list[str]) -> bool:
    """`P(not yellow)`, `P(non jaune)` to the chance that a ball is not of that colour."""
    said = _NOT_SO.fullmatch(event)
    if said is None:
        return False
    adjective = re.escape(re.sub(r"(?<=\w{3})[oa]$", "", said.group(1)))
    asked = rf"\b(?:nicht|not|pas|non (?:sia|è)) {adjective}[oae]?(?![\w-])"
    return any(re.search(asked, question) for question in questions)


_COUNTED = re.compile(r"(?:genau |exactly )?([234]) (?=[^\W\d_])")
_COUNT_WORDS = {"2": "zwei", "3": "drei", "4": "vier"}


def _so_many(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(2 Kopf)=3/8` to the chance that exactly two coins show heads."""
    match = re.fullmatch(r"p\(([^()=]+)\)=(.+)", answer)
    count = _COUNTED.match(match.group(1)) if match is not None else None
    if match is None or count is None:
        return
    event = f"genau {_COUNT_WORDS[count.group(1)]} {match.group(1)[count.end():]}"
    if re.search(rf"\bwahrscheinlichkeit, dass {re.escape(event)} zeig", _question(prompts[0])):
        yield match.group(2)


_WINS = re.compile(r" (?:gewinnt|wins|gagne|vince)$")


def _chance(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(Kopf)=0.5` to `die Wahrscheinlichkeit für Kopf`."""
    match = _CHANCE_OF.fullmatch(answer)
    if match is None:
        return
    # What somebody says in the prompt is not the question.
    questions = [re.split(r"[»”\"] ", _question(prompt))[-1] for prompt in prompts]
    if re.search(r"\berwartungswert\b|varianz\b|standardabweichung\b", questions[0]):
        return
    if "wie gross ist die wahrscheinlichkeit" in questions[0] and _denied(match.group(1), questions):
        yield match.group(2)
        return
    if _ANOTHER_EVENT.search(questions[0]) and not _ANOTHER_EVENT.search(match.group(1)):
        return
    # `P(Lea gewinnt)` where her chance of winning is asked for.
    said = _WINS.sub("", match.group(1)) if "gewinn" in questions[0] else match.group(1)
    event = re.escape(said)
    adjective = re.escape(re.sub(r"(?<=\w{3})[oa]$", "", said))
    asked = re.compile(
        rf"\b(?:für|of|de|di|that|dass|che) (?:\w+ )?{event}(?![\w-])|\bd'(?:\w+ )?{event}(?![\w-])"
        rf"|\b(?:shows|sur) {event}(?![\w-])|(?<![\w-]){event} zeigt\b"
        # `dass sie mit dem Velo kommt`.
        rf"|\b(?:dem|der|den|the|le|la|il|en|in|by|à|un) {event}(?![\w-])"
        # `Leas Gewinnwahrscheinlichkeit`, `dass sie die Hütte erreicht`.
        rf"|(?<![\w-]){event}s gewinnwahrscheinlichkeit\b|\bdass (?:er|sie|es) (?:die|das) {event}(?: [^\W\d_]+)?(?=[?.]|$)"
        # `P(Misserfolg)` to `die Misserfolgswahrscheinlichkeit`.
        rf"|(?<![\w-]){event}s?wahrscheinlichkeit\b"
        # `eine rote Kugel`, `a red ball`, `une boule rouge`, `una pallina rossa`.
        rf"|\beine[nr]? {event}(?:e[nrs]?|n)? [^\W\d_]|\ban? {event} [^\W\d_]|\bun[ea]? \w+ {adjective}[oae]?(?![\w-])"
        # `eine rote zu ziehen?`, `de tirer une rouge ?`, `di estrarre una rossa?`
        rf"|\beine {event}e? zu ziehen\b|\bun[ea] {adjective}[oae]? ?(?=\?)"
        + (rf"|\b(?:eine[nr]?|an?|une?|una?) {event}(?![\w-])" if " " in said else "")
    )
    if "wahrscheinlichkeit" in _low(prompts[0]) and any(map(asked.search, questions)):
        yield match.group(2)


_COMPARED = (
    (">", r"grösser als|greater than|larger than|bigger than|more than|supérieure? à|plus grande? que|maggiore di"),
    ("<", r"kleiner als|less than|smaller than|inférieure? à|plus petite? que|minore di"),
    ("≥", r"mindestens|at least|au moins|almeno"),
    ("≤", r"höchstens|at most|au plus|al massimo"),
)
_SAYS_HOW_GREAT = re.compile(
    rf"p\((x|(?:augen)?zahl|number|nombre|numero)? ?(>=?|<=?|≥|≤|{'|'.join(words for _sign, words in _COMPARED)}) ?(\d+)\)=(.+)"
)
_ASKS_HOW_GREAT = re.compile(
    r"\bwahrscheinlichkeit, dass die (?:augen)?zahl (grösser als|kleiner als|mindestens|höchstens) (\d+) ist\b"
)

_ASKS_ONE_AT_LEAST = re.compile(r"\bwahrscheinlichkeit\b[^?]*\bmindestens ein(?:e|en|mal)?\b")


def _whole_numbers(sign: str, number: int) -> tuple[str, int]:
    """`>7` and `≥8` are the same whole numbers."""
    sign = {">=": "≥", "<=": "≤"}.get(sign) or next(
        (short for short, words in _COMPARED if re.fullmatch(words, sign)), sign
    )
    return {">": ("≥", number + 1), "<": ("≤", number - 1)}.get(sign, (sign, number))


def _so_great(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(X>7)=3/10`, `P(greater than 7)=3/10` to the chance that a number is greater than 7."""
    said, question = _SAYS_HOW_GREAT.fullmatch(answer), _question(prompts[0])
    if said is None:
        return
    if (asked := _ASKS_HOW_GREAT.search(question)) is not None:
        wanted = _whole_numbers(asked.group(1), int(asked.group(2)))
    elif _ASKS_ONE_AT_LEAST.search(question) is not None and said.group(1) in {None, "x"}:
        wanted = ("≥", 1)  # `P(X≥1)`
    else:
        return
    if _whole_numbers(said.group(2), int(said.group(3))) == wanted:
        yield said.group(4)


# How each language may begin a colour.
_COLOUR_LETTERS = {"rot": "r", "weiss": "wb", "blau": "b", "gelb": "gyj", "grün": "gv", "schwarz": "sbn"}


def _colour_letter(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(R)` to the chance of red, where no other colour of the prompt begins so."""
    said = re.fullmatch(r"p\(([a-z])\)=(.+)", answer)
    if said is None or re.search(rf"\b{said.group(1).upper()}\b", prompts[0]):
        return
    question = _question(prompts[0])
    colours = "|".join(_COLOUR_LETTERS)
    asked = re.search(
        rf"\bwahrscheinlichkeit(?: für ({colours}) ?\?|, eine ({colours})e (?:kugel )?zu ziehen\b)", question
    )
    if asked is None:
        return
    colour = asked.group(1) or asked.group(2)
    others = set(re.findall(rf"\b({colours})(?:e[nrsm]?)?\b", _low(prompts[0]))) - {colour}
    if said.group(1) in _COLOUR_LETTERS[colour] and not any(said.group(1) in _COLOUR_LETTERS[one] for one in others):
        yield said.group(2)


# `zuerst Rot und dann Blau`, `red first, then blue`, `d'abord une rouge, puis une bleue`.
_ONE_THEN_ANOTHER = re.compile(
    r"\bzuerst (\w+) und dann (\w+)|(\w+) first, then (\w+)|\bd'abord une? (\w+), puis une? (\w+)"
    r"|\bprima un[ao]? (\w+) e poi un[ao]? (\w+)"
)
_PAIR_OF_EVENTS = re.compile(r"p\(([^\W\d_]+)(?: ?[,;→-] ?|,? (?:und )?(?:dann|then|puis|poi) )([^\W\d_]+)\)=(.+)")
_PAIR_OF_LETTERS = re.compile(r"p\(([^\W\d_])([^\W\d_])\)=(.+)")
# `dass ein zufällig gewähltes Produkt defekt ist?`
_IS_SO = re.compile(r"\bdass [^,.?]*?([^\W\d]\w*) ist ?(?=[?(.]|$)|\bthat [^,.?]*\bis (?:really )?(\w+) ?(?=[?(.]|$)"
                    r"|\bqu[^,.?]*\bsoit (?:vraiment )?(\w+) ?(?=[?(.]|$)|\bche [^,.?]*\bsia (?:davvero )?(\w+) ?(?=[?(.]|$)")
# `dass die Kugel aus Kiste 1 stammt?`, `dass es von $A$ stammt?`
_FROM_WHERE = re.compile(r"(?:\b(?:aus|von|from|de la|de|dalla|da) )((?:[^\W\d_]+ \d|[a-z]))(?: stammt)? ?(?=[?(.]|$)")
_HAS_HAPPENED = re.compile(r"\bgezogen(?:es)? |\bdrawn\b|\bpicked\b|\btirée?\b|\bestratt[oa]\b|\bpositi[vf]")


def _writings(event: str) -> set[str]:
    """`rot`, `r` for an event in one word; `kiste 1`, `k1`, `k_1` for a numbered one."""
    word, _, number = event.partition(" ")
    return {event, f"{word[0]}{number}", *([f"{word[0]}_{number}"] if number else [])}


def _same_word(said: str, event: str) -> bool:
    """`rote` for `rot`, `rosso` for `rossa`."""
    return said == event or len(event) > 2 and re.fullmatch(
        re.escape(re.sub(r"(?<=\w{3})[aeo]$", "", event)) + "(?:e[nrs]?|a|o)?", said
    ) is not None


# `Blutgruppe O hat?`, `blood group O?`
_LABELLED = re.compile(r"((?:[^\W\d_]+ ){1,2})([A-Z]{1,2})\s?(?:hat\s?)?(?=[?(])")


def _labels(prompt: str) -> set[str]:
    """`o`, `blutgruppe o`, `group o` for the one of some groups the question is about."""
    asked = _LABELLED.search(sentence_asked(prompt))
    if asked is None or len(set(re.findall(r"\b[A-Z]{1,2}\b", prompt))) < 2:
        return set()
    label, words = asked.group(2).lower(), asked.group(1).lower().split()
    return {label, f"{' '.join(words)} {label}", *(f"{word} {label}" for word in words)}


def _event_asked(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(rot, blau)`, `P(RB)`, `P(defekt)`, `P(D)`, `P(K1|R)`: the event of the question,
    under the condition the sentence before it gives."""
    questions = [_question(prompt).replace("$", "") for prompt in prompts]
    if "wie gross ist die wahrscheinlichkeit" not in questions[0]:
        return
    pair = _PAIR_OF_EVENTS.fullmatch(answer) or _PAIR_OF_LETTERS.fullmatch(answer)
    for asked in filter(None, map(_ONE_THEN_ANOTHER.search, questions)):
        first, second = filter(None, asked.groups())
        if pair is not None and (
            _same_word(pair.group(1), first) and _same_word(pair.group(2), second)
            or pair.group(1) == first[0] != second[0] == pair.group(2)
        ):
            yield pair.group(3)
            return
    said = re.fullmatch(r"p\(([^()=|]+?)(?: ?\| ?([^()=|]+))?\)=(.+)", answer)
    if said is None or re.search(r"\b(?:nicht|kein\w*|und|höchstens|mindestens|beide|alle)\b", questions[0]):
        return
    event, condition, value = said.groups()
    asked = [next(filter(None, found.groups())) for question in questions if (found := _IS_SO.search(question))]
    source = [found.group(1) for question in questions if (found := _FROM_WHERE.search(question))]
    letters = {letter.lower() for letter in re.findall(r"\$([A-Za-z])\$", prompts[0])}
    known = {writing for name in asked for writing in _writings(name) if len(writing) > 1 or writing not in letters}
    if " stammt" in questions[0]:
        known = {writing for name in source for writing in _writings(name) if len(writing) > 1 or name == writing}
    if condition is None and event in {name for prompt in prompts for name in _labels(prompt)}:
        yield value
        return
    if event not in known:
        return
    if condition is None:
        yield value
        return
    given = set()
    before = _low(prompts[0]).partition(questions[0][:30])[0]
    if not _HAS_HAPPENED.search(before[-60:]):
        return
    for prompt in prompts:
        sentences = [part for part in _SENTENCE.split(_low(prompt)) if part]
        at = next((index for index, part in enumerate(sentences) if "?" in part), 0)
        if at and _HAS_HAPPENED.search(sentences[at - 1]):
            words = re.findall(r"[^\W\d_]+", sentences[at - 1].removesuffix(" getestet."))
            given.add(words[-1])
    if any(_same_word(condition, word) or condition == word[0] for word in given) or (
        condition == "+" and any(word.startswith("positi") for word in given)
    ):
        yield value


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


_AMOUNT = r"-?\d+(?:\.\d+)?"
_CURRENCY = r"(?:chf|s?fr\.?)"
# `chf 34` in `40-6=chf 34`; not the `fr` of `40 fr-6`.
_CURRENCY_FIRST = re.compile(rf"(?<![\w.])(?<![\d.] )({_CURRENCY}) ?({_AMOUNT})(?![\d.])")
_RAPPEN = re.compile(
    r"(\d+) ?(?:chf|s?fr\.?|franken|francs?|franchi|franco)(?: (?:und|and|et|e))? "
    r"(\d{1,2})( ?(?:rp\.?|rappen|cts?\.?|centimes?|centesim[io]))?"
)


def _money(answer: str, _prompts: list[str]) -> Iterator[str]:
    """The amount before its currency in a calculation, and `10 fr. 80 rp` as `10.8 fr`."""
    if "=" in answer:
        yield _CURRENCY_FIRST.sub(r"\2 \1", answer)
    parts = _RAPPEN.fullmatch(answer)
    if parts is not None and (parts.group(3) or len(parts.group(2)) == 2):
        yield f"{parts.group(1)}.{int(parts.group(2)):02d} fr"


# `1.5 fr. pro setzling`, where one of them is what the question asks the price of.
_PRICE_OF_ONE = re.compile(
    rf"(?:{_CURRENCY} ?({_AMOUNT})|({_AMOUNT}) (?:chf|s?fr\.?|franken|francs?|franchi|franco))"
    r" ?(?:pro |per |par |je |a |al |the |l[ea] |il |d(?:as|er|ie) |l'|/)(?:1 )?([^\W\d_]{2,})"
)
_ONE_COSTS = re.compile(r"\b(?:1|eine?|a|an|one|une?|un[oa]?)[ '](\w+)")
# `ein solcher Eimer`, `un tel seau`, `such a bucket`.
_SUCH = re.compile(r"\b(?:solche[rsn]?|tel(?:le)?|tale) ")
_ASKS_PRICE_OF_ONE = re.compile(r"\bstückpreis\b|\bkostet (?:1|eine?) \w+")
_PIECES = frozenset("stück piece pièce pezzo unité".split())


def _price_of_one(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _PRICE_OF_ONE.fullmatch(answer)
    if match is None or not _asks(prompts[:1], _ASKS_PRICE_OF_ONE.pattern):
        return
    by_piece = _asks(prompts[:1], r"\bstückpreis\b")
    of_one: set[str] = set(_PIECES) if by_piece else set()
    for question in map(_question, prompts):
        of_one |= set(re.findall(r"\w{4,}", question) if by_piece else _ONE_COSTS.findall(_SUCH.sub("", question))[:1])
    said = match.group(3)
    if any(asked_form.is_one_of(said, word) for word in of_one) or (
        (unit := asked_form.unit_written(said)) is not None
        and unit in map(asked_form.unit_written, of_one)
    ):
        yield f"{match.group(1) or match.group(2)} fr"


# `8x` and `8×` where the author lists `8-mal`; each value of a list with its `-mal`.
_TIMES_SIGN = re.compile(rf"({_AMOUNT}) ?[x·]")
_SO_MANY_TIMES = re.compile(rf"({_AMOUNT})(?:[ -]?(?:mal|times|fois|volte|fach)| ?[x·])")

# `1/2 mal`, `0.5 mal`: how many times it is.
_FACTOR_TIMES = re.compile(rf"({_AMOUNT}(?:/[1-9]\d*)?)[ -]?(?:mal|times|fois|volte)")

# `12/5 of a litre`, `12/5 de litre`, as a prompt writes a part of one.
_PART_OF_A_UNIT = re.compile(r"((?:\d+ )?\d+/\d+) (?:of an? |de |d'|di |eine[sr] )([^\W\d_]+)")


def _part_of_a_unit(answer: str, _prompts: list[str]) -> Iterator[str]:
    match = _PART_OF_A_UNIT.fullmatch(answer)
    if match is None:
        return
    word = next((form for form in (match.group(2), match.group(2).removesuffix("s"))
                 if asked_form.unit_written(form) is not None), None)
    if word is not None:
        yield f"{match.group(1)} {word}"


# `x·2-5`: the number after its letter, where nothing else is multiplied.
_LETTER_FIRST = re.compile(r"(?:^|(?<=[-+=;(]))([a-z])·(\d+(?:\.\d+)?)(?=$|[-+=;)])")


def _letter_first(answer: str, prompts: list[str]) -> Iterator[str]:
    if _LETTER_FIRST.search(answer) and not re.search(
        r"[A-Za-z]\s*(?:\\cdot|\\times|[·×*])\s*\d", prompts[0]  # it is to be written another way
    ):
        yield _LETTER_FIRST.sub(r"\2\1", answer)


# `×9`, `mal 9`, which French and Italian say with `par` and `per`.
_TIMES_FIRST = re.compile(rf"(?:[x·*] ?|(?:mal|times|fois|volte|par|per) )({_AMOUNT})")


# `3-mal so hoch`, `3 times as tall as the first bar`: the adjective of the question.
_TIMES_AS = re.compile(r"(\S+?(?:[ -]?(?:mal|times)| ?[x·])) (?:so|as) (\w+)(?: (?:wie|as) .+)?")


def _so_many_times(answer: str, prompts: list[str]) -> Iterator[str]:
    compared = _TIMES_AS.fullmatch(answer)
    if compared is not None and _asks(prompts, rf"\bwie ?viel ?mal so {compared.group(2)}\b|\bhow many times as {compared.group(2)}\b"):
        yield compared.group(1)
    sign = _TIMES_SIGN.fullmatch(answer)
    if sign is not None:
        yield f"{sign.group(1)} mal"
        yield f"{sign.group(1)}-mal"
    before = _TIMES_FIRST.fullmatch(answer)
    if before is not None and _asks(prompts[:1], r"\bwie ?viel ?mal\b|\bwievielfache"):
        yield before.group(1)
    factor = _FACTOR_TIMES.fullmatch(answer)
    if factor is not None and _asks(prompts[:1], r"\bwie ?viel ?mal\b"):
        yield factor.group(1)
    items = [_SO_MANY_TIMES.fullmatch(item.strip()) for item in answer.split(";")]
    if len(items) > 1 and all(items) and _asks(prompts[:1], r"\bwie ?viel ?mal\b|\bwie oft\b|wievielfache"):
        yield ";".join(item.group(1) for item in items if item)


# `35 m hoch`, where the question asks how high.
_DIMENSIONS = tuple(
    (asks, re.compile(rf"(\d(?:[.\d]*) [^\W\d_]+) (?:{words})"))
    for asks, words in (
        (r"\bhoch\b|höhe\b", r"hoch|high|tall|de haut(?:eur)?|en hauteur|alt[oaie]|(?:di |d'|in )altezza"),
        (r"\blang\b|länge\b", r"lang|long|de long(?:ueur)?|lung[oahie]+|(?:di |in )lunghezza"),
        (r"\bbreit\b|breite\b", r"breit|wide|de large(?:ur)?|larg[oahie]+|(?:di |in )larghezza"),
        (r"\btief\b|tiefe\b", r"tief|deep|de profondeur|profond[oaie]|di profondità"),
        (r"\bwie gross (?:ist|sind|war|waren) (?:er|sie)\b", r"gross|tall|de haut(?:eur)?|de taille|alt[oaie]|di (?:altezza|statura)"),
    )
)


def _dimension(answer: str, prompts: list[str]) -> Iterator[str]:
    for asks, said in _DIMENSIONS:
        match = said.fullmatch(answer)
        if match is not None and _asks(prompts[:1], asks):
            yield match.group(1)


# `5+5·i`, `-2·x+3·y`, `3·a·b`: a number times letters, each a term.
_TIMES_LETTER = re.compile(r"(?<=\d)·([a-z](?:·[a-z])*)(?![^\W_])")
_ABOUT_TIMES_SIGNS = re.compile(r"malzeichen|malpunkt|kürzer|ohne ·", re.IGNORECASE)


def _times_letter(answer: str, prompts: list[str]) -> Iterator[str]:
    if not any(map(_ABOUT_TIMES_SIGNS.search, prompts)):
        yield _TIMES_LETTER.sub(lambda match: match.group(1).replace("·", ""), answer)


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


# --- logarithms, two steps, words of the prompt ------------------------------------------------------------------

_LOGARITHM = re.compile(r"(?:(\d{1,3})[· ]?)?(lg|log)_?(?:\{?(\d+)\}?)??(?: ?\((\d+(?:\.\d+)?)\)| (\d+(?:\.\d+)?))=(-?\d+(?:/\d+)?)")


def _logarithm(answer: str, prompts: list[str]) -> Iterator[str]:
    """`lg 1000=3`, `log2(8)=3` and `2·log2(8)=6`, also `=2·3=6`, if it is true."""
    first, *steps = answer.split("=")
    if len(steps) == 2 and worded_form.value_of(steps[0]) == worded_form.value_of(steps[1]) is not None:
        answer = f"{first}={steps[1]}"
    match = _LOGARITHM.fullmatch(answer)
    if match is None:
        return
    times, name, base, inside, after, result = match.groups()
    if name == "lg" and base or result.endswith("/0"):
        return
    if times is not None and not int(times):
        return
    number, power = Fraction(inside or after), Fraction(result) / int(times or 1)
    if max(abs(power.numerator), power.denominator) > 20 or not number or len(base or "") > 4:
        return
    if Fraction(base or 10) ** power.numerator == number**power.denominator:
        yield result


# One class of signs: an alternative with `\d+` in it takes forever over a long number.
_STEP = r"[\d.a-z+\-·:/() ^]+"
_TWO_STEPS = re.compile(rf"({_STEP}(?:={_STEP})?)[;,] ?(?:([a-z])=)?(-?\d+(?:\.\d+)?(?:/\d+)?)")
_ASKS_EQUATION = re.compile(r"\bstelle\b[^.?!]*\bgleichung\b", re.IGNORECASE)
_ASKS_SIMPLER = re.compile(r"\bvereinfache\b[^$]*\bberechne\b[^$]*\$([^$=]+)\$ für \$([a-z])=(-?\d+)\$", re.IGNORECASE)


def _at(expression: str, letter: str, value: Fraction | int) -> Fraction | None:
    """An expression in one letter worked out for a value of it."""
    text = re.sub(rf"(?<=[\d)]) ?(?=[{letter}(])", "·", expression)
    return worded_form.value_of(text.replace(letter, f"({value})"))


def _two_steps(answer: str, prompts: list[str]) -> Iterator[str]:
    """`3x+4=22;x=6` where an equation and its solution are asked for, `3x+2;-1` where a
    term is to be made simpler first; each only if its first step is right."""
    match = _TWO_STEPS.fullmatch(answer)
    if match is None:
        return
    step, name, result = match.groups()
    letters = set(re.findall(r"[a-z]", step))
    if len(letters) != 1 or name not in {None, *letters} or result.endswith("/0"):
        return
    letter = letters.pop()
    left, equals, right = step.partition("=")
    asked = _ASKS_SIMPLER.search(prompts[0])
    if equals:
        if _ASKS_EQUATION.search(prompts[0]) is None or {left.strip(), right.strip()} & {letter}:
            return
        sides = [_at(side, letter, worded_form.number(result)) for side in (left, right)]
        # What holds for any number says nothing about this one.
        others = [_at(side, letter, worded_form.number(result) + 1) for side in (left, right)]
        if None not in sides and sides[0] == sides[1] and others[0] != others[1]:
            yield result
    elif asked is not None and asked.group(2) == letter:
        # Two terms that agree this often are the same one.
        if all(
            (value := _at(step, letter, at)) is not None and value == _at(asked.group(1), letter, at)
            for at in range(2, 9)
        ):
            yield result


# No adjective, though it ends like one, after a French or Italian noun.
_NO_ADJECTIVE = frozenset(
    "dans sans sous vers plus moins tous toutes puis chez après delle dalle nelle sulle alle ogni "
    "come dove tutti tutte altri altre piace anche oltre viene entre".split()
)
_NOT_DESCRIBING = frozenset("are is have has fewer more less other weniger mehr viele andere".split())
_ANOTHER_LOT = r"(?:,|und|and|et|e|sowie) (?:\d+|einige|some|quelques|alcun[ei])"


def _described(answer: str, prompts: list[str]) -> Iterator[str]:
    """`35 rote blumen` as `35 blumen`, where all the flowers a prompt speaks of are `rote`.
    French and Italian say it after the noun: `35 fleurs rouges`."""
    number, _space, rest = answer.partition(" ")
    words = rest.split()
    if not 2 <= len(words) <= 3 or not re.fullmatch(r"\d+|[^\W\d_]+", number) or not all(
        re.fullmatch(r"[^\W\d_][\w-]{2,}", word) and word not in _NOT_DESCRIBING for word in words
    ):
        return
    before = words[:-1]
    if any(_all_described(prompt, words[-1], before, after=False) for prompt in prompts):
        yield f"{number} {words[-1]}"
    if (
        len(words) == 2
        and re.search(r"[sxie]$", words[1])
        and len(words[1]) > 3
        and words[1] not in _NO_ADJECTIVE
        and any(
            _all_described(prompt, words[0], words[1:], after=True)
            for prompt in prompts
            if re.search(r"\bcombien\b|\bquant[ie]\b", _low(prompt))
        )
    ):
        yield f"{number} {words[0]}"


# The first word that says which ones are counted; French and Italian have it after the noun.
_COUNTS_WHICH = (
    re.compile(r"\b[Ww]ie viele ([a-zäöü]+e) [A-ZÄÖÜ]"),
    re.compile(r"\b[Hh]ow many (?:more )?(red|white|blue|yellow|green|black|different) [a-z]"),
    re.compile(
        r"\b[Cc]ombien\b[^?]*?\bd(?:e |')[^\W\d_]+ ((?:roug|jaun)es|blanc(?:he)?s|bleue?s|verte?s|noire?s|différente?s)\b"
    ),
    re.compile(
        r"\b[Qq]uant[ie] (?:sono )?(?:i |gli |le )?[^\W\d_]+ (ross[ie]|bianch[ie]|blu|giall[ie]|verdi|ner[ie]|divers[ie])\b"
    ),
)


def _without_the_noun(answer: str, prompts: list[str]) -> Iterator[str]:
    """`12 rote` to `Wie viele rote Murmeln gibt es?`, not `12 blaue`."""
    said = re.fullmatch(r"(\d+) (?:more )?([^\W\d_]+)", answer)
    if said is not None and any(
        which.group(1).replace("ß", "ss") == said.group(2)
        for prompt in prompts
        for asks in _COUNTS_WHICH
        if (which := asks.search(sentence_asked(prompt))) is not None
    ):
        yield said.group(1)


# `Wie viele Quadrate ... sind unbemalt?`: the question itself says which ones.
_ASKS_WHICH_ARE = (
    (re.compile(r"\bwie viele\b[^?]* sind ([^\W\d_]+)\?"), "{0}(?:e|en) NOUN"),
    (re.compile(r"\bhow many\b[^?]* are ([^\W\d_][\w-]+)\?"), "{0} NOUN"),
    (re.compile(r"\bcombien d[^?]* sont ([^\W\d_]+) ?\?"), "NOUN {0}"),
    (re.compile(r"\bcombien d[^?]* ne sont pas ([^\W\d_]+) ?\?"), "NOUN non {0}"),
    (re.compile(r"\bquant[ie]\b[^?]* (?<!\bnon )sono ([^\W\d_]+)\?"), "NOUN {0}"),
    (re.compile(r"\bquant[ie]\b[^?]* non sono ([^\W\d_]+)\?"), "NOUN non {0}"),
)


def _as_the_question_says(answer: str, prompts: list[str]) -> Iterator[str]:
    """`48 unbemalte quadrate` as `48 quadrate`; whether they are the counted ones is asked later."""
    for prompt in prompts:
        for asks, said in _ASKS_WHICH_ARE:
            which = asks.search(_question(prompt))
            if which is not None and which.group(1) not in _NOT_DESCRIBING | {"there", "das", "es"} and (
                so_many := re.fullmatch(rf"(\d+) {said.format(re.escape(which.group(1))).replace('NOUN', r'([^\W\d_]+)')}", answer)
            ):
                yield " ".join(so_many.groups())


def _all_described(prompt: str, noun: str, said: list[str], *, after: bool) -> bool:
    """Whether a prompt counts a noun and gives a number of it with `said` (`7 rote Blumen`),
    and never has the noun with another word or none, but in its question and for a single
    one (`a large cube`)."""
    describing = asked_form.counted_noun(prompt, noun)
    if describing is None or not set(describing) <= {*said, noun}:
        return False
    given = " ".join(part for part in _SENTENCE.split(_low(prompt)) if "?" not in part)
    phrase = re.escape(" ".join([noun, *said] if after else [*said, noun]))
    # `small wooden cubes` to `How many small cubes`.
    lead = r"(?<![\w-])" if not after and said[0] in describing else r"(?<![\w.,-])\d+ "
    if not re.search(rf"{lead}{phrase}(?![\w-])", given):
        return False
    # `42 rote und 30 gelbe Blumen`: only some of them are.
    if re.search(rf"{phrase} ?{_ANOTHER_LOT}" if after else rf"{_ANOTHER_LOT} {phrase}", given):
        return False
    stem = re.escape(noun[: max(4, len(noun) - 2)])
    for mention in re.finditer(
        rf"(?:(?P<one>\b(?:a|an|ein|einen|einem|une?|uno|una) (?:[^\W\d_]+ )?)|(?P<before>[\w-]+) )?"
        rf"\b{stem}\w{{0,3}}\b(?: (?P<after>[\w-]+))?", given
    ):
        if mention.group("one") is None and mention.group("after" if after else "before") not in said:
            return False
    return True


_RADIANS = re.compile(r"(.*[\dπ)i]) ?(?:radiant(?:en|i|e)?|radians?|radiano)")


def _radians(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`π radians` as `π rad`: it counts where the author lists it."""
    match = _RADIANS.fullmatch(answer)
    if match is not None:
        yield f"{match.group(1)} rad"
        yield f"{re.sub('pi$', 'π', match.group(1))} rad"


_RULES = (
    _radians,
    _logarithm, _two_steps, _described, _as_the_question_says, _signs, _mixed, _solution_set, _roots, _calculated, _with_rate, _rest, _about, _times,
    _question_words, _without_the_noun, _so_great, _colour_letter, _direction, _where, _at_value, _each_period, _box, _whose, _asked_thing, _asked_angle, _chance, _so_many, _event_asked, _where_it_rests, _how_far, _lists, _money, _price_of_one, _part_of_a_unit, _letter_first, _so_many_times, _dimension, _times_letter,
    _other_words,
)


low, question, asks, calculated, SUCH, ASKS_CLOCK = _low, _question, _asks, _calculated, _SUCH, _ASKS_CLOCK


def sentence_asked(prompt: str) -> str:
    """The question as the prompt has it, with its capitals."""
    asking = [part for part in _SENTENCE.split(prompt) if "?" in part]
    return asking[-1] if asking else prompt


def readings(answer: str, prompts: Iterable[str]) -> list[str]:
    """What a normalized answer says without what is written around it; never the answer
    itself. The first prompt is the German one every exercise is stored in."""
    asked = list(dict.fromkeys(prompts)) or [""]
    found: dict[str, None] = {}
    for rule in _RULES:
        found.update(dict.fromkeys(rule(answer, asked)))
    found.pop(answer, None)
    return list(found)


# --- a fraction for a decimal ---------------------------------------------------------------------------------------

# A prompt that wants the decimal, a rounded value or a time of day, in any language; one that
# works with a rounded value or reads an instrument has a key that is only about right.
_WANTS_THE_DECIMAL = re.compile(
    r"dezimal|decimal|décimal|komma(?:zahl|stelle)|\brunde\b|\brunden\b|gerundet|\\approx|≈|ungefähr"
    r"|signifikant|\d genau\b|\bum (?:wie ?viel|welche\w*) (?:uhr|zeit)|uhrzeit|wie ?viel uhr|in der form|\bmess(?:ungen|schieber|schraube|trommel)"
    r"|mal gemessen|stoppuhr|\bprozent(?:satz)?\b",
    re.IGNORECASE,
)
_DECIMAL_KEY = re.compile(r"[^/]*\d\.\d[^/]*")
_FRACTION_ALONE = re.compile(
    r"(?:^|(?<=[;=(|,])|(?<=[;,] ))(-?)(\d{1,7})/(\d{1,7})(?=$|[;)|,°%]| [^\W\d])"
)


def takes_equal_fraction(key: str, prompts: Iterable[str]) -> bool:
    """Whether a fraction counts for a key that is a decimal: where no prompt asks for the
    decimal and the key is exact (decided in #772)."""
    return _DECIMAL_KEY.fullmatch(key) is not None and not any(
        map(_WANTS_THE_DECIMAL.search, prompts)
    )


# Where only one writing of the fraction is the answer: it is to be reduced or expanded, or to be
# picked out of the ones the prompt shows.
_WANTS_THIS_FRACTION = re.compile(
    r"kürz|erweiter|vereinfach|gleichnamig|\bliste\b|\bvergleiche\b|\bneue\w* bruch"
    r"|\bwelche[rsnm]? (?:bruch|zahl|dieser|der beiden)\b"
    r"|lowest terms|simplest|simplify|reduced|irréductible|simplifi|ridott[aoei]|minimi termini|semplific",
    re.IGNORECASE,
)
_FRACTION_KEY = re.compile(r"-?\d+/\d+")


def equal_fractions(answer: str, key: str, prompts: Iterable[str]) -> Iterator[str]:
    """`2/12` as the key `1/6`, unless a prompt wants the fraction in one form (decided in #772)."""
    if not _FRACTION_KEY.fullmatch(key) or key.endswith("/0") or any(map(_WANTS_THIS_FRACTION.search, prompts)):
        return
    wanted = Fraction(key)

    def same(match: re.Match[str]) -> str:
        sign, above, below = match.group(1), int(match.group(2)), int(match.group(3))
        return key if below and Fraction(int(f"{sign}{above}"), below) == wanted else match.group(0)

    said = _FRACTION_ALONE.sub(same, answer)
    if said != answer:
        yield said


def fractions_as_decimals(answer: str) -> Iterator[str]:
    """`6/5` as `1.2`, `x=1/2` as `x=0.5`; nothing for `1/3`, which no decimal is."""

    def decimal(match: re.Match[str]) -> str:
        sign, above, below = match.group(1), int(match.group(2)), int(match.group(3))
        if not below or 10**12 % Fraction(above, below).denominator:
            return match.group(0)
        value = Decimal(above) / Decimal(below)
        return f"{sign}{value.normalize():f}"

    said = _FRACTION_ALONE.sub(decimal, answer)
    if said != answer:
        yield said


# --- read as typed ---------------------------------------------------------------------------------------------------

_OF_SEVERAL = re.compile(
    r"\s*(?:(?P<multiple>kgv|lcm|ppcm|mcm|ppmc)|ggt|gcd|hcf|gcf|pgcd|mcd|pgdc)\s*"
    r"\((?P<numbers>\s*\d{1,5}(?:\s*[,;]\s*\d{1,5}){1,5}\s*)\)\s*=\s*(?P<result>\d{1,9})(?P<rest>[^\W\d]*(?:\s+[^\W\d]+)*)\s*",
    re.IGNORECASE,
)


def of_several_numbers(submitted: str, prompts: Iterable[str]) -> list[str]:
    """The value of `kgV(4,6)=12`, if it is true and the numbers are the prompt's. Read as it is
    typed: normalized, `4,6` is a decimal."""
    match = _OF_SEVERAL.fullmatch(submitted)
    if match is None:
        return []
    numbers = [int(number) for number in re.findall(r"\d+", match.group("numbers"))]
    result = math.lcm(*numbers) if match.group("multiple") else math.gcd(*numbers)
    shown = {int(number) for prompt in prompts for number in re.findall(r"\d+", prompt)}
    if result != int(match.group("result")) or not set(numbers) <= shown:
        return []
    return [f"{result}{match.group('rest')}"]


_BINOMIAL = re.compile(r"(?<![^\W_])C\s*\(\s*(\d{1,2})\s*[,;|]\s*(\d{1,2})\s*\)")
# `7C2`, `7 über 2`, `7 choose 2`; `7!/(2!·5!)`.
_N_OVER_K = re.compile(r"(?<![\w.,])\(?(\d{1,2})\s?(?:C|nCr|über|choose|parmi|su)\s?(\d{1,2})(?![\w.,])\)?")
_FACTORIAL = re.compile(r"(?<![\w.,])(\d|1\d)!(?!!)")
_FACTORIAL_OF_DIFFERENCE = re.compile(r"\((\d|1\d)\s?-\s?(\d|1\d)\)(?=!(?!!))")
_POINT_C = re.compile(
    r"\bpunkte?n?\b|koordinat|\bgeraden?\b|(?<!pascalschen )\bdreiecks?\b|viereck|\bC\b(?!\s*\(\s*\w+\s*,)|\bABC",
    re.IGNORECASE,
)
# Where a pupil may count with one: choices, Pascal's triangle, `$(a+b)^{5}$`, `$B(4,\\frac{1}{2})$`.
_PERMUTED = re.compile(r"(?<![\w.,])(\d{1,2})\s?n?P\s?(\d{1,2})(?![\w.,])")  # `6P2`
# `A(7,3)`, `V(7,3)`, `D(7,3)`: the arrangements of 3 out of 7, `7P3`.
_ARRANGED = re.compile(r"(?<![^\W_])[AVDP]\s*\(\s*(\d{1,2})\s*[,;|]\s*(\d{1,2})\s*\)")
_COUNTS_CHOICES = re.compile(
    r"\bC\s*\(\d|\bpascal|binomialkoeff|\bentwicklung von|ohne zurücklegen|ausgewählt|\bB\\left\(\d"
    r"|\bwie viele (?:\w+ ){0,2}(?:möglichkeiten|kombinationen|variationen|permutationen|arten|stichproben|ergebnisse"
    r"|händedrücke|teilmengen|diagonalen|aufstellungen|anordnungen|reihenfolgen|paare|spiele|strecken|geraden)\b"
    r"|\bziffern\b.*\bgebildet\b.*\bwie viele gibt es\b",
    re.IGNORECASE,
)
_ASKED_BINOMIAL = re.compile(r"\$C\((\d{1,2}),\s*(\d{1,2})\)\$")
_NAME_FIRST = re.compile(r"\s*((?!C\s*\()[^\W\d_](?:_?\w)?(?:\([^()]*\))?)\s*=(.*=.*)")


def with_binomials(submitted: str, prompt: str) -> list[str]:
    """The result of `C(8,2)=28` or `C(4,2)·2^2=24`, if each step is right. Read as typed:
    normalized, `8,2` is a decimal. Not where the prompt may have a point `C`."""
    submitted = re.sub(r"(?<=\d!)\s?(?=\d{1,2}!)", "·", _N_OVER_K.sub(r"C(\1,\2)", submitted))  # `2!3!`
    if (arranged := _ARRANGED.search(submitted)) is not None and re.search(rf"(?<!\d){arranged.group(1)}(?!\d)", prompt):
        submitted = _ARRANGED.sub(r"\1P\2", submitted)
    if len(submitted) > _LONGEST_CALCULATION or not any(
        sign.search(submitted) for sign in (_BINOMIAL, _FACTORIAL, _PERMUTED)
    ) or (
        # `3!=6` has no `C` in it.
        _POINT_C.search(prompt) and (_BINOMIAL.search(submitted) or _PERMUTED.search(submitted))
        or not _COUNTS_CHOICES.search(prompt)
    ):
        return []
    asked = _ASKED_BINOMIAL.search(prompt)
    if asked is not None:
        # `C(6,0)=1` is true, but not the `$C(5,0)$` asked for; `C(8,3)` is `$C(8,5)$`.
        n, k = map(int, asked.groups())
        said_ones = {(int(above), int(below)) for above, below in _BINOMIAL.findall(submitted)}
        # `8!/(5!·3!)` has `8!` and what is left out of it.
        factorials = {int(number) for number in _FACTORIAL.findall(submitted)}
        written_out = not said_ones and n in factorials and factorials <= {n, k, n - k} and len(factorials) > 1
        if said_ones.isdisjoint({(n, k), (n, n - k)}) and not written_out:
            return []
    named = _NAME_FIRST.fullmatch(submitted)
    name, submitted = (f"{named.group(1)}=", named.group(2)) if named else ("", submitted)
    plain = _BINOMIAL.sub(lambda match: str(math.comb(int(match.group(1)), int(match.group(2)))), submitted)
    plain = _PERMUTED.sub(lambda match: str(math.perm(int(match.group(1)), int(match.group(2)))), plain)
    # `6!/(6-2)!`
    plain = _FACTORIAL_OF_DIFFERENCE.sub(lambda match: str(max(int(match.group(1)) - int(match.group(2)), 0)), plain)
    plain = _FACTORIAL.sub(lambda match: str(math.factorial(int(match.group(1)))), plain)
    *steps, last = re.sub(r"\s*([·*×+:/^()=-])\s*", r"\1", plain.replace("−", "-").replace("²", "^2").replace("³", "^3").strip()).split("=")
    result = re.fullmatch(rf"({_NUMBER})([^\d]*)", last)
    if result is None or not steps or result.group(1).endswith("/0"):
        return []
    said = worded_form.number(result.group(1))
    values = [worded_form.value_of(re.sub(r"[*×]", "·", step)) for step in steps]
    return [name + last] if all(value == said for value in values) else []


_NUMBERED = re.compile(r"\(?([1-4])\)\s*([^()]*?)[\s,;]*(?=\(?[1-4]\)|$)")


def by_number(submitted: str, prompt: str) -> list[str]:
    """`(1) 16; (2) 12` as `16; 12`, where the prompt numbers its questions so."""
    parts = _NUMBERED.findall(submitted.strip())
    numbers = [number for number, _value in parts]
    if (
        len(parts) < 2
        or sorted(numbers) != [str(at) for at in range(1, len(parts) + 1)]
        or _NUMBERED.sub("", submitted.strip()).strip()
        or not all(value and f"({number})" in prompt for number, value in parts)
        or f"({len(parts) + 1})" in prompt
    ):
        return []
    return ["; ".join(value for _number, value in sorted(parts))]


# `weight`, `poids`, `peso`.
_WEIGHT_LETTERS = {"en": "W", "fr": "P", "it": "P"}


def as_weight(submitted: str, prompt: str, locale: str | None) -> str | None:
    """`W=500 N` and `P=500 N` as `F=500 N` for a reader of a language that writes a weight so."""
    letter = _WEIGHT_LETTERS.get(locale or "")
    said = re.fullmatch(rf"\s*{letter}\s*=(.*)", submitted) if letter else None
    if said is None or not re.search(r"\bwie gross ist (?:die|ihre|seine) gewichtskraft\b", _question(prompt)):
        return None
    return f"F={said.group(1)}"


_GAP = re.compile(r"_{2,}|…|\.{3}")
_ABOUT_THE_GAP = re.compile(r"\((?:_{2,}|…|\.{3})\)")
_CLAUSE_END = re.compile(r"[?!:;«»„“”\"]|\.(?=\W|$)")


def _same(said: list[str], given: list[str]) -> bool:
    return [word.lower() for word in said] == [word.lower() for word in given]


def in_the_gap(submitted: str, prompt: str) -> list[str]:
    """`malte` of `malte ich` for `Gestern ___ ich.`: what stands in the gap, without the very
    words of the sentence next to it. A phone writes the first of them with a capital."""
    gaps = _GAP.split(_ABOUT_THE_GAP.sub("", prompt))  # `in die Lücke (…)`
    if len(gaps) != 2:
        return []
    before = _CLAUSE_END.split(gaps[0])[-1].split()
    after = _CLAUSE_END.split(gaps[1])[0].split()
    words = submitted.strip().rstrip(".!?").split()
    found = []
    for left in range(min(len(before), len(words) - 1) + 1):
        for right in range(min(len(after), len(words) - 1 - left) + 1):
            if (
                left + right
                and _same(words[:left], before[len(before) - left :])
                and _same(words[len(words) - right :], after[:right])
            ):
                found.append(" ".join(words[left : len(words) - right]))
    return found


_TUPLE = re.compile(r"\s*\(([^()=]+)\)\s*=\s*\(([^()=]+)\)\s*")
_ONE_NAME = re.compile(r"\s*[^\W\d_](?:_?\d)?\s*")
_ONE_VALUE = re.compile(r"\s*[-−]?\d+(?:[.,]\d+)?(?:/\d+)?\s*")
_CHOOSES = re.compile(r"\s*([^\W\d_])\s*\((\d+),(\d+)\)\s*=(.*)")


def by_places(submitted: str, prompts: Iterable[str]) -> list[str]:
    """`(x|y|z)=(2|3|6)` as `x=2; y=3; z=6`, for names the prompt has or a point's, and `C(5,0)=1` with its comma as a separator.
    Read as typed: normalized, `5,0` is a decimal."""
    chooses = _CHOOSES.fullmatch(submitted)
    if chooses is not None:
        return [f"{chooses.group(1)}({chooses.group(2)};{chooses.group(3)})={chooses.group(4)}"]
    both = _TUPLE.fullmatch(submitted)
    if both is None:
        return []
    names = re.split(r"[,;|/]", both.group(1))
    if len(names) < 2 or len(set(map(str.strip, names))) < len(names) or not all(map(_ONE_NAME.fullmatch, names)):
        return []
    known = {"x", "y"}.union(*(re.findall(r"(?<![^\W\d_])[^\W\d_](?![^\W\d_])", prompt) for prompt in prompts))
    letters = {name.strip()[0] for name in names}
    # `a=(1, 0)`: a vector is no coordinate.
    vectors = {letter for prompt in prompts for letter in re.findall(r"([^\W\d_])\s*=\s*\(", prompt)}
    if not letters <= known - vectors:
        return []
    for separator in (r"[;|]", r",\s+", r",", r"/"):
        values = re.split(separator, both.group(2))
        if len(values) == len(names) and all(map(_ONE_VALUE.fullmatch, values)):
            return ["; ".join(f"{name.strip()}={value.strip()}" for name, value in zip(names, values, strict=True))]
    return []

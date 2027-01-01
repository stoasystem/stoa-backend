"""Right answers written in the terms of the question (stoa-backend#772).

- **both events**: `P(A∩B)=1/8` and `P(A und B)=1/8` where the question is the chance that `$A$` and
  `$B$` both happen, and `P(A)·P(B)=1/8` where the prompt says they are independent;
- **the sum of the values** of the prompt's function: `f(-1)+f(2)=5`, at its places only;
- **the difference of what has a letter**: `B-A=0.15` for `Klasse A` and `Klasse B`, worked out;
- **a value at a place**: `P(3)=24` for `$P$` at `$x=3$`;
- **the property that is counted**: `3 negative` for `Wie viele der Zahlen sind negativ?`;
- **how many of them**: `14 davon`, `3 sind negativ`, `zu einer Geraden`;
- **the whole of a part**: `7/15 des Rechtecks`; the digit's place, `7 Einer`; the day, `17. August`;
- **both kinds**: `5 Kaninchen und 3 Hühner`, where the two come to the prompt's total;
- **how far from the origin**: `|OA|=2`; **how fast**: `mit 3.6 km/h`; `5 Vokale` for `Vokalbuchstaben`;
- **the question's preposition**: `an 167 Tagen`, `to 87 cm`; **at least**: `x≥167`; `a ist die grössere Zahl`;
- **what there is so much of**: `12 Liter Öl` where the prompt gives `30 Liter Öl`, `8 Winkelpaare`.

What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import asked_form, other_index, worded_form, written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?"

_BOTH = re.compile(r"P\(([A-Z]) \\text\{ ?und ?\} ([A-Z]) \\text\{ ?treten beide ein ?\}\)")
_JOINT = re.compile(r"p\(([a-z]) ?(?:∩|∧|und|and|et|e) ?([a-z])\)=(.+)")
_PRODUCT = re.compile(r"(p\([a-z|]+\))·(p\([a-z|]+\))=(.+)")


def _both_events(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = _BOTH.search(written_form.sentence_asked(prompts[0]))
    if asked is None:
        return
    first, second = (event.lower() for event in asked.groups())
    joint = _JOINT.fullmatch(answer)
    if joint is not None and {joint.group(1), joint.group(2)} == {first, second}:
        yield joint.group(3)
    product = _PRODUCT.fullmatch(answer)
    if product is None:
        return
    given = re.sub(r"\s|\\mid", lambda sign: "|" if sign.group(0) == "\\mid" else "", prompts[0]).lower()
    factors = {product.group(1), product.group(2)}
    right = [
        {f"p({one})", f"p({other}|{one})"} for one, other in ((first, second), (second, first))
        if f"p({other}|{one})" in given
    ]
    if "unabhängig" in given:
        right.append({f"p({first})", f"p({second})"})
    if factors in right:
        yield product.group(3)


_PLACES = re.compile(rf"\$x ?\\in ?\\\{{({_NUMBER})[,;] ?({_NUMBER})\\\}}\$")
_SUM_OF_VALUES = re.compile(rf"([a-z])\(({_NUMBER})\)\+\1\(({_NUMBER})\)=(.+)")


def _sum_of_values(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _SUM_OF_VALUES.fullmatch(answer)
    places = _PLACES.search(prompts[0])
    if (
        said is not None
        and places is not None
        and re.search(r"\bsumme der (?:beiden )?funktionswerte\b", written_form.question(prompts[0]))
        and f"${said.group(1)}(x)=" in prompts[0]
        and sorted(said.group(2, 3)) == sorted(places.groups())
    ):
        yield said.group(4)


_WITH_A_LETTER = re.compile(rf"\b[A-ZÄÖÜ][a-zäöü]+ ([A-Z])\b[^$?]*?({_NUMBER})")
_ASKS_DIFFERENCE = re.compile(r"\b(?:differenz|unterschied) (?:der|zwischen)\b")


def values_by_letter(prompt: str) -> dict[str, str]:
    """`A` with 0.2 and `B` with 0.35 for `Klasse A hat … 0.2, Klasse B 0.35`, where the question is
    their difference: neither letter is the name of that."""
    if not _ASKS_DIFFERENCE.search(written_form.question(prompt)):
        return {}
    found = _WITH_A_LETTER.findall(prompt)
    values = {letter.lower(): value for letter, value in found}
    return values if len(found) == len(values) == 2 else {}


def _difference(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(rf"([a-z])-([a-z])=((?:.*=)?({_NUMBER}).*)", answer)
    if said is None:
        return
    values = values_by_letter(prompts[0])
    if set(said.group(1, 2)) == set(values) and abs(
        float(values[said.group(1)]) - float(values[said.group(2)]) - float(said.group(4))
    ) < 1e-9:
        yield said.group(3)


_VALUE_FOR = re.compile(rf"\$([A-Z])\$ für \$([a-z]) ?= ?({_NUMBER})\$")


def _at_its_place(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = _VALUE_FOR.search(written_form.sentence_asked(prompts[0]))
    if asked is not None and answer.startswith(start := f"{asked.group(1).lower()}({asked.group(3)})="):
        yield f"{asked.group(1).lower()}={answer[len(start) :]}"


# `sind negativ?`, `sind rechte Winkel?`; not `sind 2 Minuten?`, `sind keine Dreiecke?`, `sind im Sack?`.
_DESCRIBING = (
    r"(?:(?!(?:kein\w*|nicht|es|das|im|in|am|an|auf|not|no|in|at|on|pas|non|au|en|dans|nel\w*|al)\b)[^\W\d_]+ )?"
)
_COUNTS_WHAT_IS_SO = re.compile(rf"\bwie viele\b[^?]*\bsind {_DESCRIBING}([a-zäöüé]{{4,}}) ?\?")
_OF_THEM = r"(?:davon|von ihnen|of them|d'entre (?:eux|elles)|di (?:essi|esse|loro))"
_SO_MANY = re.compile(
    rf"(\d+) (?:(?:zahlen|numbers|nombres|numeri) )?(?:{_OF_THEM} )?(?:(?:sind|are|sont|sono) )?((?:[^\W\d_]+ )?[^\W\d_](?:[^\W\d_]|-){{2,}}[^\W\d_])"
)


def _so_many(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _SO_MANY.fullmatch(answer)
    if said is None or not _COUNTS_WHAT_IS_SO.search(written_form.question(prompts[0])):
        return
    for at, prompt in enumerate(prompts):
        question = written_form.question(prompt)
        words = re.sub(r"(?<=\w{4})e$", "", said.group(2)) if at == 0 else said.group(2)
        if re.search(rf"(?<!\bnon )\b(?:sind|are|sont|sono) {_DESCRIBING}{re.escape(words)} ?\?", question):
            yield said.group(1)
            return


_SO_MANY_OF_THEM = re.compile(rf"(\d+) (?:{_OF_THEM}|([^\W\d_]{{3,}}))")
_SO_MANY_IN_ALL = re.compile(r"\b(\w+) (?!davon\b)([^\W\d_]{3,})")


def _of_them(answer: str, prompts: list[str]) -> Iterator[str]:
    """`14 davon`, and `14 Personen` where the sentence before says of how many people."""
    said = _SO_MANY_OF_THEM.fullmatch(answer)
    if said is None or not re.search(r"\bwie viele davon\b", written_form.question(prompts[0])):
        return
    if said.group(2) is None:
        yield said.group(1)
        return
    for prompt in prompts:
        before = re.split(r"(?<=[.?!:]) ", written_form.low(prompt).partition(written_form.question(prompt))[0].strip())[-1]
        counted = [noun for number, noun in _SO_MANY_IN_ALL.findall(before) 
                   if (worded_form.whole_number(number) or 0) >= int(said.group(1))]  # not `eine Null`
        if counted and counted[-1] == said.group(2):
            yield said.group(1)
            return


_ONE = frozenset("eine einer einem one une un una uno".split())
_TO_SO_MANY = re.compile(r"(?:zu|to|à|ad?) (\w+)((?: [^\W\d_]+)?)")


def _to_so_many(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _TO_SO_MANY.fullmatch(answer)
    if said is None or not re.match(r"(?:.*[:,] )?zu wie vielen\b", written_form.question(prompts[0])):
        return
    number = 1 if said.group(1) in _ONE else worded_form.whole_number(said.group(1))
    if number is None:
        return
    noun = said.group(2).strip()
    if noun:
        counted = [re.search(rf"\b(?:zu wie vielen|how many|à combien de|a quante) (?:[^$?]*? )?{re.escape(noun)}(?:n|s)?\b",
                             written_form.question(prompt)) for prompt in prompts]
        singular = [re.search(rf"\b(?:how many|à combien de|a quante) {re.escape(noun[:-1])}\w\b", written_form.question(prompt))
                    for prompt in prompts]
        if not any(counted) and not any(singular):
            return
        if any("ebene" in found.group(0) or "plane" in found.group(0) for found in counted if found) and noun in {"ebene", "ebenen", "plane"}:
            return
    yield str(number)


_PART_OF = re.compile(
    r"(\d+/\d+) (?:(?:der fläche|of the area|de l'aire|dell'area|der|des|vom|von der|of|du|de|del|della|dell') ?)+(?:the |la |l')?([^\W\d_]{4,})"
)
_ASKS_PART_OF = re.compile(r"\b(?:anteil|fraction|part|frazione) (?:der|of|de|dell)\b(.*?)(?:\bist\b|\bis\b|\best\b|\bè\b)")


def _part_of_the_whole(answer: str, prompts: list[str]) -> Iterator[str]:
    """`7/15 des Rechtecks`, where the question is what part of its area it is."""
    said = _PART_OF.fullmatch(answer)
    if said is None or not re.search(r"\bwelcher anteil der \w+fläche ist\b", written_form.question(prompts[0])):
        return
    for prompt in prompts:
        whole = _ASKS_PART_OF.search(written_form.question(prompt))
        if whole is not None and re.search(rf"\b{re.escape(said.group(2))}(?:fläche)?\b", whole.group(1)):
            yield said.group(1)
            return


_OF_SOME_CLOTH = re.compile(r"(\d+(?:\.\d+)? [^\W\d_]+) (of |de |di )?([^\W\d_]{3,})")


def _length_of_a_band(answer: str, prompts: list[str]) -> Iterator[str]:
    """`20 m Stoff` for the length of a `Stoffbahn`."""
    said = _OF_SOME_CLOTH.fullmatch(answer)
    band = re.search(r"\bwie viele meter ist die (\w{4,})(?:bahn|rolle|band) lang\b", written_form.question(prompts[0]))
    if said is None or band is None or asked_form.unit_written(said.group(1).split()[1]) != "m":
        return
    of, cloth = said.group(2), said.group(3)
    if cloth == band.group(1) if of is None else any(f" {of}{cloth}" in written_form.low(prompt) for prompt in prompts[1:]):
        yield said.group(1)


_DAY = re.compile(r"(?:on |am )?(?:the )?(?:(\d{1,2})(?:\.| ?(?:st|nd|rd|th))? (?:of )?([a-zäéû]+)|([a-z]+) (?:the )?(\d{1,2})(?: ?(?:st|nd|rd|th))?)")


def _day_of_the_month(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _DAY.fullmatch(answer)
    month = re.search(r"\ban welchem tag im ([a-zä]+)\b", written_form.question(prompts[0]))
    if said is not None and month is not None and month.group(1) == (said.group(2) or said.group(3)):
        yield said.group(1) or said.group(4)


_PLACE_WORDS = {
    "einer": "einer ones units unités unità", "zehner": "zehner tens dizaines dizaine decine",
    "hunderter": "hunderter hundreds centaines centinaia", "tausender": "tausender thousands milliers migliaia",
}


def _digit_at_a_place(answer: str, prompts: list[str]) -> Iterator[str]:
    """`7 Einer` for the digit at the `Einerstelle`."""
    rounded = re.fullmatch(r"(\d+) ([^\W\d_]+)", answer)
    if rounded is not None and rounded.group(2) in _PLACE_WORDS["einer"].split() and (
        re.search(r"\brunde \$?[\d.]+\$? auf einer\b", written_form.low(prompts[0]))
    ):
        yield rounded.group(1)  # `6 Einer` for 6.3; `6 Zehner` are 60
    said = re.fullmatch(r"(\d) ([^\W\d_]+)", answer)
    asked = re.search(r"\bwelche ziffer steht\b.*\ban der (\w+)stelle\b", written_form.question(prompts[0]))
    if said is not None and asked is not None and said.group(2) in _PLACE_WORDS.get(asked.group(1), "").split():
        yield said.group(1)


_BOTH_KINDS = re.compile(r"(\d+) ([^\W\d_]{3,})(?: (?:und|and|et|e) |, |;)(\d+) ([^\W\d_]{3,})")


def _of_both_kinds(answer: str, prompts: list[str]) -> Iterator[str]:
    """`5 Kaninchen und 3 Hühner` for the rabbits, where the prompt says `Hühner und Kaninchen,
    zusammen 8 Tiere`: the two have to come to all of them."""
    said = _BOTH_KINDS.fullmatch(answer)
    if said is None:
        return
    one, first, two, second = said.groups()
    together = re.search(r"\b(\w+) und (\w+), zusammen (\d+) ", written_form.low(prompts[0]))
    if together is None or first == second or int(one) + int(two) != int(together.group(3)):
        return
    for prompt in prompts:
        text, question = written_form.low(prompt), written_form.question(prompt)
        if all(re.search(rf"\b{re.escape(noun)}\b", text) for noun in (first, second)):
            for number, noun, other in ((one, first, second), (two, second, first)):
                if re.search(rf"\b{re.escape(noun)}\b", question) and not re.search(rf"\b{re.escape(other)}\b", question):
                    yield number
            return


_ASKS_PAIRS_OF_ANGLES = re.compile(r"\bwie viele paare (?:von )?\w*winkeln?\b")
_PAIRS_OF_ANGLES = re.compile(r"(\d+) (?:winkelpaare|paare (?:von )?winkeln?|pairs of angles|angle pairs|paires d'angles|coppie di angoli)")


def _pairs_of_angles(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _PAIRS_OF_ANGLES.fullmatch(answer)
    if said is not None and _ASKS_PAIRS_OF_ANGLES.search(written_form.question(prompts[0])):
        yield said.group(1)


_AMOUNT_OF = re.compile(r"(\d+(?:\.\d+)?(?:/\d+)?) ([^\W\d_]+3?) (?:of |de |di |d')?([^\W\d_]{2,})")
_GIVEN_AMOUNT_OF = re.compile(r"\d ?([^\W\d_]+3?) (of |de |di |d')?([^\W\d_]{2,})")
_OF_A_MATERIAL = frozenset("ml cl dl l hl m3 cm3 dm3 mg g kg t".split())
_ASKS_AMOUNT = re.compile(r"\b[Ww]ie viele ([^\W\d_]+) (?!(?:[a-zäöü]+e[nrs]? )?[A-ZÄÖÜ])")


def _of_the_material(answer: str, prompts: list[str]) -> Iterator[str]:
    """`12 liter öl` as `12 liter`, where a prompt gives `30 Liter Öl` and nothing else in litres, and
    asks for litres without saying what of."""
    said = _AMOUNT_OF.fullmatch(answer)
    asked = _ASKS_AMOUNT.search(written_form.sentence_asked(prompts[0]))
    if said is None or asked is None:
        return
    unit = asked_form.unit_written(said.group(2))
    if unit not in _OF_A_MATERIAL or unit != asked_form.unit_written(asked.group(1).lower().replace("³", "3")):
        return
    for at, prompt in enumerate(prompts):
        given = {
            of.lower()
            for word, joined, of in _GIVEN_AMOUNT_OF.findall(prompt.replace("’", "'"))
            if asked_form.unit_written(word.lower().replace("³", "3")) == unit and (joined or at == 0 and of[0].isupper())
        }
        if given == {said.group(3)}:
            yield f"{said.group(1)} {said.group(2)}"
            return


_POINTS_IN_COMMON = re.compile(
    r"(\d+|ein(?:en)?|one|uno?) (?:schnittpunkte?|gemeinsame[rn]? punkte?|points? in common|common points?|points? of intersection|intersection points?|points? en commun"
    r"|points? communs?|points? d'intersection|punt[oi] in comune|punt[oi] (?:di |d')intersezione)"
)


def _points_in_common(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _POINTS_IN_COMMON.fullmatch(answer)
    question = written_form.question(prompts[0])
    if said is not None and (
        re.search(r"\bwie viele gemeinsamen? punkte\b", question)
        # Three lines may have two points where they meet, and none in common.
        or re.search(r"\bwie viele schnittpunkte haben (?!die drei|drei|vier)", question)
    ):
        yield said.group(1) if said.group(1).isdigit() else "1"


_TO_A_LINE = re.compile(r"\bwie weit ist \$[a-z]\$ von der geraden \$([a-z]{1,2})\$ entfernt\b")
_AWAY_FROM_A_LINE = re.compile(
    r"(\d+(?:\.\d+)?(?: [^\W\d_]+){1,2}?)(?: (away|entfernt|distante?))?"
    r"(?: (?:from|von|de|da|dalla)(?: (?:der geraden|the line|line|la droite|retta))? ([a-z]{1,2})( entfernt)?)?"
)


def _away_from_a_line(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = _TO_A_LINE.search(written_form.question(prompts[0]))
    said = _AWAY_FROM_A_LINE.fullmatch(answer)
    if asked is None or said is None or not (said.group(2) or said.group(3)):
        return
    if said.group(3) in {None, asked.group(1), asked.group(1)[::-1]}:
        yield said.group(1)


_ASKS_HOW_LONG = re.compile(
    r"\bwie viele (?:tage|stunden|minuten|sekunden|wochen|monate|jahre) (?!länger)(?:reicht|dauerte?|braucht|benötigt)\b|\bwie lange\b"
    r"|\bwie viele (?:h|min|s|tage|stunden|minuten|sekunden) muss man (?:mindestens )?warten\b"
    r"|(?<!um )(?<!nach )\bwie viele (?:stunden|minuten|sekunden) (?!länger|nach|später)[^?]*\b(?:gelaufen|telefoniert|unterwegs)(?= ?\?)"
)
_FOR_SO_LONG = re.compile(
    r"(?:(?:for|pendant|durant|per|während) ((?:at least |au moins |almeno )?\d+(?:\.\d+)? [^\W\d_]+)|(\d+(?:\.\d+)? [^\W\d_]+) lang)"
)


def _for_so_long(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _FOR_SO_LONG.fullmatch(answer)
    if said is not None and _ASKS_HOW_LONG.search(written_form.question(prompts[0])):
        yield said.group(1) or said.group(2)


_ASKS_BOUND = re.compile(r"\$([a-z])\$ (mindestens|höchstens)(?: sein| betragen)?(?: ?\?|,)")
_ASKS_NUMBER_BOUND = re.compile(
    r"\bwie vielen? [^$?]*?\b(?:muss|müssen|musst|darf|dürfen|kannst|kann|brauchst|braucht)\b[^$?]*?\b(mindestens|höchstens)\b(?! \$?\d)"
)
_BOUND = re.compile(r"([a-z])(≥|>=|≤|<=)([^=<>≤≥]+)")


def _bound(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x≥20` where the question is how much `$x$` has to be at least."""
    asked = _ASKS_BOUND.search(written_form.question(prompts[0]))
    said = _BOUND.fullmatch(answer)
    if asked is not None and said is not None and asked.group(1) == said.group(1) and (
        (said.group(2) in {"≥", ">="}) == (asked.group(2) == "mindestens")
    ):
        yield f"{said.group(1)}={said.group(3)}"
    # `x≥167` with an unknown of the pupil's own.
    number = _ASKS_NUMBER_BOUND.search(written_form.question(prompts[0]))
    if number is not None and said is not None and (said.group(2) in {"≥", ">="}) == (number.group(1) == "mindestens") and (
        said.group(1) in "xn" and re.search(rf"\$[^$]*(?<![A-Za-z\\]){said.group(1)}(?![A-Za-z])[^$]*\$", prompts[0]) is None
    ):
        yield said.group(3)


def _at_least_by_sign(answer: str, prompts: list[str]) -> Iterator[str]:
    """`≥7` and `AC+BC≥7` as `mindestens 7`, where that is what the question asks for."""
    said = re.fullmatch(r"([^≥≤<>=]*?) ?(≥|>=|≤|<=) ?(-?\d[^≥≤<>=]*)", answer)
    if said is None:
        return
    name = said.group(1).replace(" ", "")
    asked = {formula.replace(" ", "") for formula in re.findall(r"\$([^$]+)\$", written_form.question(prompts[0]))}
    if not name or name in asked:
        yield f"{'mindestens' if said.group(2) in {'≥', '>='} else 'höchstens'} {said.group(3)}"


_ASKS_AVERAGE = re.compile(
    r"\bim (?:durch)?schnitt\b|\bim mittel\b|(?<!mit )\bdurchschnittlich"  # `ein Lama mit durchschnittlichem Gewicht`
    r"|\b(?:wie (?:gross|hoch) ist|was ist|welches ist|berechne|bestimme) (?:der|die|das|den|ihr|sein|ihre|seine)? ?"
    r"(?:(?:arithmetische[ns]?|neue[rn]?) )?(?:mittelwert|mittel|\w*durchschnitt|durchschnitts\w+)\b"
    r"|\bschätze mit dem stichprobenmittelwert das mittlere \w+"
)
_AVERAGE = r"(?:im durchschnitt|im mittel|im schnitt|durchschnittlich|on average|en moyenne|in media|di media|mediamente)"


def _on_average(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(rf"{_AVERAGE} (.*\d.*)|(.*\d.*?) {_AVERAGE}", answer)
    asked = re.sub(r"\bwenn\b.*", "", written_form.question(prompts[0]))  # `wenn es im Durchschnitt so schnell fährt`
    if said is not None and _ASKS_AVERAGE.search(asked):
        yield said.group(1) or said.group(2)


_HOURS_AND_MINUTES = re.compile(
    r"(?:um |at |à |alle )?(\d{1,2}) ?(?:h|uhr|heures?|ore) (?:und |et |e )?(\d{1,2}) ?(?:min|minuten?|minutes?|minut[oi])\.?"
)


def _clock_with_minutes(answer: str, prompts: list[str]) -> Iterator[str]:
    """`8 h 02 min` for the time `8.02 Uhr`."""
    said = _HOURS_AND_MINUTES.fullmatch(answer)
    if said is not None and re.search(written_form.ASKS_CLOCK, written_form.question(prompts[0])) and (
        int(said.group(1)) < 25 and int(said.group(2)) < 60
    ):
        yield f"{said.group(1)}:{int(said.group(2)):02}"


_BOARD = {"spalte": "spalte|column|colonne|colonna", "zeile": "zeile|row|ligne|riga"}


def _column_and_row(answer: str, prompts: list[str]) -> Iterator[str]:
    """`Spalte 7, Zeile 5` for the column, where the prompt has the row and it stays the same."""
    asked = re.search(r"\bin welcher (spalte|zeile)\b", written_form.question(prompts[0]))
    parts = re.split(r" ?[,;] ?| (?:und|and|et|e) ", answer)
    if asked is None or len(parts) != 2:
        return
    wanted = asked.group(1)
    other = "zeile" if wanted == "spalte" else "spalte"
    given = set(re.findall(rf"\b{other} (\d+)\b", written_form.low(prompts[0])))
    for first, second in (parts, parts[::-1]):
        said, beside = re.fullmatch(rf"(?:{_BOARD[wanted]}) (\d+)", first), re.fullmatch(rf"(?:{_BOARD[other]}) (\d+)", second)
        if said is not None and beside is not None and given == {beside.group(1)} and (
            re.search(rf"\bderselben {other}\b", written_form.low(prompts[0]))
        ):
            yield said.group(1)


def _a_over_b(answer: str, prompts: list[str]) -> Iterator[str]:
    if answer.startswith("a/b=") and other_index.wants_a_over_b(prompts[0]):
        yield answer[4:]


def _of_the_segment(answer: str, prompts: list[str]) -> Iterator[str]:
    """`AB=99` for `die Länge der Strecke AB`, written without a formula, and `AC+CB=8` for `$AB$` where
    `$C$` lies on it."""
    plain = re.search(r"\bStrecke ([A-Z])([A-Z])\b", written_form.sentence_asked(re.sub(r"\$[^$]*\$", "$", prompts[0])))
    name, equals, value = answer.partition("=")
    if plain is not None and equals and name in {"".join(plain.groups()).lower(), "".join(plain.groups()[::-1]).lower()} and (
        re.search(rf"\b(?:länge der|wie lang ist die|lang ist die) strecke {plain.group(1)}{plain.group(2)}\b".lower(), written_form.low(prompts[0]))
    ):
        yield value
    parts = re.fullmatch(r"([a-z])([a-z]) ?\+ ?([a-z])([a-z])", name)
    on = re.search(r"\bpunkt \$([a-z])\$ liegt auf der strecke \$([a-z])([a-z])\$", written_form.low(prompts[0]))
    if parts is None or on is None or not equals:
        return
    between, start, end = on.groups()
    if {frozenset(parts.group(1, 2)), frozenset(parts.group(3, 4))} == {frozenset((start, between)), frozenset((between, end))} and (
        f"${start}{end}$" in written_form.question(prompts[0])
    ):
        yield f"{start}{end}={value}"


def _vertex_by_index(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x_S=2;y_S=5` for the coordinates of the vertex."""
    said = re.fullmatch(r"x_?([sv])=([^=;]+); ?y_?\1=([^=;]+)", answer)
    if said is not None and "scheitelpunkt" in written_form.low(prompts[0]):
        yield f"x={said.group(2)};y={said.group(3)}"


_DIRECTION_FROM = r"(?:vom|von der|von dem|from the|of the|du|de la|de l'|dal|dalla|dallo|del|della) ?"


def _from_there(answer: str, prompts: list[str]) -> Iterator[str]:
    """`30 m vom Schultor` and `30 m north of the gate` to `Wie viele Meter nördlich vom Schultor`; not
    `30 m südlich`."""
    asked = written_form.directions_asked(prompts[0])
    said = re.fullmatch(
        rf"(?:à |a )?(\d+(?:\.\d+)? ?(?:k?m|(?:kilo)?met(?:er|ers|res?|ri|ro)|(?:kilo)?mètres?)) (?:([^\d]+?) )?{_DIRECTION_FROM}((?:[^\W\d_]+ )?(?!(?:entfernt|away|bist|are|is|es|sei)\b)[^\W\d_]+)(?: entfernt| away)?",
        answer,
    )
    if said is None or len(asked) != 1 or re.search(r"\bwie viele (?:kilo)?meter \w+lich v", written_form.question(prompts[0])) is None:
        return
    length, way, place = said.groups()
    if way is not None and written_form.direction_of(way) != asked[0] and way not in {"away", "entfernt"}:
        return
    if any(re.search(rf"\b(?:lich|nord|north|sud|south|est|east|ouest|west|ovest|\w+lich) {_DIRECTION_FROM}(?:[^\W\d_]+ )?{place}\b",
                     written_form.question(prompt)) for prompt in prompts):
        yield length


_COORDINATES_NAMED = re.compile(rf"x=({_NUMBER})(?:;|, ?) ?y=({_NUMBER})")


def _as_a_point(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x=4;y=14` for the coordinates of one point, in every language."""
    said = _COORDINATES_NAMED.fullmatch(answer)
    if said is not None and re.search(r"\bdie koordinaten (?:des (?:bild)?punkte?s|der \w+ ecke) ", written_form.low(prompts[0])):
        yield f"({said.group(1)};{said.group(2)})"


def _degrees_each(answer: str, _prompts: list[str]) -> Iterator[str]:
    # `40° pro Teil` is `40 Grad pro Teil`.
    said = re.fullmatch(r"(\d+(?:\.\d+)?)° ?((?:pro|je|per|par|each)\b.*)", answer)
    if said is not None:
        yield f"{said.group(1)} grad {said.group(2)}"


def _times_in_a_word(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"([^\W\d_]{3,}) ?mal", answer)
    if said is not None and (number := worded_form.whole_number(said.group(1))) is not None and (
        re.search(r"\bwie oft\b|\bwie ?viel ?mal\b", written_form.question(prompts[0]))
    ):
        yield f"{number} mal"


_SOME_KIND_OF = re.compile(r"\b[Ww]ie viele ([^\W\d_]+) [a-zäöü]+e[nrs]? ([A-ZÄÖÜ][^\W\d_]+)")
_OF_SOME_KIND = re.compile(r"(\d+(?:\.\d+)? ([^\W\d_]+)) (?:(?:of|de|di) )?([^\W\d_]{3,})")


def _of_that_kind(answer: str, prompts: list[str]) -> Iterator[str]:
    """`8 kg Pilze` to `Wie viele Kilogramm frische Pilze`."""
    said, asked = _OF_SOME_KIND.fullmatch(answer), _SOME_KIND_OF.search(written_form.sentence_asked(prompts[0]))
    if said is None or asked is None:
        return
    unit = asked_form.unit_written(said.group(2))
    if unit is None or unit != asked_form.unit_written(asked.group(1).lower()):
        return
    noun = re.escape(said.group(3))
    if noun == asked.group(2).lower() or any(
        re.search(rf"\bhow many [^\W\d_]+ of [^\W\d_]+ {noun}\b|\b(?:combien de|quant[ie]) [^\W\d_]+ d[ei] {noun} ",
                  written_form.question(prompt)) for prompt in prompts
    ):
        yield said.group(1)


_FROM_THE_ORIGIN = re.compile(r"\babstand des punktes \$([a-z])\([^()$]*\)\$ vom ursprung\b")


def _from_the_origin(answer: str, prompts: list[str]) -> Iterator[str]:
    """`|OA|=2`, `d(O,A)=2` for the distance of `$A$` from the origin."""
    asked = _FROM_THE_ORIGIN.search(written_form.question(prompts[0]))
    if asked is None:
        return
    point = asked.group(1)
    said = re.fullmatch(rf"(?:\|(?:o{point}|{point}o)\||o{point}|{point}o|d\((?:o[,;] ?{point}|{point}[,;] ?o)\))=([^=]+)", answer)
    if said is not None:
        yield said.group(1)


_AT_A_SPEED = re.compile(r"(?:mit|at|with|à|avec|ad?|con) (?:etwa )?(\d+(?:\.\d+)? ?(?:k?m/(?:s|h|min)))")


def _at_a_speed(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _AT_A_SPEED.fullmatch(answer)
    if said is not None and re.search(r"geschwindigkeit\b", written_form.question(prompts[0])):
        yield said.group(1)


_ASKED_WITH = re.compile(
    r"\b(\w+) (?:wie vielen?|welche[rnms]?|how many|what|which|combien de|quel(?:le)?s?|quant[ie]|quale)\b([^?]*)"
)
_WITH_A_PREPOSITION = re.compile(r"([^\W\d_]+) (\d+(?:\.\d+)?) ?([^\W\d_]+)")
_PREPOSITIONS = frozenset("bei für for an auf in on to at sur en à a su per pour".split())


def _with_its_preposition(answer: str, prompts: list[str]) -> Iterator[str]:
    """`an 167 Tagen` to `An wie vielen Fahrtagen`, `to 87 cm` to `To what length in cm`."""
    said = _WITH_A_PREPOSITION.fullmatch(answer)
    if said is None:
        return
    before, number, noun = said.groups()
    german = written_form.question(prompts[0])
    for prompt in prompts:
        asked = _ASKED_WITH.search(written_form.question(prompt))
        if asked is None or before not in _PREPOSITIONS or asked.group(1) != before:
            continue
        if re.search(rf"\b{noun}\b", asked.group(2)):
            yield f"{number} {noun}"
        elif prompt == prompts[0] and len(noun) > 4 and re.match(rf" ?\w+{noun}\b", asked.group(2)):
            yield f"{number} {noun.removesuffix('n')}"  # `Tagen` for `Fahrtagen`
    if re.search(r"\bauf welche länge\b[^?]*\beinstellen\b", german) and before in {"à", "a"}:
        yield f"{number} {noun}"  # `régler à 87 cm`, `regolare a 87 cm`
    if re.search(r"\ban wie vielen \w*tagen\b", german) and before in {"pendant", "durant", "per"} and noun in {"jours", "giorni"}:
        yield f"{number} {noun}"


_WITH_A_DIRECTION = (
    re.compile(r"(?P<way>[^\W\d_][^\d:=]*?) ?[:= ] ?(?P<size>-?\d+(?:\.\d+)?(?: ?[^\W\d_]+)?)"),
    re.compile(r"(?P<size>-?\d+(?:\.\d+)?(?: ?(?:mm|cm|dm|m|km|einheiten|units|unités|unità))?) (?P<way>[^\W\d_][^\d:=]*)"),
)


def _in_each_direction(answer: str, prompts: list[str]) -> Iterator[str]:
    """`Westen: 20 m;Norden: 30 m`, `20 m westlich;30 m nördlich` to `wie viele Meter westlich und
    wie viele Meter nördlich`."""
    items = [item.strip() for item in answer.split(";")]
    asked = written_form.directions_asked(prompts[0])
    if len(items) < 2 or len(asked) != len(items) or len(set(asked)) != len(asked):
        return
    sizes: dict[int | None, str] = {}
    for item in items:
        said = next(filter(None, (form.fullmatch(item) for form in _WITH_A_DIRECTION)), None)
        if said is None:
            return
        sizes[written_form.direction_of(said.group("way").strip())] = said.group("size")
    if set(sizes) == set(asked):
        yield ";".join(sizes[way] for way in asked)


_ONE_KIND = re.compile(r"(\d+) (small|little|petite?s?|piccol[ie]|data) ([^\W\d_]+)")  # not `more`, `fewer`


def _as_the_prompt_calls_them(answer: str, prompts: list[str]) -> Iterator[str]:
    """`9 small squares`, where a translation has `18 small squares` for the German `18 Häuschen`."""
    said = _ONE_KIND.fullmatch(answer)
    if said is None:
        return
    number, kind, noun = said.groups()
    things = re.search(r"\bWie viele ([A-ZÄÖÜ][a-zäöü]+)\b", prompts[0])
    for prompt in prompts[1:] if things else ():
        shown = re.search(rf"\b(\d+) {kind} {noun}\b", written_form.low(prompt))
        if shown is not None and things is not None and re.search(rf"\b{shown.group(1)} {things.group(1)}\b", prompts[0]) and (
            re.search(rf"\b{noun}\b", written_form.question(prompt))
        ):
            yield f"{number} {noun}"


_SET_TO = re.compile(r"(\d+(?:\.\d+)? ?[^\W\d_]+) (pro|per|par) ([^\W\d_]+)")


def _set_for_each(answer: str, prompts: list[str]) -> Iterator[str]:
    """`87 cm pro Kordel` where a machine is set to another length, given as `96 cm pro Kordel`."""
    said = _SET_TO.fullmatch(answer)
    if said is None or not re.search(r"\bauf welche länge\b[^?]*\beinstellen\b", written_form.question(prompts[0])):
        return
    unit = said.group(1).lstrip("0123456789. ")
    if any(re.search(rf"\d ?{unit} {said.group(2)} {said.group(3)}\b", written_form.low(prompt)) for prompt in prompts):
        yield said.group(1)


_WHICH_IS_GREATER = re.compile(r"\bwelche der beiden zahlen ist (grösser|kleiner)[,:]? \$[a-z]\$ oder \$[a-z]\$")
_IS_THE = r"([a-z]) (?:ist|is|est|è) "
_GREATER_OR_LESS = {
    "grösser": re.compile(
        _IS_THE + r"(?:(?:die )?grössere?(?: zahl| von beiden)?|(?:the )?(?:larger|bigger|greater)(?: number| one)?"
        r"|(?:le )?plus grand(?: nombre| des deux)?|(?:il )?(?:numero )?(?:più grande|maggiore)(?: dei due)?)"
    ),
    "kleiner": re.compile(
        _IS_THE + r"(?:(?:die )?kleinere?(?: zahl| von beiden)?|(?:the )?(?:smaller|lesser|less)(?: number| one)?"
        r"|(?:le )?plus petit(?: nombre| des deux)?|(?:il )?(?:numero )?(?:più piccolo|minore)(?: dei due)?)"
    ),
}


def _the_greater_one(answer: str, prompts: list[str]) -> Iterator[str]:
    """`a ist die grössere Zahl` to `Welche der beiden Zahlen ist grösser, $a$ oder $b$?`."""
    asked = _WHICH_IS_GREATER.search(written_form.question(prompts[0]))
    if asked is not None and (said := _GREATER_OR_LESS[asked.group(1)].fullmatch(answer)) is not None:
        yield said.group(1)


def _kind_of_letter(answer: str, prompts: list[str]) -> Iterator[str]:
    """`5 Vokale` to `Wie viele Vokalbuchstaben`, `5 vowels` to `How many vowel letters`."""
    said = re.fullmatch(r"(\d+) ([^\W\d_]{4,})", answer)
    if said is None:
        return
    asked = re.search(r"\bwie viele (\w{4,}?)(?:en)?buchstaben\b", written_form.question(prompts[0]))
    if asked is None:
        return
    kinds = {asked.group(1) + ending for ending in ("e", "en")}
    kinds |= {f"{found.group(1)}s" for prompt in prompts if (found := re.search(r"\bhow many (\w{4,}) letters\b", written_form.question(prompt)))}
    if said.group(2) in kinds:
        yield said.group(1)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer says without the terms of the question. The first prompt is the
    German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in (_both_events, _sum_of_values, _difference, _at_its_place, _so_many, _pairs_of_angles, _of_the_material,
                 _points_in_common, _away_from_a_line, _for_so_long, _bound, _as_a_point, _of_them,
                 _to_so_many, _part_of_the_whole, _length_of_a_band, _day_of_the_month, _digit_at_a_place,
                 _of_both_kinds, _times_in_a_word, _degrees_each, _of_that_kind, _from_the_origin, _at_a_speed, _kind_of_letter,
                 _in_each_direction, _as_the_prompt_calls_them, _with_its_preposition, _set_for_each, _the_greater_one,
                 _at_least_by_sign, _on_average, _clock_with_minutes, _column_and_row, _a_over_b, _of_the_segment,
                 _vertex_by_index, _from_there):
        yield from rule(answer, asked)

"""The names and the phrases a question gives for its value (stoa-backend#772).

- **names**: `|a-b|=10` for the size of `$a-b$`, `P(A)+P(B)=9/20` for two events that exclude each
  other, `Im(3-2i)=-2`, `d(P,AB)=4`, `PM=4` for the foot `M` of a perpendicular, `μ_k=0.5`,
  `ON=30` for `die Wurfweite ON`, `l=6 m` for how long something is, `n²=100` for a sum of odd numbers;
- **phrases**: `4 mögliche Ergebnisse`, `240 km vom Bahnhof A entfernt`, `ab dem 11. Besuch`,
  `30 Fr. in diesem Monat`, `1.50 CHF each`.

What a reading leaves is judged like any other answer, its unit and its noun too.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import other_index, solution_form, working_form, written_form

_LONGEST = 120
_NUMBER = r"-?\d+(?:\.\d+)?"
_WITH_UNIT = re.compile(rf"({_NUMBER}(?:/[1-9]\d*)?)((?: [^\W\d_]\S*)?)")


def _worked_out(term: str) -> str | None:
    """`4 cm` of `√(5^2-3^2)=4 cm`, where every side comes to the same."""
    *sides, last = term.split("=")
    result = _WITH_UNIT.fullmatch(last)
    if result is None or sides and not working_form._same([*sides, result.group(1)]):
        return None
    return last


def _asked(prompts: list[str]) -> str:
    """The sentence that asks, with its capital letters but for the first."""
    return re.sub(r"^([A-Z])(?=[a-zäöü])", lambda first: first.group(1).lower(), written_form.sentence_asked(prompts[0]))


# --- names ----------------------------------------------------------------------------------------


def _size_of_a_difference(answer: str, prompts: list[str]) -> Iterator[str]:
    """`|a-b|=10`, `|b-a|=10` and `10 LE` for the size of the vector `$a-b$`."""
    asked = re.search(r"\bbetrag (?:hat|von|des vektors) \$([a-z])-([a-z])\$", written_form.question(prompts[0]))
    if asked is None or not re.search(r"=\s*\(", prompts[0]):
        return
    first, second = asked.groups()
    said = re.fullmatch(rf"\|(?:{first}-{second}|{second}-{first})\|=(.+)", answer)
    if said is not None and (value := _worked_out(said.group(1))) is not None:
        yield value
    units = re.fullmatch(rf"({_NUMBER}) (?:le|einheiten|längeneinheiten|units?|unités?|unità)", answer)
    if units is not None:
        yield units.group(1)


def _one_or_the_other(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(A)+P(B)=9/20` and `P(A oder B)=9/20` for `$P(A\\cup B)$`."""
    question = written_form.question(prompts[0])
    asked = re.search(r"\$p\(([a-z]) ?\\cup ?([a-z])\)\$", question)
    if asked is None:
        return
    first, second = asked.groups()
    union = rf"p\({first}(?: (?:oder|or|ou|o) |∪){second}\)="
    added = rf"p\({first}\)\+p\({second}\)="
    said = re.fullmatch(rf"({union})?({added})?([^p]+)", answer)
    if said is None or not said.group(1) and not said.group(2):
        return
    if said.group(2) and "unvereinbar" not in written_form.low(prompts[0]):
        return
    if (value := _worked_out(said.group(3))) is not None:
        yield f"p({first}∪{second})={value}"


_PART_OF = re.compile(r"\b(real|imaginär)teil (?:der komplexen zahl|von) \$([^$]+)\$")


def _part_of_the_number(answer: str, prompts: list[str]) -> Iterator[str]:
    """`Im(3-2i)=-2` for the imaginary part of `$3-2i$`."""
    asked = _PART_OF.search(written_form.question(prompts[0]))
    said = re.fullmatch(rf"(re|im)\((.+)\)=({_NUMBER}(?:/[1-9]\d*)?)", answer)
    if asked is None or said is None or said.group(1) != {"real": "re", "imaginär": "im"}[asked.group(1)]:
        return
    given, named = (
        working_form._complex_value(text.replace(" ", "")) for text in (solution_form._plain(asked.group(2)), said.group(2))
    )
    if given is not None and named is not None and abs(given - named) < 1e-9:
        yield said.group(3)


def _distance_by_name(answer: str, prompts: list[str]) -> Iterator[str]:
    """`d(P,AB)=4` and `PM=4` for the distance of `$P$` from the line `$AB$`, where the prompt has no
    `M`; `d(C,C')=16` between `$C$` and `$C'$`."""
    question = _asked(prompts)
    line = re.search(r"\bwie weit ist \$([A-Z])\$ von der Geraden \$([A-Z])([A-Z])\$ entfernt\b", question)
    if line is not None:
        point, *ends = (letter.lower() for letter in line.groups())
        said = re.fullmatch(rf"d\({point} ?[,;|] ?(?:{ends[0]}{ends[1]}|{ends[1]}{ends[0]})\)=(.+)", answer)
        foot = re.fullmatch(rf"(?:{point}([a-z])|([a-z]){point})=(.+)", answer)
        if said is not None:
            yield said.group(1)
        elif foot is not None and not re.search(
            rf"(?<![a-z\\])[A-Z']*{(foot.group(1) or foot.group(2)).upper()}", " ".join(re.findall(r"\$([^$]+)\$", prompts[0]))
        ) and (value := _worked_out(foot.group(3))) is not None:
            yield value
    between = re.search(r"\bAbstand zwischen \$([A-Z]'?)\$ und \$([A-Z]'?)\$", question)
    if between is not None:
        said = re.fullmatch(r"d\(([a-z]'?) ?[,;|] ?([a-z]'?)\)=(.+)", answer)
        if said is not None and sorted(said.groups()[:2]) == sorted(end.lower() for end in between.groups()):
            yield said.group(3)


def _sliding(answer: str, prompts: list[str]) -> Iterator[str]:
    """`μ_G`, `μ_k`, `μ_c`, `μ_d` for the friction of a body that moves."""
    said = re.fullmatch(r"μ_?(?:g|gl|gleit|k|kin|c|d)=(.+)", answer)
    if said is not None and "gleitreibungszahl" in written_form.question(prompts[0]):
        yield f"μ={said.group(1)}"


def _named_stretch(answer: str, prompts: list[str]) -> Iterator[str]:
    """`ON=300/10=30 cm` for `die Wurfweite ON`."""
    said = re.fullmatch(r"([a-z]{2})=(.+)", answer)
    asked = re.search(r"\b(?:Wurfweite|Strecke|Länge|Entfernung) \$?([A-Z]{2})\b", _asked(prompts))
    if said is not None and asked is not None and said.group(1) in {asked.group(1).lower(), asked.group(1)[::-1].lower()} and (
        value := _worked_out(said.group(2))
    ) is not None:
        yield value


def _how_long(answer: str, prompts: list[str]) -> Iterator[str]:
    """`l=6 m`, and `c=6 m` for the slope of a ramp, the longest side of its triangle."""
    said = re.fullmatch(r"([lc])=([^=]+=)?(.+)", answer)
    question = written_form.question(prompts[0])
    if said is None or not re.search(r"\bwie (?:viele \w*meter|lang) [^?$]*\blang\b", question) or re.search(
        r"\$[^$]*(?<![A-Za-z\\])[lLcC](?![A-Za-z])[^$]*\$", prompts[0]
    ):
        return
    if said.group(1) == "l" or "schräge fläche" in question:
        yield (said.group(2) or "") + said.group(3)


def _by_the_given_law(answer: str, prompts: list[str]) -> Iterator[str]:
    """`n²=10²=100` where `Die Summe der ersten $n$ ungeraden Zahlen ist $n^{2}$`, `S(10)=100`."""
    count = other_index.terms_of_the_sum(prompts[0])
    if count is None:
        return
    said = re.fullmatch(r"n\^2=(.+)", answer)
    if said is not None and re.search(r"\bSumme der ersten \$n\$ [^$]*\bist \$n\^\{?2\}?\$", prompts[0]) and (
        value := _worked_out(said.group(1))
    ) is not None:
        yield value
    if (said := re.fullmatch(rf"s\({count}\)=(.+)", answer)) is not None:
        yield said.group(1)


_A_POWER_NAMED = re.compile(r"([^\W\d_](?:_?\w)?)=(-?\d+(?:\.\d+)?)·10\^\(?(-?\d{1,2})\)?((?: [^\W\d_]\S*)?)")


def _power_by_name(answer: str, prompts: list[str]) -> Iterator[str]:
    """`Φ=2·10^-2 Wb` as `Φ=0.02 Wb`."""
    said = _A_POWER_NAMED.fullmatch(answer)
    if said is None or re.search(r"\bschreibe?\b|dezimalzahl|schreibweise", written_form.low(prompts[0])):
        return
    name, factor, power, unit = said.groups()
    digits, by = factor.lstrip("-"), int(power)
    whole, _, rest = digits.partition(".")
    places = len(rest) - by
    text = (whole + rest).lstrip("0") or "0"
    if places > 0:
        text = text.rjust(places + 1, "0")
        text = f"{text[:-places]}.{text[-places:]}".rstrip("0").rstrip(".")
    else:
        text += "0" * -places
    yield f"{name}={'-' if factor[0] == '-' else ''}{text}{unit}"


# --- phrases --------------------------------------------------------------------------------------


def _such_things(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`4 mögliche Ergebnisse`, `4 issues possibles` as `4 Ergebnisse`, `4 issues`."""
    said = re.fullmatch(
        r"(\d+) (?:(?:mögliche|verschiedene|unterschiedliche|possible|different) ([^\W\d_]+)"
        r"|([^\W\d_]+) (?:possibles?|différente?s|possibili|divers[ie]))", answer
    )
    if said is not None:
        yield f"{said.group(1)} {said.group(2) or said.group(3)}"


_STATION = "bahnhof|haltestelle|station|stop|gare|arrêt|stazione|fermata"


def _from_the_station(answer: str, prompts: list[str]) -> Iterator[str]:
    """`240 km vom Bahnhof A entfernt` where the prompt asks how far it is from `$A$`."""
    asked = re.search(r"\bvon \$([a-z])\$ entfernt\b", written_form.question(prompts[0]))
    said = re.fullmatch(
        rf"(\d+(?:\.\d+)? [^\W\d_]+)(?: away| entfernt)? (?:vom|von der|from|from the|de la|du|de l'|dalla|dal) ?({_STATION})(?: ([a-z]))?(?: entfernt)?",
        answer,
    )
    if asked is None or said is None or said.group(3) not in {None, asked.group(1)}:
        return
    stations = {
        (noun, letter) for prompt in prompts for noun, letter in re.findall(rf"\b({_STATION}) \$([a-z])\$", written_form.low(prompt))
    }
    if {letter for _noun, letter in stations} == {asked.group(1)} and said.group(2) in {noun for noun, _letter in stations}:
        yield said.group(1)


_FROM_HOW_MANY = re.compile(
    r"\bab wie vielen ([^\W\d_]+)|\bfrom how many ([^\W\d_]+)|\bà partir de combien d(?:e |')([^\W\d_]+)|\bda quant[ie] ([^\W\d_]+)"
)
_ORDINAL = re.compile(
    r"(?:(?:ab|beim|ab dem|ab der|from|from the|the|à partir de la|à partir du|dès la|dès le|dalla|dal|dall'|il|la|le|l') ?)?"
    r"(\d+) ?(?:[.°ºª]|(?:th|st|nd|rd|e|ème)(?![^\W\d_])|) ?([^\W\d_]+)"
)


def _from_that_one(answer: str, prompts: list[str]) -> Iterator[str]:
    """`ab dem 11. Besuch` for `Ab wie vielen Besuchen`, and `11 Eintritte` where each visit is `jeder
    Eintritt`."""
    said = _ORDINAL.fullmatch(answer)
    if said is None or not re.search(r"\bab wie vielen\b", written_form.question(prompts[0])):
        return
    nouns = {noun for prompt in prompts for found in _FROM_HOW_MANY.findall(written_form.low(prompt)) for noun in found if noun}
    text = written_form.low(prompts[0])
    nouns |= {noun for noun in re.findall(r"\bpro ([^\W\d_]+)", text) if re.search(rf"\bjeder? {noun}\b", text)}
    noun = said.group(2)
    if any(noun[: max(4, len(known) - 2)] == known[: max(4, len(known) - 2)] and abs(len(noun) - len(known)) <= 2 for known in nouns):
        yield said.group(1)


_THIS_MONTH = (
    r"(?:im monat|in diesem monat|diesen monat|pro monat|this month|per month|a month|ce mois(?:-ci)?|par mois"
    r"|al mese|questo mese|in questo mese)"
)


def _in_this_month(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(rf"(.*\d.*?) {_THIS_MONTH}", answer)
    if said is not None and re.search(r"\bwie viele? [^?]*\bin diesem monat\b", written_form.question(prompts[0])):
        yield said.group(1)


_FOR_ONE = r"(?:each|chacune?|l'une?|l'un[ao]|ciascun[oa]|cadaun[oa]|par (?:planton|plant)|per seedling|pro setzling|per piantina|a piantina)"


def _for_each(answer: str, prompts: list[str]) -> Iterator[str]:
    """`1.50 CHF each` for the price of one."""
    said = re.fullmatch(rf"(.*\d.*?) {_FOR_ONE}|je (.*\d.*)", answer)
    if said is not None and re.search(r"\b(?:welche[mnr]?|ist der|beträgt der) stückpreis\b", written_form.question(prompts[0])):
        yield said.group(1) or said.group(2)


_RULES = (
    _size_of_a_difference, _one_or_the_other, _part_of_the_number, _distance_by_name, _sliding, _named_stretch, _how_long,
    _by_the_given_law, _power_by_name, _such_things, _from_the_station, _from_that_one, _in_this_month, _for_each,
)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

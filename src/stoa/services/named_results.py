"""The name of a result, and a word of the question next to it (stoa-backend#772).

- **names**: `P(erreicht)=2/3`, `P_mech=1100 W`, `v_max=1 m/s` at the resting place, `v_ges=50` of two
  components, `V_A-V_B=300 V` and `ΔU=300 V` for `$U_{AB}$`, `U_sek=12 V`, `y_S=1` for a least value;
- **words**: `nach 18 min`, `2.5 s nach A`, `144 blaue Quadrate`, `8.5 Fr. Rückgeld`,
  `8 fünfstellige Zahlen`, `22 Bäume` for pear trees, `540° zusammen`.

Another event, power, colour, coin or point is no reading. What a reading leaves is judged like any
other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import asked_phrases, written_form

_LONGEST = 120
_NUMBER = r"\d+(?:\.\d+)?"
_worked_out = asked_phrases._worked_out


# --- names ----------------------------------------------------------------------------------------

_THAT_SHE = (
    re.compile(r"\bdass (?:sie|er|es) (?:die|den|das) (?P<noun>[^\W\d_]+) (?P<verb>[^\W\d_]+)(?= ?\?)"),
    re.compile(r"\bthat (?:she|he|it) (?P<verb>[^\W\d_]+) the (?P<noun>[^\W\d_]+)(?= ?\?)"),
    re.compile(r"\bqu'(?:elle|il) (?P<verb>[^\W\d_]+) (?:la |le |l')(?P<noun>[^\W\d_]+)(?= ?\?)"),
    re.compile(r"\bche (?P<verb>[^\W\d_]+) (?:la |il |lo |l')(?P<noun>[^\W\d_]+)(?= ?\?)"),
)
# A verb in the mood of the question and as a pupil writes it alone.
_ALONE = {"atteigne": "atteint", "raggiunga": "raggiunge"}


def _what_she_does(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(erreicht)=2/3` and `P(H)=2/3` for the chance that she reaches the `Hütte`."""
    said = re.fullmatch(r"p\(([^\W\d_]+)\)=([^p]+)", answer)
    if said is None or not _THAT_SHE[0].search(written_form.question(prompts[0])):
        return
    for prompt in prompts:
        for form in _THAT_SHE:
            asked = form.search(written_form.question(prompt).replace("’", "'"))
            if asked is None:
                continue
            verb, noun = asked.group("verb"), asked.group("noun")
            letter = noun[0] if not re.search(rf"\$[^$]*(?<![A-Za-z\\]){noun[0]}(?![A-Za-z])", prompt, re.IGNORECASE) else verb
            if said.group(1) in {verb, _ALONE.get(verb, verb), letter} and (value := _worked_out(said.group(2))) is not None:
                yield value


#: The names of an asked quantity by what the German question asks for, and the plain letter.
_NAMES: tuple[tuple[re.Pattern[str], re.Pattern[str], str], ...] = (
    (  # what a motor gives: not P_el, P_V or P_zu
        re.compile(r"\bwelche mechanische leistung\b[^?]*\bgibt (?:er|sie|es|der \w+) ab\b"),
        re.compile(r"p_?(?:mech|mec|méc|méca|mecc|meca|ab|out|u|utile|nutz)"), "p",
    ),
    (  # the speed is the greatest at the resting place
        re.compile(r"\bgeschwindigkeit\b[^?]*\bbeim durchgang durch die gleichgewichtslage\b"),
        re.compile(r"v_?(?:max|m|0)"), "v",
    ),
    (  # two components at the end of a fall: not v_0, v_x or v_y
        re.compile(r"\bgeschwindigkeit beim (?:aufprall|aufschlag|auftreffen)\b"),
        re.compile(r"v_?(?:f|e|end|ende|ges|gesamt|res|tot|total|fin|aufprall|impact)"), "v",
    ),
    (  # not U_p or U_1
        re.compile(r"\bspannung an der sekundärspule\b"),
        re.compile(r"[uv]_?(?:s|sek|sec|sekundär|secondary|secondaire|secondario|2)"), "u_2",
    ),
    (
        re.compile(r"\b(?:kleinsten|grössten|kleinste|grösste) wert von \$y ?= ?[^$]*x\^\{?2\}?[^$]*\$(?:\.| ?\?|$)"),
        re.compile(r"y_?(?:s|v|scheitel|vertex|sommet|vertice)"), "y",
    ),
)


def _by_its_name(answer: str, prompts: list[str]) -> Iterator[str]:
    """`v=1 m/s` of `v_max=1 m/s` at the resting place, `P=1100 W` of `P_mech=1150-50=1100 W`."""
    name, _, rest = answer.partition("=")
    question = written_form.question(prompts[0])
    for asked, names, letter in _NAMES:
        if not names.fullmatch(name) or not asked.search(question) or not rest:
            continue
        # A letter the prompt gives another value is no name for this one.
        below = name.replace("_", "")[1:]
        if re.search(rf"\${name[0]}_\{{?(?:\\text\{{)?{below}\b", written_form.low(prompts[0])) and letter != "u_2":
            continue
        value = _worked_out(rest)
        if value is not None:
            yield f"{letter}={value}"


_VOLTAGE_BETWEEN = re.compile(r"\bspannung \$u_\{?(?:\\text\{)?([a-z])([a-z])\}*\$")


def _potential_difference(answer: str, prompts: list[str]) -> Iterator[str]:
    """`300 V` of `V_A-V_B=300 V`, `ΔV=300 V` and `V_AB=300 V` for `$U_{AB}$`."""
    asked = _VOLTAGE_BETWEEN.search(written_form.question(prompts[0]))
    if asked is None:
        return
    one, other = asked.groups()
    said = re.fullmatch(
        rf"(?:(?:[△δ] ?[uv]|[uv]_?{one}{other})=)?(?:([vuφ])_?{one} ?- ?\1_?{other}=)?([^a-z=;]+=)*({_NUMBER}(?: v)?)", answer
    )
    if said is not None and re.match(r"[△δuvφ]", answer) and (value := _worked_out(re.sub(r"^(?:[^=]*[a-z△δφ][^=]*=)+", "", answer))) is not None:
        yield value


# --- words next to a value ------------------------------------------------------------------------

_TIME = rf"{_NUMBER} ?(?:s|sek\.?|sekunden?|seconds?|secs?|secondes?|second[oi]|min\.?|minuten?|minutes?|minut[oi])"
_HOW_LONG_AFTER = re.compile(r"\bwie viele (minuten|sekunden) (?:nach dem|nach der|später als \$([a-z])\$)")


def _after_so_long(answer: str, prompts: list[str]) -> Iterator[str]:
    """`18 min` of `nach 18 min`, `2.5 s` of `2.5 s nach A` and of `2.5 s später als A`."""
    asked = _HOW_LONG_AFTER.search(written_form.question(prompts[0]))
    if asked is None:
        return
    said = re.fullmatch(rf"(?:nach|after|après|dopo) ({_TIME})", answer)
    if said is None and asked.group(2) is not None:
        point = rf"(?:(?:punkt|point|(?:le )?point|(?:il )?punto) )?{asked.group(2)}"
        said = re.fullmatch(
            rf"({_TIME}) (?:(?:nach|after|après|dopo) {point}|(?:später|later|plus tard|più tardi|dopo)(?: (?:als|than|que|di) {point})?)",
            answer,
        )
    if said is not None:
        yield said.group(1)


_COLOURS = {
    "blau": ("blaue", "blue", "bleu", "blu"), "rot": ("rote", "red", "rouge", "ross"), "gelb": ("gelbe", "yellow", "jaune", "giall"),
    "grün": ("grüne", "green", "vert", "verd"), "schwarz": ("schwarze", "black", "noir", "ner"),
}
_PAINTED = re.compile(
    rf"\bwie viele ([^\W\d_]+) (?:de[rs] [^?]*)?sind ({'|'.join(_COLOURS)}) (bemalt|angemalt|gefärbt)\?"
)
_COUNTED = (
    re.compile(r"\bwie viele ([^\W\d_]+)"), re.compile(r"\bhow many ([^\W\d_]+)"),
    re.compile(r"\bcombien (?:de |d')([^\W\d_]+)"), re.compile(r"\bquant[ie] ([^\W\d_]+)"),
)


def _nouns(prompts: list[str]) -> dict[int, str]:
    """What each language's question counts, by the language's place in `_COUNTED`."""
    found: dict[int, str] = {}
    for prompt in prompts:
        question = written_form.question(prompt).replace("’", "'")
        for at, form in enumerate(_COUNTED):
            if (counted := form.search(question)) is not None:
                found.setdefault(at, counted.group(1))
    return found


def _with_its_colour(answer: str, prompts: list[str]) -> Iterator[str]:
    """`144 Quadrate` of `144 blaue Quadrate`, where it is asked how many are painted blue."""
    asked = _PAINTED.search(written_form.question(prompts[0]))
    said = re.fullmatch(r"(\d+) (.+)", answer)
    if asked is None or said is None:
        return
    german, english, french, italian = _COLOURS[asked.group(2)]
    for at, noun in _nouns(prompts).items():
        painted = (
            rf"{german}r? {noun}",
            rf"{english} {noun}",
            rf"{noun} (?:(?:qui sont |sont )?(?:peint|color|colori)[eé]?s? en {french}|{french}e?s?)",
            rf"{noun} (?:(?:dipint|colorat)[ie] di {italian}[oi]?|{italian}(?:[oiea]|hi)?)",
        )[at]
        if re.fullmatch(painted, said.group(2)):
            yield f"{said.group(1)} {noun}"
            return


_CHANGE = re.compile(r"\bwie viele? (?:franken )?rückgeld bekommt\b")


def _change(answer: str, prompts: list[str]) -> Iterator[str]:
    """`8.5 fr.` of `8.5 fr. Rückgeld`, `8.5 francs change`, `8.5 fr. de monnaie`."""
    money = r"(?:fr\.?|chf|franken|francs?|franchi|sfr\.?)"
    said = re.fullmatch(
        rf"({_NUMBER} ?{money}|{money} ?{_NUMBER}) (?:rückgeld|(?:in |of |as )?change|(?:en |de )?(?:retour|monnaie)|(?:di )?resto)", answer
    )
    if said is not None and _CHANGE.search(written_form.question(prompts[0])):
        yield said.group(1)


_DIGITS = {
    "zwei": ("two", "deux", "due"), "drei": ("three", "trois", "tre"), "vier": ("four", "quatre", "quattro"),
    "fünf": ("five", "cinq", "cinque"), "sechs": ("six", "six", "sei"),
}


def _with_so_many_digits(answer: str, prompts: list[str]) -> Iterator[str]:
    """`8 Zahlen` of `8 fünfstellige Zahlen`, where the prompt is about such numbers and no others."""
    said = re.fullmatch(r"(\d+) (.+)", answer)
    kinds = set(re.findall(r"\b([^\W\d_]+)stelligen? zahlen\b", written_form.low(prompts[0])))
    if said is None or len(kinds) != 1 or not re.search(r"\bwie viele (?:solche )?zahlen\b", written_form.question(prompts[0])):
        return
    kind = kinds.pop()
    if kind not in _DIGITS:
        return
    english, french, italian = _DIGITS[kind]
    if re.fullmatch(
        rf"(?:solche )?{kind}stellige zahlen|{english}[- ]digit numbers|nombres (?:à|de) {french} chiffres|numeri (?:di|a) {italian} cifre",
        said.group(2),
    ):
        yield said.group(1)


def _as_trees(answer: str, prompts: list[str]) -> Iterator[str]:
    """`22` of `22 Bäume`, where pear trees are asked for: less exact, and no other kind of tree."""
    said = re.fullmatch(r"(\d+) (?:bäume|trees|arbres|alberi)", answer)
    if said is not None and re.search(r"\bwie viele [^\W\d_]{3,}bäume sind (?:es|das)\?", written_form.question(prompts[0])):
        yield said.group(1)


def _all_together(answer: str, prompts: list[str]) -> Iterator[str]:
    """`540°` of `540° zusammen`, where the question is how many degrees angles are together."""
    said = re.fullmatch(
        rf"({_NUMBER} ?°) ?(?:zusammen|insgesamt|total|in total|in all|altogether|together|au total|en tout|ensemble|in totale|in tutto|insieme)",
        answer,
    )
    if said is not None and re.search(r"\bwie viele grad\b[^?]*\b(?:zusammen|insgesamt)\b", written_form.question(prompts[0])):
        yield said.group(1)


_RULES = (
    _what_she_does, _by_its_name, _potential_difference, _after_so_long, _with_its_colour, _change, _with_so_many_digits, _as_trees,
    _all_together,
)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

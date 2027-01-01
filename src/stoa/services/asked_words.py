"""Right answers in the words and the names a question itself gives (stoa-backend#772).

- **a value with its place**: `k=1 bei x=0` where `$x^{2}+1\\ge k$` is as small as that, `h(1)=32` for
  `nach 1 Minute`, `y(40)=15` for `$y$` at 40 `Stück`, `G(5)=1125` where the prices come to it;
- **the usual index**: `F_H=30 N` down a slope, `I_R3=2 A` through `$R_{3}$`, `I_1+I_2=1.5 A` in the main line;
- **a distance** `d(A,B)=7`, `d(P,E)=2`; **the size of the number worked out**, `|5+12i|=13` for `$|z_{1}+z_{2}|$`;
- **the perimeter by its triangle** (`U_DEF=30`), **the least and the greatest value by its index**
  (`v_min=15`, `k_max=1`, `x_S=3`), **the asked fraction written out** (`(x-y)/(x+y)=-1/7`);
- **the zero of a derivative** (`f'(x)=2x-4=0;x=2`), **roots multiplied and divided** (`√12:√3=2`), **one of
  several calculations with a step more** (`2/3·1/2=2/6=1/3`);
- **what a share is of or what it is** (`25% vom Einkaufspreis`, `25% Gewinn`, `3/8 des Preises`);
- **words of the question** after the value: `into 8 equal parts`, `24 h au minimum`, `6 lang`,
  `6 cm Papier`, `32 m au-dessus du sol`.

What a reading leaves is judged like any other answer; another name, place or word is not read.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import asked_form, solution_form, working_form, written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?"
_AT = r"(?:bei|für|wenn|at|for|when|if|pour|en|quand|si|per|in|con|quando|se)"


def _formulas(prompt: str) -> list[str]:
    return re.findall(r"\$([^$]+)\$", prompt)


# --- a value with its place -----------------------------------------------------------------------

_ALWAYS_AT_LEAST = re.compile(r"\$([^$=<>]+)\\ge(?:q)?\s*([a-z])\s*\$")
_VALUE_AND_PLACE = re.compile(rf"(?:([a-z])(?:_?max)?=)?({_NUMBER}),? {_AT} ([a-z])=({_NUMBER})")


def _bound_at_a_place(answer: str, prompts: list[str]) -> Iterator[str]:
    """`k=1 bei x=0` for the greatest `$k$` that `$x^{2}+1$` never falls below."""
    said, law = _VALUE_AND_PLACE.fullmatch(answer), _ALWAYS_AT_LEAST.search(prompts[0])
    if said is None or law is None or said.group(1) not in {None, law.group(2)}:
        return
    if re.search(rf"\bgrösste (?:mögliche )?wert von \${law.group(2)}\$", written_form.question(prompts[0])) is None:
        return
    term, letter, place = solution_form._plain(law.group(1)), said.group(3), said.group(4)
    worths = [solution_form._worth(term, letter, at) for at in (place, f"{place}+0.01", f"{place}-0.01")]
    if None not in worths and abs(worths[0] - float(said.group(2))) < 1e-9 and min(worths) == worths[0]:  # type: ignore[operator,type-var]
        yield said.group(2)


_AT_A_NUMBER = re.compile(rf"([a-z])\(({_NUMBER})\)=(.+)")
_NAMED_AT = re.compile(rf"([a-z])=([^=]+(?:=[^=]+)*?),? {_AT} ([a-z])=({_NUMBER})")
_AFTER_A_TIME = re.compile(rf"\bnach ({_NUMBER}) (?:sekunden?|minuten?|stunden?|tage?n?|wochen?|monate?n?|jahre?n?|s|min|h)\b")


def _at_the_asked_place(answer: str, prompts: list[str]) -> Iterator[str]:
    question = written_form.question(prompts[0])
    said = _AT_A_NUMBER.fullmatch(answer)
    if said is not None and set(_AFTER_A_TIME.findall(question)) == {said.group(2)} and "$" not in question:
        yield f"{said.group(1)}={said.group(3)}"  # `h(1)=32` as `h=32`
    # `pro Tag $x$ Stück, … $y$ Tage … bei 40 Stück`
    named = _NAMED_AT.fullmatch(answer)
    if said is None and named is None:
        return
    name, place = (said.group(1), said.group(2)) if said is not None else (named.group(1), named.group(4))  # type: ignore[union-attr]
    value = said.group(3) if said is not None else named.group(2)  # type: ignore[union-attr]
    counted = dict(re.findall(r"\$([a-z])\$ ([^\W\d_]+)", written_form.low(prompts[0])))
    others = [letter for letter in counted if letter != name]
    if name not in counted or len(others) != 1 or named is not None and named.group(3) != others[0]:
        return
    if re.search(rf"\bwie viele {counted[name]}\b[^?]* bei {re.escape(place)} {counted[others[0]]}\b", question):
        yield f"{name}={value}"


_PRICE_RISES = re.compile(
    r"\bfür (\d+) fr\. ein\. bei einem verkaufspreis von (\d+) fr\. verkauft er täglich (\d+) stück; "
    r"jede preiserhöhung um 1 fr\. senkt den verkauf um (\d+) stück"
)


def _profit_at_a_price(answer: str, prompts: list[str]) -> Iterator[str]:
    """`G(5)=1125` for the profit with a price 5 Fr. higher, and `G(45)` with this price."""
    said = _AT_A_NUMBER.fullmatch(answer)
    given = _PRICE_RISES.search(written_form.low(prompts[0]))
    if said is None or given is None or said.group(1) not in "gp":
        return
    cost, price, sold, fewer = map(int, given.groups())
    result = re.match(_NUMBER, said.group(3).rpartition("=")[2])
    at = float(said.group(2))
    if result is not None and any(
        (price + more - cost) * (sold - fewer * more) == float(result.group(0)) and more >= 0 for more in (at, at - price)
    ):
        yield f"{said.group(1)}={said.group(3)}"


# --- names ----------------------------------------------------------------------------------------

_DISTANCE = re.compile(r"d\(([a-z]) ?[,;|] ?([a-z])\)=(.+)")


def _distance(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _DISTANCE.fullmatch(answer)
    asked = re.search(r"\bwie lang ist (?:die strecke )?\$([A-Z])([A-Z])\$", re.sub("^W", "w", written_form.sentence_asked(prompts[0])))
    if said is not None and asked is not None and {said.group(1), said.group(2)} == {end.lower() for end in asked.groups()}:
        yield f"{''.join(asked.groups()).lower()}={said.group(3)}"


_FROM_A_LINE = re.compile(
    r"\bAbstand (?:des (?:Punkte?s|Mittelpunkte?s|Ursprungs)|vom (?:Punkt|Mittelpunkt|Ursprung)) ?(?:\$([A-Z])\$ |\([^()]*\) |)"
    r"(?:von der|zur) (?:Ebene|Geraden|Leitung)(?: \$([^$]+)\$)?"
)


def _distance_from_a_line(answer: str, prompts: list[str]) -> Iterator[str]:
    """`d(P,E)=2` for a point and a plane without letters; the letters a prompt gives have to be right."""
    said = re.fullmatch(r"d\(([a-z]) ?[,;|] ?([a-z]{1,2})\)=(.+)", answer)
    asked = _FROM_A_LINE.search(written_form.sentence_asked(prompts[0]))
    if said is None or asked is None or said.group(1) == said.group(2) != "d":
        return
    point, line = asked.groups()
    line = line if line is not None and re.fullmatch(r"[A-Za-z]{1,2}", line) else None
    if point is not None and point.lower() != said.group(1) or line is not None and line.lower() not in {said.group(2), said.group(2)[::-1]}:
        return
    if line is not None or re.fullmatch("[^abc]", said.group(2)):  # `d(A,B)` is between two points
        yield f"d={said.group(3)}"


# What the question asks for, the names that say it, and the letter without them.
_WITH_AN_INDEX = (
    (re.compile(r"\bkomponente der gewichtskraft hangabwärts\b"), re.compile(r"[fwpg]_?(?:h|p|x|gh|ha|∥|\|\||//)=(.+)"), "f"),
    (re.compile(r"\bwelche spannung liegt an ihm\b"), re.compile(r"u_?r=(.+)"), "u"),
    (re.compile(r"\bendgeschwindigkeit\b"), re.compile(r"v_?(?:term|terminal)=(.+)"), "v"),
)


def _by_a_usual_index(answer: str, prompts: list[str]) -> Iterator[str]:
    """`F_H=30 N` for the part of a weight down the slope, `I_R3=2 A` for the current through `$R_{3}$`,
    `v_lim=4` for a `vitesse limite`, `v_P=0.4` for the recoil of a person."""
    question = written_form.question(prompts[0])
    for asks, named, letter in _WITH_AN_INDEX:
        if (said := named.fullmatch(answer)) is not None and asks.search(question):
            yield f"{letter}={said.group(1)}"
    through = re.search(r"\bstrom(?:stärke)? durch \$r_\{?(\d)\}?\$", question)
    if through is not None and (said := re.fullmatch(rf"i_?r_?{through.group(1)}=(.+)", answer)) is not None:
        yield f"i={said.group(1)}"
    if "endgeschwindigkeit" in question:
        said = re.fullmatch(r"v_?(lim|limite|l|t)=(.+)", answer)
        words = " ".join(written_form.low(prompt) for prompt in prompts[1:])
        if said is not None and ("terminal" in words if said.group(1) == "t" else re.search(r"\b(?:vitesse|velocità) limite\b", words)):
            yield f"v={said.group(2)}"
    recoil = re.search(r"\brückstossgeschwindigkeit (?:der|des) (?:\w+ )?([^\W\d_])", question)
    if recoil is not None and (said := re.fullmatch(rf"v(?:_?[r{recoil.group(1)}]|')=(.+)", answer)) is not None:
        yield f"v={said.group(1)}"


def _sum_of_the_branches(answer: str, prompts: list[str]) -> Iterator[str]:
    """`I_1+I_2=1.5 A` for the main line, with every branch."""
    said = re.fullmatch(r"(?:i(?:_?ges)?=)?(i_?\d(?:\+i_?\d)+)=(.+)", answer)
    if said is None or not re.search(r"\bin der hauptleitung\b", written_form.question(prompts[0])):
        return
    branches = re.findall(r"\d", said.group(1))
    if "parallel" in prompts[0] and sorted(branches) == sorted(set(re.findall(r"\$R_\{?(\d)\}? ?=", prompts[0]))):
        yield f"i={said.group(2)}"


_COMPLEX_GIVEN = re.compile(r"\$\s*(z_\{?\d\}?|z|w)\s*=\s*([^$=]*i[^$=]*)\$")


def _size_of_the_sum(answer: str, prompts: list[str]) -> Iterator[str]:
    """`|5+12i|=√169=13` where `$|z_{1}+z_{2}|$` is asked for and comes to the size of this number."""
    asked = re.search(r"\$\s*\|([^|$]+)\|\s*\$", written_form.sentence_asked(prompts[0]))
    given = {re.sub(r"[{}_]", "", name): value.replace(" ", "") for name, value in _COMPLEX_GIVEN.findall(prompts[0])}
    if asked is None or not given:
        return
    term = re.sub(r"[{}_\s]", "", asked.group(1))
    said = re.fullmatch(r"(?:\|([^|=]+)\|=)?\|([^|=]+)\|=([^|]+)", answer)
    if said is None or said.group(1) is not None and re.sub(r"[_\s]", "", said.group(1)) != term:
        return
    wanted = working_form._complex_value(re.sub("|".join(sorted(given, key=len, reverse=True)), lambda name: f"({given[name.group(0)]})", term))
    named = working_form._complex_value(said.group(2))
    sides = said.group(3).split("=")
    if wanted is not None and named is not None and abs(wanted - named) < 1e-9 and working_form._same(sides):
        yield sides[-1]


_ASKS_PERIMETER = re.compile(
    r"\b(?:[Bb]erechne den|[Ww]ie gross ist der|beträgt der|misst der) Umfang (?:von|des (?:\w+ )?Dreiecks) \$(?:\\triangle ?)?((?:[A-Z]'?){3,4})\$ ?[.?]"
)


def _perimeter_of(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"[up](?:_?\(?△?|\(△?)((?:[a-z]'?){3,4})\)?=(.+)", answer)
    asked = _ASKS_PERIMETER.search(written_form.sentence_asked(prompts[0]))
    if said is None or asked is None:
        return
    points, wanted = (re.findall(r"[a-z]'?", name.lower()) for name in (said.group(1), asked.group(1)))
    if points == wanted or len(wanted) == 3 and sorted(points) == sorted(wanted):
        yield said.group(2)


_LEAST_OR_GREATEST_OF = re.compile(r"\b(kleinste|grösste)[nr]? (?:mögliche[nr]? |ganzzahlige[nr]? )?wert von \$([a-z])\$")
_AT_LEAST_OR_MOST = re.compile(r"\$([a-z])\$ (?:[^$?.]*? )?(mindestens|höchstens)\b")
_TURNS = re.compile(r"\ban welcher stelle (?:\$x\$ )?(?:wechselt \$f\$ von (fallend|steigend) zu|hat \$f\$ ein (?:lokales )?(minimum|maximum))")
_BY_INDEX = re.compile(r"([a-z])_?(min|max|minimum|maximum|minimal|maximal|minimo|massimo|s)=(.+)")


def _by_its_index(answer: str, prompts: list[str]) -> Iterator[str]:
    """`v_min=15` for `$v$ mindestens`, `k_max=1` for the greatest `$k$`, `x_min=3` and `x_S=3` for the
    place where a parabola turns."""
    said = _BY_INDEX.fullmatch(answer)
    if said is None:
        return
    question, (name, index, value) = written_form.question(prompts[0]), said.groups()
    turns = _TURNS.search(question)
    if turns is not None:
        least = turns.group(1) == "fallend" or turns.group(2) == "minimum"
        law = re.search(r"\$\s*f\s*\(x\)\s*=([^$=]+)\$", prompts[0])
        parabola = law is not None and set(re.findall(r"\^\{?(\d+)", law.group(1))) == {"2"} and "\\" not in law.group(1)
        if name == "x" and (parabola if index == "s" else index.startswith("mi") == least):
            yield f"x={value}"
        return
    asked = _LEAST_OR_GREATEST_OF.search(question)
    bound = _AT_LEAST_OR_MOST.search(question)
    if asked is not None:
        letter, least = asked.group(2), asked.group(1) == "kleinste"
    elif bound is not None:
        letter, least = bound.group(1), bound.group(2) == "mindestens"
    else:
        return
    if index != "s" and name == letter and index.startswith("mi") == least:
        yield f"{name}={value}"


def _asked_fraction(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = re.search(r"\b(?:[Bb]erechne|[Ww]ie gross ist|[Bb]estimme)(?: den Wert von)? \$(\\frac[^$=]+)\$", written_form.sentence_asked(prompts[0]))
    name, equals, value = answer.partition("=")
    if asked is None or not equals or not re.search(r"[a-z]", name):
        return

    def plain(term: str) -> str:
        return re.sub(r"\((\w+)\)", r"\1", re.sub(r"\s", "", term).replace(":", "/"))

    wanted = plain(solution_form._plain(asked.group(1)).lower())
    if wanted in {plain(name), f"({plain(name)})"}:
        yield value


# --- working --------------------------------------------------------------------------------------

_DERIVATIVE = re.compile(r"f'\(x\)=([^=]+)(=0)?")


def _zero_of_the_derivative(answer: str, prompts: list[str]) -> Iterator[str]:
    """`2x-4=0;x=2` of `f'(x)=2x-4=0;x=2`, and `f(1)=-1` of `f'(x)=3x^2-3=0;x=1;f(1)=-1`."""
    first, *steps = [step.strip() for step in re.split(r";|, | ?(?:→|⇒) ?", solution_form._TYPED_ARROW.sub(" ⇒ ", answer))]
    said = _DERIVATIVE.fullmatch(first)
    if said is None or not 1 <= len(steps) <= 8 or not solution_form._is_the_derivative(said.group(1), prompts[0]):
        return
    equations = [f"{said.group(1)}=0", *steps] if said.group(2) else steps
    yield ";".join(equations)
    if len(equations) < 3:
        return
    *equations, solution, value = equations
    solved, worth = re.fullmatch(rf"x=({_NUMBER})", solution), re.fullmatch(rf"f\(({_NUMBER})\)=.+", value)
    if solved is None or worth is None or solved.group(1) != worth.group(1):
        return
    if all(
        "x" in step and not step.startswith("x=") and solution_form.holds(step, "x", solved.group(1))
        and not solution_form.holds(step, "x", f"{solved.group(1)}+0.37")
        for step in equations
    ):
        yield value


def _roots_together(answer: str, prompts: list[str]) -> Iterator[str]:
    """`√2·√8=√16=4` and `√12:√3=2`, the roots of the prompt."""
    first, *sides = answer.split("=")
    if not sides or not re.fullmatch(r"√\(?\d+\)?[:/·]?√\(?\d+\)?", first) or not re.fullmatch(_NUMBER, sides[-1]):
        return
    if re.findall(r"\d+", first) == re.findall(r"\\sqrt\{(\d+)\}", prompts[0]) and working_form._same([first, *sides]):
        yield sides[-1]


def _each_with_its_steps(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`2/3·2/3=4/9;2/3·1/2=2/6=1/3` with one step for each."""
    items = [item.strip().split("=") for item in answer.split(";")]
    if not 2 <= len(items) <= 6 or max(map(len, items)) < 3 or min(map(len, items)) < 2:
        return
    if all(re.fullmatch(r"[\d.+\-·:/() ]+", side) for sides in items for side in sides) and all(map(working_form._same, items)):
        yield ";".join(f"{sides[0]}={sides[-1]}" for sides in items)


# --- what a share is of ---------------------------------------------------------------------------

_SHARE_IS = (
    re.compile(r"\bwie ?viele? prozent (?:des|der) ([^\W\d_]+) (?:beträgt|macht|ist) (?:der|die|das) ([^\W\d_]+)"),
    re.compile(r"\bwhat percentage of the ([^?]+?) is the ([^\W\d_]+)"),
    re.compile(r"\bquel pourcentage (?:du|de la) ([^?]+?) représente (?:le|la) ([^\W\d_]+)"),
    re.compile(r"\bquale percentuale (?:del|della) ([^?]+?) è (?:il|la) ([^\W\d_]+)"),
)


def _percent_of_what(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"(\d+(?:\.\d+)?%) (?:(vom|von der|des|der|of the|of|du|de la|del|della|de|di) )?(.+)", answer)
    if said is None or not _SHARE_IS[0].search(written_form.question(prompts[0])):
        return
    percent, of, what = said.groups()
    for prompt in prompts:
        for asked in filter(None, (form.search(written_form.question(prompt).replace("’", "'")) for form in _SHARE_IS)):
            whole, part = asked.groups()
            if asked.re is _SHARE_IS[0]:
                right = of in {"vom", "von der", "des", "der"} and what in {whole, re.sub(r"(?<=\w{4})e?s$", "", whole)}
            else:
                right = of in {"of the", "of", "du", "de la", "del", "della"} and what == whole
            if right or of in {None, "de", "di"} and what == part:
                yield percent
                return


_MONEY = r"(?:fr\.?|chf|franken|francs?|franchi)"


def _so_much_profit(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = re.search(r"\bberechne den (?:grössten |maximalen )?(\w*gewinn) \(in fr", written_form.question(prompts[0]))
    said = re.fullmatch(rf"(\d+(?:\.\d+)? {_MONEY}) (?:de |di |of )?([^\W\d_]+)", answer)
    if asked is not None and said is not None and said.group(2) in {asked.group(1), "gewinn", "profit", "bénéfice", "guadagno"}:
        yield said.group(1)


_OF_THE_PRICE = re.compile(
    r"((?:um |by |de |di )?\d+/\d+) (?:(?:des|vom) (?:(?:ursprünglichen|alten|bisherigen) )?preis(?:es)?|of the (?:(?:original|old|initial) )?price"
    r"|du prix(?: (?:initial|d'origine))?|del prezzo(?: (?:iniziale|originale))?)"
)


def _part_of_the_price(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _OF_THE_PRICE.fullmatch(answer)
    if said is not None and re.search(
        r"\bum welchen bruchteil (?:des ursprünglichen preises ist|wurde (?:ihr|sein|der) preis)\b", written_form.question(prompts[0])
    ):
        yield said.group(1)


# --- words of the question ------------------------------------------------------------------------

_INTO = re.compile(r"\binto how many (?:such )?([a-z ]+?) (?:was|were|is|are|can|do|does|did|will)\b")


def _into_so_many(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"into (\d+)(?: (.+))?", answer)
    for asked in filter(None, (_INTO.search(written_form.question(prompt)) for prompt in prompts)):
        phrase = asked.group(1)
        head = phrase.partition(" of ")[0].split()[-1]
        if said is not None and said.group(2) in {None, phrase, phrase.partition(" of ")[0], head}:
            yield said.group(1)
            return


_AT_THE_LEAST = r"(?:mindestens|at least|au moins|almeno|au minimum|al minimo|at (?:the )?minimum|at the least|minimum|minimal)"
_AT_THE_MOST = r"(?:höchstens|maximal|max\.?|maximum|at most|at (?:the )?maximum|au plus|au maximum|al massimo|massimo)"


def _at_the_least(answer: str, prompts: list[str]) -> Iterator[str]:
    """`24 h au minimum`, `35.5 kg maximal`, `max. 35.5 kg`, where the question asks for that much."""
    for word, words in (("mindestens", _AT_THE_LEAST), ("höchstens", _AT_THE_MOST)):
        said = re.fullmatch(rf"(\d.*?),? {words}|{words} (\d.*)", answer)
        if said is not None and re.search(rf"\b{word}\b", written_form.question(prompts[0])) and f"{word} {said.group(2)}" != answer:
            yield f"{word} {said.group(1) or said.group(2)}"


_HOW_FAR = (
    (re.compile(r"\bwie lang (?:ist|sind|war|wird|muss|darf)\b"), r"lang|long|de long(?:ueur)?|in length|di lunghezza|lung[oa]"),
    (re.compile(r"\bwie hoch (?:ist|war|reicht|liegt)\b(?!.*(?:preis|temperatur|kosten|lohn|betrag|zins))|\bwie viele meter über dem boden\b"),
     r"hoch|high|tall|de haut(?:eur)?|in height|di altezza|alt[oa]"),
    (re.compile(r"\bwie breit (?:ist|sind|war|wird)\b"), r"breit|wide|de large(?:ur)?|in width|di larghezza|larg[oa]"),
)


def _so_long(answer: str, prompts: list[str]) -> Iterator[str]:
    """`6 lang` to `Wie lang war sie`, `32 m hoch` to `Wie hoch` and to how far above the ground."""
    question = written_form.question(prompts[0])
    for asks, words in _HOW_FAR:
        said = re.fullmatch(rf"([\d.√π/]+(?: ?(?!(?:de|di|in) )([^\W\d_]+))?) (?:{words})", answer)
        if said is not None and asks.search(question) and (
            said.group(2) in {None, "π"} or asked_form.unit_written(said.group(2)) in {"mm", "cm", "dm", "m", "km"}
        ):
            yield said.group(1)


_STRIP = (
    re.compile(r"\bein (\w{4,})(streifen)\b"), re.compile(r"\ba (strip) of ([^\W\d_]+)"),
    re.compile(r"\bune (bande) de ([^\W\d_]+)"), re.compile(r"\buna (striscia) di ([^\W\d_]+)"),
)


def _of_the_strip(answer: str, prompts: list[str]) -> Iterator[str]:
    """`6 cm Papier` where some of a `Papierstreifen` is left."""
    said = re.fullmatch(r"(\d+(?:\.\d+)? [^\W\d_]+) (.+)", answer)
    if said is None or not re.search(r"\bwie viele (?:milli|zenti|dezi)?meter bleiben übrig\b", written_form.question(prompts[0])):
        return
    for prompt in prompts:
        for at, strip in enumerate(form.search(written_form.low(prompt)) for form in _STRIP):
            if strip is None or _STRIP[0].search(written_form.low(prompts[0])) is None:
                continue
            first, second = strip.groups()
            right = (
                {first, first + second}, {f"of {second}", f"of the {first}"},
                {f"de {second}", f"de la {first}"}, {f"di {second}", f"della {first}"},
            )[at]
            if said.group(2) in right:
                yield said.group(1)
                return


def _above_the_ground(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(
        r"(?:(?:à|a) )?(\d+(?:\.\d+)?(?: [^\W\d_]+)?) (?:au-dessus du sol|du sol|sopra il suolo|al di sopra del suolo|dal suolo)", answer
    )
    if said is not None and re.search(r"\bwie viele meter über dem boden\b", written_form.question(prompts[0])):
        yield said.group(1)


def _by_less(answer: str, prompts: list[str]) -> Iterator[str]:
    """`um -2 m`, where a change may be negative."""
    said = re.fullmatch(r"(?:um|by|de|di) ?(-\d.*)", answer)
    if said is not None and re.search(r"\bum wie ?viele?\b", written_form.question(prompts[0])):
        yield said.group(1)


def _so_many_thousand(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(
        rf"(?:(?:um|by|de|di) )?(\d+(?:\.\d+)?) (?:tausend|thousand|mille|milliers?|migliaia|mila)(?: (?:de |di )?{_MONEY})?", answer
    )
    if said is not None and re.search(r"\bwie viele tausend franken\b", written_form.question(prompts[0])):
        yield said.group(1)


def _apart(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(r"(\d+(?:\.\d+)? [^\W\d_]+) (?:apart|auseinander|de distance|di distanza)", answer)
    if said is not None and re.search(r"\bwie weit (?:sind|liegen) [^?]*\bvoneinander entfernt\b", written_form.question(prompts[0])):
        yield said.group(1)


def _one_after_another(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`2, 3 und 4` as `2;3;4`."""
    said = re.fullmatch(rf"((?:x=)?{_NUMBER}(?:, {_NUMBER})+),? (?:und|and|et|e) ({_NUMBER})", answer)
    if said is not None:
        yield ";".join((*said.group(1).split(", "), said.group(2)))


_RULES = (
    _distance_from_a_line, _by_a_usual_index, _sum_of_the_branches, _by_less, _so_many_thousand, _apart, _one_after_another,
    _bound_at_a_place, _at_the_asked_place, _profit_at_a_price, _distance, _size_of_the_sum, _perimeter_of, _by_its_index,
    _asked_fraction, _zero_of_the_derivative, _roots_together, _each_with_its_steps, _percent_of_what, _so_much_profit,
    _part_of_the_price, _into_so_many, _at_the_least, _so_long, _of_the_strip, _above_the_ground,
)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer says without what the question says too. The first prompt is the
    German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

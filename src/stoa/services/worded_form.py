"""An answer said in words where the key holds the bare value (stoa-backend#772).

`asked_form` leaves out what a prompt asks for; this module reads the answer that
says the value another way than the key does. Each reading is judged like any other
answer, and each needs a prompt that asks for it:

- **none**: where a number of things is counted, `keine`, `none`, `aucune`, `nessuna`
  are `0`, also with the noun (`kein Komma`). Where a value is asked for they are not;
- **a multiple**: to `Das Wievielfache`, `Faktor 1.33`, `1.33 times`, `das Zweifache`, `double`, `il doppio` are `2`;
- **a fraction in words**: to `Welcher Bruchteil`, `drei Viertel`, `three quarters` are
  `3/4`, also with what it is a part of (`3/4 des Kreises`), and to any other prompt the
  words alone. Not where the prompt itself has them: writing them down again is no answer;
- **about**: where the asked value itself is an approximate or a rounded one (`Wie viele
  Fische leben ungefähr im Teich?`), `etwa 4000` is `4000`. An approximate given value does not
  count, nor does a prompt that wants only the number;
- **exactly, at least, at most**: `genau einen` before a counted number always, `mindestens
  einer` only where the prompt asks for the least number (`mindestens`, `ab wie vielen`),
  `höchstens` for the most;
- **a list joined by a word**: `8, 12 and 6` is `8, 12 und 6` and `x=5 or x=6` is
  `x=5 oder x=6`, so they count where the author lists the German one. Whether a word may
  join the values at all stays the author's call;
- **a sign in words**: `minus 9`, `moins 9` are `-9`, `75 Prozent` is `75%`;
- **the prompt's own preposition**: to `Um wie viele Kinder`, `um 6 Kinder`, `6 Kinder mehr`,
  to `Ab wie vielen Besuchen`, `ab 11`;
- **a calculation that is true**: `2·6=12` is `12`. The result is stated and right; a false
  one stays wrong;
- **how it is typed**: quotation marks around the whole answer, `$\\frac{3}{4}$`, `21 Uhr 45`,
  `drei Mal`, `55 kg und 500 g`;
- **which column**: `6. Spalte`, `the 6th column`, `sechste` are `6`;
- **a mixed number** where the prompt asks for a reduced fraction: `1 1/4` is `5/4`, if
  its fraction is reduced itself and the prompt does not want an improper fraction.

Answers come normalized (`answer_judging.normalize_answer`): lower case, `ss` for `ß`,
one space between a number and a word, no space next to `=`, `;` and brackets.
"""

from __future__ import annotations

import ast
from collections.abc import Iterable, Iterator
from fractions import Fraction
import math
import re

from stoa.services import asked_form

_NUMBERS: dict[str, int] = {
    word: number
    for number, words in enumerate(
        (
            "ein eine einen einem einer eins one a an un une uno una",
            "zwei two deux due",
            "drei three trois tre",
            "vier four quatre quattro",
            "fünf five cinq cinque",
            "sechs six sei",
            "sieben seven sept sette",
            "acht eight huit otto",
            "neun nine neuf nove",
            "zehn ten dix dieci",
            "elf eleven onze undici",
        ),
        start=1,
    )
    for word in words.split()
}


def whole_number(word: str) -> int | None:
    return int(word) if word.isdecimal() and len(word) < 6 else _NUMBERS.get(word)


# --- none ------------------------------------------------------------------------

_NONE = re.compile(
    r"(?:keine?[nrs]?|none|no|aucune?|nessun[oa]?|nessun')(?: ?(?<=[ '])(?P<noun>[^\W\d_].*))?"
)


def _none(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _NONE.fullmatch(answer)
    if match and any(asked_form.counts_things(prompt) for prompt in prompts):
        yield f"0 {match.group('noun')}" if match.group("noun") else "0"


# --- multiples --------------------------------------------------------------------

_ASKS_MULTIPLE = re.compile(r"\bwievielfache\b", re.IGNORECASE)
_MULTIPLES = {
    2: "doppelt doppelte double twice doppio doppia",
    3: "triple thrice triplo tripla",
    4: "quadruple quadruplo",
}
_MULTIPLE_WORDS = {word: number for number, words in _MULTIPLES.items() for word in words.split()}
_FOLD = re.compile(r"(?:das |the |le |il )?(.+?)[ -]?(?:fache?s?|mal)")
_TIMES = re.compile(
    r"(?:(?:auf )?das )?(-?\d+(?:\.\d+)?)(?:[ -]?fach(?:e|en|es)?|[ -]?mal| times| ?x| fois| volte)"
    r"|(?:(?:um|by|d'|di|mit) ?)?(?:(?:den|einen|dem|einem|the|a|un|le|il) )?(?:faktor|factor(?: of)?|facteur|fattore) (?:von |de |di )?(-?\d+(?:\.\d+)?)"
)
_ARTICLE = re.compile(r"^(?:das |the |le |il |la )")


def _multiple(answer: str, prompts: list[str]) -> Iterator[str]:
    if not any(_ASKS_MULTIPLE.search(prompt) for prompt in prompts):
        return
    named = _MULTIPLE_WORDS.get(_ARTICLE.sub("", answer))
    if named is not None:
        yield str(named)
    times = _TIMES.fullmatch(answer)
    if times is not None:
        yield times.group(1) or times.group(2)
    fold = _FOLD.fullmatch(answer)
    if fold is not None:
        number = whole_number(fold.group(1))
        if number is not None:
            yield str(number)


# --- fractions in words --------------------------------------------------------------

_ASKS_FRACTION = re.compile(
    r"\b(?:bruchteil|welche[rn] anteil|welcher bruch ist)\b", re.IGNORECASE
)
_PART_OF_WHAT = re.compile(
    r"\b(?:bruchteil|anteil|(?:what|which) fraction|quelle fraction|(?:quale|che) frazione)"
    r"\s+((?:[\w'’]+\s*){2,4})",
    re.IGNORECASE,
)
_DENOMINATORS: dict[str, int] = {
    word: number
    for number, words in {
        2: "halb halbe halbes half halves demi demie demis mezzo mezza mezzi",
        3: "drittel third thirds tiers terzo terzi",
        4: "viertel quarter quarters fourth fourths quart quarts quarto quarti",
        5: "fünftel fifth fifths cinquième cinquièmes quinto quinti",
        6: "sechstel sixth sixths sixième sixièmes sesto sesti",
        7: "siebtel siebentel seventh sevenths septième septièmes settimo settimi",
        8: "achtel eighth eighths huitième huitièmes ottavo ottavi",
        9: "neuntel ninth ninths neuvième neuvièmes nono noni",
        10: "zehntel tenth tenths dixième dixièmes decimo decimi",
        12: "zwölftel twelfth twelfths douzième douzièmes dodicesimo dodicesimi",
    }.items()
    for word in words.split()
}
_HALVES = frozenset("die hälfte|hälfte|half|a half|the half|la moitié|moitié|la metà|metà".split("|"))


def _fraction_of(words: str) -> str | None:
    """`drei viertel`, `3 viertel`, `dreiviertel`, `three-quarters` as `3/4`."""
    if words in _HALVES:
        return "1/2"
    for split in (words.replace("-", " ").split(), _run_together(words)):
        if len(split) == 2:
            numerator, denominator = whole_number(split[0]), _DENOMINATORS.get(split[1])
            if numerator is not None and denominator is not None:
                return f"{numerator}/{denominator}"
    return None


def _run_together(word: str) -> list[str]:
    for name in _DENOMINATORS:
        if word.endswith(name) and word.removesuffix(name) in _NUMBERS:
            return [word.removesuffix(name), name]
    return []


def _lower(prompt: str) -> str:
    return " ".join(prompt.lower().replace("’", "'").replace("ß", "ss").split())


def _shown_in_words(prompt: str) -> set[Fraction]:
    """The values a prompt has as fractions in words (`3 Viertel`, `die Hälfte`)."""
    words = re.findall(r"[\w-]+", _lower(prompt))
    values = {_fraction_of(" ".join(words[at : at + 2])) for at in range(len(words))}
    values |= {_fraction_of(word) for word in words}
    return {Fraction(value) for value in values if value is not None and not value.endswith("/0")}


def _fraction(answer: str, prompts: list[str]) -> Iterator[str]:
    said = [answer]
    asked = any(_ASKS_FRACTION.search(prompt) for prompt in prompts)
    for text in map(_lower, prompts) if asked else ():
        for match in _PART_OF_WHAT.finditer(text):
            words = match.group(1).split()
            for size in range(2, len(words) + 1):
                tail = " " + " ".join(words[:size])
                if answer.endswith(tail):
                    said.append(answer.removesuffix(tail))
    for form in said:
        value = _fraction_of(form)
        if value is None:
            if form != answer and re.fullmatch(r"\d+/\d+", form):
                yield form
        # Every exercise is stored in German, so its prompt tells what is only copied.
        elif Fraction(value) not in _shown_in_words(prompts[0]):
            yield value


# --- about, exactly, at least ------------------------------------------------------------

_ABOUT = re.compile(
    r"(?:etwa|ca\.?|circa|zirka|ungefähr|rund|about|around|approximately|approx\.?|roughly"
    r"|environ|à peu près|all'incirca|~|≈) ?(?=[\d-])"
)
# `ungefähr` of the asked value, not of a given one (`etwa 3 m lang`, `etwa eine Stunde`).
_ASKS_ABOUT = re.compile(
    r"\b(?:ungefähr|etwa|circa|zirka|ca\.|rund|schätzungsweise)(?=[\s.,?!)])(?!\s+(?:\$|\d|eine?[mnrs]?\b))",
    re.IGNORECASE,
)
_ASKS = re.compile(r"\b(?:wie|welche[rsnm]?)\b", re.IGNORECASE)
_ONLY_THE_NUMBER = re.compile(r"\bnur\s+(?:die\s+|den\s+)?(?:zahl|zahlenwert)\b", re.IGNORECASE)
_SENTENCE = re.compile(r"(?<=[.?!])(?<!ca\.)\s+")
# A rounded result, or one worked out with a rounded value (`$\\pi \\approx 3.14$`).
_ROUNDS = re.compile(r"\brund(?:e|en|et)\b|\bgerundet\b|\\approx|≈", re.IGNORECASE)

_EXACTLY = re.compile(
    r"(?:genau|exactly|only|just|nur|exactement|seulement|esattamente|solo|soltanto) (?=\S)"
)
_LEAST = re.compile(r"(?:mindestens|at least|au moins|almeno) (?=\S)")
_MOST = re.compile(r"(?:höchstens|maximal|at most|au plus|al massimo) (?=\S)")
# `un seul point`, `una sola retta`, `a single line`, `uno solo`.
_SINGLE = re.compile(
    r"(une?|un[oa]?|a|einen?|eine[rmn]?|(?<![\d.,/])1) (?:seule?|sol[oa]|single|einzige[nr]?)(?= |$)"
)


def _asks_about(prompt: str) -> bool:
    return _ONLY_THE_NUMBER.search(prompt) is None and (
        _ROUNDS.search(prompt) is not None
        or any(
            _ASKS.search(sentence) is not None and _ASKS_ABOUT.search(sentence) is not None
            for sentence in _SENTENCE.split(prompt)
        )
    )


def _asks_qualified(prompt: str, qualifier: str) -> bool:
    """Whether the asked number itself is the least or most one, not a given number
    (`höchstens 45 Personen`)."""
    return any(
        _ASKS.search(sentence) is not None
        and re.search(rf"\b{qualifier}\b(?!\s+(?:\$|\d|eine?[mnrs]?\b))", sentence, re.IGNORECASE)
        for sentence in _SENTENCE.split(prompt)
    )


# `mindestens einmal zu treffen`, `mindestens zwei Sechsen`: part of the event, not of the question.
_OF_AN_EVENT = re.compile(
    rf"\b(?:mindestens|höchstens) (?:\w*mal|{'|'.join(_NUMBERS)})\b|wahrscheinlich", re.IGNORECASE
)
_ASKS_FROM = re.compile(r"\bab (?:wie ?viel|welche)", re.IGNORECASE)
_FROM = re.compile(r"(?:ab|from|starting from|à partir de|dès|a partire da|da)(?: (?=\d|[^\W\d_]=)|(?=-\d))")


def _qualified(answer: str, prompts: list[str]) -> Iterator[str]:
    about = _ABOUT.match(answer)
    if about is not None and any(_asks_about(prompt) for prompt in prompts):
        yield answer[about.end() :]
    # Every exercise is stored in German.
    german = prompts[0]
    start = _ASKS_FROM.search(german) is not None
    if start and (since := _FROM.match(answer)) is not None:
        yield answer[since.end() :]
    counts = any(asked_form.counts_things(prompt) for prompt in prompts)
    said = answer
    for qualifier, asked in ((_EXACTLY, None), (_LEAST, "mindestens"), (_MOST, "höchstens")):
        match = qualifier.match(answer)
        if match is None:
            continue
        if asked is None:
            fits = counts
        elif counts:
            fits = _asks_qualified(german, asked) or start and qualifier is _LEAST
        else:
            fits = _asks_qualified(german, asked) and _OF_AN_EVENT.search(german) is None
        if fits:
            said = answer[match.end() :]
    if not counts:
        if said != answer:
            yield said
        return
    said = _SINGLE.sub(
        lambda match: "one" if match.group(1) == "a" else match.group(1), said, count=1
    )
    if said != answer:
        yield said


# --- lists ---------------------------------------------------------------------------------

# Between two values only: `12 and 6`, `(0;4)and(2;0)`, `x=5 or x=6`.
_BETWEEN = r"(?<=[\d)°%])( ?)(?:{})(?= ?[\d(-]| [^\W\d_]\w*=)"
_AND = re.compile(_BETWEEN.format("and|et|e"))
_OR = re.compile(_BETWEEN.format("or|ou|o"))


def _joined(answer: str, _prompts: list[str]) -> Iterator[str]:
    yield _AND.sub(r"\1und", answer)
    yield _OR.sub(r"\1oder", answer)


# --- which column ----------------------------------------------------------------------------

_ASKS_PLACE = re.compile(r"\b(?:in|auf) welcher (spalte|zeile)\b|\bwelches (glied) der folge\b|\bin welchem (abschnitt)\b|\b(?:der|die|das) (wievielte)\b|\bauf welchem (feld)\b", re.IGNORECASE)
_PLACES = {
    "spalte": "spalte|column|colonne|colonna",
    "zeile": "zeile|row|ligne|riga",
    "glied": "glied|term|terme|termine",
    "feld": "feld|square|case|casella",
    "wievielte": "platz|stelle|position|place|rang|posizione|posto",
    "abschnitt": "abschnitt|absatz|teil|section|part|paragraph|partie|paragraphe|parte|sezione|paragrafo",
}
_ORDINALS: dict[str, int] = {
    word: number
    for number, words in enumerate(
        (
            "erste first première prima primo premier",
            "zweite second deuxième seconda secondo seconde",
            "dritte third troisième terza terzo",
            "vierte fourth quatrième quarta quarto",
            "fünfte fifth cinquième quinta quinto",
            "sechste sixth sixième sesta",
            "siebte seventh septième settima",
            "achte eighth huitième ottava",
            "neunte ninth neuvième nona",
            "zehnte tenth dixième decima",
        ),
        start=1,
    )
    for word in words.split()
}
_PLACE_LEAD = re.compile(
    r"^(?:in der |im |nel |dans le |au |in the |in |dans la |à la |nella |alla |die |der |das |the |la |le |il )"
)
_ORDINAL_DIGITS = re.compile(r"(\d+)(?:[.°]| ?(?:te[rns]?|th|st|nd|rd|e|è|ème|ère))?")
_ORDINAL_BEFORE_NOUN = re.compile(r"(\d+) ?(?:a|ª|ma|o)")


def _place(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = {next(filter(None, m.groups())).lower() for prompt in prompts for m in _ASKS_PLACE.finditer(prompt)}
    if len(asked) != 1:
        return
    place = asked.pop()
    nouns = _PLACES[place]
    said = _PLACE_LEAD.sub("", answer)
    if place == "abschnitt":
        said = re.sub(r"\[(\d+)\]", r"\1", said)  # as the text numbers them
        if re.fullmatch(r"\d+", said):
            yield said
    after = re.fullmatch(rf"(?:{nouns}) (\d+)", said)
    if after is not None:
        yield after.group(1)
        return
    bare = re.sub(rf"(?: |(?<=°))(?:{nouns})$", "", said)
    match = _ORDINAL_DIGITS.fullmatch(bare)
    if match is None and bare != said:
        match = _ORDINAL_BEFORE_NOUN.fullmatch(bare)
    if re.fullmatch(r"\d+ colonne", said):
        return  # the Italian plural
    if match is not None and not (bare == said and said.endswith("°")):  # `7° termine`, not `7°`
        yield match.group(1)
    number = _ORDINALS.get(bare, _ORDINALS.get(bare[:-1]) if bare.endswith(("er", "en", "es")) else None)
    if number is not None:
        yield str(number)


# --- mixed numbers ------------------------------------------------------------------------------

_ASKS_REDUCED = re.compile(r"\b(?:gekürzt\w*|kürze)\b", re.IGNORECASE)
_WANTS_IMPROPER = re.compile(r"\b(?:unechte\w*|improper|impropre|impropria)\b", re.IGNORECASE)
_MIXED = re.compile(r"((?:[^=;]+=)?-?)(\d{1,6}) (\d{1,6})/(\d{1,6})")


def _mixed(answer: str, prompts: list[str]) -> Iterator[str]:
    match = _MIXED.fullmatch(answer)
    if (
        match is None
        or not any(_ASKS_REDUCED.search(prompt) for prompt in prompts)
        or any(_WANTS_IMPROPER.search(prompt) for prompt in prompts)
    ):
        return
    whole, numerator, denominator = (int(match.group(group)) for group in (2, 3, 4))
    if whole and 0 < numerator < denominator and math.gcd(numerator, denominator) == 1:
        yield f"{match.group(1)}{whole * denominator + numerator}/{denominator}"


# --- signs, prepositions, typing ------------------------------------------------------------------

_MINUS_WORD = re.compile(r"(?:^|(?<==))(?:minus|negative|moins|meno) (?=\S)")
_PERCENT_WORD = re.compile(r"(?<=\d) (?:prozent|percent|per ?cento?|pour ?cent)$")
_WHOLE_QUOTED = re.compile(r"«([^«»]+)»|»([^«»]+)«|[„“\"]([^„“”\"]+)[“”\"]|‹([^‹›]+)›")
_LATEX_FRACTION = re.compile(r"\\[dt]?frac ?\{([^{}]+)\}\{([^{}]+)\}")
_CLOCK = re.compile(r"(\d{1,2}) uhr (\d{2})")
_AND_UNIT = re.compile(r"(?<=\d )([^\W\d_]+) (?:und|and|et|e) (?=\d+(?:\.\d+)? [^\W\d_])")


def _typed(answer: str, _prompts: list[str]) -> Iterator[str]:
    said = _PERCENT_WORD.sub("%", _MINUS_WORD.sub("-", answer))
    # `minus neun`: a number word with a sign would be read as the word alone.
    words = said.removeprefix("-").split()
    if said.startswith("-") and words and words[0] in _NUMBERS:
        said = " ".join((f"-{_NUMBERS[words[0]]}", *words[1:]))
    if said != answer and not re.match(r"-[^\W\d_]", said):
        yield said
    quoted = _WHOLE_QUOTED.fullmatch(answer)
    if quoted is not None:
        yield next(filter(None, quoted.groups())).strip()
    if "\\" in answer or re.fullmatch(r"\$[^$]+\$", answer):
        yield _LATEX_FRACTION.sub(r"\1/\2", answer.replace("$", "")).strip()
    clock = _CLOCK.fullmatch(answer)
    if clock is not None:
        yield f"{clock.group(1)}:{clock.group(2)}"
    yield _AND_UNIT.sub(r"\1 ", answer)
    # `drei mal`, `an acht donnerstagen`: one of the first two words is the number.
    words = answer.split()
    for at, word in enumerate(words[:2]):
        if len(words) > 1 and word in _NUMBERS and _NUMBERS[word] > 1:
            yield " ".join((*words[:at], str(_NUMBERS[word]), *words[at + 1 :]))
            break


_PREPOSITION = re.compile(r"(um|aus|an|in|auf|bei|by|from|on|de|di|del|da|en|à|a) (?=\S)")
# `nach 20 Tagen` for `Nach wie vielen Tagen`, in every language; `mit 15 km/h`.
_AFTER = re.compile(r"(?:nach|after|après|au bout de|dopo) (?=\S)")
_AT_A_SPEED = re.compile(r"(?:mit|with|at|avec|con) (?=\S)")
_ASKS_WITH = r"\b{} (?:wie ?viel|welche|how m|what|which|combien|quel|quant|quale|che )"
_MORE = re.compile(r" (?:mehr|more|de plus|in più)$")
_ASKS_MORE = re.compile(r"\bum wie ?viel\w*\b.*\b(?:mehr|höher|grösser|länger|älter|schwerer|teurer)\b", re.I)


def _with_preposition(answer: str, prompts: list[str]) -> Iterator[str]:
    said = answer
    lead = _PREPOSITION.match(answer)
    if lead is not None and any(
        re.search(_ASKS_WITH.format("di" if lead.group(1) == "del" else lead.group(1)), _lower(prompt)) for prompt in prompts
    ):
        said = answer[lead.end() :]
        yield said
    for asks, words in (("nach", _AFTER), ("mit", _AT_A_SPEED)):
        if (word := words.match(answer)) is not None and re.search(rf"\b{asks} wie ?viel", _lower(prompts[0])):
            yield answer[word.end() :]
    if _MORE.search(said) and any(_ASKS_MORE.search(prompt) for prompt in prompts):
        yield _MORE.sub("", said)


NUMBER = r"-?\d+(?:\.\d+)?(?:/\d+)?"
_CALCULATION = re.compile(r"((?:[\d.+\-·:/() x^√%]|(?<=[%\d]) (?:von|of|de|di)(?= )){2,60})=(-?\d+(?:\.\d+)?(?:/\d+)?)([^=]*)")
_OPERATIONS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
}


#: The highest power a pupil writes in a calculation that is worked out here.
_LONGEST_VALUE = 4000  # bits
_HIGHEST_POWER = 12


def _root(value: Fraction) -> Fraction:
    """The exact square root; a `ValueError` where there is none."""
    parts = [math.isqrt(part) for part in (abs(value.numerator), value.denominator)]
    if value < 0 or Fraction(parts[0] ** 2, parts[1] ** 2) != value:
        raise ValueError(value)
    return Fraction(*parts)


def number(text: str) -> Fraction:
    """A written number, `6.5/8` too, which `Fraction` does not read. Not for a zero below."""
    above, _, below = text.partition("/")
    return Fraction(above) / Fraction(below or 1)


def part_of(text: str) -> str:
    """A calculation with a times sign for the `von` after a percentage or a fraction."""
    return re.sub(r"(%|(?<![\d./])\d+/\d+) (?:von|of|de|di) (?=\d)", r"\1·", text)


def value_of(text: str) -> Fraction | None:
    """What a calculation of plain numbers comes to; none where it is no calculation."""

    def of(node: ast.expr) -> Fraction:
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            power = of(node.right)
            if power.denominator != 1 or abs(power) > _HIGHEST_POWER:
                raise ValueError(text)
            base = of(node.left)
            # A power of a power of a power grows beyond what can be worked out.
            if max(abs(base.numerator), base.denominator).bit_length() * abs(power) > _LONGEST_VALUE:
                raise ValueError(text)
            return base ** int(power)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1:
            return _root(of(node.args[0]))
        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATIONS:
            return _OPERATIONS[type(node.op)](of(node.left), of(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -of(node.operand)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
            return of(node.operand)
        if isinstance(node, ast.Constant) and isinstance(node.value, int | float):
            return Fraction(str(node.value))
        raise ValueError(text)

    # `45% von 1200` is `45/100·1200` and `4/13 von 169` is `4/13·169`; `3 von 5` is no product.
    plain = part_of(text)
    plain = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", plain)
    if ":" in plain:
        # `6/7:2/7`, `6:2/5`: beside the sign of a division the bar makes a fraction.
        plain = re.sub(r"(?<![\d./^)])(\d+/\d+)(?![\d./^!])", r"(\1)", plain)
    plain = re.sub(r" ?x ?", "*", plain.replace("·", "*").replace(":", "/")).strip()
    if "**" in plain or "//" in plain or re.search(r"[^\W\d_]", plain):
        return None
    plain = re.sub(r"√(\d+(?:\.\d+)?)", r"√(\1)", plain).replace("^", "**")
    plain = re.sub(r"(?<=[\d)]) ?(?=\()", "*", plain)  # `2(1+3)`, `(35-20)(100-70)`
    plain = re.sub(r"(?<=[\d)])√", "*√", plain).replace("√", "root")
    try:
        return of(ast.parse(plain, mode="eval").body)
    except (SyntaxError, ValueError, ZeroDivisionError):
        return None


def _calculated(answer: str, _prompts: list[str]) -> Iterator[str]:
    match = _CALCULATION.fullmatch(answer)
    if match is None or not re.search(
        r"[\d)%] ?(?:[+\-·:/x^]|von|of|de|di) ?[\d(√]|√|[\d)] ?\(", match.group(1)
    ):
        return
    value = value_of(match.group(1))
    if value is not None and not match.group(2).endswith("/0") and value == number(match.group(2)):
        yield match.group(2) + match.group(3)


calculated = _calculated


_RULES = (
    _none, _multiple, _fraction, _qualified, _joined, _place, _mixed, _typed,
    _with_preposition, _calculated,
)


def readings(answer: str, prompts: Iterable[str]) -> list[str]:
    """What a normalized answer says, written as a key writes it; never the answer itself."""
    asked = list(dict.fromkeys(prompts)) or [""]
    found: dict[str, None] = {}
    for rule in _RULES:
        found.update(dict.fromkeys(rule(answer, asked)))
    found.pop(answer, None)
    return list(found)

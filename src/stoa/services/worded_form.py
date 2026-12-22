"""An answer said in words where the key holds the bare value (stoa-backend#772).

`asked_form` leaves out what a prompt asks for; this module reads the answer that
says the value another way than the key does. Each reading is judged like any other
answer, and each needs a prompt that asks for it:

- **none**: where a number of things is counted, `keine`, `none`, `aucune`, `nessuna`
  are `0`, also with the noun (`kein Komma`). Where a value is asked for they are not;
- **a multiple**: to `Das Wievielfache`, `das Zweifache`, `double`, `il doppio` are `2`;
- **a fraction in words**: to `Welcher Bruchteil`, `drei Viertel`, `three quarters` are
  `3/4`, also with what it is a part of (`3/4 des Kreises`). Not where the prompt itself
  has the words: writing them down again is no answer;
- **about**: where the asked value itself is an approximate one (`Wie viele Fische leben
  ungefähr im Teich?`), `etwa 4000` is `4000`. An approximate given value does not
  count, nor does a prompt that wants only the number;
- **exactly, at least, at most** before a counted number: `genau einen` always, `mindestens
  einer` only where the prompt asks for the least number, `höchstens` for the most;
- **a list joined by a word**: `8, 12 and 6` is `8, 12 und 6` and `x=5 or x=6` is
  `x=5 oder x=6`, so they count where the author lists the German one. Whether a word may
  join the values at all stays the author's call;
- **which column**: `6. Spalte`, `the 6th column`, `sechste` are `6`;
- **a mixed number** where the prompt asks for a reduced fraction: `1 1/4` is `5/4`, if
  its fraction is reduced itself and the prompt does not want an improper fraction.

Answers come normalized (`answer_judging.normalize_answer`): lower case, `ss` for `ß`,
one space between a number and a word, no space next to `=`, `;` and brackets.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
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


def _number(word: str) -> int | None:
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
_ARTICLE = re.compile(r"^(?:das |the |le |il |la )")


def _multiple(answer: str, prompts: list[str]) -> Iterator[str]:
    if not any(_ASKS_MULTIPLE.search(prompt) for prompt in prompts):
        return
    named = _MULTIPLE_WORDS.get(_ARTICLE.sub("", answer))
    if named is not None:
        yield str(named)
    fold = _FOLD.fullmatch(answer)
    if fold is not None:
        number = _number(fold.group(1))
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
            numerator, denominator = _number(split[0]), _DENOMINATORS.get(split[1])
            if numerator is not None and denominator is not None:
                return f"{numerator}/{denominator}"
    return None


def _run_together(word: str) -> list[str]:
    for name in _DENOMINATORS:
        if word.endswith(name) and word.removesuffix(name) in _NUMBERS:
            return [word.removesuffix(name), name]
    return []


def _fraction(answer: str, prompts: list[str]) -> Iterator[str]:
    if not any(_ASKS_FRACTION.search(prompt) for prompt in prompts):
        return
    texts = [" ".join(prompt.lower().replace("’", "'").replace("ß", "ss").split()) for prompt in prompts]
    said = [answer]
    for text in texts:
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
        elif not any(re.search(rf"\b{re.escape(form)}\b", text) for text in texts):
            yield value


# --- about, exactly, at least ------------------------------------------------------------

_ABOUT = re.compile(
    r"(?:etwa|ca\.?|circa|zirka|ungefähr|rund|about|around|approximately|approx\.?|roughly"
    r"|environ|à peu près|all'incirca|~|≈) ?(?=[\d-])"
)
# `ungefähr` of the asked value, not of a given one (`etwa 3 m lang`, `etwa eine Stunde`).
_ASKS_ABOUT = re.compile(
    r"\b(?:ungefähr|etwa|circa|zirka|ca\.|rund)(?=[\s.,?!)])(?!\s+(?:\$|\d|eine?[mnrs]?\b))",
    re.IGNORECASE,
)
_ASKS = re.compile(r"\b(?:wie|welche[rsnm]?)\b", re.IGNORECASE)
_ONLY_THE_NUMBER = re.compile(r"\bnur\s+(?:die\s+|den\s+)?(?:zahl|zahlenwert)\b", re.IGNORECASE)
_SENTENCE = re.compile(r"(?<=[.?!])(?<!ca\.)\s+")

_EXACTLY = re.compile(
    r"(?:genau|exactly|only|just|nur|exactement|seulement|esattamente|solo|soltanto) (?=\S)"
)
_LEAST = re.compile(r"(?:mindestens|at least|au moins|almeno) (?=\S)")
_MOST = re.compile(r"(?:höchstens|maximal|at most|au plus|al massimo) (?=\S)")
# `un seul point`, `una sola retta`, `a single line`, `uno solo`.
_SINGLE = re.compile(
    r"(une?|un[oa]?|a|einen?|eine[rmn]?) (?:seule?|sol[oa]|single|einzige[nr]?)(?= |$)"
)


def _asks_about(prompt: str) -> bool:
    return _ONLY_THE_NUMBER.search(prompt) is None and any(
        _ASKS.search(sentence) is not None and _ASKS_ABOUT.search(sentence) is not None
        for sentence in _SENTENCE.split(prompt)
    )


def _asks_qualified(prompt: str, qualifier: str) -> bool:
    """Whether the asked number itself is the least or most one, not a given number
    (`höchstens 45 Personen`)."""
    return any(
        _ASKS.search(sentence) is not None
        and re.search(rf"\b{qualifier}\b(?!\s+(?:\$|\d|eine?[mnrs]?\b))", sentence, re.IGNORECASE)
        for sentence in _SENTENCE.split(prompt)
    )


def _qualified(answer: str, prompts: list[str]) -> Iterator[str]:
    about = _ABOUT.match(answer)
    if about is not None and any(_asks_about(prompt) for prompt in prompts):
        yield answer[about.end() :]
    if not any(asked_form.counts_things(prompt) for prompt in prompts):
        return
    said = answer
    for qualifier, asked in ((_EXACTLY, None), (_LEAST, "mindestens"), (_MOST, "höchstens")):
        match = qualifier.match(answer)
        if match is not None and (
            asked is None or any(_asks_qualified(prompt, asked) for prompt in prompts)
        ):
            said = answer[match.end() :]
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

_ASKS_PLACE = re.compile(r"\b(?:in|auf) welcher (spalte|zeile)\b", re.IGNORECASE)
_PLACES = {
    "spalte": "spalte|column|colonne|colonna",
    "zeile": "zeile|row|ligne|riga",
}
_ORDINALS: dict[str, int] = {
    word: number
    for number, words in enumerate(
        (
            "erste first première prima",
            "zweite second deuxième seconda",
            "dritte third troisième terza",
            "vierte fourth quatrième quarta",
            "fünfte fifth cinquième quinta",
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
    r"^(?:in der |in the |in |dans la |à la |nella |alla |die |der |the |la )"
)
_ORDINAL_DIGITS = re.compile(r"(\d+)(?:\.| ?(?:te[rn]?|th|st|nd|rd|e|è|ème|ère))?")
_ORDINAL_BEFORE_NOUN = re.compile(r"(\d+) ?(?:a|ª|ma|o)")


def _place(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = {m.group(1).lower() for prompt in prompts for m in _ASKS_PLACE.finditer(prompt)}
    if len(asked) != 1:
        return
    nouns = _PLACES[asked.pop()]
    said = _PLACE_LEAD.sub("", answer)
    after = re.fullmatch(rf"(?:{nouns}) (\d+)", said)
    if after is not None:
        yield after.group(1)
        return
    bare = re.sub(rf" (?:{nouns})$", "", said)
    match = _ORDINAL_DIGITS.fullmatch(bare)
    if match is None and bare != said:
        match = _ORDINAL_BEFORE_NOUN.fullmatch(bare)
    if match is not None:
        yield match.group(1)
    number = _ORDINALS.get(bare, _ORDINALS.get(bare[:-1]) if bare.endswith(("er", "en")) else None)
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


def readings(answer: str, prompts: Iterable[str]) -> list[str]:
    """What a normalized answer says, written as a key writes it; never the answer itself."""
    asked = list(dict.fromkeys(prompts))
    found: dict[str, None] = {}
    for rule in (_none, _multiple, _fraction, _qualified, _joined, _place, _mixed):
        found.update(dict.fromkeys(rule(answer, asked)))
    found.pop(answer, None)
    return list(found)

"""Whether a submitted practice answer is right.

An answer is right when, after normalization, it equals the exercise's
`correct_answer` or one of its `accepted_answers`. Normalization only erases
differences in how a value is *written*, never in what it is:

- case, surrounding whitespace, runs of whitespace, and spaces next to an operator
  or relation sign (`x - 8 = 17` is `x-8=17`, `≈ 1000` is `≈1000`);
- a Swiss decimal comma (`31,4` is `31.4`), trailing decimal zeros (`10.80` is
  `10.8`), thousands grouped with an apostrophe or a space (`1'200`, `10 000`,
  also a no-break or narrow no-break space) and a price written `34.–`. A space
  groups thousands only where every group after the first has exactly three
  digits and no other number or fraction bar sits next to it, so `1 2`, `10 00`
  and the mixed number `4 125/1000` stay several numbers;
- the Unicode minus and a trailing full stop;
- (one way) a plus sign written before a positive number: `+400` counts for the
  key `400`, but a key written `+3` still wants its sign;
- the triangle sign: `△`, `∆` and the Greek `Δ` a phone keyboard types are one
  sign, with no space after it (`ΔEDF` and `△ EDF` are `△EDF`);
- how a square root is typed: `3*sqrt(3)`, `3 sqrt 3` and `3√(3)` are `3√3`
  (`√27` stays a different writing of the value, the author's call);
- `ß`, which Swiss German writes `ss` (`Fußball` is `Fussball`), so an exercise
  can no longer tell the two apart;
- the times signs `×`, `*` and `·`, and how a power is written: `3×10⁻²⁹`,
  `3*10^(-29)` and `3 x 10^-29` are `3·10^-29`. A superscript is a power, the
  same as `^`: `2x²` is `2x^2`, never `2x2`, and `(1/2)³` is not `(1/2)3`. Only
  on a length or time unit is it also the plain digit: `cm²`, `cm^2` and `cm2`
  are one unit (stoa-backend#746);
- a missing zero before the decimal point (`.6` is `0.6`, `-.5` is `-0.5`, `,25`
  is `0.25`);
- spaces next to the separators of a list (`7 ; -7` is `7;-7`) and of a point's
  coordinates (`P(2 | 3)`), next to the degree sign, and before a percent sign
  (`40 %` is `40%`);
- the typographic apostrophe an iPad types and the prime of minutes (`63°12’`
  and `63°12′` are `63°12'`).

A list of values is written with `; `, never with a comma: `3,2` stays the
decimal 3.2 (stoa-backend#422).

A comma is a decimal comma in German, French and Italian, but English groups
thousands with it (`1,200`, as the English exercise texts themselves do). So a
student reading in English whose answer has comma-grouped thousands (`4,000`,
`12,500.5`) is also judged with those commas taken out; the decimal reading
still counts too, so nothing judged right before is judged wrong now.

A key that is a whole number from 0 to 20 (`4`, also `4.0` or `4.–`) also takes
that number written as a word in German, English, French or Italian (`vier`,
`four`, `quatre`, `quattro`; `ein`, `eine`, `einen`, `einer`, `un`, `une`, `uno`, `una` for
1, `zwo` for 2), in whatever language the student reads: the reading languages
already all take the German key, so they all take the German word, and no word
means two different numbers across the four. Up to 20 because those are words of
their own, learnt by heart; above it they are built (`einundzwanzig`, `vingt et
un`) and are typed with digits. Only the whole answer counts: `zwei Wochen` is not
`2`, and the other way round a key written as a word does not take the digit (a
vocabulary exercise may ask for the word). Umlauts are not folded, so `zwoelf` is
not `zwölf`, as nowhere else in judging (stoa-backend#741).

A key that is a bare number (`35.5`, `50`) also takes that number with a
trailing degree sign or degree word (`35.5°`, `50 Grad`, `50 degrees`, `50
degrés`, `50 gradi`): angles are keyed as the bare number, and several exercises
listed the degree forms by hand (stoa-backend#741). In a typed answer they count only
where the prompt asks for an angle or a temperature, or the author lists them
(`asked_name.may_be_degrees`, #772): a length is not `6°`. A key with anything else
around its number (`x = 50`, `50°c`) takes nothing more beyond this: a key
written in degrees (`90°`) takes the degree words too (`90 Grad`). On a unit a
superscript is also the plain digit, so `27 cm3` is `27 cm³` both ways.

In an answer of the form `name = value` (one `=`, no list, a name of letters,
digits and `_`), spaces in the name next to a letter and the `_` of an index are
only how it is typed: `tan A = 3/4` is `tanA=3/4`, `S5=11` is `S_5=11`, both
ways. The value is compared as before. A key of bare values (`-11`, `20; 30`)
also takes them each named by a variable, a letter with an optional index
(`x=-11`, `x=20; y=30`, `x1=3; x2=-1/2`); `asked_name` checks the letter against
the prompt (#772). A list of
solutions still has to come in the key's order and number form, unless the
exercise says its solutions come in any order (below).

An exercise whose key is a list of solutions (both roots of a quadratic
equation) may say so with `answers_unordered`. Then an answer that lists the
same solutions as the key, or as one of its `accepted_answers`, counts in any
order and with any of the separators `;`, `,`, `/` and the words `und`, `and`,
`et`, `e`, `oder`, `or`, `ou`, `o`, `oppure`: `2 oder -1/2`, `x=-1/2, x=2` and `-0.5 / 2`
all count for the key `2; -1/2` with `2; -0.5` listed. Each solution may be named
by a variable (`x=`, `x1=`, `x_2=`; the letter is checked likewise), each is judged
on its own as any answer is (`zwei` is `2`), and `±2` is the two solutions `2` and
`-2`. Every solution has to be there exactly once: one left out, one too many or
one written twice (`2; 2` for `2; -2`) is wrong. A comma right before a digit is
still a decimal comma, never a separator (`1,5; 3` is two solutions, `-2,2` and
`-,5` one), and in English it may still group thousands; a `/` parts solutions only with a
space next to it, and an answer is also read with every `/` a fraction bar, so
`1 / 2; 3` counts for `1/2; 3`. Without the flag nothing of this applies, and with
it everything that counted before still counts (stoa-backend#766).

Against a key that separates values with commas (`(4, 3)`, `-1, 2, 12`) a comma
between two digits of the answer separates values too: `(4,3)` is that point
and `-1,2,12` that list. Anywhere else `2,5` is still the decimal 2.5.

An answer that starts with an article (`eine Erklärung`, `the answer`, `l'eau`)
also counts when the same noun without the article is listed: the author who
lists the bare noun does not ask for its article. An article that is written has
to be right all the same: where the noun is listed with one as well (`die Museen`
beside `Museen`), `das Museen` is wrong, and only the article of the same gender
counts beside it (`ein Refrain` for `der Refrain`). A German article goes with a
noun only, which German writes with a capital: `das dass` is not `dass`. A key
that keeps the article (`die Erklärung` alone) still wants it. A
term of a number and letters is compared without spaces (`3 a b` is `3ab`);
`3(a*b)` and `3·a·b` are other writings the author lists.

`judge_challenge`, which has the prompt, also takes the answer that names what the
prompt asks for: the counted noun or the unit (`5 Personen`, `13 Zentimeter`,
`18 °C`, `CHF 12`), the asked quantity (`AB = 5`), and a number in scientific notation for a
plain one (`5·10^3` for `5000`). `asked_form` has the rules (stoa-backend#772).
It also takes the answer said in words where the prompt asks for it (`keine` for 0,
`drei Viertel`, `etwa 1900`, `das Zweifache`, `1 1/4` for `5/4`); `worded_form` has
those rules. What is written around the value (`= 4`, `L={1; 2}`, `2 t = 2000 kg`,
`noch 45 Sekunden`, `Ecken: 8; Kanten: 12`) is left out by `written_form`.
A formula, π as 3.14, an angle function or a `Δ` in the working (`P=W/t=2500 W`,
`9π=28.26`, `tan 45°=1`, `ΔR=4 Ω`) is left out by `formula_form` (#772).
The size `|F|` of a vector, the greatest value `h_max=20` of `$h=-5t^2+20t$` and the `y_S` of a
vertex are read by `letter_form` (#772).
The value of a function (`K(10)=650`), an integral as `F(2)-F(0)=8` and what else an author works
out on the way are read by `value_form` (#772); `F` is not `f` there.
A result rounded as the prompt asks (`5·sin(60°)=4.3 m`, `4.33≈4.3`) is read by `rounded_form`.

A fraction that is exactly equal to a decimal key counts (`1/2` for `0.5`) unless the
prompt asks for the decimal, for a rounded value or a time of day
(`written_form.takes_equal_fraction`; decided in stoa-backend#772). The prefix of a unit
keeps its case: `3 MA` is not `3 mA`.

A fraction that is equal to the author's counts too (`2/12` for `1/6`), unless a prompt asks for
the reduced or the expanded fraction or has it picked out of several
(`written_form.equal_fractions`; decided in stoa-backend#772).

Otherwise it does not make different writings of a value equal: which other forms count is the
author's call, written down as `accepted_answers` (a mixed number, a decimal, a value with its
unit). Before this, the prompts wrote `π ≈ 3,14` while the keys said `31.4`, and a
student who answered in the prompt's own notation was marked wrong.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from decimal import Decimal, InvalidOperation
import re
import unicodedata
from typing import Any

from stoa.services import asked_form, asked_name, asked_phrases, asked_steps, asked_words, event_form, formula_form, letter_form, named_results, other_index, quantity_names, question_form, rounded_form, solution_form, steps_to_value, unit_steps, value_form, value_phrases, values_first, worded_form, working_form, written_form

#: How many alternative answers one exercise may list, and how long each may be.
MAX_ACCEPTED_ANSWERS = 20
MAX_ACCEPTED_ANSWER_LENGTH = 200

_SAME_SIGNS = str.maketrans(
    {"−": "-", "⁄": "/", "∕": "/", "’": "'", "‘": "'", "ʼ": "'", "′": "'", "×": "·", "*": "·", "⋅": "·", "∙": "·", "•": "·", "ß": "ss", "Δ": "△", "∆": "△"}
)
# A superscript is a power (`10⁻²⁹` is `10^-29`, `x²` is `x^2`), except on a unit
# of length or time, where the plain digit is how a keyboard writes it (`cm³` is
# `cm3`, and so is `cm^3`). NFKC alone would fold every superscript to a plain
# digit and make `2x2` the answer `2x²` (stoa-backend#746).
_SUPERSCRIPT_DIGITS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
_UNIT = r"(?<![^\W\d_])(?:[kcdmµμ]?m|s)"
_SUPERSCRIPT_ON_UNIT = re.compile(rf"({_UNIT})\s*([²³])")
_SUPERSCRIPT_POWER = re.compile(r"(?<=[\w)'’′|])\s*([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)")
# A root typed without a √ key (`sqrt(3)`, `sqrt 3`), a root sign with spaces, a
# bracket around a single number or letter under it (`√(3)` is `√3`), and a times
# sign before it (`3*√3` is `3√3`).
_SQRT_WORD = re.compile(r"sqrt ?(?=[(\d\w])")
_ROOT_SPACING = re.compile(r"\s*√\s*")
_ROOT_OF_ONE = re.compile(r"√\((\d+(?:\.\d+)?|[^\W\d_])\)")
_TIMES_ROOT = re.compile(r"(?<=[\w)])·(?=√)")
_POWER_OF_UNIT = re.compile(rf"({_UNIT})\^([23])(?!\d)")
_BRACKETED_EXPONENT = re.compile(r"\^\((-?\d+)\)")
# `3 x 10^-29`: an x between a number and a power of ten is the times sign.
_TIMES_X = re.compile(r"(\d) ?x ?(?=10\^)")
# `40 %` is `40%`.
_PERCENT_SPACING = re.compile(r"(?<=\d) %")
# 34.– / 34.- / 34.— : Swiss prices with no centimes.
# A dash a phone puts for a minus sign: `–9`, `x = –9`. Between two numbers it stays.
_DASH_SIGN = re.compile(r"(?:^|(?<=[=;(|]))( ?)[–—](?= ?[\d.,])")
_WHOLE_PRICE = re.compile(r"(\d)\.[-–—]+(?!\d)")
# A number as a pupil writes it: optional thousands, optional , or . decimals.
# Thousands are grouped with an apostrophe (`10'000`) or a space (`10 000`; the
# no-break and narrow no-break spaces are a space by then). A space also parts two
# numbers, so it groups thousands only when the groups are 1-3 then exactly 3
# digits, no number stands a space before or after them, and no fraction bar
# touches them: `1 2`, `10 00`, `5 1 000` and the mixed number `4 125/1000` keep
# their numbers apart.
_NUMBER = re.compile(
    r"(?<![\d.,])"
    r"(?:"
    r"(?<!\d )(?<!/)(?<!/ )\d{1,3}(?: \d{3})+(?![\d'’]| ?/| \d)"
    r"|\d+(?:['’]\d{3})*"
    r")"
    r"(?:[.,]\d+)?(?![\d'’])"
)
# .6 / -.5 / ,25: a decimal below 1 typed without its leading zero.
_NO_LEADING_ZERO = re.compile(r"(?<![\w.,'])([.,])(?=\d)")
_OPERATOR_SPACING = re.compile(r"\s*([=+\-*/:·×()<>;|°'≈≤≥≠±^])\s*")
_DIGIT_THEN_LETTER = re.compile(r"(\d)([^\W\d_])")
_WHITESPACE = re.compile(r"\s+")


def _canonical_number(match: re.Match[str]) -> str:
    text = (
        match.group(0).replace("'", "").replace("’", "").replace(" ", "").replace(",", ".")
    )
    try:
        value = Decimal(text)
    except InvalidOperation:
        return match.group(0)
    if value == value.to_integral_value():
        return str(int(value))  # `quantize` fails above 28 digits
    return format(value.normalize(), "f")


# `35½` is 35 and a half; NFKC alone would make it `351/2`.
_FRACTION_AFTER_NUMBER = re.compile(r"(?<=\d)(?=[¼½¾⅐-⅞])")


def normalize_answer(value: object) -> str:
    """One answer in the form two writings of the same value share."""
    text = _SUPERSCRIPT_ON_UNIT.sub(
        lambda match: match.group(1) + match.group(2).translate(_SUPERSCRIPT_DIGITS), str(value)
    )
    text = _SUPERSCRIPT_POWER.sub(
        lambda match: "^" + match.group(1).translate(_SUPERSCRIPT_DIGITS), text
    )
    text = _FRACTION_AFTER_NUMBER.sub(" ", text)
    text = unicodedata.normalize("NFKC", text).translate(_SAME_SIGNS).lower()
    text = _WHITESPACE.sub(" ", text).strip()
    text = _DASH_SIGN.sub(r"\1-", _WHOLE_PRICE.sub(r"\1", text))
    text = _NO_LEADING_ZERO.sub(r"0\1", text)
    text = _NUMBER.sub(_canonical_number, text)
    text = _PERCENT_SPACING.sub("%", _OPERATOR_SPACING.sub(r"\1", text))
    text = _BRACKETED_EXPONENT.sub(r"^\1", text)
    text = _TIMES_X.sub(r"\1·", text)
    text = _POWER_OF_UNIT.sub(r"\1\2", text)
    text = _ROOT_SPACING.sub("√", _SQRT_WORD.sub("√", text)).replace("△ ", "△")
    text = _TIMES_ROOT.sub("", _ROOT_OF_ONE.sub(r"√\1", text))
    text = _DIGIT_THEN_LETTER.sub(r"\1 \2", text)
    return text.rstrip(".").strip()


# A number in a normalized answer, with its minus only where that cannot be an
# operator: `x=-5` holds -5, `x-5` holds 5 after the operator `-`.
_SIGNED_NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])")


def single_number(value: object) -> tuple[str, Decimal] | None:
    """An answer that holds exactly one number: the text around it, and the number.

    The answer is normalized first, so the number is read as judging reads it
    (`31,4`, `1'200`, `−5`), and the text around it comes back with `#` in the
    number's place: `x = -5` is ``("x=#", Decimal("-5"))``. An answer with no
    number, several (`2/5`, `7; -7`) or digits that do not form one, is `None`.
    """
    text = normalize_answer(value)
    found = list(_SIGNED_NUMBER.finditer(text))
    if len(found) != 1:
        return None
    match = found[0]
    around = f"{text[: match.start()]}#{text[match.end() :]}"
    if any(character.isdigit() for character in around):
        return None
    return around, Decimal(match.group(0))


def _normalized(value: object) -> str:
    if isinstance(value, list):
        return "|".join(normalize_answer(item) for item in value)
    return normalize_answer(value)


# The number words a whole-number key from 0 to 20 also takes, in the four
# reading languages, written as `normalize_answer` leaves them with spaces and
# hyphens taken out (`dix-sept`, `dix sept`). No word stands for two numbers.
_NUMBER_WORDS: dict[str, int] = {
    word: number
    for number, words in enumerate(
        (
            "null zero zéro",
            "eins ein eine einen einer one un une uno una",
            "zwei zwo two deux due",
            "drei three trois tre",
            "vier four quatre quattro",
            "fünf five cinq cinque",
            "sechs six sei",
            "sieben seven sept sette",
            "acht eight huit otto",
            "neun nine neuf nove",
            "zehn ten dix dieci",
            "elf eleven onze undici",
            "zwölf twelve douze dodici",
            "dreizehn thirteen treize tredici",
            "vierzehn fourteen quatorze quattordici",
            "fünfzehn fifteen quinze quindici",
            "sechzehn sixteen seize sedici",
            "siebzehn seventeen dixsept diciassette",
            "achtzehn eighteen dixhuit diciotto",
            "neunzehn nineteen dixneuf diciannove",
            "zwanzig twenty vingt venti",
        )
    )
    for word in words.split()
}


_ENGLISH_NUMBERS = frozenset(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen"
    " sixteen seventeen eighteen nineteen twenty".split()
)


def _in_another_language(submitted: str, prompt: str) -> bool:
    """`drei`, `trois km` where the prompt asks for an English number word."""
    return "englisches zahlwort" in prompt.lower() and any(
        word in _NUMBER_WORDS and word not in _ENGLISH_NUMBERS
        for word in re.findall(r"[^\W\d_]+", normalize_answer(submitted))
    )


def _number_word(answer: str) -> str | None:
    """The digits of a normalized answer that is one number word, else `None`."""
    number = _NUMBER_WORDS.get(answer.replace(" ", "").replace("-", ""))
    return None if number is None else str(number)


# A normalized answer that is one number and a degree sign or degree word.
_DEGREES = re.compile(r"(-?\d+(?:\.\d+)?) ?(?:°|grad|grado|gradi|degrees?|degrés?)")


def _in_degrees(answer: str) -> list[str]:
    """A normalized answer that is a number in degrees, written bare and with `°`."""
    match = _DEGREES.fullmatch(answer)
    return [] if match is None else [match.group(1), f"{match.group(1)}°"]


# `name = value`: one `=`, no list, and a name that starts with a letter and holds
# only letters, digits, `_` and spaces (`tan a`, `s_5`), not an expression (`2x+3`).
_LABELLED = re.compile(r"([^\W\d_][\w ]*)=([^=;]*)")
# In a name, a space touching a letter and every `_` are only how it is typed.
_NAME_SPELLING = re.compile(r" (?=[^\W\d_])|(?<=[^\W\d_]) |_")


def _labelled(answer: str) -> str | None:
    """A `name=value` answer with its name written one way (`tana=3/4`), else `None`."""
    match = _LABELLED.fullmatch(answer)
    if match is None:
        return None
    return f"{_NAME_SPELLING.sub('', match.group(1))}={match.group(2)}"


# One value of a list named by a variable: `x=20`, `x1=3`, `x_2=-1/2`.
_NAMED_VALUE = re.compile(r"[^\W\d_](?:_?\d+)?=([^=]+)")


def _unnamed(answer: str) -> str | None:
    """An answer whose every value is named by a variable, with the names left
    out (`x=20;y=30` is `20;30`), else `None`."""
    values = [_NAMED_VALUE.fullmatch(item) for item in answer.split(";")]
    if not all(values):
        return None
    return ";".join(match.group(1) for match in values if match)


# A comma between two digits, read as a separator rather than a decimal comma.
_COMMA_BETWEEN_DIGITS = re.compile(r"(?<=\d),(?=-?\d)")
_COMMA_SPACING = re.compile(r" ?, ?")


def _comma_list(text: str) -> str:
    return _COMMA_SPACING.sub(", ", text)


def _as_comma_list(submitted: str) -> str:
    """The submission with every comma between digits read as a separator."""
    return _comma_list(normalize_answer(_COMMA_BETWEEN_DIGITS.sub(", ", submitted)))


# One algebraic term: a number and its letters, however spaced (`3 a b`, `3ab`).
_TERM = re.compile(r"-?\d+(?:\.\d+)?(?: ?[^\W\d_])+")


def _term(answer: str) -> str | None:
    """A normalized answer that is one term, written without spaces, else `None`."""
    return answer.replace(" ", "") if _TERM.fullmatch(answer) else None


# A leading article in German, English, French or Italian, and what follows it:
# at least two characters, starting with a letter (`eine erklärung`, `l'eau`).
_ARTICLE = re.compile(
    r"(?:(?:der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines|the|a|an|le|la|les"
    r"|un|une|il|lo|i|gli|uno|una) |l'|un')([^\W\d_].+)"
)


_GERMAN_ARTICLES = frozenset("der die das den dem des ein eine einen einem einer eines".split())
# Also `der ggT`, and what stands for a noun: `der vierte`.
_GERMAN_NOUN = re.compile(
    r"(?<![^\W\d_])(?:[A-ZÄÖÜ][a-zäöüß]|[a-z]{2}[A-Z]\b"
    r"|(?:erst|zweit|dritt|viert|fünft|sechst|siebt|acht|neunt|zehnt|letzt)e[rnsm]?$)"
)
# The other article a noun of one gender takes. `die Museen` has no `eine`, so a noun
# listed with `die` takes it only by an ending that no plural has.
_SAME_GENDER = {"der": {"ein"}, "das": {"ein"}, "ein": {"der", "das"}, "eine": {"die"}}
_FEMININE = re.compile(r"(?:ung|heit|keit|schaft|ion|tät|erin|probe|form)$")


def _split_article(answer: str) -> tuple[str, str] | None:
    """The leading article of a normalized answer and the words after it."""
    match = _ARTICLE.fullmatch(answer)
    return None if match is None else (answer[: match.start(1)].strip(), match.group(1))


def _head(raw: str) -> str:
    """The noun of a German phrase, its last word with a capital (`das lyrische Ich`)."""
    nouns = re.findall(r"(?<![^\W\d_])[A-ZÄÖÜ][\w-]+", raw)
    return nouns[-1].lower() if nouns else ""


def _noun_with_article(answer: str, listed: Iterable[Any], *, german: bool) -> bool:
    """Whether an answer is a listed noun with an article that goes with it."""
    split = _split_article(answer)
    if split is None:
        return False
    article, noun = split
    raws = [raw for raw in listed if isinstance(raw, str)]
    bare = [raw for raw in raws if normalize_answer(raw) == noun]
    if not bare:
        return False
    if any(normalize_answer(raw).startswith(f"{answer} ") for raw in raws):
        return True  # `ein rechtwinkliges` of `ein rechtwinkliges Dreieck`
    # `des` is French too: `des robots`.
    if german or article in _GERMAN_ARTICLES - {"des"}:
        bare = [raw for raw in bare if _GERMAN_NOUN.search(raw)]
        if not bare:
            return False
    if article not in _GERMAN_ARTICLES:
        return True
    with_article = [
        (known[0], known[1], _head(raw))
        for raw in raws
        if (known := _split_article(normalize_answer(raw))) and known[0] in _GERMAN_ARTICLES
    ]
    heads = set(map(_head, bare))
    articles = {known for known, words, _noun in with_article if words == noun} or {
        known for known, _words, head in with_article if head in heads
    }
    if not articles or article in articles:
        return True
    if articles & {"der", "die", "das"} and article in {"der", "die", "das"}:
        return False
    return any(article in _SAME_GENDER.get(known, ()) for known in articles) or (
        article == "eine" and "die" in articles and _FEMININE.search(noun) is not None
    )


# A plus sign that is a number's sign, not an addition: at the start, or after an
# opening bracket, `=`, `;`, `,` or `|` (`+400`, `(+2,+3)`, `x=+4`).
_UNARY_PLUS = re.compile(r"(?:^|(?<=[(=;,|]))\+(?=\d|\.\d)")


def judge(
    submitted: Any,
    correct_answer: Any,
    accepted_answers: Iterable[Any] = (),
    *,
    unnamed: Callable[[str], str | None] = _unnamed,
    degrees: bool = True,
    german: bool = False,
) -> bool:
    """Compare a submission with the key and every listed alternative.

    A submission that is one number word is also compared as its digits, and
    one that is a number in degrees as the bare number and with `°`, so each
    matches a key written that way. An answer whose values are each named by a
    variable (`x=20; y=30`) also matches the key of the bare values, and a
    `name=value` answer is compared with the name's spaces and `_` left out on
    both sides. An answer with a leading article also matches the noun
    without one, and a term (`3 a b`) is compared without its spaces (see the
    module docstring).

    `judge_challenge`, which knows the prompt, passes an `unnamed` that leaves out only a
    name that can be the asked one, `degrees` false where no angle is asked for, and
    `german` for the exercises of German, whose keys are German words.
    """
    answer = _normalized(submitted)
    if not answer:
        return False
    listed = (correct_answer, *accepted_answers)
    keys = [_normalized(key) for key in listed]
    if answer in keys:
        return True
    if not isinstance(submitted, str):
        return False
    unsigned = _UNARY_PLUS.sub("", answer)
    if unsigned != answer and _comma_list(unsigned) in {_comma_list(key) for key in keys}:
        return True
    word = _number_word(answer)
    in_degrees = _in_degrees(answer)
    if not degrees and not any(_in_degrees(key) for key in keys):
        in_degrees = []
    if any(form in keys for form in ([word] if word else []) + in_degrees):
        return True
    # Normalized, a key keeps a comma only as a separator (a decimal comma is a
    # point by then), so against such a key `(4,3)` is the point `(4, 3)`.
    comma_keys = {_comma_list(key) for key in keys if "," in key}
    if comma_keys and _as_comma_list(submitted) in comma_keys:
        return True
    bare = unnamed(answer)
    if bare is not None and bare in keys:
        return True
    if _noun_with_article(answer, listed, german=german):
        return True
    term = _term(answer)
    if term is not None and term in {_term(key) for key in keys}:
        return True
    labelled = _labelled(answer)
    return labelled is not None and labelled in {_labelled(key) for key in keys}


def accepted_answers(challenge: Mapping[str, Any]) -> list[str]:
    """The alternatives a challenge row lists; anything malformed counts as none."""
    raw = challenge.get("accepted_answers")
    if not isinstance(raw, list):
        return []
    return [item for item in raw if isinstance(item, str) and item.strip()]


#: The exercise field saying its key is a list of solutions that may come in any
#: order (see the module docstring).
UNORDERED_FIELD = "answers_unordered"


#: Where a localized copy of a row keeps the prompt in the language it is stored in
#: (`exercise_localization.localized`); never stored and never sent to a client.
STORED_PROMPT = "stored_prompt"


def answers_unordered(challenge: Mapping[str, Any]) -> bool:
    """Whether a challenge row's solutions may come in any order; only `True` says so."""
    return challenge.get(UNORDERED_FIELD) is True


# What parts the solutions of a list: `;`, a comma that is not a decimal comma
# (not right before a digit), a word, and - only in the first reading - a `/` with a
# space next to it.
_SOLUTION_SEPARATOR = re.compile(
    r"\s*(?:[;；]|[,，](?!\d))\s*"
    r"|\s+(?:und|and|et|e|oder|or|ou|oppure|o)\s+",
    re.IGNORECASE,
)
_SOLUTION_SLASH = re.compile(r"\s+/\s*|\s*/\s+")
# One solution named by a variable: `x=2`, `x1 = 2`, `x_2=-1/2`.
_SOLUTION_NAME = re.compile(r"[^\W\d_](?:_?\d+)?\s*=\s*(.+)", re.DOTALL)
_PLUS_MINUS = re.compile(r"(?:±|\+-|\+/-)\s*(.+)", re.DOTALL)
#: More solutions than any exercise lists; a longer answer is not taken apart.
_MAX_SOLUTIONS = 12


def _solutions(text: str, *, slash: bool) -> list[str]:
    """The solutions a list names, each without its variable, `±a` as `a` and `-a`."""
    parts = _SOLUTION_SEPARATOR.split(text.strip())
    if slash:
        parts = [piece for part in parts for piece in _SOLUTION_SLASH.split(part)]
    solutions: list[str] = []
    for part in parts:
        part = part.strip()
        named = _SOLUTION_NAME.fullmatch(part)
        if named:
            part = named.group(1).strip()
        both = _PLUS_MINUS.fullmatch(part)
        if both:
            solutions.extend([both.group(1).strip(), f"-{both.group(1).strip()}"])
        elif part:
            solutions.append(part)
    return solutions


def _same_solutions(given: list[str], wanted: list[str], *, degrees: bool = True) -> bool:
    """Whether every given solution pairs off with one wanted solution, each once."""
    if len(given) != len(wanted) or len(wanted) < 2:
        return False
    paired: dict[int, int] = {}

    def pair(index: int, seen: set[int]) -> bool:
        for slot, solution in enumerate(wanted):
            if slot in seen or not judge(given[index], solution, degrees=degrees):
                continue
            seen.add(slot)
            if slot not in paired or pair(paired[slot], seen):
                paired[slot] = index
                return True
        return False

    return all(pair(index, set()) for index in range(len(given)))


def judge_unordered(submitted: Any, keys: Iterable[Any], *, degrees: bool = True) -> bool:
    """Whether a submission names the same solutions as one of the keys, in any
    order and with any separator (see the module docstring)."""
    if not isinstance(submitted, str):
        return False
    texts = [key for key in keys if isinstance(key, str)]
    for slash in (True, False):
        given = _solutions(submitted, slash=slash)
        if len(given) > _MAX_SOLUTIONS:
            continue
        for key in texts:
            if any(
                _same_solutions(given, _solutions(key, slash=key_slash), degrees=degrees)
                for key_slash in (True, False)
            ):
                return True
    return False


# 1,200 / 12,500.5 / -4,000: thousands grouped with commas, every group after the
# first exactly three digits, not touching another digit, comma or point.
_COMMA_THOUSANDS = re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,.])")


def _without_comma_thousands(value: object) -> object:
    """The submission with comma-grouped thousands read as an English reader writes them."""
    if not isinstance(value, str):
        return value
    return _COMMA_THOUSANDS.sub(lambda match: match.group(0).replace(",", ""), value)


_WHOLE_POINT = re.compile(r"\(\s*-?\d+\s*[/|;,]\s*-?\d+\s*\)")


def _is_no_point(submitted: str, key: str) -> bool:
    """Whether an answer gives one number for a point of two whole ones: `(13/9)` is no
    fraction, so not `1 4/9`, and `(13, 9)` not `(13.9)`."""
    if re.fullmatch(r"-?\d+ ?; ?-?\d+", key.strip()):
        return re.fullmatch(r"[^\d;|]*\d+\.\d+\D*", submitted) is not None  # `4.3` for `4; 3`
    return _WHOLE_POINT.fullmatch(key.strip()) is not None and (
        re.search(r"\d\s+\d+\s*/\s*\d", submitted) is not None
        or len(re.findall(r"\d+(?:\.\d+)?", submitted)) == 1
    )


# Words with the mark of a command, no factorial.
_EXCLAIMED = re.compile(r"[^\W\d_]{2,}(?: [^\W\d_]+)* ?!")

#: How often what a reading of an answer leaves is read again.
_MAX_READINGS = 3


def judge_challenge(
    submitted: Any, challenge: Mapping[str, Any], *, locale: str | None = None
) -> bool:
    """Judge a submission against one stored challenge row.

    `locale` is the language the student reads the exercise in; in English a
    comma may also group thousands (see the module docstring). An answer that names
    what the prompt asks for (`5 Personen`, `AB = 5`) or is in scientific notation is
    also judged as the bare number (`asked_form`), and one said in words as the value
    it says (`worded_form`).
    """
    key = challenge.get("correct_answer", challenge.get("answer_key", ""))
    alternatives = accepted_answers(challenge)
    unordered = answers_unordered(challenge)

    prompts = _prompts(challenge)
    asked = prompts[0] if prompts else ""
    # An option is picked as it stands; only a typed answer has a form of its own.
    typed = bool(prompts) and not challenge.get("options") and isinstance(submitted, str)
    degrees = not typed or (
        asked_name.may_be_degrees(asked) and all(map(asked_form.takes_degrees, prompts))
    )

    by_author = asked_name.names_in(
        normalize_answer(form) for form in (key, *alternatives) if typed and isinstance(form, str)
    )

    names = asked_name.names_as_written(submitted) if typed else frozenset()
    points = asked_name.points_in(map(normalize_answer, (key, *alternatives))) if typed else frozenset()
    german = challenge.get("subject_id") == "german"
    if typed and asked_form.another_prefix(submitted, (*map(str, (key, *alternatives)), *prompts)):
        return False  # `3 MA` for 3 mA
    if typed and challenge.get("subject_id") == "physics" and asked_form.another_unit(
        submitted, (*map(str, (key, *alternatives)), *prompts)
    ):
        return False  # `200 Nm` for 200 nm
    if typed and unit_steps.is_converted_wrongly(submitted, asked):
        return False  # `U=10^-3 V=0.1 mV`
    if typed and asked_name.adds_bars(normalize_answer(submitted), asked):
        return False  # `|x|=5` for `$x$`
    if typed and _in_another_language(submitted, asked):
        return False  # `drei` for `three`
    if typed and _is_no_point(submitted, str(key)):
        return False  # `1 4/9` for the point `(13/9)`
    if typed and solution_form.is_another(submitted, str(key), asked):
        return False  # `3.050` for three significant figures, `a=(1;1)` for `$a+b$`
    if typed and solution_form.is_worth_another(normalize_answer(submitted), normalize_answer(key), asked):
        return False  # `1+1=2√2`
    if typed and solution_form.is_on_the_other_axis(normalize_answer(submitted), by_author, asked):
        return False  # `x=2` for `y=2`
    if typed and values_first.is_a_perimeter(normalize_answer(submitted), asked):
        return False  # `U=2 cm` for how much greater one perimeter is
    if typed and solution_form.names_another_length(submitted, asked, locale):
        return False  # `h=16 cm` for a width
    if typed and not unordered and solution_form.names_two_alike(normalize_answer(submitted), normalize_answer(key), by_author, asked):
        return False  # `m=-3; m=-1` for `$m$` and a coordinate
    if typed and other_index.names_another(normalize_answer(submitted), by_author, asked):
        return False  # `a_14=4080` for `Figur 15`
    if typed and solution_form.gives_a_length_in_degrees(normalize_answer(submitted), asked):
        return False  # `7°; 40` for a length and an angle
    if typed and value_form.names_the_other_function(submitted, asked):
        return False  # `F(2)=1` for `$f(2)$`
    if typed and formula_form.names_its_place(normalize_answer(submitted), asked):
        return False  # `n=2n+1` for the `n`th term

    def unnamed(answer: str) -> str | None:
        if not typed:
            return _unnamed(answer)
        return asked_name.unnamed(answer, asked, by_author, names, points)

    def right(answer: Any) -> bool:
        return judge(answer, key, alternatives, unnamed=unnamed, degrees=degrees, german=german) or (
            unordered
            and (not typed or asked_name.allows(answer, asked, by_author, names, points))
            and judge_unordered(answer, (key, *alternatives), degrees=degrees)
        )

    if typed and (rest := solution_form.after_steps(submitted, prompts, normalize_answer)) is not None and judge_challenge(
        rest, challenge, locale=locale
    ):
        return True  # `2·4=8; U=3·8=24`

    written = [submitted]
    if locale == "en":
        english = _without_comma_thousands(submitted)
        if english != submitted:
            written.append(english)
    if any(right(answer) for answer in written):
        return True
    if not typed:
        return False
    if german and re.search(r"\bimperativ\b|!", asked, re.IGNORECASE) and _EXCLAIMED.fullmatch(submitted.strip()):
        written.append(submitted.strip().rstrip("!"))  # `kommt!`
        if right(written[-1]):
            return True
    several = written_form.of_several_numbers(submitted, prompts) + written_form.by_places(submitted, prompts)
    several += solution_form.named_point(submitted)
    several += unit_steps.readings(submitted, asked)
    several += written_form.with_binomials(submitted, asked) + written_form.by_number(submitted, asked)
    if challenge.get("subject_id") in {"german", "english"}:
        several += written_form.in_the_gap(submitted, asked)
    if locale == "it" and (half := re.fullmatch(r"\s*2\s?p\s*=(.*)", submitted)) and (
        asked_name.takes_half_perimeter(asked)
        and any(re.search(r"perimetro|\bi suoi \d lati\b", prompt, re.IGNORECASE) for prompt in prompts)  # no `circonferenza`
    ):
        several.append(f"p={half.group(1)}")  # `2p = 26`, the perimeter
    several += letter_form.without_bars(submitted, asked)
    several += value_form.without_name(submitted, (str(key), *alternatives), asked, str(challenge.get("explanation") or ""))
    if weight := written_form.as_weight(submitted, asked, locale):
        several.append(weight)
    if locale in {"en", "it"} and "scheitelpunkt" in asked.lower() and not re.search(r"\b[SV]\b", asked):
        several += [f"S{vertex.group(1)}" for vertex in [re.fullmatch(r"\s*V(\s*=?\s*\(.*)", submitted)] if vertex]
    if "|" in submitted and "ntervall" not in asked and any(
        re.fullmatch(r"\([^();|]+;[^();|]+\)", normalize_answer(form)) for form in (key, *alternatives)
    ):
        several.append(submitted.replace("|", ";"))  # `(3|5)` for a point the author writes `(3; 5)`
    if any(map(right, several)):
        return True
    written += several
    figure = challenge.get("figure")
    decimal = written_form.takes_equal_fraction(normalize_answer(key), prompts)
    # What one reading leaves (`um 6 kinder`: `6 kinder`: `6`) is read again.
    seen = set(map(normalize_answer, written))
    unread = list(seen)
    for _ in range(_MAX_READINGS):
        found = [
            normalize_answer(reading)
            for answer in unread
            for reading in (
                *worded_form.readings(answer, prompts),
                *written_form.readings(answer, prompts),
                *formula_form.readings(answer, prompts, names),
                *rounded_form.readings(answer, prompts, str(key)),
                *solution_form.readings(answer, prompts, by_author, names, str(key)),
                *(written_form.fractions_as_decimals(answer) if decimal else ()),
                *written_form.equal_fractions(answer, normalize_answer(key), prompts),
                *letter_form.readings(answer, asked),
                *value_form.readings(answer, asked),
                *question_form.readings(answer, prompts),
                *working_form.readings(answer, prompts),
                *event_form.readings(answer, prompts),
                *asked_words.readings(answer, prompts),
                *asked_steps.readings(answer, prompts),
                *asked_phrases.readings(answer, prompts),
                *quantity_names.readings(answer, prompts),
                *steps_to_value.readings(answer, prompts),
                *value_phrases.readings(answer, prompts),
                *values_first.readings(answer, prompts),
                *named_results.readings(answer, prompts),
                *asked_name.readings(answer, asked, names, points),
                *asked_form.readings(answer, prompts, figure),
            )
        ]
        unread = [reading for reading in dict.fromkeys(found) if reading and reading not in seen]
        if any(map(right, unread)):
            return True
        seen.update(unread)
    return False


def _prompts(challenge: Mapping[str, Any]) -> list[str]:
    """The exercise's question in every language the row has it in, the stored German first."""
    translations = challenge.get("translations")
    texts = translations.values() if isinstance(translations, Mapping) else ()
    prompts = [
        challenge.get(STORED_PROMPT),
        challenge.get("prompt"),
        *(text.get("prompt") for text in texts if isinstance(text, Mapping)),
    ]
    return [prompt for prompt in prompts if isinstance(prompt, str) and prompt.strip()]

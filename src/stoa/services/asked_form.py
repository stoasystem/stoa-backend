"""What a prompt asks for, and an answer that names it (stoa-backend#772).

A prompt that asks `Wie viele Personen ...?` is answered `5 Personen` as naturally
as `5`, one that asks for `$AB$` is answered `AB = 5`. The key holds the bare
value, so `answer_judging` asks here for the *readings* of an answer: the same
answer with what the prompt itself asks for left out. A reading is judged like any
other answer, so nothing counts here that would not count written bare. What may
be left out:

- **the noun a counting question asks for** (`Wie viele`, `How many`, `Combien de`,
  `Quanti`), with the words of the prompt around it if the student repeats them
  (`2 gemeinsame Punkte`, `22 Meter Zaun`), in the singular only for a number
  below 2 (`1 Schnittpunkt`), and the explanation a prompt gives of it in brackets.
  Another noun is not left out: `5 Hunde` stays wrong where cats are counted;
- **the unit the prompt asks for** (`Wie viele Zentimeter`, `in cm`), however it is
  written: `13 cm`, `13 Zentimeter`, `13 centimètres`. Never another unit, also not
  one that would make the value right (`0.13 m`), nor the plain unit for its
  square. A prompt that asks for a temperature and names no unit takes `°C`, one that
  asks for a length and shows no unit anywhere takes `LE`, `units`, for an area `FE`,
  `square units`, for a volume `VE`. In a list
  every value may have the unit (`40 Grad; 130 Grad`), and a currency may stand
  before the number (`CHF 1200`, `CHF 2; CHF 3`);
- **each noun where a prompt counts several things** (`4 Säcke; 3 Bälle`), each at its own
  place;
- **the name of the one quantity asked for** (`AB = 5`, `BA = 5`, `∠E = 70°`).
  Another name of the figure stays wrong, and so does a value in degrees that is no angle
  (`AB = 6°`; `asked_name.may_be_degrees` decides that for every answer);
- **scientific notation**: `5·10^3` is read as `5000`, `10^-3` as `0.001`. Only this way round: a key
  in scientific notation still wants it. And not where the prompt itself shows
  that value as a power of ten: whoever is asked to write `5.2·10^4` as an
  ordinary number has not answered by copying it.

A prompt that says `nur die Zahl` takes these forms too: the student who adds the
right noun or unit has the right answer, and most such exercises already list it.

The prompt is read in every language the exercise has it in. As with number words,
an answer in the stored language counts after the reader switches language, and
`26 letters` is a fair answer to an English exercise read in German.

Anything the prompt does not say plainly (`wie viele davon`, two units, two names)
is not guessed at: then no reading is made, and the exercise lists the form in its
`accepted_answers`.

Answers come in as `answer_judging.normalize_answer` leaves them: lower case, `ss`
for `ß`, one space between a number and a word, `cm2` for `cm²`.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import lru_cache
import re
import unicodedata


# --- units ---------------------------------------------------------------------

# canonical unit -> its symbols, as a prompt prints them. Symbols that differ from
# another unit only in case (mW and MW, mJ and MJ) are left out on purpose: an
# answer is judged in lower case and could not tell them apart.
_SYMBOLS: dict[str, tuple[str, ...]] = {
    "mm": ("mm",), "cm": ("cm",), "dm": ("dm",), "m": ("m",), "km": ("km",),
    "mm2": ("mm2",), "cm2": ("cm2",), "dm2": ("dm2",), "m2": ("m2",), "km2": ("km2",),
    "mm3": ("mm3",), "cm3": ("cm3",), "dm3": ("dm3",), "m3": ("m3",),
    "ha": ("ha",), "nm": ("nm",), "pm": ("pm",),
    "mg": ("mg",), "g": ("g",), "kg": ("kg",), "t": ("t",),
    "ml": ("ml", "mL"), "cl": ("cl", "cL"), "dl": ("dl", "dL"), "l": ("l", "L"),
    "hl": ("hl", "hL"),
    "s": ("s", "sec", "Sek"), "min": ("min", "Min"), "h": ("h", "Std"),
    "km/h": ("km/h",), "m/s": ("m/s",),
    "n": ("N",), "j": ("J",), "kj": ("kJ",), "w": ("W",), "kw": ("kW",), "kwh": ("kWh",),
    "v": ("V",), "a": ("A",), "ma": ("mA",), "ω": ("Ω",), "pa": ("Pa",), "hz": ("Hz",),
    "c": ("C",), "ev": ("eV",),
    "%": ("%",), "°c": ("°C",), "°": ("°",),
    "chf": ("CHF", "Fr", "SFr"),
}

_LENGTHS = {
    "": ("meter meters metre metres metro metri", "m"),
    "kilo": ("kilometer kilometers kilometre kilometres", "km"),
    "chilo": ("chilometro chilometri", "km"),
    "deci": ("decimeter decimeters decimetre decimetres decimetro decimetri", "dm"),
    "dezi": ("dezimeter", "dm"),
    "centi": ("centimeter centimeters centimetre centimetres centimetro centimetri", "cm"),
    "zenti": ("zentimeter", "cm"),
    "milli": (
        "millimeter millimeters millimetre millimetres millimetro millimetri", "mm"
    ),
}

# canonical unit -> its names in the four languages, without accents.
_NAMES: dict[str, tuple[str, ...]] = {
    "ha": ("hektar", "hektaren", "hectare", "hectares", "ettaro", "ettari"),
    "nm": ("nanometer", "nanometers", "nanometre", "nanometres", "nanometro", "nanometri"),
    "mg": ("milligramm", "milligram", "milligrams", "milligramme", "milligrammes",
           "milligrammo", "milligrammi"),
    "g": ("gramm", "gram", "grams", "gramme", "grammes", "grammo", "grammi"),
    "kg": ("kilogramm", "kilogram", "kilograms", "kilogramme", "kilogrammes",
           "chilogrammo", "chilogrammi", "kilo", "kilos", "chilo", "chili"),
    "t": ("tonne", "tonnen", "tonnes", "tonnellata", "tonnellate"),
    "ml": ("milliliter", "milliliters", "millilitre", "millilitres", "millilitro",
           "millilitri"),
    "cl": ("zentiliter", "centiliter", "centiliters", "centilitre", "centilitres",
           "centilitro", "centilitri"),
    "dl": ("deziliter", "deciliter", "deciliters", "decilitre", "decilitres", "decilitro",
           "decilitri"),
    "l": ("liter", "liters", "litern", "litre", "litres", "litro", "litri"),
    "hl": ("hektoliter", "hectolitre", "hectolitres", "ettolitro", "ettolitri"),
    "s": ("secs", "sekunde", "sekunden", "second", "seconds", "seconde", "secondes", "secondo",
          "secondi"),
    "min": ("mins", "minute", "minuten", "minutes", "minuto", "minuti"),
    "h": ("stunde", "stunden", "hour", "hours", "hr", "hrs", "hrs.", "heure", "heures", "ora", "ore"),
    "km/h": ("kilometer pro stunde", "km pro stunde", "stundenkilometer",
             "kilometres per hour", "kilometers per hour", "km per hour",
             "kilometres par heure", "kilometres heure", "km par heure",
             "chilometri all'ora", "chilometri orari", "km all'ora"),
    "m/s": ("meter pro sekunde", "m pro sekunde", "metres per second", "meters per second",
            "metres par seconde", "metri al secondo"),
    "n": ("newton", "newtons"),
    "j": ("joule", "joules"),
    "kj": ("kilojoule", "kilojoules", "chilojoule"),
    "w": ("watt", "watts"),
    "kw": ("kilowatt", "kilowatts", "chilowatt"),
    "kwh": ("kilowattstunde", "kilowattstunden", "kilowatt hour", "kilowatt hours",
            "kilowatt-hours", "kilowattheure", "kilowattheures", "kilowatt-heure",
            "kilowatt-heures", "chilowattora", "kilowattora"),
    "v": ("volt", "volts"),
    "mv": ("millivolt", "millivolts"),
    "rad/s": ("radiant pro sekunde", "radians per second", "radians par seconde",
              "radian par seconde", "radianti al secondo"),
    "a": ("ampere", "amperes", "amp", "amps"),
    "ω": ("ohm", "ohms"),
    "pa": ("pascal", "pascals"),
    "hz": ("hertz",),
    "c": ("coulomb", "coulombs"),
    "ev": ("elektronenvolt", "electronvolt", "electronvolts"),
    "%": ("prozent", "percent", "per cent", "pour cent", "percento", "per cento"),
    "°c": ("grad celsius", "degree celsius", "degrees celsius", "degre celsius",
           "degres celsius", "grado celsius", "gradi celsius", "°celsius"),
    "°": ("grad", "degree", "degrees", "degre", "degres", "grado", "gradi", "deg"),
    "chf": ("franken", "schweizer franken", "franc", "francs", "swiss francs",
            "francs suisses", "franco", "franchi", "franchi svizzeri"),
}


# What a speed is given by: `Kilometer pro Stunde`, `km an hour`, `chilometri all'ora`.
_TIMES = {
    "h": ("pro stunde", "in der stunde", "per hour", "an hour", "par heure", "a l'heure",
          "all'ora", "per ora"),
    "s": ("pro sekunde", "in der sekunde", "per second", "a second", "par seconde",
          "al secondo", "per secondo"),
    "s2": ("pro sekunde im quadrat", "pro quadratsekunde", "pro sekunde hoch 2",
           "per second squared", "per second per second", "par seconde carree",
           "par seconde au carre", "al secondo quadrato", "al secondo al quadrato"),
}


def _unit_names() -> dict[str, str]:
    """Every written-out unit, lower case and without accents, to its unit."""
    names = {name: unit for unit, spellings in _NAMES.items() for name in spellings}
    for spellings, unit in _LENGTHS.values():
        for name in spellings.split():
            names[name] = unit
            names[f"quadrat{name}"] = names[f"square {name}"] = f"{unit}2"
            names[f"kubik{name}"] = names[f"cubic {name}"] = f"{unit}3"
            for square in ("carre", "carres", "quadrato", "quadrati"):
                names[f"{name} {square}"] = f"{unit}2"
            for cube in ("cube", "cubes", "cubo", "cubi"):
                names[f"{name} {cube}"] = f"{unit}3"
            for half in ("sq", "square"):
                names[f"{half} {name}"] = f"{unit}2"
            names[f"{name} squared"] = f"{unit}2"
        # The symbol with the words of a square: `72 sq m`, `72 mq`, `72 qm`, `72 m carres`.
        for square in (f"sq {unit}", f"sq. {unit}", f"square {unit}", f"{unit} squared",
                       f"{unit}q", f"q{unit}", f"{unit} carre", f"{unit} carres",
                       f"{unit} quadrato", f"{unit} quadrati"):
            names[square] = f"{unit}2"
        for time, words in _TIMES.items():
            for name in (unit, *spellings.split()):
                for per in words:
                    names[f"{name} {per}"] = f"{unit}/{time}"
    # Inflected once more in German: `in Metern`, `in Zentimetern`.
    for name, unit in list(names.items()):
        if name.endswith("meter"):
            names.setdefault(f"{name}n", unit)
    return names


#: `Längeneinheiten`, the unit of a figure drawn without one.
_LENGTH_UNIT = "le"
_LENGTH_UNIT_NAMES = (
    "langeneinheit", "langeneinheiten", "unit of length", "units of length", "length unit",
    "length units", "unite de longueur", "unites de longueur", "unita di lunghezza",
)
# A plain `units` names it in an answer only: a prompt may count units of anything.
_LENGTH_UNIT_WRITINGS = (
    _LENGTH_UNIT, "einheit", "einheiten", "unit", "units", "unite", "unites", "unita",
)

#: `Flächeneinheiten` and `Volumeneinheiten`, likewise. Only an answer names them.
_AREA_UNIT, _VOLUME_UNIT = "fe", "ve"
_NAMELESS_WRITINGS = {
    _AREA_UNIT: (
        _AREA_UNIT, "flacheneinheit", "flacheneinheiten", "square unit", "square units", "sq units",
        "sq. units", "unit2", "units2", "unit^2", "units^2", "units squared", "unit of area",
        "units of area", "unite d'aire", "unites d'aire", "unite carree", "unites carrees",
        "unita quadrata", "unita quadrate", "unita di area", "unita di superficie", "le2", "le^2",
    ),
    _VOLUME_UNIT: (
        _VOLUME_UNIT, "volumeneinheit", "volumeneinheiten", "raumeinheit", "raumeinheiten",
        "cubic unit", "cubic units", "unit3", "units3", "unit^3", "units^3", "unit of volume",
        "units of volume", "unite de volume", "unites de volume", "unite cube", "unites cubes",
        "unita cubica", "unita cubiche", "unita di volume", "le3", "le^3",
    ),
}

_UNIT_BY_NAME = {**_unit_names(), **dict.fromkeys(_LENGTH_UNIT_NAMES, _LENGTH_UNIT)}
_UNIT_BY_SYMBOL = {symbol: unit for unit, symbols in _SYMBOLS.items() for symbol in symbols}
# How a normalized answer may write each unit.
_UNIT_BY_WRITING = {
    **_UNIT_BY_NAME,
    **{symbol.lower(): unit for symbol, unit in _UNIT_BY_SYMBOL.items()},
    **dict.fromkeys(_LENGTH_UNIT_WRITINGS, _LENGTH_UNIT),
    **{name: unit for unit, names in _NAMELESS_WRITINGS.items() for name in names},
    # `m·s⁻²`, `m s^-2`, `ms^-2`, `m/s/s`.
    **{
        writing: f"{length}/s{power}"
        for length in ("m", "km")
        for power, writings in (
            ("", (f"{length}·s^-1", f"{length} s^-1", f"{length}s^-1")),
            ("2", (f"{length}·s^-2", f"{length} s^-2", f"{length}s^-2", f"{length}/s/s",
                   f"{length}/s^2")),
        )
        for writing in writings
    },
}
_MAX_UNIT_WORDS = 5
# A unit composed of symbols (`N/C`, `J/(kg·°C)`): only the same symbols name it.
_COMPOUND_UNIT = re.compile(r"[A-Za-zΩμ°()\d]+(?:[/·][A-Za-zΩμ°()\d]+)+")
# After a unit, these make it a rate (`Liter pro Tag`), another unit altogether.
_PER = frozenset({"pro", "per", "par", "je", "al", "all'ora", "alla"})


# --- reading the prompt ----------------------------------------------------------

_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "ß": "ss", "⋅": "·", "∙": "·"})
_QUOTED = re.compile(r"«[^»]*»|“[^”]*”|„[^“”]*[“”]|\"[^\"]*\"")
# `(i.e. what frequency in Hz)`: that dot ends no sentence.
_SENTENCE_END = re.compile(r"(?<=[.?!:])(?<!\bi\.e\.)(?<!\be\.g\.)\s+|\n+")
_TRAILING = ".,;:?!)»”\"'"


def _plain(text: str) -> str:
    """Without accents, for comparing unit names."""
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


@dataclass(frozen=True)
class _Word:
    text: str
    #: Whether punctuation follows, so that a phrase cannot go on past this word.
    last: bool

    @property
    def low(self) -> str:
        return self.text.lower()


def _core(token: str) -> str:
    """A word without the punctuation after it (`J/(kg·°C)` keeps its own bracket)."""
    core = token.rstrip(_TRAILING)
    return f"{core})" if core.count("(") > core.count(")") and ")" in token else core


def _words(text: str, limit: int = 12) -> list[_Word]:
    """The words a text starts with, up to a formula or an opening bracket."""
    words: list[_Word] = []
    for token in text.split()[:limit]:
        if "$" in token or token.startswith("("):
            break
        core = _core(token)
        if not core:
            break
        words.append(_Word(core, core != token))
        if core != token:
            break
    return words


def _unit_at(tokens: list[str]) -> tuple[str, int] | None:
    """The unit a list of words starts with, and how many words it takes."""
    for size in range(min(_MAX_UNIT_WORDS, len(tokens)), 0, -1):
        unit = _UNIT_BY_NAME.get(_plain(" ".join(tokens[:size])).lower())
        if unit is None and size == 1:
            unit = _UNIT_BY_SYMBOL.get(tokens[0])
            if unit is None and _COMPOUND_UNIT.fullmatch(tokens[0]):
                unit = tokens[0].lower()
        if unit is not None:
            follows = tokens[size].lower() if len(tokens) > size else ""
            return None if follows in _PER else (unit, size)
    return None


@dataclass(frozen=True)
class _Counted:
    """The noun phrase of a counting question."""

    #: Describing words before the noun that an answer may leave out.
    before: tuple[str, ...]
    #: The noun; for a unit, `unit` holds it instead.
    noun: str
    #: `aus wie vielen Würfeln`: the noun in the dative, answered `8 Würfel`.
    dative: bool
    #: The prompt's words after the noun, which an answer may repeat.
    after: tuple[str, ...]
    #: How many words of `after` an answer has to have (`Äpfel und Birnen`).
    needs: int = 0
    unit: str | None = None
    #: The explanation in brackets after the noun.
    gloss: str | None = None
    #: What the counted `Stücke` are cut from (`aus der Stoffbahn`): `50 Stück Stoff`.
    material: frozenset[str] = frozenset()


_PAIRS = frozenset("paare pairs paires coppie".split())
_COUNTING = {
    "de": re.compile(r"\bwie ?viele?n?\s+", re.IGNORECASE),
    "en": re.compile(r"\bhow many\s+", re.IGNORECASE),
    "fr": re.compile(
        r"\bcombien(?:\s+y)?(?:\s+[\w'-]+-(?:il|elle|on|tu|ils|elles|vous))?\s+(?:de\s+|des\s+|d')",
        re.IGNORECASE,
    ),
    "it": re.compile(r"\bquant[ie]\s+(?:sono\s+(?:i|gli|le)\s+)?", re.IGNORECASE),
}
# `der reellen Zahlen`, `of these six figures`: a part of what the noun names.
_PART_OF = {
    "de": re.compile(r"(?:der|dieser|von den|von diesen)\s+(?:zwei |drei |vier |fünf |sechs )?"),
    "en": re.compile(r"of (?:the|these|those)\s+(?:two |three |four |five |six )?"),
    "fr": re.compile(r"(?:ces\s+)?(?:deux |trois |quatre |cinq |six )?"),
    "it": re.compile(r"(?:dei|degli|delle|di questi|di queste)\s+(?:due |tre |quattro |sei )?"),
}
# Words that end the search for the noun: verbs and prepositions, mostly.
_NO_NOUN = frozenset(
    # German verbs that look like a declined adjective.
    "ohne wäre hätte könnte müsste würde sollte konnte musste wurde möchte habe "
    # English
    "is are was were do does did has have had can could will would must should may might "
    "make lie like fall add need of in on at to from with by for and or if there you they we "
    "it he she the a an "
    # French
    "plus moins entre eux elles "
    # Italian
    "sono ne si ce se ci di ha hanno è".split()
)
# Never left out: without them the noun is another quantity.
_NOT_LEFT_OUT = frozenset(
    "square cubic hundred thousand million billion dozen percentage light "
    "hundert tausend".split()
)
_BEFORE_NOUN = frozenset(
    "petits petites grands grandes autres nouveaux nouvelles différents différentes bons bonnes "
    "altri altre piccoli piccole grandi diversi diverse nuovi nuove possibili".split()
)
_ENGLISH_PLURALS = {
    "children": "child", "people": "person", "men": "man", "women": "woman", "feet": "foot",
    "teeth": "tooth", "mice": "mouse", "dice": "die", "data": "data", "fish": "fish",
    "sheep": "sheep", "axes": "axis", "vertices": "vertex",
}
_ITALIAN_INVARIANT = frozenset("foto auto moto euro computer film sport bus taxi".split())
_AND = frozenset({"und", "and", "et", "e", "oder", "or", "ou", "o"})
_MOST_WORDS_AFTER = 5


def _is_noun(language: str, word: str) -> bool:
    low = word.lower()
    if low in _NO_NOUN or not word[0].isalpha():
        return False
    if word[1:] != word[1:].lower() and "-" not in word:
        # `MHz`, `pF`: a unit that is not in the table, not a noun.
        return False
    if word[0].isupper():
        # A German term in a translated prompt (`How many Satzglieder`) counts too.
        return len(word) > 1
    if language == "de":
        return False
    if language == "en":
        return low in _ENGLISH_PLURALS or (
            len(low) > 3 and low.endswith("s") and not low.endswith(("ss", "us", "is"))
        )
    if language == "it":
        return low in _ITALIAN_INVARIANT or low.endswith(("i", "e", "à", "ù"))
    return True


def _may_precede(language: str, word: str, *, part: bool) -> bool:
    """Whether a word can stand between the counting word and its noun."""
    low = word.lower()
    if low in _NO_NOUN or not low[0].isalpha():
        return False
    if language == "de":
        return word[0].islower() and low.endswith(("en", "er") if part else "e")
    if language == "en":
        return True
    return low in _BEFORE_NOUN


_BRACKET = re.compile(r"\(([^()$\d=]+)\)")


def _counted(language: str, text: str, *, dative: bool = False) -> _Counted | None:
    """What a text that follows `Wie viele` counts."""
    part = _PART_OF[language].match(text)
    if part is not None:
        text = text[part.end() :]
    words = _words(text)
    if not words:
        return None
    unit: tuple[str, int] | None = None
    before: list[str] = []
    for index, word in enumerate(words):
        unit = _unit_at([word.text for word in words[index:]])
        if unit is not None:
            index += unit[1] - 1
            break
        if _unit_at([word.text]) is not None:
            return None  # a rate: `Liter pro Tag` is not answered in litres
        if language == "de" and word.low == "sich":
            continue  # `sich schneidende Geraden`
        if word.low not in _BEFORE_NOUN and _is_noun(language, word.text):
            break
        if word.last or index >= 4 or not _may_precede(
            language, word.text, part=dative or part is not None
        ):
            return None
        before.append(word.low)
    else:
        return None
    if any(word in _NOT_LEFT_OUT for word in before):
        unit = None  # `thousand francs` is not the unit
    noun = words[index]
    after = [] if noun.last else [word.low for word in words[index + 1 :]][:_MOST_WORDS_AFTER]
    if noun.low in _PAIRS and re.search(
        rf"{re.escape(' '.join(after[-1:]))}, [^?]*\b(?:und|and|et|e)\b", text[text.find(noun.text) :], re.IGNORECASE
    ):
        after = after[:-1]  # `coppie di angoli corrispondenti, alterni …`: the first kind is not all
    needs = 0
    if len(after) >= 2 and after[0] in _AND:
        if unit is not None:
            return None
        # Schülerinnen und Schüler are one noun; Äpfel und Birnen are two.
        if not (
            noun.low.endswith("innen") and _plain(noun.low)[:4] == _plain(after[1])[:4]
        ):
            needs = 2
    head = text.split(noun.text, 1)[1].lstrip() if not noun.last else ""
    bracket = _BRACKET.match(head)
    return _Counted(
        before=tuple(before),
        noun=noun.low,
        dative=dative,
        after=tuple(after),
        needs=needs,
        unit=None if unit is None else unit[0],
        gloss=None if bracket is None else " ".join(bracket.group(1).lower().split()),
    )


# --- names -----------------------------------------------------------------------

_FORMULA = re.compile(r"\$([^$]*)\$")
_SEGMENT = re.compile(r"\\overline\s*\{\s*([A-Z]{2})\s*\}|\|?\s*([A-Z]{2})\s*\|?")
_ANGLE = re.compile(r"(?:\\angle|∠)\s*([A-Z]{3}|[A-Z]'?|\d)")
_GREEK = {
    "\\alpha": "α", "\\beta": "β", "\\gamma": "γ", "\\delta": "δ", "\\epsilon": "ε",
    "\\varepsilon": "ε", "\\varphi": "φ", "\\phi": "φ", "\\theta": "θ",
}
# What asks for the size of a thing, up to where the thing is named.
_ASKS_SIZE = re.compile(
    r"\b(?:"
    r"wie (?:gross|lang|hoch|breit|weit) (?:ist|misst)"
    r"|wie viele? (?P<de>\S+(?: \S+)?) (?:ist|misst|hat|beträgt)"
    r"|berechne|bestimme|ermittle"
    r"|how (?:long|large|big|wide|high) is"
    r"|how many (?P<en>\S+(?: \S+)?)(?: long| wide| high)? is"
    r"|find|calculate|determine|work out|what is"
    r"|combien (?:de |d')(?P<fr>\S+(?: \S+)?) (?:mesure|vaut)"
    r"|combien (?:mesure|vaut)|calcule|détermine|trouve|quelle est|quel est"
    r"|quant[ie] (?P<it>\S+(?: \S+)?) (?:misura|è lung[oa]|è)"
    r"|quanto (?:misura|vale|è (?:lung|larg|alt|ampi)[oa]|è grande)"
    r"|calcola|determina|trova|qual è"
    r")(?=\s|$)",
    re.IGNORECASE,
)
_ARTICLES = frozenset("der die das den dem the le la il lo i gli".split())
_SIZE_WORDS = frozenset(
    "länge grösse mass wert length size measure value longueur mesure valeur lunghezza "
    "ampiezza misura valore".split()
)
_OF = frozenset("von der des of de du di del della dell'".split())
_PREPOSITIONS = frozenset(
    "von vom zu zur zum auf mit um aus in im an am bei zwischen ohne über durch des "
    "of to from on with between through for at by "
    "de du à au sur avec entre par pour dans "
    "di del della dello dell' su sul sulla da dal dalla con tra per a al alla "
    "und and et e oder or ou o".split()
)
_JOINS_ANOTHER = re.compile(r"\s*(?:[-+·:/*=]|(?:und|and|et|e|oder|or|ou|o|plus|minus|mal)\b)")


def _names_of(formula: str) -> frozenset[str]:
    """How a normalized answer may name what a formula names; empty for any other formula."""
    formula = formula.strip()
    segment = _SEGMENT.fullmatch(formula)
    if segment is not None:
        letters = (segment.group(1) or segment.group(2)).lower()
        return frozenset({letters, letters[::-1]})
    angle = _ANGLE.fullmatch(formula)
    if angle is not None:
        letters = angle.group(1).lower()
        return frozenset({f"∠{letters}", f"∠{letters[::-1]}"})
    if re.fullmatch(r"[A-Za-z]", formula):
        return frozenset({formula.lower()})
    greek = _GREEK.get(formula, formula if formula in _GREEK.values() else None)
    return frozenset() if greek is None else frozenset({greek})


def _names_directly(between: str) -> bool:
    """Whether the words between the question and the name only say what the name is
    (`die Länge der Sehne`), not that another quantity is asked for (`der Abstand von`)."""
    words = [word.lower() for word in between.replace("'", "' ").split() if word.strip()]
    words = [word for word in words if word not in _ARTICLES or word in _OF]
    if words and words[0] in _ARTICLES:
        words = words[1:]
    if words and words[0] in _SIZE_WORDS:
        words = words[1:]
        if words and words[0] in _OF:
            words = words[1:]
    words = [word for word in words if word not in _ARTICLES and word != "l'"]
    return len(words) <= 2 and all(
        word.isalpha() and word not in _PREPOSITIONS for word in words
    )


def _asked_names(sentence: str) -> frozenset[str]:
    """The name of the one quantity a sentence asks the size of, in all its writings."""
    asks = list(_ASKS_SIZE.finditer(sentence))
    if not asks:
        return frozenset()
    ask = asks[-1]
    unit = next((text for text in ask.groupdict().values() if text), None)
    if unit is not None and _unit_at(unit.split()) is None:
        # `Wie viele Punkte hat $AB$?` counts something, it asks no length.
        return frozenset()
    formulas = list(_FORMULA.finditer(sentence, ask.end()))
    if not formulas:
        return frozenset()
    first = formulas[0]
    names = _names_of(first.group(1))
    rest = sentence[first.end() :]
    if (
        not names
        or not _names_directly(sentence[ask.end() : first.start()])
        or _JOINS_ANOTHER.match(rest)
        or any(_names_of(other.group(1)) for other in formulas[1:])
    ):
        return frozenset()
    return names


# --- temperature and percentages --------------------------------------------------

_ASKS_TEMPERATURE = re.compile(
    r"\b(?:"
    r"wie (?:hoch|gross) (?:ist|war|beträgt) die (?:\w+ )?\w*temperatur"
    r"|(?:what|how high) (?:is|was) the (?:\w+ ){0,2}temperature"
    r"|quelle (?:est|était) la (?:\w+ )?température"
    r"|qual (?:è|era) la (?:\w+ )?temperatura"
    r")\b",
    re.IGNORECASE,
)
_OTHER_SCALE = re.compile(r"absolut|assolut|kelvin|fahrenheit|\bK\b|°F", re.IGNORECASE)
_ASKS_PERCENTAGE = re.compile(
    r"\b(?:(?:what|which) percentage(?! points?)"
    r"|quel pourcentage|(?:quale|che) percentuale|welcher prozentsatz)\b",
    re.IGNORECASE,
)
_AS_DECIMAL = re.compile(r"dezimal|decimal|décimal|bruch|fraction|frazione", re.IGNORECASE)
# `Berechne die Länge von $BC$`: a length, in the German every exercise is stored in.
_ASKS_LENGTH = re.compile(
    r"\b(?:"
    r"(?:wie gross (?:ist|sind)|berechne|bestimme|ermittle)(?: dann)? (?:der|die|den) (?:\w+ )?"
    # Not every compound: a Stichprobenumfang or Quartilsabstand is no length.
    r"(?:(?:seiten|kanten|bogen)?längen?|umfang|\w*radius|durchmesser|(?:brennpunkt)?abstand)\b"
    r"|(?:wie gross ist|berechne|bestimme|ermittle)(?: \w+ \$[^$]+\$)? (?:der|den|sein(?:en)?|ihr(?:en)?)"
    r" (?:umfang|\w*radius|durchmesser|abstand)\b"
    # `Wie gross ist der kleinste Wert von $PA+PB$?`: segments put together.
    r"|(?:wie gross ist|berechne|bestimme) (?:der|den) (?:kleinsten?|grössten?) wert von \$(?-i:[A-Z]{2}\+[A-Z]{2})\$"
    r"|wie gross ist(?: \w+ \$[^$]+\$)? die summe (?:der abstände|(?:der|ihrer|seiner) längen)\b"
    r"|welchen abstand ha(?:t|ben)\b|wie lang (?:war|wird|werden) (?:er|sie|es|der|die|das)\b"
    r"|um wie ?viel ist \w+ \w+ (?:kürzer|länger) als\b"
    # `Berechne $OP$.`: a segment by its ends, and nothing else.
    r"|(?:berechne|bestimme|ermittle|wie lang ist)(?: dann)? \$(?-i:[A-Z]'?[A-Z]'?)\$\s*[.?]"
    r"|wie lang (?:ist|sind)(?: dann)? (?:\$|(?:er|sie|es)\?|(?:der|die|das|eine?) (?:\w+ )?"
    r"\w*(?:seite|kathete|hypotenuse|sehne|stück|achse|diagonale|strecke|kante|schenkel|höhe|halbierende|bogen)\b)"
    r"|welchen betrag hat (?:ein|der) vektor|wie gross ist der betrag (?:des|von) vektor"
    r"|(?:wie gross ist|berechne|bestimme) (?:der|den) betrag des \w*vektors\b"
    r"|welchen betrag hat (?:das|die) \w+ dieses vektors\b"
    r"|(?:wie gross ist|berechne|bestimme) (?:der|den) betrag von \$(?=[^$]*[a-z][^$]*\$)(?=[^?]*$)"
    r")",
    re.IGNORECASE,
)
_ASKS_SPACE = re.compile(
    r"\b(?:wie gross (?:ist|sind)|berechne|bestimme|ermittle|welchen?)(?: dann)?(?: (?:der|die|das|den|ihr\w*|sein\w*))?"
    r" (?:\w+ )?\w*(?:(?P<area>fläche|flächeninhalt|flächeninhalte)|(?P<volume>volumen|rauminhalt))\b",
    re.IGNORECASE,
)
# Any unit in the prompt: then the length has that unit, not a nameless one.
_SHOWS_UNIT = re.compile(
    r"(?<![^\W\d_])(?:[μnpmcdk]?m[23]?|ha|LE|Fr|CHF)(?![^\W\d_])"
    r"|(?i:meter|einheit|meile|zoll|kästchen|schritt|sekunde|minute|stunde|\btage?\b|franken)"
)
# `(Einheit: cm)` at the end of a prompt.
_UNIT_REMARK = re.compile(
    r"\b(?:einheit|unit|unité|unità)\s*:\s*([^,;()]+)[^()]*(?=\)\s*$)", re.IGNORECASE
)
_IN_UNIT = {
    "de": re.compile(r"(?:\bin|\(In)\s+"), "en": re.compile(r"(?:\bin|\(In)\s+"),
    "fr": re.compile(r"(?:\ben|\(En)\s+"), "it": re.compile(r"(?:\bin|\(In)\s+"),
}


@dataclass(frozen=True)
class _Asked:
    """What one prompt asks for."""

    counted: _Counted | None
    units: frozenset[str]
    names: frozenset[str]
    #: What is counted by each of several questions, in their order; empty for one.
    several: tuple[_Counted, ...]
    #: Whether the question itself counts things, not units.
    counts: bool
    #: The values the prompt itself shows as a power of ten.
    powers: frozenset[Decimal]


# `10³` written with superscript digits, which NFKC alone would turn into `103`.
_POWER_OF_TEN = re.compile(r"(?<!\d)10([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)")
_LATEX_POWER = re.compile(
    r"(?:(-?\d+(?:[.,]\d+)?)\s*(?:\\times|\\cdot|[×·*])\s*|(?<![\d.,]))"
    r"10\s*\^\s*\{?\s*([-−]?\d{1,3})(?!\d)"
)


def _scientific(mantissa: str, exponent: str) -> Decimal | None:
    """The value of `mantissa·10^exponent`; none beyond what judging can write out."""
    power = int(exponent.replace("−", "-"))
    if abs(power) > 20:
        return None
    value = Decimal(mantissa.replace(",", ".")).scaleb(power)
    return value if value.adjusted() <= 25 else None


def _is_the_question(text: str) -> bool:
    """Whether the first sentence of a text is its only question, or it asks none."""
    first = _SENTENCE_END.split(text, maxsplit=1)[0]
    return text.count("?") == ("?" in first)


@lru_cache(maxsize=2048)
def _read(prompt: str) -> _Asked:
    text = _POWER_OF_TEN.sub(
        lambda match: "10^" + unicodedata.normalize("NFKC", match.group(1)), prompt
    )
    text = unicodedata.normalize("NFKC", text.replace("$\\Omega$", "Ω")).translate(_APOSTROPHES)
    # What a prompt quotes is the material of the exercise, not its question.
    text = _QUOTED.sub("«»", text)
    remark = _UNIT_REMARK.search(text)
    if remark is not None:
        text = text[: remark.start()] + text[remark.end() :]
    counted: _Counted | None = None
    where = -1
    several: list[tuple[int, _Counted | None]] = []
    for language, counting in _COUNTING.items():
        for match in counting.finditer(text):
            found = _counted(
                language, text[match.end() :], dative=match.group(0).lower().rstrip().endswith("en")
            )
            several.append((match.start(), found))
            if match.start() > where:
                counted, where = found, match.start()
    if counted is not None and counted.unit is None and re.match(
        r"wie ?viel\s", text[where:], re.IGNORECASE
    ):
        # `Wie viel Arbeit` measures the noun, it does not count it.
        counted = None
    if counted is not None and counted.noun in {"stück", "stücke"}:
        nouns = re.findall(r"\baus (?:[a-zäöü]+ )?([A-ZÄÖÜ][a-zäöü]{3,})", text[where:])
        counted = replace(counted, material=frozenset(noun.lower() for noun in nouns))

    sentences = [sentence for sentence in _SENTENCE_END.split(text) if sentence]
    questions = [index for index, sentence in enumerate(sentences) if "?" in sentence]
    # The question, or without one the last instruction, and what follows it; a
    # closing remark in brackets belongs to the sentence before it.
    start = questions[-1] if questions else len(sentences) - 1
    while start > 0 and sentences[start].startswith("("):
        start -= 1
    asking = sentences[start:]

    units: set[str] = set()
    if remark is not None:
        named = remark.group(1).strip().rstrip(".")
        # A unit that is not in the table (`Tage`) is taken as the prompt writes it.
        known = _unit_at(named.split())
        units.add(known[0] if known is not None else named.lower())
    if counted is None or counted.unit is None:
        for sentence in asking:
            for inside in _IN_UNIT.values():
                for match in inside.finditer(sentence):
                    tokens = [_core(token) for token in sentence[match.end() :].split()[:4]]
                    tokens = [token for token in tokens if token]
                    unit = _unit_at(tokens)
                    # `Combien de prix entiers en francs` counts prices, not francs.
                    describes_noun = counted is not None and tokens and (
                        match.group(0).strip(" (").lower(), tokens[0].lower()
                    ) in zip(counted.after, counted.after[1:], strict=False)
                    if unit is not None and not describes_noun:
                        units.add(unit[0])
        if len(units) > 1:
            units = set()
        elif not units and asking:
            question = asking[0]
            if _ASKS_TEMPERATURE.search(question) and not _OTHER_SCALE.search(text):
                units.add("°c")
            elif _ASKS_PERCENTAGE.search(question) and not _AS_DECIMAL.search(text):
                units.add("%")
            elif _ASKS_LENGTH.search(question) and "gib nur $" not in text and not _SHOWS_UNIT.search(text):
                units.add(_LENGTH_UNIT)
            elif (space := _ASKS_SPACE.search(question)) and "gib nur $" not in text and not _SHOWS_UNIT.search(text):
                units.add(_AREA_UNIT if space.group("area") else _VOLUME_UNIT)

    if counted is not None and units and not any("?" in part for part in _SENTENCE_END.split(text[where:])[:1]) and (
        questions and text.find(asking[0]) > where
    ):
        # `Der Bauplan gibt an, wie viele Würfel ... Wie gross ist die Oberfläche in cm²?`
        counted = None

    powers = {
        value
        for match in _LATEX_POWER.finditer(text)
        if (value := _scientific(match.group(1) or "1", match.group(2))) is not None
    }
    return _Asked(
        counted=counted,
        several=tuple(found for _at, found in sorted(several, key=lambda item: item[0]) if found)
        if len(several) > 1 and all(found is not None for _at, found in several)
        else (),
        counts=counted is not None and counted.unit is None and _is_the_question(text[where:]),
        units=frozenset(units),
        names=_asked_names(asking[0]) if asking else frozenset(),
        powers=frozenset(powers),
    )


# --- reading the answer -----------------------------------------------------------

# A number below 2 takes the singular: `1`, `0.5`, `1/2`, `ein`.
_SINGULAR_NUMBER = re.compile(
    r"-?(?:0|1)(?:\.\d+)?|1/\d+|ein|eine|einen|einer|one|a|an|un|une|uno|una"
)


def _singulars(plural: str) -> set[str]:
    """What the singular of a word can look like in the four languages. Some of these
    are no words at all; none of them is another noun a prompt would count."""
    forms = {plural, _ENGLISH_PLURALS.get(plural, plural)}
    for ending in ("e", "en", "n", "er", "s", "es", "x", "nen"):
        if plural.endswith(ending) and len(plural) - len(ending) >= 2:
            forms.add(plural.removesuffix(ending))
    # Sätze - Satz, Äpfel - Apfel.
    forms |= {form.translate(str.maketrans("äöü", "aou")) for form in set(forms)}
    if plural.endswith("e"):  # ein gemeinsamer Punkt, una retta
        forms |= {f"{plural}r", f"{plural}s", f"{plural}n", f"{plural[:-1]}a"}
    for ending, singulars in (
        ("ies", ("y",)), ("ves", ("f", "fe")), ("aux", ("al", "au")),
        ("i", ("o", "e", "a", "io")), ("chi", ("co",)), ("ghi", ("go",)),
        ("che", ("ca",)), ("ghe", ("ga",)),
    ):
        if plural.endswith(ending):
            forms |= {plural.removesuffix(ending) + singular for singular in singulars}
    return forms


def is_one_of(word: str, plural: str) -> bool:
    """Whether a word names one of what another names, or is that word."""
    return word in _singulars(plural)


def _without_french_accents(word: str) -> str:
    """`élèves` as many type it; an umlaut is a letter of its own."""
    return word.translate(str.maketrans("éèêëàâçîïôûù", "eeeeaaciiouu"))


def _same_words(given: list[str], wanted: Iterable[str], *, singular: bool) -> bool:
    return all(
        word in (other, _without_french_accents(other))
        or (singular and word in _singulars(other))
        for word, other in zip(given, wanted, strict=False)
    )


def _unit_of(words: list[str], size: int) -> str:
    written = " ".join(words[:size])
    return _UNIT_BY_WRITING.get(_plain(written), written)


def unit_written(word: str) -> str | None:
    """The unit a normalized answer writes in one word, symbol or name."""
    return _UNIT_BY_WRITING.get(_plain(word))


def _names_counted(rest: list[str], counted: _Counted, *, singular: bool) -> bool:
    """Whether the words after an answer's number are what the question counts."""
    if counted.gloss is not None and (
        " ".join(rest) == counted.gloss
        # `1 main clause`
        or singular and len(rest) == len(gloss := counted.gloss.split()) and _same_words(rest, gloss, singular=True)
    ):
        return True
    if counted.unit is not None:
        return any(
            _unit_of(rest, size) == counted.unit
            and _follows(rest[size:], counted, singular=singular)
            for size in range(1, min(_MAX_UNIT_WORDS, len(rest)) + 1)
        )
    for left_out in range(len(counted.before) + 1):
        if any(word in _NOT_LEFT_OUT for word in counted.before[:left_out]):
            break
        describing = counted.before[left_out:]
        size = len(describing) + 1
        nouns = {counted.noun, counted.noun.removesuffix("n") if counted.dative else counted.noun}
        if counted.noun == "stücke":  # `50 Stück`: no plural after a number
            nouns.add("stück")
        if counted.dative:  # `aus wie vielen kleinen Würfeln`: `3 kleine Würfel`
            describing = tuple(
                word.removesuffix("n") if word.endswith("en") and given == word[:-1] else word
                for word, given in zip(describing, rest, strict=False)
            )
        if (
            len(rest) >= size
            and any(
                _same_words(rest[:size], (*describing, noun), singular=singular) for noun in nouns
            )
            and _follows(rest[size:], counted, singular=singular)
        ):
            return True
    # Schülerinnen und Schüler: either form names the same people.
    return (
        counted.needs == 0
        and len(counted.after) >= 2
        and counted.after[0] in _AND
        and rest == [counted.after[1]]
    )


# `42 cm Schnur` to `Wie viele Zentimeter der Schnur`: German needs no article there.
_GENITIVE = frozenset({"der", "des"})


def _follows(rest: list[str], counted: _Counted, *, singular: bool) -> bool:
    if len(rest) == 1:
        if any(noun.startswith(rest[0]) and len(rest[0]) > 3 for noun in counted.material):
            return True
        if counted.unit and counted.after[:1] and counted.after[0] in _GENITIVE:
            return rest == list(counted.after[1:2]) or rest[0] == counted.after[0]
    return counted.needs <= len(rest) <= len(counted.after) and _same_words(
        rest, counted.after, singular=singular
    )


#: More words than any prompt's noun phrase; the start of a longer answer is not split.
_MOST_WORDS_NAMED = 12
# `18°c` and `40%` have no space before their sign once normalized.
_SIGN_UNIT = re.compile(r"(?<=\d)(?=[%°])")
# `chf 1200`, `fr. 12.5`: the currency before the amount.
_CURRENCY_FIRST = re.compile(r"(?:chf|s?fr\.?) ?(-?\d+(?:\.\d+)?)")
# What parts the values of a normalized list; a comma left in it is no decimal comma.
_LIST_SEPARATOR = re.compile(r"(;|, ?)")


def _without_each_unit(answer: str, units: frozenset[str]) -> str | None:
    """A list without the asked unit after each of its values (`40 grad;130 grad`)."""
    parts = _LIST_SEPARATOR.split(answer)
    if len(parts) < 3:
        return None
    for index in range(0, len(parts), 2):
        amount = _CURRENCY_FIRST.fullmatch(parts[index]) if "chf" in units else None
        if amount is not None:
            parts[index] = amount.group(1)
            continue
        words = _SIGN_UNIT.sub(" ", parts[index]).split()
        if len(words) < 2 or _unit_of(words[1:], len(words) - 1) not in units:
            return None
        parts[index] = words[0]
    return "".join(parts)


# `3 Bälle übrig`, `3 balls left over`.
_LEFT_OVER = re.compile(
    r" (?:bleiben |bleibt )?(?:übrig|left over|left|restante?s?|qui restent|rimanenti|rimast[aei]"
    r"|che avanzano)$"
)


def _without_each_noun(answer: str, several: tuple[_Counted, ...]) -> str | None:
    """A list without the noun after its values, each the one asked for at its place
    (`4 säcke;3 bälle`)."""
    parts = _LIST_SEPARATOR.split(answer)
    if len(several) < 2 or len(parts) != 2 * len(several) - 1:
        return None
    for index, counted in enumerate(several):
        words = _LEFT_OVER.sub("", parts[2 * index]).split()
        if not words or len(words) > 1 and not _names_counted(
            words[1:], counted, singular=_SINGULAR_NUMBER.fullmatch(words[0]) is not None
        ):
            return None
        parts[2 * index] = words[0]
    return "".join(parts)


def _without_what_is_asked(answer: str, asked: _Asked) -> Iterator[str]:
    """The answer without the noun or unit it names, if it is the one asked for."""
    units = asked.units
    if asked.counted is not None and asked.counted.unit is not None:
        units |= {asked.counted.unit}
    amount = _CURRENCY_FIRST.fullmatch(answer) if "chf" in units else None
    if amount is not None:
        yield amount.group(1)
    if (values := _without_each_unit(answer, units)) is not None:
        yield values
    if (values := _without_each_noun(answer, asked.several)) is not None:
        yield values
    words = _SIGN_UNIT.sub(" ", answer).split()
    for size in range(max(1, len(words) - _MOST_WORDS_NAMED), len(words)):
        bare, rest = " ".join(words[:size]), words[size:]
        if asked.units and _unit_of(rest, len(rest)) in asked.units:
            yield bare
        elif asked.counted is not None and _names_counted(
            rest, asked.counted, singular=_SINGULAR_NUMBER.fullmatch(bare) is not None
        ):
            yield bare


_NAMED = re.compile(r"([^=]+)=([^=;]+)")
_ANGLE_WORD = re.compile(r"^(?:der |the |l')?(?:winkel|angle|angolo|∡|<) ?")


def _without_name(answer: str, asked: _Asked) -> str | None:
    match = _NAMED.fullmatch(answer)
    if match is None:
        return None
    name = _ANGLE_WORD.sub("∠", match.group(1).strip()).replace(" ", "").strip("|")
    return match.group(2).strip() if name in asked.names else None


# A number in scientific notation or a power of ten, and at most its unit (`5·10^3 m2`).
_SCIENTIFIC_ANSWER = re.compile(
    r"(?:(-?\d+(?:\.\d+)?)·)?10\^(-?\d{1,3})(?![\d.^])([^\d]*(?:[23](?!\d)[^\d]*)?)"
)


def _written_out(answer: str, asked: _Asked) -> str | None:
    """`5·10^3` as `5000`, unless the prompt shows that very value as a power of ten."""
    match = _SCIENTIFIC_ANSWER.fullmatch(answer)
    if match is None:
        return None
    value = _scientific(match.group(1) or "1", match.group(2))
    if value is None or value in asked.powers or (match.group(1) is None and value == 1):
        return None
    return f"{value:f}{match.group(3)}"


# A unit written in a drawing: `>16 m<`.
_FIGURE_UNIT = re.compile(r"\d\s*(?:[mcdk]?m)[23²³]?(?![^\W\d_])")


def _without_nameless_length(asked: _Asked, figure: object) -> _Asked:
    """What is asked, without `LE` where the exercise's figure has a unit or cannot be read."""
    nameless = {_LENGTH_UNIT, _AREA_UNIT, _VOLUME_UNIT}
    if nameless.isdisjoint(asked.units) or not figure:
        return asked
    if isinstance(figure, str) and "<svg" in figure and not _FIGURE_UNIT.search(figure):
        return asked
    return replace(asked, units=asked.units - nameless)


def _with_symbol(answer: str) -> str | None:
    """A number with its unit written out, with the symbol (`21 kilometer pro stunde` as
    `21 km/h`): the unit is the same one, so it counts where the author lists it."""
    words = _SIGN_UNIT.sub(" ", answer).split()
    if not 2 <= len(words) <= _MAX_UNIT_WORDS + 1 or not words[0][-1].isdigit():
        return None
    unit = _UNIT_BY_WRITING.get(_plain(" ".join(words[1:])))
    return None if unit is None else f"{words[0]}{'' if unit in {'%', '°', '°c'} else ' '}{unit}"


# The units a pupil meets with `m` for a thousandth and `M` for a million. A capital in
# `15 CM` or `3 ML` says nothing else, so those stay.
_WITH_PREFIX = r"([mM])(?i:Hz|eV|Wh|Pa|Ohm|[AVWJNCTFΩ])(?![^\W_])"
_PREFIX_IN_TEXT = re.compile(rf"(?<![^\W_]){_WITH_PREFIX}")
_PREFIX_IN_ANSWER = re.compile(rf"\d\s*{_WITH_PREFIX}")


def another_prefix(submitted: str, texts: Iterable[str]) -> bool:
    """Whether an answer, as typed, has a unit in millions where the exercise has it in
    thousandths (`3 MA` for 3 mA), or the other way round."""
    given = set(_PREFIX_IN_ANSWER.findall(submitted))
    if not given:
        return False
    shown = {prefix for text in texts for prefix in _PREFIX_IN_TEXT.findall(text)}
    return not given <= shown and ("M" in given or bool(shown))


# A capital that makes another unit of the asked one: newton metres, megametres, petafarads.
# `100 PM` is no unit but a phone's capitals.
_OTHER_UNITS = {"Nm": "nm", "Mm": "mm", "Pm": "pm", "PF": "pF", "PC": "pC"}
_OTHER_UNIT = re.compile(rf"\d\s*({'|'.join(_OTHER_UNITS)})(?![^\W_])")


def another_unit(submitted: str, texts: Iterable[str]) -> bool:
    """Whether an answer in physics, as typed, has another real unit than the exercise by its
    capitals alone (`200 Nm` for 200 nm)."""
    given = set(_OTHER_UNIT.findall(submitted))
    shown = " ".join(texts)
    return any(
        re.search(rf"(?<![^\W\d_]){_OTHER_UNITS[unit]}(?![^\W_])", shown)
        and not re.search(rf"(?<![^\W\d_]){unit}(?![^\W_])", shown)
        for unit in given
    )


def takes_degrees(prompt: str) -> bool:
    """Whether a value a prompt asks for may be written in degrees: not where it counts
    things or asks for a length or for another unit."""
    asked = _read(prompt)
    if asked.counted is not None:
        return asked.counted.unit in {"°", "°c"}
    if asked.units:
        return not asked.units.isdisjoint({"°", "°c"})
    return _ASKS_LENGTH.search(prompt) is None


def asked_units(prompt: str) -> frozenset[str]:
    """The unit a prompt wants its answer in; empty where it names none or several."""
    asked = _read(prompt)
    if asked.counted is not None and asked.counted.unit is not None:
        return frozenset({asked.counted.unit})
    return asked.units


def counted_noun(prompt: str, noun: str) -> tuple[str, ...] | None:
    """The describing words of the noun a prompt counts, if it is this one (`small` for
    `How many small cubes`)."""
    asked = _read(prompt)
    if not asked.counts or asked.counted is None or asked.counted.noun != noun:
        return None
    return asked.counted.before


def counts_things(prompt: str) -> bool:
    """Whether a prompt asks for a number of things (`Wie viele Kommas fehlen?`)."""
    return _read(prompt).counts


def readings(answer: str, prompts: Iterable[str], figure: object = None) -> list[str]:
    """A normalized answer without what the prompts ask for, in every way that applies.

    `prompts` are the same question in the languages the exercise has it in. The
    answer itself is not among the readings; an answer that names nothing asked for
    has none. `figure` is the exercise's drawing, which may show the unit of a length
    the prompts name none for.
    """
    found: dict[str, None] = {}
    if (symbol := _with_symbol(answer)) is not None:
        found[symbol] = None
    asks = [_read(prompt) for prompt in dict.fromkeys(prompts)] or [_read("")]
    powers = frozenset(power for asked in asks for power in asked.powers)
    for asked in asks:
        asked = _without_nameless_length(asked, figure)
        forms = [answer]
        if (value := _without_name(answer, asked)) is not None:
            forms.append(value)
        shown = replace(asked, powers=powers)
        forms += [out for form in forms if (out := _written_out(form, shown)) is not None]
        forms += [bare for form in forms for bare in _without_what_is_asked(form, asked)]
        found.update(dict.fromkeys(forms))
    found.pop(answer, None)
    return list(found)

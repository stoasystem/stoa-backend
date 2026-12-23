"""Whether the name an answer gives its value is the one asked for (stoa-backend#772).

`x = 12` says more than `12`: it is wrong where the prompt asks for `$a+b$` and `x` is
something else in it. Read here, from the German prompt every exercise is stored with:

- **what the question asks for**, a formula (`Wie gross ist $f'(1)$?`, `Berechne
  $a+b$`) or a quantity with a usual letter (`der Radius`: `r`);
- **the letters the prompt uses** and the values it gives (`$a_6=23$`).

`allows` refuses a letter that names something else: another letter where one is asked for
(`y = 12` for `$x$`), a letter of the prompt where an expression is (`p = 4` for `$2p$`),
the usual letter of a related quantity (`d` for a radius, `x` for a greatest value), and
one the prompt gives a value. Where the question names nothing, its unit may tell the
quantity (`in A`: a current, `I`); a letter the prompt uses is then something else, and any
other goes. A name the author lists always counts.

`readings` takes the name off that is asked for: `a+b=4`, `f'(1)=11`, `P(X=1)=3/4`,
`Radius = 8`, `x ist 27`, `x vaut 27`, `12 = x`. Other whole sentences are not read: there
is no end to them, and a wrong one cannot be told from a right one.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from functools import lru_cache
import re
import unicodedata

from stoa.services import asked_form

_GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε",
    "varphi": "φ", "phi": "φ", "theta": "θ", "sigma": "σ", "mu": "μ", "lambda": "λ",
    "omega": "ω", "rho": "ρ", "pi": "π", "eta": "η", "tau": "τ",
}
_USUAL_ANGLES = {"a": "α", "b": "β", "c": "γ", "d": "δ"}
_LATEX_WORDS = {"angle": "∠", "cdot": "", "times": "", "circ": "°", "prime": "'", "Delta": "△",
                "cup": "∪", "cap": "∩"}
_LATEX_DROPPED = re.compile(
    r"\\(?:left|right|overline|mathrm|text|operatorname|vec|displaystyle|quad|[,;!: ])"
)
_SUPERSCRIPTS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
_SUPERSCRIPT = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+")


def _canonical(formula: str) -> str:
    """A formula or a name, however typed, in one writing; empty if it cannot be read."""
    text = _LATEX_DROPPED.sub("", formula.replace("\\{", "").replace("\\}", ""))
    text = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"\1/\2", text)
    text = re.sub(
        r"\\([A-Za-z]+)",
        lambda match: _LATEX_WORDS.get(
            match.group(1),
            _GREEK.get(
                match.group(1),
                match.group(1) if match.group(1) in {"sin", "cos", "tan", "log", "ln"} else "\\",
            ),
        ),
        text,
    )
    if "\\" in text:
        return ""
    text = _SUPERSCRIPT.sub(lambda match: "^" + match.group(0).translate(_SUPERSCRIPTS), text)
    text = unicodedata.normalize("NFKC", text).lower().replace("ß", "ss")
    text = text.translate(str.maketrans({"−": "-", "–": "-", "’": "'", "′": "'", ",": ".", ";": "."}))
    text = re.sub(r"[\s{}_·*×$]", "", text).replace("^°", "°").replace("△", "δ")
    text = re.sub(r"\b(sin|cos|tan)\(([^()]+)\)", r"\1\2", text)
    if text.startswith("|") and text.endswith("|") and text.count("|") == 2:
        text = text.strip("|")
    # `omega = 20`, as a keyboard has no `ω`.
    return _GREEK.get(text, text)


@dataclass(frozen=True)
class _Quantity:
    """A quantity a prompt asks for in words."""

    asked: re.Pattern[str]
    #: What an answer may call it, canonical.
    names: frozenset[str]
    #: Usual letters of a related quantity it is mixed up with.
    others: frozenset[str] = frozenset()
    #: Whether no other letter goes but an unknown: each has a meaning of its own beside it.
    strict: bool = False


def _quantity(asked: str, names: str, others: str = "", *, strict: bool = False) -> _Quantity:
    return _Quantity(
        re.compile(asked, re.IGNORECASE),
        frozenset(names.split()),
        frozenset(others.split()),
        strict,
    )


_GREATEST = _quantity(
    r"maximum|minimum|funktionswert|extremwert|maximalwert|minimalwert"
    r"|(?:grösste|kleinste|maximale|minimale)[nr]? (?:funktions)?wert",
    "y f f(x) max min maximum minimum massimo minimo", "x",
)
# By the noun asked for. The first that fits counts.
_QUANTITIES = (
    _quantity(r"\w*radius", "r radius rayon raggio", "d u"),
    _quantity(r"\w*durchmesser", "d durchmesser diameter diamètre diametro", "r u"),
    _quantity(r"stichprobenumfang", "n"),
    _quantity(r"\w*umfang", "u p c l umfang perimeter circumference périmètre perimetro", "r d a"),
    _quantity(
        r"steigung|ableitung|änderungsrate",
        "m k a steigung slope gradient pente pendenza", "x y b q",
    ),
    _quantity(r"\w*beschleunigung", "g a", "t v s l"),
    _quantity(r"diskriminante", "d δ discriminant b^2-4ac diskriminante discriminante", "x"),
    _quantity(
        r"\w*varianz",
        "v var var(x) v(x) s^2 σ^2 s2 σ2 varianz variance varianza", "s σ",
    ),
    _quantity(r"\w*standardabweichung", "s σ sd σ(x)", "v"),
    _quantity(r"realteil", "re re(z) a x realteil realpart partieréelle partereale", "b y"),
    _quantity(r"imaginärteil", "im im(z) b y imaginärteil", "a x"),
    _GREATEST,
    _quantity(
        r"\w*fläche|\w*flächeninhalt",
        "a f s o m g fläche flächeninhalt area aire surface superficie", strict=True,
    ),
    _quantity(r"\w*volumen|rauminhalt", "v volumen volume", strict=True),
    _quantity(r"\w*arbeit", "w a l arbeit work travail lavoro", strict=True),
    _quantity(
        r"\w*energie",
        "e w q u δe ek ep ekin epot eges em energie energy énergie energia", strict=True,
    ),
    _quantity(r"\w*leistung", "p leistung power puissance potenza", strict=True),
    _quantity(r"\w*spannung", "u v e uh uq u0 ueff uind spannung voltage tension tensione", strict=True),
    _quantity(r"\w*(?:stromstärke|strom)", "i ieff strom current courant corrente", strict=True),
    _quantity(
        r"(?:\w*[^f]|)widerstand", "r z ri widerstand resistance résistance resistenza", strict=True
    ),
    _quantity(r"\w*frequenz", "f ν n frequenz frequency fréquence frequenza", strict=True),
    _quantity(r"\w*(?:periode|periodendauer|umlaufzeit)", "t", strict=True),
    _quantity(r"winkelgeschwindigkeit", "ω", strict=True),
    _quantity(
        r"\w*geschwindigkeit",
        "v c u δv geschwindigkeit speed velocity vitesse velocità", strict=True,
    ),
    _quantity(r"\w*summe", "s σ summe sum somme somma", "x y"),
    _quantity(r"\w*wahrscheinlichkeit", "p w", strict=True),
    _quantity(r"erwartungswert", "e μ e(x) erwartungswert expectedvalue", "x n p"),
    _quantity(r"\w*zahl", "zahl gesuchtezahl number nombre numero"),
)

# `Wie viele Schnittpunkte`: a number is no probability, perimeter or volume.
_COUNT = _Quantity(re.compile(""), frozenset({"n"}), frozenset("p u v".split()))
# What the unit an answer is wanted in tells, where the question names no quantity.
_BY_UNIT = {
    unit: _Quantity(re.compile(""), frozenset(names.split()), strict=True)
    for units, names in (
        ("mm2 cm2 dm2 m2 km2 ha", "a f s o m g area"),
        ("mm3 cm3 dm3 m3 km3", "v"),
        ("j kj ev kwh", "e w q a l u δe δu δq ek ep ekin epot em"),
        ("w kw", "p"),
        ("v", "u v e uh uq u0 ueff uind"),
        ("a", "i ieff"),
        ("ω", "r z ri"),
        ("hz", "f ν n"),
        ("m/s km/h", "v c u δv"),
        ("m/s2", "a g"),
        ("mg g kg t", "m"),
        ("s min h d", "t δt"),
        ("n kn", "f"),
        ("pa", "p"),
        ("ml cl dl l hl", "v"),
        ("°c", "t θ δt δθ"),
    )
    for unit in units.split()
}
# The names of one kind of force or energy, only where the question asks for that kind.
_FORCES = tuple(
    (re.compile(asked, re.IGNORECASE), frozenset(names.split()))
    for asked, names in (
        (r"^(?!.*komponente).*(?:gewicht|gravitation|schwerkraft)", "g fg"),
        (r"normalkraft|druckkraft|\bdrückt\b|\bwaage\b|\bauf (?:die|den) (?:fahr)?(?:bahn|boden|tisch)\b",
         "n fn"),
        (r"reibung|widerstand|bremsend", "r fr fw fd ff fres"),
        (r"resultierend|rückstell", "r fr fres"),
        (r"zugkraft|\w*seil(?:s|es)?\b|schnur", "t fs ft fz fseil fzug"),
        (r"lorentz|leiter|draht", "fl"),
        (r"auftrieb", "fa fb"),
        (r"zentripetal", "fz fc fr"),
    )
)
_KINETIC = frozenset({"ek", "ekin"})
_POTENTIAL = frozenset({"ep", "epot"})
_FORMULA = r"\$([^$]+)\$"
_ASKS = (
    r"(?:berechne|bestimme|ermittle|was ist|wie (?:gross|lang|hoch|breit|weit|viel) (?:ist|sind|muss)"
    r"|wie viele? \S+ (?:misst|ist|hat|beträgt)|welche[nr]? (?:wert|zahl) (?:hat|muss|ist)"
    r"|(?:für|bei) welche[nms]?(?: wert von)?|wie lautet|wie heisst|welches ist)"
    r"(?: dann| also| nun| jetzt| daraus)?"
)
# A formula named directly: `Berechne $a+b$`, `die Länge der Sehne $AB$`, `den Wert von $x$`.
_ASKS_FORMULA = re.compile(
    rf"\b{_ASKS}\s+(?:(?:der|die|das|den)\s+)?"
    rf"(?:(?:wert|länge|grösse|mass)(?: des terms| des ausdrucks| der \w+| von| des)?\s+"
    rf"|(?:differenz|summe|produkt|quotient|term|strecke|seite|sehne|winkel|\w*winkel|variable|zahl|parameter|kante|höhe)\s+)?{_FORMULA}",
    re.IGNORECASE,
)
# `Löse: x + 15 = 42. Was ist x?`: the letter without a formula.
_ASKS_LETTER = re.compile(rf"\b{_ASKS}\s+([a-z])(?=\s*[?.]|\s+(?:für|bei)\b)", re.IGNORECASE)
# `Wie gross kann $t$ höchstens sein?`, `der kleinste mögliche Wert von $p$`.
_ASKS_LIMIT = re.compile(
    rf"\b(?:wie (?:gross|hoch|lang) (?:kann|darf|muss|wird)|welche werte? (?:kann|darf|hat)"
    rf"|wie viele \S+ muss|welche[rs]? (?:\w+ )?(?:wert von )?|ab welcher stelle"
    rf"|möglichen? werte? von|(?:für )?welche zahl (?:steht|stellt)|gib den wert von|welcher wert von)\s*{_FORMULA}(?!\s*-)",
    re.IGNORECASE,
)
_ASKS_ROOT = re.compile(r"(?<!summe der )(?<!anzahl der )(?<!eine )\b(?:nullstellen?|lösung(?:en)?) (?:von|der)\b", re.I)
_ABOUT_ROOTS = re.compile(r"\b(?:summe|produkt|anzahl|wie viele|differenz|ist \S+ eine)\b", re.IGNORECASE)
_ASKS_EXTREME = re.compile(r"\b(?:grösste|kleinste)n wert nimmt\b", re.IGNORECASE)
_ASKS_QUARTILE = re.compile(r"(?<!und )\bdas (erste|zweite|dritte) quartil\b(?!.*\bquartil)", re.I)
# The value of a relation the prompt writes `$y=20+3t$`.
_ASKS_MODEL = re.compile(r"\bwert\b|temperatur|auslenkung|vorhersage", re.IGNORECASE)
_MODEL = re.compile(r"([^\W\d_])=(?=.*[^\W\d_])(?!.*=)")
_PLAIN_GIVES = re.compile(r"(?<![\w$])(?<!\d )([^\W\d_]\d?) ?= ?-?\d")
# Two or more names asked for in one go: `Bestimme $a$ und $b$`, `$x$- und $y$-Koordinate`.
_ONE = r"\$([A-Za-z])\$"
_ASKS_LIST = re.compile(
    rf"{_ONE}(?:-\w+)?(?:,\s*{_ONE})*,?\s*(?:und|;|,)\s*(?:die\s+)?{_ONE}(?!\s+[-+]|\s*[·:/=])"
)
_ASKS_TERM = re.compile(r"\bdas (\d+)\.Glied\b(?! und)")
_ASKS_SUM = re.compile(r"\bdie Summe der ersten (\d+) Glieder")
_ONLY_THE_VALUE = re.compile(rf"\bnur (?:den )?wert von {_FORMULA}", re.IGNORECASE)
_SOLVES = re.compile(rf"\blöse\b[^$?]*{_FORMULA}(?: nach {_FORMULA} auf)?", re.IGNORECASE)
_ASKS_NOUN = re.compile(
    rf"\b(?i:{_ASKS})\s+(?:der|die|das|den|ihr\w*|sein\w*)\s+"
    r"((?:[a-zäöü]+\s+){0,2}(?:[A-ZÄÖÜ]\w+-)?[A-ZÄÖÜ]\w+)"
    rf"(?:(\s+(?:des|der|von)\b[^$?.]{{0,40}}?)?\s+{_FORMULA})?"
)
_ASKS_COORDINATE = re.compile(r"\$([A-Za-z])\$-(Koordinate|Wert|Achsenabschnitt)\w*")
_INTERCEPT = frozenset("b q c n t".split())
_JOINED = re.compile(r"\s*(?:und|,|sowie)\s*\$|\s*[-+·:/]")
_VARIABLE = re.compile(r"(?<![^\W\d_])([^\W\d_](?:\d+)?)(?![^\W\d_]|\d)")
_GIVES = re.compile(r"(?<![^\W\d_)])([^\W\d_]\d*)=-?\d+(?:\.\d+)?(?:/\d+)?(?![\w^(+*/·√-])")
_SENTENCE = re.compile(r"(?<=[.?!:])\s+(?=[A-ZÄÖÜ($«])")


@dataclass(frozen=True)
class _Named:
    """The names in one prompt."""

    #: What is asked for, canonical; empty where the prompt gives it no name.
    asked: frozenset[str]
    quantity: _Quantity | None
    #: Every letter in the prompt's formulas, and those it gives a value.
    letters: frozenset[str]
    given: frozenset[str]
    #: The latter with their capitals: `$a = 3$` gives no `A`.
    given_as_written: frozenset[str]
    #: The formulas of each sentence in their order, for a list of values.
    orders: tuple[tuple[str, ...], ...]
    #: The names of the values asked for together, in their order; empty for one value.
    listed: tuple[str, ...]
    #: Other names of what is asked for: `y` for the `$m$` of a point `$(2, m)$`.
    also: frozenset[str]
    #: Names of something else, though the prompt does not use them.
    never: frozenset[str]
    #: The index a quantity has where the question gives one: `durch $R_{3}$`.
    index: str
    #: Whether both coordinates of one point are asked for.
    coordinates: bool
    #: Each point of the prompt with the coordinates it gives it, if any.
    points: tuple[tuple[str, str], ...]


def _spellings(formula: str) -> frozenset[str]:
    """How an answer may write a formula that is asked for."""
    left, equals, right = formula.partition("=")
    if equals and "(" not in left:
        # `$y=x^2+1$`, `$k = ?$`: the name before the sign.
        formula = left
        if re.fullmatch(r"\d+", left):
            return frozenset()
    name = _canonical(formula)
    if not name:
        return frozenset()
    names = {name}
    if name.startswith("p("):
        names.add("p")
    if re.fullmatch(r"\s*[A-Za-z]_[A-Za-z]\w*\s*", re.sub(r"\\(?:text|mathrm)|[{}]", "", formula)):
        names.add(name[0])  # `$R_{G}$`: its index may be left out
    segment = re.fullmatch(r"([a-z]'*)([a-z]'*)", name)
    if segment is not None and re.search(r"[A-Z]'*\s*[A-Z]", formula):
        names.add(segment.group(2) + segment.group(1))
    if name.startswith("∠"):
        names.add(f"∠{name[:0:-1]}")
        if not name[1:].isdigit():
            names |= {name[1:], name[:0:-1]}
        if name[1:] in _USUAL_ANGLES:
            names.add(_USUAL_ANGLES[name[1:]])
    return frozenset(names)


@lru_cache(maxsize=4096)
def _read(prompt: str) -> _Named:
    text = re.sub(r"(\d)\. (?=Glied)", r"\1.", unicodedata.normalize("NFC", prompt))
    text = re.sub(r"(?<!_)(?<!_\{)\\(?:text|mathrm)\{[^{}]*\}", " ", text)  # units
    formulas = [_canonical(match) for match in re.findall(_FORMULA, text)]
    letters = {letter for formula in formulas for letter in _VARIABLE.findall(formula)}
    # `2p`, `ab`, `3x`: letters written together with a number or each other.
    letters |= {
        letter
        for formula in formulas
        for run in re.findall(r"(?<![^\W\d_])[^\W\d_]{1,2}(?![^\W\d_])", formula)
        for letter in run
        if not re.search(r"[A-Z]{2}", prompt) or len(run) == 1
    }
    # A formula that cannot be read has letters all the same.
    letters |= {
        letter.lower()
        for formula in re.findall(_FORMULA, text)
        if not _canonical(formula)
        for letter in re.findall(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])", re.sub(r"\\[A-Za-z]+", " ", formula))
    }
    given = {name for formula in formulas for name in _GIVES.findall(formula)}
    plain = _PLAIN_GIVES.findall(re.sub(_FORMULA, "$", text))
    given |= {name.lower() for name in plain}
    given_as_written = {
        name
        for formula in re.findall(_FORMULA, text)
        for name in _GIVES.findall(re.sub(r"[\s{}_]", "", formula))
    } | set(plain)
    asked: frozenset[str] = frozenset()
    quantity: _Quantity | None = None
    sentences = _SENTENCE.split(text)
    questions = [index for index, sentence in enumerate(sentences) if "?" in sentence]
    asking = " ".join(sentences[questions[-1] :]) if questions else text
    only = list(_ONLY_THE_VALUE.finditer(text))
    direct = [
        match
        for match in _ASKS_FORMULA.finditer(asking)
        if not _JOINED.match(asking, match.end())
        # `Wie weit ist $A$ von ...`; `Berechne $i$; ... nimm den Wert`: something else.
        and not re.match(r"wie (?:weit|hoch|breit)", match.group(0), re.IGNORECASE)
        and not re.search(r"\bnimm\b", asking[match.end() :])
        # `Wie viele Elemente hat $A$`: a number of them, not `A`.
        and not (
            re.match(r"wie viele? \S+ hat", match.group(0), re.IGNORECASE)
            and asked_form.counts_things(prompt)
        )
    ]
    limit = _ASKS_LIMIT.search(asking)
    solves = _SOLVES.search(text)
    noun = next(reversed(list(_ASKS_NOUN.finditer(asking))), None)
    if (
        noun is not None
        and re.match(r"wie viele? \S+ hat", noun.group(0), re.IGNORECASE)
        and asked_form.counts_things(prompt)
    ):
        noun = None  # `Wie viele Ecken hat seine Grundfläche`: a number, no area.
    if only:
        asked = _spellings(only[-1].group(1))
    elif direct:
        asked = _spellings(direct[-1].group(1))
    elif limit is not None:
        asked = _spellings(limit.group(1))
    elif (letter := _ASKS_LETTER.search(asking)) is not None:
        asked = frozenset({letter.group(1).lower()})
    elif (term := _ASKS_TERM.search(asking)) is not None:
        asked = frozenset({"a", f"a{term.group(1)}"})
    elif (total := _ASKS_SUM.search(asking)) is not None:
        asked = frozenset({"s", f"s{total.group(1)}"})
    elif solves is not None:
        equation = _canonical(solves.group(1))
        unknown = set(_VARIABLE.findall(equation)) | set(re.findall(r"\d([^\W\d_])", equation))
        if solves.group(2):
            asked = _spellings(solves.group(2))
        elif len(unknown) == 1 and unknown <= letters:
            asked = frozenset(unknown)
    elif (coordinate := _ASKS_COORDINATE.search(asking)) is not None:
        asked = frozenset({coordinate.group(1).lower()})
        if coordinate.group(2) == "Achsenabschnitt":
            asked |= _INTERCEPT
    elif (quartile := _ASKS_QUARTILE.search(asking)) is not None:
        number = ("erste", "zweite", "dritte").index(quartile.group(1).lower()) + 1
        asked = frozenset({f"q{number}"} | ({"m", "median"} if number == 2 else set()))
    elif _ASKS_EXTREME.search(asking) is not None:
        quantity = _GREATEST
    elif noun is not None:
        quantity = next(
            (
                found
                for found in _QUANTITIES
                if re.fullmatch(
                    rf"(?:[a-zäöü]+\s+)*(?:\w+-)?(?:{found.asked.pattern})", noun.group(1), re.I
                )
            ),
            None,
        )
        if quantity is not None and noun.group(3):
            own = _spellings(noun.group(3))
            if quantity is _GREATEST and own and not own & quantity.names:
                asked, quantity = own, None
            elif not noun.group(2) and own and "zahl" in quantity.names:
                asked, quantity = own | quantity.names, None
            elif not noun.group(2) and len(min(own, key=len, default="  ")) == 1:
                quantity = replace(
                    quantity, names=quantity.names | own, others=quantity.others - own
                )
        if quantity is None and not asked and noun.group(3) and not noun.group(2):
            asked = _spellings(noun.group(3))  # `die Kraft $F$`
        if quantity is not None and "steigung" in quantity.names:
            quantity = _slope(quantity, formulas, _spellings(noun.group(3) or ""))
    units = asked_form.asked_units(prompt) if not asked and quantity is None else frozenset()
    if not asked and quantity is None and not direct:
        models = {match.group(1) for formula in formulas for match in _MODEL.finditer(formula)
                  if match.start() == 0}
        if _ASKS_ROOT.search(asking) is not None and not _ABOUT_ROOTS.search(asking):
            asked = frozenset(letters & {"x", "t", "z"})
        elif _ASKS_MODEL.search(re.sub(r"\([^)]*\)", "", asking)) is not None and len(models) == 1:
            asked = frozenset(models)
        else:
            quantity = next((_BY_UNIT[unit] for unit in units if unit in _BY_UNIT), None)
    if not asked and quantity is None and not units:
        if re.search(r"\bwie vielen?\b", asking, re.IGNORECASE) is not None:
            quantity = _COUNT
    question = sentences[questions[-1]] if questions else next(
        (sentence for sentence in reversed(sentences) if not sentence.startswith("(")), text
    )
    listed = _listed(asking)
    also, never = _sides(text, asked)
    also |= (_in_point(text, asked) | (_in_sequence(text, asked) - letters)) - given
    orders = tuple(
        tuple(dict.fromkeys(_canonical(match) for match in re.findall(_FORMULA, sentence)))
        for sentence in sentences
    )
    return _Named(
        asked,
        _of_its_kind(quantity, question) if quantity is not None else None,
        frozenset(letters), frozenset(given), frozenset(given_as_written),
        orders, listed, also, never, _index(question),
        _asks_coordinates(text, listed) and given.isdisjoint({"x", "y"}), _points(text),
    )


def _of_its_kind(quantity: _Quantity, question: str) -> _Quantity:
    """The names of the force or the energy a question asks for, without those of another."""
    names = quantity.names
    if names == frozenset({"f"}) and quantity.strict:
        names = names.union(*(more for asked, more in _FORCES if asked.search(question)))
    elif "ekin" in names:
        if re.search(r"potentiell|lageenergie|höhenenergie", question, re.IGNORECASE):
            names -= _KINETIC
        if re.search(r"kinetisch|bewegungsenergie", question, re.IGNORECASE):
            names -= _POTENTIAL
    return quantity if names == quantity.names else replace(quantity, names=names)


def _index(question: str) -> str:
    """The one index in a question: 3 for `der Strom durch $R_{3}$`, 2 for the secondary."""
    found = set(re.findall(r"\$[^$]*?[A-Za-z]_\{?(\d)\}?[^$]*\$", question))
    if not found:
        found = {digit for word, digit in (("primär", "1"), ("sekundär", "2"))
                 if word in question.lower()}
    return found.pop() if len(found) == 1 else ""


def _sides(text: str, asked: frozenset[str]) -> tuple[frozenset[str], frozenset[str]]:
    """The letter of the side `$AC$` of a triangle `$ABC$`, and those of its other sides."""
    triangles = set(re.findall(r"(?:dreiecks?\s+\$|\\triangle\s*)([A-Z]{3})(?![A-Z'])", text, re.I))
    corners = {frozenset(name) for name in triangles if name.isupper()}
    if len(corners) != 1 or not asked:
        return frozenset(), frozenset()
    letters = {letter.lower() for letter in next(iter(corners))}
    ends = set(min(asked, key=len))
    if len(ends) != 2 or not ends < letters or len(asked) != 2:
        return frozenset(), frozenset()
    small = {
        letter
        for formula in re.findall(_FORMULA, text)
        for letter in re.findall(r"(?<![A-Za-z\\])[a-z](?![A-Za-z])", formula)
    }
    side = letters - ends
    return frozenset(side - small), frozenset(ends)


# `$(2, m)$`, `$P(a, b)$`: a point by its coordinates.
_PAIR = re.compile(r"\(\s*([^(),;|$]+?)\s*[,;|]\s*([^(),;|$]+?)\s*\)")


def _in_point(text: str, asked: frozenset[str]) -> frozenset[str]:
    """`y` where the letter asked for is the second coordinate of a point, `x` for the first."""
    if len(asked) != 1 or not re.search(r"\bpunkt", text, re.I) or "ntervall" in text:
        return frozenset()
    letter = next(iter(asked))
    places = {
        "xy"[index]
        for pair in _PAIR.findall(text)
        for index, value in enumerate(pair)
        if value.lower() == letter
    }
    return frozenset(places) if len(places) == 1 else frozenset()


def _in_sequence(text: str, asked: frozenset[str]) -> frozenset[str]:
    """`u3` for the third term of a sequence, as French and English books write it."""
    if not re.search(r"folge\b|\bglied\b", text, re.IGNORECASE):
        return frozenset()
    term = next((name for name in asked if re.fullmatch(r"a\d+", name)), None)
    if term is None:
        return frozenset()
    return frozenset(f"{letter}{term[1:]}" for letter in ("utbx" if "a" in asked else "u"))


def _asks_coordinates(text: str, listed: tuple[str, ...]) -> bool:
    """Whether the two values asked for are the coordinates of one point."""
    if not re.search(
        r"(?<!-)koordinaten|\$x\$-(?:koordinate)?,?\s*(?:und|dann)[^$]*\$y\$-koordinate"
        r"|\$x\$-koordinate[^$]*\$y\$-koordinate",
        text, re.IGNORECASE,
    ):
        return False
    return listed in {(), ("x", "y")} or listed in _PAIR.findall(text)


def _points(text: str) -> tuple[tuple[str, str], ...]:
    """The points a prompt names: `P` with `5.-2`, or with nothing."""
    text = re.sub(r"\bz\. ?B\.", "", text.replace("′", "'"))
    found = dict.fromkeys(re.findall(r"(?<![^\W\d_])(?<!\\)([A-Z]'*)(?![^\W\d_]|')", text), "")
    found |= {
        name: _canonical(f"{x},{y}")
        for name, x, y in re.findall(rf"(?<![A-Za-z\\])([A-Z]'*)\s*{_PAIR.pattern}", text)
        if not re.search(r"[A-Za-z]", x + y)
    }
    # The usual letters of a vertex and of a centre.
    found |= {name: "" for name, word in (("S", "scheitel"), ("M", "mittelpunkt"))
              if name not in found and word in text.lower()}
    # The image of `$P(2|-7)$` is `P'`, whether or not the prompt says so.
    found |= {f"{name}'": "" for name in tuple(found) if f"{name}'" not in found}
    return tuple((name.lower(), place) for name, place in found.items())


def _listed(asking: str) -> tuple[str, ...]:
    """The names asked for together; empty unless the question has one such list."""
    found = {
        tuple(name.lower() for name in re.findall(_ONE, match.group(0)))
        for match in _ASKS_LIST.finditer(re.sub(r"\([^)]*\)", "", asking))
    }
    return found.pop() if len(found) == 1 else ()


def _slope(quantity: _Quantity, formulas: list[str], of: frozenset[str]) -> _Quantity:
    """The derivative of the function a prompt names: `y'(1)` for `$y=f(2x)$`, where
    `f'(1)` is another one."""
    functions = {match.group(1) for formula in formulas
                 for match in re.finditer(r"^([a-z])(?:\(x\))?=", formula)} - {"x"}
    function = next((name[0] for name in of if name[0] in functions), None)
    if function is None:
        function = functions.pop() if len(functions) == 1 else "f"
    at = {value for formula in formulas for value in re.findall(r"^x=(-?[\d./]+)$", formula)}
    # `$y=x^2$` alone may be called `f` as well.
    named = {function} | ({"f"} if not any("f(" in formula for formula in formulas) else set())
    names = {f"{name}'" for name in named} | {f"{name}'({value})" for name in named for value in at
                                              if len(at) == 1}
    return replace(quantity, names=quantity.names | names | {f"d{function}/dx"})


_NAME_AS_WRITTEN = re.compile(r"(?<![\w'])([^\W\d_](?:_?\{?\w+\}?)?)\s*=")


def names_as_written(answer: str) -> frozenset[str]:
    """The names in an answer before it is normalized, with their capitals."""
    return frozenset(re.sub(r"[{}_]", "", name) for name in _NAME_AS_WRITTEN.findall(answer))


def _is_given(name: str, named: _Named, written: frozenset[str]) -> bool:
    """Whether a prompt gives the value of a name; `A` is not the side `a`. A small letter
    is taken for the capital too, as phones type it."""
    forms = {form for form in written if form.lower() == name}
    return name in named.given and (
        not forms or name in forms or not forms.isdisjoint(named.given_as_written)
    )


def _may_be(name: str, named: _Named, written: frozenset[str]) -> bool:
    base = name.rstrip("0123456789") if len(name) > 1 else name
    if name in named.never:
        return False
    if name in named.also:
        return True
    if named.asked:
        # `x1` is one of the solutions `x`; `a3` is not `a2`.
        if name in named.asked or (
            base in named.asked and not any(asked[1:].isdigit() for asked in named.asked)
        ):
            return True
        return not any(
            asked[0].isalpha() and (len(asked) == 1 or asked[1:].isdigit()) for asked in named.asked
        ) and (
            name not in named.letters and base not in named.letters
        )
    if named.quantity is not None:
        if name in named.quantity.names:
            # `Wie viele ganze Zahlen $n$ erfüllen das?`: there `n` is one of them.
            return not _is_given(name, named, written) and not (
                named.quantity is _COUNT and name in named.letters
            )
        if named.quantity.strict and base in named.quantity.names:
            # `$I_{3}$` is the current through `$R_{3}$`, `$I_{1}$` another.
            return not _is_given(name, named, written) and (
                name[len(base):] == named.index if named.index else name not in named.letters
            )
        if named.quantity.strict and name not in {"x", "y", "z"}:
            return False
        return not {name, base} & (named.quantity.others | named.letters | named.given)
    # `α` is the angle at `A`.
    angles = {letter for letter, angle in _USUAL_ANGLES.items() if angle in named.letters}
    return not {name, base} & (named.letters | named.given | angles)


_NAMED_VALUE = re.compile(r"([^\W\d_](?:_?\d+)?)=([^=]+)")
_ANY_NAME = re.compile(r"(?<![\w'])([^\W\d_](?:_?\d+)?)\s*=")


# `P=(5|-2)`.
_POINT = re.compile(r"([^\W\d_]'*) ?= ?\(([^()]*[,;|][^()]*)\)")


def _is_point(answer: re.Match[str], named: _Named) -> bool:
    """Whether an answer names a point of the prompt, and not one it gives another place:
    `$P(2|-7)$` is not its own mirror image."""
    place = _canonical(answer.group(2).replace("|", ","))
    return not named.points or any(
        name == answer.group(1) and at in {"", place} for name, at in named.points
    )


def names_in(answers: Iterable[str]) -> frozenset[frozenset[str]]:
    """The letters each of some normalized answers names its values by; not of an answer
    that names a value by more (`a+b=4`)."""
    found = set()
    for answer in answers:
        items = [_NAMED_VALUE.fullmatch(item.strip()) for item in answer.split(";")]
        if all(items):
            found.add(frozenset(item.group(1).replace("_", "") for item in items if item))
    return frozenset(found)


def allows(
    answer: str,
    prompt: str,
    by_author: frozenset[frozenset[str]] = frozenset(),
    written: frozenset[str] = frozenset(),
) -> bool:
    """Whether every letter an answer names a value by can be what the prompt asks for,
    or is one the author lists. `written` are the names as the pupil typed them."""
    named = _read(prompt)
    if (point := _POINT.fullmatch(answer.lower())) is not None:
        return _is_point(point, named)
    names = [name.replace("_", "") for name in _ANY_NAME.findall(answer.lower())]
    # The other solution may be `x`, `x1` or `x2`, whichever the author lists beside `k`.
    plain = [re.sub(r"^x[12]$", "x", name) for name in names]
    if frozenset(names) in by_author or (
        len(set(plain)) == len(names) > 1
        and frozenset(plain) in {frozenset(re.sub(r"^x[12]$", "x", name) for name in listed)
                                 for listed in by_author}
    ):
        return True
    if named.coordinates and names in (["x", "y"], ["y", "x"]):
        return True
    if len({name.rstrip("0123456789") for name in names}) > 1:
        # `k=2;b=-1`: each value has a name of its own.
        if named.listed:
            return all(name in named.listed for name in names)
        if not named.asked:
            return named.given.isdisjoint(names)
    return all(_may_be(name, named, written) for name in names)


def unnamed(
    answer: str,
    prompt: str,
    by_author: frozenset[frozenset[str]] = frozenset(),
    written: frozenset[str] = frozenset(),
) -> str | None:
    """A normalized answer whose every value has a letter, with the letters left out
    (`x=20;y=30` is `20;30`) and the values in the order the prompt names them; `None`
    for any other answer and for a letter that names something else."""
    items = [_NAMED_VALUE.fullmatch(item) for item in answer.split(";")]
    if not all(items) or not allows(answer, prompt, by_author, written):
        return None
    values = [(item.group(1).replace("_", ""), item.group(2)) for item in items if item]
    names = [name for name, _value in values]
    if len(set(names)) == len(names) > 1:
        order = next(
            (order for order in reversed(_read(prompt).orders) if set(names) <= set(order)), None
        )
        if order is not None:
            values.sort(key=lambda value: order.index(value[0]))
        elif set(names) <= {"x", "y", "z"} or set(names) <= {"q1", "q2", "q3"}:
            # Coordinates and quartiles have an order of their own.
            values.sort()
    return ";".join(value for _name, value in values)


def _in_place(answer: str, named: _Named) -> str | None:
    """A list with a name for some of its values only (`-3;x=-1`), without the names if
    each stands where the prompt asks for it."""
    items = answer.split(";")
    wanted = named.listed
    if len(items) != len(wanted) or len(items) < 2:
        return None
    values = []
    for item, name in zip(items, wanted, strict=True):
        match = _NAMED_VALUE.fullmatch(item)
        if match is None and "=" in item or match is not None and match.group(1) != name:
            return None
        values.append(item if match is None else match.group(2))
    return ";".join(values)


# `Wie viele Elemente hat $A\\cup B$`: the size of a set, written `|A∪B|` or `n(A∪B)`.
_ASKS_SIZE_OF_SET = re.compile(
    rf"\bwie viele (?:elemente|ergebnisse) (?:hat|enthält)(?: die \w+| das \w+)?\s+{_FORMULA}",
    re.IGNORECASE,
)
_SIZE_OF_SET = re.compile(r"(?:\|([^|]+)\||(?:n|card|#)\(([^()]+)\))=(\d+)")
_TRIANGLE = re.compile(r"(?:\\triangle|△|Dreiecks?)\s*\$?\s*([A-Z])([A-Z])([A-Z])(?![A-Z])")
_ANGLE_AT = re.compile(r"∠([a-z])([a-z])([a-z])=(.+)")


def _written_in_full(answer: str, prompt: str, named: _Named) -> str | None:
    """The value of `|A∪B|=7` and of `∠DFE=70°` in the triangle `DEF`, where `$\\angle F$`
    is asked for."""
    size = _SIZE_OF_SET.fullmatch(answer)
    if size is not None:
        asked = [_canonical(name) for name in _ASKS_SIZE_OF_SET.findall(prompt)]
        name = _canonical(size.group(1) or size.group(2))
        return size.group(3) if asked and name == asked[-1] else None
    angle = _ANGLE_AT.fullmatch(answer)
    if angle is not None and f"∠{angle.group(2)}" in named.asked:
        around = [
            {corner.lower() for corner in corners}
            for corners in set(_TRIANGLE.findall(prompt))
            if angle.group(2).upper() in corners
        ]
        if around == [set(angle.groups()[:3])]:
            return angle.group(4)
    return None


_IS = re.compile(
    r" (?:ist gleich|ist|beträgt|misst|heisst|is equal to|is|equals|measures|est égale? à|est"
    r"|vaut|mesure|è uguale a|è|vale|misura) "
)
_ARTICLE = re.compile(r"^(?:(?:der|die|das|the|le|la|il|lo) |l')")


def readings(
    answer: str, prompt: str, written: frozenset[str] = frozenset()
) -> Iterator[str]:
    """The value of a normalized answer that names it the way the prompt does."""
    named = _read(prompt)
    if (point := _POINT.fullmatch(answer)) is not None:
        if _is_point(point, named):
            yield f"({point.group(2)})"
        return
    for value in (_in_place(answer, named), _written_in_full(answer, prompt, named)):
        if value is not None:
            yield value
    names = named.asked | named.also
    if named.quantity is not None and "wahrscheinlichkeit" in named.quantity.asked.pattern:
        # The event has no name in the prompt.
        names = names | ({"p(a)", "p(e)"} if not named.letters else set())
    if named.quantity is not None and ";" not in answer:
        names |= {name for name in named.quantity.names if _may_be(name, named, written)}
    if not names:
        return
    for name, value in (
        answer.rpartition("=")[::2],
        *((answer[: match.start()], answer[match.end() :]) for match in _IS.finditer(answer)),
    ):
        if name and value and _canonical(_ARTICLE.sub("", name.strip())) in names:
            yield value.strip()
    value, equals, name = answer.partition("=")
    if equals and re.match(r"-?\d", value) and _canonical(name) in named.asked:
        yield value


# --- degrees ------------------------------------------------------------------------

_ABOUT_ANGLES = re.compile(
    r"winkel|\bgrad\b|°|\\circ|\\angle|∠|temperatur|dreh|rotation|bogenmass|\brad\b|neigung"
    r"|\\(?:alpha|beta|gamma|delta|varphi|phi|theta)\b|[αβγδφθ]|\\?(?:sin|cos|tan)\b|celsius",
    re.IGNORECASE,
)


_NO_ANGLE = re.compile(
    r"\bwie (?:lang|weit|hoch)\b|\b(?:flächeninhalt|fläche|abstand|quadrat|volumen|amplitude)\b",
    re.IGNORECASE,
)


def may_be_degrees(prompt: str) -> bool:
    """Whether a value a prompt asks for can be an angle or a temperature."""
    named = _read(prompt)
    if named.quantity is not None and "zahl" not in named.quantity.names:
        return False
    if not any("∠" in name for name in named.asked) and any(
        # `$AB$` is a length and `$\\sin 30^{\\circ}$` a ratio; `$x$` may be an angle.
        re.fullmatch(r"[a-z]'*[a-z]'*", name) or re.search(r"sin|cos|tan", name)
        for name in named.asked
    ):
        return False
    question = next(
        (part for part in reversed(_SENTENCE.split(prompt)) if not part.startswith("(")), prompt
    )
    if _NO_ANGLE.search(question) and not re.search(r"\bgrad\b|temperatur|°", question, re.I):
        return False
    return _ABOUT_ANGLES.search(prompt) is not None

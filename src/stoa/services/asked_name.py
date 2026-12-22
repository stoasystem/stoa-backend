"""Whether the name an answer gives its value is the one asked for (stoa-backend#772).

`x = 12` says more than `12`: it is wrong where the prompt asks for `$a+b$` and `x` is
something else in it. Read here, from the German prompt every exercise is stored with:

- **what the question asks for**, a formula (`Wie gross ist $f'(1)$?`, `Berechne
  $a+b$`) or a quantity with a usual letter (`der Radius`: `r`);
- **the letters the prompt uses** and the values it gives (`$a_6=23$`).

`allows` refuses a letter that names something else: another letter where one is asked for
(`y = 12` for `$x$`), a letter of the prompt where an expression is (`p = 4` for `$2p$`),
the usual letter of a related quantity (`d` for a radius, `x` for a greatest value), and
one the prompt gives a value. Where the prompt names nothing, any letter goes.

`readings` takes the name off that is asked for: `a+b=4`, `f'(1)=11`, `P(X=1)=3/4`,
`Radius = 8`, `x ist 27`, `x vaut 27`, `12 = x`. Other whole sentences are not read: there
is no end to them, and a wrong one cannot be told from a right one.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, replace
from functools import lru_cache
import re
import unicodedata

_GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε",
    "varphi": "φ", "phi": "φ", "theta": "θ", "sigma": "σ", "mu": "μ", "lambda": "λ",
    "omega": "ω", "rho": "ρ", "pi": "π", "eta": "η", "tau": "τ",
}
_USUAL_ANGLES = {"a": "α", "b": "β", "c": "γ", "d": "δ"}
_LATEX_WORDS = {"angle": "∠", "cdot": "", "times": "", "circ": "°", "prime": "'", "Delta": "△"}
_LATEX_DROPPED = re.compile(
    r"\\(?:left|right|overline|mathrm|text|operatorname|vec|displaystyle|quad|[,;!: ])"
)
_SUPERSCRIPTS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
_SUPERSCRIPT = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+")


def _canonical(formula: str) -> str:
    """A formula or a name, however typed, in one writing; empty if it cannot be read."""
    text = _LATEX_DROPPED.sub("", formula)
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
    return re.sub(r"[\s{}_·*×$]", "", text).strip("|")


@dataclass(frozen=True)
class _Quantity:
    """A quantity a prompt asks for in words."""

    asked: re.Pattern[str]
    #: What an answer may call it, canonical.
    names: frozenset[str]
    #: Usual letters of a related quantity it is mixed up with.
    others: frozenset[str] = frozenset()


def _quantity(asked: str, names: str, others: str = "") -> _Quantity:
    return _Quantity(
        re.compile(asked, re.IGNORECASE), frozenset(names.split()), frozenset(others.split())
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
    _quantity(r"diskriminante", "d △ δ delta discriminant b^2-4ac diskriminante discriminante", "x"),
    _quantity(
        r"\w*varianz",
        "v var var(x) v(x) s^2 σ^2 varianz variance varianza", "s σ",
    ),
    _quantity(r"\w*standardabweichung", "s σ sd σ(x)", "v"),
    _quantity(r"realteil", "re re(z) a x realteil realpart partieréelle partereale", "b y"),
    _quantity(r"imaginärteil", "im im(z) b y imaginärteil", "a x"),
    _GREATEST,
    _quantity(r"\w*zahl", "zahl gesuchtezahl number nombre numero"),
)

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
_ASKS_LETTER = re.compile(rf"\b{_ASKS}\s+([a-z])\s*[?.]", re.IGNORECASE)
_ASKS_TERM = re.compile(r"\bdas (\d+)\.Glied\b(?! und)")
_ASKS_SUM = re.compile(r"\bdie Summe der ersten (\d+) Glieder")
_ONLY_THE_VALUE = re.compile(rf"\bnur (?:den )?wert von {_FORMULA}", re.IGNORECASE)
_SOLVES = re.compile(rf"\blöse\b[^$?]*{_FORMULA}(?: nach {_FORMULA} auf)?", re.IGNORECASE)
_ASKS_NOUN = re.compile(
    rf"\b(?i:{_ASKS})\s+(?:der|die|das|den|ihr\w*|sein\w*)\s+"
    r"((?:[a-zäöü]+\s+){0,2}[A-ZÄÖÜ]\w+)"
    rf"(?:(\s+(?:des|der|von)\b[^$?.]{{0,40}}?)?\s+{_FORMULA})?"
)
_ASKS_COORDINATE = re.compile(r"\$([A-Za-z])\$-(Koordinate|Wert|Achsenabschnitt)\b")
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
    #: The formulas of each sentence in their order, for a list of values.
    orders: tuple[tuple[str, ...], ...]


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
    segment = re.fullmatch(r"([a-z]'*)([a-z]'*)", name)
    if segment is not None and re.search(r"[A-Z]'*\s*[A-Z]", formula):
        names.add(segment.group(2) + segment.group(1))
    if name.startswith("∠"):
        names |= {name[1:], name[:0:-1], f"∠{name[:0:-1]}"}
        if name[1:] in _USUAL_ANGLES:
            names.add(_USUAL_ANGLES[name[1:]])
    return frozenset(names)


@lru_cache(maxsize=4096)
def _read(prompt: str) -> _Named:
    text = re.sub(r"(\d)\. (?=Glied)", r"\1.", unicodedata.normalize("NFC", prompt))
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
    given = {name for formula in formulas for name in _GIVES.findall(formula)}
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
    ]
    solves = _SOLVES.search(text)
    noun = next(reversed(list(_ASKS_NOUN.finditer(asking))), None)
    if only:
        asked = _spellings(only[-1].group(1))
    elif direct:
        asked = _spellings(direct[-1].group(1))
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
    elif noun is not None:
        quantity = next(
            (
                found
                for found in _QUANTITIES
                if re.fullmatch(rf"(?:[a-zäöü]+\s+)*(?:{found.asked.pattern})", noun.group(1), re.I)
            ),
            None,
        )
        if quantity is not None and noun.group(3):
            own = _spellings(noun.group(3))
            if quantity is _GREATEST and own and not own & quantity.names:
                asked, quantity = own, None
            elif not noun.group(2) and len(min(own, key=len, default="  ")) == 1:
                quantity = _Quantity(quantity.asked, quantity.names | own, quantity.others - own)
        if quantity is not None and "steigung" in quantity.names:
            # The slope at `$x=1$` is `f'(1)`.
            at = {
                f"f'({value})"
                for formula in formulas
                for value in re.findall(r"^x=(-?[\d./]+)$", formula)
            }
            if len(at) == 1:
                quantity = replace(quantity, names=quantity.names | at)
    orders = tuple(
        tuple(dict.fromkeys(_canonical(match) for match in re.findall(_FORMULA, sentence)))
        for sentence in sentences
    )
    return _Named(asked, quantity, frozenset(letters), frozenset(given), orders)


def _may_be(name: str, named: _Named) -> bool:
    base = name.rstrip("0123456789") if len(name) > 1 else name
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
            return name not in named.given
        return name not in named.quantity.others and name not in named.letters
    return name not in named.given


_NAMED_VALUE = re.compile(r"([^\W\d_](?:_?\d+)?)=([^=]+)")
_ANY_NAME = re.compile(r"(?<![\w'])([^\W\d_](?:_?\d+)?)\s*=")


def allows(answer: str, prompt: str) -> bool:
    """Whether every letter an answer names a value by can be what the prompt asks for."""
    named = _read(prompt)
    names = [name.replace("_", "") for name in _ANY_NAME.findall(answer.lower())]
    if len({name.rstrip("0123456789") for name in names}) > 1:
        # `k=2;b=-1`: each value has a name of its own.
        return named.given.isdisjoint(names)
    return all(_may_be(name, named) for name in names)


def unnamed(answer: str, prompt: str) -> str | None:
    """A normalized answer whose every value has a letter, with the letters left out
    (`x=20;y=30` is `20;30`) and the values in the order the prompt names them; `None`
    for any other answer and for a letter that names something else."""
    items = [_NAMED_VALUE.fullmatch(item) for item in answer.split(";")]
    if not all(items) or not allows(answer, prompt):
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


_IS = re.compile(
    r" (?:ist gleich|ist|beträgt|misst|heisst|is equal to|is|equals|measures|est égale? à|est"
    r"|vaut|mesure|è uguale a|è|vale|misura) "
)
_ARTICLE = re.compile(r"^(?:(?:der|die|das|the|le|la|il|lo) |l')")


def readings(answer: str, prompt: str) -> Iterator[str]:
    """The value of a normalized answer that names it the way the prompt does."""
    named = _read(prompt)
    names = named.asked | (named.quantity.names if named.quantity is not None else frozenset())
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

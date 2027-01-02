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

Where the square of a side is asked for, the side is another value (`c=49`), and bars the
prompt does not ask for make another name (`|x|=5`, `adds_bars`).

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
    text = re.sub(r"_\{(\w+)\}", r"_\1", text)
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
    # `2^{m+n}` is `2^(m+n)`, as it is typed; `2^{-1}` is `2^-1`.
    text = re.sub(r"\^\s*\{([^{}]*[\w)]\s*[-+·*/][^{}]*)\}", r"^(\1)", text)
    text = _SUPERSCRIPT.sub(lambda match: "^" + match.group(0).translate(_SUPERSCRIPTS), text)
    text = unicodedata.normalize("NFKC", text).lower().replace("ß", "ss")
    text = text.translate(str.maketrans({"−": "-", "–": "-", "’": "'", "′": "'", ",": ".", ";": "."}))
    text = re.sub(r"[\s{}_·*×$]", "", text).replace("^°", "°").replace("△", "δ")
    text = re.sub(r"(?<![a-z])sen(?=[(\dα-ω])", "sin", text)  # Italian
    text = re.sub(r"\b(sin|cos|tan)\(([^()]+)\)", r"\1\2", text)
    # `|AB|` is the length `AB`; `|a|` is not the vector `a`, nor `|z1+z2|` the sum.
    text = re.sub(r"^\|([a-z]'*[a-z]'*)\|$", r"\1", text)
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
    #: Whether it is a length: a capital `A`, `F`, `U` or `V` is then another quantity.
    length: bool = False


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
    _quantity(
        r"quartilsabstand|interquartilsabstand",
        "iqr qa q3-q1 quartilsabstand interquartilsabstand interquartilerange écartinterquartile"
        " scartointerquartile differenzainterquartile", "q",
    ),
    _quantity(r"spannweite", "r w spannweite range étendue campo campodivariazione max-min", "q"),
    _quantity(r"\w*radius", "r radius rayon raggio", "d u c p a"),
    _quantity(r"\w*durchmesser", "d durchmesser diameter diamètre diametro", "r u c p a"),
    _quantity(r"stichprobenumfang", "n"),
    _quantity(r"\w*umfang", "u p c l umfang perimeter circumference périmètre perimetro", "r d a"),
    _quantity(
        r"(?:tangenten|kurven|sekanten)?steigung|ableitung|änderungsrate",
        "m k a steigung slope gradient pente pendenza", "x y b q",
    ),
    _quantity(r"\w*beschleunigung", "g a", "t v s l f m r"),
    _quantity(
        r"\w*durchschnitt|\w*mittelwert|mittel",
        "m μ ø x̄ x̅ mittelwert durchschnitt mittel mean average moyenne media", strict=True,
    ),
    _quantity(r"\w*preis", "p preis price prix prezzo"),
    _quantity(r"koeffizient(?:en)?", "koeffizient coefficient coefficiente", "n k x"),
    _quantity(
        r"konstante[rn]? (?:term|glied)",
        "konstanterterm konstantesglied constantterm termeconstant terminecostante a0", "n k x",
    ),
    _quantity(r"\w*wellenlänge", "λ wellenlänge wavelength longueurd'onde lunghezzad'onda",
              strict=True),
    _quantity(r"\w*ladung", "q δq ladung charge carica", strict=True),
    _quantity(r"\w*kapazität", "c kapazität capacitance capacité capacità", strict=True),
    _quantity(r"\w*masse", "m masse mass massa", strict=True),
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
        "e w q u δe ek ep ekin epot eges em pe epp ke ec ecin energie energy énergie energia", strict=True,
    ),
    _quantity(r"\w*leistung", "p leistung power puissance potenza", strict=True),
    _quantity(r"\w*potential", "φ u v potential potentiel potenziale", strict=True),
    _quantity(r"\w*spannung", "u v e uh uq u0 ueff uind spannung voltage tension tensione", strict=True),
    _quantity(r"\w*(?:stromstärke|strom)", "i ieff strom stromstärke current courant corrente intensité intensità", strict=True),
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
# `Wie viele Werte liegen zwischen dem ersten und dem dritten Quartil`: no quartile.
_COUNT_OF_DATA = replace(_COUNT, others=_COUNT.others | {"q"})
# `Wie viele Moleküle`: `N`, beside the amount `n` in mol and the masses `m` and `M`.
_PARTICLES = _Quantity(re.compile(""), frozenset({"n"}), frozenset("p u v m".split()), strict=True)
# What the unit an answer is wanted in tells, where the question names no quantity.
_BY_UNIT = {
    unit: _Quantity(re.compile(""), frozenset(names.split()), strict=True)
    for units, names in (
        ("mm2 cm2 dm2 m2 km2 ha", "a f s o m g area"),
        ("mm3 cm3 dm3 m3 km3", "v"),
        ("j kj ev kev mev kwh", "e w q a l u δe δu δq ek ep ekin epot em"),
        ("w kw", "p"),
        ("v", "u v e uh uq u0 ueff uind"),
        ("a", "i ieff"),
        ("ω", "r z ri"),
        ("hz", "f ν n"),
        ("m/s km/h", "v c u δv"),
        ("m/s2", "a g"),
        ("mg g kg t", "m masse mass massa"),
        ("c μc", "q δq"),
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
        (r"resultierend", "fnet fris ftot frés fges σf"),
        (r"bremsend|bremskraft", "fb fbr fbrems fbrake fbraking ffrein ffreinage ffreno ffrenante"),
        (r"rückstell|federkraft",
         "fel felast ff ffeder fs fspring fressort frappel fmolla frest frestoring frück"),
        (r"zugkraft|\w*seil(?:s|es)?\b|schnur", "t fs ft fz fseil fzug"),
        (r"lorentz|leiter|draht", "fl"),
        (r"auftrieb", "fa fb"),
        (r"coulombkraft", "fc fe fel felek"),
        (r"zentripetal", "fz fc fr"),
    )
)
_KINETIC = frozenset({"ek", "ekin", "ke", "ec", "ecin"})
_POTENTIAL = frozenset({"ep", "epot", "pe", "epp"})
_ELASTIC = frozenset("eel eelast eelastisch espann espannung efeder epe epel eélast epelast".split())
#: The greatest kinetic energy: `E_kin,max`, `K_max`.
_GREATEST_KINETIC = frozenset(f"{name}{sep}max" for name in (*_KINETIC, "k") for sep in ("", "."))
# `v_max`, `I_ges`, `P_el`: an index in letters, only where the question says so.
_WORD_INDEX = tuple(
    (re.compile(asked, re.IGNORECASE), tuple(indices.split()))
    for asked, indices in (
        (r"höchst|maximal|grösste", "max m"),
        (r"mindest|minimal|kleinste", "min"),
        (r"gesamt|hauptleitung|zuleitung", "ges tot total gesamt eq éq"),
        (r"durchschnitt|mittlere", "m moy med avg av mittel media"),
        (r"elektrisch|\barbeit\b[^?]*\bverrichtet der strom\b", "el elek"),
        (r"effektivwert", "eff rms"),
        (r"\bdie resultierende (?!kraft am)|\bauf den ganzen draht\b", "res ges net tot total totale gesamt rés ris"),
    )
)
# A length: any letter goes that is none of these, which name a speed, a time, an angle.
_NO_LENGTH = "v t m n k i w ω σ μ α β γ φ θ"
# A body a prompt is about, and what the readers' languages call it: `v_Rakete`, `v_rocket`.
_BODIES = {
    "planet": "planet planète pianeta", "rakete": "rakete rocket fusée razzo",
    "auto": "auto wagen car voiture macchina", "kugel": "kugel ball balle bille boule pallina palla sfera",
    "satellit": "satellit satellite", "boot": "boot boat bateau barca",
}
_LENGTH_NAMES = tuple(
    (re.compile(asked, re.IGNORECASE), names)
    for asked, names in (
        (r"abgelenkt|ablenkung", "δy ablenkung deflection déviation deviazione"),
        (r"tief", "tiefe depth profondeur profondità"),
        (r"höhe|\bhoch\b", "höhe height hauteur altezza"),
        (r"\blang\b|länge", "länge length longueur lunghezza"),
        (r"breit", "breite width largeur larghezza"),
        (r"\bweit\b|abstand|entfern", "abstand entfernung distanz distance distanza"),
        (r"verschiebung|\bweg\b|strecke", "δs δx verschiebung displacement déplacement spostamento"),
    )
)
_CAPITALS = frozenset("AFUV")
_LENGTH_UNITS = frozenset("mm cm dm m km le".split())
_ASKS_A_LENGTH = re.compile(
    r"\bwie (?:lang|weit|breit|tief)\b|\b(?:wie gross (?:ist|sind)|berechne|bestimme) (?:der|die|den|das)"
    r" (?:\w+ )?\w*(?:länge|breite|höhe|tiefe|abstand|entfernung|verschiebung|sehne|bogen)\b",
    re.IGNORECASE,
)
_FORMULA = r"\$([^$]+)\$"
# `Mit welcher Durchschnittsgeschwindigkeit`, `Um wie viele μC nimmt die Ladung zu`.
_ASKS_WHICH = re.compile(
    r"\bwelche[rnms]? ([A-ZÄÖÜ]\w+)|\bum wie viele? \S+ (?:nimmt|steigt|sinkt|wächst) (?:der|die|das) (\w+)",
    re.IGNORECASE,
)
_RATIO = _quantity("", "", "m r g t v s f a d", strict=False)
# `das Verhältnis $N_{A}/N_{B}$`, `Wie viel Grad sind $\\pi/6$ rad`: more names of the asked value.
_ALSO_ASKED = re.compile(
    rf"(?:\bverhältnis|\bwie viel grad sind)\s+{_FORMULA}", re.IGNORECASE
)
_ASKS_SQUARE = re.compile(rf"\bdas quadrat (?:von|der strecke) {_FORMULA}", re.IGNORECASE)
_ASKS_A_SQUARE = re.compile(r"\b(?:wie gross ist|berechne|bestimme|werte für) das quadrat (?:der|des|dieser)\b", re.IGNORECASE)
_FROM_TO = re.compile(r"\b(?:von|(?:Abstand|Entfernung) zwischen) \$([A-Z]'?)\$ (?:nach|bis|zu|und) \$([A-Z]'?)\$")
_ASKS = (
    r"(?:berechne|bestimme|ermittle|was ist|wie (?:gross|lang|hoch|breit|weit|viel) (?:ist|sind|muss|war)"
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
# `Für welche Zahl $b>0$ gilt`, `An welcher positiven Stelle $a$`.
_ASKS_FOR_WHICH = re.compile(
    r"\b(?:für welche (?:\w+ )?zahl|(?:an|bei) welcher (?:\w+ )?(stelle))"
    r" \$\s*([A-Za-z])\s*(?:(?:[<>]|\\[gl]eq?\b|\\neq?\b)[^$=]*)?\$",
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
_ONLY_THE_VALUE = re.compile(
    rf"\b(?:(?:nur|also) (?:den )?wert von {_FORMULA}|gib nur \$([A-Za-z])\$ an)", re.IGNORECASE
)
_SOLVES = re.compile(rf"\blöse\b[^$?]*{_FORMULA}(?: nach {_FORMULA} auf)?", re.IGNORECASE)
_ASKS_NOUN = re.compile(
    rf"\b(?i:{_ASKS})\s+(?:der|die|das|den|ihr\w*|sein\w*|diese[rsn]?)\s+"
    r"((?:[a-zäöü]+\s+){0,2}(?:[A-ZÄÖÜ]\w+-)?[A-ZÄÖÜ]\w+)"
    rf"(?:(\s+(?:des|der|von)\b[^$?.]{{0,40}}?)?\s+{_FORMULA})?"
)
_ASKS_COORDINATE = re.compile(r"\$([A-Za-z])\$-(Koordinate|Wert|Achsenabschnitt)\w*")
_INTERCEPT = frozenset("b q c n t".split())
_JOINED = re.compile(r"\s*(?:und|,|sowie)\s*\$|\s*[-+·:/]")
_LABELS = re.compile(r"\b[A-Z](?:, [A-Z])+ und [A-Z]\b")
_VARIABLE = re.compile(r"(?<![^\W\d_])([^\W\d_](?:\d+)?)(?![^\W\d_]|\d)")
_GIVES = re.compile(r"(?<![^\W\d_)])([^\W\d_]\d*)=-?\d+(?:\.\d+)?(?:(?<=10)\^-?\d+|/\d+)?(?![\w^(+*/·√-])")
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
    #: Whether the whole of something is asked for, which has no index: `Gesamtwiderstand`.
    whole: bool
    #: Whether both coordinates of one point are asked for.
    coordinates: bool
    #: Each point of the prompt with the coordinates it gives it, if any.
    points: tuple[tuple[str, str], ...]
    #: Whether the square of something without a name is asked for: `das Quadrat der Seite`.
    square: bool
    #: The functions it names: `f` of `$f(x)$`.
    functions: frozenset[str] = frozenset()


def _spellings(formula: str) -> frozenset[str]:
    """How an answer may write a formula that is asked for."""
    left, equals, right = formula.partition("=")
    sides: set[str] = set()
    if equals and re.search(r"[A-Za-z].*[-+·*/].*[A-Za-z]|[A-Za-z].*[-+·*/].*[A-Za-z]", right):
        # `$c^{2}=a^{2}+b^{2}$`: the value of either side.
        sides = {_canonical(right), _canonical(formula)} - {""}
    if equals and "(" not in left:
        # `$y=x^2+1$`, `$k = ?$`: the name before the sign.
        formula = left
        if re.fullmatch(r"\d+", left):
            return frozenset()
    name = _canonical(formula)
    if not name:
        return frozenset()
    names = {name} | sides
    if ratio := re.fullmatch(r"([^/:]+)[/:]([^/:]+)", name):
        names |= {"/".join(ratio.groups()), ":".join(ratio.groups())}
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


# `T=18 °C` for the `$y$` of a temperature, where a small `$t$` is the time.
_TEMPERATURE = "T"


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
        for name in _GIVES.findall(re.sub(r"[\s{}_]|\\times|\\cdot", "", formula))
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
    place = False  # whether the letter is a place `x`
    solves = _SOLVES.search(text)
    noun = next(reversed(list(_ASKS_NOUN.finditer(asking))), None)
    if (
        noun is not None
        and re.match(r"wie viele? \S+ hat", noun.group(0), re.IGNORECASE)
        and asked_form.counts_things(prompt)
    ):
        noun = None  # `Wie viele Ecken hat seine Grundfläche`: a number, no area.
    if only:
        asked = _spellings(only[-1].group(1) or only[-1].group(2))
    elif (which := _ASKS_FOR_WHICH.search(asking)) is not None:
        asked = _spellings(which.group(2))
        place = which.group(1) is not None and "(x)" in text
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
    elif re.search(r"\bdas erste und das dritte quartil\b", asking, re.IGNORECASE):
        asked = frozenset({"q1", "q3"})
    elif (quartile := _ASKS_QUARTILE.search(asking)) is not None:
        number = ("erste", "zweite", "dritte").index(quartile.group(1).lower()) + 1
        asked = frozenset({f"q{number}"} | ({"m", "median", "médiane", "mediana"} if number == 2 else set()))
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
        if quantity is not None and "fläche" in quantity.names:
            quantity = _without_points(quantity, text)
        if quantity is not None and noun.group(3):
            own = _spellings(noun.group(3))
            if quantity is _GREATEST and own and not own & quantity.names:
                asked, quantity = own, None
            elif not noun.group(2) and any("/" in name for name in own):
                asked, quantity = own, None  # `die spezifische Ladung $\\frac{q}{m}$`
            elif not noun.group(2) and own and quantity.names & {"zahl", "koeffizient"}:
                asked, quantity = own | quantity.names, None
            elif not noun.group(2) and len(min(own, key=len, default="  ")) == 1:
                quantity = replace(
                    quantity, names=quantity.names | own, others=quantity.others - own
                )
        if quantity is None and not asked and noun.group(3) and not noun.group(2):
            asked = _spellings(noun.group(3))  # `die Kraft $F$`
        if quantity is not None and "steigung" in quantity.names:
            if _BETWEEN_TWO.search(noun.group(1)):
                quantity = replace(quantity, names=quantity.names | {"δy/δx", "δf/δx"})
            else:
                quantity = _slope(quantity, formulas, _spellings(noun.group(3) or ""))
    question = sentences[questions[-1]] if questions else next(
        (sentence for sentence in reversed(sentences) if not sentence.startswith("(")), text
    )
    if not asked and quantity is None and not direct:
        quantity = _which(question)
        if quantity is not None and (line := re.search(r"\bSteigung hat \$([a-z])\$", question)) is not None:
            quantity = replace(quantity, names=quantity.names | {f"m{line.group(1)}"})  # `m_n`
    if quantity is not None and "potential" in quantity.names:
        at = set(re.findall(r"\bpotential (?:in|im punkt|hat|bei)(?: punkt)? \$([A-Z])\$", question, re.IGNORECASE))
        if len(at) == 1:
            point = at.pop().lower()
            quantity = replace(quantity, names=quantity.names | {
                name for letter in "φv" for name in (f"{letter}{point}", f"{letter}({point})")
            })
    if quantity is not None and "mittelwert" in quantity.names:
        # The mean of some times is a time.
        for unit in asked_form.asked_units(prompt) & _BY_UNIT.keys():
            quantity = replace(quantity, names=quantity.names | _BY_UNIT[unit].names)
    units = asked_form.asked_units(prompt)
    if not asked and quantity is None and not units:
        # `gib sie in Gramm an: ...`
        said = {asked_form.unit_written(word.lower()) for word in re.findall(r"\bin (\S+) an\b", text)}
        units = frozenset(unit for unit in said if unit is not None) if len(said) == 1 else units
    if not asked and quantity is None and not direct:
        models = {match.group(1) for formula in formulas for match in _MODEL.finditer(formula)
                  if match.start() == 0}
        if _ASKS_ROOT.search(asking) is not None and not _ABOUT_ROOTS.search(asking):
            asked = frozenset(letters & {"x", "t", "z"})
        elif _ASKS_MODEL.search(re.sub(r"\([^)]*\)", "", asking)) is not None and len(models) == 1:
            asked = frozenset(models)
        else:
            quantity = next((_BY_UNIT[unit] for unit in units if unit in _BY_UNIT), None)
            if quantity is None and (units & _LENGTH_UNITS or not units and _ASKS_A_LENGTH.search(question)):
                quantity = _length(text, question)
    if not asked and quantity is None and not units:
        if re.search(r"\bwie vielen?\b", asking, re.IGNORECASE) is not None:
            quantity = _PARTICLES if re.search(r"avogadro|\bmol\b", text, re.IGNORECASE) else (
                _COUNT_OF_DATA if re.search(r"quartil", question, re.IGNORECASE) else _COUNT
            )
    indexed = re.findall(r"\$\s*([A-Z])_\{?(\d)\}?\s*\$", question)
    if len(indexed) == 1 and asked == {"".join(indexed[0]).lower()} and re.search(r"\bin \S+\?", question) and not any(
        re.search(rf"(?<![A-Za-z\\]){indexed[0][0]}(?![A-Za-z_])", formula) for formula in re.findall(_FORMULA, text)
    ):
        asked |= {indexed[0][0].lower()}  # `T=400 K` for `$T_{2}$`, where no `$T$` is another
    listed = _listed(asking)
    also, never = _sides(text, asked)
    also |= (_in_point(text, asked) | (_in_sequence(text, asked) - letters)) - given
    also |= _at_a_place(text, asked, also)
    if place:
        also |= {"x"}
    if asked == {"y"} and (extreme := re.search(r"\b(höchst|tiefst)?temperatur\?", question, re.IGNORECASE)) and not any(
        re.search(r"(?<![A-Za-z\\])T(?![A-Za-z])", formula) for formula in re.findall(_FORMULA, text)
    ):
        also |= {_TEMPERATURE}
        if extreme.group(1):
            also |= {"tmax" if extreme.group(1).lower() == "höchst" else "tmin"}
    also |= frozenset().union(*(_spellings(name) for name in _ALSO_ASKED.findall(asking)))
    also |= {f"{_canonical(name)}^2" for name in _ASKS_SQUARE.findall(asking)}
    if quantity is not None and "verschiebung" in quantity.names or re.search(
        r"abstand|weit|entfern", question, re.IGNORECASE
    ):
        also |= {_canonical(a + b) for ends in _FROM_TO.findall(question) for a, b in (ends, ends[::-1])}
    if re.search(r"\bkleinste[rn]? (?:mögliche[rn]? )?wert\b", question, re.IGNORECASE):
        also |= {"min", "minimum", "minimo"}
    if re.search(r"\bgrösste[rn]? (?:mögliche[rn]? )?wert\b", question, re.IGNORECASE):
        also |= {"max", "maximum", "massimo"}
    also |= _greatest_value(question, text)
    if asked and (coordinate := _COORDINATE_OF.search(question)) is not None and asked == {coordinate.group(1)}:
        # `x_F` for the focus, `x_M` for the centre of a circle.
        also |= {coordinate.group(1) + index for index in _POINT_INDEX[coordinate.group(2)]}
    if re.search(r"\bresultierende (?:elektrische )?Feldstärke\b", question):
        also |= {f"e{index}" for index in "res ges r net tot total totale gesamt rés ris".split()}
        never |= {"e1", "e2"}  # of one of the charges
    if quantity is not None and re.search(r"\bist die resultierende\b", question):
        never |= {f"{name}{index}" for name in quantity.names if len(name) == 1 for index in "12"}
    if re.search(r"standardabweichung|normalverteil|mittelwert", text, re.IGNORECASE):
        # Each has the one meaning, whatever else is asked for.
        never |= {"σ", "μ"} - asked - (quantity.names if quantity is not None else frozenset())
    if quantity is not None and not asked and _asks_after_or_elsewhere(text):
        # `f0`, `l0`, `v0`: the value before, or at rest.
        never |= {f"{name}0" for name in (*quantity.names, *("l" if quantity.length else ())) if len(name) == 1}
        if "frequenz" in quantity.names and "Beobachter" in text:
            also |= {"fb", "fe", "fo"}  # the observer's, `Empfänger`, `observer`
    if re.search(r"\bmedian\b", question, re.IGNORECASE) and "uartil" not in question:
        never |= {"q1", "q3"}
    if (labels := _LABELS.search(text)) is not None and quantity is not None:
        # `die Glasscheiben A, B, C, D und E`: none of them is the whole window.
        never |= {
            name.lower() for name in re.findall(r"[A-Z]", labels.group(0)) if not re.search(rf"\b{name}\b", question)
        }
    if quantity is not None and not quantity.strict and not re.search(r"quartil|\$Q", text, re.IGNORECASE):
        never |= {"q1", "q2", "q3"}  # a quartile
    if quantity is not None and not asked and re.search(r"\bnach \S+ \w+ noch\b|\bjetzt\b", question):
        # `m0`, `V1`: the value at the beginning.
        never |= {f"{name}{index}" for name in quantity.names if len(name) == 1 for index in "01"} | {"n0", "n1"}
    if quantity is not None and _is_a_speed(quantity, question) and _FROM_REST_OR_GIVEN.search(text) and (
        re.search(r"\banfang|\babwurf", question, re.IGNORECASE) is None
    ):
        never |= {"v0"}  # the speed at the start
    if quantity is not None and _is_a_speed(quantity, question) and re.search(r"\bin der Mitte\b", question):
        never |= {"v0"}
    if re.search(r"\bHauptleitung\b", question) and re.search(r"\$R_\{?2|\bparallel\b", text):
        never |= {"i0", "i1", "i2", "i3"}  # of one branch
    if re.search(r"\bMisserfolgswahrscheinlichkeit\b", question) and "Erfolgswahrscheinlichkeit" in text:
        never |= {"p"}
    if re.search(r"\bmuss die Frequenz eingestellt werden\b", question):
        never |= {"f0", "f1", "t", "b"}  # the one before, a period, the field
    if re.search(r"\bRückstossgeschwindigkeit\b|\bgemeinsame Geschwindigkeit\b", question):
        never |= {"v0"}
    if re.search(r"\bauf wie viele \S+ muss man die Kapazität einstellen\b", question, re.IGNORECASE):
        never |= {"c0"}
    if quantity is not None and re.search(r"\bverlustleistung\b", question, re.IGNORECASE):
        never |= {"p0"}  # the rated power
    if _BETWEEN_ENDS.search(question) and "indu" not in question:
        never |= {"u0"}  # the voltage of the source
    if re.search(r"\b(?:Differenz|Unterschied) (?:der|zwischen)\b", question):
        # `Klasse A`, `Klasse B`: neither is the difference of the two.
        never |= {letter.lower() for letter in re.findall(r"\b[A-ZÄÖÜ][a-zäöü]+ ([A-Z])\b", re.sub(_FORMULA, " ", text))}
    if len(asked) and (angle := re.fullmatch(r"(?:sin|cos|tan)([a-z])", min(asked, key=len))) is not None:
        # `A=3/5` for `$\\sin A$`: the angle, and the other corners, are no sine.
        corners = {letter.lower() for name in re.findall(r"(?<![A-Z])[A-Z]{3}(?![A-Z])", text) for letter in name}
        corners.add(angle.group(1))
        never |= corners | {_USUAL_ANGLES[corner] for corner in corners & _USUAL_ANGLES.keys()}
    if "ffektivwert" in question:
        never |= {"i0", "u0"}  # the greatest value
    orders = tuple(
        tuple(dict.fromkeys(_canonical(match) for match in re.findall(_FORMULA, sentence)))
        for sentence in sentences
    )
    return _Named(
        asked,
        _of_its_kind(quantity, question, text) if quantity is not None else None,
        frozenset(letters), frozenset(given), frozenset(given_as_written),
        orders, listed, also, never, _index(question),
        re.search(r"gesamt(?!heit)", question, re.IGNORECASE) is not None,
        _asks_coordinates(text, listed) and given.isdisjoint({"x", "y"}), _points(text),
        _ASKS_A_SQUARE.search(question) is not None,
        frozenset(re.findall(r"\$([a-z])\s*\(x\)", text)),
    )


_COORDINATE_OF = re.compile(r"\$([xy])\$-Koordinate (?:des|eines) (Brennpunkt|Mittelpunkt|Schnittpunkt|Scheitel)(?:punkt)?e?s\b")
_POINT_INDEX = {"Brennpunkt": "f", "Mittelpunkt": "mc", "Schnittpunkt": "s", "Scheitel": "sv"}
_FUNCTION_GIVEN = re.compile(r"\$\s*(?:(y)|([fgh])\s*\(x\))\s*=")


def _greatest_value(question: str, text: str) -> frozenset[str]:
    """`y_max`, `f_max` for the greatest value of a function the prompt gives; not the place it has it at."""
    found = _FUNCTION_GIVEN.search(text)
    most = re.search(r"\bmaximum\b|\bmaximalwert|\bhöchsttemperatur|\bgrösste[rn]? (?:funktions)?wert", question, re.IGNORECASE)
    least = re.search(r"\bminimum\b|\bminimalwert|\btiefsttemperatur|\bkleinste[rn]? (?:funktions)?wert", question, re.IGNORECASE)
    if found is None or bool(most) == bool(least) or re.search(
        r"\bstelle\b|\bwelche[mns]? \$|\bwo\b|\$[a-z]\$-(?:koordinate|wert)|wert von \$x\$", question, re.IGNORECASE
    ):
        return frozenset()
    end, words = ("max", {"max", "maximum", "massimo"}) if most else ("min", {"min", "minimum", "minimo"})
    return frozenset(words | {f"y{end}", f"{found.group(2) or 'f'}{end}"})


def _without_points(area: _Quantity, text: str) -> _Quantity:
    """The names of an area without the letters the prompt has for a point: `O` is the centre
    there. `A` stays, the letter of an area in every triangle `$ABC$` as well."""
    formulas = " ".join(re.findall(_FORMULA, text))
    points = {
        letter.lower()
        for run in re.findall(r"(?<![A-Za-z\\])[A-Z]{1,5}(?![A-Za-z_])", formulas)
        for letter in run
    }
    return replace(area, names=area.names - (points - {"a"}))


def _which(question: str) -> _Quantity | None:
    """The quantity in `Mit welcher Durchschnittsgeschwindigkeit`; the multiple of another."""
    if re.search(r"\bwievielfache\b", question, re.IGNORECASE):
        return _RATIO
    noun = next((a or b for a, b in _ASKS_WHICH.findall(question)), None)
    if noun is None or "zahl" in noun.lower():
        return None
    return next((found for found in _QUANTITIES if found.asked.fullmatch(noun)), None)


# `Wie viele Meter Zaun braucht man, um es einzuzäunen?`: a perimeter by another name.
_ALL_AROUND = re.compile(
    r"\bzaun braucht man\b|\bwie lang ist (?:der ganze rand|eine runde)\b"
    r"|\bsind (?:seine|ihre|die|alle) (?:\w+ )?seiten zusammen lang\b",
    re.IGNORECASE,
)


def _length(text: str, question: str) -> _Quantity:
    """A length: the words the question has for it, and the letters of what is given."""
    names = " ".join(words for asked, words in _LENGTH_NAMES if asked.search(question))
    # `der Abstand zwischen dem 2. und dem 3. Tropfen`: the ordinal ends no sentence.
    if re.search(r"\bWie gross ist (?:in diesem Moment )?der Abstand zwischen\b", text):
        names += " δs δh δx δy δd"
    if re.search(r"benachbarte[rn]? (?:\w+ )?streifen", question, re.IGNORECASE):
        names += " δy"
    others = _NO_LENGTH
    if re.search(r"\bwie breit\b|\bbreit\?|\bbreite\b", question, re.IGNORECASE):
        others = others.replace(" w ", " ")  # the width
    if _ALL_AROUND.search(question):
        names += " u p umfang perimeter périmètre perimetro"
    if re.search(r"radius|durchmesser", text, re.IGNORECASE) and not re.search(
        r"radius|durchmesser", question, re.IGNORECASE
    ):
        others += " r" if re.search(r"abstand|weit|entfern", question, re.IGNORECASE) else " r d"
    if re.search(r"parabel|brennpunkt", text, re.IGNORECASE):
        others += " p"
    if re.search(r"bogen\b", question, re.IGNORECASE):
        others += " u c p"  # the whole way round
    return replace(_quantity("", names, others), length=True)


def _of_a_model(text: str, asked: frozenset[str]) -> str | None:
    """`p(10)` for the value of `$P=20+3t$` at `$t=10$`: a relation of one variable but `x`."""
    found = {
        (name.lower(), variables.pop())
        for name, right in re.findall(r"\$\s*([A-Za-z])\s*=([^$=]+)\$", text)
        if len(variables := set(re.findall(r"[A-Za-z]", re.sub(r"\\[A-Za-z]+", " ", right)))) == 1
    }
    if len(found) != 1:
        return None
    name, variable = found.pop()
    places = set(re.findall(rf"\$\s*{variable}\s*=\s*(-?\d+(?:[.,]\d+)?)\s*\$", text))
    if asked != {name} or variable in {"x", name} or len(places) != 1:
        return None
    return f"{name}({_canonical(places.pop())})"


def _at_a_place(text: str, asked: frozenset[str], also: frozenset[str]) -> frozenset[str]:
    """`f(-3)` and `y(-3)` for the `$y$` of a function at `$x=-3$`, and for the `$m$` of a
    point `$(2, m)$` on its graph."""
    if (value := _of_a_model(text, asked)) is not None:
        return frozenset({value})
    if not re.search(r"\$\s*(?:y|f\s*\(x\))\s*=[^$]*x", text):
        return frozenset()
    places: set[str] = set()
    if asked == {"y"}:
        places = set(re.findall(r"\$x\s*=\s*(-?\d+(?:[.,]\d+)?)\$", text))
    elif also == {"y"}:
        places = {x for x, y in _PAIR.findall(text) if y.lower() in asked and re.fullmatch(r"-?\d+(?:[.,]\d+)?", x)}
    if len(places) != 1:
        return frozenset()
    place = _canonical(places.pop())
    return frozenset({f"f({place})", f"y({place})"})


_ABOUT_VOLTAGE = re.compile(r"spannung|\d V\b", re.IGNORECASE)


_BETWEEN_ENDS = re.compile(r"\bSpannung zwischen \$([A-Za-z])\$ und \$([A-Za-z])\$")


def _is_a_speed(quantity: _Quantity, question: str) -> bool:
    """`Wie viele m/s beträgt danach die Geschwindigkeit` has its quantity from the unit."""
    return "geschwindigkeit" in quantity.names or (
        {"v", "c"} <= quantity.names and re.search(r"geschwindigkeit", question, re.IGNORECASE) is not None
    )


def _of_the_body(question: str, text: str) -> frozenset[str]:
    """`vrakete`, `vr` for the speed of the one rocket a prompt is about. Not `vr` where another
    noun begins so: `v_A` may be the `Anfangsgeschwindigkeit`."""
    words = re.findall(r"(?<![^\W\d_])[A-ZÄÖÜ][a-zäöü]{2,}", text)
    bodies = {body for body in _BODIES for word in words if re.fullmatch(rf"{body}(?:e?s|n|en)?", word.lower())}
    if len(bodies) != 1:
        return frozenset()
    body = bodies.pop()
    if len(re.findall(rf"\b[Ee]ine?\w* (?:[a-zäöü]+ )?{body}", text, re.IGNORECASE)) != 1 or re.search(rf"\b(?:zwei|beiden?) {body}", text, re.IGNORECASE):
        return frozenset()
    of = re.search(r"geschwindigkeit (?:des|der|eines|einer) (?:[a-zäöü]+ )*([A-ZÄÖÜ][a-zäöü]+)", question)
    if of is not None and not of.group(1).lower().startswith(body):
        return frozenset()
    names = {f"v{word}" for word in _BODIES[body].split()}
    if all(word.lower().startswith(body) for word in words if word[0].lower() == body[0]):
        names.add(f"v{body[0]}")
    return frozenset(names)


def _of_this_ball(question: str, text: str) -> frozenset[str]:
    """`v_1f` for the `1-kg-Kugel`, the first of two."""
    ball, masses = re.search(r"\bder (\d+(?:\.\d+)?)-kg-\w+", question), list(dict.fromkeys(re.findall(r"\bvon (\d+(?:\.\d+)?) kg\b", text)))
    if ball is None or len(masses) != 2 or ball.group(1) not in masses:
        return frozenset()
    number = masses.index(ball.group(1)) + 1
    return frozenset(f"v{index}" for end in "ef" for index in (f"{number}{end}", f"{end}{number}"))


_FROM_REST_OR_GIVEN = re.compile(r"\baus der ruhe\b|\bruht\b|\baus dem stand\b|endgeschwindigkeit|anfangsgeschwindigkeit|geworfen", re.IGNORECASE)


def _of_its_kind(quantity: _Quantity, question: str, text: str) -> _Quantity:
    """The names of the force or the energy a question asks for, without those of another."""
    names = quantity.names
    if "epot" in names and _ABOUT_VOLTAGE.search(text):
        names -= {"u", "δu"}  # `U` is the voltage there
    if "uind" in names and re.search(r"\bspannung zwischen\b|potentialdifferenz", question, re.IGNORECASE):
        names |= {"δu", "δv"}
    if quantity.strict and (whose := re.search(r"\b(?:von|des|der) (?:[A-ZÄÖÜ]\w+ )?\$([A-Z])\$", question)) is not None:
        names |= {f"{name}{whose.group(1).lower()}" for name in names if len(name) == 1}  # `v_B` for train `$B$`
    if "uq" in names and re.search(r"Quellenspannung|\binduzierte Spannung|Induktionsspannung", question):
        names |= {"emk", "emf", "fem", "fém", "f.é.m.", "f.e.m.", "f.é.m", "f.e.m", "ε"}
    if "geschwindigkeit" in names and "Bezugssystem" in question:
        names |= {"vrel"}
    if _is_a_speed(quantity, question):
        names |= _of_the_body(question, text)
        if re.search(r"endgeschwindigkeit", question, re.IGNORECASE):
            names |= {"ve", "vend", "vende", "vf", "vfin", "vfinal", "vfinale"}
    if (_is_a_speed(quantity, question) or quantity is _BY_UNIT["m/s"]) and _asks_after_or_elsewhere(text) and (
        re.search(r"\bMitte\b|durchschnitt", question) is None
    ):
        names |= {"ve", "vend", "vende", "vf", "vfin", "vfinal", "vfinale"}  # after the collision
        names |= _of_this_ball(question, text)
    if "widerstand" in names and re.search(r"\b(?:gesamt|ersatz)widerstand\b", question, re.IGNORECASE):
        side_by_side, in_a_row = (re.search(words, text, re.IGNORECASE) for words in (r"\bparallel", r"\breihe|\bserie"))
        names |= {"rt"} | ({"rp"} if side_by_side and not in_a_row else set()) | ({"rs"} if in_a_row and not side_by_side else set())
    if "leistung" in names and re.search(r"\bverlustleistung\b", question, re.IGNORECASE):
        names |= {"pv", "pverlust", "ploss", "pperte", "pperdita"}
    ends = _BETWEEN_ENDS.search(question)
    if "uind" in names and ends is not None:
        names |= {f"u{''.join(ends.groups()).lower()}"}
        if "indu" not in question:
            names -= {"uind", "u0", "uq", "uh", "e"}  # the voltage of the source
        if len(set(re.findall(r"\$\s*(R(?:_\{?\w+\}?)?)\s*=", text))) == 1 and re.search(r"schiene", text, re.IGNORECASE):
            names |= {"ur"}  # the one resistor between the rails
    if "ekin" in names and re.search(r"\bArbeit\b", question) and "nergie" not in question:
        names -= _KINETIC | _POTENTIAL | {"em"}
        if "gegen den Luftwiderstand" in question:
            names |= {"wl", "wluft", "wair", "waria"}
    if re.search(r"\bHalbwertszeit", text) and "noch" in question and "m" in names:
        names |= {"n"}  # what is left of it
        names |= {f"{letter}({time})" for letter in "mn" for time in re.findall(r"\bnach (\d+) ", question)}
    if names == frozenset({"f"}) and quantity.strict:
        names = names.union(*(more for asked, more in _FORCES if asked.search(question)))
    elif "ekin" in names:
        elastic = re.search(r"spannenergie|elastische energie", question, re.IGNORECASE)
        potential = elastic or re.search(r"potentiell|lageenergie|höhenenergie", question, re.IGNORECASE)
        kinetic = re.search(r"kinetisch|bewegungsenergie", question, re.IGNORECASE)
        if potential:
            names = names - _KINETIC | (_POTENTIAL if not kinetic else frozenset())
            if elastic and not kinetic:
                names |= _ELASTIC | {f"δ{name}" for name in (*_ELASTIC, *_POTENTIAL)}
            elif re.search(r"\$g\b", text) and not kinetic:
                names |= {"gpe"}  # `gravitational potential energy`
        if kinetic:
            names = names - _POTENTIAL | (_KINETIC if not potential else frozenset())
            if not potential and re.search(r"\bmaximale", question, re.IGNORECASE):
                names |= _GREATEST_KINETIC
            if "Austrittsarbeit" in text:
                names -= {"w", "u", "q"}  # `W` is the work function, `U` a voltage
    elif "maximum" in names:
        if re.search(r"kleinst|minim", question, re.IGNORECASE):
            names -= {"max", "maximum", "massimo"}
        elif re.search(r"grösst|maxim", question, re.IGNORECASE):
            names -= {"min", "minimum", "minimo"}
    if "w" in names and re.search(r"\bArbeit\b[^?]*\bverrichtet die resultierende Kraft\b", question):
        names |= {"wres", "wrés", "wris", "wnet", "wges", "wtot"}
    if quantity.length and (most := re.search(r"\b(?:(höchstens|maximal\w*)|mindestens|minimal\w*)\b", question)):
        # `s_max` for `Wie viele m gleitet er höchstens`.
        names |= {f"{letter}{'max' if most.group(1) else 'min'}" for letter in "sxdlh" if letter not in quantity.others}
    if quantity.strict:
        names |= {
            f"{letter}{index}"
            for asked, indices in _WORD_INDEX if asked.search(question)
            for letter in names if len(letter) == 1
            for index in indices
        }
    return quantity if names == quantity.names else replace(quantity, names=names)


def _index(question: str) -> str:
    """The one index in a question: 3 for `der Strom durch $R_{3}$`, 2 for the secondary."""
    found = set(re.findall(r"\$[^$]*?[A-Za-z]_\{?(\d)\}?[^$]*\$", question))
    if not found:
        found = {digit for word, digit in (("primär", "1"), ("sekundär", "2"),
                                           ("der ersten geraden", "1"), ("der zweiten geraden", "2"))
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


# `in der Form (x/y)`: coordinates with a bar between them, not a fraction.
_WRITES_WITH_A_BAR = re.compile(r"\(\s*x\s*/\s*y\s*\)")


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
    if _WRITES_WITH_A_BAR.search(text):
        found |= {
            name: _canonical(f"{x},{y}")
            for name, x, y in re.findall(r"(?<![A-Za-z\\])([A-Z]'*)\s*\((-?\d+)/(-?\d+)\)", text)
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


# The rate of change between two places, which is no derivative: `f'(1)` is another value.
_BETWEEN_TWO = re.compile(r"\b(?:mittlere|durchschnittliche)|sekante", re.IGNORECASE)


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
    if named.square:
        return False  # `c=49` where `c²` is 49
    if named.quantity is _PARTICLES and name == "n":
        return "N" in written
    if name in named.never:
        return False
    if name == "ur" and "UR" not in written and {"Ur", "ur", "uR"} & written:
        return False  # `U_r` is the voltage at the inner resistance, `U_R` the one outside
    if name == "t" and _TEMPERATURE in named.also:
        return "T" in written and "t" not in written
    if name in named.also:
        return True
    if named.asked:
        # `x1` is one of the solutions `x`; `a3` is not `a2`.
        if any(re.fullmatch(r"\|[^|]+\|", asked) for asked in named.asked):
            return False  # nothing but `|a|` is the size of `a`
        if name[0] in "xnt" and any(re.match(r"[a-z]'*\(", asked) for asked in named.asked):
            return False  # `x = 7` for `$f(-2)$`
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
        forms = {form for form in written if form.lower() == name}
        capitals = _CAPITALS - ({"U"} if "umfang" in named.quantity.names else set())
        if named.quantity.length and forms and forms <= capitals:
            return False
        if "fläche" in named.quantity.names and name in written and name in named.functions:
            return False  # `f=4.5` for the area under the graph of `f`; `F` may be the area
        if name in named.quantity.names:
            # `Wie viele ganze Zahlen $n$ erfüllen das?`: there `n` is one of them.
            return not _is_given(name, named, written) and not (
                named.quantity is _COUNT and name in named.letters
            )
        if named.index and name != base and name[len(base):] != named.index and base in named.quantity.names:
            return False  # `m1` for the slope of the second line
        if named.quantity.strict and base in named.quantity.names:
            # `$I_{3}$` is the current through `$R_{3}$`, `$I_{1}$` another.
            return not named.whole and not _is_given(name, named, written) and (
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
_POINT_WITH_A_BAR = re.compile(r"([^\W\d_]'*) ?= ?\((-?\d+/-?\d+)\)")
_AUTHOR_POINT = re.compile(r"([^\W\d_]'*) ?=? ?\([^()]*[,;|/][^()]*\)")


def _point_in(answer: str, prompt: str) -> re.Match[str] | None:
    """`P=(5|-2)`, and `P=(5/-2)` where the prompt writes a point so."""
    return _POINT.fullmatch(answer) or (
        _POINT_WITH_A_BAR.fullmatch(answer) if _WRITES_WITH_A_BAR.search(prompt) else None
    )


def points_in(answers: Iterable[str]) -> frozenset[str]:
    """The names an author gives the asked point in some normalized answers (`D(7/7)`)."""
    found = (_AUTHOR_POINT.fullmatch(answer) for answer in answers)
    return frozenset(match.group(1) for match in found if match)


def _is_point(answer: re.Match[str], named: _Named, by_author: frozenset[str]) -> bool:
    """Whether an answer names a point of the prompt, and not one it gives another place:
    `$P(2|-7)$` is not its own mirror image. Where the author names the asked one, no other
    point of the prompt will do."""
    if by_author and answer.group(1) not in by_author and any(
        name == answer.group(1) for name, _at in named.points
    ):
        return False
    place = _canonical(answer.group(2).replace("|", ","))
    return not named.points or any(
        name == answer.group(1) and at in {"", place} for name, at in named.points
    )


def names_in(answers: Iterable[str]) -> frozenset[tuple[str, ...]]:
    """The letters each of some normalized answers names its values by, in their order; not
    of an answer that names a value by more (`a+b=4`)."""
    found = set()
    for answer in answers:
        items = [_NAMED_VALUE.fullmatch(item.strip()) for item in answer.split(";")]
        if all(items):
            found.add(tuple(item.group(1).replace("_", "") for item in items if item))
    return frozenset(found)


def allows(
    answer: str,
    prompt: str,
    by_author: frozenset[tuple[str, ...]] = frozenset(),
    written: frozenset[str] = frozenset(),
    points: frozenset[str] = frozenset(),
) -> bool:
    """Whether every letter an answer names a value by can be what the prompt asks for,
    or is one the author lists. `written` are the names as the pupil typed them, `points`
    those the author gives the asked point."""
    named = _read(prompt)
    if (point := _point_in(answer.lower(), prompt)) is not None:
        return _is_point(point, named, points)
    names = [name.replace("_", "") for name in _ANY_NAME.findall(answer.lower())]
    if set(names) in map(set, by_author) or _author_order(names, by_author) is not None:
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


def _solution(name: str) -> str:
    """The other solution may be `x`, `x1` or `x2`, whichever the author lists beside `k`."""
    return re.sub(r"^x[12]$", "x", name)


def _author_order(
    names: list[str], by_author: frozenset[tuple[str, ...]]
) -> tuple[str, ...] | None:
    """The one order in which the author lists some different names, as `_solution` has them."""
    plain = {_solution(name) for name in names}
    if len(plain) != len(names) or len(names) < 2:
        return None
    orders = {order for listed in by_author
              if set(order := tuple(map(_solution, listed))) == plain}
    return orders.pop() if len(orders) == 1 else None


def unnamed(
    answer: str,
    prompt: str,
    by_author: frozenset[tuple[str, ...]] = frozenset(),
    written: frozenset[str] = frozenset(),
    points: frozenset[str] = frozenset(),
) -> str | None:
    """A normalized answer whose every value has a letter, with the letters left out
    (`x=20;y=30` is `20;30`) and the values in the order the prompt names them; `None`
    for any other answer and for a letter that names something else."""
    items = [_NAMED_VALUE.fullmatch(item) for item in answer.split(";")]
    if not all(items) or not allows(answer, prompt, by_author, written, points):
        return None
    values = [(item.group(1).replace("_", ""), item.group(2)) for item in items if item]
    names = [name for name, _value in values]
    if len(set(names)) == len(names) > 1:
        order = next(
            (order for order in reversed(_read(prompt).orders) if set(names) <= set(order)), None
        )
        if (listed := _author_order(names, by_author)) is not None:
            values.sort(key=lambda value: listed.index(_solution(value[0])))
        elif order is not None:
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


def _by_name(answer: str, prompt: str) -> str | None:
    """A list whose values have longer names (`EC=7;BF=13`, `A'B'=7;∠A'=40°`), in the order
    in which one sentence of the prompt asks for exactly these."""
    items = [item.partition("=")[::2] for item in answer.split(";")]
    names = [_canonical(name) for name, _value in items]
    if len(items) < 2 or not all(names) or any("=" in value or not value for _name, value in items):
        return None
    for sentence in reversed(_SENTENCE.split(prompt)):
        if not re.search(r"\b(?:berechne|bestimme|gib|ermittle|wie|welche\w*)\b", sentence, re.IGNORECASE):
            continue
        asked = [_spellings(formula) for formula in re.findall(_FORMULA, sentence)]
        places = [[at for at, spelled in enumerate(asked) if name in spelled] for name in names]
        if len(asked) == len(names) and sorted(places) == [[at] for at in range(len(asked))]:
            values = sorted(zip(places, items, strict=True))
            return ";".join(value for _place, (_name, value) in values)
    return None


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


_ANGLE_LETTERS = frozenset("αβγδεφθ")
_GREEK_WORD = re.compile(rf"(?:^|(?<=;))({'|'.join(sorted(_GREEK, key=len, reverse=True))})(?=(?:_\w)?'?=)")


def _chain(
    answer: str, prompt: str, names: frozenset[str], named: _Named, written: frozenset[str]
) -> Iterator[str]:
    """`OP²=1+9=10` without the asked name, and `CD=AB=7` where the prompt gives `AB=7`."""
    first, *rest = re.split(r"=(?![^()]*\))", answer)  # not at the sign in `P(X=2)`
    if len(rest) < 2 or ";" in answer or _canonical(first) not in names and not (
        re.fullmatch(r"[^\W\d_]_?\d*", first) and _may_be(first.replace("_", ""), named, written)
    ) and not (len(first) > 1 and named.quantity is not None and _canonical(first) in named.quantity.names):
        return
    if len(rest) == 2 and _canonical("=".join(rest)) in map(_canonical, re.findall(_FORMULA, prompt)):
        yield rest[1]
    elif re.match(r"[\d(√|-]", rest[0]):
        yield "=".join(rest)


# `Löse die Klammer auf: $-(2x-3y+1)$.`: one expression to be written another way.
_INSTRUCTION = re.compile(r"(?:^|[.?!]\s+)(?!Gegeben|Es |Sei )[A-ZÄÖÜ][^$.?!:]*:\s*\$([^$=]+)\$\s*(?:\.|$)")


def _worked_out(answer: str, prompt: str) -> Iterator[str]:
    """`-(2x-3y+1)=-2x+3y-1` without the expression the prompt gives to be worked out."""
    given, equals, result = answer.partition("=")
    if not equals or "=" in result or len(re.findall(_FORMULA, prompt)) != 1:
        return
    expression = _INSTRUCTION.search(prompt)
    if expression is not None and _canonical(given) == _canonical(expression.group(1)) != "":
        yield result


# `v_1'=-2`, `g'=2.5`: a prime for the value after or elsewhere.
_PRIMED = re.compile(r"([^\W\d_])((?:_?[^\W_])?)'=(.+)")
_AFTER_OR_ELSEWHERE = re.compile(r"\b(?:danach|nachher|dort|jetzt|nun|neue?n?|beobachter\w*)\b|\bpotential hat \$[A-Z]\$ dann\b", re.IGNORECASE)


# The one who receives the waves is the observer named before.
_RECEIVES = re.compile(r"\b(?:empfängt|hört|misst) er\b", re.IGNORECASE)


def _last_question(prompt: str) -> str:
    return next(part for part in reversed(_SENTENCE.split(prompt)) if not part.startswith("(") or part == prompt)


def _asks_after_or_elsewhere(prompt: str) -> bool:
    question = _last_question(prompt)
    return bool(asked_form.asked_units(prompt)) and (
        _AFTER_OR_ELSEWHERE.search(question) is not None
        or _RECEIVES.search(question) is not None and "Beobachter" in prompt
    )


def _primed(answer: str, prompt: str, named: _Named) -> str | None:
    """The value of a physical quantity whose usual letter has a prime, where the question asks
    for the one after a change, elsewhere or for another observer. Not where the prompt has a
    prime itself, for `A'` is not `A` there."""
    around = re.fullmatch(r"(?:2 ?(?=p))?([upcl])'=(.+)", answer)
    if around is not None and re.search(r"\bumfang (?:von|des \w+) \$(?:[A-Z]')+\$", prompt, re.IGNORECASE):
        return around.group(2)  # the perimeter of `$A'B'C'D'$`
    match = _PRIMED.fullmatch(re.sub(r"^([^\W\d_])'(_?\d)=", r"\1\2'=", answer))  # `v'_1`
    quantity = named.quantity
    if match is None or quantity is None or named.asked or re.search(r"['’′]|\\prime", prompt):
        return None
    if not _asks_after_or_elsewhere(prompt):
        return None
    question = _last_question(prompt)
    letter, index = match.group(1), match.group(2).lstrip("_")
    if quantity.length:
        # The length another observer measures; a distance walked `jetzt` has no prime.
        fits = "eobachter" in question and letter in "lsdxhr" and letter not in quantity.others | (named.letters - named.given)
    else:
        fits = letter in quantity.names
    if not fits or index and not index.isdigit() and letter + index not in quantity.names:
        return None
    return match.group(3) if not named.index or index in {"", named.index} else None


_SQUARED = re.compile(r"(?:[^\W\d_]_?\d?|([^\W\d_]{2}))\^2=(.+)")


def _squared(answer: str, prompt: str, named: _Named) -> str | None:
    """The value of `c^2=49` where the square of a side is asked for."""
    match = _SQUARED.fullmatch(answer)
    if match is None or not named.square:
        return None
    segments = {run.lower() for run in re.findall(r"\$([A-Z]{2})\$", prompt)}
    ends = match.group(1)
    return match.group(2) if ends is None or not segments or {ends, ends[::-1]} & segments else None


def is_the_letter_of(name: str, prompt: str) -> bool:
    """Whether a letter is one the quantity a prompt asks for usually has, with an index or
    without: `P` for a power, `h` for a height. No unknown, no count and no plain number."""
    named = _read(prompt)
    letter, index = name[:1], name[1:].lstrip("_")
    if named.asked:
        return name.replace("_", "") in named.asked and letter not in "xyz"
    if named.quantity is None or named.quantity in (_COUNT, _PARTICLES) or "zahl" in named.quantity.names:
        return False
    if named.quantity.length:
        return name in named.quantity.names or letter in "abdhlrsx" and letter not in named.quantity.others
    return letter + index in named.quantity.names or (
        letter in named.quantity.names and letter + index not in named.letters | named.given
    )


def takes_half_perimeter(prompt: str) -> bool:
    """Whether a perimeter is asked for and `p` is free: Italian schools write it `2p`, for `p`
    is half of it."""
    named = _read(prompt)
    return named.quantity is not None and "perimetro" in named.quantity.names and "p" not in named.letters


_IN_BARS = re.compile(r"\|([^|=]+)\|=(.+)")


def adds_bars(answer: str, prompt: str) -> bool:
    """Whether an answer puts bars around what the prompt asks for without them: `|x|=5`
    does not say what `x` is, and `|ab|=-15` is false. `|AB|` is the length `AB`."""
    match = _IN_BARS.fullmatch(answer)
    if match is None:
        return False
    if match.group(2).startswith("-"):
        return True
    name = _canonical(match.group(1))
    named = _read(prompt)
    segments = {run.lower() for run in re.findall(r"[A-Z]'?[A-Z]'?", prompt)}
    return (
        name in named.asked
        and f"|{name}|" not in named.asked
        and name not in segments
        and re.search(r"betrag|länge|vektor|kraft\b|\\vec|elemente|[∪∩]", prompt, re.IGNORECASE) is None
    )


_IS = re.compile(
    r" (?:ist gleich|ist|beträgt|misst|heisst|is equal to|is|equals|measures|est égale? à|est"
    r"|vaut|mesure|è uguale a|è|vale|misura) "
)
_WORD_AND_VALUE = re.compile(r"([^\W\d_]{3,}(?: [^\W\d_]+)?)(?: |: ?)(-?\d[^=:;]*)")
_ARTICLE = re.compile(r"^(?:(?:der|die|das|the|le|la|il|lo) |l')")


def readings(
    answer: str,
    prompt: str,
    written: frozenset[str] = frozenset(),
    points: frozenset[str] = frozenset(),
) -> Iterator[str]:
    """The value of a normalized answer that names it the way the prompt does."""
    named = _read(prompt)
    if (point := _point_in(answer, prompt)) is not None:
        if _is_point(point, named, points):
            yield f"({point.group(2)})"
        return
    names = named.asked | named.also
    spelled = _GREEK_WORD.sub(lambda match: _GREEK[match.group(1)], answer)
    letters = set(re.findall(r"(?:^|(?<=;))([^\W_])(?:_?\w)?'?=", spelled))
    if spelled != answer and (
        letters <= names or named.quantity is not None and letters <= named.quantity.names or letters <= _ANGLE_LETTERS and may_be_degrees(prompt)
    ):
        yield spelled  # `alpha=110°`
    if "w" not in named.letters and "W" not in written and re.match(r"w=", answer) and "ω" in (
        named.asked or (named.quantity.names if named.quantity is not None else ())
    ):
        yield f"ω{answer[1:]}"  # as a keyboard writes it; `W` is a work
    yield from _chain(answer, prompt, names, named, written)
    yield from _worked_out(answer, prompt)
    for value in (
        _in_place(answer, named), _by_name(answer, prompt), _written_in_full(answer, prompt, named),
        _primed(answer, prompt, named), _squared(answer, prompt, named),
    ):
        if value is not None:
            yield value
    if named.quantity is not None and "wahrscheinlichkeit" in named.quantity.asked.pattern:
        # The event has no name in the prompt.
        names = names | ({f"p({letter.lower()})" for letter in "AE" if not re.search(rf"\b{letter}\b", prompt)}
                         if not named.letters else set())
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
    said = _WORD_AND_VALUE.fullmatch(answer)
    if said is not None and _canonical(said.group(1)) in names:
        yield said.group(2)  # `Minimum 8`, `Tiefe: 3000 m`
    value, equals, name = answer.partition("=")
    if equals and re.match(r"-?\d", value) and _canonical(name) in named.asked:
        yield value


# --- degrees ------------------------------------------------------------------------

_NO_ANGLE = re.compile(
    r"\bwie (?:lang|weit|hoch)\b|\b(?:flächeninhalt|fläche|abstand|quadrat|volumen|amplitude"
    r"|bogenmass|bruchteil|verhältnis|absolute temperatur)\b|\$[^$]*\\(?:sin|cos|tan)\b|\btangens\b|\b(?:ko)?sinus\b",
    re.IGNORECASE,
)
# What a question has to ask for; an angle it gives (`mit Zentriwinkel 60°`) is none.
_ASKS_ANGLE = re.compile(
    r"winkel|\bgrad\b|temperatur|dreh|rotation|neigung|\\angle|∠|celsius"
    r"|\\(?:alpha|beta|gamma|delta|varphi|phi|theta)\b|[αβγδφθ]",
    re.IGNORECASE,
)
_GIVEN_ANGLE = re.compile(r"\w*winkel\w* (?:von |ist |=)?\$?\d+[^\s?]*", re.IGNORECASE)
_IN_DEGREES = re.compile(r"\b(?:in|viele?) grad\b|\bgradzahl\b", re.IGNORECASE)


def _of_an_angle(letter: str, prompt: str) -> bool:
    """Whether a letter stands in the size of an angle: `$\\angle A=2x$`, `$x^{\\circ}$`."""
    letters = rf"(?<![A-Za-z\\]){letter}(?![A-Za-z])"
    return any(
        re.search(letters, formula, re.IGNORECASE)
        and re.search(r"\\angle|∠|\\circ|°|\\(?:alpha|beta|gamma|delta)\b|[αβγδ]", formula)
        for formula in re.findall(_FORMULA, prompt)
    ) or re.search(rf"winkel[^.?!$]*(?:\$[^$]*\$[^.?!$]*){{0,3}}\$[^$]*{letters}", prompt, re.IGNORECASE) is not None


def may_be_degrees(prompt: str) -> bool:
    """Whether a value a prompt asks for can be an angle or a temperature."""
    named = _read(prompt)
    if named.quantity is not None and named.quantity.names.isdisjoint({"zahl", "mittelwert"}):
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
    if _IN_DEGREES.search(prompt) or re.search(r"(?<!absolute )(?<!absoluten )\b\w*temperatur", question, re.I):
        return True
    if _NO_ANGLE.search(question) and not re.search(r"\bgrad\b", question, re.I):
        return False
    letters = [name[0] for name in named.asked if re.fullmatch(r"[a-z]\d?", name)]
    if letters:
        return any(_of_an_angle(letter, prompt) for letter in letters)
    return _ASKS_ANGLE.search(_GIVEN_ANGLE.sub("", question)) is not None

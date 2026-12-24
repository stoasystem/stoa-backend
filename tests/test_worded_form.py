"""An answer said in words (`stoa.services.worded_form`, #772): each rule with the
answers it is there for and the answers that have to stay wrong."""

from __future__ import annotations

import pytest

from stoa.services import worded_form
from test_asked_form import right, row

COMMAS = row(
    "Wie viele Kommas fehlen im Satz? Satz: Lena und Luca gehen spazieren.",
    "0",
    en="How many commas are missing in the sentence? Sentence: Lena und Luca gehen spazieren.",
    fr="Combien de virgules manque-t-il dans la phrase ? Phrase : Lena und Luca gehen spazieren.",
    it="Quante virgole mancano nella frase? Frase: Lena und Luca gehen spazieren.",
)
MULTIPLE = row(
    "Das Wievielfache von (1, 2) ist der Vektor (2, 4)?",
    "2",
    en="The vector (2, 4) is how many times (1, 2)?",
    fr="Le vecteur (2 ; 4) est combien de fois (1 ; 2) ?",
    it="Il vettore (2; 4) è quante volte (1; 2)?",
)
PART = row(
    "Ein Kreis wird in 4 gleiche Teile geteilt, 3 werden angemalt. Welcher Bruchteil des "
    "Kreises ist angemalt?",
    "3/4",
    en="A circle is split into 4 equal parts and 3 are coloured. What fraction of the circle "
    "is coloured?",
)
SEEDS = row(
    "Die relative Häufigkeit liegt um 0.95. Schätze damit, wie viele von 2000 Samen ungefähr "
    "keimen.",
    "1900",
    "1900 Samen",
)
LINES = row(
    "Zu wie vielen Geraden der Ebene $E$ muss $g$ mindestens parallel sein, damit $g$ parallel "
    "zu $E$ ist?",
    "1",
    en="To at least how many lines of the plane $E$ must $g$ be parallel?",
    fr="À combien de droites du plan $E$, au minimum, $g$ doit-elle être parallèle ?",
    it="A quante rette del piano $E$, come minimo, deve essere parallela $g$?",
)
EDGES = row(
    "Wie viele Ecken, Kanten und Flächen hat ein Quader? (durch ein Semikolon getrennt)",
    "8; 12; 6",
    "8, 12 und 6",
    "8; 12 und 6",
)
BOOKS = row("Welche Werte kann $x$ annehmen? (aufsteigend)", "5; 6", "x=5 oder x=6", "5 oder 6")
COLUMN = row("Punkt $A$ hat das Zahlenpaar (6, 2). In welcher Spalte liegt Punkt $A$?", "6")
REDUCED = row("Berechne $5^{0} + 2^{-2}$ und gib das Ergebnis als vollständig gekürzten Bruch an.", "5/4")


@pytest.mark.parametrize(
    "answer",
    ["keine", "keines", "kein Komma", "keine Kommas", "none", "no commas", "aucune",
     "aucune virgule", "nessuna", "nessuna virgola"],
)
def test_none_is_zero_where_things_are_counted(answer: str) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert right(answer, COMMAS, locale)


def test_none_is_no_value_and_no_other_number() -> None:
    for prompt in (
        "Wie gross ist $a\\cdot b$?",
        "Rechne: $3 - 3 = ?$",
        "Um wie viele Zentimeter ist die Seite länger?",
        "Wie viele Kinder hat die Klasse? Es sind 12. Wie gross ist die Differenz?",
    ):
        assert not right("keine", row(prompt, "0"))
        assert not right("none", row(prompt, "0"))
    assert not right("keine Punkte", COMMAS)
    assert not right("keine", row("Wie viele Kommas fehlen im Satz?", "1"))


@pytest.mark.parametrize(
    "answer",
    ["das Zweifache", "zweifach", "das Doppelte", "2-fache", "das 2-Fache", "zweimal", "double",
     "le double", "il doppio", "two times"],
)
def test_a_multiple_in_words(answer: str) -> None:
    assert right(answer, MULTIPLE)
    assert right(answer, MULTIPLE, "fr")


def test_another_multiple_or_another_question_stays_wrong() -> None:
    for answer in ("das Dreifache", "triple", "die Hälfte", "3-fache"):
        assert not right(answer, MULTIPLE)
    assert not right("das Doppelte", row("Wie viele Personen sind es?", "2"))
    assert not right("double", row("How many people are there?", "2"))


@pytest.mark.parametrize(
    "answer",
    ["drei Viertel", "3 Viertel", "dreiviertel", "three quarters", "three-quarters",
     "three fourths", "trois quarts", "tre quarti", "3/4 des Kreises", "drei Viertel des Kreises",
     "three quarters of the circle", "sechs Achtel"],
)
def test_a_fraction_in_words(answer: str) -> None:
    assert right(answer, PART)
    assert right(answer, PART, "en")


@pytest.mark.parametrize(
    "answer", ["zwei Viertel", "drei Achtel", "fünf Achtel", "drei", "Viertel", "3/4 der Schnur"]
)
def test_another_fraction_in_words_stays_wrong(answer: str) -> None:
    assert not right(answer, PART)


def test_half_and_words_the_prompt_itself_gives() -> None:
    half = row("Welcher Bruchteil des Blattes ist angemalt?", "1/2")
    for answer in ("die Hälfte", "ein halb", "half", "one half", "la moitié", "la metà"):
        assert right(answer, half)
    copied = row("Welcher Bruch ist «drei Viertel»? Welcher Bruch ist gemeint: drei Viertel?", "3/4")
    assert not right("drei Viertel", copied)
    assert not right("drei Viertel", row("Schreibe drei Viertel als Bruch.", "3/4"))
    assert not right("drei Viertel", row("Schreibe 3 Viertel als Bruch.", "3/4"))
    # A calculated fraction may be written in words too.
    assert right("drei Viertel", row("Berechne: 1/4 + 2/4", "3/4"))


@pytest.mark.parametrize(
    "answer",
    ["etwa 1900", "ca. 1900", "ca 1900", "ungefähr 1900", "rund 1900", "about 1900", "~1900",
     "≈ 1900", "environ 1900", "circa 1'900", "etwa 1900 Samen"],
)
def test_about_where_the_asked_value_is_approximate(answer: str) -> None:
    assert right(answer, SEEDS)
    assert not right(answer.replace("9", "8"), SEEDS)


@pytest.mark.parametrize(
    "prompt",
    [
        "Ein Schulpult ist etwa 7 dm hoch. Wie viele Zentimeter sind das?",
        "Wie viele Zentimeter hoch ist ein etwa 7 dm hohes Pult?",
        "Wie viele Meter ist der Blitz etwa entfernt? (nur die Zahl)",
        "Wie viele Zentimeter sind 7 dm?",
    ],
)
def test_about_stays_wrong_for_an_exact_value(prompt: str) -> None:
    assert not right("etwa 70", row(prompt, "70"))
    assert not right("~70", row(prompt, "70"))


@pytest.mark.parametrize(
    "answer",
    ["mindestens einer", "at least one", "au moins une", "almeno una", "genau eine", "exactly one",
     "eine einzige Gerade", "a single line", "une seule droite", "una sola retta", "uno solo"],
)
def test_exactly_and_the_qualifier_the_prompt_asks_for(answer: str) -> None:
    assert right(answer, LINES)


def test_a_qualifier_the_prompt_does_not_ask_for_stays_wrong() -> None:
    assert not right("höchstens eine", LINES)
    assert not right("mindestens zwei", LINES)
    points = row("Wie viele Schnittpunkte haben die Geraden?", "1")
    assert right("genau einen", points)
    assert not right("mindestens einen", points)
    assert not right("höchstens einen", points)
    buses = row(
        "In jeden Bus passen höchstens 45 Personen. Wie viele Busse müssen mindestens gemietet "
        "werden?",
        "4",
    )
    assert right("mindestens 4", buses)
    assert right("at least 4", buses)
    assert not right("höchstens 4", buses)
    assert not right("höchstens 5", row("Wie viele gerade Zahlen sind höchstens 10?", "5"))


@pytest.mark.parametrize("answer", ["8, 12 und 6", "8, 12 and 6", "8, 12 et 6", "8; 12 e 6"])
def test_a_list_joined_by_and(answer: str) -> None:
    assert right(answer, EDGES)


@pytest.mark.parametrize("answer", ["8, 6 and 12", "8 and 12", "8, 12 or 6", "8, 12 and 7"])
def test_another_order_or_an_or_that_is_not_listed_stays_wrong(answer: str) -> None:
    assert not right(answer, EDGES)


def test_and_for_the_semicolon_a_prompt_asks_for() -> None:
    asks = row("Wie viele sind es? (durch ein Semikolon getrennt)", "16; 8")
    assert right("16 and 8", asks)
    assert not right("8 and 16", asks)
    assert not right("16 or 8", asks)
    assert not right("16 and 8", row("Wie viele sind es?", "16; 8"))


def test_or_counts_where_the_author_lists_oder() -> None:
    for answer in ("x=5 or x=6", "x=5 ou x=6", "x=5 o x=6", "5 or 6"):
        assert right(answer, BOOKS)
    assert not right("x=5 or x=7", BOOKS)
    assert not right("x=5 and x=6", BOOKS)


@pytest.mark.parametrize(
    "answer",
    ["6. Spalte", "die 6. Spalte", "in Spalte 6", "sechste", "in der sechsten Spalte", "6th",
     "the 6th column", "sixth column", "6e colonne", "6ª colonna", "sesta colonna"],
)
def test_the_column_by_its_place(answer: str) -> None:
    assert right(answer, COLUMN)


@pytest.mark.parametrize("answer", ["6. Zeile", "row 6", "5. Spalte", "fünfte", "6a", "6. Punkt"])
def test_a_row_or_another_column_stays_wrong(answer: str) -> None:
    assert not right(answer, COLUMN)


def test_an_ordinal_only_answers_which_column() -> None:
    assert not right("sechste", row("Wie viele Personen sind es?", "6"))


def test_a_mixed_number_for_a_reduced_fraction() -> None:
    assert right("1 1/4", REDUCED)
    negative = row("Schreibe das Ergebnis als vollständig gekürzten Bruch.", "-19/12", "m=-19/12")
    assert right("-1 7/12", negative)
    assert right("−1 7/12", negative)
    assert right("m = -1 7/12", negative)
    assert not right("1 7/12", negative)


@pytest.mark.parametrize("answer", ["1 2/8", "0 5/4", "1 5/4", "1 1/3", "2 1/4", "1 0/4", "1 1/0"])
def test_an_unreduced_or_another_mixed_number_stays_wrong(answer: str) -> None:
    assert not right(answer, REDUCED)


def test_a_mixed_number_where_the_prompt_does_not_take_one() -> None:
    assert not right(
        "1 1/4", row("Gib das Ergebnis als unechten, vollständig gekürzten Bruch an.", "5/4")
    )
    assert not right("1 1/4", row("Gib das Ergebnis als Bruch an.", "5/4"))
    assert not right("1 1/4", row("Berechne als Dezimalzahl.", "1.25"))
    # Written down from the prompt.
    assert not right("1 1/4", row("Wie viel sind $1\\frac{1}{4}$?", "5/4"))


def test_options_are_judged_as_they_stand() -> None:
    assert not right("keine", {**COMMAS, "options": ["0", "keine"]})
    assert worded_form.readings("5", ["Wie viele Kommas fehlen?"]) == []


@pytest.mark.parametrize(
    "answer",
    ["minus 9", "Minus neun", "negative 9", "moins 9", "meno 9", "–9", "minus 9 Meter", "–9 m",
     "minus 9 m"],
)
def test_a_minus_in_words_or_as_a_dash(answer: str) -> None:
    below = row("Wie schreibt sie die Stelle (in m)?", "-9")
    assert right(answer, below)
    assert not right(answer, row("Wie schreibt sie die Stelle (in m)?", "9"))


def test_a_dash_between_two_numbers_is_no_sign() -> None:
    assert not right("3 – 5", row("Berechne.", "3-5"))


@pytest.mark.parametrize("answer", ["75 Prozent", "75 percent", "75 pour cent", "75 per cento"])
def test_percent_in_words_where_the_sign_is_listed(answer: str) -> None:
    assert right(answer, row("Wie wahrscheinlich ist das?", "3/4", "75%"))
    assert not right(answer, row("Wie wahrscheinlich ist das?", "3/4"))


def test_the_prompts_own_preposition_and_more() -> None:
    more = row(
        "Um wie viele Kinder ist die Säule A höher als B?", "6",
        en="By how many children is column A higher than B?",
        fr="De combien d'enfants la colonne A dépasse-t-elle B ?",
        it="Di quanti bambini la colonna A supera B?",
    )
    for answer in ("um 6", "Um 6 Kinder", "6 Kinder mehr", "by 6 children", "de 6 enfants", "di 6 bambini"):
        assert right(answer, more)
    for answer in ("6 Kinder weniger", "aus 6 Kindern", "um 7", "um 6 Hunde"):
        assert not right(answer, more)
    tiles = row("Aus wie vielen Plättchen besteht Figur 120?", "718")
    assert right("aus 718 Plättchen", tiles)
    assert not right("um 718", tiles)


@pytest.mark.parametrize("answer", ["2 · 6 = 12", "2 x 6 = 12", "2*6=12", "15 - 3 = 12", "24 : 2 = 12", "(1+2)·4=12"])
def test_a_true_calculation_counts_by_its_result(answer: str) -> None:
    assert right(answer, row("Wie gross ist das Produkt?", "12"))


@pytest.mark.parametrize("answer", ["2·6=13", "2·7=12", "6+6", "12+0=12=12", "12:0=12", "2·6=12 Hunde"])
def test_a_false_calculation_stays_wrong(answer: str) -> None:
    assert not right(answer, row("Wie gross ist das Produkt?", "12"))


def test_quotation_marks_latex_and_the_clock() -> None:
    word = row("Ergänze das Hilfsverb.", "wird")
    for answer in ("«wird»", '"wird"', "„wird“", "“wird”"):
        assert right(answer, word)
    assert not right("«wurde»", word)
    for answer in ("$\\frac{5}{4}$", "\\frac{5}{4}", "$5/4$"):
        assert right(answer, row("Berechne.", "5/4"))
    clock = row("Wie viel Uhr ist es?", "21:45")
    assert right("21 Uhr 45", clock)
    assert not right("21 Uhr 15", clock)
    assert right("55 kg und 500 g", row("Wie schwer ist es?", "55.5", "55 kg 500 g"))
    assert right("drei Mal", row("Wie oft?", "3", "3 mal"))


def test_about_a_rounded_result() -> None:
    assert right("≈ 3.14", row("Runde 3.14159 auf 0.01 genau.", "3.14"))
    assert right("ca. 37.68", row("Wie gross ist die Fläche? Rechne mit $\\pi \\approx 3.14$.", "37.68"))
    assert not right("ca. 3.1", row("Runde 3.14159 auf 0.01 genau.", "3.14"))

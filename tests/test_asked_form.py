"""An answer that names what the prompt asks for (`stoa.services.asked_form`, #772).

The prompts are those of real exercises. Each rule has the answers it is there for
and the answers that have to stay wrong.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services import answer_judging, asked_form, exercise_localization


def row(prompt: str, key: str, *accepted: str, **translated: str) -> dict[str, Any]:
    return {
        "type": "text_input",
        "prompt": prompt,
        "correct_answer": key,
        "accepted_answers": list(accepted),
        "translations": {
            locale: {"prompt": text, "correct_answer": key, "accepted_answers": []}
            for locale, text in translated.items()
        },
    }


def right(answer: str, exercise: dict[str, Any], locale: str = "de") -> bool:
    shown = exercise_localization.localized(exercise, locale)
    return answer_judging.judge_challenge(answer, shown, locale=locale)


PERSONS = row(
    "Schicht $A$ hat 50 Personen. Wie viele Personen werden aus Schicht $A$ gezogen?",
    "5",
    en="Stratum $A$ has 50 people. How many people are drawn from stratum $A$?",
    fr="La strate $A$ compte 50 personnes. Combien de personnes tire-t-on dans la strate $A$ ?",
    it="Lo strato $A$ conta 50 persone. Quante persone si estraggono dallo strato $A$?",
)
COMMON_POINT = row(
    "Zwei Kreise haben beide den Radius 3. Wie viele gemeinsame Punkte haben sie?",
    "1",
    en="Two circles both have radius 3. How many common points do they have?",
    fr="Deux cercles ont tous deux un rayon de 3. Combien de points communs ont-ils ?",
    it="Due circonferenze hanno entrambe raggio 3. Quanti punti in comune hanno?",
)
PERIMETER = row(
    "Ein Dreieck hat einen Schenkel von 5 cm. Wie viele Zentimeter beträgt sein Umfang?",
    "13",
    "13 cm",
    en="A triangle has a leg of 5 cm. What is its perimeter in centimetres?",
    fr="Un triangle a un côté de 5 cm. Combien de centimètres mesure son périmètre ?",
    it="Un triangolo ha un lato di 5 cm. Quanti centimetri misura il suo perimetro?",
)
AREA = row(
    "Ein Parallelogramm hat die Höhe 5 cm. Wie viele cm² beträgt sein Flächeninhalt?",
    "45",
    "45 cm²",
    en="A parallelogram has a height of 5 cm. What is its area in cm²?",
    fr="Un parallélogramme a une hauteur de 5 cm. Quelle est son aire en cm² ?",
    it="Un parallelogramma ha altezza 5 cm. Quanti cm² misura la sua area?",
)


# --- the counted noun -----------------------------------------------------------


@pytest.mark.parametrize(
    ("locale", "answer"),
    [
        ("de", "5 Personen"), ("de", "fünf Personen"), ("de", "5 personen."),
        ("en", "5 people"), ("en", "five people"), ("fr", "5 personnes"),
        ("it", "5 persone"), ("it", "cinque persone"),
        # The stored language and the other languages of the exercise count too.
        ("en", "5 Personen"), ("de", "5 people"),
    ],
)
def test_the_counted_noun_may_follow_the_number(locale: str, answer: str) -> None:
    assert right(answer, PERSONS, locale)


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
@pytest.mark.parametrize(
    "answer",
    [
        "5 Hunde", "5 Schichten", "5 Kinder", "5 dogs", "5 cm", "5 %", "4 Personen",
        "50 Personen", "-5 Personen", "Personen", "5 5 Personen", "5 Person",
        "nicht 5 Personen", "5 Personen und 3 Hunde",
    ],
)
def test_another_noun_or_number_stays_wrong(locale: str, answer: str) -> None:
    assert not right(answer, PERSONS, locale)


@pytest.mark.parametrize(
    ("locale", "answer"),
    [
        ("de", "1 Punkt"), ("de", "ein gemeinsamer Punkt"), ("de", "einen Punkt"),
        ("de", "1 Punkte"), ("en", "1 point"), ("en", "one common point"),
        ("fr", "1 point"), ("fr", "un point commun"), ("it", "1 punto"),
        ("it", "un punto in comune"),
    ],
)
def test_one_takes_the_singular(locale: str, answer: str) -> None:
    assert right(answer, COMMON_POINT, locale)


@pytest.mark.parametrize(
    ("prompt", "key", "answers", "wrong"),
    [
        (
            "Wie viele Schülerinnen und Schüler hat die Schule?", "2400",
            ["2400 Schülerinnen und Schüler", "2400 Schüler", "2'400 Schülerinnen"],
            ["2400 Schulen", "2400 Lehrerinnen"],
        ),
        (
            "Wie viele Äpfel und Birnen liegen im Korb?", "7",
            ["7 Äpfel und Birnen"], ["7 Äpfel", "7 Birnen"],
        ),
        (
            "Wie viele der reellen Zahlen $-2$; 0; $\\pi$ sind rational?", "2",
            ["2 Zahlen"], ["2 Brüche"],
        ),
        ("Wie viele echte Teilmengen hat {1}?", "1", ["1 Teilmenge"], ["1 Menge"]),
        ("Aus wie vielen Würfeln besteht die Burg?", "8", ["8 Würfel"], ["8 Quadrate"]),
        (
            "Wie viele Kilogramm Äpfel hat Familie Keller gepflückt?", "55.5",
            ["55,5 Kilogramm", "55.5 kg Äpfel"], ["55.5 Äpfel", "55.5 Gramm", "55.5 g"],
        ),
        (
            "How many Hebungen (stressed syllables) does the line have?", "4",
            ["4 Hebungen", "4 stressed syllables"], ["4 lines", "4 syllables"],
        ),
        (
            "By how many thousand francs does the mean rise?", "3",
            ["3 thousand francs"], ["3 francs", "3 CHF"],
        ),
        (
            "Combien y a-t-il de poignées de main ?", "28",
            ["28 poignées de main", "28 poignées"], ["28 mains", "28 personnes"],
        ),
        ("Quanti sono i numeri pari positivi?", "5", ["5 numeri", "5 numeri pari"], ["5 pari"]),
    ],
)
def test_the_noun_is_read_from_the_prompt(
    prompt: str, key: str, answers: list[str], wrong: list[str]
) -> None:
    for answer in answers:
        assert right(answer, row(prompt, key)), answer
    for answer in wrong:
        assert not right(answer, row(prompt, key)), answer


@pytest.mark.parametrize(
    ("prompt", "answer"),
    [
        ("Wie viele davon werden aus Schicht $B$ gezogen?", "5 Schichten"),
        ("Wie viele sind es nach 3 Tagen?", "5 Tage"),
        ("How many are left after the children go home?", "5 children"),
        # What is measured is not counted, and what a prompt quotes is not its question.
        ("Wie viel Arbeit verrichtet der Strom?", "5 Arbeit"),
        ("Zähle die Wörter in «Wie viele Hunde siehst du?»", "5 Hunde"),
    ],
)
def test_what_the_prompt_does_not_say_plainly_is_not_guessed(prompt: str, answer: str) -> None:
    assert not right(answer, row(prompt, "5"))


# --- the unit -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("locale", "answer"),
    [
        ("de", "13 Zentimeter"), ("de", "13cm"), ("en", "13 centimetres"),
        ("en", "13 centimeters"), ("fr", "13 centimètres"), ("it", "13 centimetri"),
    ],
)
def test_the_asked_unit_may_be_written_out(locale: str, answer: str) -> None:
    assert right(answer, PERIMETER, locale)


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
@pytest.mark.parametrize(
    "answer",
    [
        "13 Meter", "13 m", "13 mm", "0.13 m", "130 mm", "13 Quadratzentimeter", "13 cm²",
        "13 centimètres carrés", "14 Zentimeter", "13 Schenkel", "13 Umfang",
    ],
)
def test_another_unit_stays_wrong(locale: str, answer: str) -> None:
    assert not right(answer, PERIMETER, locale)


@pytest.mark.parametrize(
    ("locale", "answer"),
    [
        ("de", "45 Quadratzentimeter"), ("en", "45 square centimetres"),
        ("fr", "45 centimètres carrés"), ("it", "45 centimetri quadrati"), ("en", "45 cm2"),
    ],
)
def test_a_square_unit_may_be_written_out(locale: str, answer: str) -> None:
    assert right(answer, AREA, locale)


@pytest.mark.parametrize("answer", ["45 Zentimeter", "45 cm", "45 cm³", "45 Quadratmeter"])
def test_a_square_unit_is_not_its_plain_one(answer: str) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert not right(answer, AREA, locale)


@pytest.mark.parametrize(
    ("prompt", "key", "answers", "wrong"),
    [
        (
            "Wie gross ist die Feldstärke in N/C? (nur Zahl)", "3000",
            ["3000 N/C"], ["3000 N", "3000 C", "3000 C/N"],
        ),
        (
            "Wie viele Liter pro Tag verbraucht sie?", "15", [], ["15 Liter", "15 l"],
        ),
        (
            "Gib die Geschwindigkeit in m/s und in km/h an.", "15", [], ["15 m/s", "15 km/h"],
        ),
        # mHz and MHz are one word in lower case, so neither is read here.
        ("Auf wie viele MHz muss man ihn einstellen?", "15", [], ["15 mHz", "15 Hz"]),
        (
            "By how many percentage points did it rise?", "5",
            ["5 percentage points"], ["5 %", "5 points", "5 percent"],
        ),
        ("What percentage is that? Give a decimal.", "0.4", [], ["0.4 %", "40 %"]),
    ],
)
def test_which_unit_is_asked(
    prompt: str, key: str, answers: list[str], wrong: list[str]
) -> None:
    for answer in answers:
        assert right(answer, row(prompt, key)), answer
    for answer in wrong:
        assert not right(answer, row(prompt, key)), answer


# --- the name -------------------------------------------------------------------

SIDE = row(
    "Es ist $AD=4$ und $DE=AD$. Berechne die Länge von $AE$.",
    "8",
    en="If $AD=4$ and $DE=AD$, find the length of $AE$.",
    fr="Si $AD=4$ et $DE=AD$, calcule la longueur de $AE$.",
    it="Se $AD=4$ e $DE=AD$, calcola la lunghezza di $AE$.",
)
ANGLE = row(
    "Im Sehnenviereck $ABCD$ ist $\\angle A=70^{\\circ}$. Wie gross ist $\\angle C$? (in Grad)",
    "110",
    en="In the quadrilateral $ABCD$, $\\angle A=70^{\\circ}$. How large is $\\angle C$? (in degrees)",
    fr="Dans $ABCD$, $\\angle A=70^{\\circ}$. Combien mesure $\\angle C$ ? (en degrés)",
    it="Nel quadrilatero $ABCD$ $\\angle A=70^{\\circ}$. Quanto misura $\\angle C$? (in gradi)",
)


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
def test_the_asked_quantity_may_be_named(locale: str) -> None:
    for answer in ("AE=8", "AE = 8", "ae=8", "EA=8", "AE = acht"):
        assert right(answer, SIDE, locale), answer
    for answer in ("∠C=110°", "∠C = 110", "Winkel C = 110°", "∠C = 110 Grad"):
        assert right(answer, ANGLE, locale), answer


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
def test_another_name_stays_wrong(locale: str) -> None:
    for answer in ("AD=8", "DE=8", "AB=8", "AE=4", "AE=8 cm", "∠AE=8", "AE=8=8", "AEB=8"):
        assert not right(answer, SIDE, locale), answer
    for answer in ("∠A=110°", "∠D=110°", "∠ACB=110°", "∠C=70°", "∠C=110 cm", "∠C=110%"):
        assert not right(answer, ANGLE, locale), answer


@pytest.mark.parametrize(
    "prompt",
    [
        "Wie gross ist der Abstand des Punktes $C$ von der Geraden $AB$?",
        "Wie lang ist die Höhe auf $AB$?",
        "Wie gross ist der Radius des Kreises mit Durchmesser $AB$?",
        "Wie viele Punkte liegen auf $AB$?",
        "Wie lang ist $AB$ + $CD$?",
        "Wie lang ist $AB$ und $CD$?",
        "Wie gross ist der Umfang von $ABC$?",
    ],
)
def test_a_name_that_is_only_mentioned_is_not_the_asked_one(prompt: str) -> None:
    assert not right("AB=5", row(prompt, "5"))


def test_a_named_value_may_have_the_asked_unit() -> None:
    exercise = row("$AB=24$ cm. Wie lang ist $NB$? (in cm)", "18")
    assert right("NB = 18 cm", exercise)
    assert right("NB = 18 Zentimeter", exercise)
    assert not right("NB = 18 m", exercise)
    assert not right("AB = 18 cm", exercise)


# --- scientific notation ----------------------------------------------------------

POWER = row(
    "Ein Kran verrichtet in 10 s eine Arbeit von $5\\times 10^{4}$ J. "
    "Wie gross ist seine Leistung in W? (nur den Zahlenwert eingeben)",
    "5000",
    "5000 W",
)


@pytest.mark.parametrize(
    "answer",
    ["5·10^3", "5×10^3", "5·10³", "5*10^3", "5 x 10^3", "5,0·10^3", "50·10^2", "5·10^3 W",
     "5·10³ Watt"],
)
def test_scientific_notation_is_the_plain_number(answer: str) -> None:
    assert right(answer, POWER)


@pytest.mark.parametrize(
    "answer",
    ["5·10^4", "5·10^2", "5·10^-3", "6·10^3", "-5·10^3", "5·10^3 J", "5·10^3 kW", "5·103",
     "5+10^3", "5·10^3·2", "5·10^29", "5·10^999", "123456789·10^19"],
)
def test_another_power_or_unit_stays_wrong(answer: str) -> None:
    assert not right(answer, POWER)


def test_a_small_number_in_scientific_notation() -> None:
    assert right("2,5·10^-4", row("Wie gross ist die Länge in m?", "0.00025"))


def test_copying_the_power_the_prompt_shows_is_no_answer() -> None:
    exercise = row("Schreibe $5.2\\times 10^{4}$ als gewöhnliche Zahl.", "52000")
    assert right("52'000", exercise)
    for answer in ("5.2·10^4", "5,2×10⁴", "52·10^3"):
        assert not right(answer, exercise), answer
    assert not right("1·10^4", row("Berechne $10^{4}$.", "10000"))


def test_a_key_in_scientific_notation_still_wants_it() -> None:
    exercise = row("Schreibe 5000 in wissenschaftlicher Schreibweise.", "5·10^3")
    assert right("5×10³", exercise)
    assert not right("5000", exercise)


# --- percent and temperature --------------------------------------------------------


def test_a_space_before_the_percent_sign() -> None:
    assert answer_judging.judge("40 %", "40%")
    assert answer_judging.judge("40%", "40 %")
    assert not answer_judging.judge("40 %", "40")
    exercise = row(
        "36 von 90 fahren mit dem Bus. Wie viel Prozent ist das?", "40",
        en="36 out of 90 take the bus. What percentage is that?",
    )
    for answer in ("40 %", "40%", "40 Prozent", "40 percent"):
        assert right(answer, exercise, "de") and right(answer, exercise, "en"), answer
    for answer in ("4 %", "40 ‰", "40 °C", "0.4 %"):
        assert not right(answer, exercise, "en"), answer


@pytest.mark.parametrize(
    ("locale", "prompt"),
    [
        ("de", "Wie hoch ist die Höchsttemperatur?"),
        ("en", "What is the highest temperature?"),
        ("fr", "Quelle est la température maximale ?"),
        ("it", "Qual è la temperatura massima?"),
    ],
)
def test_a_temperature_takes_degrees_celsius(locale: str, prompt: str) -> None:
    exercise = row(prompt, "18")
    for answer in ("18 °C", "18°C", "18 Grad Celsius", "18 degrees Celsius", "18"):
        assert right(answer, exercise, locale), answer
    for answer in ("18 K", "18 °F", "-18 °C", "18 C", "81 °C", "18 %"):
        assert not right(answer, exercise, locale), answer


@pytest.mark.parametrize(
    "prompt",
    [
        "Wie gross ist $\\angle A$ in Grad?",
        "Wie gross ist die absolute Temperatur in K?",
        "Wie viel Wärme braucht es, damit die Temperatur um 5 K steigt?",
        "Die Temperatur steigt. Wie gross ist der Druck in Pa?",
    ],
)
def test_degrees_celsius_only_where_a_temperature_is_asked(prompt: str) -> None:
    assert not right("18 °C", row(prompt, "18"))


# --- what stays as it was -------------------------------------------------------------


def test_an_option_is_judged_as_it_stands() -> None:
    exercise = {
        **row("Wie viele Zentimeter beträgt der Umfang?", "13"),
        "type": "multiple_choice",
        "options": ["13", "13 cm", "13 Zentimeter"],
    }
    assert right("13", exercise)
    assert not right("13 Zentimeter", exercise)


def test_an_exercise_without_a_prompt_is_judged_as_before() -> None:
    assert answer_judging.judge_challenge("5", {"correct_answer": "5"})
    assert not answer_judging.judge_challenge("5 Personen", {"correct_answer": "5"})
    assert not answer_judging.judge_challenge(None, {"correct_answer": "5"})


def test_english_thousands_still_group_with_a_comma() -> None:
    exercise = row("Wie viele Meter sind 4 km?", "4000", en="How many metres are 4 km?")
    assert right("4,000 metres", exercise, "en")
    assert not right("4,000 metres", exercise, "de")


def test_a_reading_is_never_the_answer_itself() -> None:
    assert asked_form.readings("5", ["Wie viele Personen sind es?"]) == []
    assert asked_form.readings("5 personen", ["Wie viele Personen sind es?"]) == ["5"]
    assert asked_form.readings("5 personen", []) == []


def test_the_localized_copy_keeps_the_stored_prompt_for_judging_only() -> None:
    shown = exercise_localization.localized(PERSONS, "en")
    assert shown[answer_judging.STORED_PROMPT] == PERSONS["prompt"]
    assert answer_judging.STORED_PROMPT not in PERSONS
    assert answer_judging.STORED_PROMPT not in exercise_localization.localized(PERSONS, "de")


# --- the forms a second audit of the bank found -----------------------------------------


TWO_ANGLES = row(
    "Wie gross sind der Komplementwinkel und der Supplementwinkel eines Winkels von 50°? "
    "(In dieser Reihenfolge, durch ein Semikolon getrennt, in Grad)",
    "40; 130",
    en="What are the complement and the supplement of a 50° angle? (In this order, "
    "separated by a semicolon, in degrees)",
)
PROFIT = row(
    "Ein Artikel kostet im Einkauf 30 Fr. pro Stück. Berechne den grössten Tagesgewinn. "
    "(Einheit: Fr.)",
    "1200",
    en="An article costs 30 francs per piece to buy. Find the maximum daily profit. "
    "(Unit: francs)",
)
SEGMENT_IN_UNITS = row(
    "Die Parabel schneidet die $x$-Achse in $A$ und $B$. Wie lang ist die Strecke $AB$? "
    "(In Längeneinheiten)",
    "6",
    en="The parabola meets the $x$-axis at $A$ and $B$. How long is the segment $AB$? "
    "(In units of length)",
)
LORENTZ = row(
    "Ein Teilchen fliegt mit 400 m/s in ein Magnetfeld. Wie viele N beträgt die "
    "Lorentzkraft auf das Teilchen? (nur Zahl)",
    "0.001",
)


@pytest.mark.parametrize(
    "answer", ["40 Grad; 130 Grad", "40 degrees; 130 degrees", "40 degrés;130 degrés", "40°; 130°"]
)
def test_every_value_of_a_list_may_have_the_asked_unit(answer: str) -> None:
    assert right(answer, TWO_ANGLES)
    assert right(answer, TWO_ANGLES, "en")


@pytest.mark.parametrize(
    "answer",
    [
        "130 Grad; 40 Grad",
        "40 Grad; 130 cm",
        "40 cm; 130 cm",
        "40 Grad; 131 Grad",
        "40 Grad",
        "40 Grad; 130 Grad; 5 Grad",
    ],
)
def test_a_list_with_another_unit_order_or_value_stays_wrong(answer: str) -> None:
    assert not right(answer, TWO_ANGLES)


@pytest.mark.parametrize("answer", ["CHF 1200", "CHF 1'200", "Fr. 1200", "Fr 1200.–", "1200 CHF"])
def test_the_currency_may_stand_before_the_amount(answer: str) -> None:
    assert right(answer, PROFIT)
    assert right(answer, PROFIT, "en")


@pytest.mark.parametrize("answer", ["CHF 1201", "EUR 1200", "$ 1200", "CHF", "CHF 1200 Stück"])
def test_another_currency_or_amount_stays_wrong(answer: str) -> None:
    assert not right(answer, PROFIT)


def test_a_currency_before_a_number_that_is_no_amount_stays_wrong() -> None:
    assert not right("CHF 5", PERSONS)
    assert not right("cm 13", PERIMETER)


def test_the_unit_named_in_a_closing_remark_is_the_asked_unit() -> None:
    days = row("Wie lange brauchen sie zusammen? (Einheit: Tage)", "4")
    assert right("4 Tage", days)
    assert not right("4 Stunden", days)
    height = row("Wie hoch ist der Mast? (durch Messen bestimmt, Einheit: m)", "12")
    assert right("12 Meter", height)
    assert not right("12 cm", height)
    # A remark within the prompt is about a given quantity, not the asked one.
    thrown = row("Die Höhe ist $h=20t-5t^{2}$ (Einheit: m). Wann ist sie am grössten?", "2")
    assert not right("2 m", thrown)


@pytest.mark.parametrize(
    "answer",
    ["6 Längeneinheiten", "6 LE", "6 units of length", "6 units", "6 unités de longueur",
     "6 unità di lunghezza", "AB = 6 LE"],
)
def test_units_of_length_where_the_prompt_asks_for_them(answer: str) -> None:
    assert right(answer, SEGMENT_IN_UNITS)
    assert not right(answer.replace("6", "7"), SEGMENT_IN_UNITS)


@pytest.mark.parametrize(
    ("prompt", "key"),
    [
        ("Die Höhe auf $BC$ ist $AD=6$. Berechne die Länge von $BC$.", "14"),
        ("Der Kreissektor hat den Radius 6. Berechne den Radius des Grundkreises.", "2"),
        ("Es ist $BC=5$. Wie gross ist der Umfang des Dreiecks $ABC$?", "15"),
        ("Eine Kathete ist 5 lang. Wie lang ist die andere Kathete?", "12"),
    ],
)
def test_a_length_without_a_unit_takes_units_of_length(prompt: str, key: str) -> None:
    exercise = row(prompt, key)
    for unit in ("LE", "units", "unités", "unità"):
        assert right(f"{key} {unit}", exercise)
    for unit in ("cm", "m", "FE", "Personen"):
        assert not right(f"{key} {unit}", exercise)


@pytest.mark.parametrize(
    "prompt",
    [
        "Ein Kreis hat den Durchmesser 10 cm. Wie gross ist der Radius?",
        "Wie gross ist der Stichprobenumfang?",
        "Bestimme den Quartilsabstand der Daten 1, 3, 6, 9.",
        "Wie gross ist der Flächeninhalt des Dreiecks?",
        "Wie lang ist die Fahrt?",
        "Berechne $x$.",
    ],
)
def test_units_of_length_only_for_a_length_without_a_unit(prompt: str) -> None:
    assert not right("5 LE", row(prompt, "5"))
    assert not right("5 units", row(prompt, "5"))


@pytest.mark.parametrize("answer", ["10⁻³ N", "10^-3 N", "10^(-3) Newton", "1·10^-3 N", "10^-3"])
def test_a_bare_power_of_ten_is_its_value(answer: str) -> None:
    assert right(answer, LORENTZ)


@pytest.mark.parametrize("answer", ["10⁻² N", "10^3 N", "10^-3 J", "-10^-3 N", "10-3 N"])
def test_another_bare_power_or_unit_stays_wrong(answer: str) -> None:
    assert not right(answer, LORENTZ)


@pytest.mark.parametrize("prompt", ["Berechne $10^{3}$.", "Berechne 10³.", "Berechne 10^3."])
def test_copying_the_power_the_prompt_shows_stays_wrong(prompt: str) -> None:
    exercise = row(prompt, "1000")
    assert not right("10^3", exercise)
    assert not right("10³", exercise)
    assert right("1000", exercise)


def test_ten_to_the_zero_is_not_a_way_to_write_one() -> None:
    assert not right("10^0", row("Wie gross ist $5:5$?", "1"))


def test_a_figure_that_shows_a_unit_gives_the_length_that_unit() -> None:
    exercise = row("Berechne den Umfang des Pausenplatzes.", "86", "86 m")
    drawing = '<svg viewBox="0 0 430 270"><text x="380">16{}</text></svg>'
    assert right("86 LE", {**exercise, "figure": drawing.format("")})
    assert not right("86 LE", {**exercise, "figure": drawing.format(" m")})
    assert not right("86 LE", {**exercise, "figure": "figures/platz.png"})
    assert right("86 m", {**exercise, "figure": drawing.format(" m")})


def test_a_unit_that_describes_the_counted_noun_is_not_asked_for() -> None:
    prices = row(
        "Wie viele ganzzahlige Frankenpreise sind möglich?",
        "9",
        fr="Combien de prix entiers en francs sont possibles ?",
        it="Quanti prezzi interi in franchi sono possibili?",
    )
    for answer in ("CHF 9", "9 CHF", "9 francs", "9 Franken"):
        assert not right(answer, prices)
        assert not right(answer, prices, "fr")
    assert right("9 prix", prices, "fr")


@pytest.mark.parametrize(
    "answer", ["AB=6°", "AB = 6 °", "BA = 6°", "AB = 6 Grad", "AB = 6 degrees", "AB = 6 degrés", "AB = 6 gradi"]
)
@pytest.mark.parametrize(
    "prompt",
    ["Wie lang ist $AB$?", "Berechne die Länge von $AB$.", "Wie viele cm misst $\\overline{AB}$?"],
)
def test_a_named_length_in_degrees_stays_wrong(prompt: str, answer: str) -> None:
    exercise = row(prompt, "6")
    for locale in ("de", "en", "fr", "it"):
        assert not right(answer, exercise, locale)
    assert right("AB = 6", exercise)


@pytest.mark.parametrize("answer", ["x=6°", "x = 6 Grad", "x = 6 degrees"])
def test_a_letter_is_in_degrees_only_beside_angles(answer: str) -> None:
    assert not right(answer, row("Löse $2x=12$. Wie gross ist $x$?", "6"))
    assert right(answer, row("Es ist $\\angle A=2x$ und $\\angle B=12^{\\circ}$. Wie gross ist $x$?", "6"))


def test_a_named_length_with_its_unit_and_an_angle_in_degrees_still_count() -> None:
    assert right("AB = 6 cm", row("Wie viele cm misst $AB$?", "6"))
    angle = row("Wie gross ist $\\angle ACB$ (in Grad)?", "130")
    assert right("∠ACB = 130°", angle)
    assert right("∠ACB = 130 Grad", angle)
    assert right("α = 40°", row("Wie gross ist $\\alpha$?", "40"))

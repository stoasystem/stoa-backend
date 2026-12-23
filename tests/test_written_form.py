"""What pupils write around the right value (stoa-backend#772)."""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services import written_form
from stoa.services.answer_judging import judge_challenge


def row(prompt: str, key: str, *accepted: str, **translated: str) -> dict[str, Any]:
    return {
        "type": "text_input",
        "prompt": prompt,
        "correct_answer": key,
        "accepted_answers": list(accepted),
        "translations": {locale: {"prompt": text} for locale, text in translated.items()},
    }


CASES = [
    # The equals sign first.
    (row("Rechne: $48:2=?$", "24"), ["= 24", "=24", "48÷2=24", "48 ÷ 2 = 24"],
     ["=25", "48÷3=24", "48÷2=25", "24=", "24=24"]),
    # Mixed numbers.
    (row("Schreibe 35°30′ in Grad. (nur die Zahl, in Grad)", "35.5"),
     ["35 1/2", "35½", "35 1/2°"], ["35 1/4", "34 1/2", "351/2", "35 2/4", "35 3/2"]),
    (row("Berechne $\\frac{1}{4}\\cdot 5$.", "5/4"), ["1 1/4", "1¼"], ["1 1/3", "11/4"]),
    (row("Rechne 42 h in Tage um.", "1.75", "1 3/4 Tage", "1 Tag 18 Stunden"),
     ["1¾ Tage", "1 Tag 18 h", "1 Tag und 18 h", "1 day, 18 hours", "1 giorno 18 h", "1 d 18 h"],
     ["1 Tag 8 h", "18 Tage 1 h", "1 h 18 min", "1 Tag 18 min"]),
    # Solution sets.
    ({**row("Löse die Gleichung. (Trenne die Lösungen durch ein Semikolon.)", "1; -3/2"),
      "answers_unordered": True},
     ["L={1; -3/2}", "S = {-3/2 ; 1}", "{1; -3/2}", "1; -1 1/2", "1 und -3/2"],
     ["L={1; 3/2}", "L={1}", "A={1; -3/2}", "L={1; -3/2; 2}"]),
    (row("Wie viele Lösungen hat die Gleichung?", "2"), ["2 Lösungen"], ["{2}", "L={2}"]),
    # Roots.
    (row("Wie lang ist die Seite $b$? (exakt)", "2√2"),
     ["$2\\sqrt{2}$", "2\\sqrt{2}", "2 Wurzel 2", "2 root 2", "2 racine de 2", "2 radice di 2"],
     ["2 Wurzel 3", "Wurzel 2", "2\\sqrt{3}", "3 Wurzel 2"]),
    # Calculations with units.
    (row("Wie viele Kilogramm sind 2 t?", "2000"), ["2 t = 2000 kg", "2·1000 kg = 2000 kg"],
     ["2 t = 200 kg", "2 kg = 2000 kg", "2 t = 2000 g", "2 t = 2000 m", "2000 kg = 2 t"]),
    (row("1 Birne wiegt 150 g. Wie viele Gramm wiegen zwei?", "300"),
     ["150 g + 150 g = 300 g", "2·150 g = 300 g", "2 · 150 = 300 g"],
     ["150 g + 150 g = 300 kg", "150 g + 140 g = 300 g", "150 g + 150 = 300 g",
      "2 g · 150 g = 300 g"]),
    (row("Ein Winkel misst 60°. Wie viele Dreiecke füllen den Platz aus?", "6"),
     ["360° : 60° = 6", "360:60=6"], ["360° : 60 = 6", "360° : 60° = 6°", "360° : 50° = 6"]),
    (row("Wie viel Prozent von 80 sind 20?", "25"),
     ["20/80=25%", "20:80=25%", "20/80=0.25=25%", "il 25%"],
     ["20/80=20%", "20/80=0.2=25%", "il 20%"]),
    # A rounded value.
    (row("Wie lang ist der Umfang ungefähr? Rechne mit $\\pi \\approx 3.14$. (in cm)", "15.7"),
     ["U≈15.7 cm", "5·3.14≈15.7"], ["U≈15.8 cm", "A≈15.7 cm", "4·3.14≈15.7"]),
    (row("Wie gross ist $x$?", "3"), ["x=3"], ["x≈3"]),
    # The time of day.
    (row("Um welche Uhrzeit hat sie ihr Billett?", "8.02", "8:02", "8.02 Uhr"),
     ["at 8:02", "à 8 h 02", "à 8h02", "à 8:02", "alle ore 8.02", "um 8:02 Uhr"],
     ["at 8:20", "8.20", "at 9:02", "8 h 20"]),
    (row("Wie viele Stunden dauert es?", "8.02"), [], ["at 8:02", "8 h 02"]),
    # The words of the question.
    (row("Wie viele Sekunden muss er noch laufen?", "45", en="How many more seconds must it run?"),
     ["noch 45 Sekunden", "45 more seconds", "45 secs"], ["noch 45 Minuten", "noch 44", "45 übrig"]),
    (row("Wie viele rote Knöpfe sind es mehr als blaue?", "3", fr="Combien de boutons rouges ?"),
     ["3 mehr", "3 more", "3 de plus", "3 in più"], ["3 weniger", "3 less", "4 mehr"]),
    (row("Wie viele Bonbons bleiben übrig?", "6"),
     ["6 übrig", "6 left", "il reste 6", "ne restano 6", "6 Bonbons übrig"],
     ["5 übrig", "6 mehr", "6 weg"]),
    (row("Wie viele Ballone bekommt jede Gruppe?", "7"), ["7 each", "je 7", "7 chacune"], ["je 9"]),
    (row("Für wie viele Tage reicht das Futter?", "32", en="For how many days?",
         fr="Pour combien de jours ?"),
     ["für 32 Tage", "for 32 days", "32 j", "32 gg"], ["32 h", "32 Wochen"]),
    # Where it is.
    (row("Bei welchem Bild ist der Schatten richtig? Bei welchem?", "B", "Bild B"),
     ["beim Bild B", "im Bild B"], ["beim Bild A", "ohne Bild B"]),
    (row("In welchem Fall steht das Subjekt?", "Nominativ"),
     ["im Nominativ", "au Nominativ", "nel Nominativ"], ["im Dativ"]),
    # The asked thing first.
    (row("Wie viele Ecken, Kanten und Flächen hat ein Quader? (Semikolon)", "8; 12; 6",
         en="How many vertices, edges and faces does it have?"),
     ["Ecken: 8; Kanten: 12; Flächen: 6", "vertices: 8; edges: 12; faces: 6",
      "Kanten: 12; Ecken: 8; Flächen: 6"],
     ["Ecken: 8; Kanten: 6; Flächen: 12", "Seiten: 8; Kanten: 12; Flächen: 6", "Ecken: 8"]),
    (row("Wie lang ist die dritte Seite?", "7"), ["dritte Seite = 7", "dritte Seite: 7"],
     ["zweite Seite = 7", "Umfang = 7", "dritte Seite = 8"]),
    (row("Schätze die Wahrscheinlichkeit für Kopf.", "0.5"), ["P(Kopf)=0.5", "P=0.5"],
     ["P(Zahl)=0.5", "P(Kopf)=0.4"]),
    # Lists.
    (row("Bestimme $p$ und $q$ (durch ein Semikolon getrennt).", "-3; -10"),
     ["p=-3 und q=-10", "p = -3 and q = -10", "-3 et -10", "p=-3; -10", "-3; q=-10"],
     ["p=-10 und q=-3", "-10 und -3", "q=-3; -10", "-3; p=-10", "x=-3; -10"]),
    # Money, people, work, brackets.
    (row("Um wie viel steigt der Lohn?", "4", "4000 Franken"),
     ["4000 CHF", "CHF 4000", "CHF 4'000", "Fr. 4000"], ["400 CHF", "4000", "4000 EUR"]),
    (row("Wie viele Schüler:innen kommen mit dem Velo?", "18", "18 Schüler",
         fr="Combien d’élèves viennent ?"),
     ["18 Schülerinnen und Schüler", "18 Schüler und Schülerinnen", "18 Schüler*innen",
      "18 Schüler/innen", "18 eleves"],
     ["17 Schüler*innen", "18 Lehrer*innen", "18 Schüler und Lehrerinnen"]),
    (row("Wie viel Arbeit wird verrichtet, in J?", "30", "30 Nm"), ["30 N·m", "30 Newtonmeter"],
     ["30 N", "30 m"]),
    (row("Wie viele nm sind es?", "30", "30 nm"), [], ["30 Newtonmeter", "30 N·m"]),
    (row("Gib das Ergebnis als Bruch an.", "-3/4"), ["-(3/4)", "(-3)/4"], ["(3/4)", "-(-3/4)"]),
    # Names in full.
    (row("$A$ hat 5 Elemente. Wie viele Elemente hat $A\\cup B$?", "7"),
     ["|A∪B|=7", "n(A∪B)=7", "card(A∪B)=7"], ["|A|=7", "n(A∩B)=7", "A=7", "|A∪B|=8", "P=7"]),
    (row("In $\\triangle DEF$ ist $\\angle D=50^{\\circ}$. Wie gross ist $\\angle F$ (in Grad)?", "70"),
     ["∠DFE=70°", "∠EFD = 70°", "∠F=70°"], ["∠DEF=70°", "∠FDE=70°", "∠AFB=70°"]),
    (row("Berechne $\\angle D'$ (in Grad).", "85"), ["Winkel D' = 85°", "∠D' = 85"],
     ["Winkel C' = 85°", "Winkel D' = 80°"]),
    (row("Berechne $\\sin 270^{\\circ}$.", "-1"), ["sin(270°)=-1", "sin 270° = -1"],
     ["cos(270°)=-1", "sin(90°)=-1"]),
    (row("Wie gross ist $P(A\\cup B)$, wenn $P(A)=0.2$?", "9/20"), ["P(A∪B)=9/20"],
     ["P(A)=9/20", "P(A∩B)=9/20"]),
]


@pytest.mark.parametrize(
    ("answer", "exercise"), [(answer, case) for case, good, _bad in CASES for answer in good]
)
def test_a_right_value_with_more_around_it_counts(answer: str, exercise: dict[str, Any]) -> None:
    assert judge_challenge(answer, exercise, locale="de")


@pytest.mark.parametrize(
    ("answer", "exercise"), [(answer, case) for case, _good, bad in CASES for answer in bad]
)
def test_another_value_name_or_unit_stays_wrong(answer: str, exercise: dict[str, Any]) -> None:
    assert not judge_challenge(answer, exercise, locale="de")


def test_an_option_is_never_read() -> None:
    choice = {**row("Rechne: $48:2=?$", "24"), "type": "multiple_choice", "options": ["24", "=24"]}
    assert not judge_challenge("=24", choice)


def test_a_long_answer_is_left_alone() -> None:
    assert written_form.readings("wort " * 2000, ["Wie viele?"]) == []
    assert written_form.readings("1+" * 3000 + "1=2", ["Wie viele?"]) == []

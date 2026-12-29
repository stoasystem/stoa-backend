"""Calculations and names of more kinds around a right answer (#772, the fifteenth sample).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        "Berechne $3-(-5)$ und $(-2)-7$. (Antworte der Reihe nach, durch ein Semikolon getrennt.)",
        "8; -9", "8;-9", "8 ; -9", "8 ;-9", "8, -9"
    ),
     ["8; (-2)-7=-9", "3+5=8; -9", "3-(-5)=8; -2-7=-9", "8;-2-7=-9"],
     ["8; (-2)-7=-8", "-9; 8", "8; 2-7=-9", "3-5=8; -9", "8; -9=-8"]),
    (row(
        "Ein Rechteck hat den Umfang 30 cm, die Länge ist 3 cm grösser als die Breite. Bestimme "
        "Länge und Breite. (Zuerst die Länge, dann die Breite, in cm, durch ein Semikolon "
        "getrennt)",
        "9; 6", "9;6", "9 ; 6", "9 ;6", "9, 6", "9 cm, 6 cm", "9 cm; 6 cm", "9cm;6cm"
    ),
     ["9; 9-3=6", "15-6=9; 6", "9 cm; 9-3=6 cm"],
     ["9; 9-2=6", "6; 6+3=9", "9; 9-3=5", "9; 9-3=6 kg"]),
    (row(
        r"$X$ ist nach $B\left(4,\frac{1}{2}\right)$ verteilt. Wie gross ist $P(X=2)$?",
        "3/8", "0.375", "6/16", "37.5%", "37.5 %"
    ),
     ["P(X=2)=6/16=3/8", "P(X=2)=6/16", "P(X=2)=0.375"],
     ["P(X=1)=6/16=3/8", "P(X=2)=6/16=1/2", "P(X=2)=5/16=3/8"]),
    (row(
        "$f(x)=x^{3}$. Wie gross ist die momentane Änderungsrate von $f$ an der Stelle $x=2$?",
        "12"
    ),
     ["f'(2)=3·4=12", "f'(2)=12", "f'(2)=3·2²=12"],
     ["f'(3)=3·4=12", "f'(2)=3·3=12", "f(2)=3·4=12", "f'(2)=3·4=13"]),
    (row(
        "Ein rundes Blumenbeet hat den Durchmesser 20 m. Wie viele Meter Zaun braucht man "
        r"ungefähr, um es einmal ganz einzuzäunen? Rechne mit $\pi \approx 3.14$. (Antwort in m "
        "als Dezimalzahl)",
        "62.8", "62.8 m"
    ),
     ["U = 62.8 m", "u=62.8 m", "U=62.8", "U=20·3.14=62.8 m", "U=π·d=20π=62.8"],
     ["d=62.8", "r=62.8 m", "A=62.8", "V=62.8", "U=62.8 cm"]),
    (row(
        "Ein Kreissektor ist ein Viertelkreis mit dem Radius 10 cm. Sein Rand besteht aus 2 "
        r"Radien und 1 Kreisbogen. Wie lang ist der ganze Rand? Rechne mit $\pi \approx 3.14$. "
        "(Antwort in cm)",
        "35.7", "35.7 cm"
    ),
     ["U=35.7 cm"],
     ["r=35.7", "A=35.7"]),
    (row(
        "Ein Riesenrad hat einen Radius von 20 m, sein Mittelpunkt liegt 22 m über dem Boden. "
        "Eine Umdrehung dauert 12 Minuten. Eine Gondel ist zur Zeit $t=0$ auf der Höhe des "
        "Mittelpunkts und steigt. Wie viele Meter über dem Boden ist sie nach 1 Minute?",
        "32", "32 m"
    ),
     ["22+20·sin(30°)=32", "22+20·sin 30°=32 m", "22+20·0.5=32", "h=22+20·sin(30°)=32 m", "22+20·sin(π/6)=32",
      "22+20*sin(30°)=32", "22+20·sen(30°)=32"],
     ["22+20·sin(30°)=33", "22+20·cos(30°)=32", "22+20·sin(30°)=32 cm", "sin 30°=32"]),
    (row(
        r"Die Temperatur ändert sich nach $y=10+8\sin (\omega t)$. Wie hoch ist die "
        "Tiefsttemperatur?",
        "2"
    ),
     ["10+8·sin(270°)=2", "y=10+8·sin(270°)=2", "10+8·sin(3π/2)=2", "10+8·(-1)=2"],
     ["10+8·sin(270°)=3", "10+8·sin(90°)=2"]),
    (row(
        "In einem Kreisdiagramm macht ein Teil 40 % des Ganzen aus. Wie gross ist sein "
        "Mittelpunktswinkel in Grad?",
        "144", "144°", "144 Grad"
    ),
     ["40%·360°=144°", "40 % · 360° = 144°", "360°·40%=144°", "40%·360=144°", "0.4·360°=144°"],
     ["40%·360°=145°", "45%·360°=144°", "40%·360°=144 cm", "40%·360 cm=144°"]),
    (row(
        "Sitzplätze werden als (Spalte, Reihe) angegeben; die Reihennummern werden von vorne "
        "nach hinten grösser. Luca sitzt auf (3, 4), Nico direkt hinter Luca auf dem nächsten "
        "Platz, geschrieben $(a, b)$. Bestimme $a$ und $b$ (durch Strichpunkt getrennt).",
        "3; 5", "3;5", "3 ; 5", "3, 5", "(3; 5)", "(3;5)", "(3, 5)", "a = 3; b = 5", "a=3;b=5", "a = 3, b = 5"
    ),
     ["(3|5)", "3|5", "(3 | 5)", "(a|b)=(3|5)"],
     ["(5|3)", "5|3", "(3|4)"]),
    (row(
        "Viereck $ABCD$ ~ Viereck $A'B'C'D'$ (die Ecken entsprechen sich in dieser Reihenfolge), "
        "$AB=4$, $BC=6$, $CD=8$, $DA=10$, $A'B'=6$. Berechne den Umfang von $A'B'C'D'$.",
        "42"
    ),
     ["U'=42", "P'=42", "2p'=42", "U=42"],
     ["A'=42", "U'=40", "d'=42"]),
    (row(
        "Bestimme den Scheitelpunkt der Parabel $y=2(x+3)^{2}-5$. Gib $x$- und $y$-Koordinate in "
        "dieser Reihenfolge an, durch ein Semikolon getrennt.",
        "-3; -5", "-3;-5", "-3 ; -5", "-3 ;-5", "-3, -5", "(-3, -5)", "(-3; -5)", "(-3;-5)", "(-3|-5)", "S(-3|-5)", "S(-3; -5)", "x=-3; y=-5"
    ),
     ["S(-3; -5)", "(-3|-5)"],
     ["P(-3; -5)", "V(-5; -3)", "A(-3; -5)"]),
    (row(
        "Eine kreisförmige Bewässerungsfläche hat den Radius 10. Eine gerade Leitung verläuft im "
        "Abstand 6 vom Mittelpunkt. Wie lang ist das Stück der Leitung, das innerhalb der Fläche "
        "liegt?",
        "16"
    ),
     ["16 LE", "16 Einheiten", "16 units", "16"],
     ["16 cm²", "16 FE", "16 cm"]),
    (row(
        "In welchem Quadranten liegt der Punkt $(-3, -1)$? (Gib 1, 2, 3 oder 4 ein.)",
        "3"
    ),
     ["III", "3. Quadrant", "3rd quadrant", "im 3. Quadranten", "3e quadrant", "terzo quadrante",
      "dritter Quadrant", "third quadrant", "III. Quadrant", "3"],
     ["II", "IV", "4. Quadrant", "second quadrant", "I", "iiii"]),
    (row(
        "Ein Boxplot hat Minimum 40, erstes Quartil 55, Median 60, drittes Quartil 70 und "
        "Maximum 90. Wie gross ist der Quartilsabstand?",
        "15"
    ),
     ["IQR=15", "Q3-Q1=15", "Q3-Q1=70-55=15", "IQR=70-55=15", "15", "Q3 - Q1 = 15", "QA=15"],
     ["Q1=15", "Q3=15", "Q2=15", "Q1-Q3=15", "IQR=16"]),
    (row(
        "Ein Boxplot hat Minimum 12, erstes Quartil 20, Median 25, drittes Quartil 31 und "
        "Maximum 45. Wie gross ist die Spannweite?",
        "33"
    ),
     ["33", "R=33", "45-12=33", "max-min=33"],
     ["Q1=33", "Q3=33"]),
    (row(
        "Im Boxplot von 40 Werten ist das erste Quartil 35 und das dritte Quartil 60. Etwa wie "
        "viele Werte liegen zwischen dem ersten und dem dritten Quartil?",
        "20", "ca. 20", "etwa 20"
    ),
     ["20", "n=20"],
     ["Q1=20", "Q3=20"]),
    (row(
        "Ein Boxplot hat den Quartilsabstand 24 und das dritte Quartil 68. Bestimme das erste "
        "Quartil.",
        "44"
    ),
     ["Q1=44"],
     ["Q3=44", "IQR=44"]),
    (row(
        "Daten 1, 2, …, 8: Bestimme das erste und das dritte Quartil, indem du den Median jeder "
        "Hälfte nimmst. (Erst das erste, dann das dritte Quartil, durch einen Strichpunkt "
        "getrennt.)",
        "2.5; 6.5", "2.5;6.5", "2.5 ; 6.5", "2.5, 6.5", "5/2; 13/2", "5/2;13/2", "2 1/2; 6 1/2"
    ),
     ["Q1=2.5; Q3=6.5"],
     []),
    (row(
        r"Ultraviolettes Licht hat im Vakuum die Frequenz $1.5\times 10^{15}$ Hz. Wie viele nm "
        r"beträgt seine Wellenlänge? ($c = 3\times 10^{8}$ m/s, $1\,\text{nm} = 10^{-9}$ m, nur "
        "Zahl eingeben)",
        "200", "200 nm"
    ) | {"subject_id": "physics"},
     ["200 nm", "200 NM"],
     ["200 Nm"]),
    (row(
        "Im Abstimmkreis eines Radios bleibt die Induktivität $L$ gleich. Bei einer Kapazität "
        "von 200 pF empfängt man einen Sender mit der Frequenz $f$. Auf wie viele pF muss man "
        "die Kapazität einstellen, um einen Sender mit der Frequenz $2f$ zu empfangen? (nur Zahl "
        "eingeben)",
        "50", "50 pF"
    ) | {"subject_id": "physics"},
     ["50 pF", "50 pf"],
     ["50 PF"]),
    (row(
        r"Ein Elektron (Masse $m = 9.1\times 10^{-31}$ kg, Ladung $e = 1.6\times 10^{-19}$ C) "
        "wird aus der Ruhe mit einer Spannung von 150 V beschleunigt. Wie gross ist ungefähr "
        r"seine De-Broglie-Wellenlänge in pm? ($h = 6.63\times 10^{-34}$ J·s, Ergebnis auf ganze "
        "Zahl gerundet, nur Zahl)",
        "100", "100 pm"
    ) | {"subject_id": "physics"},
     ["100 pm", "100 PM"],
     ["100 Pm"]),
]


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, good, _bad in CASES for a in good])
def test_the_right_answer_counts(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, _good, bad in CASES for a in bad])
def test_what_says_something_else_is_wrong(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert not judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize(("locale", "right"), [("de", False), ("en", True), ("fr", False), ("it", True)])
def test_a_vertex_is_v_in_english_and_italian(locale: str, right: bool) -> None:
    exercise = next(e for e, _good, _bad in CASES if "Scheitelpunkt" in e["prompt"])
    assert judge_challenge("V(-3; -5)", exercise, locale=locale) is right
    assert not judge_challenge("V(-5; -3)", exercise, locale=locale)


def test_only_physics_tells_a_capital_unit_apart() -> None:
    exercise = row("Wie viele mm ist die Schraube lang?", "5", "5 mm")
    assert judge_challenge("5 Mm", exercise)
    assert not judge_challenge("5 Mm", exercise | {"subject_id": "physics"})


@pytest.mark.parametrize("answer", ["sin(" * 90, "1;" * 150 + "1=1", "9%·" * 60 + "=1", "i" * 300, "(1|" * 90])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    assert not judge_challenge(answer, CASES[0][0])

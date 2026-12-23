"""The findings of the eleventh sample of the exercise bank (stoa-backend#772): articles,
points, degrees and unit prefixes that say something else, and right answers written with
their calculation, their two steps or as a fraction."""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


def german(prompt: str, key: str, *accepted: str) -> dict[str, Any]:
    return {**row(prompt, key, *accepted), "subject_id": "german"}


PARALLELOGRAM = row(
    "Gegeben sind die Punkte $A(6/2)$, $B(9/4)$ und $C(4/5)$. Gib den vierten Punkt $D$ an, "
    "in der Form (x/y).", "(7/7)", "(7|7)", "(7, 7)", "D(7/7)", "D=(7/7)",
)
HALF = "Wie viele Meter ist eine Schnur lang?"

CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    # A written article has to be right, a noun without one still counts.
    (german("Setze in den Plural: das Museum", "die Museen", "Museen"),
     ["die Museen", "Museen", "museen"], ["das Museen", "der Museen", "eine Museen", "den Museen"]),
    (german("Setze die beiden Nomen zusammen: Geburt + Tag", "der Geburtstag", "Geburtstag"),
     ["der Geburtstag", "Geburtstag", "ein Geburtstag"],
     ["das Geburtstag", "die Geburtstag", "eine Geburtstag"]),
    (german("Bilde ein Nomen.", "die Wanderung", "Wanderung"),
     ["eine Wanderung"], ["der Wanderung", "ein Wanderung"]),
    (german("Wie nennt man das?", "Morphem", "das Morphem", "ein Morphem", "Morpheme", "die Morpheme"),
     ["die Morpheme", "ein Morphem"], ["der Morphem", "die Morphem", "das Morpheme"]),
    (german("Wer erzählt?", "auktorialer Erzähler", "der auktoriale Erzähler"),
     ["ein auktorialer Erzähler"], ["das auktorialer Erzähler", "eine auktorialer Erzähler"]),
    (german("Wie nennt man das?", "Minimalpaar"), ["ein Minimalpaar", "das Minimalpaar"], []),
    (row("Was für ein Dreieck ist es?", "rechtwinklig", "rechtwinkliges", "ein rechtwinkliges Dreieck"),
     ["ein rechtwinkliges"], ["die rechtwinkliges"]),
    (row("Bestimme den ggT von 12 und 18.", "6", "ggT = 6"), ["der ggT = 6"], []),
    (row("Which place?", "4", "vierte"), ["der vierte"], ["das vier"]),
    (row("What will there be?", "robots"), ["the robots", "des robots"], ["die robots"]),
    # No article before a word that is no noun.
    (german("das oder dass? Ich weiss, ... du kommst.", "dass"),
     ["dass"], ["das dass", "die dass", "the dass", "dass das"]),
    (german("Setze ein: Gestern ... er krank.", "war"), ["war"], ["das war", "der war", "la war"]),
    # The name of another point of the prompt.
    (PARALLELOGRAM, ["D = (7, 7)", "D=(7/7)", "D(7/7)", "(7, 7)", "D = (7|7)"],
     ["A = (7, 7)", "B = (7, 7)", "C=(7/7)", "A(7/7)", "C = (7|7)", "C' = (7, 7)", "a = (7,7)"]),
    (row("Sie steigt ab (Punkt B), dann auf (C). Gib den Endpunkt G an, in der Form (x/y).",
         "(16/15)", "(16, 15)", "G(16/15)"),
     ["G = (16, 15)"], ["B = (16, 15)", "C=(16/15)"]),
    # Degrees where the asked value is an angle.
    (row("$OP$ halbiert $\\angle AOB$, $PD=3x-2$, $PE=x+6$. Berechne $x$.", "4"),
     ["4", "x=4"], ["4°", "4 Grad", "4 cm"]),
    (row("$\\angle 1=3x+10^{\\circ}$ und $\\angle 2=5x-30^{\\circ}$ sind gleich gross. Bestimme $x$.", "20"),
     ["20", "20°"], []),
    (row("Im Dreieck $ABM$ ist $\\angle MAB=70^{\\circ}$. Berechne $n$.", "9"), ["9"], ["9°"]),
    (row("Wie gross ist der Mittelpunktswinkel im Bogenmass?", "2"), ["2"], ["2°"]),
    (row("Wie gross ist ein Basiswinkel?", "70"), ["70°", "70 Grad"], ["70 cm"]),
    (row("Die Temperatur ändert sich nach $y=10+8\\sin (\\omega t)$. Wie hoch ist die Höchsttemperatur?",
         "18"), ["18°", "18 °C"], []),
    (row("Der Sektor hat den Mittelpunktswinkel 90°. Welchen Bruchteil des Kreises bildet er?", "1/4"),
     ["1/4"], ["1/4°"]),
    (row("Berechne $\\frac{\\tan 20^{\\circ} + \\tan 25^{\\circ}}{1 - \\tan 20^{\\circ}}$.", "1"),
     ["1"], ["1°"]),
    # `m` is a thousandth, `M` a million.
    (row("Wie gross ist die Stromstärke in mA?", "3", "3 mA"),
     ["3 mA", "3mA", "3 ma"], ["3 MA", "3MA", "3 Ma"]),
    (row("Wie gross ist die Stromstärke in A?", "0.2", "0.2 A", "200 mA"),
     ["200 mA", "0.2 a"], ["200 MA"]),
    (row("Wie gross ist die Leistung in MW?", "5", "5 MW"), ["5 MW"], ["5 mW"]),
    (row("Wie lang ist die Strecke in cm?", "15", "15 cm"), ["15 CM", "15 Cm"], []),
    # A letter the prompt has for a point names no area.
    (row("Die Diagonalen des Rechtecks $ABCD$ schneiden sich in $O$. Berechne den Flächeninhalt "
         "des Dreiecks $OAB$.", "12"),
     ["A=12", "S=12"], ["O=12", "O = 12", "B=12"]),
    # The name, the calculation and the result.
    (row("Ein Rechteck hat die Seiten a = 8 cm und b = 5 cm. Berechne den Umfang in cm.", "26", "26 cm"),
     ["U = 2·(8+5) = 26 cm", "P = 2·(8 + 5) = 26 cm", "U=2*(8+5)=26"],
     ["U = 2·(8+5) = 25 cm", "U = 2·(8+4) = 26 cm", "A = 2·(8+5) = 26 cm", "U = 2·(8+5) = 26 m"]),
    (row("Bestimme $a$ und $b$ (durch ein Semikolon getrennt).", "5; -2"),
     ["a=5; b=-2"], ["k=5; b=-2"]),
    (row("Was ist das kleinste gemeinsame Vielfache von 4 und 6?", "12", "kgV = 12"),
     ["kgV(4,6)=12", "LCM(4,6)=12", "PPCM(4, 6) = 12", "mcm(4;6)=12"],
     ["ggT(4,6)=12", "kgV(4,6)=24", "kgV(3,4)=12", "kgV(4,6)=2"]),
    (row("Mira kommt jede 2. Woche, Jonas jede 3., Nils jede 8. In wie vielen Wochen kommen alle?", "24"),
     ["kgV(2,3,8)=24", "kgV(2, 3, 8) = 24 Wochen"], ["kgV(2,3,8)=24 Tage", "ggT(2,3,8)=24"]),
    (row("Was ist der grösste gemeinsame Teiler von 12 und 18?", "6"),
     ["ggT(12,18)=6", "GCD(12, 18) = 6"], ["kgV(12,18)=6", "ggT(12,18)=36"]),
    (row("Wie gross ist die gesamte Veränderung? Schreibe sie mit Vorzeichen (in Fr.).", "-3"),
     ["+5-8=-3", "(+5)+(-8)=-3", "5-8=-3"], ["+5-8=3", "(+5)+(-8)=3", "+5+8=-3"]),
    (row("Wie viele der 1200 Personen lesen gern?", "540"),
     ["1200*45%=540", "45% von 1200 = 540", "1200 × 45 % = 540"],
     ["1200*40%=540", "1200*45%=5.4", "1200+45%=540"]),
    (row("Berechne $\\lg 1000$.", "3"),
     ["lg 1000 = 3", "lg(1000)=3", "log 1000 = 3", "log_10(1000) = 3"],
     ["lg 1000 = 2", "lg 100 = 3", "ln 1000 = 3"]),
    (row("Es sei $f(x)=2^{x}$. Wie viel ist $f^{-1}(8)$?", "3"),
     ["log2(8)=3", "log_2(8) = 3", "log₂(8) = 3"], ["log2(8)=4", "log3(8)=3"]),
    # Both steps, where both are asked for.
    (row("Das Dreifache einer Zahl plus 4 ist 22. Stelle eine Gleichung auf und löse sie. "
         "Was ist die gesuchte Zahl x?", "6", "x=6"),
     ["3x+4=22; x=6", "3x + 4 = 22, x = 6", "x = (22-4):3 = 6"],
     ["3x+5=22; x=6", "3x+4=22; x=5", "3x+4=22", "x=x; x=6", "3x+4=3x+4; x=6"]),
    (row("Löse $3x+4=22$.", "6"), [], ["2x+4=16; x=5"]),
    (row("Vereinfache zuerst und berechne dann $(x+3)+(2x-1)$ für $x=-1$.", "-1"),
     ["3x+2; -1", "3x + 2, -1", "-1"], ["3x+1; -1", "3x+2; 1", "3x+2", "-1; -1"]),
    # The prompt's word for all it counts.
    (row("In jeder Schachtel sind 7 rote Blumen, es sind 5 Schachteln. Wie viele Blumen sind es?", "35",
         en="Each box holds 7 red flowers, and there are 5 boxes. How many flowers are there?",
         fr="Chaque boîte contient 7 fleurs rouges. Combien y a-t-il de fleurs en tout ?"),
     ["35 rote Blumen", "35 red flowers", "35 fleurs rouges", "35 Blumen"],
     ["35 gelbe Blumen", "35 yellow flowers", "35 rote Schachteln", "7 rote Blumen", "35 viele Blumen"]),
    (row("Es gibt 42 rote und 30 gelbe Blumen. Wie viele Blumen sind es insgesamt?", "72"),
     ["72 Blumen"], ["72 gelbe Blumen", "72 rote Blumen"]),
    (row("Es gibt 4 Bündel mit je 10 Stäbchen und noch 8 einzelne Stäbchen. Wie viele Stäbchen sind es?",
         "48"), ["48 Stäbchen"], ["48 einzelne Stäbchen"]),
    (row("Wie viele Würfelchen?", "13",
         en="Jonas glues small wooden cubes together into a large cube with 5 small cubes along each "
            "edge. How many small cubes did Jonas take out?"),
     ["13 small wooden cubes", "13 small cubes"], ["13 large cubes", "13 wooden edges"]),
    # A fraction that is exactly the decimal, where the prompt does not ask for the decimal.
    (row(HALF, "1.5"), ["3/2", "6/4", "3/2 m", "1 1/2"], ["2/3", "3/2 kg", "4/2", "-3/2"]),
    (row("Wie gross ist $x$?", "-0.8"), ["-4/5", "x=-4/5"], ["4/5", "-5/4"]),
    (row("Bestimme beide Werte (durch ein Semikolon getrennt).", "2.5; 6.5"),
     ["5/2; 13/2"], ["13/2; 5/2", "5/2; 6"]),
    (row("Wie gross ist der Anteil?", "0.33"), ["33/100"], ["1/3"]),
    (row("Schreibe $\\frac{1}{2}$ als Dezimalzahl.", "0.5"), ["0.5"], ["1/2"]),
    (row(HALF, "0.5", en="How long is a string in metres? (as a decimal)"), ["0.5"], ["1/2"]),
    (row("Runde 2.46 auf eine Nachkommastelle.", "2.5"), ["2.5"], ["5/2"]),
    (row("Wie gross ist die Fläche? Rechne mit $\\pi \\approx 3.14$.", "78.5"), ["78.5"], ["157/2"]),
    (row("Um welche Uhrzeit starten sie? Schreibe die Zeit in der Form 9.05.", "9.25"),
     ["9.25"], ["37/4"]),
    (row("Kürze den Bruch.", "1/2"), ["1/2"], ["2/4"]),
]


@pytest.mark.parametrize(
    ("answer", "exercise"), [(answer, case) for case, good, _bad in CASES for answer in good]
)
def test_the_right_answer_counts(answer: str, exercise: dict[str, Any]) -> None:
    assert judge_challenge(answer, exercise, locale="de")


@pytest.mark.parametrize(
    ("answer", "exercise"), [(answer, case) for case, _good, bad in CASES for answer in bad]
)
def test_what_says_something_else_is_wrong(answer: str, exercise: dict[str, Any]) -> None:
    assert not judge_challenge(answer, exercise, locale="de")

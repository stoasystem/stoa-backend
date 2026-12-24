"""The findings of the eleventh to thirteenth sample of the exercise bank (stoa-backend#772): articles,
points, degrees and unit prefixes that say something else, and right answers written with
their calculation, their two steps or as a fraction."""

from __future__ import annotations

import os
import subprocess
import sys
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
    # --- the twelfth sample ---
    # The square of a side, not the side.
    (row("Zwei Seiten sind 3 und 5 lang. Wie gross ist das Quadrat der dritten Seite?", "49"),
     ["49", "c²=49", "c^2 = 49", "BC²=49"], ["c=49", "a=49", "x=49", "BC=49", "c²=7", "c=7"]),
    # What an earlier sentence counts is no unit of an area.
    (row("Der Bauplan gibt an, wie viele Würfel auf jedem Quadrat stehen. "
         "Wie gross ist die Oberfläche des Körpers in cm²?", "44",
         en="The plan shows how many cubes are on each square. What is the surface area in cm²?"),
     ["44", "44 cm²"], ["44 Würfel", "44 cubes", "44 cm"]),
    (row("Wie viele Würfel sind es?", "13"), ["13 Würfel"], []),
    # Bars the prompt does not ask for.
    (row("Es gilt $|a|=3$, $|b|=5$ und $ab<0$. Bestimme $ab$.", "-15", "ab=-15"),
     ["ab=-15", "a·b=-15"], ["|ab|=-15", "|a·b|=-15"]),
    (row("$PA=2x+1$, $PB=3x-4$. Bestimme $x$.", "5", "x=5"), ["x=5"], ["|x|=5"]),
    (row("Wie lang ist die Strecke $AB$?", "5"), ["|AB|=5", "AB=5"], ["|AB|=-5"]),
    (row("$a=(2, 3, 6)$. Wie gross ist $|a|$?", "7"), ["|a|=7"], ["a=7"]),
    # The currency before the result, francs with centimes.
    (row("Ein Buch kostet 40 Fr. Es wird 6 Fr. billiger. Wie viele Franken kostet es?", "34"),
     ["40-6=CHF 34", "40 - 6 = Fr. 34", "40-6=CHF 34.–", "CHF 40 - CHF 6 = CHF 34",
      "40 Fr. - 6 Fr. = Fr. 34"],
     ["40-5=CHF 34", "40-6=EUR 34", "40-6=CHF 35", "40-6=Rp. 34", "CHF 40"]),
    (row("Wie viele Franken kostet das?", "10.8"),
     ["10 Fr. 80 Rp.", "10 Franken 80 Rappen", "10 francs 80 centimes", "10 Fr. 80",
      "10 franchi e 80 centesimi", "CHF 10.80"],
     ["10 Fr. 8 Rp.", "10 Fr. 8", "10 Rp. 80 Fr.", "9 Fr. 180 Rp.", "10 Euro 80 Cent", "10 kg 80 Rp."]),
    (row("Wie viele Franken kostet das?", "10.05"), ["10 Fr. 5 Rp.", "10 Fr. 05 Rp."], ["10 Fr. 50 Rp."]),
    (row("Wie viele Liter Benzin braucht das Auto?", "47.7"), ["47.7 l"], ["47 Fr. 70 Rp."]),
    # Lengths without a unit, however they are asked for.
    *((row(prompt, "10"), ["10 LE", "10 Einheiten", "10 units"], ["10 cm", "10 FE", "10°"]) for prompt in (
        "$PA$ berührt den Kreis um $O$ in $A$, $OA=6$, $PA=8$. Berechne $OP$.",
        "Eine Strecke ist im Bild 5 lang. Wie lang war sie ursprünglich?",
        "Zwei Seiten sind 4 und 1 lang. Berechne seinen Umfang.",
        "Um wie viel ist die Sehne kürzer als der Durchmesser?",
        "Wie gross ist die Summe der Abstände eines Punkts zu den Brennpunkten?",
        "Wie gross ist bei $y^{2}=20x$ der Abstand vom Brennpunkt zur Leitgeraden?",
        "$P$ hat von $OA$ den Abstand 10. Welchen Abstand hat er von $OB$?",
        "Wie lang ist der Bogen?",
    )),
    (row("Wie lang ist der Bogen? (Er lässt sich als $k\\pi$ schreiben; gib nur $k$ an.)", "2"),
     ["2"], ["2 LE"]),
    (row("$OA=3$ cm, $PA=4$ cm. Berechne $OP$.", "5"), ["5"], ["5 LE"]),
    # The dots a keyboard has, and a times sign before a letter.
    (row("Wie gross ist der Druck in Pa?", "330000", "3.3×10⁵ Pa"),
     ["3.3⋅10⁵ Pa", "3.3∙10⁵ Pa", "3.3•10^5"], ["3.3⋅10⁶ Pa", "3⋅3⋅10⁵ Pa"]),
    (row("Berechne $(1+2i)(3-i)$.", "5+5i", "5i+5"),
     ["5+5*i", "5 + 5·i", "5⋅i+5"], ["5+6*i", "5·5i", "5*5+i"]),
    (row("Löse die Klammer auf: $-(2x-3y+1)$.", "-2x+3y-1"),
     ["-2*x+3*y-1"], ["-2*x-3*y-1", "-2*x*3*y-1"]),
    (row("Schreibe ohne Malzeichen: $5 \\cdot a$", "5a"), ["5a"], ["5*a"]),
    # A prime for the value afterwards; not where the prompt has primes, nor for a derivative.
    (row("Eine Kugel stösst. Wie viele m/s beträgt danach die Geschwindigkeit der Kugel?", "-2"),
     ["v_1'=-2 m/s", "v'=-2", "v₁′ = -2 m/s"], ["m'=-2", "v'=2", "v'=-2 kg", "a'=-2"]),
    (row("Ein Stab bewegt sich mit $0.6c$. Welche Länge in m misst ein Beobachter?", "8"),
     ["l'=8 m", "L' = 8 m"], ["t'=8", "v'=8", "c'=8", "l'=8 s"]),
    (row("Wie viele Meter bist du jetzt vom Start entfernt?", "30"), ["30 m"], ["l'=30"]),
    (row("Bestimme $y$.", "3"), ["y=3"], ["y'=3"]),
    # A potential, by its letter and the point asked for.
    (row("$A$ hat das Potential 8 V, $B$ 20 V. Wählt man $A$ als Nullpunkt, "
         "welches Potential hat $B$ dann in V?", "12"),
     ["φ=12 V", "φ_B=12 V", "V_B = 12 V", "phi_B=12", "U=12 V"],
     ["φ_A=12 V", "V_A=12 V", "φ=12 A", "E=12"]),
    # The number of particles, `N`; not the constant, the amount or the molar mass.
    (row("Die molare Masse ist 18 g/mol, die Avogadro-Konstante $N_{A} = 6.02\\times 10^{23}$ mol⁻¹. "
         "Wie viele Moleküle enthalten 27 g Wasser?", "9.03", "9.03×10^23"),
     ["N=9.03*10^23", "N = 9.03⋅10²³"], ["N_A=9.03*10^23", "n=9.03", "M=9.03", "m=9.03"]),
    (row("Berechne $2\\cdot\\log_{2}8$.", "6"),
     ["2·log_2(8)=6", "2*log2(8) = 6", "2·log_2(8)=2·3=6"],
     ["2·log_2(8)=5", "3·log_2(8)=6", "log_2(8)=6", "2·log_2(8)=2·4=6"]),
    # The dimension asked for.
    (row("Wie viele m hoch ist das Gebäude?", "35"),
     ["35 m hoch", "35 m high", "35 m de haut", "35 m alto"], ["35 m lang", "35 m tief", "35 cm hoch"]),
    (row("Wie lang ist die Feder in cm?", "13"), ["13 cm lang", "13 cm long"], ["13 cm hoch"]),
    # --- the thirteenth sample ---
    # A given value in scientific notation is given all the same.
    (row("Im Feld $E = 2\\times 10^{3}$ N/C wird $q = -5\\times 10^{-6}$ C um 0.2 m verschoben. "
         "Um wie viele J ändert sich ihre potentielle Energie?", "0.002", "0.002 J"),
     ["ΔE=0.002 J", "W=0.002 J", "0.002 J"], ["q=0.002 J", "E=0.002", "q=0.002"]),
    # No times sign before a bracket.
    (row("Berechne $a$.", "8"),
     ["2(1+3)=8", "(3-1)(1+3)=8", "(1+3)(2) = 8", "2(1+3)=2·4=8"],
     ["2(1+4)=8", "2(1+3)=9", "2+(1+3)=8", "(3-1)(1+4)=8"]),
    (row("Berechne den grössten Tagesgewinn. (Einheit: Fr.)", "450", "450 Fr"),
     ["(35-20)(100-70)=450"], ["(35-20)(100-60)=450"]),
    # `von` between a fraction and a number; between two numbers it is no product.
    (row("Berechne $\\frac{4}{13}$ von 169.", "52"),
     ["4/13 von 169 = 52", "4/13 of 169 = 52", "4/13 de 169 = 52", "4/13 di 169 = 52"],
     ["4/13 von 169 = 53", "13/4 von 169 = 52", "4 von 13 = 52"]),
    # The unknowns in brackets, each with its value.
    (row("Löse das System $x=2$, $x+y=5$, $y+z=9$. (Gib $x$, $y$ und $z$ in dieser Reihenfolge an, "
         "durch Semikolons getrennt.)", "2; 3; 6", "x=2; y=3; z=6"),
     ["(x|y|z)=(2|3|6)", "(x,y,z)=(2,3,6)", "(x; y; z) = (2; 3; 6)", "(z|y|x)=(6|3|2)"],
     ["(x|y|z)=(6|3|2)", "(z|y|x)=(2|3|6)", "(x|y|z)=(2|3)", "(a|b|c)=(2|3|6)", "(x|x|x)=(2|3|6)"]),
    (row("$a=(1, 0)$, $b=(0, 1)$. Wie lauten die beiden Koordinaten von $a+b$? "
         "(Durch ein Semikolon getrennt: $x$; $y$)", "1; 1", "(1; 1)"),
     ["(x|y)=(1|1)"], ["(a|b)=(1|1)"]),
    # How many times.
    (row("Wie oft prellt Lena den Ball mehr als Mia?", "8", "8-mal"),
     ["8x", "8×", "8 x", "8-mal"], ["9x", "x8", "8y", "8x=8y"]),
    (row("Wie viele Kinder sind es?", "8", "8 Kinder"), ["8 Kinder"], ["8x", "8×", "8-mal"]),
    (row("Wievielmal so hoch ist die zweite Säule, und wievielmal so gross ist der Umsatz? "
         "(durch ein Semikolon getrennt)", "2; 1.25"),
     ["2-mal; 1.25-mal", "2 times; 1.25 times", "2 fois; 1.25 fois", "2 volte; 1.25 volte"],
     ["1.25-mal; 2-mal", "2 kg; 1.25 kg", "2-mal; 1.5-mal"]),
    # The price of one.
    (row("Zu welchem Stückpreis muss sie die übrigen Setzlinge verkaufen, damit sie 96 Fr. einnimmt?",
         "1.50", "1.50 Fr."),
     ["1.50 Fr. pro Setzling", "CHF 1.50 pro Setzling", "1.50 Fr. pro Stück"],
     ["1.50 Fr. pro kg", "1.60 Fr. pro Setzling", "1.50 kg pro Setzling"]),
    (row("Wie viele Franken kostet 1 kg Bergkäse?", "42.50", "42.50 Fr."),
     ["42.50 Fr. pro kg", "42.50 Fr./kg", "42.50 CHF per kg", "42.50 Fr. pro Kilogramm"],
     ["42.50 Fr. pro g", "42.50 Fr. pro Stück", "42.50 Fr. pro 100 g", "4.25 Fr. pro kg"]),
    (row("Wie viele Franken kostet eine Fahrt von 12 km?", "42", "42 Fr."),
     ["42 Fr."], ["42 Fr. pro km"]),
    # The comma in `C(5,0)` separates.
    (row("Wie viel ist $C(5,0)$?", "1"),
     ["C(5,0)=1", "C(5, 0)=1", "C(5;0)=1"], ["C(5,1)=1", "C(6,0)=1", "C(5,0)=5"]),
    # --- after the release of the thirteenth sample ---
    # At which value of the variable, in the words of each language.
    *((row(prompt, "3", "x=3"),
       ["pour x=3", "per x=3", "bei x=3", "at x=3", "für x=3", "for x=3"],
       ["pour x=4", "pour y=3", "pour f=3", "ohne x=3"]) for prompt in (
        "$f(x)=x^{2}-6x+5$. An welcher Stelle wechselt $f$ von fallend zu steigend?",
        "$f(x)=x^{2}-6x$. Für welches $x$ ist $f'(x)=0$?",
    )),
    (row("Löse $x+4=7$.", "3", "x=3"), ["x=3"], ["pour x=3"]),
    # Radians written out, where the author lists `rad`.
    (row("Wie gross ist die kleinste positive Periode von $y=\\sin (2x)$? ($x$ im Bogenmass)",
         "π", "pi", "π rad"),
     ["π rad", "π radians", "pi radians", "π radianti", "π Radiant", "pi Radiant"],
     ["2π radians", "π Grad", "π degrees", "π rad/s"]),
    (row("Wie gross ist der Umfang in m?", "2", "2 m"), ["2 m"], ["2 radians", "2 Radiant"]),
    # The period the question asks for.
    (row("Eine Lampe brennt täglich 5 h. Wie viele kWh spart man pro Tag? (nur Zahl)", "0.16", "0.16 kWh"),
     ["0.16 kWh pro Tag", "0.16 kWh/Tag", "0.16 kWh am Tag", "0.16 kWh per day", "0.16 kWh a day",
      "0.16 kWh par jour", "0.16 kWh al giorno", "0.16 pro Tag"],
     ["0.16 kWh pro Stunde", "0.16 kWh/h", "0.16 kWh pro Woche", "0.17 kWh pro Tag", "0.16 kW pro Tag",
      "0.16 kWh pro Tag pro Tag", "0.16 ad"]),
    (row("Wie viele Kilometer sind das durchschnittlich pro Stunde?", "12", "12 km", "12 km/h"),
     ["12 km pro Stunde", "12 km/h", "12 pro Stunde"],
     ["12 km/h pro Stunde", "12 km pro Tag", "12 km pro Minute"]),
    (row("Wie viele Wellen empfängt er pro Sekunde (also welche Frequenz in Hz)?", "440", "440 Hz"),
     ["440 pro Sekunde"], ["440 Hz pro Sekunde"]),
    (row("Wie viele Tage braucht man bei 40 Stück pro Tag?", "15", "15 Tage"),
     ["15 Tage"], ["15 pro Tag", "15 Tage pro Tag"]),
    (row("Eine Pumpe fördert 12 l pro Minute. Wie viele Liter sind das in 5 Minuten?", "60", "60 l"),
     ["60 l"], ["60 l pro Minute", "60 l/min"]),
    # A fraction of a decimal number is read as a result too, and is no error.
    (row("Berechne $x$.", "0.8125"), ["6.5:8=0.8125"], ["6.5:8=6.6/8", "x=6.5/0"]),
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


@pytest.mark.parametrize(
    ("german", "italian", "locale", "right"),
    [
        ("Wie viele Zentimeter misst sein Umfang?", "Quanti centimetri misura il suo perimetro?", "it", True),
        ("Wie viele Zentimeter misst sein Umfang?", "Quanti centimetri misura il suo perimetro?", "de", False),
        # Of a circle, and where the perimeter is not what is asked for.
        ("Wie viele Zentimeter misst sein Umfang?", "Quanti cm misura la sua circonferenza?", "it", False),
        ("Der Umfang ist 40 cm. Wie lang ist die Seite in cm?",
         "Il perimetro è 40 cm. Quanto è lungo il lato in cm?", "it", False),
    ],
)
def test_the_italian_name_of_a_perimeter(german: str, italian: str, locale: str, right: bool) -> None:
    challenge = row(german, "26", "26 cm", it=italian)
    assert judge_challenge("2p = 26 cm", challenge, locale=locale) is right
    assert not judge_challenge("2p = 13 cm", challenge, locale=locale)


@pytest.mark.parametrize(
    "answer",
    [
        "x=6.5/8", "2·3=6.5/8", "x=6.5/0", "3/0", "0/0", "3x+4=22;x=6.5/8",
        # More digits than a decimal keeps, and what an ambiguous pattern would try for hours.
        "9" * 200, "9" * 40 + ".5", "x=" + "9" * 40, "1.1" * 60, "a" * 200, "1 " * 100, "(" * 200,
        "kgV(4,6)=12" + "a" * 60 + "!", "(((((((9^9)^9)^9)^9)^9)^9)^9)", "2(" * 80 + ")" * 40,
    ],
)
def test_no_answer_stops_the_judge(answer: str) -> None:
    """In a process of its own, so that an endless match fails the test and does not hang it."""
    code = (
        "import sys; from stoa.services.answer_judging import judge_challenge as judge\n"
        "for prompt in ('Berechne $x$.', 'Wie gross ist das kgV von 4 und 6?'):\n"
        "    exercise = {'type': 'text_input', 'prompt': prompt, 'correct_answer': '7'}\n"
        "    assert judge(sys.argv[1], exercise) is False\n"
    )
    environment = os.environ | {"PYTHONPATH": os.pathsep.join(filter(None, sys.path)), "PYTHONUTF8": "1"}
    subprocess.run([sys.executable, "-c", code, answer], check=True, timeout=20, env=environment)

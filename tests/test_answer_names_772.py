"""The findings of the seventh and eighth sample of the exercise bank (stoa-backend#772):
what a pupil may write beside the right value, and what names another value."""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row

ORDERED = "(In dieser Reihenfolge, durch ein Semikolon getrennt.)"

CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    # An area and a volume in a figure without a unit.
    (row("Das Quadrat hat die Seite 4. Berechne den Flächeninhalt des Quadrats.", "16"),
     ["16 FE", "16 square units", "16 units²", "16 unités d'aire", "16 unità quadrate"],
     ["16 LE", "16 cm²", "16 VE", "16 cubic units"]),
    (row("Die Seite ist 4 cm lang. Berechne den Flächeninhalt.", "16"), ["16"], ["16 FE"]),
    (row("Fläche $k\\pi$: Wie gross ist der Flächeninhalt? (gib nur $k$ an.)", "6"),
     ["k=6"], ["6 FE", "A=6"]),
    (row("Ein Würfel hat die Kante 2. Wie gross ist sein Volumen?", "8"),
     ["8 VE", "8 cubic units", "8 unités de volume"], ["8 FE", "8 LE"]),
    # Two values by the names the prompt asks for.
    (row(f"Bestimme die Längen von $BF$ und $EC$. {ORDERED}", "13; 7"),
     ["BF=13, EC=7", "BF = 13; EC = 7", "EC=7; BF=13", "FB=13; CE=7"],
     ["EC=13; BF=7", "BF=13, BE=7", "BF=7; EC=13"]),
    (row("Gib die Länge von $A'B'$ und die Grösse von $\\angle A'$ an (durch ein Semikolon getrennt).",
         "7; 40", "7; 40°"),
     ["A'B'=7; ∠A'=40°", "A'B' = 7, ∠A' = 40"], ["A'B'=40; ∠A'=7", "AB=7; ∠A'=40"]),
    (row(f"Eine Lösung von $x^{{2}}+kx+6=0$ ist 2. Bestimme $k$ und die andere Lösung. {ORDERED}",
         "-5; 3", "k=-5; x=3"),
     ["x=3; k=-5", "k=-5; x_2=3", "x_1=3; k=-5"], ["x=-5; k=3", "x_2=-5; k=3", "k=3; x=-5"]),
    (row("Der Winkel ist $a^{\\circ}b'$. Gib $a$ und $b$ an, durch ein Semikolon getrennt.", "64; 42"),
     ["a=64, b=42", "64°; 42'", "a=64°; b=42'"], ["a=42, b=64", "64'; 42°"]),
    # The ratio and the size asked for.
    (row("Wie gross ist nach 6 Tagen das Verhältnis $N_{A} / N_{B}$ der Kerne?", "0.5", "1/2", "1:2"),
     ["N_A/N_B = 0.5", "N_A/N_B = 1/2", "N_A : N_B = 1 : 2"], ["N_B/N_A = 0.5", "N_A = 0.5"]),
    (row("$z_{1}=2+5i$ und $z_{2}=3+7i$. Wie gross ist $|z_{1} + z_{2}|$?", "13"),
     ["|z1+z2|=13", "|z_1 + z_2| = 13"], ["z1+z2=13", "z=13"]),
    (row("$a=(2, 3, 6)$. Wie gross ist $|a|$?", "7"), ["|a| = 7", "√49=7"], ["a=7", "b=7", "√48=7"]),
    # The direction and the comparison of the prompt.
    (row("Wie viele Meter musst du noch nach Osten gehen?", "30"),
     ["30 m nach Osten", "noch 30 m", "30 m east"], ["30 m nach Westen", "30 m west", "30 m nach oben"]),
    (row("Du gehst nach Süden. Wie viele Meter nördlich vom Haus bist du?", "40"),
     ["40 m nach Norden", "40 m nördlich"], ["40 m südlich", "40 m nach Süden"]),
    (row("Wie viel hat er weniger gekostet? Gib den Betrag in Franken an.", "5"),
     ["5 Fr. weniger"], ["5 Fr. mehr"]),
    (row("Welche Figur besteht aus mehr als 2000 Plättchen?", "334"), ["334"], ["334 mehr"]),
    (row("Wie viele Kinder müssen ihnen helfen?", "5", en="How many children have to help them?"),
     ["noch 5 Kinder", "5 more children"], ["5 Kinder weniger"]),
    (row("Wie viele Daten gehören zur Klasse 11 bis 20?", "9"), ["9 Daten"], ["noch 9"]),
    # A quantity by its usual names, and by the letter of nothing else.
    (row("Wie gross ist der Mittelwert der Daten 5, 9?", "7"),
     ["Mittelwert = 7", "Durchschnitt: 7", "mean = 7", "x̄ = 7", "m=7"],
     ["Median = 7", "Summe = 7", "n=7", "σ=7", "Spannweite 7"]),
    (row("Wie hoch war der angeschriebene Preis? (in Franken)", "200"),
     ["Preis = 200", "price = 200"], ["Rabatt = 200"]),
    (row("Welchen Koeffizienten hat $x^{2}$ in der Entwicklung von $(1+x)^{3}$?", "3"),
     ["coefficient = 3"], ["n=3", "k=3", "x=3"]),
    (row("Der Radius ist 3, der Mittelpunktswinkel 120°. Wie lang ist der Bogen?", "2π"),
     ["b=2π", "l=2π", "s=2π"], ["r=2π", "A=2π", "α=2π"]),
    (row("Radius 13, Abstand der Sehne vom Mittelpunkt 5. Wie lang ist die Sehne?", "24"),
     ["s=24"], ["r=24", "d=24"]),
    (row("Eine Gerade hat die Steigung 2. Wie gross ist die Steigung der zweiten Geraden?", "-1/2"),
     ["m=-1/2", "m_2=-1/2"], ["m_1=-1/2"]),
    (row("Die Normalverteilung hat die Standardabweichung 1. Wo liegt der Endpunkt?", "3"),
     ["x=3"], ["σ=3", "μ=3"]),
    (row("$f$ ist gerade und $f(2)=7$. Wie gross ist $f(-2)$?", "7"), ["y=7", "f(-2)=7"], ["x=7"]),
    (row("Wie viele m ist der Blitz etwa entfernt? (nur die Zahl)", "1020"),
     ["s = 1020 m", "340 m/s · 3 s = 1020 m"],
     ["v = 1020", "F = 1020", "t=1020", "340 m/s · 3 s = 1020 km", "340 m/s · 4 s = 1020 m"]),
    (row("Wie viele m tief ist das Meer?", "3000"), ["Tiefe = 3000 m", "depth = 3000 m"], ["v=3000"]),
    (row("Wie gross ist die Verschiebung von $A$ nach $B$ in m?", "50"),
     ["AB = 50 m", "Δs = 50 m", "√(30² + 40²) = 50"], ["v=50", "AC = 50 m", "√(30² + 41²) = 50"]),
    (row("Wie viele nm beträgt die Wellenlänge des Lichts?", "600"),
     ["λ = 600 nm", "lambda = 600 nm"], ["f=600", "T = 600 nm"]),
    (row("Um wie viele μC nimmt die Ladung zu?", "20", "20 μC"), ["ΔQ = 20 μC", "Q=20"], ["F=20"]),
    (row("Mit welcher Durchschnittsgeschwindigkeit fährt sie? (km/h)", "100"),
     ["v=100", "v_m = 100"], ["s=100", "t=100"]),
    (row("Welche Höchstgeschwindigkeit in m/s kann es erreichen?", "30"),
     ["v_max=30", "v_{max} = 30 m/s", "vmax=30"], ["v_min=30", "P_max=30"]),
    (row("Wie gross ist der Gesamtwiderstand in Ω?", "15"), ["R_ges = 15 Ω", "R=15"], ["R_2=15"]),
    (row("Das Wievielfache der Fallbeschleunigung ist es?", "2"), ["2-fache"], ["m=2", "R=2"]),
    (row("Wie gross ist ein Nebenwinkel? (In Grad)", "110"), ["alpha=110°"], ["lambda=110"]),
    (row("Wie heisst der neue Zähler?", "3"), ["3"], ["lambda=3"]),
    (row("Wie gross ist die spezifische Ladung $\\frac{q}{m}$ des Ions?", "2000"),
     ["q/m=2000"], ["q=2000", "m=2000", "m/q=2000"]),
    (row("Berechne $|-12|-|5|+|0|$.", "7"), ["x=7", "|-12|-|5|+|0|=7"], []),
    # The value of a function, an expression, an equation.
    (row("Gegeben ist $y=2x^{2}-1$. Wie gross ist $y$ für $x=-3$?", "17"),
     ["f(-3)=17", "y(-3)=17", "y=17"], ["f(2)=17", "f(3)=17", "x=17"]),
    (row("Der Punkt $(2, m)$ liegt auf dem Graphen von $y=2x-1$. Bestimme $m$.", "3"),
     ["f(2)=3", "y(2)=3"], ["f(3)=3", "x=3"]),
    (row("Es ist $2^{m}=3$ und $2^{n}=5$. Berechne $2^{m+n+1}$.", "30"),
     ["2^(m+n+1)=30"], ["2^(m+n)=30", "2^(m+n)+1=30"]),
    (row("Wie gross ist $c^{2} = a^{2} + b^{2}$?", "25"),
     ["a²+b²=25", "c²=25", "c²=a²+b²=25"], ["c=25", "a²-b²=25"]),
    (row("Berechne das Quadrat von $PP'$ (also den Wert von $PP'^{2}$).", "50"),
     ["PP'²=50", "PP'^2=50", "5²+5²=50"], ["PP'=50", "5²+6²=50"]),
    (row("Es ist $AB=7$. Berechne die Länge von $CD$.", "7"), ["CD=AB=7"], ["AB=7", "CD=AC=7"]),
    (row("Wie gross ist $OP^{2}$?", "10"), ["OP²=1+9=10", "1²+3²=10"], ["OP²=1+8=10", "OP=1+9=10"]),
    (row("Berechne $\\sin 30^{\\circ}$.", "1/2"), ["sen 30° = 1/2"], ["cos 30° = 1/2", "sen 60° = 1/2"]),
    (row("Berechne $(-8)+5$ und $(-3)+(-4)$.", "-3; -7"), ["(-3); (-7)"], ["(-7); (-3)", "(3); (-7)"]),
    # Words of the question, a remainder, a box, a person.
    (row("Spannweite und Varianz der Daten? (Zuerst die Spannweite, dann die Varianz.)", "4; 8/3"),
     ["Spannweite 4; Varianz 8/3", "Varianz 8/3; Spannweite 4"], ["Spannweite 8/3; Varianz 4"]),
    (row("Wie gross ist der kleinste Wert von $x+y$?", "8"), ["min=8", "Minimum 8"], ["max=8"]),
    (row("Quotient und Rest: $45 : 6$.", "7; 3"),
     ["45 : 6 = 7 Rest 3", "45:6=7 R 3", "Quotient 7; Rest 3", "7; Rest 3", "quoziente 7; resto 3"],
     ["45 : 6 = 6 Rest 9", "45 : 6 = 3 Rest 7", "Rest 7; Quotient 3", "44 : 6 = 7 Rest 3"]),
    (row("$760 - \\square = 430$. Welche Zahl ist □?", "330"), ["□=330", "□ = 330"], ["□=430"]),
    (row("Lea und Nico teilen. Wie viel Geld erhält Nico?", "151.4", "151.4 Fr.",
         en="Lea and Nico share. How much money does Nico get?"),
     ["Nico = 151.40", "Nico: 151.40 Fr."], ["Lea = 151.40"]),
    (row("Wie viele spielen schätzungsweise gern Fussball?", "150"),
     ["etwa 150", "about 150", "environ 150", "circa 150"], ["über 150"]),
    ({**row("Löse $x^{2}+6x-7=0$. (Trenne die Lösungen durch ein Semikolon.)", "1; -7"),
      "answers_unordered": True}, ["x=1 oppure x=-7", "1 oppure -7"], ["1 oppure 7"]),
    # The ninth and tenth audit.
    (row("Ab wie vielen Besuchen ist das Abo günstiger?", "11"),
     ["ab 11", "ab 11 Besuchen", "from 11", "à partir de 11", "dès 11", "da 11", "mindestens 11"],
     ["höchstens 11", "mehr als 11", "über 11", "bis 11", "ab 12"]),
    (row("Wie viele Besuche sind es?", "11"), [], ["ab 11", "mindestens 11"]),
    (row("Das Becken soll in höchstens 4 h voll sein. Wie viele m³/h muss $v$ mindestens betragen?", "15"),
     ["mindestens 15", "at least 15", "au moins 15 m³/h", "almeno 15"],
     ["höchstens 15", "mehr als 15", "mindestens 16"]),
    (row("Wie gross ist die Fläche höchstens? (in m²)", "25"),
     ["höchstens 25 m²"], ["mindestens 25 m²", "höchstens 25 m"]),
    (row("Wie gross ist die Wahrscheinlichkeit, mindestens einmal zu treffen?", "26/27"),
     [], ["mindestens 26/27"]),
    (row("Wie viel kostet ein Stift, wie viel ein Heft? (In Fr., durch ein Semikolon getrennt)", "2; 3"),
     ["CHF 2; CHF 3", "Fr. 2; Fr. 3", "2 CHF; 3 CHF", "CHF 2 und CHF 3"],
     ["CHF 3; CHF 2", "EUR 2; EUR 3", "CHF 2; EUR 3", "CHF 2; CHF 4"]),
    (row("$a=(2,-1,2)$. Wie gross ist $|a|^{2}$?", "9"),
     ["|a|²=9", "|a|^2=9"], ["|a|=9", "|a|²=3", "a²=8"]),
    (row("Bestimme den Kehrwert als Bruch.", "-2/3"),
     ["2/(-3)", "2/-3", "2 / (-3)", "x=2/(-3)", "4/(-6)"], ["3/(-2)", "4/(-3)", "-2/(-3)", "2/3", "2/(3)"]),
    (row("Wie viele Säcke werden voll, und wie viele Bälle bleiben übrig?", "4; 3", "4, 3",
         en="How many bags are full, and how many balls are left over?",
         fr="Combien de sacs sont pleins et combien de balles restent ?",
         it="Quanti sacchi si riempiono e quanti palloni avanzano?"),
     ["4 Säcke; 3 Bälle", "4 bags; 3 balls", "4 sacs ; 3 balles", "4 sacchi; 3 palloni",
      "4 Säcke, 3 Bälle", "4 Säcke; 3 Bälle übrig", "4 bags; 3 balls left over", "4; 3 Bälle"],
     ["4 Bälle; 3 Säcke", "3 Säcke; 4 Bälle", "4 Säcke; 3 Säcke", "4 Hunde; 3 Bälle", "4 Säcke"]),
    (row("Löse die Klammer auf: $-(2x-3y+1)$.", "-2x+3y-1"),
     ["-(2x-3y+1) = -2x+3y-1"],
     ["-(2x-3y+1) = -2x-3y-1", "(2x-3y+1) = -2x+3y-1", "2x-3y+1 = -2x+3y-1"]),
    (row("Ein Rechteck ist $a+2$ lang und $a$ breit. Wie lautet sein Umfang?", "4a+4"),
     [], ["a+2=4a+4"]),
    (row("Eine Schnur ist um das Paket gelegt. Wie viele Zentimeter der Schnur bleiben übrig?", "42"),
     ["42 cm Schnur", "42 cm der Schnur", "42 Zentimeter Schnur"],
     ["42 cm Paket", "42 m Schnur", "42 Schnur"]),
    (row("Eine Schneiderin zerschneidet eine Stoffbahn. Wie viele Stücke erhält sie aus derselben Stoffbahn?", "50"),
     ["50 Stück Stoff", "50 Stücke Stoff"], ["50 Stück Holz", "50 Stück Schneiderin", "50 m Stoff", "50 Stoff"]),
    (row("Wie viel Franken hat er noch?", "20"),
     ["50 Fr. - 30 Fr. = 20 Fr."], ["50 Fr. - 20 Fr. = 20 Fr.", "50 Fr. - 30 m = 20 Fr."]),
]


@pytest.mark.parametrize(
    ("answer", "exercise"), [(answer, case) for case, good, _bad in CASES for answer in good]
)
def test_the_right_value_by_another_name_counts(answer: str, exercise: dict[str, Any]) -> None:
    assert judge_challenge(answer, exercise, locale="de")


@pytest.mark.parametrize(
    ("answer", "exercise"), [(answer, case) for case, _good, bad in CASES for answer in bad]
)
def test_the_name_of_something_else_is_wrong(answer: str, exercise: dict[str, Any]) -> None:
    assert not judge_challenge(answer, exercise, locale="de")

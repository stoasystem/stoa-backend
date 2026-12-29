"""Formulas in letters that are worked out, equal fractions and other writings (#772, the last two samples).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        r"In $\triangle ABC$ liegen $D$ auf $AB$ und $E$ auf $AC$, $DE\parallel BC$, $AD=4$, "
        "$DB=2$, $EC=3$. Berechne $AC$.",
        "9", "AC=9"
    ),
     ["AC=AE+EC=9", "AC=6+3=9", "AC=9", "AC=EC+AE=9", "AC = AE + EC = 6 + 3 = 9"],
     ["AC=AD+EC=9", "AC=AD*EC=9", "AC=AD·EC=9", "AC=AD+DB=9", "AC=DB+EC=9", "AD=9"]),
    (row(
        r"Der Kreis um $O$ hat den Radius 6. $PA$ berührt den Kreis im Punkt $A$, $\angle "
        r"P=30^{\circ}$. Berechne $OP$.",
        "12", "OP=12"
    ),
     ["OP=2*OA=12", "OP=2·OA=12", "6/sin(30°)=12", "6:sin(30°)=12", "OP=6/sin(30°)=12", "OP=6:sin(30°)=12",
      "OP=2·6=12", "OP=12"],
     ["OP=3*OA=12", "6/sin(60°)=12", "6/cos(30°)=12", "OP=6/sin(60°)=12", "6·sin(30°)=12", "OP=OA=12"]),
    (row(
        "Ein Amperemeter zeigt im Stromkreis einer Taschenlampe die Stromstärke 0.25 A an. Wie "
        "gross ist diese Stromstärke in mA? (nur den Zahlenwert)",
        "250", "250 mA", "250 Milliampere"
    ) | {"subject_id": "physics"},
     ["I=250 mA", "I=250", "250 mA", "0.25·1000=250"],
     ["U=250 mA", "R=250", "U=250", "P=250", "Q=250"]),
    (row(
        "Bei einer Spannung von 6 V fliesst 100 s lang ein Strom von 0.5 A. Wie viel Arbeit in J "
        "verrichtet der Strom? (nur Zahl)",
        "300", "300 J"
    ) | {"subject_id": "physics"},
     ["W=300 J", "W=300", "W=U·I·t=300 J", "300 J", "W=6·0.5·100=300 J"],
     ["U=300 J", "U=300", "I=300", "P=300 J"]),
    (row(
        "Ein Akku mit 12 V Quellenspannung liefert 2 min lang einen konstanten Strom von 5 A. "
        "Wie viel Arbeit verrichtet die nichtelektrostatische Kraft im Akku insgesamt, in J? "
        "(nur den Zahlenwert)",
        "7200", "7200 J", "7.2 kJ"
    ) | {"subject_id": "physics"},
     ["W=7200", "W=7200 J", "7200 J"],
     ["U=7200", "U=7200 J"]),
    (row(
        "Ein Alphateilchen (Ladung $2e$) wird aus der Ruhe mit einer Spannung von 500 V "
        "beschleunigt. Wie viele eV kinetische Energie erhält es? (nur Zahl)",
        "1000", "1000 eV", "1 keV"
    ) | {"subject_id": "physics"},
     ["W=1000 eV", "E=1000 eV"],
     ["U=1000 eV", "U=1000"]),
    (row(
        r"Berechne: $\frac{1}{2} - \frac{1}{3} = ?$ Gib das Ergebnis als Bruch an.",
        "1/6"
    ),
     ["2/12", "1/6", "3/18", "x=2/12", "6/36"],
     ["2/6", "1/12", "3/12", "2/13", "0/0", "1/0"]),
    (row(
        r"Rechne: $\frac{1}{5}+\frac{2}{5}=?$",
        "3/5", "0.6"
    ),
     ["6/10", "3/5", "9/15", "1/5+2/5=6/10"],
     ["3/10", "6/5", "5/3"]),
    (row(
        "Bestimme den Kehrwert von $-4$.",
        "-1/4", "-0.25"
    ),
     ["-1/4", "-2/8"],
     ["2/8", "-8/2"]),
    (row(
        r"Eine Schnur von $\frac{3}{4}$ m wird in 3 gleich lange Stücke geschnitten. Wie viele "
        "Meter ist jedes Stück lang?",
        "1/4", "3/12", "0.25", "1/4 m", "0.25 m", "0,25 Meter", "1/4 Meter"
    ),
     ["6/24 m", "3/12", "2/8 m"],
     ["2/8 kg", "3/8 m"]),
    (row(
        r"Erweitere den Bruch $\frac{1}{4}$ mit 2. Wie heisst der neue Bruch?",
        "2/8"
    ),
     ["2/8"],
     ["1/4", "4/16", "3/12"]),
    (row(
        r"Vergleiche $\frac{2}{3}$ und $\frac{3}{4}$. Welcher Bruch ist grösser?",
        "3/4", "9/12", "3/4 > 2/3", "3/4>2/3", "2/3 < 3/4", "2/3<3/4"
    ),
     ["3/4", "9/12"],
     ["2/3", "6/8", "8/12"]),
    (row(
        r"Ordne $-1.2$, 0, $-2$, $\frac{3}{2}$, $-\frac{1}{2}$ von der kleinsten zur grössten "
        "Zahl. Welche Zahl steht an dritter Stelle?",
        "-1/2", "-0.5"
    ),
     ["-1/2"],
     ["-2/4"]),
    (row(
        r"Gegeben sind die Zahlen $4.65$, $\frac{23}{5}$, $\frac{37}{8}$, $\frac{14}{3}$ und "
        r"$\frac{55}{12}$. Welche dieser Zahlen ist die grösste? Gib sie so an, wie sie in der "
        "Liste steht.",
        "14/3", "4 2/3"
    ),
     ["14/3"],
     ["28/6"]),
    (row(
        "Kürze den Bruch 12/18 so weit wie möglich. Schreibe das Ergebnis als a/b.",
        "2/3"
    ),
     ["2/3"],
     ["4/6", "12/18"]),
    (row(
        r"$\frac{6}{7}$ eines Blattes Papier werden in Teile zu je $\frac{2}{7}$ aufgeteilt. Wie "
        "viele Teile gibt es?",
        "3", "3 Teile"
    ),
     ["6/7 : 2/7 = 3", "6/7:2/7=3", "(6/7):(2/7)=3", "6/7 ÷ 2/7 = 3", "6/7 : 2/7 = 3 Teile"],
     ["6/7:2/7=2", "6/7:3/7=3"]),
    (row(
        r"Rechne: $6:\left(\frac{2}{5}\right) = ?$",
        "15", "30/2"
    ),
     ["6:2/5=15", "6 : 2/5 = 15", "6÷2/5=15", "6:(2/5)=15", "6·5/2=15"],
     ["6:2/5=0.6", "6:5/2=15"]),
    (row(
        "Der Supplementwinkel eines Winkels beträgt 120°. Wie viele Grad misst der "
        "Komplementwinkel dieses Winkels?",
        "30", "30°", "30 Grad"
    ),
     ["180°-120°=60°; 90°-60°=30°", "180-120=60; 90-60=30", "180° - 120° = 60°, 90° - 60° = 30°", "30°"],
     ["180°-120°=50°; 90°-60°=30°", "180°-120°=60°; 90°-50°=30°", "180°-120°=60°; 90°-60°=40°",
      "180°-120°=60°"]),
    (row(
        "Berechne $C(8,5)$ möglichst geschickt.",
        "56"
    ),
     ["8!/(5!·3!)=56", "8!/(5!*3!)=56", "8!/(3!·5!)=56", "C(8,5)=8!/(5!·3!)=56", "C(8,3)=56",
      "8·7·6/(3·2·1)=56"],
     ["8!/(4!·4!)=56", "8!/(5!·3!)=65", "8!/(5!·2!)=56", "C(8,4)=56"]),
    (row(
        "Ein gleichseitiges Dreieck hat den Umkreisradius 6. Berechne seinen Inkreisradius.",
        "3", "r=3"
    ),
     ["6*sin(30°)=3", "3 LE", "3 Einheiten", "r=3", "3 units"],
     ["3 FE", "3 cm", "6*sin(60°)=3"]),
    (row(
        "Eine Stadt hat 846 300 Einwohner. Runde die Einwohnerzahl auf Zehntausender.",
        "850000", "850000 Einwohner", "ca. 850000", "rund 850000"
    ),
     ["846 300 ≈ 850 000", "846300≈850000", "850 000", "846'300 ≈ 850'000"],
     ["846 300 ≈ 840 000", "846 300 ≈ 846 000", "846 300", "840 000 ≈ 850 000", "846 300 = 850 000",
      "854 000 ≈ 850 000"]),
    (row(
        "Runde 12 345 auf Tausender. Wie lautet das Ergebnis? (Schreib die Zahl mit allen "
        "Ziffern aus.)",
        "12000", "12 000"
    ),
     ["12345≈12000", "12 345 ≈ 12 000", "12 000"],
     ["12345≈13000", "12345=12000", "12400≈12000", "12345≈12300"]),
    (row(
        "Im Rechteck $ABCD$ ist $AB=6$ und $BC=8$. Das Rechteck wird an der Geraden $AB$ "
        "gespiegelt; $C'$ ist das Bild von $C$. Wie gross ist der Abstand zwischen $C$ und $C'$?",
        "16"
    ),
     ["CC'=16", "CC'=2*8=16", "C'C=16", "16 LE", "16", "CC' = 2·8 = 16"],
     ["BC'=16", "CC'=2*9=16", "AC'=16", "AC=16"]),
    (row(
        "$A$ und $B$ liegen auf derselben Seite der Geraden $l$, $A'$ ist das Spiegelbild von "
        "$A$ an $l$, und $A'B=9$. Der Punkt $P$ bewegt sich auf $l$. Wie gross ist der kleinste "
        "Wert von $PA+PB$?",
        "9"
    ),
     ["9 LE", "9", "9 Einheiten", "9 units"],
     ["9 FE", "9 cm", "9°"]),
    (row(
        "Bestimme das kleinste gemeinsame Vielfache (kgV) von 6 und 5.",
        "30", "kgV = 30"
    ),
     ["m.c.m.=30", "mcm=30", "m.c.m. = 30", "kgV=30", "k.g.V. = 30", "L.C.M.=30", "p.p.c.m.=30"],
     ["M.C.D.=30", "MCD=30", "g.g.T.=30", "m.c.m.=60"]),
    (row(
        "Wie viel Uhr ist Viertel nach drei am Nachmittag im 24-Stunden-Format?",
        "15.15", "15:15", "15.15 Uhr", "15:15 Uhr"
    ),
     ["15.15 h", "15:15 h", "15.15 Uhr", "15 h 15", "15:15"],
     ["3.15 h", "15.45 h", "15.15 m", "3:15 h"]),
    (row(
        "Wie viel Uhr ist Viertel vor zehn am Abend im 24-Stunden-Format?",
        "21.45", "21:45", "21.45 Uhr", "21:45 Uhr"
    ),
     ["21.45 h", "21:45 h"],
     ["9.45 h", "21:15 h"]),
    (row(
        "Zerlege 5 in zwei Teile. Ein Teil ist 2. Wie viel ist der andere Teil?",
        "3"
    ),
     ["2+3=5", "3+2=5", "5=2+3", "5-2=3", "3"],
     ["1+4=5", "2+3=6", "4+1=5", "2+2=5", "5"]),
    (row(
        "Jemand sagt: $36 : 6 = 5$. Überprüfe die Aussage mit einer Malrechnung. Wie lautet das "
        "richtige Ergebnis von $36 : 6$?",
        "6"
    ),
     ["6·6=36", "6*6=36", "6 x 6 = 36", "36:6=6", "36=6·6", "6"],
     ["6·5=30", "9·4=36", "5·6=36", "36", "12·3=36"]),
    (row(
        "Ein Theater hat in der 1. Reihe 20 Plätze, jede weitere Reihe hat 2 Plätze mehr. Wie "
        "viele Plätze hat die 6. Reihe?",
        "30", "30 Plätze"
    ),
     ["a_6=30", "a6=30", "30", "30 Plätze", "a_6=20+5·2=30", "x=30"],
     ["a_1=30", "a_5=30", "a1=30", "a_7=30", "a_16=30", "a_1=20+5·2=30"]),
    (row(
        "Die ersten vier Glieder einer Folge sind 1, 3, 5, 7. Wie gross ist die Summe aus dem 1. "
        "und dem 4. Glied?",
        "8"
    ),
     ["8", "1+7=8", "a_1+a_4=8", "S=8", "a_4+a_1=8"],
     ["a_1=8", "a_4=8", "a1=8", "a_4=1+7=8", "a_1+a_3=8", "S_4=8"]),
    (row(
        "Ein Theater hat in der 1. Reihe 20 Plätze, jede weitere Reihe hat 2 Plätze mehr. Wie "
        "viele Plätze haben die ersten 6 Reihen zusammen?",
        "150", "150 Plätze"
    ),
     ["150", "S_6=150", "S=150"],
     ["a_6=150", "a_1=150", "S_5=150"]),
    (row(
        "Wie lautet das 3. Glied der Folge 3, 5, 7, 9?",
        "7"
    ),
     ["7", "a_3=7"],
     ["a_1=7", "a_4=7"]),
    (row(
        "5 Mitschülerinnen und Mitschüler stellen sich für ein Foto in eine Reihe, alle stehen "
        "mit drauf. Wie viele Aufstellungen gibt es?",
        "120", "120 Aufstellungen"
    ),
     ["5!=120", "5! = 5·4·3·2·1 = 120", "5·4·3·2·1=120", "5! = 120 Aufstellungen", "120"],
     ["5!=60", "6!=120", "5!=5·4·3=120", "4!=120"]),
    (row(
        "Die Buchstaben $A$, $B$ und $C$ sind verschieden. Alle drei werden in eine Reihe "
        "gelegt. Wie viele Möglichkeiten gibt es?",
        "6", "6 Möglichkeiten"
    ),
     ["3!=6", "3·2·1=6", "3! = 3·2·1 = 6", "3!=6 Möglichkeiten"],
     ["3!=7", "4!=6", "2!=6"]),
    (row(
        "Auf wie viele Arten kann man 4 verschiedene Elemente in einer Reihe anordnen?",
        "24", "24 Arten", "24 Möglichkeiten"
    ),
     ["4!=24"],
     ["4!=20"]),
    (row(
        "Für welche Werte von $m$ ist der Graph von $y=(m-1)x+2$ nicht parallel zur $x$-Achse? "
        "Gib die Bedingung für $m$ an.",
        "m≠1", "m ≠ 1", "m≠ 1", "m ≠1", "m!=1", "m != 1", "m<>1", "m ungleich 1", "m nicht gleich 1"
    ),
     ["m≠1", "m ist ungleich 1", "m nicht 1", "alle ausser 1", "m is not 1", "m is not equal to 1",
      "m est différent de 1", "m è diverso da 1", "m ungleich 1", "m ist nicht 1", "m ist nicht gleich 1",
      "m darf nicht 1 sein", "alle Zahlen ausser 1", "all except 1", "tous sauf 1", "tutti tranne 1",
      "m n'est pas égal à 1", "m non è uguale a 1", "m≠1", "alle m ausser 1", "m ausser 1"],
     ["m=1", "m ist gleich 1", "m≠0", "m ist 1", "m nicht 0", "m ist ungleich 0", "alle ausser 0",
      "x ist ungleich 1", "1", "nur 1", "m is 1", "alle ausser -1", "m>1"]),
    (row(
        "Wie gross sind Summe und Produkt der Lösungen von $x^{2}-5x+6=0$? (In dieser "
        "Reihenfolge, getrennt durch ein Semikolon.)",
        "5; 6", "5;6", "5 ;6", "5 ; 6", "5, 6"
    ),
     ["x1+x2=5; x1·x2=6", "x_1+x_2=5; x_1·x_2=6", "x1+x2=5; x1*x2=6", "S=5; P=6", "5; 6", "Summe 5; Produkt 6",
      "x₁+x₂=5; x₁·x₂=6", "x1 + x2 = 5; x1 x2 = 6", "s=5; p=6", "x1+x2=5 und x1·x2=6"],
     ["P=5; S=6", "x1+x2=6; x1·x2=5", "x1·x2=5; x1+x2=6", "p=5; s=6", "x1+x2=5; x1-x2=6", "x1=5; x2=6",
      "Produkt 5; Summe 6", "x1·x2=5; x1·x2=6"]),
    (row(
        "Die Gleichung $2x^{2}-6x+1=0$ hat zwei reelle Lösungen. Bestimme ihre Summe und ihr "
        "Produkt. (In dieser Reihenfolge, getrennt durch ein Semikolon «;»; das Produkt als "
        "Bruch.)",
        "3; 1/2", "3;1/2", "3 ; 1/2", "3 ;1/2", "3, 1/2"
    ),
     ["x1+x2=3; x1·x2=1/2", "x_1+x_2=3; x_1·x_2=1/2", "S=3; P=1/2"],
     ["P=3; S=1/2", "x1+x2=1/2; x1·x2=3", "x1=3; x2=1/2"]),
    (row(
        "Vereinfache zuerst und berechne dann $2(x^{2}y+xy^{2})-(2x^{2}y-xy^{2})$ für "
        r"$x=\frac{1}{2}$ und $y=-2$.",
        "6"
    ),
     ["3xy²=6", "3xy^2=6", "3·x·y²=6", "3y²x=6", "6", "3xy² = 3·1/2·4 = 6"],
     ["3x²y=6", "5xy²=6", "3xy=6", "xy²=6", "3xy²=5", "3xy²", "-3xy²=6", "12x=6", "24x²=6"]),
    (row(
        "Vereinfache und berechne $2(a^{2}-ab)-(a^{2}-2ab)$ für $a=-1$ und $b=2$. (Gib nur den "
        "Endwert an.)",
        "1"
    ),
     ["a²=1", "1"],
     ["b=1", "a²b=1", "2a²=1", "ab=1"]),
    (row(
        "Berechne $ab-a$ für $a=-3$ und $b=-4$.",
        "15"
    ),
     ["15", "a(b-1)=15"],
     ["a(b+1)=15", "ab=15"]),
    (row(
        "Auf einer reibungsfreien waagrechten Fläche stösst ein Körper der Masse 2 kg mit 3 m/s "
        "auf einen ruhenden Körper der Masse 1 kg; danach haften die beiden aneinander. Wie "
        "viele J kinetische Energie gehen beim Stoss verloren? (nur Zahl)",
        "3", "3 J"
    ) | {"subject_id": "physics"},
     ["ΔE_k=3 J", "ΔE_k=9-6=3 J", "ΔEkin=3 J", "ΔE_c=3 J", "ΔKE=3 J", "ΔE=3 J", "E_k=3 J", "3 J", "ΔE_kin=3",
      "ΔEk=3"],
     ["ΔE_k=5 J", "ΔE_p=3 J", "ΔE_pot=3 J", "ΔU=3 V", "ΔE_k=9-6=4 J", "Δv=3 J", "ΔE_k=9-5=3 J"]),
    (row(
        "Zwei Säulen haben die Werte 80 und 100, die senkrechte Achse beginnt bei 70. Wievielmal "
        "so hoch wie die erste Säule ist die zweite im Diagramm?",
        "3", "3-mal", "3 mal", "3x", "dreimal", "3×", "drei mal",
        en="Two bars have the values 80 and 100, and the vertical axis starts at 70. How many times as tall as the first bar is the second one in the chart?",
        fr="Deux barres ont les valeurs 80 et 100, et l'axe vertical commence à 70. Dans le diagramme, par combien faut-il multiplier la hauteur de la première barre pour obtenir celle de la seconde ?",
        it="Due barre hanno i valori 80 e 100 e l'asse verticale parte da 70. Nel diagramma, per quanto bisogna moltiplicare l'altezza della prima barra per ottenere quella della seconda?"
    ),
     ["3-mal so hoch", "3 mal so hoch", "dreimal so hoch", "3-mal", "30:10=3", "3 times as tall",
      "three times as tall", "3 Mal so hoch", "3x so hoch", "3 times as tall as the first bar"],
     ["2-mal so hoch", "3-mal so breit", "zweimal so hoch", "2 times as tall", "3-mal höher"]),
    (row(
        "Ein Rechteck hat lange Seiten von 4 cm und kurze Seiten von 3 cm. Wie viele Zentimeter "
        "sind seine 4 Seiten zusammen lang?",
        "14", "14 cm",
        en="A rectangle has long sides of 4 cm and short sides of 3 cm. How many centimetres long are its 4 sides altogether?",
        fr="Un rectangle a des grands côtés de 4 cm et des petits côtés de 3 cm. Combien de centimètres mesurent ses 4 côtés en tout ?",
        it="Un rettangolo ha i lati lunghi di 4 cm e i lati corti di 3 cm. Quanti centimetri misurano in tutto i suoi 4 lati?"
    ),
     ["U=14 cm", "U=2·(4+3)=14", "P=14", "U=14", "14 cm", "u=14", "U=2·(4+3)=14 cm", "2·4+2·3=14"],
     ["A=14", "V=14", "U=2·(4+3)=15", "U=4+3=14", "U=14 cm²"]),
    (row(
        "Für ein Risotto rechnet man mit 80 g Reis pro Person. Für wie viele Personen reichen "
        "560 g Reis?",
        "7", "7 Personen",
        en="For a risotto you reckon 80 g of rice per person. How many people do 560 g of rice feed?",
        fr="Pour un risotto, on compte 80 g de riz par personne. Pour combien de personnes suffisent 560 g de riz ?",
        it="Per un risotto si calcolano 80 g di riso a persona. Per quante persone bastano 560 g di riso?"
    ),
     ["pour 7 personnes", "pour 7", "für 7 Personen", "für 7", "per 7 persone", "for 7 people"],
     ["pour 8 personnes", "pour 7 g", "pour 7 euros"]),
]


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, good, _bad in CASES for a in good])
def test_the_right_answer_counts(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, _good, bad in CASES for a in bad])
def test_what_says_something_else_is_wrong(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert not judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize("answer", [
    "1/" * 200 + "1:1=3", "AC=" + "AD+" * 60 + "EC=9", "9" * 400 + "/" + "9" * 399, "1°+1°=2°;" * 60 + "7°", "m." * 300 + "=30",
    "x" * 60 + "=6", "3xy^2=" * 25 + "7", "5!=" * 40 + "7", "alle " + "a " * 70 + "ausser 1",
])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise, _good, _bad in CASES:
        assert not judge_challenge(answer, exercise)


ENGLISH_TRIANGLE = row(
    "Ein Dreieck hat die Innenwinkel 30°, 60° und 90°. Was für ein Dreieck ist es? (nach Winkeln einteilen)",
    "rechtwinkliges Dreieck", "right triangle", "right-angled", "right",
    en="A triangle has interior angles of 30°, 60° and 90°. What kind of triangle is it? (classify by angles)",
)


@pytest.mark.parametrize(("answer", "right"), [
    ("right angled", True), ("right angled triangle", True), ("a right-angled triangle", True),
    ("acute angled", False), ("obtuse angled triangle", False), ("right angle", False),
])
def test_a_kind_of_triangle_needs_no_hyphen(answer: str, right: bool) -> None:
    assert judge_challenge(answer, ENGLISH_TRIANGLE, locale="en") is right


@pytest.mark.parametrize(("answer", "right"), [("2p=14", True), ("2p = 14 cm", True), ("2p=28", False)])
def test_an_italian_perimeter_is_2p(answer: str, right: bool) -> None:
    exercise = next(e for e, _good, _bad in CASES if "4 Seiten zusammen" in str(e["prompt"]))
    assert judge_challenge(answer, exercise, locale="it") is right

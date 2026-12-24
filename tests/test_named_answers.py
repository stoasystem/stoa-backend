"""Names of a rate, a point, the value of a model and an angle, and factors in either order (#772, the seventeenth sample).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        "$f(x)=x^{2}$. Wie gross ist die mittlere Änderungsrate von $f$ zwischen $x=1$ und "
        "$x=1+h$ für $h=1$?",
        "3"
    ),
     ["m=3", "3", "Steigung=3", "k=3"],
     ["f'(1)=3", "f'=3", "df/dx=3", "f'(2)=3", "y'=3", "f'(1)=2", "dy/dx=3"]),
    (row(
        "$f(x)=x^{2}$. Wie gross ist die mittlere Änderungsrate von $x=1$ bis $x=3$?",
        "4"
    ),
     ["m=4", "4", "Δy/Δx=4", "Δf/Δx=4", "Δy/Δx=8/2=4", "Δf/Δx=(9-1)/(3-1)=4"],
     ["f'=4", "df/dx=4", "f'(1)=4", "f'(3)=4", "dy/dx=4", "Δx/Δy=4"]),
    (row(
        "$f(x)=x^{2}$. Wie gross ist die mittlere Änderungsrate von $x=2$ bis $x=2.5$?",
        "9/2", "4.5", "4 1/2", "18/4"
    ),
     ["m=4.5", "9/2", "4 1/2"],
     ["f'=4.5", "df/dx=4.5"]),
    (row(
        "Lies im Koordinatensystem die Koordinaten des Punktes $D$ ab. Gib sie in der Form (x/y) "
        "an.",
        "(13/9)", "13/9", "(13|9)", "D(13/9)", "D(13|9)", "D=(13/9)", "D=(13|9)", "(13;9)", "D(13;9)", "13|9", "13;9"
    ),
     ["(13|9)", "13|9", "(13;9)", "D(13|9)", "D=(13|9)", "(13/9)", "x=13, y=9"],
     ["1 4/9", "(9|13)", "1.44", "26/18", "13:9", "139", "13.9", "(1 4/9)"]),
    (row(
        "Welchen Wert hat das Modell $y=100-8t$ bei $t=5$?",
        "60", "y=60"
    ),
     ["y(5)=60", "y=60", "60"],
     ["y(6)=60", "t(5)=60", "y(5)=50", "P(5)=60"]),
    (row(
        "Welchen Wert liefert das Modell $P=20+3t$ für $t=10$?",
        "50", "P=50"
    ),
     ["P(10)=50"],
     ["P(11)=50", "y(10)=50"]),
    (row(
        r"Welchen Wert liefert das Modell $N=5\cdot 2^{t}$ für $t=4$?",
        "80", "N=80"
    ),
     ["N(4)=80"],
     ["N(5)=80"]),
    (row(
        "Das Modell $y=20+3t$ und die Messung stimmen bei $t=2$ überein. Wie gross ist dieser "
        "gemeinsame Wert?",
        "26", "y=26"
    ),
     ["y(2)=26"],
     ["y(3)=26"]),
    (row(
        "Gegeben ist $y=3x-2$. Welchen Wert hat $y$ für $x=4$?",
        "10", "y=10"
    ),
     ["y(4)=10"],
     ["y(5)=10"]),
    (row(
        "$f(x)=x^{3}$. Wie gross ist die Tangentensteigung an der Stelle $x=1$?",
        "3"
    ),
     ["f'(1)=3", "m=3", "f'(1)=3·1=3", "f'(1)=3·1²=3", "f'=3", "df/dx=3"],
     ["f'(2)=3", "f(1)=3", "x=3", "g'(1)=3"]),
    (row(
        r"Ein Kreissektor hat den Flächeninhalt $12\pi$ und den Radius 6. Berechne seinen "
        "Zentriwinkel (in Grad).",
        "120", "120°", "120 Grad", "α=120°"
    ),
     ["Zentriwinkel = 120°", "Zentriwinkel=120", "α=120°"],
     ["Radius = 120", "Radius=120°", "Zentriwinkel = 130°"]),
    (row(
        "Schreib «die Differenz aus dem Doppelten von $x$ und 5» als Term.",
        "2x-5", "2*x-5", "-5+2x", "2·x-5", "2×x-5", "-5+2·x", "-5+2*x", "-5+2×x"
    ),
     ["x·2-5", "x*2-5", "x×2-5", "2·x-5", "2x-5", "-5+x·2"],
     ["2(x-5)", "5-2x", "x·(2-5)", "x·2+5", "x2-5", "5-x·2", "x^2-5", "x·5-2"]),
    (row(
        "In einer Klasse sind $x$ Knaben, und es hat 3 Mädchen weniger als Knaben. Schreib die "
        "Anzahl Kinder der ganzen Klasse als möglichst einfachen Term.",
        "2x-3", "2·x-3", "2*x-3", "2×x-3", "-3+2x", "-3+2·x", "-3+2*x", "-3+2×x"
    ),
     ["x·2-3", "x*2-3"],
     ["x·3-2"]),
    (row(
        "Die kleinste von drei aufeinanderfolgenden ganzen Zahlen ist $n$. Schreib die Summe der "
        "drei Zahlen als möglichst einfachen Term.",
        "3n+3", "3(n+1)", "3·(n+1)", "3*(n+1)", "3×(n+1)", "3+3n", "3·n+3", "3*n+3", "3×n+3", "3+3·n", "3+3*n", "3+3×n", "3(1+n)", "3·(1+n)", "(n+1)·3", "(1+n)·3", "(n+1)3", "(1+n)3"
    ),
     ["n·3+3", "n*3+3", "3+n·3"],
     ["n·3+2"]),
    (row(
        "Ein Rechteck ist $a+2$ lang und $a$ breit. Wie lautet sein Umfang als Polynom, ohne "
        "Klammern geschrieben?",
        "4a+4", "4+4a", "U=4a+4", "U=4+4a", "4·a+4", "4+4·a"
    ),
     ["a·4+4", "4+a·4", "a*4+4"],
     ["a·4+8", "a·(4+4)"]),
    (row(
        r"In jeder Flasche sind $\frac{3}{5}$ Liter Saft. Wie viele Liter Saft sind es in 4 "
        "Flaschen zusammen?",
        "12/5", "2.4", "2 2/5", "12/5 l", "2.4 l", "2.4 Liter", "12/5 Liter", "2 2/5 Liter", "2 2/5 l"
    ),
     ["12/5 de litre", "12/5 di litro", "12/5 of a litre", "12/5 eines Liters", "12/5 of a liter",
      "2 2/5 Liter", "12/5 litre"],
     ["12/5 de kilo", "12/5 of a kilo", "12/5 eines Kilos", "12/5 di chilo", "11/5 de litre", "12/5 de dl"]),
    (row(
        "Ein rechtwinkliges Dreieck hat die Katheten 6 und 8. Wie lang ist die Hypotenuse? "
        "(ganze Zahl)",
        "10",
        en="A right-angled triangle has legs 6 and 8. How long is the hypotenuse? (whole number)",
        fr="Un triangle rectangle a des côtés de l'angle droit de 6 et 8. Quelle est la longueur de l'hypoténuse ? (nombre entier)",
        it="Un triangolo rettangolo ha i cateti di 6 e 8. Quanto è lunga l'ipotenusa? (numero intero)"
    ),
     ["Hypotenuse = 10", "hypoténuse = 10", "ipotenusa = 10", "hypotenuse = 10", "c=10"],
     ["Kathete = 10", "cathète=10", "cateto=10", "hypoténuse = 14"]),
    (row(
        "Eine Klasse befragt 80 Personen; 18 davon mögen Musik am liebsten. Wie gross ist in "
        "einem Kreisdiagramm dieser Umfrage der Mittelpunktswinkel für «Musik» in Grad?",
        "81", "81°", "81 Grad",
        en="A class surveys 80 people and 18 of them like music best. In a pie chart of this survey, what is the central angle for “music” in degrees?",
        fr="Une classe interroge 80 personnes ; 18 d'entre elles préfèrent la musique. Dans un diagramme circulaire de ce sondage, quel est l'angle au centre de « musique » en degrés ?",
        it="Una classe intervista 80 persone; 18 di loro preferiscono la musica. In un diagramma a torta di questo sondaggio, quanto misura in gradi l'angolo al centro per «musica»?"
    ),
     ["Mittelpunktswinkel = 81°", "angolo = 81°", "angle = 81°", "Winkel = 81°", "α=81°",
      "central angle = 81°", "angle au centre = 81°", "angolo al centro = 81°",
      "Mittelpunktswinkel = 18/80·360° = 81°"],
     ["Radius = 81", "Mittelpunktswinkel = 80°"]),
    (row(
        "Eine ruhende Schallquelle sendet einen Ton mit 400 Hz aus, die Schallgeschwindigkeit "
        "ist 340 m/s. Ein Beobachter bewegt sich mit 34 m/s auf die Quelle zu. Wie viele "
        "vollständige Wellen empfängt er pro Sekunde (also welche Frequenz in Hz)? (nur Zahl)",
        "440", "440 Hz",
        en="A stationary sound source emits a 400 Hz tone; the speed of sound is 340 m/s. An observer moves towards the source at 34 m/s. How many complete waves does he receive per second (i.e. what frequency in Hz)? (number only)",
        fr="Une source sonore immobile émet un son de 400 Hz ; la vitesse du son est de 340 m/s. Un observateur se dirige vers la source à 34 m/s. Combien d'ondes complètes reçoit-il par seconde (c'est-à-dire quelle fréquence en Hz) ? (nombre seulement)",
        it="Una sorgente sonora ferma emette un suono a 400 Hz; la velocità del suono è 340 m/s. Un osservatore si muove verso la sorgente a 34 m/s. Quante onde complete riceve al secondo (cioè quale frequenza in Hz)? (solo il numero)"
    ) | {"subject_id": "physics"},
     ["440 waves", "440 complete waves", "440 Wellen", "440 vollständige Wellen", "440 ondes",
      "440 ondes complètes", "440 onde", "440 Hz", "440 waves per second"],
     ["400 waves", "440 sources", "440 m", "440 metres"]),
    (row(
        "Herr Brunner kauft auf dem Bauernmarkt ein. In seinem Portemonnaie hat er 94.50 Fr. Er "
        "kauft 4 kg Äpfel zu 3.60 Fr. pro Kilo, ein Brot für 7.30 Fr. und 5 kg Rüebli. 1 kg "
        "Äpfel kostet doppelt so viel wie 1 kg Rüebli. Zum Schluss kauft er noch 600 g Bergkäse. "
        "Danach hat er noch 38.30 Fr. im Portemonnaie. Wie viele Franken kostet 1 kg Bergkäse?",
        "42.50", "42.50 Fr.", "Fr. 42.50", "42.50 CHF", "CHF 42.50", "42.50 Franken", "42.50",
        en="Mr Brunner goes shopping at the farmers' market. He has 94.50 CHF in his wallet. He buys 4 kg of apples at 3.60 CHF per kilo, a loaf of bread for 7.30 CHF and 5 kg of carrots. 1 kg of apples costs twice as much as 1 kg of carrots. Finally he buys 600 g of mountain cheese. Afterwards he still has 38.30 CHF in his wallet. How many francs does 1 kg of mountain cheese cost?",
        fr="M. Brunner fait ses achats au marché paysan. Il a 94.50 Fr. dans son porte-monnaie. Il achète 4 kg de pommes à 3.60 Fr. le kilo, un pain à 7.30 Fr. et 5 kg de carottes. 1 kg de pommes coûte deux fois plus que 1 kg de carottes. Pour finir, il achète encore 600 g de fromage d'alpage. Ensuite, il lui reste 38.30 Fr. dans son porte-monnaie. Combien de francs coûte 1 kg de fromage d'alpage ?",
        it="Il signor Brunner fa la spesa al mercato contadino. Nel portamonete ha 94.50 Fr. Compra 4 kg di mele a 3.60 Fr. al chilo, un pane a 7.30 Fr. e 5 kg di carote. 1 kg di mele costa il doppio di 1 kg di carote. Alla fine compra ancora 600 g di formaggio d'alpe. Dopo ha ancora 38.30 Fr. nel portamonete. Quanti franchi costa 1 kg di formaggio d'alpe?"
    ),
     ["42.50 Fr. le kilo", "42.50 Fr. le kg", "42.50 Fr. par kilo", "42.50 Fr. il chilo", "42.50 Fr. das Kilo",
      "42.50 Fr. pro kg"],
     ["42.50 Fr. le gramme", "42.50 Fr. le pain", "42.50 Fr. il grammo", "42.50 Fr. das Brot",
      "42.50 Fr. le litre"]),
    (row(
        "Die Punkte A(5/1), B(8/1) und C(8/4) sind drei Ecken des Quadrats ABCD. Gib die "
        "Koordinaten der vierten Ecke D an, in der Form (x/y).",
        "(5/4)", "5/4", "(5|4)", "5|4", "(5 | 4)", "(5;4)", "(5; 4)", "(5 ; 4)", "(5, 4)", "D(5/4)", "D(5|4)", "D(5; 4)", "D(5, 4)", "D=(5/4)", "D(5;4)", "D(5 | 4)", "(5,4)", "D=(5|4)", "D(5,4)",
        en="The points A(5, 1), B(8, 1) and C(8, 4) are three corners of the square ABCD. Give the coordinates of the fourth corner D in the form (x, y).",
        fr="Les points A(5 ; 1), B(8 ; 1) et C(8 ; 4) sont trois sommets du carré ABCD. Donne les coordonnées du quatrième sommet D sous la forme (x ; y).",
        it="I punti A(5; 1), B(8; 1) e C(8; 4) sono tre vertici del quadrato ABCD. Indica le coordinate del quarto vertice D nella forma (x; y)."
    ),
     ["(5|4)", "(5/4)", "5/4", "D(5|4)"],
     ["1 1/4", "1.25", "10/8", "5.4", "5:4"]),
]


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, good, _bad in CASES for a in good])
def test_the_right_answer_counts(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, _good, bad in CASES for a in bad])
def test_what_says_something_else_is_wrong(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert not judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize("answer", ["x·2-" * 60 + "5", "1 " * 90 + "4/9", "winkel" * 40 + "=81", "f'(" * 60])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise, _good, _bad in CASES:
        assert not judge_challenge(answer, exercise)


def test_a_number_after_its_letter_stays_where_that_is_the_exercise() -> None:
    exercise = row("Schreib ohne Malzeichen: $x\\cdot 2$", "2x")
    assert judge_challenge("2x", exercise)
    assert not judge_challenge("x·2", exercise)

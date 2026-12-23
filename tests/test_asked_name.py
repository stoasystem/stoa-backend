"""The name an answer gives its value (`stoa.services.asked_name`, #772): the asked one
counts, one that names something else does not, and degrees only where they can be."""

from __future__ import annotations

import pytest

from test_asked_form import right, row

SEGMENT = row("Im Dreieck ist $BC=3$. Wie lang ist $AB$?", "6")
ANGLE = row("Es ist $\\angle B=50^{\\circ}$. Wie gross ist $\\angle ACB$ in Grad?", "130")


@pytest.mark.parametrize("answer", ["AB=6°", "6°", "6 degrees", "6 Grad", "AB = 6 Grad"])
def test_a_length_is_not_in_degrees(answer: str) -> None:
    assert not right(answer, SEGMENT)
    assert right("AB = 6", SEGMENT)


@pytest.mark.parametrize(
    ("prompt", "answer"),
    [
        ("Ein Winkel misst 120°. Wie viele Sechsecke passen um einen Punkt?", "3°"),
        ("Der Zentriwinkel ist 60°. Wie gross ist der Radius des Kreises?", "3°"),
        ("Im Dreieck mit $\\angle A=30^{\\circ}$: Wie gross ist der Umfang?", "3°"),
        ("Berechne $\\sin 90^{\\circ}+2$.", "3°"),
        ("Der Steigungswinkel ist 30°. Wie hoch ist der Mast? (Einheit: m)", "3°"),
    ],
)
def test_other_values_beside_an_angle_are_not_in_degrees(prompt: str, answer: str) -> None:
    assert not right(answer, row(prompt, "3"))


@pytest.mark.parametrize("answer", ["130°", "130 Grad", "ACB=130°", "∠ACB = 130°", "BCA = 130", "130 deg"])
def test_an_angle_is(answer: str) -> None:
    assert right(answer, ANGLE)


def test_an_angle_the_author_lists_in_degrees_counts_anywhere() -> None:
    assert right("6 Grad", row("Wie weit dreht er sich?", "6", "6°"))


@pytest.mark.parametrize(
    ("prompt", "key", "good", "bad"),
    [
        ("$ax+by=1$, $bx-ay=7$. Berechne $a+b$.", "4", ["a+b=4", "a + b = 4"], ["a=4", "b=4", "a-b=4"]),
        ("Löse: x + 15 = 42. Was ist x?", "27", ["x=27", "x ist 27", "x vaut 27", "27 = x"], ["y=27", "y ist 27"]),
        ("Wie gross ist $2p$ in $y^{2}=4x$?", "4", ["2p=4", "2p is 4"], ["p=4", "x=4"]),
        ("Berechne die Differenz $A - B$ mit $A = x+1$, $B = x+2$.", "-1", ["A-B=-1"], ["A=-1", "B=-1", "B-A=-1"]),
        ("Bestimme den grössten Wert von $y=-x^{2}+4x+1$.", "5", ["y=5", "max = 5"], ["x=5"]),
        ("Was ist der kleinste Wert von $x$ in $y=\\sqrt{2x-6}$?", "3", ["x=3"], ["y=3"]),
        ("Berechne den Radius des Kreises.", "8", ["r=8", "Radius = 8", "rayon = 8"], ["d=8"]),
        ("Berechne die Diskriminante $b^{2}-4ac$ von $x^{2}-3x-4=0$.", "25",
         ["D=25", "Δ=25", "delta = 25", "b²-4ac=25"], ["x=25", "a=25"]),
        ("Wie gross ist die Varianz der neuen Daten?", "12", ["V=12", "Var(X)=12", "s²=12"], ["s=12", "σ=12"]),
        ("$f(x)=-x^{2}+4x$. Wie gross ist die Steigung der Tangente an der Stelle $x=1$?", "2",
         ["m=2", "k=2", "f'(1)=2"], ["x=2", "y=2", "f'(2)=2"]),
        ("$f(x)=4x^{3}-x$. Wie gross ist $f'(1)$?", "11", ["f'(1)=11", "f′(1) = 11"], ["x=11", "f(1)=11"]),
        ("Wie viel ist $C(10,3)$?", "120", ["C(10,3)=120"], ["C(10,2)=120"]),
        ("Wie gross ist $P(X=1)$?", "3/4", ["P(X=1)=3/4", "P=3/4"], ["P(X=0)=3/4", "X=3/4"]),
        ("$a_{1}=3$, $a_{6}=23$. Wie gross ist die Summe der ersten 6 Glieder?", "78",
         ["S_6=78", "S=78"], ["a_6=78", "S_5=78", "n=78"]),
        ("Das erste Glied ist 3. Wie gross ist das 2. Glied?", "-6", ["a_2=-6"], ["a_1=-6", "q=-6"]),
        ("Gegeben ist $y=x^{2}-1$ mit $y=8$. Bestimme $x$.", "3; -3", ["x=3; x=-3", "x1=3; x2=-3"],
         ["y=3; y=-3", "x=3; y=-3"]),
        ("Wie lang ist $AA'$?", "8", ["AA'=8", "A'A = 8"], ["AB=8"]),
        ("Wie gross ist die örtliche Fallbeschleunigung?", "9.8", ["g=9.8"], ["T=9.8"]),
    ],
)
def test_the_asked_name_counts_and_another_does_not(
    prompt: str, key: str, good: list[str], bad: list[str]
) -> None:
    exercise = row(prompt, key)
    for answer in good:
        assert right(answer, exercise), answer
    for answer in bad:
        assert not right(answer, exercise), answer


def test_any_letter_goes_where_the_prompt_names_nothing() -> None:
    exercise = row("Ein Schulhaus hat 3 Stockwerke zu 9 Zimmern. Berechne die Zimmer.", "27")
    assert right("x=27", exercise)
    assert right("n = 27", exercise)


def test_the_names_of_a_list_go_with_their_values() -> None:
    quartiles = row("Bestimme das erste und das dritte Quartil.", "2.5; 6.5")
    assert right("Q1=2.5; Q3=6.5", quartiles)
    assert right("Q3=6.5; Q1=2.5", quartiles)
    assert not right("Q3=2.5; Q1=6.5", quartiles)
    line = row("Bestimme $k$ und $b$. (Zuerst $k$, dann $b$.)", "-2; 5")
    assert right("k=-2; b=5", line)
    assert right("b=5; k=-2", line)
    assert not right("k=5; b=-2", line)
    assert not right("b=-2; k=5", line)


def test_solutions_in_any_order_have_the_asked_letter() -> None:
    roots = {**row("Löse $x^{2}=4$. Wie gross ist $x$?", "2; -2"), "answers_unordered": True}
    assert right("x=-2 oder x=2", roots)
    assert not right("y=-2 oder y=2", roots)


@pytest.mark.parametrize(
    "answer",
    ["21 km/h", "21 Kilometer pro Stunde", "21 km in der Stunde", "21 kilometres per hour",
     "21 kilomètres par heure", "21 chilometri all'ora", "21 km à l'heure"],
)
def test_a_speed_written_out(answer: str) -> None:
    speed = row("Wie gross ist die Geschwindigkeit in km/h?", "21")
    assert right(answer, speed)
    assert not right(answer, row("Wie gross ist die Geschwindigkeit in m/s?", "21"))
    assert not right(answer, row("Wie viele km sind es?", "21"))


@pytest.mark.parametrize(
    "answer",
    ["72 sq m", "72 sq. m", "72 sq metres", "72 mq", "72 qm", "72 m carrés", "72 m quadrati",
     "72 metres squared", "72 square m"],
)
def test_a_square_unit_as_each_language_writes_it(answer: str) -> None:
    assert right(answer, row("Wie viele m² misst sie?", "72"))
    assert not right(answer, row("Wie viele m misst sie?", "72"))
    assert not right(answer, row("Wie viele cm² misst sie?", "72"))


@pytest.mark.parametrize(
    "answer",
    ["1 m/s²", "1 ms^-2", "1 m s⁻²", "1 m·s⁻²", "1 m/s/s", "1 Meter pro Sekunde im Quadrat",
     "1 metre per second squared", "1 mètre par seconde carrée", "1 metro al secondo quadrato"],
)
def test_an_acceleration_as_it_is_written(answer: str) -> None:
    assert right(answer, row("Wie gross ist die Beschleunigung in m/s²?", "1"))
    assert not right(answer, row("Wie gross ist die Geschwindigkeit in m/s?", "1"))


@pytest.mark.parametrize(
    ("prompt", "key", "good", "bad"),
    [
        # The function whose derivative is asked for, not the one it is made of.
        ("$f(x)=x^{2}$, $y=f(2x)$. Wie gross ist die Ableitung von $y$ bei $x=1$?", "8",
         ["y'(1)=8", "y'=8", "dy/dx=8"], ["f'(1)=8", "f'=8", "y=8", "x=8"]),
        ("$f(x)=x^{2}$. Wie gross ist die Ableitung von $f$ bei $x=1$?", "2",
         ["f'(1)=2", "f'=2"], ["y'(2)=2", "f(1)=2"]),
        # The unit or the noun tells the quantity.
        ("$R = 30 - 0.5F$ ($R$ in Ω). Wie viele A fliessen im Stromkreis?", "0.2",
         ["I = 0.2 A", "I=0.2"], ["R = 0.2 A", "R=0.2", "F=0.2"]),
        ("Wie gross ist der Flächeninhalt des Stoffstücks in cm²?", "636",
         ["A = 636 cm²", "F=636", "S = 636", "x=636"], ["U = 636 cm²", "P=636", "V=636"]),
        ("Ein Rechteck hat die Seiten a = 38 cm und b = 27 dm. Berechne seine Fläche in dm².",
         "102.6", ["A = 102.6 dm²"], ["a = 102.6 dm²", "b = 102.6", "U = 102.6"]),
        ("Wie viel Arbeit wird verrichtet, in J?", "30", ["W=30", "E = 30 J"], ["h=30", "m=30"]),
        ("Wie viele Minuten dauerte der Unterbruch?", "9", ["t = 9 min", "x=9"], ["v=9", "s=9"]),
        ("Wie viele $\\Omega$ beträgt der Widerstand $R_{G}$? Es ist $R_{0} = 10$ Ω.", "40",
         ["R_G = 40 Ω", "R_{G}=40", "R=40"], ["R_0 = 40", "I=40"]),
        # A letter of the prompt that is not asked for.
        ("$\\angle \\alpha =55^{\\circ}$. Wie viele Grad misst der Komplementwinkel von $\\angle \\alpha$?",
         "35", ["γ=35°", "x = 35"], ["α=35°", "α = 35", "A=35°"]),
        ("$A$ hat 5 Elemente, $B$ hat 4. Wie viele Elemente hat $A\\cup B$?", "7", ["n=7"], ["A=7", "B=7"]),
        ("Das System $\\{x>2, x<m\\}$ hat genau 2 Lösungen. Welchen Wert hat die ganze Zahl $m$?",
         "5", ["m=5"], ["x=5"]),
        ("Bestimme die grösste ganze Zahl $m$ mit $3m<8$.", "2",
         ["m=2", "Die Zahl ist 2"], ["n=2", "x=2"]),
        ("$x^{2}+kx+16$ ist ein Quadrat. Bestimme alle möglichen Werte von $k$.", "8; -8",
         ["k=8; k=-8", "k1=8; k2=-8"], ["x=8; x=-8"]),
        ("$P$ liegt zwischen 1 und 2. Welche Zahl stellt $P$ ungefähr dar?", "1.2",
         ["P=1.2"], ["A=1.2", "Q=1.2"]),
        ("Wie viele ganze Zahlen $n$ erfüllen $n<4$?", "3", ["x=3"], ["n=3"]),
        ("Wie gross ist die Summe der Nullstellen von $f(x)=x^{2}-5x+6$?", "5", ["Summe = 5"], ["x=5", "y=5"]),
        ("Wie lautet die positive Nullstelle von $f(x)=x^{2}-9$?", "3", ["x=3"], ["y=3"]),
        ("Die Temperatur ist $y=10+8\\sin (\\omega t)$. Wie hoch ist die Höchsttemperatur?", "18",
         ["y=18"], ["t=18", "ω=18"]),
        ("Welchen Wert liefert das Modell $P=20+3t$ für $t=10$?", "50", ["P=50"], ["t=50"]),
        ("Das dritte Quartil ist 68. Bestimme das erste Quartil.", "44", ["Q1=44", "Q_1 = 44"], ["Q3=44", "Q2=44"]),
        # A list has the asked names.
        ("Es gilt $x^{2}+px+q=(x+2)(x-5)$. Bestimme $p$ und $q$.", "-3; -10",
         ["p=-3; q=-10", "q=-10; p=-3"], ["a=-3; b=-10", "x=-3; y=-10", "p=-3; x=-10", "p=-10; q=-3"]),
        ("Bestimme $m$ und die $x$-Koordinate des anderen Schnittpunkts.", "-3; -1",
         ["m=-3; x=-1", "x=-1; m=-3"], ["m=-3; y=-1", "a=-3; b=-1", "m=-1; x=-3"]),
    ],
)
def test_what_the_question_does_not_name_outright(
    prompt: str, key: str, good: list[str], bad: list[str]
) -> None:
    test_the_asked_name_counts_and_another_does_not(prompt, key, good, bad)


@pytest.mark.parametrize(
    ("prompt", "key", "good", "bad"),
    [
        # A point: its coordinates are `x` and `y`, whatever letters the prompt gives them.
        ("$P$ hat die Koordinaten $(a, b)$. Bestimme $a$ und $b$ (getrennt: $a$; $b$).", "5; -2",
         ["x=5; y=-2", "a=5; b=-2", "P=(5|-2)", "P = (5, -2)", "P=(5; -2)"],
         ["x=-2; y=5", "Q=(5|-2)", "P=(-2|5)", "m=5; n=-2"]),
        ("Welche Koordinaten hat das Spiegelbild von P(2|-7) an der $x$-Achse? Gib $x$- und "
         "$y$-Koordinate durch ein Semikolon getrennt ein $(x; y)$.", "2; 7",
         ["x=2; y=7", "P'=(2|7)"], ["x=7; y=2", "P=(2|7)", "Q=(2|7)"]),
        ("Es ist $B(3, 0)$. Gib die Koordinaten des Bildpunkts $B'$ an ($x$-Koordinate, dann "
         "$y$-Koordinate, z. B. A(1; 5)).", "6; 3", ["x=6; y=3", "B'=(6|3)"], ["B=(6|3)", "A=(6|3)"]),
        ("Bestimme den Scheitelpunkt von $y=-2x^{2}+8x-3$. Gib $x$- und $y$-Koordinate an.", "2; 5",
         ["S=(2|5)", "x=2; y=5"], ["x=5; y=2"]),
        ("Schnittpunkte von $y=x^{2}-2x-3$ mit der $x$-Achse. (Gib nur die beiden "
         "$x$-Koordinaten an.)", "-1; 3", ["x=-1; x=3", "x_1=-1; x_2=3"], ["x=-1; y=3"]),
        ("Der Punkt $(2, m)$ liegt auf dem Graphen von $y=2x-1$. Bestimme $m$.", "3",
         ["m=3", "y=3"], ["x=3"]),
        ("Der Punkt $P(a, 5)$ liegt auf dem Graphen von $y=-x+3$. Bestimme $a$.", "-2",
         ["a=-2", "x=-2"], ["y=-2"]),
        # The side of a triangle has the letter of the corner opposite, not of an angle at it.
        ("Im Dreieck $ABC$ ist $\\angle B=\\angle C$ und $AB=7$. Wie lang ist $AC$?", "7",
         ["b=7", "AC=7", "CA=7"], ["a=7", "c=7", "BC=7"]),
        ("In $\\triangle ABC$ ist $\\angle A=30^{\\circ}$ und $AB=10$. Wie lang ist $BC$?", "5",
         ["a=5"], ["b=5", "c=5"]),
        # The term of a sequence.
        ("Wie lautet das 3. Glied der Folge 3, 5, 7, 9?", "7",
         ["a_3=7", "u_3=7", "u3=7", "u₃=7", "T_3=7", "b_3=7"], ["a_2=7", "u_2=7", "u_1=7"]),
        ("Geometrische Folge mit $a_{1}=2$, $q=3$. Wie gross ist $a_{4}$?", "54",
         ["a_4=54", "u_4=54"], ["a_1=54", "u_1=54", "q=54"]),
        # The index of a quantity; one the prompt asks about has to be that one.
        ("$R_{2} = 6$ Ω und $R_{3} = 3$ Ω sind parallel. Wie gross ist der Strom durch $R_{3}$ in A?",
         "2", ["I_3 = 2", "I_3 = 2 A", "I₃ = 2 A", "I = 2 A"], ["I_1 = 2 A", "I_2=2", "R_3=2", "U_3=2"]),
        ("Es fliessen 0.2 A. Die Spannung wird erhöht. Wie gross ist jetzt die Stromstärke in A?",
         "0.6", ["I_2 = 0.6 A", "I=0.6"], ["U_2=0.6"]),
        ("Die Primärspule liegt an 230 V. Berechne die Spannung an der Sekundärspule. (in V)", "12",
         ["U_2=12", "U=12 V"], ["U_1=12", "I_2=12"]),
        ("$U_{1} = 230$ V. Berechne die Stromstärke $I_{1}$ in der Primärspule. (in A)", "0.2",
         ["I_1=0.2", "I_1 = 0.2 A"], ["I_2=0.2", "U_1=0.2"]),
        # One kind of energy or force is not another.
        ("Wie gross ist die potentielle Energie der Kugel in J?", "13",
         ["E_pot = 13 J", "E_p=13", "E_1=13", "E=13"], ["E_kin = 13 J", "E_k = 13"]),
        ("Wie gross ist seine kinetische Energie in J?", "9", ["E_kin=9"], ["E_pot=9", "E_p=9"]),
        ("Wie viele N beträgt die mittlere Kraft des Seils auf ihn?", "1000",
         ["F = 1000 N", "F_1=1000", "F_S = 1000 N"], ["F_G = 1000", "F_N = 1000 N", "F_R=1000"]),
        ("Wie gross ist die Widerstandskraft in N?", "5000",
         ["F = 5000 N", "F_R=5000", "F_W = 5000 N", "F_D=5000"], ["F_G=5000", "F_N = 5000 N", "G=5000"]),
        ("Wie gross ist ihre Gewichtskraft in N?", "500", ["F_G=500", "G = 500 N"], ["F_N=500", "F_R=500"]),
        # A number of corners, not an area.
        ("Ein Prisma hat 21 Kanten. Wie viele Ecken hat seine Grundfläche?", "7",
         ["n=7", "x=7"], ["V=7", "U=7"]),
        ("Wie viele cm² hat seine Grundfläche?", "7", ["A=7"], ["V=7", "n=7"]),
        ("Wie viele N zeigt die Waage an?", "720", ["F_N=720"], ["F_G=720"]),
    ],
)
def test_a_name_that_says_the_same_in_another_way(
    prompt: str, key: str, good: list[str], bad: list[str]
) -> None:
    # The bank lists a point's coordinates as a pair too.
    pair = key.replace("; ", "|")
    listed = [f"({pair})", f"({pair.replace('|', ', ')})", f"({key})"] if "|" in pair else []
    exercise = row(prompt, key, *listed)
    for answer in good:
        assert right(answer, exercise), answer
    for answer in bad:
        assert not right(answer, exercise), answer


def test_the_other_solution_has_an_index_or_none() -> None:
    exercise = row(
        "Eine Lösung von $x^{2}+kx+6=0$ ist 2. Bestimme $k$ und die andere Lösung.",
        "-5; 3", "k=-5; x=3", "k=-5; x2=3",
    )
    for answer in ("k=-5; x=3", "k=-5; x_1=3", "k=-5; x_2=3"):
        assert right(answer, exercise)
    for answer in ("k=3; x_1=-5", "k=-5; y=3"):
        assert not right(answer, exercise)


def test_a_name_the_author_lists_always_counts() -> None:
    exercise = row("Hyperbel mit $a=3$. Wie lang ist die Hauptachse?", "6", "2a=6")
    assert right("2a=6", exercise)
    assert not right("a=6", exercise)
    assert right("s = 5", row("Wie gross ist der Flächeninhalt in cm²? ($s$ ist die Seite)", "5", "s=5.0"))

"""Two values, events, exact values and the letters of a school book (#772, the nineteenth sample).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        "Im Koordinatensystem wird der Punkt $B(-3; 4)$ um den Ursprung $O$ im Uhrzeigersinn um "
        "90° gedreht und geht in $B'$ über. Gib die Koordinaten von $B'$ an ($x$-Koordinate, "
        "dann $y$-Koordinate, durch ein Semikolon getrennt).",
        "4; 3", "4;3", "4 ; 3", "4 ;3", "4, 3", "(4, 3)", "(4; 3)", "(4;3)", "(4|3)", "4 3", "B'(4; 3)", "B'(4|3)", "(4,3)", "4,3", "B'(4,3)", "B'(4, 3)"
    ),
     ["4; 3", "4,3", "(4,3)", "4, 3", "B'(4; 3)", "B'(4,3)", "(4|3)", "x=4; y=3", "4 3"],
     ["4.3", "(4.3)", "B'(4.3)", "3; 4", "3,4", "4.30"]),
    (row(
        "Gib alle Nullstellen von $f(x)=x^{2}-4$ an. (Trenne die Lösungen durch ein Semikolon.)",
        "-2; 2", "-2,2"
    ),
     ["-2; 2", "-2,2", "x=-2; x=2", "-2 und 2"],
     ["-2.2", "2.2", "-2", "x=-2.2"]),
    (row(
        "$a=(1, 0)$, $b=(0, 1)$. Wie lauten die beiden Koordinaten von $a+b$? (Durch ein "
        "Semikolon getrennt: $x$; $y$)",
        "1; 1", "1;1", "1 ; 1", "1 ;1", "1, 1", "(1; 1)", "(1;1)", "(1 ; 1)", "(1, 1)", "(1|1)", "x=1; y=1"
    ),
     ["a+b=(1;1)", "a+b=(1; 1)", "a+b=(1|1)", "a + b = (1, 1)", "(1; 1)", "1; 1", "b+a=(1; 1)", "x=1; y=1"],
     ["a=(1;1)", "b=(1;1)", "a=(1, 1)", "a-b=(1; 1)", "a+b=(1; 0)", "a·b=(1; 1)", "P(1; 1)"]),
    (row(
        "Runde 3.0471 auf drei signifikante Ziffern. Wie lautet das Ergebnis?",
        "3.05"
    ),
     ["3.05", "≈3.05", "3,05", "3.0471≈3.05"],
     ["3.050", "3.0500", "3.047", "3.0", "3,050", "≈3.050", "3.1"]),
    (row(
        "Ein Massenpunkt bewegt sich gleichförmig mit der Drehzahl 120 U/min auf einer Kreisbahn "
        r"mit dem Radius 0.25 m. Wie gross ist seine Zentripetalbeschleunigung in m/s²? ($\pi = "
        "3.14$, auf zwei Dezimalstellen runden) (nur den Zahlenwert)",
        "39.44", "39.44 m/s²", "39.44 m/s^2"
    ) | {"subject_id": "physics"},
     ["a_z = 39.44 m/s²", "a_n=39.44", "a_c = 39.44 m/s²", "a=39.44", "a_z=39.44", "az=39.44 m/s²",
      "a_Z = 39.44 m/s²", "a_n = 39.44 m/s²", "a_rad=39.44", "a_r=39.44"],
     ["a_t=39.44", "v_z=39.44", "F_z=39.44", "a_x=39.44", "a_n=39.43", "v_n=39.44"]),
    (row(
        "Ein Massenpunkt bewegt sich gleichförmig auf einer Kreisbahn mit der "
        "Bahngeschwindigkeit 6 m/s und dem Radius 3 m. Wie gross ist seine "
        "Zentripetalbeschleunigung in m/s²? (nur den Zahlenwert)",
        "12", "12 m/s²", "12 m/s^2"
    ) | {"subject_id": "physics"},
     ["a_z=12 m/s²", "a_n=12", "a_c=12 m/s²", "a=12"],
     ["a_t=12", "AC=12", "v_z=12", "F_z=12"]),
    (row(
        "An der Erdoberfläche ist $g = 10$ m/s², die Erdrotation wird vernachlässigt. Ein "
        "Satellit bewegt sich gleichförmig auf einer Kreisbahn um die Erde; sein Bahnradius (vom "
        "Erdmittelpunkt aus) ist das 2-Fache des Erdradius $R$. Wie gross ist dort seine "
        "Zentripetalbeschleunigung in m/s²? (Nur den Zahlenwert angeben.)",
        "2.5", "2.5 m/s²", "2.5 m/s^2"
    ) | {"subject_id": "physics"},
     ["a_z=2.5 m/s²", "a_n=2.5", "a_c=2.5 m/s²", "a=2.5"],
     ["a_t=2.5", "v_z=2.5", "F_z=2.5"]),
    (row(
        "Die Aussage «$1>0$» ist wahr, ihr Wahrheitswert wird als 1 notiert. Welcher "
        "Wahrheitswert gehört zu ihrer Verneinung?",
        "0"
    ),
     ["falsch", "false", "faux", "falso", "0", "Falsch", "falsa"],
     ["wahr", "1", "true", "vrai", "vero", "vera", "nicht falsch", "richtig"]),
    (row(
        r"Berechne den exakten Wert von $\sin 15^{\circ}$.",
        "(√6-√2)/4", "√6/4-√2/4", "(√6-√2):4", "1/4(√6-√2)", "0.25(√6-√2)", "√2(√3-1)/4", "(√2(√3-1))/4", "√2·(√3-1)/4", "(√2·(√3-1))/4", "sin15°=(√6-√2)/4", "(sqrt(6)-sqrt(2))/4", "-√2/4+√6/4", "(-√2+√6)/4"
    ),
     ["sin 15° = (√6-√2)/4", "sin(15°)=(√6-√2)/4", "sin15°=(√6-√2)/4", "(√6-√2)/4", "√(2-√3)/2",
      "(√3-1)/(2√2)", "1/4·(√6-√2)", "(√6 - √2)/4", "sqrt(2-sqrt(3))/2", "(√3-1)/(2·√2)", "1/4*(√6-√2)",
      "sin(15°) = √(2-√3)/2", "(√3-1)·√2/4"],
     ["0.2588", "(√6+√2)/4", "(√2-√6)/4", "cos 15° = (√6-√2)/4", "√(2+√3)/2", "sin 15°", "sin(15°)", "0.26",
      "sin(45°-30°)", "sin 75° = (√6-√2)/4", "0.2588190451", "√0.067", "(√3-1)/2√2"]),
    (row(
        "Ein Auto fährt mit konstanter Geschwindigkeit. Für den Weg gilt $s=40t$ ($s$ in km, $t$ "
        "in Stunden). Wie viele Kilometer legt es in 3 Stunden zurück?",
        "120", "120 km", "s=120", "s=120 km"
    ),
     ["s(3)=120", "s(3) = 120 km", "s=120", "s=40·3=120", "s(3)=40·3=120", "s(3)=40·3=120 km"],
     ["s(2)=120", "t(3)=120", "s(120)=3", "v(3)=120", "s(3)=40"]),
    (row(
        "Im Doppelspaltversuch ist der Spaltabstand $d = 0.30$ mm, der Abstand vom Doppelspalt "
        "zum Schirm $l = 1.5$ m und die Wellenlänge des einfarbigen Lichts 600 nm. Wie viele mm "
        "beträgt der Abstand der Mitten zweier benachbarter heller Streifen? (nur Zahl)",
        "3", "3 mm"
    ) | {"subject_id": "physics"},
     ["i = 3 mm", "i=3", "x = 3 mm", "Δx=3 mm", "i = 3"],
     ["d = 3 mm", "l=3", "I=3 mm", "i = 4 mm"]),
    (row(
        "Ein rechter Winkel misst 90°. Wie viele Grad messen 3 rechte Winkel zusammen?",
        "270", "270°", "270 Grad"
    ),
     ["270°"],
     ["Winkel=270°"]),
    (row(
        r"$X$ nimmt die Werte 1, 2, 3 mit den Wahrscheinlichkeiten $\frac{1}{2}$, $\frac{1}{3}$, "
        r"$\frac{1}{6}$ an. Wie gross ist der Erwartungswert von $X$? Gib das Ergebnis als Bruch "
        "an.",
        "5/3", "1 2/3", "10/6", "1 4/6"
    ),
     ["E(X)=5/3", "5/3"],
     ["P(Erwartungswert)=5/3"]),
    (row(
        "In einem Beutel sind 1 rote und 2 weisse Kugeln (bis auf die Farbe gleich). Luca sagt: "
        "«Es gibt nur zwei Ergebnisse, rot oder weiss, also ist die Wahrscheinlichkeit für Rot "
        r"$\frac{1}{2}$.» Wie gross ist die richtige Wahrscheinlichkeit, eine rote Kugel zu "
        "ziehen? (als vollständig gekürzter Bruch)",
        "1/3",
        en="A bag holds 1 red and 2 white balls (identical except for colour). Luca says: \"There are only two outcomes, red or white, so the probability of red is $\\frac{1}{2}$.\" What is the correct probability of drawing a red ball? (Give a fraction in lowest terms)",
        fr="Un sac contient 1 boule rouge et 2 boules blanches (identiques sauf la couleur). Luca dit : « Il n'y a que deux résultats, rouge ou blanc, donc la probabilité de rouge est $\\frac{1}{2}$. » Quelle est la probabilité correcte de tirer une boule rouge ? (Donne une fraction irréductible)",
        it="Un sacchetto contiene 1 pallina rossa e 2 bianche (uguali tranne che per il colore). Luca dice: «Ci sono solo due esiti, rosso o bianco, quindi la probabilità del rosso è $\\frac{1}{2}$.» Qual è la probabilità corretta di estrarre una pallina rossa? (Scrivi una frazione ridotta ai minimi termini)"
    ),
     ["P(rot)=1/3", "P(red)=1/3", "P(rouge)=1/3", "P(rosso)=1/3", "P(Rot)=1/3", "1/3", "P=1/3", "p=1/3",
      "P(rossa)=1/3", "P(rote Kugel)=1/3", "P(red ball)=1/3", "P(A)=1/3"],
     ["P(weiss)=1/3", "P(white)=1/3", "P(blanc)=1/3", "P(bianco)=1/3", "P(W)=1/3", "P(blau)=1/3", "P(rot)=1/2",
      "P(weisse Kugel)=1/3", "P(nicht rot)=1/3"]),
    (row(
        "Du wirfst zwei Münzen. Wie gross ist die Wahrscheinlichkeit, dass beide Kopf zeigen? "
        "(faire Münzen; als vollständig gekürzter Bruch)",
        "1/4",
        en="You toss two coins. What is the probability that both show heads? (Fair coins; give a fraction in lowest terms)",
        fr="Tu lances deux pièces. Quelle est la probabilité d'obtenir face avec les deux ? (Pièces équilibrées ; donne une fraction irréductible)",
        it="Lanci due monete. Qual è la probabilità che escano due teste? (Monete equilibrate; scrivi una frazione ridotta ai minimi termini)"
    ),
     ["P(beide Kopf)=1/4", "P=1/4", "1/4", "1/2·1/2=1/4"],
     ["P(Kopf)=1/4", "P(Zahl)=1/4", "P(heads)=1/4", "P(ZZ)=1/4", "P(face)=1/4", "P(testa)=1/4", "P(K)=1/4",
      "P(KZ)=1/4"]),
    (row(
        "Eine faire Münze und ein fairer Würfel werden unabhängig voneinander geworfen. Wie "
        "gross ist die Wahrscheinlichkeit, Kopf und eine Sechs zu erhalten? Gib das Ergebnis als "
        "Bruch an.",
        "1/12",
        en="A fair coin and a fair die are thrown independently of each other. What is the probability of getting heads and a six? Give the answer as a fraction.",
        fr="On lance une pièce équilibrée et un dé équilibré, indépendamment l'un de l'autre. Quelle est la probabilité d'obtenir face et un six ? Donne le résultat sous forme de fraction.",
        it="Si lanciano una moneta equilibrata e un dado equilibrato, in modo indipendente l'uno dall'altro. Qual è la probabilità di ottenere testa e un sei? Scrivi il risultato come frazione."
    ),
     ["1/12", "P=1/12"],
     ["P(Sechs)=1/12", "P(Kopf)=1/12"]),
    (row(
        "Eine Schule erhebt, wie die Lernenden zur Schule kommen. In einem Kreisdiagramm der "
        "Ergebnisse hat Kategorie $A$ (zu Fuss) einen Zentriwinkel von 90°, $B$ (Velo) 150° und "
        "$C$ (Bus oder Bahn) 120°. Eine lernende Person wird zufällig ausgewählt. Wie gross ist "
        "die Wahrscheinlichkeit, dass sie mit dem Velo kommt? (Gib das Ergebnis als vollständig "
        "gekürzten Bruch an.)",
        "5/12",
        en="A school surveys how students get to school. In a pie chart of the results, category $A$ (walking) has a central angle of 90°, $B$ (cycling) 150° and $C$ (bus or train) 120°. A student is chosen at random. What is the probability that the student cycles to school? (Give the result as a fraction in lowest terms.)",
        fr="Une école étudie comment les élèves viennent à l'école. Dans un diagramme circulaire des résultats, la catégorie $A$ (à pied) a un angle au centre de 90°, $B$ (à vélo) 150° et $C$ (en bus ou en train) 120°. On choisit un élève au hasard. Quelle est la probabilité qu'il vienne à vélo ? (Donne le résultat sous forme de fraction irréductible.)",
        it="Una scuola rileva come gli allievi arrivano a scuola. In un diagramma a torta dei risultati la categoria $A$ (a piedi) ha un angolo al centro di 90°, $B$ (in bicicletta) 150° e $C$ (in bus o in treno) 120°. Si sceglie un allievo a caso. Qual è la probabilità che vada a scuola in bicicletta? (Scrivi il risultato come frazione ridotta ai minimi termini.)"
    ),
     ["P(Velo)=5/12", "P(vélo)=5/12"],
     ["P(Bus)=5/12", "P(Zug)=5/12"]),
    (row(
        "Eine faire Münze hat 5-mal hintereinander Kopf gezeigt. Wie gross ist die "
        "Wahrscheinlichkeit, dass sie beim 6. Wurf Kopf zeigt? (Gib das Ergebnis als vollständig "
        "gekürzten Bruch an.)",
        "1/2",
        en="A fair coin has shown heads 5 times in a row. What is the probability that it shows heads on the 6th toss? (Give the result as a fraction in lowest terms.)",
        fr="Une pièce équilibrée est tombée 5 fois de suite sur face. Quelle est la probabilité qu'elle tombe sur face au 6e lancer ? (Donne le résultat sous forme de fraction irréductible.)",
        it="Una moneta equa ha dato testa 5 volte di fila. Qual è la probabilità che dia testa al 6° lancio? (Scrivi il risultato come frazione ridotta ai minimi termini.)"
    ),
     ["P(Kopf)=1/2", "P(heads)=1/2", "P(testa)=1/2"],
     []),
    (row(
        "Ein spitzer Winkel eines rechtwinkligen Dreiecks misst 62°. Wie viele Grad misst der "
        "andere spitze Winkel?",
        "28", "28°", "28 Grad",
        en="One acute angle of a right-angled triangle is 62°. How many degrees is the other acute angle?",
        fr="Un angle aigu d'un triangle rectangle mesure 62°. Combien de degrés mesure l'autre angle aigu ?",
        it="Un angolo acuto di un triangolo rettangolo misura 62°. Quanti gradi misura l'altro angolo acuto?"
    ),
     ["Winkel=28°", "Winkel = 28°", "Winkel: 28°", "angle=28°", "angle = 28°", "angolo=28°", "28°", "α=28°",
      "Winkel=28", "90°-62°=28°"],
     ["Winkel=62°", "Summe=28°", "Seite=28", "Winkel=28 cm"]),
    (row(
        "Zwei Schiffe fahren gleichzeitig vom Hafen $A$ ab. Das erste fährt genau nach Osten mit "
        "16 Seemeilen pro Stunde, das zweite in eine andere Richtung mit 12 Seemeilen pro "
        "Stunde. Nach 2 Stunden sind die Schiffe 40 Seemeilen voneinander entfernt. Wie viele "
        "Grad beträgt der Winkel zwischen ihren Fahrtrichtungen?",
        "90", "90°", "90 Grad",
        en="Two ships leave port $A$ at the same time. The first sails due east at 16 nautical miles per hour, the second in another direction at 12 nautical miles per hour. After 2 hours the ships are 40 nautical miles apart. How many degrees is the angle between their directions?",
        fr="Deux bateaux quittent le port $A$ en même temps. Le premier navigue plein est à 16 milles marins par heure, le second dans une autre direction à 12 milles marins par heure. Après 2 heures, ils sont à 40 milles marins l'un de l'autre. Combien de degrés mesure l'angle entre leurs directions ?",
        it="Due navi partono contemporaneamente dal porto $A$. La prima naviga verso est a 16 miglia nautiche all'ora, la seconda in un'altra direzione a 12 miglia nautiche all'ora. Dopo 2 ore le navi distano 40 miglia nautiche. Quanti gradi misura l'angolo tra le loro direzioni?"
    ),
     ["Winkel=90°", "angolo=90°", "angolo = 90°", "angle=90°"],
     ["angolo=60°", "distanza=90", "Radius=90"]),
    (row(
        "Letztes Jahr kamen 40 Personen ins Lager, dieses Jahr sind es 50. Um wie viel Prozent "
        "hat die Zahl der Personen zugenommen?",
        "25", "25%", "25 %", "25 Prozent",
        en="Last year 40 people came to the camp, this year there are 50. By what percentage has the number of people increased?",
        fr="L'an dernier, 40 personnes sont venues au camp, cette année elles sont 50. De quel pourcentage le nombre de personnes a-t-il augmenté ?",
        it="L'anno scorso al campo sono venute 40 persone, quest'anno sono 50. Di quale percentuale è aumentato il numero di persone?"
    ),
     ["del 25%", "di 25%", "um 25%", "del 25 %", "25%", "by 25%", "de 25%"],
     ["del 20%", "auf 25%", "del 125%"]),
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
    "√(" * 60 + "3" + ")" * 60, "P(" + "rot " * 60 + ")=1/3", "√3+" * 40 + "1", "s(3)=" + "40·" * 40 + "3=1",
])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise, _good, _bad in CASES:
        assert not judge_challenge(answer, exercise)

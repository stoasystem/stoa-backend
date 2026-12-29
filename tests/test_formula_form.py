"""Right answers written the way a solution is (#772, the fourteenth sample).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services import formula_form
from stoa.services.answer_judging import judge_challenge
from test_answer_forms_772 import german
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        "Ein Kran hebt eine Last von 500 kg in 20 s gleichförmig um 10 m an. Wie gross ist die "
        "mittlere Leistung, mit der der Kran an der Last Arbeit verrichtet, in W? ($g = 10$ "
        "m/s², nur Zahl)",
        "2500", "2500 W"
    ),
     ["P=W/t=2500 W", "P = W/t = 50000/20 = 2500 W", "P=m·g·h/t=2500 W", "P=F·v=2500 W"],
     ["P=W/t=2600 W", "E=W/t=2500 W", "P=W/t=2500 J", "P=3 kW=2500 W", "P=W/t=50000/10=2500 W"]),
    (row(
        "Trägt ein Kondensator die Ladung 4 μC, beträgt die Spannung zwischen seinen Platten 20 "
        "V. Wie gross ist seine Kapazität in μF? (nur Zahl)",
        "0.2", "0.2 μF", "0.2 uF"
    ),
     ["C=Q/U=0.2 μF", "C = Q/U = 4/20 = 0.2 μF"],
     ["Q=C·U=0.2", "C=Q/U=0.3 μF"]),
    (row(
        "Ein Massenpunkt bewegt sich gleichförmig auf einer Kreisbahn mit dem Radius 0.5 m und "
        "der Winkelgeschwindigkeit 4 rad/s. Wie gross ist seine Bahngeschwindigkeit in m/s? (nur "
        "den Zahlenwert)",
        "2", "2 m/s"
    ),
     ["v=ω·r=2 m/s", "v = ωr = 4·0.5 = 2 m/s"],
     ["ω=v/r=2", "v=ω·r=3 m/s"]),
    (row(
        "Ein rechtwinkliges Dreieck hat die Grundlinie g = 10 cm und die Höhe h = 6 cm. Berechne "
        "die Fläche in cm².",
        "30", "30 cm²", "30 cm2", "30 cm^2"
    ),
     ["A = g·h/2 = 10·6/2 = 30 cm²", "A=g·h/2=30", "A=1/2·g·h=30 cm²"],
     ["A = g·h = 30", "A=g·h=10·6=30", "A=g+h=30 cm²", "A=g·h/2=31"]),
    (row(
        r"Im rechtwinkligen Dreieck $ABC$ ist $\angle C = 90^{\circ}$, $AB = 17$ und $AC = 8$. "
        "Berechne die Fläche des Dreiecks $ABC$.",
        "60"
    ),
     ["A=a·b/2=60", "A=a·b/2=8·15/2=60"],
     ["A=a·b=60", "A=ab=60", "A=g·h=8·15=60"]),
    (row(
        "Ein Kreis hat den Durchmesser 10 cm. Wie viele Zentimeter misst sein Umfang? Rechne mit "
        r"$\pi \approx 3.14$. (Antwort als Dezimalzahl)",
        "31.4", "31.4 cm", "U=31.4", "U=31.4 cm"
    ),
     ["10π = 31.4", "π·10=31.4 cm", "U=10π=31.4 cm", "U=π·d=31.4 cm", "U=2·π·r=2·π·5=31.4"],
     ["9π=31.4", "10π", "10π=32", "d=10π=31.4"]),
    (row(
        r"Ein Kreis hat den Radius 3 cm. Wie gross ist seine Fläche? Rechne mit $\pi \approx "
        "3.14$. (Antwort in cm²)",
        "28.26", "28.26 cm²", "28.26 cm^2", "A=28.26"
    ),
     ["9π = 28.26", "3·3·π = 28.26 cm²", "A=π·r²=π·9=28.26 cm²", "π·3²=28.26"],
     ["6π=28.26", "U=9π=28.26"]),
    (row(
        "Wie lautet die positive Nullstelle von $f(x)=x^{2}-9$?",
        "3", "x=3", "(3|0)", "N(3|0)", "(3;0)", "(3, 0)", "(3,0)"
    ),
     ["bei x=3", "at x=3"],
     ["bei x=-3", "bei y=3"]),
    (row(
        r"An einem Glühlämpchen fliessen bei 2 V 0.25 A und bei 6 V 0.5 A. Um wie viele $\Omega$ "
        "nimmt der Widerstand des Glühfadens zu, wenn die Spannung von 2 V auf 6 V steigt? (nur "
        "Zahl)",
        "4", "4 Ω", "4 Ohm"
    ),
     ["ΔR = 4 Ω", "ΔR=4", "ΔR=12-8=4 Ω", "R=4"],
     ["ΔU=4", "ΔI=4 A", "ΔR=5 Ω", "ΔR=4 V"]),
    (row(
        "Eine leichte Feder mit der Federkonstante 100 N/m ist oben befestigt; unten hängt ein "
        "Pendelkörper der Masse 0.5 kg, der senkrecht harmonisch schwingt. Mit $g = 10$ m/s²: Um "
        "wie viel cm ist die Feder gedehnt, wenn sich der Körper in der Gleichgewichtslage "
        "befindet? (Nur den Zahlenwert angeben.)",
        "5", "5 cm"
    ),
     ["Δl=5 cm", "Δx=5", "Δs = 5 cm"],
     ["Δm=5", "Δt=5", "Δl=5 m", "Δl=6 cm"]),
    (row(
        "Bei einer Kernreaktion beträgt der Massendefekt 0.02 u. 1 u entspricht einer Energie "
        "von 931.5 MeV. Wie viele MeV Kernenergie werden frei? (nur Zahl eingeben)",
        "18.63", "18.63 MeV"
    ),
     ["ΔE=18.63 MeV", "E=18.63 MeV"],
     ["Δm=18.63", "ΔE=18.63 J", "Δt=18.63"]),
    (row(
        "$f(x)=2x+1$. Wie gross ist die mittlere Änderungsrate von $x=0$ bis $x=4$?",
        "2"
    ),
     ["2"],
     ["ΔA=2", "Δm=2"]),
    (row(
        r"Berechne $\frac{\tan 20^{\circ} + \tan 25^{\circ}}{1 - \tan 20^{\circ}\cdot\tan "
        r"25^{\circ}}$.",
        "1"
    ),
     ["tan 45° = 1", "tan(20°+25°) = 1", "tan(45°)=1", "tan(20°+25°)=tan(45°)=1"],
     ["sin 45°=1", "tan 45°=2", "tan 40°=1", "tan 45 = 1"]),
    (row(
        r"Berechne $\sin (-90^{\circ})$, also den Sinus von $-\frac{\pi}{2}$ rad.",
        "-1"
    ),
     ["-sin 90° = -1", "-sin(90°)=-1", "sin(-90°)=-1"],
     ["sin 90°=-1", "-sin 90°=1"]),
    (row(
        r"Berechne $\cos 0^{\circ}$.",
        "1"
    ),
     ["cos 0°=1"],
     ["tan 45°=1", "sin 90°=1"]),
    (row(
        r"$X$ nimmt die Werte 1, 2, 3 mit den Wahrscheinlichkeiten $\frac{1}{2}$, $\frac{1}{3}$, "
        r"$\frac{1}{6}$ an. Wie gross ist der Erwartungswert von $X$? Gib das Ergebnis als Bruch "
        "an.",
        "5/3", "1 2/3", "10/6", "1 4/6"
    ),
     ["E(X) = 1/2+2/3+1/2 = 5/3", "E(X)=5/3", "μ = 1/2+2/3+1/2 = 5/3"],
     ["E(X)=1/2+2/3=5/3", "V(X)=1/2+2/3+1/2=5/3", "P(X)=1/2+2/3+1/2=5/3"]),
    (row(
        r"Der Punkt $A$ liegt ausserhalb der Geraden $l$, $AD\perp l$ im Punkt $D$, $AD=5$ cm; "
        "der Punkt $B$ liegt auf $l$, $AB=7$ cm. Wie viele cm beträgt der Abstand des Punktes "
        "$A$ von der Geraden $l$?",
        "5", "5 cm"
    ),
     ["AD=5 cm", "d=5 cm", "DA=5", "d=5", "h=5"],
     ["AB=5", "BD=5 cm", "AD=7", "d=5 m", "D=5"]),
    (row(
        r"$\triangle ABC$ wird zu $\triangle DEF$ verschoben, dabei wird $A$ auf $D$ und $B$ auf "
        "$E$ abgebildet. Wie viele cm lang ist $BE$, wenn $AD = 5$ cm?",
        "5", "5 cm"
    ),
     ["BE=5 cm"],
     ["AD=5 cm", "d=5"]),
    (row(
        "Wie gross ist der Betrag des Normalenvektors $(2, -1, 2)$ der Ebene $2x-y+2z+3=0$?",
        "3"
    ),
     ["3 LE", "3 Einheiten", "3 units"],
     ["3 cm", "3 FE", "4 LE"]),
    (row(
        "$a=(4, 4)$, $b=(1, 0)$. Berechne den Betrag von $a-b$.",
        "5"
    ),
     ["|a-b| = 5", "||a-b|| = 5", "5 LE"],
     ["|a|=5", "a-b=5", "|b|=5", "|a+b|=5", "|a-b|=6", "||a-b|=5"]),
    (row(
        "Ein Messwerk mit dem Vollausschlagstrom $I_{g} = 10$ mA und dem Innenwiderstand $R_{g} "
        "= 90$ Ω soll zu einem Amperemeter mit dem Messbereich 0.1 A umgebaut werden. Welcher "
        "Nebenwiderstand in Ω muss parallel geschaltet werden? (nur Zahl)",
        "10", "10 Ω", "10 Ohm"
    ),
     ["R_s=10 Ω", "R_p=10", "R_N=10 Ω", "R=10 Ω"],
     ["R_g=10 Ω", "R_s=11", "I_s=10", "R_s=10 A", "R_v=10"]),
    (row(
        "Wie lautet das $n$-te Glied der Folge 3, 5, 7, 9, …?",
        "2n+1", "1+2n", "2*n+1", "n*2+1", "2·n+1", "2×n+1", "an=2n+1", "a_n=2n+1", "3+2(n-1)", "2(n-1)+3", "n·2+1", "1+2*n", "1+2·n", "an=2·n+1", "1+2×n", "3+(n-1)·2", "3+2·(n-1)", "a_n=2·n+1"
    ),
     ["u_n=2n+1", "a_n=2n+1", "2n+1", "un=2n+1"],
     ["n=2n+1", "u_n=2n-1", "s_n=2n+1"]),
    (row(
        "Das $n$-te Glied der Folge 4, 7, 10, 13, … ist $3n+1$. Wie lautet das 20. Glied?",
        "61"
    ),
     ["61", "a_20=61"],
     ["u_n=61", "n=61"]),
    (row(
        "Die Klassen 40-50, 50-60, 60-70, 70-80 haben die Häufigkeiten 4, 10, 16, 10. Schätze "
        "den Mittelwert mit den Klassenmitten.",
        "63"
    ),
     ["≈63", "2520:40≈63", "≈ 63", "63"],
     ["≈64", "2520:30≈63"]),
    (row(
        r"Berechne $(-3)\times(-4)$ und $(-5)\times 2$. (Antworte der Reihe nach, durch ein "
        "Semikolon getrennt.)",
        "12; -10", "12;-10", "12 ; -10", "12 ;-10", "12, -10"
    ),
     ["-3·(-4)=12; -5·2=-10", "(-3)·(-4)=12, (-5)·2=-10", "(-3)·(-4)=12; (-5)·2=-10", "12, -10"],
     ["-5·2=-10; -3·(-4)=12", "3·(-4)=12; -5·2=-10", "-3·(-4)=12; -5·2=10"]),
    (german(
        "Bilde den Imperativ Singular von «lesen»: «___ das Buch!»",
        "lies"
    ),
     ["lies!", "lies", "Lies!"],
     ["liest!", "lese!", "!"]),
    (row(
        "In einer Klasse sind $x$ Knaben, und es hat 3 Mädchen weniger als Knaben. Schreib die "
        "Anzahl Kinder der ganzen Klasse als möglichst einfachen Term.",
        "2x-3", "2·x-3", "2*x-3", "2×x-3", "-3+2x", "-3+2·x", "-3+2*x", "-3+2×x",
        en="A class has $x$ boys, and there are 3 fewer girls than boys. Write the number of pupils in the whole class as a simplified expression.",
        fr="Une classe compte $x$ garçons, et il y a 3 filles de moins que de garçons. Écris le nombre d'élèves de toute la classe sous forme d'expression la plus simple possible.",
        it="In una classe ci sono $x$ maschi e le femmine sono 3 in meno dei maschi. Scrivi il numero di allievi di tutta la classe come espressione il più semplice possibile."
    ),
     ["2x-3 Kinder", "2x-3 pupils", "2x-3 allievi", "2x-3 élèves"],
     ["2x-3 Mädchen", "2x-3 Knaben", "2x+3 Kinder", "2x-3 boys"]),
    (row(
        "Eine Schnellzugstrecke ist 780 km lang. Die Durchschnittsgeschwindigkeit wird von 260 "
        "km/h auf 312 km/h erhöht. Um wie viele Stunden verkürzt sich die Fahrzeit?",
        "0.5", "1/2", "0.5 h", "1/2 h", "0,5 Stunden",
        en="A high-speed rail line is 780 km long. The average speed is raised from 260 km/h to 312 km/h. By how many hours does the journey time decrease?",
        fr="Une ligne à grande vitesse mesure 780 km. La vitesse moyenne passe de 260 km/h à 312 km/h. De combien d'heures la durée du trajet diminue-t-elle ?",
        it="Una linea ad alta velocità è lunga 780 km. La velocità media passa da 260 km/h a 312 km/h. Di quante ore si riduce il tempo di viaggio?"
    ),
     ["half an hour", "une demi-heure", "mezz'ora", "mezza ora", "halbe Stunde", "eine halbe Stunde",
      "um eine halbe Stunde", "0.5 h"],
     ["eine Stunde", "half a minute", "un quart d'heure"]),
]


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, good, _bad in CASES for a in good])
def test_the_right_answer_counts(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, _good, bad in CASES for a in bad])
def test_what_says_something_else_is_wrong(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert not judge_challenge(answer, exercise, locale=locale), locale


def test_a_long_answer_is_left_alone() -> None:
    assert list(formula_form.readings("a=" + "b·h" * 60 + "=30", ["Berechne die Fläche."])) == []


def test_no_formula_stops_the_judge() -> None:
    asked = ["Berechne die Fläche in cm²."]
    assert list(formula_form.readings("a=" + "a_bcd" * 18 + "!=5", asked)) == []

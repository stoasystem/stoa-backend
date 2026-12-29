"""Binomial coefficients, numbered answers and the words next to a gap (#772, the sixteenth sample).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        "Wie viel ist $C(5,0)$?",
        "1"
    ),
     ["C(5,0)=1", "C(5,5)=1"],
     ["C(6,0)=1", "C(4,4)=1"]),
    (row(
        "Berechne $C(8,5)$ möglichst geschickt.",
        "56"
    ),
     ["C(8,5)=56", "C(8,5)=C(8,3)=56", "C(8,3)=56", "C(8,3)=8·7·6/6=56"],
     ["C(8,2)=56", "C(56,1)=56"]),
    (row(
        "An einem Treffen gibt sich jede von 8 Personen mit jeder anderen genau einmal die Hand. "
        "Wie viele Händedrücke gibt es?",
        "28"
    ),
     ["C(8,2)=28", "C(8;2)=28", "C(8,2) = 8·7/2 = 28", "C(8, 2) = 28 Händedrücke", "8·7/2=28"],
     ["C(8,2)=56", "C(8,3)=28", "C(8,2)=8·6/2=28", "C(8,2)", "C(28,1)=27"]),
    (row(
        "Wie viel ist $C(6,2) + C(6,3)$?",
        "35"
    ),
     ["C(6,2)+C(6,3)=15+20=35", "C(7,3)=35", "C(6,2)+C(6,3)=35"],
     ["C(6,2)+C(6,3)=36"]),
    (row(
        "Welchen Koeffizienten hat $x^{2}$ in der Entwicklung von $(2x+1)^{4}$?",
        "24"
    ),
     ["C(4,2)·2^2=24", "C(4,2)·2²=24", "C(4,2)·2^2=6·4=24", "C(4,2)*4=24"],
     ["C(4,2)·2=24"]),
    (row(
        r"$X$ ist nach $B\left(4,\frac{1}{2}\right)$ verteilt. Wie gross ist $P(X=2)$?",
        "3/8", "0.375", "6/16", "37.5%", "37.5 %"
    ),
     ["P(X=2)=C(4,2)/16=6/16=3/8", "C(4,2)·(1/2)^4=3/8", "P(X=2)=C(4,2)·(1/2)^4=3/8"],
     ["P(X=1)=C(4,2)/16=6/16=3/8", "P(X=2)=C(4,1)/16=3/8"]),
    (row(
        "Wie viele Diagonalen hat ein Achteck? (nur die Zahl)",
        "20"
    ),
     ["C(8,2)-8=20"],
     ["C(8,2)=20"]),
    (row(
        "Rechne: $5 - 5 = ?$",
        "0"
    ),
     ["0"],
     ["C(1,2)=0"]),
    (row(
        "Der Radius einer Kugel wird verdreifacht. Das Wievielfache der ursprünglichen "
        "Oberfläche hat die Kugel jetzt?",
        "9", "9-fach", "9-mal", "9 mal", "9x", "das 9-fache", "9 fach", "9-fache", "neunfach", "das Neunfache", "neunmal", "Neunfache", "9×"
    ),
     ["×9", "x9", "× 9", "mal 9", "times 9", "par 9", "per 9", "9x", "*9"],
     ["×3", "×27", "mal 3", "geteilt durch 9", ":9"]),
    (row(
        "Ein Planet hat die 8-fache Masse und den 2-fachen Radius der Erde. Das Wievielfache der "
        "Fallbeschleunigung an der Erdoberfläche beträgt die Fallbeschleunigung an seiner "
        "Oberfläche? (nur Zahl)",
        "2"
    ) | {"subject_id": "physics"},
     ["×2", "mal 2", "x2"],
     ["mal 4"]),
    (row(
        "Ein Auto mit der Masse 1000 kg beschleunigt von 36 km/h auf 72 km/h. Um wie viele J "
        "nimmt seine kinetische Energie zu? (nur Zahl)",
        "150000", "150000 J", "150 000", "150 000 J"
    ) | {"subject_id": "physics"},
     ["ΔE_k=150000 J", "ΔE_kin=150000 J", "ΔE = 200000-50000 = 150000 J", "ΔE_kin = 200000-50000 = 150000 J",
      "E_c=150000 J", "KE=150000 J", "ΔKE=150000 J", "ΔE_c=150000 J", "Ekin=150000 J", "E_k=150000 J"],
     ["ΔE_pot=150000 J", "ΔE_p=150000", "PE=150000", "ΔE_kin=200000-50000=140000", "ΔE=200000-40000=150000 J",
      "ΔU=150000 V"]),
    (row(
        "Eine Kiste wird mit einer waagrechten Kraft von 50 N 4 m weit über den ebenen Boden "
        "geschoben. Wie viel Arbeit verrichtet die Schubkraft in J? (nur den Zahlenwert eingeben)",
        "200", "200 J", "200 Nm"
    ) | {"subject_id": "physics"},
     ["W=200 J"],
     ["KE=200 J", "E_c=200"]),
    (row(
        "In einem Beutel sind 3 Kugeln: 2 rote und 1 weisse. Man zieht zweimal nacheinander. Wie "
        "gross ist die Wahrscheinlichkeit, zweimal Rot zu ziehen, (1) mit Zurücklegen, (2) ohne "
        "Zurücklegen? (Antworten zu (1) und (2) der Reihe nach, als vollständig gekürzte Brüche, "
        "durch ein Semikolon getrennt)",
        "4/9; 1/3", "4/9;1/3", "4/9 ; 1/3", "4/9 ;1/3", "4/9, 1/3", "4/9 1/3"
    ),
     ["(1) 4/9; (2) 1/3", "1) 4/9, 2) 1/3"],
     ["(1) 1/3; (2) 4/9"]),
    (row(
        "In einem Beutel sind 4 verschiedene Kugeln. Man zieht zweimal nacheinander und notiert "
        "die Reihenfolge. (1) Wie viele gleich wahrscheinliche Ergebnisse gibt es mit "
        "Zurücklegen? (2) Wie viele ohne Zurücklegen? (Der Reihe nach, durch ein Semikolon "
        "getrennt)",
        "16; 12", "16;12", "16 ; 12", "16 ;12", "16, 12", "16 12"
    ),
     ["(1) 16; (2) 12", "1) 16; 2) 12", "(1) 16 (2) 12", "(1) 16, (2) 12", "(2) 12; (1) 16", "16; 12",
      "(1) 4·4=16; (2) 4·3=12"],
     ["(1) 12; (2) 16", "(1) 16", "(1) 16; (3) 12", "(1) 16; (1) 12", "(2) 16; (1) 12"]),
    (row(
        "4 Schülerinnen und Schüler sind 150, 152, 158 und 160 cm gross. Wie gross sind sie im "
        "Durchschnitt (in cm)?",
        "155", "155 cm"
    ),
     ["155 cm gross", "155 cm tall", "155 cm", "155 cm de haut"],
     ["155 m gross", "155 m tall", "150 cm gross"]),
    (row(
        "Setze das Verb ein: «Heute male ich. Gestern ___ ich.»",
        "malte"
    ) | {"subject_id": "german"},
     ["malte ich", "malte", "Gestern malte ich", "Gestern malte ich."],
     ["malte er", "male ich", "ich malte", "Heute malte ich", "ich"]),
    (row(
        "Ergänze das Adjektiv «alt» mit der richtigen Endung: «Wir wohnen in einem ___ Haus.»",
        "alten"
    ) | {"subject_id": "german"},
     ["alten Haus", "einem alten", "in einem alten Haus", "Wir wohnen in einem alten Haus."],
     ["einen alten Haus", "altem Haus", "alten Häuser", "Haus alten", "einem Haus"]),
    (row(
        "Bilde den Imperativ Singular von «helfen»: «___ mir bitte!»",
        "hilf"
    ) | {"subject_id": "german"},
     ["hilf mir", "hilf mir bitte!"],
     ["helf mir", "hilf ihm"]),
    (row(
        "Ein Café kauft beim Imker Honig in 1.5-kg-Eimern zu 27.60 Fr. Der Imker erhöht den "
        "Preis um 1.35 Fr. pro kg und verkauft den Honig nur noch in 2.4-kg-Eimern. Wie viele "
        "Franken kostet ein solcher Eimer?",
        "47.40", "47.40 Fr.", "Fr. 47.40", "47.40 CHF", "CHF 47.40", "47.40 Franken", "47.40",
        en="A café buys honey from a beekeeper in 1.5 kg buckets at 27.60 CHF. The beekeeper raises the price by 1.35 CHF per kg and now sells the honey only in 2.4 kg buckets. How many francs does such a bucket cost?",
        fr="Un café achète du miel chez un apiculteur en seaux de 1.5 kg à 27.60 Fr. L'apiculteur augmente le prix de 1.35 Fr. par kg et ne vend plus le miel qu'en seaux de 2.4 kg. Combien de francs coûte un tel seau ?",
        it="Un caffè compra il miele da un apicoltore in secchi da 1.5 kg a 27.60 Fr. L'apicoltore aumenta il prezzo di 1.35 Fr. al kg e ora vende il miele solo in secchi da 2.4 kg. Quanti franchi costa un secchio di questo tipo?"
    ),
     ["47.40 Fr. pro Eimer", "47.40 Fr. par seau", "47.40 Fr. per bucket", "47.40 Fr. al secchio"],
     ["47.40 Fr. pro kg", "47.40 Fr. par kg", "47.40 Fr. pro solcher"]),
]


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, good, _bad in CASES for a in good])
def test_the_right_answer_counts(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert judge_challenge(answer, exercise, locale=locale), locale


@pytest.mark.parametrize(("answer", "exercise"), [(a, e) for e, _good, bad in CASES for a in bad])
def test_what_says_something_else_is_wrong(answer: str, exercise: dict[str, Any]) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert not judge_challenge(answer, exercise, locale=locale), locale


def test_a_point_c_is_no_binomial_coefficient() -> None:
    choices = row("Wie viele Möglichkeiten gibt es?", "3")
    assert judge_challenge("C(3,2)=3", choices)
    point = row("Der Punkt $C$ liegt auf der Geraden. Wie viele Möglichkeiten gibt es?", "3")
    assert not judge_challenge("C(3,2)=3", point)


@pytest.mark.parametrize("answer", ["C(8,2)" * 40, "(1) " * 90, "malte " * 90 + "ich", "C(99,49)=" * 8 + "1"])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise, _good, _bad in CASES:
        assert not judge_challenge(answer, exercise)

"""Steps, the condition and the names of the prompt, and one for each (#772, the eighteenth sample).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        "Luca hat 24 Karten, Mia 7 mehr als Luca und Lea 10 weniger als Mia. Wie viele Karten "
        "hat Lea?",
        "21", "21 Karten"
    ),
     ["24+7=31; 31-10=21", "24+7=31, 31-10=21", "24 + 7 = 31, 31 - 10 = 21 Karten", "24+7=31 und 31-10=21",
      "24+7-10=21"],
     ["24+7=30; 31-10=21", "24+7=31; 31-10=20", "31-10=21; 24+7=31", "24+7=31; 21=21", "20+1=21; 24+7=31",
      "24+7=31", "30-9=21; 31-10=20"]),
    (row(
        r"Rechne: $20 + 3 \times 5 - 8 = ?$",
        "27"
    ),
     ["3·5=15; 20+15=35; 35-8=27", "3×5=15, 20+15-8=27"],
     ["3·5=15; 20+15=34; 35-8=27"]),
    (row(
        "Wertepaare von $x$ und $y$: Für $x = 1$; 2; 3; 4 ist $y = 3$; 5; 7; 9. $y$ ist eine "
        "lineare Funktion von $x$. Bestimme $y$ für $x = 10$.",
        "21", "y=21"
    ),
     ["y=21 für x=10", "y(10)=21", "f(10)=21", "y=21 pour x=10", "y=21 when x=10", "y=21", "y=21 per x=10",
      "x=10; y=21", "21 für x=10"],
     ["y=21 für x=9", "y(9)=21", "f(9)=21", "x=21 für y=10", "y=20 für x=10", "x=21", "x=9; y=21"]),
    (row(
        "Vereinfache $x(2x-3)-2x(x-1)$ und berechne den Wert für $x=5$.",
        "-5"
    ),
     ["-5 für x=5", "-x = -5", "-x=-5"],
     ["-5 für x=4", "-x = 5", "x=-5", "5 für x=5", "x-10=-5"]),
    (row(
        r"Vereinfache $\left(1 - \frac{1}{x+1}\right) : \left(\frac{x}{x^{2}-1}\right)$ und "
        "bestimme den Wert für $x=5$.",
        "4"
    ),
     ["4 für x=5", "x-1 = 4", "x-1=5-1=4", "x-1=4"],
     ["4 für x=4", "x+1=4", "x-1=5", "x=4"]),
    (row(
        "Im Parallelogramm $ABCD$ ist $AB=x+2$ und $AD=2x-3$ (in cm). $ABCD$ ist ein Rhombus. "
        "Wie lang ist seine Seite? (in cm)",
        "7", "7 cm"
    ),
     ["AB=7 cm", "AD=7", "AB=7", "BA=7 cm", "7 cm", "AB=AD=7", "BC=7", "CD=7"],
     ["AC=7", "x=7", "BD=7", "AB=5"]),
    (row(
        "Berechne den Betrag des Vektors (3, 4).",
        "5"
    ),
     ["|v|=5", "||v||=5", "5", "|v|=√(3²+4²)=5"],
     ["|v|=25", "|v|=-5", "v=(5)"]),
    (row(
        "Wie gross ist die Summe der Beträge der komplexen Zahlen 3 und $4i$?",
        "7"
    ),
     ["|3|+|4i|=7", "3+4=7", "|3|+|4i|=3+4=7"],
     ["|3+4i|=7", "|3|+|4i|=5", "|3|=7", "|4i|=7"]),
    (row(
        "In einer Tabelle ist $y=4$ für $x=1$ und $y=7$ für $x=2$. Wie gross ist die Differenz "
        "$y(2)-y(1)$?",
        "3"
    ),
     ["Δy=3", "Δy=7-4=3", "y(2)-y(1)=3", "7-4=3", "3"],
     ["Δx=3", "Δy=7-4=4", "y=3", "Δy=4"]),
    (row(
        "Anfangspunkt (3, 5), Endpunkt $(-1, 2)$. Wie lautet die $y$-Koordinate dieses Vektors?",
        "-3"
    ),
     ["v_y=-3", "Δy=2-5=-3", "Δy=-3", "y=-3", "y=2-5=-3"],
     ["v_x=-3", "Δx=-3", "v_y=3", "Δy=5-2=-3", "x=-3"]),
    (row(
        "Welches ist der grösste Wert von $f(x)=-x^{2}$?",
        "0"
    ),
     ["f(0)=0", "0", "y=0"],
     ["f(1)=0", "f(2)=0", "x=0", "f(0)=1"]),
    (row(
        r"Welchen grössten Wert nimmt die Funktion $y=3\cdot\sin \left(2x+\frac{\pi}{4}\right)+1$ "
        "an?",
        "4", "y=4"
    ),
     ["f(π/8)=4", "y=4", "3*sin(pi/2)+1=4", "3·sin(π/2)+1=4", "y=3·1+1=4", "f(pi/8)=4"],
     ["f(1)=4", "f(π/4)=4", "f(0)=4", "3*sin(pi)+1=4", "x=4"]),
    (row(
        "Bestimme den grössten gemeinsamen Teiler (ggT) von 8 und 12.",
        "4", "ggT = 4"
    ),
     ["GCF=4", "HCF=4", "PGCD=4", "MCD=4", "ggT=4", "GCD=4", "ggT(8,12)=4"],
     ["LCM=4", "kgV=4", "PPCM=4", "mcm=4", "GCF=8"]),
    (row(
        "Die Orte $A$ und $B$ sind 36 km voneinander entfernt. Eine Velofahrerin startet in $A$, "
        "gleichzeitig startet ein Fussgänger in $B$. Bewegen sie sich aufeinander zu, treffen "
        "sie sich nach 2 Stunden. Bewegen sich beide in Richtung von $A$ nach $B$, holt die "
        "Velofahrerin den Fussgänger nach 6 Stunden ein. Bestimme beide Geschwindigkeiten. "
        "(Zuerst die Velofahrerin, dann der Fussgänger, in km/h, durch ein Semikolon getrennt)",
        "12; 6", "12;6", "12 ; 6", "12 ;6", "12, 6", "12 km/h, 6 km/h", "12 km/h; 6 km/h", "12km/h;6km/h"
    ),
     ["x=12; y=6", "v_A=12; v_B=6", "a=12; b=6", "Velofahrerin: 12 km/h, Fussgänger: 6 km/h",
      "Velofahrerin: 12 km/h; Fussgänger: 6 km/h", "v1=12; v2=6", "12 km/h und 6 km/h"],
     ["x=6; y=12", "y=12; x=6", "v_A=6; v_B=12", "v_B=12; v_A=6", "Fussgänger: 12 km/h, Velofahrerin: 6 km/h"]),
    (row(
        "Das Dreieck $ABC$ wird verschoben; der Eckpunkt $A(-1, 2)$ geht dabei in $A'(2, 5)$ "
        "über. Es ist $B(3, 0)$. Gib die Koordinaten des Bildpunkts $B'$ an ($x$- und "
        "$y$-Koordinate, durch ein Semikolon getrennt: $x$; $y$).",
        "6; 3", "6;3", "6 ; 3", "6 ;3", "6, 3", "(6, 3)", "(6; 3)", "(6;3)", "(6|3)", "6 3", "B'(6; 3)", "B'(6|3)"
    ),
     ["B'(6, 3)", "(6, 3)", "B'(6; 3)", "B'(6,3)", "B'(6|3)", "B' = (6, 3)"],
     ["B(6, 3)", "A'(6, 3)", "B'(3, 6)", "C'(6, 3)"]),
    (row(
        "Lucas Augen sind 1.6 m über dem Boden. Er steht 30 m von einem Fahnenmast entfernt und "
        "sieht dessen Spitze unter einem Höhenwinkel von 45°. Wie hoch ist der Fahnenmast? "
        "(Einheit: m)",
        "31.6", "31.6 m", "31.6 Meter"
    ),
     ["30·tan(45°)+1.6=31.6", "30·tan 45°+1.6=31.6", "30 * tan(45°) + 1.6 = 31.6 m",
      "h=30·tan(45°)+1.6=31.6 m", "tan(45°)·30+1.6=31.6"],
     ["30·tan(60°)+1.6=31.6", "30·tan(45°)+1.7=31.6"]),
    (row(
        r"Berechne $\sin \left(\frac{\pi}{2}\right)$. (Winkel im Bogenmass)",
        "1"
    ),
     ["sin(pi/2)=1", "sin(π/2)=1", "sin(90°)=1", "sin 90° = 1"],
     ["sin(pi)=1", "sin(π/4)=1", "sin(pi/3)=1"]),
    (row(
        "Im Pascalschen Dreieck werden die Zeilen ab $n = 0$ gezählt. Welche Zahl steht in der "
        "Zeile $n = 7$ an der 3. Stelle von links?",
        "21"
    ),
     ["7!/(2!·5!)=21", "7C2=21", "7 über 2 = 21", "C(7,2)=21", "7·6/2=21", "7!/(2!*5!) = 21",
      "7 choose 2 = 21", "7!/(5!·2!)=42/2=21"],
     ["7!/(3!·4!)=21", "7C3=21", "7 über 3 = 21", "7C2=42", "7!/5!=21"]),
    (row(
        "Runde 3.84 auf eine Dezimalstelle.",
        "3.8"
    ),
     ["3.84≈3.8", "3.84 ≈ 3.8", "≈3.8"],
     ["3.84≈3.9", "3.84=3.8", "3.85≈3.8", "3.8≈3.84", "3.84"]),
    (row(
        "Bestimme den Kehrwert von $-4$.",
        "-1/4", "-0.25"
    ),
     ["-0.25 = -1/4", "-1/4=-0.25", "-1/4", "-0.25"],
     ["0.25=1/4", "-0.25=-1/5", "-0.2=-1/4"]),
    (row(
        "Wie gross ist die Steigung der Geraden $x+2y-6=0$?",
        "-1/2", "-0.5", "m=-1/2", "m=-0.5"
    ),
     ["-0.5 = -1/2", "-1/2 = -0.5", "m=-0.5=-1/2"],
     ["0.5=1/2", "-0.5=-1/3"]),
    (row(
        "Beim Basketball wirfst du 20-mal auf den Korb und triffst 15-mal. Welcher Bruchteil der "
        "Würfe ist ein Treffer?",
        "3/4", "15/20"
    ),
     ["3/4", "15/20", "3/4 der Würfe"],
     ["3 von 4", "15 von 20", "3 von 5"]),
    (row(
        "Zur Zeit $t = 0$ steht die Spulenebene des Generators senkrecht zu den "
        r"Magnetfeldlinien; die induzierte Spannung ist $e = E_{m} \sin \omega t$ mit $E_{m} = "
        r"20$ V und $\omega = 100\pi$ rad/s. Berechne den Momentanwert $e$ zur Zeit $t = "
        r"\frac{1}{600}$ s. (in V, nur Zahl)",
        "10", "10 V"
    ) | {"subject_id": "physics"},
     ["e = 20·sin(π/6) = 10 V", "e=20·sin(30°)=10 V", "e=10 V", "20·sin(π/6)=10",
      "e = 20·sin(100π·1/600) = 10 V", "e=20·sin(π/6)=20·0.5=10 V", "e=20·sin(pi/6)=10"],
     ["e = 20·sin(π/3) = 10 V", "e=20·cos(π/6)=10 V", "e=20·sin(60°)=10 V", "e=20·sin(π/6)=20·0.6=10 V",
      "e = 20·sin(100π·1/300) = 10 V", "e=20·sin(pi/3)=10"]),
    (row(
        "Der Zeitmarkengeber im Versuch setzt alle 0.02 s einen Punkt auf den Papierstreifen. "
        "Betrachtet werden drei aufeinanderfolgende Punkte $A$, $B$, $C$; der Abstand $AC$ "
        "beträgt 7.2 cm. Wie gross ist die Momentangeschwindigkeit des fallenden Gewichts beim "
        "Punkt $B$ in m/s? (Nur den Zahlenwert angeben.)",
        "1.8", "1.8 m/s"
    ) | {"subject_id": "physics"},
     ["v_B=1.8 m/s", "vB=1.8 m/s", "v_B=1.8", "v=1.8 m/s"],
     ["v_A=1.8 m/s", "v_C=1.8", "vA=1.8", "a_B=1.8", "v_B=1.9 m/s"]),
    (row(
        "Eine Ladung hat im Punkt $A$ des Feldes die potentielle Energie 0.8 mJ. Beim "
        "Verschieben von $A$ nach $B$ wird gegen die elektrische Kraft eine Arbeit von 0.3 mJ "
        "verrichtet. Wie gross ist ihre potentielle Energie in $B$ in mJ? (nur Zahl)",
        "1.1", "1.1 mJ"
    ) | {"subject_id": "physics"},
     ["E_B=1.1 mJ", "E_pB=1.1 mJ", "E_pB=0.8+0.3=1.1 mJ", "E_B=1.1", "E_p=1.1 mJ", "Epot,B=1.1 mJ"],
     ["E_A=1.1 mJ", "E_pA=1.1 mJ", "E_kB=1.1 mJ", "E_B=1.1 J"]),
    (row(
        r"In $\triangle ABC$ ist $AB=7$, $BC=8$, $CA=9$. Der Inkreis berührt $BC$ im Punkt $E$. "
        "Berechne BE.",
        "3", "BE=3"
    ),
     ["BE=3", "3"],
     ["PE=3", "KE=3", "CE=3"]),
    (row(
        "Ein Holzklotz der Masse 4 kg liegt auf einer schiefen Ebene mit dem Neigungswinkel 37°. "
        "Eine Schubkraft $F$ parallel zur Ebene nach oben lässt ihn gleichförmig hinaufgleiten. "
        r"Die Gleitreibungszahl beträgt 0.5, $g = 10$ m/s², $\sin 37^{\circ} = 0.6$, $\cos "
        r"37^{\circ} = 0.8$. Wie viele N beträgt $F$? (nur Zahlenwert)",
        "40", "40 N"
    ) | {"subject_id": "physics"},
     ["F = 40·sin 37° + 0.5·40·cos 37° = 40 N", "F=40·0.6+0.5·40·0.8=40 N",
      "F=4·10·sin(37°)+0.5·4·10·cos(37°)=40 N", "F = 24+16 = 40 N"],
     ["F = 40·sin 37° + 0.5·40·sin 37° = 40 N", "F = 40·cos 37° + 0.5·40·cos 37° = 40 N"]),
    (row(
        "Ein homogenes Magnetfeld hat die Flussdichte 0.4 T. Die Fläche einer Spule von 0.5 m² "
        "bildet mit der Feldrichtung einen Winkel von 30°. Wie gross ist der magnetische Fluss "
        r"durch die Spule in Wb? ($\sin 30^{\circ} = 0.5$, nur den Zahlenwert)",
        "0.1", "0.1 Wb"
    ) | {"subject_id": "physics"},
     ["Φ=0.4·0.5·cos 60°=0.1 Wb", "Φ=0.4·0.5·sin 30°=0.1 Wb", "Φ=0.4·0.5·cos(60°)=0.1 Wb",
      "0.4·0.5·cos 60°=0.1"],
     ["Φ=0.4·0.5·cos 30°=0.1 Wb", "Φ=0.4·0.5·sin 60°=0.1 Wb"]),
    (row(
        "Setze «das» oder «dass» in die Lücke (…) ein: «Das ist das Buch, … mir Elena geschenkt "
        "hat.»",
        "das"
    ) | {"subject_id": "german"},
     ["das mir", "das", "Buch, das mir Elena"],
     ["dass mir", "das mich", "das ist das"]),
    (row(
        "Setze «das» oder «dass» in die Lücke (…) ein: «Noah weiss, … der Zug um acht Uhr fährt.»",
        "dass"
    ) | {"subject_id": "german"},
     ["dass der Zug", "dass", "Noah weiss, dass der Zug", "Noah weiss, dass der Zug um acht Uhr fährt."],
     ["das der Zug", "das", "dass die Zug", "der Zug"]),
    (row(
        "4 gleiche Etuis kosten zusammen 28 Fr. Ein Etui kostet $x$ Fr. Stelle eine Gleichung "
        "auf und löse sie. Wie viele Franken kostet ein Etui?",
        "7", "7 Fr", "7 Franken", "7 CHF", "Fr. 7", "CHF 7", "x=7", "x=7 Fr", "x=7 Franken",
        en="4 identical pencil cases cost 28 francs altogether. One pencil case costs $x$ francs. Write an equation and solve it. How many francs does one pencil case cost?",
        fr="4 trousses identiques coûtent 28 francs en tout. Une trousse coûte $x$ francs. Écris une équation et résous-la. Combien de francs coûte une trousse ?",
        it="4 astucci uguali costano in tutto 28 franchi. Un astuccio costa $x$ franchi. Scrivi un'equazione e risolvila. Quanti franchi costa un astuccio?"
    ),
     ["x=28:4=7", "x=28/4=7", "x=28:4=7 Fr.", "4x=28; x=7", "7 francs per pencil case", "7 Fr. pro Etui",
      "x=7"],
     ["x=28/4=8", "x=28·4=7", "x=4", "7 francs per franc", "7 Etuis"]),
    (row(
        "8 Kinder werden gleichmässig in 2 Gruppen aufgeteilt, dann kommen zu jeder Gruppe 3 "
        "Kinder dazu. Wie viele Kinder sind jetzt in jeder Gruppe?",
        "7", "7 Kinder",
        en="8 children are split equally into 2 groups, then 3 more children join each group. How many children are in each group now?",
        fr="8 enfants sont répartis en 2 groupes égaux, puis 3 enfants rejoignent chaque groupe. Combien y a-t-il d'enfants dans chaque groupe maintenant ?",
        it="8 bambini vengono divisi in 2 gruppi uguali, poi a ogni gruppo si aggiungono 3 bambini. Quanti bambini ci sono ora in ogni gruppo?"
    ),
     ["8:2=4; 4+3=7", "8:2=4, 4+3=7 Kinder", "7 Kinder pro Gruppe", "7 Kinder in jeder Gruppe",
      "7 enfants dans chaque groupe", "7 children in each group", "7 children per group",
      "7 enfants par groupe", "7 bambini in ogni gruppo", "7 pro Gruppe"],
     ["8:2=3; 4+3=7", "7 Gruppen", "7 Kinder pro Klasse", "7 Kinder in jeder Klasse", "8 Kinder pro Gruppe",
      "7 Gruppen pro Kind", "7 Kinder pro Kind"]),
    (row(
        "3 gleich lange Schnüre sind zusammen 4.5 m lang. Wie viele Meter ist eine Schnur lang?",
        "1.5", "1.5 m", "1.5 Meter",
        en="3 ropes of equal length are 4.5 m long altogether. How many metres long is one rope?",
        fr="3 cordes de même longueur mesurent 4.5 m en tout. Combien de mètres mesure une corde ?",
        it="3 corde della stessa lunghezza misurano in tutto 4.5 m. Quanti metri è lunga una corda?"
    ),
     ["1.5 m pro Schnur", "1.5 m per rope", "4.5:3=1.5 m", "1.5 m par corde"],
     ["1.5 m pro Meter", "1.5 m pro Seil", "1.5 cm pro Schnur"]),
    (row(
        "Herr Keller macht mit seinen 24 Schülerinnen und Schülern eine Schulreise ins "
        "Verkehrshaus. Frau Huber begleitet die Klasse. Für die Schifffahrt bezahlt ein "
        "Erwachsener doppelt so viel wie ein Kind; eine erwachsene Person fährt aber gratis. Im "
        "Museum bezahlt ein Kind 9 Fr. und ein Erwachsener 15 Fr.; hier gibt es keine "
        "Gratiseintritte. Die Schulreise kostet insgesamt 545 Fr. Wie viele Franken kostet die "
        "Schifffahrt für ein Kind?",
        "11.50", "11.50 Fr.", "Fr. 11.50", "11.50 CHF", "CHF 11.50", "11.50 Franken", "11.50",
        en="Mr Keller takes his 24 pupils on a school trip to the Swiss Museum of Transport. Ms Huber accompanies the class. For the boat trip an adult pays twice as much as a child; one adult travels free, though. At the museum a child pays 9 CHF and an adult 15 CHF; there is no free admission here. The school trip costs 545 CHF in total. How many francs does the boat trip cost for one child?",
        fr="M. Keller fait une course d'école au Musée suisse des transports avec ses 24 élèves. Mme Huber accompagne la classe. Pour la promenade en bateau, un adulte paie deux fois plus qu'un enfant ; mais un adulte voyage gratuitement. Au musée, un enfant paie 9 Fr. et un adulte 15 Fr. ; ici, il n'y a pas d'entrée gratuite. La course d'école coûte 545 Fr. en tout. Combien de francs coûte la promenade en bateau pour un enfant ?",
        it="Il signor Keller fa una gita scolastica al Museo Svizzero dei Trasporti con i suoi 24 allievi. La signora Huber accompagna la classe. Per il giro in battello un adulto paga il doppio di un bambino; un adulto però viaggia gratis. Al museo un bambino paga 9 Fr. e un adulto 15 Fr.; qui non ci sono ingressi gratuiti. La gita scolastica costa in tutto 545 Fr. Quanti franchi costa il giro in battello per un bambino?"
    ),
     ["11.50 Fr. pro Kind", "11.50 Fr. per child", "11.50 Fr. par enfant",
      "9·24+2·15=246; 545-246=299; 299:26=11.50", "11.50 Fr. für ein Kind"],
     ["11.50 Fr. pro Erwachsener", "11.50 Fr. pro Person", "11.50 Fr. per adult"]),
    (row(
        "Eine Käserei verkauft drei Sorten Käse. Zwei Stück Bergkäse zu je 400 g kosten zusammen "
        r"19.20 Fr. Ein Stück Tilsiter zu $\frac{3}{4}$ kg kostet 14.10 Fr. Ein Stück Sbrinz zu "
        "0.35 kg kostet 10.15 Fr. Um wie viele Franken ist ein Kilogramm der teuersten Sorte "
        "teurer als ein Kilogramm der billigsten Sorte?",
        "10.20", "10.20 Fr.", "Fr. 10.20", "10.20 CHF", "CHF 10.20", "10.20 Franken", "10.20",
        en="A cheese dairy sells three kinds of cheese. Two pieces of mountain cheese of 400 g each cost 19.20 CHF together. A piece of Tilsiter of $\\frac{3}{4}$ kg costs 14.10 CHF. A piece of Sbrinz of 0.35 kg costs 10.15 CHF. By how many francs is a kilogram of the most expensive kind more expensive than a kilogram of the cheapest kind?",
        fr="Une fromagerie vend trois sortes de fromage. Deux morceaux de fromage de montagne de 400 g chacun coûtent ensemble 19.20 Fr. Un morceau de Tilsit de $\\frac{3}{4}$ kg coûte 14.10 Fr. Un morceau de Sbrinz de 0.35 kg coûte 10.15 Fr. De combien de francs un kilogramme de la sorte la plus chère est-il plus cher qu'un kilogramme de la sorte la moins chère ?",
        it="Un caseificio vende tre tipi di formaggio. Due pezzi di formaggio di montagna da 400 g ciascuno costano insieme 19.20 Fr. Un pezzo di Tilsiter da $\\frac{3}{4}$ kg costa 14.10 Fr. Un pezzo di Sbrinz da 0.35 kg costa 10.15 Fr. Di quanti franchi un chilogrammo del tipo più caro costa più di un chilogrammo del tipo più economico?"
    ),
     ["10.20 Fr. pro kg", "10.20 Fr. pro Kilogramm", "10.20 Fr. per kg", "10.20 Fr. par kilogramme",
      "10.20 Fr./kg"],
     ["10.20 Fr. pro g", "10.20 Fr. pro Stück", "10.20 Fr. pro 100 g"]),
    (row(
        "Ein Kreissektor hat den Mittelpunktswinkel 90°. Welchen Bruchteil des ganzen Kreises "
        "bildet er? (Antwort als Dezimalzahl oder Bruch)",
        "0.25", "1/4", "90/360", "45/180", "30/120", "18/72", "15/60", "10/40", "9/36", "6/24", "5/20", "3/12", "2/8",
        en="A circular sector has a central angle of 90°. What fraction of the whole circle is it? (Answer as a decimal or a fraction)",
        fr="Un secteur circulaire a un angle au centre de 90°. Quelle fraction du cercle entier représente-t-il ? (Réponds par un nombre décimal ou une fraction)",
        it="Un settore circolare ha un angolo al centro di 90°. Che frazione del cerchio intero rappresenta? (Rispondi con un numero decimale o una frazione)"
    ),
     ["1/4 des Kreises", "1/4 of the circle", "1/4 des ganzen Kreises", "1/4 of the whole circle",
      "1/4 du cercle", "1/4 del cerchio", "ein Viertel des Kreises"],
     ["1/4 des Sektors", "1/4 des Winkels", "1/5 des Kreises", "1/4 of the sector"]),
    (row(
        "Luca weighs 48 kilograms. Sarah is 6 kilograms lighter than Luca.\n\nWie viele Kilogramm "
        "wiegt Sarah? Schreib die Zahl.",
        "42", "42 kg", "42kg", "42 kilograms", "42 kilos", "42 kilo", "forty-two", "forty two", "forty-two kilograms", "forty two kilograms", "42 Kilogramm", "zweiundvierzig",
        en="Luca weighs 48 kilograms. Sarah is 6 kilograms lighter than Luca.\n\nHow many kilograms does Sarah weigh? Write the number.",
        fr="Luca weighs 48 kilograms. Sarah is 6 kilograms lighter than Luca.\n\nCombien de kilogrammes pèse Sarah ? Écris le nombre.",
        it="Luca weighs 48 kilograms. Sarah is 6 kilograms lighter than Luca.\n\nQuanti chilogrammi pesa Sarah? Scrivi il numero."
    ),
     ["42 kg schwer", "42 kg heavy", "42 kgs", "42 kg", "42 kilograms heavy", "42 Kilogramm schwer"],
     ["42 kg leichter", "42 kg lighter", "42 kg heavier", "42 kg schwerer", "42 g schwer"]),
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
    "1+1=2; " * 60 + "21", "24+7=31; " * 12 + "31-10=20", "7 pro " * 40, "sin(" * 50 + "π", "9!" * 40, "… " * 80,
])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise, _good, _bad in CASES:
        assert not judge_challenge(answer, exercise)

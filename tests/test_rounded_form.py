"""Rounded results, steps with other signs and words of the prompt (#772, the twentieth sample).

The prompts and keys are those of the exercises the sample found.
"""

from __future__ import annotations

from typing import Any

import pytest

from stoa.services.answer_judging import judge_challenge
from test_written_form import row


CASES: list[tuple[dict[str, Any], list[str], list[str]]] = [
    (row(
        r"Wie gross ist $\sin^{2}\theta$, wenn $\cos \theta =0$ ist?",
        "1"
    ),
     ["sin²(θ)=1", "sin^2(θ)=1", "sin²θ=1"],
     ["cos²(θ)=1", "sin²(θ)=0", "tan²(θ)=1"]),
    (row(
        r"$a=(1, 2)$, $b=(2, -1)$. Wie gross ist $a\cdot b$?",
        "0"
    ),
     ["a.b=0", "a·b=0", "a . b = 0"],
     ["a.c=0", "a.b=1", "b.c=0"]),
    (row(
        r"$a=(1, 2, 2)$, $b=(2, -1, 3)$. Wie gross ist $a\cdot b$?",
        "6"
    ),
     ["a.b=6", "a·b=6", "a.b = 6"],
     ["a.c=6", "a.b=5"]),
    (row(
        "Eine Gerade hat den Richtungsvektor $d=(0, 3, 4)$, eine Ebene den Normalenvektor $n=(0, "
        r"0, 1)$. Berechne im Kopf $\sin \varphi$ für den Schnittwinkel $\varphi$ zwischen Gerade "
        "und Ebene.",
        "0.8", "4/5"
    ),
     ["sin φ=0.8", "sin(φ)=4/5", "sin φ = 4/5", "sinφ=0.8", "sin(φ) = 0.8", "0.8"],
     ["cos φ=0.8", "sin φ=0.6", "tan φ=0.8", "φ=0.8", "sin α=0.8"]),
    (row(
        "Wie gross ist der Betrag des Normalenvektors $(2, -1, 2)$ der Ebene $2x-y+2z+3=0$?",
        "3"
    ),
     ["|n|=3", "|v|=3", "|n| = √9 = 3", "3"],
     ["|n|=9", "n=3", "|n|=-3"]),
    (row(
        r"Wie lang ist die Hauptachse der Ellipse $\frac{x^{2}}{25}+\frac{y^{2}}{9}=1$?",
        "10", "2a=10"
    ),
     ["2a=2·5=10", "2a=10"],
     ["2a=2·5=12", "2b=2·5=10", "a=2·5=10", "2a=2·4=10", "3a=2·5=10"]),
    (row(
        r"Wie lang ist die Nebenachse der Ellipse $\frac{x^{2}}{25}+\frac{y^{2}}{9}=1$?",
        "6", "2b=6"
    ),
     ["6", "2b=6", "2b=2·3=6"],
     ["b=6", "a=6"]),
    (row(
        "Licht fällt schräg aus Luft in ein Medium. Der einfallende Strahl schliesst mit der "
        "Grenzfläche einen Winkel von 30° ein, der gebrochene Strahl mit dem Lot einen Winkel "
        r"von 30°. Wie gross ist die Brechzahl des Mediums? ($\sin 60^{\circ} = "
        r"\frac{\sqrt{3}}{2}$, auf zwei Dezimalen runden, nur den Zahlenwert eingeben)",
        "1.73"
    ) | {"subject_id": "physics"},
     ["n=sin60°/sin30°=1.73", "0.866:0.5=1.73", "n=1.732≈1.73", "sin60°/sin30°=1.73", "0.866/0.5=1.732≈1.73",
      "n = sin(60°)/sin(30°) ≈ 1.73", "√3=1.73", "√3≈1.73"],
     ["n=sin30°/sin60°=1.73", "n=1.72≈1.73", "1.74≈1.73", "1.732"]),
    (row(
        r"In einer Flüssigkeit mit der Brechzahl $\frac{5}{3}$ befindet sich 1.6 m unter der "
        "Oberfläche eine punktförmige Lichtquelle. Das Licht kann nur durch eine Kreisfläche der "
        r"Oberfläche austreten. Wie gross ist der Radius dieses Kreises in m? ($\sin 37^{\circ} = "
        r"0.6, \cos 37^{\circ} = 0.8$, nur den Zahlenwert eingeben)",
        "1.2", "1.2 m"
    ) | {"subject_id": "physics"},
     ["r=1.6·tan37°=1.2", "1.6·sin37°/cos37°=1.2", "r=1.6·tan(37°)=1.2 m", "1.6*tan37°=1.2"],
     ["r=1.6·cos37°=1.2", "1.6·tan53°=1.2", "r=1.6·tan37°=1.3"]),
    (row(
        "Ein Proton und ein Neutron verbinden sich zu einem Deuteron. Protonenmasse 1.0073 u, "
        "Neutronenmasse 1.0087 u, Deuteronmasse 2.0136 u, 1 u entspricht 931.5 MeV. Wie gross "
        "ist die Bindungsenergie des Deuterons in MeV? (auf zwei Dezimalstellen runden, nur Zahl "
        "eingeben)",
        "2.24", "2.24 MeV"
    ) | {"subject_id": "physics"},
     ["2.236≈2.24"],
     ["2.23≈2.24"]),
    (row(
        "Ein Messwerk mit $I_{g} = 1$ mA und $R_{g} = 100$ Ω wurde mit einem Vorwiderstand für "
        "den Messbereich 3 V umgebaut. Beim Vergleich mit einem Referenz-Voltmeter zeigt das "
        "umgebaute Gerät 2.4 V an, wenn das Referenz-Voltmeter 3.0 V anzeigt. Um wie viele "
        r"$\Omega$ muss der Vorwiderstand verkleinert werden, damit das Gerät richtig anzeigt? "
        "(nur Zahl)",
        "750", "750 Ω", "750 Ohm"
    ) | {"subject_id": "physics"},
     ["ΔR=750", "ΔR = 750 Ω", "R=750", "750 Ω"],
     ["ΔU=750", "ΔR=650", "ΔR=750 V"]),
    (row(
        "Der magnetische Fluss durch eine Spule mit 50 Windungen steigt in 0.2 s gleichmässig "
        "von 0.01 Wb auf 0.05 Wb. Wie gross ist die induzierte Spannung in V? (nur Zahl)",
        "10", "10 V"
    ) | {"subject_id": "physics"},
     ["U_i=10", "U_i=10 V", "Ui=10 V", "U_ind=10", "U=10 V"],
     ["I_i=10", "U_i=20", "U_i=10 A", "R_i=10"]),
    (row(
        "Ein 0.4 m langer Metallstab ist an einem Ende im Punkt $O$ befestigt und dreht sich "
        "gleichmässig mit der Winkelgeschwindigkeit 50 rad/s in einer Ebene senkrecht zum "
        "Magnetfeld, $B = 0.5$ T. Wie gross ist die induzierte Spannung zwischen den Stabenden "
        "in V? (nur Zahl)",
        "2", "2 V"
    ) | {"subject_id": "physics"},
     ["U_i=2 V", "U_i=2"],
     ["U_i=2 A", "R_i=2", "B_i=2"]),
    (row(
        r"Rechne: $25 \times 4 + 25 \times 6 = ?$",
        "250"
    ),
     ["25x4=100; 25x6=150; 100+150=250", "25·4=100; 25·6=150; 100+150=250",
      "25 × 4 = 100, 25 × 6 = 150, 100 + 150 = 250", "25x10=250",
      "25 x 4 = 100; 25 x 6 = 150; 100 + 150 = 250"],
     ["25x4=110; 25x6=150; 100+150=250", "25x4=100; 25x6=150; 100+150=260", "25x4=100; 25x6=150"]),
    (row(
        "Eine Schule hat 1987 Personen, eine andere 3046. Wie viele sind es zusammen ungefähr, "
        "auf Tausender gerundet?",
        "5000", "5000 Personen", "etwa 5000", "ungefähr 5000", "ca. 5000"
    ),
     ["1987+3046=5033≈5000", "5033≈5000"],
     ["4300≈5000", "5033"]),
    (row(
        "Runde 2.46 auf eine Nachkommastelle.",
        "2.5"
    ),
     ["2.46≈2.5"],
     ["2.51≈2.5"]),
    (row(
        "Schreibe 35% als Dezimalzahl.",
        "0.35", ".35"
    ),
     ["35% = 0.35", "35%=35/100=0.35", "35 % = 0.35"],
     ["35% = 3.5", "35%=35/100", "35%"]),
    (row(
        "Schreibe 8% als Dezimalzahl.",
        "0.08", ".08"
    ),
     ["8% = 0.08", "8% = 8/100 = 0.08", "8%=8:100=0.08"],
     ["8% = 0.8", "8%=8/10=0.08", "8%=8/100", "80%=0.08", "8%"]),
    (row(
        "$A$, $B$ und $C$ liegen auf einer Geraden, $AB = 10$ cm, $BC = 4$ cm. Wie viele cm ist "
        "$AC$ lang? Es gibt zwei Möglichkeiten: Gib beide Werte durch ein Semikolon getrennt an "
        "(z. B. 3; 5), Reihenfolge beliebig.",
        "14; 6", "14 cm; 6 cm"
    ) | {"answers_unordered": True},
     ["AC=14; AC=6", "AC=14 cm; AC=6 cm", "AC=14 oder AC=6", "AC=14; 6", "AC=14 oder 6", "AC=6; AC=14",
      "AC = 14 cm or AC = 6 cm", "AC=14 und AC=6"],
     ["BC=14; BC=6", "AC=14; AC=4", "AC=14; BC=6", "AB=14; AC=6", "AC=14; AC=14", "AB=14; AB=6",
      "AC=14 kg; AC=6 kg"]),
    (row(
        "Wie viele Variationen ohne Wiederholung gibt es, wenn man aus 5 verschiedenen Elementen "
        "3 auswählt und die Reihenfolge beachtet?",
        "60", "60 Möglichkeiten", "60 Variationen"
    ),
     ["5!/2!=60", "5P3=60"],
     ["5!/3!=60"]),
    (row(
        "Die Markierungslinie eines Schrägparkplatzes ist 5 m lang und bildet mit der Fahrbahn "
        "einen spitzen Winkel von 60°. Wie viele m tief reicht der Parkplatz etwa senkrecht zur "
        r"Fahrbahn? $\left(\sqrt{3}\approx 1.73\right)$ (Auf eine Dezimale runden)",
        "4.3", "4.3 m", "4.3 Meter",
        en="The marking line of an angled parking space is 5 m long and makes an acute angle of 60° with the roadway. About how many m deep is the space, measured perpendicular to the roadway? $\\left(\\sqrt{3}\\approx 1.73\\right)$ (Round to one decimal place)",
        fr="La ligne de marquage d'une place de parc en épi mesure 5 m et forme un angle aigu de 60° avec la chaussée. Quelle est environ la profondeur de la place, en m, perpendiculairement à la chaussée ? $\\left(\\sqrt{3}\\approx 1.73\\right)$ (Arrondis à une décimale)",
        it="La linea di un posto auto a spina di pesce è lunga 5 m e forma un angolo acuto di 60° con la carreggiata. Quanti m è profondo circa il posto, perpendicolarmente alla carreggiata? $\\left(\\sqrt{3}\\approx 1.73\\right)$ (Arrotonda a un decimale)"
    ),
     ["5·sin(60°)=4.3 m", "5·sin(60°)=4.3", "4.33≈4.3", "5·1.73:2=4.325≈4.3", "5·1.73/2=4.325≈4.3 m",
      "5*sin(60°) = 4.33 ≈ 4.3", "5·√3/2=4.3", "4.33 m ≈ 4.3 m", "5·sin 60° ≈ 4.3 m", "4.325≈4.3",
      "5 x 1.73 / 2 ≈ 4.3"],
     ["4.2≈4.3", "5·1.73/2=4.325≈4.4", "4.33≈4.4", "4.33", "4.33=4.3", "4.36≈4.3", "5·cos(60°)=4.3",
      "5·1.73/2=4.28≈4.3", "4.3≈4.33", "5·sin(60°)=4.3 cm"]),
    (row(
        "$a_{n}=3n-1$. Welches Glied der Folge hat den Wert 20? Gib die Nummer $n$ an.",
        "7", "n=7",
        en="$a_{n}=3n-1$. Which term of the sequence has the value 20? Give its position $n$.",
        fr="$a_{n}=3n-1$. Quel terme de la suite vaut 20 ? Donne son rang $n$.",
        it="$a_{n}=3n-1$. Quale termine della successione vale 20? Indica la posizione $n$."
    ),
     ["7. Glied", "7th term", "7e terme", "7° termine", "das 7. Glied", "the 7th term", "le 7e terme",
      "il 7° termine", "Glied 7", "siebtes Glied", "n=7", "7ème terme", "7º termine", "7.", "seventh term"],
     ["6. Glied", "6th term", "20. Glied", "7. Spalte", "7°", "a=7"]),
    (row(
        "Eine Person hat die Grippe. Nach zwei Ansteckungsrunden haben insgesamt 121 Personen "
        "die Grippe (die erste Person mitgezählt). Wie viele Personen steckt eine erkrankte "
        "Person pro Runde durchschnittlich an?",
        "10", "10 Personen",
        en="One person has the flu. After two rounds of infection, 121 people have the flu in total (including the first person). On average, how many people does one person infect in each round?",
        fr="Une personne a la grippe. Après deux vagues de contagion, 121 personnes ont la grippe au total (la première comprise). En moyenne, combien de personnes une personne malade contamine-t-elle à chaque vague ?",
        it="Una persona ha l'influenza. Dopo due cicli di contagio, in totale 121 persone hanno l'influenza (compresa la prima). In media, quante persone contagia ogni malato a ogni ciclo?"
    ),
     ["10 Personen pro Runde", "10 pro Runde", "10 Personen in jeder Runde", "10 people per round",
      "10 people in each round", "10 personnes à chaque vague", "10 persone a ogni ciclo",
      "10 personnes par vague"],
     ["10 Personen pro Tag", "11 Personen pro Runde", "10 Runden pro Person"]),
    (row(
        "Ein Artikel kostet ursprünglich 50 Fr. Sein Preis wird zweimal nacheinander um den "
        "gleichen Prozentsatz gesenkt und beträgt jetzt 40.50 Fr. Um wie viel Prozent wurde er "
        "jedes Mal gesenkt? (Gib die Prozentzahl ohne Prozentzeichen an, z. B. 15 für 15 %.)",
        "10", "10%", "10 %",
        en="An item originally costs 50 CHF. Its price is cut twice in a row by the same percentage and is now 40.50 CHF. By what percentage was it cut each time? (Give the percentage as a number, e.g. 15 for 15%.)",
        fr="Un article coûte au départ 50 fr. Son prix baisse deux fois de suite du même pourcentage et il coûte maintenant 40.50 fr. De quel pourcentage a-t-il baissé à chaque fois ? (Donne le pourcentage sous forme de nombre, par ex. 15 pour 15 %.)",
        it="Un articolo costa inizialmente 50 fr. Il prezzo viene ridotto due volte di seguito della stessa percentuale e ora costa 40.50 fr. Di quale percentuale è stato ridotto ogni volta? (Dai la percentuale come numero, ad es. 15 per 15%.)"
    ),
     ["10% jedes Mal", "10 % jedes Mal", "10% each time", "10% à chaque fois", "10% ogni volta",
      "10 jedes Mal"],
     ["10 Fr. jedes Mal", "20% jedes Mal", "10% pro Tag"]),
    (row(
        "Es sind 52 Blätter Papier da, 18 werden gebraucht. Wie viele Blätter bleiben übrig?",
        "34", "34 Blätter",
        en="There are 52 sheets of paper, and 18 are used. How many sheets are left?",
        fr="Il y a 52 feuilles de papier, on en utilise 18. Combien de feuilles reste-t-il ?",
        it="Ci sono 52 fogli di carta, se ne usano 18. Quanti fogli restano?"
    ),
     ["34 Blätter Papier", "34 Blätter", "34 sheets of paper", "34 feuilles de papier", "34 fogli di carta"],
     ["34 Bücher", "34 Blätter Karton", "34 Bücher Papier", "33 Blätter Papier", "34 Papier",
      "34 sheets of card"]),
    (row(
        "Von 500 Schülerinnen und Schülern werden 50 ausgewählt und ihre Körpergrösse gemessen. "
        "Wie gross ist der Stichprobenumfang?",
        "50",
        en="50 of 500 students are chosen and their heights measured. What is the sample size?",
        fr="Sur 500 élèves, on en choisit 50 pour mesurer leur taille. Quelle est la taille de l'échantillon ?",
        it="Su 500 allievi se ne scelgono 50 per misurarne l'altezza. Qual è la numerosità del campione?"
    ),
     ["50 Schüler", "50 Schülerinnen und Schüler", "50 élèves", "50 students", "50 allievi", "50 Schülerinnen"],
     ["50 Lehrer", "500 Schüler", "50 ausgewählt", "50 cm", "50 Schulen", "50 Jahre", "50%"]),
    (row(
        "Es gilt $a>b$. Vergleiche $a+4$ mit $b+4$: Ist $a+4$ grösser, antworte 1, kleiner $-1$, "
        "gleich 0.",
        "1",
        en="Given $a>b$, compare $a+4$ with $b+4$: answer 1 if $a+4$ is larger, $-1$ if smaller, 0 if equal.",
        fr="On a $a>b$. Compare $a+4$ et $b+4$ : si $a+4$ est plus grand, réponds 1, plus petit $-1$, égal 0.",
        it="Vale $a>b$. Confronta $a+4$ con $b+4$: se $a+4$ è maggiore rispondi 1, minore $-1$, uguale 0."
    ),
     ["1", "larger: 1", "maggiore: 1", "grösser: 1"],
     ["smaller: 1", "-1", "larger: -1"]),
    (row(
        "Es gilt $a>b$. Vergleiche $-2a$ mit $-2b$: Ist $-2a$ grösser, antworte 1, kleiner $-1$.",
        "-1",
        en="Given $a>b$, compare $-2a$ with $-2b$: answer 1 if $-2a$ is larger, $-1$ if smaller.",
        fr="On a $a>b$. Compare $-2a$ et $-2b$ : si $-2a$ est plus grand, réponds 1, plus petit $-1$.",
        it="Vale $a>b$. Confronta $-2a$ con $-2b$: se $-2a$ è maggiore rispondi 1, minore $-1$."
    ),
     ["-1", "smaller: -1", "kleiner: -1", "plus petit: -1", "minore: -1"],
     ["larger: -1", "plus grand: -1", "maggiore: -1", "grösser: -1", "larger: 1", "1", "smaller: 1"]),
    (row(
        "Wie viele Variationen ohne Wiederholung gibt es, wenn man aus 6 verschiedenen Elementen "
        "2 auswählt und die Reihenfolge beachtet?",
        "30", "30 Möglichkeiten", "30 Variationen",
        en="How many variations without repetition are there when you choose 2 out of 6 different elements and the order matters?",
        fr="Combien y a-t-il d'arrangements sans répétition si l'on choisit 2 éléments parmi 6 éléments différents en tenant compte de l'ordre ?",
        it="Quante disposizioni senza ripetizione ci sono se si scelgono 2 elementi tra 6 elementi diversi tenendo conto dell'ordine?"
    ),
     ["6!/4!=30", "6P2=30", "6·5=30", "6!/(6-2)!=30", "30 Variationen", "6 P 2 = 30"],
     ["6!/3!=30", "5P2=30", "6P3=120", "6P2=36", "6P2"]),
    (row(
        "Eine Holzlatte ist in vier Farben gestrichen. Ein Drittel der Latte ist weiss. 32.4 cm "
        r"sind grün. Das braune Stück ist $\frac{4}{9}$ so lang wie das grüne. Das schwarze Stück "
        r"ist $\frac{5}{6}$ so lang wie das grüne und das braune zusammen. Wie viele cm ist die "
        "ganze Latte lang?",
        "128.7", "128.7 cm", "128 7/10", "1287/10", "128 7/10 cm", "1287/10 cm",
        en="A wooden slat is painted in four colours. One third of the slat is white. 32.4 cm are green. The brown piece is $\\frac{4}{9}$ as long as the green one. The black piece is $\\frac{5}{6}$ as long as the green and brown pieces together. How many cm long is the whole slat?",
        fr="Une latte en bois est peinte de quatre couleurs. Un tiers de la latte est blanc. 32.4 cm sont verts. La partie brune mesure les $\\frac{4}{9}$ de la partie verte. La partie noire mesure les $\\frac{5}{6}$ des parties verte et brune ensemble. Combien de cm mesure la latte entière ?",
        it="Un listello di legno è dipinto in quattro colori. Un terzo del listello è bianco. 32.4 cm sono verdi. Il pezzo marrone è lungo $\\frac{4}{9}$ di quello verde. Il pezzo nero è lungo $\\frac{5}{6}$ del pezzo verde e di quello marrone insieme. Quanti cm è lungo l'intero listello?"
    ),
     ["85.8/2=42.9; 42.9*3=128.7", "85.8÷2=42.9; 42.9x3=128.7", "85.8/2=42.9 cm; 42.9*3=128.7 cm",
      "85.8:2=42.9; 42.9·3=128.7"],
     ["85.8/2=42.8; 42.9*3=128.7", "85.8/3=28.6; 28.6*3=85.8", "85.8/2=42.9 kg; 42.9*3=128.7 kg"]),
    (row(
        "Eine Runde auf der Laufbahn ist 400 m lang. Wie viele Runden muss Mia laufen, um genau "
        "2 km zu schaffen?",
        "5", "5 Runden",
        en="One lap of the track is 400 m. How many laps must Mia run to cover exactly 2 km?",
        fr="Un tour de piste mesure 400 m. Combien de tours Mia doit-elle courir pour faire exactement 2 km ?",
        it="Un giro di pista misura 400 m. Quanti giri deve correre Mia per fare esattamente 2 km?"
    ),
     ["5", "5 Runden"],
     ["4.8≈5", "5.2≈5"]),
    (row(
        "Auf Karopapier gibt das Zahlenpaar (Spalte, Zeile) die Lage eines Punkts an. Punkt $A$ "
        "hat das Zahlenpaar (6, 2). In welcher Spalte liegt Punkt $A$?",
        "6", "Spalte 6",
        en="On squared paper, the number pair (column, row) gives the position of a point. Point $A$ has the number pair (6, 2). Which column is point $A$ in?",
        fr="Sur du papier quadrillé, le couple (colonne ; ligne) indique la position d'un point. Le point $A$ a le couple (6 ; 2). Dans quelle colonne se trouve le point $A$ ?",
        it="Sulla carta quadrettata, la coppia (colonna; riga) indica la posizione di un punto. Il punto $A$ ha la coppia (6; 2). In quale colonna si trova il punto $A$?"
    ),
     ["6", "6. Spalte"],
     ["6°"]),
    (row(
        "In einer Werkstatt stellen 28 Personen Schrauben und Muttern her. Jede Person schafft "
        "pro Tag 12 Schrauben oder 18 Muttern. Zu 1 Schraube gehören 2 Muttern. Wie viele "
        "Personen müssen Schrauben herstellen, damit Schrauben und Muttern jeden Tag genau "
        "zusammenpassen?",
        "12", "12 Personen", "x=12",
        en="In a workshop, 28 workers make bolts and nuts. Each worker can make 12 bolts or 18 nuts per day. Each bolt needs 2 nuts. How many workers should make bolts so that the bolts and nuts made each day match exactly?",
        fr="Dans un atelier, 28 personnes fabriquent des vis et des écrous. Chacune peut faire 12 vis ou 18 écrous par jour. Il faut 2 écrous pour 1 vis. Combien de personnes doivent fabriquer des vis pour que vis et écrous correspondent exactement chaque jour ?",
        it="In un'officina 28 persone producono viti e dadi. Ogni persona produce al giorno 12 viti oppure 18 dadi. A 1 vite servono 2 dadi. Quante persone devono produrre viti affinché ogni giorno viti e dadi corrispondano esattamente?"
    ),
     ["12", "12 Personen"],
     ["12 Personen Schrauben"]),
    (row(
        "Zement und Sand werden im Verhältnis 1:4 gemischt. Für eine Mischung werden insgesamt "
        "30 kg benötigt. Wie viel kg Zement werden gebraucht?",
        "6", "6 kg",
        en="Cement and sand are mixed in the ratio 1 : 4. A total of 30 kg of mix is needed. How many kg of cement are needed?",
        fr="On mélange du ciment et du sable dans le rapport 1 : 4. Il faut 30 kg de mélange en tout. Combien de kg de ciment faut-il ?",
        it="Cemento e sabbia vengono mescolati nel rapporto 1 : 4. Servono in tutto 30 kg di miscela. Quanti kg di cemento servono?"
    ),
     ["6 kg"],
     ["6 kg de mélange", "6 kg Sand"]),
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
    "√(" * 60 + "3" + ")" * 60 + "≈4.3", "1x1=1; " * 60 + "7", "9" * 400 + "≈4.3", "5!" * 80 + "=30", "4.3=" * 20 + "5",
])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise, _good, _bad in CASES:
        assert not judge_challenge(answer, exercise)

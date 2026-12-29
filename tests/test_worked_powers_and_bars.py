"""Working with powers, roots, bars and angles, and the names and words an answer brings along
(stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-h206-q3': {'prompt': 'Jeden Monat sparst du 10 Fr. mehr als im Vormonat, im 1. Monat 100 '
                            'Fr. Wie viele Franken sparst du im 4. Monat?',
                  'correct_answer': '130',
                  'accepted_answers': ['130 Fr', 'Fr. 130', '130 Franken', '130 CHF', 'CHF 130'],
                  'explanation': '$a_{4}=100+3\\times 10=130$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Each month you save 10 CHF more than the '
                                                    'month before, and 100 CHF in the 1st month. '
                                                    'How many francs do you save in the 4th month?',
                                          'accepted_answers': ['130 francs']},
                                   'fr': {'prompt': 'Chaque mois, tu épargnes 10 Fr. de plus que '
                                                    'le mois précédent, et 100 Fr. le 1er mois. '
                                                    'Combien de francs épargnes-tu le 4e mois\xa0?',
                                          'accepted_answers': ['130 francs']},
                                   'it': {'prompt': 'Ogni mese risparmi 10 Fr. in più del mese '
                                                    'precedente, e 100 Fr. il 1° mese. Quanti '
                                                    'franchi risparmi il 4° mese?',
                                          'accepted_answers': ['130 franchi']}}},
 'kb-m-h206-q1': {'prompt': 'Ein Theater hat in der 1. Reihe 20 Plätze, jede weitere Reihe hat 2 '
                            'Plätze mehr. Wie viele Plätze hat die 6. Reihe?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 Plätze'],
                  'explanation': 'Das ist eine arithmetische Folge mit $a_{1}=20$, $d=2$; '
                                 '$a_{6}=30$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A theatre has 20 seats in row 1, and each row '
                                                    'after that has 2 more. How many seats are in '
                                                    'row 6?',
                                          'accepted_answers': ['30 seats']},
                                   'fr': {'prompt': 'Un théâtre a 20 places au 1er rang, et chaque '
                                                    'rang suivant en a 2 de plus. Combien de '
                                                    'places le 6e rang compte-t-il\xa0?',
                                          'accepted_answers': ['30 places']},
                                   'it': {'prompt': 'Un teatro ha 20 posti nella 1a fila e ogni '
                                                    'fila successiva ne ha 2 in più. Quanti posti '
                                                    'ha la 6a fila?',
                                          'accepted_answers': ['30 posti']}}},
 'kb-m-271-q5': {'prompt': 'In $\\triangle ABC$ liegt $D$ auf $AB$, $\\angle ACD=\\angle B$, '
                           '$AD=4$, $AB=9$. Berechne $AC$.',
                 'correct_answer': '6',
                 'accepted_answers': ['AC=6'],
                 'explanation': '$\\triangle ACD$ und $\\triangle ABC$ haben den Winkel $\\angle '
                                'A$ gemeinsam, und $\\angle ACD=\\angle B$, also $\\triangle ACD$ '
                                '~ $\\triangle ABC$. Daraus folgt $\\frac{AC}{AB}=\\frac{AD}{AC}$, '
                                '$AC^{2}=AD\\cdot AB=36$, $AC=6$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In $\\triangle ABC$, $D$ is a point on $AB$, '
                                                   '$\\angle ACD=\\angle B$, $AD=4$, $AB=9$. Find '
                                                   '$AC$.'},
                                  'fr': {'prompt': 'Dans $\\triangle ABC$, $D$ est un point de '
                                                   '$AB$, $\\angle ACD=\\angle B$, $AD=4$, $AB=9$. '
                                                   'Calcule $AC$.'},
                                  'it': {'prompt': 'In $\\triangle ABC$, $D$ è un punto di $AB$, '
                                                   '$\\angle ACD=\\angle B$, $AD=4$, $AB=9$. '
                                                   'Calcola $AC$.'}}},
 'kb-p-h038-q4': {'prompt': 'Auf einer horizontalen Drehscheibe liegt ein Klotz im Abstand 0.5 m '
                            'von der Drehachse. Die Reibungszahl zwischen Klotz und Scheibe '
                            'beträgt 0.2, die maximale Haftreibung ist gleich der Gleitreibung, $g '
                            '= 10$ m/s². Ab welcher Winkelgeschwindigkeit in rad/s beginnt der '
                            'Klotz zu rutschen? (Nur den Zahlenwert eingeben)',
                  'correct_answer': '2',
                  'accepted_answers': ['2 rad/s', '2 1/s', '2 s^-1', '2 s⁻¹'],
                  'explanation': 'Im Grenzfall liefert die maximale Haftreibung die '
                                 'Zentripetalkraft: $\\mu mg = m\\omega^{2}r$, also $\\omega = '
                                 '\\sqrt{\\frac{\\mu g}{r}} = \\sqrt{\\frac{0.2 \\times 10}{0.5}} '
                                 '= 2$ rad/s. Das hängt nicht von der Masse ab: Klötze '
                                 'verschiedener Masse an derselben Stelle beginnen gleichzeitig zu '
                                 'rutschen.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A block lies on a horizontal turntable 0.5 m '
                                                    'from the axis. The coefficient of friction '
                                                    'between block and turntable is 0.2, the '
                                                    'maximum static friction equals the kinetic '
                                                    'friction, and $g = 10$ m/s². Above what '
                                                    'angular velocity in rad/s does the block '
                                                    'start to slide? (Enter the number only)'},
                                   'fr': {'prompt': 'Un bloc est posé sur un plateau tournant '
                                                    "horizontal, à 0.5 m de l'axe. Le coefficient "
                                                    'de frottement entre le bloc et le plateau '
                                                    'vaut 0.2, le frottement statique maximal est '
                                                    'égal au frottement de glissement et $g = 10$ '
                                                    'm/s². Au-delà de quelle vitesse angulaire en '
                                                    'rad/s le bloc commence-t-il à glisser\xa0? '
                                                    '(Indique seulement la valeur numérique)'},
                                   'it': {'prompt': 'Un blocchetto è appoggiato su un piatto '
                                                    "girevole orizzontale a 0.5 m dall'asse. Il "
                                                    "coefficiente d'attrito tra blocchetto e "
                                                    "piatto è 0.2, l'attrito statico massimo è "
                                                    "uguale all'attrito dinamico e $g = 10$ m/s². "
                                                    'Oltre quale velocità angolare in rad/s il '
                                                    'blocchetto comincia a scivolare? (Inserisci '
                                                    'solo il valore numerico)'}}},
 'kb-m-h085-q2': {'prompt': 'Die Vektoren $e_{1}=(1, 0)$ und $e_{2}=(0, 1)$ bilden eine Basis. Der '
                            'Vektor (3, 5) wird als $\\lambda e_{1}+\\mu e_{2}$ geschrieben. Wie '
                            'gross ist $\\lambda$?',
                  'correct_answer': '3',
                  'accepted_answers': ['λ=3'],
                  'explanation': '$\\lambda (1, 0)+\\mu (0, 1)=(\\lambda , \\mu )=(3, 5)$, also '
                                 '$\\lambda =3$ (und $\\mu =5$). In dieser Basis sind die '
                                 'Koeffizienten genau die Koordinaten.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The vectors $e_{1}=(1, 0)$ and $e_{2}=(0, 1)$ '
                                                    'form a basis. The vector (3, 5) is written as '
                                                    '$\\lambda e_{1}+\\mu e_{2}$. What is '
                                                    '$\\lambda$?'},
                                   'fr': {'prompt': 'Les vecteurs $e_{1}=(1 ; 0)$ et $e_{2}=(0 ; '
                                                    '1)$ forment une base. Le vecteur (3\xa0; 5) '
                                                    "s'écrit $\\lambda e_{1}+\\mu e_{2}$. Que vaut "
                                                    '$\\lambda$\xa0?'},
                                   'it': {'prompt': 'I vettori $e_{1}=(1; 0)$ ed $e_{2}=(0; 1)$ '
                                                    'formano una base. Il vettore (3; 5) si scrive '
                                                    'come $\\lambda e_{1}+\\mu e_{2}$. Quanto vale '
                                                    '$\\lambda$?'}}},
 'kb-m-h007-q4': {'prompt': 'Eine Menge hat genau 31 echte Teilmengen. Wie viele Elemente hat sie?',
                  'correct_answer': '5',
                  'accepted_answers': ['5 Elemente', 'n=5'],
                  'explanation': 'Eine Menge mit $n$ Elementen hat $2^{n} - 1$ echte Teilmengen. '
                                 'Aus $2^{n} - 1 = 31$ folgt $2^{n} = 32$, also $n = 5$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A set has exactly 31 proper subsets. How many '
                                                    'elements does it have?',
                                          'accepted_answers': ['5 elements']},
                                   'fr': {'prompt': 'Un ensemble a exactement 31 sous-ensembles '
                                                    "stricts. Combien d'éléments a-t-il\xa0?",
                                          'accepted_answers': ['5 éléments']},
                                   'it': {'prompt': 'Un insieme ha esattamente 31 sottoinsiemi '
                                                    'propri. Quanti elementi ha?',
                                          'accepted_answers': ['5 elementi']}}},
 'kb-m-164-q2': {'prompt': 'Berechne $5^{0} + 2^{-2}$ und gib das Ergebnis als vollständig '
                           'gekürzten Bruch an.',
                 'correct_answer': '5/4',
                 'explanation': '$5^{0}=1$, $2^{-2}=\\frac{1}{4}$, Summe $\\frac{5}{4}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $5^{0} + 2^{-2}$ and write the '
                                                   'result as a fraction in lowest terms.'},
                                  'fr': {'prompt': 'Calcule $5^{0} + 2^{-2}$ et écris le résultat '
                                                   'sous forme de fraction irréductible.'},
                                  'it': {'prompt': 'Calcola $5^{0} + 2^{-2}$ e scrivi il risultato '
                                                   'come frazione ridotta ai minimi termini.'}}},
 'kb-m-h160-q1': {'prompt': 'Die Ebene $E_{1}$ hat den Normalenvektor $n_{1}=(1, 0, 1)$, die Ebene '
                            '$E_{2}$ den Normalenvektor $n_{2}=(1, 2, -1)$. Wie gross ist der '
                            'Schnittwinkel der beiden Ebenen in Grad?',
                  'correct_answer': '90',
                  'accepted_answers': ['90°', '90 Grad'],
                  'explanation': '$n_{1}\\cdot n_{2} = 1+0-1 = 0$. Die Normalenvektoren stehen '
                                 'senkrecht aufeinander, also auch die Ebenen: Der Schnittwinkel '
                                 'ist 90°.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Plane $E_{1}$ has normal vector $n_{1}=(1, 0, '
                                                    '1)$, plane $E_{2}$ has normal vector '
                                                    '$n_{2}=(1, 2, -1)$. What is the angle between '
                                                    'the two planes in degrees?',
                                          'accepted_answers': ['90°', '90 degrees']},
                                   'fr': {'prompt': 'Le plan $E_{1}$ a pour vecteur normal '
                                                    '$n_{1}=(1 ; 0 ; 1)$, le plan $E_{2}$ a pour '
                                                    'vecteur normal $n_{2}=(1 ; 2 ; -1)$. Quel est '
                                                    "l'angle entre les deux plans, en degrés\xa0?",
                                          'accepted_answers': ['90°', '90 degrés']},
                                   'it': {'prompt': 'Il piano $E_{1}$ ha vettore normale '
                                                    '$n_{1}=(1; 0; 1)$, il piano $E_{2}$ ha '
                                                    'vettore normale $n_{2}=(1; 2; -1)$. Quanto '
                                                    "misura l'angolo tra i due piani, in gradi?",
                                          'accepted_answers': ['90°', '90 gradi']}}},
 'kb-m-h271-q3': {'prompt': 'Der Vorhersagewert ist 10, der spätere Messwert 8. Wie gross ist der '
                            'absolute Fehler?',
                  'correct_answer': '2',
                  'explanation': '$|10-8|=2$. Bei grossen Fehlern sollte man das Modell nochmals '
                                 'überprüfen.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The predicted value is 10 and the later '
                                                    'measured value is 8. What is the absolute '
                                                    'error?'},
                                   'fr': {'prompt': 'La valeur prédite est 10, la valeur mesurée '
                                                    "ensuite est 8. Que vaut l'erreur absolue\xa0"
                                                    '?'},
                                   'it': {'prompt': 'Il valore previsto è 10, il valore misurato '
                                                    "in seguito è 8. Quanto vale l'errore "
                                                    'assoluto?'}}},
 'kb-m-084-q1': {'prompt': '$A(1, 2)$, $B(1, 6)$. Wie lang ist $AB$?',
                 'correct_answer': '4',
                 'explanation': '$A$ und $B$ haben dieselbe $x$-Koordinate, also ist $AB$ parallel '
                                'zur $y$-Achse: $AB=|6-2|=4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$A(1, 2)$, $B(1, 6)$. Find the length of '
                                                   '$AB$.'},
                                  'fr': {'prompt': '$A(1\xa0; 2)$, $B(1\xa0; 6)$. Calcule la '
                                                   'longueur de $AB$.'},
                                  'it': {'prompt': '$A(1; 2)$, $B(1; 6)$. Calcola la lunghezza di '
                                                   '$AB$.'}}},
 'kb-m-084-q2': {'prompt': '$A(-3, 2)$, $B(4, 2)$. Wie lang ist $AB$?',
                 'correct_answer': '7',
                 'explanation': '$A$ und $B$ haben dieselbe $y$-Koordinate, also ist $AB$ parallel '
                                'zur $x$-Achse: $AB=|4-(-3)|=7$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$A(-3, 2)$, $B(4, 2)$. Find the length of '
                                                   '$AB$.'},
                                  'fr': {'prompt': '$A(-3\xa0; 2)$, $B(4\xa0; 2)$. Calcule la '
                                                   'longueur de $AB$.'},
                                  'it': {'prompt': '$A(-3; 2)$, $B(4; 2)$. Calcola la lunghezza di '
                                                   '$AB$.'}}},
 'kb-m-h093-q1': {'prompt': 'Ein Dreieck hat zwei Seiten der Länge 5 und 8, die einen Winkel von '
                            '60° einschliessen. Wie lang ist die dritte Seite?',
                  'correct_answer': '7',
                  'explanation': 'Kosinussatz: $c^{2} = 5^{2} + 8^{2} - 2\\cdot 5\\cdot '
                                 '8\\cdot\\cos 60^{\\circ} = 25 + 64 - 40 = 49$, also ist die '
                                 'dritte Seite $c = \\sqrt{49} = 7$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A triangle has two sides of lengths 5 and 8 '
                                                    'with an angle of 60° between them. How long '
                                                    'is the third side?'},
                                   'fr': {'prompt': 'Un triangle a deux côtés de longueurs 5 et 8 '
                                                    'qui forment un angle de 60°. Quelle est la '
                                                    'longueur du troisième côté\xa0?'},
                                   'it': {'prompt': 'Un triangolo ha due lati di lunghezza 5 e 8 '
                                                    'che formano un angolo di 60°. Quanto è lungo '
                                                    'il terzo lato?'}}},
 'kb-m-h216-q4': {'prompt': '$f(x)=x^{2}$. Wie gross ist die mittlere Änderungsrate von $f$ '
                            'zwischen $x=1$ und $x=1+h$ für $h=1$?',
                  'correct_answer': '3',
                  'explanation': '$\\frac{f(2)-f(1)}{1}=\\frac{4-1}{1}=3$. Wird $h$ kleiner, '
                                 "nähert sich das Ergebnis der Ableitung $f'(1)=2$.",
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{2}$. What is the average rate of '
                                                    'change of $f$ between $x=1$ and $x=1+h$ for '
                                                    '$h=1$?'},
                                   'fr': {'prompt': '$f(x)=x^{2}$. Quel est le taux de variation '
                                                    'moyen de $f$ entre $x=1$ et $x=1+h$ pour '
                                                    '$h=1$\xa0?'},
                                   'it': {'prompt': '$f(x)=x^{2}$. Qual è il tasso di variazione '
                                                    'medio di $f$ tra $x=1$ e $x=1+h$ per '
                                                    '$h=1$?'}}},
 'kb-m-h215-q1': {'prompt': '$f(x)=x^{2}$. Wie gross ist die mittlere Änderungsrate von $x=1$ bis '
                            '$x=3$?',
                  'correct_answer': '4',
                  'explanation': '$\\frac{9-1}{3-1}=4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{2}$. What is the average rate of '
                                                    'change from $x=1$ to $x=3$?'},
                                   'fr': {'prompt': '$f(x)=x^{2}$. Quel est le taux de variation '
                                                    'moyen de $x=1$ à $x=3$\xa0?'},
                                   'it': {'prompt': '$f(x)=x^{2}$. Qual è il tasso di variazione '
                                                    'medio da $x=1$ a $x=3$?'}}},
 'kb-p-h167-q3': {'prompt': 'Nach der Balmer-Formel $\\frac{1}{\\lambda} = '
                            'R\\left(\\frac{1}{2^{2}} - \\frac{1}{n^{2}}\\right)$: Wie gross ist '
                            'das Verhältnis $\\frac{\\lambda_{3}}{\\lambda_{4}}$ der Wellenlänge '
                            '$\\lambda_{3}$ der Linie zu $n = 3$ und der Wellenlänge '
                            '$\\lambda_{4}$ der Linie zu $n = 4$? (nur Zahl)',
                  'correct_answer': '1.35',
                  'accepted_answers': ['27/20'],
                  'explanation': '$\\frac{1}{\\lambda_{3}} = R\\left(\\frac{1}{4} - '
                                 '\\frac{1}{9}\\right) = \\frac{5R}{36}$, $\\frac{1}{\\lambda_{4}} '
                                 '= R\\left(\\frac{1}{4} - \\frac{1}{16}\\right) = '
                                 '\\frac{3R}{16}$, also $\\frac{\\lambda_{3}}{\\lambda_{4}} = '
                                 '\\frac{\\frac{3}{16}}{\\frac{5}{36}} = \\frac{27}{20} = 1.35$. '
                                 'Die Wellenlänge ist umgekehrt proportional zum Klammerausdruck '
                                 '$\\left(\\frac{1}{2^{2}} - \\frac{1}{n^{2}}\\right)$; das '
                                 'Verhältnis nicht umgekehrt als 0.74 angeben.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Using the Balmer formula $\\frac{1}{\\lambda} '
                                                    '= R\\left(\\frac{1}{2^{2}} - '
                                                    '\\frac{1}{n^{2}}\\right)$, what is the ratio '
                                                    '$\\frac{\\lambda_{3}}{\\lambda_{4}}$ of the '
                                                    'wavelength $\\lambda_{3}$ of the line for $n '
                                                    '= 3$ to the wavelength $\\lambda_{4}$ of the '
                                                    'line for $n = 4$? (number only)'},
                                   'fr': {'prompt': "D'après la formule de Balmer "
                                                    '$\\frac{1}{\\lambda} = '
                                                    'R\\left(\\frac{1}{2^{2}} - '
                                                    '\\frac{1}{n^{2}}\\right)$, quel est le '
                                                    'rapport $\\frac{\\lambda_{3}}{\\lambda_{4}}$ '
                                                    "entre la longueur d'onde $\\lambda_{3}$ de la "
                                                    "raie pour $n = 3$ et la longueur d'onde "
                                                    '$\\lambda_{4}$ de la raie pour $n = 4$\xa0? '
                                                    '(nombre seulement)'},
                                   'it': {'prompt': 'Secondo la formula di Balmer '
                                                    '$\\frac{1}{\\lambda} = '
                                                    'R\\left(\\frac{1}{2^{2}} - '
                                                    '\\frac{1}{n^{2}}\\right)$, qual è il rapporto '
                                                    '$\\frac{\\lambda_{3}}{\\lambda_{4}}$ tra la '
                                                    "lunghezza d'onda $\\lambda_{3}$ della riga "
                                                    "per $n = 3$ e la lunghezza d'onda "
                                                    '$\\lambda_{4}$ della riga per $n = 4$? (solo '
                                                    'il numero)'}}},
 'kb-p-h077-q2': {'prompt': 'Ein Haushalt betreibt gleichzeitig eine Klimaanlage mit 1.3 kW, einen '
                            'Wasserkocher mit 0.8 kW und einen Fernseher mit 0.2 kW. Die '
                            'Netzspannung ist 230 V. Wie gross ist die Stromstärke in der '
                            'Zuleitung in A? (nur Zahl)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 A'],
                  'explanation': 'Gesamtleistung $P = 1300 + 800 + 200 = 2300$ W, $I = '
                                 '\\frac{P}{U} = \\frac{2300}{230} = 10$ A. Die Geräte sind '
                                 'parallel geschaltet, die Gesamtleistung ist die Summe der '
                                 'Einzelleistungen.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A household uses a 1.3 kW air conditioner, a '
                                                    '0.8 kW electric kettle and a 0.2 kW TV at the '
                                                    'same time. The mains voltage is 230 V. What '
                                                    'is the current in the main line in A? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Un ménage utilise en même temps un '
                                                    'climatiseur de 1.3 kW, une bouilloire '
                                                    'électrique de 0.8 kW et un téléviseur de 0.2 '
                                                    'kW. La tension du réseau est de 230 V. Quelle '
                                                    "est l'intensité du courant dans la ligne "
                                                    'principale en A\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Una famiglia usa contemporaneamente un '
                                                    'condizionatore da 1.3 kW, un bollitore '
                                                    'elettrico da 0.8 kW e un televisore da 0.2 '
                                                    'kW. La tensione di rete è 230 V. Qual è '
                                                    "l'intensità di corrente nella linea "
                                                    'principale in A? (solo il numero)'}}},
 'kb-m-h152-q3': {'prompt': 'Wie gross ist die $y$-Koordinate des Vektors $a=(3, -2, 1)$?',
                  'correct_answer': '-2',
                  'explanation': 'Die zweite Komponente ist die $y$-Koordinate: $-2$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $y$-coordinate of the vector '
                                                    '$a=(3, -2, 1)$?'},
                                   'fr': {'prompt': "Quelle est l'ordonnée du vecteur $a=(3 ; -2 ; "
                                                    '1)$\xa0?'},
                                   'it': {'prompt': 'Qual è la coordinata $y$ del vettore $a=(3; '
                                                    '-2; 1)$?'}}},
 'kb-p-h066-q2': {'prompt': 'Ein geladenes Teilchen (Gewichtskraft vernachlässigt) tritt mit '
                            '$v_{0} = 2\\times 10^{6}$ m/s senkrecht zur Feldrichtung in ein '
                            'homogenes Feld der Länge $L = 0.1$ m ein; seine Beschleunigung im '
                            'Feld beträgt $4\\times 10^{12}$ m/s². Um wie viele mm ist es beim '
                            'Austritt in Feldrichtung abgelenkt? (nur Zahl)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 mm'],
                  'explanation': '$t = \\frac{L}{v_{0}} = \\frac{0.1}{2\\times 10^{6}} = 5\\times '
                                 '10^{-8}$ s, $y = \\tfrac{1}{2}at^{2} = \\tfrac{1}{2} \\times '
                                 '4\\times 10^{12} \\times (5\\times 10^{-8})^{2} = 5\\times '
                                 '10^{-3}\\,\\text{m} = 5$ mm. Wer das $\\tfrac{1}{2}$ vergisst, '
                                 'erhält 10 mm.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A charged particle (gravity neglected) enters '
                                                    'a uniform field of length $L = 0.1$ m '
                                                    'perpendicular to the field with $v_{0} = '
                                                    '2\\times 10^{6}$ m/s; its acceleration in the '
                                                    'field is $4\\times 10^{12}$ m/s². By how many '
                                                    'mm has it been deflected along the field when '
                                                    'it leaves? (number only)'},
                                   'fr': {'prompt': 'Une particule chargée (poids négligé) entre '
                                                    'perpendiculairement au champ, avec $v_{0} = '
                                                    '2\\times 10^{6}$ m/s, dans un champ uniforme '
                                                    'de longueur $L = 0.1$ m\xa0; son accélération '
                                                    'dans le champ vaut $4\\times 10^{12}$ m/s². '
                                                    'De combien de mm est-elle déviée dans la '
                                                    'direction du champ à la sortie\xa0? (nombre '
                                                    'seulement)'},
                                   'it': {'prompt': 'Una particella carica (forza peso trascurata) '
                                                    'entra perpendicolarmente al campo, con $v_{0} '
                                                    '= 2\\times 10^{6}$ m/s, in un campo uniforme '
                                                    'lungo $L = 0.1$ m; la sua accelerazione nel '
                                                    'campo è $4\\times 10^{12}$ m/s². Di quanti mm '
                                                    "è deviata lungo il campo all'uscita? (solo il "
                                                    'numero)'}}},
 'kb-m-059-q1': {'prompt': 'Wie gross sind der Komplementwinkel und der Supplementwinkel eines '
                           'Winkels von 50°? (In dieser Reihenfolge, durch ein Semikolon getrennt, '
                           'in Grad)',
                 'correct_answer': '40; 130',
                 'accepted_answers': ['40;130',
                                      '40 ; 130',
                                      '40 ;130',
                                      '40, 130',
                                      '40°, 130°',
                                      '40°,130°',
                                      '40°; 130°',
                                      '40°;130°'],
                 'explanation': 'Komplementwinkel: $90^{\\circ}-50^{\\circ}=40^{\\circ}$; '
                                'Supplementwinkel: $180^{\\circ}-50^{\\circ}=130^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What are the complement and the supplement of '
                                                   'a 50° angle? (In this order, separated by a '
                                                   'semicolon, in degrees)'},
                                  'fr': {'prompt': "Quels sont le complément et le supplément d'un "
                                                   'angle de 50°\xa0? (Dans cet ordre, séparés par '
                                                   'un point-virgule, en degrés)'},
                                  'it': {'prompt': 'Quanto misurano il complementare e il '
                                                   'supplementare di un angolo di 50°? (In '
                                                   "quest'ordine, separati da un punto e virgola, "
                                                   'in gradi)'}}},
 'kb-m-260-q2': {'prompt': 'Der Kreis um $O$ hat den Radius 5, der Abstand von $O$ zur Geraden $l$ '
                           'ist 3. Wie viele gemeinsame Punkte haben $l$ und der Kreis?',
                 'correct_answer': '2',
                 'accepted_answers': ['zwei'],
                 'explanation': 'Der Abstand $d=3$ von $O$ zur Geraden ist kleiner als der Radius '
                                '$r=5$. Die Gerade schneidet den Kreis also in 2 Punkten.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The circle with centre $O$ has radius 5, and '
                                                   'the distance from $O$ to the line $l$ is 3. '
                                                   'How many points do $l$ and the circle have in '
                                                   'common?',
                                         'accepted_answers': ['two']},
                                  'fr': {'prompt': 'Le cercle de centre $O$ a pour rayon 5 et la '
                                                   'distance de $O$ à la droite $l$ vaut 3. '
                                                   'Combien de points communs $l$ et le cercle '
                                                   'ont-ils\xa0?',
                                         'accepted_answers': ['deux']},
                                  'it': {'prompt': 'La circonferenza di centro $O$ ha raggio 5 e '
                                                   'la distanza di $O$ dalla retta $l$ è 3. Quanti '
                                                   'punti in comune hanno $l$ e la circonferenza?',
                                         'accepted_answers': ['due']}}},
 'kb-m-279-q5': {'prompt': 'Die Häfen $A$ und $B$ sind 20 Seemeilen voneinander entfernt, $A$ '
                           'liegt genau westlich von $B$. Ein Leuchtturm $C$ liegt von $A$ aus 45° '
                           'östlich von Nord und von $B$ aus 45° westlich von Nord. Wie weit ist '
                           '$C$ von der Geraden $AB$ entfernt? (Einheit: Seemeilen)',
                 'correct_answer': '10',
                 'accepted_answers': ['10 Seemeilen', '10 sm'],
                 'explanation': 'Zeichne $CD\\perp AB$ mit $D$ auf $AB$. Dann ist $\\angle '
                                'CAD=\\angle CBD=45^{\\circ}$, also $AD=CD$ und $BD=CD$, somit '
                                '$2CD=20$, $CD=10$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Harbours $A$ and $B$ are 20 nautical miles '
                                                   'apart, with $A$ due west of $B$. A lighthouse '
                                                   '$C$ is 45° east of north from $A$ and 45° west '
                                                   'of north from $B$. How far is $C$ from the '
                                                   'line $AB$? (Unit: nautical miles)',
                                         'accepted_answers': ['10 nautical miles', '10 nmi']},
                                  'fr': {'prompt': 'Les ports $A$ et $B$ sont à 20 milles marins '
                                                   "l'un de l'autre, $A$ étant plein ouest de $B$. "
                                                   "Un phare $C$ se trouve à 45° à l'est du nord "
                                                   "vu de $A$ et à 45° à l'ouest du nord vu de "
                                                   '$B$. Quelle est la distance de $C$ à la droite '
                                                   '$AB$\xa0? (Unité\xa0: milles marins)',
                                         'accepted_answers': ['10 milles marins',
                                                              '10 milles nautiques']},
                                  'it': {'prompt': 'I porti $A$ e $B$ distano 20 miglia nautiche, '
                                                   'con $A$ esattamente a ovest di $B$. Un faro '
                                                   '$C$ si trova a 45° a est del nord visto da $A$ '
                                                   'e a 45° a ovest del nord visto da $B$. Quanto '
                                                   'dista $C$ dalla retta $AB$? (Unità: miglia '
                                                   'nautiche)',
                                         'accepted_answers': ['10 miglia nautiche', '10 miglia']}}},
 'zap-stoa-zap1-2012-4-v1': {'prompt': 'Der Akku eines Wohnmobils versorgt sechs Halogenlampen '
                                       'während 96 Stunden mit Strom. Neu werden zusätzlich zwei '
                                       'LED-Leselampen angeschlossen. Eine Halogenlampe braucht '
                                       'gleich viel Strom wie fünf LED-Lampen. Wie viele Stunden '
                                       'reicht der Akku nun für die sechs Halogenlampen und die '
                                       'zwei LED-Lampen?',
                             'correct_answer': '90',
                             'accepted_answers': ['90 h', '90 Stunden', '90 Std.'],
                             'explanation': 'Sechs Halogenlampen brauchen so viel Strom wie $6 '
                                            '\\cdot 5 = 30$ LED-Lampen; mit den zwei neuen sind es '
                                            '32 LED-Lampen.\n'
                                            'Für 30 LED-Lampen reicht der Akku 96 h, für eine '
                                            'einzige $30 \\cdot 96 = 2880$ h.\n'
                                            'Für 32 LED-Lampen: $2880 : 32 = 90$ h.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Der Akku eines Wohnmobils versorgt '
                                                               'sechs Halogenlampen während 96 '
                                                               'Stunden mit Strom. Neu werden '
                                                               'zusätzlich zwei LED-Leselampen '
                                                               'angeschlossen. Eine Halogenlampe '
                                                               'braucht gleich viel Strom wie fünf '
                                                               'LED-Lampen. Wie viele Stunden '
                                                               'reicht der Akku nun für die sechs '
                                                               'Halogenlampen und die zwei '
                                                               'LED-Lampen?',
                                                     'accepted_answers': ['90 h',
                                                                          '90 Stunden',
                                                                          '90 Std.']},
                                              'en': {'prompt': 'The battery of a camper van '
                                                               'supplies six halogen lamps with '
                                                               'power for 96 hours. Now two LED '
                                                               'reading lamps are connected as '
                                                               'well. A halogen lamp uses as much '
                                                               'power as five LED lamps. For how '
                                                               'many hours does the battery now '
                                                               'last for the six halogen lamps and '
                                                               'the two LED lamps?',
                                                     'accepted_answers': ['90 h',
                                                                          '90 hours',
                                                                          '90 hrs']},
                                              'fr': {'prompt': "La batterie d'un camping-car "
                                                               'alimente six lampes halogènes '
                                                               'pendant 96 heures. On y branche en '
                                                               'plus deux liseuses LED. Une lampe '
                                                               'halogène consomme autant de '
                                                               'courant que cinq lampes LED. '
                                                               "Pendant combien d'heures la "
                                                               'batterie suffit-elle maintenant '
                                                               'pour les six lampes halogènes et '
                                                               'les deux lampes LED\xa0?',
                                                     'accepted_answers': ['90 h', '90 heures']},
                                              'it': {'prompt': 'La batteria di un camper alimenta '
                                                               'sei lampade alogene per 96 ore. '
                                                               'Ora vengono collegate anche due '
                                                               'lampade da lettura LED. Una '
                                                               'lampada alogena consuma tanta '
                                                               'corrente quanto cinque lampade '
                                                               'LED. Per quante ore basta ora la '
                                                               'batteria per le sei lampade '
                                                               'alogene e le due lampade LED?',
                                                     'accepted_answers': ['90 h', '90 ore']}}},
 'zap-stoa-zap1-2025-6b-v1': {'prompt': 'In einer Berghütte reicht ein voller Vorrat an '
                                        'Lebensmitteln für 45 Personen während 16 Tagen.\n'
                                        '\n'
                                        'Zu Beginn ist der Vorrat voll und es sind 24 Personen in '
                                        'der Hütte. Nach 10 Tagen kommen 16 Personen dazu. Wie '
                                        'viele Tage reicht der Vorrat jetzt noch?',
                              'correct_answer': '12',
                              'accepted_answers': ['12 Tage', '12 d'],
                              'explanation': 'Der Vorrat reicht für $45 \\cdot 16 = 720$ '
                                             'Tagesrationen.\n'
                                             'In 10 Tagen essen 24 Personen $240$ Rationen, es '
                                             'bleiben $480$.\n'
                                             'Jetzt sind es 40 Personen: $480 : 40 = 12$ Tage.',
                              'subject_id': 'math',
                              'translations': {'de': {'prompt': 'In einer Berghütte reicht ein '
                                                                'voller Vorrat an Lebensmitteln '
                                                                'für 45 Personen während 16 '
                                                                'Tagen.\n'
                                                                '\n'
                                                                'Zu Beginn ist der Vorrat voll und '
                                                                'es sind 24 Personen in der Hütte. '
                                                                'Nach 10 Tagen kommen 16 Personen '
                                                                'dazu. Wie viele Tage reicht der '
                                                                'Vorrat jetzt noch?',
                                                      'accepted_answers': ['12 Tage', '12 d']},
                                               'en': {'prompt': 'In a mountain hut, a full stock '
                                                                'of food lasts 45 people for 16 '
                                                                'days.\n'
                                                                '\n'
                                                                'At the start the stock is full '
                                                                'and there are 24 people in the '
                                                                'hut. After 10 days, 16 more '
                                                                'people arrive. For how many more '
                                                                'days does the stock last now?',
                                                      'accepted_answers': ['12 days']},
                                               'fr': {'prompt': 'Dans une cabane de montagne, une '
                                                                'réserve complète de nourriture '
                                                                'suffit pour 45 personnes pendant '
                                                                '16 jours.\n'
                                                                '\n'
                                                                'Au début, la réserve est complète '
                                                                'et il y a 24 personnes dans la '
                                                                'cabane. Après 10 jours, 16 '
                                                                'personnes arrivent en plus. '
                                                                'Pendant combien de jours la '
                                                                'réserve suffit-elle encore\xa0?',
                                                      'accepted_answers': ['12 jours']},
                                               'it': {'prompt': 'In una capanna di montagna, una '
                                                                'scorta completa di viveri basta '
                                                                'per 45 persone per 16 giorni.\n'
                                                                '\n'
                                                                "All'inizio la scorta è completa e "
                                                                'nella capanna ci sono 24 persone. '
                                                                'Dopo 10 giorni arrivano altre 16 '
                                                                'persone. Per quanti giorni basta '
                                                                'ancora la scorta?',
                                                      'accepted_answers': ['12 giorni']}}},
 'zap-stoa-zap1-2011-4-v1': {'prompt': 'Lia hat sechs ausgewachsene Kaninchen. Für sie reicht ein '
                                       'normaler Sack Futter drei Wochen. Neu gibt es auch grosse '
                                       'Säcke, die einen Drittel mehr Futter enthalten. In den '
                                       'Ferien betreut Lia zusätzlich acht Kaninchen der Nachbarn, '
                                       'vier ausgewachsene und vier junge. Ein junges Kaninchen '
                                       'frisst halb so viel wie ein ausgewachsenes. Wie viele Tage '
                                       'reicht ein grosser Sack Futter für alle 14 Kaninchen?',
                             'correct_answer': '14',
                             'accepted_answers': ['14 Tage', '14 d'],
                             'explanation': 'Ein normaler Sack reicht für $6 \\cdot 21 = 126$ '
                                            'Kaninchentage, ein grosser für $126 + 42 = 168$ '
                                            'Kaninchentage.\n'
                                            'Vier junge fressen so viel wie zwei ausgewachsene: '
                                            'Alle 14 fressen so viel wie $6 + 4 + 2 = 12$ '
                                            'ausgewachsene.\n'
                                            '$168 : 12 = 14$ Tage.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Lia hat sechs ausgewachsene '
                                                               'Kaninchen. Für sie reicht ein '
                                                               'normaler Sack Futter drei Wochen. '
                                                               'Neu gibt es auch grosse Säcke, die '
                                                               'einen Drittel mehr Futter '
                                                               'enthalten. In den Ferien betreut '
                                                               'Lia zusätzlich acht Kaninchen der '
                                                               'Nachbarn, vier ausgewachsene und '
                                                               'vier junge. Ein junges Kaninchen '
                                                               'frisst halb so viel wie ein '
                                                               'ausgewachsenes. Wie viele Tage '
                                                               'reicht ein grosser Sack Futter für '
                                                               'alle 14 Kaninchen?',
                                                     'accepted_answers': ['14 Tage', '14 d']},
                                              'en': {'prompt': 'Lia has six adult rabbits. A '
                                                               'normal bag of food lasts them '
                                                               'three weeks. Now there are also '
                                                               'large bags that contain one third '
                                                               'more food. During the holidays Lia '
                                                               'also looks after eight of the '
                                                               "neighbours' rabbits, four adult "
                                                               'and four young ones. A young '
                                                               'rabbit eats half as much as an '
                                                               'adult one. For how many days does '
                                                               'a large bag of food last for all '
                                                               '14 rabbits?',
                                                     'accepted_answers': ['14 days', '14 d']},
                                              'fr': {'prompt': 'Lia a six lapins adultes. Pour '
                                                               'eux, un sac de nourriture normal '
                                                               'dure trois semaines. Il existe '
                                                               'maintenant aussi de grands sacs '
                                                               'qui contiennent un tiers de '
                                                               'nourriture en plus. Pendant les '
                                                               'vacances, Lia garde en plus huit '
                                                               'lapins des voisins, quatre adultes '
                                                               'et quatre jeunes. Un jeune lapin '
                                                               "mange moitié moins qu'un adulte. "
                                                               'Pendant combien de jours un grand '
                                                               'sac de nourriture suffit-il pour '
                                                               'les 14 lapins\xa0?',
                                                     'accepted_answers': ['14 jours', '14 j']},
                                              'it': {'prompt': 'Lia ha sei conigli adulti. Per '
                                                               'loro un sacco di mangime normale '
                                                               'basta tre settimane. Ora ci sono '
                                                               'anche sacchi grandi che contengono '
                                                               'un terzo di mangime in più. '
                                                               'Durante le vacanze Lia accudisce '
                                                               'anche otto conigli dei vicini, '
                                                               'quattro adulti e quattro giovani. '
                                                               'Un coniglio giovane mangia la metà '
                                                               'di un adulto. Per quanti giorni '
                                                               'basta un sacco grande di mangime '
                                                               'per tutti i 14 conigli?',
                                                     'accepted_answers': ['14 giorni']}}},
 'zap-stoa-zap1-2007-7-v1': {'prompt': 'Auf dem Hof von Familie Odermatt stehen 12 Ponys und 15 '
                                       'Kühe. Eine Kuh frisst doppelt so viel Heu wie ein Pony. '
                                       'Der Heuvorrat würde für 100 Tage reichen. Nach 20 Tagen '
                                       'kommen noch 3 Kühe dazu. Wie viele Tage reicht der '
                                       'Heuvorrat insgesamt?',
                             'correct_answer': '90',
                             'accepted_answers': ['90 Tage', '90 d'],
                             'explanation': 'Rechne in Pony-Portionen: $12 + 15 \\cdot 2 = 42$ '
                                            'Portionen pro Tag, Vorrat $42 \\cdot 100 = 4200$ '
                                            'Portionen.\n'
                                            'Nach 20 Tagen sind noch $4200 - 20 \\cdot 42 = 3360$ '
                                            'Portionen übrig.\n'
                                            'Neu $42 + 3 \\cdot 2 = 48$ Portionen pro Tag: $3360 : '
                                            '48 = 70$ Tage, insgesamt $20 + 70 = 90$ Tage.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Auf dem Hof von Familie Odermatt '
                                                               'stehen 12 Ponys und 15 Kühe. Eine '
                                                               'Kuh frisst doppelt so viel Heu wie '
                                                               'ein Pony. Der Heuvorrat würde für '
                                                               '100 Tage reichen. Nach 20 Tagen '
                                                               'kommen noch 3 Kühe dazu. Wie viele '
                                                               'Tage reicht der Heuvorrat '
                                                               'insgesamt?',
                                                     'accepted_answers': ['90 Tage', '90 d']},
                                              'en': {'prompt': "On the Odermatt family's farm "
                                                               'there are 12 ponies and 15 cows. A '
                                                               'cow eats twice as much hay as a '
                                                               'pony. The hay supply would last '
                                                               '100 days. After 20 days, 3 more '
                                                               'cows arrive. How many days does '
                                                               'the hay supply last in total?',
                                                     'accepted_answers': ['90 days']},
                                              'fr': {'prompt': 'Dans la ferme de la famille '
                                                               'Odermatt, il y a 12 poneys et 15 '
                                                               'vaches. Une vache mange deux fois '
                                                               "plus de foin qu'un poney. La "
                                                               'réserve de foin suffirait pour 100 '
                                                               'jours. Après 20 jours, 3 vaches de '
                                                               'plus arrivent. Pendant combien de '
                                                               'jours en tout la réserve de foin '
                                                               'suffit-elle\xa0?',
                                                     'accepted_answers': ['90 jours']},
                                              'it': {'prompt': 'Nella fattoria della famiglia '
                                                               'Odermatt ci sono 12 pony e 15 '
                                                               'mucche. Una mucca mangia il doppio '
                                                               'del fieno di un pony. La scorta di '
                                                               'fieno basterebbe per 100 giorni. '
                                                               'Dopo 20 giorni arrivano altre 3 '
                                                               'mucche. Per quanti giorni basta in '
                                                               'tutto la scorta di fieno?',
                                                     'accepted_answers': ['90 giorni']}}},
 'kb-m-101-q3': {'prompt': 'Jemand pendelt täglich $x$ km. Das Auto stösst pro Kilometer 0.2 kg '
                           '$\\text{CO}_{2}$ aus, der Bus 0.05 kg. Mit dem Bus sollen pro Tag '
                           'mindestens 3 kg weniger ausgestossen werden. Wie viele km muss $x$ '
                           'mindestens betragen?',
                 'correct_answer': '20',
                 'accepted_answers': ['20 km', 'x=20', 'x=20 km'],
                 'explanation': 'Die Ungleichung lautet $(0.2-0.05)x\\ge 3$, also $0.15x\\ge 3$ '
                                'und $x\\ge 20$. $x$ beträgt mindestens 20 km.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Someone commutes $x$ km a day. A car emits 0.2 '
                                                   'kg of $\\text{CO}_{2}$ per kilometre, the bus '
                                                   '0.05 kg. Taking the bus should cut emissions '
                                                   'by at least 3 kg a day. What is the smallest '
                                                   'possible $x$, in km?'},
                                  'fr': {'prompt': 'Une personne parcourt $x$ km par jour pour ses '
                                                   'trajets. La voiture émet 0.2 kg de '
                                                   '$\\text{CO}_{2}$ par kilomètre, le bus 0.05 '
                                                   'kg. En prenant le bus, elle doit émettre au '
                                                   'moins 3 kg de moins par jour. Quelle est la '
                                                   'plus petite valeur de $x$, en km\xa0?'},
                                  'it': {'prompt': 'Una persona percorre $x$ km al giorno per i '
                                                   "suoi spostamenti. L'auto emette 0.2 kg di "
                                                   "$\\text{CO}_{2}$ al chilometro, l'autobus 0.05 "
                                                   "kg. Prendendo l'autobus deve emettere almeno 3 "
                                                   'kg in meno al giorno. Qual è il valore minimo '
                                                   'di $x$, in km?'}}},
 'kb-m-242-q4': {'prompt': 'Ein Becken fasst 60 m³ und wird mit einer Pumpe gefüllt. Die '
                           'Pumpleistung beträgt $v$ m³/h, die Füllzeit $t$ h. Das Becken soll in '
                           'höchstens 4 Stunden $(t\\le 4)$ voll sein. Wie viele m³/h muss $v$ '
                           'mindestens betragen?',
                 'correct_answer': '15',
                 'accepted_answers': ['15 m³/h', 'v=15'],
                 'explanation': '$vt=60$, also $t=\\frac{60}{v}$. Aus $t\\le 4$ folgt '
                                '$\\frac{60}{v}\\le 4$; mit $v>0$ ergibt sich $v\\ge 15$, also '
                                'mindestens 15 m³/h.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A pool holds 60 m³ and is filled with a pump. '
                                                   'The pump delivers $v$ m³/h and filling takes '
                                                   '$t$ h. The pool must be full within 4 hours '
                                                   '$(t\\le 4)$. What is the smallest possible '
                                                   '$v$, in m³/h?'},
                                  'fr': {'prompt': 'Un bassin contient 60 m³ et est rempli par une '
                                                   'pompe. Le débit est de $v$ m³/h et le '
                                                   'remplissage dure $t$ h. Le bassin doit être '
                                                   'plein en 4 heures au plus $(t\\le 4)$. Quelle '
                                                   'est la valeur minimale de $v$, en m³/h\xa0?'},
                                  'it': {'prompt': 'Una vasca contiene 60 m³ e viene riempita con '
                                                   'una pompa. La portata è di $v$ m³/h e il '
                                                   'riempimento dura $t$ h. La vasca deve essere '
                                                   'piena entro 4 ore $(t\\le 4)$. Qual è il '
                                                   'valore minimo di $v$, in m³/h?'}}},
 'kb-m-100-q3': {'prompt': 'Bonbons werden an $x$ Kinder verteilt. Bekommt jedes Kind 3, bleiben 5 '
                           'übrig; bekommt jedes Kind 4, erhält das letzte Kind weniger als 4 '
                           '(aber mindestens 1). Wie gross kann $x$ höchstens sein?',
                 'correct_answer': '8',
                 'accepted_answers': ['x=8'],
                 'explanation': 'Es sind $3x+5$ Bonbons. Das letzte Kind erhält $3x+5-4(x-1)=9-x$, '
                                'also $1\\le 9-x<4$. Daraus folgt $5<x\\le 8$, $x$ ist also '
                                'höchstens 8.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Sweets are shared among $x$ children. With 3 '
                                                   'each, 5 are left over; with 4 each, the last '
                                                   'child gets fewer than 4 (but at least 1). What '
                                                   'is the largest possible value of $x$?'},
                                  'fr': {'prompt': 'On partage des bonbons entre $x$ enfants. Avec '
                                                   '3 chacun, il en reste 5\xa0; avec 4 chacun, le '
                                                   'dernier enfant en reçoit moins de 4 (mais au '
                                                   'moins 1). Quelle est la plus grande valeur '
                                                   'possible de $x$\xa0?'},
                                  'it': {'prompt': 'Si distribuiscono caramelle a $x$ bambini. Con '
                                                   '3 a testa ne avanzano 5; con 4 a testa '
                                                   "l'ultimo bambino ne riceve meno di 4 (ma "
                                                   'almeno 1). Qual è il valore massimo di $x$?'}}},
 'zap-stoa-zap1-2026-4b-v1': {'prompt': 'Gegeben sind die Punkte $A(7/9)$, $B(2/9)$ und $C(4/4)$. '
                                        'Der Punkt $C$ wird an der Geraden durch $A$ und $B$ '
                                        'gespiegelt. Gib die Koordinaten des Bildpunkts $D$ an, in '
                                        'der Form (x/y).',
                              'correct_answer': '(4/14)',
                              'accepted_answers': ['4/14',
                                                   '(4|14)',
                                                   '4|14',
                                                   '(4;14)',
                                                   '(4, 14)',
                                                   'D(4/14)',
                                                   'D(4|14)',
                                                   'D(4; 14)',
                                                   'D(4, 14)',
                                                   'D=(4/14)',
                                                   '(4,14)',
                                                   'D=(4|14)',
                                                   'D(4,14)'],
                              'explanation': 'Die Gerade durch $A$ und $B$ ist waagrecht ($y = '
                                             '9$).\n'
                                             '$C$ liegt 5 Einheiten darunter, $D$ also 5 Einheiten '
                                             'darüber: $D(4/14)$.',
                              'subject_id': 'math',
                              'translations': {'de': {'prompt': 'Gegeben sind die Punkte $A(7/9)$, '
                                                                '$B(2/9)$ und $C(4/4)$. Der Punkt '
                                                                '$C$ wird an der Geraden durch $A$ '
                                                                'und $B$ gespiegelt. Gib die '
                                                                'Koordinaten des Bildpunkts $D$ '
                                                                'an, in der Form (x/y).',
                                                      'accepted_answers': ['4/14',
                                                                           '(4|14)',
                                                                           '4|14',
                                                                           '(4;14)',
                                                                           '(4, 14)',
                                                                           'D(4/14)',
                                                                           'D(4|14)',
                                                                           'D(4; 14)',
                                                                           'D(4, 14)',
                                                                           'D=(4/14)',
                                                                           '(4,14)',
                                                                           'D=(4|14)',
                                                                           'D(4,14)']},
                                               'en': {'prompt': 'The points $A(7, 9)$, $B(2, 9)$ '
                                                                'and $C(4, 4)$ are given. The '
                                                                'point $C$ is reflected in the '
                                                                'line through $A$ and $B$. Give '
                                                                'the coordinates of the image '
                                                                'point $D$ in the form (x, y).',
                                                      'accepted_answers': ['(4|14)',
                                                                           '4|14',
                                                                           '(4;14)',
                                                                           'D(4|14)',
                                                                           'D(4; 14)',
                                                                           'D(4, 14)',
                                                                           '(4,14)',
                                                                           'D(4,14)',
                                                                           '4, 14',
                                                                           'D=(4, 14)']},
                                               'fr': {'prompt': 'On donne les points $A(7 ; 9)$, '
                                                                '$B(2 ; 9)$ et $C(4 ; 4)$. On '
                                                                'applique au point $C$ la symétrie '
                                                                "axiale d'axe la droite passant "
                                                                'par $A$ et $B$. Donne les '
                                                                'coordonnées du point image $D$ '
                                                                'sous la forme (x\xa0; y).',
                                                      'accepted_answers': ['(4|14)',
                                                                           '4|14',
                                                                           '(4;14)',
                                                                           '(4, 14)',
                                                                           'D(4|14)',
                                                                           'D(4; 14)',
                                                                           'D(4, 14)',
                                                                           'D(4,14)',
                                                                           '4; 14',
                                                                           'D=(4; 14)']},
                                               'it': {'prompt': 'Sono dati i punti $A(7; 9)$, '
                                                                '$B(2; 9)$ e $C(4; 4)$. Il punto '
                                                                '$C$ viene riflesso rispetto alla '
                                                                'retta passante per $A$ e $B$. '
                                                                'Indica le coordinate del punto '
                                                                'immagine $D$ nella forma (x; y).',
                                                      'accepted_answers': ['(4|14)',
                                                                           '4|14',
                                                                           '(4;14)',
                                                                           '(4, 14)',
                                                                           'D(4|14)',
                                                                           'D(4; 14)',
                                                                           'D(4, 14)',
                                                                           'D(4,14)',
                                                                           '4; 14',
                                                                           'D=(4; 14)']}}},
 'zap-stoa-zap1-d0833-2a-v1': {'prompt': 'Die Punkte A(3/2), B(9/2) und C(9/6) sind drei Ecken des '
                                         'Rechtecks ABCD. Gib die Koordinaten der vierten Ecke D '
                                         'an, in der Form (x/y).',
                               'correct_answer': '(3/6)',
                               'accepted_answers': ['3/6',
                                                    '(3|6)',
                                                    '3|6',
                                                    '(3;6)',
                                                    '(3, 6)',
                                                    'D(3/6)',
                                                    'D(3|6)',
                                                    'D(3; 6)',
                                                    'D(3, 6)',
                                                    'D=(3/6)',
                                                    '(3,6)',
                                                    'D=(3|6)',
                                                    'D(3,6)'],
                               'explanation': 'A und B liegen auf gleicher Höhe, B und C '
                                              'übereinander.\n'
                                              'D liegt über A auf der Höhe von C: D(3/6).',
                               'subject_id': 'math',
                               'translations': {'de': {'prompt': 'Die Punkte A(3/2), B(9/2) und '
                                                                 'C(9/6) sind drei Ecken des '
                                                                 'Rechtecks ABCD. Gib die '
                                                                 'Koordinaten der vierten Ecke D '
                                                                 'an, in der Form (x/y).',
                                                       'accepted_answers': ['3/6',
                                                                            '(3|6)',
                                                                            '3|6',
                                                                            '(3;6)',
                                                                            '(3, 6)',
                                                                            'D(3/6)',
                                                                            'D(3|6)',
                                                                            'D(3; 6)',
                                                                            'D(3, 6)',
                                                                            'D=(3/6)',
                                                                            '(3,6)',
                                                                            'D=(3|6)',
                                                                            'D(3,6)']},
                                                'en': {'prompt': 'The points A(3, 2), B(9, 2) and '
                                                                 'C(9, 6) are three corners of the '
                                                                 'rectangle ABCD. Give the '
                                                                 'coordinates of the fourth corner '
                                                                 'D in the form (x, y).',
                                                       'accepted_answers': ['(3|6)',
                                                                            '3|6',
                                                                            '(3;6)',
                                                                            'D(3|6)',
                                                                            'D(3; 6)',
                                                                            'D(3, 6)',
                                                                            '(3,6)',
                                                                            'D(3,6)',
                                                                            '3, 6',
                                                                            'D=(3, 6)']},
                                                'fr': {'prompt': 'Les points A(3\xa0; 2), B(9\xa0; '
                                                                 '2) et C(9\xa0; 6) sont trois '
                                                                 'sommets du rectangle ABCD. Donne '
                                                                 'les coordonnées du quatrième '
                                                                 'sommet D sous la forme (x\xa0; '
                                                                 'y).',
                                                       'accepted_answers': ['(3|6)',
                                                                            '3|6',
                                                                            '(3;6)',
                                                                            '(3, 6)',
                                                                            'D(3|6)',
                                                                            'D(3; 6)',
                                                                            'D(3, 6)',
                                                                            'D(3,6)',
                                                                            '3; 6',
                                                                            'D=(3; 6)']},
                                                'it': {'prompt': 'I punti A(3; 2), B(9; 2) e C(9; '
                                                                 '6) sono tre vertici del '
                                                                 'rettangolo ABCD. Indica le '
                                                                 'coordinate del quarto vertice D '
                                                                 'nella forma (x; y).',
                                                       'accepted_answers': ['(3|6)',
                                                                            '3|6',
                                                                            '(3;6)',
                                                                            '(3, 6)',
                                                                            'D(3|6)',
                                                                            'D(3; 6)',
                                                                            'D(3, 6)',
                                                                            'D(3,6)',
                                                                            '3; 6',
                                                                            'D=(3; 6)']}}}}

RIGHT = [
    ("kb-m-h206-q3", "130", "de en fr it"),
    ("kb-m-h206-q3", "a_4=130", "de en fr it"),
    ("kb-m-h206-q3", "a4=130", "de en fr it"),
    ("kb-m-h206-q3", "130 Franken", "de en fr it"),
    ("kb-m-h206-q1", "30", "de en fr it"),
    ("kb-m-h206-q1", "a_6=30", "de en fr it"),
    ("kb-m-271-q5", "AC=6", "de en fr it"),
    ("kb-m-271-q5", "AC²=36; AC=6", "de en fr it"),
    ("kb-m-271-q5", "AC²=4·9=36; AC=6", "de en fr it"),
    ("kb-m-271-q5", "AC²=36 => AC=6", "de en fr it"),
    ("kb-m-271-q5", "x²=36; x=6", "de en fr it"),
    ("kb-p-h038-q4", "ω²=4; ω=2", "de en fr it"),
    ("kb-p-h038-q4", "ω²=0.2·10/0.5=4; ω=2", "de en fr it"),
    ("kb-p-h038-q4", "2ω=4; ω=2", "de en fr it"),
    ("kb-p-h038-q4", "ω=2", "de en fr it"),
    ("kb-p-h038-q4", "ω²=4 => ω=2", "de en fr it"),
    ("kb-m-h085-q2", "2λ=6; λ=3", "de en fr it"),
    ("kb-m-h085-q2", "λ=3", "de en fr it"),
    ("kb-m-h007-q4", "2^n=32; n=5", "de en fr it"),
    ("kb-m-h007-q4", "2^n-1=31; 2^n=32; n=5", "de en fr it"),
    ("kb-m-h007-q4", "2^n-1=31; n=5", "de en fr it"),
    ("kb-m-164-q2", "5^0=1; 2^-2=1/4; 1+1/4=5/4", "de en fr it"),
    ("kb-m-164-q2", "5^0=1; 2^(-2)=1/4; 1+1/4=5/4", "de en fr it"),
    ("kb-m-164-q2", "5^0+2^-2=1+1/4=5/4", "de en fr it"),
    ("kb-m-h160-q1", "cos(φ)=0; φ=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos φ=0; φ=90°", "de en fr it"),
    ("kb-m-h160-q1", "arccos(0)=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos(α)=0; α=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos(φ)=0/2=0; φ=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos^-1(0)=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos(φ)=0; 90°", "de en fr it"),
    ("kb-m-h271-q3", "|10-8|=2", "de en fr it"),
    ("kb-m-h271-q3", "|8-10|=2", "de en fr it"),
    ("kb-m-h271-q3", "10-8=2", "de en fr it"),
    ("kb-m-084-q1", "|6-2|=4", "de en fr it"),
    ("kb-m-084-q1", "AB=|6-2|=4", "de en fr it"),
    ("kb-m-084-q1", "|2-6|=4", "de en fr it"),
    ("kb-m-084-q1", "AB=4", "de en fr it"),
    ("kb-m-084-q2", "|4-(-3)|=7", "de en fr it"),
    ("kb-m-084-q2", "AB=|4-(-3)|=7", "de en fr it"),
    ("kb-m-084-q2", "|-3-4|=7", "de en fr it"),
    ("kb-m-h093-q1", "√(5²+8²-2·5·8·cos(60°))=7", "de en fr it"),
    ("kb-m-h093-q1", "c²=5²+8²-2·5·8·cos(60°)=49; c=7", "de en fr it"),
    ("kb-m-h093-q1", "c²=5²+8²-2·5·8·0.5=49; c=7", "de en fr it"),
    ("kb-m-h093-q1", "c=√(5²+8²-2·5·8·cos(60°))=7", "de en fr it"),
    ("kb-m-h093-q1", "c²=49; c=7", "de en fr it"),
    ("kb-m-h216-q4", "(f(2)-f(1))/(2-1)=3", "de en fr it"),
    ("kb-m-h216-q4", "f(2)-f(1)=4-1=3", "de en fr it"),
    ("kb-m-h216-q4", "f(2)-f(1)=3", "de en fr it"),
    ("kb-m-h216-q4", "(f(2)-f(1))/1=3", "de en fr it"),
    ("kb-m-h216-q4", "m=(f(2)-f(1))/(2-1)=3", "de en fr it"),
    ("kb-m-h216-q4", "(f(2)-f(1))/(2-1)=(4-1)/1=3", "de en fr it"),
    ("kb-m-h215-q1", "(f(3)-f(1))/(3-1)=4", "de en fr it"),
    ("kb-m-h215-q1", "(f(3)-f(1))/2=4", "de en fr it"),
    ("kb-p-h167-q3", "1.35", "de en fr it"),
    ("kb-p-h167-q3", "λ3/λ4=1.35", "de en fr it"),
    ("kb-p-h167-q3", "λ_3/λ_4=1.35", "de en fr it"),
    ("kb-p-h167-q3", "λ_3/λ_4=27/20", "de en fr it"),
    ("kb-p-h077-q2", "I_ges=10 A", "de en fr it"),
    ("kb-p-h077-q2", "I_tot=10 A", "de en fr it"),
    ("kb-p-h077-q2", "I=10 A", "de en fr it"),
    ("kb-m-h152-q3", "-2", "de en fr it"),
    ("kb-m-h152-q3", "a_y=-2", "de en fr it"),
    ("kb-m-h152-q3", "ay=-2", "de en fr it"),
    ("kb-m-h152-q3", "y=-2", "de en fr it"),
    ("kb-p-h066-q2", "Δy=5 mm", "de en fr it"),
    ("kb-p-h066-q2", "y=5 mm", "de en fr it"),
    ("kb-p-h066-q2", "5 mm", "de en fr it"),
    ("kb-p-h066-q2", "Δy=5", "de en fr it"),
    ("kb-m-059-q1", "40; 130", "de en fr it"),
    ("kb-m-059-q1", "40°; 130", "de en fr it"),
    ("kb-m-059-q1", "40°, 130", "de en fr it"),
    ("kb-m-059-q1", "40; 130°", "de en fr it"),
    ("kb-m-059-q1", "40°; 130°", "de en fr it"),
    ("kb-m-260-q2", "2", "de en fr it"),
    ("kb-m-260-q2", "2 Schnittpunkte", "de en fr it"),
    ("kb-m-260-q2", "2 gemeinsame Punkte", "de en fr it"),
    ("kb-m-260-q2", "2 points in common", "de en fr it"),
    ("kb-m-260-q2", "2 points of intersection", "de en fr it"),
    ("kb-m-260-q2", "2 points en commun", "de en fr it"),
    ("kb-m-260-q2", "2 points d'intersection", "de en fr it"),
    ("kb-m-260-q2", "2 punti di intersezione", "de en fr it"),
    ("kb-m-260-q2", "2 punti in comune", "de en fr it"),
    ("kb-m-279-q5", "10 Seemeilen entfernt", "de en fr it"),
    ("kb-m-279-q5", "10 nautical miles away", "de en fr it"),
    ("kb-m-279-q5", "10 nautical miles from AB", "de en fr it"),
    ("kb-m-279-q5", "10 Seemeilen", "de en fr it"),
    ("kb-m-279-q5", "10 Seemeilen von AB entfernt", "de en fr it"),
    ("kb-m-279-q5", "10 nautical miles from the line AB", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "for 90 hours", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "pendant 90 heures", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "per 90 ore", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "90 Stunden lang", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "90 Stunden", "de en fr it"),
    ("zap-stoa-zap1-2025-6b-v1", "for 12 days", "de en fr it"),
    ("zap-stoa-zap1-2025-6b-v1", "pendant 12 jours", "de en fr it"),
    ("zap-stoa-zap1-2025-6b-v1", "12 Tage lang", "de en fr it"),
    ("zap-stoa-zap1-2025-6b-v1", "per 12 giorni", "de en fr it"),
    ("zap-stoa-zap1-2011-4-v1", "for 14 days", "de en fr it"),
    ("zap-stoa-zap1-2011-4-v1", "14 Tage lang", "de en fr it"),
    ("zap-stoa-zap1-2007-7-v1", "for 90 days", "de en fr it"),
    ("zap-stoa-zap1-2007-7-v1", "90 Tage lang", "de en fr it"),
    ("kb-m-101-q3", "20", "de en fr it"),
    ("kb-m-101-q3", "x≥20", "de en fr it"),
    ("kb-m-101-q3", "x>=20", "de en fr it"),
    ("kb-m-101-q3", "20 km pro Tag", "de en fr it"),
    ("kb-m-101-q3", "mindestens 20 km", "de en fr it"),
    ("kb-m-101-q3", "x≥20 km", "de en fr it"),
    ("kb-m-242-q4", "v≥15", "de en fr it"),
    ("kb-m-242-q4", "15 m³/h", "de en fr it"),
    ("kb-m-242-q4", "v=15", "de en fr it"),
    ("kb-m-100-q3", "x≤8", "de en fr it"),
    ("kb-m-100-q3", "x<=8", "de en fr it"),
    ("kb-m-100-q3", "x=8", "de en fr it"),
    ("zap-stoa-zap1-2026-4b-v1", "x=4, y=14", "de en fr it"),
    ("zap-stoa-zap1-2026-4b-v1", "x=4; y=14", "de en fr it"),
    ("zap-stoa-zap1-2026-4b-v1", "(4|14)", "de en fr it"),
    ("zap-stoa-zap1-d0833-2a-v1", "x=3, y=6", "de en fr it"),
]

WRONG = [
    ("kb-m-h206-q3", "a_1=130", "de en fr it"),
    ("kb-m-h206-q3", "a_3=130", "de en fr it"),
    ("kb-m-h206-q3", "a_5=130", "de en fr it"),
    ("kb-m-h206-q3", "a_0=130", "de en fr it"),
    ("kb-m-h206-q3", "a_4=120", "de en fr it"),
    ("kb-m-h206-q1", "a_1=30", "de en fr it"),
    ("kb-m-h206-q1", "a_5=30", "de en fr it"),
    ("kb-m-271-q5", "AC²=4·9=32; AC=6", "de en fr it"),
    ("kb-m-271-q5", "AC²=36; AC=18", "de en fr it"),
    ("kb-m-271-q5", "AB²=36; AC=6", "de en fr it"),
    ("kb-m-271-q5", "AC²=36; AB=6", "de en fr it"),
    ("kb-m-271-q5", "AC²=36", "de en fr it"),
    ("kb-p-h038-q4", "ω²=9; ω=2", "de en fr it"),
    ("kb-p-h038-q4", "ω²=4; ω=4", "de en fr it"),
    ("kb-p-h038-q4", "ω²=0.2·10/0.4=4; ω=2", "de en fr it"),
    ("kb-p-h038-q4", "φ²=4; ω=2", "de en fr it"),
    ("kb-m-h085-q2", "2λ=5; λ=3", "de en fr it"),
    ("kb-m-h085-q2", "2λ=6; μ=3", "de en fr it"),
    ("kb-m-h085-q2", "2μ=6; μ=3", "de en fr it"),
    ("kb-m-h007-q4", "2^n=31; n=5", "de en fr it"),
    ("kb-m-h007-q4", "2^n=32; n=6", "de en fr it"),
    ("kb-m-h007-q4", "2^n-1=32; n=5", "de en fr it"),
    ("kb-m-164-q2", "2^-2=1/2; 1+1/4=5/4", "de en fr it"),
    ("kb-m-164-q2", "5^0=0; 2^-2=1/4; 1+1/4=5/4", "de en fr it"),
    ("kb-m-164-q2", "5^0=1; 2^-2=1/4; 1+1/4=6/4", "de en fr it"),
    ("kb-m-164-q2", "2^-2=1/4", "de en fr it"),
    ("kb-m-h160-q1", "cos(φ)=1; φ=90°", "de en fr it"),
    ("kb-m-h160-q1", "arccos(1)=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos(φ)=0; φ=0°", "de en fr it"),
    ("kb-m-h160-q1", "sin(φ)=0; φ=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos(φ)=0", "de en fr it"),
    ("kb-m-h160-q1", "cos(φ)=0; ψ=90°", "de en fr it"),
    ("kb-m-h160-q1", "cos(0)=90°", "de en fr it"),
    ("kb-m-h271-q3", "|10-8|=3", "de en fr it"),
    ("kb-m-h271-q3", "|10-8|=-2", "de en fr it"),
    ("kb-m-h271-q3", "|10-7|=2", "de en fr it"),
    ("kb-m-084-q1", "|6-2|=3", "de en fr it"),
    ("kb-m-084-q1", "AB=|6-1|=4", "de en fr it"),
    ("kb-m-084-q1", "AC=|6-2|=4", "de en fr it"),
    ("kb-m-084-q1", "|6-2|=-4", "de en fr it"),
    ("kb-m-084-q2", "|4-(-3)|=1", "de en fr it"),
    ("kb-m-084-q2", "|4-3|=7", "de en fr it"),
    ("kb-m-h093-q1", "√(5²+8²-2·5·8·cos(30°))=7", "de en fr it"),
    ("kb-m-h093-q1", "c²=5²+8²-2·5·8·cos(30°)=49; c=7", "de en fr it"),
    ("kb-m-h093-q1", "√(5²+8²-2·5·8·cos(60°))=49", "de en fr it"),
    ("kb-m-h093-q1", "c²=49", "de en fr it"),
    ("kb-m-h216-q4", "f(3)-f(1)=3", "de en fr it"),
    ("kb-m-h216-q4", "(f(2)-f(1))/(2-1)=4", "de en fr it"),
    ("kb-m-h216-q4", "f(2)-f(1)=4-2=3", "de en fr it"),
    ("kb-m-h216-q4", "(f(2)-f(1))/2=3", "de en fr it"),
    ("kb-m-h216-q4", "f(2)=3", "de en fr it"),
    ("kb-m-h216-q4", "(f(2)-f(0))/(2-1)=3", "de en fr it"),
    ("kb-m-h215-q1", "f(3)-f(1)=4", "de en fr it"),
    ("kb-m-h215-q1", "(f(3)-f(1))/(3-1)=8", "de en fr it"),
    ("kb-p-h167-q3", "λ_4/λ_3=1.35", "de en fr it"),
    ("kb-p-h167-q3", "λ_3=1.35", "de en fr it"),
    ("kb-p-h167-q3", "λ_3·λ_4=1.35", "de en fr it"),
    ("kb-p-h077-q2", "U_ges=10 A", "de en fr it"),
    ("kb-p-h077-q2", "P_ges=10 A", "de en fr it"),
    ("kb-p-h077-q2", "I_ges=11 A", "de en fr it"),
    ("kb-m-h152-q3", "a_x=-2", "de en fr it"),
    ("kb-m-h152-q3", "a_z=-2", "de en fr it"),
    ("kb-m-h152-q3", "b_y=-2", "de en fr it"),
    ("kb-m-h152-q3", "a=-2", "de en fr it"),
    ("kb-p-h066-q2", "Δt=5 mm", "de en fr it"),
    ("kb-p-h066-q2", "Δv=5 mm", "de en fr it"),
    ("kb-p-h066-q2", "Δy=5 cm", "de en fr it"),
    ("kb-p-h066-q2", "Δy=10 mm", "de en fr it"),
    ("kb-m-059-q1", "130°; 40", "de en fr it"),
    ("kb-m-059-q1", "40°; 140", "de en fr it"),
    ("kb-m-059-q1", "40; 130 cm", "de en fr it"),
    ("kb-m-260-q2", "3 Schnittpunkte", "de en fr it"),
    ("kb-m-260-q2", "2 Mittelpunkte", "de en fr it"),
    ("kb-m-260-q2", "2 parallele Punkte", "de en fr it"),
    ("kb-m-279-q5", "10 km entfernt", "de en fr it"),
    ("kb-m-279-q5", "10 nautical miles from A", "de en fr it"),
    ("kb-m-279-q5", "10 Seemeilen von A entfernt", "de en fr it"),
    ("kb-m-279-q5", "20 Seemeilen entfernt", "de en fr it"),
    ("kb-m-279-q5", "10 miles from B", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "after 90 hours", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "nach 90 Stunden", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "for 96 hours", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "for 90 days", "de en fr it"),
    ("zap-stoa-zap1-2012-4-v1", "for 90 lamps", "de en fr it"),
    ("zap-stoa-zap1-2025-6b-v1", "for 16 days", "de en fr it"),
    ("zap-stoa-zap1-2025-6b-v1", "after 12 days", "de en fr it"),
    ("zap-stoa-zap1-2025-6b-v1", "for 12 hours", "de en fr it"),
    ("zap-stoa-zap1-2011-4-v1", "for 14 weeks", "de en fr it"),
    ("zap-stoa-zap1-2007-7-v1", "after 90 days", "de en fr it"),
    ("kb-m-101-q3", "x>20", "de en fr it"),
    ("kb-m-101-q3", "x≤20", "de en fr it"),
    ("kb-m-101-q3", "20 km pro Woche", "de en fr it"),
    ("kb-m-101-q3", "x≥21", "de en fr it"),
    ("kb-m-101-q3", "y≥20", "de en fr it"),
    ("kb-m-242-q4", "v≤15", "de en fr it"),
    ("kb-m-242-q4", "v>15", "de en fr it"),
    ("kb-m-242-q4", "t≥15", "de en fr it"),
    ("kb-m-100-q3", "x≥8", "de en fr it"),
    ("kb-m-100-q3", "x<8", "de en fr it"),
    ("kb-m-100-q3", "x≤9", "de en fr it"),
    ("zap-stoa-zap1-2026-4b-v1", "x=14, y=4", "de en fr it"),
    ("zap-stoa-zap1-2026-4b-v1", "x=4, y=4", "de en fr it"),
    ("zap-stoa-zap1-2026-4b-v1", "y=4; x=14", "de en fr it"),
    ("zap-stoa-zap1-d0833-2a-v1", "x=6, y=3", "de en fr it"),
]


@pytest.mark.parametrize(("exercise", "answer", "locales"), RIGHT)
def test_answer_is_right(exercise: str, answer: str, locales: str) -> None:
    for locale in locales.split():
        assert judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


@pytest.mark.parametrize(("exercise", "answer", "locales"), WRONG)
def test_answer_is_wrong(exercise: str, answer: str, locales: str) -> None:
    for locale in locales.split():
        assert not judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


@pytest.mark.parametrize(
    "answer",
    [
        "2^(" * 200 + "3",
        "9^12" + "^12" * 40 + "=5; n=5",
        "√(" * 300 + "4",
        "|" + "6-2" * 300 + "|=4",
        "cos(" * 200 + "0)=0; φ=90°",
        "arccos(" + "(0" * 300 + ")=90°",
        "ω²=" * 300 + "4; ω=2",
        "2^-12" * 200 + "=1",
        "(f(2)-f(1))" * 100 + "=3",
        "10 " + "nautical " * 200 + "away",
    ],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

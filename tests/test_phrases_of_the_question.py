"""The names and the phrases a question gives for its value, and more steps to it
(stoa-backend#772, the seventeenth batch of the second review)."""

import pytest

from stoa.services.answer_judging import judge_challenge
from stoa.services.exercise_localization import localized

EXERCISES = {'kb-m-p121-q3': {'prompt': 'Runde 2.46 auf eine Nachkommastelle.',
                  'correct_answer': '2.5',
                  'explanation': 'Die Hundertstelziffer ist 6, also 5 oder mehr: Die Zehntelziffer '
                                 '4 wird um 1 erhöht. $2.46 \\approx 2.5$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Round 2.46 to one decimal place.',
                                          'correct_answer': '2.5'},
                                   'fr': {'prompt': 'Arrondis 2.46 au dixième.',
                                          'correct_answer': '2.5'},
                                   'it': {'prompt': 'Arrotonda 2.46 a una cifra decimale.',
                                          'correct_answer': '2.5'}}},
 'kb-m-h214-q4': {'prompt': 'Die Summe der ersten $n$ ungeraden positiven Zahlen ist $n^{2}$. Wie '
                            'gross ist $1+3+5+\\ldots+19$?',
                  'correct_answer': '100',
                  'explanation': '$19=2\\cdot 10-1$ ist die 10. ungerade Zahl. Also ist $n=10$, '
                                 'und die Summe beträgt $10^{2}=100$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The sum of the first $n$ positive odd numbers '
                                                    'is $n^{2}$. What is $1+3+5+\\ldots+19$?',
                                          'correct_answer': '100'},
                                   'fr': {'prompt': 'La somme des $n$ premiers nombres impairs '
                                                    'positifs est $n^{2}$. Que vaut '
                                                    '$1+3+5+\\ldots+19$\xa0?',
                                          'correct_answer': '100'},
                                   'it': {'prompt': 'La somma dei primi $n$ numeri dispari '
                                                    'positivi è $n^{2}$. Quanto vale '
                                                    '$1+3+5+\\ldots+19$?',
                                          'correct_answer': '100'}}},
 'kb-m-212-q1': {'prompt': 'Bei einer Bewerbung für eine Lehrstelle zählt die schriftliche Prüfung '
                           '30% und das Vorstellungsgespräch 70%. Lea erreicht in der '
                           'schriftlichen Prüfung 80 Punkte und im Vorstellungsgespräch 90 Punkte. '
                           'Wie viele Punkte beträgt ihr Gesamtergebnis?',
                 'correct_answer': '87',
                 'accepted_answers': ['87 Punkte'],
                 'explanation': 'Gesamtergebnis $= 80\\times 30\\% + 90\\times 70\\% = 24 + 63 = '
                                '87$ Punkte.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In an application for an apprenticeship, the '
                                                   'written test counts 30% and the interview 70%. '
                                                   'Lea scores 80 points in the written test and '
                                                   '90 points in the interview. How many points is '
                                                   'her overall score?',
                                         'correct_answer': '87',
                                         'accepted_answers': ['87 points']},
                                  'fr': {'prompt': 'Pour une candidature à une place '
                                                   "d'apprentissage, l'épreuve écrite compte pour "
                                                   "30% et l'entretien pour 70%. Lea obtient 80 "
                                                   "points à l'épreuve écrite et 90 points à "
                                                   "l'entretien. Combien de points vaut son "
                                                   'résultat global\xa0?',
                                         'correct_answer': '87',
                                         'accepted_answers': ['87 points']},
                                  'it': {'prompt': 'In una candidatura per un posto di tirocinio, '
                                                   'la prova scritta conta il 30% e il colloquio '
                                                   'il 70%. Lea ottiene 80 punti nella prova '
                                                   'scritta e 90 punti nel colloquio. Di quanti '
                                                   'punti è il suo risultato complessivo?',
                                         'correct_answer': '87',
                                         'accepted_answers': ['87 punti']}}},
 'kb-m-255-q4': {'prompt': 'Im Sehnenviereck $ABCD$ ist $\\angle A:\\angle B:\\angle C=3:4:6$. '
                           'Berechne $\\angle D$ (in Grad).',
                 'correct_answer': '100',
                 'accepted_answers': ['100°'],
                 'explanation': '$\\angle A+\\angle C=180^{\\circ}$, also entsprechen 9 Teile '
                                '180°, ein Teil ist 20°; $\\angle B=80^{\\circ}$, also ist '
                                '$\\angle D=180^{\\circ}-80^{\\circ}=100^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the cyclic quadrilateral $ABCD$, $\\angle '
                                                   'A:\\angle B:\\angle C=3:4:6$. Find $\\angle D$ '
                                                   '(in degrees).',
                                         'correct_answer': '100'},
                                  'fr': {'prompt': 'Dans le quadrilatère inscrit $ABCD$, $\\angle '
                                                   'A:\\angle B:\\angle C=3:4:6$. Calcule $\\angle '
                                                   'D$ (en degrés).',
                                         'correct_answer': '100'},
                                  'it': {'prompt': 'Nel quadrilatero inscritto $ABCD$ $\\angle '
                                                   'A:\\angle B:\\angle C=3:4:6$. Calcola $\\angle '
                                                   'D$ (in gradi).',
                                         'correct_answer': '100'}}},
 'kb-zap-stoa-zap1-2022-4-v1': {'prompt': 'Am Schulfest gibt es Muffins. $\\frac{2}{3}$ davon sind '
                                          'Schokoladenmuffins, die übrigen Zitronenmuffins. Von '
                                          'den Schokoladenmuffins werden $\\frac{5}{8}$ verkauft; '
                                          'danach sind noch 9 Schokoladenmuffins übrig. Wie viele '
                                          'Muffins gab es zu Beginn insgesamt?',
                                'correct_answer': '36',
                                'accepted_answers': ['36 Muffins'],
                                'explanation': 'Übrig sind $\\frac{3}{8}$ der Schokoladenmuffins, '
                                               'also 9 Stück: $\\frac{1}{8}$ sind 3, alle '
                                               'Schokoladenmuffins sind 24.\n'
                                               '24 Schokoladenmuffins sind $\\frac{2}{3}$ aller '
                                               'Muffins: $24 : 2 \\cdot 3 = 36$.',
                                'subject_id': 'mathematics',
                                'translations': {'en': {'prompt': 'There are muffins at the school '
                                                                  'fair. $\\frac{2}{3}$ of them '
                                                                  'are chocolate muffins, the rest '
                                                                  'are lemon muffins. '
                                                                  '$\\frac{5}{8}$ of the chocolate '
                                                                  'muffins are sold; after that, 9 '
                                                                  'chocolate muffins are left. How '
                                                                  'many muffins were there '
                                                                  'altogether at the start?',
                                                        'correct_answer': '36',
                                                        'accepted_answers': ['36 muffins']},
                                                 'fr': {'prompt': "À la fête de l'école, il y a "
                                                                  'des muffins. $\\frac{2}{3}$ '
                                                                  "d'entre eux sont des muffins au "
                                                                  'chocolat, les autres des '
                                                                  'muffins au citron. On vend '
                                                                  '$\\frac{5}{8}$ des muffins au '
                                                                  'chocolat\xa0; ensuite, il reste '
                                                                  '9 muffins au chocolat. Combien '
                                                                  'de muffins y avait-il en tout '
                                                                  'au début\xa0?',
                                                        'correct_answer': '36',
                                                        'accepted_answers': ['36 muffins']},
                                                 'it': {'prompt': 'Alla festa della scuola ci sono '
                                                                  'dei muffin. $\\frac{2}{3}$ sono '
                                                                  'muffin al cioccolato, gli altri '
                                                                  'muffin al limone. Dei muffin al '
                                                                  'cioccolato se ne vendono '
                                                                  '$\\frac{5}{8}$; dopo restano '
                                                                  'ancora 9 muffin al cioccolato. '
                                                                  "Quanti muffin c'erano in tutto "
                                                                  "all'inizio?",
                                                        'correct_answer': '36',
                                                        'accepted_answers': ['36 muffin']}}},
 'zap-stoa-zap1-2008-3b-v1': {'prompt': 'Ein Motorboot wiegt mit einem zu $\\frac{1}{6}$ gefüllten '
                                        'Tank 418 kg. Ist der Tank zu $\\frac{5}{6}$ gefüllt, '
                                        'wiegt es 434 kg.\n'
                                        '\n'
                                        'Der Tank fasst 30 Liter. Wie viele Kilogramm wiegt ein '
                                        'Liter Treibstoff?',
                              'correct_answer': '0.8',
                              'accepted_answers': ['0.8 kg',
                                                   '0.8 Kilogramm',
                                                   '4/5',
                                                   '4/5 kg',
                                                   '24/30',
                                                   '12/15',
                                                   '8/10'],
                              'explanation': '$\\frac{4}{6}$ des Tankinhalts wiegen $434 - 418 = '
                                             '16$ kg, der volle Tank also $16 : 4 \\cdot 6 = 24$ '
                                             'kg.\n'
                                             '$24$ kg $: 30 = 0.8$ kg pro Liter.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'With its tank $\\frac{1}{6}$ '
                                                                'full, a motorboat weighs 418 kg. '
                                                                'With the tank $\\frac{5}{6}$ '
                                                                'full, it weighs 434 kg.\n'
                                                                '\n'
                                                                'The tank holds 30 litres. How '
                                                                'many kilograms does one litre of '
                                                                'fuel weigh?',
                                                      'correct_answer': '0.8',
                                                      'accepted_answers': ['0.8 kg',
                                                                           '0.8 kilograms',
                                                                           '4/5']},
                                               'fr': {'prompt': 'Avec un réservoir rempli au '
                                                                '$\\frac{1}{6}$, un bateau à '
                                                                'moteur pèse 418 kg. Si le '
                                                                'réservoir est rempli aux '
                                                                '$\\frac{5}{6}$, il pèse 434 kg.\n'
                                                                '\n'
                                                                'Le réservoir contient 30 litres. '
                                                                'Combien de kilogrammes pèse un '
                                                                'litre de carburant\xa0?',
                                                      'correct_answer': '0.8',
                                                      'accepted_answers': ['0.8 kg',
                                                                           '0.8 kilogramme',
                                                                           '4/5']},
                                               'it': {'prompt': 'Con il serbatoio pieno per '
                                                                '$\\frac{1}{6}$, un motoscafo pesa '
                                                                '418 kg. Se il serbatoio è pieno '
                                                                'per $\\frac{5}{6}$, pesa 434 kg.\n'
                                                                '\n'
                                                                'Il serbatoio contiene 30 litri. '
                                                                'Quanti chilogrammi pesa un litro '
                                                                'di carburante?',
                                                      'correct_answer': '0.8',
                                                      'accepted_answers': ['0.8 kg',
                                                                           '0.8 chilogrammi',
                                                                           '4/5']}}},
 'kb-m-h241-q1': {'prompt': '$(a+b)^{5}$ wird nach fallenden Potenzen von $a$ geordnet. Wie gross '
                            'ist der Binomialkoeffizient des 3. Terms?',
                  'correct_answer': '10',
                  'explanation': 'Der 3. Term gehört zu $k = 2$: $C(5,2) = 10$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$(a+b)^{5}$ is written in descending powers '
                                                    'of $a$. What is the binomial coefficient of '
                                                    'the 3rd term?',
                                          'correct_answer': '10'},
                                   'fr': {'prompt': 'On ordonne $(a+b)^{5}$ selon les puissances '
                                                    'décroissantes de $a$. Quel est le coefficient '
                                                    'binomial du 3e terme\xa0?',
                                          'correct_answer': '10'},
                                   'it': {'prompt': 'Si ordina $(a+b)^{5}$ secondo le potenze '
                                                    'decrescenti di $a$. Qual è il coefficiente '
                                                    'binomiale del 3° termine?',
                                          'correct_answer': '10'}}},
 'kb-p-h120-q1': {'prompt': 'Ein Teilchen mit der Ladung $5\\times 10^{-6}$ C fliegt mit 400 m/s '
                            'senkrecht in ein homogenes Magnetfeld der Flussdichte 0.5 T. Wie '
                            'viele N beträgt die Lorentzkraft auf das Teilchen? (nur Zahl)',
                  'correct_answer': '0.001',
                  'accepted_answers': ['0.001 N',
                                       '1×10⁻³',
                                       '1×10⁻³ N',
                                       '1*10^-3',
                                       '1e-3',
                                       '1×10^-3',
                                       '1·10^-3',
                                       '10^-3',
                                       '1×10^-3 N'],
                  'explanation': '$f = qvB = 5\\times 10^{-6} \\times 400 \\times 0.5 = 1\\times '
                                 '10^{-3}\\,\\text{N} = 0.001$ N.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A particle with a charge of $5\\times '
                                                    '10^{-6}$ C enters a uniform magnetic field of '
                                                    'flux density 0.5 T at right angles with a '
                                                    'speed of 400 m/s. What is the Lorentz force '
                                                    'on it in N? (number only)',
                                          'correct_answer': '0.001'},
                                   'fr': {'prompt': 'Une particule de charge $5\\times 10^{-6}$ C '
                                                    'entre perpendiculairement à 400 m/s dans un '
                                                    'champ magnétique uniforme de 0.5 T. Combien '
                                                    "de N vaut la force de Lorentz qu'elle "
                                                    'subit\xa0? (nombre seulement)',
                                          'correct_answer': '0.001'},
                                   'it': {'prompt': 'Una particella con carica $5\\times 10^{-6}$ '
                                                    'C entra perpendicolarmente a 400 m/s in un '
                                                    'campo magnetico uniforme di 0.5 T. Quanti N '
                                                    'vale la forza di Lorentz su di essa? (solo il '
                                                    'numero)',
                                          'correct_answer': '0.001'}}},
 'kb-p-h086-q1': {'prompt': 'Ein homogenes Magnetfeld hat die Flussdichte 0.5 T. Eine Spule mit '
                            'der Fläche 0.04 m² steht senkrecht zum Feld. Wie gross ist der '
                            'magnetische Fluss durch die Spule in Wb? (nur den Zahlenwert)',
                  'correct_answer': '0.02',
                  'accepted_answers': ['0.02 Wb'],
                  'explanation': '$\\Phi = BA = 0.5 \\times 0.04 = 0.02$ Wb.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A uniform magnetic field has a flux density '
                                                    'of 0.5 T. A coil of area 0.04 m² is '
                                                    'perpendicular to the field. What is the '
                                                    'magnetic flux through the coil in Wb? (number '
                                                    'only)',
                                          'correct_answer': '0.02'},
                                   'fr': {'prompt': 'Un champ magnétique uniforme a une induction '
                                                    'de 0.5 T. Une bobine de surface 0.04 m² est '
                                                    'perpendiculaire au champ. Quel est le flux '
                                                    'magnétique à travers la bobine en Wb\xa0? '
                                                    '(valeur numérique seulement)',
                                          'correct_answer': '0.02'},
                                   'it': {'prompt': "Un campo magnetico uniforme ha un'induzione "
                                                    'di 0.5 T. Una bobina di area 0.04 m² è '
                                                    'perpendicolare al campo. Qual è il flusso '
                                                    'magnetico attraverso la bobina in Wb? (solo '
                                                    'il valore numerico)',
                                          'correct_answer': '0.02'}}},
 'kb-m-h094-q2': {'prompt': 'Eine Rampe ist 3 m hoch und hat einen Neigungswinkel von 30°. Wie '
                            'viele Meter ist die schräge Fläche lang?',
                  'correct_answer': '6',
                  'accepted_answers': ['6 m'],
                  'explanation': '$\\sin 30^{\\circ} = \\text{Höhe} : \\text{Länge der schrägen '
                                 'Fläche}$, also Länge $= 3 : \\sin 30^{\\circ} = 3 : 0.5 = 6$ m.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A ramp is 3 m high and has an angle of '
                                                    'inclination of 30°. How many metres long is '
                                                    'the sloping surface?',
                                          'correct_answer': '6'},
                                   'fr': {'prompt': 'Une rampe a une hauteur de 3 m et un angle '
                                                    "d'inclinaison de 30°. Combien de mètres "
                                                    'mesure la surface inclinée\xa0?',
                                          'correct_answer': '6'},
                                   'it': {'prompt': 'Una rampa è alta 3 m e ha un angolo di '
                                                    'inclinazione di 30°. Quanti metri è lunga la '
                                                    'superficie inclinata?',
                                          'correct_answer': '6'}}},
 'kb-m-h087-q3': {'prompt': '$a=(3, 1)$, $b=(-3, -7)$. Welchen Betrag hat $a-b$?',
                  'correct_answer': '10',
                  'explanation': '$a-b=(3-(-3), 1-(-7))=(6, 8)$. Betrag: '
                                 '$\\sqrt{6^{2}+8^{2}}=\\sqrt{100}=10$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$a=(3, 1)$, $b=(-3, -7)$. What is the '
                                                    'magnitude of $a-b$?',
                                          'correct_answer': '10'},
                                   'fr': {'prompt': '$a=(3 ; 1)$, $b=(-3 ; -7)$. Quelle est la '
                                                    'norme de $a-b$\xa0?',
                                          'correct_answer': '10'},
                                   'it': {'prompt': '$a=(3; 1)$, $b=(-3; -7)$. Qual è il modulo di '
                                                    '$a-b$?',
                                          'correct_answer': '10'}}},
 'kb-m-h138-q1': {'prompt': '$A$ und $B$ sind unvereinbar, $P(A)=\\frac{1}{4}$, '
                            '$P(B)=\\frac{1}{5}$. Wie gross ist $P(A\\cup B)$?',
                  'correct_answer': '9/20',
                  'accepted_answers': ['0.45', '45%', '45 %', '18/40'],
                  'explanation': 'Bei unvereinbaren Ereignissen addiert man: '
                                 '$\\frac{1}{4}+\\frac{1}{5}=\\frac{9}{20}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$A$ and $B$ are mutually exclusive, '
                                                    '$P(A)=\\frac{1}{4}$, $P(B)=\\frac{1}{5}$. '
                                                    'What is $P(A\\cup B)$?',
                                          'correct_answer': '9/20'},
                                   'fr': {'prompt': '$A$ et $B$ sont incompatibles, '
                                                    '$P(A)=\\frac{1}{4}$, $P(B)=\\frac{1}{5}$. Que '
                                                    'vaut $P(A\\cup B)$\xa0?',
                                          'correct_answer': '9/20'},
                                   'it': {'prompt': '$A$ e $B$ sono incompatibili, '
                                                    '$P(A)=\\frac{1}{4}$, $P(B)=\\frac{1}{5}$. '
                                                    'Quanto vale $P(A\\cup B)$?',
                                          'correct_answer': '9/20'}}},
 'kb-m-h097-q2': {'prompt': 'Wie gross ist der Imaginärteil der komplexen Zahl $3 - 2i$?',
                  'correct_answer': '-2',
                  'explanation': 'Der Imaginärteil ist die reelle Zahl vor $i$, hier $-2$ und '
                                 'nicht $-2i$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the imaginary part of the complex '
                                                    'number $3 - 2i$?',
                                          'correct_answer': '-2'},
                                   'fr': {'prompt': 'Quelle est la partie imaginaire du nombre '
                                                    'complexe $3 - 2i$\xa0?',
                                          'correct_answer': '-2'},
                                   'it': {'prompt': 'Qual è la parte immaginaria del numero '
                                                    'complesso $3 - 2i$?',
                                          'correct_answer': '-2'}}},
 'kb-m-h103-q1': {'prompt': 'Wie gross ist der Realteil von $\\frac{4+6i}{2}$?',
                  'correct_answer': '2',
                  'explanation': 'Real- und Imaginärteil werden beide durch 2 geteilt, der '
                                 'Realteil ist 2.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the real part of $\\frac{4+6i}{2}$?',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': 'Quelle est la partie réelle de '
                                                    '$\\frac{4+6i}{2}$\xa0?',
                                          'correct_answer': '2'},
                                   'it': {'prompt': 'Qual è la parte reale di $\\frac{4+6i}{2}$?',
                                          'correct_answer': '2'}}},
 'kb-m-h075-q1': {'prompt': 'Was ist das Maximum von $y=2\\sin x$?',
                  'correct_answer': '2',
                  'accepted_answers': ['y=2'],
                  'explanation': '$A=2>0$, das Maximum ist die Amplitude 2.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the maximum of $y=2\\sin x$?',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': 'Quel est le maximum de $y=2\\sin x$\xa0?',
                                          'correct_answer': '2'},
                                   'it': {'prompt': 'Qual è il massimo di $y=2\\sin x$?',
                                          'correct_answer': '2'}}},
 'kb-m-h076-q3': {'prompt': 'Welchen grössten Wert nimmt die Funktion $y=3\\cdot\\sin '
                            '\\left(2x+\\frac{\\pi}{4}\\right)+1$ an?',
                  'correct_answer': '4',
                  'accepted_answers': ['y=4'],
                  'explanation': 'Der Sinus schwankt zwischen $-1$ und 1. Mit der Amplitude 3 und '
                                 'der Verschiebung um $+1$ ist der grösste Wert $3\\cdot 1+1=4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the largest value of the function '
                                                    '$y=3\\cdot\\sin '
                                                    '\\left(2x+\\frac{\\pi}{4}\\right)+1$?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['y=4']},
                                   'fr': {'prompt': 'Quelle est la plus grande valeur prise par la '
                                                    'fonction $y=3\\cdot\\sin '
                                                    '\\left(2x+\\frac{\\pi}{4}\\right)+1$\xa0?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['y=4']},
                                   'it': {'prompt': 'Qual è il valore massimo della funzione '
                                                    '$y=3\\cdot\\sin '
                                                    '\\left(2x+\\frac{\\pi}{4}\\right)+1$?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['y=4']}}},
 'kb-m-134-q5': {'prompt': 'Die Strecke $AB$ ist 6 cm lang. Der Punkt $P$ liegt auf der '
                           'Mittelsenkrechten von $AB$, und $PA=5$ cm. Wie weit ist $P$ von der '
                           'Geraden $AB$ entfernt? (in cm)',
                 'correct_answer': '4',
                 'accepted_answers': ['4 cm'],
                 'explanation': 'Sei $M$ der Fusspunkt, dann $AM=3$, $PM\\perp AB$, '
                                '$PM=\\sqrt{5^{2}-3^{2}}=4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Segment $AB=6$ cm. Point $P$ lies on the '
                                                   'perpendicular bisector of $AB$ and $PA=5$ cm. '
                                                   'Find the distance from $P$ to line $AB$. (in '
                                                   'cm)',
                                         'correct_answer': '4'},
                                  'fr': {'prompt': 'Le segment $AB$ mesure 6 cm. Le point $P$ est '
                                                   'sur la médiatrice de $AB$ et $PA=5$ cm. '
                                                   'Calcule la distance de $P$ à la droite $AB$. '
                                                   '(en cm)',
                                         'correct_answer': '4'},
                                  'it': {'prompt': 'Il segmento $AB$ misura 6 cm. Il punto $P$ sta '
                                                   "sull'asse di $AB$ e $PA=5$ cm. Calcola la "
                                                   'distanza di $P$ dalla retta $AB$. (in cm)',
                                         'correct_answer': '4'}}},
 'kb-m-135-q4': {'prompt': 'Im Rechteck $ABCD$ ist $AB=6$ und $BC=8$. Das Rechteck wird an der '
                           "Geraden $AB$ gespiegelt; $C'$ ist das Bild von $C$. Wie gross ist der "
                           "Abstand zwischen $C$ und $C'$?",
                 'correct_answer': '16',
                 'explanation': '$C$ ist von der Geraden $AB$ so weit entfernt wie $BC=8$, und '
                                "$CC'\\perp AB$, also $CC'=2\\times 8=16$.",
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In rectangle $ABCD$, $AB=6$ and $BC=8$. The '
                                                   "rectangle is reflected in line $AB$, and $C'$ "
                                                   'is the image of $C$. Find the distance between '
                                                   "$C$ and $C'$.",
                                         'correct_answer': '16'},
                                  'fr': {'prompt': 'Dans le rectangle $ABCD$, $AB=6$ et $BC=8$. On '
                                                   'construit le symétrique du rectangle par '
                                                   "rapport à la droite $AB$\xa0; $C'$ est le "
                                                   'symétrique de $C$. Calcule la distance entre '
                                                   "$C$ et $C'$.",
                                         'correct_answer': '16'},
                                  'it': {'prompt': 'Nel rettangolo $ABCD$, $AB=6$ e $BC=8$. Si '
                                                   'costruisce il simmetrico del rettangolo '
                                                   "rispetto alla retta $AB$; $C'$ è il simmetrico "
                                                   "di $C$. Calcola la distanza tra $C$ e $C'$.",
                                         'correct_answer': '16'}}},
 'kb-p-h014-q3': {'prompt': 'Ein Körper mit der Masse 22 kg auf waagrechtem Boden wird von einer '
                            'Zugkraft von 100 N, die unter 37° zur Horizontalen schräg nach oben '
                            'wirkt, gleichförmig geradlinig bewegt. $g = 10$ m/s², $\\sin '
                            '37^{\\circ} = 0.6$, $\\cos 37^{\\circ} = 0.8$. Wie gross ist die '
                            'Gleitreibungszahl zwischen Körper und Boden? (nur Zahlenwert)',
                  'correct_answer': '0.5',
                  'accepted_answers': ['1/2'],
                  'explanation': 'Senkrecht: $N = mg - F \\sin 37^{\\circ} = 220 - 60 = 160$ N; '
                                 'waagrecht: $f = F \\cos 37^{\\circ} = 80$ N; $\\mu = '
                                 '\\frac{f}{N} = \\frac{80}{160} = 0.5$. Wer fälschlich $N = mg = '
                                 '220$ N setzt, erhält $\\mu \\approx 0.36$.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A 22 kg body on level ground is pulled by a '
                                                    '100 N force directed upward at 37° to the '
                                                    'horizontal and moves in a straight line at '
                                                    'constant speed. $g = 10$ m/s², $\\sin '
                                                    '37^{\\circ} = 0.6$, $\\cos 37^{\\circ} = '
                                                    '0.8$. What is the coefficient of kinetic '
                                                    'friction between body and ground? (number '
                                                    'only)',
                                          'correct_answer': '0.5'},
                                   'fr': {'prompt': 'Un corps de 22 kg posé sur un sol horizontal '
                                                    'est tiré par une force de 100 N dirigée vers '
                                                    "le haut à 37° de l'horizontale et se déplace "
                                                    'en ligne droite à vitesse constante. $g = 10$ '
                                                    'm/s², $\\sin 37^{\\circ} = 0.6$, $\\cos '
                                                    '37^{\\circ} = 0.8$. Quel est le coefficient '
                                                    'de frottement cinétique entre le corps et le '
                                                    'sol\xa0? (valeur numérique seulement)',
                                          'correct_answer': '0.5'},
                                   'it': {'prompt': 'Un corpo di 22 kg su un pavimento orizzontale '
                                                    'è tirato da una forza di 100 N diretta verso '
                                                    "l'alto a 37° rispetto all'orizzontale e si "
                                                    'muove di moto rettilineo uniforme. $g = 10$ '
                                                    'm/s², $\\sin 37^{\\circ} = 0.6$, $\\cos '
                                                    '37^{\\circ} = 0.8$. Quanto vale il '
                                                    'coefficiente di attrito dinamico tra corpo e '
                                                    'pavimento? (solo il valore numerico)',
                                          'correct_answer': '0.5'}}},
 'kb-p-h094-q4': {'prompt': 'Überprüfung der Impulserhaltung mit dem waagrechten Wurf: Die '
                            'einfallende Kugel $(m_{1})$ rollt eine Rinne hinunter und stösst am '
                            'waagrechten Rinnenende zentral auf die ruhende Kugel $(m_{2})$. $O$ '
                            'liegt senkrecht unter dem Stosspunkt; $P$ ist der Landepunkt der '
                            'einfallenden Kugel ohne Stoss, $M$ ihr Landepunkt nach dem Stoss, $N$ '
                            'der Landepunkt der gestossenen Kugel. $m_{1} = 30$ g, $m_{2} = 10$ g, '
                            '$OP = 25.0$ cm, $OM = 15.0$ cm. Wie viele cm muss die Wurfweite ON '
                            'der gestossenen Kugel betragen, wenn der Impuls erhalten bleibt? (nur '
                            'Zahl)',
                  'correct_answer': '30',
                  'accepted_answers': ['30 cm'],
                  'explanation': 'Alle Kugeln fallen aus derselben Höhe gleich lang, also sind die '
                                 'Wurfweiten proportional zu den Geschwindigkeiten. $m_{1}\\cdot '
                                 'OP = m_{1}\\cdot OM + m_{2}\\cdot ON$, $ON = \\frac{m_{1}(OP - '
                                 'OM)}{m_{2}} = 30 \\times \\frac{25.0 - 15.0}{10} = 30$ cm. '
                                 'Werden die Massen in g angegeben, muss man nicht umrechnen, '
                                 'solange beide Seiten dieselbe Einheit haben.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Testing conservation of momentum with the '
                                                    'projectile method: the incident ball '
                                                    '$(m_{1})$ rolls down a chute and hits the '
                                                    'ball at rest $(m_{2})$ head-on at the '
                                                    'horizontal end of the chute. $O$ is directly '
                                                    'below the point of collision; $P$ is where '
                                                    'the incident ball lands without a collision, '
                                                    '$M$ where it lands after the collision, $N$ '
                                                    'where the target ball lands. $m_{1} = 30$ g, '
                                                    '$m_{2} = 10$ g, $OP = 25.0$ cm, $OM = 15.0$ '
                                                    'cm. If momentum is conserved, how many cm '
                                                    'should the range ON of the target ball be? '
                                                    '(number only)',
                                          'correct_answer': '30'},
                                   'fr': {'prompt': 'Vérification de la conservation de la '
                                                    'quantité de mouvement par le tir '
                                                    'horizontal\xa0: la bille incidente $(m_{1})$ '
                                                    'descend une goulotte et heurte de front, à '
                                                    "l'extrémité horizontale de la goulotte, la "
                                                    'bille cible au repos $(m_{2})$. $O$ se trouve '
                                                    'à la verticale sous le point de choc\xa0; $P$ '
                                                    'est le point de chute de la bille incidente '
                                                    'sans choc, $M$ son point de chute après le '
                                                    'choc, $N$ celui de la bille cible. $m_{1} = '
                                                    '30$ g, $m_{2} = 10$ g, $OP = 25.0$ cm, $OM = '
                                                    '15.0$ cm. Si la quantité de mouvement est '
                                                    'conservée, combien de cm doit valoir la '
                                                    'portée ON de la bille cible\xa0? (nombre '
                                                    'seulement)',
                                          'correct_answer': '30'},
                                   'it': {'prompt': 'Verifica della conservazione della quantità '
                                                    'di moto con il lancio orizzontale: la pallina '
                                                    'incidente $(m_{1})$ scende lungo una guida e '
                                                    "urta frontalmente, all'estremità orizzontale "
                                                    'della guida, la pallina bersaglio ferma '
                                                    '$(m_{2})$. $O$ si trova sulla verticale sotto '
                                                    "il punto d'urto; $P$ è il punto in cui "
                                                    'atterra la pallina incidente senza urto, $M$ '
                                                    "quello in cui atterra dopo l'urto, $N$ quello "
                                                    'della pallina bersaglio. $m_{1} = 30$ g, '
                                                    '$m_{2} = 10$ g, $OP = 25.0$ cm, $OM = 15.0$ '
                                                    'cm. Se la quantità di moto si conserva, '
                                                    'quanti cm deve valere la gittata ON della '
                                                    'pallina bersaglio? (solo il numero)',
                                          'correct_answer': '30'}}},
 'kb-m-h134-q1': {'prompt': 'Eine faire Münze wird 2-mal geworfen. Wie viele Ergebnisse gibt es?',
                  'correct_answer': '4',
                  'accepted_answers': ['4 Ergebnisse'],
                  'explanation': 'Jeder Wurf hat 2 Möglichkeiten (Kopf oder Zahl), zusammen 4: KK, '
                                 'KZ, ZK, ZZ.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A fair coin is tossed 2 times. How many '
                                                    'outcomes are there?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['4 outcomes']},
                                   'fr': {'prompt': 'On lance 2 fois une pièce équilibrée. Combien '
                                                    "y a-t-il d'issues\xa0?",
                                          'correct_answer': '4',
                                          'accepted_answers': ['4 issues']},
                                   'it': {'prompt': 'Si lancia 2 volte una moneta equilibrata. '
                                                    'Quanti esiti ci sono?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['4 esiti']}}},
 'kb-m-h231-q2': {'prompt': 'Von $A$ nach $B$ führen 2 Wege, von $B$ nach $C$ führen 3 Wege. Auf '
                            'wie viele Arten kommt man von $A$ über $B$ nach $C$?',
                  'correct_answer': '6',
                  'accepted_answers': ['6 Arten', '6 Wege'],
                  'explanation': 'Zwei Schritte, also multiplizieren: $2\\times 3=6$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'There are 2 roads from $A$ to $B$ and 3 roads '
                                                    'from $B$ to $C$. In how many ways can you go '
                                                    'from $A$ to $C$ via $B$?',
                                          'correct_answer': '6',
                                          'accepted_answers': ['6 ways', '6 routes']},
                                   'fr': {'prompt': 'Il y a 2 chemins de $A$ à $B$ et 3 chemins de '
                                                    '$B$ à $C$. De combien de façons peut-on aller '
                                                    'de $A$ à $C$ en passant par $B$\xa0?',
                                          'correct_answer': '6',
                                          'accepted_answers': ['6 façons', '6 chemins']},
                                   'it': {'prompt': 'Ci sono 2 strade da $A$ a $B$ e 3 strade da '
                                                    '$B$ a $C$. In quanti modi si può andare da '
                                                    '$A$ a $C$ passando per $B$?',
                                          'correct_answer': '6',
                                          'accepted_answers': ['6 modi', '6 percorsi']}}},
 'kb-m-h038-q3': {'prompt': 'Ein Zug fährt mit konstanter Geschwindigkeit von Bahnhof $A$ weg. Um '
                            '9.00 Uhr ist er 30 km von $A$ entfernt, um 11.00 Uhr 150 km. Wie '
                            'viele Kilometer ist er um 12.30 Uhr von $A$ entfernt?',
                  'correct_answer': '240',
                  'accepted_answers': ['240 km', '240km'],
                  'explanation': 'In 2 Stunden legt der Zug $150-30=120$ km zurück, also 60 km pro '
                                 'Stunde. Mit $t$ in Stunden ab 9.00 Uhr gilt $s(t)=30+60t$. Um '
                                 '12.30 Uhr ist $t=3.5$: $s(3.5)=30+60\\times 3.5=240$. Der Zug '
                                 'ist 240 km von $A$ entfernt.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A train travels away from station $A$ at '
                                                    'constant speed. At 9:00 it is 30 km from $A$, '
                                                    'at 11:00 it is 150 km from $A$. How many '
                                                    'kilometres from $A$ is it at 12:30?',
                                          'correct_answer': '240'},
                                   'fr': {'prompt': "Un train s'éloigne de la gare $A$ à vitesse "
                                                    'constante. À 9 h 00, il est à 30 km de $A$, à '
                                                    '11 h 00 à 150 km. À combien de kilomètres de '
                                                    '$A$ se trouve-t-il à 12 h 30\xa0?',
                                          'correct_answer': '240'},
                                   'it': {'prompt': 'Un treno si allontana dalla stazione $A$ a '
                                                    'velocità costante. Alle 9.00 è a 30 km da '
                                                    '$A$, alle 11.00 a 150 km. A quanti chilometri '
                                                    'da $A$ si trova alle 12.30?',
                                          'correct_answer': '240'}}},
 'kb-m-209-q4': {'prompt': 'Hallenbad: ohne Abo kostet jeder Eintritt 10 Fr.; mit Abo zahlt man '
                           'einmal 50 Fr. und danach 5 Fr. pro Eintritt. Ab wie vielen Besuchen '
                           'ist das Abo insgesamt günstiger?',
                 'correct_answer': '11',
                 'accepted_answers': ['11 Besuche', '11 Besuchen'],
                 'explanation': 'Mit Abo kostet es $50+5x$, ohne Abo $10x$. Aus $50+5x<10x$ folgt '
                                '$x>10$; bei $x=10$ sind beide gleich teuer, also mindestens 11 '
                                'Besuche.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Swimming pool: without a pass each visit costs '
                                                   '10 CHF; with a pass you pay 50 CHF once and '
                                                   'then 5 CHF per visit. From how many visits is '
                                                   'the pass cheaper overall?',
                                         'correct_answer': '11',
                                         'accepted_answers': ['11 visits']},
                                  'fr': {'prompt': 'Piscine\xa0: sans abonnement, chaque entrée '
                                                   'coûte 10 Fr.\xa0; avec abonnement, on paie une '
                                                   'fois 50 Fr., puis 5 Fr. par entrée. À partir '
                                                   "de combien d'entrées l'abonnement revient-il "
                                                   'moins cher au total\xa0?',
                                         'correct_answer': '11',
                                         'accepted_answers': ['11 visites']},
                                  'it': {'prompt': 'Piscina: senza abbonamento ogni ingresso costa '
                                                   "10 Fr.; con l'abbonamento si pagano una volta "
                                                   '50 Fr. e poi 5 Fr. per ingresso. Da quanti '
                                                   "ingressi l'abbonamento conviene in totale?",
                                         'correct_answer': '11',
                                         'accepted_answers': ['11 visite']}}},
 'kb-m-302-q2': {'prompt': '4 zufällig ausgewählte Schülerinnen und Schüler wiegen (kg) 45, 50, '
                           '52, 53. Schätze mit dem Stichprobenmittelwert das mittlere Gewicht der '
                           'Gesamtheit in kg.',
                 'correct_answer': '50',
                 'accepted_answers': ['50 kg'],
                 'explanation': 'Stichprobenmittelwert$=(45+50+52+53):4=200:4=50$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '4 students chosen at random weigh (kg) 45, 50, '
                                                   '52, 53. Use the sample mean to estimate the '
                                                   'mean weight of the population in kg.',
                                         'correct_answer': '50'},
                                  'fr': {'prompt': '4 élèves choisis au hasard pèsent (kg) 45, 50, '
                                                   '52, 53. Estime avec la moyenne de '
                                                   "l'échantillon la masse moyenne de la "
                                                   'population, en kg.',
                                         'correct_answer': '50'},
                                  'it': {'prompt': '4 allievi scelti a caso pesano (kg) 45, 50, '
                                                   '52, 53. Stima con la media campionaria il peso '
                                                   'medio della popolazione in kg.',
                                         'correct_answer': '50'}}},
 'kb-p-074-q2': {'prompt': 'Ein Stromzähler zeigt am Monatsanfang 1235.6 kWh und am Monatsende '
                           '1335.6 kWh. Eine Kilowattstunde kostet 0.30 Fr. Wie viele Franken '
                           'kostet der Strom in diesem Monat? (nur Zahl)',
                 'correct_answer': '30',
                 'accepted_answers': ['30 Fr.',
                                      'Fr. 30',
                                      '30 CHF',
                                      'CHF 30',
                                      '30 Franken',
                                      '30 francs',
                                      '30 franchi'],
                 'explanation': 'Verbrauch = Stand am Monatsende − Stand am Monatsanfang $= 1335.6 '
                                '- 1235.6 = 100$ kWh. Kosten $= 100\\,\\text{kWh} \\times '
                                '0.30\\,\\text{Fr./kWh} = 30$ Fr.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'An electricity meter reads 1235.6 kWh at the '
                                                   'start of the month and 1335.6 kWh at the end. '
                                                   'One kilowatt-hour costs 0.30 CHF. How many '
                                                   'francs does the electricity cost this month? '
                                                   '(number only)',
                                         'correct_answer': '30',
                                         'accepted_answers': ['30 Swiss francs']},
                                  'fr': {'prompt': 'Un compteur électrique indique 1235.6 kWh en '
                                                   'début de mois et 1335.6 kWh en fin de mois. Un '
                                                   'kilowattheure coûte 0.30 Fr. Combien de francs '
                                                   "coûte l'électricité ce mois-ci\xa0? (nombre "
                                                   'seulement)',
                                         'correct_answer': '30',
                                         'accepted_answers': ['30 francs suisses']},
                                  'it': {'prompt': 'Un contatore elettrico segna 1235.6 kWh a '
                                                   'inizio mese e 1335.6 kWh a fine mese. Un '
                                                   'chilowattora costa 0.30 Fr. Quanti franchi '
                                                   "costa l'elettricità questo mese? (solo il "
                                                   'numero)',
                                         'correct_answer': '30',
                                         'accepted_answers': ['30 franchi svizzeri']}}},
 'kb-m-133-q3': {'prompt': 'Der Punkt $P$ liegt auf der Mittelsenkrechten der Strecke $AB$, '
                           '$PA=2x+1$, $PB=3x-4$. Bestimme $x$.',
                 'correct_answer': '5',
                 'accepted_answers': ['x=5'],
                 'explanation': 'Ein Punkt auf der Mittelsenkrechten ist von beiden Endpunkten '
                                'gleich weit entfernt: $2x+1=3x-4$, also $x=5$ (dann ist '
                                '$PA=PB=11$).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Point $P$ lies on the perpendicular bisector '
                                                   'of segment $AB$, $PA=2x+1$, $PB=3x-4$. Find '
                                                   '$x$.',
                                         'correct_answer': '5'},
                                  'fr': {'prompt': 'Le point $P$ est sur la médiatrice du segment '
                                                   '$AB$, $PA=2x+1$, $PB=3x-4$. Trouve $x$.',
                                         'correct_answer': '5'},
                                  'it': {'prompt': "Il punto $P$ sta sull'asse del segmento $AB$, "
                                                   '$PA=2x+1$, $PB=3x-4$. Trova $x$.',
                                         'correct_answer': '5'}}},
 'kb-m-282-q3': {'prompt': 'Die Strecke $AB$ ist 10 cm lang und bildet mit der Bildebene einen '
                           'Winkel von 60°; die Projektionsstrahlen stehen senkrecht auf der '
                           'Bildebene. Berechne die Länge der Orthogonalprojektion von $AB$. '
                           '(Einheit: cm)',
                 'correct_answer': '5',
                 'accepted_answers': ['5 cm'],
                 'explanation': 'Länge der Projektion$=AB\\times\\cos '
                                '60^{\\circ}=10\\times\\frac{1}{2}=5$ cm.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Segment $AB$ is 10 cm long and makes an angle '
                                                   'of 60° with the projection plane; the '
                                                   'projecting lines are perpendicular to the '
                                                   'plane. Find the length of the orthogonal '
                                                   'projection of $AB$. (Unit: cm)',
                                         'correct_answer': '5'},
                                  'fr': {'prompt': 'Le segment $AB$ mesure 10 cm et forme un angle '
                                                   'de 60° avec le plan de projection\xa0; les '
                                                   'droites de projection sont perpendiculaires au '
                                                   'plan. Calcule la longueur de la projection '
                                                   'orthogonale de $AB$. (Unité\xa0: cm)',
                                         'correct_answer': '5'},
                                  'it': {'prompt': 'Il segmento $AB$ è lungo 10 cm e forma un '
                                                   'angolo di 60° con il piano di proiezione; le '
                                                   'rette proiettanti sono perpendicolari al '
                                                   'piano. Calcola la lunghezza della proiezione '
                                                   'ortogonale di $AB$. (Unità: cm)',
                                         'correct_answer': '5'}}},
 'kb-m-h144-q4': {'prompt': '$A(0, 0, 0)$, $B(0, 3, 0)$. Wie gross ist die $y$-Koordinate des '
                            'Vektors, der zur gerichteten Strecke $AB$ gehört?',
                  'correct_answer': '3',
                  'explanation': '$y$-Koordinate des Endpunkts minus $y$-Koordinate des '
                                 'Anfangspunkts: $3-0=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$A(0, 0, 0)$, $B(0, 3, 0)$. What is the '
                                                    '$y$-coordinate of the vector given by the '
                                                    'directed segment $AB$?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': '$A(0 ; 0 ; 0)$, $B(0 ; 3 ; 0)$. Quelle est '
                                                    "l'ordonnée du vecteur représenté par le "
                                                    'segment orienté $AB$\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': "$A(0; 0; 0)$, $B(0; 3; 0)$. Qual è l'ordinata "
                                                    'del vettore rappresentato dal segmento '
                                                    'orientato $AB$?',
                                          'correct_answer': '3'}}},
 'kb-m-005-q4': {'prompt': 'Auf der Zahlengeraden steht der Punkt $A$ für $-3$, der Punkt $B$ '
                           'liegt rechts vom Nullpunkt, und $A$ und $B$ sind 5 voneinander '
                           'entfernt. Für welche Zahl steht der Mittelpunkt der Strecke $AB$? (Als '
                           'gekürzten Bruch oder als Dezimalzahl)',
                 'correct_answer': '-1/2',
                 'accepted_answers': ['-0.5', '-.5'],
                 'explanation': '$B$ liegt rechts vom Nullpunkt, also steht $B$ für $-3 + 5 = 2$; '
                                'der Mittelpunkt steht für $(-3 + 2) : 2 = -\\frac{1}{2}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'On the number line, point $A$ stands for $-3$, '
                                                   'point $B$ lies to the right of the origin, and '
                                                   '$A$ and $B$ are 5 apart. Which number does the '
                                                   'midpoint of segment $AB$ stand for? (As a '
                                                   'fraction in lowest terms or as a decimal)',
                                         'correct_answer': '-1/2',
                                         'accepted_answers': ['-0.5', '-.5']},
                                  'fr': {'prompt': 'Sur la droite numérique, le point $A$ '
                                                   'représente $-3$, le point $B$ est à droite de '
                                                   "l'origine, et $A$ et $B$ sont à une distance "
                                                   "de 5 l'un de l'autre. Quel nombre représente "
                                                   'le milieu du segment $AB$\xa0? (Sous forme de '
                                                   'fraction irréductible ou de nombre décimal)',
                                         'correct_answer': '-1/2',
                                         'accepted_answers': ['-0.5', '-.5']},
                                  'it': {'prompt': 'Sulla retta numerica il punto $A$ rappresenta '
                                                   '$-3$, il punto $B$ si trova a destra '
                                                   "dell'origine e $A$ e $B$ distano 5. Quale "
                                                   'numero rappresenta il punto medio del segmento '
                                                   '$AB$? (Come frazione ridotta ai minimi termini '
                                                   'o come numero decimale)',
                                         'correct_answer': '-1/2',
                                         'accepted_answers': ['-0.5', '-.5']}}},
 'kb-m-p214-q2': {'prompt': 'Der Gesamtbetrag ist fest. Bei einem Stückpreis von 4 Fr. kannst du 6 '
                            'Stück kaufen. Wie viele Stück kannst du bei einem Stückpreis von 3 '
                            'Fr. kaufen?',
                  'correct_answer': '8',
                  'accepted_answers': ['8 Stück'],
                  'explanation': 'Stückpreis und Anzahl sind umgekehrt proportional. Gesamtbetrag: '
                                 '$4 \\cdot 6 = 24$ Fr., also $24 : 3 = 8$ Stück.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The total amount is fixed. At 4 francs each '
                                                    'you can buy 6. How many can you buy at 3 '
                                                    'francs each?',
                                          'correct_answer': '8',
                                          'accepted_answers': ['8 pieces']},
                                   'fr': {'prompt': 'Le montant total est fixe. À 4 fr. pièce, tu '
                                                    'peux en acheter 6. Combien peux-tu en acheter '
                                                    'à 3 fr. pièce\xa0?',
                                          'correct_answer': '8',
                                          'accepted_answers': ['8 pièces']},
                                   'it': {'prompt': "L'importo totale è fisso. A 4 fr. l'uno puoi "
                                                    'comprarne 6. Quanti ne puoi comprare a 3 fr. '
                                                    "l'uno?",
                                          'correct_answer': '8',
                                          'accepted_answers': ['8 pezzi']}}},
 'zap-stoa-zap1-2012-3-v1': {'prompt': 'Eine Gärtnerin will auf dem Markt Gemüsesetzlinge '
                                       'verkaufen. Bei einem Preis von 0.80 Fr. pro Setzling würde '
                                       'sie 96 Fr. einnehmen. In der Nacht erfriert ein Fünftel '
                                       'der Setzlinge, und beim Aufladen werden 32 weitere '
                                       'zerdrückt. Zu welchem Stückpreis muss sie die übrigen '
                                       'Setzlinge verkaufen, damit sie trotzdem 96 Fr. einnimmt?',
                             'correct_answer': '1.50',
                             'accepted_answers': ['1.50 Fr.',
                                                  'Fr. 1.50',
                                                  '1.50 CHF',
                                                  'CHF 1.50',
                                                  '1.50 Franken',
                                                  '150 Rp.',
                                                  '150 Rappen',
                                                  '1.50'],
                             'explanation': 'Ursprünglich hat sie $96 : 0.80 = 120$ Setzlinge.\n'
                                            'Erfroren: $120 : 5 = 24$; mit den 32 zerdrückten '
                                            'bleiben $120 - 24 - 32 = 64$ Setzlinge.\n'
                                            '$96 : 64 = 1.50$ Fr. pro Setzling.',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A gardener wants to sell vegetable '
                                                               'seedlings at the market. At a '
                                                               'price of 0.80 CHF per seedling she '
                                                               'would take in 96 CHF. During the '
                                                               'night a fifth of the seedlings '
                                                               'freeze, and 32 more are crushed '
                                                               'while loading. At what price per '
                                                               'seedling must she sell the '
                                                               'remaining ones so that she still '
                                                               'takes in 96 CHF?',
                                                     'correct_answer': '1.50',
                                                     'accepted_answers': ['CHF 1.50',
                                                                          '1.50 CHF',
                                                                          '1.50 francs',
                                                                          '1.50 Swiss francs',
                                                                          '1.50 Fr.',
                                                                          'Fr. 1.50',
                                                                          '150 ct.',
                                                                          '150 cents',
                                                                          '150 centimes',
                                                                          '1.50',
                                                                          '150 Rp.']},
                                              'fr': {'prompt': 'Une jardinière veut vendre des '
                                                               'plantons de légumes au marché. Au '
                                                               'prix de 0.80 Fr. le plant, elle '
                                                               'encaisserait 96 Fr. Pendant la '
                                                               'nuit, un cinquième des plants '
                                                               'gèle, et 32 autres sont écrasés au '
                                                               'chargement. À quel prix unitaire '
                                                               'doit-elle vendre les plants '
                                                               'restants pour encaisser quand même '
                                                               '96 Fr.\xa0?',
                                                     'correct_answer': '1.50',
                                                     'accepted_answers': ['1.50 fr.',
                                                                          '1.50 CHF',
                                                                          'CHF 1.50',
                                                                          '1.50 francs',
                                                                          'Fr. 1.50',
                                                                          '150 ct.',
                                                                          '150 centimes',
                                                                          '1.50',
                                                                          '1.50 franc']},
                                              'it': {'prompt': 'Una giardiniera vuole vendere '
                                                               'piantine di verdura al mercato. Al '
                                                               'prezzo di 0.80 Fr. a piantina '
                                                               'incasserebbe 96 Fr. Durante la '
                                                               'notte un quinto delle piantine '
                                                               'gela e al momento del carico altre '
                                                               '32 vengono schiacciate. A quale '
                                                               'prezzo deve vendere ciascuna delle '
                                                               'piantine rimaste per incassare '
                                                               'comunque 96 Fr.?',
                                                     'correct_answer': '1.50',
                                                     'accepted_answers': ['1.50 fr.',
                                                                          '1.50 CHF',
                                                                          'CHF 1.50',
                                                                          '1.50 franchi',
                                                                          'fr. 1.50',
                                                                          '150 ct.',
                                                                          '150 centesimi',
                                                                          '1.50']}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2.5'),
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2,5'),
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2.46≈2.5'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S_10=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), '10²=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S(10)=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'n²=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'n^2=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'n²=10²=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S_10=10²=100'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '80·30%=24; 90·70%=63; 24+63=87'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '80·30%+90·70%=24+63=87'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '30%·80=24; 70%·90=63; 24+63=87'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '80·30%+90·70%=87'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4x=80; 180-80=100'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4·20=80; 180-80=100'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 5x=100'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '2/3=24; 1/3=12; 3/3=36'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '1/3=12; 3/3=36'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '3/8=9; 1/8=3; 8/8=24; 24:2·3=36'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '2/3=24; 3/3=36'),
    ('zap-stoa-zap1-2008-3b-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 6/6=24; 24:30=0.8'),
    ('zap-stoa-zap1-2008-3b-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 1/6=4; 6/6=24; 24/30=0.8'),
    ('kb-m-h241-q1', ('de', 'en', 'fr', 'it'), '5!/(2!3!)=10'),
    ('kb-m-h241-q1', ('de', 'en', 'fr', 'it'), '5!/(3!2!)=10'),
    ('kb-m-h241-q1', ('de', 'en', 'fr', 'it'), 'C(5,2)=5!/(2!3!)=10'),
    ('kb-m-h241-q1', ('de', 'en', 'fr', 'it'), '5!/(2!·3!)=10'),
    ('kb-m-h241-q1', ('de', 'en', 'fr', 'it'), '5!/(2! 3!)=10'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400·0.5=10^-3 N'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400=2·10^-3; 2·10^-3·0.5=0.001'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400=2·10^-3; 2·10^-3·0.5=1·10^-3'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400·0.5=1·10^-3 N'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400=0.002; 0.002·0.5=0.001'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), 'F=1·10^-3 N'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), 'F=10^-3 N'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10⁻⁶·400·0.5=10⁻³ N'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=2·10^-2 Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=2·10^-2'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=2·10⁻² Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=0.02 Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), '2·10^-2 Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=0.5·0.04=2·10^-2 Wb'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'l=6 m'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'L=6 m'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'c=6 m'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'l=3/sin(30°)=6 m'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'x=6 m'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 's=6 m'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '|a-b|=10'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '|a-b|=√(36+64)=10'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '10 LE'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '10 Einheiten'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '|b-a|=10'),
    ('kb-m-h087-q3', ('en',), '10 units'),
    ('kb-m-h087-q3', ('fr',), '10 unités'),
    ('kb-m-h087-q3', ('it',), '10 unità'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A)+P(B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A∪B)=P(A)+P(B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A)+P(B)=1/4+1/5=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A oder B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A∪B)=1/4+1/5=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A∪B)=P(A)+P(B)=1/4+1/5=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A or B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A ou B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A o B)=9/20'),
    ('kb-m-h097-q2', ('de', 'en', 'fr', 'it'), 'Im(3-2i)=-2'),
    ('kb-m-h097-q2', ('de', 'en', 'fr', 'it'), 'Im(z)=-2'),
    ('kb-m-h103-q1', ('de', 'en', 'fr', 'it'), 'Re((4+6i)/2)=2'),
    ('kb-m-h103-q1', ('de', 'en', 'fr', 'it'), 'Re(2+3i)=2'),
    ('kb-m-h103-q1', ('de', 'en', 'fr', 'it'), 'Re(z)=2'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'f(π/2)=2'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'y(π/2)=2'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'f(90°)=2'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'f(x)=2'),
    ('kb-m-h076-q3', ('de', 'en', 'fr', 'it'), 'f(22.5°)=4'),
    ('kb-m-h076-q3', ('de', 'en', 'fr', 'it'), 'f(π/8)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'd(P,AB)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'd(P;AB)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'PM=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'PM=√(5²-3²)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'PM=4 cm'),
    ('kb-m-135-q4', ('de', 'en', 'fr', 'it'), "d(C,C')=16"),
    ('kb-m-135-q4', ('de', 'en', 'fr', 'it'), "CC'=16"),
    ('kb-m-135-q4', ('de', 'en', 'fr', 'it'), "d(C',C)=16"),
    ('kb-p-h014-q3', ('de', 'en', 'fr', 'it'), 'μ_G=0.5'),
    ('kb-p-h014-q3', ('de', 'en', 'fr', 'it'), 'μ_k=0.5'),
    ('kb-p-h014-q3', ('de', 'en', 'fr', 'it'), 'μ=0.5'),
    ('kb-p-h014-q3', ('fr',), 'μ_c=0.5'),
    ('kb-p-h014-q3', ('fr',), 'μ_d=0.5'),
    ('kb-p-h014-q3', ('it',), 'μ_d=0.5'),
    ('kb-p-h014-q3', ('it',), 'μ_c=0.5'),
    ('kb-p-h094-q4', ('de', 'en', 'fr', 'it'), 'ON=30'),
    ('kb-p-h094-q4', ('de', 'en', 'fr', 'it'), 'ON=30 cm'),
    ('kb-p-h094-q4', ('de', 'en', 'fr', 'it'), 'ON=300/10=30 cm'),
    ('kb-m-h134-q1', ('de', 'en', 'fr', 'it'), '4 mögliche Ergebnisse'),
    ('kb-m-h134-q1', ('de', 'en', 'fr', 'it'), '4 verschiedene Ergebnisse'),
    ('kb-m-h134-q1', ('de', 'en', 'fr', 'it'), '4 Ergebnisse'),
    ('kb-m-h134-q1', ('en',), '4 possible outcomes'),
    ('kb-m-h134-q1', ('en',), '4 different outcomes'),
    ('kb-m-h134-q1', ('fr',), '4 issues possibles'),
    ('kb-m-h134-q1', ('fr',), '4 issues différentes'),
    ('kb-m-h134-q1', ('it',), '4 esiti possibili'),
    ('kb-m-h134-q1', ('it',), '4 esiti diversi'),
    ('kb-m-h231-q2', ('de', 'en', 'fr', 'it'), '6 verschiedene Wege'),
    ('kb-m-h231-q2', ('de', 'en', 'fr', 'it'), '6 mögliche Wege'),
    ('kb-m-h231-q2', ('de', 'en', 'fr', 'it'), '6 Wege'),
    ('kb-m-h231-q2', ('en',), '6 different ways'),
    ('kb-m-h231-q2', ('en',), '6 possible ways'),
    ('kb-m-h038-q3', ('de', 'en', 'fr', 'it'), '240 km vom Bahnhof A entfernt'),
    ('kb-m-h038-q3', ('de', 'en', 'fr', 'it'), '240 km vom Bahnhof A'),
    ('kb-m-h038-q3', ('de', 'en', 'fr', 'it'), '240 km von A entfernt'),
    ('kb-m-h038-q3', ('en',), '240 km from station A'),
    ('kb-m-h038-q3', ('en',), '240 km from the station'),
    ('kb-m-h038-q3', ('en',), '240 km away from station A'),
    ('kb-m-h038-q3', ('fr',), '240 km de la gare A'),
    ('kb-m-h038-q3', ('it',), '240 km dalla stazione A'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), 'ab dem 11. Besuch'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), '11. Besuch'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), '11 Eintritte'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), 'ab 11 Eintritten'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), '11 Besuche'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), 'ab 11 Besuchen'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), 'beim 11. Besuch'),
    ('kb-m-209-q4', ('en',), 'from the 11th visit'),
    ('kb-m-209-q4', ('en',), 'the 11th visit'),
    ('kb-m-209-q4', ('fr',), 'à partir de la 11e entrée'),
    ('kb-m-209-q4', ('fr',), 'dès la 11e entrée'),
    ('kb-m-209-q4', ('fr',), '11 entrées'),
    ('kb-m-209-q4', ('it',), "dall'11° ingresso"),
    ('kb-m-209-q4', ('it',), '11 ingressi'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), '50 kg im Durchschnitt'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), 'durchschnittlich 50 kg'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), 'im Durchschnitt 50 kg'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), 'im Mittel 50 kg'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), '50 kg'),
    ('kb-m-302-q2', ('en',), '50 kg on average'),
    ('kb-m-302-q2', ('en',), 'on average 50 kg'),
    ('kb-m-302-q2', ('fr',), '50 kg en moyenne'),
    ('kb-m-302-q2', ('fr',), 'en moyenne 50 kg'),
    ('kb-m-302-q2', ('it',), '50 kg in media'),
    ('kb-m-302-q2', ('it',), 'in media 50 kg'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '30 Fr. im Monat'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '30 Fr. in diesem Monat'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '30 Fr. pro Monat'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '30 Fr.'),
    ('kb-p-074-q2', ('en',), '30 CHF this month'),
    ('kb-p-074-q2', ('en',), '30 CHF per month'),
    ('kb-p-074-q2', ('en',), '30 CHF a month'),
    ('kb-p-074-q2', ('fr',), '30 Fr. ce mois-ci'),
    ('kb-p-074-q2', ('fr',), '30 Fr. par mois'),
    ('kb-p-074-q2', ('it',), '30 Fr. al mese'),
    ('kb-p-074-q2', ('it',), '30 Fr. questo mese'),
    ('kb-m-133-q3', ('de', 'en', 'fr', 'it'), 'x=5'),
    ('kb-m-282-q3', ('de', 'en', 'fr', 'it'), '5 cm'),
    ('kb-m-h144-q4', ('de', 'en', 'fr', 'it'), 'y=3'),
    ('kb-m-005-q4', ('de', 'en', 'fr', 'it'), '-0.5'),
    ('kb-m-p214-q2', ('de', 'en', 'fr', 'it'), '8'),
    ('zap-stoa-zap1-2012-3-v1', ('en',), '1.50 CHF each'),
    ('zap-stoa-zap1-2012-3-v1', ('en',), 'CHF 1.50 each'),
    ('zap-stoa-zap1-2012-3-v1', ('en',), '1.50 CHF per piece'),
    ('zap-stoa-zap1-2012-3-v1', ('fr',), '1.50 Fr. chacun'),
    ('zap-stoa-zap1-2012-3-v1', ('fr',), '1.50 Fr. par planton'),
    ('zap-stoa-zap1-2012-3-v1', ('fr',), '1.50 Fr. la pièce'),
    ('zap-stoa-zap1-2012-3-v1', ('fr',), '1.50 Fr. chacune'),
    ('zap-stoa-zap1-2012-3-v1', ('it',), "1.50 Fr. l'una"),
    ('zap-stoa-zap1-2012-3-v1', ('it',), '1.50 Fr. ciascuna'),
    ('zap-stoa-zap1-2012-3-v1', ('it',), '1.50 Fr. al pezzo'),
    ('zap-stoa-zap1-2012-3-v1', ('de',), '1.50 Fr. pro Stück'),
    ('zap-stoa-zap1-2012-3-v1', ('de',), 'je 1.50 Fr.'),
]

WRONG = [
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2.50'),
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2,50'),
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2.500'),
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2.46≈2.50'),
    ('kb-m-p121-q3', ('de', 'en', 'fr', 'it'), '2.6'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S_9=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S_9=10²=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S_19=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'a_10=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'a_19=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'n=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'n²=19²=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S_10=9²=100'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'n²=10'),
    ('kb-m-h214-q4', ('de', 'en', 'fr', 'it'), 'S(9)=100'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '80·30%=25; 90·70%=63; 24+63=87'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '80·70%=56; 90·30%=27; 56+27=87'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '80·30%+90·70%=24+63=88'),
    ('kb-m-212-q1', ('de', 'en', 'fr', 'it'), '80·70%+90·30%=87'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4x=80'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=18; 4x=80; 180-80=100'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4x=90; 180-80=100'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4x=80; 180-70=100'),
    ('kb-m-255-q4', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4x=80; 180-80=90'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '2/3=24; 1/3=8; 3/3=36'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '2/3=24; 1/3=12'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '1/3=12; 3/3=35'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '3/8=9; 1/8=3; 8/8=25; 24:2·3=36'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '2/3=36'),
    ('kb-zap-stoa-zap1-2022-4-v1', ('de', 'en', 'fr', 'it'), '1/3=36'),
    ('zap-stoa-zap1-2008-3b-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 6/6=22; 24:30=0.8'),
    ('zap-stoa-zap1-2008-3b-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 6/6=24'),
    ('zap-stoa-zap1-2008-3b-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 6/6=24; 24:30=0.9'),
    ('kb-m-h241-q1', ('de', 'en', 'fr', 'it'), '5!/(2!2!)=10'),
    ('kb-m-h241-q1', ('de', 'en', 'fr', 'it'), '5!/(2!3!)=12'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400·0.5=10^-4 N'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400=2·10^-4; 2·10^-3·0.5=0.001'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400·0.5=10^3 N'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400=2·10^-3'),
    ('kb-p-h120-q1', ('de', 'en', 'fr', 'it'), '5·10^-6·400=2·10^-3; 2·10^-3·0.5=0.002'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=2·10^-3 Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=2·10^2 Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'B=2·10^-2 Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'B=0.02 Wb'),
    ('kb-p-h086-q1', ('de', 'en', 'fr', 'it'), 'Φ=2·10^-2 T'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'h=6 m'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'l=3 m'),
    ('kb-m-h094-q2', ('de', 'en', 'fr', 'it'), 'a=6 cm'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '|a|=10'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '|a+b|=10'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), 'a-b=10'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '|b|=10'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '10 FE'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '|a-b|=√(36+64)=11'),
    ('kb-m-h087-q3', ('de', 'en', 'fr', 'it'), '10 cm²'),
    ('kb-m-h087-q3', ('en',), '10 square units'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A∩B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A und B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A)·P(B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A∩B)=P(A)+P(B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A)-P(B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A and B)=9/20'),
    ('kb-m-h138-q1', ('de', 'en', 'fr', 'it'), 'P(A)+P(A)=9/20'),
    ('kb-m-h097-q2', ('de', 'en', 'fr', 'it'), 'Re(3-2i)=-2'),
    ('kb-m-h097-q2', ('de', 'en', 'fr', 'it'), 'Im(3+2i)=-2'),
    ('kb-m-h097-q2', ('de', 'en', 'fr', 'it'), 'Im(2-3i)=-2'),
    ('kb-m-h097-q2', ('de', 'en', 'fr', 'it'), 'Im(3-2i)=-2i'),
    ('kb-m-h103-q1', ('de', 'en', 'fr', 'it'), 'Re(4+6i)=2'),
    ('kb-m-h103-q1', ('de', 'en', 'fr', 'it'), 'Im((4+6i)/2)=2'),
    ('kb-m-h103-q1', ('de', 'en', 'fr', 'it'), 'Im(2+3i)=2'),
    ('kb-m-h103-q1', ('de', 'en', 'fr', 'it'), 'Re(3+2i)=2'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'f(0)=2'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'f(π)=2'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'f(π/2)=1'),
    ('kb-m-h075-q1', ('de', 'en', 'fr', 'it'), 'f(90)=2'),
    ('kb-m-h076-q3', ('de', 'en', 'fr', 'it'), 'f(π/4)=4'),
    ('kb-m-h076-q3', ('de', 'en', 'fr', 'it'), 'f(45°)=4'),
    ('kb-m-h076-q3', ('de', 'en', 'fr', 'it'), 'f(22.5)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'd(A,B)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'd(P,A)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'AM=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'PA=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'PB=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'AB=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'BM=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'd(P,AC)=4'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'PM=3'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'PM=√(5²-3²)=5'),
    ('kb-m-134-q5', ('de', 'en', 'fr', 'it'), 'd(A,PB)=4'),
    ('kb-m-135-q4', ('de', 'en', 'fr', 'it'), 'd(A,B)=16'),
    ('kb-m-135-q4', ('de', 'en', 'fr', 'it'), 'd(C,B)=16'),
    ('kb-m-135-q4', ('de', 'en', 'fr', 'it'), "d(A,A')=16"),
    ('kb-m-135-q4', ('de', 'en', 'fr', 'it'), "d(C,C')=8"),
    ('kb-p-h014-q3', ('de', 'en', 'fr', 'it'), 'μ_H=0.5'),
    ('kb-p-h014-q3', ('de', 'en', 'fr', 'it'), 'μ_s=0.5'),
    ('kb-p-h014-q3', ('de', 'en', 'fr', 'it'), 'μ_0=0.5'),
    ('kb-p-h014-q3', ('de', 'en', 'fr', 'it'), 'μ_G=0.4'),
    ('kb-p-h014-q3', ('fr',), 'μ_s=0.5'),
    ('kb-p-h014-q3', ('it',), 'μ_s=0.5'),
    ('kb-p-h094-q4', ('de', 'en', 'fr', 'it'), 'OM=30 cm'),
    ('kb-p-h094-q4', ('de', 'en', 'fr', 'it'), 'OP=30 cm'),
    ('kb-p-h094-q4', ('de', 'en', 'fr', 'it'), 'ON=3 cm'),
    ('kb-p-h094-q4', ('de', 'en', 'fr', 'it'), 'MN=30 cm'),
    ('kb-m-h134-q1', ('de', 'en', 'fr', 'it'), '4 falsche Ergebnisse'),
    ('kb-m-h134-q1', ('de', 'en', 'fr', 'it'), '4 mögliche Würfe'),
    ('kb-m-h134-q1', ('de', 'en', 'fr', 'it'), '5 mögliche Ergebnisse'),
    ('kb-m-h134-q1', ('en',), '4 possible coins'),
    ('kb-m-h231-q2', ('de', 'en', 'fr', 'it'), '6 verschiedene Orte'),
    ('kb-m-h038-q3', ('de', 'en', 'fr', 'it'), '240 km vom Bahnhof B entfernt'),
    ('kb-m-h038-q3', ('de', 'en', 'fr', 'it'), '240 km von B'),
    ('kb-m-h038-q3', ('de', 'en', 'fr', 'it'), '240 km vom Bahnhof B'),
    ('kb-m-h038-q3', ('en',), '240 km from station B'),
    ('kb-m-h038-q3', ('fr',), '240 km de la gare B'),
    ('kb-m-h038-q3', ('it',), '240 km dalla stazione B'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), 'ab dem 10. Besuch'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), '11 Abos'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), '11 Franken'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), 'vor dem 11. Besuch'),
    ('kb-m-209-q4', ('de', 'en', 'fr', 'it'), '11. Abo'),
    ('kb-m-209-q4', ('en',), 'from the 10th visit'),
    ('kb-m-209-q4', ('fr',), 'dès la 10e entrée'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), '50 g im Durchschnitt'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), '50 kg insgesamt'),
    ('kb-m-302-q2', ('de', 'en', 'fr', 'it'), 'durchschnittlich 51 kg'),
    ('kb-m-302-q2', ('en',), '50 kg in total'),
    ('kb-m-302-q2', ('fr',), '50 kg en tout'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '30 Fr. pro Tag'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '30 Fr. im Jahr'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '30 kWh im Monat'),
    ('kb-p-074-q2', ('de', 'en', 'fr', 'it'), '31 Fr. im Monat'),
    ('kb-p-074-q2', ('en',), '30 CHF per day'),
    ('kb-p-074-q2', ('fr',), '30 Fr. par jour'),
    ('kb-p-074-q2', ('it',), '30 Fr. al giorno'),
    ('kb-m-133-q3', ('de', 'en', 'fr', 'it'), 'AB=5'),
    ('kb-m-133-q3', ('de', 'en', 'fr', 'it'), 'BA=5'),
    ('kb-m-282-q3', ('de', 'en', 'fr', 'it'), 'AB=5'),
    ('kb-m-282-q3', ('de', 'en', 'fr', 'it'), 'BA=5'),
    ('kb-m-282-q3', ('de', 'en', 'fr', 'it'), 'AB=5 cm'),
    ('kb-m-h144-q4', ('de', 'en', 'fr', 'it'), 'AB=3'),
    ('kb-m-h144-q4', ('de', 'en', 'fr', 'it'), 'BA=3'),
    ('kb-m-005-q4', ('de', 'en', 'fr', 'it'), 'AB=-1/2'),
    ('kb-m-005-q4', ('de', 'en', 'fr', 'it'), 'BA=-1/2'),
    ('kb-m-p214-q2', ('de', 'en', 'fr', 'it'), 'je 8'),
    ('kb-m-p214-q2', ('de', 'en', 'fr', 'it'), '8 each'),
    ('zap-stoa-zap1-2012-3-v1', ('en',), '1.50 CHF in total'),
    ('zap-stoa-zap1-2012-3-v1', ('en',), '1.50 CHF per kilo'),
    ('zap-stoa-zap1-2012-3-v1', ('fr',), '1.50 Fr. en tout'),
    ('zap-stoa-zap1-2012-3-v1', ('it',), '1.50 Fr. in tutto'),
    ('zap-stoa-zap1-2012-3-v1', ('de',), '1.50 Fr. insgesamt'),
]


@pytest.mark.parametrize(("exercise", "locales", "answer"), RIGHT)
def test_right_in_another_form(exercise: str, locales: tuple[str, ...], answer: str) -> None:
    for locale in locales:
        assert judge_challenge(answer, localized(EXERCISES[exercise], locale), locale=locale), locale


@pytest.mark.parametrize(("exercise", "locales", "answer"), WRONG)
def test_wrong_stays_wrong(exercise: str, locales: tuple[str, ...], answer: str) -> None:
    for locale in locales:
        assert not judge_challenge(answer, localized(EXERCISES[exercise], locale), locale=locale), locale


@pytest.mark.parametrize(
    "answer",
    [
        "S_" + "9" * 400 + "=100",
        "n²=" + "10²=" * 200 + "100",
        "80·" + "9" * 400 + "%=24; 24+63=87",
        "9x=180; x=20; " + "4x=80; " * 60 + "180-80=100",
        "1/3=" + "9" * 400 + "; 3/3=36",
        "1/3=12; " * 100 + "3/3=36",
        "9!" * 300 + "=10",
        "5·10^-6" + "·400" * 200 + "=2·10^-3; 2·10^-3·0.5=0.001",
        "Φ=2·10^-99",
        "Φ=" + "2" * 400 + "·10^-2",
        "|a-b|=" + "√(" * 200 + "100" + ")" * 200 + "=10",
        "Im(" + "(" * 200 + "3-2i" + ")" * 200 + ")=-2",
        "4 " + "mögliche " * 200 + "Ergebnisse",
        "ab dem " + "1" * 400 + ". Besuch",
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

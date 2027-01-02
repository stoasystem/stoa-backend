"""A value converted from another unit, more names a question gives for its value, more
steps to it and the words around it (stoa-backend#772, the eighteenth batch of the second review)."""

import pytest

from stoa.services.answer_judging import judge_challenge
from stoa.services.exercise_localization import localized

EXERCISES = {'kb-p-046-q4': {'prompt': 'Ein Auto fährt gleichförmig mit 20 m/s, die Zugkraft beträgt 3000 N. '
                           'Wie gross ist die Leistung des Motors in W? (nur den Zahlenwert '
                           'eingeben)',
                 'correct_answer': '60000',
                 'accepted_answers': ['60000 W'],
                 'explanation': '$P = Fv = 3000 \\times 20 = 60\\,000$ W.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A car travels at a constant 20 m/s with a '
                                                   'driving force of 3000 N. What is the power of '
                                                   'the engine, in W? (enter the number only)',
                                         'correct_answer': '60000'},
                                  'fr': {'prompt': 'Une voiture roule à la vitesse constante de 20 '
                                                   'm/s avec une force motrice de 3000 N. Quelle '
                                                   'est la puissance du moteur, en W\xa0? '
                                                   "(n'indique que la valeur numérique)",
                                         'correct_answer': '60000'},
                                  'it': {'prompt': "Un'automobile viaggia a velocità costante di "
                                                   '20 m/s con una forza di trazione di 3000 N. '
                                                   'Qual è la potenza del motore, in W? (inserisci '
                                                   'solo il valore numerico)',
                                         'correct_answer': '60000'}}},
 'kb-p-h142-q4': {'prompt': 'Ein Hall-Sensor befindet sich in einem homogenen Magnetfeld mit $B = '
                            '0.5$ T, das senkrecht zur Ober- und Unterseite des Bauteils steht. '
                            'Die Ladungsträger bewegen sich mit $v = 0.1$ m/s in Stromrichtung. '
                            'Die Breite des Bauteils senkrecht zu Magnetfeld und Strom ist $d = 2$ '
                            'mm. Wie viele mV beträgt die Hall-Spannung $U$ im stationären '
                            'Zustand? (nur Zahl eingeben)',
                  'correct_answer': '0.1',
                  'accepted_answers': ['0.1 mV'],
                  'explanation': 'Im stationären Zustand halten sich elektrische Kraft und '
                                 'Lorentzkraft das Gleichgewicht: $\\frac{qU}{d} = qvB$, also $U = '
                                 'Bvd = 0.5 \\times 0.1 \\times 0.002 = 1\\times '
                                 '10^{-4}\\,\\text{V} = 0.1$ mV. Achtung bei der Umrechnung: '
                                 '$1\\,\\text{V} = 1000$ mV.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A Hall sensor is in a uniform magnetic field '
                                                    '$B = 0.5$ T perpendicular to its top and '
                                                    'bottom faces. The charge carriers drift along '
                                                    'the current at $v = 0.1$ m/s. The width of '
                                                    'the component perpendicular to both the field '
                                                    'and the current is $d = 2$ mm. What is the '
                                                    'Hall voltage $U$ in the steady state, in mV? '
                                                    '(enter the number only)',
                                          'correct_answer': '0.1'},
                                   'fr': {'prompt': 'Un capteur à effet Hall est placé dans un '
                                                    'champ magnétique uniforme $B = 0.5$ T '
                                                    'perpendiculaire à ses faces supérieure et '
                                                    'inférieure. Les porteurs de charge se '
                                                    'déplacent dans le sens du courant à la '
                                                    'vitesse $v = 0.1$ m/s. La largeur du '
                                                    'composant perpendiculaire au champ et au '
                                                    'courant est $d = 2$ mm. Quelle est la tension '
                                                    'de Hall $U$ en régime établi, en mV\xa0? '
                                                    "(n'indique que le nombre)",
                                          'correct_answer': '0.1'},
                                   'it': {'prompt': 'Un sensore a effetto Hall si trova in un '
                                                    'campo magnetico uniforme $B = 0.5$ T '
                                                    'perpendicolare alle sue facce superiore e '
                                                    'inferiore. I portatori di carica si muovono '
                                                    'nel verso della corrente con velocità $v = '
                                                    '0.1$ m/s. La larghezza del componente '
                                                    'perpendicolare al campo e alla corrente è $d '
                                                    '= 2$ mm. Quanti mV vale la tensione di Hall '
                                                    '$U$ a regime? (inserisci solo il numero)',
                                          'correct_answer': '0.1'}}},
 'kb-p-087-q2': {'prompt': 'Ein Radiosender sendet elektromagnetische Wellen mit der Frequenz '
                           '$1\\times 10^{8}$ Hz. Wie gross ist ihre Wellenlänge in m? ($c = '
                           '3\\times 10^{8}$ m/s, nur Zahl)',
                 'correct_answer': '3',
                 'accepted_answers': ['3 m'],
                 'explanation': '$\\lambda = \\frac{c}{f} = 3\\times 10^{8}\\,\\text{m/s} : '
                                '1\\times 10^{8}\\,\\text{Hz} = 3$ m.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A radio station transmits electromagnetic '
                                                   'waves with a frequency of $1\\times 10^{8}$ '
                                                   'Hz. What is their wavelength in m? ($c = '
                                                   '3\\times 10^{8}$ m/s, number only)',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 m', '3m']},
                                  'fr': {'prompt': 'Une station de radio émet des ondes '
                                                   'électromagnétiques de fréquence $1\\times '
                                                   "10^{8}$ Hz. Quelle est leur longueur d'onde en "
                                                   'm\xa0? ($c = 3\\times 10^{8}$ m/s, nombre '
                                                   'seulement)',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 m', '3m']},
                                  'it': {'prompt': 'Una stazione radio emette onde '
                                                   'elettromagnetiche con frequenza $1\\times '
                                                   "10^{8}$ Hz. Qual è la loro lunghezza d'onda in "
                                                   'm? ($c = 3\\times 10^{8}$ m/s, solo il numero)',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 m', '3m']}}},
 'kb-p-007-q3': {'prompt': 'Man sendet Ultraschall zum Meeresgrund und empfängt das Echo nach 4 s. '
                           'Die Schallgeschwindigkeit im Meerwasser beträgt 1500 m/s. Wie viele m '
                           'tief ist das Meer? (nur die Zahl)',
                 'correct_answer': '3000',
                 'accepted_answers': ['3000 m',
                                      '3000 Meter',
                                      '3000 meters',
                                      '3000 metres',
                                      '3000 mètres',
                                      '3000 metri'],
                 'explanation': 'Hin- und Rückweg dauern zusammen 4 s, der einfache Weg also 2 s: '
                                'Tiefe $= 1500 \\times 2 = 3000$ m. Wer vergisst, durch 2 zu '
                                'teilen, erhält 6000 m.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'Ultrasound is sent down to the seabed and the '
                                                   'echo returns after 4 s. The speed of sound in '
                                                   'seawater is 1500 m/s. How many m deep is the '
                                                   'sea? (number only)',
                                         'correct_answer': '3000'},
                                  'fr': {'prompt': 'On envoie des ultrasons vers le fond de la mer '
                                                   "et on reçoit l'écho après 4 s. La vitesse du "
                                                   "son dans l'eau de mer vaut 1500 m/s. Quelle "
                                                   'est la profondeur de la mer, en m\xa0? (nombre '
                                                   'seulement)',
                                         'correct_answer': '3000'},
                                  'it': {'prompt': 'Si inviano ultrasuoni verso il fondale marino '
                                                   "e l'eco ritorna dopo 4 s. La velocità del "
                                                   "suono nell'acqua di mare è 1500 m/s. Quanti m "
                                                   'è profondo il mare? (solo il numero)',
                                         'correct_answer': '3000'}}},
 'kb-p-h123-q2': {'prompt': 'Ein Zyklotron beschleunigt Protonen mit einer Wechselspannung der '
                            'Frequenz 20 MHz. Bei unveränderter magnetischer Flussdichte sollen '
                            'nun Deuteronen beschleunigt werden (gleiche Ladung wie das Proton, '
                            'etwa doppelte Masse). Auf wie viele MHz muss die Frequenz eingestellt '
                            'werden? (nur Zahl)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 MHz'],
                  'explanation': '$T = \\frac{2\\pi m}{qB}$: Das Deuteron hat die doppelte Masse '
                                 'und gleiche Ladung, die Umlaufzeit verdoppelt sich, die Frequenz '
                                 '$f = \\frac{1}{T}$ halbiert sich: 10 MHz.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A cyclotron accelerates protons with an '
                                                    'alternating voltage of frequency 20 MHz. With '
                                                    'the magnetic flux density unchanged, it is '
                                                    'now to accelerate deuterons (same charge as a '
                                                    'proton, about twice the mass). To how many '
                                                    'MHz must the frequency be set? (number only)',
                                          'correct_answer': '10'},
                                   'fr': {'prompt': 'Un cyclotron accélère des protons avec une '
                                                    'tension alternative de fréquence 20 MHz. Sans '
                                                    'changer le champ magnétique, on veut '
                                                    'maintenant accélérer des deutérons (même '
                                                    'charge que le proton, masse environ double). '
                                                    'À combien de MHz faut-il régler la '
                                                    'fréquence\xa0? (nombre seulement)',
                                          'correct_answer': '10'},
                                   'it': {'prompt': 'Un ciclotrone accelera protoni con una '
                                                    'tensione alternata di frequenza 20 MHz. Senza '
                                                    'cambiare il campo magnetico, si vogliono ora '
                                                    'accelerare deutoni (stessa carica del '
                                                    'protone, massa circa doppia). A quanti MHz va '
                                                    'regolata la frequenza? (solo il numero)',
                                          'correct_answer': '10'}}},
 'kb-m-089-q2': {'prompt': 'Löse $\\begin{cases}x=y+1 \\\\ 2x+y=8\\end{cases}$. (Gib $x$ und $y$ '
                           'in dieser Reihenfolge an, durch ein Semikolon getrennt.)',
                 'correct_answer': '3; 2',
                 'accepted_answers': ['3;2',
                                      '3 ; 2',
                                      '3, 2',
                                      'x=3; y=2',
                                      'x=3;y=2',
                                      'x=3 ; y=2',
                                      'x=3, y=2',
                                      'x=3,y=2',
                                      '(3; 2)',
                                      '(3;2)',
                                      '(3, 2)',
                                      '(3|2)'],
                 'explanation': 'Setze $x=y+1$ in die zweite Gleichung ein: $2(y+1)+y=8$, $3y=6$, '
                                '$y=2$, $x=3$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Solve $\\begin{cases}x=y+1 \\\\ '
                                                   '2x+y=8\\end{cases}$. (Give $x$ and $y$ in that '
                                                   'order, separated by a semicolon.)',
                                         'correct_answer': '3; 2'},
                                  'fr': {'prompt': 'Résous $\\begin{cases}x=y+1 \\\\ '
                                                   '2x+y=8\\end{cases}$. (Donne $x$ et $y$ dans '
                                                   'cet ordre, séparés par un point-virgule.)',
                                         'correct_answer': '3; 2'},
                                  'it': {'prompt': 'Risolvi $\\begin{cases}x=y+1 \\\\ '
                                                   '2x+y=8\\end{cases}$. (Scrivi $x$ e $y$ in '
                                                   "quest'ordine, separati da un punto e virgola.)",
                                         'correct_answer': '3; 2'}}},
 'kb-m-p191-q2': {'prompt': 'Ein Kreis hat den Umfang 31.4 cm. Wie gross ist sein Durchmesser? '
                            'Rechne mit $\\pi \\approx 3.14$. (Antwort in cm)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 cm', 'd=10', 'd=10 cm'],
                  'explanation': 'Aus $U = d\\cdot\\pi$ folgt $d = U : \\pi \\approx 31.4 : 3.14 = '
                                 '10$ cm.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A circle has a circumference of 31.4 cm. How '
                                                    'large is its diameter? Use $\\pi \\approx '
                                                    '3.14$. (Answer in cm)',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 cm']},
                                   'fr': {'prompt': 'Un cercle a un périmètre de 31.4 cm. Quel est '
                                                    'son diamètre\xa0? Prends $\\pi \\approx '
                                                    '3.14$. (Réponds en cm)',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 cm']},
                                   'it': {'prompt': 'Un cerchio ha la circonferenza di 31.4 cm. '
                                                    'Quanto misura il suo diametro? Usa $\\pi '
                                                    '\\approx 3.14$. (Rispondi in cm)',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 cm']}}},
 'kb-m-h129-q3': {'prompt': 'Die Daten 1, 3, 5, 7, 9 sind geordnet, $n=5$. Bestimme das 50. '
                            'Perzentil. Regel: Berechne $i=n\\times 50\\%$; ist $i$ nicht '
                            'ganzzahlig, runde auf und nimm den Wert an dieser Position.',
                  'correct_answer': '5',
                  'explanation': '$i=5\\times 50\\%=2.5$ ist nicht ganzzahlig; aufgerundet ergibt '
                                 'das die Position 3. Der 3. Wert ist 5.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The data 1, 3, 5, 7, 9 are sorted, $n=5$. '
                                                    'Find the 50th percentile. Rule: compute '
                                                    '$i=n\\times 50\\%$; if $i$ is not an integer, '
                                                    'round it up and take the value at that '
                                                    'position.',
                                          'correct_answer': '5'},
                                   'fr': {'prompt': 'Les données 1, 3, 5, 7, 9 sont rangées, '
                                                    '$n=5$. Détermine le 50e centile. Règle\xa0: '
                                                    "calcule $i=n\\times 50\\%$\xa0; si $i$ n'est "
                                                    'pas entier, arrondis-le vers le haut et '
                                                    'prends la valeur à cette position.',
                                          'correct_answer': '5'},
                                   'it': {'prompt': 'I dati 1, 3, 5, 7, 9 sono ordinati, $n=5$. '
                                                    'Determina il 50° percentile. Regola: calcola '
                                                    '$i=n\\times 50\\%$; se $i$ non è intero, '
                                                    'arrotondalo per eccesso e prendi il valore in '
                                                    'quella posizione.',
                                          'correct_answer': '5'}}},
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
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 seats']},
                                   'fr': {'prompt': 'Un théâtre a 20 places au 1er rang, et chaque '
                                                    'rang suivant en a 2 de plus. Combien de '
                                                    'places le 6e rang compte-t-il\xa0?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 places']},
                                   'it': {'prompt': 'Un teatro ha 20 posti nella 1a fila e ogni '
                                                    'fila successiva ne ha 2 in più. Quanti posti '
                                                    'ha la 6a fila?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 posti']}}},
 'kb-m-h254-q1': {'prompt': 'Die Erfolgswahrscheinlichkeit ist bei jedem Versuch $\\frac{1}{5}$, '
                            'und die Versuche sind unabhängig. Wie gross ist die '
                            'Misserfolgswahrscheinlichkeit?',
                  'correct_answer': '4/5',
                  'accepted_answers': ['0.8', '80%', '80 %'],
                  'explanation': 'Die Misserfolgswahrscheinlichkeit ist $1-p=\\frac{4}{5}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The probability of success is $\\frac{1}{5}$ '
                                                    'in every trial, and the trials are '
                                                    'independent. What is the probability of '
                                                    'failure?',
                                          'correct_answer': '4/5'},
                                   'fr': {'prompt': 'La probabilité de succès vaut $\\frac{1}{5}$ '
                                                    'à chaque épreuve, et les épreuves sont '
                                                    'indépendantes. Quelle est la probabilité '
                                                    "d'échec\xa0?",
                                          'correct_answer': '4/5'},
                                   'it': {'prompt': 'La probabilità di successo è $\\frac{1}{5}$ '
                                                    'in ogni prova, e le prove sono indipendenti. '
                                                    'Quanto vale la probabilità di insuccesso?',
                                          'correct_answer': '4/5'}}},
 'kb-p-h093-q4': {'prompt': 'Auf einer reibungsfreien waagrechten Fläche bewegt sich Klotz $A$ (2 '
                            'kg) mit 5 m/s nach rechts und Klotz $B$ (3 kg) mit 2 m/s nach links; '
                            'nach dem Zusammenstoss haften sie aneinander. Nach rechts ist '
                            'positiv. Wie viele m/s beträgt ihre gemeinsame Geschwindigkeit? (nur '
                            'Zahl)',
                  'correct_answer': '0.8',
                  'accepted_answers': ['0.8 m/s', '4/5'],
                  'explanation': 'Nach rechts positiv: $2 \\times 5 + 3 \\times (-2) = (2 + 3)v$, '
                                 '$v = \\frac{4}{5} = 0.8$ m/s, positiv, also nach rechts. Wer für '
                                 '$B$ $+2$ einsetzt, erhält 3.2.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'On a frictionless horizontal surface, block '
                                                    '$A$ (2 kg) moves to the right at 5 m/s and '
                                                    'block $B$ (3 kg) moves to the left at 2 m/s; '
                                                    'after colliding they stick together. Taking '
                                                    'right as positive, how many m/s is their '
                                                    'common velocity? (number only)',
                                          'correct_answer': '0.8'},
                                   'fr': {'prompt': 'Sur une surface horizontale sans frottement, '
                                                    'le bloc $A$ (2 kg) se déplace vers la droite '
                                                    'à 5 m/s et le bloc $B$ (3 kg) vers la gauche '
                                                    'à 2 m/s\xa0; après le choc, ils restent '
                                                    'collés. Le sens vers la droite est positif. '
                                                    'Combien de m/s vaut leur vitesse commune\xa0? '
                                                    '(nombre seulement)',
                                          'correct_answer': '0.8'},
                                   'it': {'prompt': 'Su una superficie orizzontale senza attrito '
                                                    'il blocco $A$ (2 kg) si muove verso destra a '
                                                    '5 m/s e il blocco $B$ (3 kg) verso sinistra a '
                                                    "2 m/s; dopo l'urto restano uniti. Preso "
                                                    'positivo il verso verso destra, quanti m/s '
                                                    'vale la loro velocità comune? (solo il '
                                                    'numero)',
                                          'correct_answer': '0.8'}}},
 'kb-p-064-q2': {'prompt': 'Zwei Lampen sind parallel geschaltet; durch sie fliessen 0.3 A und 0.5 '
                           'A. Wie gross ist der Strom in der Hauptleitung in A? (nur den '
                           'Zahlenwert)',
                 'correct_answer': '0.8',
                 'accepted_answers': ['0.8 A'],
                 'explanation': '$I = I_{1} + I_{2} = 0.3 + 0.5 = 0.8$ A.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'Two lamps are connected in parallel; the '
                                                   'currents through them are 0.3 A and 0.5 A. '
                                                   'What is the current in the main line in A? '
                                                   '(number only)',
                                         'correct_answer': '0.8'},
                                  'fr': {'prompt': 'Deux lampes sont branchées en parallèle\xa0; '
                                                   'elles sont traversées par 0.3 A et 0.5 A. '
                                                   "Quelle est l'intensité dans la branche "
                                                   'principale en A\xa0? (valeur numérique '
                                                   'seulement)',
                                         'correct_answer': '0.8'},
                                  'it': {'prompt': 'Due lampade sono collegate in parallelo; le '
                                                   'attraversano 0.3 A e 0.5 A. Qual è la corrente '
                                                   'nel ramo principale in A? (solo il valore '
                                                   'numerico)',
                                         'correct_answer': '0.8'}}},
 'kb-m-113-q3': {'prompt': '$AD$ ist im Dreieck $\\triangle ABC$ die Seitenhalbierende von $BC$, '
                           'und $\\triangle ABC$ hat die Fläche 30 cm². Wie gross ist die Fläche '
                           'von $\\triangle ABD$ (in cm²)?',
                 'correct_answer': '15',
                 'accepted_answers': ['15 cm²', '15 cm^2'],
                 'explanation': 'Die Seitenhalbierende teilt das Dreieck in zwei flächengleiche '
                                'Teile: Fläche von $\\triangle ABD = 30{:}2 = 15$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$AD$ is the median to side $BC$ in triangle '
                                                   '$\\triangle ABC$, and $\\triangle ABC$ has '
                                                   'area 30 cm². What is the area of $\\triangle '
                                                   'ABD$ (in cm²)?',
                                         'correct_answer': '15'},
                                  'fr': {'prompt': '$AD$ est la médiane relative à $BC$ dans le '
                                                   'triangle $\\triangle ABC$, et $\\triangle ABC$ '
                                                   "a une aire de 30 cm². Quelle est l'aire de "
                                                   '$\\triangle ABD$ (en cm²)\xa0?',
                                         'correct_answer': '15'},
                                  'it': {'prompt': '$AD$ è la mediana relativa a $BC$ nel '
                                                   'triangolo $\\triangle ABC$, e $\\triangle ABC$ '
                                                   "ha area 30 cm². Qual è l'area di $\\triangle "
                                                   'ABD$ (in cm²)?',
                                         'correct_answer': '15'}}},
 'kb-m-h140-q2': {'prompt': 'Eine faire Münze und ein fairer Würfel werden unabhängig voneinander '
                            'geworfen. Wie gross ist die Wahrscheinlichkeit, Kopf und eine Sechs '
                            'zu erhalten? Gib das Ergebnis als Bruch an.',
                  'correct_answer': '1/12',
                  'explanation': 'Die beiden Würfe sind unabhängig, also multipliziert man: '
                                 '$P(\\text{Kopf}) \\cdot P(\\text{Sechs}) = \\frac{1}{2} \\cdot '
                                 '\\frac{1}{6} = \\frac{1}{12}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A fair coin and a fair die are thrown '
                                                    'independently of each other. What is the '
                                                    'probability of getting heads and a six? Give '
                                                    'the answer as a fraction.',
                                          'correct_answer': '1/12'},
                                   'fr': {'prompt': 'On lance une pièce équilibrée et un dé '
                                                    "équilibré, indépendamment l'un de l'autre. "
                                                    "Quelle est la probabilité d'obtenir face et "
                                                    'un six\xa0? Donne le résultat sous forme de '
                                                    'fraction.',
                                          'correct_answer': '1/12'},
                                   'it': {'prompt': 'Si lanciano una moneta equilibrata e un dado '
                                                    "equilibrato, in modo indipendente l'uno "
                                                    "dall'altro. Qual è la probabilità di ottenere "
                                                    'testa e un sei? Scrivi il risultato come '
                                                    'frazione.',
                                          'correct_answer': '1/12'}}},
 'kb-m-h144-q2': {'prompt': '$a=(1, 0, 0)$, $b=(2, 0, 0)$. Die beiden Vektoren haben die gleiche '
                            'Richtung. Das Wievielfache von $|a|$ ist $|b|$?',
                  'correct_answer': '2',
                  'accepted_answers': ['2-fach',
                                       '2-fache',
                                       'das 2-Fache',
                                       'doppelt',
                                       '2 mal',
                                       '2x',
                                       '2-mal',
                                       '2fach',
                                       'das Doppelte',
                                       'doppelt so gross',
                                       'zweimal'],
                  'explanation': 'Die Beträge sind 1 und 2, also ist $|b|$ das 2-Fache von $|a|$. '
                                 'Gleiche Richtung, aber verschiedener Betrag: Die Vektoren sind '
                                 'nicht gleich.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$a=(1, 0, 0)$, $b=(2, 0, 0)$. The two vectors '
                                                    'have the same direction. $|b|$ is how many '
                                                    'times $|a|$?',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 times',
                                                               'double',
                                                               'twice as large',
                                                               'twice']},
                                   'fr': {'prompt': '$a=(1 ; 0 ; 0)$, $b=(2 ; 0 ; 0)$. Les deux '
                                                    'vecteurs ont la même direction et le même '
                                                    'sens. $|b|$ vaut combien de fois $|a|$\xa0?',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 fois',
                                                               'le double',
                                                               'deux fois plus grand',
                                                               'deux fois']},
                                   'it': {'prompt': '$a=(1; 0; 0)$, $b=(2; 0; 0)$. I due vettori '
                                                    'hanno la stessa direzione e lo stesso verso. '
                                                    '$|b|$ è quante volte $|a|$?',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 volte',
                                                               'il doppio',
                                                               'due volte più grande',
                                                               'due volte']}}},
 'kb-m-h186-q3': {'prompt': 'Wie gross ist die grösste $x$-Koordinate eines Punktes der Ellipse '
                            '$\\frac{x^{2}}{25}+\\frac{y^{2}}{9}=1$?',
                  'correct_answer': '5',
                  'accepted_answers': ['x=5'],
                  'explanation': '$x$ liegt zwischen $-5$ und 5, die grösste $x$-Koordinate ist 5.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the largest $x$-coordinate of a point '
                                                    'on the ellipse '
                                                    '$\\frac{x^{2}}{25}+\\frac{y^{2}}{9}=1$?',
                                          'correct_answer': '5'},
                                   'fr': {'prompt': "Quelle est la plus grande abscisse d'un point "
                                                    "de l'ellipse "
                                                    '$\\frac{x^{2}}{25}+\\frac{y^{2}}{9}=1$\xa0?',
                                          'correct_answer': '5'},
                                   'it': {'prompt': "Qual è l'ascissa massima di un punto "
                                                    "dell'ellisse "
                                                    '$\\frac{x^{2}}{25}+\\frac{y^{2}}{9}=1$?',
                                          'correct_answer': '5'}}},
 'kb-m-h178-q3': {'prompt': 'Mittelpunkt (2, 0), Radius 5. Welche $x$-Koordinate hat der '
                            'Schnittpunkt des Kreises mit der positiven $x$-Achse?',
                  'correct_answer': '7',
                  'accepted_answers': ['x=7'],
                  'explanation': 'Der Mittelpunkt liegt auf der $x$-Achse; der rechte Schnittpunkt '
                                 'hat die $x$-Koordinate $2+5=7$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Centre (2, 0), radius 5. What is the '
                                                    '$x$-coordinate of the point where the circle '
                                                    'meets the positive $x$-axis?',
                                          'correct_answer': '7'},
                                   'fr': {'prompt': 'Centre (2\xa0; 0), rayon 5. Quelle est '
                                                    "l'abscisse du point d'intersection du cercle "
                                                    'avec le demi-axe positif des $x$\xa0?',
                                          'correct_answer': '7'},
                                   'it': {'prompt': "Centro (2; 0), raggio 5. Qual è l'ascissa del "
                                                    'punto in cui la circonferenza interseca il '
                                                    'semiasse positivo delle $x$?',
                                          'correct_answer': '7'}}},
 'kb-m-h170-q1': {'prompt': 'Wie gross ist der $y$-Achsenabschnitt der Geraden '
                            '$\\frac{x}{2}+\\frac{y}{3}=1$?',
                  'correct_answer': '3',
                  'accepted_answers': ['b=3', 'q=3', 'y=3'],
                  'explanation': 'Der Nenner unter $y$ ist der $y$-Achsenabschnitt 3.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $y$-intercept of the line '
                                                    '$\\frac{x}{2}+\\frac{y}{3}=1$?',
                                          'correct_answer': '3',
                                          'accepted_answers': ['(0, 3)', '(0,3)']},
                                   'fr': {'prompt': "Quelle est l'ordonnée à l'origine de la "
                                                    'droite $\\frac{x}{2}+\\frac{y}{3}=1$\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': "Qual è l'intercetta sull'asse $y$ della retta "
                                                    '$\\frac{x}{2}+\\frac{y}{3}=1$?',
                                          'correct_answer': '3'}}},
 'kb-m-h033-q2': {'prompt': '$f(x)=-x$. Wie gross ist $f(x_{2})-f(x_{1})$, wenn $x_{2}-x_{1}=2$?',
                  'correct_answer': '-2',
                  'explanation': '$f(x_{2})-f(x_{1})=-(x_{2}-x_{1})=-2$. Die Differenz ist '
                                 'negativ, die Funktion fällt.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=-x$. If $x_{2}-x_{1}=2$, what is '
                                                    '$f(x_{2})-f(x_{1})$?',
                                          'correct_answer': '-2'},
                                   'fr': {'prompt': '$f(x)=-x$. Si $x_{2}-x_{1}=2$, combien vaut '
                                                    '$f(x_{2})-f(x_{1})$\xa0?',
                                          'correct_answer': '-2'},
                                   'it': {'prompt': '$f(x)=-x$. Se $x_{2}-x_{1}=2$, quanto vale '
                                                    '$f(x_{2})-f(x_{1})$?',
                                          'correct_answer': '-2'}}},
 'kb-m-h221-q3': {'prompt': "$f(x)=7$. Wie gross ist $f'(5)$?",
                  'correct_answer': '0',
                  'explanation': 'Die Ableitung einer Konstanten ist 0.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "$f(x)=7$. What is $f'(5)$?",
                                          'correct_answer': '0'},
                                   'fr': {'prompt': "$f(x)=7$. Que vaut $f'(5)$\xa0?",
                                          'correct_answer': '0'},
                                   'it': {'prompt': "$f(x)=7$. Quanto vale $f'(5)$?",
                                          'correct_answer': '0'}}},
 'kb-m-h136-q2': {'prompt': '$A$ hat 4 Ergebnisse, $B$ hat 5, $A\\cap B$ hat 2. Wie viele '
                            'Ergebnisse hat $A\\cup B$?',
                  'correct_answer': '7',
                  'accepted_answers': ['7 Ergebnisse'],
                  'explanation': 'Anzahl der Vereinigung: $4+5-2=7$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$A$ has 4 outcomes, $B$ has 5 and $A\\cap B$ '
                                                    'has 2. How many outcomes does $A\\cup B$ '
                                                    'have?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['7 outcomes']},
                                   'fr': {'prompt': '$A$ a 4 issues, $B$ en a 5, $A\\cap B$ en a '
                                                    "2. Combien d'issues a $A\\cup B$\xa0?",
                                          'correct_answer': '7',
                                          'accepted_answers': ['7 issues']},
                                   'it': {'prompt': '$A$ ha 4 esiti, $B$ ne ha 5, $A\\cap B$ ne ha '
                                                    '2. Quanti esiti ha $A\\cup B$?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['7 esiti']}}},
 'kb-m-h235-q3': {'prompt': 'Mit den Ziffern 1, 2, 3 und 4, jede höchstens einmal, sollen '
                            'dreistellige Zahlen gebildet werden. Wie viele gibt es?',
                  'correct_answer': '24',
                  'accepted_answers': ['24 Zahlen'],
                  'explanation': 'Hunderter, Zehner und Einer bilden eine Variation: $A(4,3)=24$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Using the digits 1, 2, 3 and 4, each at most '
                                                    'once, how many three-digit numbers can you '
                                                    'form?',
                                          'correct_answer': '24',
                                          'accepted_answers': ['24 numbers']},
                                   'fr': {'prompt': 'Avec les chiffres 1, 2, 3 et 4, chacun au '
                                                    'plus une fois, combien de nombres à trois '
                                                    'chiffres peut-on former\xa0?',
                                          'correct_answer': '24',
                                          'accepted_answers': ['24 nombres']},
                                   'it': {'prompt': 'Con le cifre 1, 2, 3 e 4, ognuna al massimo '
                                                    'una volta, quanti numeri di tre cifre si '
                                                    'possono formare?',
                                          'correct_answer': '24',
                                          'accepted_answers': ['24 numeri']}}},
 'kb-m-h228-q2': {'prompt': 'Ein Rechteck hat den Umfang 20, eine Seite ist $x$ lang, die andere '
                            "$10-x$. Die Fläche ist $A(x)=x(10-x)$. Für welches $x$ ist $A'(x)=0$?",
                  'correct_answer': '5',
                  'accepted_answers': ['x=5'],
                  'explanation': "$A(x)=10x-x^{2}$, $A'(x)=10-2x=0$, $x=5$.",
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A rectangle has perimeter 20; one side is '
                                                    '$x$, the other $10-x$. The area is '
                                                    "$A(x)=x(10-x)$. For which $x$ is $A'(x)=0$?",
                                          'correct_answer': '5'},
                                   'fr': {'prompt': 'Un rectangle a un périmètre de 20\xa0; un '
                                                    "côté mesure $x$, l'autre $10-x$. L'aire est "
                                                    '$A(x)=x(10-x)$. Pour quelle valeur de $x$ '
                                                    "a-t-on $A'(x)=0$\xa0?",
                                          'correct_answer': '5'},
                                   'it': {'prompt': 'Un rettangolo ha perimetro 20; un lato misura '
                                                    "$x$, l'altro $10-x$. L'area è $A(x)=x(10-x)$. "
                                                    "Per quale $x$ vale $A'(x)=0$?",
                                          'correct_answer': '5'}}},
 'kb-m-224-q2': {'prompt': 'Löse die Gleichung $x^{2}+4x=0$. (Trenne die beiden Lösungen mit einem '
                           'Semikolon.)',
                 'correct_answer': '0; -4',
                 'answers_unordered': True,
                 'explanation': 'Gemeinsamen Faktor ausklammern: $x(x+4)=0$, also $x=0$ oder '
                                '$x=-4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Solve the equation $x^{2}+4x=0$. (Separate the '
                                                   'two roots with a semicolon.)',
                                         'correct_answer': '0; -4'},
                                  'fr': {'prompt': "Résous l'équation $x^{2}+4x=0$. (Sépare les "
                                                   'deux solutions par un point-virgule.)',
                                         'correct_answer': '0; -4'},
                                  'it': {'prompt': "Risolvi l'equazione $x^{2}+4x=0$. (Separa le "
                                                   'due soluzioni con un punto e virgola.)',
                                         'correct_answer': '0; -4'}}},
 'kb-m-222-q2': {'prompt': 'Löse die Gleichung $x^{2}-x-6=0$ mit der Lösungsformel. (Trenne die '
                           'beiden Lösungen durch ein Semikolon.)',
                 'correct_answer': '3; -2',
                 'answers_unordered': True,
                 'explanation': '$a=1$, $b=-1$, $c=-6$, $b^{2}-4ac=1+24=25$, $x=\\frac{1\\pm '
                                '5}{2}$, also $x=3$ oder $x=-2$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Solve the equation $x^{2}-x-6=0$ with the '
                                                   'quadratic formula. (Separate the two roots '
                                                   'with a semicolon.)',
                                         'correct_answer': '3; -2'},
                                  'fr': {'prompt': "Résous l'équation $x^{2}-x-6=0$ avec la "
                                                   'formule de résolution. (Sépare les deux '
                                                   'solutions par un point-virgule.)',
                                         'correct_answer': '3; -2'},
                                  'it': {'prompt': "Risolvi l'equazione $x^{2}-x-6=0$ con la "
                                                   'formula risolutiva. (Separa le due soluzioni '
                                                   'con un punto e virgola.)',
                                         'correct_answer': '3; -2'}}},
 'kb-m-158-q4': {'prompt': 'Kürze $\\frac{x^{2}-4x+4}{x^{2}-4}$. Welchen Wert hat der Bruchterm '
                           'für $x=4$? (vollständig gekürzter Bruch)',
                 'correct_answer': '1/3',
                 'explanation': 'Zähler $(x-2)^{2}$, Nenner $(x-2)(x+2)$; gekürzt '
                                '$\\frac{x-2}{x+2}$, für $x=4$ ergibt das '
                                '$\\frac{2}{6}=\\frac{1}{3}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Simplify $\\frac{x^{2}-4x+4}{x^{2}-4}$. What '
                                                   'is its value for $x=4$? (as a fraction in '
                                                   'lowest terms)',
                                         'correct_answer': '1/3'},
                                  'fr': {'prompt': 'Simplifie $\\frac{x^{2}-4x+4}{x^{2}-4}$. '
                                                   'Quelle est sa valeur pour $x=4$\xa0? (fraction '
                                                   'irréductible)',
                                         'correct_answer': '1/3'},
                                  'it': {'prompt': 'Semplifica $\\frac{x^{2}-4x+4}{x^{2}-4}$. '
                                                   'Quanto vale per $x=4$? (frazione ridotta ai '
                                                   'minimi termini)',
                                         'correct_answer': '1/3'}}},
 'kb-m-254-q3': {'prompt': '$AB$ ist ein Durchmesser des Kreises um $O$, $AB=10$, der Punkt $C$ '
                           'liegt auf dem Kreis, $AC=6$. Berechne die Länge von $BC$.',
                 'correct_answer': '8',
                 'explanation': '$\\angle ACB=90^{\\circ}$, nach dem Satz des Pythagoras ist '
                                '$BC=\\sqrt{10^{2}-6^{2}}=8$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$AB$ is a diameter of circle $O$, $AB=10$, '
                                                   'point $C$ lies on the circle and $AC=6$. Find '
                                                   'the length of $BC$.',
                                         'correct_answer': '8'},
                                  'fr': {'prompt': '$AB$ est un diamètre du cercle de centre $O$, '
                                                   '$AB=10$, le point $C$ est sur le cercle et '
                                                   '$AC=6$. Calcule la longueur $BC$.',
                                         'correct_answer': '8'},
                                  'it': {'prompt': '$AB$ è un diametro della circonferenza di '
                                                   'centro $O$, $AB=10$, il punto $C$ sta sulla '
                                                   'circonferenza e $AC=6$. Calcola la lunghezza '
                                                   'di $BC$.',
                                         'correct_answer': '8'}}},
 'kb-m-273-q2': {'prompt': 'Die Strecken $AC$ und $BD$ schneiden sich im Punkt $O$, $AB\\parallel '
                           'CD$, $OA=3$, $OC=6$, $AB=4$. Berechne die Länge von $CD$.',
                 'correct_answer': '8',
                 'accepted_answers': ['CD=8'],
                 'explanation': 'Wegen $AB\\parallel CD$ gilt $\\triangle OAB$ ~ $\\triangle OCD$ '
                                '(X-Figur), also $\\frac{OA}{OC}=\\frac{AB}{CD}$, d. h. '
                                '$\\frac{3}{6}=\\frac{4}{CD}$, $CD=8$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Segments $AC$ and $BD$ intersect at $O$, '
                                                   '$AB\\parallel CD$, $OA=3$, $OC=6$, $AB=4$. '
                                                   'Find the length of $CD$.',
                                         'correct_answer': '8'},
                                  'fr': {'prompt': 'Les segments $AC$ et $BD$ se coupent en $O$, '
                                                   '$AB\\parallel CD$, $OA=3$, $OC=6$, $AB=4$. '
                                                   'Calcule la longueur $CD$.',
                                         'correct_answer': '8'},
                                  'it': {'prompt': 'I segmenti $AC$ e $BD$ si intersecano nel '
                                                   'punto $O$, $AB\\parallel CD$, $OA=3$, $OC=6$, '
                                                   '$AB=4$. Calcola la lunghezza di $CD$.',
                                         'correct_answer': '8'}}},
 'kb-m-175-q4': {'prompt': 'Beim Beweis des Satzes des Pythagoras mit dem Quadrat $(a+b)^{2}$ gilt '
                           '$a+b = 7$ und $ab = 12$. Wie gross ist $c^{2} = a^{2} + b^{2}$?',
                 'correct_answer': '25',
                 'accepted_answers': ['c²=25'],
                 'explanation': '$a^{2} + b^{2} = (a+b)^{2} - 2ab = 49 - 24 = 25$, also $c^{2} = '
                                '25$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': "In the proof of Pythagoras' theorem with the "
                                                   'square $(a+b)^{2}$, $a+b = 7$ and $ab = 12$. '
                                                   'What is $c^{2} = a^{2} + b^{2}$?',
                                         'correct_answer': '25'},
                                  'fr': {'prompt': 'Dans la démonstration du théorème de Pythagore '
                                                   'avec le carré $(a+b)^{2}$, on a $a+b = 7$ et '
                                                   '$ab = 12$. Que vaut $c^{2} = a^{2} + b^{2}$\xa0'
                                                   '?',
                                         'correct_answer': '25'},
                                  'it': {'prompt': 'Nella dimostrazione del teorema di Pitagora '
                                                   'con il quadrato $(a+b)^{2}$, si ha $a+b = 7$ e '
                                                   '$ab = 12$. Quanto vale $c^{2} = a^{2} + '
                                                   'b^{2}$?',
                                         'correct_answer': '25'}}},
 'kb-m-h022-q1': {'prompt': 'Die positiven Zahlen $x$ und $y$ erfüllen $x+y=10$. Wie gross ist der '
                            'grösste Wert von $xy$?',
                  'correct_answer': '25',
                  'accepted_answers': ['xy=25'],
                  'explanation': 'Das Produkt ist am grössten für $x=y=5$, der Maximalwert ist '
                                 '$5\\times 5=25$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Positive numbers $x$ and $y$ satisfy '
                                                    '$x+y=10$. What is the maximum of $xy$?',
                                          'correct_answer': '25'},
                                   'fr': {'prompt': 'Les nombres positifs $x$ et $y$ vérifient '
                                                    '$x+y=10$. Quel est le maximum de $xy$\xa0?',
                                          'correct_answer': '25'},
                                   'it': {'prompt': 'I numeri positivi $x$ e $y$ soddisfano '
                                                    '$x+y=10$. Qual è il massimo di $xy$?',
                                          'correct_answer': '25'}}},
 'kb-m-h073-q1': {'prompt': 'Berechne $2\\cos^{2}60^{\\circ}-1$.',
                  'correct_answer': '-1/2',
                  'accepted_answers': ['-0.5', '-2/4'],
                  'explanation': '$\\cos 60^{\\circ}=\\frac{1}{2}$, '
                                 '$2\\cdot\\left(\\frac{1}{2}\\right)^{2}-1=\\frac{1}{2}-1=-\\frac{1}{2}$. '
                                 'Das ist $\\cos 120^{\\circ}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compute $2\\cos^{2}60^{\\circ}-1$.',
                                          'correct_answer': '-1/2',
                                          'accepted_answers': ['-2/4']},
                                   'fr': {'prompt': 'Calcule $2\\cos^{2}60^{\\circ}-1$.',
                                          'correct_answer': '-1/2',
                                          'accepted_answers': ['-2/4']},
                                   'it': {'prompt': 'Calcola $2\\cos^{2}60^{\\circ}-1$.',
                                          'correct_answer': '-1/2',
                                          'accepted_answers': ['-2/4']}}},
 'kb-m-h100-q2': {'prompt': 'Wie gross ist der Imaginärteil von $(1+2i) + (3+4i)$?',
                  'correct_answer': '6',
                  'explanation': 'Imaginärteil plus Imaginärteil, $2 + 4 = 6$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the imaginary part of $(1+2i) + '
                                                    '(3+4i)$?',
                                          'correct_answer': '6'},
                                   'fr': {'prompt': 'Quelle est la partie imaginaire de $(1+2i) + '
                                                    '(3+4i)$\xa0?',
                                          'correct_answer': '6'},
                                   'it': {'prompt': 'Qual è la parte immaginaria di $(1+2i) + '
                                                    '(3+4i)$?',
                                          'correct_answer': '6'}}},
 'kb-p-h043-q3': {'prompt': 'Die Satelliten $A$ und $B$ bewegen sich gleichförmig auf Kreisbahnen '
                            'um denselben Planeten. Der Bahnradius von $B$ ist 4-mal so gross wie '
                            'der von $A$, die Umlaufzeit von $A$ beträgt 3 h. Wie gross ist die '
                            'Umlaufzeit von $B$ in h? (Nur den Zahlenwert angeben.)',
                  'correct_answer': '24',
                  'accepted_answers': ['24 h'],
                  'explanation': 'Aus $T = 2\\pi \\sqrt{\\frac{r^{3}}{GM}}$ folgt, dass $T$ '
                                 'proportional zu $r^{\\frac{3}{2}}$ ist: $T_{B} = 3 \\times '
                                 '4^{\\frac{3}{2}} = 3 \\times 8 = 24$ h. Wer $T$ proportional zu '
                                 '$r$ annimmt, erhält 12 h.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Satellites $A$ and $B$ move uniformly on '
                                                    'circular orbits around the same planet. The '
                                                    'orbital radius of $B$ is 4 times that of $A$, '
                                                    'and the period of $A$ is 3 h. What is the '
                                                    'period of $B$, in h? (Enter the number only.)',
                                          'correct_answer': '24'},
                                   'fr': {'prompt': 'Les satellites $A$ et $B$ décrivent des '
                                                    'mouvements circulaires uniformes autour de la '
                                                    "même planète. Le rayon de l'orbite de $B$ "
                                                    'vaut 4 fois celui de $A$, et la période de '
                                                    '$A$ est de 3 h. Quelle est la période de $B$, '
                                                    'en h\xa0? (Indique seulement la valeur '
                                                    'numérique.)',
                                          'correct_answer': '24'},
                                   'it': {'prompt': 'I satelliti $A$ e $B$ si muovono di moto '
                                                    'circolare uniforme attorno allo stesso '
                                                    "pianeta. Il raggio dell'orbita di $B$ è 4 "
                                                    'volte quello di $A$ e il periodo di $A$ è 3 '
                                                    'h. Quanto vale il periodo di $B$, in h? '
                                                    '(Indica solo il valore numerico.)',
                                          'correct_answer': '24'}}},
 'kb-m-092-q3': {'prompt': 'Die Orte $A$ und $B$ sind 36 km voneinander entfernt. Eine '
                           'Velofahrerin startet in $A$, gleichzeitig startet ein Fussgänger in '
                           '$B$. Bewegen sie sich aufeinander zu, treffen sie sich nach 2 Stunden. '
                           'Bewegen sich beide in Richtung von $A$ nach $B$, holt die Velofahrerin '
                           'den Fussgänger nach 6 Stunden ein. Bestimme beide Geschwindigkeiten. '
                           '(Zuerst die Velofahrerin, dann der Fussgänger, in km/h, durch ein '
                           'Semikolon getrennt)',
                 'correct_answer': '12; 6',
                 'accepted_answers': ['12;6',
                                      '12 ; 6',
                                      '12 ;6',
                                      '12, 6',
                                      '12 km/h, 6 km/h',
                                      '12 km/h; 6 km/h',
                                      '12km/h;6km/h'],
                 'explanation': 'Velofahrerin $x$ km/h, Fussgänger $y$ km/h: Begegnung '
                                '$2(x+y)=36$, Einholen $6(x-y)=36$, also $x+y=18$, $x-y=6$. '
                                'Lösung: $x=12$, $y=6$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Places $A$ and $B$ are 36 km apart. A cyclist '
                                                   'sets off from $A$ and, at the same time, a '
                                                   'walker sets off from $B$. Moving towards each '
                                                   'other, they meet after 2 hours. If both move '
                                                   'in the direction from $A$ to $B$, the cyclist '
                                                   'catches up with the walker after 6 hours. Find '
                                                   'both speeds. (Cyclist first, then walker, in '
                                                   'km/h, separated by a semicolon)',
                                         'correct_answer': '12; 6'},
                                  'fr': {'prompt': 'Les localités $A$ et $B$ sont distantes de 36 '
                                                   'km. Une cycliste part de $A$ et, au même '
                                                   "moment, un piéton part de $B$. S'ils vont l'un "
                                                   "vers l'autre, ils se croisent au bout de 2 "
                                                   "heures. S'ils se déplacent tous les deux dans "
                                                   'le sens de $A$ vers $B$, la cycliste rattrape '
                                                   'le piéton au bout de 6 heures. Trouve les deux '
                                                   "vitesses. (D'abord la cycliste, puis le "
                                                   'piéton, en km/h, séparées par un '
                                                   'point-virgule)',
                                         'correct_answer': '12; 6'},
                                  'it': {'prompt': 'Le località $A$ e $B$ distano 36 km. Una '
                                                   'ciclista parte da $A$ e, nello stesso momento, '
                                                   "un pedone parte da $B$. Andando l'uno verso "
                                                   "l'altra si incontrano dopo 2 ore. Se entrambi "
                                                   'si muovono nella direzione da $A$ a $B$, la '
                                                   'ciclista raggiunge il pedone dopo 6 ore. Trova '
                                                   'le due velocità. (Prima la ciclista, poi il '
                                                   'pedone, in km/h, separate da un punto e '
                                                   'virgola)',
                                         'correct_answer': '12; 6'}}},
 'kb-m-092-q4': {'prompt': 'Aus Salzwasser mit 10% Salz und Salzwasser mit 20% Salz sollen 50 kg '
                           'Salzwasser mit 16% Salz gemischt werden. Wie viele kg von jeder Sorte '
                           'braucht es? (Zuerst 10%, dann 20%, in kg, durch ein Semikolon '
                           'getrennt)',
                 'correct_answer': '20; 30',
                 'accepted_answers': ['20;30',
                                      '20 ; 30',
                                      '20 ;30',
                                      '20, 30',
                                      '20 kg, 30 kg',
                                      '20 kg; 30 kg',
                                      '20kg;30kg'],
                 'explanation': '$x$ kg mit 10%, $y$ kg mit 20%: $x+y=50$, $0.1x+0.2y=50\\times '
                                '0.16=8$. Lösung: $x=20$, $y=30$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Salt water with 10% salt and salt water with '
                                                   '20% salt are mixed to make 50 kg of salt water '
                                                   'with 16% salt. How many kg of each are needed? '
                                                   '(10% first, then 20%, in kg, separated by a '
                                                   'semicolon)',
                                         'correct_answer': '20; 30'},
                                  'fr': {'prompt': "On mélange de l'eau salée à 10% de sel et de "
                                                   "l'eau salée à 20% de sel pour obtenir 50 kg "
                                                   "d'eau salée à 16% de sel. Combien de kg de "
                                                   "chaque sorte faut-il\xa0? (D'abord 10%, puis "
                                                   '20%, en kg, séparés par un point-virgule)',
                                         'correct_answer': '20; 30'},
                                  'it': {'prompt': 'Si mescolano acqua salata al 10% di sale e '
                                                   'acqua salata al 20% di sale per ottenere 50 kg '
                                                   'di acqua salata al 16% di sale. Quanti kg di '
                                                   'ciascun tipo servono? (Prima 10%, poi 20%, in '
                                                   'kg, separati da un punto e virgola)',
                                         'correct_answer': '20; 30'}}},
 'kb-m-290-q5': {'prompt': 'Auf einer Seite der Fahrbahn stehen 40 m Strassenrand für Parkplätze '
                           'zur Verfügung. Jeder Parkplatz ist 2.5 m breit (senkrechter Abstand '
                           'benachbarter Markierungslinien). Senkrechtparkplätze brauchen je 2.5 m '
                           'Strassenrand; bei Schrägparkplätzen bilden die Linien mit der Fahrbahn '
                           'einen spitzen Winkel von 30°. Wie viele Senkrecht- und wie viele '
                           'Schrägparkplätze haben höchstens Platz? (In dieser Reihenfolge, durch '
                           'ein Semikolon getrennt)',
                 'correct_answer': '16; 8',
                 'accepted_answers': ['16;8', '16 ; 8', '16 ;8', '16, 8', '16 8', '16 und 8'],
                 'explanation': 'Senkrecht: $40:2.5=16$ Parkplätze. Schräg braucht jeder '
                                '$2.5:\\sin 30^{\\circ}=5$ m Strassenrand, $40:5=8$ Parkplätze.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'On one side of the roadway, 40 m of kerb is '
                                                   'available for parking. Each space is 2.5 m '
                                                   'wide (perpendicular distance between '
                                                   'neighbouring marking lines). Perpendicular '
                                                   'spaces take 2.5 m of kerb each; for angled '
                                                   'spaces the lines make an acute angle of 30° '
                                                   'with the roadway. What is the largest number '
                                                   'of perpendicular spaces and of angled spaces? '
                                                   '(In this order, separated by a semicolon)',
                                         'correct_answer': '16; 8'},
                                  'fr': {'prompt': "D'un côté de la chaussée, 40 m de bord de "
                                                   'route sont disponibles pour des places de '
                                                   'parc. Chaque place a 2.5 m de large (distance '
                                                   'perpendiculaire entre lignes voisines). Les '
                                                   'places en bataille occupent chacune 2.5 m de '
                                                   'bord de route\xa0; pour les places en épi, les '
                                                   'lignes forment un angle aigu de 30° avec la '
                                                   'chaussée. Combien de places en bataille et '
                                                   'combien de places en épi peut-on aménager au '
                                                   'plus\xa0? (Dans cet ordre, séparés par un '
                                                   'point-virgule)',
                                         'correct_answer': '16; 8'},
                                  'it': {'prompt': 'Su un lato della carreggiata sono disponibili '
                                                   '40 m di bordo strada per i parcheggi. Ogni '
                                                   'posto è largo 2.5 m (distanza perpendicolare '
                                                   'tra linee vicine). I posti a pettine occupano '
                                                   'ciascuno 2.5 m di bordo strada; per i posti a '
                                                   'spina di pesce le linee formano un angolo '
                                                   'acuto di 30° con la carreggiata. Quanti posti '
                                                   'a pettine e quanti a spina di pesce si possono '
                                                   "ricavare al massimo? (In quest'ordine, "
                                                   'separati da un punto e virgola)',
                                         'correct_answer': '16; 8'}}},
 'kb-m-261-q2': {'prompt': '$OA$ ist ein Radius des Kreises um $O$. Die Gerade $l$ geht durch $A$, '
                           'und $l\\perp OA$. Wie viele gemeinsame Punkte haben $l$ und der Kreis?',
                 'correct_answer': '1',
                 'explanation': '$l$ geht durch den äusseren Endpunkt $A$ des Radius und steht '
                                'senkrecht auf ihm, ist also eine Tangente; eine Tangente hat mit '
                                'dem Kreis genau 1 gemeinsamen Punkt.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$OA$ is a radius of the circle with centre '
                                                   '$O$. The line $l$ passes through $A$ and '
                                                   '$l\\perp OA$. How many points do $l$ and the '
                                                   'circle have in common?',
                                         'correct_answer': '1'},
                                  'fr': {'prompt': '$OA$ est un rayon du cercle de centre $O$. La '
                                                   'droite $l$ passe par $A$ et $l\\perp OA$. '
                                                   'Combien de points communs $l$ et le cercle '
                                                   'ont-ils\xa0?',
                                         'correct_answer': '1'},
                                  'it': {'prompt': '$OA$ è un raggio della circonferenza di centro '
                                                   '$O$. La retta $l$ passa per $A$ e $l\\perp '
                                                   'OA$. Quanti punti in comune hanno $l$ e la '
                                                   'circonferenza?',
                                         'correct_answer': '1'}}},
 'kb-m-252-q2': {'prompt': 'Im Kreis um $O$ ist $\\angle AOB=\\angle COD=50^{\\circ}$ und die '
                           'Sehne $AB=6$. Berechne die Länge der Sehne $CD$.',
                 'correct_answer': '6',
                 'explanation': 'Im selben Kreis gehören zu gleichen Zentriwinkeln gleiche Sehnen, '
                                'also $CD=AB=6$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the circle with centre $O$, $\\angle '
                                                   'AOB=\\angle COD=50^{\\circ}$ and chord $AB=6$. '
                                                   'Find the length of chord $CD$.',
                                         'correct_answer': '6'},
                                  'fr': {'prompt': 'Dans le cercle de centre $O$, $\\angle '
                                                   'AOB=\\angle COD=50^{\\circ}$ et la corde '
                                                   '$AB=6$. Calcule la longueur de la corde $CD$.',
                                         'correct_answer': '6'},
                                  'it': {'prompt': 'Nella circonferenza di centro $O$, $\\angle '
                                                   'AOB=\\angle COD=50^{\\circ}$ e la corda '
                                                   '$AB=6$. Calcola la lunghezza della corda $CD$.',
                                         'correct_answer': '6'}}},
 'kb-m-p092-q3': {'prompt': 'Der Zug fährt um 16 Uhr ab. Wie viel Uhr nachmittags ist das?',
                  'correct_answer': '4',
                  'accepted_answers': ['4 Uhr', '4:00', '4 Uhr nachmittags', '4:00 Uhr'],
                  'explanation': 'Nach 12 Uhr mittags zählt man im 24-Stunden-Format weiter. $16 - '
                                 '12 = 4$, also 4 Uhr nachmittags.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The train leaves at 16:00. What time in the '
                                                    'afternoon is that?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['4 p.m.',
                                                               '4 pm',
                                                               "4 o'clock",
                                                               '4:00 p.m.']},
                                   'fr': {'prompt': 'Le train part à 16 h. Quelle heure de '
                                                    "l'après-midi est-ce\xa0?",
                                          'correct_answer': '4',
                                          'accepted_answers': ['4 h',
                                                               '4 heures',
                                                               "4 heures de l'après-midi",
                                                               '4 h 00']},
                                   'it': {'prompt': 'Il treno parte alle 16. Che ora del '
                                                    'pomeriggio è?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['le 4',
                                                               'le 4 del pomeriggio',
                                                               'le 4:00',
                                                               'ore 4',
                                                               'alle 4',
                                                               'le 4 di pomeriggio',
                                                               '4 del pomeriggio']}}},
 'kb-m-p182-q3': {'prompt': 'Eine Schnur von $\\frac{3}{4}$ m wird in 3 gleich lange Stücke '
                            'geschnitten. Wie viele Meter ist jedes Stück lang?',
                  'correct_answer': '1/4',
                  'accepted_answers': ['3/12',
                                       '0.25',
                                       '1/4 m',
                                       '0.25 m',
                                       '0,25 Meter',
                                       '1/4 Meter'],
                  'explanation': '$\\frac{3}{4}$ m auf 3 Stücke verteilen: $\\frac{3}{4} : 3 = '
                                 '\\frac{3}{12} = \\frac{1}{4}$. Jedes Stück ist $\\frac{1}{4}$ m '
                                 'lang.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A $\\frac{3}{4}$ m piece of string is cut '
                                                    'into 3 equal pieces. How many metres long is '
                                                    'each piece?',
                                          'correct_answer': '1/4',
                                          'accepted_answers': ['0.25 metres', '1/4 metre']},
                                   'fr': {'prompt': 'Une ficelle de $\\frac{3}{4}$ m est coupée en '
                                                    '3 morceaux égaux. Combien de mètres mesure '
                                                    'chaque morceau\xa0?',
                                          'correct_answer': '1/4',
                                          'accepted_answers': ['0,25 mètre', '1/4 de mètre']},
                                   'it': {'prompt': 'Uno spago di $\\frac{3}{4}$ m viene tagliato '
                                                    'in 3 pezzi uguali. Quanti metri è lungo ogni '
                                                    'pezzo?',
                                          'correct_answer': '1/4',
                                          'accepted_answers': ['0,25 metri', '1/4 di metro']}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=6·10^4 W=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=60 kW=60000 W'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=10^-4 V=0.1 mV'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=1·10^-4 V=0.1 mV'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=0.0001 V=0.1 mV'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=0.1 mV'),
    ('kb-p-087-q2', ('de', 'en', 'fr', 'it'), 'λ=3 m'),
    ('kb-p-087-q2', ('de', 'en', 'fr', 'it'), 'λ=3·10^0 m=3 m'),
    ('kb-p-007-q3', ('de', 'en', 'fr', 'it'), 's=3·10^3 m=3000 m'),
    ('kb-p-007-q3', ('de', 'en', 'fr', 'it'), 's=3 km=3000 m'),
    ('kb-p-007-q3', ('de', 'en', 'fr', 'it'), 's=3·10^3=3000 m'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=10^7 Hz=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=1·10^7 Hz=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=10000000 Hz=10 MHz'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), 'x=3; y=2'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), 'y=2; x=3'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), '3; 2'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), 'd=10'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), 'D=10'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), '10 cm'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'P_50=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'Q2=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'Q_2=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'x_3=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), '5'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), 'a_6=30'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), '20+5·2=30'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), 'a_6=20+5·2=30'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), 'q=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), '1-p=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), 'q=1-p=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), 'q=1-1/5=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), '1-1/5=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), '4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), '1-p=1-1/5=4/5'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), "v'=0.8"),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'v_f=0.8'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'v_e=0.8'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'v=0.8'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'u=0.8'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), "v'=0.8 m/s"),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_ges=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I=0.3+0.5=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_1+I_2=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_1+I_2=0.3+0.5=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I=I_1+I_2=0.8'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f_2=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=20/2=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), "f'=10 MHz"),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f_D=10 MHz'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A_ABD=15 cm²'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A(ABD)=15'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'Fläche ABD = 15 cm²'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A_ABD=30:2=15'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A=15'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A_1=15'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A(ABD)=15 cm²'),
    ('kb-m-113-q3', ('en',), 'area of ABD = 15 cm²'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(Kopf und 6)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(Kopf und Sechs)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(A∩B)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(A)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(Kopf und 6)=1/2·1/6=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(6 und Kopf)=1/12'),
    ('kb-m-h140-q2', ('en',), 'P(heads and six)=1/12'),
    ('kb-m-h140-q2', ('en',), 'P(heads and 6)=1/12'),
    ('kb-m-h140-q2', ('fr',), 'P(face et 6)=1/12'),
    ('kb-m-h140-q2', ('it',), 'P(testa e 6)=1/12'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|b|/|a|=2'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|b|:|a|=2'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|b|=2|a|'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '2'),
    ('kb-m-h186-q3', ('de', 'en', 'fr', 'it'), 'x_max=5'),
    ('kb-m-h186-q3', ('de', 'en', 'fr', 'it'), 'a=5'),
    ('kb-m-h186-q3', ('de', 'en', 'fr', 'it'), 'x=5'),
    ('kb-m-h178-q3', ('de', 'en', 'fr', 'it'), 'x_S=7'),
    ('kb-m-h178-q3', ('de', 'en', 'fr', 'it'), 'x=7'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'f(0)=3'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'y(0)=3'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'y=3 bei x=0'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'x=0; y=3'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'y=3'),
    ('kb-m-h170-q1', ('en',), 'y=3 at x=0'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'Δy=-2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'Δf=-2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'f(x_2)-f(x_1)=-(x_2-x_1)=-2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'f(x_2)-f(x_1)=-2'),
    ('kb-m-h221-q3', ('de', 'en', 'fr', 'it'), "f'(x)=0"),
    ('kb-m-h221-q3', ('de', 'en', 'fr', 'it'), "f'(5)=0"),
    ('kb-m-h221-q3', ('de', 'en', 'fr', 'it'), '0'),
    ('kb-m-h136-q2', ('de', 'en', 'fr', 'it'), 'n(A∪B)=4+5-2=7'),
    ('kb-m-h136-q2', ('de', 'en', 'fr', 'it'), 'n(A∪B)=7'),
    ('kb-m-h136-q2', ('de', 'en', 'fr', 'it'), '|A∪B|=4+5-2=7'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), 'P(4,3)=24'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), '24 dreistellige Zahlen'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), 'A(4,3)=24'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), '24 Zahlen'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), 'P(4;3)=24'),
    ('kb-m-h235-q3', ('en',), '24 three-digit numbers'),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), "A'(x)=10-2x=0; x=5"),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), "A'(x)=10-2x; 10-2x=0; x=5"),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), '10-2x=0; x=5'),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), "A'(x)=10-2x=0; 2x=10; x=5"),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x(x+4)=0; x=0; x=-4'),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x·(x+4)=0; x=0; x=-4'),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x=0; x=-4'),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x(x+4)=0; x=-4; x=0'),
    ('kb-m-222-q2', ('de', 'en', 'fr', 'it'), '(x-3)(x+2)=0; x=3; x=-2'),
    ('kb-m-222-q2', ('de', 'en', 'fr', 'it'), '(x-3)·(x+2)=0; x=3; x=-2'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x-2)/(x+2)=1/3'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x-2)/(x+2); 1/3'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x-2)/(x+2)=2/6=1/3'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '2/6=1/3'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), 'BC²=64 also BC=8'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), 'BC²=100-36=64, also BC=8'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), 'BC²=64; BC=8'),
    ('kb-m-254-q3', ('en',), 'BC²=64 so BC=8'),
    ('kb-m-254-q3', ('fr',), 'BC²=64 donc BC=8'),
    ('kb-m-254-q3', ('it',), 'BC²=64 quindi BC=8'),
    ('kb-m-273-q2', ('de', 'en', 'fr', 'it'), '3/6=4/CD also CD=8'),
    ('kb-m-273-q2', ('de', 'en', 'fr', 'it'), '3/6=4/CD; CD=8'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'c²=(a+b)²-2ab=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), '(a+b)²-2ab=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'c²=(a+b)²-2ab=49-24=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'c²=49-24=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'a²+b²=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'a²+b²=(a+b)²-2ab=25'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), 'x=5; y=5; xy=25'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), 'x=y=5; xy=25'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), '25 bei x=5'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), '5·5=25'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), 'x=5; y=5; x·y=25'),
    ('kb-m-h022-q1', ('en',), '25 at x=5'),
    ('kb-m-h073-q1', ('de', 'en', 'fr', 'it'), '2cos²(60°)-1=-1/2'),
    ('kb-m-h073-q1', ('de', 'en', 'fr', 'it'), '2·cos²(60°)-1=-1/2'),
    ('kb-m-h073-q1', ('de', 'en', 'fr', 'it'), '2cos²60°-1=-1/2'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '(1+2i)+(3+4i)=4+6i; 6'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '4+6i; 6'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '2+4=6'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), '3·4^(3/2)=24'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), '3·4^1.5=24'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), 'T_B=3·4^(3/2)=24 h'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), '3·8=24'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), '3·√64=24'),
    ('kb-m-092-q3', ('de', 'en', 'fr', 'it'), 'Velofahrerin 12 km/h, Fussgänger 6 km/h'),
    ('kb-m-092-q3', ('de', 'en', 'fr', 'it'), 'Velofahrerin 12 km/h und Fussgänger 6 km/h'),
    ('kb-m-092-q3', ('de', 'en', 'fr', 'it'), 'Fussgänger 6 km/h, Velofahrerin 12 km/h'),
    ('kb-m-092-q3', ('de', 'en', 'fr', 'it'), '12 km/h und 6 km/h'),
    ('kb-m-092-q3', ('en',), 'cyclist 12 km/h, walker 6 km/h'),
    ('kb-m-092-q3', ('en',), 'cyclist 12 km/h and walker 6 km/h'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '10%: 20 kg; 20%: 30 kg'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '20 kg mit 10%; 30 kg mit 20%'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '20 kg; 30 kg'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '10 %: 20 kg, 20 %: 30 kg'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '20%: 30 kg; 10%: 20 kg'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), '16 Senkrechtparkplätze; 8 Schrägparkplätze'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), '16 Parkplätze; 8 Parkplätze'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), '16; 8'),
    ('kb-m-290-q5', ('en',), '16 perpendicular spaces; 8 angled spaces'),
    ('kb-m-290-q5', ('en',), '16 spaces; 8 spaces'),
    ('kb-m-261-q2', ('fr',), '1 seul point'),
    ('kb-m-261-q2', ('fr',), '1 seul point commun'),
    ('kb-m-261-q2', ('fr',), 'un seul point commun'),
    ('kb-m-261-q2', ('it',), '1 solo punto'),
    ('kb-m-261-q2', ('it',), '1 solo punto in comune'),
    ('kb-m-261-q2', ('it',), 'un solo punto in comune'),
    ('kb-m-261-q2', ('de',), 'nur 1 Punkt'),
    ('kb-m-261-q2', ('de',), '1 einziger Punkt'),
    ('kb-m-252-q2', ('de', 'en', 'fr', 'it'), '6 lang'),
    ('kb-m-252-q2', ('de', 'en', 'fr', 'it'), '6'),
    ('kb-m-252-q2', ('en',), '6 long'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), '8 lang'),
    ('kb-m-p092-q3', ('en',), '4:00 pm'),
    ('kb-m-p092-q3', ('en',), '4 in the afternoon'),
    ('kb-m-p092-q3', ('en',), "4 o'clock in the afternoon"),
    ('kb-m-p092-q3', ('en',), '4 pm'),
    ('kb-m-p092-q3', ('en',), '4:00 p.m.'),
    ('kb-m-p092-q3', ('fr',), '4h00'),
    ('kb-m-p092-q3', ('fr',), "4 h de l'après-midi"),
    ('kb-m-p092-q3', ('fr',), "4 heures de l'après-midi"),
    ('kb-m-p092-q3', ('de',), '4:00 Uhr nachmittags'),
    ('kb-m-p092-q3', ('de',), '4 Uhr am Nachmittag'),
    ('kb-m-p092-q3', ('de',), '4 Uhr nachmittags'),
    ('kb-m-p092-q3', ('it',), 'le 4 del pomeriggio'),
    ('kb-m-p092-q3', ('it',), '4 del pomeriggio'),
    ('kb-m-p182-q3', ('de', 'en', 'fr', 'it'), '1/4 m lang'),
    ('kb-m-p182-q3', ('de', 'en', 'fr', 'it'), '1/4 m pro Stück'),
    ('kb-m-p182-q3', ('de', 'en', 'fr', 'it'), '0.25 m lang'),
    ('kb-m-p182-q3', ('de', 'en', 'fr', 'it'), '0.25 m pro Stück'),
    ('kb-m-p182-q3', ('de', 'en', 'fr', 'it'), '1/4 m'),
    ('kb-m-p182-q3', ('en',), '1/4 m per piece'),
    ('kb-m-p182-q3', ('en',), '1/4 m long'),
    ('kb-m-p182-q3', ('fr',), '1/4 m de long'),
    ('kb-m-p182-q3', ('fr',), '1/4 m par morceau'),
    ('kb-m-p182-q3', ('it',), '1/4 m di lunghezza'),
    ('kb-m-p182-q3', ('it',), '1/4 m per pezzo'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), '0.8 m/s nach rechts'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), '+0.8 m/s'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), '0.8 nach rechts'),
    ('kb-p-h093-q4', ('en',), '0.8 m/s to the right'),
    ('kb-p-h093-q4', ('fr',), '0.8 m/s vers la droite'),
    ('kb-p-h093-q4', ('it',), '0.8 m/s verso destra'),
]

WRONG = [
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=6·10^3 W=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=6·10^9 W=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=7·10^4 W=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=6·10^4 N=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=6000 W=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=70000 W=60000 W'),
    ('kb-p-046-q4', ('de', 'en', 'fr', 'it'), 'P=600 kW=60000 W'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=10^-3 V=0.1 mV'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=10^5 kg=0.1 mV'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=0.001 V=0.1 mV'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=10^-4 A=0.1 mV'),
    ('kb-p-h142-q4', ('de', 'en', 'fr', 'it'), 'U=2·10^-4 V=0.1 mV'),
    ('kb-p-087-q2', ('de', 'en', 'fr', 'it'), 'λ=3·10^2 m=3 m'),
    ('kb-p-087-q2', ('de', 'en', 'fr', 'it'), 'λ=3·10^5 km=3 m'),
    ('kb-p-007-q3', ('de', 'en', 'fr', 'it'), 's=3·10^2 m=3000 m'),
    ('kb-p-007-q3', ('de', 'en', 'fr', 'it'), 's=30 km=3000 m'),
    ('kb-p-007-q3', ('de', 'en', 'fr', 'it'), 's=2·10^3 m=3000 m'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=10^6 Hz=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=10^7 m=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f=2·10^7 Hz=10 MHz'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), 'y=3; b=2'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), 'a=3; x=2'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), 'y=3; x=2'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), 'a=3; y=2'),
    ('kb-m-089-q2', ('de', 'en', 'fr', 'it'), 'x=3; b=2'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), 'C=10'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), 'P=10'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), 'A=10'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), 'U=10'),
    ('kb-m-p191-q2', ('de', 'en', 'fr', 'it'), 'r=10'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'Q1=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'Q3=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'Q_1=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'Q_3=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'P_25=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'P_75=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'x_2=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'x_4=5'),
    ('kb-m-h129-q3', ('de', 'en', 'fr', 'it'), 'P_40=5'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), 'S_6=30'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), 'd=30'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), 'a_1=30'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), 'a_5=30'),
    ('kb-m-h206-q1', ('de', 'en', 'fr', 'it'), 'S_6=20+5·2=30'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), 'p=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), 'q=1/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), 'p=1-1/5=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), '1-q=4/5'),
    ('kb-m-h254-q1', ('de', 'en', 'fr', 'it'), 'q=1-1/5=3/5'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'v_0=0.8'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'v_A=0.8'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'v_B=0.8'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), "v'=0.9"),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), 'v_0=0.8 m/s'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_1=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_2=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_3=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_0=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_1-I_2=0.8'),
    ('kb-p-064-q2', ('de', 'en', 'fr', 'it'), 'I_1+I_2=0.9'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f_0=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f_1=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'T=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'B=10 MHz'),
    ('kb-p-h123-q2', ('de', 'en', 'fr', 'it'), 'f_P=10 MHz'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A_ABC=15 cm²'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A(ABC)=15'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A_ABD=30'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A_ADC=15 cm²'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'Fläche ABC = 15 cm²'),
    ('kb-m-113-q3', ('de', 'en', 'fr', 'it'), 'A_ABD=30:2=14'),
    ('kb-m-113-q3', ('en',), 'area of ABC = 15 cm²'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(Kopf oder 6)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(A∪B)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(Kopf)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(Zahl und 6)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(Kopf und 5)=1/12'),
    ('kb-m-h140-q2', ('de', 'en', 'fr', 'it'), 'P(6)=1/12'),
    ('kb-m-h140-q2', ('en',), 'P(heads or 6)=1/12'),
    ('kb-m-h140-q2', ('en',), 'P(tails and 6)=1/12'),
    ('kb-m-h140-q2', ('fr',), 'P(pile et 6)=1/12'),
    ('kb-m-h140-q2', ('it',), 'P(croce e 6)=1/12'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|a|/|b|=2'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|a|=2|b|'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|a|=2'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|a|:|b|=2'),
    ('kb-m-h144-q2', ('de', 'en', 'fr', 'it'), '|b|/|a|=3'),
    ('kb-m-h186-q3', ('de', 'en', 'fr', 'it'), 'x_min=5'),
    ('kb-m-h186-q3', ('de', 'en', 'fr', 'it'), 'b=5'),
    ('kb-m-h186-q3', ('de', 'en', 'fr', 'it'), 'y_max=5'),
    ('kb-m-h186-q3', ('de', 'en', 'fr', 'it'), 'c=5'),
    ('kb-m-h178-q3', ('de', 'en', 'fr', 'it'), 'y_S=7'),
    ('kb-m-h178-q3', ('de', 'en', 'fr', 'it'), 'r=7'),
    ('kb-m-h178-q3', ('de', 'en', 'fr', 'it'), 'x_S=8'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'y=0; x=3'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'f(3)=0'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'x=3'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'y=3 bei x=2'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'f(1)=3'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'x=2; y=3'),
    ('kb-m-h170-q1', ('de', 'en', 'fr', 'it'), 'f(0)=4'),
    ('kb-m-h170-q1', ('en',), 'y=3 at x=2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'Δx=-2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'Δy=2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'f(x_1)-f(x_2)=-2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'f(x_2)-f(x_1)=(x_2-x_1)=-2'),
    ('kb-m-h033-q2', ('de', 'en', 'fr', 'it'), 'f(x_2)-f(x_1)=x_2-x_1=-2'),
    ('kb-m-h221-q3', ('de', 'en', 'fr', 'it'), 'f(x)=0'),
    ('kb-m-h221-q3', ('de', 'en', 'fr', 'it'), "f'(x)=7"),
    ('kb-m-h221-q3', ('de', 'en', 'fr', 'it'), 'f(5)=0'),
    ('kb-m-h221-q3', ('de', 'en', 'fr', 'it'), "f'(7)=0"),
    ('kb-m-h136-q2', ('de', 'en', 'fr', 'it'), 'n(A∩B)=4+5-2=7'),
    ('kb-m-h136-q2', ('de', 'en', 'fr', 'it'), 'n(A∪B)=4+5-1=7'),
    ('kb-m-h136-q2', ('de', 'en', 'fr', 'it'), 'n(A∩B)=7'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), 'C(4,3)=24'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), 'P(4,2)=24'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), '24 zweistellige Zahlen'),
    ('kb-m-h235-q3', ('de', 'en', 'fr', 'it'), 'P(3,4)=24'),
    ('kb-m-h235-q3', ('en',), '24 two-digit numbers'),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), "A'(x)=10-2x=0; x=4"),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), "A'(x)=10-x=0; x=5"),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), 'A(x)=10-2x=0; x=5'),
    ('kb-m-h228-q2', ('de', 'en', 'fr', 'it'), "A'(x)=10-2x=0"),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x(x-4)=0; x=0; x=-4'),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x(x+4)=0'),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x(x+4)=0; x=0'),
    ('kb-m-224-q2', ('de', 'en', 'fr', 'it'), 'x(x+4)=0; x=0; x=4'),
    ('kb-m-222-q2', ('de', 'en', 'fr', 'it'), '(x+3)(x-2)=0; x=3; x=-2'),
    ('kb-m-222-q2', ('de', 'en', 'fr', 'it'), '(x-3)(x+2)=0'),
    ('kb-m-222-q2', ('de', 'en', 'fr', 'it'), '(x-3)(x+2)=0; x=3'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x+2)/(x-2)=1/3'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x-2)/(x+2)=2/3'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x-1)/(x+2)=1/3'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x-2)/(x+2)'),
    ('kb-m-158-q4', ('de', 'en', 'fr', 'it'), '(x-2)/(x+2)=3/6=1/3'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), 'BC²=64 also BC=9'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), 'BC²=60 also BC=8'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), 'BC²=100-36=60, also BC=8'),
    ('kb-m-254-q3', ('en',), 'BC²=64 so BC=9'),
    ('kb-m-273-q2', ('de', 'en', 'fr', 'it'), '3/6=4/CD also CD=9'),
    ('kb-m-273-q2', ('de', 'en', 'fr', 'it'), '3/5=4/CD also CD=8'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'c²=(a+b)²+2ab=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'c²=(a+b)²-ab=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'c=25'),
    ('kb-m-175-q4', ('de', 'en', 'fr', 'it'), 'c²=(a+b)²-2ab=49-12=25'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), 'x=4; y=6; xy=25'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), '25 bei x=4'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), 'x=5; y=5'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), 'x=y=5'),
    ('kb-m-h022-q1', ('de', 'en', 'fr', 'it'), 'x=y=4; xy=25'),
    ('kb-m-h022-q1', ('en',), '25 at x=4'),
    ('kb-m-h073-q1', ('de', 'en', 'fr', 'it'), '2cos²(60°)-1=1/2'),
    ('kb-m-h073-q1', ('de', 'en', 'fr', 'it'), '2cos²(30°)-1=-1/2'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '4+6i'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '4+5i; 6'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '(1+2i)+(3+4i)=4+6i; 4'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '(1+2i)+(3+4i)=4+6i'),
    ('kb-m-h100-q2', ('de', 'en', 'fr', 'it'), '4+6i; 4'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), '3·4^(3/2)=25'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), '3·4^(1/2)=24'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), '3·4^2=24'),
    ('kb-p-h043-q3', ('de', 'en', 'fr', 'it'), 'T_A=3·4^(3/2)=24 h'),
    ('kb-m-092-q3', ('de', 'en', 'fr', 'it'), 'Fussgänger 12 km/h, Velofahrerin 6 km/h'),
    ('kb-m-092-q3', ('de', 'en', 'fr', 'it'), 'Fussgänger 12 km/h und Velofahrerin 6 km/h'),
    ('kb-m-092-q3', ('en',), 'walker 12 km/h, cyclist 6 km/h'),
    ('kb-m-092-q3', ('en',), 'cyclist 6 km/h, walker 12 km/h'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '20%: 20 kg; 10%: 30 kg'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '10%: 30 kg; 20%: 20 kg'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '20 kg mit 20%; 30 kg mit 10%'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '30 kg mit 10%; 20 kg mit 20%'),
    ('kb-m-092-q4', ('de', 'en', 'fr', 'it'), '10%: 20 kg; 30%: 30 kg'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), '16 Schrägparkplätze; 8 Senkrechtparkplätze'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), '8 Parkplätze; 16 Parkplätze'),
    ('kb-m-290-q5', ('en',), '16 angled spaces; 8 perpendicular spaces'),
    ('kb-m-261-q2', ('fr',), '2 points'),
    ('kb-m-261-q2', ('it',), '2 punti'),
    ('kb-m-261-q2', ('de',), '2 Punkte'),
    ('kb-m-252-q2', ('de', 'en', 'fr', 'it'), '6 breit'),
    ('kb-m-252-q2', ('de', 'en', 'fr', 'it'), '5 lang'),
    ('kb-m-252-q2', ('en',), '6 wide'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), '8 breit'),
    ('kb-m-254-q3', ('de', 'en', 'fr', 'it'), '7 lang'),
    ('kb-m-p092-q3', ('en',), '4 am'),
    ('kb-m-p092-q3', ('en',), '4:00 am'),
    ('kb-m-p092-q3', ('en',), '4 in the morning'),
    ('kb-m-p092-q3', ('en',), '16:00 pm'),
    ('kb-m-p092-q3', ('en',), '5:00 pm'),
    ('kb-m-p092-q3', ('en',), '4:30 pm'),
    ('kb-m-p092-q3', ('fr',), '4 h du matin'),
    ('kb-m-p092-q3', ('fr',), '4h30'),
    ('kb-m-p092-q3', ('de',), '4 Uhr morgens'),
    ('kb-m-p092-q3', ('de',), '4 Uhr am Morgen'),
    ('kb-m-p092-q3', ('de',), '5 Uhr am Nachmittag'),
    ('kb-m-p092-q3', ('it',), '4 del mattino'),
    ('kb-m-p182-q3', ('de', 'en', 'fr', 'it'), '3/4 m lang'),
    ('kb-m-p182-q3', ('de', 'en', 'fr', 'it'), '1/4 m breit'),
    ('kb-m-p182-q3', ('en',), '1/4 m wide'),
    ('kb-m-p182-q3', ('fr',), '1/4 m de large'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), '0.8 m/s nach links'),
    ('kb-p-h093-q4', ('de', 'en', 'fr', 'it'), '0.8 m/s nach oben'),
    ('kb-p-h093-q4', ('en',), '0.8 m/s to the left'),
    ('kb-p-h093-q4', ('fr',), '0.8 m/s vers la gauche'),
    ('kb-p-h093-q4', ('it',), '0.8 m/s verso sinistra'),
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
        "U=" + "10^-4 V=" * 200 + "0.1 mV",
        "U=10^" + "9" * 400 + " V=0.1 mV",
        "U=10^999 V=0.1 mV",
        "U=-10^999 V=10^999 mV",
        "U=10^999·10^99 V=0.1 mV",
        "U=" + "9" * 400 + " V=0.1 mV",
        "U=10^-4 " + "V·" * 200 + "V=0.1 mV",
        "q=" + "1-p=" * 200 + "4/5",
        "P(" + "Kopf und " * 200 + "6)=1/12",
        "n(A∪B)=" + "1+" * 400 + "7=7",
        "A'(x)=10-2x=0; " + "2x=10; " * 200 + "x=5",
        "x(x+4)" * 200 + "=0; x=0; x=-4",
        "(x-2)/(x+2)=" + "2/6=" * 200 + "1/3",
        "c²=(a+b)²-2ab=" + "25=" * 200 + "25",
        "T=" + "4^(3/2)·" * 200 + "3=24",
        "(1+2i)+(3+4i)=" * 100 + "4+6i; 6",
        "2cos²(60°)-1=" * 100 + "-1/2",
        "4:00 " + "pm " * 200,
        "Velofahrerin " * 200 + "12 km/h; 6",
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

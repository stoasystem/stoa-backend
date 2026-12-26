"""Steps before a named result, the event of a probability, and a time, a width or a term that is
another one (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-139-q3': {'prompt': 'Im gleichseitigen Dreieck $ABC$ ist $AD$ die Seitenhalbierende zur '
                           'Seite $BC$, $BD=4$. Wie gross ist der Umfang des Dreiecks $ABC$?',
                 'correct_answer': '24',
                 'explanation': '$D$ ist der Mittelpunkt von $BC$, $BC=2BD=8$, Umfang$=3\\times '
                                '8=24$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In equilateral triangle $ABC$, $AD$ is the '
                                                   'median to side $BC$ and $BD=4$. Find the '
                                                   'perimeter of triangle $ABC$.'},
                                  'fr': {'prompt': 'Dans le triangle équilatéral $ABC$, $AD$ est '
                                                   'la médiane relative au côté $BC$ et $BD=4$. '
                                                   'Calcule le périmètre du triangle $ABC$.'},
                                  'it': {'prompt': 'Nel triangolo equilatero $ABC$, $AD$ è la '
                                                   'mediana relativa al lato $BC$ e $BD=4$. '
                                                   'Calcola il perimetro del triangolo $ABC$.'}}},
 'kb-p-h031-q4': {'prompt': 'Eine Kugel wird von der Spitze einer schiefen Ebene mit dem '
                            'Neigungswinkel 37° mit 8 m/s horizontal geworfen und landet auf der '
                            'schiefen Ebene. Mit $g = 10$ m/s² und $\\tan 37^{\\circ} = 0.75$: Wie '
                            'viele Sekunden ist die Kugel in der Luft? (Nur den Zahlenwert '
                            'eingeben)',
                  'correct_answer': '1.2',
                  'accepted_answers': ['1.2 s'],
                  'explanation': 'Landet die Kugel auf der schiefen Ebene, ist der Winkel zwischen '
                                 'Verschiebung und Horizontale gleich dem Neigungswinkel: $\\tan '
                                 '37^{\\circ} = \\frac{\\frac{gt^{2}}{2}}{v_{0}t} = '
                                 '\\frac{gt}{2v_{0}}$, also $t = 2v_{0}\\tan 37^{\\circ}/g = 2 '
                                 '\\times 8 \\times \\frac{0.75}{10} = 1.2$ s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A ball is thrown horizontally at 8 m/s from '
                                                    'the top of a slope inclined at 37° and lands '
                                                    'on the slope. Taking $g = 10$ m/s² and $\\tan '
                                                    '37^{\\circ} = 0.75$, how many seconds is the '
                                                    'ball in the air? (Enter the number only)'},
                                   'fr': {'prompt': 'Une bille est lancée horizontalement à 8 m/s '
                                                    "depuis le sommet d'un plan incliné à 37° et "
                                                    'retombe sur le plan. Avec $g = 10$ m/s² et '
                                                    '$\\tan 37^{\\circ} = 0.75$, combien de '
                                                    "secondes la bille reste-t-elle en l'air\xa0? "
                                                    '(Indique seulement la valeur numérique)'},
                                   'it': {'prompt': 'Una pallina viene lanciata orizzontalmente a '
                                                    '8 m/s dalla cima di un piano inclinato di 37° '
                                                    'e ricade sul piano. Con $g = 10$ m/s² e '
                                                    '$\\tan 37^{\\circ} = 0.75$, per quanti '
                                                    'secondi la pallina resta in aria? (Inserisci '
                                                    'solo il valore numerico)'}}},
 'kb-p-h029-q4': {'prompt': 'Ein Fluss ist 200 m breit. Ein Boot fährt in ruhigem Wasser mit 5 '
                            'm/s, das Wasser strömt mit 3 m/s. Damit das Boot genau gegenüber am '
                            'anderen Ufer ankommt, muss der Bug schräg flussaufwärts zeigen. Wie '
                            'viele Sekunden dauert die Überfahrt? (Nur den Zahlenwert eingeben)',
                  'correct_answer': '50',
                  'accepted_answers': ['50 s'],
                  'explanation': 'Der Bug zeigt schräg flussaufwärts, sodass die Komponente der '
                                 'Bootsgeschwindigkeit längs des Ufers die Strömung aufhebt. Die '
                                 'Geschwindigkeit senkrecht zum Ufer ist $v = \\sqrt{5^{2} - '
                                 '3^{2}} = 4$ m/s, also $t = \\frac{d}{v} = \\frac{200}{4} = 50$ '
                                 's. Direkt $\\frac{200}{5} = 40$ s zu rechnen ist falsch.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A river is 200 m wide. A boat moves at 5 m/s '
                                                    'in still water and the river flows at 3 m/s. '
                                                    'For the boat to reach the point directly '
                                                    'opposite, its bow must point upstream at an '
                                                    'angle. How many seconds does the crossing '
                                                    'take? (Enter the number only)'},
                                   'fr': {'prompt': 'Une rivière est large de 200 m. Un bateau '
                                                    'avance à 5 m/s en eau calme et le courant est '
                                                    'de 3 m/s. Pour que le bateau arrive juste en '
                                                    'face, sa proue doit être orientée en biais '
                                                    "vers l'amont. Combien de secondes dure la "
                                                    'traversée\xa0? (Indique seulement la valeur '
                                                    'numérique)'},
                                   'it': {'prompt': 'Un fiume è largo 200 m. Una barca si muove a '
                                                    '5 m/s in acqua ferma e la corrente del fiume '
                                                    'è di 3 m/s. Perché la barca arrivi '
                                                    'esattamente di fronte, la prua deve essere '
                                                    'rivolta obliquamente verso monte. Quanti '
                                                    'secondi dura la traversata? (Inserisci solo '
                                                    'il valore numerico)'}}},
 'kb-m-116-q5': {'prompt': 'Im rechtwinkligen Dreieck $ABC$ ist $\\angle ACB=90^{\\circ}$ und '
                           '$\\angle A=35^{\\circ}$. Die Höhe von $C$ aus trifft die Seite $AB$ im '
                           'Punkt $D$. Wie viele Grad misst $\\angle BCD$?',
                 'correct_answer': '35',
                 'accepted_answers': ['35°', '35 Grad'],
                 'explanation': 'Im rechtwinkligen Dreieck $ABC$ ist $\\angle B = '
                                '90^{\\circ}-35^{\\circ} = 55^{\\circ}$. Im rechtwinkligen Dreieck '
                                '$BCD$ ist $\\angle BCD = 90^{\\circ}-\\angle B = 35^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the right-angled triangle $ABC$, $\\angle '
                                                   'ACB=90^{\\circ}$ and $\\angle A=35^{\\circ}$. '
                                                   'The altitude from $C$ meets side $AB$ at point '
                                                   '$D$. How many degrees is $\\angle BCD$?'},
                                  'fr': {'prompt': 'Dans le triangle rectangle $ABC$, $\\angle '
                                                   'ACB=90^{\\circ}$ et $\\angle A=35^{\\circ}$. '
                                                   'La hauteur issue de $C$ coupe le côté $AB$ au '
                                                   'point $D$. Combien de degrés mesure $\\angle '
                                                   'BCD$\xa0?'},
                                  'it': {'prompt': 'Nel triangolo rettangolo $ABC$, $\\angle '
                                                   'ACB=90^{\\circ}$ e $\\angle A=35^{\\circ}$. '
                                                   "L'altezza condotta da $C$ incontra il lato "
                                                   '$AB$ nel punto $D$. Quanti gradi misura '
                                                   '$\\angle BCD$?'}}},
 'kb-m-188-q3': {'prompt': 'Im Parallelogramm $ABCD$ sind die Diagonalen $AC=BD=10$, und $AB=6$. '
                           'Wie lang ist $BC$?',
                 'correct_answer': '8',
                 'accepted_answers': ['BC=8'],
                 'explanation': 'Ein Parallelogramm mit gleich langen Diagonalen ist ein Rechteck, '
                                'also $\\angle ABC=90^{\\circ}$ und $BC=\\sqrt{10^{2}-6^{2}}=8$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In parallelogram $ABCD$, the diagonals are '
                                                   '$AC=BD=10$ and $AB=6$. Find the length of '
                                                   '$BC$.'},
                                  'fr': {'prompt': 'Dans le parallélogramme $ABCD$, les diagonales '
                                                   'mesurent $AC=BD=10$ et $AB=6$. Calcule la '
                                                   'longueur de $BC$.'},
                                  'it': {'prompt': 'Nel parallelogramma $ABCD$ le diagonali '
                                                   'misurano $AC=BD=10$ e $AB=6$. Calcola la '
                                                   'lunghezza di $BC$.'}}},
 'kb-m-260-q3': {'prompt': 'Der Abstand des Mittelpunkts $O$ von der Geraden $l$ ist 6. Der Radius '
                           '$r$ des Kreises um $O$ ist ganzzahlig, und $l$ ist eine Passante des '
                           'Kreises. Wie gross ist $r$ höchstens?',
                 'correct_answer': '5',
                 'accepted_answers': ['r=5'],
                 'explanation': 'Eine Passante verlangt $d>r$, also $r<6$; das grösste ganzzahlige '
                                '$r$ ist 5.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The distance from the centre $O$ to the line '
                                                   '$l$ is 6. The radius $r$ of the circle is a '
                                                   'whole number, and $l$ does not meet the '
                                                   'circle. Find the largest possible value of '
                                                   '$r$.'},
                                  'fr': {'prompt': 'La distance du centre $O$ à la droite $l$ vaut '
                                                   '6. Le rayon $r$ du cercle est un nombre entier '
                                                   'et $l$ est extérieure au cercle. Trouve la '
                                                   'plus grande valeur possible de $r$.'},
                                  'it': {'prompt': 'La distanza del centro $O$ dalla retta $l$ è '
                                                   '6. Il raggio $r$ della circonferenza è un '
                                                   'numero intero e $l$ è esterna alla '
                                                   'circonferenza. Trova il valore massimo di '
                                                   '$r$.'}}},
 'kb-m-008-q1': {'prompt': 'Es gilt $|x|=3$. Bestimme $x$. (Schreibe alle Werte auf, durch ein '
                           'Semikolon getrennt.)',
                 'correct_answer': '3; -3',
                 'explanation': 'Es gibt zwei Zahlen mit dem Betrag 3, und sie sind Gegenzahlen: 3 '
                                'und $-3$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$|x|=3$. Find $x$. (Write all the values, '
                                                   'separated by a semicolon.)'},
                                  'fr': {'prompt': 'On a $|x|=3$. Trouve $x$. (Écris toutes les '
                                                   'valeurs, séparées par un point-virgule.)'},
                                  'it': {'prompt': 'Si ha $|x|=3$. Trova $x$. (Scrivi tutti i '
                                                   'valori, separati da un punto e virgola.)'}}},
 'kb-m-h103-q4': {'prompt': 'Berechne $\\frac{1+i}{1-i}$.',
                  'correct_answer': 'i',
                  'accepted_answers': ['0+i', '1i', '0+1i'],
                  'explanation': 'Mit dem konjugierten Nenner $(1+i)$ erweitern: '
                                 '$\\frac{(1+i)^{2}}{(1-i)(1+i)} = \\frac{2i}{2} = i$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compute $\\frac{1+i}{1-i}$.'},
                                   'fr': {'prompt': 'Calcule $\\frac{1+i}{1-i}$.'},
                                   'it': {'prompt': 'Calcola $\\frac{1+i}{1-i}$.'}}},
 'zap-stoa-zap1-2008-8b-v1': {'prompt': 'Zwei Inline-Skaterinnen fahren gleich schnell auf einer 9 '
                                        'km langen Rundstrecke, aber in entgegengesetzter '
                                        'Richtung. Um 7.40 Uhr kreuzen sie sich zum ersten Mal; '
                                        'bis 7.52 Uhr kreuzen sie sich nicht noch einmal. Um 7.52 '
                                        'Uhr sind sie 6 km voneinander entfernt, gemessen entlang '
                                        'der Strecke über die Stelle, an der sie sich um 7.40 Uhr '
                                        'gekreuzt haben.\n'
                                        '\n'
                                        'Um welche Uhrzeit kreuzen sie sich zum zweiten Mal? '
                                        'Schreibe die Zeit in der Form 7.05.',
                              'correct_answer': '7.58',
                              'accepted_answers': ['7:58',
                                                   '7.58 Uhr',
                                                   '7:58 Uhr',
                                                   '7 Uhr 58',
                                                   '7 h 58',
                                                   '7h58'],
                              'explanation': 'Bis 7.52 Uhr fährt jede 3 km (zusammen 6 km), also 3 '
                                             'km in 12 min.\n'
                                             'Bis zum zweiten Kreuzen fahren beide zusammen eine '
                                             'ganze Runde von 9 km, jede also $9 : 2 = 4.5$ km.\n'
                                             '4.5 km dauern $4.5 : 3 \\cdot 12 = 18$ min: $7.40$ '
                                             'Uhr $+ 18$ min $= 7.58$ Uhr.',
                              'subject_id': 'math',
                              'translations': {'de': {'prompt': 'Zwei Inline-Skaterinnen fahren '
                                                                'gleich schnell auf einer 9 km '
                                                                'langen Rundstrecke, aber in '
                                                                'entgegengesetzter Richtung. Um '
                                                                '7.40 Uhr kreuzen sie sich zum '
                                                                'ersten Mal; bis 7.52 Uhr kreuzen '
                                                                'sie sich nicht noch einmal. Um '
                                                                '7.52 Uhr sind sie 6 km '
                                                                'voneinander entfernt, gemessen '
                                                                'entlang der Strecke über die '
                                                                'Stelle, an der sie sich um 7.40 '
                                                                'Uhr gekreuzt haben.\n'
                                                                '\n'
                                                                'Um welche Uhrzeit kreuzen sie '
                                                                'sich zum zweiten Mal? Schreibe '
                                                                'die Zeit in der Form 7.05.',
                                                      'accepted_answers': ['7:58',
                                                                           '7.58 Uhr',
                                                                           '7:58 Uhr',
                                                                           '7 Uhr 58',
                                                                           '7 h 58',
                                                                           '7h58']},
                                               'en': {'prompt': 'Two inline skaters skate equally '
                                                                'fast on a 9 km circuit, but in '
                                                                'opposite directions. At 7.40 they '
                                                                'pass each other for the first '
                                                                'time; up to 7.52 they do not pass '
                                                                'each other again. At 7.52 they '
                                                                'are 6 km apart, measured along '
                                                                'the track through the point where '
                                                                'they passed each other at 7.40.\n'
                                                                '\n'
                                                                'At what time do they pass each '
                                                                'other for the second time? Write '
                                                                'the time in the form 7.05.',
                                                      'accepted_answers': ['7:58',
                                                                           '7h58',
                                                                           '7:58 am',
                                                                           '7.58 am',
                                                                           '7:58 a.m.',
                                                                           '7.58 a.m.']},
                                               'fr': {'prompt': 'Deux patineuses en roller roulent '
                                                                'à la même vitesse sur un circuit '
                                                                'de 9 km, mais en sens inverse. À '
                                                                '7 h 40, elles se croisent pour la '
                                                                "première fois\xa0; jusqu'à 7 h "
                                                                '52, elles ne se croisent plus. À '
                                                                "7 h 52, elles sont à 6 km l'une "
                                                                "de l'autre, distance mesurée le "
                                                                'long du circuit en passant par '
                                                                "l'endroit où elles se sont "
                                                                'croisées à 7 h 40.\n'
                                                                '\n'
                                                                'À quelle heure se croisent-elles '
                                                                'pour la deuxième fois\xa0? Écris '
                                                                "l'heure sous la forme 7.05.",
                                                      'accepted_answers': ['7:58',
                                                                           '7 h 58',
                                                                           '7h58',
                                                                           '7.58 h',
                                                                           '7:58 h',
                                                                           '7 heures 58']},
                                               'it': {'prompt': 'Due pattinatrici in linea vanno '
                                                                'alla stessa velocità su un '
                                                                'circuito di 9 km, ma in direzioni '
                                                                'opposte. Alle 7.40 si incrociano '
                                                                'per la prima volta; fino alle '
                                                                '7.52 non si incrociano più. Alle '
                                                                "7.52 si trovano a 6 km l'una "
                                                                "dall'altra, misurati lungo il "
                                                                'circuito passando per il punto in '
                                                                'cui si sono incrociate alle '
                                                                '7.40.\n'
                                                                '\n'
                                                                'A che ora si incrociano per la '
                                                                "seconda volta? Scrivi l'ora nella "
                                                                'forma 7.05.',
                                                      'accepted_answers': ['7:58',
                                                                           'ore 7.58',
                                                                           'ore 7:58',
                                                                           'alle 7.58',
                                                                           'alle 7:58',
                                                                           '7h58',
                                                                           'le 7.58',
                                                                           'le 7:58']}}},
 'kb-m-p109-q4': {'prompt': 'Lea verlässt das Haus um 7.50 Uhr. Der Weg zum Bahnhof dauert 10 '
                            'Minuten, das Billett kaufen dauert danach noch 2 Minuten. Um welche '
                            'Uhrzeit hat sie ihr Billett?',
                  'correct_answer': '8.02',
                  'accepted_answers': ['8:02', '8.02 Uhr', '8:02 Uhr'],
                  'explanation': '$7.50\\,\\text{Uhr} + 10\\,\\text{min} = 8.00$ Uhr; '
                                 '$8.00\\,\\text{Uhr} + 2\\,\\text{min} = 8.02$ Uhr.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Lea leaves home at 7:50. Walking to the '
                                                    'station takes 10 minutes, and buying the '
                                                    'ticket then takes another 2 minutes. At what '
                                                    'time does she have her ticket?',
                                          'accepted_answers': ['8.02',
                                                               '8:02 am',
                                                               '8.02 am',
                                                               '8:02 a.m.',
                                                               '8.02 a.m.']},
                                   'fr': {'prompt': 'Lea quitte la maison à 7 h 50. Le trajet '
                                                    "jusqu'à la gare dure 10 minutes, puis acheter "
                                                    'le billet prend encore 2 minutes. À quelle '
                                                    'heure a-t-elle son billet\xa0?',
                                          'accepted_answers': ['8h02',
                                                               '8:02',
                                                               '8.02',
                                                               '8 heures 02',
                                                               '8.02 h']},
                                   'it': {'prompt': 'Lea esce di casa alle 7.50. Il tragitto fino '
                                                    'alla stazione dura 10 minuti, poi comprare il '
                                                    'biglietto richiede ancora 2 minuti. A che ora '
                                                    'ha il biglietto?',
                                          'accepted_answers': ['8:02',
                                                               'ore 8.02',
                                                               'ore 8:02',
                                                               'le 8.02',
                                                               'le 8:02',
                                                               'alle 8.02',
                                                               'alle 8:02']}}},
 'zap-stoa-zap1-2011-6-v1': {'prompt': 'Lena und Tim fahren an einem Velorennen mit. Lena startet '
                                       'um 13.20 Uhr und fährt mit gleichbleibender '
                                       'Geschwindigkeit zum 40 km entfernten Ziel. Sechs Minuten '
                                       'später startet Tim. Er fährt mit 30 km/h und überholt Lena '
                                       'um 13.56 Uhr. Um wie viel Uhr erreicht Lena das Ziel? '
                                       'Schreibe die Zeit in der Form 9.05.',
                             'correct_answer': '14.56',
                             'accepted_answers': ['14:56',
                                                  '14.56 Uhr',
                                                  '14:56 Uhr',
                                                  '14 Uhr 56',
                                                  '14 h 56',
                                                  '14h56'],
                             'explanation': 'Tim fährt bis zum Überholen 30 min, also $30 : 2 = '
                                            '15$ km.\n'
                                            'Lena braucht für diese 15 km 36 min, also 5 km in 12 '
                                            'min: Sie fährt $25$ km/h.\n'
                                            'Für 40 km braucht sie $40 : 25 = 1.6$ h $= 1$ h $36$ '
                                            'min; $13.20$ Uhr $+ 1$ h $36$ min $= 14.56$ Uhr.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Lena und Tim fahren an einem '
                                                               'Velorennen mit. Lena startet um '
                                                               '13.20 Uhr und fährt mit '
                                                               'gleichbleibender Geschwindigkeit '
                                                               'zum 40 km entfernten Ziel. Sechs '
                                                               'Minuten später startet Tim. Er '
                                                               'fährt mit 30 km/h und überholt '
                                                               'Lena um 13.56 Uhr. Um wie viel Uhr '
                                                               'erreicht Lena das Ziel? Schreibe '
                                                               'die Zeit in der Form 9.05.',
                                                     'accepted_answers': ['14:56',
                                                                          '14.56 Uhr',
                                                                          '14:56 Uhr',
                                                                          '14 Uhr 56',
                                                                          '14 h 56',
                                                                          '14h56']},
                                              'en': {'prompt': 'Lena and Tim take part in a bike '
                                                               'race. Lena starts at 13.20 and '
                                                               'rides at a constant speed to the '
                                                               'finish 40 km away. Six minutes '
                                                               'later Tim starts. He rides at 30 '
                                                               'km/h and overtakes Lena at 13.56. '
                                                               'At what time does Lena reach the '
                                                               'finish? Write the time in the form '
                                                               '9.05.',
                                                     'accepted_answers': ['14:56',
                                                                          '14h56',
                                                                          '2:56 pm',
                                                                          '2.56 pm',
                                                                          '2:56 p.m.',
                                                                          '2.56 p.m.']},
                                              'fr': {'prompt': 'Lena et Tim participent à une '
                                                               'course cycliste. Lena part à 13.20 '
                                                               'et roule à vitesse constante '
                                                               "jusqu'à l'arrivée, située à 40 km. "
                                                               'Six minutes plus tard, Tim part. '
                                                               'Il roule à 30 km/h et dépasse Lena '
                                                               'à 13.56. À quelle heure Lena '
                                                               "atteint-elle l'arrivée\xa0? Écris "
                                                               "l'heure sous la forme 9.05.",
                                                     'accepted_answers': ['14:56',
                                                                          '14 h 56',
                                                                          '14h56',
                                                                          '14.56 h',
                                                                          '14:56 h',
                                                                          '14 heures 56']},
                                              'it': {'prompt': 'Lena e Tim partecipano a una gara '
                                                               'in bicicletta. Lena parte alle '
                                                               '13.20 e pedala a velocità costante '
                                                               'fino al traguardo, distante 40 km. '
                                                               'Sei minuti dopo parte Tim. Pedala '
                                                               'a 30 km/h e sorpassa Lena alle '
                                                               '13.56. A che ora Lena raggiunge il '
                                                               "traguardo? Scrivi l'ora nella "
                                                               'forma 9.05.',
                                                     'accepted_answers': ['14:56',
                                                                          'ore 14.56',
                                                                          'ore 14:56',
                                                                          'alle 14.56',
                                                                          'alle 14:56',
                                                                          '14h56',
                                                                          'le 14.56',
                                                                          'le 14:56']}}},
 'zap-stoa-zap1-2014-3-v1': {'prompt': 'Ein Geschenkpaket hat die Form eines Quaders. Es ist 40 cm '
                                       'lang, und seine Höhe beträgt $\\frac{3}{4}$ seiner Breite. '
                                       'Um das Paket sind vier Bänder gebunden: Ein Band läuft der '
                                       'Länge nach über Oberseite, Stirnseite, Unterseite und die '
                                       'andere Stirnseite. Ein Band läuft waagrecht rundherum über '
                                       'die vier Seitenflächen. Zwei Bänder laufen quer rund um '
                                       'das Paket. Zusammen sind die Bänder 328 cm lang (ohne '
                                       'Knoten). Wie breit ist das Paket?',
                             'correct_answer': '16',
                             'accepted_answers': ['16 cm', '160 mm', 'b = 16 cm', 'b=16'],
                             'explanation': 'Sei $b$ die Breite und $h$ die Höhe des Pakets in '
                                            'cm.\n'
                                            'Längsband: $2 \\cdot 40 + 2h$; waagrechtes Band: $2 '
                                            '\\cdot 40 + 2b$; jedes Querband: $2b + 2h$.\n'
                                            'Zusammen: $160 + 6b + 6h = 328$, also $b + h = 28$ '
                                            'cm.\n'
                                            'Mit $h = \\frac{3}{4}b$ ist $\\frac{7}{4}b = 28$, '
                                            'also $b = 16$ cm.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Ein Geschenkpaket hat die Form '
                                                               'eines Quaders. Es ist 40 cm lang, '
                                                               'und seine Höhe beträgt '
                                                               '$\\frac{3}{4}$ seiner Breite. Um '
                                                               'das Paket sind vier Bänder '
                                                               'gebunden: Ein Band läuft der Länge '
                                                               'nach über Oberseite, Stirnseite, '
                                                               'Unterseite und die andere '
                                                               'Stirnseite. Ein Band läuft '
                                                               'waagrecht rundherum über die vier '
                                                               'Seitenflächen. Zwei Bänder laufen '
                                                               'quer rund um das Paket. Zusammen '
                                                               'sind die Bänder 328 cm lang (ohne '
                                                               'Knoten). Wie breit ist das Paket?',
                                                     'accepted_answers': ['16 cm',
                                                                          '160 mm',
                                                                          'b = 16 cm',
                                                                          'b=16']},
                                              'en': {'prompt': 'A gift parcel has the shape of a '
                                                               'cuboid. It is 40 cm long, and its '
                                                               'height is $\\frac{3}{4}$ of its '
                                                               'width. Four ribbons are tied '
                                                               'around the parcel: one ribbon runs '
                                                               'lengthwise over the top, one end '
                                                               'face, the bottom and the other end '
                                                               'face. One ribbon runs horizontally '
                                                               'all the way round over the four '
                                                               'side faces. Two ribbons run '
                                                               'crosswise around the parcel. '
                                                               'Together the ribbons are 328 cm '
                                                               'long (without knots). How wide is '
                                                               'the parcel?',
                                                     'accepted_answers': ['16 cm',
                                                                          '160 mm',
                                                                          'w = 16 cm',
                                                                          'w=16']},
                                              'fr': {'prompt': "Un paquet cadeau a la forme d'un "
                                                               'pavé droit. Il mesure 40 cm de '
                                                               'long, et sa hauteur vaut '
                                                               '$\\frac{3}{4}$ de sa largeur. '
                                                               'Quatre rubans sont noués autour du '
                                                               'paquet\xa0: un ruban passe dans le '
                                                               'sens de la longueur sur le dessus, '
                                                               "une face d'extrémité, le dessous "
                                                               "et l'autre face d'extrémité. Un "
                                                               "ruban fait le tour à l'horizontale "
                                                               'sur les quatre faces latérales. '
                                                               'Deux rubans font le tour du paquet '
                                                               'dans le sens transversal. '
                                                               'Ensemble, les rubans mesurent 328 '
                                                               'cm (sans les nœuds). Quelle est la '
                                                               'largeur du paquet\xa0?',
                                                     'accepted_answers': ['16 cm', '160 mm']},
                                              'it': {'prompt': 'Un pacco regalo ha la forma di un '
                                                               'parallelepipedo. È lungo 40 cm e '
                                                               'la sua altezza è $\\frac{3}{4}$ '
                                                               'della sua larghezza. Intorno al '
                                                               'pacco sono legati quattro nastri: '
                                                               'un nastro corre nel senso della '
                                                               'lunghezza sopra, su una faccia di '
                                                               "testa, sotto e sull'altra faccia "
                                                               'di testa. Un nastro gira '
                                                               "orizzontalmente tutt'intorno sulle "
                                                               'quattro facce laterali. Due nastri '
                                                               'girano trasversalmente intorno al '
                                                               'pacco. Insieme i nastri sono '
                                                               'lunghi 328 cm (senza nodi). Quanto '
                                                               'è largo il pacco?',
                                                     'accepted_answers': ['16 cm', '160 mm']}}},
 'kb-m-h201-q1': {'prompt': 'Wie gross ist die Differenz der arithmetischen Folge 3, 7, 11, 15?',
                  'correct_answer': '4',
                  'accepted_answers': ['d=4'],
                  'explanation': 'Glied minus vorheriges Glied: $7-3=4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the common difference of the '
                                                    'arithmetic sequence 3, 7, 11, 15?'},
                                   'fr': {'prompt': 'Quelle est la raison de la suite arithmétique '
                                                    '3, 7, 11, 15\xa0?'},
                                   'it': {'prompt': 'Qual è la ragione della progressione '
                                                    'aritmetica 3, 7, 11, 15?'}}},
 'kb-m-h207-q1': {'prompt': 'Wie gross ist der Quotient der geometrischen Folge 2, 6, 18, 54?',
                  'correct_answer': '3',
                  'accepted_answers': ['q=3'],
                  'explanation': 'Glied durch vorheriges Glied: $\\frac{6}{2}=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the common ratio of the geometric '
                                                    'sequence 2, 6, 18, 54?'},
                                   'fr': {'prompt': 'Quelle est la raison de la suite géométrique '
                                                    '2, 6, 18, 54\xa0?'},
                                   'it': {'prompt': 'Qual è la ragione della progressione '
                                                    'geometrica 2, 6, 18, 54?'}}},
 'kb-m-h203-q2': {'prompt': 'Das arithmetische Mittel zweier Zahlen ist 6, die erste Zahl ist 2. '
                            'Wie gross ist die zweite Zahl?',
                  'correct_answer': '10',
                  'explanation': '$2\\times 6=2+\\text{zweite Zahl}$, also ist die zweite Zahl 10.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The arithmetic mean of two numbers is 6 and '
                                                    'the first number is 2. What is the second '
                                                    'number?'},
                                   'fr': {'prompt': 'La moyenne arithmétique de deux nombres vaut '
                                                    '6 et le premier nombre est 2. Quel est le '
                                                    'second nombre\xa0?'},
                                   'it': {'prompt': 'La media aritmetica di due numeri è 6 e il '
                                                    'primo numero è 2. Qual è il secondo '
                                                    'numero?'}}},
 'kb-m-h213-q3': {'prompt': 'Mit Induktion soll gezeigt werden, dass die Summe der ersten $n$ '
                            'ungeraden positiven Zahlen $n^{2}$ ist. Wie gross ist diese Summe für '
                            '$n=1$?',
                  'correct_answer': '1',
                  'explanation': 'Die erste ungerade positive Zahl ist 1, und $1^{2}=1$: Der '
                                 'Anfang stimmt.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Induction is used to prove that the sum of '
                                                    'the first $n$ positive odd numbers is '
                                                    '$n^{2}$. What is this sum for $n=1$?'},
                                   'fr': {'prompt': 'On démontre par récurrence que la somme des '
                                                    '$n$ premiers nombres impairs positifs est '
                                                    '$n^{2}$. Que vaut cette somme pour $n=1$\xa0'
                                                    '?'},
                                   'it': {'prompt': 'Si dimostra per induzione che la somma dei '
                                                    'primi $n$ numeri dispari positivi è $n^{2}$. '
                                                    'Quanto vale questa somma per $n=1$?'}}},
 'kb-m-h214-q1': {'prompt': 'Die Summe der ersten $n$ positiven ganzen Zahlen ist '
                            '$\\frac{n(n+1)}{2}$. Wie gross ist diese Summe für $n=5$?',
                  'correct_answer': '15',
                  'explanation': 'Die Formel ergibt 15. Direkt addiert ist $1+2+3+4+5$ ebenfalls '
                                 '15.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The sum of the first $n$ positive integers is '
                                                    '$\\frac{n(n+1)}{2}$. What is this sum for '
                                                    '$n=5$?'},
                                   'fr': {'prompt': 'La somme des $n$ premiers entiers strictement '
                                                    'positifs est $\\frac{n(n+1)}{2}$. Que vaut '
                                                    'cette somme pour $n=5$\xa0?'},
                                   'it': {'prompt': 'La somma dei primi $n$ interi positivi è '
                                                    '$\\frac{n(n+1)}{2}$. Quanto vale questa somma '
                                                    'per $n=5$?'}}},
 'kb-m-h104-q3': {'prompt': 'Berechne $(2-i)^{2}$.',
                  'correct_answer': '3-4i',
                  'accepted_answers': ['-4i+3'],
                  'explanation': '$(2-i)^{2} = 4 - 4i + i^{2} = 4 - 4i - 1 = 3 - 4i$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compute $(2-i)^{2}$.',
                                          'accepted_answers': ['-4i+3']},
                                   'fr': {'prompt': 'Calcule $(2-i)^{2}$.',
                                          'accepted_answers': ['-4i+3']},
                                   'it': {'prompt': 'Calcola $(2-i)^{2}$.',
                                          'accepted_answers': ['-4i+3']}}},
 'kb-m-h104-q2': {'prompt': 'Berechne $(1+2i)(3-i)$.',
                  'correct_answer': '5+5i',
                  'accepted_answers': ['5i+5'],
                  'explanation': 'Ausmultiplizieren: $3 - i + 6i - 2i^{2} = 3 + 5i + 2 = 5 + 5i$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compute $(1+2i)(3-i)$.',
                                          'accepted_answers': ['5i+5']},
                                   'fr': {'prompt': 'Calcule $(1+2i)(3-i)$.',
                                          'accepted_answers': ['5i+5']},
                                   'it': {'prompt': 'Calcola $(1+2i)(3-i)$.',
                                          'accepted_answers': ['5i+5']}}},
 'kb-m-h238-q2': {'prompt': 'Wie viel ist $C(6,2) + C(6,3)$?',
                  'correct_answer': '35',
                  'explanation': '$C(6,2)=\\frac{6\\cdot 5}{2\\cdot 1}=15$ und '
                                 '$C(6,3)=\\frac{6\\cdot 5\\cdot 4}{3\\cdot 2\\cdot 1}=20$, also '
                                 '$15 + 20 = 35$. Das passt zur Regel des Pascalschen Dreiecks: '
                                 '$C(6,2)+C(6,3)=C(7,3)=35$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is $C(6,2) + C(6,3)$?'},
                                   'fr': {'prompt': 'Combien vaut $C(6,2) + C(6,3)$\xa0?'},
                                   'it': {'prompt': 'Quanto vale $C(6,2) + C(6,3)$?'}}},
 'kb-m-h222-q2': {'prompt': "$f(x)=4x^{3}-x$. Wie gross ist $f'(1)$?",
                  'correct_answer': '11',
                  'explanation': "$f'(x)=12x^{2}-1$, bei $x=1$ also 11.",
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "$f(x)=4x^{3}-x$. What is $f'(1)$?"},
                                   'fr': {'prompt': "$f(x)=4x^{3}-x$. Que vaut $f'(1)$\xa0?"},
                                   'it': {'prompt': "$f(x)=4x^{3}-x$. Quanto vale $f'(1)$?"}}},
 'kb-m-310-q4': {'prompt': 'In einem Beutel sind 2 rote und 2 weisse Kugeln (bis auf die Farbe '
                           'gleich). Man zieht ohne Zurücklegen nacheinander zwei Kugeln. Wie '
                           'gross ist die Wahrscheinlichkeit, dass beide die gleiche Farbe haben? '
                           '(als vollständig gekürzter Bruch)',
                 'correct_answer': '1/3',
                 'explanation': 'Ohne Zurücklegen gibt es $4 \\cdot 3 = 12$ Ergebnisse. Zwei rote: '
                                '$2 \\cdot 1 = 2$, zwei weisse: $2 \\cdot 1 = 2$, zusammen 4. '
                                'Wahrscheinlichkeit $\\frac{4}{12} = \\frac{1}{3}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A bag holds 2 red and 2 white balls (identical '
                                                   'except for colour). You draw two balls one '
                                                   'after the other without replacement. What is '
                                                   'the probability that both have the same '
                                                   'colour? (Give a fraction in lowest terms)'},
                                  'fr': {'prompt': 'Un sac contient 2 boules rouges et 2 blanches '
                                                   '(identiques sauf la couleur). On tire deux '
                                                   "boules l'une après l'autre sans remise. Quelle "
                                                   "est la probabilité qu'elles soient de la même "
                                                   'couleur\xa0? (Donne une fraction '
                                                   'irréductible)'},
                                  'it': {'prompt': 'Un sacchetto contiene 2 palline rosse e 2 '
                                                   'bianche (uguali tranne che per il colore). Si '
                                                   "estraggono due palline una dopo l'altra senza "
                                                   'reimmissione. Qual è la probabilità che '
                                                   'abbiano lo stesso colore? (Scrivi una frazione '
                                                   'ridotta ai minimi termini)'}}},
 'kb-m-288-q3': {'prompt': 'Eine Basketballspielerin wirft 150-mal auf den Korb und trifft 93-mal. '
                           'Schätze ihre Trefferwahrscheinlichkeit (als Dezimalzahl).',
                 'correct_answer': '0.62',
                 'explanation': 'Wahrscheinlichkeit mit der relativen Häufigkeit schätzen: '
                                '$93:150=0.62$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A basketball player takes 150 shots and scores '
                                                   '93. Estimate her probability of scoring (as a '
                                                   'decimal).'},
                                  'fr': {'prompt': 'Une basketteuse tire 150 fois au panier et '
                                                   'marque 93 fois. Estime sa probabilité de '
                                                   'marquer (sous forme décimale).'},
                                  'it': {'prompt': 'Una giocatrice di pallacanestro tira 150 volte '
                                                   'a canestro e segna 93 volte. Stima la sua '
                                                   'probabilità di segnare (come numero '
                                                   'decimale).'}}},
 'kb-m-h137-q1': {'prompt': 'Ein Beutel enthält 5 rote und 3 blaue Kugeln, insgesamt 8. Du ziehst '
                            'zufällig 2 Kugeln ohne Zurücklegen. Wie gross ist die '
                            'Wahrscheinlichkeit, 2 rote Kugeln zu ziehen? Gib das Ergebnis als '
                            'Bruch an.',
                  'correct_answer': '5/14',
                  'accepted_answers': ['10/28', '20/56'],
                  'explanation': 'Ohne Zurücklegen: erste Kugel rot mit $\\frac{5}{8}$, dann noch '
                                 '4 rote von 7: $\\frac{5}{8} \\cdot \\frac{4}{7} = \\frac{20}{56} '
                                 '= \\frac{5}{14}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A bag holds 5 red and 3 blue balls, 8 in '
                                                    'total. You draw 2 balls at random without '
                                                    'replacement. What is the probability of '
                                                    'drawing 2 red balls? Give your answer as a '
                                                    'fraction.'},
                                   'fr': {'prompt': 'Un sac contient 5 boules rouges et 3 bleues, '
                                                    '8 en tout. Tu en tires 2 au hasard, sans '
                                                    'remise. Quelle est la probabilité de tirer 2 '
                                                    'boules rouges\xa0? Donne le résultat sous '
                                                    'forme de fraction.'},
                                   'it': {'prompt': 'Un sacchetto contiene 5 palline rosse e 3 '
                                                    'blu, 8 in tutto. Ne estrai 2 a caso, senza '
                                                    'reimmissione. Qual è la probabilità di '
                                                    'estrarre 2 palline rosse? Scrivi il risultato '
                                                    'come frazione.'}}},
 'kb-m-h244-q2': {'prompt': 'Ein fairer Würfel wird geworfen; die Augenzahl ist gerade. Wie gross '
                            'ist unter dieser Bedingung die Wahrscheinlichkeit, dass sie grösser '
                            'als 3 ist? Gib das Ergebnis als Bruch an.',
                  'correct_answer': '2/3',
                  'explanation': 'Die geraden Ergebnisse sind 2, 4, 6. Davon sind 4 und 6 grösser '
                                 'als 3, die Wahrscheinlichkeit ist $\\frac{2}{3}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A fair die is rolled and the result is even. '
                                                    'Given this, what is the probability that it '
                                                    'is greater than 3? Give the answer as a '
                                                    'fraction.'},
                                   'fr': {'prompt': 'On lance un dé équilibré\xa0; le résultat est '
                                                    'pair. Sachant cela, quelle est la probabilité '
                                                    "qu'il soit supérieur à 3\xa0? Donne le "
                                                    'résultat sous forme de fraction.'},
                                   'it': {'prompt': 'Si lancia un dado equo; il risultato è pari. '
                                                    'Sapendo questo, qual è la probabilità che sia '
                                                    'maggiore di 3? Scrivi il risultato come '
                                                    'frazione.'}}},
 'kb-m-h141-q2': {'prompt': 'Die Trefferwahrscheinlichkeit ist bei jedem Schuss $\\frac{3}{5}$. '
                            'Wie gross ist die Wahrscheinlichkeit, bei drei unabhängigen Schüssen '
                            'dreimal nicht zu treffen?',
                  'correct_answer': '8/125',
                  'accepted_answers': ['0.064', '6.4%', '6.4 %'],
                  'explanation': 'Die Wahrscheinlichkeit, nicht zu treffen, ist $1 - \\frac{3}{5} '
                                 '= \\frac{2}{5}$. Die Schüsse sind unabhängig, also multipliziert '
                                 'man: $\\left(\\frac{2}{5}\\right)^{3} = \\frac{8}{125}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The probability of a hit is $\\frac{3}{5}$ '
                                                    'for each shot. What is the probability of '
                                                    'missing all three times in three independent '
                                                    'shots?'},
                                   'fr': {'prompt': 'La probabilité de toucher la cible est '
                                                    '$\\frac{3}{5}$ à chaque tir. Quelle est la '
                                                    'probabilité de la manquer les trois fois lors '
                                                    'de trois tirs indépendants\xa0?'},
                                   'it': {'prompt': 'La probabilità di colpire il bersaglio è '
                                                    '$\\frac{3}{5}$ a ogni tiro. Qual è la '
                                                    'probabilità di mancarlo tutte e tre le volte '
                                                    'in tre tiri indipendenti?'}}},
 'kb-m-h141-q1': {'prompt': 'Die Trefferwahrscheinlichkeit ist bei jedem Schuss $\\frac{1}{2}$. '
                            'Wie gross ist die Wahrscheinlichkeit, bei drei unabhängigen Schüssen '
                            'dreimal zu treffen?',
                  'correct_answer': '1/8',
                  'accepted_answers': ['0.125', '12.5%', '12.5 %'],
                  'explanation': '$\\left(\\frac{1}{2}\\right)^{3}=\\frac{1}{8}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The probability of a hit is $\\frac{1}{2}$ '
                                                    'for each shot. What is the probability that '
                                                    'all three of three independent shots hit?'},
                                   'fr': {'prompt': 'La probabilité de toucher la cible est '
                                                    '$\\frac{1}{2}$ à chaque tir. Quelle est la '
                                                    'probabilité de toucher la cible à chacun des '
                                                    'trois tirs indépendants\xa0?'},
                                   'it': {'prompt': 'La probabilità di colpire il bersaglio è '
                                                    '$\\frac{1}{2}$ a ogni tiro. Qual è la '
                                                    'probabilità di colpire in tutti e tre i tiri '
                                                    'indipendenti?'}}},
 'kb-m-h151-q4': {'prompt': 'Wie gross ist der Abstand des Punktes $A(2, 0, 0)$ vom Ursprung?',
                  'correct_answer': '2',
                  'explanation': 'Der Punkt liegt auf der $x$-Achse; sein Abstand vom Ursprung ist '
                                 'der Betrag der $x$-Koordinate, also 2.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the distance from the point $A(2, 0, '
                                                    '0)$ to the origin?'},
                                   'fr': {'prompt': 'Quelle est la distance du point $A(2 ; 0 ; '
                                                    "0)$ à l'origine\xa0?"},
                                   'it': {'prompt': 'Qual è la distanza del punto $A(2; 0; 0)$ '
                                                    "dall'origine?"}}},
 'kb-p-h078-q2': {'prompt': 'In einer Batterie verschiebt die nichtelektrostatische Kraft 2 C '
                            'positive Ladung vom Minuspol zum Pluspol und verrichtet dabei 3 J '
                            'Arbeit. Wie gross ist die Quellenspannung der Batterie in V? (nur den '
                            'Zahlenwert)',
                  'correct_answer': '1.5',
                  'accepted_answers': ['1.5 V'],
                  'explanation': '$U_0 = \\frac{W}{q} = \\frac{3}{2} = 1.5$ V.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Inside a battery, the non-electrostatic force '
                                                    'moves 2 C of positive charge from the '
                                                    'negative to the positive terminal and does 3 '
                                                    'J of work. What is the emf of the battery in '
                                                    'V? (number only)'},
                                   'fr': {'prompt': 'Dans une pile, la force non électrostatique '
                                                    'déplace 2 C de charge positive de la borne '
                                                    'négative à la borne positive en effectuant un '
                                                    'travail de 3 J. Quelle est la f.é.m. de la '
                                                    'pile en V\xa0? (valeur numérique seulement)'},
                                   'it': {'prompt': 'In una pila la forza non elettrostatica '
                                                    'sposta 2 C di carica positiva dal polo '
                                                    'negativo al polo positivo compiendo un lavoro '
                                                    'di 3 J. Qual è la f.e.m. della pila in V? '
                                                    '(solo il valore numerico)'}}},
 'zap-stoa-zap1-2019-6-v1': {'prompt': 'Jonas und Elif wandern zu einer SAC-Hütte. Die ersten '
                                       '$\\frac{3}{4}$ h gehen sie mit einer Geschwindigkeit von '
                                       '5.2 km/h. Für den steilen Aufstieg von 1.5 km Länge '
                                       'brauchen sie 59 min. Die restlichen 3 km bis zur Hütte '
                                       'gehen sie mit 5 km/h. Mit welcher durchschnittlichen '
                                       'Geschwindigkeit in km/h sind sie die ganze Strecke '
                                       'gewandert?',
                             'correct_answer': '3.6',
                             'accepted_answers': ['3.6 km/h',
                                                  '3.6 kmh',
                                                  '3 3/5 km/h',
                                                  '3 3/5 kmh',
                                                  '18/5',
                                                  '3 3/5',
                                                  '18/5 km/h'],
                             'explanation': 'Erster Teil: $\\frac{3}{4} \\cdot 5.2 = 3.9$ km in 45 '
                                            'min.\n'
                                            'Letzter Teil: 3 km mit 5 km/h dauern $\\frac{3}{5}$ h '
                                            '$= 36$ min.\n'
                                            'Total $3.9 + 1.5 + 3 = 8.4$ km in $45 + 59 + 36 = '
                                            '140$ min.\n'
                                            '$8.4 : 140 \\cdot 60 = 3.6$ km/h.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Jonas und Elif wandern zu einer '
                                                               'SAC-Hütte. Die ersten '
                                                               '$\\frac{3}{4}$ h gehen sie mit '
                                                               'einer Geschwindigkeit von 5.2 '
                                                               'km/h. Für den steilen Aufstieg von '
                                                               '1.5 km Länge brauchen sie 59 min. '
                                                               'Die restlichen 3 km bis zur Hütte '
                                                               'gehen sie mit 5 km/h. Mit welcher '
                                                               'durchschnittlichen Geschwindigkeit '
                                                               'in km/h sind sie die ganze Strecke '
                                                               'gewandert?',
                                                     'accepted_answers': ['3.6 km/h',
                                                                          '3.6 kmh',
                                                                          '3 3/5 km/h',
                                                                          '3 3/5 kmh',
                                                                          '18/5',
                                                                          '3 3/5',
                                                                          '18/5 km/h']},
                                              'en': {'prompt': 'Jonas and Elif hike to an SAC hut. '
                                                               'For the first $\\frac{3}{4}$ h '
                                                               'they walk at a speed of 5.2 km/h. '
                                                               'The steep climb, 1.5 km long, '
                                                               'takes them 59 min. They walk the '
                                                               'remaining 3 km to the hut at 5 '
                                                               'km/h. What was their average speed '
                                                               'in km/h over the whole route?',
                                                     'accepted_answers': ['3.6 km/h',
                                                                          '3.6 kmh',
                                                                          '3 3/5 km/h',
                                                                          '3 3/5 kmh',
                                                                          '18/5',
                                                                          '3 3/5',
                                                                          '18/5 km/h',
                                                                          '3.6 kph']},
                                              'fr': {'prompt': 'Jonas et Elif montent à pied à une '
                                                               'cabane du CAS. Pendant les '
                                                               'premiers $\\frac{3}{4}$ h, ils '
                                                               'marchent à une vitesse de 5.2 '
                                                               'km/h. Pour la montée raide, longue '
                                                               'de 1.5 km, il leur faut 59 min. '
                                                               'Ils parcourent les 3 km restants '
                                                               "jusqu'à la cabane à 5 km/h. Quelle "
                                                               'est leur vitesse moyenne en km/h '
                                                               'sur tout le parcours\xa0?',
                                                     'accepted_answers': ['3.6 km/h',
                                                                          '3.6 kmh',
                                                                          '3 3/5 km/h',
                                                                          '3 3/5 kmh',
                                                                          '18/5',
                                                                          '3 3/5',
                                                                          '18/5 km/h']},
                                              'it': {'prompt': 'Jonas ed Elif salgono a piedi a '
                                                               'una capanna del CAS. Per i primi '
                                                               '$\\frac{3}{4}$ h camminano a una '
                                                               'velocità di 5.2 km/h. Per la '
                                                               'salita ripida, lunga 1.5 km, '
                                                               'impiegano 59 min. Percorrono i '
                                                               'restanti 3 km fino alla capanna a '
                                                               '5 km/h. A quale velocità media in '
                                                               "km/h hanno percorso l'intero "
                                                               'tragitto?',
                                                     'accepted_answers': ['3.6 km/h',
                                                                          '3.6 kmh',
                                                                          '3 3/5 km/h',
                                                                          '3 3/5 kmh',
                                                                          '18/5',
                                                                          '3 3/5',
                                                                          '18/5 km/h']}}},
 'kb-p-h037-q3': {'prompt': 'Ein Auto fährt auf einer horizontalen Strasse durch eine Kurve mit '
                            'dem Radius 20 m. Die Reibungszahl zwischen Reifen und Strasse beträgt '
                            '0.5, die maximale Haftreibung ist gleich der Gleitreibung, $g = 10$ '
                            'm/s². Mit welcher Geschwindigkeit in m/s kann das Auto höchstens '
                            'durch die Kurve fahren, ohne seitlich wegzurutschen? (Nur den '
                            'Zahlenwert eingeben)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 m/s'],
                  'explanation': 'Die Haftreibung liefert die Zentripetalkraft. Im Grenzfall gilt '
                                 '$\\mu mg = \\frac{mv^{2}}{r}$, also $v = \\sqrt{\\mu gr} = '
                                 '\\sqrt{0.5 \\times 10 \\times 20} = 10$ m/s, unabhängig von der '
                                 'Masse des Autos.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A car takes a bend of radius 20 m on a level '
                                                    'road. The coefficient of friction between '
                                                    'tyres and road is 0.5, the maximum static '
                                                    'friction equals the kinetic friction, and $g '
                                                    '= 10$ m/s². What is the maximum speed in m/s '
                                                    'at which the car can take the bend without '
                                                    'skidding sideways? (Enter the number only)'},
                                   'fr': {'prompt': 'Une voiture prend un virage de rayon 20 m sur '
                                                    'une route horizontale. Le coefficient de '
                                                    'frottement entre les pneus et la route vaut '
                                                    '0.5, le frottement statique maximal est égal '
                                                    'au frottement de glissement et $g = 10$ m/s². '
                                                    'Quelle est en m/s la vitesse maximale à '
                                                    'laquelle la voiture peut prendre le virage '
                                                    'sans déraper\xa0? (Indique seulement la '
                                                    'valeur numérique)'},
                                   'it': {'prompt': "Un'auto percorre una curva di raggio 20 m su "
                                                    'una strada orizzontale. Il coefficiente '
                                                    "d'attrito tra pneumatici e strada è 0.5, "
                                                    "l'attrito statico massimo è uguale "
                                                    "all'attrito dinamico e $g = 10$ m/s². Qual è "
                                                    "in m/s la velocità massima con cui l'auto può "
                                                    'percorrere la curva senza slittare '
                                                    'lateralmente? (Inserisci solo il valore '
                                                    'numerico)'}}},
 'kb-p-h051-q2': {'prompt': 'Eine Kugel wird aus 5 m Höhe aus der Ruhe losgelassen; der '
                            'Luftwiderstand wird vernachlässigt. Mit welcher Geschwindigkeit in '
                            'm/s trifft sie auf dem Boden auf? ($g = 10$ m/s², nur Zahl)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 m/s'],
                  'explanation': 'Erhaltung der mechanischen Energie: $mgh = \\tfrac{1}{2}mv^{2}$, '
                                 '$v = \\sqrt{2gh} = \\sqrt{2 \\times 10 \\times 5} = 10$ m/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A ball is released from rest at a height of 5 '
                                                    'm; air resistance is ignored. At what speed '
                                                    'in m/s does it hit the ground? ($g = 10$ '
                                                    'm/s², number only)'},
                                   'fr': {'prompt': 'Une balle est lâchée sans vitesse initiale '
                                                    "d'une hauteur de 5 m\xa0; on néglige la "
                                                    "résistance de l'air. À quelle vitesse en m/s "
                                                    'touche-t-elle le sol\xa0? ($g = 10$ m/s², '
                                                    'nombre seulement)'},
                                   'it': {'prompt': 'Una pallina viene lasciata cadere da ferma da '
                                                    "un'altezza di 5 m; si trascura la resistenza "
                                                    "dell'aria. A quale velocità in m/s tocca il "
                                                    'suolo? ($g = 10$ m/s², solo il numero)'}}},
 'zap-stoa-zap1-2012-8-v1': {'prompt': 'Frau Brunner fährt um 7.12 Uhr mit dem Auto zu einer '
                                       'Sitzung in einer 166 km entfernten Stadt. In den ersten 30 '
                                       'Minuten fährt sie mit einer Durchschnittsgeschwindigkeit '
                                       'von 96 km/h. Wegen einer Baustelle kann sie auf den '
                                       'nächsten 28 km nur mit durchschnittlich 70 km/h fahren. Um '
                                       '9.00 Uhr muss sie am Ziel sein. Mit welcher '
                                       'Durchschnittsgeschwindigkeit muss sie das letzte Stück '
                                       'fahren?',
                             'correct_answer': '100',
                             'accepted_answers': ['100 km/h', '100 kmh'],
                             'explanation': 'In 30 min legt sie $96 : 2 = 48$ km zurück; für 28 km '
                                            'mit 70 km/h braucht sie $\\frac{28}{70}$ h $= 24$ '
                                            'min.\n'
                                            'Bis 9.00 Uhr hat sie 108 min; es bleiben $108 - 30 - '
                                            '24 = 54$ min für $166 - 48 - 28 = 90$ km.\n'
                                            '90 km in 54 min heisst 10 km in 6 min, also 100 km in '
                                            '60 min: 100 km/h.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Frau Brunner fährt um 7.12 Uhr mit '
                                                               'dem Auto zu einer Sitzung in einer '
                                                               '166 km entfernten Stadt. In den '
                                                               'ersten 30 Minuten fährt sie mit '
                                                               'einer Durchschnittsgeschwindigkeit '
                                                               'von 96 km/h. Wegen einer Baustelle '
                                                               'kann sie auf den nächsten 28 km '
                                                               'nur mit durchschnittlich 70 km/h '
                                                               'fahren. Um 9.00 Uhr muss sie am '
                                                               'Ziel sein. Mit welcher '
                                                               'Durchschnittsgeschwindigkeit muss '
                                                               'sie das letzte Stück fahren?',
                                                     'accepted_answers': ['100 km/h', '100 kmh']},
                                              'en': {'prompt': 'Ms Brunner leaves by car at 7.12 '
                                                               'for a meeting in a town 166 km '
                                                               'away. For the first 30 minutes she '
                                                               'drives at an average speed of 96 '
                                                               'km/h. Because of roadworks she can '
                                                               'only drive at an average of 70 '
                                                               'km/h for the next 28 km. She has '
                                                               'to be at her destination at 9.00. '
                                                               'At what average speed must she '
                                                               'drive the last stretch?',
                                                     'accepted_answers': ['100 km/h',
                                                                          '100 kmh',
                                                                          '100 kph']},
                                              'fr': {'prompt': 'Mme Brunner part en voiture à 7 h '
                                                               '12 pour une réunion dans une ville '
                                                               'située à 166 km. Pendant les 30 '
                                                               'premières minutes, elle roule à '
                                                               'une vitesse moyenne de 96 km/h. À '
                                                               "cause d'un chantier, elle ne peut "
                                                               "rouler qu'à 70 km/h en moyenne sur "
                                                               'les 28 km suivants. Elle doit être '
                                                               'arrivée à 9 h 00. À quelle vitesse '
                                                               'moyenne doit-elle parcourir le '
                                                               'dernier tronçon\xa0?',
                                                     'accepted_answers': ['100 km/h', '100 kmh']},
                                              'it': {'prompt': 'La signora Brunner parte in auto '
                                                               'alle 7.12 per una riunione in una '
                                                               'città distante 166 km. Nei primi '
                                                               '30 minuti viaggia a una velocità '
                                                               'media di 96 km/h. A causa di un '
                                                               'cantiere, nei 28 km successivi può '
                                                               'viaggiare solo a 70 km/h di media. '
                                                               'Alle 9.00 deve essere a '
                                                               'destinazione. A quale velocità '
                                                               "media deve percorrere l'ultimo "
                                                               'tratto?',
                                                     'accepted_answers': ['100 km/h', '100 kmh']}}},
 'zap-stoa-zap1-2017-4-v1': {'prompt': 'Jonas startet um 8.40 Uhr zu einer Velotour. Mit einer '
                                       'Durchschnittsgeschwindigkeit von 21 km/h wäre er um 11.00 '
                                       'Uhr am Ziel. Er kommt aber erst um 12.35 Uhr an und hat '
                                       'unterwegs 25 Minuten Pause gemacht. Mit welcher '
                                       'Durchschnittsgeschwindigkeit ist er gefahren (Fahrzeit '
                                       'ohne Pause)? Gib sie in km/h an.',
                             'correct_answer': '14',
                             'accepted_answers': ['14 km/h', '14 kmh'],
                             'explanation': 'Geplante Fahrzeit 8.40 bis 11.00 Uhr: 2 h 20 min. '
                                            'Strecke: $21 \\cdot 2\\frac{1}{3} = 49$ km.\n'
                                            'Tatsächlich 8.40 bis 12.35 Uhr: 3 h 55 min, ohne '
                                            'Pause 3 h 30 min.\n'
                                            '$49 : 3.5 = 14$ km/h.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Jonas startet um 8.40 Uhr zu einer '
                                                               'Velotour. Mit einer '
                                                               'Durchschnittsgeschwindigkeit von '
                                                               '21 km/h wäre er um 11.00 Uhr am '
                                                               'Ziel. Er kommt aber erst um 12.35 '
                                                               'Uhr an und hat unterwegs 25 '
                                                               'Minuten Pause gemacht. Mit welcher '
                                                               'Durchschnittsgeschwindigkeit ist '
                                                               'er gefahren (Fahrzeit ohne Pause)? '
                                                               'Gib sie in km/h an.',
                                                     'accepted_answers': ['14 km/h', '14 kmh']},
                                              'en': {'prompt': 'Jonas sets off on a bike tour at '
                                                               '8.40. At an average speed of 21 '
                                                               'km/h he would reach his '
                                                               'destination at 11.00. But he only '
                                                               'arrives at 12.35 and took a '
                                                               '25-minute break on the way. What '
                                                               'was his average speed (riding time '
                                                               'without the break)? Give it in '
                                                               'km/h.',
                                                     'accepted_answers': ['14 km/h',
                                                                          '14 kmh',
                                                                          '14 kph']},
                                              'fr': {'prompt': 'Jonas part à 8 h 40 pour une '
                                                               'balade à vélo. À une vitesse '
                                                               'moyenne de 21 km/h, il arriverait '
                                                               "à 11 h 00. Mais il n'arrive qu'à "
                                                               '12 h 35 et a fait une pause de 25 '
                                                               'minutes en route. À quelle vitesse '
                                                               'moyenne a-t-il roulé (temps de '
                                                               'trajet sans la pause)\xa0? '
                                                               'Donne-la en km/h.',
                                                     'accepted_answers': ['14 km/h', '14 kmh']},
                                              'it': {'prompt': 'Jonas parte alle 8.40 per un giro '
                                                               'in bicicletta. A una velocità '
                                                               'media di 21 km/h arriverebbe alla '
                                                               'meta alle 11.00. Arriva però solo '
                                                               'alle 12.35 e durante il tragitto '
                                                               'ha fatto una pausa di 25 minuti. A '
                                                               'quale velocità media ha pedalato '
                                                               '(tempo di percorrenza senza la '
                                                               'pausa)? Indicala in km/h.',
                                                     'accepted_answers': ['14 km/h', '14 kmh']}}},
 'zap-stoa-zap1-2018-5-v1': {'prompt': 'Luca braucht für seinen 1400 m langen Schulweg zu Fuss in '
                                       'seinem normalen Tempo genau 20 Minuten. Er verlässt das '
                                       'Haus 20 Minuten vor Schulbeginn. Nach 280 m merkt er, dass '
                                       'er seinen Turnsack vergessen hat. Er geht im gleichen '
                                       'Tempo nach Hause zurück und braucht dort 2 Minuten, um den '
                                       'Turnsack zu holen. Mit welcher durchschnittlichen '
                                       'Geschwindigkeit in km/h muss er nun den ganzen Schulweg '
                                       'zurücklegen, um pünktlich zu sein?',
                             'correct_answer': '8.4',
                             'accepted_answers': ['8.4 km/h',
                                                  '8.4 kmh',
                                                  '8 2/5 km/h',
                                                  '8 2/5 kmh',
                                                  '42/5',
                                                  '8 2/5',
                                                  '42/5 km/h'],
                             'explanation': 'Normales Tempo: $1400 : 20 = 70$ m pro Minute; für '
                                            '280 m braucht er 4 Minuten.\n'
                                            'Hin, zurück und Suchen: $4 + 4 + 2 = 10$ Minuten. Es '
                                            'bleiben $10$ Minuten.\n'
                                            '$1.4$ km in $10$ min, also in 60 min $6 \\cdot 1.4 = '
                                            '8.4$ km: $8.4$ km/h.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Luca braucht für seinen 1400 m '
                                                               'langen Schulweg zu Fuss in seinem '
                                                               'normalen Tempo genau 20 Minuten. '
                                                               'Er verlässt das Haus 20 Minuten '
                                                               'vor Schulbeginn. Nach 280 m merkt '
                                                               'er, dass er seinen Turnsack '
                                                               'vergessen hat. Er geht im gleichen '
                                                               'Tempo nach Hause zurück und '
                                                               'braucht dort 2 Minuten, um den '
                                                               'Turnsack zu holen. Mit welcher '
                                                               'durchschnittlichen Geschwindigkeit '
                                                               'in km/h muss er nun den ganzen '
                                                               'Schulweg zurücklegen, um pünktlich '
                                                               'zu sein?',
                                                     'accepted_answers': ['8.4 km/h',
                                                                          '8.4 kmh',
                                                                          '8 2/5 km/h',
                                                                          '8 2/5 kmh',
                                                                          '42/5',
                                                                          '8 2/5',
                                                                          '42/5 km/h']},
                                              'en': {'prompt': 'Walking at his normal pace, Luca '
                                                               'needs exactly 20 minutes for his '
                                                               '1400 m way to school. He leaves '
                                                               'home 20 minutes before school '
                                                               'starts. After 280 m he notices '
                                                               'that he has forgotten his gym bag. '
                                                               'He walks back home at the same '
                                                               'pace and needs 2 minutes there to '
                                                               'fetch the gym bag. At what average '
                                                               'speed in km/h must he now cover '
                                                               'the whole way to school to be on '
                                                               'time?',
                                                     'accepted_answers': ['8.4 km/h',
                                                                          '8.4 kmh',
                                                                          '8 2/5 km/h',
                                                                          '8 2/5 kmh',
                                                                          '42/5',
                                                                          '8 2/5',
                                                                          '42/5 km/h',
                                                                          '8.4 kph']},
                                              'fr': {'prompt': 'À son rythme normal, Luca met '
                                                               'exactement 20 minutes à pied pour '
                                                               "faire son chemin de l'école de "
                                                               '1400 m. Il quitte la maison 20 '
                                                               "minutes avant le début de l'école. "
                                                               "Après 280 m, il remarque qu'il a "
                                                               'oublié son sac de gym. Il rentre à '
                                                               'la maison au même rythme et a '
                                                               'besoin de 2 minutes pour chercher '
                                                               'le sac de gym. À quelle vitesse '
                                                               'moyenne en km/h doit-il maintenant '
                                                               'parcourir tout le chemin de '
                                                               "l'école pour être à l'heure\xa0?",
                                                     'accepted_answers': ['8.4 km/h',
                                                                          '8.4 kmh',
                                                                          '8 2/5 km/h',
                                                                          '8 2/5 kmh',
                                                                          '42/5',
                                                                          '8 2/5',
                                                                          '42/5 km/h']},
                                              'it': {'prompt': 'Al suo passo normale, Luca impiega '
                                                               'esattamente 20 minuti a piedi per '
                                                               'il suo tragitto casa-scuola di '
                                                               '1400 m. Esce di casa 20 minuti '
                                                               "prima dell'inizio della scuola. "
                                                               'Dopo 280 m si accorge di aver '
                                                               'dimenticato il sacchetto della '
                                                               'ginnastica. Torna a casa allo '
                                                               'stesso passo e lì gli servono 2 '
                                                               'minuti per prendere il sacchetto. '
                                                               'A quale velocità media in km/h '
                                                               'deve ora percorrere tutto il '
                                                               'tragitto per arrivare puntuale?',
                                                     'accepted_answers': ['8.4 km/h',
                                                                          '8.4 kmh',
                                                                          '8 2/5 km/h',
                                                                          '8 2/5 kmh',
                                                                          '42/5',
                                                                          '8 2/5',
                                                                          '42/5 km/h']}}},
 'zap-stoa-zap1-2021-3a-v1': {'prompt': 'Lea fährt mit dem Zug nach Lugano. Den 15.4 km langen '
                                        'Ceneri-Basistunnel durchfährt der Zug in genau 7 '
                                        'Minuten.\n'
                                        '\n'
                                        'Mit welcher Durchschnittsgeschwindigkeit fährt der Zug im '
                                        'Tunnel? Gib das Ergebnis in km/h an.',
                              'correct_answer': '132',
                              'accepted_answers': ['132 km/h', '132 kmh'],
                              'explanation': 'In 7 min fährt der Zug 15.4 km, also in 1 min $15.4 '
                                             ': 7 = 2.2$ km.\n'
                                             'In 60 min: $2.2 \\cdot 60 = 132$ km, also 132 km/h.',
                              'subject_id': 'math',
                              'translations': {'de': {'prompt': 'Lea fährt mit dem Zug nach '
                                                                'Lugano. Den 15.4 km langen '
                                                                'Ceneri-Basistunnel durchfährt der '
                                                                'Zug in genau 7 Minuten.\n'
                                                                '\n'
                                                                'Mit welcher '
                                                                'Durchschnittsgeschwindigkeit '
                                                                'fährt der Zug im Tunnel? Gib das '
                                                                'Ergebnis in km/h an.',
                                                      'accepted_answers': ['132 km/h', '132 kmh']},
                                               'en': {'prompt': 'Lea takes the train to Lugano. '
                                                                'The train passes through the 15.4 '
                                                                'km long Ceneri Base Tunnel in '
                                                                'exactly 7 minutes.\n'
                                                                '\n'
                                                                "What is the train's average speed "
                                                                'in the tunnel? Give the result in '
                                                                'km/h.',
                                                      'accepted_answers': ['132 km/h',
                                                                           '132 kmh',
                                                                           '132 kph']},
                                               'fr': {'prompt': 'Lea se rend à Lugano en train. Le '
                                                                'train traverse le tunnel de base '
                                                                'du Ceneri, long de 15.4 km, en '
                                                                'exactement 7 minutes.\n'
                                                                '\n'
                                                                'Quelle est la vitesse moyenne du '
                                                                'train dans le tunnel\xa0? Donne '
                                                                'le résultat en km/h.',
                                                      'accepted_answers': ['132 km/h', '132 kmh']},
                                               'it': {'prompt': 'Lea va a Lugano in treno. Il '
                                                                'treno attraversa la galleria di '
                                                                'base del Ceneri, lunga 15.4 km, '
                                                                'in esattamente 7 minuti.\n'
                                                                '\n'
                                                                'A quale velocità media viaggia il '
                                                                'treno nella galleria? Indica il '
                                                                'risultato in km/h.',
                                                      'accepted_answers': ['132 km/h',
                                                                           '132 kmh']}}},
 'zap-stoa-zap1-2022-5-v1': {'prompt': 'Timo und Lars gehen um 7.30 Uhr gemeinsam mit 4.8 km/h von '
                                       'zu Hause zur Bushaltestelle. Nach 5 Minuten merkt Lars, '
                                       'dass er sein Turnzeug vergessen hat. Er rennt sofort nach '
                                       'Hause, holt es und rennt zur Haltestelle. Timo geht mit '
                                       '4.8 km/h weiter und erreicht die Haltestelle um 7.50 Uhr. '
                                       'Lars kommt genau gleichzeitig an. Mit welcher '
                                       'Durchschnittsgeschwindigkeit war Lars seit seiner Umkehr '
                                       'unterwegs? Gib das Ergebnis in km/h an.',
                             'correct_answer': '8',
                             'accepted_answers': ['8 km/h', '8 kmh'],
                             'explanation': '4.8 km/h sind 80 m pro Minute. In 5 min gehen beide '
                                            '400 m; Timo geht danach noch 15 min, also 1200 m.\n'
                                            'Der ganze Weg misst $400 + 1200 = 1600$ m. Lars läuft '
                                            'seit der Umkehr $400 + 1600 = 2000$ m in 15 min.\n'
                                            '2000 m in 15 min sind 8000 m in 60 min, also 8 km/h.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Timo und Lars gehen um 7.30 Uhr '
                                                               'gemeinsam mit 4.8 km/h von zu '
                                                               'Hause zur Bushaltestelle. Nach 5 '
                                                               'Minuten merkt Lars, dass er sein '
                                                               'Turnzeug vergessen hat. Er rennt '
                                                               'sofort nach Hause, holt es und '
                                                               'rennt zur Haltestelle. Timo geht '
                                                               'mit 4.8 km/h weiter und erreicht '
                                                               'die Haltestelle um 7.50 Uhr. Lars '
                                                               'kommt genau gleichzeitig an. Mit '
                                                               'welcher '
                                                               'Durchschnittsgeschwindigkeit war '
                                                               'Lars seit seiner Umkehr unterwegs? '
                                                               'Gib das Ergebnis in km/h an.',
                                                     'accepted_answers': ['8 km/h', '8 kmh']},
                                              'en': {'prompt': 'At 7.30, Timo and Lars walk '
                                                               'together from home to the bus stop '
                                                               'at 4.8 km/h. After 5 minutes, Lars '
                                                               'notices that he has forgotten his '
                                                               'gym kit. He immediately runs home, '
                                                               'gets it and runs to the bus stop. '
                                                               'Timo walks on at 4.8 km/h and '
                                                               'reaches the bus stop at 7.50. Lars '
                                                               'arrives at exactly the same time. '
                                                               "What was Lars's average speed "
                                                               'after he turned back? Give the '
                                                               'result in km/h.',
                                                     'accepted_answers': ['8 km/h',
                                                                          '8 kmh',
                                                                          '8 kph']},
                                              'fr': {'prompt': 'À 7 h 30, Timo et Lars partent '
                                                               'ensemble de la maison à pied vers '
                                                               "l'arrêt de bus, à 4.8 km/h. Après "
                                                               "5 minutes, Lars remarque qu'il a "
                                                               'oublié ses affaires de gym. Il '
                                                               'court aussitôt à la maison, les '
                                                               "prend et court jusqu'à l'arrêt. "
                                                               'Timo continue à 4.8 km/h et arrive '
                                                               "à l'arrêt à 7 h 50. Lars arrive "
                                                               'exactement au même moment. À '
                                                               'quelle vitesse moyenne Lars '
                                                               "s'est-il déplacé depuis son "
                                                               'demi-tour\xa0? Donne le résultat '
                                                               'en km/h.',
                                                     'accepted_answers': ['8 km/h', '8 kmh']},
                                              'it': {'prompt': 'Alle 7.30 Timo e Lars vanno '
                                                               'insieme a piedi da casa alla '
                                                               'fermata del bus a 4.8 km/h. Dopo 5 '
                                                               'minuti Lars si accorge di aver '
                                                               'dimenticato le cose per la '
                                                               'ginnastica. Corre subito a casa, '
                                                               'le prende e corre alla fermata. '
                                                               'Timo continua a 4.8 km/h e arriva '
                                                               'alla fermata alle 7.50. Lars '
                                                               'arriva esattamente nello stesso '
                                                               'momento. A quale velocità media si '
                                                               'è spostato Lars da quando è '
                                                               'tornato indietro? Indica il '
                                                               'risultato in km/h.',
                                                     'accepted_answers': ['8 km/h', '8 kmh']}}},
 'kb-m-p242-q3': {'prompt': 'Eine Familie braucht jeden Monat 15 m³ Wasser. Wie viele m³ braucht '
                            'sie pro Monat, wenn sie 20% davon einspart?',
                  'correct_answer': '12',
                  'accepted_answers': ['12 m³', '12 m3', '12 m^3', '12 Kubikmeter'],
                  'explanation': '20% von 15 m³ sind 3 m³. Es bleiben $15 - 3 = 12$ m³ (oder '
                                 'direkt 80% von 15 = 12).',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A family uses 15 m³ of water every month. How '
                                                    'many m³ does it use per month if it saves 20% '
                                                    'of that?',
                                          'accepted_answers': ['12 m³',
                                                               '12 m3',
                                                               '12 cubic metres',
                                                               '12 cubic meters']},
                                   'fr': {'prompt': "Une famille consomme 15 m³ d'eau par mois. "
                                                    'Combien de m³ consomme-t-elle par mois si '
                                                    'elle en économise 20%\xa0?',
                                          'accepted_answers': ['12 m³',
                                                               '12 m3',
                                                               '12 mètres cubes']},
                                   'it': {'prompt': "Una famiglia consuma 15 m³ d'acqua al mese. "
                                                    'Quanti m³ consuma al mese se ne risparmia il '
                                                    '20%?',
                                          'accepted_answers': ['12 m³',
                                                               '12 m3',
                                                               '12 metri cubi',
                                                               '12 mc']}}},
 'zap-stoa-zap1-2007-3-v1': {'prompt': '100 g frische Pilze enthalten 90 g Wasser. Beim Trocknen '
                                       'verlieren die Pilze $\\frac{7}{9}$ ihres Wassers. Wie '
                                       'viele Kilogramm frische Pilze braucht man für 2.4 kg '
                                       'getrocknete Pilze?',
                             'correct_answer': '8',
                             'accepted_answers': ['8 kg'],
                             'explanation': 'Von 90 g Wasser verdunsten $90 : 9 \\cdot 7 = 70$ g.\n'
                                            'Aus 100 g frischen Pilzen werden $100 - 70 = 30$ g '
                                            'getrocknete.\n'
                                            '$2400 : 30 = 80$, also braucht man $80 \\cdot 100$ g '
                                            '$= 8$ kg.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': '100 g frische Pilze enthalten 90 g '
                                                               'Wasser. Beim Trocknen verlieren '
                                                               'die Pilze $\\frac{7}{9}$ ihres '
                                                               'Wassers. Wie viele Kilogramm '
                                                               'frische Pilze braucht man für 2.4 '
                                                               'kg getrocknete Pilze?',
                                                     'accepted_answers': ['8 kg']},
                                              'en': {'prompt': '100 g of fresh mushrooms contain '
                                                               '90 g of water. When they are '
                                                               'dried, the mushrooms lose '
                                                               '$\\frac{7}{9}$ of their water. How '
                                                               'many kilograms of fresh mushrooms '
                                                               'do you need for 2.4 kg of dried '
                                                               'mushrooms?',
                                                     'accepted_answers': ['8 kg']},
                                              'fr': {'prompt': '100 g de champignons frais '
                                                               "contiennent 90 g d'eau. En "
                                                               'séchant, les champignons perdent '
                                                               '$\\frac{7}{9}$ de leur eau. '
                                                               'Combien de kilogrammes de '
                                                               'champignons frais faut-il pour '
                                                               'obtenir 2.4 kg de champignons '
                                                               'séchés\xa0?',
                                                     'accepted_answers': ['8 kg']},
                                              'it': {'prompt': '100 g di funghi freschi contengono '
                                                               "90 g d'acqua. Essiccandosi, i "
                                                               'funghi perdono $\\frac{7}{9}$ '
                                                               'della loro acqua. Quanti '
                                                               'chilogrammi di funghi freschi '
                                                               'servono per 2.4 kg di funghi '
                                                               'secchi?',
                                                     'accepted_answers': ['8 kg']}}},
 'textaufgaben-l2-c2': {'prompt': 'Ein Auto fährt 75 km/h. Wie lange fährt es, bis es 225 km '
                                  'zurückgelegt hat? (Antwort in Stunden)',
                        'correct_answer': '3',
                        'accepted_answers': ['3 h', '3 Std.', '3 Stunden'],
                        'explanation': 't = s/v = 225/75 = 3 h.',
                        'subject_id': 'mathematics',
                        'translations': {'en': {'prompt': 'A car travels at 75 km/h. How long does '
                                                          'it take to cover 225 km? (Answer in '
                                                          'hours)',
                                                'accepted_answers': ['3 hours']},
                                         'fr': {'prompt': 'Une voiture roule à 75 km/h. Combien de '
                                                          'temps lui faut-il pour parcourir 225 km '
                                                          '? (Réponse en heures)',
                                                'accepted_answers': ['3 heures']},
                                         'it': {'prompt': 'Un’auto viaggia a 75 km/h. Quanto tempo '
                                                          'impiega per percorrere 225 km? '
                                                          '(Risposta in ore)',
                                                'accepted_answers': ['3 ore']}}},
 'kb-m-242-q2': {'prompt': 'Es sollen 600 Werkstücke bearbeitet werden. Werden pro Tag $x$ Stück '
                           'bearbeitet, braucht man $y$ Tage. Wie viele Tage braucht man bei 40 '
                           'Stück pro Tag?',
                 'correct_answer': '15',
                 'accepted_answers': ['15 Tage', 'y=15'],
                 'explanation': 'Die Gesamtmenge ist fest: $x\\cdot y=600$, also '
                                '$y=\\frac{600}{x}$; für $x=40$ ist $y=600:40=15$ Tage.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A batch of 600 parts has to be machined. If '
                                                   '$x$ parts are done per day, it takes $y$ days. '
                                                   'How many days does it take at 40 parts per '
                                                   'day?',
                                         'accepted_answers': ['15 days']},
                                  'fr': {'prompt': "Il faut usiner un lot de 600 pièces. Si l'on "
                                                   'en usine $x$ par jour, il faut $y$ jours. '
                                                   'Combien de jours faut-il à raison de 40 pièces '
                                                   'par jour\xa0?',
                                         'accepted_answers': ['15 jours']},
                                  'it': {'prompt': 'Bisogna lavorare un lotto di 600 pezzi. '
                                                   'Lavorandone $x$ al giorno servono $y$ giorni. '
                                                   'Quanti giorni servono lavorando 40 pezzi al '
                                                   'giorno?',
                                         'accepted_answers': ['15 giorni']}}},
 'zap-stoa-zap1-2013-7-v1': {'prompt': 'Jonas plant eine Velotour: zuerst 20 Minuten gemütlich mit '
                                       '12 km/h, dann 15 Minuten zügig mit 24 km/h. 10 Minuten '
                                       'nach dem Start hat er leider einen Platten und muss den '
                                       'Schlauch flicken. Danach fährt er den ganzen Rest der '
                                       'geplanten Strecke mit 30 km/h und kommt genau zur '
                                       'geplanten Zeit ans Ziel. Wie viele Minuten dauerte der '
                                       'Unterbruch?',
                             'correct_answer': '9',
                             'accepted_answers': ['9 min', '9 Minuten'],
                             'explanation': 'Geplant sind $12 \\cdot \\frac{20}{60} = 4$ km und '
                                            '$24 \\cdot \\frac{15}{60} = 6$ km, zusammen 10 km in '
                                            '35 min.\n'
                                            'Nach 10 min hat Jonas 2 km zurückgelegt; für die '
                                            'restlichen 8 km mit 30 km/h braucht er '
                                            '$\\frac{8}{30}$ h $= 16$ min.\n'
                                            'Nach dem Platten bleiben bis zur geplanten Ankunft '
                                            '$35 - 10 = 25$ min; $25 - 16 = 9$ min Unterbruch.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Jonas plant eine Velotour: zuerst '
                                                               '20 Minuten gemütlich mit 12 km/h, '
                                                               'dann 15 Minuten zügig mit 24 km/h. '
                                                               '10 Minuten nach dem Start hat er '
                                                               'leider einen Platten und muss den '
                                                               'Schlauch flicken. Danach fährt er '
                                                               'den ganzen Rest der geplanten '
                                                               'Strecke mit 30 km/h und kommt '
                                                               'genau zur geplanten Zeit ans Ziel. '
                                                               'Wie viele Minuten dauerte der '
                                                               'Unterbruch?',
                                                     'accepted_answers': ['9 min', '9 Minuten']},
                                              'en': {'prompt': 'Jonas is planning a bike ride: '
                                                               'first 20 minutes at a leisurely 12 '
                                                               'km/h, then 15 minutes briskly at '
                                                               '24 km/h. Unfortunately, 10 minutes '
                                                               'after the start he gets a flat '
                                                               'tyre and has to patch the inner '
                                                               'tube. Afterwards he rides the '
                                                               'whole rest of the planned route at '
                                                               '30 km/h and arrives exactly at the '
                                                               'planned time. How many minutes did '
                                                               'the stop last?',
                                                     'accepted_answers': ['9 min',
                                                                          '9 minutes',
                                                                          '9 mins']},
                                              'fr': {'prompt': 'Jonas prévoit une sortie à vélo\xa0'
                                                               ": d'abord 20 minutes "
                                                               'tranquillement à 12 km/h, puis 15 '
                                                               'minutes à vive allure à 24 km/h. '
                                                               'Malheureusement, 10 minutes après '
                                                               'le départ, il crève et doit '
                                                               'réparer la chambre à air. Ensuite, '
                                                               'il parcourt tout le reste du '
                                                               'trajet prévu à 30 km/h et arrive '
                                                               "exactement à l'heure prévue. "
                                                               "Combien de minutes l'interruption "
                                                               'a-t-elle duré\xa0?',
                                                     'accepted_answers': ['9 min', '9 minutes']},
                                              'it': {'prompt': 'Jonas pianifica un giro in bici: '
                                                               'prima 20 minuti con calma a 12 '
                                                               'km/h, poi 15 minuti a ritmo '
                                                               'sostenuto a 24 km/h. Purtroppo 10 '
                                                               'minuti dopo la partenza fora e '
                                                               "deve riparare la camera d'aria. "
                                                               'Poi percorre tutto il resto del '
                                                               'tragitto previsto a 30 km/h e '
                                                               "arriva esattamente all'ora "
                                                               'prevista. Quanti minuti è durata '
                                                               "l'interruzione?",
                                                     'accepted_answers': ['9 min', '9 minuti']}}},
 'kb-m-243-q2': {'prompt': 'Ein Schnellzug braucht bei 300 km/h für eine Strecke genau 3 Stunden. '
                           'Wie viele Stunden braucht er für dieselbe Strecke bei einer '
                           'Durchschnittsgeschwindigkeit von 225 km/h?',
                 'correct_answer': '4',
                 'accepted_answers': ['4 h', '4 Stunden', 't=4'],
                 'explanation': 'Die Strecke ist fest: $s=300\\times 3=900$ km. Fahrzeit und '
                                'Geschwindigkeit sind umgekehrt proportional, $t=\\frac{900}{v}$; '
                                'für $v=225$ ist $t=900:225=4$ Stunden.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'At 300 km/h a high-speed train needs exactly 3 '
                                                   'hours for a route. How many hours does it need '
                                                   'for the same route at an average speed of 225 '
                                                   'km/h?',
                                         'accepted_answers': ['4 hours']},
                                  'fr': {'prompt': 'À 300 km/h, un train à grande vitesse met '
                                                   'exactement 3 heures pour un trajet. Combien '
                                                   "d'heures lui faut-il pour le même trajet à une "
                                                   'vitesse moyenne de 225 km/h\xa0?',
                                         'accepted_answers': ['4 heures']},
                                  'it': {'prompt': 'A 300 km/h un treno ad alta velocità impiega '
                                                   'esattamente 3 ore per un percorso. Quante ore '
                                                   'impiega per lo stesso percorso a una velocità '
                                                   'media di 225 km/h?',
                                         'accepted_answers': ['4 ore']}}},
 'kb-e-p003-q2': {'prompt': 'Wie viele Vokalbuchstaben hat das englische Alphabet?',
                  'correct_answer': '5',
                  'accepted_answers': ['five', 'fünf'],
                  'explanation': 'Die Vokalbuchstaben sind a, e, i, o, u, also 5. Das y klingt '
                                 'manchmal wie ein Vokal (zum Beispiel in gym), zählt aber nicht '
                                 'zu diesen fünf.',
                  'subject_id': 'english',
                  'translations': {'en': {'prompt': 'How many vowel letters does the English '
                                                    'alphabet have?',
                                          'accepted_answers': ['five']},
                                   'fr': {'prompt': "Combien de voyelles l'alphabet anglais "
                                                    'compte-t-il\xa0?',
                                          'accepted_answers': ['five', 'cinq']},
                                   'it': {'prompt': "Quante vocali ha l'alfabeto inglese?",
                                          'accepted_answers': ['five', 'cinque']}}},
 'kb-d-saetze-haupt-nebensatz-3-q8': {'prompt': 'Satz: Der Mann, der uns gestern den Weg gezeigt '
                                                'hat, wohnt in einem Haus, das am See liegt. Wie '
                                                'viele Hauptsätze enthält der Satz?',
                                      'correct_answer': '1',
                                      'explanation': 'Der Hauptsatz ist «Der Mann ... wohnt in '
                                                     'einem Haus»; er wird nur durch einen '
                                                     'Relativsatz unterbrochen. Die beiden '
                                                     'Relativsätze sind Nebensätze.',
                                      'subject_id': 'german',
                                      'translations': {'en': {'prompt': 'Sentence: Der Mann, der '
                                                                        'uns gestern den Weg '
                                                                        'gezeigt hat, wohnt in '
                                                                        'einem Haus, das am See '
                                                                        'liegt. How many '
                                                                        'Hauptsätze (main clauses) '
                                                                        'does the sentence '
                                                                        'contain?'},
                                                       'fr': {'prompt': 'Phrase\xa0: Der Mann, der '
                                                                        'uns gestern den Weg '
                                                                        'gezeigt hat, wohnt in '
                                                                        'einem Haus, das am See '
                                                                        'liegt. Combien de '
                                                                        'Hauptsätze (propositions '
                                                                        'principales) la phrase '
                                                                        'contient-elle\xa0?'},
                                                       'it': {'prompt': 'Frase: Der Mann, der uns '
                                                                        'gestern den Weg gezeigt '
                                                                        'hat, wohnt in einem Haus, '
                                                                        'das am See liegt. Quanti '
                                                                        'Hauptsätze (proposizioni '
                                                                        'principali) contiene la '
                                                                        'frase?'}}}}

RIGHT = [
    ("kb-m-139-q3", "2·4=8; U=3·8=24", "de en fr it"),
    ("kb-m-139-q3", "2·4=8; U=24", "de en fr it"),
    ("kb-m-139-q3", "2·4=8, U=24", "de en fr it"),
    ("kb-m-139-q3", "2·4=8 → U=24", "de en fr it"),
    ("kb-p-h031-q4", "2·8·0.75=12; t=12/10=1.2 s", "de en fr it"),
    ("kb-p-h031-q4", "2·8·0.75=12; t=1.2", "de en fr it"),
    ("kb-p-h029-q4", "25-9=16; √16=4; t=50", "de en fr it"),
    ("kb-p-h029-q4", "25-9=16; √16=4; t=200/4=50 s", "de en fr it"),
    ("kb-m-116-q5", "90-35=55; ∠BCD=35°", "de en fr it"),
    ("kb-m-116-q5", "90°-35°=55°; ∠BCD=35°", "de en fr it"),
    ("kb-m-188-q3", "100-36=64; BC=8", "de en fr it"),
    ("kb-m-188-q3", "100-36=64, √64=8", "de en fr it"),
    ("kb-m-188-q3", "100-36=64 und √64=8", "de en fr it"),
    ("kb-m-188-q3", "100-36=64; √64=8", "de en fr it"),
    ("kb-m-260-q3", "6-1=5; r=5", "de en fr it"),
    ("kb-m-008-q1", "6:2=3; x=3; -3", "de en fr it"),
    ("kb-m-h103-q4", "i", "de en fr it"),
    ("zap-stoa-zap1-2008-8b-v1", "7:58", "de en fr it"),
    ("zap-stoa-zap1-2008-8b-v1", "7.58 Uhr", "de en fr it"),
    ("zap-stoa-zap1-2008-8b-v1", "um 7.58 Uhr", "de en fr it"),
    ("zap-stoa-zap1-2008-8b-v1", "7.58", "de en fr it"),
    ("kb-m-p109-q4", "8.02 Uhr", "de en fr it"),
    ("kb-m-p109-q4", "8:02", "de en fr it"),
    ("zap-stoa-zap1-2011-6-v1", "14.56 Uhr", "de en fr it"),
    ("zap-stoa-zap1-2011-6-v1", "14:56", "de en fr it"),
    ("zap-stoa-zap1-2014-3-v1", "b=16 cm", "de en"),
    ("zap-stoa-zap1-2014-3-v1", "16 cm", "de en"),
    ("zap-stoa-zap1-2014-3-v1", "Breite=16 cm", "de en"),
    ("zap-stoa-zap1-2014-3-v1", "l=16 cm", "fr it"),
    ("zap-stoa-zap1-2014-3-v1", "b=16 cm", "fr it"),
    ("kb-m-h201-q1", "4", "de en fr it"),
    ("kb-m-h201-q1", "d=4", "de en fr it"),
    ("kb-m-h201-q1", "7-3=4", "de en fr it"),
    ("kb-m-h207-q1", "3", "de en fr it"),
    ("kb-m-h207-q1", "q=3", "de en fr it"),
    ("kb-m-h203-q2", "10", "de en fr it"),
    ("kb-m-h203-q2", "a_2=10", "de en fr it"),
    ("kb-m-h203-q2", "b=10", "de en fr it"),
    ("kb-m-h213-q3", "1", "de en fr it"),
    ("kb-m-h213-q3", "S_1=1", "de en fr it"),
    ("kb-m-h213-q3", "S=1", "de en fr it"),
    ("kb-m-h214-q1", "S_5=15", "de en fr it"),
    ("kb-m-h214-q1", "15", "de en fr it"),
    ("kb-m-h104-q3", "3-4i", "de en fr it"),
    ("kb-m-h104-q3", "4-4i-1=3-4i", "de en fr it"),
    ("kb-m-h104-q3", "(2-i)²=4-4i+i²=3-4i", "de en fr it"),
    ("kb-m-h104-q2", "3+5i+2=5+5i", "de en fr it"),
    ("kb-m-h104-q2", "3-i+6i-2i²=5+5i", "de en fr it"),
    ("kb-m-h104-q2", "3-i+6i-2i²=3+5i+2=5+5i", "de en fr it"),
    ("kb-m-h104-q2", "(1+2i)(3-i)=5+5i", "de en fr it"),
    ("kb-m-h238-q2", "C(6,2)=15; C(6,3)=20; 15+20=35", "de en fr it"),
    ("kb-m-h238-q2", "C(6,2)+C(6,3)=15+20=35", "de en fr it"),
    ("kb-m-h222-q2", "f'(x)=12x²-1; f'(1)=11", "de en fr it"),
    ("kb-m-h222-q2", "f'(1)=11", "de en fr it"),
    ("kb-m-h222-q2", "f'(x)=12x²-1; f'(1)=12-1=11", "de en fr it"),
    ("kb-m-310-q4", "P(gleiche Farbe)=1/3", "de en fr it"),
    ("kb-m-310-q4", "P(same colour)=1/3", "de en fr it"),
    ("kb-m-310-q4", "P(même couleur)=1/3", "de en fr it"),
    ("kb-m-310-q4", "P(stesso colore)=1/3", "de en fr it"),
    ("kb-m-310-q4", "P(A)=1/3", "de en fr it"),
    ("kb-m-288-q3", "P(trifft)=0.62", "de en fr it"),
    ("kb-m-288-q3", "P(Treffer)=0.62", "de en fr it"),
    ("kb-m-288-q3", "P(hit)=0.62", "de en fr it"),
    ("kb-m-288-q3", "P(marque)=0.62", "de en fr it"),
    ("kb-m-288-q3", "P(segna)=0.62", "de en fr it"),
    ("kb-m-h137-q1", "P(2 rote)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(rot, rot)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(RR)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(2 red)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(red, red)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(2 rouges)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(rosso, rosso)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(2 rote Kugeln)=5/14", "de en fr it"),
    ("kb-m-h244-q2", "P(>3|gerade)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(X>3|gerade)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(>3|even)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(>3|pair)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(>3|pari)=2/3", "de en fr it"),
    ("kb-m-h141-q2", "P(X=0)=8/125", "de en fr it"),
    ("kb-m-h141-q2", "P(kein Treffer)=8/125", "de en fr it"),
    ("kb-m-h141-q2", "P(no hits)=8/125", "de en fr it"),
    ("kb-m-h141-q2", "P(0 Treffer)=8/125", "de en fr it"),
    ("kb-m-h141-q1", "P(X=3)=1/8", "de en fr it"),
    ("kb-m-h141-q1", "P(3 Treffer)=1/8", "de en fr it"),
    ("kb-m-h151-q4", "|OA|=2", "de en fr it"),
    ("kb-m-h151-q4", "OA=2", "de en fr it"),
    ("kb-m-h151-q4", "d(O,A)=2", "de en fr it"),
    ("kb-m-h151-q4", "AO=2", "de en fr it"),
    ("kb-m-h151-q4", "d=2", "de en fr it"),
    ("kb-m-h151-q4", "d(A,O)=2", "de en fr it"),
    ("kb-p-h078-q2", "fem=1.5 V", "de en fr it"),
    ("kb-p-h078-q2", "f.é.m.=1.5 V", "de en fr it"),
    ("kb-p-h078-q2", "f.e.m.=1.5 V", "de en fr it"),
    ("kb-p-h078-q2", "EMK=1.5 V", "de en fr it"),
    ("kb-p-h078-q2", "ε=1.5 V", "de en fr it"),
    ("kb-p-h078-q2", "emf=1.5 V", "de en fr it"),
    ("kb-p-h078-q2", "U=1.5 V", "de en fr it"),
    ("kb-p-h078-q2", "U_0=1.5 V", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "3.6 km/h", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "mit 3.6 km/h", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "at 3.6 km/h", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "à 3.6 km/h", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "a 3.6 km/h", "de en fr it"),
    ("kb-p-h037-q3", "mit 10 m/s", "de en fr it"),
    ("kb-p-h051-q2", "mit 10 m/s", "de en fr it"),
    ("zap-stoa-zap1-2012-8-v1", "mit 100 km/h", "de en fr it"),
    ("zap-stoa-zap1-2017-4-v1", "mit 14 km/h", "de en fr it"),
    ("zap-stoa-zap1-2018-5-v1", "mit 8.4 km/h", "de en fr it"),
    ("zap-stoa-zap1-2021-3a-v1", "mit 132 km/h", "de en fr it"),
    ("zap-stoa-zap1-2022-5-v1", "mit 8 km/h", "de en fr it"),
    ("kb-m-p242-q3", "12 m³ Wasser", "de en fr it"),
    ("kb-m-p242-q3", "12 m³ of water", "de en fr it"),
    ("kb-m-p242-q3", "12 m³ d'eau", "de en fr it"),
    ("kb-m-p242-q3", "12 m³ d'acqua", "de en fr it"),
    ("kb-m-p242-q3", "12 m³", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg Pilze", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg frische Pilze", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg de champignons", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg of mushrooms", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg di funghi", "de en fr it"),
    ("textaufgaben-l2-c2", "3 Stunden lang", "de en fr it"),
    ("textaufgaben-l2-c2", "3 Stunden", "de en fr it"),
    ("textaufgaben-l2-c2", "3 h", "de en fr it"),
    ("kb-m-242-q2", "15 Tage lang", "de en fr it"),
    ("zap-stoa-zap1-2013-7-v1", "9 Minuten lang", "de en fr it"),
    ("kb-m-243-q2", "4 Stunden lang", "de en fr it"),
    ("kb-e-p003-q2", "5 Vokale", "de en fr it"),
    ("kb-e-p003-q2", "5 vowels", "de en fr it"),
    ("kb-e-p003-q2", "5 voyelles", "de en fr it"),
    ("kb-e-p003-q2", "5 Vokalbuchstaben", "de en fr it"),
    ("kb-e-p003-q2", "5 vocali", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "1 Hauptsatz", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "1 main clause", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "1 proposition principale", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "1 proposizione principale", "de en fr it"),
]

WRONG = [
    ("kb-m-139-q3", "2·4=8; A=3·8=24", "de en fr it"),
    ("kb-m-139-q3", "2·4=9; U=24", "de en fr it"),
    ("kb-m-139-q3", "2·4=8; U=3·8=25", "de en fr it"),
    ("kb-m-139-q3", "2·4=8; U=8", "de en fr it"),
    ("kb-p-h031-q4", "2·8·0.75=13; t=1.2 s", "de en fr it"),
    ("kb-p-h031-q4", "2·8·0.75=12; t=12/10=1.3 s", "de en fr it"),
    ("kb-p-h031-q4", "2·8·0.75=12; v=1.2", "de en fr it"),
    ("kb-p-h031-q4", "2·8·0.75=12; t=1.2 m", "de en fr it"),
    ("kb-p-h029-q4", "25-9=16; √16=5; t=50", "de en fr it"),
    ("kb-m-116-q5", "90-35=65; ∠BCD=35°", "de en fr it"),
    ("kb-m-116-q5", "90-35=55; ∠B=35°", "de en fr it"),
    ("kb-m-188-q3", "100-36=64; AB=8", "de en fr it"),
    ("kb-m-188-q3", "100-36=66; BC=8", "de en fr it"),
    ("kb-m-188-q3", "100-36=64, √64=9", "de en fr it"),
    ("kb-m-260-q3", "6-1=5; d=5", "de en fr it"),
    ("kb-m-260-q3", "6-1=4; r=5", "de en fr it"),
    ("kb-m-008-q1", "6:2=4; x=3; -3", "de en fr it"),
    ("kb-m-008-q1", "6:2=3; y=3; -3", "de en fr it"),
    ("kb-m-h103-q4", "I=i", "de en fr it"),
    ("zap-stoa-zap1-2008-8b-v1", "7.58 Stunden", "de en fr it"),
    ("zap-stoa-zap1-2008-8b-v1", "7.58 Std.", "de en fr it"),
    ("zap-stoa-zap1-2008-8b-v1", "7.58 hours", "de en fr it"),
    ("kb-m-p109-q4", "8.02 Stunden", "de en fr it"),
    ("kb-m-p109-q4", "8.02 hours", "de en fr it"),
    ("zap-stoa-zap1-2011-6-v1", "14.56 Stunden", "de en fr it"),
    ("zap-stoa-zap1-2014-3-v1", "h=16 cm", "de en"),
    ("zap-stoa-zap1-2014-3-v1", "l=16 cm", "de en"),
    ("zap-stoa-zap1-2014-3-v1", "H=16", "de en"),
    ("zap-stoa-zap1-2014-3-v1", "Höhe=16 cm", "de en"),
    ("zap-stoa-zap1-2014-3-v1", "h=16 cm", "fr it"),
    ("kb-m-h201-q1", "a_1=4", "de en fr it"),
    ("kb-m-h201-q1", "a_2=4", "de en fr it"),
    ("kb-m-h207-q1", "a_1=3", "de en fr it"),
    ("kb-m-h207-q1", "a_3=3", "de en fr it"),
    ("kb-m-h203-q2", "a_1=10", "de en fr it"),
    ("kb-m-h203-q2", "x_1=10", "de en fr it"),
    ("kb-m-h213-q3", "S_2=1", "de en fr it"),
    ("kb-m-h213-q3", "S_0=1", "de en fr it"),
    ("kb-m-h214-q1", "S_4=15", "de en fr it"),
    ("kb-m-h104-q3", "4-4i-2=3-4i", "de en fr it"),
    ("kb-m-h104-q3", "4-4i-1=3-5i", "de en fr it"),
    ("kb-m-h104-q3", "(2-i)²=4-4i-i²=3-4i", "de en fr it"),
    ("kb-m-h104-q2", "3+5i-2=5+5i", "de en fr it"),
    ("kb-m-h104-q2", "3+5i+2=5+6i", "de en fr it"),
    ("kb-m-h238-q2", "C(6,2)=16; C(6,3)=20; 15+20=35", "de en fr it"),
    ("kb-m-h238-q2", "C(6,2)=15; C(6,3)=20; 15+20=36", "de en fr it"),
    ("kb-m-h222-q2", "f'(x)=12x²; f'(1)=11", "de en fr it"),
    ("kb-m-h222-q2", "f'(x)=12x²-1; f'(2)=11", "de en fr it"),
    ("kb-m-h222-q2", "f'(x)=12x-1; f'(1)=11", "de en fr it"),
    ("kb-m-310-q4", "P(verschiedene Farbe)=1/3", "de en fr it"),
    ("kb-m-310-q4", "P(nicht gleiche Farbe)=1/3", "de en fr it"),
    ("kb-m-310-q4", "P(rot)=1/3", "de en fr it"),
    ("kb-m-310-q4", "P(different colours)=1/3", "de en fr it"),
    ("kb-m-288-q3", "P(trifft nicht)=0.62", "de en fr it"),
    ("kb-m-288-q3", "P(kein Treffer)=0.62", "de en fr it"),
    ("kb-m-288-q3", "P(miss)=0.62", "de en fr it"),
    ("kb-m-h137-q1", "P(2 weisse)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(2 blaue)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(rot)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(RB)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(BB)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(1 rote)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(3 rote)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(rot, rot, rot)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(rot, blau)=5/14", "de en fr it"),
    ("kb-m-h244-q2", "P(>3|ungerade)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(>4|gerade)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(gerade|>3)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(<3|gerade)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(>3)=2/3", "de en fr it"),
    ("kb-m-h141-q2", "P(X=1)=8/125", "de en fr it"),
    ("kb-m-h141-q2", "P(3 Treffer)=8/125", "de en fr it"),
    ("kb-m-h141-q2", "P(Treffer)=8/125", "de en fr it"),
    ("kb-m-h141-q2", "P(ein Treffer)=8/125", "de en fr it"),
    ("kb-m-h141-q1", "P(X=0)=1/8", "de en fr it"),
    ("kb-m-h141-q1", "P(kein Treffer)=1/8", "de en fr it"),
    ("kb-m-h141-q1", "P(X=2)=1/8", "de en fr it"),
    ("kb-m-h151-q4", "OB=2", "de en fr it"),
    ("kb-m-h151-q4", "d(O,B)=2", "de en fr it"),
    ("kb-m-h151-q4", "AB=2", "de en fr it"),
    ("kb-m-h151-q4", "OA=3", "de en fr it"),
    ("kb-p-h078-q2", "I=1.5", "de en fr it"),
    ("kb-p-h078-q2", "fem=1.5 A", "de en fr it"),
    ("kb-p-h078-q2", "W=1.5 V", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "mit 3.6 m/s", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "mit 4 km/h", "de en fr it"),
    ("zap-stoa-zap1-2019-6-v1", "mit 3.6 km", "de en fr it"),
    ("kb-p-h037-q3", "mit 10 km/h", "de en fr it"),
    ("kb-p-h051-q2", "mit 10 km/h", "de en fr it"),
    ("zap-stoa-zap1-2012-8-v1", "mit 100 m/s", "de en fr it"),
    ("zap-stoa-zap1-2017-4-v1", "mit 14 m/s", "de en fr it"),
    ("kb-m-p242-q3", "12 m³ Zement", "de en fr it"),
    ("kb-m-p242-q3", "12 m² Wasser", "de en fr it"),
    ("kb-m-p242-q3", "12 l Wasser", "de en fr it"),
    ("kb-m-p242-q3", "12 m³ of cement", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg getrocknete Pilze", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg Wasser", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 g Pilze", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg of dried mushrooms", "de en fr it"),
    ("textaufgaben-l2-c2", "3 Minuten lang", "de en fr it"),
    ("textaufgaben-l2-c2", "4 Stunden lang", "de en fr it"),
    ("textaufgaben-l2-c2", "3 km lang", "de en fr it"),
    ("kb-m-242-q2", "15 Stunden lang", "de en fr it"),
    ("kb-m-243-q2", "4 Tage lang", "de en fr it"),
    ("kb-e-p003-q2", "5 Konsonanten", "de en fr it"),
    ("kb-e-p003-q2", "5 consonants", "de en fr it"),
    ("kb-e-p003-q2", "5 Buchstaben", "de en fr it"),
    ("kb-e-p003-q2", "6 Vokale", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "2 main clauses", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "1 Nebensatz", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "1 subordinate clause", "de en fr it"),
    ("kb-d-saetze-haupt-nebensatz-3-q8", "1 clause", "de en fr it"),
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
        "2·4=8; " * 200 + "U=24",
        "2·4=8; " * 20 + "U=24",
        "2·4=8; " + "U=" * 300 + "24",
        "(" * 28 + "i" + ")" * 28 + "=3-4i",
        "4-4i-1" + "+i" * 400 + "=3-4i",
        "9" * 40 + "^4^4=3-4i",
        "C(99,49)=1; " * 12 + "x=35",
        "f'(x)=" + "x" * 300 + "; f'(1)=11",
        "P(" + "rot, " * 200 + "rot)=5/14",
        "P(>3|" + "gerade " * 200 + ")=2/3",
        "12 m³ " + "Wasser " * 200,
        "mit " * 200 + "3.6 km/h",
    ],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

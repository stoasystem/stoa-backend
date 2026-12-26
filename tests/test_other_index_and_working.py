"""The letter with another index, worked-out powers and parts, and the words around a value
(stoa-backend#772, the fourteenth batch of the second review)."""

import pytest

from stoa.services.answer_judging import judge_challenge
from stoa.services.exercise_localization import localized

EXERCISES = {'kb-p-h018-q4': {'prompt': 'Eine Kraft $F$ von 10 N wird in zwei Komponenten $F_{1}$ und $F_{2}$ '
                            'zerlegt; die Richtung von $F_{1}$ schliesst mit $F$ einen Winkel von '
                            '30° ein. Wie viele N beträgt der kleinstmögliche Wert von $F_{2}$? '
                            '(nur Zahlenwert)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 N'],
                  'explanation': 'Die Richtung von $F_{1}$ ist vorgegeben. $F_{2}$ wird am '
                                 'kleinsten, wenn $F_{2}$ senkrecht auf $F_{1}$ steht: $F_{2} = F '
                                 '\\sin 30^{\\circ} = 10 \\times 0.5 = 5$ N. Wer fälschlich $F '
                                 '\\cos 30^{\\circ}$ rechnet, erhält etwa 8.66 N.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A force $F$ of 10 N is resolved into two '
                                                    'components $F_{1}$ and $F_{2}$, where the '
                                                    'direction of $F_{1}$ makes an angle of 30° '
                                                    'with $F$. What is the smallest possible value '
                                                    'of $F_{2}$ in N? (number only)',
                                          'correct_answer': '5'},
                                   'fr': {'prompt': 'On décompose une force $F$ de 10 N en deux '
                                                    'composantes $F_{1}$ et $F_{2}$, la direction '
                                                    'de $F_{1}$ formant un angle de 30° avec $F$. '
                                                    'Quelle est la plus petite valeur possible de '
                                                    '$F_{2}$, en N\xa0? (valeur numérique '
                                                    'seulement)',
                                          'correct_answer': '5'},
                                   'it': {'prompt': 'Una forza $F$ di 10 N viene scomposta in due '
                                                    'componenti $F_{1}$ e $F_{2}$; la direzione di '
                                                    '$F_{1}$ forma un angolo di 30° con $F$. Qual '
                                                    'è il valore minimo di $F_{2}$ in N? (solo il '
                                                    'valore numerico)',
                                          'correct_answer': '5'}}},
 'kb-p-h096-q3': {'prompt': 'Auf einer reibungsfreien waagrechten Fläche stösst eine Kugel von 1 '
                            'kg mit 6 m/s nach rechts elastisch und zentral auf eine ruhende Kugel '
                            'von 2 kg. Nach rechts ist positiv. Wie viele m/s beträgt danach die '
                            'Geschwindigkeit der 1-kg-Kugel? (nur Zahl, nach links negativ)',
                  'correct_answer': '-2',
                  'accepted_answers': ['-2 m/s'],
                  'explanation': "$v_{1}' = \\frac{(m_{1} - m_{2})v_{1}}{m_{1} + m_{2}} = (1 - 2) "
                                 '\\times \\frac{6}{3} = -2$ m/s; das Minuszeichen bedeutet nach '
                                 "links. Gleichzeitig ist $v_{2}' = 2 \\times 1 \\times "
                                 '\\frac{6}{3} = 4$ m/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'On a frictionless horizontal surface, a 1 kg '
                                                    'ball moving to the right at 6 m/s collides '
                                                    'elastically head-on with a 2 kg ball at rest. '
                                                    'Taking right as positive, how many m/s is the '
                                                    'velocity of the 1 kg ball afterwards? (number '
                                                    'only, negative for leftwards)',
                                          'correct_answer': '-2'},
                                   'fr': {'prompt': 'Sur une surface horizontale sans frottement, '
                                                    'une bille de 1 kg se déplaçant vers la droite '
                                                    'à 6 m/s subit un choc élastique frontal avec '
                                                    'une bille de 2 kg au repos. Le sens vers la '
                                                    'droite est positif. Combien de m/s vaut '
                                                    'ensuite la vitesse de la bille de 1 kg\xa0? '
                                                    '(nombre seulement, négatif vers la gauche)',
                                          'correct_answer': '-2'},
                                   'it': {'prompt': 'Su una superficie orizzontale senza attrito '
                                                    'una pallina di 1 kg che si muove verso destra '
                                                    'a 6 m/s urta elasticamente e centralmente una '
                                                    'pallina ferma di 2 kg. Preso positivo il '
                                                    'verso verso destra, quanti m/s vale dopo '
                                                    "l'urto la velocità della pallina di 1 kg? "
                                                    '(solo il numero, negativo verso sinistra)',
                                          'correct_answer': '-2'}}},
 'kb-p-h063-q4': {'prompt': 'Ein Plattenkondensator mit $C = 0.5$ μF bleibt an einer '
                            'Spannungsquelle mit $U = 20$ V angeschlossen. Schiebt man ein '
                            'Dielektrikum zwischen die Platten, wird die Kapazität 3-mal so gross. '
                            'Um wie viele μC nimmt die Ladung des Kondensators zu? (nur Zahl)',
                  'correct_answer': '20',
                  'accepted_answers': ['20 μC', '20 uC'],
                  'explanation': 'Der Kondensator bleibt angeschlossen, $U$ bleibt 20 V. $Q_{1} = '
                                 'CU = 0.5 \\times 20 = 10$ μC, $Q_{2} = 3C\\cdot U = 30$ μC, '
                                 '$\\Delta Q = 20$ μC. Wer meint, $Q$ bleibe gleich, erhält als '
                                 'Zunahme 0.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A parallel-plate capacitor with $C = 0.5$ μF '
                                                    'stays connected to a supply of $U = 20$ V. '
                                                    'When a dielectric is inserted between the '
                                                    'plates, the capacitance becomes 3 times as '
                                                    'large. By how many μC does the charge on the '
                                                    'capacitor increase? (number only)',
                                          'correct_answer': '20'},
                                   'fr': {'prompt': 'Un condensateur plan de capacité $C = 0.5$ μF '
                                                    'reste branché sur une source de tension $U = '
                                                    '20$ V. En insérant un diélectrique entre les '
                                                    'armatures, la capacité devient 3 fois plus '
                                                    'grande. De combien de μC la charge du '
                                                    'condensateur augmente-t-elle\xa0? (nombre '
                                                    'seulement)',
                                          'correct_answer': '20'},
                                   'it': {'prompt': 'Un condensatore piano con $C = 0.5$ μF resta '
                                                    'collegato a un generatore con $U = 20$ V. '
                                                    'Inserendo un dielettrico tra le armature la '
                                                    'capacità diventa 3 volte più grande. Di '
                                                    'quanti μC aumenta la carica del condensatore? '
                                                    '(solo il numero)',
                                          'correct_answer': '20'}}},
 'kb-m-297-q4': {'prompt': '60 Daten sind in 5 Klassen eingeteilt. Die ersten vier Klassen haben '
                           'die Häufigkeiten 6, 15, 21 und 12. Wie gross ist die relative '
                           'Häufigkeit der fünften Klasse? (als Dezimalzahl)',
                 'correct_answer': '0.1',
                 'explanation': 'Häufigkeit der fünften Klasse: $60 - (6 + 15 + 21 + 12) = 6$; '
                                'relative Häufigkeit $6 : 60 = 0.1$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '60 data values are grouped into 5 classes. The '
                                                   'first four classes have frequencies 6, 15, 21 '
                                                   'and 12. What is the relative frequency of the '
                                                   'fifth class? (as a decimal)',
                                         'correct_answer': '0.1'},
                                  'fr': {'prompt': '60 données sont réparties en 5 classes. Les '
                                                   'quatre premières ont pour effectifs 6, 15, 21 '
                                                   'et 12. Quelle est la fréquence de la cinquième '
                                                   'classe\xa0? (en nombre décimal)',
                                         'correct_answer': '0.1'},
                                  'it': {'prompt': '60 dati sono suddivisi in 5 classi. Le prime '
                                                   'quattro classi hanno frequenze 6, 15, 21 e 12. '
                                                   'Qual è la frequenza relativa della quinta '
                                                   'classe? (come numero decimale)',
                                         'correct_answer': '0.1'}}},
 'zap-stoa-zap1-2026-7d-v1': {'prompt': 'Jana baut Quader aus Würfeln. Figur 1 ist 2 Würfel breit, '
                                        '1 Würfel tief und 3 Würfel hoch. Von Figur zu Figur wird '
                                        'der Quader um einen Würfel breiter, tiefer und höher. Aus '
                                        'wie vielen Würfeln besteht Figur 15?',
                              'correct_answer': '4080',
                              'accepted_answers': ['4080 Würfel', '4080 Würfeln'],
                              'explanation': 'Figur $n$ ist $(n + 1)$ breit, $n$ tief und $(n + '
                                             '2)$ hoch.\n'
                                             '$16 \\cdot 15 \\cdot 17 = 4080$.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'Jana builds cuboids out of cubes. '
                                                                'Figure 1 is 2 cubes wide, 1 cube '
                                                                'deep and 3 cubes high. From one '
                                                                'figure to the next, the cuboid '
                                                                'becomes one cube wider, deeper '
                                                                'and higher. How many cubes does '
                                                                'figure 15 consist of?',
                                                      'correct_answer': '4080',
                                                      'accepted_answers': ['4080 cubes']},
                                               'fr': {'prompt': 'Jana construit des pavés avec des '
                                                                'cubes. La figure 1 a 2 cubes de '
                                                                'large, 1 cube de profondeur et 3 '
                                                                "cubes de haut. D'une figure à la "
                                                                'suivante, le pavé gagne un cube '
                                                                'en largeur, en profondeur et en '
                                                                'hauteur. De combien de cubes la '
                                                                'figure 15 est-elle formée\xa0?',
                                                      'correct_answer': '4080',
                                                      'accepted_answers': ['4080 cubes']},
                                               'it': {'prompt': 'Jana costruisce parallelepipedi '
                                                                'con dei cubetti. La figura 1 è '
                                                                'larga 2 cubetti, profonda 1 '
                                                                'cubetto e alta 3 cubetti. Da una '
                                                                'figura alla successiva il '
                                                                'parallelepipedo diventa più '
                                                                'largo, più profondo e più alto di '
                                                                'un cubetto. Da quanti cubetti è '
                                                                'formata la figura 15?',
                                                      'correct_answer': '4080',
                                                      'accepted_answers': ['4080 cubi']}}},
 'brueche-l1-c2': {'prompt': 'Kürze den Bruch 12/18 so weit wie möglich. Schreibe das Ergebnis als '
                             'a/b.',
                   'correct_answer': '2/3',
                   'explanation': '12:6 = 2 und 18:6 = 3, also 12/18 = 2/3.',
                   'subject_id': 'mathematics',
                   'translations': {'en': {'prompt': 'Simplify the fraction 12/18 as far as '
                                                     'possible. Write the result as a/b.',
                                           'correct_answer': '2/3'},
                                    'fr': {'prompt': 'Simplifie la fraction 12/18 autant que '
                                                     'possible. Écris le résultat sous la forme '
                                                     'a/b.',
                                           'correct_answer': '2/3'},
                                    'it': {'prompt': 'Semplifica il più possibile la frazione '
                                                     '12/18. Scrivi il risultato nella forma a/b.',
                                           'correct_answer': '2/3'}}},
 'brueche-l3-c2': {'prompt': 'Berechne: 5/6 − 1/3. Schreibe das Ergebnis als gekürzten Bruch '
                             '(a/b).',
                   'correct_answer': '1/2',
                   'explanation': '5/6 − 1/3 = 5/6 − 2/6 = 3/6 = 1/2.',
                   'subject_id': 'mathematics',
                   'translations': {'en': {'prompt': 'Calculate: 5/6 − 1/3. Write the result as a '
                                                     'fraction in its simplest form (a/b).',
                                           'correct_answer': '1/2'},
                                    'fr': {'prompt': 'Calcule : 5/6 − 1/3. Écris le résultat sous '
                                                     'forme de fraction simplifiée (a/b).',
                                           'correct_answer': '1/2'},
                                    'it': {'prompt': 'Calcola: 5/6 − 1/3. Scrivi il risultato come '
                                                     'frazione ridotta ai minimi termini (a/b).',
                                           'correct_answer': '1/2'}}},
 'brueche-l4-c1': {'prompt': 'Berechne: 2/3 × 3/4 = ? Kürze das Ergebnis (a/b).',
                   'correct_answer': '1/2',
                   'explanation': '2/3 × 3/4 = 6/12 = 1/2.',
                   'subject_id': 'mathematics',
                   'translations': {'en': {'prompt': 'Calculate: 2/3 × 3/4 = ? Simplify the result '
                                                     '(a/b).',
                                           'correct_answer': '1/2'},
                                    'fr': {'prompt': 'Calcule : 2/3 × 3/4 = ? Simplifie le '
                                                     'résultat (a/b).',
                                           'correct_answer': '1/2'},
                                    'it': {'prompt': 'Calcola: 2/3 × 3/4 = ? Semplifica il '
                                                     'risultato (a/b).',
                                           'correct_answer': '1/2'}}},
 'zap-bru-anteilsbruch-01': {'prompt': 'Eine Jacke kostet 135 Fr. Im Ausverkauf kostet sie 81 Fr. '
                                       'Um welchen Bruchteil des ursprünglichen Preises ist sie '
                                       'günstiger geworden? Schreibe den Anteil als Bruch, so weit '
                                       'wie möglich gekürzt (Schreibweise a/b).',
                             'correct_answer': '2/5',
                             'explanation': 'Die Jacke ist $135-81=54$ Fr. günstiger.\n'
                                            'Anteil am ursprünglichen Preis: '
                                            '$\\frac{54}{135}=\\frac{2}{5}$ (gekürzt durch $27$).',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A jacket costs 135 CHF. In the '
                                                               'sale it costs 81 CHF. By what '
                                                               'fraction of the original price has '
                                                               'it become cheaper? Give the share '
                                                               'as a fully reduced fraction '
                                                               '(written a/b).',
                                                     'correct_answer': '2/5'},
                                              'fr': {'prompt': 'Une veste coûte 135 fr. Pendant '
                                                               'les soldes, elle coûte 81 fr. De '
                                                               'quelle fraction du prix initial '
                                                               'est-elle devenue moins chère\xa0? '
                                                               'Donne la part sous forme de '
                                                               'fraction irréductible (écriture '
                                                               'a/b).',
                                                     'correct_answer': '2/5'},
                                              'it': {'prompt': 'Una giacca costa 135 fr. Durante i '
                                                               'saldi costa 81 fr. Di quale '
                                                               'frazione del prezzo iniziale è '
                                                               'diventata più economica? Scrivi la '
                                                               'parte come frazione ridotta ai '
                                                               'minimi termini (scrittura a/b).',
                                                     'correct_answer': '2/5'}}},
 'zap-bru-anteilsbruch-02': {'prompt': 'In einer Klasse mit 28 Kindern kommen 21 Kinder mit dem '
                                       'Velo zur Schule. Welcher Bruchteil der Klasse kommt mit '
                                       'dem Velo? Schreibe den Anteil als Bruch, so weit wie '
                                       'möglich gekürzt (Schreibweise a/b).',
                             'correct_answer': '3/4',
                             'explanation': '$21$ von $28$ Kindern: $\\frac{21}{28}$.\n'
                                            'Kürzen durch $7$: $\\frac{21}{28}=\\frac{3}{4}$.',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'In a class of 28 children, 21 come '
                                                               'to school by bike. What fraction '
                                                               'of the class comes by bike? Give '
                                                               'the share as a fully reduced '
                                                               'fraction (written a/b).',
                                                     'correct_answer': '3/4'},
                                              'fr': {'prompt': 'Dans une classe de 28 enfants, 21 '
                                                               "viennent à l'école à vélo. Quelle "
                                                               'fraction de la classe vient à '
                                                               'vélo\xa0? Donne la part sous forme '
                                                               'de fraction irréductible (écriture '
                                                               'a/b).',
                                                     'correct_answer': '3/4'},
                                              'it': {'prompt': 'In una classe di 28 bambini, 21 '
                                                               'vengono a scuola in bicicletta. '
                                                               'Quale frazione della classe viene '
                                                               'in bicicletta? Scrivi la parte '
                                                               'come frazione ridotta ai minimi '
                                                               'termini (scrittura a/b).',
                                                     'correct_answer': '3/4'}}},
 'zap-bru-anteilsbruch-03': {'prompt': 'Ein Wassertank fasst 360 l. Am Morgen sind 240 l Wasser '
                                       'darin, am Abend noch 150 l. Welcher Bruchteil der '
                                       'Wassermenge vom Morgen wurde im Lauf des Tages verbraucht? '
                                       'Schreibe den Anteil als Bruch, so weit wie möglich gekürzt '
                                       '(Schreibweise a/b).',
                             'correct_answer': '3/8',
                             'explanation': 'Verbraucht: $240-150=90$ l.\n'
                                            'Bezugswert ist die Menge vom Morgen, nicht das '
                                            'Fassungsvermögen: $\\frac{90}{240}=\\frac{3}{8}$ '
                                            '(gekürzt durch $30$).',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A water tank holds 360 l. In the '
                                                               'morning there are 240 l of water '
                                                               'in it, in the evening 150 l. What '
                                                               "fraction of the morning's water "
                                                               'was used during the day? Give the '
                                                               'share as a fully reduced fraction '
                                                               '(written a/b).',
                                                     'correct_answer': '3/8'},
                                              'fr': {'prompt': 'Un réservoir contient au maximum '
                                                               '360 l. Le matin, il y a 240 l '
                                                               "d'eau, le soir encore 150 l. "
                                                               'Quelle fraction de la quantité '
                                                               "d'eau du matin a été utilisée "
                                                               'pendant la journée\xa0? Donne la '
                                                               'part sous forme de fraction '
                                                               'irréductible (écriture a/b).',
                                                     'correct_answer': '3/8'},
                                              'it': {'prompt': 'Un serbatoio contiene al massimo '
                                                               '360 l. Al mattino ci sono 240 l '
                                                               "d'acqua, la sera ancora 150 l. "
                                                               'Quale frazione della quantità '
                                                               "d'acqua del mattino è stata usata "
                                                               'durante il giorno? Scrivi la parte '
                                                               'come frazione ridotta ai minimi '
                                                               'termini (scrittura a/b).',
                                                     'correct_answer': '3/8'}}},
 'kb-m-p136-q3': {'prompt': 'Auf einem Spielfeld sind die Spalten von links nach rechts '
                            'nummeriert. Eine Figur steht in Spalte 3, Zeile 5. Sie rückt 4 Felder '
                            'nach rechts und bleibt in derselben Zeile. In welcher Spalte steht '
                            'sie jetzt?',
                  'correct_answer': '7',
                  'accepted_answers': ['Spalte 7'],
                  'explanation': 'Nach rechts werden die Spaltennummern grösser: $3 + 4 = 7$. Die '
                                 'Zeile bleibt 5.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'On a game board the columns are numbered from '
                                                    'left to right. A piece is in column 3, row 5. '
                                                    'It moves 4 squares to the right and stays in '
                                                    'the same row. Which column is it in now?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['column 7']},
                                   'fr': {'prompt': 'Sur un plateau de jeu, les colonnes sont '
                                                    'numérotées de gauche à droite. Un pion se '
                                                    'trouve dans la colonne 3, ligne 5. Il avance '
                                                    'de 4 cases vers la droite et reste sur la '
                                                    'même ligne. Dans quelle colonne se '
                                                    'trouve-t-il maintenant\xa0?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['colonne 7']},
                                   'it': {'prompt': 'Su un tabellone le colonne sono numerate da '
                                                    'sinistra a destra. Una pedina è nella colonna '
                                                    '3, riga 5. Si sposta di 4 caselle verso '
                                                    'destra e resta nella stessa riga. In quale '
                                                    'colonna si trova ora?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['colonna 7']}}},
 'kb-m-p128-q3': {'prompt': 'Ein Punkt liegt auf Feld 2 einer nummerierten Reihe und wird um 5 '
                            'Felder nach rechts verschoben. Auf welchem Feld liegt er jetzt?',
                  'correct_answer': '7',
                  'accepted_answers': ['Feld 7'],
                  'explanation': 'Beim Verschieben nach rechts wird die Feldnummer um 5 grösser: '
                                 '$2 + 5 = 7$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A point is on square 2 of a numbered row and '
                                                    'is translated 5 squares to the right. Which '
                                                    'square is it on now?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['square 7', 'on square 7']},
                                   'fr': {'prompt': "Un point est sur la case 2 d'une rangée "
                                                    'numérotée et subit une translation de 5 cases '
                                                    'vers la droite. Sur quelle case est-il '
                                                    'maintenant\xa0?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['case 7',
                                                               'la case 7',
                                                               'sur la case 7']},
                                   'it': {'prompt': 'Un punto è sulla casella 2 di una fila '
                                                    'numerata e viene traslato di 5 caselle verso '
                                                    'destra. Su quale casella si trova ora?',
                                          'correct_answer': '7',
                                          'accepted_answers': ['casella 7',
                                                               'la casella 7',
                                                               'sulla casella 7']}}},
 'kb-zap-stoa-zap1-2010-5-v1': {'prompt': 'Ein rechteckiger Pausenplatz ist 140 m lang und 124 m '
                                          'breit. In der Ecke unten links liegt ein rechteckiges '
                                          'Spielfeld (in der Abbildung grau). Die Strecken AB und '
                                          'CD sind gleich lang. Der Umfang des Spielfelds beträgt '
                                          'einen Viertel des Umfangs des Pausenplatzes. Berechne '
                                          'die Länge der Strecke AB in m.',
                                'correct_answer': '99',
                                'accepted_answers': ['99 m'],
                                'explanation': 'Umfang des Pausenplatzes: $2 \\cdot (140 + 124) = '
                                               '528$ m, ein Viertel davon: $528 : 4 = 132$ m. '
                                               'Länge und Breite des Spielfelds ergeben zusammen '
                                               '$132 : 2 = 66$ m. Das Spielfeld ist $140 - AB$ '
                                               'lang und $124 - CD$ breit, mit $AB = CD$: $264 - 2 '
                                               '\\cdot AB = 66$, also $2 \\cdot AB = 198$ und $AB '
                                               '= 99$ m.',
                                'subject_id': 'mathematics',
                                'translations': {'en': {'prompt': 'A rectangular playground is 140 '
                                                                  'm long and 124 m wide. In the '
                                                                  'bottom left corner there is a '
                                                                  'rectangular pitch (grey in the '
                                                                  'figure). The segments AB and CD '
                                                                  'are the same length. The '
                                                                  'perimeter of the pitch is a '
                                                                  'quarter of the perimeter of the '
                                                                  'playground. Calculate the '
                                                                  'length of the segment AB in m.',
                                                        'correct_answer': '99',
                                                        'accepted_answers': ['99 m']},
                                                 'fr': {'prompt': 'Une cour de récréation '
                                                                  'rectangulaire mesure 140 m de '
                                                                  'long et 124 m de large. Dans le '
                                                                  'coin en bas à gauche se trouve '
                                                                  'un terrain de jeu rectangulaire '
                                                                  '(en gris sur la figure). Les '
                                                                  'segments AB et CD ont la même '
                                                                  'longueur. Le périmètre du '
                                                                  'terrain de jeu est égal au '
                                                                  'quart du périmètre de la cour. '
                                                                  'Calcule la longueur du segment '
                                                                  'AB en m.',
                                                        'correct_answer': '99',
                                                        'accepted_answers': ['99 m']},
                                                 'it': {'prompt': 'Un cortile rettangolare per la '
                                                                  'ricreazione è lungo 140 m e '
                                                                  "largo 124 m. Nell'angolo in "
                                                                  "basso a sinistra c'è un campo "
                                                                  'da gioco rettangolare (in '
                                                                  'grigio nella figura). I '
                                                                  'segmenti AB e CD hanno la '
                                                                  'stessa lunghezza. Il perimetro '
                                                                  'del campo da gioco è un quarto '
                                                                  'del perimetro del cortile. '
                                                                  'Calcola la lunghezza del '
                                                                  'segmento AB in m.',
                                                        'correct_answer': '99',
                                                        'accepted_answers': ['99 m']}}},
 'kb-m-134-q3': {'prompt': 'Die mit Zirkel und Lineal konstruierte Mittelsenkrechte der Strecke '
                           '$AB$ schneidet $AB$ in $M$. Es ist $AB=7.6$ cm. Wie lang ist $AM$? (in '
                           'cm)',
                 'correct_answer': '3.8',
                 'accepted_answers': ['3.8 cm', 'AM=3.8'],
                 'explanation': '$M$ ist der Mittelpunkt von $AB$, $AM=7.6:2=3.8$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The perpendicular bisector of segment $AB$, '
                                                   'constructed with compass and straightedge, '
                                                   'meets $AB$ at $M$. If $AB=7.6$ cm, how long is '
                                                   '$AM$? (in cm)',
                                         'correct_answer': '3.8'},
                                  'fr': {'prompt': 'La médiatrice du segment $AB$, construite à la '
                                                   'règle et au compas, coupe $AB$ en $M$. Si '
                                                   '$AB=7.6$ cm, quelle est la longueur de $AM$\xa0'
                                                   '? (en cm)',
                                         'correct_answer': '3.8'},
                                  'it': {'prompt': "L'asse del segmento $AB$, costruito con riga e "
                                                   'compasso, interseca $AB$ in $M$. Se $AB=7.6$ '
                                                   'cm, quanto è lungo $AM$? (in cm)',
                                         'correct_answer': '3.8'}}},
 'kb-m-055-q2': {'prompt': 'Der Punkt $C$ liegt auf der Strecke $AB$, $AC=5$ cm, $CB=3$ cm. Wie '
                           'viele cm ist $AB$ lang?',
                 'correct_answer': '8',
                 'accepted_answers': ['8 cm'],
                 'explanation': '$C$ liegt auf der Strecke $AB$, also $AB=AC+CB=5+3=8$ cm.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The point $C$ lies on the segment $AB$, $AC=5$ '
                                                   'cm, $CB=3$ cm. How many cm long is $AB$?',
                                         'correct_answer': '8'},
                                  'fr': {'prompt': 'Le point $C$ est sur le segment $AB$, $AC=5$ '
                                                   'cm, $CB=3$ cm. Combien de cm mesure $AB$\xa0?',
                                         'correct_answer': '8'},
                                  'it': {'prompt': 'Il punto $C$ sta sul segmento $AB$, $AC=5$ cm, '
                                                   '$CB=3$ cm. Quanti cm è lungo $AB$?',
                                         'correct_answer': '8'}}},
 'kb-p-h122-q1': {'prompt': 'Ein Ion mit der spezifischen Ladung $\\frac{q}{m} = 4\\times 10^{7}$ '
                            'C/kg wird aus der Ruhe mit einer Spannung von 500 V beschleunigt. Wie '
                            'viele m/s beträgt seine Geschwindigkeit danach? (nur Zahl)',
                  'correct_answer': '200000',
                  'accepted_answers': ['200000 m/s',
                                       '2×10⁵',
                                       '2×10⁵ m/s',
                                       '2*10^5',
                                       '2·10⁵',
                                       '2e5',
                                       '2×10^5',
                                       '2·10^5',
                                       '2×10^5 m/s',
                                       '2 x 10^5',
                                       '2x10^5'],
                  'explanation': 'Aus $qU = \\frac{mv^{2}}{2}$ folgt $v = '
                                 '\\sqrt{2\\left(\\frac{q}{m}\\right)U} = \\sqrt{2 \\times '
                                 '4\\times 10^{7} \\times 500} = \\sqrt{4\\times 10^{10}} = '
                                 '2\\times 10^{5}$ m/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An ion with charge-to-mass ratio '
                                                    '$\\frac{q}{m} = 4\\times 10^{7}$ C/kg is '
                                                    'accelerated from rest through a voltage of '
                                                    '500 V. What is its speed afterwards in m/s? '
                                                    '(number only)',
                                          'correct_answer': '200000'},
                                   'fr': {'prompt': 'Un ion de charge massique $\\frac{q}{m} = '
                                                    '4\\times 10^{7}$ C/kg est accéléré à partir '
                                                    'du repos sous une tension de 500 V. Quelle '
                                                    'est ensuite sa vitesse en m/s\xa0? (nombre '
                                                    'seulement)',
                                          'correct_answer': '200000'},
                                   'it': {'prompt': 'Uno ione con rapporto carica-massa '
                                                    '$\\frac{q}{m} = 4\\times 10^{7}$ C/kg viene '
                                                    'accelerato da fermo con una tensione di 500 '
                                                    'V. Qual è poi la sua velocità in m/s? (solo '
                                                    'il numero)',
                                          'correct_answer': '200000'}}},
 'kb-p-h096-q1': {'prompt': 'Zwei Kugeln von je 2 kg stossen auf einer reibungsfreien waagrechten '
                            'Fläche elastisch und zentral zusammen. Vorher bewegt sich die eine '
                            'mit 4 m/s, die andere ruht. Wie viele m/s beträgt danach die '
                            'Geschwindigkeit der vorher ruhenden Kugel? (nur Zahl)',
                  'correct_answer': '4',
                  'accepted_answers': ['4 m/s'],
                  'explanation': "$v_{2}' = \\frac{2m_{1}v_{1}}{m_{1} + m_{2}} = 2 \\times 2 "
                                 "\\times \\frac{4}{2 + 2} = 4$ m/s, und $v_{1}' = 0$: Die beiden "
                                 'Kugeln tauschen ihre Geschwindigkeiten.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two balls of 2 kg each collide elastically '
                                                    'head-on on a frictionless horizontal surface. '
                                                    'Before the collision one moves at 4 m/s and '
                                                    'the other is at rest. How many m/s is the '
                                                    'speed of the ball that was at rest after the '
                                                    'collision? (number only)',
                                          'correct_answer': '4'},
                                   'fr': {'prompt': 'Deux billes de 2 kg chacune subissent un choc '
                                                    'élastique frontal sur une surface horizontale '
                                                    "sans frottement. Avant le choc, l'une se "
                                                    "déplace à 4 m/s et l'autre est au repos. "
                                                    'Combien de m/s vaut ensuite la vitesse de la '
                                                    'bille qui était au repos\xa0? (nombre '
                                                    'seulement)',
                                          'correct_answer': '4'},
                                   'it': {'prompt': 'Due palline di 2 kg ciascuna si urtano '
                                                    'elasticamente e centralmente su una '
                                                    'superficie orizzontale senza attrito. Prima '
                                                    "dell'urto una si muove a 4 m/s e l'altra è "
                                                    "ferma. Quanti m/s vale dopo l'urto la "
                                                    'velocità della pallina che era ferma? (solo '
                                                    'il numero)',
                                          'correct_answer': '4'}}},
 'kb-p-h097-q3': {'prompt': 'Eine Rakete mit der Gesamtmasse 500 kg ruht im Weltraum und stösst '
                            'schlagartig 20 kg Gas nach hinten aus; das Gas hat gegenüber dem '
                            'Inertialsystem, in dem die Rakete vorher ruhte, die Geschwindigkeit '
                            '240 m/s. Wie viele m/s beträgt danach die Geschwindigkeit der Rakete? '
                            '(nur Zahl)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 m/s'],
                  'explanation': 'Flugrichtung der Rakete positiv, Impulserhaltung: $0 = (500 - '
                                 '20)v - 20 \\times 240$, $v = \\frac{4800}{480} = 10$ m/s. '
                                 'Achtung: Nach dem Ausstoss hat die Rakete die Masse 480 kg, '
                                 'nicht 500 kg; mit 500 erhält man 9.6.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A rocket of total mass 500 kg is at rest in '
                                                    'space and suddenly ejects 20 kg of gas '
                                                    'backwards; the gas moves at 240 m/s relative '
                                                    'to the inertial frame in which the rocket was '
                                                    "at rest. How many m/s is the rocket's speed "
                                                    'afterwards? (number only)',
                                          'correct_answer': '10'},
                                   'fr': {'prompt': 'Une fusée de masse totale 500 kg est au repos '
                                                    "dans l'espace et éjecte brusquement 20 kg de "
                                                    "gaz vers l'arrière\xa0; le gaz a une vitesse "
                                                    'de 240 m/s par rapport au référentiel '
                                                    'galiléen dans lequel la fusée était au repos. '
                                                    'Combien de m/s vaut ensuite la vitesse de la '
                                                    'fusée\xa0? (nombre seulement)',
                                          'correct_answer': '10'},
                                   'it': {'prompt': 'Un razzo di massa totale 500 kg è fermo nello '
                                                    "spazio ed espelle all'improvviso 20 kg di gas "
                                                    "all'indietro; il gas ha una velocità di 240 "
                                                    'm/s rispetto al sistema inerziale in cui il '
                                                    'razzo era fermo. Quanti m/s vale poi la '
                                                    'velocità del razzo? (solo il numero)',
                                          'correct_answer': '10'}}},
 'kb-p-h008-q4': {'prompt': 'Ein Körper bewegt sich gleichmässig beschleunigt geradlinig. Am '
                            'Anfang und am Ende einer Strecke hat er 2 m/s bzw. 14 m/s. Wie gross '
                            'ist seine Geschwindigkeit in der Mitte der Strecke, in m/s? (nur '
                            'Zahl)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 m/s'],
                  'explanation': 'Geschwindigkeit in der Wegmitte $v_{M} = \\sqrt{\\frac{v_{0}^{2} '
                                 '+ v^{2}}{2}} = \\sqrt{\\frac{4 + 196}{2}} = 10$ m/s. Sie ist '
                                 'nicht gleich der Geschwindigkeit zur mittleren Zeit $\\frac{2 + '
                                 '14}{2} = 8$ m/s; bei gleichmässig beschleunigter Bewegung ist '
                                 'die Geschwindigkeit in der Wegmitte immer grösser als die zur '
                                 'mittleren Zeit.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A body moves in a straight line with uniform '
                                                    'acceleration. At the start and end of a '
                                                    'certain displacement its velocities are 2 m/s '
                                                    'and 14 m/s. What is its velocity at the '
                                                    'midpoint of the displacement, in m/s? (number '
                                                    'only)',
                                          'correct_answer': '10'},
                                   'fr': {'prompt': 'Un corps est en mouvement rectiligne '
                                                    'uniformément accéléré. Au début et à la fin '
                                                    "d'un certain déplacement, ses vitesses sont "
                                                    'de 2 m/s et 14 m/s. Quelle est sa vitesse au '
                                                    'milieu de ce déplacement, en m/s\xa0? (nombre '
                                                    'seulement)',
                                          'correct_answer': '10'},
                                   'it': {'prompt': 'Un corpo si muove di moto rettilineo '
                                                    "uniformemente accelerato. All'inizio e alla "
                                                    'fine di un certo spostamento le sue velocità '
                                                    'sono 2 m/s e 14 m/s. Qual è la sua velocità a '
                                                    'metà dello spostamento, in m/s? (solo il '
                                                    'numero)',
                                          'correct_answer': '10'}}},
 'kb-p-h092-q4': {'prompt': 'Ein Bauarbeiter der Masse 60 kg stürzt ab; nach 5 m freiem Fall '
                            'strafft sich sein Sicherungsseil, danach dauert es noch 1.5 s, bis '
                            'seine Geschwindigkeit null ist. $g = 10$ m/s². Wie viele N beträgt '
                            'die mittlere Kraft des Seils auf ihn (senkrecht nach oben)? (nur '
                            'Zahl)',
                  'correct_answer': '1000',
                  'accepted_answers': ['1000 N'],
                  'explanation': 'Beim Straffen ist $v = \\sqrt{2gh} = 10$ m/s. Nach oben positiv, '
                                 'Impulssatz für das Abbremsen: $(F - mg)t = 0 - (-mv)$, $F = mg + '
                                 '\\frac{mv}{t} = 600 + 60\\times\\frac{10}{1.5} = 1000$ N. Wer '
                                 'die Gewichtskraft vergisst und nur $\\frac{mv}{t}$ rechnet, '
                                 'erhält 400 N.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A construction worker of mass 60 kg falls; '
                                                    'after falling freely for 5 m his safety '
                                                    'harness rope goes taut, and it then takes '
                                                    'another 1.5 s for his speed to drop to zero. '
                                                    '$g = 10$ m/s². How many N is the average '
                                                    'force of the rope on him (vertically '
                                                    'upwards)? (number only)',
                                          'correct_answer': '1000'},
                                   'fr': {'prompt': 'Un ouvrier du bâtiment de 60 kg fait une '
                                                    'chute\xa0; après 5 m de chute libre, sa corde '
                                                    'de sécurité se tend, puis il faut encore 1.5 '
                                                    's pour que sa vitesse devienne nulle. $g = '
                                                    '10$ m/s². Combien de N vaut la force moyenne '
                                                    'exercée par la corde sur lui (verticalement '
                                                    'vers le haut)\xa0? (nombre seulement)',
                                          'correct_answer': '1000'},
                                   'it': {'prompt': 'Un operaio edile di massa 60 kg cade; dopo 5 '
                                                    'm di caduta libera la sua corda di sicurezza '
                                                    'si tende, poi passano ancora 1.5 s prima che '
                                                    'la sua velocità si annulli. $g = 10$ m/s². '
                                                    'Quanti N vale la forza media della corda su '
                                                    "di lui (verticale verso l'alto)? (solo il "
                                                    'numero)',
                                          'correct_answer': '1000'}}},
 'kb-p-h093-q2': {'prompt': 'Eine Person der Masse 60 kg springt mit der waagrechten '
                            'Geschwindigkeit 4 m/s auf einen Wagen der Masse 20 kg, der auf einer '
                            'reibungsfreien waagrechten Fläche steht. Mit wie vielen m/s bewegen '
                            'sich Person und Wagen danach gemeinsam? (nur Zahl)',
                  'correct_answer': '3',
                  'accepted_answers': ['3 m/s'],
                  'explanation': 'In waagrechter Richtung ist die resultierende äussere Kraft '
                                 'null, der Impuls bleibt erhalten: $60 \\times 4 = (60 + 20)v$, '
                                 '$v = 3$ m/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A person of mass 60 kg jumps horizontally at '
                                                    '4 m/s onto a cart of mass 20 kg standing on a '
                                                    'frictionless horizontal surface. How many m/s '
                                                    'do the person and the cart then move at '
                                                    'together? (number only)',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': 'Une personne de 60 kg saute horizontalement à '
                                                    '4 m/s sur un chariot de 20 kg immobile sur '
                                                    'une surface horizontale sans frottement. À '
                                                    'combien de m/s la personne et le chariot se '
                                                    'déplacent-ils ensuite ensemble\xa0? (nombre '
                                                    'seulement)',
                                          'correct_answer': '3'},
                                   'it': {'prompt': 'Una persona di massa 60 kg salta '
                                                    'orizzontalmente a 4 m/s su un carrello di '
                                                    'massa 20 kg fermo su una superficie '
                                                    'orizzontale senza attrito. A quanti m/s si '
                                                    'muovono poi insieme la persona e il carrello? '
                                                    '(solo il numero)',
                                          'correct_answer': '3'}}},
 'kb-p-h072-q1': {'prompt': 'Zwei Widerstände von 6 Ω und 3 Ω sind parallel geschaltet. Wie gross '
                            'ist der Gesamtwiderstand in Ω? (nur Zahl)',
                  'correct_answer': '2',
                  'accepted_answers': ['2 Ω', '2 Ohm'],
                  'explanation': '$\\frac{1}{R} = \\frac{1}{6} + \\frac{1}{3} = \\frac{1}{2}$, $R '
                                 '= 2$ Ω. Wer einfach addiert und 9 Ω erhält, hat die '
                                 'Serienschaltung berechnet.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two resistors of 6 Ω and 3 Ω are connected in '
                                                    'parallel. What is the total resistance in Ω? '
                                                    '(number only)',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 ohms']},
                                   'fr': {'prompt': 'Deux résistances de 6 Ω et 3 Ω sont montées '
                                                    'en parallèle. Quelle est la résistance totale '
                                                    'en Ω\xa0? (nombre seulement)',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 ohms']},
                                   'it': {'prompt': 'Due resistenze di 6 Ω e 3 Ω sono collegate in '
                                                    'parallelo. Quanto vale la resistenza totale '
                                                    'in Ω? (solo il numero)',
                                          'correct_answer': '2'}}},
 'kb-p-h128-q3': {'prompt': 'Zwei waagrechte parallele Schienen haben den Abstand 0.4 m, Reibung '
                            'wird vernachlässigt, das homogene Magnetfeld $B = 1.0$ T steht '
                            'senkrecht zur Schienenebene. Ein Metallstab der Masse 0.1 kg startet '
                            'aus der Ruhe unter einer konstanten waagrechten Zugkraft $F = 0.8$ N; '
                            'der Gesamtwiderstand des Kreises beträgt 0.8 Ω. Welche '
                            'Endgeschwindigkeit erreicht der Stab in m/s? (nur Zahl)',
                  'correct_answer': '4',
                  'accepted_answers': ['4 m/s'],
                  'explanation': 'Bei der Endgeschwindigkeit ist die Beschleunigung null: $F = BIL '
                                 '= \\frac{B^{2}L^{2}v}{R}$, also $v = \\frac{FR}{B^{2}L^{2}} = '
                                 '0.8 \\times 0.8 : (1 \\times 0.16) = 4$ m/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two horizontal parallel rails are 0.4 m '
                                                    'apart, friction is negligible, and the '
                                                    'uniform field $B = 1.0$ T is perpendicular to '
                                                    'the plane of the rails. A 0.1 kg metal rod '
                                                    'starts from rest under a constant horizontal '
                                                    'pull $F = 0.8$ N; the total resistance of the '
                                                    'circuit is 0.8 Ω. What terminal velocity does '
                                                    'the rod reach in m/s? (number only)',
                                          'correct_answer': '4'},
                                   'fr': {'prompt': 'Deux rails parallèles horizontaux sont '
                                                    'distants de 0.4 m, sans frottement, dans un '
                                                    'champ uniforme $B = 1.0$ T perpendiculaire à '
                                                    'leur plan. Une tige métallique de 0.1 kg part '
                                                    "du repos sous l'effet d'une force de traction "
                                                    'horizontale constante $F = 0.8$ N\xa0; la '
                                                    'résistance totale du circuit est 0.8 Ω. '
                                                    'Quelle vitesse limite la tige atteint-elle en '
                                                    'm/s\xa0? (nombre seulement)',
                                          'correct_answer': '4'},
                                   'it': {'prompt': 'Due binari paralleli orizzontali distano 0.4 '
                                                    "m, l'attrito è trascurabile e il campo "
                                                    'uniforme $B = 1.0$ T è perpendicolare al loro '
                                                    'piano. Una sbarra metallica di 0.1 kg parte '
                                                    'da ferma sotto una forza di trazione '
                                                    'orizzontale costante $F = 0.8$ N; la '
                                                    'resistenza totale del circuito è 0.8 Ω. Quale '
                                                    'velocità limite raggiunge la sbarra in m/s? '
                                                    '(solo il numero)',
                                          'correct_answer': '4'}}},
 'kb-p-h128-q4': {'prompt': 'Zwei waagrechte parallele Schienen haben den Abstand 0.4 m, das '
                            'homogene Magnetfeld $B = 0.5$ T steht senkrecht zur Schienenebene, '
                            'der Gesamtwiderstand des Kreises beträgt 0.5 Ω. Ein Metallstab wird '
                            'aus der Ruhe durch eine äussere Kraft um 0.5 m verschoben. Wie gross '
                            'ist die durch den Kreis geflossene Ladung in C? (nur Zahl)',
                  'correct_answer': '0.2',
                  'accepted_answers': ['0.2 C'],
                  'explanation': '$q = I\\Delta t = \\left(\\frac{E}{R}\\right)\\Delta t = '
                                 '\\frac{\\Delta \\Phi}{R} = \\frac{BLx}{R} = 0.5 \\times 0.4 '
                                 '\\times 0.5 : 0.5 = 0.2$ C, unabhängig davon, wie sich die '
                                 'Geschwindigkeit des Stabs ändert.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two horizontal parallel rails are 0.4 m '
                                                    'apart, the uniform field $B = 0.5$ T is '
                                                    'perpendicular to the plane of the rails, and '
                                                    'the total resistance of the circuit is 0.5 Ω. '
                                                    'A metal rod starts from rest and is pushed '
                                                    '0.5 m along the rails by an external force. '
                                                    'How much charge flows through the circuit, in '
                                                    'C? (number only)',
                                          'correct_answer': '0.2'},
                                   'fr': {'prompt': 'Deux rails parallèles horizontaux sont '
                                                    'distants de 0.4 m, le champ uniforme $B = '
                                                    '0.5$ T est perpendiculaire à leur plan et la '
                                                    'résistance totale du circuit est 0.5 Ω. Une '
                                                    'tige métallique part du repos et glisse de '
                                                    "0.5 m sous l'action d'une force extérieure. "
                                                    'Quelle charge traverse le circuit, en C\xa0? '
                                                    '(nombre seulement)',
                                          'correct_answer': '0.2'},
                                   'it': {'prompt': 'Due binari paralleli orizzontali distano 0.4 '
                                                    'm, il campo uniforme $B = 0.5$ T è '
                                                    'perpendicolare al loro piano e la resistenza '
                                                    'totale del circuito è 0.5 Ω. Una sbarra '
                                                    'metallica parte da ferma e scorre di 0.5 m '
                                                    'spinta da una forza esterna. Quanta carica '
                                                    'attraversa il circuito, in C? (solo il '
                                                    'numero)',
                                          'correct_answer': '0.2'}}},
 'kb-m-232-q3': {'prompt': 'Bestimme den Scheitelpunkt der Parabel $y=-2x^{2}+8x-3$. Gib $x$- und '
                           '$y$-Koordinate in dieser Reihenfolge an, getrennt durch ein Semikolon '
                           '(z. B. 1; 4).',
                 'correct_answer': '2; 5',
                 'accepted_answers': ['2;5',
                                      '(2; 5)',
                                      '(2;5)',
                                      '(2|5)',
                                      '(2 | 5)',
                                      'S(2|5)',
                                      'S(2; 5)',
                                      'x=2; y=5',
                                      'x=2;y=5',
                                      '(2, 5)'],
                 'explanation': 'Quadratische Ergänzung: '
                                '$y=-2(x^{2}-4x)-3=-2(x-2)^{2}+8-3=-2(x-2)^{2}+5$, Scheitelpunkt '
                                '(2,5).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Find the vertex of the parabola '
                                                   '$y=-2x^{2}+8x-3$. Give the $x$- and '
                                                   '$y$-coordinates in this order, separated by a '
                                                   'semicolon (e.g. 1; 4).',
                                         'correct_answer': '2; 5',
                                         'accepted_answers': ['2;5',
                                                              '(2; 5)',
                                                              '(2;5)',
                                                              '(2|5)',
                                                              '(2 | 5)',
                                                              'S(2|5)',
                                                              'S(2; 5)',
                                                              'x=2; y=5',
                                                              'x=2;y=5',
                                                              '(2, 5)']},
                                  'fr': {'prompt': 'Trouve le sommet de la parabole '
                                                   "$y=-2x^{2}+8x-3$. Donne l'abscisse puis "
                                                   "l'ordonnée, séparées par un point-virgule (p. "
                                                   'ex. 1\xa0; 4).',
                                         'correct_answer': '2; 5',
                                         'accepted_answers': ['2;5',
                                                              '(2; 5)',
                                                              '(2;5)',
                                                              '(2|5)',
                                                              '(2 | 5)',
                                                              'S(2|5)',
                                                              'S(2; 5)',
                                                              'x=2; y=5',
                                                              'x=2;y=5',
                                                              '(2, 5)']},
                                  'it': {'prompt': 'Trova il vertice della parabola '
                                                   "$y=-2x^{2}+8x-3$. Indica l'ascissa e poi "
                                                   "l'ordinata, separate da un punto e virgola (ad "
                                                   'es. 1; 4).',
                                         'correct_answer': '2; 5',
                                         'accepted_answers': ['2;5',
                                                              '(2; 5)',
                                                              '(2;5)',
                                                              '(2|5)',
                                                              '(2 | 5)',
                                                              'S(2|5)',
                                                              'S(2; 5)',
                                                              'x=2; y=5',
                                                              'x=2;y=5',
                                                              '(2, 5)']}}},
 'kb-m-231-q2': {'prompt': 'Bestimme den Scheitelpunkt der Parabel $y=2(x+3)^{2}-5$. Gib $x$- und '
                           '$y$-Koordinate in dieser Reihenfolge an, durch ein Semikolon getrennt.',
                 'correct_answer': '-3; -5',
                 'accepted_answers': ['-3;-5',
                                      '-3 ; -5',
                                      '-3 ;-5',
                                      '-3, -5',
                                      '(-3, -5)',
                                      '(-3; -5)',
                                      '(-3;-5)',
                                      '(-3|-5)',
                                      'S(-3|-5)',
                                      'S(-3; -5)',
                                      'x=-3; y=-5'],
                 'explanation': '$y=2(x+3)^{2}-5$ lässt sich als $y=2(x-(-3))^{2}+(-5)$ schreiben, '
                                'also $h=-3$ und $k=-5$; der Scheitelpunkt ist $(-3; -5)$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Find the vertex of the parabola '
                                                   '$y=2(x+3)^{2}-5$. Give the $x$- and '
                                                   '$y$-coordinates in this order, separated by a '
                                                   'semicolon.',
                                         'correct_answer': '-3; -5'},
                                  'fr': {'prompt': 'Trouve le sommet de la parabole '
                                                   "$y=2(x+3)^{2}-5$. Donne l'abscisse puis "
                                                   "l'ordonnée, séparées par un point-virgule.",
                                         'correct_answer': '-3; -5'},
                                  'it': {'prompt': 'Trova il vertice della parabola '
                                                   "$y=2(x+3)^{2}-5$. Indica l'ascissa e poi "
                                                   "l'ordinata, separate da un punto e virgola.",
                                         'correct_answer': '-3; -5'}}},
 'kb-m-h254-q3': {'prompt': 'Ein Versuch mit der Erfolgswahrscheinlichkeit $\\frac{1}{2}$ wird '
                            '4-mal unabhängig wiederholt. Wie gross ist die Wahrscheinlichkeit, '
                            'dass alle 4 Versuche gelingen?',
                  'correct_answer': '1/16',
                  'accepted_answers': ['0.0625', '6.25%', '6.25 %'],
                  'explanation': 'Die Versuche sind unabhängig, also werden die '
                                 'Wahrscheinlichkeiten multipliziert: '
                                 '$\\left(\\frac{1}{2}\\right)^{4} = \\frac{1}{16}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A trial with probability of success '
                                                    '$\\frac{1}{2}$ is repeated independently 4 '
                                                    'times. What is the probability that all 4 '
                                                    'trials succeed?',
                                          'correct_answer': '1/16'},
                                   'fr': {'prompt': 'Une épreuve de probabilité de succès '
                                                    '$\\frac{1}{2}$ est répétée 4 fois de façon '
                                                    'indépendante. Quelle est la probabilité que '
                                                    'les 4 épreuves soient des succès\xa0?',
                                          'correct_answer': '1/16'},
                                   'it': {'prompt': 'Una prova con probabilità di successo '
                                                    '$\\frac{1}{2}$ viene ripetuta 4 volte in modo '
                                                    'indipendente. Qual è la probabilità che tutte '
                                                    'e 4 le prove abbiano successo?',
                                          'correct_answer': '1/16'}}},
 'kb-m-h257-q2': {'prompt': 'Unter 10 Produkten sind 4 defekt. Du ziehst 3 Stück ohne Zurücklegen. '
                            'Wie gross ist die Wahrscheinlichkeit, dass alle 3 defekt sind? Gib '
                            'das Ergebnis als Bruch an.',
                  'correct_answer': '1/30',
                  'accepted_answers': ['4/120',
                                       '24/720',
                                       '12/360',
                                       '8/240',
                                       '6/180',
                                       '3/90',
                                       '2/60'],
                  'explanation': '$\\frac{C(4,3)\\cdot '
                                 'C(6,0)}{C(10,3)}=\\frac{4}{120}=\\frac{1}{30}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Among 10 products, 4 are defective. You draw '
                                                    '3 without replacement. What is the '
                                                    'probability that all 3 are defective? Give '
                                                    'your answer as a fraction.',
                                          'correct_answer': '1/30',
                                          'accepted_answers': ['24/720',
                                                               '12/360',
                                                               '8/240',
                                                               '6/180',
                                                               '4/120',
                                                               '3/90',
                                                               '2/60']},
                                   'fr': {'prompt': 'Parmi 10 produits, 4 sont défectueux. Tu en '
                                                    'tires 3 sans remise. Quelle est la '
                                                    'probabilité que les 3 soient défectueux\xa0? '
                                                    'Donne le résultat sous forme de fraction.',
                                          'correct_answer': '1/30',
                                          'accepted_answers': ['24/720',
                                                               '12/360',
                                                               '8/240',
                                                               '6/180',
                                                               '4/120',
                                                               '3/90',
                                                               '2/60']},
                                   'it': {'prompt': 'Tra 10 prodotti, 4 sono difettosi. Ne estrai '
                                                    '3 senza reinserimento. Qual è la probabilità '
                                                    'che tutti e 3 siano difettosi? Scrivi il '
                                                    'risultato come frazione.',
                                          'correct_answer': '1/30',
                                          'accepted_answers': ['24/720',
                                                               '12/360',
                                                               '8/240',
                                                               '6/180',
                                                               '4/120',
                                                               '3/90',
                                                               '2/60']}}},
 'kb-m-019-q4': {'prompt': 'Schreibe $(-3)\\times(-3)\\times(-3)\\times(-3)$ als Potenz $a^{n}$. '
                           'Wie gross ist der Exponent $n$?',
                 'correct_answer': '4',
                 'accepted_answers': ['n=4'],
                 'explanation': '4 Faktoren $(-3)$ ergeben $(-3)^{4}$, der Exponent ist 4.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write $(-3)\\times(-3)\\times(-3)\\times(-3)$ '
                                                   'as a power $a^{n}$. What is the exponent $n$?',
                                         'correct_answer': '4'},
                                  'fr': {'prompt': 'Écris $(-3)\\times(-3)\\times(-3)\\times(-3)$ '
                                                   'sous forme de puissance $a^{n}$. Quel est '
                                                   "l'exposant $n$\xa0?",
                                         'correct_answer': '4'},
                                  'it': {'prompt': 'Scrivi $(-3)\\times(-3)\\times(-3)\\times(-3)$ '
                                                   "come potenza $a^{n}$. Qual è l'esponente $n$?",
                                         'correct_answer': '4'}}},
 'kb-m-022-q5': {'prompt': 'Schreibe $-720\\,000\\,000$ in der Form $a\\times 10^{n}$ '
                           '$(1\\le|a|<10)$ und berechne $a+n$.',
                 'correct_answer': '0.8',
                 'accepted_answers': ['4/5', '8/10'],
                 'explanation': '$-720\\,000\\,000=-7.2\\times 10^{8}$, also $a=-7.2$, $n=8$ und '
                                '$a+n=0.8$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write $-720\\,000\\,000$ in the form $a\\times '
                                                   '10^{n}$ $(1\\le|a|<10)$ and find the value of '
                                                   '$a+n$.',
                                         'correct_answer': '0.8',
                                         'accepted_answers': ['8/10']},
                                  'fr': {'prompt': 'Écris $-720\\,000\\,000$ sous la forme '
                                                   '$a\\times 10^{n}$ $(1\\le|a|<10)$ et calcule '
                                                   '$a+n$.',
                                         'correct_answer': '0.8',
                                         'accepted_answers': ['8/10']},
                                  'it': {'prompt': 'Scrivi $-720\\,000\\,000$ nella forma '
                                                   '$a\\times 10^{n}$ $(1\\le|a|<10)$ e calcola '
                                                   '$a+n$.',
                                         'correct_answer': '0.8',
                                         'accepted_answers': ['8/10']}}},
 'kb-m-072-q5': {'prompt': '$\\triangle ABC$ wird in Richtung $BC$ um 3 cm zu $\\triangle DEF$ '
                           'verschoben ($B, C, E, F$ liegen auf derselben Geraden, $BC = 10$ cm). '
                           'Bestimme die Längen von $BF$ und $EC$. (Der Reihe nach, durch ein '
                           'Semikolon getrennt, Einheit: cm)',
                 'correct_answer': '13; 7',
                 'accepted_answers': ['13;7',
                                      '13 ; 7',
                                      '13 ;7',
                                      '13, 7',
                                      '13 cm, 7 cm',
                                      '13 cm; 7 cm',
                                      '13 7',
                                      'BF=13; EC=7'],
                 'explanation': '$BE = CF = 3$, $BF = BC + CF = 10 + 3 = 13$; $EC = BC - BE = 10 - '
                                '3 = 7$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$\\triangle ABC$ is translated 3 cm in the '
                                                   'direction of $BC$ to give $\\triangle DEF$ '
                                                   '($B, C, E, F$ lie on the same line and $BC = '
                                                   '10$ cm). Find the lengths of $BF$ and $EC$. '
                                                   '(In that order, separated by a semicolon, '
                                                   'unit: cm)',
                                         'correct_answer': '13; 7'},
                                  'fr': {'prompt': 'On translate $\\triangle ABC$ de 3 cm, de $B$ '
                                                   'vers $C$, pour obtenir $\\triangle DEF$ ($B, '
                                                   'C, E, F$ sont sur une même droite et $BC = 10$ '
                                                   'cm). Trouve les longueurs de $BF$ et $EC$. '
                                                   "(Dans l'ordre, séparées par un point-virgule, "
                                                   'unité\xa0: cm)',
                                         'correct_answer': '13; 7'},
                                  'it': {'prompt': 'Si trasla $\\triangle ABC$ di 3 cm, da $B$ '
                                                   'verso $C$, ottenendo $\\triangle DEF$ ($B, C, '
                                                   'E, F$ sono sulla stessa retta e $BC = 10$ cm). '
                                                   'Trova le lunghezze di $BF$ e $EC$. (In ordine, '
                                                   'separate da un punto e virgola, unità: cm)',
                                         'correct_answer': '13; 7'}}},
 'kb-p-h053-q4': {'prompt': 'Ein Körper ist negativ geladen, seine Ladung beträgt $4.8\\times '
                            '10^{-17}$ C. Wie viele Elektronen hat er mehr als im ungeladenen '
                            'Zustand? (Elementarladung $e = 1.6\\times 10^{-19}$ C) (nur Zahl)',
                  'correct_answer': '300',
                  'accepted_answers': ['300 Elektronen',
                                       '300 electrons',
                                       '300 électrons',
                                       '300 elettroni'],
                  'explanation': '$n = \\frac{Q}{e} = 4.8\\times 10^{-17} : 1.6\\times 10^{-19} = '
                                 '300$. Negativ geladen heisst, er hat Elektronen zu viel; ihre '
                                 'Zahl ist die Ladung geteilt durch die Elementarladung.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A body is negatively charged with $4.8\\times '
                                                    '10^{-17}$ C. How many more electrons does it '
                                                    'have than when uncharged? (elementary charge '
                                                    '$e = 1.6\\times 10^{-19}$ C) (number only)',
                                          'correct_answer': '300'},
                                   'fr': {'prompt': 'Un corps est chargé négativement avec '
                                                    "$4.8\\times 10^{-17}$ C. Combien d'électrons "
                                                    "a-t-il de plus que lorsqu'il est neutre\xa0? "
                                                    '(charge élémentaire $e = 1.6\\times 10^{-19}$ '
                                                    'C) (nombre seulement)',
                                          'correct_answer': '300'},
                                   'it': {'prompt': 'Un corpo ha una carica negativa di '
                                                    '$4.8\\times 10^{-17}$ C. Quanti elettroni ha '
                                                    'in più rispetto a quando è scarico? (carica '
                                                    'elementare $e = 1.6\\times 10^{-19}$ C) (solo '
                                                    'il numero)',
                                          'correct_answer': '300'}}},
 'kb-m-h043-q3': {'prompt': 'Berechne $\\log_{2}\\left(\\frac{1}{8}\\right)$.',
                  'correct_answer': '-3',
                  'explanation': '$2^{-3}=\\frac{1}{8}$, also ist der Logarithmus $-3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate '
                                                    '$\\log_{2}\\left(\\frac{1}{8}\\right)$.',
                                          'correct_answer': '-3'},
                                   'fr': {'prompt': 'Calcule '
                                                    '$\\log_{2}\\left(\\frac{1}{8}\\right)$.',
                                          'correct_answer': '-3'},
                                   'it': {'prompt': 'Calcola '
                                                    '$\\log_{2}\\left(\\frac{1}{8}\\right)$.',
                                          'correct_answer': '-3'}}},
 'kb-m-h039-q2': {'prompt': 'Berechne $8^{\\frac{2}{3}}$. Das Ergebnis ist eine ganze Zahl.',
                  'correct_answer': '4',
                  'explanation': '$8=2^{3}$, $(2^{3})^{\\frac{2}{3}}=2^{2}=4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $8^{\\frac{2}{3}}$. The result is '
                                                    'an integer.',
                                          'correct_answer': '4'},
                                   'fr': {'prompt': 'Calcule $8^{\\frac{2}{3}}$. Le résultat est '
                                                    'un nombre entier.',
                                          'correct_answer': '4'},
                                   'it': {'prompt': 'Calcola $8^{\\frac{2}{3}}$. Il risultato è un '
                                                    'numero intero.',
                                          'correct_answer': '4'}}},
 'zap-bru-anteilwert-07': {'prompt': 'Eine Buchhandlung verkauft im Ausverkauf jedes Buch um einen '
                                     'Drittel günstiger. Ein Atlas kostete vorher 48 Fr. Wie viel '
                                     'kostet er im Ausverkauf? Gib den Preis in Franken an.',
                           'correct_answer': '32',
                           'accepted_answers': ['32 Fr.',
                                                '32 Franken',
                                                '32 CHF',
                                                'CHF 32',
                                                'Fr. 32'],
                           'explanation': 'Ein Drittel von $48$ Fr. ist $48:3=16$ Fr.\n'
                                          'Im Ausverkauf kostet der Atlas $48-16=32$ Fr.',
                           'subject_id': 'math',
                           'translations': {'en': {'prompt': 'In a sale, a bookshop sells every '
                                                             'book for a third less. An atlas used '
                                                             'to cost 48 CHF. How much does it '
                                                             'cost in the sale? Give the price in '
                                                             'francs.',
                                                   'correct_answer': '32',
                                                   'accepted_answers': ['32 francs']},
                                            'fr': {'prompt': 'Pendant les soldes, une librairie '
                                                             'vend chaque livre un tiers moins '
                                                             'cher. Un atlas coûtait 48 fr. avant '
                                                             'les soldes. Combien coûte-t-il '
                                                             'pendant les soldes\xa0? Donne le '
                                                             'prix en francs.',
                                                   'correct_answer': '32',
                                                   'accepted_answers': ['32 francs']},
                                            'it': {'prompt': 'Durante i saldi una libreria vende '
                                                             'ogni libro a un terzo in meno. Un '
                                                             'atlante prima costava 48 fr. Quanto '
                                                             'costa durante i saldi? Indica il '
                                                             'prezzo in franchi.',
                                                   'correct_answer': '32',
                                                   'accepted_answers': ['32 franchi']}}},
 'kb-zap-stoa-zap1-d0821-1d-v1': {'prompt': 'Berechne $\\frac{3}{14}$ von 126.',
                                  'correct_answer': '27',
                                  'accepted_answers': ['378/14', '189/7', '54/2'],
                                  'explanation': '$126 : 14 = 9$\n$9 \\cdot 3 = 27$',
                                  'subject_id': 'mathematics',
                                  'translations': {'en': {'prompt': 'Calculate $\\frac{3}{14}$ of '
                                                                    '126.',
                                                          'correct_answer': '27'},
                                                   'fr': {'prompt': 'Calcule $\\frac{3}{14}$ de '
                                                                    '126.',
                                                          'correct_answer': '27'},
                                                   'it': {'prompt': 'Calcola $\\frac{3}{14}$ di '
                                                                    '126.',
                                                          'correct_answer': '27'}}},
 'prozentrechnung-l1-c2': {'prompt': '36 von 90 Schüler:innen fahren mit dem Bus. Wie viel Prozent '
                                     'ist das?',
                           'correct_answer': '40',
                           'accepted_answers': ['40%', '40 Prozent'],
                           'explanation': '36/90 × 100 = 40%.',
                           'subject_id': 'mathematics',
                           'translations': {'en': {'prompt': '36 out of 90 students take the bus. '
                                                             'What percentage is that?',
                                                   'correct_answer': '40',
                                                   'accepted_answers': ['40 percent',
                                                                        '40 per cent']},
                                            'fr': {'prompt': '36 élèves sur 90 prennent le bus. '
                                                             'Quel pourcentage cela '
                                                             'représente-t-il ?',
                                                   'correct_answer': '40',
                                                   'accepted_answers': ['40 %', '40 pour cent']},
                                            'it': {'prompt': '36 allievi su 90 prendono il bus. A '
                                                             'quale percentuale corrisponde?',
                                                   'correct_answer': '40',
                                                   'accepted_answers': ['40 %', '40 per cento']}}},
 'kb-m-h255-q1': {'prompt': '$X$ ist nach $B\\left(4,\\frac{1}{2}\\right)$ verteilt. Wie gross ist '
                            '$P(X=2)$?',
                  'correct_answer': '3/8',
                  'accepted_answers': ['0.375', '6/16', '37.5%', '37.5 %'],
                  'explanation': '$C(4,2)\\times\\left(\\frac{1}{2}\\right)^{4}=\\frac{6}{16}=\\frac{3}{8}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$X$ follows $B\\left(4,\\frac{1}{2}\\right)$. '
                                                    'What is $P(X=2)$?',
                                          'correct_answer': '3/8'},
                                   'fr': {'prompt': '$X$ suit la loi $B\\left(4 ; '
                                                    '\\frac{1}{2}\\right)$. Que vaut $P(X=2)$\xa0?',
                                          'correct_answer': '3/8'},
                                   'it': {'prompt': '$X$ segue $B\\left(4; \\frac{1}{2}\\right)$. '
                                                    'Quanto vale $P(X=2)$?',
                                          'correct_answer': '3/8'}}},
 'kb-m-054-q5': {'prompt': 'Die Punkte $A$ und $B$ sind 7 cm voneinander entfernt, $C$ ist ein '
                           'beliebiger Punkt der Ebene. Wie gross ist $AC+BC$ mindestens? (in cm)',
                 'correct_answer': '7',
                 'accepted_answers': ['7 cm'],
                 'explanation': 'Weil die Strecke die kürzeste Verbindung zweier Punkte ist, gilt '
                                '$AC+BC\\ge AB=7$ cm; Gleichheit gilt, wenn $C$ auf der Strecke '
                                '$AB$ liegt. Der kleinste Wert ist also 7.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The points $A$ and $B$ are 7 cm apart, and $C$ '
                                                   'is any point in the plane. What is the '
                                                   'smallest possible value of $AC+BC$? (in cm)',
                                         'correct_answer': '7'},
                                  'fr': {'prompt': "Les points $A$ et $B$ sont à 7 cm l'un de "
                                                   "l'autre et $C$ est un point quelconque du "
                                                   'plan. Quelle est la plus petite valeur '
                                                   'possible de $AC+BC$\xa0? (en cm)',
                                         'correct_answer': '7'},
                                  'it': {'prompt': 'I punti $A$ e $B$ distano 7 cm e $C$ è un '
                                                   'punto qualsiasi del piano. Qual è il valore '
                                                   'minimo di $AC+BC$? (in cm)',
                                         'correct_answer': '7'}}},
 'kb-m-236-q4': {'prompt': 'Ein Artikel kostet im Einkauf 30 Fr. pro Stück. Bei einem '
                           'Verkaufspreis von $x$ Fr. $(30\\le x\\le 50)$ werden täglich $160-2x$ '
                           'Stück verkauft. Berechne den grössten Tagesgewinn. (Einheit: Fr.)',
                 'correct_answer': '1200',
                 'accepted_answers': ['1200 Fr', '1200 CHF', '1200 Franken', 'Fr. 1200'],
                 'explanation': '$w=(x-30)(160-2x)=-2(x-55)^{2}+1250$; der Scheitel $x=55$ liegt '
                                'nicht in $30\\le x\\le 50$. In diesem Bereich wächst $w$ mit $x$, '
                                'also ist $w$ bei $x=50$ am grössten: $w=20\\times 60=1200$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'An article costs 30 francs per piece to buy. '
                                                   'At a selling price of $x$ francs $(30\\le '
                                                   'x\\le 50)$, $160-2x$ pieces are sold per day. '
                                                   'Find the maximum daily profit. (Unit: francs)',
                                         'correct_answer': '1200',
                                         'accepted_answers': ['1200 francs']},
                                  'fr': {'prompt': "Un article coûte 30 francs pièce à l'achat. Au "
                                                   'prix de vente de $x$ francs $(30\\le x\\le '
                                                   '50)$, on en vend $160-2x$ par jour. Calcule le '
                                                   'bénéfice journalier maximal. (Unité\xa0: '
                                                   'francs)',
                                         'correct_answer': '1200',
                                         'accepted_answers': ['1200 francs']},
                                  'it': {'prompt': 'Un articolo costa 30 franchi al pezzo '
                                                   "all'acquisto. Con un prezzo di vendita di $x$ "
                                                   'franchi $(30\\le x\\le 50)$ se ne vendono '
                                                   '$160-2x$ al giorno. Calcola il profitto '
                                                   'giornaliero massimo. (Unità: franchi)',
                                         'correct_answer': '1200',
                                         'accepted_answers': ['1200 franchi']}}},
 'kb-m-p129-q4': {'prompt': 'Nina hat in drei Tests 80, 90 und 100 Punkte erreicht. Wie viele '
                            'Punkte hat sie im Durchschnitt erreicht?',
                  'correct_answer': '90',
                  'accepted_answers': ['90 Punkte'],
                  'explanation': 'Summe: $80 + 90 + 100 = 270$ Punkte. Durch die Anzahl Tests '
                                 'teilen: $270 : 3 = 90$ Punkte.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Nina scored 80, 90 and 100 points in three '
                                                    'tests. What is her average score?',
                                          'correct_answer': '90',
                                          'accepted_answers': ['90 points']},
                                   'fr': {'prompt': 'Nina a obtenu 80, 90 et 100 points à trois '
                                                    'tests. Quelle est sa moyenne de points\xa0?',
                                          'correct_answer': '90',
                                          'accepted_answers': ['90 points']},
                                   'it': {'prompt': 'Nina ha ottenuto 80, 90 e 100 punti in tre '
                                                    'verifiche. Qual è la sua media di punti?',
                                          'correct_answer': '90',
                                          'accepted_answers': ['90 punti']}}},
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
                                          'correct_answer': '8:02',
                                          'accepted_answers': ['8.02',
                                                               '8:02 am',
                                                               '8.02 am',
                                                               '8:02 a.m.',
                                                               '8.02 a.m.']},
                                   'fr': {'prompt': 'Lea quitte la maison à 7 h 50. Le trajet '
                                                    "jusqu'à la gare dure 10 minutes, puis acheter "
                                                    'le billet prend encore 2 minutes. À quelle '
                                                    'heure a-t-elle son billet\xa0?',
                                          'correct_answer': '8 h 02',
                                          'accepted_answers': ['8h02',
                                                               '8:02',
                                                               '8.02',
                                                               '8 heures 02',
                                                               '8.02 h']},
                                   'it': {'prompt': 'Lea esce di casa alle 7.50. Il tragitto fino '
                                                    'alla stazione dura 10 minuti, poi comprare il '
                                                    'biglietto richiede ancora 2 minuti. A che ora '
                                                    'ha il biglietto?',
                                          'correct_answer': '8.02',
                                          'accepted_answers': ['8:02',
                                                               'ore 8.02',
                                                               'ore 8:02',
                                                               'le 8.02',
                                                               'le 8:02',
                                                               'alle 8.02',
                                                               'alle 8:02']}}},
 'kb-m-p049-q4': {'prompt': 'Vom Schultor gehst du 40 m nach Norden und dann 10 m nach Süden. Wie '
                            'viele Meter nördlich vom Schultor bist du jetzt?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 m', '30 Meter'],
                  'explanation': 'Nach Süden gehen heisst zurückgehen: $40\\,\\text{m} - '
                                 '10\\,\\text{m} = 30$ m.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From the school gate you walk 40 m north and '
                                                    'then 10 m south. How many metres north of the '
                                                    'school gate are you now?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 metres']},
                                   'fr': {'prompt': "Depuis le portail de l'école, tu marches 40 m "
                                                    'vers le nord, puis 10 m vers le sud. À '
                                                    'combien de mètres au nord du portail es-tu '
                                                    'maintenant\xa0?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 mètres']},
                                   'it': {'prompt': 'Dal cancello della scuola cammini 40 m verso '
                                                    'nord e poi 10 m verso sud. A quanti metri a '
                                                    'nord del cancello sei adesso?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 metri']}}},
 'kb-m-201-q1': {'prompt': 'Für welche Werte von $m$ ist der Graph von $y=(m-1)x+2$ nicht parallel '
                           'zur $x$-Achse? Gib die Bedingung für $m$ an.',
                 'correct_answer': 'm≠1',
                 'accepted_answers': ['m ≠ 1',
                                      'm≠ 1',
                                      'm ≠1',
                                      'm!=1',
                                      'm != 1',
                                      'm<>1',
                                      'm ungleich 1',
                                      'm nicht gleich 1'],
                 'explanation': 'Die Steigung $m-1$ darf nicht 0 sein, sonst ist der Graph die '
                                'Parallele $y=2$ zur $x$-Achse: $m-1\\neq 0$, also $m\\neq 1$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'For which values of $m$ is the graph of '
                                                   '$y=(m-1)x+2$ not parallel to the $x$-axis? '
                                                   'Give the condition on $m$.',
                                         'correct_answer': 'm≠1',
                                         'accepted_answers': ['m ≠ 1', 'm not equal to 1']},
                                  'fr': {'prompt': 'Pour quelles valeurs de $m$ la droite '
                                                   "représentant $y=(m-1)x+2$ n'est-elle pas "
                                                   "parallèle à l'axe des $x$\xa0? Donne la "
                                                   'condition sur $m$.',
                                         'correct_answer': 'm≠1',
                                         'accepted_answers': ['m ≠ 1', 'm différent de 1']},
                                  'it': {'prompt': 'Per quali valori di $m$ il grafico di '
                                                   "$y=(m-1)x+2$ non è parallelo all'asse $x$? "
                                                   'Indica la condizione su $m$.',
                                         'correct_answer': 'm≠1',
                                         'accepted_answers': ['m ≠ 1', 'm diverso da 1']}}},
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
                             'translations': {'en': {'prompt': 'Walking at his normal pace, Luca '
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
                                                     'correct_answer': '8.4',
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
                                                     'correct_answer': '8.4',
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
                                                     'correct_answer': '8.4',
                                                     'accepted_answers': ['8.4 km/h',
                                                                          '8.4 kmh',
                                                                          '8 2/5 km/h',
                                                                          '8 2/5 kmh',
                                                                          '42/5',
                                                                          '8 2/5',
                                                                          '42/5 km/h']}}},
 'zap-stoa-zap1-2019-2b-v1': {'prompt': 'Auf einem Lama-Trekking-Hof im Emmental leben 24 Lamas. '
                                        'Ein Lama frisst durchschnittlich 3 kg Heu pro Tag und '
                                        'trinkt durchschnittlich 12 Liter Wasser pro Tag. Ein Lama '
                                        'wiegt durchschnittlich 142 kg. Das Gepäck, das ein Lama '
                                        'trägt, darf höchstens $\\frac{1}{4}$ seines '
                                        'Körpergewichts wiegen. Ein Wassertrog fasst 80 Liter.\n'
                                        '\n'
                                        'Wie viele Kilogramm Gepäck darf ein Lama mit '
                                        'durchschnittlichem Gewicht höchstens tragen?',
                              'correct_answer': '35.5',
                              'accepted_answers': ['35.5 kg',
                                                   '35 1/2',
                                                   '35 1/2 kg',
                                                   '71/2',
                                                   '71/2 kg',
                                                   '142/4'],
                              'explanation': '$\\frac{1}{4}$ von 142 kg: $142 : 4 = 35.5$ kg.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'A llama trekking farm in the '
                                                                'Emmental keeps 24 llamas. On '
                                                                'average, a llama eats 3 kg of hay '
                                                                'a day and drinks 12 litres of '
                                                                'water a day. A llama weighs 142 '
                                                                'kg on average. The load a llama '
                                                                'carries may weigh at most '
                                                                '$\\frac{1}{4}$ of its body '
                                                                'weight. A water trough holds 80 '
                                                                'litres.\n'
                                                                '\n'
                                                                'At most how many kilograms of '
                                                                'load may a llama of average '
                                                                'weight carry?',
                                                      'correct_answer': '35.5',
                                                      'accepted_answers': ['35.5 kg',
                                                                           '35 1/2',
                                                                           '35 1/2 kg',
                                                                           '71/2',
                                                                           '71/2 kg']},
                                               'fr': {'prompt': 'Une ferme de randonnée avec des '
                                                                "lamas dans l'Emmental compte 24 "
                                                                'lamas. Un lama mange en moyenne 3 '
                                                                'kg de foin par jour et boit en '
                                                                "moyenne 12 litres d'eau par jour. "
                                                                'Un lama pèse en moyenne 142 kg. '
                                                                "La charge qu'un lama porte peut "
                                                                'peser au plus $\\frac{1}{4}$ de '
                                                                'son poids. Un abreuvoir contient '
                                                                '80 litres.\n'
                                                                '\n'
                                                                'Combien de kilogrammes de charge '
                                                                'un lama de poids moyen peut-il '
                                                                'porter au plus\xa0?',
                                                      'correct_answer': '35.5',
                                                      'accepted_answers': ['35.5 kg',
                                                                           '35 1/2',
                                                                           '35 1/2 kg',
                                                                           '71/2',
                                                                           '71/2 kg']},
                                               'it': {'prompt': 'In una fattoria di trekking con i '
                                                                "lama nell'Emmental vivono 24 "
                                                                'lama. In media un lama mangia 3 '
                                                                'kg di fieno al giorno e beve 12 '
                                                                "litri d'acqua al giorno. In media "
                                                                'un lama pesa 142 kg. Il carico '
                                                                'che un lama porta può pesare al '
                                                                'massimo $\\frac{1}{4}$ del suo '
                                                                'peso corporeo. Un abbeveratoio '
                                                                'contiene 80 litri.\n'
                                                                '\n'
                                                                'Quanti chilogrammi di carico può '
                                                                'portare al massimo un lama di '
                                                                'peso medio?',
                                                      'correct_answer': '35.5',
                                                      'accepted_answers': ['35.5 kg',
                                                                           '35 1/2',
                                                                           '35 1/2 kg',
                                                                           '71/2',
                                                                           '71/2 kg']}}},
 'zap-stoa-zap1-2023-2c-v1': {'prompt': 'Schnellste Verbindungen ab Basel. Nach Mailand: Luftlinie '
                                        '255 km; Flugzeug 270 km in 1 h; Zug 345 km in 4 h 10 min; '
                                        'Auto 360 km in 4 h 30 min. Nach Rom: Luftlinie 690 km; '
                                        'Flugzeug 720 km in 1 h 30 min; Zug 978 km in 9 h 40 min; '
                                        'Auto 1000 km in 13 h 5 min.\n'
                                        '\n'
                                        'Wie viele Minuten könnte ein Auto auf der Fahrt von Basel '
                                        'nach Rom einsparen, wenn es im Durchschnitt gleich '
                                        'schnell fahren könnte wie ein Auto auf der Fahrt von '
                                        'Basel nach Mailand?',
                              'correct_answer': '35',
                              'accepted_answers': ['35 min', '35 Minuten'],
                              'explanation': 'Basel – Mailand: 360 km in 270 min, also 4 km in 3 '
                                             'min (80 km/h).\n'
                                             '1000 km brauchen dann $1000 : 4 \\cdot 3 = 750$ '
                                             'min.\n'
                                             'Tatsächlich: 13 h 5 min = 785 min. Ersparnis: $785 - '
                                             '750 = 35$ min.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'Fastest connections from Basel. '
                                                                'To Milan: straight-line distance '
                                                                '255 km; plane 270 km in 1 h; '
                                                                'train 345 km in 4 h 10 min; car '
                                                                '360 km in 4 h 30 min. To Rome: '
                                                                'straight-line distance 690 km; '
                                                                'plane 720 km in 1 h 30 min; train '
                                                                '978 km in 9 h 40 min; car 1000 km '
                                                                'in 13 h 5 min.\n'
                                                                '\n'
                                                                'How many minutes could a car save '
                                                                'on the journey from Basel to Rome '
                                                                'if it could drive at the same '
                                                                'average speed as a car on the '
                                                                'journey from Basel to Milan?',
                                                      'correct_answer': '35',
                                                      'accepted_answers': ['35 min', '35 minutes']},
                                               'fr': {'prompt': 'Liaisons les plus rapides au '
                                                                'départ de Bâle. Vers Milan\xa0: '
                                                                "distance à vol d'oiseau 255 km\xa0"
                                                                '; avion 270 km en 1 h\xa0; train '
                                                                '345 km en 4 h 10 min\xa0; voiture '
                                                                '360 km en 4 h 30 min. Vers '
                                                                "Rome\xa0: distance à vol d'oiseau "
                                                                '690 km\xa0; avion 720 km en 1 h '
                                                                '30 min\xa0; train 978 km en 9 h '
                                                                '40 min\xa0; voiture 1000 km en 13 '
                                                                'h 5 min.\n'
                                                                '\n'
                                                                'Combien de minutes une voiture '
                                                                'pourrait-elle gagner sur le '
                                                                'trajet de Bâle à Rome si elle '
                                                                'pouvait rouler en moyenne aussi '
                                                                "vite qu'une voiture sur le trajet "
                                                                'de Bâle à Milan\xa0?',
                                                      'correct_answer': '35',
                                                      'accepted_answers': ['35 min', '35 minutes']},
                                               'it': {'prompt': 'Collegamenti più rapidi da '
                                                                'Basilea. Per Milano: distanza in '
                                                                "linea d'aria 255 km; aereo 270 km "
                                                                'in 1 h; treno 345 km in 4 h 10 '
                                                                'min; auto 360 km in 4 h 30 min. '
                                                                'Per Roma: distanza in linea '
                                                                "d'aria 690 km; aereo 720 km in 1 "
                                                                'h 30 min; treno 978 km in 9 h 40 '
                                                                'min; auto 1000 km in 13 h 5 min.\n'
                                                                '\n'
                                                                'Quanti minuti potrebbe '
                                                                "risparmiare un'auto sul tragitto "
                                                                'da Basilea a Roma se potesse '
                                                                'viaggiare in media alla stessa '
                                                                "velocità di un'auto sul tragitto "
                                                                'da Basilea a Milano?',
                                                      'correct_answer': '35',
                                                      'accepted_answers': ['35 min',
                                                                           '35 minuti']}}},
 'kb-m-h205-q2': {'prompt': 'Explizite Formel $a_{n}=4n-1$. Wie gross ist das erste Glied?',
                  'correct_answer': '3',
                  'accepted_answers': ['a_1=3'],
                  'explanation': 'Für $n=1$ erhält man 3.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'General term $a_{n}=4n-1$. What is the first '
                                                    'term?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': 'Terme général $a_{n}=4n-1$. Que vaut le '
                                                    'premier terme\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': 'Termine generale $a_{n}=4n-1$. Quanto vale il '
                                                    'primo termine?',
                                          'correct_answer': '3'}}},
 'kb-m-p205-q3': {'prompt': 'Letztes Jahr kamen 40 Personen ins Lager, dieses Jahr sind es 50. Um '
                            'wie viel Prozent hat die Zahl der Personen zugenommen?',
                  'correct_answer': '25',
                  'accepted_answers': ['25%', '25 %', '25 Prozent'],
                  'explanation': 'Die Zunahme beträgt $50 - 40 = 10$ Personen. Bezogen auf den '
                                 'alten Wert 40: $\\frac{10}{40} = \\frac{1}{4} = 25\\%$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Last year 40 people came to the camp, this '
                                                    'year there are 50. By what percentage has the '
                                                    'number of people increased?',
                                          'correct_answer': '25',
                                          'accepted_answers': ['25%',
                                                               '25 %',
                                                               '25 percent',
                                                               '25 per cent']},
                                   'fr': {'prompt': "L'an dernier, 40 personnes sont venues au "
                                                    'camp, cette année elles sont 50. De quel '
                                                    'pourcentage le nombre de personnes a-t-il '
                                                    'augmenté\xa0?',
                                          'correct_answer': '25',
                                          'accepted_answers': ['25%', '25 %', '25 pour cent']},
                                   'it': {'prompt': "L'anno scorso al campo sono venute 40 "
                                                    "persone, quest'anno sono 50. Di quale "
                                                    'percentuale è aumentato il numero di persone?',
                                          'correct_answer': '25',
                                          'accepted_answers': ['25%',
                                                               '25 %',
                                                               '25 per cento',
                                                               '25 percento']}}},
 'kb-m-211-q2': {'prompt': '4 Schülerinnen und Schüler sind 150, 152, 158 und 160 cm gross. Wie '
                           'gross sind sie im Durchschnitt (in cm)?',
                 'correct_answer': '155',
                 'accepted_answers': ['155 cm'],
                 'explanation': 'Summe 620, Mittelwert$=620:4=155$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '4 students are 150, 152, 158 and 160 cm tall. '
                                                   'What is their mean height in cm?',
                                         'correct_answer': '155'},
                                  'fr': {'prompt': '4 élèves mesurent 150, 152, 158 et 160 cm. '
                                                   'Quelle est leur taille moyenne en cm\xa0?',
                                         'correct_answer': '155'},
                                  'it': {'prompt': '4 allievi sono alti 150, 152, 158 e 160 cm. '
                                                   'Qual è la loro altezza media in cm?',
                                         'correct_answer': '155'}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), 'F_2=5'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), 'F2=5'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), 'F_2=5 N'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), "v_1'=-2"),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_1=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), "v'_1=-2"),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), "v'1=-2"),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_f=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), "v'=-2"),
    ('kb-p-h063-q4', ('de', 'en', 'fr', 'it'), 'ΔQ=20'),
    ('kb-p-h063-q4', ('de', 'en', 'fr', 'it'), 'Q=20'),
    ('kb-m-297-q4', ('de', 'en', 'fr', 'it'), 'h_5=0.1'),
    ('kb-m-297-q4', ('de', 'en', 'fr', 'it'), 'h=0.1'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'a_15=4080'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'F_15=4080'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'F15=4080'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'a15=4080'),
    ('brueche-l1-c2', ('de', 'en', 'fr', 'it'), 'a/b=2/3'),
    ('brueche-l1-c2', ('de', 'en', 'fr', 'it'), '2/3'),
    ('brueche-l3-c2', ('de', 'en', 'fr', 'it'), 'a/b=1/2'),
    ('brueche-l4-c1', ('de', 'en', 'fr', 'it'), 'a/b=1/2'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), 'a/b=2/5'),
    ('zap-bru-anteilsbruch-02', ('de', 'en', 'fr', 'it'), 'a/b=3/4'),
    ('zap-bru-anteilsbruch-03', ('de', 'en', 'fr', 'it'), 'a/b=3/8'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'Spalte 7'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'column 7'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'colonna 7'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'Spalte 7, Zeile 5'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'column 7, row 5'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'colonne 7, ligne 5'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'colonna 7, riga 5'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'Zeile 5, Spalte 7'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), '7. Spalte'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), '7a colonna'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '7. Feld'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), 'das 7. Feld'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '7th square'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '7e case'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), 'la settima casella'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '7ª casella'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), 'Feld 7'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), 'the 7th square'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), 'la 7e case'),
    ('kb-zap-stoa-zap1-2010-5-v1', ('de', 'en', 'fr', 'it'), 'AB=99'),
    ('kb-zap-stoa-zap1-2010-5-v1', ('de', 'en', 'fr', 'it'), 'AB=99 m'),
    ('kb-zap-stoa-zap1-2010-5-v1', ('de', 'en', 'fr', 'it'), 'Strecke AB = 99 m'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'AC+CB=8'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'AC+CB=5+3=8'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'AB=AC+CB=8'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'AB=8'),
    ('kb-p-h122-q1', ('de', 'en', 'fr', 'it'), 'v_f=200000'),
    ('kb-p-h122-q1', ('de', 'en', 'fr', 'it'), 'v_e=200000'),
    ('kb-p-h122-q1', ('de', 'en', 'fr', 'it'), 'v=200000'),
    ('kb-p-h122-q1', ('de', 'en', 'fr', 'it'), 'v²=4·10^10; v=2·10^5'),
    ('kb-p-h096-q1', ('de', 'en', 'fr', 'it'), 'v_f=4'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_f=10'),
    ('kb-p-h008-q4', ('de', 'en', 'fr', 'it'), 'v=10'),
    ('kb-p-h092-q4', ('de', 'en', 'fr', 'it'), 'F=1000'),
    ('kb-p-h093-q2', ('de', 'en', 'fr', 'it'), 'v_f=3'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_p=2'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_T=2'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_ges=2'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_tot=2'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_eq=2'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_p=2 Ω'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v=4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v_f=4'),
    ('kb-p-h128-q4', ('de', 'en', 'fr', 'it'), 'Q=0.2'),
    ('kb-m-232-q3', ('de', 'en', 'fr', 'it'), 'x_S=2; y_S=5'),
    ('kb-m-232-q3', ('de', 'en', 'fr', 'it'), 'x_V=2; y_V=5'),
    ('kb-m-232-q3', ('de', 'en', 'fr', 'it'), 'x=2; y=5'),
    ('kb-m-232-q3', ('de', 'en', 'fr', 'it'), 'S(2|5)'),
    ('kb-m-h254-q3', ('de', 'en', 'fr', 'it'), 'P(X=4)=1/16'),
    ('kb-m-h254-q3', ('de', 'en', 'fr', 'it'), 'P(4 Erfolge)=1/16'),
    ('kb-m-h254-q3', ('de', 'en', 'fr', 'it'), 'P(all succeed)=1/16'),
    ('kb-m-h254-q3', ('de', 'en', 'fr', 'it'), 'P(alle)=1/16'),
    ('kb-m-h257-q2', ('de', 'en', 'fr', 'it'), 'P(X=3)=1/30'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^4; n=4'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^4; 4'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '4'),
    ('kb-m-022-q5', ('de', 'en', 'fr', 'it'), '-7.2·10^8; 0.8'),
    ('kb-m-022-q5', ('de', 'en', 'fr', 'it'), '-7.2·10^8; -7.2+8=0.8'),
    ('kb-m-022-q5', ('de', 'en', 'fr', 'it'), '0.8'),
    ('kb-m-072-q5', ('de', 'en', 'fr', 'it'), 'BF=10+3=13; EC=10-3=7'),
    ('kb-m-072-q5', ('de', 'en', 'fr', 'it'), 'BF=13; EC=7'),
    ('kb-m-072-q5', ('de', 'en', 'fr', 'it'), '10+3=13; 10-3=7'),
    ('kb-p-h053-q4', ('de', 'en', 'fr', 'it'), '(4.8·10^-17)/(1.6·10^-19)=300'),
    ('kb-p-h053-q4', ('de', 'en', 'fr', 'it'), '4.8·10^-17:(1.6·10^-19)=300'),
    ('kb-p-h053-q4', ('de', 'en', 'fr', 'it'), '(4.8*10^-17)/(1.6*10^-19)=300'),
    ('kb-p-h053-q4', ('de', 'en', 'fr', 'it'), '4.8·10^-17/(1.6·10^-19)=300'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), '10 sin 30° = 5'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), '10 sin(30°)=5'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), 'F_2=10 sin 30° = 5'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), '10·sin 30° = 5'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), '2^x=1/8; x=-3'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), 'x=log_2(1/8)=-3'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), 'log_2(2^-3)=-3'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), '2^-3=1/8; x=-3'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), 'log_2(1/8)=-3'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), 'log_2(2^(-3))=-3'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '(2^3)^(2/3)=2^2=4'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '∛8=2; 2^2=4'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '(∛8)²=4'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '8^(2/3)=2^2=4'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '(∛8)^2=2^2=4'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '1/3=16; 2/3=32'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '2/3=32'),
    ('kb-zap-stoa-zap1-d0821-1d-v1', ('de', 'en', 'fr', 'it'), '1/14=9; 3/14=27'),
    ('kb-zap-stoa-zap1-d0821-1d-v1', ('de', 'en', 'fr', 'it'), '3/14=27'),
    ('prozentrechnung-l1-c2', ('de', 'en', 'fr', 'it'), '90=100%; 9=10%; 36=40%'),
    ('prozentrechnung-l1-c2', ('de', 'en', 'fr', 'it'), '10%=9; 40%=36'),
    ('prozentrechnung-l1-c2', ('de', 'en', 'fr', 'it'), '36=40%'),
    ('prozentrechnung-l1-c2', ('de', 'en', 'fr', 'it'), '100%=90; 10%=9; 40%=36'),
    ('kb-m-h255-q1', ('de', 'en', 'fr', 'it'), '4C2=6; 6/16=3/8'),
    ('kb-m-h255-q1', ('de', 'en', 'fr', 'it'), 'C(4,2)=6; 6/16=3/8'),
    ('kb-m-h255-q1', ('de', 'en', 'fr', 'it'), '4C2/16=3/8'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), '≥7'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), 'AC+BC≥7'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), 'mindestens 7'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), '>=7'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), '≥ 7 cm'),
    ('kb-m-236-q4', ('de', 'en', 'fr', 'it'), '1200 Fr. pro Tag'),
    ('kb-m-236-q4', ('de', 'en', 'fr', 'it'), 'CHF 1200 per day'),
    ('kb-m-236-q4', ('de', 'en', 'fr', 'it'), '1200 fr. par jour'),
    ('kb-m-236-q4', ('de', 'en', 'fr', 'it'), '1200 fr. al giorno'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), '90 Punkte im Durchschnitt'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), 'im Durchschnitt 90'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), 'durchschnittlich 90 Punkte'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), '90 im Durchschnitt'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), 'on average 90'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), 'en moyenne 90'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), 'in media 90'),
    ('kb-m-p129-q4', ('en',), '90 points on average'),
    ('kb-m-p129-q4', ('en',), 'on average 90 points'),
    ('kb-m-p129-q4', ('fr',), '90 points en moyenne'),
    ('kb-m-p129-q4', ('it',), '90 punti di media'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 h 02 min'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 Uhr 2 Minuten'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 heures 2 minutes'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 Uhr 02'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8h02'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 h 2 min'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 m vom Schultor'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 m vom Schultor entfernt'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 metres from the gate'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 m north of the gate'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), 'à 30 m du portail'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 m nördlich vom Schultor'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 m from the gate'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), 'a 30 m dal cancello'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm muss ungleich 1 sein'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm does not equal 1'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm doit être différent de 1'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm deve essere diverso da 1'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm-1≠0; m≠1'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm ungleich 1'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm darf nicht 1 sein'),
    ('zap-stoa-zap1-2018-5-v1', ('de', 'en', 'fr', 'it'), 'v=8.4'),
    ('zap-stoa-zap1-2018-5-v1', ('de', 'en', 'fr', 'it'), '8.4'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), '≤35.5'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'höchstens 35.5'),
    ('zap-stoa-zap1-2023-2c-v1', ('de', 'en', 'fr', 'it'), '35'),
    ('kb-m-h205-q2', ('de', 'en', 'fr', 'it'), 'a_1=3'),
    ('kb-m-p205-q3', ('de', 'en', 'fr', 'it'), '25'),
    ('kb-m-211-q2', ('de', 'en', 'fr', 'it'), 'im Durchschnitt 155'),
]

WRONG = [
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), 'F=5'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), 'F_1=5'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_2=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), "v_2'=-2"),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'u_2=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_0=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), "v'_2=-2"),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), "v'2=-2"),
    ('kb-p-h063-q4', ('de', 'en', 'fr', 'it'), 'Q_1=20'),
    ('kb-p-h063-q4', ('de', 'en', 'fr', 'it'), 'Q_2=20'),
    ('kb-m-297-q4', ('de', 'en', 'fr', 'it'), 'h_4=0.1'),
    ('kb-m-297-q4', ('de', 'en', 'fr', 'it'), 'h_2=0.1'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'a_14=4080'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'a_1=4080'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'F_14=4080'),
    ('zap-stoa-zap1-2026-7d-v1', ('de', 'en', 'fr', 'it'), 'F1=4080'),
    ('brueche-l1-c2', ('de', 'en', 'fr', 'it'), 'a=2/3'),
    ('brueche-l1-c2', ('de', 'en', 'fr', 'it'), 'b=2/3'),
    ('brueche-l1-c2', ('de', 'en', 'fr', 'it'), 'a/b=3/2'),
    ('brueche-l1-c2', ('de', 'en', 'fr', 'it'), 'b/a=2/3'),
    ('brueche-l3-c2', ('de', 'en', 'fr', 'it'), 'a=1/2'),
    ('brueche-l3-c2', ('de', 'en', 'fr', 'it'), 'b=1/2'),
    ('brueche-l4-c1', ('de', 'en', 'fr', 'it'), 'a=1/2'),
    ('brueche-l4-c1', ('de', 'en', 'fr', 'it'), 'b=1/2'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), 'a=2/5'),
    ('zap-bru-anteilsbruch-02', ('de', 'en', 'fr', 'it'), 'a=3/4'),
    ('zap-bru-anteilsbruch-03', ('de', 'en', 'fr', 'it'), 'a=3/8'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), '7 colonne'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), '7 Spalten'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), '7 columns'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), '7 colonnes'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'Spalte 7, Zeile 4'),
    ('kb-m-p136-q3', ('de', 'en', 'fr', 'it'), 'Spalte 5, Zeile 7'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '7 Felder'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '8. Feld'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '7 squares'),
    ('kb-m-p128-q3', ('de', 'en', 'fr', 'it'), '7 caselle'),
    ('kb-zap-stoa-zap1-2010-5-v1', ('de', 'en', 'fr', 'it'), 'AC=99'),
    ('kb-zap-stoa-zap1-2010-5-v1', ('de', 'en', 'fr', 'it'), 'BC=99'),
    ('kb-m-134-q3', ('de', 'en', 'fr', 'it'), 'XY=3.8'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'AC-CB=8'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'AC+CB=5+4=8'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'AC=8'),
    ('kb-m-055-q2', ('de', 'en', 'fr', 'it'), 'CB=8'),
    ('kb-p-h122-q1', ('de', 'en', 'fr', 'it'), 'v_0=200000'),
    ('kb-p-h122-q1', ('de', 'en', 'fr', 'it'), 'v²=4·10^10; v=3·10^5'),
    ('kb-p-h096-q1', ('de', 'en', 'fr', 'it'), 'v_0=4'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_0=10'),
    ('kb-p-h008-q4', ('de', 'en', 'fr', 'it'), 'v_0=10'),
    ('kb-p-h008-q4', ('de', 'en', 'fr', 'it'), 'v_f=10'),
    ('kb-p-h092-q4', ('de', 'en', 'fr', 'it'), 'v_0=1000'),
    ('kb-p-h092-q4', ('de', 'en', 'fr', 'it'), 'v_f=1000'),
    ('kb-p-h093-q2', ('de', 'en', 'fr', 'it'), 'v_0=3'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_1=2'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_s=2'),
    ('kb-p-h072-q1', ('de', 'en', 'fr', 'it'), 'R_2=2'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'R_1=4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'R_s=4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'R_p=4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'R_T=4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'R_ges=4'),
    ('kb-p-h128-q4', ('de', 'en', 'fr', 'it'), 'R_1=0.2'),
    ('kb-p-h128-q4', ('de', 'en', 'fr', 'it'), 'R_p=0.2'),
    ('kb-p-h128-q4', ('de', 'en', 'fr', 'it'), 'R_T=0.2'),
    ('kb-p-h128-q4', ('de', 'en', 'fr', 'it'), 'R_ges=0.2'),
    ('kb-m-232-q3', ('de', 'en', 'fr', 'it'), 'x_S=5; y_S=2'),
    ('kb-m-232-q3', ('de', 'en', 'fr', 'it'), 'x_S=2; y_V=6'),
    ('kb-m-h254-q3', ('de', 'en', 'fr', 'it'), 'P(X=3)=1/16'),
    ('kb-m-h254-q3', ('de', 'en', 'fr', 'it'), 'P(3 Erfolge)=1/16'),
    ('kb-m-h254-q3', ('de', 'en', 'fr', 'it'), 'P(X=4)=1/8'),
    ('kb-m-h257-q2', ('de', 'en', 'fr', 'it'), 'P(X=2)=1/30'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^5; 4'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^5; n=4'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '3^4; n=5'),
    ('kb-m-022-q5', ('de', 'en', 'fr', 'it'), '-7.2·10^7; 0.8'),
    ('kb-m-022-q5', ('de', 'en', 'fr', 'it'), '-7.2·10^7; -7.2+8=0.8'),
    ('kb-m-072-q5', ('de', 'en', 'fr', 'it'), 'BF=10+3=13; EC=10-3=8'),
    ('kb-m-072-q5', ('de', 'en', 'fr', 'it'), 'EC=10+3=13; BF=10-3=7'),
    ('kb-m-072-q5', ('de', 'en', 'fr', 'it'), 'BF=10+4=13; EC=10-3=7'),
    ('kb-p-h053-q4', ('de', 'en', 'fr', 'it'), '(4.8·10^-17)/(1.6·10^-18)=300'),
    ('kb-p-h053-q4', ('de', 'en', 'fr', 'it'), '(4.7·10^-17)/(1.6·10^-19)=300'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), '10 sin 60° = 5'),
    ('kb-p-h018-q4', ('de', 'en', 'fr', 'it'), 'F_1=10 sin 30° = 5'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), '2^x=1/8; x=-2'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), '2^x=1/4; x=-3'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), 'x=log_2(1/4)=-3'),
    ('kb-m-h043-q3', ('de', 'en', 'fr', 'it'), 'log_2(2^-2)=-3'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '(2^3)^(2/3)=2^3=4'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '∛8=3; 2^2=4'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '(∛8)²=5'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '1/3=15; 2/3=32'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '1/3=32'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '1/3=16; 2/3=33'),
    ('kb-zap-stoa-zap1-d0821-1d-v1', ('de', 'en', 'fr', 'it'), '1/14=8; 3/14=27'),
    ('kb-zap-stoa-zap1-d0821-1d-v1', ('de', 'en', 'fr', 'it'), '1/14=27'),
    ('prozentrechnung-l1-c2', ('de', 'en', 'fr', 'it'), '10%=8; 40%=36'),
    ('prozentrechnung-l1-c2', ('de', 'en', 'fr', 'it'), '90=100%; 9=10%; 36=30%'),
    ('prozentrechnung-l1-c2', ('de', 'en', 'fr', 'it'), '10%=9; 40%=35'),
    ('kb-m-h255-q1', ('de', 'en', 'fr', 'it'), '4C2=7; 6/16=3/8'),
    ('kb-m-h255-q1', ('de', 'en', 'fr', 'it'), '4C2=6; 6/16=3/9'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), '≤7'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), '>7'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), 'AC+BC≤7'),
    ('kb-m-054-q5', ('de', 'en', 'fr', 'it'), 'AC+BC>7'),
    ('kb-m-236-q4', ('de', 'en', 'fr', 'it'), '1200 Fr. pro Woche'),
    ('kb-m-236-q4', ('de', 'en', 'fr', 'it'), 'CHF 1200 per week'),
    ('kb-m-236-q4', ('de', 'en', 'fr', 'it'), '1200 fr. par mois'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), '90 Punkte insgesamt'),
    ('kb-m-p129-q4', ('de', 'en', 'fr', 'it'), '90 Kinder im Durchschnitt'),
    ('kb-m-p129-q4', ('en',), '90 children on average'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 h 20 min'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 Uhr 3 Minuten'),
    ('kb-m-p109-q4', ('de', 'en', 'fr', 'it'), '8 heures 20 minutes'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 m südlich vom Schultor'),
    ('kb-m-p049-q4', ('de', 'en', 'fr', 'it'), '30 m south of the gate'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm muss 1 sein'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm-1≠0; m≠2'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm muss ungleich 2 sein'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm does not equal 2'),
    ('kb-m-201-q1', ('de', 'en', 'fr', 'it'), 'm-2≠0; m≠1'),
    ('zap-stoa-zap1-2018-5-v1', ('de', 'en', 'fr', 'it'), 'v_e=8.4'),
    ('zap-stoa-zap1-2018-5-v1', ('de', 'en', 'fr', 'it'), 'v_f=8.4'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'durchschnittlich 35.5'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), '≥35.5'),
    ('zap-stoa-zap1-2023-2c-v1', ('de', 'en', 'fr', 'it'), '35 im Durchschnitt'),
    ('kb-m-h205-q2', ('de', 'en', 'fr', 'it'), 'a_2=3'),
    ('kb-m-p205-q3', ('de', 'en', 'fr', 'it'), 'p_1=25'),
    ('kb-m-p205-q3', ('de', 'en', 'fr', 'it'), 'p_2=25'),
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
        "AC+CB" + "+1" * 400 + "=8",
        "(2^3)" + "^(1/3)" * 200 + "=2",
        "2^999999999=8; 4",
        "999999C99999=6; 6/16=3/8",
        "1/3=16; " * 200 + "2/3=32",
        "(" * 300 + "4.8·10^-17" + ")" * 300 + "/(1.6·10^-19)=300",
        "10 sin 30° " * 200 + "= 5",
        "log_2(2^-999999999)=-3",
        "im Durchschnitt " * 200 + "90",
        "F_" + "2" * 1000 + "=5",
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

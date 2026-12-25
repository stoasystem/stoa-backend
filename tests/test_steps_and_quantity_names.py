"""`à 9 m`, the steps to a solution, the names of a voltage, a work, a mass and of a value at the
beginning, a multiple of a vector and a quartile that is none (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-h195-q2': {'prompt': 'Ein Punkt des Querschnitts einer Antenne $y^{2}=16x$ (Einheit: Meter) hat die '
                            '$x$-Koordinate 5. Wie viele Meter ist er vom Brennpunkt entfernt?',
                  'correct_answer': '9',
                  'accepted_answers': ['9 m', '9 Meter'],
                  'explanation': '$2p=16$, $p=8$, also ist die Leitgerade $x=-4$. Nach der Definition der '
                                 'Parabel ist der Abstand zum Brennpunkt gleich dem Abstand zur Leitgeraden: '
                                 '$5+4=9$ m.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A point on the cross-section of an antenna $y^{2}=16x$ '
                                                    '(unit: metres) has $x$-coordinate 5. How many metres is '
                                                    'it from the focus?'},
                                   'fr': {'prompt': "Un point de la section d'une antenne $y^{2}=16x$ "
                                                    '(unité\xa0: mètre) a pour abscisse 5. À combien de '
                                                    'mètres du foyer se trouve-t-il\xa0?'},
                                   'it': {'prompt': "Un punto della sezione di un'antenna $y^{2}=16x$ "
                                                    '(unità: metro) ha ascissa 5. A quanti metri si trova '
                                                    'dal fuoco?'}}},
 'kb-m-p082-q3': {'prompt': 'Du gehst vom Start 40 m nach Osten, dann 30 m nach Norden und dann 40 m nach '
                            'Westen. Wie viele Meter bist du jetzt vom Start entfernt?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 m', '30 Meter'],
                  'explanation': '40 m nach Osten und 40 m nach Westen heben sich auf. Übrig bleiben die 30 '
                                 'm nach Norden: Du stehst 30 m nördlich vom Start.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From the start you walk 40 m east, then 30 m north and '
                                                    'then 40 m west. How many metres from the start are you '
                                                    'now?'},
                                   'fr': {'prompt': "Depuis le départ, tu marches 40 m vers l'est, puis 30 m "
                                                    "vers le nord, puis 40 m vers l'ouest. À combien de "
                                                    'mètres du départ es-tu maintenant\xa0?'},
                                   'it': {'prompt': 'Dalla partenza cammini 40 m verso est, poi 30 m verso '
                                                    'nord e poi 40 m verso ovest. A quanti metri dalla '
                                                    'partenza sei ora?'}}},
 'kb-m-p235-q1': {'prompt': 'Vom Start gehst du 30 m nach Osten, dann weitere 45 m nach Osten. Wie viele '
                            'Meter bist du jetzt vom Start entfernt?',
                  'correct_answer': '75',
                  'accepted_answers': ['75 m', '75 Meter'],
                  'explanation': 'Gleiche Richtung, also Entfernungen addieren: $30\\,\\text{m} + '
                                 '45\\,\\text{m} = 75$ m.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From the start you walk 30 m east, then another 45 m '
                                                    'east. How many metres are you from the start now?'},
                                   'fr': {'prompt': "Depuis le départ, tu marches 30 m vers l'est, puis "
                                                    "encore 45 m vers l'est. À combien de mètres du départ "
                                                    'es-tu maintenant\xa0?'},
                                   'it': {'prompt': 'Dalla partenza cammini 30 m verso est, poi altri 45 m '
                                                    'verso est. A quanti metri dalla partenza sei ora?'}}},
 'kb-m-h094-q1': {'prompt': 'Ein Boot fährt vom Hafen aus 8 km geradeaus bis zu einer Boje und von dort 15 '
                            'km in eine andere Richtung weiter. Die beiden Fahrstrecken schliessen bei der '
                            'Boje einen Winkel von 60° ein; es gilt $\\cos 60^{\\circ} = 0.5$. Wie viele '
                            'Kilometer ist das Boot in Luftlinie vom Hafen entfernt?',
                  'correct_answer': '13',
                  'accepted_answers': ['13 km'],
                  'explanation': 'Hafen, Boje und Boot bilden ein Dreieck mit den Seiten 8 km und 15 km und '
                                 'dem eingeschlossenen Winkel 60°. Kosinussatz: $d^{2} = 8^{2} + 15^{2} - '
                                 '2\\cdot 8\\cdot 15\\cdot\\cos 60^{\\circ} = 64 + 225 - 120 = 169$, also $d '
                                 '= 13$ km.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A boat travels 8 km in a straight line from the harbour '
                                                    'to a buoy and from there 15 km in another direction. '
                                                    'The two legs enclose an angle of 60° at the buoy; '
                                                    '$\\cos 60^{\\circ} = 0.5$. How many kilometres is the '
                                                    'boat from the harbour in a straight line?'},
                                   'fr': {'prompt': "Un bateau parcourt 8 km en ligne droite du port jusqu'à "
                                                    'une bouée, puis 15 km dans une autre direction. Les '
                                                    'deux trajets forment à la bouée un angle de 60°\xa0; on '
                                                    'a $\\cos 60^{\\circ} = 0.5$. À combien de kilomètres en '
                                                    'ligne droite le bateau se trouve-t-il du port\xa0?'},
                                   'it': {'prompt': 'Una barca percorre 8 km in linea retta dal porto fino a '
                                                    "una boa e da lì altri 15 km in un'altra direzione. I "
                                                    'due tratti formano presso la boa un angolo di 60°; vale '
                                                    '$\\cos 60^{\\circ} = 0.5$. A quanti chilometri in linea '
                                                    'retta si trova la barca dal porto?'}}},
 'kb-p-h121-q4': {'prompt': 'Ein positiv geladenes Teilchen mit der spezifischen Ladung $\\frac{q}{m} = '
                            '5\\times 10^{7}$ C/kg tritt im Punkt $P$ der Grenze eines homogenen Magnetfelds '
                            'mit $2\\times 10^{6}$ m/s ins Feld ein; seine Geschwindigkeit bildet mit der '
                            'Grenze einen Winkel von 30° (das Feld steht senkrecht auf der Bewegungsebene, '
                            'auf einer Seite der Grenze liegt ein genügend grosses Feldgebiet), $B = 0.1$ T. '
                            'Wie viele m ist der Austrittspunkt von $P$ entfernt? (nur Zahl)',
                  'correct_answer': '0.4',
                  'accepted_answers': ['0.4 m'],
                  'explanation': '$r = \\frac{v}{\\left(\\frac{q}{m}\\right)B} = 2\\times 10^{6} : (5\\times '
                                 '10^{7} \\times 0.1) = 0.4$ m. Das Teilchen tritt über die Grenze ein und '
                                 'kehrt zu ihr zurück; die Sehne zwischen Ein- und Austrittspunkt ist $2r '
                                 '\\sin 30^{\\circ} = 0.4$ m (bildet die Geschwindigkeit mit der Grenze den '
                                 'Winkel $\\theta$, ist die Sehne $2r \\sin \\theta$, egal zu welcher Seite '
                                 'das Teilchen abgelenkt wird). Wer das Ergebnis $2r$ für senkrechten '
                                 'Eintritt verwendet, erhält 0.8 m.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A positively charged particle with charge-to-mass ratio '
                                                    '$\\frac{q}{m} = 5\\times 10^{7}$ C/kg enters a uniform '
                                                    'magnetic field at point $P$ on its boundary with a '
                                                    'speed of $2\\times 10^{6}$ m/s; its velocity makes an '
                                                    'angle of 30° with the boundary (the field is '
                                                    'perpendicular to the plane of motion, and on one side '
                                                    'of the boundary there is a sufficiently large field '
                                                    'region), $B = 0.1$ T. How many m from $P$ is the point '
                                                    'where it leaves the field? (number only)'},
                                   'fr': {'prompt': 'Une particule chargée positivement, de charge massique '
                                                    '$\\frac{q}{m} = 5\\times 10^{7}$ C/kg, entre dans un '
                                                    'champ magnétique uniforme au point $P$ de sa frontière '
                                                    'à $2\\times 10^{6}$ m/s\xa0; sa vitesse fait un angle '
                                                    'de 30° avec la frontière (le champ est perpendiculaire '
                                                    "au plan du mouvement, et d'un côté de la frontière "
                                                    "s'étend une région de champ suffisamment grande), $B = "
                                                    '0.1$ T. À combien de m de $P$ se trouve le point où '
                                                    'elle sort du champ\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Una particella carica positivamente con rapporto '
                                                    'carica-massa $\\frac{q}{m} = 5\\times 10^{7}$ C/kg '
                                                    'entra in un campo magnetico uniforme nel punto $P$ del '
                                                    'suo bordo a $2\\times 10^{6}$ m/s; la sua velocità '
                                                    'forma un angolo di 30° con il bordo (il campo è '
                                                    'perpendicolare al piano del moto e da un lato del bordo '
                                                    "c'è una regione di campo abbastanza grande), $B = 0.1$ "
                                                    'T. A quanti m da $P$ si trova il punto in cui esce dal '
                                                    'campo? (solo il numero)'}}},
 'zap-stoa-zap1-2026-9a-v1': {'prompt': 'Nora geht zu Fuss von ihrem Haus zu Bens Haus. Ben fährt '
                                        'gleichzeitig mit dem Velo von seinem Haus zu Noras Haus und sofort '
                                        'wieder zurück. Die Strecke zwischen den beiden Häusern beträgt 4500 '
                                        'm. Beide bewegen sich mit konstanter Geschwindigkeit, Ben dreimal '
                                        'so schnell wie Nora. 9 Minuten nach dem Start begegnen sie sich zum '
                                        'ersten Mal.\n'
                                        '\n'
                                        'Wie viele Meter von Bens Haus entfernt begegnen sie sich zum ersten '
                                        'Mal?',
                              'correct_answer': '3375',
                              'accepted_answers': ['3375 m', '3375 Meter'],
                              'explanation': 'Ben ist dreimal so schnell, er legt also $\\frac{3}{4}$ der '
                                             'Strecke zurück.\n'
                                             '$4500 : 4 \\cdot 3 = 3375$ m.',
                              'subject_id': 'math',
                              'translations': {'de': {'prompt': 'Nora geht zu Fuss von ihrem Haus zu Bens '
                                                                'Haus. Ben fährt gleichzeitig mit dem Velo '
                                                                'von seinem Haus zu Noras Haus und sofort '
                                                                'wieder zurück. Die Strecke zwischen den '
                                                                'beiden Häusern beträgt 4500 m. Beide '
                                                                'bewegen sich mit konstanter '
                                                                'Geschwindigkeit, Ben dreimal so schnell wie '
                                                                'Nora. 9 Minuten nach dem Start begegnen sie '
                                                                'sich zum ersten Mal.\n'
                                                                '\n'
                                                                'Wie viele Meter von Bens Haus entfernt '
                                                                'begegnen sie sich zum ersten Mal?'},
                                               'en': {'prompt': "Nora walks from her house to Ben's house. "
                                                                'At the same time, Ben cycles from his house '
                                                                "to Nora's house and straight back again. "
                                                                'The distance between the two houses is 4500 '
                                                                'm. Both move at a constant speed, Ben three '
                                                                'times as fast as Nora. They meet for the '
                                                                'first time 9 minutes after the start.\n'
                                                                '\n'
                                                                "How many metres from Ben's house do they "
                                                                'meet for the first time?'},
                                               'fr': {'prompt': 'Nora va à pied de sa maison à celle de Ben. '
                                                                'Au même moment, Ben part à vélo de sa '
                                                                "maison jusqu'à celle de Nora et revient "
                                                                'aussitôt. La distance entre les deux '
                                                                'maisons est de 4500 m. Tous deux se '
                                                                'déplacent à vitesse constante, Ben trois '
                                                                'fois plus vite que Nora. Ils se croisent '
                                                                'pour la première fois 9 minutes après le '
                                                                'départ.\n'
                                                                '\n'
                                                                'À combien de mètres de la maison de Ben se '
                                                                'croisent-ils pour la première fois\xa0?'},
                                               'it': {'prompt': 'Nora va a piedi da casa sua a casa di Ben. '
                                                                'Nello stesso momento Ben va in bici da casa '
                                                                'sua a casa di Nora e torna subito indietro. '
                                                                'La distanza tra le due case è di 4500 m. '
                                                                'Entrambi si muovono a velocità costante, '
                                                                'Ben tre volte più veloce di Nora. Si '
                                                                'incontrano per la prima volta 9 minuti dopo '
                                                                'la partenza.\n'
                                                                '\n'
                                                                'A quanti metri da casa di Ben si incontrano '
                                                                'per la prima volta?'}}},
 'kb-m-h192-q2': {'prompt': 'Ein Punkt der Parabel ist 6 vom Brennpunkt entfernt. Wie weit ist er von der '
                            'Leitgeraden entfernt?',
                  'correct_answer': '6',
                  'explanation': 'Nach der Definition sind die beiden Abstände gleich, also ebenfalls 6.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A point on a parabola is at distance 6 from the focus. '
                                                    'How far is it from the directrix?'},
                                   'fr': {'prompt': 'Un point de la parabole est à une distance 6 du foyer. '
                                                    'À quelle distance est-il de la directrice\xa0?'},
                                   'it': {'prompt': 'Un punto della parabola dista 6 dal fuoco. Quanto dista '
                                                    'dalla direttrice?'}}},
 'gleichungen-l2-c2': {'prompt': 'Löse: 3·x − 5 = 16. Was ist x?',
                       'correct_answer': '7',
                       'accepted_answers': ['x=7'],
                       'explanation': '3·x − 5 = 16 → 3·x = 21 → x = 7.',
                       'subject_id': 'mathematics',
                       'translations': {'en': {'prompt': 'Solve: 3·x − 5 = 16. What is x?'},
                                        'fr': {'prompt': 'Résous : 3·x − 5 = 16. Que vaut x ?'},
                                        'it': {'prompt': 'Risolvi: 3·x − 5 = 16. Quanto vale x?'}}},
 'kb-m-042-q2': {'prompt': 'Löse die Gleichung $2x-5=9$. (Gib nur den Wert von $x$ an.)',
                 'correct_answer': '7',
                 'accepted_answers': ['x=7'],
                 'explanation': 'Umstellen: $2x=9+5=14$; durch 2 dividieren: $x=7$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Solve the equation $2x-5=9$. (Give only the value of '
                                                   '$x$.)'},
                                  'fr': {'prompt': "Résous l'équation $2x-5=9$. (Donne seulement la valeur "
                                                   'de $x$.)'},
                                  'it': {'prompt': "Risolvi l'equazione $2x-5=9$. (Indica solo il valore di "
                                                   '$x$.)'}}},
 'kb-m-p145-q3': {'prompt': 'Bestimme $x$ in der Gleichung $2x + 5 = 17$.',
                  'correct_answer': '6',
                  'accepted_answers': ['x=6'],
                  'explanation': 'Rechne rückwärts. Bevor 5 addiert wurde, waren es $17 - 5 = 12$, also ist '
                                 '$2x = 12$. Das Doppelte von $x$ ist 12, also $x = 12 : 2 = 6$. Probe: $2 '
                                 '\\cdot 6 + 5 = 17$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Find $x$ in the equation $2x + 5 = 17$.'},
                                   'fr': {'prompt': "Trouve $x$ dans l'équation $2x + 5 = 17$."},
                                   'it': {'prompt': "Trova $x$ nell'equazione $2x + 5 = 17$."}}},
 'kb-m-097-q4': {'prompt': 'Welches ist die grösste ganzzahlige Lösung der Ungleichung $2(x-3)\\ge 5x+3$?',
                 'correct_answer': '-3',
                 'accepted_answers': ['x=-3'],
                 'explanation': 'Klammer auflösen: $2x-6\\ge 5x+3$; umstellen: $-3x\\ge 9$; durch $-3$ '
                                'dividieren: $x\\le-3$. Die grösste ganzzahlige Lösung ist $-3$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the largest integer solution of the inequality '
                                                   '$2(x-3)\\ge 5x+3$?'},
                                  'fr': {'prompt': 'Quelle est la plus grande solution entière de '
                                                   "l'inéquation $2(x-3)\\ge 5x+3$\xa0?"},
                                  'it': {'prompt': 'Qual è la più grande soluzione intera della disequazione '
                                                   '$2(x-3)\\ge 5x+3$?'}}},
 'kb-m-h025-q3': {'prompt': 'Der kleinste Wert von $y=x^{2}+2x+k$ ist 3. Bestimme $k$.',
                  'correct_answer': '4',
                  'accepted_answers': ['k=4'],
                  'explanation': 'Quadratisch ergänzt: $y=(x+1)^{2}+k-1$. Der kleinste Wert ist $k-1$ (für '
                                 '$x=-1$); aus $k-1=3$ folgt $k=4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The minimum value of $y=x^{2}+2x+k$ is 3. Find $k$.'},
                                   'fr': {'prompt': 'La valeur minimale de $y=x^{2}+2x+k$ est 3. Trouve '
                                                    '$k$.'},
                                   'it': {'prompt': 'Il valore minimo di $y=x^{2}+2x+k$ è 3. Trova $k$.'}}},
 'kb-m-h190-q1': {'prompt': 'Hyperbel mit $a=3$, $b=4$. Wie gross ist $c$?',
                  'correct_answer': '5',
                  'accepted_answers': ['c=5'],
                  'explanation': 'Bei der Hyperbel gilt $c^{2}=a^{2}+b^{2}=9+16=25$, also $c=5$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A hyperbola has $a=3$, $b=4$. What is $c$?'},
                                   'fr': {'prompt': 'Une hyperbole a $a=3$, $b=4$. Combien vaut $c$\xa0?'},
                                   'it': {'prompt': "Un'iperbole ha $a=3$, $b=4$. Quanto vale $c$?"}}},
 'kb-p-h128-q1': {'prompt': 'Zwei waagrechte, reibungsfreie parallele Schienen haben den Abstand 0.5 m; '
                            'links ist ein Widerstand $R = 1.5$ Ω angeschlossen. Ein Metallstab ab liegt '
                            'senkrecht auf den Schienen und hat den Widerstand 0.5 Ω; das homogene '
                            'Magnetfeld $B = 0.8$ T steht senkrecht zur Schienenebene. Der Stab bewegt sich '
                            'gleichförmig mit 10 m/s nach rechts. Wie gross ist die Spannung zwischen $a$ '
                            'und $b$ in V? (Widerstand der Schienen vernachlässigen) (nur Zahl)',
                  'correct_answer': '3',
                  'accepted_answers': ['3 V'],
                  'explanation': 'Induzierte Spannung $U_{\\text{ind}} = BLv = 0.8\\,\\text{T} \\times '
                                 '0.5\\,\\text{m} \\times 10\\,\\text{m/s} = 4$ V; Stromstärke $I = '
                                 '\\frac{U_{\\text{ind}}}{R + r} = 4\\,\\text{V} : 2\\,\\Omega = 2$ A. Der '
                                 'Stab ist die Spannungsquelle, die Spannung zwischen $a$ und $b$ ist die '
                                 'Klemmenspannung $U = IR = 2\\,\\text{A} \\times 1.5\\,\\Omega = 3$ V, '
                                 'nicht die induzierte Spannung 4 V.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two horizontal, frictionless parallel rails are 0.5 m '
                                                    'apart, with a resistor $R = 1.5$ Ω connected at the '
                                                    'left end. A metal rod ab lies across the rails and has '
                                                    'a resistance of 0.5 Ω; the uniform field $B = 0.8$ T is '
                                                    'perpendicular to the plane of the rails. The rod moves '
                                                    'uniformly to the right at 10 m/s. What is the voltage '
                                                    'between $a$ and $b$ in V? (Ignore the resistance of the '
                                                    'rails.) (number only)'},
                                   'fr': {'prompt': 'Deux rails parallèles horizontaux sans frottement sont '
                                                    'distants de 0.5 m\xa0; une résistance $R = 1.5$ Ω est '
                                                    'branchée à gauche. Une tige métallique ab, '
                                                    'perpendiculaire aux rails, a une résistance de 0.5 Ω\xa0'
                                                    '; le champ uniforme $B = 0.8$ T est perpendiculaire au '
                                                    'plan des rails. La tige se déplace à vitesse constante '
                                                    'de 10 m/s vers la droite. Quelle est la tension entre '
                                                    '$a$ et $b$ en V\xa0? (Négliger la résistance des '
                                                    'rails.) (nombre seulement)'},
                                   'it': {'prompt': 'Due binari paralleli orizzontali senza attrito distano '
                                                    '0.5 m; a sinistra è collegato un resistore $R = 1.5$ Ω. '
                                                    'Una sbarra metallica ab, perpendicolare ai binari, ha '
                                                    'resistenza 0.5 Ω; il campo uniforme $B = 0.8$ T è '
                                                    'perpendicolare al piano dei binari. La sbarra si muove '
                                                    'a velocità costante di 10 m/s verso destra. Quanto vale '
                                                    'la tensione tra $a$ e $b$ in V? (Trascura la resistenza '
                                                    'dei binari.) (solo il numero)'}}},
 'kb-p-h127-q1': {'prompt': 'Ein 0.4 m langer Leiterstab bewegt sich in einem homogenen Magnetfeld mit 0.5 T '
                            'gleichförmig mit 10 m/s, senkrecht zu den Feldlinien und senkrecht zum Stab. '
                            'Wie gross ist die induzierte Spannung zwischen den Stabenden in V? (nur Zahl)',
                  'correct_answer': '2',
                  'accepted_answers': ['2 V'],
                  'explanation': '$E = BLv = 0.5 \\times 0.4 \\times 10 = 2$ V.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A 0.4 m rod moves uniformly at 10 m/s in a uniform 0.5 '
                                                    'T magnetic field, perpendicular to the field lines and '
                                                    'to the rod. What is the induced emf between its ends in '
                                                    'V? (number only)'},
                                   'fr': {'prompt': 'Une tige conductrice de 0.4 m se déplace à vitesse '
                                                    'constante de 10 m/s dans un champ magnétique uniforme '
                                                    'de 0.5 T, perpendiculairement aux lignes de champ et à '
                                                    'la tige. Quelle est la tension induite entre ses '
                                                    'extrémités en V\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Una sbarra conduttrice lunga 0.4 m si muove a velocità '
                                                    'costante di 10 m/s in un campo magnetico uniforme di '
                                                    '0.5 T, perpendicolarmente alle linee di campo e alla '
                                                    'sbarra. Quanto vale la f.e.m. indotta tra i suoi '
                                                    'estremi in V? (solo il numero)'}}},
 'kb-p-h062-q3': {'prompt': 'In einem homogenen Feld sind die Punkte $A$ und $B$ 10 cm voneinander entfernt; '
                            'ihre Verbindungslinie bildet mit den Feldlinien einen Winkel von 60°. Die '
                            'Feldstärke ist $E = 200$ V/m. Wie gross ist die Spannung zwischen $A$ und $B$ '
                            'in V? (nur Zahl)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 V'],
                  'explanation': 'Abstand in Feldrichtung: $d = AB\\cdot\\cos 60^{\\circ} = 0.1 \\times 0.5 '
                                 '= 0.05$ m, $U = Ed = 200 \\times 0.05 = 10$ V. Mit 0.1 m direkt erhält man '
                                 '20 V; mit $\\sin 60^{\\circ}$ fälschlich etwa 17.3 V.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'In a uniform field, points $A$ and $B$ are 10 cm apart, '
                                                    'and the line joining them makes an angle of 60° with '
                                                    'the field lines. The field strength is $E = 200$ V/m. '
                                                    'What is the size of the potential difference between '
                                                    '$A$ and $B$, in V? (number only)'},
                                   'fr': {'prompt': 'Dans un champ uniforme, les points $A$ et $B$ sont '
                                                    'distants de 10 cm et la droite $AB$ fait un angle de '
                                                    "60° avec les lignes de champ. L'intensité du champ vaut "
                                                    '$E = 200$ V/m. Quelle est la valeur de la différence de '
                                                    'potentiel entre $A$ et $B$, en V\xa0? (nombre '
                                                    'seulement)'},
                                   'it': {'prompt': 'In un campo uniforme i punti $A$ e $B$ distano 10 cm e '
                                                    'la retta $AB$ forma un angolo di 60° con le linee di '
                                                    "campo. L'intensità del campo è $E = 200$ V/m. Quanto "
                                                    'vale la differenza di potenziale tra $A$ e $B$, in V? '
                                                    '(solo il numero)'}}},
 'kb-p-h050-q4': {'prompt': 'Eine Kugel mit der Masse 0.5 kg fällt aus 20 m Höhe aus der Ruhe und trifft mit '
                            '16 m/s auf dem Boden auf. Wie viel Arbeit in J verrichtet die Kugel beim Fallen '
                            'gegen den Luftwiderstand? ($g = 10$ m/s², nur Zahl)',
                  'correct_answer': '36',
                  'accepted_answers': ['36 J'],
                  'explanation': 'Arbeit-Energie-Satz: $mgh + W_{L} = \\tfrac{1}{2}mv^{2}$, $100 + W_{L} = '
                                 '0.5 \\times 0.5 \\times 256 = 64$, also $W_{L} = -36$ J. Die Kugel '
                                 'verrichtet somit 36 J Arbeit gegen den Luftwiderstand. Ohne Luftwiderstand '
                                 'wäre die Aufprallgeschwindigkeit 20 m/s, was nicht zu den Angaben passt.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A ball of mass 0.5 kg is released from rest at a height '
                                                    'of 20 m and hits the ground at 16 m/s. How much work in '
                                                    'J does the ball do against air resistance during the '
                                                    'fall? ($g = 10$ m/s², number only)'},
                                   'fr': {'prompt': 'Une balle de masse 0.5 kg est lâchée sans vitesse '
                                                    "initiale d'une hauteur de 20 m et touche le sol à 16 "
                                                    'm/s. Quel travail en J la balle effectue-t-elle contre '
                                                    "la résistance de l'air pendant la chute\xa0? ($g = 10$ "
                                                    'm/s², nombre seulement)'},
                                   'it': {'prompt': 'Una pallina di massa 0.5 kg viene lasciata cadere da '
                                                    "ferma da un'altezza di 20 m e tocca il suolo a 16 m/s. "
                                                    'Quanto lavoro in J compie la pallina contro la '
                                                    "resistenza dell'aria durante la caduta? ($g = 10$ m/s², "
                                                    'solo il numero)'}}},
 'kb-p-h045-q3': {'prompt': 'Ein Körper der Masse 2 kg gleitet aus der Ruhe 5 m weit eine reibungsfreie '
                            'schiefe Ebene mit dem Neigungswinkel 30° hinunter. Wie viel Arbeit in J '
                            'verrichtet die Gewichtskraft? ($g = 10$ m/s², $\\sin 30^{\\circ} = 0.5$; nur '
                            'den Zahlenwert angeben.)',
                  'correct_answer': '50',
                  'accepted_answers': ['50 J'],
                  'explanation': 'Die Arbeit der Gewichtskraft hängt nur vom Höhenunterschied ab: $h = 5 '
                                 '\\times \\sin 30^{\\circ} = 2.5$ m, $W = mgh = 2 \\times 10 \\times 2.5 = '
                                 '50$ J. Wer direkt $mg \\times 5$ rechnet, erhält 100 J und übersieht den '
                                 'Winkel zwischen Gewichtskraft und Verschiebung.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An object of mass 2 kg starts from rest and slides 5 m '
                                                    'down a frictionless incline with an angle of 30°. How '
                                                    'much work, in J, does gravity do? ($g = 10$ m/s², '
                                                    '$\\sin 30^{\\circ} = 0.5$; enter the number only.)'},
                                   'fr': {'prompt': 'Un objet de masse 2 kg part du repos et glisse de 5 m '
                                                    "le long d'un plan incliné sans frottement d'angle 30°. "
                                                    'Quel travail, en J, le poids effectue-t-il\xa0? ($g = '
                                                    '10$ m/s², $\\sin 30^{\\circ} = 0.5$\xa0; indique '
                                                    'seulement la valeur numérique.)'},
                                   'it': {'prompt': 'Un corpo di massa 2 kg parte da fermo e scivola per 5 m '
                                                    'lungo un piano inclinato senza attrito con angolo di '
                                                    '30°. Quanto lavoro, in J, compie la forza peso? ($g = '
                                                    '10$ m/s², $\\sin 30^{\\circ} = 0.5$; indica solo il '
                                                    'valore numerico.)'}}},
 'kb-p-h173-q1': {'prompt': 'Ein radioaktives Element hat eine Halbwertszeit von 5 Tagen. Von 80 g dieses '
                            'Elements: Wie viele g sind nach 15 Tagen noch nicht zerfallen? (nur Zahl '
                            'eingeben)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 g'],
                  'explanation': '$15\\,\\text{Tage} = 3$ Halbwertszeiten, verbleibende Menge $N = 80 '
                                 '\\times \\left(\\frac{1}{2}\\right)^{3} = 10$ g. Wer die Halbwertszeit für '
                                 'die «Zeit bis zum vollständigen Zerfall» hält, erhält fälschlich 0.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A radioactive element has a half-life of 5 days. '
                                                    'Starting from 80 g of it, how many g have not yet '
                                                    'decayed after 15 days? (enter the number only)'},
                                   'fr': {'prompt': 'Un élément radioactif a une demi-vie de 5 jours. On en '
                                                    'a 80 g. Combien de g ne se sont pas encore désintégrés '
                                                    "après 15 jours\xa0? (n'indique que le nombre)"},
                                   'it': {'prompt': 'Un elemento radioattivo ha un tempo di dimezzamento di '
                                                    '5 giorni. Partendo da 80 g, quanti g non sono ancora '
                                                    'decaduti dopo 15 giorni? (inserisci solo il numero)'}}},
 'kb-p-h154-q2': {'prompt': 'Eine feste Menge eines idealen Gases hat im Anfangszustand $p_{1} = 1.0\\times '
                            '10^{5}$ Pa, $V_{1} = 3.0$ L, $T_{1} = 300$ K und im Endzustand $p_{2} = '
                            '2.0\\times 10^{5}$ Pa, $V_{2} = 2.0$ L. Wie gross ist die absolute Temperatur '
                            '$T_{2}$ im Endzustand in K? (nur den Zahlenwert)',
                  'correct_answer': '400',
                  'accepted_answers': ['400 K'],
                  'explanation': '$\\frac{p_{1}V_{1}}{T_{1}} = \\frac{p_{2}V_{2}}{T_{2}}$, $T_{2} = T_{1} '
                                 '\\times \\frac{p_{2}V_{2}}{p_{1}V_{1}} = 300 \\times \\frac{2.0\\times '
                                 '10^{5} \\times 2.0}{1.0\\times 10^{5} \\times 3.0} = 400$ K.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A fixed mass of ideal gas starts at $p_{1} = 1.0\\times '
                                                    '10^{5}$ Pa, $V_{1} = 3.0$ L, $T_{1} = 300$ K and ends '
                                                    'at $p_{2} = 2.0\\times 10^{5}$ Pa, $V_{2} = 2.0$ L. '
                                                    'What is the final absolute temperature $T_{2}$, in K? '
                                                    '(number only)'},
                                   'fr': {'prompt': "Une masse donnée de gaz parfait est dans l'état initial "
                                                    '$p_{1} = 1.0\\times 10^{5}$ Pa, $V_{1} = 3.0$ L, $T_{1} '
                                                    "= 300$ K et dans l'état final $p_{2} = 2.0\\times "
                                                    '10^{5}$ Pa, $V_{2} = 2.0$ L. Quelle est la température '
                                                    'absolue finale $T_{2}$ en K\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Una massa fissata di gas perfetto si trova nello stato '
                                                    'iniziale $p_{1} = 1.0\\times 10^{5}$ Pa, $V_{1} = 3.0$ '
                                                    'L, $T_{1} = 300$ K e nello stato finale $p_{2} = '
                                                    '2.0\\times 10^{5}$ Pa, $V_{2} = 2.0$ L. Quanto vale la '
                                                    'temperatura assoluta finale $T_{2}$ in K? (solo il '
                                                    'numero)'}}},
 'kb-p-h154-q4': {'prompt': 'Ein verschlossener Lebensmittelbeutel hat am Fuss eines Berges (Temperatur 27 '
                            '°C, Luftdruck 1.0 atm) ein Volumen von 100 mL. Er wird auf den Gipfel gebracht, '
                            'wo die Temperatur $-3$ °C und der Luftdruck 0.6 atm beträgt. Das Gas im Beutel '
                            'gilt als ideales Gas mit unveränderter Masse, der Beutel platzt nicht. Wie '
                            'gross ist jetzt das Volumen im Beutel in mL? ($T = t + 273$ K, der Druck im '
                            'Beutel ist gleich dem äusseren Luftdruck, nur den Zahlenwert)',
                  'correct_answer': '150',
                  'accepted_answers': ['150 mL'],
                  'explanation': '$T_{1} = 300$ K, $T_{2} = 270$ K. $\\frac{p_{1}V_{1}}{T_{1}} = '
                                 '\\frac{p_{2}V_{2}}{T_{2}}$, $V_{2} = V_{1} \\cdot '
                                 '\\frac{p_{1}T_{2}}{p_{2}T_{1}} = 100 \\times 1.0 \\times 270 : (0.6 '
                                 '\\times 300) = 150$ mL. $p$ in atm und $V$ in mL einzusetzen ist in '
                                 'Ordnung, solange die Einheiten auf beiden Seiten gleich sind.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A sealed food bag has a volume of 100 mL at the foot of '
                                                    'a mountain (temperature 27 °C, air pressure 1.0 atm). '
                                                    'It is taken to the summit, where the temperature is '
                                                    '$-3$ °C and the air pressure 0.6 atm. Treat the gas in '
                                                    'the bag as an ideal gas of constant mass; the bag does '
                                                    'not burst. What is the volume of the bag now, in mL? '
                                                    '($T = t + 273$ K, the pressure in the bag equals the '
                                                    'outside air pressure, number only)'},
                                   'fr': {'prompt': 'Un sachet alimentaire fermé a un volume de 100 mL au '
                                                    "pied d'une montagne (température 27 °C, pression "
                                                    "atmosphérique 1.0 atm). On l'emporte au sommet, où la "
                                                    'température est de $-3$ °C et la pression atmosphérique '
                                                    'de 0.6 atm. Le gaz du sachet est considéré comme un gaz '
                                                    "parfait de masse constante\xa0; le sachet n'éclate pas. "
                                                    'Quel est alors le volume du sachet en mL\xa0? ($T = t + '
                                                    '273$ K, la pression dans le sachet est égale à la '
                                                    'pression extérieure, nombre seulement)'},
                                   'it': {'prompt': 'Un sacchetto alimentare chiuso ha un volume di 100 mL '
                                                    'ai piedi di una montagna (temperatura 27 °C, pressione '
                                                    'atmosferica 1.0 atm). Viene portato in vetta, dove la '
                                                    'temperatura è $-3$ °C e la pressione atmosferica 0.6 '
                                                    'atm. Il gas nel sacchetto si considera un gas perfetto '
                                                    'di massa costante; il sacchetto non scoppia. Quanto '
                                                    'vale ora il volume del sacchetto in mL? ($T = t + 273$ '
                                                    'K, la pressione nel sacchetto è uguale a quella '
                                                    'esterna, solo il numero)'}}},
 'kb-p-h133-q3': {'prompt': 'Ein idealer Transformator hat das Windungsverhältnis $n_{1}{:}n_{2} = 10{:}1$; '
                            'die Primärspule liegt an $U_{1} = 230$ V Wechselspannung, an der Sekundärspule '
                            'hängt ein Lastwiderstand $R = 11.5$ Ω. Berechne die Stromstärke $I_{1}$ in der '
                            'Primärspule. (in A, nur Zahl)',
                  'correct_answer': '0.2',
                  'accepted_answers': ['0.2 A', '200 mA'],
                  'explanation': '$U_{2} = \\frac{U_{1}}{10} = 23$ V, $I_{2} = \\frac{U_{2}}{R} = '
                                 '\\frac{23}{11.5} = 2$ A; $\\frac{I_{1}}{I_{2}} = \\frac{n_{2}}{n_{1}} = '
                                 '\\frac{1}{10}$, also $I_{1} = 0.2$ A. Oder mit $P_{\\text{ein}} = '
                                 'P_{\\text{aus}}$: $230\\,\\text{V} \\cdot I_{1} = 23\\,\\text{V} \\cdot 2$ '
                                 'A, $I_{1} = 0.2$ A. Wer fälschlich $\\frac{I_{1}}{I_{2}} = '
                                 '\\frac{n_{1}}{n_{2}}$ verwendet, erhält 20 A.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An ideal transformer has turns ratio $n_{1}{:}n_{2} = '
                                                    '10{:}1$; the primary is connected to $U_{1} = 230$ V AC '
                                                    'and the secondary to a load $R = 11.5$ Ω. Find the '
                                                    'primary current $I_{1}$. (in A, number only)'},
                                   'fr': {'prompt': 'Un transformateur idéal a un rapport de spires '
                                                    '$n_{1}{:}n_{2} = 10{:}1$\xa0; le primaire est branché '
                                                    'sur une tension alternative $U_{1} = 230$ V, le '
                                                    'secondaire alimente une charge $R = 11.5$ Ω. Calcule '
                                                    "l'intensité du courant $I_{1}$ au primaire. (en A, "
                                                    'nombre seulement)'},
                                   'it': {'prompt': 'Un trasformatore ideale ha rapporto di spire '
                                                    '$n_{1}{:}n_{2} = 10{:}1$; il primario è collegato a una '
                                                    'tensione alternata $U_{1} = 230$ V, il secondario a un '
                                                    "carico $R = 11.5$ Ω. Calcola l'intensità di corrente "
                                                    '$I_{1}$ nel primario. (in A, solo il numero)'}}},
 'kb-m-h202-q1': {'prompt': 'Arithmetische Folge mit $a_{1}=3$, $d=4$. Wie gross ist $a_{6}$?',
                  'correct_answer': '23',
                  'accepted_answers': ['a_6=23'],
                  'explanation': '$a_{6}=3+(6-1)\\times 4=23$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Arithmetic sequence with $a_{1}=3$, $d=4$. What is '
                                                    '$a_{6}$?'},
                                   'fr': {'prompt': 'Suite arithmétique avec $a_{1}=3$, $d=4$. Que vaut '
                                                    '$a_{6}$\xa0?'},
                                   'it': {'prompt': 'Progressione aritmetica con $a_{1}=3$, $d=4$. Quanto '
                                                    'vale $a_{6}$?'}}},
 'kb-m-h158-q1': {'prompt': '$n_{1}=(1, -2, 2)$, $n_{2}=(2, -4, 4)$. Das Wievielfache von $n_{1}$ ist '
                            '$n_{2}$?',
                  'correct_answer': '2',
                  'accepted_answers': ['2-fache',
                                       'das Doppelte',
                                       '2-fach',
                                       '2-mal',
                                       'doppelt',
                                       'twice',
                                       'deux fois',
                                       'due volte'],
                  'explanation': 'Jede Komponente ist doppelt so gross; die beiden Normalenvektoren sind '
                                 'kollinear.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$n_{1}=(1, -2, 2)$, $n_{2}=(2, -4, 4)$. $n_{2}$ is how '
                                                    'many times $n_{1}$?'},
                                   'fr': {'prompt': '$n_{1}=(1 ; -2 ; 2)$, $n_{2}=(2 ; -4 ; 4)$. $n_{2}$ est '
                                                    'combien de fois $n_{1}$\xa0?'},
                                   'it': {'prompt': '$n_{1}=(1; -2; 2)$, $n_{2}=(2; -4; 4)$. $n_{2}$ è '
                                                    'quante volte $n_{1}$?'}}},
 'kb-m-h159-q1': {'prompt': 'Richtungsvektor der Geraden $d=(-3, 3, -6)$, Normalenvektor der Ebene $n=(1, '
                            '-1, 2)$. Das Wievielfache von $n$ ist $d$?',
                  'correct_answer': '-3',
                  'accepted_answers': ['-3-fache',
                                       'das -3-fache',
                                       '-3-fach',
                                       '-3 mal',
                                       '-3-mal',
                                       'd=-3n',
                                       '-3n'],
                  'explanation': '$d=-3n$; die beiden Vektoren sind kollinear (entgegengesetzt gerichtet), '
                                 'die Gerade steht senkrecht auf der Ebene.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Direction vector of the line $d=(-3, 3, -6)$, normal '
                                                    'vector of the plane $n=(1, -1, 2)$. $d$ is how many '
                                                    'times $n$?'},
                                   'fr': {'prompt': 'Vecteur directeur de la droite $d=(-3 ; 3 ; -6)$, '
                                                    'vecteur normal du plan $n=(1 ; -1 ; 2)$. $d$ est '
                                                    'combien de fois $n$\xa0?'},
                                   'it': {'prompt': 'Vettore direzione della retta $d=(-3; 3; -6)$, vettore '
                                                    'normale del piano $n=(1; -1; 2)$. $d$ è quante volte '
                                                    '$n$?'}}},
 'kb-m-295-q1': {'prompt': 'In einem Kreisdiagramm macht ein Teil 25 % des Ganzen aus. Wie gross ist sein '
                           'Mittelpunktswinkel in Grad? Wenn dieser Teil 30 Personen umfasst, wie viele '
                           'Personen sind es insgesamt? (in dieser Reihenfolge, durch ein Semikolon '
                           'getrennt, nur Zahlen)',
                 'correct_answer': '90; 120',
                 'accepted_answers': ['90;120', '90 ; 120', '90 ;120', '90, 120'],
                 'explanation': 'Mittelpunktswinkel $= 25\\,\\% \\times 360^{\\circ} = 90^{\\circ}$; '
                                'Gesamtzahl $= 30 : 25\\,\\% = 120$ Personen.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In a pie chart one part makes up 25% of the whole. What '
                                                   'is its central angle in degrees? If this part is 30 '
                                                   'people, how many people are there in total? (in this '
                                                   'order, separated by a semicolon, numbers only)'},
                                  'fr': {'prompt': 'Dans un diagramme circulaire, une partie représente 25 % '
                                                   'du total. Quel est son angle au centre en degrés\xa0? Si '
                                                   'cette partie compte 30 personnes, combien y a-t-il de '
                                                   'personnes en tout\xa0? (dans cet ordre, séparés par un '
                                                   'point-virgule, nombres seulement)'},
                                  'it': {'prompt': 'In un diagramma a torta una parte corrisponde al 25% del '
                                                   'totale. Quanto misura il suo angolo al centro in gradi? '
                                                   'Se questa parte comprende 30 persone, quante persone ci '
                                                   "sono in tutto? (in quest'ordine, separati da un punto e "
                                                   'virgola, solo numeri)'}}},
 'kb-p-h151-q4': {'prompt': 'In einem Versuch zeigt der Drucksensor bei einem eingeschlossenen Gasvolumen '
                            'von 20 mL den Wert $1.0\\times 10^{5}$ Pa an. Der Kolben wird langsam '
                            'verschoben, bis das Volumen 16 mL beträgt. Das Gas im Verbindungsschlauch wird '
                            'vernachlässigt, die Temperatur bleibt gleich. Wie gross ist jetzt der Druck in '
                            'Pa? (nur den Zahlenwert)',
                  'correct_answer': '125000',
                  'accepted_answers': ['125000 Pa',
                                       '1.25×10⁵',
                                       '1.25×10⁵ Pa',
                                       '1.25·10⁵',
                                       '1.25·10⁵ Pa',
                                       '1.25*10^5',
                                       '1.25*10^5 Pa',
                                       '1.25·10^5',
                                       '1.25x10^5',
                                       '1.25e5',
                                       '1.25×10^5'],
                  'explanation': '$p_{1}V_{1} = p_{2}V_{2}$, $p_{2} = 1.0\\times 10^{5} \\times 20 : 16 = '
                                 '1.25\\times 10^{5}$ Pa. Die Volumeneinheit ist auf beiden Seiten gleich, '
                                 'eine Umrechnung in m³ ist nicht nötig. Wer fälschlich $p_{2} = '
                                 '\\frac{p_{1}V_{2}}{V_{1}}$ rechnet, erhält $8\\times 10^{4}$ Pa.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'In an experiment the pressure sensor reads $1.0\\times '
                                                    '10^{5}$ Pa when the trapped gas has a volume of 20 mL. '
                                                    'The piston is pushed in slowly until the volume is 16 '
                                                    'mL. Ignore the gas in the connecting tube; the '
                                                    'temperature stays the same. What is the pressure now, '
                                                    'in Pa? (number only)'},
                                   'fr': {'prompt': "Lors d'une expérience, le capteur indique $1.0\\times "
                                                    '10^{5}$ Pa quand le gaz enfermé occupe 20 mL. On pousse '
                                                    "lentement le piston jusqu'à ce que le volume soit de 16 "
                                                    'mL. On néglige le gaz du tuyau de raccordement et la '
                                                    'température ne change pas. Quelle est alors la pression '
                                                    'en Pa\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'In un esperimento il sensore indica $1.0\\times 10^{5}$ '
                                                    'Pa quando il gas racchiuso occupa 20 mL. Si spinge '
                                                    'lentamente il pistone finché il volume è 16 mL. Si '
                                                    'trascura il gas nel tubo di collegamento e la '
                                                    'temperatura non cambia. Quanto vale ora la pressione in '
                                                    'Pa? (solo il numero)'}}},
 'kb-m-h131-q3': {'prompt': 'Wie gross ist die Varianz der Daten 5, 5, 5? Teile durch $n$.',
                  'correct_answer': '0',
                  'explanation': 'Jeder Wert ist gleich dem Mittelwert, die Varianz ist 0.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the variance of the data 5, 5, 5? Divide by '
                                                    '$n$.'},
                                   'fr': {'prompt': 'Quelle est la variance des données 5, 5, 5\xa0? Divise '
                                                    'par $n$.'},
                                   'it': {'prompt': 'Qual è la varianza dei dati 5, 5, 5? Dividi per $n$.'}}},
 'kb-m-h206-q2': {'prompt': 'Ein Theater hat in der 1. Reihe 20 Plätze, jede weitere Reihe hat 2 Plätze '
                            'mehr. Wie viele Plätze haben die ersten 6 Reihen zusammen?',
                  'correct_answer': '150',
                  'accepted_answers': ['150 Plätze'],
                  'explanation': 'Das letzte Glied ist 30, $S_{6}=6\\times\\frac{50}{2}=150$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A theatre has 20 seats in row 1, and each row after '
                                                    'that has 2 more. How many seats are in the first 6 rows '
                                                    'altogether?'},
                                   'fr': {'prompt': 'Un théâtre a 20 places au 1er rang, et chaque rang '
                                                    'suivant en a 2 de plus. Combien de places les 6 '
                                                    'premiers rangs comptent-ils en tout\xa0?'},
                                   'it': {'prompt': 'Un teatro ha 20 posti nella 1a fila e ogni fila '
                                                    'successiva ne ha 2 in più. Quanti posti hanno in tutto '
                                                    'le prime 6 file?'}}},
 'kb-m-h243-q2': {'prompt': 'Addiere alle Zahlen der Zeile $n = 4$ des Pascalschen Dreiecks (die Zeilen '
                            'werden ab $n = 0$ gezählt). Wie gross ist die Summe?',
                  'correct_answer': '16',
                  'explanation': 'Die Summe der Binomialkoeffizienten ist $2^{4} = 16$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "Add all the numbers in row $n = 4$ of Pascal's triangle "
                                                    '(rows are counted from $n = 0$). What is the sum?'},
                                   'fr': {'prompt': 'Additionne tous les nombres de la ligne $n = 4$ du '
                                                    'triangle de Pascal (les lignes sont numérotées à partir '
                                                    'de $n = 0$). Quelle est la somme\xa0?'},
                                   'it': {'prompt': 'Somma tutti i numeri della riga $n = 4$ del triangolo '
                                                    'di Tartaglia (le righe si contano a partire da $n = '
                                                    '0$). Quanto vale la somma?'}}},
 'kb-m-h252-q1': {'prompt': '$X$ nimmt die Werte 1, 2, 3 mit den Wahrscheinlichkeiten $\\frac{1}{2}$, '
                            '$\\frac{1}{3}$, $\\frac{1}{6}$ an. Wie gross ist der Erwartungswert von $X$? '
                            'Gib das Ergebnis als Bruch an.',
                  'correct_answer': '5/3',
                  'accepted_answers': ['1 2/3', '10/6', '1 4/6'],
                  'explanation': '$\\frac{1}{2}+\\frac{2}{3}+\\frac{1}{2}=\\frac{5}{3}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$X$ takes the values 1, 2, 3 with probabilities '
                                                    '$\\frac{1}{2}$, $\\frac{1}{3}$, $\\frac{1}{6}$. What is '
                                                    'the mean of $X$? Give the answer as a fraction.'},
                                   'fr': {'prompt': '$X$ prend les valeurs 1, 2, 3 avec les probabilités '
                                                    '$\\frac{1}{2}$, $\\frac{1}{3}$, $\\frac{1}{6}$. Quelle '
                                                    "est l'espérance de $X$\xa0? Donne le résultat sous "
                                                    'forme de fraction.'},
                                   'it': {'prompt': '$X$ assume i valori 1, 2, 3 con probabilità '
                                                    '$\\frac{1}{2}$, $\\frac{1}{3}$, $\\frac{1}{6}$. Quanto '
                                                    'vale il valore atteso di $X$? Scrivi il risultato come '
                                                    'frazione.'}}},
 'kb-m-p135-q2': {'prompt': 'Runde 3.84 auf eine Dezimalstelle.',
                  'correct_answer': '3.8',
                  'explanation': 'Die Hundertstelziffer ist 4, also wird abgerundet: $3.84 \\approx 3.8$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Round 3.84 to one decimal place.'},
                                   'fr': {'prompt': 'Arrondis 3.84 au dixième.'},
                                   'it': {'prompt': 'Arrotonda 3.84 a una cifra decimale.'}}}}

RIGHT = [
    ("kb-m-h195-q2", "9", "de en fr it"),
    ("kb-m-h195-q2", "9 m", "de en fr it"),
    ("kb-m-h195-q2", "à 9 m", "de en fr it"),
    ("kb-m-h195-q2", "à 9 mètres", "de en fr it"),
    ("kb-m-h195-q2", "à 9 m du foyer", "de en fr it"),
    ("kb-m-h195-q2", "a 9 m", "de en fr it"),
    ("kb-m-h195-q2", "a 9 metri", "de en fr it"),
    ("kb-m-h195-q2", "À 9 m", "de en fr it"),
    ("kb-m-p082-q3", "à 30 m", "de en fr it"),
    ("kb-m-p082-q3", "a 30 m", "de en fr it"),
    ("kb-m-p082-q3", "à 30 mètres", "de en fr it"),
    ("kb-m-p082-q3", "à 30 m du départ", "de en fr it"),
    ("kb-m-p082-q3", "a 30 m dalla partenza", "de en fr it"),
    ("kb-m-p235-q1", "à 75 m", "de en fr it"),
    ("kb-m-p235-q1", "a 75 metri", "de en fr it"),
    ("kb-m-h094-q1", "à 13 km", "de en fr it"),
    ("kb-m-h094-q1", "a 13 km", "de en fr it"),
    ("kb-p-h121-q4", "à 0.4 m", "de en fr it"),
    ("kb-p-h121-q4", "a 0.4 m", "de en fr it"),
    ("kb-p-h121-q4", "à 0,4 m", "de en fr it"),
    ("zap-stoa-zap1-2026-9a-v1", "à 3375 m", "de en fr it"),
    ("zap-stoa-zap1-2026-9a-v1", "a 3375 m", "de en fr it"),
    ("kb-m-h192-q2", "6", "de en fr it"),
    ("kb-m-h192-q2", "à 6", "de en fr it"),
    ("gleichungen-l2-c2", "7", "de en fr it"),
    ("gleichungen-l2-c2", "x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21, x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3·x=21; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=16+5; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21; 7", "de en fr it"),
    ("gleichungen-l2-c2", "3x-5=16; 3x=21; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x = 21 → x = 7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21, also x=7", "de en fr it"),
    ("kb-m-042-q2", "2x=14; x=7", "de en fr it"),
    ("kb-m-042-q2", "2x=14, x=7", "de en fr it"),
    ("kb-m-042-q2", "2x=9+5; x=7", "de en fr it"),
    ("kb-m-p145-q3", "2x=12; x=6", "de en fr it"),
    ("kb-m-p145-q3", "2x=17-5; x=6", "de en fr it"),
    ("kb-m-097-q4", "-3x=9; x=-3", "de en fr it"),
    ("kb-m-097-q4", "-3x≥9; x=-3", "de en fr it"),
    ("kb-m-h025-q3", "k-1=3; k=4", "de en fr it"),
    ("kb-m-h025-q3", "k=3+1; k=4", "de en fr it"),
    ("kb-m-h190-q1", "c²=25; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c^2=25; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16; c=5", "de en fr it"),
    ("kb-p-h128-q1", "U=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_ab=3 V", "de en fr it"),
    ("kb-p-h128-q1", "Uab=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_R=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_{ab}=3 V", "de en fr it"),
    ("kb-p-h128-q1", "V=3 V", "de en fr it"),
    ("kb-p-h127-q1", "U=2 V", "de en fr it"),
    ("kb-p-h127-q1", "U_ind=2 V", "de en fr it"),
    ("kb-p-h127-q1", "U_0=2 V", "de en fr it"),
    ("kb-p-h127-q1", "U_i=2 V", "de en fr it"),
    ("kb-p-h062-q3", "U=10 V", "de en fr it"),
    ("kb-p-h062-q3", "U_AB=10 V", "de en fr it"),
    ("kb-p-h050-q4", "W=36 J", "de en fr it"),
    ("kb-p-h050-q4", "W_L=36 J", "de en fr it"),
    ("kb-p-h050-q4", "W_air=36 J", "de en fr it"),
    ("kb-p-h050-q4", "W_Luft=36 J", "de en fr it"),
    ("kb-p-h045-q3", "W=50 J", "de en fr it"),
    ("kb-p-h173-q1", "m=10 g", "de en fr it"),
    ("kb-p-h173-q1", "N=10 g", "de en fr it"),
    ("kb-p-h173-q1", "N=10", "de en fr it"),
    ("kb-p-h173-q1", "m(15)=10 g", "de en fr it"),
    ("kb-p-h173-q1", "N(15)=10", "de en fr it"),
    ("kb-p-h154-q2", "T_2=400 K", "de en fr it"),
    ("kb-p-h154-q2", "T=400 K", "de en fr it"),
    ("kb-p-h154-q2", "T2=400 K", "de en fr it"),
    ("kb-p-h154-q4", "V=150 mL", "de en fr it"),
    ("kb-p-h154-q4", "V_2=150 mL", "de en fr it"),
    ("kb-p-h154-q4", "V2=150 mL", "de en fr it"),
    ("kb-p-h133-q3", "I_1=0.2 A", "de en fr it"),
    ("kb-p-h133-q3", "I=0.2 A", "de en fr it"),
    ("kb-m-h202-q1", "a_6=23", "de en fr it"),
    ("kb-m-h158-q1", "2", "de en fr it"),
    ("kb-m-h158-q1", "n_2=2n_1", "de en fr it"),
    ("kb-m-h158-q1", "n2=2n1", "de en fr it"),
    ("kb-m-h158-q1", "n_2=2·n_1", "de en fr it"),
    ("kb-m-h158-q1", "n_2 = 2 n_1", "de en fr it"),
    ("kb-m-h159-q1", "d=-3n", "de en fr it"),
    ("kb-m-h159-q1", "d=-3·n", "de en fr it"),
    ("kb-m-295-q1", "90; 120", "de en fr it"),
    ("kb-m-295-q1", "90°; 120", "de en fr it"),
    ("kb-m-295-q1", "90 Grad; 120", "de en fr it"),
    ("kb-m-295-q1", "90; 120 Personen", "de en fr it"),
    ("kb-m-295-q1", "90°; 120 Personen", "de en fr it"),
    ("kb-p-h151-q4", "p=125000 Pa", "de en fr it"),
    ("kb-p-h151-q4", "p_2=125000 Pa", "de en fr it"),
    ("kb-m-h131-q3", "0", "de en fr it"),
    ("kb-m-h131-q3", "s²=0", "de en fr it"),
    ("kb-m-h131-q3", "σ²=0", "de en fr it"),
    ("kb-m-h131-q3", "V=0", "de en fr it"),
    ("kb-m-h206-q2", "150", "de en fr it"),
    ("kb-m-h206-q2", "S_6=150", "de en fr it"),
    ("kb-m-h206-q2", "S=150", "de en fr it"),
    ("kb-m-h243-q2", "16", "de en fr it"),
    ("kb-m-h243-q2", "S=16", "de en fr it"),
    ("kb-m-h252-q1", "E(X)=5/3", "de en fr it"),
    ("kb-m-h252-q1", "E=5/3", "de en fr it"),
    ("kb-m-p135-q2", "3.8", "de en fr it"),
    ("kb-m-p135-q2", "3,8", "de en fr it"),
    ("kb-m-p135-q2", "≈3.8", "de en fr it"),
    ("kb-m-p135-q2", "3.84≈3.8", "de en fr it"),
]

WRONG = [
    ("kb-m-h195-q2", "à 8 m", "de en fr it"),
    ("kb-m-h195-q2", "a 9 km", "de en fr it"),
    ("kb-m-h195-q2", "à 9 s", "de en fr it"),
    ("kb-m-h195-q2", "à 9 km", "de en fr it"),
    ("kb-m-h195-q2", "à", "de en fr it"),
    ("kb-m-p082-q3", "à 31 m", "de en fr it"),
    ("kb-m-p082-q3", "a 30 km", "de en fr it"),
    ("kb-m-p235-q1", "à 57 m", "de en fr it"),
    ("kb-m-h094-q1", "à 13 m", "de en fr it"),
    ("kb-m-h094-q1", "a 13 m", "de en fr it"),
    ("kb-p-h121-q4", "à 0.4 cm", "de en fr it"),
    ("kb-p-h121-q4", "a 4 m", "de en fr it"),
    ("zap-stoa-zap1-2026-9a-v1", "à 3375 km", "de en fr it"),
    ("kb-m-h192-q2", "à 5", "de en fr it"),
    ("gleichungen-l2-c2", "3x=20; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "x=x; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x+4=3x+4; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "0x=0; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21; x=8", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21", "de en fr it"),
    ("gleichungen-l2-c2", "x=3; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3y=21; y=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21; y=7", "de en fr it"),
    ("gleichungen-l2-c2", "2x=21; x=7", "de en fr it"),
    ("gleichungen-l2-c2", "x=7; x=8", "de en fr it"),
    ("kb-m-042-q2", "2x=16; x=7", "de en fr it"),
    ("kb-m-042-q2", "2x=14; x=-7", "de en fr it"),
    ("kb-m-p145-q3", "2x=14; x=6", "de en fr it"),
    ("kb-m-097-q4", "-3x=-9; x=-3", "de en fr it"),
    ("kb-m-097-q4", "3x=9; x=-3", "de en fr it"),
    ("kb-m-097-q4", "-3x>9; x=-3", "de en fr it"),
    ("kb-m-h025-q3", "k-1=4; k=4", "de en fr it"),
    ("kb-m-h025-q3", "x-1=3; x=4", "de en fr it"),
    ("kb-m-h190-q1", "c²=24; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=25; c=-5", "de en fr it"),
    ("kb-m-h190-q1", "c²=25", "de en fr it"),
    ("kb-p-h128-q1", "U_ind=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_0=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_q=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_ab=4 V", "de en fr it"),
    ("kb-p-h128-q1", "U_i=3 V", "de en fr it"),
    ("kb-p-h128-q1", "I=3", "de en fr it"),
    ("kb-p-h128-q1", "U_r=4", "de en fr it"),
    ("kb-p-h127-q1", "U_ind=3 V", "de en fr it"),
    ("kb-p-h062-q3", "U_ind=10 V", "de en fr it"),
    ("kb-p-h062-q3", "E=10", "de en fr it"),
    ("kb-p-h062-q3", "U_BA=10 V", "de en fr it"),
    ("kb-p-h062-q3", "U_AC=10 V", "de en fr it"),
    ("kb-p-h050-q4", "E_kin=36 J", "de en fr it"),
    ("kb-p-h050-q4", "E_pot=36 J", "de en fr it"),
    ("kb-p-h050-q4", "W_G=36 J", "de en fr it"),
    ("kb-p-h050-q4", "W_L=-36 J", "de en fr it"),
    ("kb-p-h050-q4", "E_k=36", "de en fr it"),
    ("kb-p-h045-q3", "E_pot=50 J", "de en fr it"),
    ("kb-p-h045-q3", "W_L=50 J", "de en fr it"),
    ("kb-p-h173-q1", "m_0=10 g", "de en fr it"),
    ("kb-p-h173-q1", "N_0=10 g", "de en fr it"),
    ("kb-p-h173-q1", "m(5)=10 g", "de en fr it"),
    ("kb-p-h173-q1", "N(0)=10", "de en fr it"),
    ("kb-p-h173-q1", "N_1=10", "de en fr it"),
    ("kb-p-h173-q1", "T=10", "de en fr it"),
    ("kb-p-h154-q2", "T_1=400 K", "de en fr it"),
    ("kb-p-h154-q2", "T1=400", "de en fr it"),
    ("kb-p-h154-q2", "V=400", "de en fr it"),
    ("kb-p-h154-q2", "p=400", "de en fr it"),
    ("kb-p-h154-q2", "T_1=300 K", "de en fr it"),
    ("kb-p-h154-q4", "V1=150 mL", "de en fr it"),
    ("kb-p-h154-q4", "V_1=150 mL", "de en fr it"),
    ("kb-p-h154-q4", "V_0=150 mL", "de en fr it"),
    ("kb-p-h154-q4", "T_2=150", "de en fr it"),
    ("kb-p-h133-q3", "I_2=0.2 A", "de en fr it"),
    ("kb-m-h202-q1", "a_1=23", "de en fr it"),
    ("kb-m-h202-q1", "a_5=23", "de en fr it"),
    ("kb-m-h158-q1", "n_1=2n_2", "de en fr it"),
    ("kb-m-h158-q1", "n_2=3n_1", "de en fr it"),
    ("kb-m-h158-q1", "n_1=2n_1", "de en fr it"),
    ("kb-m-h158-q1", "n_2=-2n_1", "de en fr it"),
    ("kb-m-h158-q1", "n1=2n2", "de en fr it"),
    ("kb-m-h159-q1", "n=-3d", "de en fr it"),
    ("kb-m-h159-q1", "d=3n", "de en fr it"),
    ("kb-m-295-q1", "120; 90°", "de en fr it"),
    ("kb-m-295-q1", "90; 120°", "de en fr it"),
    ("kb-m-295-q1", "90°; 130", "de en fr it"),
    ("kb-m-295-q1", "80°; 120", "de en fr it"),
    ("kb-p-h151-q4", "p_1=125000 Pa", "de en fr it"),
    ("kb-m-h131-q3", "Q1=0", "de en fr it"),
    ("kb-m-h131-q3", "Q3=0", "de en fr it"),
    ("kb-m-h131-q3", "Q2=0", "de en fr it"),
    ("kb-m-h206-q2", "Q1=150", "de en fr it"),
    ("kb-m-h206-q2", "Q3=150", "de en fr it"),
    ("kb-m-h243-q2", "Q1=16", "de en fr it"),
    ("kb-m-h243-q2", "Q3=16", "de en fr it"),
    ("kb-m-h252-q1", "Q1=5/3", "de en fr it"),
    ("kb-m-h252-q1", "Q3=5/3", "de en fr it"),
    ("kb-m-p135-q2", "3.80", "de en fr it"),
    ("kb-m-p135-q2", "3,80", "de en fr it"),
    ("kb-m-p135-q2", "3.84", "de en fr it"),
    ("kb-m-p135-q2", "3.9", "de en fr it"),
    ("kb-m-p135-q2", "3.84≈3.80", "de en fr it"),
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
    ["3x=21; " * 60 + "x=8", "2x=" + "4" * 400 + "; x=" + "2" * 400, "n_2=" + "2" * 400 + "n_1", "90°; " * 80 + "120",
     "à " * 200 + "9 m", "x^" * 80 + "2=25; x=5", "3." + "8" * 400],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

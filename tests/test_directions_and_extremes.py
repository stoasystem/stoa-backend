"""Directions in a list, greatest values, resultants, points with an index, logarithms and the words
around a value (stoa-backend#772, the thirteenth batch of the second review)."""

import pytest

from stoa.services.answer_judging import judge_challenge
from stoa.services.exercise_localization import localized

EXERCISES = {'kb-m-085-q3': {'prompt': 'Der Brunnen auf dem Pausenplatz ist der Ursprung, die $x$-Achse zeigt '
                           'nach Osten, die $y$-Achse nach Norden, 1 Einheit entspricht 10 m. Das '
                           'Schulhaus hat die Koordinaten $(-2, 3)$. Wie viele Meter liegt es '
                           'westlich und wie viele Meter nördlich des Brunnens? (In m, in dieser '
                           'Reihenfolge, durch ein Semikolon getrennt.)',
                 'correct_answer': '20; 30',
                 'accepted_answers': ['20;30',
                                      '20 ; 30',
                                      '20 ;30',
                                      '20, 30',
                                      '20 30',
                                      '20 m, 30 m',
                                      '20 m; 30 m',
                                      '20m;30m',
                                      '20m,30m'],
                 'explanation': 'Die $x$-Koordinate $-2$ bedeutet 2 Einheiten nach Westen, also 20 '
                                'm; die $y$-Koordinate 3 bedeutet 3 Einheiten nach Norden, also 30 '
                                'm.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The fountain in the school playground is the '
                                                   'origin, the positive $x$-axis points east, the '
                                                   'positive $y$-axis points north, and 1 unit '
                                                   'stands for 10 m. The classroom building has '
                                                   'coordinates $(-2, 3)$. How many metres west '
                                                   'and how many metres north of the fountain is '
                                                   'it? (In m, in that order, separated by a '
                                                   'semicolon.)',
                                         'correct_answer': '20; 30'},
                                  'fr': {'prompt': "La fontaine de la cour de l'école est "
                                                   "l'origine, l'axe des $x$ positif pointe vers "
                                                   "l'est, l'axe des $y$ positif vers le nord, et "
                                                   '1 unité représente 10 m. Le bâtiment scolaire '
                                                   'a pour coordonnées $(-2 ; 3)$. À combien de '
                                                   "mètres à l'ouest et à combien de mètres au "
                                                   'nord de la fontaine se trouve-t-il\xa0? (En m, '
                                                   'dans cet ordre, séparés par un point-virgule.)',
                                         'correct_answer': '20; 30'},
                                  'it': {'prompt': 'La fontana del cortile della scuola è '
                                                   "l'origine, l'asse $x$ positivo punta a est, "
                                                   "l'asse $y$ positivo a nord e 1 unità "
                                                   "corrisponde a 10 m. L'edificio scolastico ha "
                                                   'coordinate $(-2; 3)$. Quanti metri a ovest e '
                                                   'quanti metri a nord della fontana si trova? '
                                                   "(In m, in quest'ordine, separati da un punto e "
                                                   'virgola.)',
                                         'correct_answer': '20; 30'}}},
 'kb-m-235-q1': {'prompt': 'Bestimme den grössten Wert von $y=-x^{2}+4x+1$.',
                 'correct_answer': '5',
                 'accepted_answers': ['y=5'],
                 'explanation': 'Quadratische Ergänzung: $y=-(x-2)^{2}+5$. Die Parabel ist nach '
                                'unten geöffnet; für $x=2$ ergibt sich der grösste Wert 5.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Find the maximum value of $y=-x^{2}+4x+1$.',
                                         'correct_answer': '5'},
                                  'fr': {'prompt': 'Trouve la valeur maximale de $y=-x^{2}+4x+1$.',
                                         'correct_answer': '5'},
                                  'it': {'prompt': 'Trova il valore massimo di $y=-x^{2}+4x+1$.',
                                         'correct_answer': '5'}}},
 'kb-m-h034-q3': {'prompt': 'Wie gross ist das Maximum von $f(x)=-(x-1)^{2}+5$?',
                  'correct_answer': '5',
                  'accepted_answers': ['f(1)=5'],
                  'explanation': 'Vor dem Quadrat steht ein Minus; das Maximum ist 5 und wird bei '
                                 '$x=1$ angenommen.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the maximum of $f(x)=-(x-1)^{2}+5$?',
                                          'correct_answer': '5'},
                                   'fr': {'prompt': 'Quel est le maximum de $f(x)=-(x-1)^{2}+5$\xa0'
                                                    '?',
                                          'correct_answer': '5'},
                                   'it': {'prompt': 'Qual è il massimo di $f(x)=-(x-1)^{2}+5$?',
                                          'correct_answer': '5'}}},
 'kb-p-h056-q2': {'prompt': 'Zwei Punktladungen $A$ und $B$ erzeugen an einem Punkt $P$ '
                            'Feldstärken von 3 N/C und 4 N/C, die senkrecht zueinander stehen. Wie '
                            'gross ist die resultierende Feldstärke in $P$ in N/C? (nur Zahl)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 N/C', '5 V/m'],
                  'explanation': 'Die Feldstärke ist ein Vektor und wird mit der '
                                 'Parallelogrammregel addiert: $E = \\sqrt{3^{2} + 4^{2}} = 5$ '
                                 'N/C. Wer einfach addiert und 7 N/C erhält, übersieht die '
                                 'Richtungen.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two point charges $A$ and $B$ produce fields '
                                                    'of 3 N/C and 4 N/C at a point $P$, '
                                                    'perpendicular to each other. What is the size '
                                                    'of the resultant field at $P$, in N/C? '
                                                    '(number only)',
                                          'correct_answer': '5'},
                                   'fr': {'prompt': 'Deux charges ponctuelles $A$ et $B$ créent en '
                                                    'un point $P$ des champs de 3 N/C et 4 N/C '
                                                    'perpendiculaires entre eux. Quelle est '
                                                    "l'intensité du champ résultant en $P$, en "
                                                    'N/C\xa0? (nombre seulement)',
                                          'correct_answer': '5'},
                                   'it': {'prompt': 'Due cariche puntiformi $A$ e $B$ generano in '
                                                    'un punto $P$ campi di 3 N/C e 4 N/C '
                                                    'perpendicolari tra loro. Quanto vale il campo '
                                                    'risultante in $P$, in N/C? (solo il numero)',
                                          'correct_answer': '5'}}},
 'kb-p-h056-q3': {'prompt': 'Im Vakuum befinden sich zwei entgegengesetzt gleich grosse '
                            'Punktladungen $+2\\times 10^{-9}$ C und $-2\\times 10^{-9}$ C. Der '
                            'Mittelpunkt ihrer Verbindungslinie ist von jeder Ladung 0.3 m '
                            'entfernt. Wie gross ist die resultierende Feldstärke im Mittelpunkt '
                            'in N/C? ($k = 9\\times 10^{9}$ N·m²/C²; nur Zahl)',
                  'correct_answer': '400',
                  'accepted_answers': ['400 N/C', '400 V/m'],
                  'explanation': 'Jede Ladung erzeugt im Mittelpunkt $E_{1} = \\frac{kQ}{r^{2}} = '
                                 '9\\times 10^{9} \\times 2\\times 10^{-9} : 0.09 = 200$ N/C; '
                                 'beide Felder zeigen von der positiven zur negativen Ladung, also '
                                 'gleich gerichtet: 400 N/C. Bei zwei gleich grossen gleichnamigen '
                                 'Ladungen wären sie entgegengesetzt und die resultierende '
                                 'Feldstärke null.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'In a vacuum there are two point charges of '
                                                    'equal size and opposite sign, $+2\\times '
                                                    '10^{-9}$ C and $-2\\times 10^{-9}$ C. The '
                                                    'midpoint of the line joining them is 0.3 m '
                                                    'from each charge. What is the size of the '
                                                    'resultant field at the midpoint, in N/C? ($k '
                                                    '= 9\\times 10^{9}$ N·m²/C²; number only)',
                                          'correct_answer': '400'},
                                   'fr': {'prompt': 'Dans le vide se trouvent deux charges '
                                                    'ponctuelles de même valeur et de signes '
                                                    'contraires, $+2\\times 10^{-9}$ C et '
                                                    '$-2\\times 10^{-9}$ C. Le milieu du segment '
                                                    'qui les relie est à 0.3 m de chacune. Quelle '
                                                    "est l'intensité du champ résultant en ce "
                                                    'milieu, en N/C\xa0? ($k = 9\\times 10^{9}$ '
                                                    'N·m²/C²\xa0; nombre seulement)',
                                          'correct_answer': '400'},
                                   'it': {'prompt': 'Nel vuoto ci sono due cariche puntiformi '
                                                    'uguali e di segno opposto, $+2\\times '
                                                    '10^{-9}$ C e $-2\\times 10^{-9}$ C. Il punto '
                                                    'medio del segmento che le congiunge dista 0.3 '
                                                    'm da ciascuna. Quanto vale il campo '
                                                    'risultante nel punto medio, in N/C? ($k = '
                                                    '9\\times 10^{9}$ N·m²/C²; solo il numero)',
                                          'correct_answer': '400'}}},
 'kb-p-h118-q4': {'prompt': 'Ein Draht ist rechtwinklig zum Linienzug $abc$ geknickt, $ab = 0.3$ '
                            'm, $bc = 0.4$ m, $ab \\perp bc$. Durch den Draht fliesst ein Strom '
                            'von 2 A von $a$ über $b$ nach $c$; er liegt in einem homogenen '
                            'Magnetfeld der Flussdichte 0.5 T, das senkrecht auf der Ebene des '
                            'Drahtes steht. Wie viele N beträgt die Kraft auf den ganzen Draht? '
                            '(nur Zahl)',
                  'correct_answer': '0.5',
                  'accepted_answers': ['0.5 N'],
                  'explanation': 'Die Kraft auf den geknickten Draht ist gleich der Kraft auf '
                                 'einen geraden Draht von $a$ nach $c$ (wirksame Länge): $ac = '
                                 '\\sqrt{0.3^{2}+0.4^{2}} = 0.5$ m, $F = BIL = 0.5 \\times 2 '
                                 '\\times 0.5 = 0.5$ N. Wer die Kräfte der beiden Stücke einfach '
                                 'addiert, erhält 0.7 N und übersieht, dass sie senkrecht '
                                 'zueinander stehen.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A wire is bent at a right angle to form the '
                                                    'path $abc$, with $ab = 0.3$ m, $bc = 0.4$ m '
                                                    'and $ab \\perp bc$. A current of 2 A flows '
                                                    'from $a$ via $b$ to $c$, and the wire lies in '
                                                    'a uniform magnetic field of 0.5 T '
                                                    'perpendicular to the plane of the wire. What '
                                                    'is the force on the whole wire in N? (number '
                                                    'only)',
                                          'correct_answer': '0.5'},
                                   'fr': {'prompt': 'Un fil est plié à angle droit selon le tracé '
                                                    '$abc$, avec $ab = 0.3$ m, $bc = 0.4$ m et $ab '
                                                    '\\perp bc$. Un courant de 2 A circule de $a$ '
                                                    'vers $c$ en passant par $b$\xa0; le fil est '
                                                    'placé dans un champ magnétique uniforme de '
                                                    '0.5 T perpendiculaire au plan du fil. Combien '
                                                    "de N vaut la force sur l'ensemble du fil\xa0? "
                                                    '(nombre seulement)',
                                          'correct_answer': '0.5'},
                                   'it': {'prompt': 'Un filo è piegato ad angolo retto lungo il '
                                                    'percorso $abc$, con $ab = 0.3$ m, $bc = 0.4$ '
                                                    'm e $ab \\perp bc$. Una corrente di 2 A '
                                                    'scorre da $a$ a $c$ passando per $b$; il filo '
                                                    'si trova in un campo magnetico uniforme di '
                                                    '0.5 T perpendicolare al piano del filo. '
                                                    "Quanti N vale la forza sull'intero filo? "
                                                    '(solo il numero)',
                                          'correct_answer': '0.5'}}},
 'kb-p-h113-q3': {'prompt': 'Im Doppelspaltversuch ist der Spaltabstand $d = 0.30$ mm, der Abstand '
                            'vom Doppelspalt zum Schirm $l = 1.5$ m und die Wellenlänge des '
                            'einfarbigen Lichts 600 nm. Wie viele mm beträgt der Abstand der '
                            'Mitten zweier benachbarter heller Streifen? (nur Zahl)',
                  'correct_answer': '3',
                  'accepted_answers': ['3 mm'],
                  'explanation': '$\\Delta x = \\frac{l\\lambda}{d} = 1.5 \\times 600\\times '
                                 '10^{-9} : (0.30\\times 10^{-3}) = 3\\times 10^{-3}\\,\\text{m} = '
                                 '3$ mm. Rechne alle Einheiten zuerst in m um; wer nm oder mm '
                                 'vergisst, liegt um mehrere Grössenordnungen daneben.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'In a double-slit experiment the slit '
                                                    'separation is $d = 0.30$ mm, the distance '
                                                    'from the double slit to the screen is $l = '
                                                    '1.5$ m and the wavelength of the '
                                                    'monochromatic light is 600 nm. How many mm '
                                                    'apart are the centres of two adjacent bright '
                                                    'fringes? (number only)',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': "Dans une expérience à deux fentes, l'écart "
                                                    'entre les fentes est $d = 0.30$ mm, la '
                                                    "distance de la double fente à l'écran $l = "
                                                    "1.5$ m et la longueur d'onde de la lumière "
                                                    'monochromatique 600 nm. Combien de mm '
                                                    'séparent les centres de deux franges '
                                                    'brillantes voisines\xa0? (nombre seulement)',
                                          'correct_answer': '3'},
                                   'it': {'prompt': 'In un esperimento a doppia fenditura la '
                                                    'distanza tra le fenditure è $d = 0.30$ mm, la '
                                                    'distanza dalla doppia fenditura allo schermo '
                                                    "$l = 1.5$ m e la lunghezza d'onda della luce "
                                                    'monocromatica 600 nm. Quanti mm distano i '
                                                    'centri di due frange chiare vicine? (solo il '
                                                    'numero)',
                                          'correct_answer': '3'}}},
 'kb-m-h193-q1': {'prompt': 'Parabel $y^{2}=8x$. Wie gross ist die $x$-Koordinate des Brennpunkts?',
                  'correct_answer': '2',
                  'accepted_answers': ['x=2'],
                  'explanation': '$2p=8$, $p=4$, der Brennpunkt ist $\\left(\\frac{p}{2}, '
                                 '0\\right)=(2, 0)$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Parabola $y^{2}=8x$. What is the '
                                                    '$x$-coordinate of the focus?',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': "Parabole $y^{2}=8x$. Quelle est l'abscisse du "
                                                    'foyer\xa0?',
                                          'correct_answer': '2'},
                                   'it': {'prompt': "Parabola $y^{2}=8x$. Qual è l'ascissa del "
                                                    'fuoco?',
                                          'correct_answer': '2'}}},
 'kb-m-h176-q2': {'prompt': 'Wie lautet die $x$-Koordinate des Mittelpunkts des Kreises '
                            '$(x-2)^{2}+(y+1)^{2}=25$?',
                  'correct_answer': '2',
                  'accepted_answers': ['x=2'],
                  'explanation': 'In der Normalform $(x-a)^{2}$ ist $a$ die $x$-Koordinate des '
                                 'Mittelpunkts, hier 2.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $x$-coordinate of the centre of '
                                                    'the circle $(x-2)^{2}+(y+1)^{2}=25$?',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': "Quelle est l'abscisse du centre du cercle "
                                                    '$(x-2)^{2}+(y+1)^{2}=25$\xa0?',
                                          'correct_answer': '2'},
                                   'it': {'prompt': "Qual è l'ascissa del centro della "
                                                    'circonferenza $(x-2)^{2}+(y+1)^{2}=25$?',
                                          'correct_answer': '2'}}},
 'kb-m-h177-q2': {'prompt': 'Wie lautet die $x$-Koordinate des Mittelpunkts des Kreises '
                            '$x^{2}+y^{2}-4x+2y-4=0$?',
                  'correct_answer': '2',
                  'accepted_answers': ['x=2'],
                  'explanation': 'Quadratisches Ergänzen ergibt $(x-2)^{2}+(y+1)^{2}=9$; der '
                                 'Mittelpunkt ist $(2, -1)$, seine $x$-Koordinate ist 2.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $x$-coordinate of the centre of '
                                                    'the circle $x^{2}+y^{2}-4x+2y-4=0$?',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': "Quelle est l'abscisse du centre du cercle "
                                                    '$x^{2}+y^{2}-4x+2y-4=0$\xa0?',
                                          'correct_answer': '2'},
                                   'it': {'prompt': "Qual è l'ascissa del centro della "
                                                    'circonferenza $x^{2}+y^{2}-4x+2y-4=0$?',
                                          'correct_answer': '2'}}},
 'kb-m-h172-q1': {'prompt': 'Wie gross ist die $x$-Koordinate des Schnittpunkts der Geraden '
                            '$x+y=5$ und $x-y=1$?',
                  'correct_answer': '3',
                  'accepted_answers': ['x=3'],
                  'explanation': 'Addiert man die Gleichungen, erhält man $2x=6$, also $x=3$. Die '
                                 '$y$-Koordinate ist 2.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $x$-coordinate of the '
                                                    'intersection point of the lines $x+y=5$ and '
                                                    '$x-y=1$?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': "Quelle est l'abscisse du point d'intersection "
                                                    'des droites $x+y=5$ et $x-y=1$\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': "Qual è l'ascissa del punto di intersezione "
                                                    'delle rette $x+y=5$ e $x-y=1$?',
                                          'correct_answer': '3'}}},
 'kb-m-h172-q3': {'prompt': 'Wie gross ist die $x$-Koordinate des Schnittpunkts der Geraden $y=2x$ '
                            'und $y=x+3$?',
                  'correct_answer': '3',
                  'accepted_answers': ['x=3'],
                  'explanation': '$2x=x+3$, also $x=3$ und $y=6$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $x$-coordinate of the '
                                                    'intersection point of the lines $y=2x$ and '
                                                    '$y=x+3$?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': "Quelle est l'abscisse du point d'intersection "
                                                    'des droites $y=2x$ et $y=x+3$\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': "Qual è l'ascissa del punto di intersezione "
                                                    'delle rette $y=2x$ e $y=x+3$?',
                                          'correct_answer': '3'}}},
 'kb-m-h171-q3': {'prompt': 'Wie gross ist die $y$-Koordinate des Schnittpunkts der Geraden '
                            '$3x+4y-12=0$ mit der $y$-Achse?',
                  'correct_answer': '3',
                  'accepted_answers': ['y=3'],
                  'explanation': 'Für $x=0$ ist $4y=12$, also $y=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $y$-coordinate of the point where '
                                                    'the line $3x+4y-12=0$ meets the $y$-axis?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': "Quelle est l'ordonnée du point d'intersection "
                                                    "de la droite $3x+4y-12=0$ avec l'axe des "
                                                    '$y$\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': "Qual è l'ordinata del punto in cui la retta "
                                                    "$3x+4y-12=0$ interseca l'asse $y$?",
                                          'correct_answer': '3'}}},
 'kb-m-h172-q2': {'prompt': 'Wie gross ist die $y$-Koordinate des Schnittpunkts der Geraden '
                            '$2x+y=7$ und $x-y=2$?',
                  'correct_answer': '1',
                  'accepted_answers': ['y=1'],
                  'explanation': 'Addiert man die Gleichungen, erhält man $3x=9$, also $x=3$. '
                                 'Eingesetzt in $x-y=2$ ergibt sich $y=1$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the $y$-coordinate of the '
                                                    'intersection point of the lines $2x+y=7$ and '
                                                    '$x-y=2$?',
                                          'correct_answer': '1'},
                                   'fr': {'prompt': "Quelle est l'ordonnée du point d'intersection "
                                                    'des droites $2x+y=7$ et $x-y=2$\xa0?',
                                          'correct_answer': '1'},
                                   'it': {'prompt': "Qual è l'ordinata del punto di intersezione "
                                                    'delle rette $2x+y=7$ e $x-y=2$?',
                                          'correct_answer': '1'}}},
 'gleichungen-l3-c2': {'prompt': 'Eine Zahl wird verdreifacht und dann um 4 erhöht. Das Ergebnis '
                                 'ist 22. Stelle eine Gleichung auf und löse sie. Was ist die '
                                 'gesuchte Zahl x?',
                       'correct_answer': '6',
                       'accepted_answers': ['x=6'],
                       'explanation': '3·x + 4 = 22 → 3·x = 18 → x = 6.',
                       'subject_id': 'mathematics',
                       'translations': {'en': {'prompt': 'A number is tripled and then increased '
                                                         'by 4. The result is 22. Set up an '
                                                         'equation and solve it. What is the '
                                                         'number x?',
                                               'correct_answer': '6'},
                                        'fr': {'prompt': 'On triple un nombre, puis on lui ajoute '
                                                         '4. Le résultat est 22. Pose une équation '
                                                         'et résous-la. Quel est le nombre x ?',
                                               'correct_answer': '6'},
                                        'it': {'prompt': 'Un numero viene triplicato e poi '
                                                         'aumentato di 4. Il risultato è 22. '
                                                         'Imposta un’equazione e risolvila. Qual è '
                                                         'il numero x?',
                                               'correct_answer': '6'}}},
 'kb-m-h047-q3': {'prompt': 'Vergleiche $\\log_{2}16$ und $\\log_{2}4$: Berechne ihre Differenz.',
                  'correct_answer': '2',
                  'explanation': '$4-2=2$. Die Differenz ist positiv, also ist der erste '
                                 'Logarithmus grösser.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compare $\\log_{2}16$ and $\\log_{2}4$: '
                                                    'calculate their difference.',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': 'Compare $\\log_{2}16$ et $\\log_{2}4$\xa0: '
                                                    'calcule leur différence.',
                                          'correct_answer': '2'},
                                   'it': {'prompt': 'Confronta $\\log_{2}16$ e $\\log_{2}4$: '
                                                    'calcola la loro differenza.',
                                          'correct_answer': '2'}}},
 'kb-m-049-q1': {'prompt': 'Tarif $A$ kostet 20 Fr. Grundgebühr pro Monat plus 0.10 Fr. pro '
                           'Minute, Tarif $B$ hat keine Grundgebühr und kostet 0.20 Fr. pro '
                           'Minute. Bei wie vielen Gesprächsminuten kosten beide gleich viel? (in '
                           'Minuten)',
                 'correct_answer': '200',
                 'accepted_answers': ['200 min', '200 Minuten', 't=200'],
                 'explanation': 'Bei $t$ Minuten gilt $20 + 0.10t = 0.20t$, also $0.10t = 20$ und '
                                '$t = 200$. Probe: $20 + 0.10 \\times 200 = 40$ Fr. und $0.20 '
                                '\\times 200 = 40$ Fr.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Plan $A$ costs a monthly fee of CHF 20 plus '
                                                   'CHF 0.10 a minute; plan $B$ has no monthly fee '
                                                   'and costs CHF 0.20 a minute. For how many '
                                                   'minutes of calls do both cost the same? (in '
                                                   'minutes)',
                                         'correct_answer': '200',
                                         'accepted_answers': ['200 minutes']},
                                  'fr': {'prompt': 'Le tarif $A$ coûte 20 fr. de taxe de base par '
                                                   'mois plus 0.10 fr. par minute\xa0; le tarif '
                                                   "$B$ n'a pas de taxe de base et coûte 0.20 fr. "
                                                   "par minute. Pour combien de minutes d'appel "
                                                   'coûtent-ils autant\xa0? (en minutes)',
                                         'correct_answer': '200',
                                         'accepted_answers': ['200 minutes']},
                                  'it': {'prompt': 'La tariffa $A$ costa 20 fr. di canone mensile '
                                                   'più 0.10 fr. al minuto; la tariffa $B$ non ha '
                                                   'canone e costa 0.20 fr. al minuto. Per quanti '
                                                   'minuti di chiamate costano uguale? (in minuti)',
                                         'correct_answer': '200',
                                         'accepted_answers': ['200 minuti']}}},
 'kb-m-049-q3': {'prompt': 'Mietauto, Tarif $A$: 100 Fr. pro Tag plus 2 Fr. pro km; Tarif $B$: 50 '
                           'Fr. pro Tag plus 3 Fr. pro km. Bei wie vielen km an einem Tag kosten '
                           'beide Tarife gleich viel? (in km)',
                 'correct_answer': '50',
                 'accepted_answers': ['50 km', 'x=50', '50 Kilometer', 'x=50 km'],
                 'explanation': 'Bei $x$ km gilt $100+2x=50+3x$, also $x=50$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Car hire, plan $A$: CHF 100 a day plus CHF 2 '
                                                   'per km; plan $B$: CHF 50 a day plus CHF 3 per '
                                                   'km. For how many km in one day do both plans '
                                                   'cost the same? (in km)',
                                         'correct_answer': '50',
                                         'accepted_answers': ['50 kilometres', '50 kilometers']},
                                  'fr': {'prompt': 'Location de voiture, tarif $A$\xa0: 100 fr. '
                                                   'par jour plus 2 fr. par km\xa0; tarif $B$\xa0: '
                                                   '50 fr. par jour plus 3 fr. par km. Pour '
                                                   'combien de km en un jour les deux tarifs '
                                                   'coûtent-ils autant\xa0? (en km)',
                                         'correct_answer': '50',
                                         'accepted_answers': ['50 kilomètres']},
                                  'it': {'prompt': "Per il noleggio di un'auto, la tariffa $A$ "
                                                   'costa 100 fr. al giorno più 2 fr. al km; la '
                                                   'tariffa $B$ costa 50 fr. al giorno più 3 fr. '
                                                   'al km. Per quanti km in un giorno le due '
                                                   'tariffe costano uguale? (in km)',
                                         'correct_answer': '50',
                                         'accepted_answers': ['50 chilometri']}}},
 'kb-m-h276-q3': {'prompt': 'Eine Firma stellt $x$ Hundert Taschen her, mit $0\\le x\\le 8$. Der '
                            'Gewinn in tausend Franken beträgt $G(x)=-x^{3}+6x^{2}+15x-20$. Bei '
                            'wie vielen Taschen ist der Gewinn am grössten?',
                  'correct_answer': '500',
                  'explanation': "$G'(x)=-3x^{2}+12x+15=-3(x-5)(x+1)$, im erlaubten Bereich 0 nur "
                                 'bei $x=5$. $G(5)=80$ ist grösser als die Randwerte $G(0)=-20$ '
                                 'und $G(8)=-28$. $x=5$ bedeutet 500 Taschen.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A company makes $x$ hundred bags, with $0\\le '
                                                    'x\\le 8$. The profit in thousands of francs '
                                                    'is $G(x)=-x^{3}+6x^{2}+15x-20$. For how many '
                                                    'bags is the profit greatest?',
                                          'correct_answer': '500'},
                                   'fr': {'prompt': 'Une entreprise fabrique $x$ centaines de '
                                                    'sacs, avec $0\\le x\\le 8$. Le bénéfice en '
                                                    'milliers de francs est '
                                                    '$G(x)=-x^{3}+6x^{2}+15x-20$. Pour combien de '
                                                    'sacs le bénéfice est-il maximal\xa0?',
                                          'correct_answer': '500'},
                                   'it': {'prompt': "Un'azienda produce $x$ centinaia di borse, "
                                                    'con $0\\le x\\le 8$. Il guadagno in migliaia '
                                                    'di franchi è $G(x)=-x^{3}+6x^{2}+15x-20$. Per '
                                                    'quante borse il guadagno è massimo?',
                                          'correct_answer': '500'}}},
 'kb-zap-stoa-zap1-2019-9a-v1': {'prompt': 'Teil A ist ein U aus 9 Würfeln: zwei Säulen aus je 4 '
                                           'Würfeln, oben durch 1 Würfel verbunden. Teil B ist ein '
                                           'U aus 8 Würfeln: zwei Säulen aus je 3 Würfeln, unten '
                                           'durch 2 Würfel verbunden. Die beiden Teile werden wie '
                                           'im Bild zur Figur A + B zusammengesteckt: Der Würfel, '
                                           'der die Säulen von A oben verbindet, steckt in der '
                                           'Lücke von B, direkt neben der linken Säule und auf dem '
                                           'Boden von B. Bei wie vielen Würfeln der Figur A + B '
                                           'sind genau drei Seitenflächen (Quadrate) von aussen '
                                           'sichtbar? Die Quadrate auf der Unterseite zählen auch.',
                                 'correct_answer': '3',
                                 'accepted_answers': ['3 Würfel'],
                                 'explanation': 'Ein Würfel zeigt so viele Quadrate, wie ihm '
                                                'Nachbarn fehlen: $6 -$ Anzahl Nachbarn. Genau 3 '
                                                'Nachbarn haben: der mittlere Würfel der linken '
                                                'Säule von B (Nachbarn unten, oben und der '
                                                'Verbindungswürfel von A) und in jeder Säule von A '
                                                'der Würfel auf der Höhe des Bodens von B '
                                                '(Nachbarn oben, unten und der Bodenwürfel von B). '
                                                'Das sind $1 + 2 = 3$ Würfel.',
                                 'subject_id': 'mathematics',
                                 'translations': {'en': {'prompt': 'Part A is a U made of 9 cubes: '
                                                                   'two columns of 4 cubes each, '
                                                                   'joined at the top by 1 cube. '
                                                                   'Part B is a U made of 8 cubes: '
                                                                   'two columns of 3 cubes each, '
                                                                   'joined at the bottom by 2 '
                                                                   'cubes. The two parts are '
                                                                   'fitted together as in the '
                                                                   'picture to form the figure A + '
                                                                   'B: the cube that joins the '
                                                                   'columns of A at the top sits '
                                                                   'in the gap of B, right next to '
                                                                   'the left column and on the '
                                                                   'bottom of B. For how many '
                                                                   'cubes of the figure A + B are '
                                                                   'exactly three faces (squares) '
                                                                   'visible from the outside? The '
                                                                   'squares on the underside count '
                                                                   'too.',
                                                         'correct_answer': '3',
                                                         'accepted_answers': ['3 cubes']},
                                                  'fr': {'prompt': 'La pièce A est un U formé de 9 '
                                                                   'cubes\xa0: deux colonnes de 4 '
                                                                   'cubes chacune, reliées en haut '
                                                                   'par 1 cube. La pièce B est un '
                                                                   'U formé de 8 cubes\xa0: deux '
                                                                   'colonnes de 3 cubes chacune, '
                                                                   'reliées en bas par 2 cubes. On '
                                                                   'assemble les deux pièces comme '
                                                                   "sur l'image pour obtenir la "
                                                                   'figure A + B\xa0: le cube qui '
                                                                   'relie les colonnes de A en '
                                                                   'haut se trouve dans '
                                                                   "l'ouverture de B, juste à côté "
                                                                   'de la colonne de gauche et sur '
                                                                   'le fond de B. Pour combien de '
                                                                   'cubes de la figure A + B '
                                                                   'exactement trois faces '
                                                                   '(carrés) sont-elles visibles '
                                                                   "de l'extérieur\xa0? Les carrés "
                                                                   'du dessous comptent aussi.',
                                                         'correct_answer': '3',
                                                         'accepted_answers': ['3 cubes']},
                                                  'it': {'prompt': 'Il pezzo A è una U formata da '
                                                                   '9 cubetti: due colonne di 4 '
                                                                   'cubetti ciascuna, unite in '
                                                                   'alto da 1 cubetto. Il pezzo B '
                                                                   'è una U formata da 8 cubetti: '
                                                                   'due colonne di 3 cubetti '
                                                                   'ciascuna, unite in basso da 2 '
                                                                   'cubetti. I due pezzi vengono '
                                                                   "incastrati come nell'immagine "
                                                                   'per formare la figura A + B: '
                                                                   'il cubetto che unisce in alto '
                                                                   'le colonne di A si trova '
                                                                   "nell'apertura di B, subito "
                                                                   'accanto alla colonna di '
                                                                   'sinistra e sul fondo di B. Di '
                                                                   'quanti cubetti della figura A '
                                                                   "+ B sono visibili dall'esterno "
                                                                   'esattamente tre facce '
                                                                   '(quadrati)? Contano anche i '
                                                                   'quadrati sul lato inferiore.',
                                                         'correct_answer': '3',
                                                         'accepted_answers': ['3 cubetti']}}},
 'kb-m-h094-q1': {'prompt': 'Ein Boot fährt vom Hafen aus 8 km geradeaus bis zu einer Boje und von '
                            'dort 15 km in eine andere Richtung weiter. Die beiden Fahrstrecken '
                            'schliessen bei der Boje einen Winkel von 60° ein; es gilt $\\cos '
                            '60^{\\circ} = 0.5$. Wie viele Kilometer ist das Boot in Luftlinie vom '
                            'Hafen entfernt?',
                  'correct_answer': '13',
                  'accepted_answers': ['13 km'],
                  'explanation': 'Hafen, Boje und Boot bilden ein Dreieck mit den Seiten 8 km und '
                                 '15 km und dem eingeschlossenen Winkel 60°. Kosinussatz: $d^{2} = '
                                 '8^{2} + 15^{2} - 2\\cdot 8\\cdot 15\\cdot\\cos 60^{\\circ} = 64 '
                                 '+ 225 - 120 = 169$, also $d = 13$ km.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A boat travels 8 km in a straight line from '
                                                    'the harbour to a buoy and from there 15 km in '
                                                    'another direction. The two legs enclose an '
                                                    'angle of 60° at the buoy; $\\cos 60^{\\circ} '
                                                    '= 0.5$. How many kilometres is the boat from '
                                                    'the harbour in a straight line?',
                                          'correct_answer': '13'},
                                   'fr': {'prompt': 'Un bateau parcourt 8 km en ligne droite du '
                                                    "port jusqu'à une bouée, puis 15 km dans une "
                                                    'autre direction. Les deux trajets forment à '
                                                    'la bouée un angle de 60°\xa0; on a $\\cos '
                                                    '60^{\\circ} = 0.5$. À combien de kilomètres '
                                                    'en ligne droite le bateau se trouve-t-il du '
                                                    'port\xa0?',
                                          'correct_answer': '13'},
                                   'it': {'prompt': 'Una barca percorre 8 km in linea retta dal '
                                                    'porto fino a una boa e da lì altri 15 km in '
                                                    "un'altra direzione. I due tratti formano "
                                                    'presso la boa un angolo di 60°; vale $\\cos '
                                                    '60^{\\circ} = 0.5$. A quanti chilometri in '
                                                    'linea retta si trova la barca dal porto?',
                                          'correct_answer': '13'}}},
 'kb-m-p121-q2': {'prompt': 'Runde 6.3 auf Einer.',
                  'correct_answer': '6',
                  'explanation': 'Die Zehntelziffer ist 3, also kleiner als 5: Es wird abgerundet. '
                                 '$6.3 \\approx 6$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Round 6.3 to the nearest whole number.',
                                          'correct_answer': '6'},
                                   'fr': {'prompt': "Arrondis 6.3 à l'unité.",
                                          'correct_answer': '6'},
                                   'it': {'prompt': "Arrotonda 6.3 all'unità.",
                                          'correct_answer': '6'}}},
 'kb-m-p121-q1': {'prompt': 'Runde 3.8 auf Einer.',
                  'correct_answer': '4',
                  'explanation': 'Die Zehntelziffer ist 8, also 5 oder mehr: Es wird aufgerundet. '
                                 '$3.8 \\approx 4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Round 3.8 to the nearest whole number.',
                                          'correct_answer': '4'},
                                   'fr': {'prompt': "Arrondis 3.8 à l'unité.",
                                          'correct_answer': '4'},
                                   'it': {'prompt': "Arrotonda 3.8 all'unità.",
                                          'correct_answer': '4'}}},
 'kb-m-p127-q3': {'prompt': 'Eine achsensymmetrische Figur besteht aus 18 Häuschen. Kein Häuschen '
                            'liegt auf der Spiegelachse. Wie viele Häuschen liegen links von der '
                            'Achse?',
                  'correct_answer': '9',
                  'accepted_answers': ['9 Häuschen'],
                  'explanation': 'Bei einer achsensymmetrischen Figur liegen links und rechts '
                                 'gleich viele Häuschen. $18 : 2 = 9$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'An axially symmetric figure is made of 18 '
                                                    'small squares. No square lies on the line of '
                                                    'symmetry. How many squares lie to the left of '
                                                    'the line?',
                                          'correct_answer': '9',
                                          'accepted_answers': ['9 squares']},
                                   'fr': {'prompt': 'Une figure symétrique par rapport à un axe '
                                                    'est formée de 18 carreaux. Aucun carreau ne '
                                                    "se trouve sur l'axe de symétrie. Combien de "
                                                    "carreaux se trouvent à gauche de l'axe\xa0?",
                                          'correct_answer': '9',
                                          'accepted_answers': ['9 carreaux']},
                                   'it': {'prompt': 'Una figura con un asse di simmetria è formata '
                                                    'da 18 quadretti. Nessun quadretto si trova '
                                                    "sull'asse. Quanti quadretti si trovano a "
                                                    "sinistra dell'asse?",
                                          'correct_answer': '9',
                                          'accepted_answers': ['9 quadretti']}}},
 'kb-m-p003-q4': {'prompt': '5 Kinder stehen in einer Reihe. Luca ist der 5., Lea steht direkt vor '
                            'Luca. Die wievielte ist Lea?',
                  'correct_answer': '4',
                  'accepted_answers': ['die 4.',
                                       'Vierte',
                                       'die Vierte',
                                       '4te',
                                       'die 4te',
                                       '4. Platz',
                                       'Platz 4',
                                       'der 4. Platz'],
                  'explanation': 'Luca ist der 5., direkt vor ihm ist der 4. Platz, $5 - 1 = 4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '5 children stand in a line. Luca is 5th, and '
                                                    'Lea is right in front of Luca. Which position '
                                                    'is Lea in?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['4th',
                                                               'the 4th',
                                                               'fourth',
                                                               'the fourth',
                                                               '4th place',
                                                               'place 4',
                                                               'the 4th place']},
                                   'fr': {'prompt': '5 enfants font la file. Luca est le 5e, Lea '
                                                    'est juste devant Luca. À quel rang est Lea\xa0'
                                                    '?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['4e',
                                                               '4ème',
                                                               'la 4e',
                                                               'quatrième',
                                                               'la quatrième',
                                                               '4e place',
                                                               'place 4',
                                                               'la 4e place']},
                                   'it': {'prompt': '5 bambini sono in fila. Luca è il 5°, Lea è '
                                                    'subito davanti a Luca. In che posizione è '
                                                    'Lea?',
                                          'correct_answer': '4',
                                          'accepted_answers': ['4°',
                                                               '4ª',
                                                               'la 4ª',
                                                               'quarta',
                                                               'la quarta',
                                                               '4° posto',
                                                               'posto 4',
                                                               'il 4° posto']}}},
 'kb-m-085-q2': {'prompt': 'Der Brunnen auf dem Pausenplatz ist der Ursprung, die $x$-Achse zeigt '
                           'nach Osten, die $y$-Achse nach Norden, 1 Einheit entspricht 10 m. Die '
                           'Bibliothek liegt 30 m östlich und 40 m nördlich des Brunnens und hat '
                           'die Koordinaten $(a, b)$. Gib $a$ und $b$ an, durch einen Strichpunkt '
                           'getrennt.',
                 'correct_answer': '3; 4',
                 'accepted_answers': ['3;4',
                                      '3 ; 4',
                                      '3, 4',
                                      '(3; 4)',
                                      '(3;4)',
                                      '(3, 4)',
                                      'a = 3; b = 4',
                                      'a=3;b=4',
                                      'a = 3, b = 4',
                                      '(3|4)',
                                      '3|4'],
                 'explanation': '30 m nach Osten sind $30:10=3$ Einheiten, 40 m nach Norden sind 4 '
                                'Einheiten, also (3, 4).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The fountain in the school playground is the '
                                                   'origin, the positive $x$-axis points east, the '
                                                   'positive $y$-axis points north, and 1 unit '
                                                   'stands for 10 m. The library is 30 m east and '
                                                   '40 m north of the fountain and has coordinates '
                                                   '($a$, $b$). Give $a$ and $b$, separated by a '
                                                   'semicolon.',
                                         'correct_answer': '3; 4',
                                         'accepted_answers': ['3;4',
                                                              '3 ; 4',
                                                              '3, 4',
                                                              '(3; 4)',
                                                              '(3;4)',
                                                              '(3, 4)',
                                                              'a = 3; b = 4',
                                                              'a=3;b=4',
                                                              'a = 3, b = 4']},
                                  'fr': {'prompt': "La fontaine de la cour de l'école est "
                                                   "l'origine, l'axe des $x$ positif pointe vers "
                                                   "l'est, l'axe des $y$ positif vers le nord, et "
                                                   '1 unité représente 10 m. La bibliothèque est à '
                                                   "30 m à l'est et 40 m au nord de la fontaine et "
                                                   'a pour coordonnées ($a$\xa0; $b$). Donne $a$ '
                                                   'et $b$, séparés par un point-virgule.',
                                         'correct_answer': '3; 4',
                                         'accepted_answers': ['3;4',
                                                              '3 ; 4',
                                                              '3, 4',
                                                              '(3; 4)',
                                                              '(3;4)',
                                                              '(3, 4)',
                                                              'a = 3; b = 4',
                                                              'a=3;b=4',
                                                              'a = 3, b = 4']},
                                  'it': {'prompt': 'La fontana del cortile della scuola è '
                                                   "l'origine, l'asse $x$ positivo punta a est, "
                                                   "l'asse $y$ positivo a nord e 1 unità "
                                                   'corrisponde a 10 m. La biblioteca si trova 30 '
                                                   'm a est e 40 m a nord della fontana e ha '
                                                   'coordinate $(a; b)$. Scrivi $a$ e $b$, '
                                                   'separati da un punto e virgola.',
                                         'correct_answer': '3; 4',
                                         'accepted_answers': ['3;4',
                                                              '3 ; 4',
                                                              '3, 4',
                                                              '(3; 4)',
                                                              '(3;4)',
                                                              '(3, 4)',
                                                              'a = 3; b = 4',
                                                              'a=3;b=4',
                                                              'a = 3, b = 4']}}},
 'kb-m-086-q1': {'prompt': 'Der Punkt $A(2, 3)$ wird zuerst um 4 Einheiten nach links und dann um '
                           '1 Einheit nach oben verschoben. Wie lauten die neuen Koordinaten? '
                           '($x$- und $y$-Koordinate, durch ein Semikolon getrennt: $x$; $y$)',
                 'correct_answer': '-2; 4',
                 'accepted_answers': ['-2;4',
                                      '-2 ; 4',
                                      '-2 ;4',
                                      '-2, 4',
                                      '(-2, 4)',
                                      '(-2; 4)',
                                      '(-2;4)',
                                      '(-2|4)',
                                      '-2 4',
                                      "A'(-2; 4)",
                                      "A'(-2|4)"],
                 'explanation': 'Nach links: $x$-Koordinate minus 4, $2-4=-2$; nach oben: '
                                '$y$-Koordinate plus 1, $3+1=4$. Die neuen Koordinaten sind $(-2; '
                                '4)$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The point $A(2, 3)$ is moved 4 units to the '
                                                   'left and then 1 unit up. What are its new '
                                                   'coordinates? ($x$- and $y$-coordinate, '
                                                   'separated by a semicolon: $x$; $y$)',
                                         'correct_answer': '-2; 4'},
                                  'fr': {'prompt': 'Le point $A(2\xa0; 3)$ est translaté de 4 '
                                                   'unités vers la gauche puis de 1 unité vers le '
                                                   'haut. Quelles sont ses nouvelles '
                                                   'coordonnées\xa0? (Abscisse et ordonnée, '
                                                   'séparées par un point-virgule\xa0: $x$\xa0; '
                                                   '$y$)',
                                         'correct_answer': '-2; 4'},
                                  'it': {'prompt': 'Il punto $A(2; 3)$ viene traslato di 4 unità '
                                                   "verso sinistra e poi di 1 unità verso l'alto. "
                                                   'Quali sono le nuove coordinate? (Ascissa e '
                                                   'ordinata, separate da un punto e virgola: $x$; '
                                                   '$y$)',
                                         'correct_answer': '-2; 4'}}},
 'kb-m-168-q1': {'prompt': 'Vereinfache $\\sqrt{(-5)^{2}}$ und $\\left(\\sqrt{7}\\right)^{2}$. (In '
                           'dieser Reihenfolge, durch ein Semikolon getrennt)',
                 'correct_answer': '5; 7',
                 'accepted_answers': ['5;7', '5 ; 7', '5 ;7', '5, 7'],
                 'explanation': '$\\sqrt{(-5)^{2}}=|-5|=5$; $\\left(\\sqrt{7}\\right)^{2}=7$ '
                                '$(7\\ge 0)$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Simplify $\\sqrt{(-5)^{2}}$ and '
                                                   '$\\left(\\sqrt{7}\\right)^{2}$. (In this '
                                                   'order, separated by a semicolon)',
                                         'correct_answer': '5; 7'},
                                  'fr': {'prompt': 'Simplifie $\\sqrt{(-5)^{2}}$ et '
                                                   '$\\left(\\sqrt{7}\\right)^{2}$. (Dans cet '
                                                   'ordre, séparés par un point-virgule)',
                                         'correct_answer': '5; 7'},
                                  'it': {'prompt': 'Semplifica $\\sqrt{(-5)^{2}}$ e '
                                                   '$\\left(\\sqrt{7}\\right)^{2}$. (In '
                                                   "quest'ordine, separati da un punto e virgola)",
                                         'correct_answer': '5; 7'}}},
 'kb-m-195-q3': {'prompt': 'Was ist der kleinste Wert von $x$ in der Funktion $y=\\sqrt{2x-6}$?',
                 'correct_answer': '3',
                 'accepted_answers': ['x=3'],
                 'explanation': 'Unter der Wurzel gilt $2x-6\\ge 0$, also $x\\ge 3$; der kleinste '
                                'Wert ist 3.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the smallest value $x$ can take in the '
                                                   'function $y=\\sqrt{2x-6}$?',
                                         'correct_answer': '3'},
                                  'fr': {'prompt': 'Quelle est la plus petite valeur de $x$ dans '
                                                   'la fonction $y=\\sqrt{2x-6}$\xa0?',
                                         'correct_answer': '3'},
                                  'it': {'prompt': 'Qual è il valore minimo di $x$ nella funzione '
                                                   '$y=\\sqrt{2x-6}$?',
                                         'correct_answer': '3'}}},
 'kb-m-235-q3': {'prompt': 'Bestimme den kleinsten Wert von $y=x^{2}-6x+10$.',
                 'correct_answer': '1',
                 'accepted_answers': ['y=1'],
                 'explanation': 'Quadratische Ergänzung: $y=(x-3)^{2}+1$. Die Parabel ist nach '
                                'oben geöffnet; für $x=3$ ergibt sich der kleinste Wert 1.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Find the minimum value of $y=x^{2}-6x+10$.',
                                         'correct_answer': '1'},
                                  'fr': {'prompt': 'Trouve la valeur minimale de $y=x^{2}-6x+10$.',
                                         'correct_answer': '1'},
                                  'it': {'prompt': 'Trova il valore minimo di $y=x^{2}-6x+10$.',
                                         'correct_answer': '1'}}},
 'kb-p-h050-q1': {'prompt': 'Ein Körper mit der Masse 2 kg wird durch die resultierende Kraft von '
                            '2 m/s auf 6 m/s beschleunigt. Wie viel Arbeit in J verrichtet die '
                            'resultierende Kraft am Körper? (nur Zahl)',
                  'correct_answer': '32',
                  'accepted_answers': ['32 J'],
                  'explanation': 'Nach dem Arbeit-Energie-Satz gilt $W_{\\text{res}} = '
                                 '\\tfrac{1}{2}mv_{2}^{2} - \\tfrac{1}{2}mv_{1}^{2} = 0.5 \\times '
                                 '2 \\times (36 - 4) = 32$ J.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'The net force on an object of mass 2 kg '
                                                    'speeds it up from 2 m/s to 6 m/s. How much '
                                                    'work in J does the net force do on the '
                                                    'object? (number only)',
                                          'correct_answer': '32'},
                                   'fr': {'prompt': "Sous l'action de la force résultante, un "
                                                    'objet de masse 2 kg passe de 2 m/s à 6 m/s. '
                                                    'Quel travail en J la force résultante '
                                                    "effectue-t-elle sur l'objet\xa0? (nombre "
                                                    'seulement)',
                                          'correct_answer': '32'},
                                   'it': {'prompt': 'Per effetto della forza risultante, un corpo '
                                                    'di massa 2 kg passa da 2 m/s a 6 m/s. Quanto '
                                                    'lavoro in J compie la forza risultante sul '
                                                    'corpo? (solo il numero)',
                                          'correct_answer': '32'}}},
 'kb-p-h016-q1': {'prompt': 'Zwei zueinander senkrechte Kräfte haben die Beträge 3 N und 4 N. Wie '
                            'gross ist die resultierende Kraft in N? (nur Zahlenwert)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 N'],
                  'explanation': 'Nach der Parallelogrammregel ist bei senkrechten Kräften $F = '
                                 '\\sqrt{3^{2} + 4^{2}} = 5$ N. $3 + 4 = 7$ N gilt nur, wenn beide '
                                 'Kräfte in dieselbe Richtung wirken.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two perpendicular forces have magnitudes 3 N '
                                                    'and 4 N. What is the magnitude of their '
                                                    'resultant in N? (number only)',
                                          'correct_answer': '5'},
                                   'fr': {'prompt': 'Deux forces perpendiculaires ont pour '
                                                    "intensités 3 N et 4 N. Quelle est l'intensité "
                                                    'de leur résultante, en N\xa0? (valeur '
                                                    'numérique seulement)',
                                          'correct_answer': '5'},
                                   'it': {'prompt': 'Due forze perpendicolari hanno intensità 3 N '
                                                    "e 4 N. Quanto vale in N l'intensità della "
                                                    'risultante? (solo il valore numerico)',
                                          'correct_answer': '5'}}},
 'kb-m-p019-q3': {'prompt': 'In einer Schachtel sind 9 Bonbons. Du legst 4 Bonbons dazu. Wie viele '
                            'Bonbons sind jetzt in der Schachtel?',
                  'correct_answer': '13',
                  'accepted_answers': ['13 Bonbons'],
                  'explanation': 'Du rechnest $9 + 4$. Zuerst auf 10 ergänzen: $9 + 1 = 10$, dann '
                                 'den Rest: $10 + 3 = 13$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'There are 9 sweets in a box. You put in 4 '
                                                    'more sweets. How many sweets are in the box '
                                                    'now?',
                                          'correct_answer': '13',
                                          'accepted_answers': ['13 sweets']},
                                   'fr': {'prompt': 'Il y a 9 bonbons dans une boîte. Tu ajoutes 4 '
                                                    'bonbons. Combien de bonbons y a-t-il '
                                                    'maintenant dans la boîte\xa0?',
                                          'correct_answer': '13',
                                          'accepted_answers': ['13 bonbons']},
                                   'it': {'prompt': 'In una scatola ci sono 9 caramelle. Ne '
                                                    'aggiungi altre 4. Quante caramelle ci sono '
                                                    'adesso nella scatola?',
                                          'correct_answer': '13',
                                          'accepted_answers': ['13 caramelle']}}},
 'kb-m-p218-q3': {'prompt': 'Mama hat 35 Äpfel gekauft und 9 Birnen weniger als Äpfel. Wie viele '
                            'Birnen sind es?',
                  'correct_answer': '26',
                  'accepted_answers': ['26 Birnen'],
                  'explanation': '$35 - 9 = 26$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Mum bought 35 apples and 9 fewer pears than '
                                                    'apples. How many pears are there?',
                                          'correct_answer': '26',
                                          'accepted_answers': ['26 pears']},
                                   'fr': {'prompt': 'Maman a acheté 35 pommes et 9 poires de moins '
                                                    'que de pommes. Combien y a-t-il de poires\xa0'
                                                    '?',
                                          'correct_answer': '26',
                                          'accepted_answers': ['26 poires']},
                                   'it': {'prompt': 'La mamma ha comprato 35 mele e 9 pere in meno '
                                                    'delle mele. Quante sono le pere?',
                                          'correct_answer': '26',
                                          'accepted_answers': ['26 pere']}}},
 'kb-p-h121-q4': {'prompt': 'Ein positiv geladenes Teilchen mit der spezifischen Ladung '
                            '$\\frac{q}{m} = 5\\times 10^{7}$ C/kg tritt im Punkt $P$ der Grenze '
                            'eines homogenen Magnetfelds mit $2\\times 10^{6}$ m/s ins Feld ein; '
                            'seine Geschwindigkeit bildet mit der Grenze einen Winkel von 30° (das '
                            'Feld steht senkrecht auf der Bewegungsebene, auf einer Seite der '
                            'Grenze liegt ein genügend grosses Feldgebiet), $B = 0.1$ T. Wie viele '
                            'm ist der Austrittspunkt von $P$ entfernt? (nur Zahl)',
                  'correct_answer': '0.4',
                  'accepted_answers': ['0.4 m'],
                  'explanation': '$r = \\frac{v}{\\left(\\frac{q}{m}\\right)B} = 2\\times 10^{6} : '
                                 '(5\\times 10^{7} \\times 0.1) = 0.4$ m. Das Teilchen tritt über '
                                 'die Grenze ein und kehrt zu ihr zurück; die Sehne zwischen Ein- '
                                 'und Austrittspunkt ist $2r \\sin 30^{\\circ} = 0.4$ m (bildet '
                                 'die Geschwindigkeit mit der Grenze den Winkel $\\theta$, ist die '
                                 'Sehne $2r \\sin \\theta$, egal zu welcher Seite das Teilchen '
                                 'abgelenkt wird). Wer das Ergebnis $2r$ für senkrechten Eintritt '
                                 'verwendet, erhält 0.8 m.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A positively charged particle with '
                                                    'charge-to-mass ratio $\\frac{q}{m} = 5\\times '
                                                    '10^{7}$ C/kg enters a uniform magnetic field '
                                                    'at point $P$ on its boundary with a speed of '
                                                    '$2\\times 10^{6}$ m/s; its velocity makes an '
                                                    'angle of 30° with the boundary (the field is '
                                                    'perpendicular to the plane of motion, and on '
                                                    'one side of the boundary there is a '
                                                    'sufficiently large field region), $B = 0.1$ '
                                                    'T. How many m from $P$ is the point where it '
                                                    'leaves the field? (number only)',
                                          'correct_answer': '0.4'},
                                   'fr': {'prompt': 'Une particule chargée positivement, de charge '
                                                    'massique $\\frac{q}{m} = 5\\times 10^{7}$ '
                                                    'C/kg, entre dans un champ magnétique uniforme '
                                                    'au point $P$ de sa frontière à $2\\times '
                                                    '10^{6}$ m/s\xa0; sa vitesse fait un angle de '
                                                    '30° avec la frontière (le champ est '
                                                    "perpendiculaire au plan du mouvement, et d'un "
                                                    "côté de la frontière s'étend une région de "
                                                    'champ suffisamment grande), $B = 0.1$ T. À '
                                                    'combien de m de $P$ se trouve le point où '
                                                    'elle sort du champ\xa0? (nombre seulement)',
                                          'correct_answer': '0.4'},
                                   'it': {'prompt': 'Una particella carica positivamente con '
                                                    'rapporto carica-massa $\\frac{q}{m} = '
                                                    '5\\times 10^{7}$ C/kg entra in un campo '
                                                    'magnetico uniforme nel punto $P$ del suo '
                                                    'bordo a $2\\times 10^{6}$ m/s; la sua '
                                                    'velocità forma un angolo di 30° con il bordo '
                                                    '(il campo è perpendicolare al piano del moto '
                                                    "e da un lato del bordo c'è una regione di "
                                                    'campo abbastanza grande), $B = 0.1$ T. A '
                                                    'quanti m da $P$ si trova il punto in cui esce '
                                                    'dal campo? (solo il numero)',
                                          'correct_answer': '0.4'}}},
 'kb-p-h148-q3': {'prompt': 'Die Temperatur einer bestimmten Gasmenge steigt von 27 °C auf 127 °C. '
                            'Auf das Wievielfache steigt die mittlere kinetische Energie der '
                            'Wärmebewegung der Moleküle? (absolute Temperatur $T = t + 273$ K, auf '
                            'zwei Dezimalstellen runden, nur Zahl eingeben)',
                  'correct_answer': '1.33',
                  'explanation': 'Die mittlere kinetische Energie ist proportional zur absoluten '
                                 'Temperatur: $\\frac{127 + 273}{27 + 273} = \\frac{400}{300} '
                                 '\\approx 1.33$. Das Verhältnis der Celsius-Temperaturen '
                                 '$\\frac{127}{27} \\approx 4.7$ ist falsch.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'The temperature of a fixed mass of gas rises '
                                                    'from 27 °C to 127 °C. By what factor does the '
                                                    "average kinetic energy of the molecules' "
                                                    'thermal motion increase? (Absolute '
                                                    'temperature $T = t + 273$ K; round to two '
                                                    'decimal places, enter the number only)',
                                          'correct_answer': '1.33'},
                                   'fr': {'prompt': "La température d'une masse donnée de gaz "
                                                    'passe de 27 °C à 127 °C. Par quel facteur '
                                                    "l'énergie cinétique moyenne de l'agitation "
                                                    'thermique des molécules est-elle '
                                                    'multipliée\xa0? (température absolue $T = t + '
                                                    "273$ K, arrondis à deux décimales, n'indique "
                                                    'que le nombre)',
                                          'correct_answer': '1.33'},
                                   'it': {'prompt': 'La temperatura di una data massa di gas sale '
                                                    'da 27 °C a 127 °C. Per quale fattore viene '
                                                    "moltiplicata l'energia cinetica media del "
                                                    'moto di agitazione termica delle molecole? '
                                                    '(temperatura assoluta $T = t + 273$ K, '
                                                    'arrotonda a due decimali, inserisci solo il '
                                                    'numero)',
                                          'correct_answer': '1.33'}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Westen: 20 m; Norden: 30 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Westen 20 m; Norden 30 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Westen=20; Norden=30'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), '20 m westlich; 30 m nördlich'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), '20 m nach Westen; 30 m nach Norden'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), '20; 30'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), '20 m; 30 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'westlich: 20 m; nördlich: 30 m'),
    ('kb-m-085-q3', ('en',), '20 m west; 30 m north'),
    ('kb-m-085-q3', ('en',), 'West: 20 m; North: 30 m'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'y_max=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'ymax=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'f_max=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'y=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'Maximum=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'Max=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'y_max=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'ymax=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'f_max=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'y=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'Maximum=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'Max=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_res=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_ges=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_R=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_net=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_tot=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_res=5 N/C'),
    ('kb-p-h056-q3', ('de', 'en', 'fr', 'it'), 'E_res=400'),
    ('kb-p-h056-q3', ('de', 'en', 'fr', 'it'), 'E_ges=400'),
    ('kb-p-h056-q3', ('de', 'en', 'fr', 'it'), 'E_net=400'),
    ('kb-p-h056-q3', ('de', 'en', 'fr', 'it'), 'E_tot=400'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F_res=0.5'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F_ges=0.5'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F_net=0.5'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F_total=0.5'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F=0.5'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F_L=0.5'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'Δy=3 mm'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'Δy=3'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'Δx=3 mm'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'Δs=3 mm'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'y=3 mm'),
    ('kb-m-h193-q1', ('de', 'en', 'fr', 'it'), 'x_F=2'),
    ('kb-m-h193-q1', ('de', 'en', 'fr', 'it'), 'x=2'),
    ('kb-m-h176-q2', ('de', 'en', 'fr', 'it'), 'x_M=2'),
    ('kb-m-h177-q2', ('de', 'en', 'fr', 'it'), 'x_M=2'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'x_S=3'),
    ('kb-m-h172-q3', ('de', 'en', 'fr', 'it'), 'x_S=3'),
    ('kb-m-h171-q3', ('de', 'en', 'fr', 'it'), 'y_S=3'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'y_S=1'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 und x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 also x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 and x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 so x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22; x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 et x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 donc x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 e x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 quindi x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22, also x=6'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), 'log_2(16)-log_2(4)=2'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), 'log_2(16)-log_2(4)=4-2=2'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), 'log_2(16)=4; log_2(4)=2; 4-2=2'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), '4-2=2'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), 'log₂(16)-log₂(4)=2'),
    ('kb-m-049-q1', ('de', 'en', 'fr', 'it'), 'for 200 minutes'),
    ('kb-m-049-q3', ('de', 'en', 'fr', 'it'), 'for 50 km'),
    ('kb-m-h276-q3', ('de', 'en', 'fr', 'it'), 'for 500 bags'),
    ('kb-zap-stoa-zap1-2019-9a-v1', ('de', 'en', 'fr', 'it'), 'for 3 cubes'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km from the harbour'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), 'à 13 km du port'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km du port'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), 'a 13 km dal porto'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km dal porto'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km vom Hafen'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km away'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 Einer'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 ones'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 unités'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 unità'),
    ('kb-m-p121-q1', ('de', 'en', 'fr', 'it'), '4 Einer'),
    ('kb-m-p121-q1', ('de', 'en', 'fr', 'it'), '4 ones'),
    ('kb-m-p127-q3', ('de', 'en', 'fr', 'it'), '9 small squares'),
    ('kb-m-p127-q3', ('de', 'en', 'fr', 'it'), '9 squares'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), '4th position'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), 'position 4'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), '4e rang'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), 'rang 4'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), 'quarta posizione'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), 'posizione 4'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), '4th place'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), '4e place'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), '4° posto'),
    ('kb-m-085-q2', ('de', 'en', 'fr', 'it'), 'Osten: 3; Norden: 4'),
    ('kb-m-085-q2', ('de', 'en', 'fr', 'it'), '3; 4'),
    ('kb-m-086-q1', ('de', 'en', 'fr', 'it'), '-2; 4'),
    ('kb-m-168-q1', ('de', 'en', 'fr', 'it'), '5; 7'),
    ('kb-m-195-q3', ('de', 'en', 'fr', 'it'), 'x=3'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y_min=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'f_min=1'),
    ('kb-p-h050-q1', ('de', 'en', 'fr', 'it'), 'W=32'),
    ('kb-p-h016-q1', ('de', 'en', 'fr', 'it'), 'F_res=5'),
    ('kb-m-p019-q3', ('de', 'en', 'fr', 'it'), '13 sweets'),
    ('kb-m-p218-q3', ('de', 'en', 'fr', 'it'), '26 pears'),
    ('kb-p-h121-q4', ('de', 'en', 'fr', 'it'), '0.4 m'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33-mal'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33 mal'),
]

WRONG = [
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Osten: 20 m; Norden: 30 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Osten 20 m; Norden 30 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Osten=20; Norden=30'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Westen: 20 m; Süden: 30 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Norden: 20 m; Westen: 30 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), '20 m östlich; 30 m nördlich'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), '20 m nach Osten; 30 m nach Norden'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), 'Westen: 30 m; Norden: 20 m'),
    ('kb-m-085-q3', ('de', 'en', 'fr', 'it'), '20 m nördlich; 30 m westlich'),
    ('kb-m-085-q3', ('en',), '20 m east; 30 m north'),
    ('kb-m-085-q3', ('en',), 'East: 20 m; North: 30 m'),
    ('kb-m-085-q3', ('en',), '20 m north; 30 m west'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'y_min=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'x_max=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'f_min=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'Min=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'y_min=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'x_max=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'f_min=5'),
    ('kb-m-h034-q3', ('de', 'en', 'fr', 'it'), 'Min=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_A=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_B=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_1=5'),
    ('kb-p-h056-q2', ('de', 'en', 'fr', 'it'), 'E_res=5 N'),
    ('kb-p-h056-q3', ('de', 'en', 'fr', 'it'), 'E_A=400'),
    ('kb-p-h056-q3', ('de', 'en', 'fr', 'it'), 'E_1=400'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F_ab=0.5'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'F_bc=0.5'),
    ('kb-p-h118-q4', ('de', 'en', 'fr', 'it'), 'E_res=0.5'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'd=3'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'Δy=3 m'),
    ('kb-p-h113-q3', ('de', 'en', 'fr', 'it'), 'd=3 mm'),
    ('kb-m-h193-q1', ('de', 'en', 'fr', 'it'), 'y_F=2'),
    ('kb-m-h193-q1', ('de', 'en', 'fr', 'it'), 'x_S=2'),
    ('kb-m-h193-q1', ('de', 'en', 'fr', 'it'), 'x_M=2'),
    ('kb-m-h176-q2', ('de', 'en', 'fr', 'it'), 'y_M=2'),
    ('kb-m-h176-q2', ('de', 'en', 'fr', 'it'), 'x_S=2'),
    ('kb-m-h177-q2', ('de', 'en', 'fr', 'it'), 'y_M=2'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'y_S=3'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'x_F=3'),
    ('kb-m-h172-q3', ('de', 'en', 'fr', 'it'), 'y_S=3'),
    ('kb-m-h171-q3', ('de', 'en', 'fr', 'it'), 'x_S=3'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x_S=1'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 und x=7'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+5=22 und x=6'),
    ('gleichungen-l3-c2', ('de', 'en', 'fr', 'it'), '3x+4=22 also x=7'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), 'log_2(16)-log_2(8)=2'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), 'log_2(16)=4; log_2(4)=3; 4-2=2'),
    ('kb-m-h047-q3', ('de', 'en', 'fr', 'it'), 'log_2(16)-log_2(4)=3'),
    ('kb-m-049-q1', ('de', 'en', 'fr', 'it'), 'after 200 minutes'),
    ('kb-m-049-q1', ('de', 'en', 'fr', 'it'), 'for 200 hours'),
    ('kb-m-049-q3', ('de', 'en', 'fr', 'it'), 'for 50 m'),
    ('kb-m-h276-q3', ('de', 'en', 'fr', 'it'), 'for 500 boxes'),
    ('kb-zap-stoa-zap1-2019-9a-v1', ('de', 'en', 'fr', 'it'), 'for 3 edges'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km from the buoy'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), 'à 13 km de la bouée'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km from the lighthouse'),
    ('kb-m-h094-q1', ('de', 'en', 'fr', 'it'), '13 km de la bouée'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 Zehner'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 tens'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 Zehntel'),
    ('kb-m-p121-q2', ('de', 'en', 'fr', 'it'), '6 tenths'),
    ('kb-m-p121-q1', ('de', 'en', 'fr', 'it'), '4 Zehner'),
    ('kb-m-p121-q1', ('de', 'en', 'fr', 'it'), '4 Zehntel'),
    ('kb-m-p127-q3', ('de', 'en', 'fr', 'it'), '9 big squares'),
    ('kb-m-p127-q3', ('de', 'en', 'fr', 'it'), '9 small triangles'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), '5th position'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), 'position 5'),
    ('kb-m-p003-q4', ('de', 'en', 'fr', 'it'), '3e rang'),
    ('kb-m-085-q2', ('de', 'en', 'fr', 'it'), 'Norden: 3; Osten: 4'),
    ('kb-m-086-q1', ('de', 'en', 'fr', 'it'), 'links: -2; oben: 4'),
    ('kb-m-168-q1', ('de', 'en', 'fr', 'it'), 'links: 5; rechts: 7'),
    ('kb-m-168-q1', ('de', 'en', 'fr', 'it'), 'rechts: 5; links: 7'),
    ('kb-m-195-q3', ('de', 'en', 'fr', 'it'), 'y_min=3'),
    ('kb-m-195-q3', ('de', 'en', 'fr', 'it'), 'f_min=3'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y_max=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'x_min=1'),
    ('kb-p-h050-q1', ('de', 'en', 'fr', 'it'), 'a_res=32'),
    ('kb-p-h050-q1', ('de', 'en', 'fr', 'it'), 'U_ges=32'),
    ('kb-p-h050-q1', ('de', 'en', 'fr', 'it'), 'F_res=32'),
    ('kb-p-h016-q1', ('de', 'en', 'fr', 'it'), 'F_1=5'),
    ('kb-p-h016-q1', ('de', 'en', 'fr', 'it'), 'F_2=5'),
    ('kb-m-p019-q3', ('de', 'en', 'fr', 'it'), '13 more sweets'),
    ('kb-m-p218-q3', ('de', 'en', 'fr', 'it'), '26 fewer pears'),
    ('kb-p-h121-q4', ('de', 'en', 'fr', 'it'), '0.4 m du champ'),
    ('kb-p-h121-q4', ('de', 'en', 'fr', 'it'), '0.4 m dal campo'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.34-mal'),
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
        "Westen: 20 m; " * 200 + "Norden: 30 m",
        "20 m westlich " * 200 + "; 30 m",
        "log_2(16)=4; " * 200 + "4-2=2",
        "log_2(16)" + "-log_2(4)" * 300 + "=2",
        "log_999(999999999)-log_2(4)=2",
        "3x+4=22" + " und x=6" * 300,
        "13 km " + "from the " * 200 + "harbour",
        "9 " + "small " * 200 + "squares",
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

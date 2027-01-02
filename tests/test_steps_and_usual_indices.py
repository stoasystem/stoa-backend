"""The steps to a value in the letters of the prompt, the usual index of a quantity and its words
(stoa-backend#772, the sixteenth batch of the second review)."""

import pytest

from stoa.services.answer_judging import judge_challenge
from stoa.services.exercise_localization import localized

EXERCISES = {'kb-p-073-q3': {'prompt': '$R_{1} = 6$ Ω und $R_{2} = 12$ Ω sind parallel an eine Spannungsquelle '
                           'von 6 V angeschlossen. Wie gross ist der Strom in der Hauptleitung in '
                           'A? (nur Zahl)',
                 'correct_answer': '1.5',
                 'accepted_answers': ['1.5 A'],
                 'explanation': '$I_{1} = 6 : 6 = 1$ A, $I_{2} = 6 : 12 = 0.5$ A, in der '
                                'Hauptleitung $I = 1.5$ A.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': '$R_{1} = 6$ Ω and $R_{2} = 12$ Ω are connected '
                                                   'in parallel to a 6 V supply. What is the '
                                                   'current in the main line in A? (number only)',
                                         'correct_answer': '1.5'},
                                  'fr': {'prompt': '$R_{1} = 6$ Ω et $R_{2} = 12$ Ω sont montées '
                                                   'en parallèle sur une source de 6 V. Quelle est '
                                                   "l'intensité du courant dans la branche "
                                                   'principale en A\xa0? (nombre seulement)',
                                         'correct_answer': '1.5'},
                                  'it': {'prompt': '$R_{1} = 6$ Ω e $R_{2} = 12$ Ω sono collegate '
                                                   'in parallelo a una sorgente da 6 V. Qual è la '
                                                   'corrente nel ramo principale in A? (solo il '
                                                   'numero)',
                                         'correct_answer': '1.5'}}},
 'kb-p-h097-q2': {'prompt': 'Eine Person der Masse 50 kg steht ruhig auf reibungsfreiem Eis und '
                            'wirft einen Gegenstand der Masse 2 kg waagrecht nach vorn; der '
                            'Gegenstand hat gegenüber dem Boden die Geschwindigkeit 10 m/s. Wie '
                            'viele m/s beträgt der Betrag der Rückstossgeschwindigkeit der Person '
                            '(ohne Gegenstand)? (nur Zahl)',
                  'correct_answer': '0.4',
                  'accepted_answers': ['0.4 m/s', '2/5'],
                  'explanation': 'In waagrechter Richtung bleibt der Impuls des Systems erhalten: '
                                 '$0 = 2 \\times 10 - 50v$, $v = 0.4$ m/s, entgegen der Richtung '
                                 'des Gegenstands.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A person of mass 50 kg stands still on '
                                                    'frictionless ice and throws an object of mass '
                                                    '2 kg horizontally forwards; the object moves '
                                                    'at 10 m/s relative to the ground. How many '
                                                    "m/s is the person's recoil speed (without the "
                                                    'object)? (number only)',
                                          'correct_answer': '0.4'},
                                   'fr': {'prompt': 'Une personne de 50 kg se tient immobile sur '
                                                    'une glace sans frottement et lance '
                                                    "horizontalement vers l'avant un objet de 2 "
                                                    "kg\xa0; l'objet a une vitesse de 10 m/s par "
                                                    'rapport au sol. Combien de m/s vaut la '
                                                    'vitesse de recul de la personne (sans '
                                                    "l'objet)\xa0? (nombre seulement)",
                                          'correct_answer': '0.4'},
                                   'it': {'prompt': 'Una persona di massa 50 kg sta ferma su '
                                                    'ghiaccio senza attrito e lancia '
                                                    'orizzontalmente in avanti un oggetto di massa '
                                                    "2 kg; l'oggetto ha una velocità di 10 m/s "
                                                    'rispetto al suolo. Quanti m/s vale la '
                                                    'velocità di rinculo della persona (senza '
                                                    "l'oggetto)? (solo il numero)",
                                          'correct_answer': '0.4'}}},
 'kb-p-h139-q3': {'prompt': 'Im Abstimmkreis eines Radios bleibt die Induktivität $L$ gleich. Bei '
                            'einer Kapazität von 200 pF empfängt man einen Sender mit der Frequenz '
                            '$f$. Auf wie viele pF muss man die Kapazität einstellen, um einen '
                            'Sender mit der Frequenz $2f$ zu empfangen? (nur Zahl eingeben)',
                  'correct_answer': '50',
                  'accepted_answers': ['50 pF'],
                  'explanation': '$f = \\frac{1}{2\\pi \\sqrt{LC}}$, $f$ ist umgekehrt '
                                 'proportional zu $\\sqrt{C}$. Soll $f$ doppelt so gross werden, '
                                 'muss $C$ auf $\\frac{1}{4}$ sinken: $C = \\frac{200}{4} = 50$ '
                                 'pF. Wer nur durch 2 teilt, erhält 100 pF.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': "In a radio's tuning circuit the inductance "
                                                    '$L$ stays the same. With a capacitance of 200 '
                                                    'pF it receives a station of frequency $f$. To '
                                                    'what value in pF must the capacitance be set '
                                                    'to receive a station of frequency $2f$? '
                                                    '(enter the number only)',
                                          'correct_answer': '50'},
                                   'fr': {'prompt': "Dans le circuit d'accord d'une radio, "
                                                    "l'inductance $L$ reste la même. Avec une "
                                                    'capacité de 200 pF, on reçoit une station de '
                                                    'fréquence $f$. À combien de pF faut-il régler '
                                                    'la capacité pour recevoir une station de '
                                                    "fréquence $2f$\xa0? (n'indique que le nombre)",
                                          'correct_answer': '50'},
                                   'it': {'prompt': 'Nel circuito di sintonia di una radio '
                                                    "l'induttanza $L$ resta uguale. Con una "
                                                    'capacità di 200 pF si riceve una stazione di '
                                                    'frequenza $f$. A quanti pF bisogna regolare '
                                                    'la capacità per ricevere una stazione di '
                                                    'frequenza $2f$? (inserisci solo il numero)',
                                          'correct_answer': '50'}}},
 'kb-m-162-q4': {'prompt': 'Vereinfache zuerst und berechne dann: '
                           '$\\left(a+2-\\frac{5}{a-2}\\right) : \\left(\\frac{a-3}{2a-4}\\right)$ '
                           'für $a=1$.',
                 'correct_answer': '8',
                 'explanation': 'Die Klammer ergibt $\\frac{a^{2}-9}{a-2}$; durch '
                                '$\\frac{a-3}{2(a-2)}$ dividiert ergibt das $2(a+3)$, für $a=1$ '
                                'also 8.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Simplify first, then evaluate: '
                                                   '$\\left(a+2-\\frac{5}{a-2}\\right) \\div '
                                                   '\\left(\\frac{a-3}{2a-4}\\right)$ for $a=1$.',
                                         'correct_answer': '8'},
                                  'fr': {'prompt': "Simplifie d'abord, puis calcule\xa0: "
                                                   '$\\left(a+2-\\frac{5}{a-2}\\right) : '
                                                   '\\left(\\frac{a-3}{2a-4}\\right)$ pour $a=1$.',
                                         'correct_answer': '8'},
                                  'it': {'prompt': 'Prima semplifica, poi calcola '
                                                   '$\\left(a+2-\\frac{5}{a-2}\\right) : '
                                                   '\\left(\\frac{a-3}{2a-4}\\right)$ per $a=1$.',
                                         'correct_answer': '8'}}},
 'kb-m-069-q3': {'prompt': '$a\\parallel b$, die Gerade $c$ schneidet $a$ und $b$. $\\angle 1$ und '
                           '$\\angle 2$ sind Nachbarwinkel, $\\angle 1=2x+20^{\\circ}$ und '
                           '$\\angle 2=3x-10^{\\circ}$. Wie viele Grad misst $\\angle 1$?',
                 'correct_answer': '88',
                 'accepted_answers': ['88°', '88 °', '∠1=88°', '∠1=88'],
                 'explanation': 'Nachbarwinkel ergeben zusammen 180°: $2x+20+3x-10=180$, $x=34$, '
                                '$\\angle 1=2\\times 34+20=88^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$a\\parallel b$ and line $c$ cuts $a$ and $b$. '
                                                   '$\\angle 1$ and $\\angle 2$ are co-interior '
                                                   'angles, $\\angle 1=2x+20^{\\circ}$ and '
                                                   '$\\angle 2=3x-10^{\\circ}$. How many degrees '
                                                   'is $\\angle 1$?',
                                         'correct_answer': '88'},
                                  'fr': {'prompt': '$a\\parallel b$ et la droite $c$ coupe $a$ et '
                                                   '$b$. $\\angle 1$ et $\\angle 2$ sont des '
                                                   'angles intérieurs du même côté, $\\angle '
                                                   '1=2x+20^{\\circ}$ et $\\angle '
                                                   '2=3x-10^{\\circ}$. Combien de degrés mesure '
                                                   '$\\angle 1$\xa0?',
                                         'correct_answer': '88'},
                                  'it': {'prompt': '$a\\parallel b$ e la retta $c$ taglia $a$ e '
                                                   '$b$. $\\angle 1$ e $\\angle 2$ sono angoli '
                                                   'coniugati interni, $\\angle 1=2x+20^{\\circ}$ '
                                                   'e $\\angle 2=3x-10^{\\circ}$. Quanti gradi '
                                                   'misura $\\angle 1$?',
                                         'correct_answer': '88'}}},
 'kb-m-278-q3': {'prompt': 'Im rechtwinkligen Dreieck $ABC$ ist $\\angle C=90^{\\circ}$, $BC=6$, '
                           '$\\tan A=\\frac{3}{4}$. Berechne die Längen von $AC$ und $AB$. (In '
                           'dieser Reihenfolge, durch ein Semikolon getrennt)',
                 'correct_answer': '8; 10',
                 'accepted_answers': ['8;10',
                                      '8 ; 10',
                                      '8 ;10',
                                      '8, 10',
                                      '8 10',
                                      'AC=8, AB=10',
                                      'AC=8,AB=10',
                                      'AC=8; AB=10',
                                      'AC=8;AB=10'],
                 'explanation': 'Aus $\\tan A=\\frac{BC}{AC}=\\frac{3}{4}$ folgt $AC=8$; nach dem '
                                'Satz des Pythagoras ist $AB=\\sqrt{36+64}=10$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the right-angled triangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=6$, $\\tan '
                                                   'A=\\frac{3}{4}$. Find the lengths of $AC$ and '
                                                   '$AB$. (In this order, separated by a '
                                                   'semicolon)',
                                         'correct_answer': '8; 10'},
                                  'fr': {'prompt': 'Dans le triangle rectangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=6$, $\\tan '
                                                   'A=\\frac{3}{4}$. Calcule les longueurs $AC$ et '
                                                   '$AB$. (Dans cet ordre, séparées par un '
                                                   'point-virgule)',
                                         'correct_answer': '8; 10'},
                                  'it': {'prompt': 'Nel triangolo rettangolo $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=6$, $\\tan '
                                                   'A=\\frac{3}{4}$. Calcola le lunghezze di $AC$ '
                                                   "e $AB$. (In quest'ordine, separate da un punto "
                                                   'e virgola)',
                                         'correct_answer': '8; 10'}}},
 'kb-m-h182-q1': {'prompt': 'Eine kreisförmige Bewässerungsfläche hat ihren Mittelpunkt im '
                            'Ursprung und den Radius 10. Eine gerade Leitung verläuft entlang der '
                            'Geraden $3x+4y=30$. Wie gross ist der Abstand des Mittelpunkts von '
                            'der Leitung?',
                  'correct_answer': '6',
                  'explanation': 'Abstand vom Ursprung zur Geraden $3x+4y-30=0$: $d=|3\\cdot '
                                 '0+4\\cdot 0-30|/\\sqrt{3^{2}+4^{2}}=\\frac{30}{5}=6$. Das ist '
                                 'kleiner als der Radius 10, also führt die Leitung durch die '
                                 'Fläche.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A circular irrigation area has its centre at '
                                                    'the origin and radius 10. A straight pipe '
                                                    'runs along the line $3x+4y=30$. What is the '
                                                    'distance from the centre to the pipe?',
                                          'correct_answer': '6'},
                                   'fr': {'prompt': "Une zone d'arrosage circulaire a son centre à "
                                                    "l'origine et un rayon de 10. Une conduite "
                                                    'rectiligne suit la droite $3x+4y=30$. Quelle '
                                                    'est la distance du centre à la conduite\xa0?',
                                          'correct_answer': '6'},
                                   'it': {'prompt': "Una zona d'irrigazione circolare ha il centro "
                                                    "nell'origine e raggio 10. Una condotta "
                                                    'rettilinea segue la retta $3x+4y=30$. Quanto '
                                                    'dista il centro dalla condotta?',
                                          'correct_answer': '6'}}},
 'kb-m-h163-q1': {'prompt': 'Ebene $x+2y+2z-6=0$. Wie gross ist der Abstand des Punktes (1, 1, 1) '
                            'von der Ebene? Gib den exakten Wert an.',
                  'correct_answer': '1/3',
                  'accepted_answers': ['d=1/3'],
                  'explanation': 'Zähler $|1+2+2-6|=1$, Nenner $\\sqrt{1+4+4}=3$, der Abstand ist '
                                 '$\\frac{1}{3}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Plane $x+2y+2z-6=0$. What is the distance '
                                                    'from the point (1, 1, 1) to the plane? Give '
                                                    'the exact value.',
                                          'correct_answer': '1/3'},
                                   'fr': {'prompt': 'Plan $x+2y+2z-6=0$. Quelle est la distance du '
                                                    'point (1\xa0; 1\xa0; 1) au plan\xa0? Donne la '
                                                    'valeur exacte.',
                                          'correct_answer': '1/3'},
                                   'it': {'prompt': 'Piano $x+2y+2z-6=0$. Qual è la distanza del '
                                                    'punto (1; 1; 1) dal piano? Indica il valore '
                                                    'esatto.',
                                          'correct_answer': '1/3'}}},
 'kb-m-h185-q2': {'prompt': 'Ellipse mit $a=5$, $c=3$. Wie gross ist die Exzentrizität?',
                  'correct_answer': '3/5',
                  'accepted_answers': ['0.6', 'e=3/5', 'e=0.6'],
                  'explanation': 'Exzentrizität $e=\\frac{c}{a}=\\frac{3}{5}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'An ellipse has $a=5$, $c=3$. What is its '
                                                    'eccentricity?',
                                          'correct_answer': '3/5'},
                                   'fr': {'prompt': 'Ellipse avec $a=5$, $c=3$. Quelle est son '
                                                    'excentricité\xa0?',
                                          'correct_answer': '3/5'},
                                   'it': {'prompt': 'Ellisse con $a=5$, $c=3$. Quanto vale '
                                                    "l'eccentricità?",
                                          'correct_answer': '3/5'}}},
 'kb-m-h226-q2': {'prompt': '$f(x)=x^{2}-4x+1$. Wie gross ist der kleinste Wert von $f$?',
                  'correct_answer': '-3',
                  'explanation': "$f'(x)=2x-4=0$ ergibt $x=2$. Links davon ist $f'<0$, rechts "
                                 "davon $f'>0$, also hat $f$ bei $x=2$ sein Minimum: "
                                 '$f(2)=4-8+1=-3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{2}-4x+1$. What is the smallest value '
                                                    'of $f$?',
                                          'correct_answer': '-3'},
                                   'fr': {'prompt': '$f(x)=x^{2}-4x+1$. Quelle est la plus petite '
                                                    'valeur de $f$\xa0?',
                                          'correct_answer': '-3'},
                                   'it': {'prompt': '$f(x)=x^{2}-4x+1$. Qual è il valore minimo di '
                                                    '$f$?',
                                          'correct_answer': '-3'}}},
 'kb-p-h101-q1': {'prompt': 'Ein Fadenpendel der Länge 1.00 m schwingt mit kleinem '
                            'Ausschlagwinkel; die Fallbeschleunigung ist $g = 10$ m/s², nimm '
                            '$\\pi^{2} = 10$. Wie gross ist seine Periode in s? (Nur den '
                            'Zahlenwert eingeben)',
                  'correct_answer': '2',
                  'accepted_answers': ['2 s'],
                  'explanation': '$T = 2\\pi \\sqrt{\\frac{l}{g}} = 2\\pi \\sqrt{\\frac{1}{10}}$. '
                                 'Mit $\\pi = \\sqrt{10}$ folgt $T = 2\\sqrt{10} \\times '
                                 '\\sqrt{\\frac{1}{10}} = 2$ s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A simple pendulum of length 1.00 m swings '
                                                    'through a small angle; the local '
                                                    'gravitational acceleration is $g = 10$ m/s², '
                                                    'take $\\pi^{2} = 10$. What is its period in '
                                                    's? (Enter the number only)',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': 'Un pendule simple de longueur 1.00 m oscille '
                                                    "avec un petit angle\xa0; l'accélération de la "
                                                    'pesanteur vaut $g = 10$ m/s², prends '
                                                    '$\\pi^{2} = 10$. Quelle est sa période en '
                                                    's\xa0? (Saisis uniquement la valeur '
                                                    'numérique)',
                                          'correct_answer': '2'},
                                   'it': {'prompt': 'Un pendolo semplice di lunghezza 1.00 m '
                                                    'oscilla con un piccolo angolo; '
                                                    "l'accelerazione di gravità è $g = 10$ m/s², "
                                                    'prendi $\\pi^{2} = 10$. Qual è il suo periodo '
                                                    'in s? (Inserisci solo il valore numerico)',
                                          'correct_answer': '2'}}},
 'kb-m-h164-q2': {'prompt': 'Wie gross ist der Abstand des Punktes (0, 0, 2) von der Ebene $z=0$?',
                  'correct_answer': '2',
                  'explanation': 'Die Ebene $z=0$ ist die xy-Ebene; die Höhe des Punktes ist der '
                                 'Abstand 2.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the distance from the point (0, 0, 2) '
                                                    'to the plane $z=0$?',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': 'Quelle est la distance du point (0\xa0; 0\xa0'
                                                    '; 2) au plan $z=0$\xa0?',
                                          'correct_answer': '2'},
                                   'it': {'prompt': 'Qual è la distanza del punto (0; 0; 2) dal '
                                                    'piano $z=0$?',
                                          'correct_answer': '2'}}},
 'kb-m-h179-q1': {'prompt': 'Kreis $x^{2}+y^{2}=25$, Gerade $x=3$. Wie gross ist der Abstand des '
                            'Mittelpunkts von der Geraden?',
                  'correct_answer': '3',
                  'accepted_answers': ['d=3'],
                  'explanation': 'Der Mittelpunkt ist der Ursprung; sein Abstand von der Geraden '
                                 '$x=3$ ist 3.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Circle $x^{2}+y^{2}=25$, line $x=3$. What is '
                                                    'the distance from the centre to the line?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': 'Cercle $x^{2}+y^{2}=25$, droite $x=3$. Quelle '
                                                    'est la distance du centre à la droite\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': 'Circonferenza $x^{2}+y^{2}=25$, retta $x=3$. '
                                                    'Quanto dista il centro dalla retta?',
                                          'correct_answer': '3'}}},
 'kb-m-h154-q1': {'prompt': '$A(0, 0, 0)$, $B(2, 3, 6)$. Wie lang ist $AB$?',
                  'correct_answer': '7',
                  'explanation': '$\\sqrt{4+9+36}=\\sqrt{49}=7$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$A(0, 0, 0)$, $B(2, 3, 6)$. What is the '
                                                    'length of $AB$?',
                                          'correct_answer': '7'},
                                   'fr': {'prompt': '$A(0 ; 0 ; 0)$, $B(2 ; 3 ; 6)$. Quelle est la '
                                                    'longueur de $AB$\xa0?',
                                          'correct_answer': '7'},
                                   'it': {'prompt': '$A(0; 0; 0)$, $B(2; 3; 6)$. Quanto è lungo '
                                                    '$AB$?',
                                          'correct_answer': '7'}}},
 'kb-m-027-q1': {'prompt': 'Schreib «die Differenz aus dem Doppelten von $x$ und 5» als Term.',
                 'correct_answer': '2x-5',
                 'accepted_answers': ['2*x-5',
                                      '-5+2x',
                                      '2·x-5',
                                      '2×x-5',
                                      '-5+2·x',
                                      '-5+2*x',
                                      '-5+2×x'],
                 'explanation': 'Das Doppelte von $x$ ist $2x$, die Differenz mit 5 ist $2x-5$ '
                                '(das Doppelte von $x$ ist der Minuend).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write "the difference between twice $x$ and 5" '
                                                   'as an expression.',
                                         'correct_answer': '2x-5',
                                         'accepted_answers': ['2*x-5', '-5+2x']},
                                  'fr': {'prompt': 'Écris « la différence entre le double de $x$ '
                                                   "et 5 » sous forme d'expression.",
                                         'correct_answer': '2x-5',
                                         'accepted_answers': ['2*x-5', '-5+2x']},
                                  'it': {'prompt': 'Scrivi «la differenza tra il doppio di $x$ e '
                                                   '5» come espressione.',
                                         'correct_answer': '2x-5',
                                         'accepted_answers': ['2*x-5', '-5+2x']}}},
 'zap-stoa-zap1-2024-2b-v1': {'prompt': 'Gegeben sind die Punkte $A(6/2)$, $B(9/4)$ und $C(4/5)$. '
                                        'Das Dreieck $ABC$ soll mit einem vierten Punkt $D$ zu '
                                        'einem Parallelogramm ergänzt werden. Dafür gibt es drei '
                                        'Möglichkeiten.\n'
                                        '\n'
                                        'Gib von den drei möglichen Punkten $D$ denjenigen mit der '
                                        'grössten y-Koordinate an, in der Form (x/y).',
                              'correct_answer': '(7/7)',
                              'accepted_answers': ['7/7',
                                                   '(7|7)',
                                                   '7|7',
                                                   '(7;7)',
                                                   '(7, 7)',
                                                   'D(7/7)',
                                                   'D(7|7)',
                                                   'D(7; 7)',
                                                   'D(7, 7)',
                                                   'D=(7/7)',
                                                   '(7,7)',
                                                   'D=(7|7)',
                                                   'D(7,7)'],
                              'explanation': 'Für ein Parallelogramm gilt zum Beispiel $D = B + C '
                                             '- A$ (Verschiebung von $A$ nach $B$ auch von $C$ '
                                             'aus).\n'
                                             'Die drei Möglichkeiten: $A + B - C = (11/1)$, $A + C '
                                             '- B = (1/3)$, $B + C - A = (7/7)$.\n'
                                             'Die grösste y-Koordinate hat $(7/7)$.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'The points $A(6, 2)$, $B(9, 4)$ '
                                                                'and $C(4, 5)$ are given. The '
                                                                'triangle $ABC$ is to be completed '
                                                                'into a parallelogram with a '
                                                                'fourth point $D$. There are three '
                                                                'ways to do this.\n'
                                                                '\n'
                                                                'Of the three possible points $D$, '
                                                                'give the one with the largest '
                                                                'y-coordinate, in the form (x, y).',
                                                      'correct_answer': '(7, 7)',
                                                      'accepted_answers': ['(7|7)',
                                                                           '7|7',
                                                                           '(7;7)',
                                                                           'D(7|7)',
                                                                           'D(7; 7)',
                                                                           'D(7, 7)',
                                                                           '(7,7)',
                                                                           'D(7,7)',
                                                                           '7, 7',
                                                                           'D=(7, 7)']},
                                               'fr': {'prompt': 'On donne les points $A(6 ; 2)$, '
                                                                '$B(9 ; 4)$ et $C(4 ; 5)$. Le '
                                                                'triangle $ABC$ doit être complété '
                                                                'par un quatrième point $D$ pour '
                                                                'former un parallélogramme. Il y a '
                                                                'trois possibilités.\n'
                                                                '\n'
                                                                'Parmi les trois points $D$ '
                                                                'possibles, indique celui qui a la '
                                                                'plus grande coordonnée y, sous la '
                                                                'forme (x\xa0; y).',
                                                      'correct_answer': '(7 ; 7)',
                                                      'accepted_answers': ['(7|7)',
                                                                           '7|7',
                                                                           '(7;7)',
                                                                           '(7, 7)',
                                                                           'D(7|7)',
                                                                           'D(7; 7)',
                                                                           'D(7, 7)',
                                                                           'D(7,7)',
                                                                           '7; 7',
                                                                           'D=(7; 7)']},
                                               'it': {'prompt': 'Sono dati i punti $A(6; 2)$, '
                                                                '$B(9; 4)$ e $C(4; 5)$. Il '
                                                                'triangolo $ABC$ deve essere '
                                                                'completato con un quarto punto '
                                                                '$D$ per formare un '
                                                                'parallelogramma. Ci sono tre '
                                                                'possibilità.\n'
                                                                '\n'
                                                                'Tra i tre punti $D$ possibili, '
                                                                'indica quello con la coordinata y '
                                                                'più grande, nella forma (x; y).',
                                                      'correct_answer': '(7; 7)',
                                                      'accepted_answers': ['(7|7)',
                                                                           '7|7',
                                                                           '(7;7)',
                                                                           '(7, 7)',
                                                                           'D(7|7)',
                                                                           'D(7; 7)',
                                                                           'D(7, 7)',
                                                                           'D(7,7)',
                                                                           '7; 7',
                                                                           'D=(7; 7)']}}},
 'kb-m-287-q5': {'prompt': 'Du wirfst gleichzeitig zwei faire Würfel. Wie gross ist die '
                           'Wahrscheinlichkeit, dass das Produkt der Augenzahlen gerade ist? (als '
                           'vollständig gekürzter Bruch)',
                 'correct_answer': '3/4',
                 'explanation': 'Von 36 gleich wahrscheinlichen Ergebnissen ist das Produkt nur '
                                'ungerade, wenn beide Augenzahlen ungerade sind: $3 \\cdot 3 = 9$ '
                                'Ergebnisse. Gerade ist es also bei 27, Wahrscheinlichkeit '
                                '$\\frac{27}{36} = \\frac{3}{4}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You roll two fair dice at the same time. What '
                                                   'is the probability that the product of the '
                                                   'scores is even? (Give a fraction in lowest '
                                                   'terms)',
                                         'correct_answer': '3/4'},
                                  'fr': {'prompt': 'Tu lances en même temps deux dés équilibrés. '
                                                   'Quelle est la probabilité que le produit des '
                                                   'résultats soit pair\xa0? (Donne une fraction '
                                                   'irréductible)',
                                         'correct_answer': '3/4'},
                                  'it': {'prompt': 'Lanci contemporaneamente due dadi equilibrati. '
                                                   'Qual è la probabilità che il prodotto dei '
                                                   'numeri sia pari? (Scrivi una frazione ridotta '
                                                   'ai minimi termini)',
                                         'correct_answer': '3/4'}}},
 'kb-m-h251-q4': {'prompt': 'Eine faire Münze wird einmal geworfen. Die Zufallsvariable $X$ ist 1 '
                            'bei Kopf und 0 bei Zahl. Wie gross ist $P(X=1)$?',
                  'correct_answer': '1/2',
                  'accepted_answers': ['0.5', '50%', '50 %'],
                  'explanation': 'Die Wahrscheinlichkeit für Kopf ist $\\frac{1}{2}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A fair coin is tossed once. The random '
                                                    'variable $X$ is 1 for heads and 0 for tails. '
                                                    'What is $P(X=1)$?',
                                          'correct_answer': '1/2'},
                                   'fr': {'prompt': 'On lance une fois une pièce équilibrée. La '
                                                    'variable aléatoire $X$ vaut 1 pour face et 0 '
                                                    'pour pile. Que vaut $P(X=1)$\xa0?',
                                          'correct_answer': '1/2'},
                                   'it': {'prompt': 'Si lancia una volta una moneta equa. La '
                                                    'variabile casuale $X$ vale 1 per testa e 0 '
                                                    'per croce. Quanto vale $P(X=1)$?',
                                          'correct_answer': '1/2'}}},
 'kb-p-h018-q3': {'prompt': 'Ein Körper mit der Masse 5 kg liegt auf einer schiefen Ebene mit dem '
                            'Neigungswinkel 37°, $g = 10$ m/s², $\\sin 37^{\\circ} = 0.6$. Wie '
                            'gross ist die Komponente der Gewichtskraft hangabwärts in N? (nur '
                            'Zahlenwert)',
                  'correct_answer': '30',
                  'accepted_answers': ['30 N'],
                  'explanation': 'Komponente hangabwärts $= mg \\sin 37^{\\circ} = 5 \\times 10 '
                                 '\\times 0.6 = 30$ N; die Komponente senkrecht zur Ebene ist $mg '
                                 '\\cos 37^{\\circ} = 40$ N.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A 5 kg body lies on an inclined plane at 37°, '
                                                    '$g = 10$ m/s², $\\sin 37^{\\circ} = 0.6$. '
                                                    'What is the component of its weight down the '
                                                    'slope in N? (number only)',
                                          'correct_answer': '30'},
                                   'fr': {'prompt': 'Un corps de 5 kg est posé sur un plan incliné '
                                                    'de 37°, $g = 10$ m/s², $\\sin 37^{\\circ} = '
                                                    '0.6$. Quelle est la composante du poids '
                                                    'dirigée vers le bas le long du plan, en N\xa0'
                                                    '? (valeur numérique seulement)',
                                          'correct_answer': '30'},
                                   'it': {'prompt': 'Un corpo di 5 kg è appoggiato su un piano '
                                                    'inclinato di 37°, $g = 10$ m/s², $\\sin '
                                                    '37^{\\circ} = 0.6$. Quanto vale in N la '
                                                    'componente del peso lungo il piano verso il '
                                                    'basso? (solo il valore numerico)',
                                          'correct_answer': '30'}}},
 'kb-p-h072-q3': {'prompt': 'Der Widerstand $R_{1} = 2$ Ω ist in Serie mit einer Parallelschaltung '
                            'aus $R_{2} = 6$ Ω und $R_{3} = 3$ Ω an eine 12-V-Quelle '
                            'angeschlossen. Wie gross ist der Strom durch $R_{3}$ in A? (nur Zahl)',
                  'correct_answer': '2',
                  'accepted_answers': ['2 A'],
                  'explanation': '$R_{23} = \\frac{6\\times 3}{6+3} = 2$ Ω, Gesamtwiderstand 4 Ω, '
                                 'Gesamtstrom 3 A, Spannung am Parallelteil $U_{23} = 3 \\times 2 '
                                 '= 6$ V, $I_{3} = 6 : 3 = 2$ A. Wer annimmt, an $R_{3}$ lägen 12 '
                                 'V, erhält 4 A.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Resistor $R_{1} = 2$ Ω is connected in series '
                                                    'with a parallel combination of $R_{2} = 6$ Ω '
                                                    'and $R_{3} = 3$ Ω across a 12 V source. What '
                                                    'is the current through $R_{3}$ in A? (number '
                                                    'only)',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': 'La résistance $R_{1} = 2$ Ω est montée en '
                                                    'série avec un ensemble en parallèle de $R_{2} '
                                                    "= 6$ Ω et $R_{3} = 3$ Ω, aux bornes d'une "
                                                    'source de 12 V. Quel est le courant dans '
                                                    '$R_{3}$ en A\xa0? (nombre seulement)',
                                          'correct_answer': '2'},
                                   'it': {'prompt': 'La resistenza $R_{1} = 2$ Ω è collegata in '
                                                    'serie con un parallelo formato da $R_{2} = 6$ '
                                                    'Ω e $R_{3} = 3$ Ω, ai capi di una sorgente da '
                                                    '12 V. Qual è la corrente in $R_{3}$ in A? '
                                                    '(solo il numero)',
                                          'correct_answer': '2'}}},
 'kb-p-071-q2': {'prompt': 'Durch einen 20-Ω-Widerstand fliessen 0.5 A. Welche Spannung liegt an '
                           'ihm in V? (nur den Zahlenwert)',
                 'correct_answer': '10',
                 'accepted_answers': ['10 V'],
                 'explanation': '$U = IR = 0.5 \\times 20 = 10$ V.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A current of 0.5 A flows through a 20 Ω '
                                                   'resistor. What is the voltage across it in V? '
                                                   '(number only)',
                                         'correct_answer': '10'},
                                  'fr': {'prompt': 'Une résistance de 20 Ω est parcourue par 0.5 '
                                                   'A. Quelle est la tension à ses bornes en V\xa0'
                                                   '? (valeur numérique seulement)',
                                         'correct_answer': '10'},
                                  'it': {'prompt': 'Un resistore da 20 Ω è percorso da 0.5 A. Qual '
                                                   'è la tensione ai suoi capi in V? (solo il '
                                                   'valore numerico)',
                                         'correct_answer': '10'}}},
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
 'kb-m-002-q4': {'prompt': 'Ein Anstieg des Wasserstands wird positiv geschrieben. Bei einem '
                           'Stausee ändert sich der Wasserstand an drei Tagen um $-3$ m, $+5$ m, '
                           '$-4$ m. Um wie viele m hat sich der Wasserstand nach diesen drei Tagen '
                           'gegenüber dem Anfang verändert? (Anstieg positiv, Rückgang negativ)',
                 'correct_answer': '-2',
                 'accepted_answers': ['-2 m', '-2 Meter'],
                 'explanation': 'Gesamtänderung $= (-3) + 5 + (-4) = -2$, der Wasserstand ist also '
                                '2 m tiefer als am Anfang.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A rise in the water level is written as '
                                                   'positive. In a reservoir, the water level '
                                                   'changes by $-3$ m, $+5$ m, $-4$ m on three '
                                                   'days. By how many m has the water level '
                                                   'changed after these three days compared with '
                                                   'the start? (rise positive, fall negative)',
                                         'correct_answer': '-2',
                                         'accepted_answers': ['-2 metres']},
                                  'fr': {'prompt': "Une hausse du niveau de l'eau s'écrit en "
                                                   'positif. Dans un lac de barrage, le niveau de '
                                                   "l'eau varie de $-3$ m, $+5$ m, $-4$ m pendant "
                                                   'trois jours. De combien de m le niveau a-t-il '
                                                   'changé après ces trois jours par rapport au '
                                                   'début\xa0? (hausse positive, baisse négative)',
                                         'correct_answer': '-2',
                                         'accepted_answers': ['-2 mètres']},
                                  'it': {'prompt': "Un aumento del livello dell'acqua si scrive in "
                                                   'positivo. In un bacino idroelettrico il '
                                                   "livello dell'acqua varia di $-3$ m, $+5$ m, "
                                                   '$-4$ m in tre giorni. Di quanti m è cambiato '
                                                   'il livello dopo questi tre giorni rispetto '
                                                   "all'inizio? (aumento positivo, calo negativo)",
                                         'correct_answer': '-2',
                                         'accepted_answers': ['-2 metri']}}},
 'kb-m-303-q5': {'prompt': 'Die Monatslöhne von 6 Personen (in tausend Franken) sind 5, 6, 6, 7, '
                           '7, 7. Wird die letzte 7 durch 31 ersetzt, um wie viele tausend Franken '
                           'steigt der Mittelwert?',
                 'correct_answer': '4',
                 'accepted_answers': ['4000 Franken', '4000 Fr.', '4 tausend Franken'],
                 'explanation': 'Die Summe steigt um $31-7=24$, der Mittelwert um $24:6=4$; der '
                                'Median bleibt $(6+7):2=6.5$ und ändert sich nicht.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The monthly salaries of 6 people (in thousands '
                                                   'of francs) are 5, 6, 6, 7, 7, 7. If the last 7 '
                                                   'is replaced by 31, by how many thousand francs '
                                                   'does the mean increase?',
                                         'correct_answer': '4',
                                         'accepted_answers': ['4000 francs', '4 thousand francs']},
                                  'fr': {'prompt': 'Les salaires mensuels de 6 personnes (en '
                                                   'milliers de francs) sont 5, 6, 6, 7, 7, 7. Si '
                                                   "l'on remplace le dernier 7 par 31, de combien "
                                                   'de milliers de francs la moyenne '
                                                   'augmente-t-elle\xa0?',
                                         'correct_answer': '4',
                                         'accepted_answers': ['4000 francs',
                                                              '4 milliers de francs']},
                                  'it': {'prompt': 'Gli stipendi mensili di 6 persone (in migliaia '
                                                   "di franchi) sono 5, 6, 6, 7, 7, 7. Se l'ultimo "
                                                   '7 viene sostituito da 31, di quante migliaia '
                                                   'di franchi aumenta la media?',
                                         'correct_answer': '4',
                                         'accepted_answers': ['4000 franchi',
                                                              '4 migliaia di franchi']}}},
 'kb-m-085-q4': {'prompt': 'Der Brunnen auf dem Pausenplatz ist der Ursprung, die $x$-Achse zeigt '
                           'nach Osten, die $y$-Achse nach Norden, 1 Einheit entspricht 10 m. Die '
                           'Mensa hat die Koordinaten $(3, -4)$, die Turnhalle (3, 2). Wie weit '
                           'sind sie voneinander entfernt? (In m)',
                 'correct_answer': '60',
                 'accepted_answers': ['60 m', '60 Meter'],
                 'explanation': 'Beide Punkte haben dieselbe $x$-Koordinate, die Verbindung ist '
                                'parallel zur $y$-Achse. Abstand $|2-(-4)|=6$ Einheiten, also '
                                '$6\\times 10=60$ m.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The fountain in the school playground is the '
                                                   'origin, the positive $x$-axis points east, the '
                                                   'positive $y$-axis points north, and 1 unit '
                                                   'stands for 10 m. The canteen has coordinates '
                                                   '$(3, -4)$ and the sports hall (3, 2). How far '
                                                   'apart are they? (In m)',
                                         'correct_answer': '60',
                                         'accepted_answers': ['60 metres']},
                                  'fr': {'prompt': "La fontaine de la cour de l'école est "
                                                   "l'origine, l'axe des $x$ positif pointe vers "
                                                   "l'est, l'axe des $y$ positif vers le nord, et "
                                                   '1 unité représente 10 m. La cantine a pour '
                                                   'coordonnées $(3 ; -4)$ et la salle de gym '
                                                   '(3\xa0; 2). Quelle distance les sépare\xa0? '
                                                   '(En m)',
                                         'correct_answer': '60',
                                         'accepted_answers': ['60 mètres']},
                                  'it': {'prompt': 'La fontana del cortile della scuola è '
                                                   "l'origine, l'asse $x$ positivo punta a est, "
                                                   "l'asse $y$ positivo a nord e 1 unità "
                                                   'corrisponde a 10 m. La mensa ha coordinate '
                                                   '$(3; -4)$ e la palestra (3; 2). Quanto distano '
                                                   "l'una dall'altra? (In m)",
                                         'correct_answer': '60',
                                         'accepted_answers': ['60 metri']}}},
 'kb-m-167-q4': {'prompt': 'Für welche ganzen Zahlen $x$ ist $\\sqrt{x-2}+\\sqrt{4-x}$ definiert? '
                           'Gib sie der Grösse nach an, durch ein Semikolon getrennt.',
                 'correct_answer': '2; 3; 4',
                 'accepted_answers': ['2;3;4',
                                      '2 ; 3 ; 4',
                                      '2 ;3 ;4',
                                      '2, 3, 4',
                                      '2 3 4',
                                      'x=2; 3; 4',
                                      'x=2, 3, 4',
                                      '{2; 3; 4}',
                                      '{2;3;4}',
                                      '{2, 3, 4}',
                                      'x=2; x=3; x=4'],
                 'explanation': 'Es muss $x-2\\ge 0$ und $4-x\\ge 0$ gelten, also $2\\le x\\le 4$; '
                                'die ganzen Zahlen sind 2; 3; 4.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'For which integers $x$ is '
                                                   '$\\sqrt{x-2}+\\sqrt{4-x}$ defined? List them '
                                                   'from smallest to largest, separated by a '
                                                   'semicolon.',
                                         'correct_answer': '2; 3; 4'},
                                  'fr': {'prompt': 'Pour quels entiers $x$ '
                                                   '$\\sqrt{x-2}+\\sqrt{4-x}$ est-elle définie ? '
                                                   "Donne-les dans l'ordre croissant, séparés par "
                                                   'un point-virgule.',
                                         'correct_answer': '2; 3; 4'},
                                  'it': {'prompt': 'Per quali interi $x$ $\\sqrt{x-2}+\\sqrt{4-x}$ '
                                                   'è definita? Elencali in ordine crescente, '
                                                   'separati da un punto e virgola.',
                                         'correct_answer': '2; 3; 4'}}},
 'kb-m-h066-q2': {'prompt': 'Was ist der kleinste Wert von $y=\\sin x$?',
                  'correct_answer': '-1',
                  'accepted_answers': ['y=-1'],
                  'explanation': 'Der kleinste Wert des Sinus ist $-1$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the minimum value of $y=\\sin x$?',
                                          'correct_answer': '-1'},
                                   'fr': {'prompt': 'Quelle est la valeur minimale de $y=\\sin '
                                                    'x$\xa0?',
                                          'correct_answer': '-1'},
                                   'it': {'prompt': 'Qual è il valore minimo di $y=\\sin x$?',
                                          'correct_answer': '-1'}}},
 'kb-m-p063-q4': {'prompt': 'Du beginnst um 3.40 Uhr zu joggen und hörst um genau 4 Uhr auf. Wie '
                            'viele Minuten bist du gelaufen?',
                  'correct_answer': '20',
                  'accepted_answers': ['20 min', '20 Minuten'],
                  'explanation': 'Eine Stunde hat 60 Minuten. Von Minute 40 bis zur vollen Stunde '
                                 'sind es $60 - 40 = 20$ Minuten.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'You start running at 3:40 and stop at exactly '
                                                    "4 o'clock. How many minutes did you run?",
                                          'correct_answer': '20',
                                          'accepted_answers': ['20 minutes']},
                                   'fr': {'prompt': 'Tu commences à courir à 3 h 40 et tu '
                                                    "t'arrêtes à 4 h pile. Combien de minutes "
                                                    'as-tu couru\xa0?',
                                          'correct_answer': '20',
                                          'accepted_answers': ['20 minutes']},
                                   'it': {'prompt': 'Inizi a correre alle 3:40 e ti fermi alle 4 '
                                                    'in punto. Per quanti minuti hai corso?',
                                          'correct_answer': '20',
                                          'accepted_answers': ['20 minuti']}}},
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
                                                                           '71/2 kg']}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_ges=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I=1+0.5=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_1+I_2=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_1+I_2=1+0.5=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I=I_1+I_2=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), '1.5 A'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v=0.4'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_1=0.4'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_P=0.4 m/s'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_R=0.4'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), "v'=0.4"),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_P=20/50=0.4 m/s'),
    ('kb-p-h139-q3', ('de', 'en', 'fr', 'it'), 'C=50'),
    ('kb-p-h139-q3', ('de', 'en', 'fr', 'it'), 'C_2=50'),
    ('kb-p-h139-q3', ('de', 'en', 'fr', 'it'), 'C=50 pF'),
    ('kb-p-h139-q3', ('de', 'en', 'fr', 'it'), 'C=200/4=50'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2(a+3)=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2a+6=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2(a+3)=2·4=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2(1+3)=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2·(a+3)=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2(a+3)=2(1+3)=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2a+6=2+6=8'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x=170; x=34; 2·34+20=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), 'x=34; 2·34+20=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x+10=180; x=34; 2x+20=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5y=170; y=34; 2·34+20=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x+10=180; 5x=170; x=34; 2·34+20=88°'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '2x+20+3x-10=180; x=34; 2·34+20=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x=170 => x=34 => 2·34+20=88'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=8; AB=√(36+64)=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=8; AB=√100=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=6:0.75=8; AB=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=6:3/4=8; AB=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), '8; √(36+64)=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=6:0.75=8; AB=√(64+36)=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=8; AB=√(6²+8²)=√100=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=6/(3/4)=8; AB=10'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), '|-30|/5=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), 'd=|-30|/5=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), 'd=|3·0+4·0-30|/√(3²+4²)=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), '30/5=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), '|-30|/√25=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), 'd=|3·0+4·0-30|/√(3²+4²)=30/5=6'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), '|1+2+2-6|/3=1/3'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), 'd=|-1|/3=1/3'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), '|1+2·1+2·1-6|/√(1+4+4)=1/3'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), 'd=|1+2+2-6|/√9=1/3'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'c/a=3/5'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'c/a=0.6'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'c:a=3/5'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'e=3/5'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'e=c/a=3/5'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'c/a=3/5=0.6'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=2; f(2)=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=2, f(2)=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), '2x-4=0; x=2; f(2)=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=2; y=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=2; f(2)=4-8+1=-3'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), '2·√10·√(1/10)=2'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), 'T=2·√10·√(1/10)=2 s'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), 'T=2π·√(1/10)=2'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), 'T=2π√(1/10)=2 s'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), '2·√(10·1/10)=2'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), 'T=2·π·√(1/10)=2'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), 'T=2π·√(1/10)=2·√10·√(1/10)=2'),
    ('kb-m-h164-q2', ('de', 'en', 'fr', 'it'), 'd(P,E)=2'),
    ('kb-m-h164-q2', ('de', 'en', 'fr', 'it'), 'd=2'),
    ('kb-m-h164-q2', ('de', 'en', 'fr', 'it'), 'd(P;E)=2'),
    ('kb-m-h164-q2', ('de', 'en', 'fr', 'it'), 'd(P, E)=2'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), 'd(P,E)=1/3'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), 'd=1/3'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), 'd(P,E)=|-1|/3=1/3'),
    ('kb-m-h179-q1', ('de', 'en', 'fr', 'it'), 'd(M,g)=3'),
    ('kb-m-h179-q1', ('de', 'en', 'fr', 'it'), 'd=3'),
    ('kb-m-h182-q1', ('fr',), 'd(O,d)=6'),
    ('kb-m-h182-q1', ('fr',), 'd(O,D)=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), 'd(M,g)=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), 'd(O,g)=6'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A,B)=7'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(Produkt gerade)=3/4'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(gerades Produkt)=3/4'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(gerade)=3/4'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(Produkt ist gerade)=3/4'),
    ('kb-m-287-q5', ('en',), 'P(product even)=3/4'),
    ('kb-m-287-q5', ('en',), 'P(even product)=3/4'),
    ('kb-m-287-q5', ('en',), 'P(even)=3/4'),
    ('kb-m-287-q5', ('fr',), 'P(produit pair)=3/4'),
    ('kb-m-287-q5', ('it',), 'P(prodotto pari)=3/4'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(Kopf)=1/2'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(X=1)=P(Kopf)=1/2'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(X=1)=1/2'),
    ('kb-m-h251-q4', ('en',), 'P(heads)=1/2'),
    ('kb-m-h251-q4', ('en',), 'P(H)=1/2'),
    ('kb-m-h251-q4', ('en',), 'P(X=1)=P(heads)=1/2'),
    ('kb-m-h251-q4', ('en',), 'P(head)=1/2'),
    ('kb-m-h251-q4', ('fr',), 'P(face)=1/2'),
    ('kb-m-h251-q4', ('it',), 'P(testa)=1/2'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_H=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_∥=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_x=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_p=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_H=50·0.6=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_h=30'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_||=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_GH=30 N'),
    ('kb-p-h018-q3', ('en',), 'W_x=30 N'),
    ('kb-p-h018-q3', ('fr', 'it'), 'P_x=30 N'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'I_R3=2 A'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'IR3=2 A'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'I_3=2 A'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'I_R_3=2 A'),
    ('kb-p-071-q2', ('de', 'en', 'fr', 'it'), 'U_R=10 V'),
    ('kb-p-071-q2', ('de', 'en', 'fr', 'it'), 'U=10 V'),
    ('kb-p-071-q2', ('de', 'en', 'fr', 'it'), 'U_R=0.5·20=10 V'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v_E=4 m/s'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v_End=4 m/s'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v=4'),
    ('kb-p-h128-q3', ('fr',), 'v_lim=4 m/s'),
    ('kb-p-h128-q3', ('fr',), 'v_L=4 m/s'),
    ('kb-p-h128-q3', ('fr',), 'v_l=4 m/s'),
    ('kb-p-h128-q3', ('fr',), 'v_limite=4 m/s'),
    ('kb-p-h128-q3', ('it',), 'v_lim=4 m/s'),
    ('kb-p-h128-q3', ('it',), 'v_L=4 m/s'),
    ('kb-p-h128-q3', ('en',), 'v_t=4 m/s'),
    ('kb-p-h128-q3', ('en',), 'v_T=4 m/s'),
    ('kb-p-h128-q3', ('en',), 'v_term=4'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), 'um -2 m'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), 'um -2'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), 'um minus 2 m'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), '-2 m'),
    ('kb-m-002-q4', ('en',), 'by -2 m'),
    ('kb-m-002-q4', ('en',), 'by -2'),
    ('kb-m-002-q4', ('fr',), 'de -2 m'),
    ('kb-m-002-q4', ('fr',), 'de -2'),
    ('kb-m-002-q4', ('it',), 'di -2 m'),
    ('kb-m-002-q4', ('it',), 'di -2'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 tausend'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 tausend Fr.'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 tausend Franken'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), 'um 4 tausend'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 Tausend'),
    ('kb-m-303-q5', ('en',), '4 thousand'),
    ('kb-m-303-q5', ('en',), '4 thousand CHF'),
    ('kb-m-303-q5', ('en',), '4 thousand francs'),
    ('kb-m-303-q5', ('fr',), '4 mille francs'),
    ('kb-m-303-q5', ('fr',), '4 milliers'),
    ('kb-m-303-q5', ('fr',), '4 mille'),
    ('kb-m-303-q5', ('it',), '4 migliaia'),
    ('kb-m-303-q5', ('it',), '4 mila franchi'),
    ('kb-m-303-q5', ('it',), '4 mila'),
    ('kb-m-085-q4', ('de', 'en', 'fr', 'it'), '60 m auseinander'),
    ('kb-m-085-q4', ('de', 'en', 'fr', 'it'), '60 m entfernt'),
    ('kb-m-085-q4', ('de', 'en', 'fr', 'it'), '60 m voneinander entfernt'),
    ('kb-m-085-q4', ('en',), '60 m apart'),
    ('kb-m-085-q4', ('en',), '60 metres apart'),
    ('kb-m-085-q4', ('en',), '60 m away'),
    ('kb-m-085-q4', ('fr',), '60 m de distance'),
    ('kb-m-085-q4', ('it',), '60 m di distanza'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2, 3 und 4'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2; 3 und 4'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2, 3, 4'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), 'x=2, 3 und 4'),
    ('kb-m-167-q4', ('en',), '2, 3 and 4'),
    ('kb-m-167-q4', ('en',), '2, 3, and 4'),
    ('kb-m-167-q4', ('fr',), '2, 3 et 4'),
    ('kb-m-167-q4', ('it',), '2, 3 e 4'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=270°'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=3π/2'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=-π/2'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), 'y=-1 bei x=270°'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=-90°'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=3pi/2'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), '-3 bei x=2'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), '20 Minuten lang'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), 'während 20 Minuten'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), '20 Minuten'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), '20 min lang'),
    ('kb-m-p063-q4', ('en',), 'for 20 minutes'),
    ('kb-m-p063-q4', ('en',), 'for 20 min'),
    ('kb-m-p063-q4', ('fr',), 'pendant 20 minutes'),
    ('kb-m-p063-q4', ('fr',), 'durant 20 minutes'),
    ('kb-m-p063-q4', ('it',), 'per 20 min'),
    ('kb-m-p063-q4', ('it',), 'per 20 minuti'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), '35.5 kg höchstens'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), '35.5 kg maximal'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'max. 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'maximal 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'höchstens 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'max 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), '35.5 kg max.'),
    ('zap-stoa-zap1-2019-2b-v1', ('en',), '35.5 kg at most'),
    ('zap-stoa-zap1-2019-2b-v1', ('en',), '35.5 kg maximum'),
    ('zap-stoa-zap1-2019-2b-v1', ('en',), 'maximum 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('en',), 'at most 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('fr',), 'au maximum 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('fr',), '35.5 kg au plus'),
    ('zap-stoa-zap1-2019-2b-v1', ('fr',), '35.5 kg au maximum'),
    ('zap-stoa-zap1-2019-2b-v1', ('fr',), 'au plus 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('it',), '35.5 kg al massimo'),
    ('zap-stoa-zap1-2019-2b-v1', ('it',), 'al massimo 35.5 kg'),
]

WRONG = [
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_1=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_2=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_1=1+0.5=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_1+I_2=1.6 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_1-I_2=1.5 A'),
    ('kb-p-073-q3', ('de', 'en', 'fr', 'it'), 'I_1+I_2=2+0.5=1.5 A'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_0=0.4'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_G=0.4'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_O=0.4'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_P=4'),
    ('kb-p-h097-q2', ('de', 'en', 'fr', 'it'), 'v_0=0.4 m/s'),
    ('kb-p-h139-q3', ('de', 'en', 'fr', 'it'), 'C_0=50'),
    ('kb-p-h139-q3', ('de', 'en', 'fr', 'it'), 'C_0=50 pF'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2(a+4)=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '3a+6=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2a+6=9'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '2(a+3)=2·5=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '8a=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), '7a+1=8'),
    ('kb-m-162-q4', ('de', 'en', 'fr', 'it'), 'a+7=8'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), 'x=34'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x=170; x=34'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x=170; x=33; 2·34+20=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x=170; x=34; 3·34-10=92'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), 'x=33; 2·33+22=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), 'x=34; 3·34-14=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), '5x=165; x=33; 2·33+22=88'),
    ('kb-m-069-q3', ('de', 'en', 'fr', 'it'), 'x=44; 2·44=88'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=8; AC=√100=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=8; AB=√(36+64)=11'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AB=8; AC=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=8; AB=√99=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AB=6:0.75=8; AC=10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), 'AC=6:0.5=8; AB=10'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), '|-30|/5=7'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), '-30/5=6'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), 'd=|-30|/5=5'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), '|-30|/6=6'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), '|1+2+2-6|/3=2/3'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), '-1/3=1/3'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), '(1+2+2-6)/3=1/3'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'a/c=3/5'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'c/a=5/3'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'c/b=3/5'),
    ('kb-m-h185-q2', ('de', 'en', 'fr', 'it'), 'a=3/5'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=3; f(2)=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'f(3)=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=2'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), '2x-4=0; x=2'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=2; f(3)=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), '2x-5=0; x=2; f(2)=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=-3; y=2'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'x=3; y=-3'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), '2·√10·√(1/10)=3'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), 'T=2π·√(1/10)=3'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), 'T=2π·√10=2'),
    ('kb-p-h101-q1', ('de', 'en', 'fr', 'it'), '2·√10·√(1/5)=2'),
    ('kb-m-h164-q2', ('de', 'en', 'fr', 'it'), 'd(P,E)=3'),
    ('kb-m-h164-q2', ('de', 'en', 'fr', 'it'), 'd(A,B,C)=2'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), 'd(P,E)=2/3'),
    ('kb-m-h179-q1', ('de', 'en', 'fr', 'it'), 'd(M,g)=5'),
    ('kb-m-h182-q1', ('fr',), 'd(O,d)=5'),
    ('kb-m-h182-q1', ('de', 'en', 'fr', 'it'), 'd(M,g)=10'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A,C)=7'),
    ('kb-m-h163-q1', ('de', 'en', 'fr', 'it'), 'd(A,B)=1/3'),
    ('kb-m-027-q1', ('de', 'en', 'fr', 'it'), '2·√10·√(1/10)=2x-5'),
    ('zap-stoa-zap1-2024-2b-v1', ('de', 'en', 'fr', 'it'), '|-5|/5=(7/7)'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(Produkt ungerade)=3/4'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(Summe gerade)=3/4'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(ungerade)=3/4'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(ungerades Produkt)=3/4'),
    ('kb-m-287-q5', ('de', 'en', 'fr', 'it'), 'P(gerade Summe)=3/4'),
    ('kb-m-287-q5', ('en',), 'P(product odd)=3/4'),
    ('kb-m-287-q5', ('en',), 'P(sum even)=3/4'),
    ('kb-m-287-q5', ('fr',), 'P(produit impair)=3/4'),
    ('kb-m-287-q5', ('fr',), 'P(somme paire)=3/4'),
    ('kb-m-287-q5', ('it',), 'P(prodotto dispari)=3/4'),
    ('kb-m-287-q5', ('it',), 'P(somma pari)=3/4'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(Zahl)=1/2'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(X=0)=1/2'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(X=1)=P(Zahl)=1/2'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(X=0)=P(Kopf)=1/2'),
    ('kb-m-h251-q4', ('de', 'en', 'fr', 'it'), 'P(Kopf)=1/3'),
    ('kb-m-h251-q4', ('en',), 'P(tails)=1/2'),
    ('kb-m-h251-q4', ('en',), 'P(T)=1/2'),
    ('kb-m-h251-q4', ('fr',), 'P(pile)=1/2'),
    ('kb-m-h251-q4', ('it',), 'P(croce)=1/2'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_N=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_G=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_y=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_⊥=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'P_y=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_R=30 N'),
    ('kb-p-h018-q3', ('de', 'en', 'fr', 'it'), 'F_H=31 N'),
    ('kb-p-h018-q3', ('en',), 'W_y=30 N'),
    ('kb-p-h018-q3', ('fr', 'it'), 'P_y=30 N'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'I_R1=2 A'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'I_R2=2 A'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'I_1=2 A'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'I_2=2 A'),
    ('kb-p-h072-q3', ('de', 'en', 'fr', 'it'), 'U_R3=2 A'),
    ('kb-p-071-q2', ('de', 'en', 'fr', 'it'), 'U_0=11 V'),
    ('kb-p-071-q2', ('de', 'en', 'fr', 'it'), 'I_R=10 V'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v_0=4'),
    ('kb-p-h128-q3', ('fr',), 'v_0=4'),
    ('kb-p-h128-q3', ('it',), 'v_0=4'),
    ('kb-p-h128-q3', ('en',), 'v_0=4'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), 'um 2 m'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), 'um +2 m'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), 'um -3 m'),
    ('kb-m-002-q4', ('de', 'en', 'fr', 'it'), 'um 2'),
    ('kb-m-002-q4', ('en',), 'by 2 m'),
    ('kb-m-002-q4', ('fr',), 'de 2 m'),
    ('kb-m-002-q4', ('it',), 'di 2 m'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 Fr.'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 Millionen'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 hundert'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '5 tausend'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 Franken'),
    ('kb-m-303-q5', ('de', 'en', 'fr', 'it'), '4 tausend Euro'),
    ('kb-m-303-q5', ('en',), '4 million'),
    ('kb-m-303-q5', ('en',), '4 CHF'),
    ('kb-m-303-q5', ('fr',), '4 millions'),
    ('kb-m-303-q5', ('it',), '4 milioni'),
    ('kb-m-085-q4', ('de', 'en', 'fr', 'it'), '6 m auseinander'),
    ('kb-m-085-q4', ('de', 'en', 'fr', 'it'), '60 cm auseinander'),
    ('kb-m-085-q4', ('en',), '60 m from the fountain'),
    ('kb-m-085-q4', ('en',), '6 m apart'),
    ('kb-m-085-q4', ('en',), '60 cm apart'),
    ('kb-m-085-q4', ('fr',), '6 m de distance'),
    ('kb-m-085-q4', ('it',), '6 m di distanza'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2, 3 und 5'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2, 4 und 3'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2 und 3'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2, 3, 4 und 5'),
    ('kb-m-167-q4', ('de', 'en', 'fr', 'it'), '2,3 und 4'),
    ('kb-m-167-q4', ('en',), '2, 3 and 5'),
    ('kb-m-167-q4', ('fr',), '2, 3 et 5'),
    ('kb-m-167-q4', ('it',), '2, 3 e 5'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=90°'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=0'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=π/2'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '1 bei x=90°'),
    ('kb-m-h066-q2', ('de', 'en', 'fr', 'it'), '-1 bei x=270'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), '-3 bei x=2°'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), '-3 bei x=3'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), 'nach 20 Minuten'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), 'um 20 Minuten'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), '20 Stunden lang'),
    ('kb-m-p063-q4', ('de', 'en', 'fr', 'it'), '10 Minuten lang'),
    ('kb-m-p063-q4', ('en',), 'after 20 minutes'),
    ('kb-m-p063-q4', ('en',), 'for 20 hours'),
    ('kb-m-p063-q4', ('fr',), 'après 20 minutes'),
    ('kb-m-p063-q4', ('it',), 'dopo 20 minuti'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'mindestens 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), '35.5 kg mindestens'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'min. 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), 'max. 36 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('de', 'en', 'fr', 'it'), '35.5 kg minimal'),
    ('zap-stoa-zap1-2019-2b-v1', ('en',), 'at least 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('en',), '35.5 kg at least'),
    ('zap-stoa-zap1-2019-2b-v1', ('en',), '35.5 kg minimum'),
    ('zap-stoa-zap1-2019-2b-v1', ('fr',), 'au moins 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('fr',), '35.5 kg au moins'),
    ('zap-stoa-zap1-2019-2b-v1', ('it',), 'almeno 35.5 kg'),
    ('zap-stoa-zap1-2019-2b-v1', ('it',), '35.5 kg almeno'),
    ('zap-stoa-zap1-2019-2b-v1', ('it',), '35.5 kg al minimo'),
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
        "x=2; f(2)=" + "9" * 400,
        "x=" + "9" * 400 + "; y=3",
        "2·√" + "9" * 400 + "·√(1/10)=2",
        "|" * 200 + "30/5=6",
        "|-30|/5" + "=6" * 200,
        "5x=170; " * 60 + "x=34; 2·34+20=88",
        "2(a+3)=" + "2·4=" * 200 + "8",
        "AC=8; AB=√(" + "36+" * 200 + "64)=10",
        "3 bei x=" + "2" * 400 + "°",
        "d(P," + "E" * 400 + ")=2",
        "2, " * 200 + "3 und 4",
        "I_1" + "+I_2" * 200 + "=1.5 A",
        "P(" + "Produkt " * 200 + "gerade)=3/4",
        "c/a=3/5" + "=0.6" * 200,
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

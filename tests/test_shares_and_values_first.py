"""A false calculation with the right result, a value worked out first, and the name of a result
(stoa-backend#772, the nineteenth batch of the second review)."""

import pytest

from stoa.services.answer_judging import judge_challenge
from stoa.services.exercise_localization import localized

EXERCISES = {'kb-p-h172-q4': {'prompt': 'Ein ruhender Kern ${}^{238}_{92}U$ zerfällt durch $\\alpha$-Zerfall; '
                            'das $\\alpha$-Teilchen fliegt mit 5850 km/s in positiver $x$-Richtung '
                            'davon. Die Masse eines Kerns sei proportional zu seiner Massenzahl '
                            '($\\alpha$-Teilchen 4, neuer Kern 234). Wie gross ist der Betrag der '
                            'Rückstossgeschwindigkeit des neuen Kerns in km/s? (nur Zahl)',
                  'correct_answer': '100',
                  'accepted_answers': ['100 km/s'],
                  'explanation': 'Der Impuls bleibt erhalten: $0 = 4\\cdot v_{\\alpha} - 234\\cdot '
                                 'v$, also $v = 4\\times\\frac{5850}{234}\\,\\text{km/s} = 100$ '
                                 'km/s, in negativer $x$-Richtung. Der neue Kern ist schwer und '
                                 'daher langsam; wer das Massenverhältnis vertauscht, erhält '
                                 'fälschlich einen neuen Kern, der schneller ist als das '
                                 '$\\alpha$-Teilchen.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A uranium nucleus ${}^{238}_{92}U$ at rest '
                                                    'undergoes $\\alpha$ decay; the $\\alpha$ '
                                                    'particle flies off at 5850 km/s in the '
                                                    'positive $x$ direction. Take the mass of a '
                                                    'nucleus as proportional to its mass number (4 '
                                                    'for the $\\alpha$ particle, 234 for the new '
                                                    'nucleus). What is the recoil speed of the new '
                                                    'nucleus in km/s? (number only)',
                                          'correct_answer': '100'},
                                   'fr': {'prompt': 'Un noyau ${}^{238}_{92}U$ au repos subit une '
                                                    'désintégration $\\alpha$\xa0; la particule '
                                                    '$\\alpha$ part à 5850 km/s dans le sens '
                                                    "positif de l'axe $x$. On suppose la masse "
                                                    "d'un noyau proportionnelle à son nombre de "
                                                    'masse (4 pour la particule $\\alpha$, 234 '
                                                    'pour le nouveau noyau). Quelle est la norme '
                                                    'de la vitesse de recul du nouveau noyau en '
                                                    'km/s\xa0? (nombre seulement)',
                                          'correct_answer': '100'},
                                   'it': {'prompt': 'Un nucleo ${}^{238}_{92}U$ fermo subisce un '
                                                    'decadimento $\\alpha$; la particella '
                                                    '$\\alpha$ parte a 5850 km/s nel verso '
                                                    "positivo dell'asse $x$. Si supponga la massa "
                                                    'di un nucleo proporzionale al suo numero di '
                                                    'massa (4 per la particella $\\alpha$, 234 per '
                                                    'il nuovo nucleo). Qual è il modulo della '
                                                    'velocità di rinculo del nuovo nucleo in km/s? '
                                                    '(solo il numero)',
                                          'correct_answer': '100'}}},
 'kb-p-h133-q1': {'prompt': 'Ein idealer Transformator hat $n_{1} = 1150$ Primärwindungen und '
                            '$n_{2} = 60$ Sekundärwindungen; die Primärspule liegt an 230 V '
                            'Wechselspannung. Berechne die Spannung an der Sekundärspule. (in V, '
                            'nur Zahl)',
                  'correct_answer': '12',
                  'accepted_answers': ['12 V'],
                  'explanation': '$\\frac{U_{1}}{U_{2}} = \\frac{n_{1}}{n_{2}}$, $U_{2} = '
                                 'U_{1}\\cdot\\frac{n_{2}}{n_{1}} = 230 \\times \\frac{60}{1150} = '
                                 '12$ V. Wer das Windungsverhältnis umkehrt, erhält etwa 4408 V.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An ideal transformer has $n_{1} = 1150$ '
                                                    'primary turns and $n_{2} = 60$ secondary '
                                                    'turns; the primary is connected to 230 V AC. '
                                                    'Find the voltage across the secondary. (in V, '
                                                    'number only)',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 V', '12V']},
                                   'fr': {'prompt': 'Un transformateur idéal a $n_{1} = 1150$ '
                                                    'spires au primaire et $n_{2} = 60$ spires au '
                                                    'secondaire\xa0; le primaire est branché sur '
                                                    'une tension alternative de 230 V. Calcule la '
                                                    'tension aux bornes du secondaire. (en V, '
                                                    'nombre seulement)',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 V', '12V']},
                                   'it': {'prompt': 'Un trasformatore ideale ha $n_{1} = 1150$ '
                                                    'spire al primario e $n_{2} = 60$ spire al '
                                                    'secondario; il primario è collegato a una '
                                                    'tensione alternata di 230 V. Calcola la '
                                                    'tensione ai capi del secondario. (in V, solo '
                                                    'il numero)',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 V', '12V']}}},
 'kb-m-113-q4': {'prompt': '$AD$ ist im Dreieck $\\triangle ABC$ die Seitenhalbierende von $BC$, '
                           '$AB=7$ cm, $AC=5$ cm. Um wie viel ist der Umfang von $\\triangle ABD$ '
                           'grösser als der von $\\triangle ACD$ (in cm)?',
                 'correct_answer': '2',
                 'accepted_answers': ['2 cm'],
                 'explanation': 'Differenz der Umfänge $= (AB+BD+AD)-(AC+CD+AD)$. Da $BD=CD$ und '
                                '$AD$ gemeinsam ist, beträgt die Differenz $AB-AC=2$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$AD$ is the median to side $BC$ in triangle '
                                                   '$\\triangle ABC$, $AB=7$ cm and $AC=5$ cm. By '
                                                   'how much is the perimeter of $\\triangle ABD$ '
                                                   'greater than that of $\\triangle ACD$ (in cm)?',
                                         'correct_answer': '2'},
                                  'fr': {'prompt': '$AD$ est la médiane relative à $BC$ dans le '
                                                   'triangle $\\triangle ABC$, $AB=7$ cm, $AC=5$ '
                                                   'cm. De combien le périmètre de $\\triangle '
                                                   'ABD$ dépasse-t-il celui de $\\triangle ACD$ '
                                                   '(en cm)\xa0?',
                                         'correct_answer': '2'},
                                  'it': {'prompt': '$AD$ è la mediana relativa a $BC$ nel '
                                                   'triangolo $\\triangle ABC$, $AB=7$ cm, $AC=5$ '
                                                   'cm. Di quanto il perimetro di $\\triangle ABD$ '
                                                   'supera quello di $\\triangle ACD$ (in cm)?',
                                         'correct_answer': '2'}}},
 'kb-m-020-q3': {'prompt': 'Berechne $(-10)^{3}$.',
                 'correct_answer': '-1000',
                 'explanation': '$(-10)^{3}=(-10)\\times(-10)\\times(-10)=-1000$ (ungerade Potenz '
                                'einer negativen Zahl ist negativ).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $(-10)^{3}$.',
                                         'correct_answer': '-1000'},
                                  'fr': {'prompt': 'Calcule $(-10)^{3}$.',
                                         'correct_answer': '-1000'},
                                  'it': {'prompt': 'Calcola $(-10)^{3}$.',
                                         'correct_answer': '-1000'}}},
 'kb-m-018-q4': {'prompt': 'Berechne $(-2)\\times(3-5):\\left(\\frac{1}{2}\\right)-1$.',
                 'correct_answer': '7',
                 'explanation': 'Zuerst die Klammer: $3-5=-2$; $(-2)\\times(-2)=4$; '
                                '$4:\\left(\\frac{1}{2}\\right)=8$; $8-1=7$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate '
                                                   '$(-2)\\times(3-5)\\div\\left(\\frac{1}{2}\\right)-1$.',
                                         'correct_answer': '7'},
                                  'fr': {'prompt': 'Calcule '
                                                   '$(-2)\\times(3-5):\\left(\\frac{1}{2}\\right)-1$.',
                                         'correct_answer': '7'},
                                  'it': {'prompt': 'Calcola '
                                                   '$(-2)\\times(3-5):\\left(\\frac{1}{2}\\right)-1$.',
                                         'correct_answer': '7'}}},
 'zap-stoa-zap1-2023-3b-v1': {'prompt': 'Ein graues Vieleck auf Häuschenpapier bedeckt genau 18 '
                                        'Häuschen. Es macht $\\frac{3}{4}$ der Fläche eines '
                                        'Rechtecks aus. Aus wie vielen Häuschen besteht das '
                                        'Rechteck?',
                              'correct_answer': '24',
                              'accepted_answers': ['24 Häuschen'],
                              'explanation': '$\\frac{3}{4}$ entsprechen 18 Häuschen, also '
                                             '$\\frac{1}{4}$ 6 Häuschen.\n'
                                             '$\\frac{4}{4}$: $4 \\cdot 6 = 24$ Häuschen.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'A grey polygon on squared paper '
                                                                'covers exactly 18 squares. It '
                                                                'makes up $\\frac{3}{4}$ of the '
                                                                'area of a rectangle. How many '
                                                                'squares does the rectangle '
                                                                'consist of?',
                                                      'correct_answer': '24',
                                                      'accepted_answers': ['24 squares']},
                                               'fr': {'prompt': 'Sur du papier quadrillé, on a '
                                                                'dessiné un polygone gris qui '
                                                                'recouvre exactement 18 carreaux. '
                                                                'Il représente $\\frac{3}{4}$ de '
                                                                "l'aire d'un rectangle. De combien "
                                                                'de carreaux le rectangle est-il '
                                                                'formé\xa0?',
                                                      'correct_answer': '24',
                                                      'accepted_answers': ['24 carreaux']},
                                               'it': {'prompt': 'Un poligono grigio su un foglio a '
                                                                'quadretti copre esattamente 18 '
                                                                'quadretti. Corrisponde a '
                                                                "$\\frac{3}{4}$ dell'area di un "
                                                                'rettangolo. Da quanti quadretti è '
                                                                'formato il rettangolo?',
                                                      'correct_answer': '24',
                                                      'accepted_answers': ['24 quadretti']}}},
 'zap-stoa-zap1-2008-3a-v1': {'prompt': 'Ein Motorboot wiegt mit einem zu $\\frac{1}{6}$ gefüllten '
                                        'Tank 418 kg. Ist der Tank zu $\\frac{5}{6}$ gefüllt, '
                                        'wiegt es 434 kg.\n'
                                        '\n'
                                        'Wie viele Kilogramm wiegt das Motorboot mit vollem Tank?',
                              'correct_answer': '438',
                              'accepted_answers': ['438 kg'],
                              'explanation': 'Von $\\frac{1}{6}$ auf $\\frac{5}{6}$ kommen '
                                             '$\\frac{4}{6}$ des Tankinhalts dazu, das sind $434 - '
                                             '418 = 16$ kg.\n'
                                             'Ein Sechstel des Tankinhalts wiegt $16 : 4 = 4$ kg.\n'
                                             'Bis zum vollen Tank fehlen noch $\\frac{1}{6}$: $434 '
                                             '+ 4 = 438$ kg.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'With its tank $\\frac{1}{6}$ '
                                                                'full, a motorboat weighs 418 kg. '
                                                                'With the tank $\\frac{5}{6}$ '
                                                                'full, it weighs 434 kg.\n'
                                                                '\n'
                                                                'How many kilograms does the '
                                                                'motorboat weigh with a full tank?',
                                                      'correct_answer': '438',
                                                      'accepted_answers': ['438 kg']},
                                               'fr': {'prompt': 'Avec un réservoir rempli au '
                                                                '$\\frac{1}{6}$, un bateau à '
                                                                'moteur pèse 418 kg. Si le '
                                                                'réservoir est rempli aux '
                                                                '$\\frac{5}{6}$, il pèse 434 kg.\n'
                                                                '\n'
                                                                'Combien de kilogrammes pèse le '
                                                                'bateau à moteur avec le réservoir '
                                                                'plein\xa0?',
                                                      'correct_answer': '438',
                                                      'accepted_answers': ['438 kg']},
                                               'it': {'prompt': 'Con il serbatoio pieno per '
                                                                '$\\frac{1}{6}$, un motoscafo pesa '
                                                                '418 kg. Se il serbatoio è pieno '
                                                                'per $\\frac{5}{6}$, pesa 434 kg.\n'
                                                                '\n'
                                                                'Quanti chilogrammi pesa il '
                                                                'motoscafo con il serbatoio pieno?',
                                                      'correct_answer': '438',
                                                      'accepted_answers': ['438 kg']}}},
 'zap-bru-anteilwert-03': {'prompt': 'Berechne $\\frac{7}{4}$ von $52$.',
                           'correct_answer': '91',
                           'accepted_answers': ['364/4', '182/2'],
                           'explanation': '$\\frac{1}{4}$ von $52$ ist $52:4=13$.\n'
                                          '$\\frac{7}{4}$ von $52$ ist $7$-mal so viel: $7\\cdot '
                                          '13=91$.',
                           'subject_id': 'math',
                           'translations': {'en': {'prompt': 'Work out $\\frac{7}{4}$ of $52$.',
                                                   'correct_answer': '91'},
                                            'fr': {'prompt': 'Calcule $\\frac{7}{4}$ de $52$.',
                                                   'correct_answer': '91'},
                                            'it': {'prompt': 'Calcola $\\frac{7}{4}$ di $52$.',
                                                   'correct_answer': '91'}}},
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
 'kb-m-h191-q2': {'prompt': 'Hyperbel mit $a=5$, $b=5$: Wie gross ist der Betrag der Steigung der '
                            'Asymptoten?',
                  'correct_answer': '1',
                  'accepted_answers': ['b/a=1'],
                  'explanation': '$\\frac{b}{a}=1$, die Asymptoten sind $y=x$ und $y=-x$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A hyperbola has $a=5$, $b=5$. What is the '
                                                    'absolute value of the slope of its '
                                                    'asymptotes?',
                                          'correct_answer': '1'},
                                   'fr': {'prompt': 'Hyperbole avec $a=5$, $b=5$\xa0: quelle est '
                                                    'la valeur absolue de la pente des '
                                                    'asymptotes\xa0?',
                                          'correct_answer': '1'},
                                   'it': {'prompt': 'Iperbole con $a=5$, $b=5$: qual è il valore '
                                                    'assoluto della pendenza degli asintoti?',
                                          'correct_answer': '1'}}},
 'kb-m-278-q4': {'prompt': 'Im rechtwinkligen Dreieck $ABC$ ist $\\angle C=90^{\\circ}$, $AC=3$, '
                           '$AB=6$. Wie gross ist $\\angle A$ in Grad?',
                 'correct_answer': '60',
                 'accepted_answers': ['60°', '60 Grad', 'A=60', 'A=60°', '∠A=60°'],
                 'explanation': '$\\cos A=\\frac{AC}{AB}=\\frac{3}{6}=\\frac{1}{2}$, also $\\angle '
                                'A=60^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the right-angled triangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $AC=3$, $AB=6$. Find $\\angle '
                                                   'A$ in degrees.',
                                         'correct_answer': '60'},
                                  'fr': {'prompt': 'Dans le triangle rectangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $AC=3$, $AB=6$. Quelle est la '
                                                   'mesure de $\\angle A$ en degrés\xa0?',
                                         'correct_answer': '60'},
                                  'it': {'prompt': 'Nel triangolo rettangolo $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $AC=3$, $AB=6$. Quanto misura '
                                                   '$\\angle A$ in gradi?',
                                         'correct_answer': '60'}}},
 'kb-m-156-q3': {'prompt': 'Für welche $x$ ist der Bruchterm $\\frac{x+1}{x^{2}-4}$ nicht '
                           'definiert? (Mehrere Lösungen durch Semikolon trennen.)',
                 'correct_answer': '2; -2',
                 'answers_unordered': True,
                 'explanation': 'Nicht definiert heisst, der Nenner ist 0: $x^{2}-4=0$, also $x=2$ '
                                'oder $x=-2$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'For which $x$ is the algebraic fraction '
                                                   '$\\frac{x+1}{x^{2}-4}$ undefined? (Separate '
                                                   'several answers with a semicolon.)',
                                         'correct_answer': '2; -2'},
                                  'fr': {'prompt': 'Pour quelles valeurs de $x$ la fraction '
                                                   "rationnelle $\\frac{x+1}{x^{2}-4}$ n'est-elle "
                                                   'pas définie\xa0? (Sépare plusieurs réponses '
                                                   'par un point-virgule.)',
                                         'correct_answer': '2; -2'},
                                  'it': {'prompt': 'Per quali $x$ la frazione algebrica '
                                                   '$\\frac{x+1}{x^{2}-4}$ non ha significato? '
                                                   '(Separa più risposte con un punto e virgola.)',
                                         'correct_answer': '2; -2'}}},
 'kb-m-h048-q2': {'prompt': 'Berechne $2^{\\log_{2}16}$.',
                  'correct_answer': '16',
                  'explanation': 'Zuerst logarithmieren, dann potenzieren: Man erhält wieder das '
                                 'Argument 16.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $2^{\\log_{2}16}$.',
                                          'correct_answer': '16'},
                                   'fr': {'prompt': 'Calcule $2^{\\log_{2}16}$.',
                                          'correct_answer': '16'},
                                   'it': {'prompt': 'Calcola $2^{\\log_{2}16}$.',
                                          'correct_answer': '16'}}},
 'kb-m-153-q5': {'prompt': 'Es gilt $x^{2}+y^{2}-4x+6y+13=0$. Berechne $x+y$.',
                 'correct_answer': '-1',
                 'accepted_answers': ['x+y=-1'],
                 'explanation': 'Quadratisch ergänzen: $(x-2)^{2}+(y+3)^{2}=0$, also $x=2$, '
                                '$y=-3$, $x+y=-1$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given $x^{2}+y^{2}-4x+6y+13=0$, find $x+y$.',
                                         'correct_answer': '-1'},
                                  'fr': {'prompt': 'On sait que $x^{2}+y^{2}-4x+6y+13=0$. Calcule '
                                                   '$x+y$.',
                                         'correct_answer': '-1'},
                                  'it': {'prompt': 'Sai che $x^{2}+y^{2}-4x+6y+13=0$. Calcola '
                                                   '$x+y$.',
                                         'correct_answer': '-1'}}},
 'kb-m-276-q5': {'prompt': 'Im rechtwinkligen Dreieck $ABC$ ist $\\angle C=90^{\\circ}$, $\\tan '
                           'A=\\frac{3}{4}$ und der Umfang von $\\triangle ABC$ ist 36. Berechne '
                           'die Länge der Hypotenuse $AB$.',
                 'correct_answer': '15',
                 'accepted_answers': ['AB=15'],
                 'explanation': 'Aus $\\tan A=\\frac{3}{4}$: Setze $BC=3k$, $AC=4k$, dann $AB=5k$. '
                                'Umfang $12k=36$, $k=3$, $AB=15$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the right-angled triangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $\\tan A=\\frac{3}{4}$ and the '
                                                   'perimeter of $\\triangle ABC$ is 36. Find the '
                                                   'length of the hypotenuse $AB$.',
                                         'correct_answer': '15'},
                                  'fr': {'prompt': 'Dans le triangle rectangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $\\tan A=\\frac{3}{4}$ et le '
                                                   'périmètre de $\\triangle ABC$ est 36. Calcule '
                                                   "la longueur de l'hypoténuse $AB$.",
                                         'correct_answer': '15'},
                                  'it': {'prompt': 'Nel triangolo rettangolo $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $\\tan A=\\frac{3}{4}$ e il '
                                                   'perimetro di $\\triangle ABC$ è 36. Calcola la '
                                                   "lunghezza dell'ipotenusa $AB$.",
                                         'correct_answer': '15'}}},
 'kb-m-237-q4': {'prompt': '$y$ ist umgekehrt proportional zu $x$. Für $x=2$ ist $y=-6$. Berechne '
                           '$y$ für $x=-4$.',
                 'correct_answer': '3',
                 'accepted_answers': ['y=3'],
                 'explanation': '$k=xy=2\\times(-6)=-12$, also $y=-\\frac{12}{x}$; für $x=-4$ ist '
                                '$y=-\\frac{12}{-4}=3$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$y$ is inversely proportional to $x$. When '
                                                   '$x=2$, $y=-6$. Find $y$ when $x=-4$.',
                                         'correct_answer': '3'},
                                  'fr': {'prompt': '$y$ est inversement proportionnel à $x$. Pour '
                                                   '$x=2$, $y=-6$. Calcule $y$ pour $x=-4$.',
                                         'correct_answer': '3'},
                                  'it': {'prompt': '$y$ è inversamente proporzionale a $x$. Per '
                                                   '$x=2$ si ha $y=-6$. Calcola $y$ per $x=-4$.',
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
 'kb-m-291-q2': {'prompt': 'Ein Plan hat den Massstab 1:50. Eine Wand ist auf dem Plan 8 cm lang. '
                           'Wie viele m ist sie in Wirklichkeit lang?',
                 'correct_answer': '4',
                 'accepted_answers': ['4 m'],
                 'explanation': 'Wirkliche Länge $= 8 \\cdot 50 = 400\\,\\text{cm} = 4$ m.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A plan has a scale of 1:50. A wall is 8 cm '
                                                   'long on the plan. How many m long is it in '
                                                   'reality?',
                                         'correct_answer': '4'},
                                  'fr': {'prompt': "Un plan est à l'échelle 1:50. Un mur y mesure "
                                                   '8 cm. Combien de m mesure-t-il en réalité\xa0?',
                                         'correct_answer': '4'},
                                  'it': {'prompt': 'Una pianta ha scala 1:50. Un muro sulla pianta '
                                                   'è lungo 8 cm. Quanti m è lungo in realtà?',
                                         'correct_answer': '4'}}},
 'kb-p-h041-q2': {'prompt': 'Ein Planet kann als homogene Kugel betrachtet werden, mit $GM = '
                            '4\\times 10^{14}$ m³/s² und Radius $R = 1\\times 10^{7}$ m. Wie gross '
                            'ist die Fallbeschleunigung an seiner Oberfläche in m/s², wenn man '
                            'seine Eigenrotation vernachlässigt? (nur Zahl)',
                  'correct_answer': '4',
                  'accepted_answers': ['4 m/s²', '4 m/s^2'],
                  'explanation': 'Ohne Eigenrotation gilt $mg = \\frac{GMm}{R^{2}}$, also $g = '
                                 '\\frac{GM}{R^{2}} = 4\\times 10^{14} : (1\\times 10^{7})^{2} = '
                                 '4$ m/s².',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A planet can be treated as a uniform sphere '
                                                    'with $GM = 4\\times 10^{14}$ m³/s² and radius '
                                                    '$R = 1\\times 10^{7}$ m. Ignoring its '
                                                    'rotation, what is the gravitational '
                                                    'acceleration at its surface in m/s²? (number '
                                                    'only)',
                                          'correct_answer': '4'},
                                   'fr': {'prompt': 'Une planète peut être considérée comme une '
                                                    'sphère homogène, avec $GM = 4\\times 10^{14}$ '
                                                    'm³/s² et un rayon $R = 1\\times 10^{7}$ m. En '
                                                    'négligeant sa rotation, quelle est '
                                                    "l'accélération de la pesanteur à sa surface "
                                                    'en m/s²\xa0? (nombre seulement)',
                                          'correct_answer': '4'},
                                   'it': {'prompt': 'Un pianeta può essere considerato una sfera '
                                                    'omogenea, con $GM = 4\\times 10^{14}$ m³/s² e '
                                                    'raggio $R = 1\\times 10^{7}$ m. Trascurando '
                                                    "la sua rotazione, quanto vale l'accelerazione "
                                                    'di gravità alla sua superficie in m/s²? (solo '
                                                    'il numero)',
                                          'correct_answer': '4'}}},
 'kb-m-h246-q4': {'prompt': 'Eine Wanderin wählt einen von drei Wegen, mit den '
                            'Wahrscheinlichkeiten $\\frac{1}{2}$, $\\frac{1}{3}$ und '
                            '$\\frac{1}{6}$. Auf diesen Wegen erreicht sie die Hütte mit den '
                            'Wahrscheinlichkeiten 1, $\\frac{1}{2}$ und 0. Wie gross ist die '
                            'Wahrscheinlichkeit, dass sie die Hütte erreicht? Gib das Ergebnis als '
                            'Bruch an.',
                  'correct_answer': '2/3',
                  'accepted_answers': ['8/12', '4/6'],
                  'explanation': 'Satz der totalen Wahrscheinlichkeit: $\\frac{1}{2}\\cdot 1 + '
                                 '\\frac{1}{3}\\cdot\\frac{1}{2} + \\frac{1}{6}\\cdot 0 = '
                                 '\\frac{1}{2} + \\frac{1}{6} + 0 = \\frac{2}{3}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A hiker chooses one of three paths with '
                                                    'probabilities $\\frac{1}{2}$, $\\frac{1}{3}$ '
                                                    'and $\\frac{1}{6}$. On these paths she '
                                                    'reaches the hut with probabilities 1, '
                                                    '$\\frac{1}{2}$ and 0. What is the probability '
                                                    'that she reaches the hut? Give the answer as '
                                                    'a fraction.',
                                          'correct_answer': '2/3',
                                          'accepted_answers': ['8/12', '4/6']},
                                   'fr': {'prompt': "Une randonneuse choisit l'un de trois chemins "
                                                    'avec les probabilités $\\frac{1}{2}$, '
                                                    '$\\frac{1}{3}$ et $\\frac{1}{6}$. Sur ces '
                                                    'chemins, elle atteint la cabane avec les '
                                                    'probabilités 1, $\\frac{1}{2}$ et 0. Quelle '
                                                    "est la probabilité qu'elle atteigne la "
                                                    'cabane\xa0? Donne le résultat sous forme de '
                                                    'fraction.',
                                          'correct_answer': '2/3',
                                          'accepted_answers': ['8/12', '4/6']},
                                   'it': {'prompt': "Un'escursionista sceglie uno di tre sentieri "
                                                    'con probabilità $\\frac{1}{2}$, '
                                                    '$\\frac{1}{3}$ e $\\frac{1}{6}$. Su questi '
                                                    'sentieri raggiunge la capanna con probabilità '
                                                    '1, $\\frac{1}{2}$ e 0. Qual è la probabilità '
                                                    'che raggiunga la capanna? Scrivi il risultato '
                                                    'come frazione.',
                                          'correct_answer': '2/3',
                                          'accepted_answers': ['8/12', '4/6']}}},
 'kb-p-h076-q3': {'prompt': 'Ein Elektromotor ist an 230 V angeschlossen, es fliessen 5 A, die '
                            'Spule hat 2 Ω. Welche mechanische Leistung in W gibt er ab? (nur '
                            'Zahl)',
                  'correct_answer': '1100',
                  'accepted_answers': ['1100 W', '1.1 kW'],
                  'explanation': 'Gesamtleistung $UI = 230 \\times 5 = 1150$ W, Wärmeleistung '
                                 '$I^{2}R = 25 \\times 2 = 50$ W, mechanische Leistung $= 1150 - '
                                 '50 = 1100$ W. Wer die Wärmeleistung mit $\\frac{U^{2}}{R}$ '
                                 'berechnet, erhält $\\frac{230^{2}}{2} = 26\\,450$ W, weit mehr '
                                 'als die Gesamtleistung von 1150 W, was offensichtlich unmöglich '
                                 'ist.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An electric motor is connected to 230 V, '
                                                    'draws 5 A, and its coil has 2 Ω. What '
                                                    'mechanical power in W does it deliver? '
                                                    '(number only)',
                                          'correct_answer': '1100'},
                                   'fr': {'prompt': 'Un moteur électrique est branché sur 230 V, '
                                                    'parcouru par 5 A, et sa bobine a une '
                                                    'résistance de 2 Ω. Quelle puissance mécanique '
                                                    'en W fournit-il\xa0? (nombre seulement)',
                                          'correct_answer': '1100'},
                                   'it': {'prompt': 'Un motore elettrico è collegato a 230 V, '
                                                    'assorbe 5 A e la sua bobina ha 2 Ω. Quale '
                                                    'potenza meccanica in W fornisce? (solo il '
                                                    'numero)',
                                          'correct_answer': '1100'}}},
 'kb-p-h100-q4': {'prompt': 'Ein waagrechtes Federpendel hat die Masse 0.1 kg, die Federkonstante '
                            '40 N/m und die Amplitude 5 cm; Reibung wird vernachlässigt. Wie gross '
                            'ist die Geschwindigkeit des Pendelkörpers beim Durchgang durch die '
                            'Gleichgewichtslage in m/s? (Nur den Zahlenwert angeben.)',
                  'correct_answer': '1',
                  'accepted_answers': ['1 m/s'],
                  'explanation': 'Energieerhaltung: $\\tfrac{1}{2}kA^{2} = \\tfrac{1}{2}mv^{2}$, '
                                 '$v = A\\sqrt{\\frac{k}{m}} = 0.05 \\times '
                                 '\\sqrt{\\frac{40}{0.1}} = 0.05 \\times 20 = 1$ m/s. Die '
                                 'Amplitude 5 cm muss zuerst in 0.05 m umgerechnet werden.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A horizontal spring oscillator has mass 0.1 '
                                                    'kg, spring constant 40 N/m and amplitude 5 '
                                                    'cm; friction is ignored. What is its speed as '
                                                    'it passes through the equilibrium position, '
                                                    'in m/s? (Enter the number only.)',
                                          'correct_answer': '1'},
                                   'fr': {'prompt': 'Un oscillateur à ressort horizontal a une '
                                                    'masse de 0.1 kg, une constante de raideur de '
                                                    '40 N/m et une amplitude de 5 cm\xa0; on '
                                                    'néglige les frottements. Quelle est sa '
                                                    "vitesse lorsqu'il passe par la position "
                                                    "d'équilibre, en m/s\xa0? (Indique seulement "
                                                    'la valeur numérique.)',
                                          'correct_answer': '1'},
                                   'it': {'prompt': 'Un oscillatore a molla orizzontale ha massa '
                                                    '0.1 kg, costante elastica 40 N/m e ampiezza 5 '
                                                    "cm; si trascura l'attrito. Quanto vale la sua "
                                                    'velocità quando passa per la posizione di '
                                                    'equilibrio, in m/s? (Indica solo il valore '
                                                    'numerico.)',
                                          'correct_answer': '1'}}},
 'kb-p-h031-q3': {'prompt': 'Ein Körper wird aus 45 m Höhe mit 40 m/s horizontal geworfen. Mit $g '
                            '= 10$ m/s² und ohne Luftwiderstand: Wie gross ist seine '
                            'Geschwindigkeit beim Aufprall in m/s? (Nur den Zahlenwert eingeben)',
                  'correct_answer': '50',
                  'accepted_answers': ['50 m/s'],
                  'explanation': 'Fallzeit $t = 3$ s, vertikale Geschwindigkeit $v_{y} = gt = 30$ '
                                 'm/s, horizontale Geschwindigkeit 40 m/s, resultierende '
                                 'Geschwindigkeit $v = \\sqrt{40^{2} + 30^{2}} = 50$ m/s. Wer '
                                 '$v_{x} + v_{y}$ einfach addiert, erhält 70.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An object is thrown horizontally at 40 m/s '
                                                    'from a height of 45 m. Taking $g = 10$ m/s² '
                                                    'and ignoring air resistance, what is its '
                                                    'speed in m/s when it hits the ground? (Enter '
                                                    'the number only)',
                                          'correct_answer': '50'},
                                   'fr': {'prompt': 'Un objet est lancé horizontalement à 40 m/s '
                                                    'depuis une hauteur de 45 m. Avec $g = 10$ '
                                                    "m/s² et sans résistance de l'air, quelle est "
                                                    'sa vitesse en m/s au moment où il touche le '
                                                    'sol\xa0? (Indique seulement la valeur '
                                                    'numérique)',
                                          'correct_answer': '50'},
                                   'it': {'prompt': 'Un corpo viene lanciato orizzontalmente a 40 '
                                                    "m/s da un'altezza di 45 m. Con $g = 10$ m/s² "
                                                    "e senza resistenza dell'aria, qual è la sua "
                                                    'velocità in m/s quando tocca terra? '
                                                    '(Inserisci solo il valore numerico)',
                                          'correct_answer': '50'}}},
 'kb-p-h060-q1': {'prompt': 'Eine positive Ladung $q = 2\\times 10^{-6}$ C wird im Feld von $A$ '
                            'nach $B$ verschoben; die elektrische Kraft verrichtet dabei die '
                            'Arbeit $6\\times 10^{-4}$ J. Wie gross ist die Spannung '
                            '$U_{\\text{AB}}$ zwischen $A$ und $B$ in V? (nur Zahl)',
                  'correct_answer': '300',
                  'accepted_answers': ['300 V'],
                  'explanation': '$U_{\\text{AB}} = \\frac{W_{\\text{AB}}}{q} = 6\\times 10^{-4} : '
                                 '2\\times 10^{-6} = 300$ V; positiv, also liegt das Potential von '
                                 '$A$ um 300 V höher als das von $B$.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A positive charge $q = 2\\times 10^{-6}$ C is '
                                                    'moved from $A$ to $B$ in a field, and the '
                                                    'electric force does $6\\times 10^{-4}$ J of '
                                                    'work. What is the potential difference '
                                                    '$U_{\\text{AB}}$ between $A$ and $B$, in V? '
                                                    '(number only)',
                                          'correct_answer': '300'},
                                   'fr': {'prompt': 'On déplace une charge positive $q = 2\\times '
                                                    '10^{-6}$ C de $A$ à $B$ dans un champ\xa0; la '
                                                    'force électrique fournit un travail de '
                                                    '$6\\times 10^{-4}$ J. Quelle est la '
                                                    'différence de potentiel $U_{\\text{AB}}$ '
                                                    'entre $A$ et $B$, en V\xa0? (nombre '
                                                    'seulement)',
                                          'correct_answer': '300'},
                                   'it': {'prompt': 'Una carica positiva $q = 2\\times 10^{-6}$ C '
                                                    'viene spostata da $A$ a $B$ in un campo e la '
                                                    'forza elettrica compie un lavoro di $6\\times '
                                                    '10^{-4}$ J. Quanto vale la differenza di '
                                                    'potenziale $U_{\\text{AB}}$ tra $A$ e $B$, in '
                                                    'V? (solo il numero)',
                                          'correct_answer': '300'}}},
 'zap-stoa-zap1-2026-9b-v1': {'prompt': 'Nora geht zu Fuss von ihrem Haus zu Bens Haus. Ben fährt '
                                        'gleichzeitig mit dem Velo von seinem Haus zu Noras Haus '
                                        'und sofort wieder zurück. Die Strecke zwischen den beiden '
                                        'Häusern beträgt 4500 m. Beide bewegen sich mit konstanter '
                                        'Geschwindigkeit, Ben dreimal so schnell wie Nora. 9 '
                                        'Minuten nach dem Start begegnen sie sich zum ersten Mal.\n'
                                        '\n'
                                        'Wie viele Minuten nach dem Start begegnen sie sich zum '
                                        'zweiten Mal?',
                              'correct_answer': '18',
                              'accepted_answers': ['18 min', '18 Minuten'],
                              'explanation': 'Nora geht $1125$ m in 9 min, also $125$ m/min; Ben '
                                             'fährt $375$ m/min.\n'
                                             'Ben ist nach $4500 : 375 = 12$ min bei Noras Haus; '
                                             'Nora hat dann $1500$ m Vorsprung.\n'
                                             'Ben holt $375 - 125 = 250$ m pro Minute auf: $1500 : '
                                             '250 = 6$ min, also nach 18 min.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'Nora walks from her house to '
                                                                "Ben's house. At the same time, "
                                                                'Ben cycles from his house to '
                                                                "Nora's house and straight back "
                                                                'again. The distance between the '
                                                                'two houses is 4500 m. Both move '
                                                                'at a constant speed, Ben three '
                                                                'times as fast as Nora. They meet '
                                                                'for the first time 9 minutes '
                                                                'after the start.\n'
                                                                '\n'
                                                                'How many minutes after the start '
                                                                'do they meet for the second time?',
                                                      'correct_answer': '18',
                                                      'accepted_answers': ['18 min',
                                                                           '18 minutes',
                                                                           '18 mins']},
                                               'fr': {'prompt': 'Nora va à pied de sa maison à '
                                                                'celle de Ben. Au même moment, Ben '
                                                                "part à vélo de sa maison jusqu'à "
                                                                'celle de Nora et revient '
                                                                'aussitôt. La distance entre les '
                                                                'deux maisons est de 4500 m. Tous '
                                                                'deux se déplacent à vitesse '
                                                                'constante, Ben trois fois plus '
                                                                'vite que Nora. Ils se croisent '
                                                                'pour la première fois 9 minutes '
                                                                'après le départ.\n'
                                                                '\n'
                                                                'Combien de minutes après le '
                                                                'départ se rencontrent-ils pour la '
                                                                'deuxième fois\xa0?',
                                                      'correct_answer': '18',
                                                      'accepted_answers': ['18 min', '18 minutes']},
                                               'it': {'prompt': 'Nora va a piedi da casa sua a '
                                                                'casa di Ben. Nello stesso momento '
                                                                'Ben va in bici da casa sua a casa '
                                                                'di Nora e torna subito indietro. '
                                                                'La distanza tra le due case è di '
                                                                '4500 m. Entrambi si muovono a '
                                                                'velocità costante, Ben tre volte '
                                                                'più veloce di Nora. Si incontrano '
                                                                'per la prima volta 9 minuti dopo '
                                                                'la partenza.\n'
                                                                '\n'
                                                                'Quanti minuti dopo la partenza si '
                                                                'incontrano per la seconda volta?',
                                                      'correct_answer': '18',
                                                      'accepted_answers': ['18 min',
                                                                           '18 minuti']}}},
 'kb-zap-stoa-zap1-2016-8c-v1': {'prompt': 'Jonas klebt aus kleinen Holzwürfelchen einen grossen '
                                           'Würfel mit 5 Würfelchen pro Kante zusammen und '
                                           'streicht ihn aussen auf allen Seiten blau an. Danach '
                                           'nimmt er Würfelchen so heraus, dass in drei Richtungen '
                                           'ein durchgehendes Loch durch die Mitte entsteht (siehe '
                                           'Skizze). Wie viele Quadrate des durchlöcherten Würfels '
                                           'sind blau bemalt?',
                                 'correct_answer': '144',
                                 'accepted_answers': ['144 Quadrate'],
                                 'explanation': 'Vor dem Herausnehmen hat jede der 6 Seiten $5 '
                                                '\\cdot 5 = 25$ blaue Quadrate, zusammen $6 \\cdot '
                                                '25 = 150$. Bei jedem der 6 Lochenden fehlt aussen '
                                                'ein blaues Quadrat. Die Wände in den Löchern sind '
                                                'unbemalt. Es bleiben $150 - 6 = 144$ blaue '
                                                'Quadrate.',
                                 'subject_id': 'mathematics',
                                 'translations': {'en': {'prompt': 'Jonas glues small wooden cubes '
                                                                   'together into a large cube '
                                                                   'with 5 small cubes along each '
                                                                   'edge and paints it blue on all '
                                                                   'its outer faces. Then he takes '
                                                                   'out small cubes so that a hole '
                                                                   'runs right through the middle '
                                                                   'in three directions (see '
                                                                   'sketch). How many squares of '
                                                                   'the cube with holes are '
                                                                   'painted blue?',
                                                         'correct_answer': '144',
                                                         'accepted_answers': ['144 squares']},
                                                  'fr': {'prompt': 'Jonas colle de petits cubes en '
                                                                   'bois pour former un grand cube '
                                                                   'de 5 petits cubes par arête, '
                                                                   'puis il le peint en bleu sur '
                                                                   'toutes ses faces extérieures. '
                                                                   'Ensuite, il retire des petits '
                                                                   "cubes de sorte qu'un trou "
                                                                   'traverse le milieu de part en '
                                                                   'part dans trois directions '
                                                                   '(voir le croquis). Combien de '
                                                                   'carrés du cube troué sont '
                                                                   'peints en bleu\xa0?',
                                                         'correct_answer': '144',
                                                         'accepted_answers': ['144 carrés']},
                                                  'it': {'prompt': 'Jonas incolla dei cubetti di '
                                                                   'legno formando un grande cubo '
                                                                   'con 5 cubetti per spigolo e lo '
                                                                   'dipinge di blu su tutte le '
                                                                   'facce esterne. Poi toglie dei '
                                                                   'cubetti in modo che un foro '
                                                                   'attraversi il centro da parte '
                                                                   'a parte in tre direzioni (vedi '
                                                                   'schizzo). Quanti quadrati del '
                                                                   'cubo forato sono dipinti di '
                                                                   'blu?',
                                                         'correct_answer': '144',
                                                         'accepted_answers': ['144 quadrati']}}},
 'zap-stoa-zap1-d0837-1b-v1': {'prompt': 'Noah und Elif besuchen zusammen ein Konzert. Sie treffen '
                                         'sich um 18.55 Uhr, der Weg zur Konzerthalle dauert 28 '
                                         'Minuten. Das Konzert beginnt um 19.35 Uhr. Ein Eintritt '
                                         'kostet 24.00 Fr., dazu kauft jede Person ein Getränk für '
                                         '7.50 Fr. Noah bezahlt seinen Teil mit einer 50er-Note, '
                                         'Elif ihren Teil mit zwei 20er-Noten. Das Konzert dauert '
                                         '1 h 55 min, dazu kommt eine Pause von 25 Minuten. Nach '
                                         'dem Konzert essen die beiden noch etwas und '
                                         'verabschieden sich um 23.20 Uhr.\n'
                                         '\n'
                                         'Wie viele Franken Rückgeld bekommt Elif?',
                               'correct_answer': '8.50',
                               'accepted_answers': ['8.50 Fr.',
                                                    'Fr. 8.50',
                                                    '8.50 CHF',
                                                    'CHF 8.50',
                                                    '8.50 Franken',
                                                    '8.50'],
                               'explanation': 'Elifs Teil: $24.00 + 7.50 = 31.50$ Fr.\n'
                                              'Sie bezahlt mit zwei 20er-Noten, also 40 Fr.: $40 - '
                                              '31.50 = 8.50$ Fr.',
                               'subject_id': 'math',
                               'translations': {'en': {'prompt': 'Noah and Elif go to a concert '
                                                                 'together. They meet at 18.55, '
                                                                 'and the walk to the concert hall '
                                                                 'takes 28 minutes. The concert '
                                                                 'starts at 19.35. A ticket costs '
                                                                 '24.00 CHF, and each person also '
                                                                 'buys a drink for 7.50 CHF. Noah '
                                                                 'pays his share with a 50-franc '
                                                                 'note, Elif pays hers with two '
                                                                 '20-franc notes. The concert '
                                                                 'lasts 1 h 55 min, plus a '
                                                                 '25-minute interval. After the '
                                                                 'concert the two have something '
                                                                 'to eat and say goodbye at '
                                                                 '23.20.\n'
                                                                 '\n'
                                                                 'How many francs in change does '
                                                                 'Elif get?',
                                                       'correct_answer': '8.50',
                                                       'accepted_answers': ['CHF 8.50',
                                                                            '8.50 CHF',
                                                                            '8.50 francs',
                                                                            '8.50 Swiss francs',
                                                                            '8.50 Fr.',
                                                                            'Fr. 8.50',
                                                                            '8.50']},
                                                'fr': {'prompt': 'Noah et Elif vont ensemble à un '
                                                                 'concert. Ils se retrouvent à '
                                                                 "18.55, et le trajet jusqu'à la "
                                                                 'salle de concert dure 28 '
                                                                 'minutes. Le concert commence à '
                                                                 '19.35. Une entrée coûte 24.00 '
                                                                 'Fr., et chaque personne achète '
                                                                 'en plus une boisson à 7.50 Fr. '
                                                                 'Noah paie sa part avec un billet '
                                                                 'de 50 francs, Elif paie la '
                                                                 'sienne avec deux billets de 20 '
                                                                 'francs. Le concert dure 1 h 55 '
                                                                 "min, auxquelles s'ajoute une "
                                                                 'pause de 25 minutes. Après le '
                                                                 'concert, les deux mangent encore '
                                                                 'quelque chose et se quittent à '
                                                                 '23.20.\n'
                                                                 '\n'
                                                                 'Combien de francs Elif '
                                                                 'reçoit-elle en retour\xa0?',
                                                       'correct_answer': '8.50',
                                                       'accepted_answers': ['8.50 fr.',
                                                                            '8.50 CHF',
                                                                            'CHF 8.50',
                                                                            '8.50 francs',
                                                                            'Fr. 8.50',
                                                                            '8.50']},
                                                'it': {'prompt': 'Noah ed Elif vanno insieme a un '
                                                                 'concerto. Si incontrano alle '
                                                                 '18.55 e il tragitto fino alla '
                                                                 'sala concerti dura 28 minuti. Il '
                                                                 'concerto inizia alle 19.35. Un '
                                                                 "biglietto d'entrata costa 24.00 "
                                                                 'Fr. e ogni persona compra anche '
                                                                 'una bibita a 7.50 Fr. Noah paga '
                                                                 'la sua parte con una banconota '
                                                                 'da 50 franchi, Elif paga la sua '
                                                                 'con due banconote da 20 franchi. '
                                                                 'Il concerto dura 1 h 55 min, più '
                                                                 'una pausa di 25 minuti. Dopo il '
                                                                 'concerto i due mangiano ancora '
                                                                 'qualcosa e si salutano alle '
                                                                 '23.20.\n'
                                                                 '\n'
                                                                 'Quanti franchi di resto riceve '
                                                                 'Elif?',
                                                       'correct_answer': '8.50',
                                                       'accepted_answers': ['8.50 fr.',
                                                                            '8.50 CHF',
                                                                            'CHF 8.50',
                                                                            '8.50 franchi',
                                                                            'fr. 8.50',
                                                                            '8.50']}}},
 'zap-stoa-zap1-2019-8-v1': {'prompt': 'Aus den Ziffern 2, 4, 6, 7 und 8 werden fünfstellige '
                                       'Zahlen gebildet; jede Ziffer kommt genau einmal vor. Die '
                                       'Zahlen sollen durch 4 teilbar sein, grösser als 50 000 '
                                       'sein, und ihre erste Ziffer soll kleiner sein als ihre '
                                       'zweite Ziffer. Wie viele solche Zahlen gibt es?',
                             'correct_answer': '8',
                             'accepted_answers': ['8 Zahlen'],
                             'explanation': 'Grösser als 50 000: Die erste Ziffer ist 6 oder 7 '
                                            '(bei 8 gibt es keine grössere zweite Ziffer).\n'
                                            'Erste Ziffer 6: zweite 7 oder 8. Erste Ziffer 7: '
                                            'zweite 8.\n'
                                            'Die letzten zwei Ziffern müssen eine durch 4 teilbare '
                                            'Zahl bilden; so findet man 67248, 67284, 67428, '
                                            '67824, 68472, 68724, 78264, 78624.\n'
                                            'Das sind 8 Zahlen.',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'Five-digit numbers are formed from '
                                                               'the digits 2, 4, 6, 7 and 8; each '
                                                               'digit appears exactly once. The '
                                                               'numbers must be divisible by 4, be '
                                                               'greater than 50 000, and their '
                                                               'first digit must be smaller than '
                                                               'their second digit. How many such '
                                                               'numbers are there?',
                                                     'correct_answer': '8',
                                                     'accepted_answers': ['8 numbers']},
                                              'fr': {'prompt': 'Avec les chiffres 2, 4, 6, 7 et 8, '
                                                               'on forme des nombres à cinq '
                                                               'chiffres\xa0; chaque chiffre '
                                                               'apparaît exactement une fois. Les '
                                                               'nombres doivent être divisibles '
                                                               'par 4, plus grands que 50 000, et '
                                                               'leur premier chiffre doit être '
                                                               'plus petit que leur deuxième '
                                                               'chiffre. Combien y a-t-il de tels '
                                                               'nombres\xa0?',
                                                     'correct_answer': '8',
                                                     'accepted_answers': ['8 nombres']},
                                              'it': {'prompt': 'Con le cifre 2, 4, 6, 7 e 8 si '
                                                               'formano numeri di cinque cifre; '
                                                               'ogni cifra compare esattamente una '
                                                               'volta. I numeri devono essere '
                                                               'divisibili per 4 e maggiori di 50 '
                                                               '000, e la loro prima cifra deve '
                                                               'essere minore della seconda. '
                                                               'Quanti numeri di questo tipo ci '
                                                               'sono?',
                                                     'correct_answer': '8',
                                                     'accepted_answers': ['8 numeri']}}},
 'kb-m-p035-q3': {'prompt': 'Im Obstgarten stehen insgesamt 40 Pfirsich- und Birnbäume, davon 18 '
                            'Pfirsichbäume. Wie viele Birnbäume sind es?',
                  'correct_answer': '22',
                  'accepted_answers': ['22 Birnbäume'],
                  'explanation': 'Birnbäume = alle Bäume minus Pfirsichbäume: $40 - 18$. $40 - 10 '
                                 '= 30$, $30 - 8 = 22$. Es sind 22 Birnbäume.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'An orchard has 40 peach and pear trees in '
                                                    'total, 18 of them peach trees. How many pear '
                                                    'trees are there?',
                                          'correct_answer': '22',
                                          'accepted_answers': ['22 pear trees',
                                                               '22 trees',
                                                               '22 pear-trees']},
                                   'fr': {'prompt': 'Un verger compte 40 pêchers et poiriers en '
                                                    'tout, dont 18 pêchers. Combien y a-t-il de '
                                                    'poiriers\xa0?',
                                          'correct_answer': '22',
                                          'accepted_answers': ['22 poiriers']},
                                   'it': {'prompt': 'In un frutteto ci sono in tutto 40 peschi e '
                                                    'peri, di cui 18 peschi. Quanti peri ci sono?',
                                          'correct_answer': '22',
                                          'accepted_answers': ['22 peri']}}},
 'kb-m-118-q5': {'prompt': 'Beim Beweis, dass die Summe der Aussenwinkel eines Dreiecks 360° '
                           'beträgt, nimmt man an jeder Ecke von $\\triangle ABC$ einen '
                           'Aussenwinkel; Innen- und Aussenwinkel an einer Ecke sind Nebenwinkel. '
                           'Wie viele Grad ergeben die Innen- und Aussenwinkel an allen drei Ecken '
                           'zusammen?',
                 'correct_answer': '540',
                 'accepted_answers': ['540°', '540 °'],
                 'explanation': 'An jeder Ecke ergeben Innen- und Aussenwinkel zusammen 180°, an '
                                'den drei Ecken also $3\\times 180^{\\circ} = 540^{\\circ}$. Zieht '
                                'man die Winkelsumme 180° ab, erhält man die Summe der '
                                'Aussenwinkel 360°.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'To prove that the exterior angles of a '
                                                   'triangle add up to 360°, take one exterior '
                                                   'angle at each vertex of $\\triangle ABC$; at '
                                                   'each vertex the interior and exterior angles '
                                                   'are adjacent angles on a straight line. How '
                                                   'many degrees do the interior and exterior '
                                                   'angles at all three vertices add up to?',
                                         'correct_answer': '540'},
                                  'fr': {'prompt': 'Pour démontrer que la somme des angles '
                                                   "extérieurs d'un triangle vaut 360°, on prend "
                                                   'un angle extérieur en chaque sommet de '
                                                   '$\\triangle ABC$\xa0; en chaque sommet, '
                                                   "l'angle intérieur et l'angle extérieur sont "
                                                   'adjacents supplémentaires. Combien de degrés '
                                                   'font ensemble les angles intérieurs et '
                                                   'extérieurs aux trois sommets\xa0?',
                                         'correct_answer': '540'},
                                  'it': {'prompt': 'Per dimostrare che la somma degli angoli '
                                                   'esterni di un triangolo è 360°, si prende un '
                                                   'angolo esterno in ogni vertice di $\\triangle '
                                                   "ABC$; in ogni vertice l'angolo interno e "
                                                   'quello esterno sono adiacenti supplementari. '
                                                   'Quanti gradi fanno insieme gli angoli interni '
                                                   'ed esterni nei tre vertici?',
                                         'correct_answer': '540'}}},
 'kb-p-h104-q4': {'prompt': 'Auf einem waagrechten elastischen Seil läuft eine Welle mit 4 m/s '
                            'nach rechts. Die Punkte $A$ und $B$ sind 10 m voneinander entfernt '
                            '($B$ rechts von $A$). Wie viele Sekunden später als $A$ beginnt $B$ '
                            'zu schwingen? (nur Zahl)',
                  'correct_answer': '2.5',
                  'accepted_answers': ['2.5 s'],
                  'explanation': 'Die Welle breitet sich gleichförmig aus; $B$ beginnt um $t = '
                                 '\\frac{x}{v} = 10\\,\\text{m} : 4\\,\\text{m/s} = 2.5$ s später '
                                 'zu schwingen. Die Teilchen selbst bewegen sich nicht mit 4 m/s; '
                                 '4 m/s ist die Ausbreitungsgeschwindigkeit der Schwingung.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A wave travels to the right along a '
                                                    'horizontal elastic rope at 4 m/s. Points $A$ '
                                                    'and $B$ are 10 m apart ($B$ to the right of '
                                                    '$A$). How many seconds later than $A$ does '
                                                    '$B$ start to oscillate? (number only)',
                                          'correct_answer': '2.5'},
                                   'fr': {'prompt': 'Une onde se propage vers la droite à 4 m/s '
                                                    'sur une corde élastique horizontale. Les '
                                                    'points $A$ et $B$ sont distants de 10 m ($B$ '
                                                    'à droite de $A$). Combien de secondes après '
                                                    '$A$ le point $B$ commence-t-il à osciller\xa0'
                                                    '? (nombre seulement)',
                                          'correct_answer': '2.5'},
                                   'it': {'prompt': "Su una corda elastica orizzontale un'onda si "
                                                    'propaga verso destra a 4 m/s. I punti $A$ e '
                                                    '$B$ distano 10 m ($B$ a destra di $A$). '
                                                    'Quanti secondi dopo $A$ inizia a oscillare '
                                                    '$B$? (solo il numero)',
                                          'correct_answer': '2.5'}}},
 'kb-m-h135-q3': {'prompt': 'Die Ergebnismenge hat 5 Ergebnisse, ein Ereignis enthält alle 5. Wie '
                            'gross ist seine Wahrscheinlichkeit nach Laplace?',
                  'correct_answer': '1',
                  'accepted_answers': ['5/5', '100%', '100 %'],
                  'explanation': 'Alle Ergebnisse gehören zum Ereignis, die Wahrscheinlichkeit ist '
                                 '1; es ist das sichere Ereignis.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The sample space has 5 outcomes and an event '
                                                    'contains all 5 of them. What is its classical '
                                                    'probability?',
                                          'correct_answer': '1'},
                                   'fr': {'prompt': "L'univers compte 5 issues et un événement les "
                                                    'contient toutes les 5. Quelle est sa '
                                                    "probabilité en situation d'équiprobabilité\xa0"
                                                    '?',
                                          'correct_answer': '1'},
                                   'it': {'prompt': 'Lo spazio campionario ha 5 esiti e un evento '
                                                    'li contiene tutti e 5. Qual è la sua '
                                                    'probabilità classica?',
                                          'correct_answer': '1'}}},
 'kb-m-303-q3': {'prompt': 'In den Daten 3, 4, 5, 6, 7 wird 7 durch 57 ersetzt. Um wie viel steigt '
                           'der Mittelwert?',
                 'correct_answer': '10',
                 'explanation': 'Alter Mittelwert $25:5=5$, neuer Mittelwert $75:5=15$, Zunahme '
                                '10; der Median bleibt 5 und ändert sich nicht.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the data 3, 4, 5, 6, 7, the 7 is replaced '
                                                   'by 57. By how much does the mean increase?',
                                         'correct_answer': '10'},
                                  'fr': {'prompt': 'Dans les données 3, 4, 5, 6, 7, on remplace 7 '
                                                   'par 57. De combien la moyenne '
                                                   'augmente-t-elle\xa0?',
                                         'correct_answer': '10'},
                                  'it': {'prompt': 'Nei dati 3, 4, 5, 6, 7 si sostituisce 7 con '
                                                   '57. Di quanto aumenta la media?',
                                         'correct_answer': '10'}}},
 'kb-m-216-q4': {'prompt': 'Geordnete Daten 2, 4, 5, 7, 9, 11, 12 (7 Werte). Bei einer ungeraden '
                           'Anzahl lässt man den Median weg und nimmt den Median der ersten und '
                           'der letzten 3 Werte als erstes und drittes Quartil. Bestimme den '
                           'Quartilsabstand.',
                 'correct_answer': '7',
                 'explanation': 'Ohne den Median 7 hat die erste Hälfte 2, 4, 5 den Median 4, die '
                                'zweite Hälfte 9, 11, 12 den Median 11; Quartilsabstand$=11-4=7$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Ordered data 2, 4, 5, 7, 9, 11, 12 (7 values). '
                                                   'With an odd number of values, leave out the '
                                                   'median and take the medians of the first and '
                                                   'last 3 values as the lower and upper '
                                                   'quartiles. Find the interquartile range.',
                                         'correct_answer': '7'},
                                  'fr': {'prompt': 'Données ordonnées 2, 4, 5, 7, 9, 11, 12 (7 '
                                                   'valeurs). Avec un nombre impair de valeurs, on '
                                                   'retire la médiane et on prend la médiane des 3 '
                                                   'premières et des 3 dernières valeurs comme '
                                                   'premier et troisième quartile. Détermine '
                                                   "l'écart interquartile.",
                                         'correct_answer': '7'},
                                  'it': {'prompt': 'Dati ordinati 2, 4, 5, 7, 9, 11, 12 (7 '
                                                   'valori). Con un numero dispari di valori si '
                                                   'toglie la mediana e si prende la mediana dei '
                                                   'primi e degli ultimi 3 valori come primo e '
                                                   'terzo quartile. Determina lo scarto '
                                                   'interquartile.',
                                         'correct_answer': '7'}}},
 'kb-m-270-q2': {'prompt': 'Zwei ähnliche Vielecke haben das Ähnlichkeitsverhältnis 2:3. Eine '
                           'Seite des kleineren Vielecks ist 6 cm lang. Berechne die entsprechende '
                           'Seite des grösseren Vielecks (in cm).',
                 'correct_answer': '9',
                 'accepted_answers': ['9 cm'],
                 'explanation': 'Entsprechende Seiten stehen im Ähnlichkeitsverhältnis: '
                                '$\\frac{6}{x}=\\frac{2}{3}$, also $x=9$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Two similar polygons have a scale factor of '
                                                   '2:3. One side of the smaller polygon is 6 cm. '
                                                   'Find the corresponding side of the larger '
                                                   'polygon (in cm).',
                                         'correct_answer': '9'},
                                  'fr': {'prompt': 'Deux polygones semblables ont un rapport de '
                                                   'similitude de 2:3. Un côté du petit polygone '
                                                   'mesure 6 cm. Calcule le côté correspondant du '
                                                   'grand polygone (en cm).',
                                         'correct_answer': '9'},
                                  'it': {'prompt': 'Due poligoni simili hanno rapporto di '
                                                   'similitudine 2:3. Un lato del poligono più '
                                                   'piccolo misura 6 cm. Calcola il lato '
                                                   'corrispondente del poligono più grande (in '
                                                   'cm).',
                                         'correct_answer': '9'}}},
 'kb-m-p167-q1': {'prompt': 'Erweitere $\\frac{1}{2}$ mit 3. Wie heisst der neue Zähler?',
                  'correct_answer': '3',
                  'explanation': '$\\frac{1}{2} = \\frac{1\\cdot 3}{2\\cdot 3} = \\frac{3}{6}$, '
                                 'der neue Zähler ist 3.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Multiply the numerator and denominator of '
                                                    '$\\frac{1}{2}$ by 3. What is the new '
                                                    'numerator?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': 'Amplifie $\\frac{1}{2}$ par 3. Quel est le '
                                                    'nouveau numérateur\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': 'Amplifica $\\frac{1}{2}$ per 3. Qual è il '
                                                    'nuovo numeratore?',
                                          'correct_answer': '3'}}},
 'kb-m-h071-q1': {'prompt': 'Berechne $\\sin 30^{\\circ}\\cos 60^{\\circ}+\\cos 30^{\\circ}\\sin '
                            '60^{\\circ}$. Es gilt $\\sin 30^{\\circ}=\\cos '
                            '60^{\\circ}=\\frac{1}{2}$ und $\\cos 30^{\\circ}=\\sin '
                            '60^{\\circ}=\\frac{\\sqrt{3}}{2}$.',
                  'correct_answer': '1',
                  'accepted_answers': ['4/4', '2/2'],
                  'explanation': '$\\left(\\frac{1}{2}\\right)\\cdot\\left(\\frac{1}{2}\\right)+\\left(\\frac{\\sqrt{3}}{2}\\right)\\cdot\\left(\\frac{\\sqrt{3}}{2}\\right)=\\frac{1}{4}+\\frac{3}{4}=1$. '
                                 'Das ist $\\sin 90^{\\circ}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compute $\\sin 30^{\\circ}\\cos '
                                                    '60^{\\circ}+\\cos 30^{\\circ}\\sin '
                                                    '60^{\\circ}$. Given: $\\sin 30^{\\circ}=\\cos '
                                                    '60^{\\circ}=\\frac{1}{2}$, $\\cos '
                                                    '30^{\\circ}=\\sin '
                                                    '60^{\\circ}=\\frac{\\sqrt{3}}{2}$.',
                                          'correct_answer': '1'},
                                   'fr': {'prompt': 'Calcule $\\sin 30^{\\circ}\\cos '
                                                    '60^{\\circ}+\\cos 30^{\\circ}\\sin '
                                                    '60^{\\circ}$. On sait que $\\sin '
                                                    '30^{\\circ}=\\cos 60^{\\circ}=\\frac{1}{2}$ '
                                                    'et $\\cos 30^{\\circ}=\\sin '
                                                    '60^{\\circ}=\\frac{\\sqrt{3}}{2}$.',
                                          'correct_answer': '1'},
                                   'it': {'prompt': 'Calcola $\\sin 30^{\\circ}\\cos '
                                                    '60^{\\circ}+\\cos 30^{\\circ}\\sin '
                                                    '60^{\\circ}$. Si sa che $\\sin '
                                                    '30^{\\circ}=\\cos 60^{\\circ}=\\frac{1}{2}$ e '
                                                    '$\\cos 30^{\\circ}=\\sin '
                                                    '60^{\\circ}=\\frac{\\sqrt{3}}{2}$.',
                                          'correct_answer': '1'}}},
 'kb-m-018-q5': {'prompt': 'Berechne '
                           '$\\left(-\\frac{1}{2}+\\frac{2}{3}\\right):\\left(-\\frac{1}{6}\\right)\\times(-5)$.',
                 'correct_answer': '5',
                 'explanation': 'In der Klammer: $-\\frac{1}{2}+\\frac{2}{3}=\\frac{1}{6}$; '
                                '$\\frac{1}{6}:\\left(-\\frac{1}{6}\\right)=-1$; '
                                '$-1\\times(-5)=5$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate '
                                                   '$\\left(-\\frac{1}{2}+\\frac{2}{3}\\right)\\div\\left(-\\frac{1}{6}\\right)\\times(-5)$.',
                                         'correct_answer': '5'},
                                  'fr': {'prompt': 'Calcule '
                                                   '$\\left(-\\frac{1}{2}+\\frac{2}{3}\\right):\\left(-\\frac{1}{6}\\right)\\times(-5)$.',
                                         'correct_answer': '5'},
                                  'it': {'prompt': 'Calcola '
                                                   '$\\left(-\\frac{1}{2}+\\frac{2}{3}\\right):\\left(-\\frac{1}{6}\\right)\\times(-5)$.',
                                         'correct_answer': '5'}}},
 'kb-m-p179-q1': {'prompt': 'Rechne: $20\\times\\frac{1}{4} = ?$',
                  'correct_answer': '5',
                  'accepted_answers': ['20/4', '10/2'],
                  'explanation': '$\\frac{1}{4}$ von 20 ist 5.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate: $20\\times\\frac{1}{4} = ?$',
                                          'correct_answer': '5'},
                                   'fr': {'prompt': 'Calcule\xa0: $20\\times\\frac{1}{4} = ?$',
                                          'correct_answer': '5'},
                                   'it': {'prompt': 'Calcola: $20\\times\\frac{1}{4} = ?$',
                                          'correct_answer': '5'}}},
 'kb-p-h042-q4': {'prompt': 'Nimm für die erste kosmische Geschwindigkeit der Erde 8 km/s an. Ein '
                            'Planet hat $\\frac{1}{8}$ der Erdmasse und $\\frac{1}{2}$ des '
                            'Erdradius. Wie gross ist seine erste kosmische Geschwindigkeit in '
                            'km/s? (nur Zahl)',
                  'correct_answer': '4',
                  'accepted_answers': ['4 km/s'],
                  'explanation': '$v = \\sqrt{\\frac{GM}{R}}$, also $\\frac{v_{P}}{v_{E}} = '
                                 '\\sqrt{\\frac{\\frac{1}{8}}{\\frac{1}{2}}} = '
                                 '\\sqrt{\\frac{1}{4}} = \\frac{1}{2}$ und damit $v_{P} = 4$ km/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': "Take the Earth's first cosmic velocity as 8 "
                                                    'km/s. A planet has $\\frac{1}{8}$ of the '
                                                    "Earth's mass and $\\frac{1}{2}$ of its "
                                                    "radius. What is the planet's first cosmic "
                                                    'velocity in km/s? (number only)',
                                          'correct_answer': '4'},
                                   'fr': {'prompt': 'On prend 8 km/s pour la première vitesse '
                                                    'cosmique de la Terre. Une planète a une masse '
                                                    'égale à $\\frac{1}{8}$ de celle de la Terre '
                                                    'et un rayon égal à $\\frac{1}{2}$ de celui de '
                                                    'la Terre. Quelle est sa première vitesse '
                                                    'cosmique en km/s\xa0? (nombre seulement)',
                                          'correct_answer': '4'},
                                   'it': {'prompt': 'Si prenda 8 km/s come prima velocità cosmica '
                                                    'della Terra. Un pianeta ha $\\frac{1}{8}$ '
                                                    'della massa terrestre e $\\frac{1}{2}$ del '
                                                    'raggio terrestre. Qual è la sua prima '
                                                    'velocità cosmica in km/s? (solo il numero)',
                                          'correct_answer': '4'}}},
 'kb-m-001-q3': {'prompt': 'Wie viele der sieben Zahlen $-5$, 0, 3, $-0.2$, 8, $-\\frac{1}{3}$, '
                           '0.5 sind negativ?',
                 'correct_answer': '3',
                 'accepted_answers': ['3 Zahlen', '3 negative Zahlen', '3 von 7'],
                 'explanation': 'Negativ sind $-5$, $-0.2$ und $-\\frac{1}{3}$, also 3 Zahlen; 0 '
                                'ist nicht negativ.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'How many of the seven numbers $-5$, 0, 3, '
                                                   '$-0.2$, 8, $-\\frac{1}{3}$, 0.5 are negative?',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 numbers',
                                                              '3 negative numbers',
                                                              '3 out of 7',
                                                              '3 of 7']},
                                  'fr': {'prompt': 'Parmi les sept nombres $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5, combien sont strictement '
                                                   'négatifs\xa0?',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 nombres',
                                                              '3 nombres négatifs',
                                                              '3 sur 7']},
                                  'it': {'prompt': 'Quanti dei sette numeri $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5 sono negativi?',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 numeri',
                                                              '3 numeri negativi',
                                                              '3 su 7']}}},
 'kb-m-003-q3': {'prompt': 'Wie viele der sechs Zahlen $-3$, 0, $\\frac{5}{2}$, $-0.5$, 8, '
                           '$-\\frac{1}{4}$ sind ganze Zahlen?',
                 'correct_answer': '3',
                 'accepted_answers': ['3 Zahlen', '3 ganze Zahlen', '3 von 6'],
                 'explanation': 'Ganze Zahlen sind positive ganze Zahlen, 0 und negative ganze '
                                'Zahlen: $-3$, 0 und 8, also 3 Zahlen; die übrigen sind Brüche.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'How many of the six numbers $-3$, 0, '
                                                   '$\\frac{5}{2}$, $-0.5$, 8, $-\\frac{1}{4}$ are '
                                                   'integers?',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 numbers',
                                                              '3 integers',
                                                              '3 whole numbers',
                                                              '3 out of 6',
                                                              '3 of 6']},
                                  'fr': {'prompt': 'Parmi les six nombres $-3$, 0, $\\frac{5}{2}$, '
                                                   '$-0.5$, 8, $-\\frac{1}{4}$, combien sont des '
                                                   'entiers\xa0?',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 nombres',
                                                              '3 entiers',
                                                              '3 nombres entiers',
                                                              '3 sur 6']},
                                  'it': {'prompt': 'Quanti dei sei numeri $-3$, 0, $\\frac{5}{2}$, '
                                                   '$-0.5$, 8, $-\\frac{1}{4}$ sono interi?',
                                         'correct_answer': '3',
                                         'accepted_answers': ['3 numeri',
                                                              '3 interi',
                                                              '3 numeri interi',
                                                              '3 su 6']}}},
 'brueche-l2-c1': {'prompt': 'Fülle die Lücke: 3/4 = ?/12. Was ist ?',
                   'correct_answer': '9',
                   'explanation': '3 × 3 = 9 und 4 × 3 = 12, also 3/4 = 9/12.',
                   'subject_id': 'mathematics',
                   'translations': {'en': {'prompt': 'Fill in the gap: 3/4 = ?/12. What is ?',
                                           'correct_answer': '9'},
                                    'fr': {'prompt': 'Complète : 3/4 = ?/12. Que vaut ?',
                                           'correct_answer': '9'},
                                    'it': {'prompt': 'Completa: 3/4 = ?/12. Quanto vale ?',
                                           'correct_answer': '9'}}},
 'kb-m-h250-q4': {'prompt': '$P(X=0)=\\frac{1}{5}$, $P(X=1)=\\frac{4}{5}$. Wie gross ist die Summe '
                            'dieser beiden Wahrscheinlichkeiten?',
                  'correct_answer': '1',
                  'accepted_answers': ['5/5', '100%', '100 %'],
                  'explanation': '$\\frac{1}{5}+\\frac{4}{5}=1$, das kann eine vollständige '
                                 'Verteilung sein.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$P(X=0)=\\frac{1}{5}$, $P(X=1)=\\frac{4}{5}$. '
                                                    'What is the sum of these two probabilities?',
                                          'correct_answer': '1'},
                                   'fr': {'prompt': '$P(X=0)=\\frac{1}{5}$, $P(X=1)=\\frac{4}{5}$. '
                                                    'Quelle est la somme de ces deux '
                                                    'probabilités\xa0?',
                                          'correct_answer': '1'},
                                   'it': {'prompt': '$P(X=0)=\\frac{1}{5}$, $P(X=1)=\\frac{4}{5}$. '
                                                    'Quanto vale la somma di queste due '
                                                    'probabilità?',
                                          'correct_answer': '1'}}},
 'kb-m-170-q3': {'prompt': 'Berechne $\\sqrt{27} : \\sqrt{\\frac{1}{3}}$.',
                 'correct_answer': '9',
                 'explanation': '$\\sqrt{27} : \\sqrt{\\frac{1}{3}} = \\sqrt{27 : '
                                '\\left(\\frac{1}{3}\\right)} = \\sqrt{27 \\times 3} = \\sqrt{81} '
                                '= 9$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $\\sqrt{27} \\div '
                                                   '\\sqrt{\\frac{1}{3}}$.',
                                         'correct_answer': '9'},
                                  'fr': {'prompt': 'Calcule $\\sqrt{27} : \\sqrt{\\frac{1}{3}}$.',
                                         'correct_answer': '9'},
                                  'it': {'prompt': 'Calcola $\\sqrt{27} : \\sqrt{\\frac{1}{3}}$.',
                                         'correct_answer': '9'}}},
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
 'kb-zap-stoa-zap1-d0821-1a-v1': {'prompt': 'Berechne $\\frac{4}{16}$ von 96.',
                                  'correct_answer': '24',
                                  'accepted_answers': ['384/16', '192/8', '96/4', '48/2'],
                                  'explanation': '$96 : 16 = 6$\n$6 \\cdot 4 = 24$',
                                  'subject_id': 'mathematics',
                                  'translations': {'en': {'prompt': 'Calculate $\\frac{4}{16}$ of '
                                                                    '96.',
                                                          'correct_answer': '24'},
                                                   'fr': {'prompt': 'Calcule $\\frac{4}{16}$ de '
                                                                    '96.',
                                                          'correct_answer': '24'},
                                                   'it': {'prompt': 'Calcola $\\frac{4}{16}$ di '
                                                                    '96.',
                                                          'correct_answer': '24'}}},
 'kb-zap-stoa-zap1-d0821-1b-v1': {'prompt': 'Berechne $\\frac{3}{9}$ von 153.',
                                  'correct_answer': '51',
                                  'accepted_answers': ['459/9', '153/3'],
                                  'explanation': '$153 : 9 = 17$\n$17 \\cdot 3 = 51$',
                                  'subject_id': 'mathematics',
                                  'translations': {'en': {'prompt': 'Calculate $\\frac{3}{9}$ of '
                                                                    '153.',
                                                          'correct_answer': '51'},
                                                   'fr': {'prompt': 'Calcule $\\frac{3}{9}$ de '
                                                                    '153.',
                                                          'correct_answer': '51'},
                                                   'it': {'prompt': 'Calcola $\\frac{3}{9}$ di '
                                                                    '153.',
                                                          'correct_answer': '51'}}},
 'kb-m-p179-q3': {'prompt': 'Ein Kanister enthält 30 Liter Öl, $\\frac{2}{5}$ davon werden '
                            'verbraucht. Wie viele Liter werden verbraucht?',
                  'correct_answer': '12',
                  'accepted_answers': ['12 l', '12 Liter', '60/5'],
                  'explanation': '$\\frac{2}{5}$ von 30 Litern: $30 : 5 = 6$, $6 \\cdot 2 = 12$. '
                                 'Es werden 12 Liter verbraucht.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A can holds 30 litres of oil and '
                                                    '$\\frac{2}{5}$ of it is used. How many litres '
                                                    'are used?',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 litres', '12 liters']},
                                   'fr': {'prompt': "Un bidon contient 30 litres d'huile, on en "
                                                    'utilise $\\frac{2}{5}$. Combien de litres '
                                                    'utilise-t-on\xa0?',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 litres']},
                                   'it': {'prompt': 'Una tanica contiene 30 litri di olio e se ne '
                                                    'usano $\\frac{2}{5}$. Quanti litri si usano?',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 litri']}}},
 'brueche-l4-c3': {'prompt': 'Von 24 Schüler:innen kommen 3/4 mit dem Velo. Wie viele '
                             'Schüler:innen kommen mit dem Velo?',
                   'correct_answer': '18',
                   'accepted_answers': ['18 Schüler:innen', '18 Schüler', '18 Kinder'],
                   'explanation': '3/4 × 24 = 18. Du kannst auch rechnen: 24 : 4 × 3 = 6 × 3 = 18.',
                   'subject_id': 'mathematics',
                   'translations': {'en': {'prompt': '3/4 of the 24 students in a class come to '
                                                     'school by bike. How many students come by '
                                                     'bike?',
                                           'correct_answer': '18',
                                           'accepted_answers': ['18 students',
                                                                '18 pupils',
                                                                '18 children']},
                                    'fr': {'prompt': 'Sur 24 élèves, 3/4 viennent à vélo. Combien '
                                                     'd’élèves viennent à vélo ?',
                                           'correct_answer': '18',
                                           'accepted_answers': ['18 élèves', '18 enfants']},
                                    'it': {'prompt': 'Su 24 allievi, 3/4 vengono in bicicletta. '
                                                     'Quanti allievi vengono in bicicletta?',
                                           'correct_answer': '18',
                                           'accepted_answers': ['18 allievi',
                                                                '18 alunni',
                                                                '18 bambini']}}},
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
 'kb-m-p199-q2': {'prompt': 'Ein Kreisdiagramm zeigt die Lieblingsfarben von 40 Kindern. Der '
                            'Sektor «Blau» ist genau ein Viertel des Kreises, also 25 %. Wie viele '
                            'Kinder haben Blau als Lieblingsfarbe?',
                  'correct_answer': '10',
                  'accepted_answers': ['10 Kinder'],
                  'explanation': 'Ein Viertel von 40 ist $40 : 4 = 10$. Also mögen 10 Kinder Blau '
                                 'am liebsten.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A pie chart shows the favourite colours of 40 '
                                                    'children. The "blue" sector is exactly a '
                                                    'quarter of the circle, i.e. 25%. How many '
                                                    'children have blue as their favourite colour?',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 children']},
                                   'fr': {'prompt': 'Un diagramme circulaire montre les couleurs '
                                                    'préférées de 40 enfants. Le secteur « bleu » '
                                                    'occupe exactement un quart du cercle, soit 25 '
                                                    "%. Combien d'enfants ont le bleu comme "
                                                    'couleur préférée\xa0?',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 enfants']},
                                   'it': {'prompt': 'Un diagramma a torta mostra i colori '
                                                    'preferiti di 40 bambini. Il settore «blu» è '
                                                    'esattamente un quarto del cerchio, cioè il '
                                                    '25%. Quanti bambini hanno il blu come colore '
                                                    'preferito?',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 bambini']}}},
 'kb-m-p199-q3': {'prompt': 'Ein Kreisdiagramm zeigt die Lieblingssportarten der 50 Kinder eines '
                            'Schulhauses. Der Sektor «Fussball» ist genau ein Fünftel des Kreises. '
                            'Wie viele Kinder spielen am liebsten Fussball?',
                  'correct_answer': '10',
                  'accepted_answers': ['10 Kinder'],
                  'explanation': 'Ein Fünftel von 50 ist $50 : 5 = 10$. Also spielen 10 Kinder am '
                                 'liebsten Fussball.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A pie chart shows the favourite sports of the '
                                                    '50 children in a school building. The '
                                                    '"football" sector is exactly one fifth of the '
                                                    'circle. How many children like football best?',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 children']},
                                   'fr': {'prompt': 'Un diagramme circulaire montre les sports '
                                                    "préférés des 50 enfants d'une école. Le "
                                                    'secteur « football » occupe exactement un '
                                                    "cinquième du cercle. Combien d'enfants "
                                                    'préfèrent le football ?',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 enfants']},
                                   'it': {'prompt': 'Un diagramma a torta mostra gli sport '
                                                    'preferiti dei 50 bambini di una sede '
                                                    'scolastica. Il settore «calcio» è esattamente '
                                                    'un quinto del cerchio. Quanti bambini '
                                                    'preferiscono il calcio?',
                                          'correct_answer': '10',
                                          'accepted_answers': ['10 bambini']}}},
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
 'kb-m-155-q3': {'prompt': 'Es gilt $x^{2}-y^{2}=24$ und $x+y=6$. Berechne $x-y$.',
                 'correct_answer': '4',
                 'accepted_answers': ['x-y=4'],
                 'explanation': '$x^{2}-y^{2}=(x+y)(x-y)$, also $6(x-y)=24$, $x-y=4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given $x^{2}-y^{2}=24$ and $x+y=6$, find '
                                                   '$x-y$.',
                                         'correct_answer': '4'},
                                  'fr': {'prompt': 'On sait que $x^{2}-y^{2}=24$ et $x+y=6$. '
                                                   'Calcule $x-y$.',
                                         'correct_answer': '4'},
                                  'it': {'prompt': 'Sai che $x^{2}-y^{2}=24$ e $x+y=6$. Calcola '
                                                   '$x-y$.',
                                         'correct_answer': '4'}}},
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
 'kb-p-h136-q3': {'prompt': 'Ein Elektromotor liegt an $U = 24$ V; im Normalbetrieb fliesst $I = '
                            '2$ A, und er gibt eine mechanische Leistung von 40 W ab. Alle '
                            'Verluste entstehen durch die Erwärmung der Spule. Berechne den '
                            'Spulenwiderstand $r$. (in Ω, nur Zahl)',
                  'correct_answer': '2',
                  'accepted_answers': ['2 Ω', '2 Ohm'],
                  'explanation': 'Aufgenommene Leistung $U\\cdot I = 24 \\times 2 = 48$ W, '
                                 'Wärmeleistung der Spule $48 - 40 = 8$ W. Aus $I^{2}r = 8$ W '
                                 'folgt $r = \\frac{8}{2^{2}} = 2$ Ω. Mit $\\frac{U}{I} = 12$ Ω zu '
                                 'rechnen ist falsch: Der Motor dreht sich und ist kein reiner '
                                 'Widerstand.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An electric motor is connected to $U = 24$ V; '
                                                    'in normal operation the current is $I = 2$ A '
                                                    'and the motor delivers a mechanical power of '
                                                    '40 W. All losses are due to heating of the '
                                                    'coil. Find the coil resistance $r$. (in Ω, '
                                                    'number only)',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 Ω', '2 Ohm']},
                                   'fr': {'prompt': 'Un moteur électrique est branché sous $U = '
                                                    '24$ V\xa0; en fonctionnement normal, '
                                                    "l'intensité du courant vaut $I = 2$ A et le "
                                                    'moteur fournit une puissance mécanique de 40 '
                                                    'W. Toutes les pertes viennent de '
                                                    "l'échauffement de la bobine. Calcule la "
                                                    'résistance $r$ de la bobine. (en Ω, nombre '
                                                    'seulement)',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 Ω', '2 Ohm']},
                                   'it': {'prompt': 'Un motore elettrico è collegato a $U = 24$ V; '
                                                    "in funzionamento normale l'intensità di "
                                                    'corrente è $I = 2$ A e il motore eroga una '
                                                    'potenza meccanica di 40 W. Tutte le perdite '
                                                    'sono dovute al riscaldamento della bobina. '
                                                    'Calcola la resistenza $r$ della bobina. (in '
                                                    'Ω, solo il numero)',
                                          'correct_answer': '2',
                                          'accepted_answers': ['2 Ω', '2 Ohm']}}},
 'kb-m-047-q3': {'prompt': 'Lena startet mit 4 km/h. 2 Stunden später startet Marco am selben Ort '
                           'in dieselbe Richtung mit 6 km/h. Wie viele Stunden nach seinem Start '
                           'holt Marco Lena ein? (in Stunden)',
                 'correct_answer': '4',
                 'accepted_answers': ['4 h', '4 Std.', '4 Stunden', 't=4'],
                 'explanation': 'Einholen: Marco holt Lena $t$ Stunden nach seinem Start ein, also '
                                '$6t=4(t+2)$, und damit $t=4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Lena sets off at 4 km/h. 2 hours later Marco '
                                                   'leaves the same place in the same direction at '
                                                   '6 km/h. How many hours after setting off does '
                                                   'Marco catch up with Lena? (in hours)',
                                         'correct_answer': '4',
                                         'accepted_answers': ['4 hours']},
                                  'fr': {'prompt': 'Lena part à 4 km/h. 2 heures plus tard, Marco '
                                                   'part du même endroit dans la même direction à '
                                                   "6 km/h. Combien d'heures après son départ "
                                                   'Marco rattrape-t-il Lena\xa0? (en heures)',
                                         'correct_answer': '4',
                                         'accepted_answers': ['4 heures']},
                                  'it': {'prompt': 'Lena parte a 4 km/h. 2 ore dopo Marco parte '
                                                   'dallo stesso luogo nella stessa direzione a 6 '
                                                   'km/h. Quante ore dopo la sua partenza Marco '
                                                   'raggiunge Lena? (in ore)',
                                         'correct_answer': '4',
                                         'accepted_answers': ['4 ore']}}},
 'zap-stoa-zap1-2014-7-v1': {'prompt': 'Wir betrachten fünfstellige Zahlen, bei denen von links '
                                       'nach rechts jede Ziffer grösser ist als die vorangehende '
                                       '(zum Beispiel 13 579). Wie viele solche Zahlen liegen '
                                       'zwischen 20 000 und 40 000 und haben die Quersumme 27?',
                             'correct_answer': '6',
                             'accepted_answers': ['6 Zahlen', '6 Möglichkeiten'],
                             'explanation': 'Die erste Ziffer ist 2 oder 3; die übrigen vier '
                                            'Ziffern steigen und ergänzen die Quersumme auf 27.\n'
                                            'Mit 2 vorne: 23 589, 23 679, 24 579, 24 678. Mit 3 '
                                            'vorne: 34 569, 34 578.\n'
                                            'Das sind 6 Zahlen.',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'We look at five-digit numbers in '
                                                               'which, from left to right, each '
                                                               'digit is greater than the one '
                                                               'before (for example 13 579). How '
                                                               'many such numbers lie between 20 '
                                                               '000 and 40 000 and have a digit '
                                                               'sum of 27?',
                                                     'correct_answer': '6',
                                                     'accepted_answers': ['6 numbers', '6 ways']},
                                              'fr': {'prompt': 'On considère des nombres à cinq '
                                                               'chiffres dans lesquels, de gauche '
                                                               'à droite, chaque chiffre est plus '
                                                               'grand que le précédent (par '
                                                               'exemple 13 579). Combien de ces '
                                                               'nombres sont compris entre 20 000 '
                                                               'et 40 000 et ont une somme des '
                                                               'chiffres égale à 27\xa0?',
                                                     'correct_answer': '6',
                                                     'accepted_answers': ['6 nombres',
                                                                          '6 possibilités']},
                                              'it': {'prompt': 'Consideriamo numeri di cinque '
                                                               'cifre in cui, da sinistra a '
                                                               'destra, ogni cifra è maggiore '
                                                               'della precedente (per esempio 13 '
                                                               '579). Quanti di questi numeri sono '
                                                               'compresi tra 20 000 e 40 000 e '
                                                               'hanno somma delle cifre 27?',
                                                     'correct_answer': '6',
                                                     'accepted_answers': ['6 numeri',
                                                                          '6 possibilità']}}},
 'kb-m-p225-q4': {'prompt': 'Ein rechter Winkel misst 90°. Wie viele Grad messen 3 rechte Winkel '
                            'zusammen?',
                  'correct_answer': '270',
                  'accepted_answers': ['270°', '270 Grad'],
                  'explanation': '$3 \\times 90^{\\circ} = 270^{\\circ}$. Tipp: $3 \\times 9 = '
                                 '27$, dann eine Null anhängen.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A right angle measures 90°. How many degrees '
                                                    'do 3 right angles measure altogether?',
                                          'correct_answer': '270'},
                                   'fr': {'prompt': 'Un angle droit mesure 90°. Combien de degrés '
                                                    'mesurent 3 angles droits ensemble\xa0?',
                                          'correct_answer': '270'},
                                   'it': {'prompt': 'Un angolo retto misura 90°. Quanti gradi '
                                                    'misurano in tutto 3 angoli retti?',
                                          'correct_answer': '270'}}},
 'kb-m-p196-q1': {'prompt': 'Wie viel sind 25% von 80?',
                  'correct_answer': '20',
                  'explanation': '$80\\times 0.25 = 20$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 25% of 80?', 'correct_answer': '20'},
                                   'fr': {'prompt': 'Combien font 25% de 80\xa0?',
                                          'correct_answer': '20'},
                                   'it': {'prompt': 'Quanto fa il 25% di 80?',
                                          'correct_answer': '20'}}},
 'kb-m-p196-q3': {'prompt': 'Wie viel sind 50% von 60?',
                  'correct_answer': '30',
                  'explanation': 'Die Hälfte von 60 ist 30.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 50% of 60?', 'correct_answer': '30'},
                                   'fr': {'prompt': 'Combien font 50% de 60\xa0?',
                                          'correct_answer': '30'},
                                   'it': {'prompt': 'Quanto fa il 50% di 60?',
                                          'correct_answer': '30'}}},
 'kb-m-p205-q1': {'prompt': 'Wie viel sind 20% von 50?',
                  'correct_answer': '10',
                  'explanation': '$50\\times 20\\% = 50\\times 0.2 = 10$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 20% of 50?', 'correct_answer': '10'},
                                   'fr': {'prompt': 'Combien font 20% de 50\xa0?',
                                          'correct_answer': '10'},
                                   'it': {'prompt': 'Quanto fa il 20% di 50?',
                                          'correct_answer': '10'}}},
 'kb-m-p203-q2': {'prompt': 'Ein Artikel kostet 50 Fr. Es gibt 20% Rabatt. Wie viele Franken '
                            'kostet er jetzt?',
                  'correct_answer': '40',
                  'accepted_answers': ['40 Fr.',
                                       'Fr. 40',
                                       'Fr 40',
                                       '40 Franken',
                                       'CHF 40',
                                       '40 CHF'],
                  'explanation': '20% von 50 Fr. sind 10 Fr. Der neue Preis ist $50 - 10 = 40$ Fr. '
                                 'Oder direkt: Du bezahlst 80% des Preises, $50\\times 0.8 = 40$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'An item costs CHF 50. There is a 20% '
                                                    'discount. How many francs does it cost now?',
                                          'correct_answer': '40',
                                          'accepted_answers': ['40 francs',
                                                               'CHF 40',
                                                               '40 CHF',
                                                               '40 Fr.',
                                                               'Fr. 40']},
                                   'fr': {'prompt': 'Un article coûte 50 francs. Il y a 20% de '
                                                    'rabais. Combien de francs coûte-t-il '
                                                    'maintenant\xa0?',
                                          'correct_answer': '40',
                                          'accepted_answers': ['40 francs',
                                                               'CHF 40',
                                                               '40 CHF',
                                                               '40 fr.',
                                                               'Fr. 40']},
                                   'it': {'prompt': "Un articolo costa 50 franchi. C'è uno sconto "
                                                    'del 20%. Quanti franchi costa adesso?',
                                          'correct_answer': '40',
                                          'accepted_answers': ['40 franchi',
                                                               'CHF 40',
                                                               '40 CHF',
                                                               '40 fr.',
                                                               'Fr. 40']}}},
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
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 m³',
                                                               '12 m3',
                                                               '12 cubic metres',
                                                               '12 cubic meters']},
                                   'fr': {'prompt': "Une famille consomme 15 m³ d'eau par mois. "
                                                    'Combien de m³ consomme-t-elle par mois si '
                                                    'elle en économise 20%\xa0?',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 m³',
                                                               '12 m3',
                                                               '12 mètres cubes']},
                                   'it': {'prompt': "Una famiglia consuma 15 m³ d'acqua al mese. "
                                                    'Quanti m³ consuma al mese se ne risparmia il '
                                                    '20%?',
                                          'correct_answer': '12',
                                          'accepted_answers': ['12 m³',
                                                               '12 m3',
                                                               '12 metri cubi',
                                                               '12 mc']}}},
 'kb-m-p242-q4': {'prompt': 'Eine Schule braucht in einem Monat 400 m³ Wasser, 25% davon zum '
                            'Blumengiessen. Wie viele m³ Wasser braucht sie zum Blumengiessen?',
                  'correct_answer': '100',
                  'accepted_answers': ['100 m³', '100 m3', '100 m^3', '100 Kubikmeter'],
                  'explanation': '25% sind ein Viertel: $400\\,\\text{m}^{3} : 4 = 100$ m³.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A school uses 400 m³ of water in a month, 25% '
                                                    'of it for watering flowers. How many m³ of '
                                                    'water does it use for watering flowers?',
                                          'correct_answer': '100',
                                          'accepted_answers': ['100 m³',
                                                               '100 m3',
                                                               '100 cubic metres',
                                                               '100 cubic meters']},
                                   'fr': {'prompt': "Une école consomme 400 m³ d'eau en un mois, "
                                                    'dont 25% pour arroser les fleurs. Combien de '
                                                    "m³ d'eau utilise-t-elle pour arroser les "
                                                    'fleurs\xa0?',
                                          'correct_answer': '100',
                                          'accepted_answers': ['100 m³',
                                                               '100 m3',
                                                               '100 mètres cubes']},
                                   'it': {'prompt': "Una scuola consuma 400 m³ d'acqua in un mese, "
                                                    'il 25% per annaffiare i fiori. Quanti m³ '
                                                    "d'acqua usa per annaffiare i fiori?",
                                          'correct_answer': '100',
                                          'accepted_answers': ['100 m³',
                                                               '100 m3',
                                                               '100 metri cubi',
                                                               '100 mc']}}},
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
                             'translations': {'en': {'prompt': 'Lia has six adult rabbits. A '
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
                                                     'correct_answer': '14',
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
                                                     'correct_answer': '14',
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
                                                     'correct_answer': '14',
                                                     'accepted_answers': ['14 giorni']}}},
 'zap-stoa-zap1-2013-8-v1': {'prompt': 'Eine Weide bietet 80 Ziegen während 60 Tagen Futter. Nach '
                                       '24 Tagen überschwemmt ein Hochwasser einen Drittel der '
                                       'noch nicht abgeweideten Fläche, dort gibt es danach kein '
                                       'Futter mehr. Deshalb bringt der Bauer einen Viertel der '
                                       'Ziegen in den Stall. Für wie viele Tage haben die Ziegen, '
                                       'die auf der Weide bleiben, noch Futter?',
                             'correct_answer': '32',
                             'accepted_answers': ['32 Tage', '32 d'],
                             'explanation': 'Nach 24 Tagen reicht das Futter noch für 80 Ziegen '
                                            'während $60 - 24 = 36$ Tagen, also für $80 \\cdot 36 '
                                            '= 2880$ Ziegentage.\n'
                                            'Davon bleiben $\\frac{2}{3}$, also $1920$ Ziegentage. '
                                            'Auf der Weide bleiben $80 - 20 = 60$ Ziegen.\n'
                                            '$1920 : 60 = 32$ Tage.',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A pasture provides food for 80 '
                                                               'goats for 60 days. After 24 days, '
                                                               'a flood covers a third of the area '
                                                               'not yet grazed, and there is no '
                                                               'more food there afterwards. So the '
                                                               'farmer brings a quarter of the '
                                                               'goats into the barn. For how many '
                                                               'days do the goats that stay on the '
                                                               'pasture still have food?',
                                                     'correct_answer': '32',
                                                     'accepted_answers': ['32 days', '32 d']},
                                              'fr': {'prompt': 'Un pâturage nourrit 80 chèvres '
                                                               'pendant 60 jours. Après 24 jours, '
                                                               'une crue inonde un tiers de la '
                                                               'surface pas encore broutée\xa0; il '
                                                               "n'y a ensuite plus de nourriture à "
                                                               "cet endroit. C'est pourquoi le "
                                                               'paysan rentre un quart des chèvres '
                                                               "à l'étable. Pendant combien de "
                                                               'jours les chèvres qui restent sur '
                                                               'le pâturage ont-elles encore de la '
                                                               'nourriture\xa0?',
                                                     'correct_answer': '32',
                                                     'accepted_answers': ['32 jours', '32 d']},
                                              'it': {'prompt': 'Un pascolo offre foraggio a 80 '
                                                               'capre per 60 giorni. Dopo 24 '
                                                               "giorni un'alluvione sommerge un "
                                                               'terzo della superficie non ancora '
                                                               "pascolata, dove poi non c'è più "
                                                               'foraggio. Per questo il contadino '
                                                               'porta un quarto delle capre nella '
                                                               'stalla. Per quanti giorni le capre '
                                                               'che restano sul pascolo hanno '
                                                               'ancora foraggio?',
                                                     'correct_answer': '32',
                                                     'accepted_answers': ['32 giorni', '32 d']}}},
 'zap-bru-ganzes-01': {'prompt': 'Ein Velogeschäft senkt im Mai jeden Preis um einen Viertel. Im '
                                 'Juni wird der Maipreis nochmals um einen Drittel gesenkt. Ein '
                                 'Velo kostet im Juni 270 Fr. Wie viel kostete es vor den beiden '
                                 'Preissenkungen?',
                       'correct_answer': '540',
                       'accepted_answers': ['540 Fr.',
                                            '540 Franken',
                                            '540 CHF',
                                            'CHF 540',
                                            'Fr. 540'],
                       'explanation': 'Nach der ersten Senkung bleiben $\\frac{3}{4}$, nach der '
                                      'zweiten $\\frac{2}{3}$ davon: '
                                      '$\\frac{3}{4}\\cdot\\frac{2}{3}=\\frac{1}{2}$ des '
                                      'ursprünglichen Preises.\n'
                                      '$\\frac{1}{2}$ des Preises sind $270$ Fr., also kostete das '
                                      'Velo $2\\cdot 270=540$ Fr.',
                       'subject_id': 'math',
                       'translations': {'en': {'prompt': 'In May a bike shop cuts every price by a '
                                                         'quarter. In June the May price is cut '
                                                         'again by a third. In June a bike costs '
                                                         '270 CHF. How much did it cost before the '
                                                         'two price cuts?',
                                               'correct_answer': '540',
                                               'accepted_answers': ['540 francs']},
                                        'fr': {'prompt': 'En mai, un magasin de vélos baisse '
                                                         "chaque prix d'un quart. En juin, le prix "
                                                         "de mai baisse encore d'un tiers. En "
                                                         'juin, un vélo coûte 270 fr. Combien '
                                                         'coûtait-il avant les deux baisses\xa0?',
                                               'correct_answer': '540',
                                               'accepted_answers': ['540 francs']},
                                        'it': {'prompt': 'A maggio un negozio di biciclette riduce '
                                                         'ogni prezzo di un quarto. A giugno il '
                                                         'prezzo di maggio viene ridotto ancora di '
                                                         'un terzo. A giugno una bicicletta costa '
                                                         '270 fr. Quanto costava prima delle due '
                                                         'riduzioni?',
                                               'correct_answer': '540',
                                               'accepted_answers': ['540 franchi']}}},
 'zap-stoa-zap1-2022-2a-v1': {'prompt': 'Der August hat 31 Tage. Eine Wetterstation im Kanton '
                                        'Luzern zählt Sonnentage und Regentage; ein Tag ist nie '
                                        'beides. Im August 2018 gab es 14 Regentage, keine '
                                        'Tropennacht und eine Durchschnittstemperatur von 16.8 °C; '
                                        'die Zahl der Sonnentage war $\\frac{1}{3}$ der Sonnentage '
                                        'im August 2019. Im August 2019 gab es 18 Sonnentage, 7 '
                                        'Regentage und 3 Tropennächte. Im August 2020 gab es 4 '
                                        'Sonnentage, 19 Regentage, keine Tropennacht und eine '
                                        'Durchschnittstemperatur von 16.9 °C.\n'
                                        '\n'
                                        'Wie viele Sonnentage gab es im August 2018?',
                              'correct_answer': '6',
                              'accepted_answers': ['6 Tage', '6 Sonnentage', '6 d'],
                              'explanation': 'Im August 2019 gab es 18 Sonnentage.\n'
                                             '$\\frac{1}{3}$ von 18 ist $18 : 3 = 6$.',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'August has 31 days. A weather '
                                                                'station in the canton of Lucerne '
                                                                'counts sunny days and rainy days; '
                                                                'a day is never both. In August '
                                                                '2018 there were 14 rainy days, no '
                                                                'tropical night and an average '
                                                                'temperature of 16.8 °C; the '
                                                                'number of sunny days was '
                                                                '$\\frac{1}{3}$ of the sunny days '
                                                                'in August 2019. In August 2019 '
                                                                'there were 18 sunny days, 7 rainy '
                                                                'days and 3 tropical nights. In '
                                                                'August 2020 there were 4 sunny '
                                                                'days, 19 rainy days, no tropical '
                                                                'night and an average temperature '
                                                                'of 16.9 °C.\n'
                                                                '\n'
                                                                'How many sunny days were there in '
                                                                'August 2018?',
                                                      'correct_answer': '6',
                                                      'accepted_answers': ['6 days',
                                                                           '6 sunny days',
                                                                           '6 d']},
                                               'fr': {'prompt': "Le mois d'août compte 31 jours. "
                                                                'Une station météo du canton de '
                                                                'Lucerne compte les jours de '
                                                                'soleil et les jours de pluie\xa0; '
                                                                "un jour n'est jamais les deux. En "
                                                                'août 2018, il y a eu 14 jours de '
                                                                'pluie, aucune nuit tropicale et '
                                                                'une température moyenne de 16.8 '
                                                                '°C\xa0; le nombre de jours de '
                                                                'soleil était $\\frac{1}{3}$ des '
                                                                "jours de soleil d'août 2019. En "
                                                                'août 2019, il y a eu 18 jours de '
                                                                'soleil, 7 jours de pluie et 3 '
                                                                'nuits tropicales. En août 2020, '
                                                                'il y a eu 4 jours de soleil, 19 '
                                                                'jours de pluie, aucune nuit '
                                                                'tropicale et une température '
                                                                'moyenne de 16.9 °C.\n'
                                                                '\n'
                                                                'Combien de jours de soleil y '
                                                                'a-t-il eu en août 2018\xa0?',
                                                      'correct_answer': '6',
                                                      'accepted_answers': ['6 jours',
                                                                           '6 jours de soleil',
                                                                           '6 j']},
                                               'it': {'prompt': 'Agosto ha 31 giorni. Una stazione '
                                                                'meteorologica nel Canton Lucerna '
                                                                'conta i giorni di sole e i giorni '
                                                                'di pioggia; un giorno non è mai '
                                                                "entrambe le cose. Nell'agosto "
                                                                '2018 ci sono stati 14 giorni di '
                                                                'pioggia, nessuna notte tropicale '
                                                                'e una temperatura media di 16.8 '
                                                                '°C; il numero di giorni di sole '
                                                                'era $\\frac{1}{3}$ dei giorni di '
                                                                "sole dell'agosto 2019. "
                                                                "Nell'agosto 2019 ci sono stati 18 "
                                                                'giorni di sole, 7 giorni di '
                                                                'pioggia e 3 notti tropicali. '
                                                                "Nell'agosto 2020 ci sono stati 4 "
                                                                'giorni di sole, 19 giorni di '
                                                                'pioggia, nessuna notte tropicale '
                                                                'e una temperatura media di 16.9 '
                                                                '°C.\n'
                                                                '\n'
                                                                'Quanti giorni di sole ci sono '
                                                                "stati nell'agosto 2018?",
                                                      'correct_answer': '6',
                                                      'accepted_answers': ['6 giorni',
                                                                           '6 giorni di sole',
                                                                           '6 g']}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '4·5850/234=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), 'v=4·5850/234=100 km/s'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '4/234·5850=100'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '230·60/1150=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2=230·60/1150=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '230/1150·60=12'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=7-5=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), '7-5=2'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10*-10=100; 100*-10=-1000'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10·-10=100; 100·-10=-1000'),
    ('kb-m-018-q4', ('de', 'en', 'fr', 'it'), '-2*-2=4; 4*2=8; 8-1=7'),
    ('kb-m-018-q4', ('de', 'en', 'fr', 'it'), '-2·-2=4; 4·2=8; 8-1=7'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10*-10*-10=-1000'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10·-10·-10=-1000'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '3/4=18; 1/4=6; 6·4=24'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '1/4=6; 6·4=24'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 1/6=4; 434+4=438'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 1/6=4; 418+5·4=438'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=13; 7·13=91'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '4/4=24'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '7/4=91'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '18:3=6; 6·4=24'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '3x=9; x=3; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; 3-2=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; y=3-2=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3, y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '3y=3; y=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b/a=5/5=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'm=b/a=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b/a=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), '5/5=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'm=5/5=1'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=1/2; A=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos A=3/6=1/2; A=60°'),
    ('kb-m-278-q4', ('de',), 'arccos(0.5)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos⁻¹(0.5)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(60°)=1/2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²-4=0; x=2; x=-2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=±2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=2; x=-2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x=±2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x=2; x=-2'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=4; 2^4=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), '2^(log_2(16))=2^4=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), '2^4=16'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; 2-3=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), '2+(-3)=-1'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; AB=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; AB=5·3=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; 5k=15'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·(-6)=-12, -12:(-4)=3'),
    ('kb-m-237-q4', ('de',), '2·(-6)=-12 und -12:(-4)=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=-12; y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'y=-12/x; y=3'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-3)²+1; y=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), '(x-3)²+1; 1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y_S=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y_V=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y_min=1'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400 cm=4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400 cm; 4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400 cm=4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400:100=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(1·10^7)^2=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(10^7)^2=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), 'g=4·10^14/(1·10^7)^2=4 m/s²'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/10^14=4'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/60=230/1150; U_2=12'),
    ('kb-m-h246-q4', ('de',), 'P(erreicht)=2/3'),
    ('kb-m-h246-q4', ('fr',), 'P(atteint)=2/3'),
    ('kb-m-h246-q4', ('it',), 'P(raggiunge)=2/3'),
    ('kb-m-h246-q4', ('de', 'en'), 'P(H)=2/3'),
    ('kb-m-h246-q4', ('fr',), 'P(C)=2/3'),
    ('kb-m-h246-q4', ('en',), 'P(reaches)=2/3'),
    ('kb-m-h246-q4', ('de',), 'P(Hütte)=2/3'),
    ('kb-p-h076-q3', ('de',), 'P_mech=1100 W'),
    ('kb-p-h076-q3', ('de',), 'P_mech=1150-50=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_ab=1100 W'),
    ('kb-p-h076-q3', ('en',), 'P_mech=1100 W'),
    ('kb-p-h076-q3', ('en',), 'P_out=1100 W'),
    ('kb-p-h076-q3', ('fr',), 'P_méca=1100 W'),
    ('kb-p-h076-q3', ('fr',), 'P_u=1100 W'),
    ('kb-p-h076-q3', ('it',), 'P_mecc=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P=1100 W'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_max=1 m/s'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v=1 m/s'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_f=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_ges=50 m/s'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_res=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_ges=√(40²+30²)=50 m/s'),
    ('kb-p-h031-q3', ('en',), 'v_f=50'),
    ('kb-p-h031-q3', ('en',), 'v_tot=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v=50'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_A-V_B=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔV=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔU=300 V'),
    ('kb-p-h060-q1', ('en',), 'V_AB=300 V'),
    ('kb-p-h060-q1', ('en',), 'ΔV=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'U_AB=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'U=300 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_s=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_sek=12 V'),
    ('kb-p-h133-q1', ('en',), 'V_s=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2=12 V'),
    ('zap-stoa-zap1-2026-9b-v1', ('de',), 'nach 18 Minuten'),
    ('zap-stoa-zap1-2026-9b-v1', ('de',), 'nach 18 min'),
    ('zap-stoa-zap1-2026-9b-v1', ('en',), 'after 18 minutes'),
    ('zap-stoa-zap1-2026-9b-v1', ('fr',), 'après 18 minutes'),
    ('zap-stoa-zap1-2026-9b-v1', ('it',), 'dopo 18 minuti'),
    ('zap-stoa-zap1-2026-9b-v1', ('de',), '18 Minuten nach dem Start'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de',), '144 blaue Quadrate'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('fr',), '144 carrés bleus'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('fr',), '144 carrés peints en bleu'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('it',), '144 quadrati blu'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('en',), '144 blue squares'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de',), '144 blau bemalte Quadrate'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de',), '8.50 Fr. Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('en',), '8.50 francs change'),
    ('zap-stoa-zap1-d0837-1b-v1', ('it',), '8.50 Fr. di resto'),
    ('zap-stoa-zap1-d0837-1b-v1', ('fr',), '8.50 francs en retour'),
    ('zap-stoa-zap1-d0837-1b-v1', ('fr',), '8.50 Fr. de monnaie'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de',), '8.50 Franken Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de',), '8.50 CHF Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('en',), '8.50 francs in change'),
    ('zap-stoa-zap1-2019-8-v1', ('de',), '8 fünfstellige Zahlen'),
    ('zap-stoa-zap1-2019-8-v1', ('en',), '8 five-digit numbers'),
    ('zap-stoa-zap1-2019-8-v1', ('fr',), '8 nombres à cinq chiffres'),
    ('zap-stoa-zap1-2019-8-v1', ('de',), '8 Zahlen'),
    ('zap-stoa-zap1-2019-8-v1', ('de',), '8 solche Zahlen'),
    ('kb-m-p035-q3', ('de',), '22 Bäume'),
    ('kb-m-p035-q3', ('fr',), '22 arbres'),
    ('kb-m-p035-q3', ('it',), '22 alberi'),
    ('kb-m-p035-q3', ('en',), '22 trees'),
    ('kb-m-118-q5', ('de',), '540° zusammen'),
    ('kb-m-118-q5', ('de',), '540° insgesamt'),
    ('kb-m-118-q5', ('en',), '540° in total'),
    ('kb-m-118-q5', ('en',), '540° together'),
    ('kb-m-118-q5', ('fr',), '540° au total'),
    ('kb-m-118-q5', ('fr',), '540° ensemble'),
    ('kb-m-118-q5', ('de',), '540 Grad zusammen'),
    ('kb-p-h104-q4', ('de',), '2.5 s nach A'),
    ('kb-p-h104-q4', ('de',), '2.5 Sekunden später als A'),
    ('kb-p-h104-q4', ('en',), '2.5 s after A'),
    ('kb-p-h104-q4', ('fr',), '2.5 secondes après A'),
    ('kb-p-h104-q4', ('fr',), '2.5 secondes plus tard'),
    ('kb-p-h104-q4', ('de',), '2.5 s später'),
    ('kb-p-h104-q4', ('en',), '2.5 seconds later'),
    ('kb-p-h104-q4', ('de',), 'nach 2.5 s'),
    ('kb-p-h104-q4', ('en',), 'after 2.5 s'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '100 km/s'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), 'v=100 km/s'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '5850·4/234=100'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '60/1150·230=12 V'),
    ('kb-zap-stoa-zap1-d0821-1a-v1', ('de', 'en', 'fr', 'it'), '4/16=24'),
    ('kb-zap-stoa-zap1-d0821-1a-v1', ('de', 'en', 'fr', 'it'), '1/16=6; 4/16=24'),
    ('kb-zap-stoa-zap1-d0821-1a-v1', ('de', 'en', 'fr', 'it'), '1/4=24'),
    ('kb-m-p179-q3', ('de', 'en', 'fr', 'it'), '2/5=12'),
    ('kb-m-p179-q3', ('de', 'en', 'fr', 'it'), '1/5=6; 2/5=12'),
    ('brueche-l4-c3', ('de', 'en', 'fr', 'it'), '1/4=6; 3/4=18'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '2/3=32'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '1/3=16; 2/3=32'),
    ('kb-m-p199-q2', ('de', 'en', 'fr', 'it'), '1/4=10'),
    ('kb-m-p199-q3', ('de', 'en', 'fr', 'it'), '1/5=10'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), '2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), '2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), '7-5=2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=7-5=2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB - AC = 7 - 5 = 2'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '(-10)*(-10)=100; 100*(-10)=-1000'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '3/4=18; 1/4=6; 4·6=24'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '3/4=18; 1/4=6; 18+6=24'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '1/4=6; 4·6=24'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '1/6=4; 434+4=438'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=13; 13·7=91'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '3x=9; x=9/3=3; y=3-2=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; y=7-2·3=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; 7-6=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '2x+y=7; x-y=2; x=3; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=9:3=3; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'y=1'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'y=2; x=3'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), '2y=4; y=2; x=3'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'y=2; x=5-2=3'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'm=b/a=5/5=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'm=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), '|m|=b/a=1'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=3/6; A=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos A=1/2; ∠A=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=0.5; A=60'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'A=arccos(0.5)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), '∠A=arccos(1/2)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'arccos(3/6)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(60°)=0.5'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=3/6=0.5; 60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=1/2, A=60°'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=-2; x=2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), '(x-2)(x+2)=0; x=2; x=-2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²-4=0; x²=4; x=±2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²-4=0; x_1=2; x_2=-2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=2, x=-2'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), '2^log_2(16)=2^4=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log2(16)=4; 2^4=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), '2^(log_2(16))=16'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; 2+(-3)=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), '(x-2)²+(y+3)²=0; x=2; y=-3; x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'y=-3; x=2; x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2, y=-3, x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; x+y=2-3=-1'),
    ('kb-m-155-q3', ('de', 'en', 'fr', 'it'), 'x=5; y=1; x-y=4'),
    ('kb-m-155-q3', ('de', 'en', 'fr', 'it'), 'x=5; y=1; 5-1=4'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '3k+4k+5k=36; k=3; AB=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; AB=5k=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12x=36; x=3; AB=15'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'k=-12; y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'k=xy=-12; y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=-12; y=-12:(-4)=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·(-6)=-12; -12:(-4)=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'y=-12/x; y=-12/-4=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=-12, y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·(-6)=-12 and -12:(-4)=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·(-6)=-12 et -12:(-4)=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·(-6)=-12 e -12:(-4)=3'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-3)²+1; 1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), '(x-3)²+1; y=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-3)²+1; y_min=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'yS=1'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'y=-(x-2)²+5; y=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'y_S=5'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400cm=4m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400 cm; 400 cm=4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '50·8=400; 400 cm=4 m'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(1·10^7)^2=4 m/s²'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), 'g=4·10^14/(10^7)^2=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14:(1·10^7)^2=4'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/60=230/1150; U_2=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '230/U_2=1150/60; U_2=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/230=60/1150; U_2=12 V'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(erreicht)=4/6'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(H)=1/2+1/6=2/3'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=1.1 kW'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_ab=1150-50=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_nutz=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=1100'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_max=1'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_m=1 m/s'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'vmax=1 m/s'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_max=0.05·20=1 m/s'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_f=50 m/s'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_res=50 m/s'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_end=50 m/s'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v=50 m/s'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_A-V_B=300'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔU=300'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔV=6·10^-4/(2·10^-6)=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'φ_A-φ_B=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_AB=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'U_AB=V_A-V_B=300 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_s=230·60/1150=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'Us=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_sek=12'),
    ('kb-p-h104-q4', ('de',), '2.5 s nach Punkt A'),
    ('kb-p-h104-q4', ('it',), '2.5 secondi dopo A'),
    ('kb-p-h104-q4', ('it',), '2.5 s più tardi di A'),
    ('kb-p-h104-q4', ('it',), 'dopo 2.5 s'),
    ('kb-p-h104-q4', ('fr',), 'après 2.5 s'),
    ('kb-p-h104-q4', ('fr',), '2.5 s après le point A'),
    ('kb-p-h104-q4', ('en',), '2.5 seconds later than A'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('it',), '144 quadrati dipinti di blu'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de',), 'Fr. 8.50 Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('en',), '8.50 CHF change'),
    ('zap-stoa-zap1-d0837-1b-v1', ('fr',), '8.50 francs de monnaie'),
    ('zap-stoa-zap1-d0837-1b-v1', ('it',), '8.50 franchi di resto'),
    ('zap-stoa-zap1-2019-8-v1', ('it',), '8 numeri di cinque cifre'),
    ('zap-stoa-zap1-2019-8-v1', ('en',), '8 five digit numbers'),
    ('zap-stoa-zap1-2019-8-v1', ('de',), '8 solche fünfstellige Zahlen'),
    ('zap-stoa-zap1-2014-7-v1', ('de',), '6 fünfstellige Zahlen'),
    ('kb-m-118-q5', ('de',), '540 ° zusammen'),
    ('kb-m-118-q5', ('it',), '540° in totale'),
    ('kb-m-118-q5', ('it',), '540° insieme'),
    ('kb-m-p225-q4', ('de',), '270° zusammen'),
    ('kb-m-p225-q4', ('de',), '270° insgesamt'),
    ('kb-m-p196-q1', ('de', 'en', 'fr', 'it'), '1/4=20'),
    ('kb-m-p196-q3', ('de', 'en', 'fr', 'it'), '1/2=30'),
    ('kb-m-p205-q1', ('de', 'en', 'fr', 'it'), '1/5=10'),
    ('kb-m-p203-q2', ('de', 'en', 'fr', 'it'), '4/5=40'),
    ('kb-m-p203-q2', ('de', 'en', 'fr', 'it'), '1/5=10; 4/5=40'),
    ('kb-m-p242-q3', ('de', 'en', 'fr', 'it'), '4/5=12'),
    ('kb-m-p242-q4', ('de', 'en', 'fr', 'it'), '1/4=100'),
    ('zap-stoa-zap1-2022-2a-v1', ('de', 'en', 'fr', 'it'), '1/3=6'),
]

WRONG = [
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '5850/234=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), 'v=5850/234=100 km/s'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '4/234=100'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '230/1150=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2=60/1150=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '60/1150=12'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '5850/4=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '234/4=100'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '230/60=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '1150/60=12'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'U=2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AC-AB=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AC=2'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10*-10=-100; -100*-10=-1000'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10·-10=-100; -100·-10=-1000'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10*-10=100; 100*-10=1000'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10·-10=100; 100·-10=1000'),
    ('kb-m-018-q4', ('de', 'en', 'fr', 'it'), '-2*-2=-4; 4*2=8; 8-1=7'),
    ('kb-m-018-q4', ('de', 'en', 'fr', 'it'), '-2·-2=-4; 4·2=8; 8-1=7'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '3/4=18; 1/4=6; 6·4=25'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '3/4=18; 1/4=5; 6·4=24'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 1/6=5; 434+4=438'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=12; 7·13=91'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '3x=9; x=3'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '3x=9; x=2; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=1; y=3'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=4; y=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'a=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b/a=5/4=1'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=1/2; A=30°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'sin(A)=1/2; A=60°'),
    ('kb-m-278-q4', ('de',), 'arcsin(0.5)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=1/3; A=60°'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²-4=0; x=4; x=-4'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=2; x=2; x=-2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=2'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=3; 2^4=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=4'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=3; x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=-2; y=3; x+y=-1'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=4; AB=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; AC=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·(-6)=12, -12:(-4)=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=12; y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'y=12/x; y=3'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-2)²+1; y=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'x_S=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'x=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-3)²+1'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400 cm=40 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=40 cm; 4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(1·10^6)^2=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(1·10^7)=4'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/60=230/1150; U_2=13'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/1150=230/60; U_2=12'),
    ('kb-m-h246-q4', ('de',), 'P(nicht erreicht)=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(W)=2/3'),
    ('kb-m-h246-q4', ('en',), 'P(does not reach)=2/3'),
    ('kb-m-h246-q4', ('fr',), "P(n'atteint pas)=2/3"),
    ('kb-m-h246-q4', ('it',), 'P(non raggiunge)=2/3'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_el=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_V=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_zu=1100 W'),
    ('kb-p-h076-q3', ('en',), 'P_in=1100 W'),
    ('kb-p-h076-q3', ('en',), 'P_loss=1100 W'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_min=1 m/s'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'A=1'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_0=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_x=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_y=50'),
    ('kb-p-h031-q3', ('en',), 'v_i=50'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_B-V_A=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'U_BA=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'W=300 V'),
    ('kb-p-h060-q1', ('en',), 'V_BA=300 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_p=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_1=12 V'),
    ('kb-p-h133-q1', ('en',), 'V_p=12 V'),
    ('kb-p-h133-q1', ('en',), 'V_1=12 V'),
    ('zap-stoa-zap1-2026-9b-v1', ('de',), 'vor 18 Minuten'),
    ('zap-stoa-zap1-2026-9b-v1', ('de',), 'nach 9 Minuten'),
    ('zap-stoa-zap1-2026-9b-v1', ('de',), 'nach 18 Stunden'),
    ('zap-stoa-zap1-2026-9b-v1', ('en',), 'before 18 minutes'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de',), '144 rote Quadrate'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de',), '144 blaue Würfel'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de',), '150 blaue Quadrate'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('en',), '144 red squares'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('fr',), '144 carrés rouges'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('it',), '144 quadrati rossi'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de',), '8.50 Fr. Trinkgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de',), '8.50 Euro Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de',), '9.50 Fr. Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('en',), '8.50 francs tip'),
    ('zap-stoa-zap1-2019-8-v1', ('de',), '8 vierstellige Zahlen'),
    ('zap-stoa-zap1-2019-8-v1', ('de',), '8 Ziffern'),
    ('zap-stoa-zap1-2019-8-v1', ('en',), '8 four-digit numbers'),
    ('kb-m-p035-q3', ('de',), '22 Pfirsichbäume'),
    ('kb-m-p035-q3', ('de',), '22 Birnen'),
    ('kb-m-p035-q3', ('de',), '22 Apfelbäume'),
    ('kb-m-p035-q3', ('en',), '22 peach trees'),
    ('kb-m-p035-q3', ('fr',), '22 pêchers'),
    ('kb-m-p035-q3', ('it',), '22 peschi'),
    ('kb-m-118-q5', ('de',), '540 cm zusammen'),
    ('kb-m-118-q5', ('de',), '360° zusammen'),
    ('kb-p-h104-q4', ('de',), '2.5 s vor A'),
    ('kb-p-h104-q4', ('de',), '2.5 s früher'),
    ('kb-p-h104-q4', ('de',), '2.5 s nach B'),
    ('kb-p-h104-q4', ('en',), '2.5 s before A'),
    ('kb-p-h104-q4', ('en',), '2.5 s earlier'),
    ('kb-p-h104-q4', ('fr',), '2.5 secondes avant A'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '5850/234=100; v=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '1/234=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), 'x=5850/234=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), 'v_2=4/234=100 km/s'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '4/5850=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '5850/238=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '4/238=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '4/5850/234=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '4·5850/238=100'),
    ('kb-p-h172-q4', ('de', 'en', 'fr', 'it'), '234/5850=100 km/s'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '60/1150=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '230/1150=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U=230/1150=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'n_2/n_1=60/1150=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '230·1150/60=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '60/230=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '1/1150=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), '1/60=12'),
    ('kb-m-h135-q3', ('de', 'en', 'fr', 'it'), '1/5=1'),
    ('kb-m-303-q3', ('de', 'en', 'fr', 'it'), '5/3=10'),
    ('kb-m-303-q3', ('de', 'en', 'fr', 'it'), '6/3=10'),
    ('kb-m-303-q3', ('de', 'en', 'fr', 'it'), 'x=6/3=10'),
    ('kb-m-216-q4', ('de', 'en', 'fr', 'it'), '7/2=7'),
    ('kb-m-216-q4', ('de', 'en', 'fr', 'it'), '7/12=7'),
    ('kb-m-216-q4', ('de', 'en', 'fr', 'it'), 'x=7/9=7'),
    ('kb-m-270-q2', ('de', 'en', 'fr', 'it'), '3/2=9'),
    ('kb-m-p167-q1', ('de', 'en', 'fr', 'it'), '1/2=3'),
    ('kb-m-p167-q1', ('de', 'en', 'fr', 'it'), '3/2=3'),
    ('kb-m-h071-q1', ('de', 'en', 'fr', 'it'), '1/2=1'),
    ('kb-m-018-q5', ('de', 'en', 'fr', 'it'), '1/2=5'),
    ('kb-m-018-q5', ('de', 'en', 'fr', 'it'), '2/3=5'),
    ('kb-m-018-q5', ('de', 'en', 'fr', 'it'), '1/6=5'),
    ('kb-m-p179-q1', ('de', 'en', 'fr', 'it'), '1/4=20'),
    ('kb-p-h042-q4', ('de', 'en', 'fr', 'it'), '1/2=4'),
    ('kb-p-h042-q4', ('de', 'en', 'fr', 'it'), '2/8=4'),
    ('kb-m-001-q3', ('de', 'en', 'fr', 'it'), '1/3=3'),
    ('kb-m-003-q3', ('de', 'en', 'fr', 'it'), '3/2=3'),
    ('kb-m-003-q3', ('de', 'en', 'fr', 'it'), '5/2=3'),
    ('brueche-l2-c1', ('de', 'en', 'fr', 'it'), '3/4=9'),
    ('kb-m-h250-q4', ('de', 'en', 'fr', 'it'), '4/5=1'),
    ('kb-m-h250-q4', ('de', 'en', 'fr', 'it'), '1/5=1'),
    ('kb-m-170-q3', ('de', 'en', 'fr', 'it'), '1/3=9'),
    ('kb-m-h039-q2', ('de', 'en', 'fr', 'it'), '1/3=4'),
    ('kb-zap-stoa-zap1-d0821-1a-v1', ('de', 'en', 'fr', 'it'), '1/16=24'),
    ('kb-zap-stoa-zap1-d0821-1b-v1', ('de', 'en', 'fr', 'it'), '1/9=51'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=91'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '7/3=91'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=12; 7/4=91'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '1/3=32'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '2/3=30'),
    ('zap-bru-anteilwert-07', ('de', 'en', 'fr', 'it'), '48/3=32'),
    ('kb-m-p199-q2', ('de', 'en', 'fr', 'it'), '1/5=10'),
    ('kb-m-p199-q2', ('de', 'en', 'fr', 'it'), '1/40=10'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'U=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'u=2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'P=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'p=2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=5-7=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=3'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-BC=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'BD-CD=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=2 m'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB+AC=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'U_ABD=2 cm'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'AB-AC=7-5=3'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10·-10=100'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10*-10=100; 100*-10=-100'),
    ('kb-m-020-q3', ('de', 'en', 'fr', 'it'), '-10*-10=10; 10*-100=-1000'),
    ('kb-m-018-q4', ('de', 'en', 'fr', 'it'), '-2*-2=4; 4*2=8; 8-1=8'),
    ('kb-m-018-q4', ('de', 'en', 'fr', 'it'), '-2*-2=4; 4*2=8'),
    ('kb-m-018-q4', ('de', 'en', 'fr', 'it'), '-2·-2=4; 4·2=6; 6-1=7'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '1/4=6; 12·2=24'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '1/5=6; 6·4=24'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '1/4=6'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '3/4=18; 1/4=6'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '4/3=18; 6·4=24'),
    ('zap-stoa-zap1-2023-3b-v1', ('de', 'en', 'fr', 'it'), '1/4=8; 8·3=24'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 1/6=4; 434+5=438'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '1/6=4; 434+4=439'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '1/6=5; 433+5=438'),
    ('zap-stoa-zap1-2008-3a-v1', ('de', 'en', 'fr', 'it'), '4/6=16; 434+16=450'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=13; 7·13=90'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/7=13; 7·13=91'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=13'),
    ('zap-bru-anteilwert-03', ('de', 'en', 'fr', 'it'), '1/4=13; 52+39=91'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; y=2'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; 3-1=2'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; 1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=2; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '4x=9; x=3; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; 3-2=2'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=1; y=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'y=1; x=3'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; x=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), '3x=9; x=3; 3'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; y=3-1=1'),
    ('kb-m-h172-q2', ('de', 'en', 'fr', 'it'), 'x=3; 5-4=2'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'y=2; x=4'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'x=3; y=2'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'y=3; x=2'),
    ('kb-m-h172-q1', ('de', 'en', 'fr', 'it'), 'y=2'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'a/b=5/5=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b/a=5'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'c/a=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'm=a/b=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b/a=4/4=1'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b/a=5/5=5'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'm=b/a=5/5=2'),
    ('kb-m-h191-q2', ('de', 'en', 'fr', 'it'), 'b-a=1'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(B)=1/2; B=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(B)=1/2; A=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'B=arccos(0.5)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'arccos(0.5)=30°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(30°)=1/2'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'sin(60°)=1/2'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=1/2'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=1/2; 30°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'tan(A)=1/2; A=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'arctan(0.5)=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=1/2; B=60°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos⁻¹(0.5)=30°'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'arccos(60)=0.5'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(60)=1/2; A=30'),
    ('kb-m-278-q4', ('de', 'en', 'fr', 'it'), 'cos(A)=3/6=1/3; A=60°'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=±4'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²-4=0; x=2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=2; x=2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²+4=0; x=±2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x+1=0; x=±2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=1; x=-2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x=-1'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x=2; x=-2; x=-1'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x=x; x=±2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x²=4; x≠2'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=4; 2^4=4'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), '2^(log_2(16))=2^4=8'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), '2^(log_2(16))=2^5=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=4; 4^2=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=8; 2·8=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(8)=3; 2^4=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_4(16)=2; 2^4=16'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=4; 4'),
    ('kb-m-h048-q2', ('de', 'en', 'fr', 'it'), 'log_2(16)=16'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; x-y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; x+y=1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; x·y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=1; y=-2; x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; 2+3=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; -1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), '(x-1)²+(y+3)²=0; x=2; y=-3; x+y=-1'),
    ('kb-m-153-q5', ('de', 'en', 'fr', 'it'), 'x=2; y=-3; x+y=5'),
    ('kb-m-155-q3', ('de', 'en', 'fr', 'it'), 'x=5; y=1; x+y=4'),
    ('kb-m-155-q3', ('de', 'en', 'fr', 'it'), 'x=6; y=2; x-y=4'),
    ('kb-m-155-q3', ('de', 'en', 'fr', 'it'), 'x=5; y=1; x-y=6'),
    ('kb-m-155-q3', ('de', 'en', 'fr', 'it'), 'x=5; y=1'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; BC=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; AB=12'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; AB=9'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=35; k=3; AB=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; AB=5·3=12'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; AB=14'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; 15 m²'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), 'k=k; k=3; AB=15'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), '12k=36; k=3; BA=5·4=15'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=-12; y=-3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=-12'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'k=-12'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'y=-12/x'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'k=12; y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'x/y=-12; y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=-12; x=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·(-6)=-12, -12:(-4)=-3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'y=-12x; y=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '2·6=12, 12:(-4)=3'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), 'xy=-12; x=-4'),
    ('kb-m-237-q4', ('de', 'en', 'fr', 'it'), '-12:(-4)=3, 2·(-6)=-12'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-3)²-1; y=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-3)²+1; y=3'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x+3)²+1; y=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), '(x-3)²+1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=(x-3)²+1; x=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y_0=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'x_V=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y=x²; y=1'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), 'y_S=3'),
    ('kb-m-235-q3', ('de', 'en', 'fr', 'it'), '(x-3)²+1; 3'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'y=(x-2)²+5; y=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'x_S=5'),
    ('kb-m-235-q1', ('de', 'en', 'fr', 'it'), 'y_S=2'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 4'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400 m=4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400 cm=4 km'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·5=40; 400 cm=4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400 mm; 4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400 cm; 40 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 40 cm=4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400 cm=4 cm'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8+50=400; 400 cm=4 m'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400 cm; 400 cm'),
    ('kb-m-291-q2', ('de', 'en', 'fr', 'it'), '8·50=400; 400 kg=4 m'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(1·10^7)^2=40'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(2·10^7)^2=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^13/(1·10^7)^2=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(1·10^7)^2=4 m/s'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), 'R=4·10^14/(1·10^7)^2=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), '4·10^14/(1·10^7)^3=4'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), 'g=4·10^14/(1·10^7)^2=4 N'),
    ('kb-p-h041-q2', ('de', 'en', 'fr', 'it'), 'M=4·10^14/(1·10^7)^2=4'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_1/60=230/1150; U_1=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/60=230/1150'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/60=230/1150; U_1=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/60=230/1150; U_2=12 A'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/60=230/1050; U_2=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'n_2/60=230/1150; n_2=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_2/230=1150/60; U_2=12'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(nicht H)=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(H)=1/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(Weg)=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(erreicht)=1/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(H̄)=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(X)=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(B)=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(1)=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(H)=1/2+1/3=2/3'),
    ('kb-m-h246-q4', ('de', 'en', 'fr', 'it'), 'P(H)=1/2=2/3'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=1100 J'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=1100 V'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_ges=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=1150 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=1150-50=1000 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_R=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_th=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_Cu=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=1100 kW'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'W_mech=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_mech=230·5=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_i=1100 W'),
    ('kb-p-h076-q3', ('de', 'en', 'fr', 'it'), 'P_e=1100 W'),
    ('kb-p-h136-q3', ('de', 'en', 'fr', 'it'), 'P_mech=2'),
    ('kb-p-h136-q3', ('de', 'en', 'fr', 'it'), 'P_ab=2 Ω'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_max=1 m'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_max=1 km/h'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'a_max=1'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_max=2'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'v_max=0.05·40=1'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'x_max=1'),
    ('kb-p-h100-q4', ('de', 'en', 'fr', 'it'), 'E_max=1'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_f=40'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_ges=40+30=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_ges=√(40²+20²)=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_ges=50 km/h'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_h=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_f=70'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'E_ges=50'),
    ('kb-p-h031-q3', ('de', 'en', 'fr', 'it'), 'v_0=50 m/s'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_B-V_A=300'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_A=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_B=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_A+V_B=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔV=300 J'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔV=-300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔU=30 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔE=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔW=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'U_A-V_B=300'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_BA=300 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'V_A-V_B=30 V'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'ΔV=300 mV'),
    ('kb-p-h060-q1', ('de', 'en', 'fr', 'it'), 'Δq=300'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'n_s=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'I_s=12'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_s=12 A'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_s=60/1150=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_s=230 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_prim=12 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'U_s=4408 V'),
    ('kb-p-h133-q1', ('de', 'en', 'fr', 'it'), 'N_s=12 V'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'nach 18 s'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'nach 18 h'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'nach 18'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'seit 18 Minuten'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'nach 12 Minuten'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), '18 Minuten nach A'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), '18 Minuten vor dem Start'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), '18 min früher'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'avant 18 minutes'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'prima di 18 minuti'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), 'nach 18 m'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), '18 min nach dem ersten Treffen'),
    ('zap-stoa-zap1-2026-9b-v1', ('de', 'en', 'fr', 'it'), '18 Minuten später als Ben'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 min nach A'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 m nach A'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 s später als B'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 s after B'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 s dopo B'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 secondes après B'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), 'vor 2.5 s'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), 'nach 2.5 m'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), 'nach 25 s'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '4 s nach A'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 s nach C'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 s prima di A'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), 'nach 2.5 min'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), '2.5 s nach A und B'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), 'A 2.5 s nach B'),
    ('kb-p-h104-q4', ('de', 'en', 'fr', 'it'), 'B nach 4 s'),
    ('kb-m-047-q3', ('de', 'en', 'fr', 'it'), 'nach 2 Stunden'),
    ('kb-m-047-q3', ('de', 'en', 'fr', 'it'), 'nach 4 Minuten'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 grüne Quadrate'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 unbemalte Quadrate'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 blaue Seiten'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 blaue Würfelchen'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 cubes bleus'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 cubetti blu'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 blue cubes'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 nicht blaue Quadrate'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '100 blaue Quadrate'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 carrés verts'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 carrés non peints en bleu'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 quadrati non blu'),
    ('kb-zap-stoa-zap1-2016-8c-v1', ('de', 'en', 'fr', 'it'), '144 blaue Kreise'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '18.50 Fr. Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 Rp. Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 € Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 $ change'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 Fr. Eintritt'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 Fr. pro Person'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.05 Fr. Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 euros de monnaie'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 Fr. de pourboire'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 Fr. di mancia'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '31.50 Fr. Rückgeld'),
    ('zap-stoa-zap1-d0837-1b-v1', ('de', 'en', 'fr', 'it'), '8.50 Fr. kein Rückgeld'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '8 fünfstellige Ziffern'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '8 dreistellige Zahlen'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '8 nombres à quatre chiffres'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '8 numeri di quattro cifre'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '12 fünfstellige Zahlen'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '8 fünf Zahlen'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '8 five-digit digits'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '5 fünfstellige Zahlen'),
    ('zap-stoa-zap1-2019-8-v1', ('de', 'en', 'fr', 'it'), '8 nombres à 4 chiffres'),
    ('zap-stoa-zap1-2014-7-v1', ('de', 'en', 'fr', 'it'), '6 vierstellige Zahlen'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '18 Bäume'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '40 Bäume'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 Obstbäume'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 Pfirsiche'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 Kirschbäume'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 pommiers'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 meli'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 apple trees'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 poires'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 pere'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 pears'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '22 Häuser'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '40 trees'),
    ('kb-m-p035-q3', ('de', 'en', 'fr', 'it'), '18 arbres'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '180° zusammen'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540° pro Ecke'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540 m insgesamt'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540° each'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540° per Ecke'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540° par sommet'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '54° insgesamt'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540° nicht zusammen'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540 rad zusammen'),
    ('kb-m-118-q5', ('de', 'en', 'fr', 'it'), '540° Innenwinkel'),
    ('kb-m-p225-q4', ('de', 'en', 'fr', 'it'), '90° zusammen'),
    ('kb-m-p196-q1', ('de', 'en', 'fr', 'it'), '4/5=20'),
    ('kb-m-p196-q1', ('de', 'en', 'fr', 'it'), '1/5=20'),
    ('kb-m-p196-q1', ('de', 'en', 'fr', 'it'), '3/4=20'),
    ('kb-m-p196-q1', ('de', 'en', 'fr', 'it'), '1/4=80'),
    ('kb-m-p203-q2', ('de', 'en', 'fr', 'it'), '1/5=40'),
    ('kb-m-p203-q2', ('de', 'en', 'fr', 'it'), '3/4=40'),
    ('zap-stoa-zap1-2011-4-v1', ('de', 'en', 'fr', 'it'), '1/3=14'),
    ('zap-stoa-zap1-2013-8-v1', ('de', 'en', 'fr', 'it'), '1/3=32'),
    ('zap-stoa-zap1-2013-8-v1', ('de', 'en', 'fr', 'it'), '2/5=32'),
    ('zap-bru-ganzes-01', ('de', 'en', 'fr', 'it'), '2/3=540'),
    ('zap-stoa-zap1-2022-2a-v1', ('de', 'en', 'fr', 'it'), '2/3=6'),
    ('zap-stoa-zap1-2022-2a-v1', ('de', 'en', 'fr', 'it'), '3/2=6'),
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
        "1/4=6; " * 200 + "6·4=24",
        "1/4=" + "6" * 400 + "; 6·4=24",
        "-10·" * 300 + "-10=-1000",
        "3x=9; " * 200 + "x=3; y=1",
        "x=3; y=" + "1+" * 400 + "0=1",
        "x=3; y=10^" + "9" * 300,
        "9^9^9^9x=9; x=3; y=1",
        "x^9999999=4; x=±2",
        "x²=4; x=±" + "2" * 400,
        "b/a=" + "5/5=" * 200 + "1",
        "cos(A)=" + "1/2=" * 200 + "1/2; A=60°",
        "cos(" + "6" * 400 + "°)=1/2",
        "log_2(16)=" * 200 + "4; 2^4=16",
        "12k=" * 200 + "36; k=3; AB=15",
        "8·50=400; " * 200 + "400 cm=4 m",
        "4·10^14/(1·10^99)^2=4",
        "U_2/60=" * 200 + "230/1150; U_2=12",
        "P(" + "erreicht" * 200 + ")=2/3",
        "P_mech=" + "1150-50=" * 200 + "1100 W",
        "V_A-V_B=" * 200 + "300 V",
        "nach " * 200 + "18 min",
        "144 " + "blaue " * 200 + "Quadrate",
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

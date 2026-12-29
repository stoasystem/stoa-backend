"""Calculations with powers, the names of energies, `12 Liter Öl`, `Quadrant 1`, `146 kWh pro Jahr`
and names that are not the asked one (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-147-q1': {'prompt': 'Berechne $103\\times 97$. (Mit der dritten binomischen Formel geht es '
                           'einfacher.)',
                 'correct_answer': '9991',
                 'explanation': '$103\\times 97=(100+3)(100-3)=100^{2}-3^{2}=10\\,000-9=9991$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $103\\times 97$. (The difference of squares '
                                                   'makes it easier.)'},
                                  'fr': {'prompt': 'Calcule $103\\times 97$. (La différence de deux carrés '
                                                   'simplifie le calcul.)'},
                                  'it': {'prompt': 'Calcola $103\\times 97$. (Con la differenza di quadrati '
                                                   'è più facile.)'}}},
 'kb-m-148-q3': {'prompt': 'Berechne $99^{2}$ mit der zweiten binomischen Formel.',
                 'correct_answer': '9801',
                 'explanation': '$99^{2}=(100-1)^{2}=10\\,000-200+1=9801$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Use the square of a binomial to calculate $99^{2}$.'},
                                  'fr': {'prompt': "Calcule $99^{2}$ avec le carré d'une différence."},
                                  'it': {'prompt': 'Calcola $99^{2}$ con il quadrato di un binomio.'}}},
 'kb-m-151-q5': {'prompt': 'Berechne $(-2)^{11}+(-2)^{10}$.',
                 'correct_answer': '-1024',
                 'explanation': '$(-2)^{10}$ ausklammern: $(-2)^{10}\\times(-2+1)=1024\\times(-1)=-1024$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $(-2)^{11}+(-2)^{10}$.'},
                                  'fr': {'prompt': 'Calcule $(-2)^{11}+(-2)^{10}$.'},
                                  'it': {'prompt': 'Calcola $(-2)^{11}+(-2)^{10}$.'}}},
 'kb-m-196-q1': {'prompt': 'Gegeben ist $y=2x^{2}-1$. Wie gross ist $y$ für $x=-3$?',
                 'correct_answer': '17',
                 'accepted_answers': ['y=17'],
                 'explanation': '$x=-3$ einsetzen: $2\\times(-3)^{2}-1=2\\times 9-1=17$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given $y=2x^{2}-1$, what is $y$ when $x=-3$?'},
                                  'fr': {'prompt': 'On donne $y=2x^{2}-1$. Que vaut $y$ pour $x=-3$\xa0?'},
                                  'it': {'prompt': 'Data $y=2x^{2}-1$, quanto vale $y$ per $x=-3$?'}}},
 'kb-m-029-q1': {'prompt': 'Berechne $3a^{2}-a$ für $a=-2$.',
                 'correct_answer': '14',
                 'explanation': 'Negative Zahlen in Klammern einsetzen: $3\\times(-2)^{2}-(-2)=3\\times '
                                '4+2=14$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $3a^{2}-a$ for $a=-2$.'},
                                  'fr': {'prompt': 'Calcule $3a^{2}-a$ pour $a=-2$.'},
                                  'it': {'prompt': 'Calcola $3a^{2}-a$ per $a=-2$.'}}},
 'kb-m-022-q3': {'prompt': 'Schreibe $5.2\\times 10^{4}$ als gewöhnliche Zahl.',
                 'correct_answer': '52000',
                 'explanation': '$5.2\\times 10^{4}=5.2\\times 10\\,000=52\\,000$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write $5.2\\times 10^{4}$ as an ordinary number.'},
                                  'fr': {'prompt': 'Écris $5.2\\times 10^{4}$ sous forme de nombre '
                                                   'ordinaire.'},
                                  'it': {'prompt': 'Scrivi $5.2\\times 10^{4}$ come numero ordinario.'}}},
 'kb-m-143-q2': {'prompt': 'Berechne $(2^{2})^{3}$.',
                 'correct_answer': '64',
                 'explanation': '$(2^{2})^{3}=2^{2\\times 3}=2^{6}=64$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $(2^{2})^{3}$.'},
                                  'fr': {'prompt': 'Calcule $(2^{2})^{3}$.'},
                                  'it': {'prompt': 'Calcola $(2^{2})^{3}$.'}}},
 'kb-m-163-q2': {'prompt': 'Berechne $2^{7}{:}2^{4}$.',
                 'correct_answer': '8',
                 'explanation': '$2^{7}:2^{4}=2^{7-4}=2^{3}=8$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $2^{7}\\div 2^{4}$.'},
                                  'fr': {'prompt': 'Calcule $2^{7}{:}2^{4}$.'},
                                  'it': {'prompt': 'Calcola $2^{7}{:}2^{4}$.'}}},
 'kb-m-024-q1': {'prompt': 'Rechne die Binärzahl 101 in eine Zahl im Zehnersystem um.',
                 'correct_answer': '5',
                 'explanation': '101 (binär) $= 1\\times 2^{2} + 0\\times 2 + 1 = 4 + 0 + 1 = 5$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Convert the binary number 101 to a number in base 10.'},
                                  'fr': {'prompt': 'Convertis le nombre binaire 101 en nombre en base 10.'},
                                  'it': {'prompt': 'Converti il numero binario 101 in un numero in base '
                                                   '10.'}}},
 'kb-m-024-q3': {'prompt': 'Rechne die Binärzahl 1101 in eine Zahl im Zehnersystem um.',
                 'correct_answer': '13',
                 'explanation': '1101 (binär) $= 1\\times 2^{3} + 1\\times 2^{2} + 0\\times 2 + 1 = 8 + 4 + '
                                '0 + 1 = 13$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Convert the binary number 1101 to a number in base 10.'},
                                  'fr': {'prompt': 'Convertis le nombre binaire 1101 en nombre en base 10.'},
                                  'it': {'prompt': 'Converti il numero binario 1101 in un numero in base '
                                                   '10.'}}},
 'kb-m-218-q3': {'prompt': 'In Klasse $A$ haben 5 zufällig gewählte Schülerinnen und Schüler im Fitnesstest '
                           '80, 82, 78, 84, 76 Punkte, der Mittelwert ist 80. Bestimme die Varianz dieser 5 '
                           'Werte (Summe der quadrierten Abweichungen geteilt durch 5).',
                 'correct_answer': '8',
                 'explanation': 'Varianz$=[0+2^{2}+(-2)^{2}+4^{2}+(-4)^{2}]:5=(0+4+4+16+16):5=8$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In class $A$, 5 randomly chosen students score 80, 82, '
                                                   '78, 84, 76 points in a fitness test; the mean is 80. '
                                                   'Find the variance of these 5 values (sum of the squared '
                                                   'deviations divided by 5).'},
                                  'fr': {'prompt': 'Dans la classe $A$, 5 élèves choisis au hasard '
                                                   'obtiennent 80, 82, 78, 84, 76 points à un test de '
                                                   'condition physique\xa0; la moyenne vaut 80. Détermine la '
                                                   'variance de ces 5 valeurs (somme des carrés des écarts '
                                                   'divisée par 5).'},
                                  'it': {'prompt': 'Nella classe $A$, 5 allievi scelti a caso ottengono 80, '
                                                   '82, 78, 84, 76 punti in un test di forma fisica; la '
                                                   'media è 80. Determina la varianza di questi 5 valori '
                                                   '(somma degli scarti al quadrato divisa per 5).'}}},
 'kb-m-p192-q3': {'prompt': 'Ein Kreis hat den Radius 5 cm. Wie gross ist seine Fläche ungefähr? Rechne mit '
                            '$\\pi \\approx 3.14$. (Antwort in cm²)',
                  'correct_answer': '78.5',
                  'accepted_answers': ['78.5 cm²', '78.5 cm^2', 'A=78.5', 'A=78.5 cm²'],
                  'explanation': '$A = r\\cdot r\\cdot\\pi \\approx 5 \\times 5 \\times 3.14 = 25 \\times '
                                 '3.14$. Trick: $100 \\times 3.14 = 314$, ein Viertel davon ist 78.5. Die '
                                 'Fläche ist etwa 78.5 cm².',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A circle has a radius of 5 cm. About how large is its '
                                                    'area? Use $\\pi \\approx 3.14$. (Answer in cm²)'},
                                   'fr': {'prompt': 'Un cercle a un rayon de 5 cm. Quelle est son aire '
                                                    'approximative\xa0? Prends $\\pi \\approx 3.14$. '
                                                    '(Réponds en cm²)'},
                                   'it': {'prompt': 'Un cerchio ha il raggio di 5 cm. Quanto è grande circa '
                                                    'la sua area? Usa $\\pi \\approx 3.14$. (Rispondi in '
                                                    'cm²)'}}},
 'kb-m-h211-q2': {'prompt': '$a_{n}=3\\times 2^{n-1}$. Wie gross ist $a_{5}$?',
                  'correct_answer': '48',
                  'accepted_answers': ['a_5=48'],
                  'explanation': '$a_{5} = 3\\times 2^{4} = 3\\times 16 = 48$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$a_{n}=3\\times 2^{n-1}$. What is $a_{5}$?'},
                                   'fr': {'prompt': '$a_{n}=3\\times 2^{n-1}$. Que vaut $a_{5}$\xa0?'},
                                   'it': {'prompt': '$a_{n}=3\\times 2^{n-1}$. Quanto vale $a_{5}$?'}}},
 'kb-m-083-q1': {'prompt': 'In welchem Quadranten liegt der Punkt $(-3, -1)$? (Gib 1, 2, 3 oder 4 ein.)',
                 'correct_answer': '3',
                 'explanation': 'Ein Punkt, dessen $x$- und $y$-Koordinate beide negativ sind, liegt im '
                                'dritten Quadranten.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In which quadrant does the point $(-3, -1)$ lie? (Enter '
                                                   '1, 2, 3 or 4.)'},
                                  'fr': {'prompt': 'Dans quel quadrant se trouve le point $(-3 ; -1)$\xa0? '
                                                   '(Entre 1, 2, 3 ou 4.)'},
                                  'it': {'prompt': 'In quale quadrante si trova il punto $(-3; -1)$? (Scrivi '
                                                   '1, 2, 3 o 4.)'}}},
 'kb-m-083-q4': {'prompt': 'Der Punkt $P(a, b)$ liegt im vierten Quadranten. In welchem Quadranten liegt '
                           '$Q(-b, a)$? (Gib 1, 2, 3 oder 4 ein.)',
                 'correct_answer': '1',
                 'explanation': '$P$ liegt im vierten Quadranten, also $a>0$ und $b<0$. Dann ist $-b>0$ und '
                                '$a>0$: Beide Koordinaten von $Q$ sind positiv, $Q$ liegt im ersten '
                                'Quadranten.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The point $P$(a, $b$) lies in the fourth quadrant. In '
                                                   'which quadrant does $Q$($-b$, a) lie? (Enter 1, 2, 3 or '
                                                   '4.)'},
                                  'fr': {'prompt': 'Le point $P$(a\xa0; $b$) se trouve dans le quatrième '
                                                   'quadrant. Dans quel quadrant se trouve $Q$($-b$\xa0; '
                                                   'a)\xa0? (Entre 1, 2, 3 ou 4.)'},
                                  'it': {'prompt': 'Il punto $P(a; b)$ si trova nel quarto quadrante. In '
                                                   'quale quadrante si trova $Q(-b; a)$? (Scrivi 1, 2, 3 o '
                                                   '4.)'}}},
 'kb-m-p179-q3': {'prompt': 'Ein Kanister enthält 30 Liter Öl, $\\frac{2}{5}$ davon werden verbraucht. Wie '
                            'viele Liter werden verbraucht?',
                  'correct_answer': '12',
                  'accepted_answers': ['12 l', '12 Liter', '60/5'],
                  'explanation': '$\\frac{2}{5}$ von 30 Litern: $30 : 5 = 6$, $6 \\cdot 2 = 12$. Es werden '
                                 '12 Liter verbraucht.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A can holds 30 litres of oil and $\\frac{2}{5}$ of it '
                                                    'is used. How many litres are used?'},
                                   'fr': {'prompt': "Un bidon contient 30 litres d'huile, on en utilise "
                                                    '$\\frac{2}{5}$. Combien de litres utilise-t-on\xa0?'},
                                   'it': {'prompt': 'Una tanica contiene 30 litri di olio e se ne usano '
                                                    '$\\frac{2}{5}$. Quanti litri si usano?'}}},
 'zap-stoa-zap1-d0835-1b-v1': {'prompt': 'Ein Lieferwagen verbraucht auf 100 km 6.8 l Diesel. Wie viele '
                                         'Liter braucht er für 150 km?',
                               'correct_answer': '10.2',
                               'accepted_answers': ['10.2 l', '10.2 Liter'],
                               'explanation': '50 km: $6.8 : 2 = 3.4$ l.\n150 km: $3 \\cdot 3.4 = 10.2$ l.',
                               'subject_id': 'math',
                               'translations': {'de': {'prompt': 'Ein Lieferwagen verbraucht auf 100 km 6.8 '
                                                                 'l Diesel. Wie viele Liter braucht er für '
                                                                 '150 km?'},
                                                'en': {'prompt': 'A delivery van uses 6.8 l of diesel per '
                                                                 '100 km. How many litres does it need for '
                                                                 '150 km?'},
                                                'fr': {'prompt': 'Une camionnette consomme 6.8 l de diesel '
                                                                 'aux 100 km. Combien de litres lui faut-il '
                                                                 'pour 150 km\xa0?'},
                                                'it': {'prompt': 'Un furgone consuma 6.8 l di diesel ogni '
                                                                 '100 km. Quanti litri gli servono per 150 '
                                                                 'km?'}}},
 'kb-m-p242-q2': {'prompt': 'Ein Eimer enthält 18 Liter Wasser, $\\frac{1}{3}$ davon wird gebraucht. Wie '
                            'viele Liter sind das?',
                  'correct_answer': '6',
                  'accepted_answers': ['6 Liter', '6 l', '18/3'],
                  'explanation': '$\\frac{1}{3}$ von 18 Litern: $18 : 3 = 6$ Liter.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A bucket holds 18 litres of water, and $\\frac{1}{3}$ '
                                                    'of it is used. How many litres is that?'},
                                   'fr': {'prompt': "Un seau contient 18 litres d'eau, dont $\\frac{1}{3}$ "
                                                    'est utilisé. Combien de litres cela fait-il\xa0?'},
                                   'it': {'prompt': "Un secchio contiene 18 litri d'acqua e se ne usa "
                                                    '$\\frac{1}{3}$. Quanti litri sono?'}}},
 'zap-stoa-zap1-2007-3-v1': {'prompt': '100 g frische Pilze enthalten 90 g Wasser. Beim Trocknen verlieren '
                                       'die Pilze $\\frac{7}{9}$ ihres Wassers. Wie viele Kilogramm frische '
                                       'Pilze braucht man für 2.4 kg getrocknete Pilze?',
                             'correct_answer': '8',
                             'accepted_answers': ['8 kg'],
                             'explanation': 'Von 90 g Wasser verdunsten $90 : 9 \\cdot 7 = 70$ g.\n'
                                            'Aus 100 g frischen Pilzen werden $100 - 70 = 30$ g '
                                            'getrocknete.\n'
                                            '$2400 : 30 = 80$, also braucht man $80 \\cdot 100$ g $= 8$ kg.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': '100 g frische Pilze enthalten 90 g Wasser. '
                                                               'Beim Trocknen verlieren die Pilze '
                                                               '$\\frac{7}{9}$ ihres Wassers. Wie viele '
                                                               'Kilogramm frische Pilze braucht man für 2.4 '
                                                               'kg getrocknete Pilze?'},
                                              'en': {'prompt': '100 g of fresh mushrooms contain 90 g of '
                                                               'water. When they are dried, the mushrooms '
                                                               'lose $\\frac{7}{9}$ of their water. How many '
                                                               'kilograms of fresh mushrooms do you need for '
                                                               '2.4 kg of dried mushrooms?'},
                                              'fr': {'prompt': '100 g de champignons frais contiennent 90 g '
                                                               "d'eau. En séchant, les champignons perdent "
                                                               '$\\frac{7}{9}$ de leur eau. Combien de '
                                                               'kilogrammes de champignons frais faut-il '
                                                               'pour obtenir 2.4 kg de champignons séchés\xa0'
                                                               '?'},
                                              'it': {'prompt': '100 g di funghi freschi contengono 90 g '
                                                               "d'acqua. Essiccandosi, i funghi perdono "
                                                               '$\\frac{7}{9}$ della loro acqua. Quanti '
                                                               'chilogrammi di funghi freschi servono per '
                                                               '2.4 kg di funghi secchi?'}}},
 'kb-m-037-q4': {'prompt': 'Vereinfache zuerst und berechne dann $2(x^{2}y+xy^{2})-(2x^{2}y-xy^{2})$ für '
                           '$x=\\frac{1}{2}$ und $y=-2$.',
                 'correct_answer': '6',
                 'explanation': 'Vereinfachen: $2x^{2}y+2xy^{2}-2x^{2}y+xy^{2}=3xy^{2}$. Einsetzen: '
                                '$3\\times\\left(\\frac{1}{2}\\right)\\times(-2)^{2}=3\\times\\left(\\frac{1}{2}\\right)\\times '
                                '4=6$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'First simplify, then evaluate '
                                                   '$2(x^{2}y+xy^{2})-(2x^{2}y-xy^{2})$ for $x=\\frac{1}{2}$ '
                                                   'and $y=-2$.'},
                                  'fr': {'prompt': "Simplifie d'abord, puis calcule "
                                                   '$2(x^{2}y+xy^{2})-(2x^{2}y-xy^{2})$ pour '
                                                   '$x=\\frac{1}{2}$ et $y=-2$.'},
                                  'it': {'prompt': 'Prima semplifica, poi calcola '
                                                   '$2(x^{2}y+xy^{2})-(2x^{2}y-xy^{2})$ per $x=\\frac{1}{2}$ '
                                                   'e $y=-2$.'}}},
 'kb-m-037-q2': {'prompt': 'Vereinfache zuerst und berechne dann $(x+3)+(2x-1)$ für $x=-1$.',
                 'correct_answer': '-1',
                 'explanation': 'Vereinfacht ergibt sich $3x+2$; mit $x=-1$: $3\\times(-1)+2=-1$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'First simplify, then evaluate $(x+3)+(2x-1)$ for '
                                                   '$x=-1$.'},
                                  'fr': {'prompt': "Simplifie d'abord, puis calcule $(x+3)+(2x-1)$ pour "
                                                   '$x=-1$.'},
                                  'it': {'prompt': 'Prima semplifica, poi calcola $(x+3)+(2x-1)$ per '
                                                   '$x=-1$.'}}},
 'kb-m-037-q3': {'prompt': 'Vereinfache zuerst und berechne dann $3(x^{2}-2x)-2(x^{2}-3x)$ für $x=-3$.',
                 'correct_answer': '9',
                 'explanation': 'Vereinfachen: $3x^{2}-6x-2x^{2}+6x=x^{2}$; mit $x=-3$: $(-3)^{2}=9$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'First simplify, then evaluate $3(x^{2}-2x)-2(x^{2}-3x)$ '
                                                   'for $x=-3$.'},
                                  'fr': {'prompt': "Simplifie d'abord, puis calcule "
                                                   '$3(x^{2}-2x)-2(x^{2}-3x)$ pour $x=-3$.'},
                                  'it': {'prompt': 'Prima semplifica, poi calcola $3(x^{2}-2x)-2(x^{2}-3x)$ '
                                                   'per $x=-3$.'}}},
 'kb-m-149-q2': {'prompt': 'Vereinfache $(x+2)(x-2)+4$ und berechne den Wert für $x=3$.',
                 'correct_answer': '9',
                 'explanation': '$(x+2)(x-2)+4=x^{2}-4+4=x^{2}$, für $x=3$ ergibt das 9.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Simplify $(x+2)(x-2)+4$ and find its value for $x=3$.'},
                                  'fr': {'prompt': 'Simplifie $(x+2)(x-2)+4$ et calcule sa valeur pour '
                                                   '$x=3$.'},
                                  'it': {'prompt': 'Semplifica $(x+2)(x-2)+4$ e calcolane il valore per '
                                                   '$x=3$.'}}},
 'kb-m-066-q5': {'prompt': 'Zwei Geraden werden von einer dritten Geraden geschnitten. Wie viele Paare von '
                           'Stufenwinkeln, inneren Wechselwinkeln und inneren Nachbarwinkeln (jeweils '
                           'zwischen den beiden Geraden) gibt es zusammen?',
                 'correct_answer': '8',
                 'accepted_answers': ['8 Paare'],
                 'explanation': '4 Paare Stufenwinkel, 2 Paare innere Wechselwinkel und 2 Paare innere '
                                'Nachbarwinkel (zwischen den beiden Geraden), zusammen $4+2+2=8$ Paare.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Two lines are cut by a third line. How many pairs of '
                                                   'corresponding, alternate and co-interior angles are '
                                                   'there altogether?'},
                                  'fr': {'prompt': 'Deux droites sont coupées par une troisième droite. '
                                                   "Combien y a-t-il en tout de paires d'angles "
                                                   'correspondants, alternes-internes et intérieurs du même '
                                                   'côté\xa0?'},
                                  'it': {'prompt': 'Due rette sono tagliate da una terza retta. Quante '
                                                   'coppie di angoli corrispondenti, alterni interni e '
                                                   'coniugati interni ci sono in tutto?'}}},
 'kb-m-066-q3': {'prompt': 'Zwei Geraden werden von einer dritten Geraden geschnitten. Wie viele Paare von '
                           'Stufenwinkeln gibt es?',
                 'correct_answer': '4',
                 'accepted_answers': ['4 Paare'],
                 'explanation': 'Jeder der acht Winkel hat am anderen Schnittpunkt genau einen Stufenwinkel, '
                                'also $8:2=4$ Paare.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Two lines are cut by a third line. How many pairs of '
                                                   'corresponding angles are there?'},
                                  'fr': {'prompt': 'Deux droites sont coupées par une troisième droite. '
                                                   "Combien y a-t-il de paires d'angles correspondants\xa0?"},
                                  'it': {'prompt': 'Due rette sono tagliate da una terza retta. Quante '
                                                   'coppie di angoli corrispondenti ci sono?'}}},
 'kb-p-h082-q3': {'prompt': 'Eine 100-W-Glühlampe wird durch eine gleich helle 20-W-LED-Lampe ersetzt. Sie '
                            'brennt 5 h pro Tag, ein Jahr hat 365 Tage. Wie viele kWh Strom spart man in '
                            'einem Jahr? (nur den Zahlenwert)',
                  'correct_answer': '146',
                  'accepted_answers': ['146 kWh', '146 kW·h'],
                  'explanation': 'Eingesparte Leistung $(100 - 20)\\,\\text{W} = 0.08$ kW, eingesparte '
                                 'Energie $0.08 \\times 5 \\times 365 = 146$ kWh.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A 100 W incandescent bulb is replaced by a 20 W LED '
                                                    'bulb of the same brightness. It is on 5 h a day, and a '
                                                    'year has 365 days. How many kWh of electricity are '
                                                    'saved in a year? (number only)'},
                                   'fr': {'prompt': 'On remplace une ampoule à incandescence de 100 W par '
                                                    'une lampe LED de 20 W aussi lumineuse. Elle est allumée '
                                                    '5 h par jour, une année compte 365 jours. Combien de '
                                                    "kWh d'électricité économise-t-on en un an\xa0? (valeur "
                                                    'numérique seulement)'},
                                   'it': {'prompt': 'Una lampadina a incandescenza da 100 W viene sostituita '
                                                    'da una lampada LED da 20 W altrettanto luminosa. Resta '
                                                    'accesa 5 h al giorno, un anno ha 365 giorni. Quanti kWh '
                                                    'di elettricità si risparmiano in un anno? (solo il '
                                                    'valore numerico)'}}},
 'kb-p-076-q1': {'prompt': 'Ein Fernseher mit 100 W ist jeden Tag 5 h in Betrieb. Wie viele kWh verbraucht '
                           'er in einem Monat (30 Tage)? (nur Zahl)',
                 'correct_answer': '15',
                 'accepted_answers': ['15 kWh', '15 kW·h'],
                 'explanation': '$W = Pt = 0.1\\,\\text{kW} \\times 5\\,\\text{h} \\times 30 = 15$ kWh.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A 100 W television is on for 5 h every day. How many kWh '
                                                   'does it use in a month (30 days)? (number only)'},
                                  'fr': {'prompt': 'Un téléviseur de 100 W fonctionne 5 h par jour. Combien '
                                                   'de kWh consomme-t-il en un mois (30 jours)\xa0? (nombre '
                                                   'seulement)'},
                                  'it': {'prompt': 'Un televisore da 100 W è acceso 5 h al giorno. Quanti '
                                                   'kWh consuma in un mese (30 giorni)? (solo il numero)'}}},
 'kb-p-h075-q3': {'prompt': 'Ein Klimagerät mit 1.5 kW Leistung läuft täglich 8 h. Für 30 Tage und einen '
                            'Strompreis von 0.5 Fr. pro kWh: Wie viele Franken kostet der Strom in einem '
                            'Monat? (nur Zahl)',
                  'correct_answer': '180',
                  'accepted_answers': ['180 Fr.',
                                       'Fr. 180',
                                       'Fr 180',
                                       '180 CHF',
                                       'CHF 180',
                                       '180 Franken',
                                       '180 francs',
                                       '180 franchi'],
                  'explanation': 'Energieverbrauch $W = Pt = 1.5\\,\\text{kW} \\times 8\\,\\text{h} \\times '
                                 '30 = 360$ kWh, Stromkosten $360 \\times 0.5 = 180$ Fr.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An air conditioner with a power of 1.5 kW runs 8 h a '
                                                    'day. For 30 days at an electricity price of 0.5 francs '
                                                    'per kWh, how many francs does the electricity cost for '
                                                    'one month? (number only)'},
                                   'fr': {'prompt': 'Un climatiseur de 1.5 kW fonctionne 8 h par jour. Pour '
                                                    "30 jours et un prix de l'électricité de 0.5 Fr. par "
                                                    "kWh, combien de francs coûte l'électricité pour un "
                                                    'mois\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un condizionatore da 1.5 kW funziona 8 h al giorno. Per '
                                                    "30 giorni e un prezzo dell'elettricità di 0.5 fr. per "
                                                    "kWh, quanti franchi costa l'elettricità in un mese? "
                                                    '(solo il numero)'}}},
 'kb-m-h058-q2': {'prompt': '90° sind wie viel mal $\\pi$ rad? Gib nur den Faktor vor $\\pi$ an.',
                  'correct_answer': '1/2',
                  'accepted_answers': ['0.5',
                                       '90/180',
                                       '45/90',
                                       '30/60',
                                       '18/36',
                                       '15/30',
                                       '10/20',
                                       '9/18',
                                       '6/12',
                                       '5/10',
                                       '3/6',
                                       '2/4'],
                  'explanation': '$\\frac{90}{180}=\\frac{1}{2}$, also $\\frac{\\pi}{2}$ rad.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '90° is how many times $\\pi$ radians? Write only the '
                                                    'coefficient of $\\pi$.'},
                                   'fr': {'prompt': '90° valent combien de fois $\\pi$ radians\xa0? Écris '
                                                    'seulement le coefficient de $\\pi$.'},
                                   'it': {'prompt': '90° sono quante volte $\\pi$ radianti? Scrivi solo il '
                                                    'coefficiente di $\\pi$.'}}},
 'kb-p-h048-q3': {'prompt': 'Eine Feder wird langsam gedehnt; die Zugkraft wächst dabei gleichmässig mit der '
                            'Dehnung von 0 auf 20 N, bis die Feder um 0.1 m gedehnt ist. Um wie viel J nimmt '
                            'die Spannenergie der Feder bei diesem Vorgang zu? (Nur den Zahlenwert angeben.)',
                  'correct_answer': '1',
                  'accepted_answers': ['1 J'],
                  'explanation': 'Die Zugkraft ist veränderlich; die Fläche unter dem F-x-Graphen ist die '
                                 'Arbeit: $W = \\tfrac{1}{2} \\times 20 \\times 0.1 = 1$ J. Bei langsamem '
                                 'Dehnen ist die gegen die Federkraft verrichtete Arbeit gleich der Zunahme '
                                 'der Spannenergie. Wer $20 \\times 0.1 = 2$ J rechnet, behandelt die '
                                 'veränderliche Kraft wie eine konstante.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A spring is stretched slowly; the pulling force grows '
                                                    'evenly with the extension from 0 to 20 N, at which '
                                                    'point the spring is stretched by 0.1 m. By how many J '
                                                    'does the elastic potential energy of the spring '
                                                    'increase during this process? (Enter the number only.)'},
                                   'fr': {'prompt': 'On étire lentement un ressort\xa0; la force de traction '
                                                    "augmente régulièrement avec l'allongement, de 0 à 20 N, "
                                                    'et le ressort est alors allongé de 0.1 m. De combien de '
                                                    "J l'énergie potentielle élastique du ressort "
                                                    'augmente-t-elle pendant ce processus\xa0? (Indique '
                                                    'seulement la valeur numérique.)'},
                                   'it': {'prompt': 'Una molla viene allungata lentamente; la forza di '
                                                    "trazione cresce uniformemente con l'allungamento da 0 a "
                                                    '20 N, quando la molla è allungata di 0.1 m. Di quanti J '
                                                    "aumenta l'energia potenziale elastica della molla "
                                                    'durante questo processo? (Indica solo il valore '
                                                    'numerico.)'}}},
 'kb-p-h165-q1': {'prompt': 'Ein Metall hat die Austrittsarbeit 2.3 eV und wird mit Licht der '
                            'Photonenenergie 4.1 eV beleuchtet. Wie gross ist die maximale kinetische '
                            'Energie der austretenden Photoelektronen in eV? (nur Zahl)',
                  'correct_answer': '1.8',
                  'accepted_answers': ['1.8 eV'],
                  'explanation': '$E_{k} = h\\nu - W_{0} = 4.1\\,\\text{eV} - 2.3\\,\\text{eV} = 1.8$ eV. '
                                 'Wer fälschlich $E_{k} = h\\nu + W_{0}$ rechnet, erhält 6.4 eV.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A metal has a work function of 2.3 eV and is lit with '
                                                    'light of photon energy 4.1 eV. What is the maximum '
                                                    'kinetic energy of the emitted photoelectrons in eV? '
                                                    '(number only)'},
                                   'fr': {'prompt': "Un métal a un travail d'extraction de 2.3 eV et il est "
                                                    "éclairé par une lumière de photons d'énergie 4.1 eV. "
                                                    "Quelle est l'énergie cinétique maximale des "
                                                    'photoélectrons émis, en eV\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un metallo ha un lavoro di estrazione di 2.3 eV e viene '
                                                    'illuminato con luce di fotoni di energia 4.1 eV. Qual è '
                                                    "l'energia cinetica massima dei fotoelettroni emessi, in "
                                                    'eV? (solo il numero)'}}},
 'kb-p-h049-q1': {'prompt': 'Ein Körper mit der Masse 2 kg bewegt sich mit 3 m/s. Wie gross ist seine '
                            'kinetische Energie in J? (nur Zahl)',
                  'correct_answer': '9',
                  'accepted_answers': ['9 J'],
                  'explanation': '$E_{k} = \\tfrac{1}{2}mv^{2} = 0.5 \\times 2 \\times 3^{2} = 9$ J. Ohne '
                                 'den Faktor $\\tfrac{1}{2}$ erhält man 18 J, ohne das Quadrat 3 J.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An object of mass 2 kg moves at 3 m/s. What is its '
                                                    'kinetic energy in J? (number only)'},
                                   'fr': {'prompt': 'Un objet de masse 2 kg se déplace à 3 m/s. Quelle est '
                                                    'son énergie cinétique en J\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un corpo di massa 2 kg si muove a 3 m/s. Quanto vale la '
                                                    'sua energia cinetica in J? (solo il numero)'}}},
 'kb-p-h047-q1': {'prompt': 'Ein Körper der Masse 2 kg befindet sich 5 m über dem Boden. Mit dem Boden als '
                            'Bezugsebene: Wie gross ist seine potentielle Energie in J? ($g = 10$ m/s²; nur '
                            'den Zahlenwert angeben.)',
                  'correct_answer': '100',
                  'accepted_answers': ['100 J'],
                  'explanation': '$E_{p} = mgh = 2 \\times 10 \\times 5 = 100$ J.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An object of mass 2 kg is 5 m above the ground. Taking '
                                                    'the ground as the reference level, what is its '
                                                    'gravitational potential energy, in J? ($g = 10$ m/s²; '
                                                    'enter the number only.)'},
                                   'fr': {'prompt': 'Un objet de masse 2 kg se trouve à 5 m au-dessus du '
                                                    'sol. En prenant le sol comme plan de référence, quelle '
                                                    'est son énergie potentielle de pesanteur, en J\xa0? ($g '
                                                    '= 10$ m/s²\xa0; indique seulement la valeur '
                                                    'numérique.)'},
                                   'it': {'prompt': 'Un corpo di massa 2 kg si trova 5 m sopra il suolo. '
                                                    'Prendendo il suolo come livello zero, quanto vale la '
                                                    'sua energia potenziale gravitazionale, in J? ($g = 10$ '
                                                    'm/s²; indica solo il valore numerico.)'}}},
 'kb-m-030-q1': {'prompt': 'Wie lautet das $n$-te Glied der Folge 3, 5, 7, 9, …?',
                 'correct_answer': '2n+1',
                 'accepted_answers': ['1+2n',
                                      '2*n+1',
                                      'n*2+1',
                                      '2·n+1',
                                      '2×n+1',
                                      'an=2n+1',
                                      'a_n=2n+1',
                                      '3+2(n-1)',
                                      '2(n-1)+3',
                                      'n·2+1',
                                      '1+2*n',
                                      '1+2·n',
                                      'an=2·n+1',
                                      '1+2×n',
                                      '3+(n-1)·2',
                                      '3+2·(n-1)',
                                      'a_n=2·n+1'],
                 'explanation': 'Benachbarte Glieder unterscheiden sich immer um 2, das erste Glied ist 3. '
                                'Das $n$-te Glied ist also $3+2(n-1)=2n+1$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the $n$th term of the sequence 3, 5, 7, 9, …?'},
                                  'fr': {'prompt': 'Quel est le $n$-ième terme de la suite 3, 5, 7, 9, …\xa0'
                                                   '?'},
                                  'it': {'prompt': "Qual è l'$n$-esimo termine della successione 3, 5, 7, 9, "
                                                   '…?'}}},
 'kb-m-276-q1': {'prompt': 'Im rechtwinkligen Dreieck $ABC$ ist $\\angle C=90^{\\circ}$, $BC=3$, $AB=5$. Wie '
                           'gross ist $\\sin A$? (Ergebnis als vollständig gekürzter Bruch)',
                 'correct_answer': '3/5',
                 'accepted_answers': ['sinA=3/5'],
                 'explanation': '$\\sin '
                                'A=\\frac{\\text{Gegenkathete}}{\\text{Hypotenuse}}=\\frac{BC}{AB}=\\frac{3}{5}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the right-angled triangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=3$, $AB=5$. What is $\\sin A$? (Give '
                                                   'the answer as a fraction in lowest terms)'},
                                  'fr': {'prompt': 'Dans le triangle rectangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=3$, $AB=5$. Que vaut $\\sin A$\xa0? '
                                                   '(Donne le résultat sous forme de fraction irréductible)'},
                                  'it': {'prompt': 'Nel triangolo rettangolo $ABC$, $\\angle C=90^{\\circ}$, '
                                                   '$BC=3$, $AB=5$. Quanto vale $\\sin A$? (Scrivi il '
                                                   'risultato come frazione ridotta ai minimi termini)'}}}}

RIGHT = [
    ("kb-m-147-q1", "100²-3²=10000-9=9991", "de en fr it"),
    ("kb-m-147-q1", "(100+3)(100-3)=100²-3²=10000-9=9991", "de en fr it"),
    ("kb-m-147-q1", "103·97=(100+3)(100-3)=100²-3²=10000-9=9991", "de en fr it"),
    ("kb-m-147-q1", "100²-3²=9991", "de en fr it"),
    ("kb-m-148-q3", "99²=(100-1)²=10000-200+1=9801", "de en fr it"),
    ("kb-m-148-q3", "(100-1)²=10000-200+1=9801", "de en fr it"),
    ("kb-m-151-q5", "(-2)^10·(-2+1)=1024·(-1)=-1024", "de en fr it"),
    ("kb-m-196-q1", "2·(-3)²-1=2·9-1=17", "de en fr it"),
    ("kb-m-196-q1", "y=2·(-3)²-1=2·9-1=17", "de en fr it"),
    ("kb-m-029-q1", "3·(-2)²-(-2)=3·4+2=14", "de en fr it"),
    ("kb-m-022-q3", "5.2·10^4=5.2·10000=52000", "de en fr it"),
    ("kb-m-022-q3", "5.2·10⁴=5.2·10 000=52 000", "de en fr it"),
    ("kb-m-143-q2", "(2²)³=2^(2·3)=2^6=64", "de en fr it"),
    ("kb-m-143-q2", "(2²)³=2^6=64", "de en fr it"),
    ("kb-m-163-q2", "2^7:2^4=2^(7-4)=2^3=8", "de en fr it"),
    ("kb-m-024-q1", "1·2²+0·2+1=4+0+1=5", "de en fr it"),
    ("kb-m-024-q3", "1·2³+1·2²+0·2+1=8+4+0+1=13", "de en fr it"),
    ("kb-m-218-q3", "(0+2²+(-2)²+4²+(-4)²):5=(0+4+4+16+16):5=8", "de en fr it"),
    ("kb-m-p192-q3", "5²·3.14=25·3.14=78.5", "de en fr it"),
    ("kb-m-p192-q3", "5²=25; 25·3.14=78.5", "de en fr it"),
    ("kb-m-p192-q3", "5²·3.14=25·3.14=78.5 cm²", "de en fr it"),
    ("kb-m-p192-q3", "A=5²·3.14=25·3.14=78.5", "de en fr it"),
    ("kb-m-h211-q2", "3·2^4=3·16=48", "de en fr it"),
    ("kb-m-h211-q2", "a_5=3·2^4=3·16=48", "de en fr it"),
    ("kb-m-h211-q2", "2^4=16; 3·16=48", "de en fr it"),
    ("kb-m-083-q1", "3", "de en fr it"),
    ("kb-m-083-q1", "Quadrant 3", "de en fr it"),
    ("kb-m-083-q1", "Quadrant III", "de en fr it"),
    ("kb-m-083-q1", "quadrant 3", "de en fr it"),
    ("kb-m-083-q1", "quadrante 3", "de en fr it"),
    ("kb-m-083-q1", "im Quadrant 3", "de en fr it"),
    ("kb-m-083-q1", "in quadrant 3", "de en fr it"),
    ("kb-m-083-q1", "3. Quadrant", "de en fr it"),
    ("kb-m-083-q1", "third quadrant", "de en fr it"),
    ("kb-m-083-q4", "Quadrant 1", "de en fr it"),
    ("kb-m-083-q4", "Quadrant I", "de en fr it"),
    ("kb-m-083-q4", "quadrant 1", "de en fr it"),
    ("kb-m-083-q4", "quadrante 1", "de en fr it"),
    ("kb-m-083-q4", "first quadrant", "de en fr it"),
    ("kb-m-p179-q3", "12 Liter", "de en fr it"),
    ("kb-m-p179-q3", "12 Liter Öl", "de en fr it"),
    ("kb-m-p179-q3", "12 l Öl", "de en fr it"),
    ("kb-m-p179-q3", "12 litres of oil", "de en fr it"),
    ("kb-m-p179-q3", "12 litres d'huile", "de en fr it"),
    ("kb-m-p179-q3", "12 litres d’huile", "de en fr it"),
    ("kb-m-p179-q3", "12 litri di olio", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 Liter Diesel", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 l Diesel", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 litres of diesel", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 litres de diesel", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 litri di diesel", "de en fr it"),
    ("kb-m-p242-q2", "6 Liter Wasser", "de en fr it"),
    ("kb-m-p242-q2", "6 litres of water", "de en fr it"),
    ("kb-m-p242-q2", "6 litres d'eau", "de en fr it"),
    ("kb-m-p242-q2", "6 litri d'acqua", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 Kilogramm", "de en fr it"),
    ("kb-m-037-q4", "6", "de en fr it"),
    ("kb-m-037-q4", "3xy²=6", "de en fr it"),
    ("kb-m-037-q4", "3xy²; 6", "de en fr it"),
    ("kb-m-037-q4", "3xy², 6", "de en fr it"),
    ("kb-m-037-q4", "3xy^2; 6", "de en fr it"),
    ("kb-m-037-q2", "-1", "de en fr it"),
    ("kb-m-037-q2", "3x+2; -1", "de en fr it"),
    ("kb-m-037-q2", "3x+2, -1", "de en fr it"),
    ("kb-m-037-q2", "3x+2=-1", "de en fr it"),
    ("kb-m-037-q3", "9", "de en fr it"),
    ("kb-m-037-q3", "x²; 9", "de en fr it"),
    ("kb-m-037-q3", "x², 9", "de en fr it"),
    ("kb-m-037-q3", "x²=9", "de en fr it"),
    ("kb-m-149-q2", "x²; 9", "de en fr it"),
    ("kb-m-149-q2", "x²=9", "de en fr it"),
    ("kb-m-066-q5", "8", "de en fr it"),
    ("kb-m-066-q5", "8 Paare", "de en fr it"),
    ("kb-m-066-q5", "8 Winkelpaare", "de en fr it"),
    ("kb-m-066-q5", "8 pairs of angles", "de en fr it"),
    ("kb-m-066-q5", "8 paires d'angles", "de en fr it"),
    ("kb-m-066-q5", "8 coppie di angoli", "de en fr it"),
    ("kb-m-066-q5", "8 coppie", "de en fr it"),
    ("kb-m-066-q5", "8 pairs", "de en fr it"),
    ("kb-m-066-q3", "4 Paare", "de en fr it"),
    ("kb-m-066-q3", "4 Winkelpaare", "de en fr it"),
    ("kb-m-066-q3", "4 pairs of angles", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh pro Jahr", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh/Jahr", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh im Jahr", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh per year", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh par an", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh all'anno", "de en fr it"),
    ("kb-p-076-q1", "15 kWh pro Monat", "de en fr it"),
    ("kb-p-076-q1", "15 kWh im Monat", "de en fr it"),
    ("kb-p-076-q1", "15 kWh/Monat", "de en fr it"),
    ("kb-p-076-q1", "15 kWh per month", "de en fr it"),
    ("kb-p-076-q1", "15 kWh par mois", "de en fr it"),
    ("kb-p-076-q1", "15 kWh al mese", "de en fr it"),
    ("kb-p-h075-q3", "180 Franken pro Monat", "de en fr it"),
    ("kb-p-h075-q3", "180 Fr. pro Monat", "de en fr it"),
    ("kb-p-h075-q3", "180 francs per month", "de en fr it"),
    ("kb-p-h075-q3", "180 francs par mois", "de en fr it"),
    ("kb-p-h075-q3", "180 franchi al mese", "de en fr it"),
    ("kb-m-h058-q2", "1/2 mal", "de en fr it"),
    ("kb-m-h058-q2", "0.5 mal", "de en fr it"),
    ("kb-m-h058-q2", "0.5 times", "de en fr it"),
    ("kb-m-h058-q2", "1/2 times", "de en fr it"),
    ("kb-m-h058-q2", "0.5 fois", "de en fr it"),
    ("kb-m-h058-q2", "0.5 volte", "de en fr it"),
    ("kb-m-h058-q2", "1/2", "de en fr it"),
    ("kb-p-h048-q3", "E_el=1 J", "de en fr it"),
    ("kb-p-h048-q3", "E_Spann=1 J", "de en fr it"),
    ("kb-p-h048-q3", "ΔE_el=1 J", "de en fr it"),
    ("kb-p-h048-q3", "EPE=1 J", "de en fr it"),
    ("kb-p-h048-q3", "E_pot=1 J", "de en fr it"),
    ("kb-p-h048-q3", "ΔE_pot=1 J", "de en fr it"),
    ("kb-p-h048-q3", "E=1 J", "de en fr it"),
    ("kb-p-h048-q3", "ΔE=1 J", "de en fr it"),
    ("kb-p-h048-q3", "W=1 J", "de en fr it"),
    ("kb-p-h048-q3", "ΔE_Spann=1 J", "de en fr it"),
    ("kb-p-h165-q1", "E_kin=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_max=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_kin,max=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_k,max=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_kmax=1.8", "de en fr it"),
    ("kb-p-h165-q1", "KE_max=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "K_max=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "KE=1.8", "de en fr it"),
    ("kb-p-h165-q1", "E=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_k=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_c,max=1.8 eV", "de en fr it"),
    ("kb-p-h049-q1", "E_kin=9 J", "de en fr it"),
    ("kb-p-h049-q1", "KE=9 J", "de en fr it"),
    ("kb-p-h047-q1", "E_pot=100 J", "de en fr it"),
    ("kb-p-h047-q1", "GPE=100 J", "de en fr it"),
    ("kb-m-030-q1", "2n+1", "de en fr it"),
    ("kb-m-030-q1", "a_n=2n+1", "de en fr it"),
    ("kb-m-030-q1", "an=2n+1", "de en fr it"),
    ("kb-m-030-q1", "u_n=2n+1", "de en fr it"),
    ("kb-m-276-q1", "3/5", "de en fr it"),
    ("kb-m-276-q1", "sin A=3/5", "de en fr it"),
    ("kb-m-276-q1", "sin(A)=3/5", "de en fr it"),
    ("kb-m-276-q1", "sinA=3/5", "de en fr it"),
]

WRONG = [
    ("kb-m-147-q1", "100²-3²=10000-8=9991", "de en fr it"),
    ("kb-m-147-q1", "100²-3²=10000-9=9990", "de en fr it"),
    ("kb-m-147-q1", "100²-4²=10000-9=9991", "de en fr it"),
    ("kb-m-147-q1", "100²-3²=10000-9", "de en fr it"),
    ("kb-m-148-q3", "(100-1)²=10000-100+1=9801", "de en fr it"),
    ("kb-m-151-q5", "(-2)^10·(-2+1)=1024·(-2)=-1024", "de en fr it"),
    ("kb-m-151-q5", "(-2)^10=1024", "de en fr it"),
    ("kb-m-196-q1", "2·(-3)²-1=2·6-1=17", "de en fr it"),
    ("kb-m-196-q1", "2·3²-1=2·9=17", "de en fr it"),
    ("kb-m-029-q1", "3·(-2)²-(-2)=3·4-2=14", "de en fr it"),
    ("kb-m-022-q3", "5.2·10^4=5.2·1000=52000", "de en fr it"),
    ("kb-m-022-q3", "5.2·10^4", "de en fr it"),
    ("kb-m-143-q2", "(2²)³=2^5=64", "de en fr it"),
    ("kb-m-143-q2", "2^6", "de en fr it"),
    ("kb-m-163-q2", "2^7:2^4=2^(7-3)=2^3=8", "de en fr it"),
    ("kb-m-163-q2", "2^7:2^4=2^4=8", "de en fr it"),
    ("kb-m-024-q1", "1·2²+0·2+1=4+1+1=5", "de en fr it"),
    ("kb-m-024-q3", "1·2³+1·2²+0·2+1=8+4+2+1=13", "de en fr it"),
    ("kb-m-218-q3", "(0+2²+(-2)²+4²+(-4)²):5=(0+4+4+16+8):5=8", "de en fr it"),
    ("kb-m-p192-q3", "5²·3.14=10·3.14=78.5", "de en fr it"),
    ("kb-m-p192-q3", "5²=10; 25·3.14=78.5", "de en fr it"),
    ("kb-m-p192-q3", "5²=25; 24·3.14=78.5", "de en fr it"),
    ("kb-m-p192-q3", "5²=25", "de en fr it"),
    ("kb-m-h211-q2", "3·2^4=3·15=48", "de en fr it"),
    ("kb-m-h211-q2", "a_4=3·2^4=3·16=48", "de en fr it"),
    ("kb-m-h211-q2", "2^4=8; 3·16=48", "de en fr it"),
    ("kb-m-083-q1", "Quadrant 1", "de en fr it"),
    ("kb-m-083-q1", "Quadrant 2", "de en fr it"),
    ("kb-m-083-q1", "Quadrant IV", "de en fr it"),
    ("kb-m-083-q1", "Quadrant", "de en fr it"),
    ("kb-m-083-q1", "quadrante 4", "de en fr it"),
    ("kb-m-083-q4", "Quadrant 3", "de en fr it"),
    ("kb-m-083-q4", "Quadrant II", "de en fr it"),
    ("kb-m-083-q4", "Quadrant 11", "de en fr it"),
    ("kb-m-p179-q3", "12 Liter Wasser", "de en fr it"),
    ("kb-m-p179-q3", "11 Liter Öl", "de en fr it"),
    ("kb-m-p179-q3", "12 kg Öl", "de en fr it"),
    ("kb-m-p179-q3", "12 Öl", "de en fr it"),
    ("kb-m-p179-q3", "12 litres of water", "de en fr it"),
    ("kb-m-p179-q3", "12 litres d'eau", "de en fr it"),
    ("kb-m-p179-q3", "12 Liter Kanister", "de en fr it"),
    ("kb-m-p179-q3", "30 Liter Öl", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 Liter Benzin", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 Liter Wasser", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "10.2 km Diesel", "de en fr it"),
    ("zap-stoa-zap1-d0835-1b-v1", "6.8 Liter Diesel", "de en fr it"),
    ("kb-m-p242-q2", "6 Liter Öl", "de en fr it"),
    ("kb-m-p242-q2", "12 Liter Wasser", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 Kilogramm Wasser", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg Wasser", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg of water", "de en fr it"),
    ("zap-stoa-zap1-2007-3-v1", "8 kg getrocknete Pilze", "de en fr it"),
    ("kb-m-037-q4", "2xy²; 6", "de en fr it"),
    ("kb-m-037-q4", "3xy²; 5", "de en fr it"),
    ("kb-m-037-q4", "3x²y; 6", "de en fr it"),
    ("kb-m-037-q4", "3xy²", "de en fr it"),
    ("kb-m-037-q4", "6; 3xy²", "de en fr it"),
    ("kb-m-037-q2", "3x+1; -1", "de en fr it"),
    ("kb-m-037-q2", "3x+2; 1", "de en fr it"),
    ("kb-m-037-q3", "2x²; 9", "de en fr it"),
    ("kb-m-037-q3", "x²; -9", "de en fr it"),
    ("kb-m-149-q2", "x²+1; 9", "de en fr it"),
    ("kb-m-149-q2", "x²; 8", "de en fr it"),
    ("kb-m-066-q5", "8 coppie di angoli corrispondenti", "de en fr it"),
    ("kb-m-066-q5", "8 Paare Stufenwinkel", "de en fr it"),
    ("kb-m-066-q5", "8 pairs of corresponding angles", "de en fr it"),
    ("kb-m-066-q5", "8 paires d'angles correspondants", "de en fr it"),
    ("kb-m-066-q5", "8 Winkel", "de en fr it"),
    ("kb-m-066-q5", "4 Winkelpaare", "de en fr it"),
    ("kb-m-066-q3", "8 Winkelpaare", "de en fr it"),
    ("kb-m-066-q3", "4 Seitenpaare", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh pro Tag", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh pro Monat", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh/Tag", "de en fr it"),
    ("kb-p-h082-q3", "146 kW pro Jahr", "de en fr it"),
    ("kb-p-h082-q3", "145 kWh pro Jahr", "de en fr it"),
    ("kb-p-h082-q3", "146 kWh per day", "de en fr it"),
    ("kb-p-076-q1", "15 kWh pro Tag", "de en fr it"),
    ("kb-p-076-q1", "15 kWh pro Jahr", "de en fr it"),
    ("kb-p-076-q1", "15 kW pro Monat", "de en fr it"),
    ("kb-p-h075-q3", "180 Franken pro Tag", "de en fr it"),
    ("kb-p-h075-q3", "180 Franken pro Jahr", "de en fr it"),
    ("kb-p-h075-q3", "180 Franken pro kWh", "de en fr it"),
    ("kb-p-h075-q3", "180 kWh pro Monat", "de en fr it"),
    ("kb-m-h058-q2", "2 mal", "de en fr it"),
    ("kb-m-h058-q2", "1/2 rad", "de en fr it"),
    ("kb-m-h058-q2", "1/3 mal", "de en fr it"),
    ("kb-m-h058-q2", "0.25 mal", "de en fr it"),
    ("kb-p-h048-q3", "E_kin=1 J", "de en fr it"),
    ("kb-p-h048-q3", "KE=1 J", "de en fr it"),
    ("kb-p-h048-q3", "ΔE_kin=1 J", "de en fr it"),
    ("kb-p-h048-q3", "E_k=1 J", "de en fr it"),
    ("kb-p-h048-q3", "GPE=1 J", "de en fr it"),
    ("kb-p-h048-q3", "E_el=2 J", "de en fr it"),
    ("kb-p-h048-q3", "F_el=1 J", "de en fr it"),
    ("kb-p-h048-q3", "E_c=1 J", "de en fr it"),
    ("kb-p-h165-q1", "W_0=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "W=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_pot=1.8", "de en fr it"),
    ("kb-p-h165-q1", "U=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "W_max=1.8", "de en fr it"),
    ("kb-p-h165-q1", "E_kin,min=1.8 eV", "de en fr it"),
    ("kb-p-h165-q1", "E_kin,max=6.4 eV", "de en fr it"),
    ("kb-p-h049-q1", "E_pot=9 J", "de en fr it"),
    ("kb-p-h049-q1", "EPE=9 J", "de en fr it"),
    ("kb-p-h049-q1", "E_kin,max=9 J", "de en fr it"),
    ("kb-p-h047-q1", "E_el=100 J", "de en fr it"),
    ("kb-p-h047-q1", "EPE=100 J", "de en fr it"),
    ("kb-p-h047-q1", "E_kin=100 J", "de en fr it"),
    ("kb-m-030-q1", "a_1=2n+1", "de en fr it"),
    ("kb-m-030-q1", "a_5=2n+1", "de en fr it"),
    ("kb-m-030-q1", "a_0=2n+1", "de en fr it"),
    ("kb-m-030-q1", "a1=2n+1", "de en fr it"),
    ("kb-m-030-q1", "u_1=2n+1", "de en fr it"),
    ("kb-m-030-q1", "n=2n+1", "de en fr it"),
    ("kb-m-030-q1", "a_n=2n-1", "de en fr it"),
    ("kb-m-030-q1", "a(1)=2n+1", "de en fr it"),
    ("kb-m-276-q1", "A=3/5", "de en fr it"),
    ("kb-m-276-q1", "B=3/5", "de en fr it"),
    ("kb-m-276-q1", "C=3/5", "de en fr it"),
    ("kb-m-276-q1", "sin B=3/5", "de en fr it"),
    ("kb-m-276-q1", "α=3/5", "de en fr it"),
    ("kb-m-276-q1", "a=3/5", "de en fr it"),
    ("kb-m-276-q1", "β=3/5", "de en fr it"),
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
    ["2^2=" * 70 + "4", "9^9^9^9=" * 15 + "8", "3·2^12^12^12=3·16=48", "√(" * 70 + "16" + ")" * 70 + "=2", "12 Liter " + "Öl" * 300,
     "8 Winkelpaare " * 40, "E_kin," + "max" * 200 + "=1.8", "3xy²; " * 60 + "6"],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

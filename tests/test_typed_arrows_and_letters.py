"""`3x=21 => x=7` as a keyboard has it, `c²=9+16=25`, `T` for a temperature, `90°, 120`, and `U_r`,
which is not `U_R` (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-p-h128-q1': {'prompt': 'Zwei waagrechte, reibungsfreie parallele Schienen haben den Abstand 0.5 m; '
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
 'prozentrechnung-l2-c3': {'prompt': 'Eine Jacke kostet CHF 120.–. Die Mehrwertsteuer beträgt 8%. Wie viel '
                                     'kostet die Jacke mit MwSt?',
                           'correct_answer': '129.6',
                           'accepted_answers': ['CHF 129.60',
                                                '129.60 CHF',
                                                '129.60 Fr.',
                                                'Fr. 129.60',
                                                '129.60 Franken'],
                           'explanation': '8% von 120 = 9.60. 120 + 9.60 = CHF 129.60.',
                           'subject_id': 'mathematics',
                           'translations': {'en': {'prompt': 'A jacket costs CHF 120. VAT is 8%. How much '
                                                             'does the jacket cost including VAT?'},
                                            'fr': {'prompt': 'Une veste coûte CHF 120.–. La TVA est de 8 %. '
                                                             'Combien coûte la veste TVA comprise ?'},
                                            'it': {'prompt': 'Una giacca costa CHF 120.–. L’IVA è dell’8 %. '
                                                             'Quanto costa la giacca IVA inclusa?'}}},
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
 'kb-m-h078-q1': {'prompt': 'Die Temperatur ändert sich nach $y=10+8\\sin (\\omega t)$. Wie hoch ist die '
                            'Höchsttemperatur?',
                  'correct_answer': '18',
                  'explanation': 'Der Sinus ist höchstens 1, die Höchsttemperatur ist $10+8=18$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The temperature varies as $y=10+8\\sin (\\omega t)$. '
                                                    'What is the highest temperature?'},
                                   'fr': {'prompt': 'La température varie selon $y=10+8\\sin (\\omega t)$. '
                                                    'Quelle est la température maximale\xa0?'},
                                   'it': {'prompt': 'La temperatura varia secondo $y=10+8\\sin (\\omega t)$. '
                                                    'Qual è la temperatura massima?'}}},
 'kb-m-h078-q2': {'prompt': 'Die Temperatur ändert sich nach $y=10+8\\sin (\\omega t)$. Wie hoch ist die '
                            'Tiefsttemperatur?',
                  'correct_answer': '2',
                  'explanation': 'Das Minimum des Sinus ist $-1$, die Tiefsttemperatur ist '
                                 '$10+8\\times(-1)=10-8=2$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The temperature varies as $y=10+8\\sin (\\omega t)$. '
                                                    'What is the lowest temperature?'},
                                   'fr': {'prompt': 'La température varie selon $y=10+8\\sin (\\omega t)$. '
                                                    'Quelle est la température minimale\xa0?'},
                                   'it': {'prompt': 'La temperatura varia secondo $y=10+8\\sin (\\omega t)$. '
                                                    'Qual è la temperatura minima?'}}},
 'kb-m-h281-q4': {'prompt': 'Von 12 bis 18 Uhr beträgt die Temperatur $T(t)=8+6t-t^{2}$ Grad Celsius ($t$ in '
                            'Stunden nach 12 Uhr). Wie viele Grad beträgt die mittlere Temperatur in diesen '
                            '6 Stunden? Der Mittelwert ist $\\frac{1}{6}\\int_{0}^{6} T(t)\\,dt$.',
                  'correct_answer': '14',
                  'explanation': '$\\int_{0}^{6}(8+6t-t^{2})\\,dt=\\left[8t+3t^{2}-\\frac{1}{3}t^{3}\\right]_{0}^{6}=48+108-72=84$, '
                                 'also $\\frac{84}{6}=14$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From noon to 6 p.m. the temperature is '
                                                    '$T(t)=8+6t-t^{2}$ degrees Celsius ($t$ in hours after '
                                                    'noon). How many degrees is the mean temperature in '
                                                    'these 6 hours? The mean is $\\frac{1}{6}\\int_{0}^{6} '
                                                    'T(t)\\,dt$.'},
                                   'fr': {'prompt': 'De 12 h à 18 h, la température est $T(t)=8+6t-t^{2}$ '
                                                    'degrés Celsius ($t$ en heures après midi). Quelle est '
                                                    'la température moyenne pendant ces 6 heures, en '
                                                    'degrés\xa0? La moyenne est $\\frac{1}{6}\\int_{0}^{6} '
                                                    'T(t)\\,dt$.'},
                                   'it': {'prompt': 'Dalle 12 alle 18 la temperatura è $T(t)=8+6t-t^{2}$ '
                                                    'gradi Celsius ($t$ in ore dopo le 12). Quanti gradi è '
                                                    'la temperatura media in queste 6 ore? La media è '
                                                    '$\\frac{1}{6}\\int_{0}^{6} T(t)\\,dt$.'}}},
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
 'kb-m-h190-q1': {'prompt': 'Hyperbel mit $a=3$, $b=4$. Wie gross ist $c$?',
                  'correct_answer': '5',
                  'accepted_answers': ['c=5'],
                  'explanation': 'Bei der Hyperbel gilt $c^{2}=a^{2}+b^{2}=9+16=25$, also $c=5$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A hyperbola has $a=3$, $b=4$. What is $c$?'},
                                   'fr': {'prompt': 'Une hyperbole a $a=3$, $b=4$. Combien vaut $c$\xa0?'},
                                   'it': {'prompt': "Un'iperbole ha $a=3$, $b=4$. Quanto vale $c$?"}}}}

RIGHT = [
    ("kb-p-h128-q1", "3", "de en fr it"),
    ("kb-p-h128-q1", "U=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_R=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_{R}=3 V", "de en fr it"),
    ("kb-p-h128-q1", "UR=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_ab=3 V", "de en fr it"),
    ("kb-p-h128-q1", "Uab=3 V", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 => x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 -> x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 ⇒ x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 → x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21=>x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 --> x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 ==> x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x-5=16 => 3x=21 => x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 => 7", "de en fr it"),
    ("kb-m-042-q2", "2x=14 => x=7", "de en fr it"),
    ("kb-m-042-q2", "2x=14 -> x=7", "de en fr it"),
    ("prozentrechnung-l2-c3", "120·0.08=9.6 => 120+9.6=129.6", "de en fr it"),
    ("prozentrechnung-l2-c3", "120·0.08=9.6 -> 120+9.6=129.6", "de en fr it"),
    ("prozentrechnung-l2-c3", "120·0.08=9.6 ⇒ 120+9.6=129.6", "de en fr it"),
    ("kb-m-097-q4", "-3x≥9 => x=-3", "de en fr it"),
    ("kb-m-097-q4", "-3x=9 -> x=-3", "de en fr it"),
    ("kb-m-h078-q1", "18", "de en fr it"),
    ("kb-m-h078-q1", "18 °C", "de en fr it"),
    ("kb-m-h078-q1", "y=18", "de en fr it"),
    ("kb-m-h078-q1", "T=18 °C", "de en fr it"),
    ("kb-m-h078-q1", "T = 18°C", "de en fr it"),
    ("kb-m-h078-q1", "T=18", "de en fr it"),
    ("kb-m-h078-q1", "T_max=18 °C", "de en fr it"),
    ("kb-m-h078-q1", "Tmax=18 °C", "de en fr it"),
    ("kb-m-h078-q2", "2", "de en fr it"),
    ("kb-m-h078-q2", "2 °C", "de en fr it"),
    ("kb-m-h078-q2", "T=2 °C", "de en fr it"),
    ("kb-m-h078-q2", "T_min=2 °C", "de en fr it"),
    ("kb-m-h281-q4", "14", "de en fr it"),
    ("kb-m-h281-q4", "14 °C", "de en fr it"),
    ("kb-p-h154-q2", "T=400 K", "de en fr it"),
    ("kb-p-h154-q2", "T_2=400 K", "de en fr it"),
    ("kb-m-295-q1", "90; 120", "de en fr it"),
    ("kb-m-295-q1", "90°; 120", "de en fr it"),
    ("kb-m-295-q1", "90, 120", "de en fr it"),
    ("kb-m-295-q1", "90°, 120", "de en fr it"),
    ("kb-m-295-q1", "90 Grad, 120", "de en fr it"),
    ("kb-m-295-q1", "90°, 120 Personen", "de en fr it"),
    ("kb-m-295-q1", "90, 120 Personen", "de en fr it"),
    ("kb-m-h190-q1", "5", "de en fr it"),
    ("kb-m-h190-q1", "c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=25; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16=25; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=3²+4²=25; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16=25, c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16=25 => c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=3²+4²=9+16=25; c=5", "de en fr it"),
]

WRONG = [
    ("kb-p-h128-q1", "U_r=3 V", "de en fr it"),
    ("kb-p-h128-q1", "Ur=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_{r}=3 V", "de en fr it"),
    ("kb-p-h128-q1", "u_r=3 V", "de en fr it"),
    ("kb-p-h128-q1", "U_r=3", "de en fr it"),
    ("kb-p-h128-q1", "U_r=1 V", "de en fr it"),
    ("kb-p-h128-q1", "U_R=1 V", "de en fr it"),
    ("kb-p-h128-q1", "U_ind=3 V", "de en fr it"),
    ("gleichungen-l2-c2", "3x=20 => x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=20 -> x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 => x=8", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 =>", "de en fr it"),
    ("gleichungen-l2-c2", "x=3 => x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x-5=16 => 3x=20 => x=7", "de en fr it"),
    ("gleichungen-l2-c2", "x=>7", "de en fr it"),
    ("gleichungen-l2-c2", "x->7", "de en fr it"),
    ("gleichungen-l2-c2", "=>7", "de en fr it"),
    ("gleichungen-l2-c2", "x=x => x=7", "de en fr it"),
    ("gleichungen-l2-c2", "3x=21 -> 3y=21 -> y=7", "de en fr it"),
    ("kb-m-042-q2", "2x=16 => x=7", "de en fr it"),
    ("kb-m-042-q2", "2x=14 -> x=-7", "de en fr it"),
    ("prozentrechnung-l2-c3", "120·0.08=9.5 => 120+9.6=129.6", "de en fr it"),
    ("prozentrechnung-l2-c3", "120·0.08=9.6 => 120+9.6=130", "de en fr it"),
    ("prozentrechnung-l2-c3", "120·0.08=9.6 =>", "de en fr it"),
    ("kb-m-097-q4", "3x=9 => x=-3", "de en fr it"),
    ("kb-m-097-q4", "x=>-3", "de en fr it"),
    ("kb-m-097-q4", "-3x>9 => x=-3", "de en fr it"),
    ("kb-m-h078-q1", "T=2 °C", "de en fr it"),
    ("kb-m-h078-q1", "T=18 K", "de en fr it"),
    ("kb-m-h078-q1", "T=18 s", "de en fr it"),
    ("kb-m-h078-q1", "T=18 cm", "de en fr it"),
    ("kb-m-h078-q1", "t=18", "de en fr it"),
    ("kb-m-h078-q1", "t=18 °C", "de en fr it"),
    ("kb-m-h078-q1", "T_min=18 °C", "de en fr it"),
    ("kb-m-h078-q1", "T=-18 °C", "de en fr it"),
    ("kb-m-h078-q1", "A=18", "de en fr it"),
    ("kb-m-h078-q1", "x=18", "de en fr it"),
    ("kb-m-h078-q2", "T=18 °C", "de en fr it"),
    ("kb-m-h078-q2", "t=2 °C", "de en fr it"),
    ("kb-m-h078-q2", "T_max=2 °C", "de en fr it"),
    ("kb-m-h078-q2", "T=-2 °C", "de en fr it"),
    ("kb-m-h078-q2", "T=2 K", "de en fr it"),
    ("kb-m-h281-q4", "T=14 °C", "de en fr it"),
    ("kb-m-h281-q4", "T_max=14 °C", "de en fr it"),
    ("kb-p-h154-q2", "T_1=400 K", "de en fr it"),
    ("kb-m-295-q1", "120, 90°", "de en fr it"),
    ("kb-m-295-q1", "120, 90", "de en fr it"),
    ("kb-m-295-q1", "90, 120°", "de en fr it"),
    ("kb-m-295-q1", "90°, 130", "de en fr it"),
    ("kb-m-295-q1", "80°, 120", "de en fr it"),
    ("kb-m-295-q1", "90°, 120, 5", "de en fr it"),
    ("kb-m-295-q1", "90°", "de en fr it"),
    ("kb-m-295-q1", "90°.120", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16=24; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=24; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+15=25; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=24=25; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16=25; c=-5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16=25; c=4", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16=25", "de en fr it"),
    ("kb-m-h190-q1", "9+16=25; c=5=6", "de en fr it"),
    ("kb-m-h190-q1", "c=c=c; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=c²=c²; c=5", "de en fr it"),
    ("kb-m-h190-q1", "c²=9+16>25; c=5", "de en fr it"),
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
    ["3x=21 => " * 60 + "x=8", "-" * 400 + "> x=7", "=" * 400 + ">", "c²=" + "9+" * 200 + "16=25; c=5",
     "c²" + "=25" * 60 + "=24; c=5", "90°, " * 80 + "120"],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

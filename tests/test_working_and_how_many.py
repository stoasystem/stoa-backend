"""Working as the explanations write it, how many of them, and an index that names another place
(stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-h052-q3': {'prompt': 'Welchen Wert hat das Modell $y=100-8t$ bei $t=5$?',
                  'correct_answer': '60',
                  'accepted_answers': ['y=60'],
                  'explanation': '$100-40=60$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the value of the model $y=100-8t$ at '
                                                    '$t=5$?'},
                                   'fr': {'prompt': 'Quelle est la valeur du modèle $y=100-8t$ '
                                                    'pour $t=5$\xa0?'},
                                   'it': {'prompt': 'Qual è il valore del modello $y=100-8t$ per '
                                                    '$t=5$?'}}},
 'kb-m-235-q4': {'prompt': 'Bestimme für $2\\le x\\le 4$ den grössten und den kleinsten Wert von '
                           '$y=x^{2}-2x-3$. (Zuerst den grössten, dann den kleinsten Wert, durch '
                           'ein Semikolon getrennt.)',
                 'correct_answer': '5; -3',
                 'accepted_answers': ['5;-3', '5 ; -3', '5 ;-3', '5, -3'],
                 'explanation': 'Die Symmetrieachse $x=1$ liegt nicht im Intervall; das Intervall '
                                'liegt rechts davon, dort nimmt $y$ mit wachsendem $x$ zu. Für '
                                '$x=4$ ergibt sich der grösste Wert $16-8-3=5$, für $x=2$ der '
                                'kleinste Wert $4-4-3=-3$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'For $2\\le x\\le 4$, find the maximum and the '
                                                   'minimum value of $y=x^{2}-2x-3$. (Maximum '
                                                   'first, then minimum, separated by a '
                                                   'semicolon.)'},
                                  'fr': {'prompt': 'Pour $2\\le x\\le 4$, trouve la valeur '
                                                   'maximale et la valeur minimale de '
                                                   "$y=x^{2}-2x-3$. (D'abord le maximum, puis le "
                                                   'minimum, séparés par un point-virgule.)'},
                                  'it': {'prompt': 'Per $2\\le x\\le 4$, trova il valore massimo e '
                                                   'il valore minimo di $y=x^{2}-2x-3$. (Prima il '
                                                   'massimo, poi il minimo, separati da un punto e '
                                                   'virgola.)'}}},
 'kb-m-196-q2': {'prompt': 'Gegeben ist $y=3x-2$. Welchen Wert hat $y$ für $x=4$?',
                 'correct_answer': '10',
                 'accepted_answers': ['y=10'],
                 'explanation': '$3\\times 4-2=10$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given $y=3x-2$, what is the value of $y$ when '
                                                   '$x=4$?'},
                                  'fr': {'prompt': 'On donne $y=3x-2$. Quelle est la valeur de $y$ '
                                                   'pour $x=4$\xa0?'},
                                  'it': {'prompt': 'Data $y=3x-2$, qual è il valore di $y$ per '
                                                   '$x=4$?'}}},
 'kb-m-237-q4': {'prompt': '$y$ ist umgekehrt proportional zu $x$. Für $x=2$ ist $y=-6$. Berechne '
                           '$y$ für $x=-4$.',
                 'correct_answer': '3',
                 'accepted_answers': ['y=3'],
                 'explanation': '$k=xy=2\\times(-6)=-12$, also $y=-\\frac{12}{x}$; für $x=-4$ ist '
                                '$y=-\\frac{12}{-4}=3$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$y$ is inversely proportional to $x$. When '
                                                   '$x=2$, $y=-6$. Find $y$ when $x=-4$.'},
                                  'fr': {'prompt': '$y$ est inversement proportionnel à $x$. Pour '
                                                   '$x=2$, $y=-6$. Calcule $y$ pour $x=-4$.'},
                                  'it': {'prompt': '$y$ è inversamente proporzionale a $x$. Per '
                                                   '$x=2$ si ha $y=-6$. Calcola $y$ per $x=-4$.'}}},
 'kb-m-h028-q4': {'prompt': '$f(x)=\\sqrt{4-x}+\\frac{1}{x-1}$. Liegt $x=0$ in der '
                            'Definitionsmenge? Antworte mit 1 für ja, mit 0 für nein.',
                  'correct_answer': '1',
                  'explanation': '$4-0\\ge 0$ und $0\\neq 1$: Beide Bedingungen sind erfüllt.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=\\sqrt{4-x}+\\frac{1}{x-1}$. Is $x=0$ '
                                                    'in the domain? Answer 1 for yes, 0 for no.'},
                                   'fr': {'prompt': '$f(x)=\\sqrt{4-x}+\\frac{1}{x-1}$. $x=0$ '
                                                    "appartient-il à l'ensemble de définition\xa0? "
                                                    'Réponds 1 pour oui, 0 pour non.'},
                                   'it': {'prompt': '$f(x)=\\sqrt{4-x}+\\frac{1}{x-1}$. $x=0$ '
                                                    'appartiene al dominio? Rispondi 1 per sì, 0 '
                                                    'per no.'}}},
 'kb-m-h169-q3': {'prompt': 'Eine Gerade geht durch $(0, -1)$ und hat die Steigung $-2$. Wie gross '
                            'ist $y$ für $x=3$?',
                  'correct_answer': '-7',
                  'accepted_answers': ['y=-7'],
                  'explanation': '$y+1=-2(x-0)$; für $x=3$ ist $y=-1-6=-7$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A line passes through $(0, -1)$ and has slope '
                                                    '$-2$. What is $y$ when $x=3$?'},
                                   'fr': {'prompt': 'Une droite passe par $(0 ; -1)$ et a une '
                                                    'pente de $-2$. Combien vaut $y$ pour $x=3$\xa0'
                                                    '?'},
                                   'it': {'prompt': 'Una retta passa per $(0; -1)$ e ha pendenza '
                                                    '$-2$. Quanto vale $y$ per $x=3$?'}}},
 'kb-m-h270-q1': {'prompt': 'Kontingenztafel mit $a=20$, $b=5$, $c=5$, $d=20$. Berechne '
                            '$\\chi^{2}=\\frac{n(ad-bc)^{2}}{(a+b)(c+d)(a+c)(b+d)}$. Welches '
                            'Ergebnis erhältst du?',
                  'correct_answer': '18',
                  'accepted_answers': ['χ²=18', 'χ^2=18'],
                  'explanation': '$n=50$, $ad-bc=375$, der Nenner ist 25 hoch 4. Das Ergebnis ist '
                                 '18.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Contingency table with $a=20$, $b=5$, $c=5$, '
                                                    '$d=20$. Calculate '
                                                    '$\\chi^{2}=\\frac{n(ad-bc)^{2}}{(a+b)(c+d)(a+c)(b+d)}$. '
                                                    'What is the result?'},
                                   'fr': {'prompt': 'Tableau de contingence avec $a=20$, $b=5$, '
                                                    '$c=5$, $d=20$. Calcule '
                                                    '$\\chi^{2}=\\frac{n(ad-bc)^{2}}{(a+b)(c+d)(a+c)(b+d)}$. '
                                                    'Quel résultat obtiens-tu\xa0?'},
                                   'it': {'prompt': 'Tabella di contingenza con $a=20$, $b=5$, '
                                                    '$c=5$, $d=20$. Calcola '
                                                    '$\\chi^{2}=\\frac{n(ad-bc)^{2}}{(a+b)(c+d)(a+c)(b+d)}$. '
                                                    'Quale risultato ottieni?'}}},
 'kb-m-248-q4': {'prompt': 'Strecke, gleichseitiges Dreieck, Quadrat, regelmässiges Fünfeck, '
                           'Kreis, Parallelogramm: Wie viele dieser sechs Figuren sind '
                           'punktsymmetrisch?',
                 'correct_answer': '4',
                 'accepted_answers': ['4 von 6'],
                 'explanation': 'Strecke, Quadrat, Kreis und Parallelogramm sind punktsymmetrisch; '
                                'gleichseitiges Dreieck und regelmässiges Fünfeck nicht. Das sind '
                                '4.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Segment, equilateral triangle, square, regular '
                                                   'pentagon, circle, parallelogram: how many of '
                                                   'these six figures are point-symmetric?',
                                         'accepted_answers': ['4 out of 6', '4 of 6']},
                                  'fr': {'prompt': 'Segment, triangle équilatéral, carré, '
                                                   'pentagone régulier, cercle, parallélogramme\xa0'
                                                   ': combien de ces six figures ont un centre de '
                                                   'symétrie\xa0?',
                                         'accepted_answers': ['4 sur 6']},
                                  'it': {'prompt': 'Segmento, triangolo equilatero, quadrato, '
                                                   'pentagono regolare, cerchio, parallelogramma: '
                                                   'quante di queste sei figure hanno simmetria '
                                                   'centrale?',
                                         'accepted_answers': ['4 su 6']}}},
 'kb-m-001-q3': {'prompt': 'Wie viele der sieben Zahlen $-5$, 0, 3, $-0.2$, 8, $-\\frac{1}{3}$, '
                           '0.5 sind negativ?',
                 'correct_answer': '3',
                 'accepted_answers': ['3 Zahlen', '3 negative Zahlen', '3 von 7'],
                 'explanation': 'Negativ sind $-5$, $-0.2$ und $-\\frac{1}{3}$, also 3 Zahlen; 0 '
                                'ist nicht negativ.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'How many of the seven numbers $-5$, 0, 3, '
                                                   '$-0.2$, 8, $-\\frac{1}{3}$, 0.5 are negative?',
                                         'accepted_answers': ['3 numbers',
                                                              '3 negative numbers',
                                                              '3 out of 7',
                                                              '3 of 7']},
                                  'fr': {'prompt': 'Parmi les sept nombres $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5, combien sont strictement '
                                                   'négatifs\xa0?',
                                         'accepted_answers': ['3 nombres',
                                                              '3 nombres négatifs',
                                                              '3 sur 7']},
                                  'it': {'prompt': 'Quanti dei sette numeri $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5 sono negativi?',
                                         'accepted_answers': ['3 numeri',
                                                              '3 numeri negativi',
                                                              '3 su 7']}}},
 'kb-m-131-q5': {'prompt': 'Strecke, gleichseitiges Dreieck, allgemeines Parallelogramm, Kreis, '
                           'gleichschenkliges Trapez, Quadrat: Wie viele dieser Figuren sind '
                           'achsensymmetrisch? (Gib eine Zahl ein)',
                 'correct_answer': '5',
                 'explanation': 'Ein (allgemeines) Parallelogramm ist nicht achsensymmetrisch, die '
                                'übrigen 5 schon.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Segment, equilateral triangle, general '
                                                   'parallelogram, circle, isosceles trapezium, '
                                                   'square: how many of these figures are '
                                                   'line-symmetric? (Enter a number)'},
                                  'fr': {'prompt': 'Segment, triangle équilatéral, parallélogramme '
                                                   'quelconque, cercle, trapèze isocèle, carré\xa0'
                                                   ': combien de ces figures ont un axe de '
                                                   'symétrie\xa0? (Écris un nombre)'},
                                  'it': {'prompt': 'Segmento, triangolo equilatero, '
                                                   'parallelogramma generico, cerchio, trapezio '
                                                   'isoscele, quadrato: quante di queste figure '
                                                   'hanno un asse di simmetria? (Scrivi un '
                                                   'numero)'}}},
 'kb-m-110-q2': {'prompt': 'Fünf Dreiecke haben die Seitenlängen: (1) 3, 3, 3; (2) 3, 3, 4; (3) 5, '
                           '5, 5; (4) 2, 3, 4; (5) 6, 6, 6. Wie viele davon sind gleichseitig?',
                 'correct_answer': '3',
                 'accepted_answers': ['drei'],
                 'explanation': 'Gleichseitig ist ein Dreieck mit drei gleich langen Seiten, also '
                                '(1), (3) und (5): insgesamt 3.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Five triangles have the side lengths: (1) 3, '
                                                   '3, 3; (2) 3, 3, 4; (3) 5, 5, 5; (4) 2, 3, 4; '
                                                   '(5) 6, 6, 6. How many of them are equilateral?',
                                         'accepted_answers': ['three']},
                                  'fr': {'prompt': 'Cinq triangles ont pour longueurs de côtés\xa0'
                                                   ': (1) 3, 3, 3\xa0; (2) 3, 3, 4\xa0; (3) 5, 5, '
                                                   '5\xa0; (4) 2, 3, 4\xa0; (5) 6, 6, 6. Combien '
                                                   "d'entre eux sont équilatéraux\xa0?",
                                         'accepted_answers': ['trois']},
                                  'it': {'prompt': 'Cinque triangoli hanno i lati lunghi: (1) 3, '
                                                   '3, 3; (2) 3, 3, 4; (3) 5, 5, 5; (4) 2, 3, 4; '
                                                   '(5) 6, 6, 6. Quanti di essi sono equilateri?',
                                         'accepted_answers': ['tre']}}},
 'kb-m-071-q4': {'prompt': 'Aussagen: (1) Scheitelwinkel sind gleich gross; (2) gleich grosse '
                           'Winkel sind Scheitelwinkel; (3) sind zwei Geraden parallel, so '
                           'ergänzen sich Nachbarwinkel zu 180°; (4) Stufenwinkel sind gleich '
                           'gross. Wie viele davon sind wahr?',
                 'correct_answer': '2',
                 'explanation': '(1) wahr; (2) falsch (zum Beispiel zwei rechte Winkel); (3) wahr; '
                                '(4) falsch (Stufenwinkel sind nur bei parallelen Geraden gleich '
                                'gross). Es sind 2 wahre Aussagen.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Statements: (1) Vertically opposite angles are '
                                                   'equal; (2) equal angles are vertically '
                                                   'opposite angles; (3) if two lines are '
                                                   'parallel, co-interior angles are '
                                                   'supplementary; (4) corresponding angles are '
                                                   'equal. How many of them are true?'},
                                  'fr': {'prompt': 'Propositions\xa0: (1) des angles opposés par '
                                                   'le sommet sont égaux\xa0; (2) des angles égaux '
                                                   'sont opposés par le sommet\xa0; (3) si deux '
                                                   'droites sont parallèles, les angles intérieurs '
                                                   'du même côté sont supplémentaires\xa0; (4) des '
                                                   'angles correspondants sont égaux. Combien sont '
                                                   'vraies\xa0?'},
                                  'it': {'prompt': 'Proposizioni: (1) gli angoli opposti al '
                                                   'vertice sono uguali; (2) angoli uguali sono '
                                                   'opposti al vertice; (3) se due rette sono '
                                                   'parallele, gli angoli coniugati interni sono '
                                                   'supplementari; (4) gli angoli corrispondenti '
                                                   'sono uguali. Quante sono vere?'}}},
 'kb-m-h026-q3': {'prompt': 'Der Preis eines Artikels ist höchstens 20 Fr. und mindestens 12 Fr. '
                            'Wie viele ganzzahlige Frankenpreise sind möglich?',
                  'correct_answer': '9',
                  'accepted_answers': ['9 Preise'],
                  'explanation': 'Von 12 bis 20 gibt es 9 ganze Zahlen.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The price of an item is at most CHF 20 and at '
                                                    'least CHF 12. How many whole-franc prices are '
                                                    'possible?',
                                          'accepted_answers': ['9 prices']},
                                   'fr': {'prompt': "Le prix d'un article est d'au plus 20 CHF et "
                                                    "d'au moins 12 CHF. Combien de prix entiers en "
                                                    'francs sont possibles\xa0?',
                                          'accepted_answers': ['9 prix']},
                                   'it': {'prompt': 'Il prezzo di un articolo è al massimo 20 CHF '
                                                    'e almeno 12 CHF. Quanti prezzi interi in '
                                                    'franchi sono possibili?',
                                          'accepted_answers': ['9 prezzi']}}},
 'kb-m-077-q3': {'prompt': 'Gegeben sind die Zahlen 3.14; $\\sqrt{5}$; $-\\pi$; 0.1010010001… '
                           '(zwischen zwei aufeinanderfolgenden Einsen steht jeweils eine Null '
                           'mehr); $\\sqrt{16}$; $\\frac{22}{7}$; $\\sqrt[3]{8}$. Wie viele davon '
                           'sind irrational?',
                 'correct_answer': '3',
                 'accepted_answers': ['3 irrationale Zahlen', '3 Zahlen'],
                 'explanation': '$\\sqrt{5}$, $-\\pi$ und 0.1010010001… (unendlich, nicht '
                                'periodisch) sind irrational; 3.14, $\\sqrt{16} = 4$, '
                                '$\\frac{22}{7}$ und $\\sqrt[3]{8} = 2$ sind rational. Es sind 3.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given the numbers 3.14; $\\sqrt{5}$; $-\\pi$; '
                                                   '0.1010010001… (one more 0 between each pair of '
                                                   'consecutive 1s); $\\sqrt{16}$; '
                                                   '$\\frac{22}{7}$; $\\sqrt[3]{8}$. How many of '
                                                   'them are irrational?',
                                         'accepted_answers': ['3 irrational numbers', '3 numbers']},
                                  'fr': {'prompt': 'On donne les nombres 3.14\xa0; $\\sqrt{5}$\xa0'
                                                   '; $-\\pi$\xa0; 0.1010010001… (un 0 de plus à '
                                                   'chaque fois entre deux 1 consécutifs)\xa0; '
                                                   '$\\sqrt{16}$\xa0; $\\frac{22}{7}$\xa0; '
                                                   '$\\sqrt[3]{8}$. Combien sont irrationnels\xa0?',
                                         'accepted_answers': ['3 nombres irrationnels',
                                                              '3 nombres']},
                                  'it': {'prompt': 'Sono dati i numeri 3.14; $\\sqrt{5}$; $-\\pi$; '
                                                   "0.1010010001… (tra due 1 consecutivi c'è ogni "
                                                   'volta uno 0 in più); $\\sqrt{16}$; '
                                                   '$\\frac{22}{7}$; $\\sqrt[3]{8}$. Quanti sono '
                                                   'irrazionali?',
                                         'accepted_answers': ['3 numeri irrazionali',
                                                              '3 numeri']}}},
 'zap-stoa-zap1-2020-3-v1': {'prompt': 'Ein Schulhaus teilt seine 144 Schülerinnen und Schüler für '
                                       'den Sporttag in gleich grosse Gruppen ein. Jede Gruppe '
                                       'soll mindestens 7 und höchstens 20 Kinder umfassen. Wie '
                                       'viele verschiedene Gruppengrössen sind möglich?',
                             'correct_answer': '5',
                             'accepted_answers': ['5 Möglichkeiten', '5 Gruppengrössen'],
                             'explanation': 'Die Gruppengrösse muss ein Teiler von 144 sein.\n'
                                            'Teiler zwischen 7 und 20: 8, 9, 12, 16, 18 (mit 18, '
                                            '16, 12, 9, 8 Gruppen).\n'
                                            'Das sind 5 Möglichkeiten.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Ein Schulhaus teilt seine 144 '
                                                               'Schülerinnen und Schüler für den '
                                                               'Sporttag in gleich grosse Gruppen '
                                                               'ein. Jede Gruppe soll mindestens 7 '
                                                               'und höchstens 20 Kinder umfassen. '
                                                               'Wie viele verschiedene '
                                                               'Gruppengrössen sind möglich?',
                                                     'accepted_answers': ['5 Möglichkeiten',
                                                                          '5 Gruppengrössen']},
                                              'en': {'prompt': 'A school divides its 144 pupils '
                                                               'into groups of equal size for '
                                                               'sports day. Each group should have '
                                                               'at least 7 and at most 20 '
                                                               'children. How many different group '
                                                               'sizes are possible?',
                                                     'accepted_answers': ['5 possibilities',
                                                                          '5 group sizes']},
                                              'fr': {'prompt': 'Une école répartit ses 144 élèves '
                                                               'en groupes de même taille pour la '
                                                               'journée sportive. Chaque groupe '
                                                               'doit compter au moins 7 et au plus '
                                                               '20 enfants. Combien de tailles de '
                                                               'groupe différentes sont '
                                                               'possibles\xa0?',
                                                     'accepted_answers': ['5 possibilités',
                                                                          '5 tailles',
                                                                          '5 tailles de groupe']},
                                              'it': {'prompt': 'Una scuola suddivide i suoi 144 '
                                                               'allievi in gruppi della stessa '
                                                               'grandezza per la giornata '
                                                               'sportiva. Ogni gruppo deve '
                                                               'comprendere almeno 7 e al massimo '
                                                               '20 bambini. Quante diverse '
                                                               'grandezze di gruppo sono '
                                                               'possibili?',
                                                     'accepted_answers': ['5 possibilità',
                                                                          '5 grandezze',
                                                                          '5 dimensioni di '
                                                                          'gruppo']}}},
 'kb-m-p061-q2': {'prompt': 'Wie viele Sekunden sind 2 Minuten?',
                  'correct_answer': '120',
                  'accepted_answers': ['120 s', '120 Sekunden', '120 sek', '120 sec'],
                  'explanation': '$1\\,\\text{min} = 60$ s, $2\\,\\text{min} = 120$ s.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many seconds are in 2 minutes?',
                                          'accepted_answers': ['120 seconds']},
                                   'fr': {'prompt': 'Combien de secondes y a-t-il dans 2 '
                                                    'minutes\xa0?',
                                          'accepted_answers': ['120 secondes']},
                                   'it': {'prompt': 'Quanti secondi ci sono in 2 minuti?',
                                          'accepted_answers': ['120 secondi']}}},
 'kb-m-262-q3': {'prompt': '$PA$ berührt den Kreis um $O$ im Punkt $A$, $\\angle AOP=65^{\\circ}$. '
                           'Berechne $\\angle P$ (in Grad).',
                 'correct_answer': '25',
                 'accepted_answers': ['25°'],
                 'explanation': '$\\angle OAP=90^{\\circ}$, also $\\angle '
                                'P=90^{\\circ}-65^{\\circ}=25^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$PA$ is tangent to the circle with centre $O$ '
                                                   'at $A$, $\\angle AOP=65^{\\circ}$. Find '
                                                   '$\\angle P$ (in degrees).'},
                                  'fr': {'prompt': '$PA$ est tangente en $A$ au cercle de centre '
                                                   '$O$, $\\angle AOP=65^{\\circ}$. Calcule '
                                                   '$\\angle P$ (en degrés).'},
                                  'it': {'prompt': '$PA$ è tangente in $A$ alla circonferenza di '
                                                   'centro $O$, $\\angle AOP=65^{\\circ}$. Calcola '
                                                   '$\\angle P$ (in gradi).'}}},
 'kb-m-117-q3': {'prompt': 'Im Dreieck $ABC$ liegt der Punkt $D$ auf der Verlängerung von $BC$ '
                           'über $C$ hinaus. Es gilt $\\angle ACD=130^{\\circ}$ und $\\angle '
                           'A=50^{\\circ}$. Wie viele Grad misst $\\angle B$?',
                 'correct_answer': '80',
                 'accepted_answers': ['80°', '80 Grad'],
                 'explanation': '$\\angle ACD$ ist ein Aussenwinkel des Dreiecks $ABC$, also '
                                '$\\angle ACD = \\angle A+\\angle B$ und $\\angle B = '
                                '130^{\\circ}-50^{\\circ} = 80^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In triangle $ABC$, point $D$ lies on the '
                                                   'extension of $BC$ beyond $C$. We have $\\angle '
                                                   'ACD=130^{\\circ}$ and $\\angle A=50^{\\circ}$. '
                                                   'How many degrees is $\\angle B$?'},
                                  'fr': {'prompt': 'Dans le triangle $ABC$, le point $D$ est sur '
                                                   'le prolongement de $BC$ au-delà de $C$. On a '
                                                   '$\\angle ACD=130^{\\circ}$ et $\\angle '
                                                   'A=50^{\\circ}$. Combien de degrés mesure '
                                                   '$\\angle B$\xa0?'},
                                  'it': {'prompt': 'Nel triangolo $ABC$, il punto $D$ sta sul '
                                                   'prolungamento di $BC$ oltre $C$. Si ha '
                                                   '$\\angle ACD=130^{\\circ}$ e $\\angle '
                                                   'A=50^{\\circ}$. Quanti gradi misura $\\angle '
                                                   'B$?'}}},
 'kb-m-069-q5': {'prompt': '$AB\\parallel CD$, die Gerade $EF$ schneidet $AB$ im Punkt $E$ und '
                           '$CD$ im Punkt $F$; die Punkte $B$ und $D$ liegen auf derselben Seite '
                           'von $EF$. $\\angle EFD=70^{\\circ}$, und $EG$ halbiert $\\angle BEF$. '
                           'Wie viele Grad misst $\\angle GEF$?',
                 'correct_answer': '55',
                 'accepted_answers': ['55°', '∠GEF=55°', '∠GEF=55'],
                 'explanation': '$\\angle BEF$ und $\\angle EFD$ sind Nachbarwinkel: $\\angle '
                                'BEF=180^{\\circ}-70^{\\circ}=110^{\\circ}$. $EG$ halbiert '
                                '$\\angle BEF$, also $\\angle GEF=110^{\\circ}:2=55^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$AB\\parallel CD$, and line $EF$ meets $AB$ at '
                                                   '$E$ and $CD$ at $F$; points $B$ and $D$ lie on '
                                                   'the same side of $EF$. $\\angle '
                                                   'EFD=70^{\\circ}$ and $EG$ bisects $\\angle '
                                                   'BEF$. How many degrees is $\\angle GEF$?'},
                                  'fr': {'prompt': '$AB\\parallel CD$, la droite $EF$ coupe $AB$ '
                                                   'en $E$ et $CD$ en $F$\xa0; les points $B$ et '
                                                   '$D$ sont du même côté de $EF$. $\\angle '
                                                   'EFD=70^{\\circ}$ et $EG$ est la bissectrice de '
                                                   '$\\angle BEF$. Combien de degrés mesure '
                                                   '$\\angle GEF$\xa0?'},
                                  'it': {'prompt': '$AB\\parallel CD$, la retta $EF$ interseca '
                                                   '$AB$ in $E$ e $CD$ in $F$; i punti $B$ e $D$ '
                                                   'stanno dalla stessa parte di $EF$. $\\angle '
                                                   'EFD=70^{\\circ}$ ed $EG$ è la bisettrice di '
                                                   '$\\angle BEF$. Quanti gradi misura $\\angle '
                                                   'GEF$?'}}},
 'kb-p-h061-q3': {'prompt': 'Zwei Äquipotentialflächen haben die Potentiale 30 V und $-10$ V. Eine '
                            'positive Ladung von $2\\times 10^{-6}$ C wird von der ersten zur '
                            'zweiten Fläche verschoben. Wie viele J Arbeit verrichtet die '
                            'elektrische Kraft? (nur Zahl)',
                  'correct_answer': '0.00008',
                  'accepted_answers': ['0.00008 J',
                                       '8×10⁻⁵',
                                       '8×10⁻⁵ J',
                                       '8*10^-5',
                                       '8*10^-5 J',
                                       '8e-5',
                                       '8×10^-5',
                                       '8·10⁻⁵',
                                       '8×10^-5 J'],
                  'explanation': '$U = 30 - (-10) = 40$ V, $W = qU = 2\\times 10^{-6} \\times 40 = '
                                 '8\\times 10^{-5}\\,\\text{J} = 0.00008$ J. Wer die Spannung als '
                                 '$30 - 10 = 20$ V berechnet, erhält fälschlich $4\\times 10^{-5}$ '
                                 'J.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two equipotential surfaces are at 30 V and '
                                                    '$-10$ V. A positive charge of $2\\times '
                                                    '10^{-6}$ C is moved from the first surface to '
                                                    'the second. How many J of work does the '
                                                    'electric force do? (number only)'},
                                   'fr': {'prompt': 'Deux surfaces équipotentielles sont aux '
                                                    'potentiels 30 V et $-10$ V. Une charge '
                                                    'positive de $2\\times 10^{-6}$ C passe de la '
                                                    'première à la seconde. Combien de J de '
                                                    'travail la force électrique fournit-elle\xa0? '
                                                    '(nombre seulement)'},
                                   'it': {'prompt': 'Due superfici equipotenziali hanno potenziali '
                                                    '30 V e $-10$ V. Una carica positiva di '
                                                    '$2\\times 10^{-6}$ C passa dalla prima alla '
                                                    'seconda. Quanti J di lavoro compie la forza '
                                                    'elettrica? (solo il numero)'}}},
 'kb-p-h058-q4': {'prompt': 'In einem homogenen Feld der Feldstärke $E = 2\\times 10^{3}$ N/C wird '
                            'eine Punktladung $q = -5\\times 10^{-6}$ C um 0.2 m in Richtung der '
                            'Feldlinien verschoben. Um wie viele J ändert sich ihre potentielle '
                            'Energie? (Zunahme positiv, Abnahme negativ; nur Zahl)',
                  'correct_answer': '0.002',
                  'accepted_answers': ['0.002 J',
                                       '2e-3',
                                       '2×10⁻³',
                                       '2*10^-3',
                                       '2×10⁻³ J',
                                       '2*10^-3 J',
                                       '2×10^-3',
                                       '2·10⁻³',
                                       '2×10^-3 J'],
                  'explanation': 'Auf eine negative Ladung wirkt die Kraft entgegen den '
                                 'Feldlinien; beim Verschieben in Feldrichtung verrichtet die '
                                 'Feldkraft negative Arbeit vom Betrag $W = |q|\\cdot E\\cdot d = '
                                 '5\\times 10^{-6} \\times 2\\times 10^{3} \\times 0.2 = 2\\times '
                                 '10^{-3}$ J. Die potentielle Energie nimmt also um 0.002 J zu, '
                                 'die Antwort ist $+0.002$. Wer meint, die Kraft verrichte '
                                 'positive Arbeit, erhält fälschlich $-0.002$.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'In a uniform field of strength $E = 2\\times '
                                                    '10^{3}$ N/C, a point charge $q = -5\\times '
                                                    '10^{-6}$ C is moved 0.2 m in the direction of '
                                                    'the field lines. By how many J does its '
                                                    'potential energy change? (increase positive, '
                                                    'decrease negative; number only)',
                                          'accepted_answers': ['+0.002',
                                                               '0.002 J',
                                                               '2e-3',
                                                               '2×10⁻³',
                                                               '2*10^-3']},
                                   'fr': {'prompt': "Dans un champ uniforme d'intensité $E = "
                                                    '2\\times 10^{3}$ N/C, on déplace une charge '
                                                    'ponctuelle $q = -5\\times 10^{-6}$ C de 0.2 m '
                                                    'dans le sens des lignes de champ. De combien '
                                                    'de J son énergie potentielle varie-t-elle\xa0'
                                                    '? (augmentation positive, diminution '
                                                    'négative\xa0; nombre seulement)',
                                          'accepted_answers': ['+0.002',
                                                               '0.002 J',
                                                               '2e-3',
                                                               '2×10⁻³',
                                                               '2*10^-3']},
                                   'it': {'prompt': 'In un campo uniforme di intensità $E = '
                                                    '2\\times 10^{3}$ N/C una carica puntiforme $q '
                                                    '= -5\\times 10^{-6}$ C viene spostata di 0.2 '
                                                    'm nel verso delle linee di campo. Di quanti J '
                                                    'varia la sua energia potenziale? (aumento '
                                                    'positivo, diminuzione negativa; solo il '
                                                    'numero)',
                                          'accepted_answers': ['+0.002',
                                                               '0.002 J',
                                                               '2e-3',
                                                               '2×10⁻³',
                                                               '2*10^-3']}}},
 'kb-p-h117-q3': {'prompt': 'Ein Laserpuls wird zum Mond geschickt. Vom Aussenden bis zum Empfang '
                            'des reflektierten Pulses vergehen 2.56 s. Mit der '
                            'Lichtgeschwindigkeit $3.0\\times 10^{8}$ m/s: Wie viele km beträgt '
                            'die Entfernung Erde-Mond etwa? (nur Zahl)',
                  'correct_answer': '384000',
                  'accepted_answers': ['384000 km',
                                       '384 000',
                                       '384 000 km',
                                       '3.84×10^5',
                                       '3.84*10^5',
                                       '3.84×10^5 km',
                                       '3.84×10⁵',
                                       '3.84×10⁵ km',
                                       '3.84*10^5 km'],
                  'explanation': 'Das Licht legt den Weg hin und zurück zurück, die einfache '
                                 'Strecke ist $s = \\frac{ct}{2} = 3.0\\times 10^{8} \\times 2.56 '
                                 ': 2 = 3.84\\times 10^{8}\\,\\text{m} = 384\\,000$ km. Wer nicht '
                                 'durch 2 teilt, erhält 768\u202f000 km; wer nicht in km '
                                 'umrechnet, liegt um den Faktor 1000 daneben.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A laser pulse is sent to the Moon. The time '
                                                    'from emission until the reflected pulse is '
                                                    'received is 2.56 s. Taking the speed of light '
                                                    'as $3.0\\times 10^{8}$ m/s, roughly how many '
                                                    'km is the Earth-Moon distance? (number only)'},
                                   'fr': {'prompt': 'On envoie une impulsion laser vers la Lune. '
                                                    "Entre l'émission et la réception de "
                                                    "l'impulsion réfléchie, il s'écoule 2.56 s. "
                                                    'Avec une vitesse de la lumière de $3.0\\times '
                                                    '10^{8}$ m/s, combien de km mesure environ la '
                                                    'distance Terre-Lune\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un impulso laser viene inviato verso la Luna. '
                                                    "Dall'emissione alla ricezione dell'impulso "
                                                    'riflesso passano 2.56 s. Con una velocità '
                                                    'della luce di $3.0\\times 10^{8}$ m/s, quanti '
                                                    'km misura circa la distanza Terra-Luna? (solo '
                                                    'il numero)'}}},
 'kb-p-h049-q3': {'prompt': 'Ein Auto mit der Masse 1000 kg beschleunigt von 36 km/h auf 72 km/h. '
                            'Um wie viele J nimmt seine kinetische Energie zu? (nur Zahl)',
                  'correct_answer': '150000',
                  'accepted_answers': ['150000 J', '150 000', '150 000 J'],
                  'explanation': 'Zuerst umrechnen: $36\\,\\text{km/h} = 10$ m/s, '
                                 '$72\\,\\text{km/h} = 20$ m/s. $\\Delta E_{k} = '
                                 '\\tfrac{1}{2}m(v_{2}^{2} - v_{1}^{2}) = 0.5 \\times 1000 \\times '
                                 '(400 - 100) = 150\\,000$ J. Wer mit der '
                                 'Geschwindigkeitsdifferenz 10 m/s rechnet, erhält 50\u202f000 J.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A car of mass 1000 kg speeds up from 36 km/h '
                                                    'to 72 km/h. By how many J does its kinetic '
                                                    'energy increase? (number only)'},
                                   'fr': {'prompt': 'Une voiture de masse 1000 kg accélère de 36 '
                                                    'km/h à 72 km/h. De combien de J son énergie '
                                                    'cinétique augmente-t-elle\xa0? (nombre '
                                                    'seulement)'},
                                   'it': {'prompt': "Un'auto di massa 1000 kg accelera da 36 km/h "
                                                    'a 72 km/h. Di quanti J aumenta la sua energia '
                                                    'cinetica? (solo il numero)'}}},
 'kb-m-h125-q2': {'prompt': 'Schicht $A$ hat 30 Personen, Schicht $B$ 70 Personen. Die '
                            'geschichtete Stichprobe soll insgesamt 20 Personen umfassen. Wie '
                            'viele davon werden aus Schicht $B$ gezogen?',
                  'correct_answer': '14',
                  'accepted_answers': ['B=14'],
                  'explanation': 'Schicht $B$ umfasst 70 von 100 Personen, also 70 %. 70 % von 20 '
                                 'sind 14.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Stratum $A$ has 30 people and stratum $B$ has '
                                                    '70. The stratified sample is to contain 20 '
                                                    'people in total. How many of them are drawn '
                                                    'from stratum $B$?'},
                                   'fr': {'prompt': 'La strate $A$ compte 30 personnes et la '
                                                    "strate $B$ 70. L'échantillon stratifié doit "
                                                    "compter 20 personnes en tout. Combien d'entre "
                                                    'elles tire-t-on dans la strate $B$\xa0?'},
                                   'it': {'prompt': 'Lo strato $A$ conta 30 persone e lo strato '
                                                    '$B$ 70. Il campione stratificato deve contare '
                                                    '20 persone in tutto. Quante di esse si '
                                                    'estraggono dallo strato $B$?'}}},
 'kb-m-284-q3': {'prompt': 'Du wirfst einen normalen Würfel. Betrachte vier Ereignisse: ① '
                           'Augenzahl grösser als 6; ② Augenzahl kleiner als 7; ③ Augenzahl 3; ④ '
                           'Augenzahl gerade. Wie viele davon sind möglich, aber nicht sicher?',
                 'correct_answer': '2',
                 'explanation': '① kann nie eintreten (unmöglich), ② tritt sicher ein. ③ und ④ '
                                'können eintreten oder nicht, sie sind möglich, aber nicht sicher: '
                                'zusammen 2.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You roll an ordinary die. Consider four '
                                                   'events: ① score greater than 6; ② score less '
                                                   'than 7; ③ score is 3; ④ score is even. How '
                                                   'many of them are possible but not certain?'},
                                  'fr': {'prompt': 'Tu lances un dé ordinaire. Considère quatre '
                                                   'événements\xa0: ① résultat supérieur à 6\xa0; '
                                                   '② résultat inférieur à 7\xa0; ③ résultat égal '
                                                   'à 3\xa0; ④ résultat pair. Combien sont '
                                                   'possibles, mais pas certains\xa0?'},
                                  'it': {'prompt': 'Lanci un dado normale. Considera quattro '
                                                   'eventi: ① numero maggiore di 6; ② numero '
                                                   'minore di 7; ③ esce il 3; ④ numero pari. '
                                                   'Quanti di questi sono possibili, ma non '
                                                   'certi?'}}},
 'kb-m-p103-q2': {'prompt': 'Zwei Geraden stehen senkrecht zueinander und bilden 4 Winkel. Wie '
                            'viele davon sind rechte Winkel?',
                  'correct_answer': '4',
                  'accepted_answers': ['alle 4'],
                  'explanation': 'Stehen zwei Geraden senkrecht zueinander, sind alle 4 Winkel '
                                 'rechte Winkel.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Two lines are perpendicular and form 4 '
                                                    'angles. How many of these 4 angles are right '
                                                    'angles?',
                                          'accepted_answers': ['all 4']},
                                   'fr': {'prompt': 'Deux droites perpendiculaires forment 4 '
                                                    'angles. Combien de ces 4 angles sont '
                                                    'droits\xa0?',
                                          'accepted_answers': ['tous les 4']},
                                   'it': {'prompt': 'Due rette perpendicolari formano 4 angoli. '
                                                    'Quanti di questi 4 angoli sono retti?',
                                          'accepted_answers': ['tutti e 4']}}},
 'kb-m-150-q3': {'prompt': 'Vier Umformungen: (1) $(b+2)(b-2)=b^{2}-4$; (2) '
                           '$b^{2}+6b+9=(b+3)^{2}$; (3) $b^{2}-b-6=b(b-1)-6$; (4) '
                           '$3b^{2}+6b=3b(b+2)$. Wie viele davon sind Faktorisierungen? (Gib eine '
                           'Zahl ein.)',
                 'correct_answer': '2',
                 'explanation': '(2) und (4) schreiben ein Polynom als Produkt von Polynomen, das '
                                'sind Faktorisierungen; (1) ist Ausmultiplizieren, bei (3) steht '
                                'rechts kein Produkt.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Four steps: (1) $(b+2)(b-2)=b^{2}-4$; (2) '
                                                   '$b^{2}+6b+9=(b+3)^{2}$; (3) '
                                                   '$b^{2}-b-6=b(b-1)-6$; (4) $3b^{2}+6b=3b(b+2)$. '
                                                   'How many of them are factorisations? (Enter a '
                                                   'number.)'},
                                  'fr': {'prompt': 'Quatre transformations\xa0: (1) '
                                                   '$(b+2)(b-2)=b^{2}-4$\xa0; (2) '
                                                   '$b^{2}+6b+9=(b+3)^{2}$\xa0; (3) '
                                                   '$b^{2}-b-6=b(b-1)-6$\xa0; (4) '
                                                   '$3b^{2}+6b=3b(b+2)$. Combien sont des '
                                                   'factorisations\xa0? (Donne un nombre.)'},
                                  'it': {'prompt': 'Quattro trasformazioni: (1) '
                                                   '$(b+2)(b-2)=b^{2}-4$; (2) '
                                                   '$b^{2}+6b+9=(b+3)^{2}$; (3) '
                                                   '$b^{2}-b-6=b(b-1)-6$; (4) $3b^{2}+6b=3b(b+2)$. '
                                                   'Quante sono scomposizioni in fattori? (Scrivi '
                                                   'un numero.)'}}},
 'kb-m-p143-q1': {'prompt': 'Gegeben sind 4 Ausdrücke: (1) $x + 3 = 8$, (2) $5 + 2 = 7$, (3) $x - '
                            '4 > 1$, (4) $9 - x = 2$. Wie viele davon sind Gleichungen mit einer '
                            'Unbekannten?',
                  'correct_answer': '2',
                  'accepted_answers': ['2 Gleichungen', 'zwei'],
                  'explanation': 'Gesucht sind Gleichheiten mit einer Unbekannten: (1) und (4); '
                                 '(2) hat keine Unbekannte, (3) ist keine Gleichheit.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Here are 4 expressions: (1) $x + 3 = 8$, (2) '
                                                    '$5 + 2 = 7$, (3) $x - 4 > 1$, (4) $9 - x = '
                                                    '2$. How many of them are equations with an '
                                                    'unknown?',
                                          'accepted_answers': ['2 equations', 'two']},
                                   'fr': {'prompt': 'Voici 4 expressions\xa0: (1) $x + 3 = 8$, (2) '
                                                    '$5 + 2 = 7$, (3) $x - 4 > 1$, (4) $9 - x = '
                                                    "2$. Combien d'entre elles sont des équations "
                                                    'avec une inconnue\xa0?',
                                          'accepted_answers': ['2 équations', 'deux']},
                                   'it': {'prompt': 'Ecco 4 espressioni: (1) $x + 3 = 8$, (2) $5 + '
                                                    '2 = 7$, (3) $x - 4 > 1$, (4) $9 - x = 2$. '
                                                    'Quante di queste sono equazioni con '
                                                    "un'incognita?",
                                          'accepted_answers': ['2 equazioni', 'due']}}},
 'kb-m-026-q4': {'prompt': 'Gegeben sind 6 Ausdrücke: (1) $2a+1$, (2) $x=3$, (3) 5, (4) $a-b>0$, '
                           '(5) $\\frac{m}{n}$, (6) $k$. Wie viele davon sind Terme?',
                 'correct_answer': '4',
                 'accepted_answers': ['4 Terme'],
                 'explanation': 'Auch eine einzelne Zahl oder ein einzelner Buchstabe ist ein '
                                'Term. (1), (3), (5) und (6) sind Terme; (2) enthält ein '
                                'Gleichheitszeichen und (4) ein Ungleichheitszeichen, sie sind '
                                'keine Terme. Das sind 4.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Here are 6 expressions: (1) $2a+1$, (2) $x=3$, '
                                                   '(3) 5, (4) $a-b>0$, (5) $\\frac{m}{n}$, (6) '
                                                   '$k$. How many of them are algebraic '
                                                   'expressions?',
                                         'accepted_answers': ['4 terms',
                                                              '4 algebraic expressions',
                                                              '4 expressions']},
                                  'fr': {'prompt': 'Voici 6 écritures\xa0: (1) $2a+1$, (2) $x=3$, '
                                                   '(3) 5, (4) $a-b>0$, (5) $\\frac{m}{n}$, (6) '
                                                   "$k$. Combien d'entre elles sont des "
                                                   'expressions algébriques\xa0?',
                                         'accepted_answers': ['4 termes',
                                                              '4 expressions algébriques',
                                                              '4 expressions']},
                                  'it': {'prompt': 'Ecco 6 scritture: (1) $2a+1$, (2) $x=3$, (3) '
                                                   '5, (4) $a-b>0$, (5) $\\frac{m}{n}$, (6) $k$. '
                                                   'Quante di esse sono espressioni algebriche?',
                                         'accepted_answers': ['4 termini',
                                                              '4 espressioni algebriche',
                                                              '4 espressioni']}}},
 'kb-m-024-q3': {'prompt': 'Rechne die Binärzahl 1101 in eine Zahl im Zehnersystem um.',
                 'correct_answer': '13',
                 'explanation': '1101 (binär) $= 1\\times 2^{3} + 1\\times 2^{2} + 0\\times 2 + 1 '
                                '= 8 + 4 + 0 + 1 = 13$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Convert the binary number 1101 to a number in '
                                                   'base 10.'},
                                  'fr': {'prompt': 'Convertis le nombre binaire 1101 en nombre en '
                                                   'base 10.'},
                                  'it': {'prompt': 'Converti il numero binario 1101 in un numero '
                                                   'in base 10.'}}},
 'kb-m-h138-q3': {'prompt': 'Das Gegenereignis hat die Wahrscheinlichkeit $\\frac{1}{5}$. Wie '
                            'gross ist die Wahrscheinlichkeit des ursprünglichen Ereignisses?',
                  'correct_answer': '4/5',
                  'accepted_answers': ['0.8', '80%', '80 %'],
                  'explanation': 'Die Wahrscheinlichkeiten eines Ereignisses und seines '
                                 'Gegenereignisses ergeben zusammen 1, also $\\frac{4}{5}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The complementary event has probability '
                                                    '$\\frac{1}{5}$. What is the probability of '
                                                    'the original event?'},
                                   'fr': {'prompt': "L'événement contraire a une probabilité de "
                                                    '$\\frac{1}{5}$. Quelle est la probabilité de '
                                                    "l'événement initial\xa0?"},
                                   'it': {'prompt': "L'evento contrario ha probabilità "
                                                    '$\\frac{1}{5}$. Qual è la probabilità '
                                                    "dell'evento originale?"}}},
 'kb-m-p198-q1': {'prompt': '40% einer Zahl sind 20. Wie heisst die Zahl?',
                  'correct_answer': '50',
                  'explanation': '40% sind 20, also sind 10% gleich 5 und 100% gleich 50. Oder: '
                                 '$20 : 0.4 = 50$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '40% of a number is 20. What is the number?'},
                                   'fr': {'prompt': "40% d'un nombre font 20. Quel est ce "
                                                    'nombre\xa0?'},
                                   'it': {'prompt': 'Il 40% di un numero è 20. Qual è il '
                                                    'numero?'}}},
 'kb-m-p198-q3': {'prompt': 'Du hast 25% eines Buches gelesen, das sind genau 40 Seiten. Wie viele '
                            'Seiten hat das Buch?',
                  'correct_answer': '160',
                  'accepted_answers': ['160 Seiten'],
                  'explanation': '25% sind ein Viertel des Buches. Ein Viertel sind 40 Seiten, '
                                 'also hat das Buch $4 \\cdot 40 = 160$ Seiten.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'You have read 25% of a book, which is exactly '
                                                    '40 pages. How many pages does the book have?',
                                          'accepted_answers': ['160 pages']},
                                   'fr': {'prompt': "Tu as lu 25% d'un livre, soit exactement 40 "
                                                    'pages. Combien de pages a le livre\xa0?',
                                          'accepted_answers': ['160 pages']},
                                   'it': {'prompt': 'Hai letto il 25% di un libro, cioè '
                                                    'esattamente 40 pagine. Quante pagine ha il '
                                                    'libro?',
                                          'accepted_answers': ['160 pagine']}}},
 'kb-m-h062-q1': {'prompt': 'Berechne $\\sin^{2}30^{\\circ}+\\cos^{2}30^{\\circ}$.',
                  'correct_answer': '1',
                  'explanation': 'Für denselben Winkel ist die Summe aus Sinusquadrat und '
                                 'Kosinusquadrat immer 1.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Find '
                                                    '$\\sin^{2}30^{\\circ}+\\cos^{2}30^{\\circ}$.'},
                                   'fr': {'prompt': 'Calcule '
                                                    '$\\sin^{2}30^{\\circ}+\\cos^{2}30^{\\circ}$.'},
                                   'it': {'prompt': 'Calcola '
                                                    '$\\sin^{2}30^{\\circ}+\\cos^{2}30^{\\circ}$.'}}},
 'kb-p-h099-q3': {'prompt': 'Die Auslenkung einer harmonischen Schwingung ist $x = 8 \\sin '
                            '\\left(\\pi t + \\frac{\\pi}{6}\\right)$ cm. Wie gross ist die '
                            'Auslenkung bei $t = 1$ s in cm? (Nur den Zahlenwert angeben; die '
                            'negative Richtung mit einer negativen Zahl.)',
                  'correct_answer': '-4',
                  'accepted_answers': ['-4 cm'],
                  'explanation': 'Phase $\\pi \\cdot 1 + \\frac{\\pi}{6} = \\frac{7\\pi}{6}$, '
                                 '$\\sin \\left(\\frac{7\\pi}{6}\\right) = -\\frac{1}{2}$, $x = 8 '
                                 '\\times \\left(-\\frac{1}{2}\\right) = -4$ cm: Der schwingende '
                                 'Körper befindet sich in diesem Moment auf der negativen Seite '
                                 'der Gleichgewichtslage.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'The displacement of a simple harmonic motion '
                                                    'is $x = 8 \\sin \\left(\\pi t + '
                                                    '\\frac{\\pi}{6}\\right)$ cm. What is the '
                                                    'displacement at $t = 1$ s, in cm? (Enter the '
                                                    'number only; use a negative number for the '
                                                    'negative direction.)'},
                                   'fr': {'prompt': "L'élongation d'un mouvement harmonique est $x "
                                                    '= 8 \\sin \\left(\\pi t + '
                                                    '\\frac{\\pi}{6}\\right)$ cm. Quelle est '
                                                    "l'élongation à $t = 1$ s, en cm\xa0? (Indique "
                                                    'seulement la valeur numérique\xa0; le sens '
                                                    'négatif par un nombre négatif.)'},
                                   'it': {'prompt': 'Lo spostamento di un moto armonico è $x = 8 '
                                                    '\\sin \\left(\\pi t + '
                                                    '\\frac{\\pi}{6}\\right)$ cm. Quanto vale lo '
                                                    'spostamento a $t = 1$ s, in cm? (Indica solo '
                                                    'il valore numerico; il verso negativo con un '
                                                    'numero negativo.)'}}},
 'kb-p-h086-q3': {'prompt': 'Ein homogenes Magnetfeld hat die Flussdichte 0.4 T. Die Fläche einer '
                            'Spule von 0.5 m² bildet mit der Feldrichtung einen Winkel von 30°. '
                            'Wie gross ist der magnetische Fluss durch die Spule in Wb? ($\\sin '
                            '30^{\\circ} = 0.5$, nur den Zahlenwert)',
                  'correct_answer': '0.1',
                  'accepted_answers': ['0.1 Wb'],
                  'explanation': 'Wirksame Fläche $A_{\\perp} = A \\sin 30^{\\circ} = 0.25$ m², '
                                 '$\\Phi = BA_{\\perp} = 0.4 \\times 0.25 = 0.1$ Wb. Wer '
                                 'fälschlich $\\cos 30^{\\circ}$ nimmt, erhält etwa 0.17 Wb.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A uniform magnetic field has a flux density '
                                                    'of 0.4 T. The plane of a coil of area 0.5 m² '
                                                    'makes an angle of 30° with the field '
                                                    'direction. What is the magnetic flux through '
                                                    'the coil in Wb? ($\\sin 30^{\\circ} = 0.5$, '
                                                    'number only)'},
                                   'fr': {'prompt': 'Un champ magnétique uniforme a une induction '
                                                    "de 0.4 T. Le plan d'une bobine de surface 0.5 "
                                                    'm² fait un angle de 30° avec la direction du '
                                                    'champ. Quel est le flux magnétique à travers '
                                                    'la bobine en Wb\xa0? ($\\sin 30^{\\circ} = '
                                                    '0.5$, valeur numérique seulement)'},
                                   'it': {'prompt': "Un campo magnetico uniforme ha un'induzione "
                                                    'di 0.4 T. Il piano di una bobina di area 0.5 '
                                                    'm² forma un angolo di 30° con la direzione '
                                                    'del campo. Qual è il flusso magnetico '
                                                    'attraverso la bobina in Wb? ($\\sin '
                                                    '30^{\\circ} = 0.5$, solo il valore '
                                                    'numerico)'}}},
 'kb-p-073-q1': {'prompt': 'Ein Widerstand von 5 Ω und einer von 10 Ω sind in Serie geschaltet. '
                           'Wie gross ist der Gesamtwiderstand in Ω? (nur Zahl)',
                 'correct_answer': '15',
                 'accepted_answers': ['15 Ω', '15 Ohm'],
                 'explanation': 'In Serie gilt $R = R_{1} + R_{2} = 15$ Ω.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A 5 Ω resistor and a 10 Ω resistor are '
                                                   'connected in series. What is the total '
                                                   'resistance in Ω? (number only)',
                                         'accepted_answers': ['15 ohms']},
                                  'fr': {'prompt': 'Une résistance de 5 Ω et une de 10 Ω sont '
                                                   'montées en série. Quelle est la résistance '
                                                   'totale en Ω\xa0? (nombre seulement)',
                                         'accepted_answers': ['15 ohms']},
                                  'it': {'prompt': 'Una resistenza da 5 Ω e una da 10 Ω sono '
                                                   'collegate in serie. Qual è la resistenza '
                                                   'totale in Ω? (solo il numero)'}}},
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
                                          'accepted_answers': ['2 ohms']},
                                   'fr': {'prompt': 'Deux résistances de 6 Ω et 3 Ω sont montées '
                                                    'en parallèle. Quelle est la résistance totale '
                                                    'en Ω\xa0? (nombre seulement)',
                                          'accepted_answers': ['2 ohms']},
                                   'it': {'prompt': 'Due resistenze di 6 Ω e 3 Ω sono collegate in '
                                                    'parallelo. Quanto vale la resistenza totale '
                                                    'in Ω? (solo il numero)'}}},
 'kb-p-h135-q3': {'prompt': 'Eine elektrische Leistung $P = 200$ kW wird mit $U = 20$ kV '
                            'übertragen; der Gesamtwiderstand der Leitung ist $R = 10$ Ω. Berechne '
                            'die Verlustleistung in der Leitung. (in W, nur Zahl)',
                  'correct_answer': '1000',
                  'accepted_answers': ['1000 W', '1 kW'],
                  'explanation': '$I = \\frac{P}{U} = 200\\times 10^{3} : 20\\times 10^{3} = 10$ '
                                 'A, $P_{V} = I^{2}R = 10^{2} \\times 10 = 1000$ W. Wer fälschlich '
                                 '$\\frac{U^{2}}{R}$ verwendet, erhält $4\\times 10^{7}$ W: Dabei '
                                 'wird die Übertragungsspannung mit dem Spannungsabfall in der '
                                 'Leitung verwechselt.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A power $P = 200$ kW is transmitted at $U = '
                                                    '20$ kV; the total resistance of the line is '
                                                    '$R = 10$ Ω. Find the power lost in the line. '
                                                    '(in W, number only)'},
                                   'fr': {'prompt': 'Une puissance $P = 200$ kW est transportée '
                                                    'sous $U = 20$ kV\xa0; la résistance totale de '
                                                    'la ligne est $R = 10$ Ω. Calcule la puissance '
                                                    'perdue dans la ligne. (en W, nombre '
                                                    'seulement)'},
                                   'it': {'prompt': 'Una potenza $P = 200$ kW è trasmessa con $U = '
                                                    '20$ kV; la resistenza totale della linea è $R '
                                                    '= 10$ Ω. Calcola la potenza persa nella '
                                                    'linea. (in W, solo il numero)'}}},
 'kb-p-h025-q4': {'prompt': 'Ein Klotz wird mit der Anfangsgeschwindigkeit $v_{0} = 10$ m/s eine '
                            'schiefe Ebene mit dem Neigungswinkel 37° hinaufgestossen. Die '
                            'Gleitreibungszahl beträgt 0.5, $g = 10$ m/s², $\\sin 37^{\\circ} = '
                            '0.6$, $\\cos 37^{\\circ} = 0.8$. Wie viele m gleitet der Klotz '
                            'höchstens die Ebene hinauf? (nur Zahlenwert)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 m'],
                  'explanation': 'Beim Hinaufgleiten zeigt die Reibung die Ebene hinunter: $a = '
                                 'g(\\sin 37^{\\circ} + \\mu \\cos 37^{\\circ}) = 10 \\times (0.6 '
                                 '+ 0.4) = 10$ m/s² (gleichmässig verzögert). Aus $v^{2} = 2ax$ '
                                 'folgt $x = \\frac{10^{2}}{2\\times 10} = 5$ m. Wer die Reibung '
                                 'nach oben ansetzt, erhält $a = 2$ und rechnet falsch.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A block is launched up an incline of 37° with '
                                                    'an initial speed of 10 m/s. The coefficient '
                                                    'of kinetic friction is 0.5, $g = 10$ m/s², '
                                                    '$\\sin 37^{\\circ} = 0.6$, $\\cos 37^{\\circ} '
                                                    '= 0.8$. What is the greatest distance in m '
                                                    'that the block slides up the incline? (number '
                                                    'only)'},
                                   'fr': {'prompt': "Un bloc est lancé vers le haut d'un plan "
                                                    'incliné de 37° avec une vitesse initiale de '
                                                    '10 m/s. Le coefficient de frottement '
                                                    'cinétique vaut 0.5, $g = 10$ m/s², $\\sin '
                                                    '37^{\\circ} = 0.6$, $\\cos 37^{\\circ} = '
                                                    '0.8$. Quelle distance maximale, en m, le bloc '
                                                    'parcourt-il en montant le long du plan\xa0? '
                                                    '(valeur numérique seulement)'},
                                   'it': {'prompt': 'Un blocco viene lanciato su per un piano '
                                                    'inclinato di 37° con una velocità iniziale di '
                                                    '10 m/s. Il coefficiente di attrito dinamico è '
                                                    '0.5, $g = 10$ m/s², $\\sin 37^{\\circ} = '
                                                    '0.6$, $\\cos 37^{\\circ} = 0.8$. Qual è la '
                                                    'distanza massima in m che il blocco percorre '
                                                    'salendo lungo il piano? (solo il valore '
                                                    'numerico)'}}},
 'kb-p-h119-q2': {'prompt': 'Ein Drehspul-Amperemeter schlägt bei 2 mA um 20° aus. Um wie viele '
                            'Grad schlägt es innerhalb des Messbereichs bei 6 mA aus? (nur Zahl)',
                  'correct_answer': '60',
                  'accepted_answers': ['60°', '60 Grad', '60 degrees', '60 degrés', '60 gradi'],
                  'explanation': 'Im Gleichgewicht gilt $NBIA = k\\theta$, der Ausschlag $\\theta$ '
                                 'ist also proportional zur Stromstärke $I$: $\\theta = '
                                 '20^{\\circ} \\times \\frac{6}{2} = 60^{\\circ}$. Wer meint, der '
                                 'Ausschlag sei proportional zum Quadrat der Stromstärke, erhält '
                                 '180°.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A moving-coil ammeter deflects by 20° for a '
                                                    'current of 2 mA. Within its range, by how '
                                                    'many degrees does it deflect for 6 mA? '
                                                    '(number only)',
                                          'accepted_answers': ['60°', '60 degrees']},
                                   'fr': {'prompt': 'Un ampèremètre à cadre mobile dévie de 20° '
                                                    'pour un courant de 2 mA. Dans sa plage de '
                                                    'mesure, de combien de degrés dévie-t-il pour '
                                                    '6 mA\xa0? (nombre seulement)',
                                          'accepted_answers': ['60°', '60 degrés']},
                                   'it': {'prompt': 'Un amperometro a bobina mobile devia di 20° '
                                                    'con una corrente di 2 mA. Entro la sua '
                                                    'portata, di quanti gradi devia con 6 mA? '
                                                    '(solo il numero)',
                                          'accepted_answers': ['60°', '60 gradi']}}},
 'kb-m-216-q2': {'prompt': 'Wie gross ist das zweite Quartil (der Median) der Daten 2, 4, 6, 8?',
                 'correct_answer': '5',
                 'explanation': 'Es sind 4 Werte; der Median ist der Mittelwert der beiden '
                                'mittleren Werte 4 und 6, also 5.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the second quartile (the median) of '
                                                   'the data 2, 4, 6, 8?'},
                                  'fr': {'prompt': 'Quel est le deuxième quartile (la médiane) des '
                                                   'données 2, 4, 6, 8\xa0?'},
                                  'it': {'prompt': 'Qual è il secondo quartile (la mediana) dei '
                                                   'dati 2, 4, 6, 8?'}}}}

RIGHT = [
    ("kb-m-h052-q3", "60", "de en fr it"),
    ("kb-m-h052-q3", "y=60", "de en fr it"),
    ("kb-m-h052-q3", "y_5=60", "de en fr it"),
    ("kb-m-h052-q3", "y(5)=60", "de en fr it"),
    ("kb-m-235-q4", "5; -3", "de en fr it"),
    ("kb-m-235-q4", "y_4=5; y_2=-3", "de en fr it"),
    ("kb-m-196-q2", "10", "de en fr it"),
    ("kb-m-196-q2", "y=10", "de en fr it"),
    ("kb-m-196-q2", "y_4=10", "de en fr it"),
    ("kb-m-237-q4", "3", "de en fr it"),
    ("kb-m-237-q4", "y=3", "de en fr it"),
    ("kb-m-h028-q4", "1", "de en fr it"),
    ("kb-m-h169-q3", "-7", "de en fr it"),
    ("kb-m-h169-q3", "y=-7", "de en fr it"),
    ("kb-m-h169-q3", "y_3=-7", "de en fr it"),
    ("kb-m-h270-q1", "18", "de en fr it"),
    ("kb-m-h270-q1", "χ²=18", "de en fr it"),
    ("kb-m-h270-q1", "χ^2=18", "de en fr it"),
    ("kb-m-248-q4", "4", "de en fr it"),
    ("kb-m-248-q4", "4 sind punktsymmetrisch", "de en fr it"),
    ("kb-m-248-q4", "4 are point-symmetric", "de en fr it"),
    ("kb-m-248-q4", "4 point-symmetric", "de en fr it"),
    ("kb-m-248-q4", "4 punktsymmetrisch", "de en fr it"),
    ("kb-m-001-q3", "3 sind negativ", "de en fr it"),
    ("kb-m-001-q3", "3 are negative", "de en fr it"),
    ("kb-m-001-q3", "3 negative", "de en fr it"),
    ("kb-m-131-q5", "5 sind achsensymmetrisch", "de en fr it"),
    ("kb-m-110-q2", "3 sind gleichseitig", "de en fr it"),
    ("kb-m-110-q2", "3 davon", "de en fr it"),
    ("kb-m-110-q2", "3 davon sind gleichseitig", "de en fr it"),
    ("kb-m-071-q4", "2 sind wahr", "de en fr it"),
    ("kb-m-071-q4", "2 davon", "de en fr it"),
    ("kb-m-071-q4", "2 davon sind wahr", "de en fr it"),
    ("kb-m-h026-q3", "9 sind möglich", "de en fr it"),
    ("kb-m-077-q3", "3 sind irrational", "de en fr it"),
    ("kb-m-077-q3", "3 davon", "de en fr it"),
    ("zap-stoa-zap1-2020-3-v1", "5 sind möglich", "de en fr it"),
    ("kb-m-p061-q2", "120 s", "de en fr it"),
    ("kb-m-262-q3", "x=25", "de en fr it"),
    ("kb-m-262-q3", "x=90-65=25", "de en fr it"),
    ("kb-m-262-q3", "x+65=90; x=25", "de en fr it"),
    ("kb-m-262-q3", "∠P=25°", "de en fr it"),
    ("kb-m-262-q3", "x=25°", "de en fr it"),
    ("kb-m-117-q3", "x=130-50=80", "de en fr it"),
    ("kb-m-117-q3", "x=80", "de en fr it"),
    ("kb-m-117-q3", "∠B=80°", "de en fr it"),
    ("kb-m-069-q5", "x=55", "de en fr it"),
    ("kb-p-h061-q3", "2·10^-6·40=8·10^-5", "de en fr it"),
    ("kb-p-h061-q3", "2·10^-6·40=0.00008", "de en fr it"),
    ("kb-p-h058-q4", "2·10^3·5·10^-6·0.2=2·10^-3", "de en fr it"),
    ("kb-p-h117-q3", "3·10^5·1.28=3.84·10^5", "de en fr it"),
    ("kb-p-h049-q3", "0.5·1000·(400-100)=1.5·10^5", "de en fr it"),
    ("kb-m-h125-q2", "14 davon", "de en fr it"),
    ("kb-m-h125-q2", "14 Personen", "de en fr it"),
    ("kb-m-h125-q2", "14 of them", "de en fr it"),
    ("kb-m-h125-q2", "14 people", "de en fr it"),
    ("kb-m-284-q3", "2 davon", "de en fr it"),
    ("kb-m-p103-q2", "4 davon", "de en fr it"),
    ("kb-m-p103-q2", "4 of them", "de en fr it"),
    ("kb-m-150-q3", "2 davon", "de en fr it"),
    ("kb-m-150-q3", "2 d'entre elles", "de en fr it"),
    ("kb-m-150-q3", "2 of them", "de en fr it"),
    ("kb-m-p143-q1", "2 davon", "de en fr it"),
    ("kb-m-026-q4", "4 davon", "de en fr it"),
    ("kb-m-024-q3", "13", "de en fr it"),
    ("kb-m-024-q3", "1101=13", "de en fr it"),
    ("kb-m-024-q3", "8+4+1=13", "de en fr it"),
    ("kb-m-024-q3", "1101=8+4+1=13", "de en fr it"),
    ("kb-m-024-q3", "1101_2=8+4+1=13", "de en fr it"),
    ("kb-m-024-q3", "1101=2^3+2^2+2^0=13", "de en fr it"),
    ("kb-m-024-q3", "1101=8+4+0+1=13", "de en fr it"),
    ("kb-m-024-q3", "1101=1·2^3+1·2^2+0·2+1=13", "de en fr it"),
    ("kb-m-h138-q3", "4/5", "de en fr it"),
    ("kb-m-h138-q3", "P(A)=4/5", "de en fr it"),
    ("kb-m-h138-q3", "P(A)=1-1/5=4/5", "de en fr it"),
    ("kb-m-h138-q3", "P=1-1/5=4/5", "de en fr it"),
    ("kb-m-p198-q1", "50", "de en fr it"),
    ("kb-m-p198-q1", "10%=5; 100%=50", "de en fr it"),
    ("kb-m-p198-q1", "40%=20; 10%=5; 100%=50", "de en fr it"),
    ("kb-m-p198-q1", "100%=50", "de en fr it"),
    ("kb-m-p198-q3", "160", "de en fr it"),
    ("kb-m-p198-q3", "100%=160", "de en fr it"),
    ("kb-m-p198-q3", "25%=40; 100%=160", "de en fr it"),
    ("kb-m-h062-q1", "1", "de en fr it"),
    ("kb-m-h062-q1", "1/4+3/4=1", "de en fr it"),
    ("kb-m-h062-q1", "(1/2)²+(√3/2)²=1", "de en fr it"),
    ("kb-m-h062-q1", "(1/2)^2+(√3/2)^2=1", "de en fr it"),
    ("kb-p-h099-q3", "-4", "de en fr it"),
    ("kb-p-h099-q3", "sin(7π/6)=-0.5; 8·(-0.5)=-4", "de en fr it"),
    ("kb-p-h099-q3", "sin(7π/6)=-1/2; 8·(-1/2)=-4", "de en fr it"),
    ("kb-p-h086-q3", "sin(30°)=0.5; 0.4·0.5·0.5=0.1", "de en fr it"),
    ("kb-p-h086-q3", "sin 30°=0.5; 0.4·0.5·0.5=0.1", "de en fr it"),
    ("kb-p-073-q1", "15", "de en fr it"),
    ("kb-p-073-q1", "R_eq=15", "de en fr it"),
    ("kb-p-073-q1", "R_gesamt=15", "de en fr it"),
    ("kb-p-073-q1", "R_éq=15", "de en fr it"),
    ("kb-p-073-q1", "R_ges=15", "de en fr it"),
    ("kb-p-h072-q1", "R_eq=2", "de en fr it"),
    ("kb-p-h072-q1", "R_gesamt=2", "de en fr it"),
    ("kb-p-h072-q1", "R_éq=2", "de en fr it"),
    ("kb-p-h135-q3", "1000", "de en fr it"),
    ("kb-p-h135-q3", "1000 W", "de en fr it"),
    ("kb-p-h025-q4", "5", "de en fr it"),
    ("kb-p-h025-q4", "s=5", "de en fr it"),
    ("kb-p-h025-q4", "s_max=5", "de en fr it"),
    ("kb-p-h025-q4", "x_max=5", "de en fr it"),
    ("kb-p-h025-q4", "d_max=5", "de en fr it"),
    ("kb-p-h025-q4", "s_max=5 m", "de en fr it"),
    ("kb-p-h119-q2", "60", "de en fr it"),
    ("kb-p-h119-q2", "α=60°", "de en fr it"),
    ("kb-p-h119-q2", "Winkel=60°", "de en fr it"),
    ("kb-p-h119-q2", "angle=60°", "de en fr it"),
    ("kb-p-h119-q2", "angolo=60°", "de en fr it"),
    ("kb-m-216-q2", "5", "de en fr it"),
    ("kb-m-216-q2", "Median=5", "de en fr it"),
    ("kb-m-216-q2", "médiane=5", "de en fr it"),
    ("kb-m-216-q2", "mediana=5", "de en fr it"),
    ("kb-m-216-q2", "median=5", "de en fr it"),
]

WRONG = [
    ("kb-m-h052-q3", "y_4=60", "de en fr it"),
    ("kb-m-h052-q3", "y_0=60", "de en fr it"),
    ("kb-m-h052-q3", "y(4)=60", "de en fr it"),
    ("kb-m-235-q4", "y_2=5; y_4=-3", "de en fr it"),
    ("kb-m-196-q2", "y_3=10", "de en fr it"),
    ("kb-m-196-q2", "y_2=10", "de en fr it"),
    ("kb-m-237-q4", "y_4=3", "de en fr it"),
    ("kb-m-237-q4", "y_0=3", "de en fr it"),
    ("kb-m-h169-q3", "y_4=-7", "de en fr it"),
    ("kb-m-h169-q3", "y_0=-7", "de en fr it"),
    ("kb-m-h270-q1", "χ=18", "de en fr it"),
    ("kb-m-248-q4", "4 sind achsensymmetrisch", "de en fr it"),
    ("kb-m-248-q4", "5 sind punktsymmetrisch", "de en fr it"),
    ("kb-m-248-q4", "4 sind nicht punktsymmetrisch", "de en fr it"),
    ("kb-m-001-q3", "3 positive", "de en fr it"),
    ("kb-m-001-q3", "3 sind positiv", "de en fr it"),
    ("kb-m-001-q3", "3 sind nicht negativ", "de en fr it"),
    ("kb-m-001-q3", "2 sind negativ", "de en fr it"),
    ("kb-m-001-q3", "3 are not negative", "de en fr it"),
    ("kb-m-131-q5", "5 sind punktsymmetrisch", "de en fr it"),
    ("kb-m-110-q2", "3 sind gleichschenklig", "de en fr it"),
    ("kb-m-110-q2", "2 davon", "de en fr it"),
    ("kb-m-071-q4", "2 sind falsch", "de en fr it"),
    ("kb-m-071-q4", "3 davon", "de en fr it"),
    ("kb-m-h026-q3", "9 sind unmöglich", "de en fr it"),
    ("kb-m-077-q3", "3 sind rational", "de en fr it"),
    ("kb-m-077-q3", "3 Null", "de en fr it"),
    ("kb-m-077-q3", "3 Einsen", "de en fr it"),
    ("kb-m-p061-q2", "120 Minuten", "de en fr it"),
    ("kb-m-p061-q2", "120 sind Minuten", "de en fr it"),
    ("kb-m-p061-q2", "120 are minutes", "de en fr it"),
    ("kb-m-262-q3", "x=65", "de en fr it"),
    ("kb-m-262-q3", "∠A=25°", "de en fr it"),
    ("kb-m-262-q3", "∠O=25°", "de en fr it"),
    ("kb-m-262-q3", "x=90-60=25", "de en fr it"),
    ("kb-m-262-q3", "y=65", "de en fr it"),
    ("kb-m-117-q3", "∠A=80°", "de en fr it"),
    ("kb-m-117-q3", "x=50", "de en fr it"),
    ("kb-m-069-q5", "x=70", "de en fr it"),
    ("kb-p-h061-q3", "2·10^-6·40=9·10^-5", "de en fr it"),
    ("kb-p-h061-q3", "2·10^-6·30=8·10^-5", "de en fr it"),
    ("kb-p-h061-q3", "2·10^-6·40=8·10^-4", "de en fr it"),
    ("kb-p-h058-q4", "2·10^3·5·10^-6·0.2=2·10^-4", "de en fr it"),
    ("kb-p-h117-q3", "3·10^5·1.28=3.84·10^6", "de en fr it"),
    ("kb-p-h049-q3", "0.5·1000·(400-200)=1.5·10^5", "de en fr it"),
    ("kb-p-h049-q3", "0.5·1000·(400-100)=1.5·10^4", "de en fr it"),
    ("kb-m-h125-q2", "14 Schichten", "de en fr it"),
    ("kb-m-h125-q2", "14 kg", "de en fr it"),
    ("kb-m-h125-q2", "15 davon", "de en fr it"),
    ("kb-m-024-q3", "1101=8+4+2=13", "de en fr it"),
    ("kb-m-024-q3", "1100=8+4+1=13", "de en fr it"),
    ("kb-m-024-q3", "1101=8+4+1=14", "de en fr it"),
    ("kb-m-024-q3", "1101_3=8+4+1=13", "de en fr it"),
    ("kb-m-h138-q3", "P(A)=1-1/5=3/5", "de en fr it"),
    ("kb-m-h138-q3", "P(A)=1-2/5=4/5", "de en fr it"),
    ("kb-m-p198-q1", "10%=4; 100%=50", "de en fr it"),
    ("kb-m-p198-q1", "40%=50", "de en fr it"),
    ("kb-m-p198-q1", "10%=50", "de en fr it"),
    ("kb-m-p198-q1", "100%=40", "de en fr it"),
    ("kb-m-p198-q3", "25%=160", "de en fr it"),
    ("kb-m-p198-q3", "25%=30; 100%=160", "de en fr it"),
    ("kb-m-h062-q1", "(1/2)²+(1/2)²=1", "de en fr it"),
    ("kb-m-h062-q1", "(1/2)²+(√3/2)²=2", "de en fr it"),
    ("kb-p-h099-q3", "sin(7π/6)=-0.6; 8·(-0.5)=-4", "de en fr it"),
    ("kb-p-h099-q3", "sin(7π/6)=0.5; 8·(-0.5)=-4", "de en fr it"),
    ("kb-p-h099-q3", "sin(7π/6)=-0.5", "de en fr it"),
    ("kb-p-h086-q3", "sin(30°)=0.4; 0.4·0.5·0.5=0.1", "de en fr it"),
    ("kb-p-h086-q3", "cos(30°)=0.5; 0.4·0.5·0.5=0.1", "de en fr it"),
    ("kb-p-073-q1", "R_1=15", "de en fr it"),
    ("kb-p-073-q1", "R_2=15", "de en fr it"),
    ("kb-p-073-q1", "U_ges=15", "de en fr it"),
    ("kb-p-h072-q1", "R_1=2", "de en fr it"),
    ("kb-p-h135-q3", "R_ges=1000", "de en fr it"),
    ("kb-p-h135-q3", "R_eq=1000", "de en fr it"),
    ("kb-p-h025-q4", "v_max=5", "de en fr it"),
    ("kb-p-h025-q4", "s_min=5", "de en fr it"),
    ("kb-p-h025-q4", "a_max=5", "de en fr it"),
    ("kb-p-h119-q2", "Winkel=20°", "de en fr it"),
    ("kb-m-216-q2", "Mittelwert=5", "de en fr it"),
    ("kb-m-216-q2", "Q1=5", "de en fr it"),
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
        "2·10^" + "9" * 100 + "=8·10^-5",
        "2·10^-6" + "·40" * 400 + "=8·10^-5",
        "(1/2)²+" + "(√3/2)²+" * 200 + "1=1",
        "1101" * 200 + "=13",
        "1101=" + "8+" * 400 + "1=13",
        "10%=5; " * 200 + "100%=50",
        "sin(" * 200 + "7π/6)=-0.5; 8·(-0.5)=-4",
        "0.15x≥3; " * 200 + "x≥20",
        "14 " + "davon " * 300,
        "7/15 " + "der " * 300 + "Fläche",
        "y_4=60; " * 200,
    ],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

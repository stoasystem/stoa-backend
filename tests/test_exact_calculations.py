"""A calculation comes to the exact value or term after it, an event may be denied, and `f'` is what
an observer receives, `f_0` is not (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-h092-q1': {'prompt': 'Im Dreieck $ABC$ ist $a = 2$, $\\angle A = 30^{\\circ}$ und $\\angle B = '
                            '45^{\\circ}$. Wie lang ist die Seite $b$? (Exakt angeben, ohne Runden)',
                  'correct_answer': '2√2',
                  'accepted_answers': ['2*√2', '2·√2', '2×√2', '2 √2', '2√(2)', '√8', 'b=2√2'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'In triangle $ABC$, $a = 2$, $\\angle A = 30^{\\circ}$ '
                                                    'and $\\angle B = 45^{\\circ}$. How long is side $b$? '
                                                    '(Give the exact value, do not round)'},
                                   'fr': {'prompt': 'Dans le triangle $ABC$, $a = 2$, $\\angle A = '
                                                    '30^{\\circ}$ et $\\angle B = 45^{\\circ}$. Quelle est '
                                                    'la longueur du côté $b$\xa0? (Donne la valeur exacte, '
                                                    'sans arrondir)'},
                                   'it': {'prompt': 'Nel triangolo $ABC$, $a = 2$, $\\angle A = 30^{\\circ}$ '
                                                    'e $\\angle B = 45^{\\circ}$. Quanto è lungo il lato '
                                                    '$b$? (Indica il valore esatto, senza arrotondare)'}}},
 'kb-m-266-q5': {'prompt': 'Ein regelmässiges Sechseck hat den Umkreisradius 6. Berechne seinen '
                           'Inkreisradius exakt (mit Wurzel).',
                 'correct_answer': '3√3',
                 'accepted_answers': ['√27', '3·√3', '3*√3', '3×√3', '3 √3', '3√(3)', '√(27)'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A regular hexagon has circumradius 6. Find the exact '
                                                   'radius of its incircle (with a square root).'},
                                  'fr': {'prompt': 'Un hexagone régulier a un cercle circonscrit de rayon 6. '
                                                   'Calcule la valeur exacte du rayon de son cercle inscrit '
                                                   '(avec une racine).'},
                                  'it': {'prompt': 'Un esagono regolare ha la circonferenza circoscritta di '
                                                   'raggio 6. Calcola il valore esatto del raggio della sua '
                                                   'circonferenza inscritta (con la radice).'}}},
 'kb-m-h175-q2': {'prompt': 'Wie gross ist der Abstand der parallelen Geraden $x-y+1=0$ und $x-y-3=0$?',
                  'correct_answer': '2√2',
                  'accepted_answers': ['2*√2',
                                       '2·√2',
                                       '2 √2',
                                       '2√(2)',
                                       '√8',
                                       '4/√2',
                                       '2.83',
                                       '≈2.83',
                                       'sqrt(8)',
                                       '2sqrt(2)'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the distance between the parallel lines '
                                                    '$x-y+1=0$ and $x-y-3=0$?'},
                                   'fr': {'prompt': 'Quelle est la distance entre les droites parallèles '
                                                    '$x-y+1=0$ et $x-y-3=0$\xa0?'},
                                   'it': {'prompt': 'Qual è la distanza tra le rette parallele $x-y+1=0$ e '
                                                    '$x-y-3=0$?'}}},
 'kb-m-h059-q3': {'prompt': 'Der Radius ist 3, der Mittelpunktswinkel 120°. Wie lang ist der Bogen? Gib das '
                            'Ergebnis exakt mit $\\pi$ an.',
                  'correct_answer': '2π',
                  'accepted_answers': ['2pi', '2·π', '2*π', '2×π'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The radius is 3 and the central angle is 120°. What is '
                                                    'the arc length? Give the exact result in terms of '
                                                    '$\\pi$.'},
                                   'fr': {'prompt': "Le rayon vaut 3 et l'angle au centre 120°. Quelle est "
                                                    "la longueur de l'arc\xa0? Donne le résultat exact avec "
                                                    '$\\pi$.'},
                                   'it': {'prompt': "Il raggio è 3 e l'angolo al centro 120°. Quanto è lungo "
                                                    "l'arco? Dai il risultato esatto con $\\pi$."}}},
 'kb-m-h066-q3': {'prompt': 'Wie gross ist die kleinste positive Periode von $y=\\sin x$? ($x$ im Bogenmass)',
                  'correct_answer': '2π',
                  'accepted_answers': ['2pi',
                                       'T=2π',
                                       'T=2pi',
                                       '2·π',
                                       '2π rad',
                                       '2pi rad',
                                       '2·π rad',
                                       'p=2π',
                                       'p=2pi',
                                       'P=2π',
                                       'T=2π rad'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the smallest positive period of $y=\\sin x$? '
                                                    '($x$ in radians)'},
                                   'fr': {'prompt': 'Quelle est la plus petite période positive de $y=\\sin '
                                                    'x$\xa0? ($x$ en radians)'},
                                   'it': {'prompt': 'Qual è il periodo minimo positivo di $y=\\sin x$? ($x$ '
                                                    'in radianti)'}}},
 'kb-m-035-q1': {'prompt': 'Löse die Klammer auf: $-(2x-3y+1)$.',
                 'correct_answer': '-2x+3y-1',
                 'accepted_answers': ['3y-2x-1', '−2x+3y−1', '-2x-1+3y', '3y-1-2x', '-1-2x+3y', '-1+3y-2x'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Remove the brackets: $-(2x-3y+1)$.'},
                                  'fr': {'prompt': 'Supprime les parenthèses\xa0: $-(2x-3y+1)$.'},
                                  'it': {'prompt': 'Elimina le parentesi: $-(2x-3y+1)$.'}}},
 'kb-m-034-q1': {'prompt': 'Fasse zusammen: $5x^{2}-3x^{2}+x$.',
                 'correct_answer': '2x²+x',
                 'accepted_answers': ['2x^2+x', 'x+2x²', 'x+2x^2', '2·x²+x', 'x+2·x²'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Combine like terms: $5x^{2}-3x^{2}+x$.'},
                                  'fr': {'prompt': 'Réduis\xa0: $5x^{2}-3x^{2}+x$.'},
                                  'it': {'prompt': 'Somma i termini simili: $5x^{2}-3x^{2}+x$.'}}},
 'kb-m-036-q1': {'prompt': 'Berechne $(3x^{2}-2x)-(x^{2}-5x+1)$.',
                 'correct_answer': '2x²+3x-1',
                 'accepted_answers': ['2x^2+3x-1',
                                      '3x+2x²-1',
                                      '3x+2x^2-1',
                                      '2x²-1+3x',
                                      '3x-1+2x²',
                                      '-1+2x²+3x',
                                      '-1+3x+2x²',
                                      '2·x²+3·x-1'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $(3x^{2}-2x)-(x^{2}-5x+1)$.'},
                                  'fr': {'prompt': 'Calcule $(3x^{2}-2x)-(x^{2}-5x+1)$.'},
                                  'it': {'prompt': 'Calcola $(3x^{2}-2x)-(x^{2}-5x+1)$.'}}},
 'kb-m-038-q1': {'prompt': 'Ein Rechteck ist $a+2$ lang und $a$ breit. Wie lautet sein Umfang als Polynom, '
                           'ohne Klammern geschrieben?',
                 'correct_answer': '4a+4',
                 'accepted_answers': ['4+4a', 'U=4a+4', 'U=4+4a', '4·a+4', '4+4·a'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A rectangle has length $a+2$ and width $a$. Write its '
                                                   'perimeter as a polynomial without brackets.'},
                                  'fr': {'prompt': 'Un rectangle a une longueur de $a+2$ et une largeur de '
                                                   '$a$. Exprime son périmètre par un polynôme, sans '
                                                   'parenthèses.'},
                                  'it': {'prompt': 'Un rettangolo ha lunghezza $a+2$ e larghezza $a$. '
                                                   'Esprimi il suo perimetro con un polinomio senza '
                                                   'parentesi.'}}},
 'kb-m-026-q1': {'prompt': 'Schreib «das 3-Fache des Produkts von $a$ und $b$» als korrekt geschriebenen '
                           'Term.',
                 'correct_answer': '3ab',
                 'accepted_answers': ['3ba',
                                      '3*a*b',
                                      '3·a·b',
                                      '3×a×b',
                                      '3·ab',
                                      '3*ab',
                                      '3×ab',
                                      '3a·b',
                                      '3a*b',
                                      '3a×b',
                                      '3·b·a',
                                      '3*b*a',
                                      '3×b×a',
                                      '3·ba',
                                      '3*ba',
                                      '3(ab)',
                                      '3·(a·b)'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write "3 times the product of $a$ and $b$" as a '
                                                   'correctly written expression.'},
                                  'fr': {'prompt': 'Écris « le triple du produit de $a$ et $b$ » sous forme '
                                                   "d'expression correctement écrite."},
                                  'it': {'prompt': 'Scrivi «il triplo del prodotto di $a$ e $b$» come '
                                                   'espressione scritta correttamente.'}}},
 'kb-m-027-q1': {'prompt': 'Schreib «die Differenz aus dem Doppelten von $x$ und 5» als Term.',
                 'correct_answer': '2x-5',
                 'accepted_answers': ['2*x-5', '-5+2x', '2·x-5', '2×x-5', '-5+2·x', '-5+2*x', '-5+2×x'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write "the difference between twice $x$ and 5" as an '
                                                   'expression.'},
                                  'fr': {'prompt': 'Écris « la différence entre le double de $x$ et 5 » sous '
                                                   "forme d'expression."},
                                  'it': {'prompt': 'Scrivi «la differenza tra il doppio di $x$ e 5» come '
                                                   'espressione.'}}},
 'kb-m-027-q3': {'prompt': 'In einer Klasse sind $x$ Knaben, und es hat 3 Mädchen weniger als Knaben. '
                           'Schreib die Anzahl Kinder der ganzen Klasse als möglichst einfachen Term.',
                 'correct_answer': '2x-3',
                 'accepted_answers': ['2·x-3', '2*x-3', '2×x-3', '-3+2x', '-3+2·x', '-3+2*x', '-3+2×x'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A class has $x$ boys, and there are 3 fewer girls than '
                                                   'boys. Write the number of pupils in the whole class as a '
                                                   'simplified expression.'},
                                  'fr': {'prompt': 'Une classe compte $x$ garçons, et il y a 3 filles de '
                                                   "moins que de garçons. Écris le nombre d'élèves de toute "
                                                   "la classe sous forme d'expression la plus simple "
                                                   'possible.'},
                                  'it': {'prompt': 'In una classe ci sono $x$ maschi e le femmine sono 3 in '
                                                   'meno dei maschi. Scrivi il numero di allievi di tutta la '
                                                   'classe come espressione il più semplice possibile.'}}},
 'kb-m-025-q3': {'prompt': 'Die kleinste von drei aufeinanderfolgenden ganzen Zahlen ist $n$. Schreib die '
                           'Summe der drei Zahlen als möglichst einfachen Term.',
                 'correct_answer': '3n+3',
                 'accepted_answers': ['3(n+1)',
                                      '3·(n+1)',
                                      '3*(n+1)',
                                      '3×(n+1)',
                                      '3+3n',
                                      '3·n+3',
                                      '3*n+3',
                                      '3×n+3',
                                      '3+3·n',
                                      '3+3*n',
                                      '3+3×n',
                                      '3(1+n)',
                                      '3·(1+n)',
                                      '(n+1)·3',
                                      '(1+n)·3',
                                      '(n+1)3',
                                      '(1+n)3'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The smallest of three consecutive whole numbers is $n$. '
                                                   'Write the sum of the three numbers as a simplified '
                                                   'expression.'},
                                  'fr': {'prompt': 'Le plus petit de trois nombres entiers consécutifs est '
                                                   '$n$. Écris la somme des trois nombres sous forme '
                                                   "d'expression la plus simple possible."},
                                  'it': {'prompt': 'Il più piccolo di tre numeri interi consecutivi è $n$. '
                                                   'Scrivi la somma dei tre numeri come espressione il più '
                                                   'semplice possibile.'}}},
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
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the $n$th term of the sequence 3, 5, 7, 9, …?'},
                                  'fr': {'prompt': 'Quel est le $n$-ième terme de la suite 3, 5, 7, 9, …\xa0'
                                                   '?'},
                                  'it': {'prompt': "Qual è l'$n$-esimo termine della successione 3, 5, 7, 9, "
                                                   '…?'}}},
 'kb-m-285-q3': {'prompt': 'In einem undurchsichtigen Beutel sind 2 rote, 5 gelbe und 4 blaue Kugeln, bis '
                           'auf die Farbe gleich. Du ziehst zufällig eine. Wie gross ist die '
                           'Wahrscheinlichkeit, dass sie nicht gelb ist? (als vollständig gekürzter Bruch)',
                 'correct_answer': '6/11',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'An opaque bag holds 2 red, 5 yellow and 4 blue balls, '
                                                   'identical except for colour. You draw one at random. '
                                                   'What is the probability that it is not yellow? (Give a '
                                                   'fraction in lowest terms)'},
                                  'fr': {'prompt': 'Un sac opaque contient 2 boules rouges, 5 jaunes et 4 '
                                                   'bleues, identiques sauf la couleur. Tu en tires une au '
                                                   "hasard. Quelle est la probabilité qu'elle ne soit pas "
                                                   'jaune\xa0? (Donne une fraction irréductible)'},
                                  'it': {'prompt': 'Un sacchetto non trasparente contiene 2 palline rosse, 5 '
                                                   'gialle e 4 blu, uguali tranne che per il colore. Ne '
                                                   'estrai una a caso. Qual è la probabilità che non sia '
                                                   'gialla? (Scrivi una frazione ridotta ai minimi '
                                                   'termini)'}}},
 'kb-m-311-q1': {'prompt': 'Du wirfst nacheinander drei faire Münzen. Wie gross ist die Wahrscheinlichkeit, '
                           'dass genau zwei Kopf zeigen? (als vollständig gekürzter Bruch)',
                 'correct_answer': '3/8',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You toss three fair coins one after another. What is the '
                                                   'probability that exactly two show heads? (Give a '
                                                   'fraction in lowest terms)'},
                                  'fr': {'prompt': "Tu lances trois pièces équilibrées l'une après l'autre. "
                                                   "Quelle est la probabilité d'obtenir exactement deux fois "
                                                   'face\xa0? (Donne une fraction irréductible)'},
                                  'it': {'prompt': "Lanci tre monete equilibrate una dopo l'altra. Qual è la "
                                                   'probabilità di ottenere esattamente due teste? (Scrivi '
                                                   'una frazione ridotta ai minimi termini)'}}},
 'kb-m-311-q3': {'prompt': 'Du wirfst nacheinander drei faire Münzen. Wie gross ist die Wahrscheinlichkeit, '
                           'dass mindestens eine Kopf zeigt? (als vollständig gekürzter Bruch)',
                 'correct_answer': '7/8',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You toss three fair coins one after another. What is the '
                                                   'probability that at least one shows heads? (Give a '
                                                   'fraction in lowest terms)'},
                                  'fr': {'prompt': "Tu lances trois pièces équilibrées l'une après l'autre. "
                                                   "Quelle est la probabilité d'obtenir au moins une fois "
                                                   'face\xa0? (Donne une fraction irréductible)'},
                                  'it': {'prompt': "Lanci tre monete equilibrate una dopo l'altra. Qual è la "
                                                   'probabilità di ottenere almeno una testa? (Scrivi una '
                                                   'frazione ridotta ai minimi termini)'}}},
 'kb-m-287-q1': {'prompt': 'Du wirfst zwei Münzen. Wie gross ist die Wahrscheinlichkeit, dass beide Kopf '
                           'zeigen? (faire Münzen; als vollständig gekürzter Bruch)',
                 'correct_answer': '1/4',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You toss two coins. What is the probability that both '
                                                   'show heads? (Fair coins; give a fraction in lowest '
                                                   'terms)'},
                                  'fr': {'prompt': 'Tu lances deux pièces. Quelle est la probabilité '
                                                   "d'obtenir face avec les deux\xa0? (Pièces équilibrées\xa0"
                                                   '; donne une fraction irréductible)'},
                                  'it': {'prompt': 'Lanci due monete. Qual è la probabilità che escano due '
                                                   'teste? (Monete equilibrate; scrivi una frazione ridotta '
                                                   'ai minimi termini)'}}},
 'kb-m-309-q3': {'prompt': 'In einem Beutel sind 1 rote und 2 weisse Kugeln (bis auf die Farbe gleich). Luca '
                           'sagt: «Es gibt nur zwei Ergebnisse, rot oder weiss, also ist die '
                           'Wahrscheinlichkeit für Rot $\\frac{1}{2}$.» Wie gross ist die richtige '
                           'Wahrscheinlichkeit, eine rote Kugel zu ziehen? (als vollständig gekürzter Bruch)',
                 'correct_answer': '1/3',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A bag holds 1 red and 2 white balls (identical except '
                                                   'for colour). Luca says: "There are only two outcomes, '
                                                   'red or white, so the probability of red is '
                                                   '$\\frac{1}{2}$." What is the correct probability of '
                                                   'drawing a red ball? (Give a fraction in lowest terms)'},
                                  'fr': {'prompt': 'Un sac contient 1 boule rouge et 2 boules blanches '
                                                   "(identiques sauf la couleur). Luca dit\xa0: « Il n'y a "
                                                   'que deux résultats, rouge ou blanc, donc la probabilité '
                                                   'de rouge est $\\frac{1}{2}$. » Quelle est la probabilité '
                                                   'correcte de tirer une boule rouge\xa0? (Donne une '
                                                   'fraction irréductible)'},
                                  'it': {'prompt': 'Un sacchetto contiene 1 pallina rossa e 2 bianche '
                                                   '(uguali tranne che per il colore). Luca dice: «Ci sono '
                                                   'solo due esiti, rosso o bianco, quindi la probabilità '
                                                   'del rosso è $\\frac{1}{2}$.» Qual è la probabilità '
                                                   'corretta di estrarre una pallina rossa? (Scrivi una '
                                                   'frazione ridotta ai minimi termini)'}}},
 'kb-p-h109-q3': {'prompt': 'Eine ruhende Schallquelle sendet einen Ton mit 400 Hz aus, die '
                            'Schallgeschwindigkeit ist 340 m/s. Ein Beobachter bewegt sich mit 34 m/s auf '
                            'die Quelle zu. Wie viele vollständige Wellen empfängt er pro Sekunde (also '
                            'welche Frequenz in Hz)? (nur Zahl)',
                  'correct_answer': '440',
                  'accepted_answers': ['440 Hz'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A stationary sound source emits a 400 Hz tone; the '
                                                    'speed of sound is 340 m/s. An observer moves towards '
                                                    'the source at 34 m/s. How many complete waves does he '
                                                    'receive per second (i.e. what frequency in Hz)? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Une source sonore immobile émet un son de 400 Hz\xa0; '
                                                    'la vitesse du son est de 340 m/s. Un observateur se '
                                                    "dirige vers la source à 34 m/s. Combien d'ondes "
                                                    "complètes reçoit-il par seconde (c'est-à-dire quelle "
                                                    'fréquence en Hz)\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Una sorgente sonora ferma emette un suono a 400 Hz; la '
                                                    'velocità del suono è 340 m/s. Un osservatore si muove '
                                                    'verso la sorgente a 34 m/s. Quante onde complete riceve '
                                                    'al secondo (cioè quale frequenza in Hz)? (solo il '
                                                    'numero)'}}},
 'kb-p-h044-q4': {'prompt': 'Ein Stab mit der Ruhelänge 10 m bewegt sich in Richtung seiner Länge '
                            'gleichförmig mit $0.6c$ relativ zur Erde. Welche Länge in m misst ein '
                            'Beobachter auf der Erde? (nur Zahl)',
                  'correct_answer': '8',
                  'accepted_answers': ['8 m'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A rod with a rest length of 10 m moves along its length '
                                                    'at a constant $0.6c$ relative to the Earth. What length '
                                                    'in m does an observer on the Earth measure? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Une tige de longueur propre 10 m se déplace dans le '
                                                    'sens de sa longueur à la vitesse constante $0.6c$ par '
                                                    'rapport à la Terre. Quelle longueur en m mesure un '
                                                    'observateur sur Terre\xa0? (nombre seulement)'},
                                   'it': {'prompt': "Un'asta con lunghezza a riposo 10 m si muove nella "
                                                    'direzione della sua lunghezza a velocità costante '
                                                    '$0.6c$ rispetto alla Terra. Quale lunghezza in m misura '
                                                    'un osservatore sulla Terra? (solo il numero)'}}},
 'kb-p-h093-q2': {'prompt': 'Eine Person der Masse 60 kg springt mit der waagrechten Geschwindigkeit 4 m/s '
                            'auf einen Wagen der Masse 20 kg, der auf einer reibungsfreien waagrechten '
                            'Fläche steht. Mit wie vielen m/s bewegen sich Person und Wagen danach '
                            'gemeinsam? (nur Zahl)',
                  'correct_answer': '3',
                  'accepted_answers': ['3 m/s'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A person of mass 60 kg jumps horizontally at 4 m/s onto '
                                                    'a cart of mass 20 kg standing on a frictionless '
                                                    'horizontal surface. How many m/s do the person and the '
                                                    'cart then move at together? (number only)'},
                                   'fr': {'prompt': 'Une personne de 60 kg saute horizontalement à 4 m/s sur '
                                                    'un chariot de 20 kg immobile sur une surface '
                                                    'horizontale sans frottement. À combien de m/s la '
                                                    'personne et le chariot se déplacent-ils ensuite '
                                                    'ensemble\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Una persona di massa 60 kg salta orizzontalmente a 4 '
                                                    'm/s su un carrello di massa 20 kg fermo su una '
                                                    'superficie orizzontale senza attrito. A quanti m/s si '
                                                    'muovono poi insieme la persona e il carrello? (solo il '
                                                    'numero)'}}},
 'kb-p-h096-q1': {'prompt': 'Zwei Kugeln von je 2 kg stossen auf einer reibungsfreien waagrechten Fläche '
                            'elastisch und zentral zusammen. Vorher bewegt sich die eine mit 4 m/s, die '
                            'andere ruht. Wie viele m/s beträgt danach die Geschwindigkeit der vorher '
                            'ruhenden Kugel? (nur Zahl)',
                  'correct_answer': '4',
                  'accepted_answers': ['4 m/s'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two balls of 2 kg each collide elastically head-on on a '
                                                    'frictionless horizontal surface. Before the collision '
                                                    'one moves at 4 m/s and the other is at rest. How many '
                                                    'm/s is the speed of the ball that was at rest after the '
                                                    'collision? (number only)'},
                                   'fr': {'prompt': 'Deux billes de 2 kg chacune subissent un choc élastique '
                                                    'frontal sur une surface horizontale sans frottement. '
                                                    "Avant le choc, l'une se déplace à 4 m/s et l'autre est "
                                                    'au repos. Combien de m/s vaut ensuite la vitesse de la '
                                                    'bille qui était au repos\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Due palline di 2 kg ciascuna si urtano elasticamente e '
                                                    'centralmente su una superficie orizzontale senza '
                                                    "attrito. Prima dell'urto una si muove a 4 m/s e l'altra "
                                                    "è ferma. Quanti m/s vale dopo l'urto la velocità della "
                                                    'pallina che era ferma? (solo il numero)'}}},
 'kb-m-h104-q2': {'prompt': 'Berechne $(1+2i)(3-i)$.',
                  'correct_answer': '5+5i',
                  'accepted_answers': ['5i+5'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compute $(1+2i)(3-i)$.'},
                                   'fr': {'prompt': 'Calcule $(1+2i)(3-i)$.'},
                                   'it': {'prompt': 'Calcola $(1+2i)(3-i)$.'}}},
 'kb-m-028-q4': {'prompt': 'Ein Wassertank enthält 100 L. Pro Minute fliessen 5 L ab. Wie viele Liter sind '
                           'nach $t$ Minuten noch im Tank? Schreib einen Term.',
                 'correct_answer': '100-5t',
                 'accepted_answers': ['100-5·t',
                                      '100-5*t',
                                      '100-5×t',
                                      '100-t·5',
                                      '100-t*5',
                                      '100-t×5',
                                      '-5t+100',
                                      '-5·t+100',
                                      '-5*t+100',
                                      '-5×t+100',
                                      '(100-5t)',
                                      '(100-5t) L',
                                      '100-5t L',
                                      '100-5t Liter'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A water tank holds 100 L. 5 L flow out every minute. How '
                                                   'many litres are left in the tank after $t$ minutes? '
                                                   'Write an expression.'},
                                  'fr': {'prompt': "Un réservoir contient 100 L d'eau. Il s'en écoule 5 L "
                                                   'par minute. Combien de litres reste-t-il dans le '
                                                   'réservoir après $t$ minutes\xa0? Écris une expression.'},
                                  'it': {'prompt': "Un serbatoio contiene 100 L d'acqua. Ne escono 5 L al "
                                                   'minuto. Quanti litri restano nel serbatoio dopo $t$ '
                                                   "minuti? Scrivi un'espressione."}}}}

RIGHT = [
    ("kb-m-h092-q1", "2√2"),
    ("kb-m-h092-q1", "b=2√2"),
    ("kb-m-h092-q1", "b=4·sin(45°)=2√2"),
    ("kb-m-h092-q1", "4·sin(45°)=2√2"),
    ("kb-m-h092-q1", "4·sin 45°=2√2"),
    ("kb-m-h092-q1", "b=4·√2/2=2√2"),
    ("kb-m-h092-q1", "√8=2√2"),
    ("kb-m-h092-q1", "b=2·sin(45°)/sin(30°)=2√2"),
    ("kb-m-266-q5", "3√3"),
    ("kb-m-266-q5", "√27=3√3"),
    ("kb-m-266-q5", "√(6²-3²)=3√3"),
    ("kb-m-266-q5", "√(36-9)=√27=3√3"),
    ("kb-m-266-q5", "r=√(6²-3²)=3√3"),
    ("kb-m-266-q5", "6·cos(30°)=3√3"),
    ("kb-m-266-q5", "6·√3/2=3√3"),
    ("kb-m-h175-q2", "2√2"),
    ("kb-m-h175-q2", "4/√2=2√2"),
    ("kb-m-h175-q2", "√8=2√2"),
    ("kb-m-h175-q2", "d=4/√2=2√2"),
    ("kb-m-h059-q3", "2π"),
    ("kb-m-h059-q3", "120/360·2·π·3=2π"),
    ("kb-m-h059-q3", "2π/3·3=2π"),
    ("kb-m-h059-q3", "120/360·6π=2π"),
    ("kb-m-h059-q3", "b=2π/3·3=2π"),
    ("kb-m-h066-q3", "2π"),
    ("kb-m-h066-q3", "T=2π"),
    ("kb-m-h066-q3", "p=2π"),
    ("kb-m-h066-q3", "2π/1=2π"),
    ("kb-m-035-q1", "-2x+3y-1"),
    ("kb-m-035-q1", "-(2x-3y+1)=-2x+3y-1"),
    ("kb-m-034-q1", "2x²+x"),
    ("kb-m-034-q1", "5x²-3x²+x=2x²+x"),
    ("kb-m-036-q1", "2x²+3x-1"),
    ("kb-m-038-q1", "4a+4"),
    ("kb-m-038-q1", "U=4a+4"),
    ("kb-m-026-q1", "3ab"),
    ("kb-m-027-q1", "2x-5"),
    ("kb-m-027-q1", "y=2x-5"),
    ("kb-m-027-q1", "T=2x-5"),
    ("kb-m-027-q3", "2x-3"),
    ("kb-m-027-q3", "T=2x-3"),
    ("kb-m-025-q3", "3n+3"),
    ("kb-m-030-q1", "2n+1"),
    ("kb-m-030-q1", "a_n=2n+1"),
    ("kb-m-285-q3", "P(nicht gelb)=6/11"),
    ("kb-m-285-q3", "P(not yellow)=6/11"),
    ("kb-m-285-q3", "P(non jaune)=6/11"),
    ("kb-m-285-q3", "P(pas jaune)=6/11"),
    ("kb-m-285-q3", "P(non gialla)=6/11"),
    ("kb-m-285-q3", "P(non giallo)=6/11"),
    ("kb-m-311-q1", "P(genau zwei Kopf)=3/8"),
    ("kb-m-311-q1", "P(2 Kopf)=3/8"),
    ("kb-m-311-q1", "P(genau 2 Kopf)=3/8"),
    ("kb-m-311-q3", "7/8"),
    ("kb-m-287-q1", "1/4"),
    ("kb-m-309-q3", "P(rot)=1/3"),
    ("kb-p-h109-q3", "440 Hz"),
    ("kb-p-h109-q3", "f=440 Hz"),
    ("kb-p-h109-q3", "f'=440 Hz"),
    ("kb-p-h109-q3", "f_B=440 Hz"),
    ("kb-p-h109-q3", "f_E=440 Hz"),
    ("kb-p-h109-q3", "f_1=440 Hz"),
    ("kb-p-h109-q3", "fB=440"),
    ("kb-p-h109-q3", "f'=374/0.85=440 Hz"),
    ("kb-p-h044-q4", "l=8 m"),
    ("kb-p-h044-q4", "l'=8 m"),
    ("kb-p-h044-q4", "8 m"),
    ("kb-p-h093-q2", "v=3 m/s"),
    ("kb-p-h093-q2", "v'=3 m/s"),
    ("kb-p-h093-q2", "3"),
    ("kb-p-h096-q1", "v'=4 m/s"),
    ("kb-p-h096-q1", "v=4"),
    ("kb-m-h104-q2", "5+5i"),
    ("kb-m-028-q4", "100-5t"),
]

WRONG = [
    ("kb-m-h092-q1", "1+1=2√2"),
    ("kb-m-h092-q1", "b=4·sin(30°)=2√2"),
    ("kb-m-h092-q1", "b=4·sin(60°)=2√2"),
    ("kb-m-h092-q1", "4·sin(30°)=2√2"),
    ("kb-m-h092-q1", "2·1=2√2"),
    ("kb-m-h092-q1", "5-3=2√2"),
    ("kb-m-h092-q1", "√4=2√2"),
    ("kb-m-h092-q1", "b=4·sin(45°)=2"),
    ("kb-m-266-q5", "2+1=3√3"),
    ("kb-m-266-q5", "3·1=3√3"),
    ("kb-m-266-q5", "6-3=3√3"),
    ("kb-m-266-q5", "√9=3√3"),
    ("kb-m-266-q5", "6·sin(30°)=3√3"),
    ("kb-m-266-q5", "√(6²-3²)=3"),
    ("kb-m-h175-q2", "1+1=2√2"),
    ("kb-m-h175-q2", "2·1=2√2"),
    ("kb-m-h175-q2", "5-3=2√2"),
    ("kb-m-h175-q2", "4/2=2√2"),
    ("kb-m-h059-q3", "1+1=2π"),
    ("kb-m-h059-q3", "2·1=2π"),
    ("kb-m-h059-q3", "5-3=2π"),
    ("kb-m-h059-q3", "6/3=2π"),
    ("kb-m-h066-q3", "1+1=2π"),
    ("kb-m-h066-q3", "2·1=2π"),
    ("kb-m-h066-q3", "5-3=2π"),
    ("kb-m-035-q1", "-3+1=-2x+3y-1"),
    ("kb-m-035-q1", "-2·1=-2x+3y-1"),
    ("kb-m-034-q1", "1+1=2x²+x"),
    ("kb-m-034-q1", "5-3=2x²+x"),
    ("kb-m-034-q1", "2·1=2x²+x"),
    ("kb-m-036-q1", "1+1=2x²+3x-1"),
    ("kb-m-036-q1", "3-1=2x²+3x-1"),
    ("kb-m-038-q1", "3+1=4a+4"),
    ("kb-m-038-q1", "2+2=4a+4"),
    ("kb-m-038-q1", "4·1=4a+4"),
    ("kb-m-026-q1", "2+1=3ab"),
    ("kb-m-026-q1", "3·1=3ab"),
    ("kb-m-026-q1", "6-3=3ab"),
    ("kb-m-027-q1", "1+1=2x-5"),
    ("kb-m-027-q1", "5-3=2x-5"),
    ("kb-m-027-q3", "1+1=2x-3"),
    ("kb-m-027-q3", "2·1=2x-3"),
    ("kb-m-025-q3", "2+1=3n+3"),
    ("kb-m-025-q3", "3·1=3n+3"),
    ("kb-m-030-q1", "1+1=2n+1"),
    ("kb-m-030-q1", "5-3=2n+1"),
    ("kb-m-285-q3", "P(yellow)=6/11"),
    ("kb-m-285-q3", "P(gelb)=6/11"),
    ("kb-m-285-q3", "P(jaune)=6/11"),
    ("kb-m-285-q3", "P(gialla)=6/11"),
    ("kb-m-285-q3", "P(not red)=6/11"),
    ("kb-m-285-q3", "P(nicht rot)=6/11"),
    ("kb-m-285-q3", "P(non bleue)=6/11"),
    ("kb-m-285-q3", "P(not yellow)=5/11"),
    ("kb-m-311-q1", "P(3 Kopf)=3/8"),
    ("kb-m-311-q1", "P(2 Zahl)=3/8"),
    ("kb-m-311-q1", "P(1 Kopf)=3/8"),
    ("kb-m-311-q1", "P(Kopf)=3/8"),
    ("kb-m-311-q1", "P(2 Kopf)=5/8"),
    ("kb-m-311-q3", "P(2 Kopf)=7/8"),
    ("kb-m-311-q3", "P(nicht Kopf)=7/8"),
    ("kb-m-287-q1", "P(3 Kopf)=1/4"),
    ("kb-m-287-q1", "P(Kopf)=1/4"),
    ("kb-m-287-q1", "P(nicht Kopf)=1/4"),
    ("kb-m-309-q3", "P(nicht rot)=1/3"),
    ("kb-m-309-q3", "P(not red)=1/3"),
    ("kb-m-309-q3", "P(non rouge)=1/3"),
    ("kb-p-h109-q3", "f_0=440 Hz"),
    ("kb-p-h109-q3", "f0=440 Hz"),
    ("kb-p-h109-q3", "f_S=440 Hz"),
    ("kb-p-h109-q3", "f_Q=440 Hz"),
    ("kb-p-h109-q3", "f'=400 Hz"),
    ("kb-p-h109-q3", "v'=440 Hz"),
    ("kb-p-h109-q3", "λ'=440 Hz"),
    ("kb-p-h109-q3", "f_B=440 m"),
    ("kb-p-h109-q3", "T'=440 Hz"),
    ("kb-p-h044-q4", "l_0=8 m"),
    ("kb-p-h044-q4", "l0=8"),
    ("kb-p-h044-q4", "L_0=8 m"),
    ("kb-p-h093-q2", "v_0=3 m/s"),
    ("kb-p-h093-q2", "v0=3"),
    ("kb-p-h096-q1", "v_0=4 m/s"),
    ("kb-m-h104-q2", "4+1=5+5i"),
    ("kb-m-h104-q2", "5·1=5+5i"),
    ("kb-m-028-q4", "99+1=100-5t"),
]


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
@pytest.mark.parametrize(("exercise", "answer"), RIGHT)
def test_answer_is_right(exercise: str, answer: str, locale: str) -> None:
    assert judge_challenge(answer, EXERCISES[exercise], locale=locale)


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
@pytest.mark.parametrize(("exercise", "answer"), WRONG)
def test_answer_is_wrong(exercise: str, answer: str, locale: str) -> None:
    assert not judge_challenge(answer, EXERCISES[exercise], locale=locale)


@pytest.mark.parametrize("answer", ["1+" * 200 + "1=2√2", "√(" * 80 + "8=2√2", "2=" * 150 + "2√2", "sin" * 100 + "=2√2", "P(not " + "a" * 400 + ")=6/11"])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

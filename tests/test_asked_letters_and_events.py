"""The letters, places and events a prompt asks for, in every language, and those of another
class, axis or event (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-p-h018-q1': {'prompt': 'Eine Zugkraft von 100 N wirkt unter 37° zur Horizontalen schräg nach oben. Wie '
                            'gross ist ihre waagrechte Komponente in N? ($\\cos 37^{\\circ} = 0.8$, nur '
                            'Zahlenwert)',
                  'correct_answer': '80',
                  'accepted_answers': ['80 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A pulling force of 100 N acts upward at 37° to the '
                                                    'horizontal. What is the magnitude of its horizontal '
                                                    'component in N? ($\\cos 37^{\\circ} = 0.8$, number '
                                                    'only)'},
                                   'fr': {'prompt': 'Une force de traction de 100 N est dirigée vers le haut '
                                                    "à 37° de l'horizontale. Quelle est l'intensité de sa "
                                                    'composante horizontale, en N\xa0? ($\\cos 37^{\\circ} = '
                                                    '0.8$, valeur numérique seulement)'},
                                   'it': {'prompt': "Una forza di trazione di 100 N è diretta verso l'alto a "
                                                    "37° rispetto all'orizzontale. Quanto vale in N la sua "
                                                    'componente orizzontale? ($\\cos 37^{\\circ} = 0.8$, '
                                                    'solo il valore numerico)'}}},
 'kb-p-031-q1': {'prompt': 'Eine Schülerin hat eine Masse von 50 kg. Wie gross ist ihre Gewichtskraft in N? '
                           '($g = 10$ N/kg, nur den Zahlenwert eingeben)',
                 'correct_answer': '500',
                 'accepted_answers': ['500 N'],
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A student has a mass of 50 kg. What is her weight in N? '
                                                   '(Take $g = 10$ N/kg; enter the number only)'},
                                  'fr': {'prompt': 'Une élève a une masse de 50 kg. Quel est son poids en '
                                                   'N\xa0? (Prends $g = 10$ N/kg, saisis seulement la '
                                                   'valeur)'},
                                  'it': {'prompt': "Un'allieva ha una massa di 50 kg. Qual è la sua forza "
                                                   'peso in N? (Prendi $g = 10$ N/kg, inserisci solo il '
                                                   'valore)'}}},
 'kb-p-h010-q2': {'prompt': 'Ein Körper der Masse 6 kg befindet sich auf der Mondoberfläche, wo die '
                            'Fallbeschleunigung 1.6 m/s² beträgt. Wie gross ist seine Gewichtskraft in N? '
                            '(nur Zahl)',
                  'correct_answer': '9.6',
                  'accepted_answers': ['9.6 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A body of mass 6 kg is on the surface of the Moon, '
                                                    'where the gravitational acceleration is 1.6 m/s². What '
                                                    'is its weight in N? (number only)'},
                                   'fr': {'prompt': 'Un corps de masse 6 kg se trouve à la surface de la '
                                                    "Lune, où l'accélération de la pesanteur vaut 1.6 m/s². "
                                                    'Quel est son poids en N\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un corpo di massa 6 kg si trova sulla superficie della '
                                                    "Luna, dove l'accelerazione di gravità vale 1.6 m/s². "
                                                    'Qual è la sua forza peso in N? (solo il numero)'}}},
 'kb-m-p089-q4': {'prompt': 'Ein Rechteck hat einen Flächeninhalt von 36 cm² und ist 12 cm lang. Wie viele '
                            'Zentimeter ist es breit?',
                  'correct_answer': '3',
                  'accepted_answers': ['3 cm'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A rectangle has an area of 36 cm² and is 12 cm long. '
                                                    'How many centimetres wide is it?'},
                                   'fr': {'prompt': 'Un rectangle a une aire de 36 cm² et mesure 12 cm de '
                                                    'long. Combien de centimètres mesure sa largeur\xa0?'},
                                   'it': {'prompt': "Un rettangolo ha un'area di 36 cm² ed è lungo 12 cm. "
                                                    'Quanti centimetri è largo?'}}},
 'kb-m-p082-q4': {'prompt': 'Vom Dorfplatz gehst du 50 m nach Südosten zum Laden und dann auf demselben Weg '
                            '20 m zurück. Wie viele Meter bist du jetzt vom Dorfplatz entfernt?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 m', '30 Meter'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From the square you walk 50 m southeast to the shop and '
                                                    'then 20 m back the same way. How many metres are you '
                                                    'from the square now?'},
                                   'fr': {'prompt': 'Depuis la place, tu marches 50 m vers le sud-est '
                                                    "jusqu'au magasin, puis tu reviens de 20 m par le même "
                                                    'chemin. À combien de mètres de la place es-tu '
                                                    'maintenant\xa0?'},
                                   'it': {'prompt': 'Dalla piazza cammini 50 m verso sud-est fino al negozio '
                                                    'e poi torni indietro di 20 m sulla stessa strada. A '
                                                    'quanti metri dalla piazza sei ora?'}}},
 'kb-m-h077-q2': {'prompt': 'Die Abbildung zeigt den Graphen einer Sinusfunktion. Wo liegt die '
                            'Gleichgewichtslage?',
                  'correct_answer': '2',
                  'accepted_answers': ['y=2'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the graph of a sinusoidal function. '
                                                    'What is the equilibrium position?'},
                                   'fr': {'prompt': "La figure montre le graphe d'une fonction sinusoïdale. "
                                                    "Quelle est la position d'équilibre\xa0?"},
                                   'it': {'prompt': 'La figura mostra il grafico di una funzione '
                                                    'sinusoidale. Qual è la posizione di equilibrio?'}}},
 'kb-m-h245-q2': {'prompt': 'In einem Beutel sind 5 rote und 5 blaue Kugeln, zusammen 10. Man zieht '
                            'nacheinander 2 ohne Zurücklegen. Wie gross ist die Wahrscheinlichkeit, zuerst '
                            'Rot und dann Blau zu ziehen? Gib das Ergebnis als Bruch an.',
                  'correct_answer': '5/18',
                  'accepted_answers': ['25/90'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A bag holds 5 red and 5 blue balls, 10 in all. You draw '
                                                    '2 one after the other without putting them back. What '
                                                    'is the probability of red first, then blue? Give your '
                                                    'answer as a fraction.'},
                                   'fr': {'prompt': 'Un sac contient 5 boules rouges et 5 boules bleues, 10 '
                                                    "en tout. On en tire 2 l'une après l'autre sans remise. "
                                                    "Quelle est la probabilité de tirer d'abord une rouge, "
                                                    'puis une bleue\xa0? Donne le résultat sous forme de '
                                                    'fraction.'},
                                   'it': {'prompt': 'Un sacchetto contiene 5 palline rosse e 5 blu, 10 in '
                                                    "tutto. Se ne estraggono 2 una dopo l'altra senza "
                                                    'reinserimento. Qual è la probabilità di estrarre prima '
                                                    'una rossa e poi una blu? Scrivi il risultato come '
                                                    'frazione.'}}},
 'kb-m-h246-q2': {'prompt': 'Maschine $A$ stellt $\\frac{3}{5}$ aller Produkte her, davon sind '
                            '$\\frac{1}{10}$ defekt; Maschine $B$ stellt $\\frac{2}{5}$ her, davon sind '
                            '$\\frac{1}{5}$ defekt. Wie gross ist die Wahrscheinlichkeit, dass ein zufällig '
                            'gewähltes Produkt defekt ist?',
                  'correct_answer': '7/50',
                  'accepted_answers': ['0.14', '14%', '14 %', '14/100', '175/1250', '35/250'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Machine $A$ makes $\\frac{3}{5}$ of all products, '
                                                    '$\\frac{1}{10}$ of them faulty; machine $B$ makes '
                                                    '$\\frac{2}{5}$, $\\frac{1}{5}$ of them faulty. What is '
                                                    'the probability that a randomly chosen product is '
                                                    'faulty?'},
                                   'fr': {'prompt': 'La machine $A$ fabrique $\\frac{3}{5}$ de tous les '
                                                    'produits, dont $\\frac{1}{10}$ sont défectueux\xa0; la '
                                                    'machine $B$ en fabrique $\\frac{2}{5}$, dont '
                                                    '$\\frac{1}{5}$ sont défectueux. Quelle est la '
                                                    "probabilité qu'un produit pris au hasard soit "
                                                    'défectueux\xa0?'},
                                   'it': {'prompt': 'La macchina $A$ produce $\\frac{3}{5}$ di tutti i '
                                                    'prodotti, di cui $\\frac{1}{10}$ difettosi; la macchina '
                                                    '$B$ ne produce $\\frac{2}{5}$, di cui $\\frac{1}{5}$ '
                                                    'difettosi. Qual è la probabilità che un prodotto scelto '
                                                    'a caso sia difettoso?'}}},
 'kb-m-h247-q2': {'prompt': 'Aus Kiste 1 zieht man Rot mit Wahrscheinlichkeit $\\frac{2}{3}$, aus Kiste 2 '
                            'mit $\\frac{1}{3}$; beide Kisten sind gleich wahrscheinlich. Gezogen wurde Rot. '
                            'Wie gross ist die Wahrscheinlichkeit, dass die Kugel aus Kiste 1 stammt? Gib '
                            'das Ergebnis als Bruch an.',
                  'correct_answer': '2/3',
                  'accepted_answers': ['12/18', '6/9', '4/6'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From box 1 you draw red with probability '
                                                    '$\\frac{2}{3}$, from box 2 with $\\frac{1}{3}$; both '
                                                    'boxes are equally likely. The ball drawn is red. What '
                                                    'is the probability that it came from box 1? Give the '
                                                    'answer as a fraction.'},
                                   'fr': {'prompt': 'Dans la caisse 1, on tire une rouge avec la probabilité '
                                                    '$\\frac{2}{3}$, dans la caisse 2 avec $\\frac{1}{3}$\xa0'
                                                    '; les deux caisses sont équiprobables. La boule tirée '
                                                    "est rouge. Quelle est la probabilité qu'elle vienne de "
                                                    'la caisse 1\xa0? Donne le résultat sous forme de '
                                                    'fraction.'},
                                   'it': {'prompt': 'Dalla scatola 1 si estrae una rossa con probabilità '
                                                    '$\\frac{2}{3}$, dalla scatola 2 con $\\frac{1}{3}$; le '
                                                    'due scatole sono equiprobabili. La pallina estratta è '
                                                    'rossa. Qual è la probabilità che provenga dalla scatola '
                                                    '1? Scrivi il risultato come frazione.'}}},
 'zap-stoa-zap1-2024-4a-v1': {'prompt': 'Auf einem Backblech liegen 6 Reihen mit je 6 Guetzli. 9 Guetzli '
                                        'haben eine Schokoladenglasur, 12 einen Zuckerguss, die übrigen sind '
                                        'ohne Verzierung. Kein Guetzli hat beides. Welcher Anteil aller '
                                        'Guetzli ist ohne Verzierung? Gib den Anteil als vollständig '
                                        'gekürzten Bruch an.',
                              'correct_answer': '5/12',
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'On a baking tray there are 6 rows of 6 '
                                                                'Guetzli (biscuits) each. 9 biscuits have a '
                                                                'chocolate glaze, 12 have sugar icing, the '
                                                                'rest are undecorated. No biscuit has both. '
                                                                'What fraction of all the biscuits is '
                                                                'undecorated? Give the fraction in lowest '
                                                                'terms.'},
                                               'fr': {'prompt': 'Sur une plaque à gâteaux, il y a 6 rangées '
                                                                'de 6 biscuits chacune. 9 biscuits ont un '
                                                                'glaçage au chocolat, 12 un glaçage au '
                                                                'sucre, les autres sont sans décoration. '
                                                                "Aucun biscuit n'a les deux. Quelle part de "
                                                                'tous les biscuits est sans décoration\xa0? '
                                                                'Donne cette part sous forme de fraction '
                                                                'irréductible.'},
                                               'it': {'prompt': 'Su una teglia ci sono 6 file di 6 biscotti '
                                                                'ciascuna. 9 biscotti hanno una glassa al '
                                                                'cioccolato, 12 una glassa di zucchero, gli '
                                                                'altri sono senza decorazione. Nessun '
                                                                'biscotto ha entrambe. Quale frazione di '
                                                                'tutti i biscotti è senza decorazione? '
                                                                'Indica la frazione ridotta ai minimi '
                                                                'termini.'}}},
 'kb-m-105-q4': {'prompt': 'Das Säulendiagramm zeigt die Spenden der vier Klassen A, B, C und D. Wie viel '
                           'Prozent aller Spenden stammen von der Klasse B?',
                 'correct_answer': '30',
                 'accepted_answers': ['30%', '30 %', '30 Prozent'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The bar chart shows the donations of the four classes A, '
                                                   'B, C and D. What percentage of all donations comes from '
                                                   'class B?'},
                                  'fr': {'prompt': 'Le diagramme en barres montre les dons des quatre '
                                                   "classes A, B, C et D. Quel pourcentage de l'ensemble des "
                                                   'dons provient de la classe B\xa0?'},
                                  'it': {'prompt': 'Il diagramma a colonne mostra le donazioni delle quattro '
                                                   'classi A, B, C e D. Quale percentuale di tutte le '
                                                   'donazioni proviene dalla classe B?'}}},
 'kb-m-h132-q3': {'prompt': 'Das Kreisdiagramm zeigt eine Umfrage unter 60 Kindern. Wie viele Kinder gehören '
                            'zum Sektor $C$?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 Kinder', 'C=30'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The pie chart shows a survey of 60 children. How many '
                                                    'children belong to sector $C$?'},
                                   'fr': {'prompt': 'Le diagramme circulaire montre un sondage auprès de 60 '
                                                    "enfants. Combien d'enfants appartiennent au secteur "
                                                    '$C$\xa0?'},
                                   'it': {'prompt': 'Il diagramma a torta mostra un sondaggio tra 60 '
                                                    'bambini. Quanti bambini appartengono al settore $C$?'}}},
 'kb-m-296-q3': {'prompt': 'Das Säulendiagramm zeigt zwei Werte. Wievielmal so hoch wie die Säule A ist die '
                           'Säule B im Diagramm?',
                 'correct_answer': '3',
                 'accepted_answers': ['3-mal', '3 mal', '3x', 'dreimal', '3×', 'drei mal'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The bar chart shows two values. How many times as tall '
                                                   'as bar A is bar B in the chart?'},
                                  'fr': {'prompt': 'Le diagramme en barres montre deux valeurs. Dans le '
                                                   'diagramme, par combien faut-il multiplier la hauteur de '
                                                   'la barre A pour obtenir celle de la barre B\xa0?'},
                                  'it': {'prompt': 'Il diagramma a colonne mostra due valori. Nel diagramma, '
                                                   "per quanto bisogna moltiplicare l'altezza della colonna "
                                                   'A per ottenere quella della colonna B?'}}},
 'kb-m-205-q1': {'prompt': 'Die Gerade ist der Graph einer linearen Funktion. Bestimme die '
                           'Funktionsgleichung.',
                 'correct_answer': 'y=2x+1',
                 'accepted_answers': ['2x+1',
                                      'y=1+2x',
                                      '1+2x',
                                      'f(x)=2x+1',
                                      'f(x)=1+2x',
                                      'y=2*x+1',
                                      'y=2·x+1'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The line is the graph of a linear function. Find its '
                                                   'equation.'},
                                  'fr': {'prompt': "La droite est le graphe d'une fonction affine. Détermine "
                                                   'son expression.'},
                                  'it': {'prompt': 'La retta è il grafico di una funzione lineare. Determina '
                                                   'la sua equazione.'}}},
 'kb-m-p092-q1': {'prompt': 'Wie viel Uhr ist 1 Uhr nachmittags im 24-Stunden-Format?',
                  'correct_answer': '13',
                  'accepted_answers': ['13 Uhr', '13:00', '13:00 Uhr', '13 h'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 1 p.m. in 24-hour time?'},
                                   'fr': {'prompt': "Comment écrit-on 1 heure de l'après-midi en format 24 "
                                                    'heures\xa0?'},
                                   'it': {'prompt': "Come si scrive l'una del pomeriggio nel formato 24 "
                                                    'ore?'}}},
 'kb-m-h247-q1': {'prompt': 'Maschine $A$ stellt $\\frac{3}{5}$ aller Produkte her, davon sind '
                            '$\\frac{1}{10}$ defekt; Maschine $B$ stellt $\\frac{2}{5}$ aller Produkte her, '
                            'davon sind $\\frac{1}{5}$ defekt. Ein gezogenes Produkt ist defekt. Wie gross '
                            'ist die Wahrscheinlichkeit, dass es von $A$ stammt? Gib das Ergebnis als Bruch '
                            'an.',
                  'correct_answer': '3/7',
                  'accepted_answers': ['150/350', '75/175', '30/70', '15/35', '6/14'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Machine $A$ makes $\\frac{3}{5}$ of all products, '
                                                    '$\\frac{1}{10}$ of them faulty; machine $B$ makes '
                                                    '$\\frac{2}{5}$ of all products, $\\frac{1}{5}$ of them '
                                                    'faulty. A product picked is faulty. What is the '
                                                    'probability that it came from $A$? Give the answer as a '
                                                    'fraction.'},
                                   'fr': {'prompt': 'La machine $A$ fabrique $\\frac{3}{5}$ des produits, '
                                                    'dont $\\frac{1}{10}$ sont défectueux\xa0; la machine '
                                                    '$B$ fabrique $\\frac{2}{5}$ des produits, dont '
                                                    '$\\frac{1}{5}$ sont défectueux. Un produit tiré est '
                                                    "défectueux. Quelle est la probabilité qu'il vienne de "
                                                    '$A$\xa0? Donne le résultat sous forme de fraction.'},
                                   'it': {'prompt': 'La macchina $A$ produce $\\frac{3}{5}$ dei prodotti, di '
                                                    'cui $\\frac{1}{10}$ difettosi; la macchina $B$ produce '
                                                    '$\\frac{2}{5}$ dei prodotti, di cui $\\frac{1}{5}$ '
                                                    'difettosi. Un prodotto estratto è difettoso. Qual è la '
                                                    'probabilità che provenga da $A$? Scrivi il risultato '
                                                    'come frazione.'}}},
 'kb-m-h247-q4': {'prompt': 'Eine Krankheit kommt bei $\\frac{1}{5}$ der untersuchten Personen vor. Ein Test '
                            'fällt bei Kranken mit der Wahrscheinlichkeit $\\frac{4}{5}$ positiv aus, bei '
                            'Gesunden mit der Wahrscheinlichkeit $\\frac{1}{5}$. Eine Person wird positiv '
                            'getestet. Wie gross ist die Wahrscheinlichkeit, dass sie tatsächlich krank ist?',
                  'correct_answer': '1/2',
                  'accepted_answers': ['0.5',
                                       '50%',
                                       '50 %',
                                       '100/200',
                                       '50/100',
                                       '25/50',
                                       '20/40',
                                       '10/20',
                                       '5/10',
                                       '4/8',
                                       '2/4'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A disease occurs in $\\frac{1}{5}$ of the people '
                                                    'tested. A test is positive with probability '
                                                    '$\\frac{4}{5}$ for sick people and with probability '
                                                    '$\\frac{1}{5}$ for healthy people. A person tests '
                                                    'positive. What is the probability that this person is '
                                                    'really sick?'},
                                   'fr': {'prompt': 'Une maladie touche $\\frac{1}{5}$ des personnes '
                                                    'examinées. Un test est positif avec la probabilité '
                                                    '$\\frac{4}{5}$ chez les malades et avec la probabilité '
                                                    '$\\frac{1}{5}$ chez les personnes saines. Une personne '
                                                    "est testée positive. Quelle est la probabilité qu'elle "
                                                    'soit vraiment malade\xa0?'},
                                   'it': {'prompt': 'Una malattia colpisce $\\frac{1}{5}$ delle persone '
                                                    'esaminate. Un test risulta positivo con probabilità '
                                                    '$\\frac{4}{5}$ nei malati e con probabilità '
                                                    '$\\frac{1}{5}$ nei sani. Una persona risulta positiva. '
                                                    'Qual è la probabilità che sia davvero malata?'}}},
 'kb-m-311-q4': {'prompt': 'Auf drei Karten stehen 1, 2 und 3. Sie werden zufällig in eine Reihe gelegt und '
                           'bilden eine dreistellige Zahl. Wie gross ist die Wahrscheinlichkeit, dass diese '
                           'Zahl gerade ist? (als vollständig gekürzter Bruch)',
                 'correct_answer': '1/3',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Three cards show 1, 2 and 3. They are laid in a row at '
                                                   'random to form a three-digit number. What is the '
                                                   'probability that this number is even? (Give a fraction '
                                                   'in lowest terms)'},
                                  'fr': {'prompt': 'Trois cartes portent les nombres 1, 2 et 3. On les '
                                                   'aligne au hasard pour former un nombre à trois chiffres. '
                                                   'Quelle est la probabilité que ce nombre soit pair\xa0? '
                                                   '(Donne une fraction irréductible)'},
                                  'it': {'prompt': 'Su tre carte ci sono i numeri 1, 2 e 3. Si mettono in '
                                                   'fila a caso formando un numero di tre cifre. Qual è la '
                                                   'probabilità che questo numero sia pari? (Scrivi una '
                                                   'frazione ridotta ai minimi termini)'}}},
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
 'kb-m-p165-q3': {'prompt': '8 Bonbons werden gleichmässig auf 4 Kinder verteilt. Welchen Bruchteil aller '
                            'Bonbons bekommt jedes Kind? (Antworte mit einem Bruch.)',
                  'correct_answer': '1/4',
                  'accepted_answers': ['2/8'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '8 sweets are shared equally among 4 children. What '
                                                    'fraction of all the sweets does each child get? (Answer '
                                                    'with a fraction.)'},
                                   'fr': {'prompt': 'On partage 8 bonbons équitablement entre 4 enfants. '
                                                    'Quelle fraction de tous les bonbons chaque enfant '
                                                    'reçoit-il\xa0? (Réponds par une fraction.)'},
                                   'it': {'prompt': '8 caramelle vengono divise in parti uguali tra 4 '
                                                    'bambini. Quale frazione di tutte le caramelle riceve '
                                                    'ogni bambino? (Rispondi con una frazione.)'}}},
 'kb-m-h037-q4': {'prompt': 'Wo liegt die Nullstelle von $f(x)=\\sqrt{x}-3$?',
                  'correct_answer': '9',
                  'accepted_answers': ['x=9', '(9|0)', 'N(9|0)', '(9;0)', '(9, 0)', '(9,0)'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Where is the zero of $f(x)=\\sqrt{x}-3$?'},
                                   'fr': {'prompt': 'Où se trouve le zéro de $f(x)=\\sqrt{x}-3$\xa0?'},
                                   'it': {'prompt': 'Dove si trova lo zero di $f(x)=\\sqrt{x}-3$?'}}},
 'kb-m-h038-q3': {'prompt': 'Ein Zug fährt mit konstanter Geschwindigkeit von Bahnhof $A$ weg. Um 9.00 Uhr '
                            'ist er 30 km von $A$ entfernt, um 11.00 Uhr 150 km. Wie viele Kilometer ist er '
                            'um 12.30 Uhr von $A$ entfernt?',
                  'correct_answer': '240',
                  'accepted_answers': ['240 km', '240km'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A train travels away from station $A$ at constant '
                                                    'speed. At 9:00 it is 30 km from $A$, at 11:00 it is 150 '
                                                    'km from $A$. How many kilometres from $A$ is it at '
                                                    '12:30?'},
                                   'fr': {'prompt': "Un train s'éloigne de la gare $A$ à vitesse constante. "
                                                    'À 9 h 00, il est à 30 km de $A$, à 11 h 00 à 150 km. À '
                                                    'combien de kilomètres de $A$ se trouve-t-il à 12 h '
                                                    '30\xa0?'},
                                   'it': {'prompt': 'Un treno si allontana dalla stazione $A$ a velocità '
                                                    'costante. Alle 9.00 è a 30 km da $A$, alle 11.00 a 150 '
                                                    'km. A quanti chilometri da $A$ si trova alle 12.30?'}}},
 'kb-m-047-q4': {'prompt': 'Zwei Autos sind 300 km voneinander entfernt und fahren gleichzeitig mit 60 km/h '
                           'und 40 km/h aufeinander zu. Nach wie vielen Stunden sind sie noch 50 km '
                           'voneinander entfernt (bevor sie sich treffen)? (in Stunden)',
                 'correct_answer': '2.5',
                 'accepted_answers': ['5/2',
                                      '2 1/2',
                                      '2.5 h',
                                      '2.5 Std.',
                                      '2.5 Stunden',
                                      't=2.5',
                                      '2 h 30 min',
                                      '2h30min',
                                      '250/100',
                                      '125/50',
                                      '50/20',
                                      '25/10',
                                      '10/4'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Two cars are 300 km apart and set off at the same time '
                                                   'towards each other at 60 km/h and 40 km/h. After how '
                                                   'many hours are they 50 km apart (before they meet)? (in '
                                                   'hours)'},
                                  'fr': {'prompt': "Deux voitures sont à 300 km l'une de l'autre et partent "
                                                   "en même temps l'une vers l'autre à 60 km/h et 40 km/h. "
                                                   "Après combien d'heures sont-elles encore à 50 km l'une "
                                                   "de l'autre (avant de se croiser)\xa0? (en heures)"},
                                  'it': {'prompt': 'Due auto distano 300 km e partono contemporaneamente '
                                                   "l'una verso l'altra a 60 km/h e 40 km/h. Dopo quante ore "
                                                   'distano ancora 50 km (prima di incrociarsi)? (in ore)'}}},
 'kb-p-h107-q4': {'prompt': 'Ein Auto fährt mit konstant 20 m/s auf eine Felswand zu. 3 s nach dem Hupen '
                            'hört der Fahrer das Echo. Die Schallgeschwindigkeit ist 340 m/s. Wie viele '
                            'Meter war das Auto beim Hupen von der Felswand entfernt? (nur Zahl)',
                  'correct_answer': '540',
                  'accepted_answers': ['540 m'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A car drives at a constant 20 m/s towards a cliff. The '
                                                    'driver hears the echo 3 s after sounding the horn. The '
                                                    'speed of sound is 340 m/s. How many metres from the '
                                                    'cliff was the car when it sounded the horn? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Une voiture roule à 20 m/s constants vers une falaise. '
                                                    "Le conducteur entend l'écho 3 s après avoir klaxonné. "
                                                    'La vitesse du son est de 340 m/s. À combien de mètres '
                                                    'de la falaise se trouvait la voiture au moment du coup '
                                                    'de klaxon\xa0? (nombre seulement)'},
                                   'it': {'prompt': "Un'auto viaggia a 20 m/s costanti verso una parete di "
                                                    "roccia. Il conducente sente l'eco 3 s dopo aver suonato "
                                                    'il clacson. La velocità del suono è 340 m/s. A quanti '
                                                    "metri dalla parete si trovava l'auto quando ha suonato? "
                                                    '(solo il numero)'}}},
 'kb-p-h121-q4': {'prompt': 'Ein positiv geladenes Teilchen mit der spezifischen Ladung $\\frac{q}{m} = '
                            '5\\times 10^{7}$ C/kg tritt im Punkt $P$ der Grenze eines homogenen Magnetfelds '
                            'mit $2\\times 10^{6}$ m/s ins Feld ein; seine Geschwindigkeit bildet mit der '
                            'Grenze einen Winkel von 30° (das Feld steht senkrecht auf der Bewegungsebene, '
                            'auf einer Seite der Grenze liegt ein genügend grosses Feldgebiet), $B = 0.1$ T. '
                            'Wie viele m ist der Austrittspunkt von $P$ entfernt? (nur Zahl)',
                  'correct_answer': '0.4',
                  'accepted_answers': ['0.4 m'],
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
 'kb-m-h195-q2': {'prompt': 'Ein Punkt des Querschnitts einer Antenne $y^{2}=16x$ (Einheit: Meter) hat die '
                            '$x$-Koordinate 5. Wie viele Meter ist er vom Brennpunkt entfernt?',
                  'correct_answer': '9',
                  'accepted_answers': ['9 m', '9 Meter'],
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
 'kb-m-p235-q1': {'prompt': 'Vom Start gehst du 30 m nach Osten, dann weitere 45 m nach Osten. Wie viele '
                            'Meter bist du jetzt vom Start entfernt?',
                  'correct_answer': '75',
                  'accepted_answers': ['75 m', '75 Meter'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From the start you walk 30 m east, then another 45 m '
                                                    'east. How many metres are you from the start now?'},
                                   'fr': {'prompt': "Depuis le départ, tu marches 30 m vers l'est, puis "
                                                    "encore 45 m vers l'est. À combien de mètres du départ "
                                                    'es-tu maintenant\xa0?'},
                                   'it': {'prompt': 'Dalla partenza cammini 30 m verso est, poi altri 45 m '
                                                    'verso est. A quanti metri dalla partenza sei ora?'}}},
 'kb-m-h124-q1': {'prompt': 'Die Grundgesamtheit umfasst 20 Personen. Mit einer einfachen Zufallsstichprobe '
                            'wird 1 Person gezogen. Wie gross ist die Wahrscheinlichkeit, dass eine '
                            'bestimmte Person gezogen wird?',
                  'correct_answer': '1/20',
                  'accepted_answers': ['0.05', '5%', '5 %'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The population has 20 people. One person is drawn by '
                                                    'simple random sampling. What is the probability that a '
                                                    'given person is drawn?'},
                                   'fr': {'prompt': 'La population compte 20 personnes. On tire 1 personne '
                                                    'par échantillonnage aléatoire simple. Quelle est la '
                                                    "probabilité qu'une personne donnée soit tirée\xa0?"},
                                   'it': {'prompt': 'La popolazione conta 20 persone. Si estrae 1 persona '
                                                    'con un campionamento casuale semplice. Qual è la '
                                                    'probabilità che una certa persona venga estratta?'}}},
 'kb-m-210-q5': {'prompt': 'Eine Taxifahrt kostet 6 Fr. Grundgebühr und zusätzlich 3 Fr. pro Kilometer. Wie '
                           'viele Franken kostet eine Fahrt von 12 km?',
                 'correct_answer': '42',
                 'accepted_answers': ['42 Fr.', 'Fr. 42', 'Fr 42', '42 Franken', 'CHF 42', '42 CHF', 'y=42'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A taxi ride costs a basic fare of CHF 6 plus CHF 3 per '
                                                   'kilometre. How many francs does a 12 km ride cost?'},
                                  'fr': {'prompt': 'Une course en taxi coûte 6 francs de prise en charge '
                                                   'plus 3 francs par kilomètre. Combien de francs coûte une '
                                                   'course de 12 km\xa0?'},
                                  'it': {'prompt': 'Una corsa in taxi costa 6 franchi di tariffa base più 3 '
                                                   'franchi al chilometro. Quanti franchi costa una corsa di '
                                                   '12 km?'}}},
 'kb-m-233-q4': {'prompt': 'Der Graph einer quadratischen Funktion schneidet die $x$-Achse in (1,0) und '
                           '(5,0) und geht durch den Punkt $(0,-5)$. Bestimme die $y$-Koordinate des '
                           'Scheitelpunkts.',
                 'correct_answer': '4',
                 'accepted_answers': ['y=4'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The graph of a quadratic function meets the $x$-axis at '
                                                   '(1,0) and (5,0) and passes through the point $(0,-5)$. '
                                                   'Find the $y$-coordinate of its vertex.'},
                                  'fr': {'prompt': "La courbe d'une fonction du second degré coupe l'axe des "
                                                   '$x$ en (1\xa0; 0) et (5\xa0; 0) et passe par le point '
                                                   "$(0 ; -5)$. Trouve l'ordonnée de son sommet."},
                                  'it': {'prompt': "Il grafico di una funzione quadratica interseca l'asse "
                                                   '$x$ in (1; 0) e (5; 0) e passa per il punto $(0; -5)$. '
                                                   "Trova l'ordinata del vertice."}}},
 'zap-stoa-zap1-2014-3-v1': {'prompt': 'Ein Geschenkpaket hat die Form eines Quaders. Es ist 40 cm lang, und '
                                       'seine Höhe beträgt $\\frac{3}{4}$ seiner Breite. Um das Paket sind '
                                       'vier Bänder gebunden: Ein Band läuft der Länge nach über Oberseite, '
                                       'Stirnseite, Unterseite und die andere Stirnseite. Ein Band läuft '
                                       'waagrecht rundherum über die vier Seitenflächen. Zwei Bänder laufen '
                                       'quer rund um das Paket. Zusammen sind die Bänder 328 cm lang (ohne '
                                       'Knoten). Wie breit ist das Paket?',
                             'correct_answer': '16',
                             'accepted_answers': ['16 cm', '160 mm', 'b = 16 cm', 'b=16'],
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A gift parcel has the shape of a cuboid. It '
                                                               'is 40 cm long, and its height is '
                                                               '$\\frac{3}{4}$ of its width. Four ribbons '
                                                               'are tied around the parcel: one ribbon runs '
                                                               'lengthwise over the top, one end face, the '
                                                               'bottom and the other end face. One ribbon '
                                                               'runs horizontally all the way round over the '
                                                               'four side faces. Two ribbons run crosswise '
                                                               'around the parcel. Together the ribbons are '
                                                               '328 cm long (without knots). How wide is the '
                                                               'parcel?'},
                                              'fr': {'prompt': "Un paquet cadeau a la forme d'un pavé droit. "
                                                               'Il mesure 40 cm de long, et sa hauteur vaut '
                                                               '$\\frac{3}{4}$ de sa largeur. Quatre rubans '
                                                               'sont noués autour du paquet\xa0: un ruban '
                                                               'passe dans le sens de la longueur sur le '
                                                               "dessus, une face d'extrémité, le dessous et "
                                                               "l'autre face d'extrémité. Un ruban fait le "
                                                               "tour à l'horizontale sur les quatre faces "
                                                               'latérales. Deux rubans font le tour du '
                                                               'paquet dans le sens transversal. Ensemble, '
                                                               'les rubans mesurent 328 cm (sans les nœuds). '
                                                               'Quelle est la largeur du paquet\xa0?'},
                                              'it': {'prompt': 'Un pacco regalo ha la forma di un '
                                                               'parallelepipedo. È lungo 40 cm e la sua '
                                                               'altezza è $\\frac{3}{4}$ della sua '
                                                               'larghezza. Intorno al pacco sono legati '
                                                               'quattro nastri: un nastro corre nel senso '
                                                               'della lunghezza sopra, su una faccia di '
                                                               "testa, sotto e sull'altra faccia di testa. "
                                                               "Un nastro gira orizzontalmente tutt'intorno "
                                                               'sulle quattro facce laterali. Due nastri '
                                                               'girano trasversalmente intorno al pacco. '
                                                               'Insieme i nastri sono lunghi 328 cm (senza '
                                                               'nodi). Quanto è largo il pacco?'}}}}

RIGHT = [
    ("kb-p-h018-q1", "80 N", "de en fr it"),
    ("kb-p-h018-q1", "F=80 N", "de en fr it"),
    ("kb-p-h018-q1", "F_x=80 N", "de en fr it"),
    ("kb-p-h018-q1", "Fx=80", "de en fr it"),
    ("kb-p-h018-q1", "F_x=100·0.8=80 N", "de en fr it"),
    ("kb-p-h018-q1", "F_h=80 N", "de en fr it"),
    ("kb-p-h018-q1", "F_x=100·cos(37°)=80 N", "de en fr it"),
    ("kb-p-031-q1", "G=500 N", "de en fr it"),
    ("kb-p-031-q1", "F_G=500 N", "de en fr it"),
    ("kb-p-031-q1", "F_g=500 N", "de en fr it"),
    ("kb-p-031-q1", "F_G=50·10=500 N", "de en fr it"),
    ("kb-p-031-q1", "W=500 N", "en"),
    ("kb-p-031-q1", "W=50·10=500 N", "en"),
    ("kb-p-031-q1", "W=m·g=500 N", "en"),
    ("kb-p-031-q1", "P=500 N", "fr it"),
    ("kb-p-031-q1", "P=50·10=500 N", "fr it"),
    ("kb-p-h010-q2", "W=9.6 N", "en"),
    ("kb-p-h010-q2", "W=6·1.6=9.6 N", "en"),
    ("kb-p-h010-q2", "P=9.6 N", "fr it"),
    ("kb-p-h010-q2", "P=6·1.6=9.6 N", "fr it"),
    ("kb-m-p089-q4", "w=3", "en"),
    ("kb-m-p089-q4", "w=3 cm", "en"),
    ("kb-m-p089-q4", "b=3", "en"),
    ("kb-m-p089-q4", "l=3", "en"),
    ("kb-m-p089-q4", "w=36:12=3", "en"),
    ("kb-m-p082-q4", "30 m entfernt", "de"),
    ("kb-m-p082-q4", "30 m vom Dorfplatz entfernt", "de"),
    ("kb-m-p082-q4", "30 Meter vom Dorfplatz entfernt", "de"),
    ("kb-m-p082-q4", "30 m vom Dorfplatz", "de"),
    ("kb-m-p082-q4", "30 Meter entfernt", "de"),
    ("kb-m-p082-q4", "30 m away", "en"),
    ("kb-m-p082-q4", "30 m from the square", "en"),
    ("kb-m-p082-q4", "30 metres away from the square", "en"),
    ("kb-m-p082-q4", "30 metres away", "en"),
    ("kb-m-p082-q4", "30 m away from the square", "en"),
    ("kb-m-p082-q4", "30 m de la place", "fr"),
    ("kb-m-p082-q4", "30 m dalla piazza", "it"),
    ("kb-m-h077-q2", "y=2", "de"),
    ("kb-m-h077-q2", "2", "de"),
    ("kb-m-h077-q2", "bei y=2", "de"),
    ("kb-m-h077-q2", "bei 2", "de"),
    ("kb-m-h077-q2", "at y=2", "en"),
    ("kb-m-h077-q2", "at 2", "en"),
    ("kb-m-h077-q2", "à y=2", "fr"),
    ("kb-m-h077-q2", "en y=2", "fr"),
    ("kb-m-h077-q2", "a y=2", "it"),
    ("kb-m-h077-q2", "in y=2", "it"),
    ("kb-m-h077-q2", "d=2", "de en fr it"),
    ("kb-m-h077-q2", "y=(5+(-1))/2=2", "de en fr it"),
    ("kb-m-h245-q2", "P=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rot, blau)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(RB)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(red, blue)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rouge, bleue)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rossa, blu)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(Rot; Blau)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rot dann blau)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rot, blau)=5/10·5/9=5/18", "de en fr it"),
    ("kb-m-h246-q2", "P(defekt)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(D)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(faulty)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(défectueux)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(difettoso)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(defekt)=0.14", "de en fr it"),
    ("kb-m-h247-q2", "P(K1|R)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(Kiste 1|Rot)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(Kiste 1)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(box 1|red)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(box 1)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(caisse 1|rouge)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(scatola 1|rossa)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(K1)=2/3", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "36-21=15; 15/36=5/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "36-21=15; 15:36=5/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "6·6=36; 36-9-12=15; 15/36=5/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "15/36=5/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 der Guetzli", "de"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 aller Guetzli", "de"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 of the biscuits", "en"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 of all the biscuits", "en"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 des biscuits", "fr"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 dei biscotti", "it"),
    ("kb-m-105-q4", "30%", "de en fr it"),
    ("kb-m-105-q4", "B=30%", "de en fr it"),
    ("kb-m-105-q4", "B=450:1500=30%", "de en fr it"),
    ("kb-m-h132-q3", "C=30", "de en fr it"),
    ("kb-m-h132-q3", "30", "de en fr it"),
    ("kb-m-h132-q3", "C=60·0.5=30", "de en fr it"),
    ("kb-m-296-q3", "3", "de en fr it"),
    ("kb-m-296-q3", "3-mal", "de en fr it"),
    ("kb-m-296-q3", "B=30:10=3", "de en fr it"),
    ("kb-m-296-q3", "30:10=3", "de en fr it"),
    ("kb-m-205-q1", "y=2x+1", "de en fr it"),
    ("kb-m-205-q1", "f(x)=2x+1", "de en fr it"),
    ("kb-m-205-q1", "2x+1", "de en fr it"),
    ("kb-m-p092-q1", "13 Uhr", "de en fr it"),
    ("kb-m-p092-q1", "13", "de en fr it"),
    ("kb-m-p092-q1", "13:00", "de en fr it"),
    ("kb-m-p092-q1", "13 h", "de en fr it"),
    ("kb-m-h247-q1", "P(A|defekt)=3/7", "de en fr it"),
    ("kb-m-h247-q1", "P(A|D)=3/7", "de en fr it"),
    ("kb-m-h247-q4", "P(krank|positiv)=1/2", "de en fr it"),
    ("kb-m-h247-q4", "P(K|+)=1/2", "de en fr it"),
    ("kb-m-h247-q4", "P(malade|positive)=1/2", "de en fr it"),
    ("kb-m-311-q4", "P(gerade)=1/3", "de en fr it"),
    ("kb-m-311-q4", "P(even)=1/3", "de en fr it"),
    ("kb-m-285-q3", "P(nicht gelb)=6/11", "de en fr it"),
    ("kb-m-p165-q3", "1/4 der Bonbons", "de en fr it"),
    ("kb-m-h037-q4", "bei 9", "de en fr it"),
    ("kb-m-h037-q4", "bei x=9", "de en fr it"),
    ("kb-m-h038-q3", "240 km von A entfernt", "de en fr it"),
    ("kb-m-h038-q3", "240 km from A", "de en fr it"),
    ("kb-m-047-q4", "2.5 h", "de en fr it"),
    ("kb-p-h107-q4", "540 m entfernt", "de en fr it"),
    ("kb-p-h107-q4", "540 m von der Felswand entfernt", "de en fr it"),
    ("kb-p-h107-q4", "540 m from the cliff", "de en fr it"),
    ("kb-p-h107-q4", "540 m de la falaise", "de en fr it"),
    ("kb-p-h121-q4", "0.4 m von P entfernt", "de en fr it"),
    ("kb-p-h121-q4", "0.4 m from P", "de en fr it"),
    ("kb-m-h195-q2", "9 m vom Brennpunkt entfernt", "de en fr it"),
    ("kb-m-h195-q2", "9 m from the focus", "de en fr it"),
    ("kb-m-h195-q2", "9 m dal fuoco", "de en fr it"),
    ("kb-m-h195-q2", "9 m du foyer", "de en fr it"),
    ("kb-m-p235-q1", "75 m vom Start", "de en fr it"),
    ("kb-m-p235-q1", "75 m from the start", "de en fr it"),
    ("kb-m-p235-q1", "75 m du départ", "de en fr it"),
    ("kb-m-h124-q1", "1/20", "de en fr it"),
    ("kb-m-210-q5", "x=42", "de en fr it"),
    ("kb-m-210-q5", "y=42", "de en fr it"),
    ("kb-m-233-q4", "y=4", "de en fr it"),
    ("zap-stoa-zap1-2014-3-v1", "w=16", "de en fr it"),
    ("zap-stoa-zap1-2014-3-v1", "b=16", "de en fr it"),
]

WRONG = [
    ("kb-p-h018-q1", "F_y=80 N", "de en fr it"),
    ("kb-p-h018-q1", "F_v=80 N", "de en fr it"),
    ("kb-p-h018-q1", "F_x=60 N", "de en fr it"),
    ("kb-p-h018-q1", "F_x=100·0.6=80 N", "de en fr it"),
    ("kb-p-h018-q1", "F_z=80 N", "de en fr it"),
    ("kb-p-031-q1", "m=500 N", "de en fr it"),
    ("kb-p-031-q1", "W=400 N", "de en fr it"),
    ("kb-p-031-q1", "M=500 N", "de en fr it"),
    ("kb-p-031-q1", "P=400 N", "de en fr it"),
    ("kb-p-h010-q2", "P=9.6 Pa", "en"),
    ("kb-m-p089-q4", "w=4", "en"),
    ("kb-m-p089-q4", "A=3", "en"),
    ("kb-m-p089-q4", "V=3", "en"),
    ("kb-m-p089-q4", "t=3", "en"),
    ("kb-m-p082-q4", "20 m entfernt", "de"),
    ("kb-m-p082-q4", "30 m vom Laden entfernt", "de"),
    ("kb-m-p082-q4", "30 m vom Laden", "de"),
    ("kb-m-p082-q4", "30 cm entfernt", "de"),
    ("kb-m-p082-q4", "20 m away", "en"),
    ("kb-m-p082-q4", "30 m from the shop", "en"),
    ("kb-m-p082-q4", "30 m away from the shop", "en"),
    ("kb-m-p082-q4", "30 m du magasin", "fr"),
    ("kb-m-p082-q4", "20 m de la place", "fr"),
    ("kb-m-p082-q4", "30 m dal negozio", "it"),
    ("kb-m-p082-q4", "20 m dalla piazza", "it"),
    ("kb-m-h077-q2", "bei y=3", "de"),
    ("kb-m-h077-q2", "bei x=2", "de"),
    ("kb-m-h077-q2", "bei 3", "de"),
    ("kb-m-h077-q2", "at y=3", "en"),
    ("kb-m-h077-q2", "at x=2", "en"),
    ("kb-m-h077-q2", "à y=3", "fr"),
    ("kb-m-h077-q2", "en x=2", "fr"),
    ("kb-m-h077-q2", "a y=3", "it"),
    ("kb-m-h077-q2", "a x=2", "it"),
    ("kb-m-h077-q2", "x=2", "de en fr it"),
    ("kb-m-h077-q2", "x=(5-1)/2=2", "de en fr it"),
    ("kb-m-h245-q2", "P(blau, blau)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(BB)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(RR)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(BR)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(blau, rot)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rot)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rot, blau)=5/19", "de en fr it"),
    ("kb-m-h245-q2", "P(blue, red)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(R)=5/18", "de en fr it"),
    ("kb-m-h246-q2", "P(nicht defekt)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(A)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(B)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(not faulty)=7/50", "de en fr it"),
    ("kb-m-h246-q2", "P(defekt)=43/50", "de en fr it"),
    ("kb-m-h246-q2", "P(gut)=7/50", "de en fr it"),
    ("kb-m-h247-q2", "P(K2|R)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(R|K1)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(Kiste 2|Rot)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(Rot|Kiste 1)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(Kiste 2)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(K1|B)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(Rot)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(R)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(box 2)=2/3", "de en fr it"),
    ("kb-m-h247-q2", "P(K1|R)=1/3", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "36-21=16; 15/36=5/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "36-21=15; 15/36=7/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "36-21=15; 15/36=15/36", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "7/12 der Guetzli", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "36-21=15; 15/36", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "36-21=15; 15/35=5/12", "de en fr it"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 der Reihen", "de"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 des Zuckergusses", "de"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 of the rows", "en"),
    ("zap-stoa-zap1-2024-4a-v1", "7/12 of the biscuits", "en"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 des rangées", "fr"),
    ("zap-stoa-zap1-2024-4a-v1", "5/12 delle file", "it"),
    ("kb-m-105-q4", "A=30%", "de en fr it"),
    ("kb-m-105-q4", "C=30%", "de en fr it"),
    ("kb-m-105-q4", "D=30%", "de en fr it"),
    ("kb-m-105-q4", "A=450:1500=30%", "de en fr it"),
    ("kb-m-h132-q3", "A=30", "de en fr it"),
    ("kb-m-h132-q3", "B=30", "de en fr it"),
    ("kb-m-296-q3", "A=3", "de en fr it"),
    ("kb-m-205-q1", "x=2x+1", "de en fr it"),
    ("kb-m-205-q1", "x=1+2x", "de en fr it"),
    ("kb-m-p092-q1", "13 Stunden", "de en fr it"),
    ("kb-m-p092-q1", "13 hours", "de en fr it"),
    ("kb-m-h247-q1", "P(B|D)=3/7", "de en fr it"),
    ("kb-m-h247-q1", "P(D|A)=3/7", "de en fr it"),
    ("kb-m-h247-q4", "P(positiv|krank)=1/2", "de en fr it"),
    ("kb-m-h247-q4", "P(gesund|positiv)=1/2", "de en fr it"),
    ("kb-m-h247-q4", "P(krank|negativ)=1/2", "de en fr it"),
    ("kb-m-h247-q4", "P(malade|testée)=1/2", "de en fr it"),
    ("kb-m-311-q4", "P(ungerade)=1/3", "de en fr it"),
    ("kb-m-285-q3", "P(gelb)=6/11", "de en fr it"),
    ("kb-m-p165-q3", "1/4 der Kinder", "de en fr it"),
    ("kb-m-h037-q4", "bei y=9", "de en fr it"),
    ("kb-m-h038-q3", "240 km von B entfernt", "de en fr it"),
    ("kb-m-047-q4", "2.5 km entfernt", "de en fr it"),
    ("kb-m-047-q4", "2.5 h entfernt", "de en fr it"),
    ("kb-p-h107-q4", "540 m de klaxon", "de en fr it"),
    ("kb-p-h107-q4", "540 m von der", "de en fr it"),
    ("kb-p-h107-q4", "540 m vom Auto entfernt", "de en fr it"),
    ("kb-p-h121-q4", "0.4 m dal campo", "de en fr it"),
    ("kb-p-h121-q4", "0.4 m du champ", "de en fr it"),
    ("kb-m-h195-q2", "9 m vom Scheitel entfernt", "de en fr it"),
    ("kb-m-p235-q1", "75 m du jetzt", "de en fr it"),
    ("kb-m-p235-q1", "75 m de mètres", "de en fr it"),
    ("kb-m-h124-q1", "P(drawn|sampling)=1/20", "de en fr it"),
    ("kb-m-233-q4", "x=4", "de en fr it"),
]


@pytest.mark.parametrize(("exercise", "answer", "locales"), RIGHT)
def test_answer_is_right(exercise: str, answer: str, locales: str) -> None:
    for locale in locales.split():
        assert judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


@pytest.mark.parametrize(("exercise", "answer", "locales"), WRONG)
def test_answer_is_wrong(exercise: str, answer: str, locales: str) -> None:
    for locale in locales.split():
        assert not judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


def test_a_german_reader_writes_no_weight_w_or_p() -> None:
    assert not judge_challenge("W=500 N", EXERCISES["kb-p-031-q1"], locale="de")
    assert not judge_challenge("P=500 N", EXERCISES["kb-p-031-q1"], locale="de")


@pytest.mark.parametrize("answer", ["P(" + "a, " * 150 + "b)=5/18", "30 m" + " von" * 150, "P(" + "a" * 400 + "|b)=2/3", "x=" + "2" * 400 + "x"])
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

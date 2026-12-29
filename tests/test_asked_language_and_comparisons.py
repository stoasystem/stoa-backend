"""A number word in the language asked for, a chance of more than a number or of a colour, the word
that says which ones are counted, a time in English words and hours for minutes (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-e-text-7b-q1': {'prompt': 'Wie viele Kilometer lang ist das Rennen? Schreib ein englisches Zahlwort.',
                     'correct_answer': 'three',
                     'accepted_answers': ['3',
                                          'three kilometres',
                                          '3 kilometres',
                                          'three km',
                                          '3 km',
                                          'three kilometers',
                                          '3 kilometers'],
                     'subject_id': 'english',
                     'translations': {'en': {'prompt': 'How many kilometres long is the race? Write the '
                                                       'number as a word.'},
                                      'fr': {'prompt': 'Combien de kilomètres la course fait-elle\xa0? Écris '
                                                       'le nombre en anglais, en toutes lettres.'},
                                      'it': {'prompt': 'Quanto è lunga la gara, in chilometri? Scrivi il '
                                                       'numero in inglese, in lettere.'}}},
 'kb-e-text-7c-q7': {'prompt': 'Wie viele Nachrichten handeln nicht vom Katzenvideo? Schreib ein englisches '
                               'Zahlwort.',
                     'correct_answer': 'seven',
                     'accepted_answers': ['7', 'seven messages', '7 messages'],
                     'subject_id': 'english',
                     'translations': {'en': {'prompt': 'How many messages are not about the cat video? Write '
                                                       'the number as a word.'},
                                      'fr': {'prompt': 'Combien de messages ne parlent pas de la vidéo du '
                                                       'chat\xa0? Écris le nombre en anglais, en toutes '
                                                       'lettres.'},
                                      'it': {'prompt': 'Quanti messaggi non parlano del video del gatto? '
                                                       'Scrivi il numero in inglese, in lettere.'}}},
 'kb-e-text-9b-q8': {'prompt': 'Wie viele Pfund legt der Mann ins Glas? Schreib ein englisches Zahlwort.',
                     'correct_answer': 'twenty',
                     'accepted_answers': ['20', 'twenty pounds', '20 pounds', '£20', '£ 20'],
                     'subject_id': 'english',
                     'translations': {'en': {'prompt': 'How many pounds does the man put into the jar? Write '
                                                       'the number as a word.'},
                                      'fr': {'prompt': "Combien de livres l'homme met-il dans le bocal\xa0? "
                                                       'Écris le nombre en anglais, en toutes lettres.'},
                                      'it': {'prompt': "Quante sterline mette l'uomo nel barattolo? Scrivi "
                                                       'il numero in inglese, in lettere.'}}},
 'kb-e-p128-q2': {'prompt': 'Lies: There are three photos on the wall. Wie viele Fotos hängen an der Wand?',
                  'correct_answer': '3',
                  'accepted_answers': ['three', 'drei', '3 Fotos', 'drei Fotos', '3 photos', 'three photos'],
                  'subject_id': 'english',
                  'translations': {'en': {'prompt': 'Read: There are three photos on the wall. How many '
                                                    'photos are on the wall?'},
                                   'fr': {'prompt': 'Lis\xa0: There are three photos on the wall. Combien de '
                                                    'photos y a-t-il au mur\xa0?'},
                                   'it': {'prompt': 'Leggi: There are three photos on the wall. Quante foto '
                                                    'ci sono sulla parete?'}}},
 'kb-e-p003-q2': {'prompt': 'Wie viele Vokalbuchstaben hat das englische Alphabet?',
                  'correct_answer': '5',
                  'accepted_answers': ['five', 'fünf'],
                  'subject_id': 'english',
                  'translations': {'en': {'prompt': 'How many vowel letters does the English alphabet have?'},
                                   'fr': {'prompt': "Combien de voyelles l'alphabet anglais compte-t-il\xa0"
                                                    '?'},
                                   'it': {'prompt': "Quante vocali ha l'alfabeto inglese?"}}},
 'kb-m-286-q2': {'prompt': 'Aus zehn Karten mit den Zahlen 1, 2, 3, …, 10 ziehst du zufällig eine. Wie gross '
                           'ist die Wahrscheinlichkeit, dass die Zahl grösser als 7 ist? (als vollständig '
                           'gekürzter Bruch)',
                 'correct_answer': '3/10',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You draw one of ten cards numbered 1, 2, 3, …, 10 at '
                                                   'random. What is the probability that the number is '
                                                   'greater than 7? (Give a fraction in lowest terms)'},
                                  'fr': {'prompt': 'Tu tires au hasard une carte parmi dix cartes numérotées '
                                                   '1, 2, 3, …, 10. Quelle est la probabilité que le nombre '
                                                   'soit supérieur à 7\xa0? (Donne une fraction '
                                                   'irréductible)'},
                                  'it': {'prompt': 'Estrai a caso una di dieci carte numerate 1, 2, 3, …, '
                                                   '10. Qual è la probabilità che il numero sia maggiore di '
                                                   '7? (Scrivi una frazione ridotta ai minimi termini)'}}},
 'kb-m-308-q2': {'prompt': 'Du wirfst einen fairen Würfel. Wie gross ist die Wahrscheinlichkeit, dass die '
                           'Augenzahl höchstens 6 ist? (als ganze Zahl oder vollständig gekürzter Bruch)',
                 'correct_answer': '1',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You roll a fair die. What is the probability that the '
                                                   'score is at most 6? (Give a whole number or a fraction '
                                                   'in lowest terms)'},
                                  'fr': {'prompt': 'Tu lances un dé équilibré. Quelle est la probabilité '
                                                   "d'obtenir au plus 6\xa0? (Donne un nombre entier ou une "
                                                   'fraction irréductible)'},
                                  'it': {'prompt': 'Lanci un dado equilibrato. Qual è la probabilità che '
                                                   'esca al massimo 6? (Scrivi un numero intero o una '
                                                   'frazione ridotta ai minimi termini)'}}},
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
 'kb-m-h141-q3': {'prompt': 'Die Trefferwahrscheinlichkeit ist bei jedem Schuss $\\frac{2}{3}$. Wie gross '
                            'ist die Wahrscheinlichkeit, bei drei unabhängigen Schüssen mindestens einmal zu '
                            'treffen? Gib das Ergebnis als Bruch an.',
                  'correct_answer': '26/27',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The probability of a hit is $\\frac{2}{3}$ for each '
                                                    'shot. What is the probability of at least one hit in '
                                                    'three independent shots? Give the answer as a '
                                                    'fraction.'},
                                   'fr': {'prompt': 'La probabilité de toucher est $\\frac{2}{3}$ à chaque '
                                                    'tir. Quelle est la probabilité de toucher au moins une '
                                                    'fois lors de trois tirs indépendants\xa0? Donne le '
                                                    'résultat sous forme de fraction.'},
                                   'it': {'prompt': 'La probabilità di colpire è $\\frac{2}{3}$ a ogni tiro. '
                                                    'Qual è la probabilità di colpire almeno una volta in '
                                                    'tre tiri indipendenti? Scrivi il risultato come '
                                                    'frazione.'}}},
 'kb-m-h244-q2': {'prompt': 'Ein fairer Würfel wird geworfen; die Augenzahl ist gerade. Wie gross ist unter '
                            'dieser Bedingung die Wahrscheinlichkeit, dass sie grösser als 3 ist? Gib das '
                            'Ergebnis als Bruch an.',
                  'correct_answer': '2/3',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A fair die is rolled and the result is even. Given '
                                                    'this, what is the probability that it is greater than '
                                                    '3? Give the answer as a fraction.'},
                                   'fr': {'prompt': 'On lance un dé équilibré\xa0; le résultat est pair. '
                                                    "Sachant cela, quelle est la probabilité qu'il soit "
                                                    'supérieur à 3\xa0? Donne le résultat sous forme de '
                                                    'fraction.'},
                                   'it': {'prompt': 'Si lancia un dado equo; il risultato è pari. Sapendo '
                                                    'questo, qual è la probabilità che sia maggiore di 3? '
                                                    'Scrivi il risultato come frazione.'}}},
 'kb-m-285-q1': {'prompt': 'Im Beutel sind 3 rote und 2 weisse Kugeln. Wie gross ist die Wahrscheinlichkeit, '
                           'eine rote zu ziehen? (Kugeln bis auf die Farbe gleich, eine wird zufällig '
                           'gezogen; als vollständig gekürzter Bruch)',
                 'correct_answer': '3/5',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A bag holds 3 red and 2 white balls. What is the '
                                                   'probability of drawing a red one? (Balls identical '
                                                   'except for colour, one drawn at random; give a fraction '
                                                   'in lowest terms)'},
                                  'fr': {'prompt': 'Un sac contient 3 boules rouges et 2 blanches. Quelle '
                                                   'est la probabilité de tirer une rouge\xa0? (Boules '
                                                   'identiques sauf la couleur, une tirée au hasard\xa0; '
                                                   'donne une fraction irréductible)'},
                                  'it': {'prompt': 'Un sacchetto contiene 3 palline rosse e 2 bianche. Qual '
                                                   'è la probabilità di estrarne una rossa? (Palline uguali '
                                                   'tranne che per il colore, se ne estrae una a caso; '
                                                   'scrivi una frazione ridotta ai minimi termini)'}}},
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
 'kb-m-p141-q3': {'prompt': 'In einem Beutel sind 4 rote und 4 gelbe Kugeln. Du ziehst ohne hinzuschauen '
                            'eine Kugel. Wie gross ist die Wahrscheinlichkeit, eine rote Kugel zu ziehen? '
                            'Gib sie als Bruch an.',
                  'correct_answer': '1/2',
                  'accepted_answers': ['4/8', '2/4'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A bag holds 4 red and 4 yellow balls. You draw one ball '
                                                    'without looking. What is the probability of drawing a '
                                                    'red ball? Give it as a fraction.'},
                                   'fr': {'prompt': 'Un sac contient 4 boules rouges et 4 boules jaunes. Tu '
                                                    'tires une boule sans regarder. Quelle est la '
                                                    'probabilité de tirer une boule rouge\xa0? Donne-la sous '
                                                    'forme de fraction.'},
                                   'it': {'prompt': 'In un sacchetto ci sono 4 palline rosse e 4 gialle. '
                                                    'Peschi una pallina senza guardare. Qual è la '
                                                    'probabilità di pescare una pallina rossa? Indicala come '
                                                    'frazione.'}}},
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
 'kb-m-h137-q1': {'prompt': 'Ein Beutel enthält 5 rote und 3 blaue Kugeln, insgesamt 8. Du ziehst zufällig 2 '
                            'Kugeln ohne Zurücklegen. Wie gross ist die Wahrscheinlichkeit, 2 rote Kugeln zu '
                            'ziehen? Gib das Ergebnis als Bruch an.',
                  'correct_answer': '5/14',
                  'accepted_answers': ['10/28', '20/56'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A bag holds 5 red and 3 blue balls, 8 in total. You '
                                                    'draw 2 balls at random without replacement. What is the '
                                                    'probability of drawing 2 red balls? Give your answer as '
                                                    'a fraction.'},
                                   'fr': {'prompt': 'Un sac contient 5 boules rouges et 3 bleues, 8 en tout. '
                                                    'Tu en tires 2 au hasard, sans remise. Quelle est la '
                                                    'probabilité de tirer 2 boules rouges\xa0? Donne le '
                                                    'résultat sous forme de fraction.'},
                                   'it': {'prompt': 'Un sacchetto contiene 5 palline rosse e 3 blu, 8 in '
                                                    'tutto. Ne estrai 2 a caso, senza reimmissione. Qual è '
                                                    'la probabilità di estrarre 2 palline rosse? Scrivi il '
                                                    'risultato come frazione.'}}},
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
 'kb-m-289-q4': {'prompt': 'In einem Beutel sind 2 rote und 1 weisse Kugel (bis auf die Farbe gleich). Man '
                           'zieht eine Kugel, notiert die Farbe, legt sie zurück und zieht noch eine. Bei '
                           'zwei gleichen Farben gewinnt Lea, sonst Noah. Wie gross ist Leas '
                           'Gewinnwahrscheinlichkeit? (als vollständig gekürzter Bruch)',
                 'correct_answer': '5/9',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A bag holds 2 red balls and 1 white ball (identical '
                                                   'except for colour). You draw a ball, note its colour, '
                                                   'put it back and draw again. If both colours match, Lea '
                                                   "wins; otherwise Noah wins. What is Lea's probability of "
                                                   'winning? (Give a fraction in lowest terms)'},
                                  'fr': {'prompt': 'Un sac contient 2 boules rouges et 1 boule blanche '
                                                   '(identiques sauf la couleur). On tire une boule, on note '
                                                   'sa couleur, on la remet et on en tire une autre. Si les '
                                                   'deux couleurs sont identiques, Lea gagne\xa0; sinon Noah '
                                                   'gagne. Quelle est la probabilité que Lea gagne\xa0? '
                                                   '(Donne une fraction irréductible)'},
                                  'it': {'prompt': 'Un sacchetto contiene 2 palline rosse e 1 bianca (uguali '
                                                   'tranne che per il colore). Si estrae una pallina, si '
                                                   "annota il colore, la si rimette e se ne estrae un'altra. "
                                                   'Se i due colori sono uguali vince Lea, altrimenti vince '
                                                   'Noah. Qual è la probabilità di vincita di Lea? (Scrivi '
                                                   'una frazione ridotta ai minimi termini)'}}},
 'kb-m-p122-q1': {'prompt': 'Wie viele spitze Winkel hat ein rechtwinkliges Dreieck ausser dem rechten '
                            'Winkel?',
                  'correct_answer': '2',
                  'accepted_answers': ['2 spitze Winkel', 'zwei'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Apart from the right angle, how many acute angles does '
                                                    'a right-angled triangle have?'},
                                   'fr': {'prompt': "En plus de l'angle droit, combien d'angles aigus un "
                                                    'triangle rectangle a-t-il\xa0?'},
                                   'it': {'prompt': "Oltre all'angolo retto, quanti angoli acuti ha un "
                                                    'triangolo rettangolo?'}}},
 'kb-m-p095-q2': {'prompt': 'Ben hat 2 T-Shirts und 3 Hosen. Wie viele verschiedene Kombinationen aus einem '
                            'T-Shirt und einer Hose kann er anziehen?',
                  'correct_answer': '6',
                  'accepted_answers': ['6 Kombinationen', '6 Möglichkeiten'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Ben has 2 T-shirts and 3 pairs of trousers. How many '
                                                    'different combinations of one T-shirt and one pair of '
                                                    'trousers can he wear?'},
                                   'fr': {'prompt': 'Ben a 2 t-shirts et 3 pantalons. Combien de tenues '
                                                    "différentes composées d'un t-shirt et d'un pantalon "
                                                    'peut-il porter\xa0?'},
                                   'it': {'prompt': 'Ben ha 2 magliette e 3 pantaloni. Quante combinazioni '
                                                    'diverse di una maglietta e un paio di pantaloni può '
                                                    'indossare?'}}},
 'kb-m-091-q4': {'prompt': 'Ein Rechteck hat den Umfang 30 cm, die Länge ist 3 cm grösser als die Breite. '
                           'Bestimme Länge und Breite. (Zuerst die Länge, dann die Breite, in cm, durch ein '
                           'Semikolon getrennt)',
                 'correct_answer': '9; 6',
                 'accepted_answers': ['9;6', '9 ; 6', '9 ;6', '9, 6', '9 cm, 6 cm', '9 cm; 6 cm', '9cm;6cm'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A rectangle has a perimeter of 30 cm, and its length is '
                                                   '3 cm more than its width. Find the length and the width. '
                                                   '(Length first, then width, in cm, separated by a '
                                                   'semicolon)'},
                                  'fr': {'prompt': 'Un rectangle a un périmètre de 30 cm et sa longueur '
                                                   'dépasse sa largeur de 3 cm. Trouve la longueur et la '
                                                   "largeur. (D'abord la longueur, puis la largeur, en cm, "
                                                   'séparées par un point-virgule)'},
                                  'it': {'prompt': 'Un rettangolo ha perimetro 30 cm e la lunghezza supera '
                                                   'la larghezza di 3 cm. Trova lunghezza e larghezza. '
                                                   '(Prima la lunghezza, poi la larghezza, in cm, separate '
                                                   'da un punto e virgola)'}}},
 'kb-m-091-q5': {'prompt': 'Eine Gruppe kauft 20 Kinobillette. Ein Erwachsenenbillett kostet 30 Fr., ein '
                           'Schülerbillett 15 Fr., zusammen 420 Fr. Wie viele Billette jeder Sorte werden '
                           'gekauft? (Zuerst Erwachsene, dann Schüler, durch ein Semikolon getrennt)',
                 'correct_answer': '8; 12',
                 'accepted_answers': ['8;12', '8 ; 12', '8 ;12', '8, 12'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A group buys 20 cinema tickets. An adult ticket costs 30 '
                                                   'CHF and a student ticket 15 CHF; the total is 420 CHF. '
                                                   'How many tickets of each kind are bought? (Adult first, '
                                                   'then student, separated by a semicolon)'},
                                  'fr': {'prompt': 'Un groupe achète 20 billets de cinéma. Un billet adulte '
                                                   'coûte 30 fr., un billet élève 15 fr., pour un total de '
                                                   '420 fr. Combien de billets de chaque sorte sont '
                                                   "achetés\xa0? (D'abord adultes, puis élèves, séparés par "
                                                   'un point-virgule)'},
                                  'it': {'prompt': 'Un gruppo compra 20 biglietti del cinema. Un biglietto '
                                                   'adulti costa 30 fr., uno studenti 15 fr., in tutto 420 '
                                                   'fr. Quanti biglietti di ciascun tipo vengono comprati? '
                                                   '(Prima adulti, poi studenti, separati da un punto e '
                                                   'virgola)'}}},
 'kb-m-092-q3': {'prompt': 'Die Orte $A$ und $B$ sind 36 km voneinander entfernt. Eine Velofahrerin startet '
                           'in $A$, gleichzeitig startet ein Fussgänger in $B$. Bewegen sie sich aufeinander '
                           'zu, treffen sie sich nach 2 Stunden. Bewegen sich beide in Richtung von $A$ nach '
                           '$B$, holt die Velofahrerin den Fussgänger nach 6 Stunden ein. Bestimme beide '
                           'Geschwindigkeiten. (Zuerst die Velofahrerin, dann der Fussgänger, in km/h, durch '
                           'ein Semikolon getrennt)',
                 'correct_answer': '12; 6',
                 'accepted_answers': ['12;6',
                                      '12 ; 6',
                                      '12 ;6',
                                      '12, 6',
                                      '12 km/h, 6 km/h',
                                      '12 km/h; 6 km/h',
                                      '12km/h;6km/h'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Places $A$ and $B$ are 36 km apart. A cyclist sets off '
                                                   'from $A$ and, at the same time, a walker sets off from '
                                                   '$B$. Moving towards each other, they meet after 2 hours. '
                                                   'If both move in the direction from $A$ to $B$, the '
                                                   'cyclist catches up with the walker after 6 hours. Find '
                                                   'both speeds. (Cyclist first, then walker, in km/h, '
                                                   'separated by a semicolon)'},
                                  'fr': {'prompt': 'Les localités $A$ et $B$ sont distantes de 36 km. Une '
                                                   'cycliste part de $A$ et, au même moment, un piéton part '
                                                   "de $B$. S'ils vont l'un vers l'autre, ils se croisent au "
                                                   "bout de 2 heures. S'ils se déplacent tous les deux dans "
                                                   'le sens de $A$ vers $B$, la cycliste rattrape le piéton '
                                                   "au bout de 6 heures. Trouve les deux vitesses. (D'abord "
                                                   'la cycliste, puis le piéton, en km/h, séparées par un '
                                                   'point-virgule)'},
                                  'it': {'prompt': 'Le località $A$ e $B$ distano 36 km. Una ciclista parte '
                                                   'da $A$ e, nello stesso momento, un pedone parte da $B$. '
                                                   "Andando l'uno verso l'altra si incontrano dopo 2 ore. Se "
                                                   'entrambi si muovono nella direzione da $A$ a $B$, la '
                                                   'ciclista raggiunge il pedone dopo 6 ore. Trova le due '
                                                   'velocità. (Prima la ciclista, poi il pedone, in km/h, '
                                                   'separate da un punto e virgola)'}}},
 'kb-m-228-q1': {'prompt': 'Ein Rechteck hat den Umfang 20 cm und den Flächeninhalt 24 cm². Bestimme Länge '
                           'und Breite. (In cm; die Länge ist grösser als die Breite. Schreibe zuerst die '
                           'Länge, dann die Breite, durch ein Semikolon getrennt.)',
                 'correct_answer': '6; 4',
                 'accepted_answers': ['6;4',
                                      '6 ; 4',
                                      '6 ;4',
                                      '6, 4',
                                      '6 cm, 4 cm',
                                      '6 cm; 4 cm',
                                      '6 cm;4 cm'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A rectangle has perimeter 20 cm and area 24 cm². Find '
                                                   'its length and width. (In cm; the length is greater than '
                                                   'the width. Write the length first, then the width, '
                                                   'separated by a semicolon.)'},
                                  'fr': {'prompt': 'Un rectangle a un périmètre de 20 cm et une aire de 24 '
                                                   'cm². Trouve sa longueur et sa largeur. (En cm\xa0; la '
                                                   "longueur est plus grande que la largeur. Écris d'abord "
                                                   'la longueur, puis la largeur, séparées par un '
                                                   'point-virgule.)'},
                                  'it': {'prompt': 'Un rettangolo ha perimetro 20 cm e area 24 cm². Trova la '
                                                   'lunghezza e la larghezza. (In cm; la lunghezza è '
                                                   'maggiore della larghezza. Scrivi prima la lunghezza, poi '
                                                   'la larghezza, separate da un punto e virgola.)'}}},
 'kb-m-189-q1': {'prompt': 'Die Diagonalen eines Rhombus sind 6 und 8 lang. Wie gross sind Seitenlänge und '
                           'Flächeninhalt? (in dieser Reihenfolge, durch Semikolon getrennt)',
                 'correct_answer': '5; 24',
                 'accepted_answers': ['5;24', '5 ; 24', '5 ;24', '5, 24'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The diagonals of a rhombus are 6 and 8 long. What are '
                                                   'its side length and its area? (in this order, separated '
                                                   'by a semicolon)'},
                                  'fr': {'prompt': "Les diagonales d'un losange mesurent 6 et 8. Quelles "
                                                   'sont la longueur de son côté et son aire\xa0? (dans cet '
                                                   'ordre, séparées par un point-virgule)'},
                                  'it': {'prompt': 'Le diagonali di un rombo misurano 6 e 8. Quanto valgono '
                                                   "la lunghezza del lato e l'area? (in quest'ordine, "
                                                   'separate da un punto e virgola)'}}},
 'kb-zap-stoa-zap1-2015-5-v1': {'prompt': 'Ein Glaser setzt ein rechteckiges Fenster aus den fünf '
                                          'rechteckigen Glasscheiben A, B, C, D und E zusammen (siehe '
                                          'Figur). Die Scheiben A, B, C und D haben alle denselben Umfang. '
                                          'Die Scheibe E hat einen Umfang von 55 cm. Wie gross ist der '
                                          'Umfang des ganzen Fensters?',
                                'correct_answer': '84',
                                'accepted_answers': ['84 cm', '84 Zentimeter'],
                                'subject_id': 'mathematics',
                                'translations': {'en': {'prompt': 'A glazier puts together a rectangular '
                                                                  'window from the five rectangular glass '
                                                                  'panes A, B, C, D and E (see figure). '
                                                                  'Panes A, B, C and D all have the same '
                                                                  'perimeter. Pane E has a perimeter of 55 '
                                                                  'cm. What is the perimeter of the whole '
                                                                  'window?'},
                                                 'fr': {'prompt': 'Un vitrier assemble une fenêtre '
                                                                  'rectangulaire à partir des cinq vitres '
                                                                  'rectangulaires A, B, C, D et E (voir la '
                                                                  'figure). Les vitres A, B, C et D ont '
                                                                  'toutes le même périmètre. La vitre E a un '
                                                                  'périmètre de 55 cm. Quel est le périmètre '
                                                                  'de toute la fenêtre\xa0?'},
                                                 'it': {'prompt': 'Un vetraio compone una finestra '
                                                                  'rettangolare con i cinque vetri '
                                                                  'rettangolari A, B, C, D ed E (vedi '
                                                                  'figura). I vetri A, B, C e D hanno tutti '
                                                                  'lo stesso perimetro. Il vetro E ha un '
                                                                  'perimetro di 55 cm. Qual è il perimetro '
                                                                  "dell'intera finestra?"}}},
 'kb-m-h246-q1': {'prompt': 'Kiste 1 enthält 2 rote und 1 weisse Kugel, Kiste 2 enthält 1 rote und 2 weisse '
                            'Kugeln. Man wählt zufällig eine Kiste, jede gleich wahrscheinlich, und zieht '
                            'daraus 1 Kugel. Wie gross ist die Wahrscheinlichkeit für Rot?',
                  'correct_answer': '1/2',
                  'accepted_answers': ['0.5', '50%', '50 %', '3/6'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Box 1 holds 2 red balls and 1 white ball, box 2 holds 1 '
                                                    'red ball and 2 white balls. A box is chosen, each '
                                                    'equally likely, and 1 ball is drawn from it. What is '
                                                    'the probability of red?'},
                                   'fr': {'prompt': 'La caisse 1 contient 2 boules rouges et 1 blanche, la '
                                                    'caisse 2 contient 1 boule rouge et 2 blanches. On '
                                                    'choisit une caisse, chacune avec la même probabilité, '
                                                    'puis on y tire 1 boule. Quelle est la probabilité de '
                                                    'tirer une rouge\xa0?'},
                                   'it': {'prompt': 'La scatola 1 contiene 2 palline rosse e 1 bianca, la '
                                                    'scatola 2 contiene 1 pallina rossa e 2 bianche. Si '
                                                    'sceglie una scatola, ognuna con la stessa probabilità, '
                                                    'e se ne estrae 1 pallina. Qual è la probabilità di '
                                                    'estrarre una rossa?'}}},
 'prozentrechnung-l4-c4': {'prompt': 'In einer Schachtel sind rote und blaue Murmeln im Verhältnis 2:3. Es '
                                     'sind 30 Murmeln insgesamt. Wie viele rote Murmeln gibt es?',
                           'correct_answer': '12',
                           'accepted_answers': ['12 Murmeln', '12 rote Murmeln'],
                           'subject_id': 'mathematics',
                           'translations': {'en': {'prompt': 'A box holds red and blue marbles in the ratio '
                                                             '2 : 3. There are 30 marbles in total. How many '
                                                             'red marbles are there?'},
                                            'fr': {'prompt': 'Une boîte contient des billes rouges et bleues '
                                                             'dans le rapport 2 : 3. Il y a 30 billes en '
                                                             'tout. Combien y a-t-il de billes rouges ?'},
                                            'it': {'prompt': 'In una scatola ci sono biglie rosse e blu nel '
                                                             'rapporto 2 : 3. In tutto le biglie sono 30. '
                                                             'Quante sono le biglie rosse?'}}},
 'kb-m-p037-q3': {'prompt': 'Lea sortiert Knöpfe nach Farbe und zählt: 7 rote und 4 blaue Knöpfe. Wie viele '
                            'rote Knöpfe sind es mehr als blaue?',
                  'correct_answer': '3',
                  'accepted_answers': ['3 Knöpfe', '3 rote Knöpfe'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Lea sorts buttons by colour and counts: 7 red and 4 '
                                                    'blue buttons. How many more red buttons are there than '
                                                    'blue ones?'},
                                   'fr': {'prompt': 'Léa trie des boutons par couleur et compte\xa0: 7 '
                                                    'boutons rouges et 4 boutons bleus. Combien y a-t-il de '
                                                    'boutons rouges de plus que de bleus\xa0?'},
                                   'it': {'prompt': 'Lea ordina dei bottoni per colore e conta: 7 bottoni '
                                                    'rossi e 4 bottoni blu. Quanti bottoni rossi ci sono in '
                                                    'più di quelli blu?'}}},
 'kb-m-285-q4': {'prompt': 'In einem Beutel sind 3 rote und einige weisse Kugeln (bis auf die Farbe gleich). '
                           'Die Wahrscheinlichkeit, zufällig eine rote zu ziehen, ist $\\frac{1}{4}$. Wie '
                           'viele weisse Kugeln sind im Beutel?',
                 'correct_answer': '9',
                 'accepted_answers': ['9 Kugeln', '9 weisse Kugeln'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A bag holds 3 red balls and some white balls (identical '
                                                   'except for colour). The probability of drawing a red '
                                                   'ball at random is $\\frac{1}{4}$. How many white balls '
                                                   'are in the bag?'},
                                  'fr': {'prompt': 'Un sac contient 3 boules rouges et quelques boules '
                                                   'blanches (identiques sauf la couleur). La probabilité de '
                                                   'tirer une rouge au hasard est $\\frac{1}{4}$. Combien y '
                                                   'a-t-il de boules blanches dans le sac\xa0?'},
                                  'it': {'prompt': 'Un sacchetto contiene 3 palline rosse e alcune bianche '
                                                   '(uguali tranne che per il colore). La probabilità di '
                                                   'estrarre a caso una rossa è $\\frac{1}{4}$. Quante '
                                                   'palline bianche ci sono nel sacchetto?'}}},
 'kb-m-288-q4': {'prompt': 'In einem undurchsichtigen Beutel sind insgesamt 20 rote und weisse Kugeln '
                           '(abgesehen von der Farbe gleich). Man zieht jeweils eine Kugel, notiert die '
                           'Farbe und legt sie zurück. Nach sehr vielen Zügen stabilisiert sich die relative '
                           'Häufigkeit für Rot bei 0.3. Wie viele rote Kugeln sind ungefähr im Beutel?',
                 'correct_answer': '6',
                 'accepted_answers': ['6 Kugeln', '6 rote Kugeln'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'An opaque bag holds 20 red and white balls in total '
                                                   '(identical apart from colour). Each time one ball is '
                                                   'drawn, its colour is noted and it is put back. After '
                                                   'very many draws, the relative frequency of red settles '
                                                   'at 0.3. About how many red balls are in the bag?'},
                                  'fr': {'prompt': 'Un sac opaque contient en tout 20 boules rouges et '
                                                   'blanches (identiques sauf la couleur). On tire une '
                                                   'boule, on note sa couleur et on la remet. Après de très '
                                                   'nombreux tirages, la fréquence du rouge se stabilise à '
                                                   '0.3. Combien de boules rouges le sac contient-il '
                                                   'environ\xa0?'},
                                  'it': {'prompt': 'Un sacchetto opaco contiene in tutto 20 palline rosse e '
                                                   'bianche (uguali tranne che per il colore). Si estrae una '
                                                   'pallina, se ne annota il colore e la si rimette. Dopo '
                                                   'moltissime estrazioni la frequenza del rosso si '
                                                   'stabilizza a 0.3. Circa quante palline rosse ci sono nel '
                                                   'sacchetto?'}}},
 'kb-m-p141-q2': {'prompt': 'In einem Beutel sind 5 rote und 2 blaue Kugeln. Wie viele blaue Kugeln musst du '
                            'dazulegen, damit eine rote und eine blaue Kugel gleich wahrscheinlich gezogen '
                            'werden?',
                  'correct_answer': '3',
                  'accepted_answers': ['3 Kugeln', '3 blaue Kugeln'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A bag holds 5 red balls and 2 blue balls. How many blue '
                                                    'balls must you add so that drawing red and drawing blue '
                                                    'are equally likely?'},
                                   'fr': {'prompt': 'Un sac contient 5 boules rouges et 2 boules bleues. '
                                                    'Combien de boules bleues faut-il ajouter pour que tirer '
                                                    'une rouge et tirer une bleue soient également '
                                                    'probables\xa0?'},
                                   'it': {'prompt': 'In un sacchetto ci sono 5 palline rosse e 2 blu. Quante '
                                                    'palline blu devi aggiungere perché pescare una rossa e '
                                                    'pescare una blu siano ugualmente probabili?'}}},
 'kb-m-p217-q2': {'prompt': 'Es gibt 42 rote und 30 gelbe Blumen. Wie viele rote Blumen sind es mehr als '
                            'gelbe?',
                  'correct_answer': '12',
                  'accepted_answers': ['12 Blumen', '12 rote Blumen'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'There are 42 red flowers and 30 yellow flowers. How '
                                                    'many more red flowers are there than yellow ones?'},
                                   'fr': {'prompt': 'Il y a 42 fleurs rouges et 30 fleurs jaunes. Combien y '
                                                    'a-t-il de fleurs rouges de plus que de fleurs jaunes\xa0'
                                                    '?'},
                                   'it': {'prompt': 'Ci sono 42 fiori rossi e 30 fiori gialli. Quanti fiori '
                                                    'rossi ci sono in più rispetto a quelli gialli?'}}},
 'kb-m-190-q3': {'prompt': 'Im Parallelogramm $ABCD$ ist $AB=x+2$ und $AD=2x-3$ (in cm). $ABCD$ ist ein '
                           'Rhombus. Wie lang ist seine Seite? (in cm)',
                 'correct_answer': '7',
                 'accepted_answers': ['7 cm'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In parallelogram $ABCD$, $AB=x+2$ and $AD=2x-3$ (in cm). '
                                                   '$ABCD$ is a rhombus. How long is its side? (in cm)'},
                                  'fr': {'prompt': 'Dans le parallélogramme $ABCD$, $AB=x+2$ et $AD=2x-3$ '
                                                   '(en cm). $ABCD$ est un losange. Quelle est la longueur '
                                                   'de son côté\xa0? (en cm)'},
                                  'it': {'prompt': 'Nel parallelogramma $ABCD$, $AB=x+2$ e $AD=2x-3$ (in '
                                                   'cm). $ABCD$ è un rombo. Quanto è lungo il suo lato? (in '
                                                   'cm)'}}},
 'kb-m-h096-q1': {'prompt': 'Ein Dreieck hat die Ecken $A(0, 0)$, $B(4, 0)$, $C(0, 3)$. Wie lang ist die '
                            'Seite $BC$?',
                  'correct_answer': '5',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A triangle has vertices $A(0, 0)$, $B(4, 0)$, $C(0, '
                                                    '3)$. How long is side $BC$?'},
                                   'fr': {'prompt': 'Un triangle a pour sommets A(0\xa0; 0), B(4\xa0; 0), '
                                                    'C(0\xa0; 3). Quelle est la longueur du côté $BC$\xa0?'},
                                   'it': {'prompt': 'Un triangolo ha vertici $A(0; 0)$, $B(4; 0)$, $C(0; '
                                                    '3)$. Quanto è lungo il lato $BC$?'}}},
 'kb-m-h096-q2': {'prompt': 'Ein Dreieck hat die Ecken $A(0, 0)$, $B(4, 0)$, $C(0, 3)$. Wie lang ist die '
                            'Seite $AB$?',
                  'correct_answer': '4',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A triangle has vertices $A(0, 0)$, $B(4, 0)$, $C(0, '
                                                    '3)$. How long is side $AB$?'},
                                   'fr': {'prompt': 'Un triangle a pour sommets A(0\xa0; 0), B(4\xa0; 0), '
                                                    'C(0\xa0; 3). Quelle est la longueur du côté $AB$\xa0?'},
                                   'it': {'prompt': 'Un triangolo ha vertici $A(0; 0)$, $B(4; 0)$, $C(0; '
                                                    '3)$. Quanto è lungo il lato $AB$?'}}},
 'kb-e-text-7a-q1': {'prompt': 'Um wie viel Uhr kommt der Fuchs jeden Abend? Schreib die Uhrzeit mit '
                               'englischen Wörtern.',
                     'correct_answer': 'half past eight',
                     'accepted_answers': ['at half past eight',
                                          'half-past eight',
                                          'at half-past eight',
                                          'half past 8',
                                          'at half past 8',
                                          'half past eight in the evening',
                                          'half past eight pm',
                                          'eight thirty',
                                          'at eight thirty',
                                          'eight-thirty',
                                          'eight thirty pm',
                                          'half eight',
                                          'at half eight',
                                          '8:30',
                                          '8.30',
                                          '8:30 pm',
                                          '8.30 pm',
                                          '20:30',
                                          '20.30'],
                     'subject_id': 'english',
                     'translations': {'en': {'prompt': 'At what time does the fox come every evening? Write '
                                                       'the time in English words.'},
                                      'fr': {'prompt': 'À quelle heure le renard vient-il chaque soir\xa0? '
                                                       "Écris l'heure en mots anglais."},
                                      'it': {'prompt': "A che ora arriva la volpe ogni sera? Scrivi l'ora "
                                                       'con parole inglesi.'}}},
 'zap-stoa-zap1-2011-8-v1': {'prompt': 'Ein Gartenteich wird über zwei Schläuche gefüllt. Mit Schlauch A '
                                       'allein dauert das Füllen 2 Stunden, mit Schlauch B allein 3 Stunden. '
                                       'Herr Keller öffnet beim leeren Teich beide Schläuche gleichzeitig. '
                                       'Nach 36 Minuten braucht er Schlauch A im Gemüsegarten und dreht ihn '
                                       'beim Teich ab. Wie viele Minuten dauert es von diesem Zeitpunkt an, '
                                       'bis der Teich voll ist?',
                             'correct_answer': '90',
                             'accepted_answers': ['90 min', '90 Minuten', '1 h 30 min'],
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A garden pond is filled through two hoses. '
                                                               'With hose A alone, filling takes 2 hours; '
                                                               'with hose B alone, 3 hours. Mr Keller opens '
                                                               'both hoses at the same time when the pond is '
                                                               'empty. After 36 minutes he needs hose A in '
                                                               'the vegetable garden and turns it off at the '
                                                               'pond. How many minutes does it take from '
                                                               'then on until the pond is full?'},
                                              'fr': {'prompt': 'Un étang de jardin est rempli par deux '
                                                               'tuyaux. Avec le tuyau A seul, le remplissage '
                                                               'dure 2 heures, avec le tuyau B seul 3 '
                                                               'heures. M. Keller ouvre les deux tuyaux en '
                                                               "même temps alors que l'étang est vide. Après "
                                                               '36 minutes, il a besoin du tuyau A dans le '
                                                               "potager et le ferme à l'étang. Combien de "
                                                               'minutes faut-il, à partir de ce moment, pour '
                                                               "que l'étang soit plein\xa0?"},
                                              'it': {'prompt': 'Un laghetto da giardino viene riempito con '
                                                               'due tubi. Con il solo tubo A il riempimento '
                                                               'dura 2 ore, con il solo tubo B 3 ore. Il '
                                                               'signor Keller apre contemporaneamente i due '
                                                               'tubi quando il laghetto è vuoto. Dopo 36 '
                                                               "minuti gli serve il tubo A nell'orto e lo "
                                                               'chiude al laghetto. Quanti minuti ci '
                                                               'vogliono da quel momento perché il laghetto '
                                                               'sia pieno?'}}},
 'zap-stoa-zap1-2006-9-v1': {'prompt': 'Herr und Frau Brunner räumen mit ihren zwei Kindern den Estrich auf. '
                                       'Ein Erwachsener schafft doppelt so viel wie ein Kind. Nach 3 Stunden '
                                       'haben die vier erst $\\frac{3}{8}$ der Arbeit erledigt. Dann hören '
                                       'die Kinder auf, und die Eltern arbeiten noch $2\\frac{1}{2}$ Stunden '
                                       'allein weiter. Danach helfen zwei befreundete Ehepaare mit. Wie '
                                       'viele Minuten brauchen die sechs Erwachsenen noch für die restliche '
                                       'Arbeit?',
                             'correct_answer': '100',
                             'accepted_answers': ['100 min', '100 Minuten', '1 h 40 min'],
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'Mr and Mrs Brunner clear out the attic with '
                                                               'their two children. An adult gets twice as '
                                                               'much done as a child. After 3 hours the four '
                                                               'of them have only finished $\\frac{3}{8}$ of '
                                                               'the work. Then the children stop, and the '
                                                               'parents carry on alone for another '
                                                               '$2\\frac{1}{2}$ hours. After that, two '
                                                               'couples who are friends of theirs help out. '
                                                               'How many minutes do the six adults still '
                                                               'need for the rest of the work?'},
                                              'fr': {'prompt': 'M. et Mme Brunner rangent le grenier avec '
                                                               'leurs deux enfants. Un adulte abat deux fois '
                                                               "plus de travail qu'un enfant. Après 3 "
                                                               "heures, à eux quatre, ils n'ont fait que "
                                                               '$\\frac{3}{8}$ du travail. Ensuite les '
                                                               'enfants arrêtent et les parents continuent '
                                                               'seuls pendant encore $2\\frac{1}{2}$ heures. '
                                                               "Puis deux couples d'amis viennent les aider. "
                                                               'Combien de minutes faut-il encore aux six '
                                                               'adultes pour le reste du travail\xa0?'},
                                              'it': {'prompt': 'Il signore e la signora Brunner riordinano '
                                                               'la soffitta con i loro due figli. Un adulto '
                                                               'lavora il doppio di un bambino. Dopo 3 ore, '
                                                               'in quattro, hanno sbrigato solo '
                                                               '$\\frac{3}{8}$ del lavoro. Poi i bambini '
                                                               'smettono e i genitori continuano da soli per '
                                                               'altre $2\\frac{1}{2}$ ore. In seguito li '
                                                               'aiutano due coppie di amici. Di quanti '
                                                               'minuti hanno ancora bisogno i sei adulti per '
                                                               'il resto del lavoro?'}}},
 'zap-stoa-zap1-2020-7-v1': {'prompt': 'Ein leerer Wassertank im Schulgarten fasst 2880 Liter. Er wird über '
                                       'drei Leitungen gefüllt: Die grosse Leitung liefert 36 Liter pro '
                                       'Minute, die beiden kleinen je 18 Liter pro Minute. Alle drei '
                                       'Leitungen werden gleichzeitig geöffnet. Nach 15 Minuten fällt die '
                                       'grosse Leitung aus, die beiden kleinen laufen weiter. Wie viele '
                                       'Minuten dauert es insgesamt, bis der Tank voll ist?',
                             'correct_answer': '65',
                             'accepted_answers': ['65 min', '1 h 5 min', '65 Minuten', '1 Std. 5 Min.'],
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'An empty water tank in the school garden '
                                                               'holds 2880 litres. It is filled through '
                                                               'three pipes: the large pipe delivers 36 '
                                                               'litres per minute, the two small ones 18 '
                                                               'litres per minute each. All three pipes are '
                                                               'opened at the same time. After 15 minutes '
                                                               'the large pipe fails; the two small ones '
                                                               'keep running. How many minutes does it take '
                                                               'in total until the tank is full?'},
                                              'fr': {'prompt': "Un réservoir d'eau vide dans le jardin de "
                                                               "l'école contient 2880 litres. Il est rempli "
                                                               'par trois conduites\xa0: la grande conduite '
                                                               'fournit 36 litres par minute, les deux '
                                                               'petites 18 litres par minute chacune. Les '
                                                               'trois conduites sont ouvertes en même temps. '
                                                               'Après 15 minutes, la grande conduite tombe '
                                                               'en panne\xa0; les deux petites continuent de '
                                                               'couler. Combien de minutes faut-il en tout '
                                                               'pour que le réservoir soit plein\xa0?'},
                                              'it': {'prompt': "Un serbatoio d'acqua vuoto nell'orto "
                                                               'scolastico contiene 2880 litri. Viene '
                                                               'riempito attraverso tre condotte: la '
                                                               'condotta grande fornisce 36 litri al minuto, '
                                                               'le due piccole 18 litri al minuto ciascuna. '
                                                               'Le tre condotte vengono aperte '
                                                               'contemporaneamente. Dopo 15 minuti la '
                                                               'condotta grande si guasta, le due piccole '
                                                               'continuano a funzionare. Quanti minuti ci '
                                                               'vogliono in tutto perché il serbatoio sia '
                                                               'pieno?'}}},
 'zap-stoa-zap1-d0837-1d-v1': {'prompt': 'Noah und Elif besuchen zusammen ein Konzert. Sie treffen sich um '
                                         '18.55 Uhr, der Weg zur Konzerthalle dauert 28 Minuten. Das Konzert '
                                         'beginnt um 19.35 Uhr und dauert 1 h 55 min, dazu kommt eine Pause '
                                         'von 25 Minuten. Nach dem Konzert essen die beiden noch etwas und '
                                         'verabschieden sich um 23.20 Uhr.\n'
                                         '\n'
                                         'Wie viele Minuten verbringen die beiden nach dem Konzert noch '
                                         'zusammen?',
                               'correct_answer': '85',
                               'accepted_answers': ['85 min', '85 Minuten', '1 h 25 min', '1h25min'],
                               'subject_id': 'math',
                               'translations': {'en': {'prompt': 'Noah and Elif go to a concert together. '
                                                                 'They meet at 18.55, and the walk to the '
                                                                 'concert hall takes 28 minutes. The concert '
                                                                 'starts at 19.35 and lasts 1 h 55 min, plus '
                                                                 'a 25-minute interval. After the concert '
                                                                 'the two have something to eat and say '
                                                                 'goodbye at 23.20.\n'
                                                                 '\n'
                                                                 'How many minutes do the two spend together '
                                                                 'after the concert?'},
                                                'fr': {'prompt': 'Noah et Elif vont ensemble à un concert. '
                                                                 'Ils se retrouvent à 18.55, et le trajet '
                                                                 "jusqu'à la salle de concert dure 28 "
                                                                 'minutes. Le concert commence à 19.35 et '
                                                                 "dure 1 h 55 min, auxquelles s'ajoute une "
                                                                 'pause de 25 minutes. Après le concert, les '
                                                                 'deux mangent encore quelque chose et se '
                                                                 'quittent à 23.20.\n'
                                                                 '\n'
                                                                 'Combien de minutes les deux passent-ils '
                                                                 'encore ensemble après le concert\xa0?'},
                                                'it': {'prompt': 'Noah ed Elif vanno insieme a un concerto. '
                                                                 'Si incontrano alle 18.55 e il tragitto '
                                                                 'fino alla sala concerti dura 28 minuti. Il '
                                                                 'concerto inizia alle 19.35 e dura 1 h 55 '
                                                                 'min, più una pausa di 25 minuti. Dopo il '
                                                                 'concerto i due mangiano ancora qualcosa e '
                                                                 'si salutano alle 23.20.\n'
                                                                 '\n'
                                                                 'Quanti minuti trascorrono ancora insieme i '
                                                                 'due dopo il concerto?'}}},
 'zap-stoa-zap1-d0829-3-v1': {'prompt': 'Schuhmacher Luca muss für ein Sportgeschäft 126 Paar Schuhe neu '
                                        'besohlen. Für ein Paar braucht er 8 Minuten. Nachdem er 96 Minuten '
                                        'gearbeitet hat, holt er seine zwei Lehrlinge zu Hilfe, die gleich '
                                        'schnell arbeiten. Wie viele Minuten brauchen die drei ab diesem '
                                        'Zeitpunkt noch, bis alle Schuhe fertig sind?',
                              'correct_answer': '304',
                              'accepted_answers': ['304 min',
                                                   '5 h 4 min',
                                                   '304 Minuten',
                                                   '5 Std. 4 Min.',
                                                   '5 Stunden 4 Minuten'],
                              'subject_id': 'math',
                              'translations': {'en': {'prompt': 'Shoemaker Luca has to resole 126 pairs of '
                                                                'shoes for a sports shop. One pair takes him '
                                                                '8 minutes. After working for 96 minutes, he '
                                                                'calls in his two apprentices to help, who '
                                                                'work just as fast. From then on, how many '
                                                                'more minutes do the three need until all '
                                                                'the shoes are done?'},
                                               'fr': {'prompt': 'Le cordonnier Luca doit ressemeler 126 '
                                                                'paires de chaussures pour un magasin de '
                                                                'sport. Pour une paire, il lui faut 8 '
                                                                'minutes. Après avoir travaillé 96 minutes, '
                                                                "il appelle ses deux apprentis à l'aide, qui "
                                                                'travaillent aussi vite. De combien de '
                                                                'minutes les trois ont-ils encore besoin à '
                                                                'partir de ce moment pour que toutes les '
                                                                'chaussures soient prêtes\xa0?'},
                                               'it': {'prompt': 'Il calzolaio Luca deve risuolare 126 paia '
                                                                'di scarpe per un negozio di articoli '
                                                                'sportivi. Per un paio impiega 8 minuti. '
                                                                'Dopo aver lavorato 96 minuti, chiama in '
                                                                'aiuto i suoi due apprendisti, che lavorano '
                                                                'alla stessa velocità. Quanti minuti '
                                                                'impiegano ancora i tre da quel momento '
                                                                'finché tutte le scarpe sono pronte?'}}},
 'kb-m-p062-q3': {'prompt': 'Wie viele Minuten sind 1 Stunde und 15 Minuten?',
                  'correct_answer': '75',
                  'accepted_answers': ['75 min', '75 Minuten'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many minutes are 1 hour and 15 minutes?'},
                                   'fr': {'prompt': 'Combien de minutes font 1 heure et 15 minutes\xa0?'},
                                   'it': {'prompt': 'Quanti minuti sono 1 ora e 15 minuti?'}}}}

RIGHT = [
    ("kb-e-text-7b-q1", "three", "de en fr it"),
    ("kb-e-text-7b-q1", "Three", "de en fr it"),
    ("kb-e-text-7b-q1", "3", "de en fr it"),
    ("kb-e-text-7b-q1", "three kilometres", "de en fr it"),
    ("kb-e-text-7b-q1", "3 km", "de en fr it"),
    ("kb-e-text-7b-q1", "three km", "de en fr it"),
    ("kb-e-text-7b-q1", "Three kilometres.", "de en fr it"),
    ("kb-e-text-7c-q7", "seven", "de en fr it"),
    ("kb-e-text-7c-q7", "7", "de en fr it"),
    ("kb-e-text-7c-q7", "seven messages", "de en fr it"),
    ("kb-e-text-7c-q7", "Seven", "de en fr it"),
    ("kb-e-text-9b-q8", "twenty", "de en fr it"),
    ("kb-e-text-9b-q8", "20", "de en fr it"),
    ("kb-e-text-9b-q8", "twenty pounds", "de en fr it"),
    ("kb-e-text-9b-q8", "£20", "de en fr it"),
    ("kb-e-text-9b-q8", "20 pounds", "de en fr it"),
    ("kb-e-p128-q2", "three", "de en fr it"),
    ("kb-e-p128-q2", "drei", "de en fr it"),
    ("kb-e-p128-q2", "3", "de en fr it"),
    ("kb-e-p128-q2", "3 Fotos", "de en fr it"),
    ("kb-e-p003-q2", "five", "de en fr it"),
    ("kb-e-p003-q2", "fünf", "de en fr it"),
    ("kb-e-p003-q2", "5", "de en fr it"),
    ("kb-m-286-q2", "P(X>7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(>7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(x>7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(X > 7) = 3/10", "de en fr it"),
    ("kb-m-286-q2", "P(grösser als 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(größer als 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(greater than 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(supérieur à 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(maggiore di 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(Zahl>7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(Zahl grösser als 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(number > 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P=3/10", "de en fr it"),
    ("kb-m-286-q2", "3/10", "de en fr it"),
    ("kb-m-286-q2", "P(X≥8)=3/10", "de en fr it"),
    ("kb-m-308-q2", "P(X≤6)=1", "de en fr it"),
    ("kb-m-308-q2", "P(≤6)=1", "de en fr it"),
    ("kb-m-308-q2", "P(höchstens 6)=1", "de en fr it"),
    ("kb-m-308-q2", "P(X<7)=1", "de en fr it"),
    ("kb-m-311-q3", "P(X≥1)=7/8", "de en fr it"),
    ("kb-m-311-q3", "P(mindestens eine Kopf)=7/8", "de en fr it"),
    ("kb-m-h141-q3", "P(X≥1)=26/27", "de en fr it"),
    ("kb-m-h244-q2", "2/3", "de en fr it"),
    ("kb-m-285-q1", "P(rote)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(rot)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(rouge)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(rossa)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(R)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(red)=3/5", "de en fr it"),
    ("kb-m-309-q3", "P(R)=1/3", "de en fr it"),
    ("kb-m-309-q3", "P(rouge)=1/3", "de en fr it"),
    ("kb-m-p141-q3", "P(R)=1/2", "de en fr it"),
    ("kb-m-p141-q3", "P(rot)=1/2", "de en fr it"),
    ("kb-m-285-q3", "P(nicht gelb)=6/11", "de en fr it"),
    ("kb-m-h137-q1", "5/14", "de en fr it"),
    ("kb-m-h245-q2", "P(RB)=5/18", "de en fr it"),
    ("kb-m-289-q4", "5/9", "de en fr it"),
    ("kb-m-p122-q1", "2 spitze", "de en fr it"),
    ("kb-m-p122-q1", "2 spitze Winkel", "de en fr it"),
    ("kb-m-p095-q2", "6 verschiedene", "de en fr it"),
    ("kb-m-p095-q2", "6 different", "de en fr it"),
    ("kb-m-p095-q2", "6 différentes", "de en fr it"),
    ("kb-m-091-q4", "Länge=9; Breite=6", "de en fr it"),
    ("kb-m-091-q4", "9; 6", "de en fr it"),
    ("kb-m-091-q4", "length=9; width=6", "de en fr it"),
    ("kb-m-091-q4", "longueur=9; largeur=6", "de en fr it"),
    ("kb-m-091-q4", "lunghezza=9; larghezza=6", "de en fr it"),
    ("kb-m-091-q4", "Breite=6; Länge=9", "de en fr it"),
    ("kb-m-091-q5", "Erwachsenenbillett=8; Schülerbillett=12", "de en fr it"),
    ("kb-m-091-q5", "Erwachsene=8; Schüler=12", "de en fr it"),
    ("kb-m-092-q3", "Velofahrerin=12; Fussgänger=6", "de en fr it"),
    ("kb-m-228-q1", "Länge=6; Breite=4", "de en fr it"),
    ("kb-m-228-q1", "length=6; width=4", "de en fr it"),
    ("kb-m-189-q1", "Seitenlänge=5; Flächeninhalt=24", "de en fr it"),
    ("kb-m-189-q1", "5; 24", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "84", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "U=84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "Umfang=84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "x=84", "de en fr it"),
    ("kb-m-h246-q1", "P(rouge)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(rossa)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(rot)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(red)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(Rot)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(rosso)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(R)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(Rouge)=50%", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 rote", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 red", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 rouges", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 rosse", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 rote Murmeln", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 Rote", "de en fr it"),
    ("kb-m-p037-q3", "3 rote", "de en fr it"),
    ("kb-m-p037-q3", "3 red", "de en fr it"),
    ("kb-m-p037-q3", "3 rouges", "de en fr it"),
    ("kb-m-p037-q3", "3 rossi", "de en fr it"),
    ("kb-m-p037-q3", "3 rote mehr", "de en fr it"),
    ("kb-m-p037-q3", "3 more red", "de en fr it"),
    ("kb-m-285-q4", "9 weisse", "de en fr it"),
    ("kb-m-285-q4", "9 weiße", "de en fr it"),
    ("kb-m-285-q4", "9 white", "de en fr it"),
    ("kb-m-285-q4", "9 blanches", "de en fr it"),
    ("kb-m-285-q4", "9 bianche", "de en fr it"),
    ("kb-m-288-q4", "6 rote", "de en fr it"),
    ("kb-m-288-q4", "6 red", "de en fr it"),
    ("kb-m-288-q4", "6 rouges", "de en fr it"),
    ("kb-m-288-q4", "6 rosse", "de en fr it"),
    ("kb-m-p141-q2", "3 blaue", "de en fr it"),
    ("kb-m-p141-q2", "3 blue", "de en fr it"),
    ("kb-m-p141-q2", "3 bleues", "de en fr it"),
    ("kb-m-p141-q2", "3 blu", "de en fr it"),
    ("kb-m-p217-q2", "12 rote", "de en fr it"),
    ("kb-m-p217-q2", "12 red", "de en fr it"),
    ("kb-m-p217-q2", "12 rouges", "de en fr it"),
    ("kb-m-p217-q2", "12 rossi", "de en fr it"),
    ("kb-m-190-q3", "lato=7", "de en fr it"),
    ("kb-m-190-q3", "lato = 7 cm", "de en fr it"),
    ("kb-m-190-q3", "Seite=7", "de en fr it"),
    ("kb-m-190-q3", "côté=7", "de en fr it"),
    ("kb-m-190-q3", "side=7", "de en fr it"),
    ("kb-m-190-q3", "Lato: 7 cm", "de en fr it"),
    ("kb-m-h096-q1", "lato=5", "de en fr it"),
    ("kb-m-h096-q1", "Seite=5", "de en fr it"),
    ("kb-m-h096-q1", "side=5", "de en fr it"),
    ("kb-m-h096-q1", "côté=5", "de en fr it"),
    ("kb-m-h096-q1", "BC=5", "de en fr it"),
    ("kb-m-h096-q2", "lato=4", "de en fr it"),
    ("kb-m-h096-q2", "AB=4", "de en fr it"),
    ("kb-e-text-7a-q1", "half past eight", "de en fr it"),
    ("kb-e-text-7a-q1", "at half past eight", "de en fr it"),
    ("kb-e-text-7a-q1", "every evening at half past eight", "de en fr it"),
    ("kb-e-text-7a-q1", "Every evening at half past eight.", "de en fr it"),
    ("kb-e-text-7a-q1", "at half past eight in the evening", "de en fr it"),
    ("kb-e-text-7a-q1", "half past eight p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "at half past eight p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "8:30 p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "8:30 pm", "de en fr it"),
    ("kb-e-text-7a-q1", "8.30 p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "at 8:30 p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "at 8:30", "de en fr it"),
    ("kb-e-text-7a-q1", "at eight-thirty", "de en fr it"),
    ("kb-e-text-7a-q1", "eight-thirty p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "at eight thirty in the evening", "de en fr it"),
    ("kb-e-text-7a-q1", "every evening at 8:30", "de en fr it"),
    ("kb-e-text-7a-q1", "every evening at eight thirty", "de en fr it"),
    ("kb-e-text-7a-q1", "half past eight every evening", "de en fr it"),
    ("kb-e-text-7a-q1", "at half past eight every evening", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1h30", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1 h 30", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1h 30", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1 h 30 min", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "90", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "90 min", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1h30min", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1 Std. 30", "de en fr it"),
    ("zap-stoa-zap1-2006-9-v1", "1h40", "de en fr it"),
    ("zap-stoa-zap1-2006-9-v1", "1 h 40", "de en fr it"),
    ("zap-stoa-zap1-2020-7-v1", "1h05", "de en fr it"),
    ("zap-stoa-zap1-2020-7-v1", "1 h 5", "de en fr it"),
    ("zap-stoa-zap1-2020-7-v1", "1 h 05", "de en fr it"),
    ("zap-stoa-zap1-d0837-1d-v1", "1h25", "de en fr it"),
    ("zap-stoa-zap1-d0837-1d-v1", "1 h 25", "de en fr it"),
    ("zap-stoa-zap1-d0829-3-v1", "5h04", "de en fr it"),
    ("zap-stoa-zap1-d0829-3-v1", "5 h 4", "de en fr it"),
    ("zap-stoa-zap1-d0829-3-v1", "5h4", "de en fr it"),
    ("kb-m-p062-q3", "75", "de en fr it"),
    ("kb-m-p062-q3", "75 min", "de en fr it"),
]

WRONG = [
    ("kb-e-text-7b-q1", "drei", "de en fr it"),
    ("kb-e-text-7b-q1", "trois", "de en fr it"),
    ("kb-e-text-7b-q1", "tre", "de en fr it"),
    ("kb-e-text-7b-q1", "Drei", "de en fr it"),
    ("kb-e-text-7b-q1", "drei Kilometer", "de en fr it"),
    ("kb-e-text-7b-q1", "trois kilomètres", "de en fr it"),
    ("kb-e-text-7b-q1", "tre chilometri", "de en fr it"),
    ("kb-e-text-7b-q1", "drei km", "de en fr it"),
    ("kb-e-text-7b-q1", "four", "de en fr it"),
    ("kb-e-text-7b-q1", "vier", "de en fr it"),
    ("kb-e-text-7b-q1", "tre km", "de en fr it"),
    ("kb-e-text-7c-q7", "sieben", "de en fr it"),
    ("kb-e-text-7c-q7", "sept", "de en fr it"),
    ("kb-e-text-7c-q7", "sette", "de en fr it"),
    ("kb-e-text-7c-q7", "sieben Nachrichten", "de en fr it"),
    ("kb-e-text-7c-q7", "eight", "de en fr it"),
    ("kb-e-text-9b-q8", "zwanzig", "de en fr it"),
    ("kb-e-text-9b-q8", "vingt", "de en fr it"),
    ("kb-e-text-9b-q8", "venti", "de en fr it"),
    ("kb-e-text-9b-q8", "zwanzig Pfund", "de en fr it"),
    ("kb-e-text-9b-q8", "thirty", "de en fr it"),
    ("kb-e-p128-q2", "four", "de en fr it"),
    ("kb-m-286-q2", "P(7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(X<7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(<7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(8)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(X>8)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(>6)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(X=7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(kleiner als 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(less than 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(X≥7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(X>7)=7/10", "de en fr it"),
    ("kb-m-286-q2", "P(X≤7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(inférieur à 7)=3/10", "de en fr it"),
    ("kb-m-286-q2", "P(minore di 7)=3/10", "de en fr it"),
    ("kb-m-308-q2", "P(X<6)=1", "de en fr it"),
    ("kb-m-308-q2", "P(6)=1", "de en fr it"),
    ("kb-m-308-q2", "P(X≥6)=1", "de en fr it"),
    ("kb-m-308-q2", "P(mindestens 6)=1", "de en fr it"),
    ("kb-m-311-q3", "P(Zahl≥1)=7/8", "de en fr it"),
    ("kb-m-311-q3", "P(X>1)=7/8", "de en fr it"),
    ("kb-m-311-q3", "P(1)=7/8", "de en fr it"),
    ("kb-m-311-q3", "P(X≤1)=7/8", "de en fr it"),
    ("kb-m-h141-q3", "P(X=1)=26/27", "de en fr it"),
    ("kb-m-h141-q3", "P(1)=26/27", "de en fr it"),
    ("kb-m-h244-q2", "P(3)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(X<3)=2/3", "de en fr it"),
    ("kb-m-h244-q2", "P(gerade)=2/3", "de en fr it"),
    ("kb-m-285-q1", "P(weiss)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(blanche)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(W)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(bianca)=3/5", "de en fr it"),
    ("kb-m-285-q1", "P(B)=3/5", "de en fr it"),
    ("kb-m-309-q3", "P(W)=1/3", "de en fr it"),
    ("kb-m-309-q3", "P(R)=1/2", "de en fr it"),
    ("kb-m-p141-q3", "P(G)=1/2", "de en fr it"),
    ("kb-m-p141-q3", "P(gelb)=1/2", "de en fr it"),
    ("kb-m-p141-q3", "P(Y)=1/2", "de en fr it"),
    ("kb-m-285-q3", "P(G)=6/11", "de en fr it"),
    ("kb-m-285-q3", "P(R)=6/11", "de en fr it"),
    ("kb-m-285-q3", "P(rouge)=6/11", "de en fr it"),
    ("kb-m-h137-q1", "P(R)=5/14", "de en fr it"),
    ("kb-m-h137-q1", "P(rouge)=5/14", "de en fr it"),
    ("kb-m-h245-q2", "P(R)=5/18", "de en fr it"),
    ("kb-m-h245-q2", "P(rouge)=5/18", "de en fr it"),
    ("kb-m-289-q4", "P(R)=5/9", "de en fr it"),
    ("kb-m-p122-q1", "2 rechte", "de en fr it"),
    ("kb-m-p122-q1", "2 stumpfe", "de en fr it"),
    ("kb-m-p095-q2", "6 gleiche", "de en fr it"),
    ("kb-m-091-q4", "Umfang=9; Breite=6", "de en fr it"),
    ("kb-m-091-q4", "Rechteck=9; Breite=6", "de en fr it"),
    ("kb-m-091-q4", "perimeter=9; width=6", "de en fr it"),
    ("kb-m-091-q4", "Länge=9; Umfang=6", "de en fr it"),
    ("kb-m-091-q4", "périmètre=9; largeur=6", "de en fr it"),
    ("kb-m-091-q4", "perimetro=9; larghezza=6", "de en fr it"),
    ("kb-m-091-q4", "Länge=6; Breite=9", "de en fr it"),
    ("kb-m-091-q4", "rectangle=9; width=6", "de en fr it"),
    ("kb-m-092-q3", "Velofahrerin=6; Fussgänger=12", "de en fr it"),
    ("kb-m-228-q1", "Umfang=6; Breite=4", "de en fr it"),
    ("kb-m-228-q1", "Flächeninhalt=6; Breite=4", "de en fr it"),
    ("kb-m-228-q1", "perimeter=6; width=4", "de en fr it"),
    ("kb-m-228-q1", "area=6; width=4", "de en fr it"),
    ("kb-m-228-q1", "Rechteck=6; Breite=4", "de en fr it"),
    ("kb-m-189-q1", "Rhombus=5; Flächeninhalt=24", "de en fr it"),
    ("kb-m-189-q1", "Diagonalen=5; Flächeninhalt=24", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "E=84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "B=84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "C=84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "A=84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "D=84 cm", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "E=84", "de en fr it"),
    ("kb-zap-stoa-zap1-2015-5-v1", "U_E=84 cm", "de en fr it"),
    ("kb-m-h246-q1", "P(blanche)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(weiss)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(bianca)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(white)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(B)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(W)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(K1)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(boule)=1/2", "de en fr it"),
    ("kb-m-h246-q1", "P(caisse)=1/2", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 blaue", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 blue", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 bleues", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 blu", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 gelbe", "de en fr it"),
    ("prozentrechnung-l4-c4", "12 blaue Murmeln", "de en fr it"),
    ("prozentrechnung-l4-c4", "13 rote", "de en fr it"),
    ("prozentrechnung-l4-c4", "18 rote", "de en fr it"),
    ("kb-m-p037-q3", "3 blaue", "de en fr it"),
    ("kb-m-p037-q3", "3 blue", "de en fr it"),
    ("kb-m-p037-q3", "3 bleus", "de en fr it"),
    ("kb-m-p037-q3", "3 blu", "de en fr it"),
    ("kb-m-p037-q3", "3 bleues", "de en fr it"),
    ("kb-m-285-q4", "9 rote", "de en fr it"),
    ("kb-m-285-q4", "9 red", "de en fr it"),
    ("kb-m-285-q4", "9 rouges", "de en fr it"),
    ("kb-m-285-q4", "9 rosse", "de en fr it"),
    ("kb-m-288-q4", "6 weisse", "de en fr it"),
    ("kb-m-288-q4", "6 white", "de en fr it"),
    ("kb-m-288-q4", "6 blanches", "de en fr it"),
    ("kb-m-p141-q2", "3 rote", "de en fr it"),
    ("kb-m-p141-q2", "3 red", "de en fr it"),
    ("kb-m-p141-q2", "3 rouges", "de en fr it"),
    ("kb-m-p141-q2", "3 rosse", "de en fr it"),
    ("kb-m-p217-q2", "12 gelbe", "de en fr it"),
    ("kb-m-p217-q2", "12 yellow", "de en fr it"),
    ("kb-m-p217-q2", "12 jaunes", "de en fr it"),
    ("kb-m-p217-q2", "12 gialli", "de en fr it"),
    ("kb-m-190-q3", "angolo=7", "de en fr it"),
    ("kb-m-190-q3", "perimetro=7", "de en fr it"),
    ("kb-m-190-q3", "Umfang=7", "de en fr it"),
    ("kb-m-190-q3", "rombo=8", "de en fr it"),
    ("kb-m-190-q3", "diagonale=7", "de en fr it"),
    ("kb-m-h096-q1", "triangolo=5", "de en fr it"),
    ("kb-m-h096-q1", "lato AB=5", "de en fr it"),
    ("kb-m-h096-q1", "AB=5", "de en fr it"),
    ("kb-m-h096-q2", "lato BC=4", "de en fr it"),
    ("kb-m-h096-q2", "BC=4", "de en fr it"),
    ("kb-e-text-7a-q1", "half past seven", "de en fr it"),
    ("kb-e-text-7a-q1", "every evening at half past seven", "de en fr it"),
    ("kb-e-text-7a-q1", "half past eight in the morning", "de en fr it"),
    ("kb-e-text-7a-q1", "half past eight a.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "8:30 a.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "8:30 am", "de en fr it"),
    ("kb-e-text-7a-q1", "every morning at half past eight", "de en fr it"),
    ("kb-e-text-7a-q1", "at half past nine", "de en fr it"),
    ("kb-e-text-7a-q1", "half past nine p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "every evening", "de en fr it"),
    ("kb-e-text-7a-q1", "every evening at eight", "de en fr it"),
    ("kb-e-text-7a-q1", "8 p.m.", "de en fr it"),
    ("kb-e-text-7a-q1", "halb neun", "de en fr it"),
    ("kb-e-text-7a-q1", "um halb neun", "de en fr it"),
    ("kb-e-text-7a-q1", "at 9:30 p.m.", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1h35", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1 h 3", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "2h30", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1h03", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1,30 h", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1 30", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "1h", "de en fr it"),
    ("zap-stoa-zap1-2011-8-v1", "30", "de en fr it"),
    ("zap-stoa-zap1-2006-9-v1", "1h04", "de en fr it"),
    ("zap-stoa-zap1-2020-7-v1", "1h50", "de en fr it"),
    ("zap-stoa-zap1-d0829-3-v1", "5h40", "de en fr it"),
    ("kb-m-p062-q3", "1h15", "de en fr it"),
    ("kb-m-p062-q3", "1 h 15 min", "de en fr it"),
    ("kb-m-p062-q3", "1 h 15", "de en fr it"),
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
    ["P(X>" + "7" * 400 + ")=3/10", "every evening " * 60 + "at nine", "nine" + " in the evening" * 60 + " x", "9" * 400 + " rote",
     "1h" + "30" * 200, "drei " * 200, "Umfang=9; " * 60 + "Breite=6"],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

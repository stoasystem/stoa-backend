"""The letters of a value asked for in words (`|F|`, `h_max`, `y_S`), the words next to a gap, a
year, a section, a share of all, and the letters of another value (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-d-zap-w4-q4': {'prompt': 'Mach die Sandwichprobe mit «hoch». Schreib das fehlende Wort: Der Turm ist '
                              'hoch: der ___ Turm.',
                    'correct_answer': 'hohe',
                    'subject_id': 'german',
                    'translations': {'en': {'prompt': 'Do the Sandwichprobe (sandwich test) with “hoch”. '
                                                      'Write the missing word: Der Turm ist hoch: der ___ '
                                                      'Turm.'},
                                     'fr': {'prompt': 'Fais la Sandwichprobe (test du sandwich) avec «\xa0'
                                                      'hoch\xa0». Écris le mot qui manque\xa0: Der Turm ist '
                                                      'hoch: der ___ Turm.'},
                                     'it': {'prompt': 'Fai la Sandwichprobe (prova del sandwich) con «hoch». '
                                                      'Scrivi la parola che manca: Der Turm ist hoch: der '
                                                      '___ Turm.'}}},
 'kb-d-zap-w2-q6': {'prompt': 'Setze ein Vormorphem vor «Verständnis», sodass das Gegenteil von «einander '
                              'richtig verstehen» entsteht: Es war nur ein ___.',
                    'correct_answer': 'Missverständnis',
                    'subject_id': 'german',
                    'translations': {'en': {'prompt': 'Put a prefix in front of “Verständnis” so that it '
                                                      'means that people understood each other wrongly: Es '
                                                      'war nur ein ___.'},
                                     'fr': {'prompt': 'Mets un préfixe devant «\xa0Verständnis\xa0» pour '
                                                      "dire qu'on s'est mal compris\xa0: Es war nur ein "
                                                      '___.'},
                                     'it': {'prompt': 'Metti un prefisso davanti a «Verständnis» per dire '
                                                      'che ci si è capiti male: Es war nur ein ___.'}}},
 'kb-e-p141-q3': {'prompt': 'Ergänze auf Englisch: Der Frühling kommt vor dem Sommer. Spring comes ___ '
                            'summer.',
                  'correct_answer': 'before',
                  'accepted_answers': ['Spring comes before summer'],
                  'subject_id': 'english',
                  'translations': {'en': {'prompt': 'Spring comes ___ summer.\n'
                                                    '\n'
                                                    'Write the word that means earlier than.'},
                                   'fr': {'prompt': 'Complète en anglais\xa0: Le printemps vient avant '
                                                    "l'été. Spring comes ___ summer."},
                                   'it': {'prompt': 'Completa in inglese: La primavera viene prima '
                                                    "dell'estate. Spring comes ___ summer."}}},
 'kb-p-h100-q2': {'prompt': 'Ein Federpendel hat die Federkonstante 200 N/m. In einem bestimmten Moment '
                            'beträgt die Auslenkung aus der Gleichgewichtslage 3 cm. Wie gross ist der '
                            'Betrag der Rückstellkraft in N? (Nur den Zahlenwert angeben.)',
                  'correct_answer': '6',
                  'accepted_answers': ['6 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A spring oscillator has a spring constant of 200 N/m. '
                                                    'At a certain moment its displacement from the '
                                                    'equilibrium position is 3 cm. What is the magnitude of '
                                                    'the restoring force, in N? (Enter the number only.)'},
                                   'fr': {'prompt': 'Un oscillateur à ressort a une constante de raideur de '
                                                    '200 N/m. À un certain instant, son élongation par '
                                                    "rapport à la position d'équilibre vaut 3 cm. Quelle est "
                                                    "l'intensité de la force de rappel, en N\xa0? (Indique "
                                                    'seulement la valeur numérique.)'},
                                   'it': {'prompt': 'Un oscillatore a molla ha costante elastica 200 N/m. In '
                                                    'un certo istante il suo spostamento dalla posizione di '
                                                    "equilibrio è 3 cm. Quanto vale l'intensità della forza "
                                                    'di richiamo, in N? (Indica solo il valore numerico.)'}}},
 'kb-p-h118-q1': {'prompt': 'Ein gerader Leiter von 0.6 m Länge führt einen Strom von 4 A und liegt in einem '
                            'homogenen Magnetfeld mit der Flussdichte 0.5 T, unter einem Winkel von 30° zum '
                            'Feld. Wie viele N beträgt die Kraft auf den Leiter? ($\\sin 30^{\\circ} = 0.5$, '
                            'nur Zahl)',
                  'correct_answer': '0.6',
                  'accepted_answers': ['0.6 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A straight wire 0.6 m long carries a current of 4 A in '
                                                    'a uniform magnetic field of flux density 0.5 T, at an '
                                                    'angle of 30° to the field. What is the force on the '
                                                    'wire in N? ($\\sin 30^{\\circ} = 0.5$, number only)'},
                                   'fr': {'prompt': 'Un conducteur rectiligne de 0.6 m parcouru par un '
                                                    'courant de 4 A est placé dans un champ magnétique '
                                                    'uniforme de 0.5 T et fait un angle de 30° avec le '
                                                    'champ. Combien de N vaut la force sur le conducteur\xa0'
                                                    '? ($\\sin 30^{\\circ} = 0.5$, nombre seulement)'},
                                   'it': {'prompt': 'Un conduttore rettilineo lungo 0.6 m percorso da una '
                                                    'corrente di 4 A si trova in un campo magnetico uniforme '
                                                    'di 0.5 T e forma un angolo di 30° con il campo. Quanti '
                                                    'N vale la forza sul conduttore? ($\\sin 30^{\\circ} = '
                                                    '0.5$, solo il numero)'}}},
 'kb-p-h118-q4': {'prompt': 'Ein Draht ist rechtwinklig zum Linienzug $abc$ geknickt, $ab = 0.3$ m, $bc = '
                            '0.4$ m, $ab \\perp bc$. Durch den Draht fliesst ein Strom von 2 A von $a$ über '
                            '$b$ nach $c$; er liegt in einem homogenen Magnetfeld der Flussdichte 0.5 T, das '
                            'senkrecht auf der Ebene des Drahtes steht. Wie viele N beträgt die Kraft auf '
                            'den ganzen Draht? (nur Zahl)',
                  'correct_answer': '0.5',
                  'accepted_answers': ['0.5 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A wire is bent at a right angle to form the path $abc$, '
                                                    'with $ab = 0.3$ m, $bc = 0.4$ m and $ab \\perp bc$. A '
                                                    'current of 2 A flows from $a$ via $b$ to $c$, and the '
                                                    'wire lies in a uniform magnetic field of 0.5 T '
                                                    'perpendicular to the plane of the wire. What is the '
                                                    'force on the whole wire in N? (number only)'},
                                   'fr': {'prompt': 'Un fil est plié à angle droit selon le tracé $abc$, '
                                                    'avec $ab = 0.3$ m, $bc = 0.4$ m et $ab \\perp bc$. Un '
                                                    'courant de 2 A circule de $a$ vers $c$ en passant par '
                                                    '$b$\xa0; le fil est placé dans un champ magnétique '
                                                    'uniforme de 0.5 T perpendiculaire au plan du fil. '
                                                    "Combien de N vaut la force sur l'ensemble du fil\xa0? "
                                                    '(nombre seulement)'},
                                   'it': {'prompt': 'Un filo è piegato ad angolo retto lungo il percorso '
                                                    '$abc$, con $ab = 0.3$ m, $bc = 0.4$ m e $ab \\perp bc$. '
                                                    'Una corrente di 2 A scorre da $a$ a $c$ passando per '
                                                    '$b$; il filo si trova in un campo magnetico uniforme di '
                                                    '0.5 T perpendicolare al piano del filo. Quanti N vale '
                                                    "la forza sull'intero filo? (solo il numero)"}}},
 'kb-p-h141-q4': {'prompt': 'Einfache elektronische Waage: Die Quelle hat die Spannung 6 V (Innenwiderstand '
                            'vernachlässigbar), ein fester Widerstand $R_{0} = 10$ Ω ist mit einem '
                            'Druckwiderstand $R$ in Serie geschaltet, $R = 30 - 0.5F$ ($R$ in Ω, $F$ in N). '
                            'Das Amperemeter zeigt 0.3 A. Wie viele N beträgt die Kraft $F$ auf den '
                            'Druckwiderstand? (nur Zahl eingeben)',
                  'correct_answer': '40',
                  'accepted_answers': ['40 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Simple electronic scale: the source has an emf of 6 V '
                                                    '(negligible internal resistance), and a fixed resistor '
                                                    '$R_{0} = 10$ Ω is in series with a pressure-sensitive '
                                                    'resistor $R$, $R = 30 - 0.5F$ ($R$ in Ω, $F$ in N). The '
                                                    'ammeter reads 0.3 A. What force $F$, in N, acts on the '
                                                    'pressure-sensitive resistor? (enter the number only)'},
                                   'fr': {'prompt': 'Balance électronique simple\xa0: la source a une force '
                                                    'électromotrice de 6 V (résistance interne négligeable), '
                                                    'une résistance fixe $R_{0} = 10$ Ω est en série avec '
                                                    'une résistance sensible à la pression $R$, $R = 30 - '
                                                    "0.5F$ ($R$ en Ω, $F$ en N). L'ampèremètre indique 0.3 "
                                                    "A. Quelle force $F$ en N s'exerce sur la résistance "
                                                    "sensible à la pression\xa0? (n'indique que le nombre)"},
                                   'it': {'prompt': 'Bilancia elettronica semplice: la sorgente ha una forza '
                                                    'elettromotrice di 6 V (resistenza interna '
                                                    'trascurabile), un resistore fisso $R_{0} = 10$ Ω è in '
                                                    'serie con un resistore sensibile alla pressione $R$, $R '
                                                    "= 30 - 0.5F$ ($R$ in Ω, $F$ in N). L'amperometro segna "
                                                    '0.3 A. Quanti N vale la forza $F$ sul resistore '
                                                    'sensibile alla pressione? (inserisci solo il numero)'}}},
 'kb-p-h092-q4': {'prompt': 'Ein Bauarbeiter der Masse 60 kg stürzt ab; nach 5 m freiem Fall strafft sich '
                            'sein Sicherungsseil, danach dauert es noch 1.5 s, bis seine Geschwindigkeit '
                            'null ist. $g = 10$ m/s². Wie viele N beträgt die mittlere Kraft des Seils auf '
                            'ihn (senkrecht nach oben)? (nur Zahl)',
                  'correct_answer': '1000',
                  'accepted_answers': ['1000 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A construction worker of mass 60 kg falls; after '
                                                    'falling freely for 5 m his safety harness rope goes '
                                                    'taut, and it then takes another 1.5 s for his speed to '
                                                    'drop to zero. $g = 10$ m/s². How many N is the average '
                                                    'force of the rope on him (vertically upwards)? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Un ouvrier du bâtiment de 60 kg fait une chute\xa0; '
                                                    'après 5 m de chute libre, sa corde de sécurité se tend, '
                                                    'puis il faut encore 1.5 s pour que sa vitesse devienne '
                                                    'nulle. $g = 10$ m/s². Combien de N vaut la force '
                                                    'moyenne exercée par la corde sur lui (verticalement '
                                                    'vers le haut)\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un operaio edile di massa 60 kg cade; dopo 5 m di '
                                                    'caduta libera la sua corda di sicurezza si tende, poi '
                                                    'passano ancora 1.5 s prima che la sua velocità si '
                                                    'annulli. $g = 10$ m/s². Quanti N vale la forza media '
                                                    "della corda su di lui (verticale verso l'alto)? (solo "
                                                    'il numero)'}}},
 'kb-p-h013-q3': {'prompt': 'Ein Holzklotz mit der Gewichtskraft 40 N liegt auf einem waagrechten Tisch; die '
                            'maximale Haftreibungskraft beträgt 12 N, die Gleitreibungszahl zwischen Klotz '
                            'und Tisch 0.25. Nun wird der ruhende Klotz mit einer waagrechten Kraft von 15 N '
                            'geschoben. Wie gross ist die Reibungskraft auf den Klotz in N? (nur Zahlenwert)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A wooden block of weight 40 N lies on a horizontal '
                                                    'table; the maximum static friction is 12 N and the '
                                                    'coefficient of kinetic friction between block and table '
                                                    'is 0.25. The block, initially at rest, is now pushed '
                                                    'with a horizontal force of 15 N. How large is the '
                                                    'friction force on the block in N? (number only)'},
                                   'fr': {'prompt': 'Un bloc de bois de poids 40 N est posé sur une table '
                                                    'horizontale\xa0; la force de frottement statique '
                                                    'maximale vaut 12 N et le coefficient de frottement '
                                                    'cinétique entre le bloc et la table 0.25. On pousse '
                                                    'maintenant le bloc immobile avec une force horizontale '
                                                    "de 15 N. Quelle est l'intensité de la force de "
                                                    'frottement sur le bloc, en N\xa0? (valeur numérique '
                                                    'seulement)'},
                                   'it': {'prompt': 'Un blocco di legno di peso 40 N è appoggiato su un '
                                                    'tavolo orizzontale; la forza di attrito statico massima '
                                                    'è 12 N e il coefficiente di attrito dinamico tra blocco '
                                                    'e tavolo è 0.25. Il blocco, fermo, viene ora spinto con '
                                                    'una forza orizzontale di 15 N. Quanto vale la forza di '
                                                    'attrito sul blocco in N? (solo il valore numerico)'}}},
 'kb-p-035-q3': {'prompt': 'Ein Ball mit der Gewichtskraft 2 N wird senkrecht hochgeworfen. Beim Steigen '
                           'wirkt ein Luftwiderstand von 0.5 N. Wie gross ist die resultierende Kraft auf '
                           'den Ball in N? (Nur den Zahlenwert eingeben)',
                 'correct_answer': '2.5',
                 'accepted_answers': ['2.5 N'],
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A ball weighing 2 N is thrown straight up. While rising, '
                                                   'air resistance on it is 0.5 N. What is the resultant '
                                                   'force on the ball in N? (Enter the number only)'},
                                  'fr': {'prompt': 'Une balle de poids 2 N est lancée verticalement vers le '
                                                   "haut. Pendant la montée, la résistance de l'air vaut 0.5 "
                                                   'N. Quelle est la force résultante sur la balle en N\xa0? '
                                                   '(Saisis seulement la valeur)'},
                                  'it': {'prompt': 'Una palla con forza peso di 2 N è lanciata verticalmente '
                                                   "verso l'alto. Durante la salita la resistenza dell'aria "
                                                   'è 0.5 N. Qual è la forza risultante sulla palla in N? '
                                                   '(Inserisci solo il valore)'}}},
 'kb-p-h016-q1': {'prompt': 'Zwei zueinander senkrechte Kräfte haben die Beträge 3 N und 4 N. Wie gross ist '
                            'die resultierende Kraft in N? (nur Zahlenwert)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two perpendicular forces have magnitudes 3 N and 4 N. '
                                                    'What is the magnitude of their resultant in N? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Deux forces perpendiculaires ont pour intensités 3 N et '
                                                    "4 N. Quelle est l'intensité de leur résultante, en N\xa0"
                                                    '? (valeur numérique seulement)'},
                                   'it': {'prompt': 'Due forze perpendicolari hanno intensità 3 N e 4 N. '
                                                    "Quanto vale in N l'intensità della risultante? (solo il "
                                                    'valore numerico)'}}},
 'kb-p-h016-q3': {'prompt': 'Zwei Kräfte von je 10 N greifen im selben Punkt an und schliessen einen Winkel '
                            'von 120° ein. Wie gross ist die resultierende Kraft in N? (nur Zahlenwert)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two forces of 10 N each act at the same point with an '
                                                    'angle of 120° between them. What is the magnitude of '
                                                    'their resultant in N? (number only)'},
                                   'fr': {'prompt': "Deux forces de 10 N chacune s'appliquent au même point "
                                                    "et forment un angle de 120°. Quelle est l'intensité de "
                                                    'leur résultante, en N\xa0? (valeur numérique '
                                                    'seulement)'},
                                   'it': {'prompt': 'Due forze di 10 N ciascuna sono applicate nello stesso '
                                                    'punto e formano un angolo di 120°. Quanto vale in N '
                                                    "l'intensità della risultante? (solo il valore "
                                                    'numerico)'}}},
 'kb-p-h037-q2': {'prompt': 'Ein Auto mit der Masse 1000 kg fährt mit 10 m/s durch den tiefsten Punkt einer '
                            'nach unten gewölbten Brücke mit dem Radius 50 m. Mit $g = 10$ m/s²: Wie viele '
                            'Newton beträgt die Kraft des Autos auf die Fahrbahn? (Nur den Zahlenwert '
                            'eingeben)',
                  'correct_answer': '12000',
                  'accepted_answers': ['12000 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A car of mass 1000 kg passes through the lowest point '
                                                    'of a sagging bridge of radius 50 m at 10 m/s. Taking $g '
                                                    '= 10$ m/s², what is the force in N that the car exerts '
                                                    'on the road? (Enter the number only)'},
                                   'fr': {'prompt': 'Une voiture de 1000 kg passe à 10 m/s au point le plus '
                                                    "bas d'un pont concave de rayon 50 m. Avec $g = 10$ "
                                                    'm/s², quelle force en N la voiture exerce-t-elle sur la '
                                                    'chaussée\xa0? (Indique seulement la valeur numérique)'},
                                   'it': {'prompt': "Un'auto di 1000 kg passa a 10 m/s nel punto più basso "
                                                    'di un ponte concavo di raggio 50 m. Con $g = 10$ m/s², '
                                                    "quanti newton vale la forza che l'auto esercita sul "
                                                    'fondo stradale? (Inserisci solo il valore numerico)'}}},
 'kb-p-h051-q4': {'prompt': 'Eine Kugel der Masse 1 kg gleitet aus der Ruhe vom oberen Ende einer '
                            'reibungsfreien Viertelkreisbahn mit dem Radius $R = 0.8$ m hinunter. Mit '
                            'welcher Kraft in N drückt sie im tiefsten Punkt auf die Bahn? ($g = 10$ m/s²; '
                            'nur den Zahlenwert angeben.)',
                  'correct_answer': '30',
                  'accepted_answers': ['30 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A ball of mass 1 kg starts from rest at the top of a '
                                                    'frictionless quarter-circle track of radius $R = 0.8$ m '
                                                    'and slides down. With what force, in N, does it press '
                                                    'on the track at the lowest point? ($g = 10$ m/s²; enter '
                                                    'the number only.)'},
                                   'fr': {'prompt': "Une bille de masse 1 kg part du repos en haut d'un rail "
                                                    'sans frottement en quart de cercle de rayon $R = 0.8$ m '
                                                    'et glisse vers le bas. Avec quelle force, en N, '
                                                    'appuie-t-elle sur le rail au point le plus bas\xa0? ($g '
                                                    '= 10$ m/s²\xa0; indique seulement la valeur '
                                                    'numérique.)'},
                                   'it': {'prompt': 'Una pallina di massa 1 kg parte da ferma dalla cima di '
                                                    'una guida senza attrito a quarto di circonferenza di '
                                                    'raggio $R = 0.8$ m e scivola verso il basso. Con quale '
                                                    'forza, in N, preme sulla guida nel punto più basso? ($g '
                                                    '= 10$ m/s²; indica solo il valore numerico.)'}}},
 'kb-p-h024-q4': {'prompt': 'Ein Körper der Masse 500 g erfährt durch eine horizontale resultierende Kraft '
                            'eine Beschleunigung von 20 cm/s². Wie gross ist die resultierende Kraft in N? '
                            '(nur den Zahlenwert)',
                  'correct_answer': '0.1',
                  'accepted_answers': ['0.1 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An object of mass 500 g is given an acceleration of 20 '
                                                    'cm/s² by a horizontal net force. What is the net force '
                                                    'in N? (number only)'},
                                   'fr': {'prompt': "Un corps de masse 500 g reçoit d'une force résultante "
                                                    'horizontale une accélération de 20 cm/s². Quelle est '
                                                    "l'intensité de la force résultante en N\xa0? (valeur "
                                                    'numérique seulement)'},
                                   'it': {'prompt': 'Un corpo di massa 500 g riceve da una forza risultante '
                                                    "orizzontale un'accelerazione di 20 cm/s². Quanto vale "
                                                    'la forza risultante in N? (solo il valore numerico)'}}},
 'kb-p-h025-q1': {'prompt': 'Ein Auto der Masse 1000 kg fährt mit 20 m/s, bremst gleichmässig verzögert '
                            'geradlinig und steht nach 5 s still. Wie gross ist die bremsende Kraft in N? '
                            '(nur den Zahlenwert)',
                  'correct_answer': '4000',
                  'accepted_answers': ['4000 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A car of mass 1000 kg travelling at 20 m/s brakes with '
                                                    'uniform deceleration in a straight line and stops after '
                                                    '5 s. What is the size of the resistive force on the car '
                                                    'in N? (number only)'},
                                   'fr': {'prompt': 'Une voiture de masse 1000 kg roulant à 20 m/s freine '
                                                    "d'un mouvement rectiligne uniformément décéléré et "
                                                    "s'arrête en 5 s. Quelle est l'intensité de la force de "
                                                    'freinage en N\xa0? (valeur numérique seulement)'},
                                   'it': {'prompt': "Un'auto di massa 1000 kg che viaggia a 20 m/s frena con "
                                                    'moto rettilineo uniformemente decelerato e si ferma '
                                                    'dopo 5 s. Quanto vale la forza frenante in N? (solo il '
                                                    'valore numerico)'}}},
 'kb-p-h055-q1': {'prompt': 'An einem Punkt eines elektrischen Feldes wirkt auf eine Probeladung von '
                            '$2\\times 10^{-9}$ C eine Kraft von $6\\times 10^{-6}$ N. Wie gross ist die '
                            'Feldstärke an diesem Punkt in N/C? (nur Zahl)',
                  'correct_answer': '3000',
                  'accepted_answers': ['3000 N/C', '3000 V/m'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'At a point in an electric field, a test charge of '
                                                    '$2\\times 10^{-9}$ C experiences a force of $6\\times '
                                                    '10^{-6}$ N. What is the field strength at that point, '
                                                    'in N/C? (number only)'},
                                   'fr': {'prompt': "En un point d'un champ électrique, une charge d'essai "
                                                    'de $2\\times 10^{-9}$ C subit une force de $6\\times '
                                                    "10^{-6}$ N. Quelle est l'intensité du champ en ce "
                                                    'point, en N/C\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'In un punto di un campo elettrico una carica di prova '
                                                    'di $2\\times 10^{-9}$ C subisce una forza di $6\\times '
                                                    "10^{-6}$ N. Quanto vale l'intensità del campo in quel "
                                                    'punto, in N/C? (solo il numero)'}}},
 'kb-p-h085-q1': {'prompt': 'Ein gerader Leiter von 0.4 m Länge führt 5 A und liegt senkrecht in einem '
                            'homogenen Magnetfeld. Auf ihn wirkt eine Kraft von 0.1 N. Wie gross ist die '
                            'magnetische Flussdichte in T? (nur den Zahlenwert)',
                  'correct_answer': '0.05',
                  'accepted_answers': ['0.05 T', '0.05 Tesla'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A straight wire 0.4 m long carries 5 A and lies '
                                                    'perpendicular to a uniform magnetic field. The magnetic '
                                                    'force on it is 0.1 N. What is the magnetic flux density '
                                                    'in T? (number only)'},
                                   'fr': {'prompt': 'Un fil rectiligne de 0.4 m parcouru par 5 A est placé '
                                                    'perpendiculairement à un champ magnétique uniforme. La '
                                                    'force magnétique sur le fil vaut 0.1 N. Quelle est '
                                                    "l'induction magnétique en T\xa0? (valeur numérique "
                                                    'seulement)'},
                                   'it': {'prompt': 'Un filo rettilineo lungo 0.4 m percorso da 5 A è posto '
                                                    'perpendicolarmente a un campo magnetico uniforme. La '
                                                    'forza magnetica sul filo è 0.1 N. Quanto vale '
                                                    "l'induzione magnetica in T? (solo il valore "
                                                    'numerico)'}}},
 'kb-p-h086-q4': {'prompt': 'Ein homogenes Magnetfeld hat die Flussdichte 0.2 T. Eine Spule mit 100 '
                            'Windungen und der Fläche 0.4 m² steht zunächst senkrecht zum Feld. Sie wird um '
                            '180° umgedreht. Wie gross ist der Betrag der Flussänderung durch eine Windung '
                            'der Spule in Wb? (nur den Zahlenwert)',
                  'correct_answer': '0.16',
                  'accepted_answers': ['0.16 Wb', '0.16 Weber'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A uniform magnetic field has a flux density of 0.2 T. A '
                                                    'coil with 100 turns and area 0.4 m² is initially '
                                                    'perpendicular to the field. It is turned over through '
                                                    '180°. What is the magnitude of the change in flux '
                                                    'through one turn of the coil in Wb? (number only)'},
                                   'fr': {'prompt': 'Un champ magnétique uniforme a une induction de 0.2 T. '
                                                    'Une bobine de 100 spires et de surface 0.4 m² est '
                                                    "d'abord perpendiculaire au champ. On la retourne de "
                                                    '180°. Quelle est la valeur absolue de la variation du '
                                                    'flux à travers une spire de la bobine en Wb\xa0? '
                                                    '(valeur numérique seulement)'},
                                   'it': {'prompt': "Un campo magnetico uniforme ha un'induzione di 0.2 T. "
                                                    'Una bobina di 100 spire e area 0.4 m² è inizialmente '
                                                    'perpendicolare al campo. Viene capovolta di 180°. Qual '
                                                    'è il valore assoluto della variazione di flusso '
                                                    'attraverso una spira della bobina in Wb? (solo il '
                                                    'valore numerico)'}}},
 'kb-p-h090-q2': {'prompt': 'Eine Kugel der Masse 500 g bewegt sich mit 36 km/h. Wie viele kg·m/s beträgt '
                            'der Betrag ihres Impulses? (nur Zahl)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 kg·m/s',
                                       '5 kg*m/s',
                                       '5 kgm/s',
                                       '5 kg m/s',
                                       '5 N·s',
                                       '5 Ns',
                                       '5 N s'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A ball of mass 500 g moves at 36 km/h. How many kg·m/s '
                                                    'is the size of its momentum? (number only)'},
                                   'fr': {'prompt': 'Une bille de 500 g se déplace à 36 km/h. Combien de '
                                                    'kg·m/s vaut la norme de sa quantité de mouvement\xa0? '
                                                    '(nombre seulement)'},
                                   'it': {'prompt': 'Una pallina di massa 500 g si muove a 36 km/h. Quanti '
                                                    "kg·m/s vale l'intensità della sua quantità di moto? "
                                                    '(solo il numero)'}}},
 'kb-p-h091-q2': {'prompt': 'Ein Körper der Masse 2 kg liegt 5 s lang ruhig auf einem waagrechten Tisch. Wie '
                            'viele N·s beträgt in dieser Zeit der Kraftstoss der Gewichtskraft? ($g = 10$ '
                            'm/s², nur Zahl)',
                  'correct_answer': '100',
                  'accepted_answers': ['100 N·s', '100 Ns', '100 kg·m/s', '100 N*s', '100 kg*m/s'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A body of mass 2 kg lies at rest on a horizontal table '
                                                    'for 5 s. How many N·s is the impulse of its weight '
                                                    'during this time? ($g = 10$ m/s², number only)'},
                                   'fr': {'prompt': 'Un corps de 2 kg reste immobile 5 s sur une table '
                                                    "horizontale. Combien de N·s vaut l'impulsion de son "
                                                    'poids pendant ce temps\xa0? ($g = 10$ m/s², nombre '
                                                    'seulement)'},
                                   'it': {'prompt': 'Un corpo di massa 2 kg resta fermo per 5 s su un tavolo '
                                                    "orizzontale. Quanti N·s vale in questo tempo l'impulso "
                                                    'della forza peso? ($g = 10$ m/s², solo il numero)'}}},
 'kb-p-h172-q4': {'prompt': 'Ein ruhender Kern ${}^{238}_{92}U$ zerfällt durch $\\alpha$-Zerfall; das '
                            '$\\alpha$-Teilchen fliegt mit 5850 km/s in positiver $x$-Richtung davon. Die '
                            'Masse eines Kerns sei proportional zu seiner Massenzahl ($\\alpha$-Teilchen 4, '
                            'neuer Kern 234). Wie gross ist der Betrag der Rückstossgeschwindigkeit des '
                            'neuen Kerns in km/s? (nur Zahl)',
                  'correct_answer': '100',
                  'accepted_answers': ['100 km/s'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A uranium nucleus ${}^{238}_{92}U$ at rest undergoes '
                                                    '$\\alpha$ decay; the $\\alpha$ particle flies off at '
                                                    '5850 km/s in the positive $x$ direction. Take the mass '
                                                    'of a nucleus as proportional to its mass number (4 for '
                                                    'the $\\alpha$ particle, 234 for the new nucleus). What '
                                                    'is the recoil speed of the new nucleus in km/s? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Un noyau ${}^{238}_{92}U$ au repos subit une '
                                                    'désintégration $\\alpha$\xa0; la particule $\\alpha$ '
                                                    "part à 5850 km/s dans le sens positif de l'axe $x$. On "
                                                    "suppose la masse d'un noyau proportionnelle à son "
                                                    'nombre de masse (4 pour la particule $\\alpha$, 234 '
                                                    'pour le nouveau noyau). Quelle est la norme de la '
                                                    'vitesse de recul du nouveau noyau en km/s\xa0? (nombre '
                                                    'seulement)'},
                                   'it': {'prompt': 'Un nucleo ${}^{238}_{92}U$ fermo subisce un decadimento '
                                                    '$\\alpha$; la particella $\\alpha$ parte a 5850 km/s '
                                                    "nel verso positivo dell'asse $x$. Si supponga la massa "
                                                    'di un nucleo proporzionale al suo numero di massa (4 '
                                                    'per la particella $\\alpha$, 234 per il nuovo nucleo). '
                                                    'Qual è il modulo della velocità di rinculo del nuovo '
                                                    'nucleo in km/s? (solo il numero)'}}},
 'kb-p-h097-q2': {'prompt': 'Eine Person der Masse 50 kg steht ruhig auf reibungsfreiem Eis und wirft einen '
                            'Gegenstand der Masse 2 kg waagrecht nach vorn; der Gegenstand hat gegenüber dem '
                            'Boden die Geschwindigkeit 10 m/s. Wie viele m/s beträgt der Betrag der '
                            'Rückstossgeschwindigkeit der Person (ohne Gegenstand)? (nur Zahl)',
                  'correct_answer': '0.4',
                  'accepted_answers': ['0.4 m/s', '2/5'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A person of mass 50 kg stands still on frictionless ice '
                                                    'and throws an object of mass 2 kg horizontally '
                                                    'forwards; the object moves at 10 m/s relative to the '
                                                    "ground. How many m/s is the person's recoil speed "
                                                    '(without the object)? (number only)'},
                                   'fr': {'prompt': 'Une personne de 50 kg se tient immobile sur une glace '
                                                    "sans frottement et lance horizontalement vers l'avant "
                                                    "un objet de 2 kg\xa0; l'objet a une vitesse de 10 m/s "
                                                    'par rapport au sol. Combien de m/s vaut la vitesse de '
                                                    "recul de la personne (sans l'objet)\xa0? (nombre "
                                                    'seulement)'},
                                   'it': {'prompt': 'Una persona di massa 50 kg sta ferma su ghiaccio senza '
                                                    'attrito e lancia orizzontalmente in avanti un oggetto '
                                                    "di massa 2 kg; l'oggetto ha una velocità di 10 m/s "
                                                    'rispetto al suolo. Quanti m/s vale la velocità di '
                                                    "rinculo della persona (senza l'oggetto)? (solo il "
                                                    'numero)'}}},
 'kb-p-h023-q4': {'prompt': 'Ein Körper der Masse 5 kg ruht auf einer reibungsfreien waagrechten Fläche. '
                            'Gleichzeitig wirken zwei zueinander senkrechte waagrechte Kräfte: $F_{1} = 6$ N '
                            '(nach Osten) und $F_{2} = 8$ N (nach Norden). Wie viele m/s² beträgt der Betrag '
                            'seiner Beschleunigung? (nur Zahlenwert)',
                  'correct_answer': '2',
                  'accepted_answers': ['2 m/s²', '2 m/s^2'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A 5 kg object rests on a frictionless horizontal '
                                                    'surface. Two mutually perpendicular horizontal forces '
                                                    'act on it at the same time: $F_{1} = 6$ N (east) and '
                                                    '$F_{2} = 8$ N (north). What is the magnitude of its '
                                                    'acceleration in m/s²? (number only)'},
                                   'fr': {'prompt': 'Un objet de 5 kg est au repos sur une surface '
                                                    'horizontale sans frottement. Deux forces horizontales '
                                                    'perpendiculaires agissent simultanément\xa0: $F_{1} = '
                                                    "6$ N (vers l'est) et $F_{2} = 8$ N (vers le nord). "
                                                    'Quelle est la valeur de son accélération en m/s²\xa0? '
                                                    '(valeur numérique seulement)'},
                                   'it': {'prompt': 'Un corpo di 5 kg è fermo su una superficie orizzontale '
                                                    'liscia. Su di esso agiscono contemporaneamente due '
                                                    'forze orizzontali perpendicolari: $F_{1} = 6$ N (verso '
                                                    'est) e $F_{2} = 8$ N (verso nord). Qual è il modulo '
                                                    'della sua accelerazione in m/s²? (solo il valore '
                                                    'numerico)'}}},
 'kb-p-h169-q2': {'prompt': 'Ein Teilchen hat einen Impuls vom Betrag $6.63\\times 10^{-24}$ kg·m/s. Wie '
                            'gross ist seine De-Broglie-Wellenlänge in pm? ($h = 6.63\\times 10^{-34}$ J·s, '
                            '$1\\,\\text{pm} = 10^{-12}$ m, nur Zahl)',
                  'correct_answer': '100',
                  'accepted_answers': ['100 pm'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A particle has a momentum of magnitude $6.63\\times '
                                                    '10^{-24}$ kg·m/s. What is its de Broglie wavelength in '
                                                    'pm? ($h = 6.63\\times 10^{-34}$ J·s, $1\\,\\text{pm} = '
                                                    '10^{-12}$ m, number only)'},
                                   'fr': {'prompt': 'Une particule a une quantité de mouvement de norme '
                                                    '$6.63\\times 10^{-24}$ kg·m/s. Quelle est sa longueur '
                                                    "d'onde de de Broglie en pm\xa0? ($h = 6.63\\times "
                                                    '10^{-34}$ J·s, $1\\,\\text{pm} = 10^{-12}$ m, nombre '
                                                    'seulement)'},
                                   'it': {'prompt': 'Una particella ha una quantità di moto di modulo '
                                                    '$6.63\\times 10^{-24}$ kg·m/s. Qual è la sua lunghezza '
                                                    "d'onda di de Broglie in pm? ($h = 6.63\\times 10^{-34}$ "
                                                    'J·s, $1\\,\\text{pm} = 10^{-12}$ m, solo il numero)'}}},
 'kb-d-zap-s5-q4': {'prompt': 'In welchem Jahr nahm die Saline Schweizerhalle den Betrieb auf?',
                    'correct_answer': '1837',
                    'subject_id': 'german',
                    'translations': {'en': {'prompt': 'In which year did the Schweizerhalle saltworks start '
                                                      'operating?'},
                                     'fr': {'prompt': 'En quelle année la saline de Schweizerhalle a-t-elle '
                                                      'commencé à fonctionner\xa0?'},
                                     'it': {'prompt': 'In quale anno entrò in funzione la salina di '
                                                      'Schweizerhalle?'}}},
 'kb-d-zap-l2-q1': {'prompt': 'In welchem Abschnitt erfährt man, was Ilir für seine Zettel verlangt? Schreib '
                              'die Nummer.',
                    'correct_answer': '2',
                    'accepted_answers': ['zwei',
                                         'Abschnitt 2',
                                         'two',
                                         'section 2',
                                         'deux',
                                         'partie 2',
                                         'due',
                                         'parte 2'],
                    'subject_id': 'german',
                    'translations': {'en': {'prompt': 'In which section do you find out what Ilir charges '
                                                      'for his notes? Write the number.'},
                                     'fr': {'prompt': "Dans quelle partie apprend-on ce qu'Ilir demande pour "
                                                      'ses billets\xa0? Écris le numéro.'},
                                     'it': {'prompt': 'In quale parte si scopre che cosa chiede Ilir per i '
                                                      'suoi biglietti? Scrivi il numero.'}}},
 'kb-d-zap-l1-q1': {'prompt': 'Die Küchenuhr zeigt 7:45 Uhr. Wie spät ist es wirklich? Schreib die Uhrzeit '
                              'in Ziffern.',
                    'correct_answer': '7:52',
                    'accepted_answers': ['7.52',
                                         '07:52',
                                         '7 Uhr 52',
                                         '7 h 52',
                                         '07h52',
                                         '07.52',
                                         '7:52 Uhr',
                                         '7.52 Uhr',
                                         '07:52 Uhr',
                                         '07.52 Uhr',
                                         '7h52'],
                    'subject_id': 'german',
                    'translations': {'en': {'prompt': 'The kitchen clock shows 7:45. What time is it really? '
                                                      'Write the time in digits.'},
                                     'fr': {'prompt': "L'horloge de la cuisine indique 7:45. Quelle heure "
                                                      "est-il en réalité\xa0? Écris l'heure en chiffres."},
                                     'it': {'prompt': "L'orologio della cucina segna le 7:45. Che ore sono "
                                                      "in realtà? Scrivi l'ora in cifre."}}},
 'kb-m-p092-q2': {'prompt': 'Wie viel Uhr ist Viertel nach drei am Nachmittag im 24-Stunden-Format?',
                  'correct_answer': '15.15',
                  'accepted_answers': ['15:15', '15.15 Uhr', '15:15 Uhr'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is a quarter past three in the afternoon in '
                                                    '24-hour time?'},
                                   'fr': {'prompt': "Comment écrit-on trois heures et quart de l'après-midi "
                                                    'en format 24 heures\xa0?'},
                                   'it': {'prompt': 'Come si scrivono le tre e un quarto del pomeriggio nel '
                                                    'formato 24 ore?'}}},
 'kb-m-p092-q4': {'prompt': 'Wie viel Uhr ist Viertel vor zehn am Abend im 24-Stunden-Format?',
                  'correct_answer': '21.45',
                  'accepted_answers': ['21:45', '21.45 Uhr', '21:45 Uhr'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is a quarter to ten in the evening in 24-hour '
                                                    'time?'},
                                   'fr': {'prompt': 'Comment écrit-on dix heures moins le quart du soir en '
                                                    'format 24 heures\xa0?'},
                                   'it': {'prompt': 'Come si scrivono le dieci meno un quarto di sera nel '
                                                    'formato 24 ore?'}}},
 'zap-stoa-zap1-2011-6-v1': {'prompt': 'Lena und Tim fahren an einem Velorennen mit. Lena startet um 13.20 '
                                       'Uhr und fährt mit gleichbleibender Geschwindigkeit zum 40 km '
                                       'entfernten Ziel. Sechs Minuten später startet Tim. Er fährt mit 30 '
                                       'km/h und überholt Lena um 13.56 Uhr. Um wie viel Uhr erreicht Lena '
                                       'das Ziel? Schreibe die Zeit in der Form 9.05.',
                             'correct_answer': '14.56',
                             'accepted_answers': ['14:56',
                                                  '14.56 Uhr',
                                                  '14:56 Uhr',
                                                  '14 Uhr 56',
                                                  '14 h 56',
                                                  '14h56'],
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'Lena and Tim take part in a bike race. Lena '
                                                               'starts at 13.20 and rides at a constant '
                                                               'speed to the finish 40 km away. Six minutes '
                                                               'later Tim starts. He rides at 30 km/h and '
                                                               'overtakes Lena at 13.56. At what time does '
                                                               'Lena reach the finish? Write the time in the '
                                                               'form 9.05.'},
                                              'fr': {'prompt': 'Lena et Tim participent à une course '
                                                               'cycliste. Lena part à 13.20 et roule à '
                                                               "vitesse constante jusqu'à l'arrivée, située "
                                                               'à 40 km. Six minutes plus tard, Tim part. Il '
                                                               'roule à 30 km/h et dépasse Lena à 13.56. À '
                                                               "quelle heure Lena atteint-elle l'arrivée\xa0"
                                                               "? Écris l'heure sous la forme 9.05."},
                                              'it': {'prompt': 'Lena e Tim partecipano a una gara in '
                                                               'bicicletta. Lena parte alle 13.20 e pedala a '
                                                               'velocità costante fino al traguardo, '
                                                               'distante 40 km. Sei minuti dopo parte Tim. '
                                                               'Pedala a 30 km/h e sorpassa Lena alle 13.56. '
                                                               'A che ora Lena raggiunge il traguardo? '
                                                               "Scrivi l'ora nella forma 9.05."}}},
 'zap-stoa-zap1-2012-6-v1': {'prompt': 'In einer Druckerei werden Flyer gedruckt. Maschine A druckt 4800 '
                                       'Flyer pro Stunde, Maschine B 3000 und Maschine C 1200 Flyer pro '
                                       'Stunde. Um 6.40 Uhr wird Maschine A gestartet, um 7.00 Uhr Maschine '
                                       'B und um 7.20 Uhr Maschine C. Um wie viel Uhr sind 30 000 Flyer '
                                       'gedruckt? Schreibe die Zeit in der Form 9.05.',
                             'correct_answer': '10.12',
                             'accepted_answers': ['10.12',
                                                  '10.12 Uhr',
                                                  '10:12 Uhr',
                                                  '10 Uhr 12',
                                                  '10 h 12',
                                                  '10h12',
                                                  '10:12'],
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'Flyers are printed in a print shop. Machine '
                                                               'A prints 4800 flyers per hour, machine B '
                                                               '3000 and machine C 1200 flyers per hour. '
                                                               'Machine A is started at 6.40, machine B at '
                                                               '7.00 and machine C at 7.20. At what time '
                                                               'have 30 000 flyers been printed? Write the '
                                                               'time in the form 9.05.'},
                                              'fr': {'prompt': 'Dans une imprimerie, on imprime des flyers. '
                                                               'La machine A imprime 4800 flyers par heure, '
                                                               'la machine B 3000 et la machine C 1200 '
                                                               'flyers par heure. La machine A est mise en '
                                                               'marche à 6.40, la machine B à 7.00 et la '
                                                               'machine C à 7.20. À quelle heure 30 000 '
                                                               "flyers sont-ils imprimés\xa0? Écris l'heure "
                                                               'sous la forme 9.05.'},
                                              'it': {'prompt': 'In una tipografia si stampano volantini. La '
                                                               "macchina A stampa 4800 volantini all'ora, la "
                                                               'macchina B 3000 e la macchina C 1200 '
                                                               "volantini all'ora. La macchina A viene "
                                                               'avviata alle 6.40, la macchina B alle 7.00 e '
                                                               'la macchina C alle 7.20. A che ora sono '
                                                               'stati stampati 30 000 volantini? Scrivi '
                                                               "l'ora nella forma 9.05."}}},
 'kb-m-236-q2': {'prompt': 'Ein Ball wird vom Boden aus geworfen. Nach $t$ Sekunden ist er $h=-5t^{2}+20t$ '
                           'hoch (Einheit: m). Wie viele m beträgt die grösste Höhe des Balls?',
                 'correct_answer': '20',
                 'accepted_answers': ['20 m'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A ball is thrown from the ground. After $t$ seconds its '
                                                   'height is $h=-5t^{2}+20t$ (unit: m). What is the '
                                                   'greatest height the ball reaches, in m?'},
                                  'fr': {'prompt': 'Une balle est lancée depuis le sol. Après $t$ secondes, '
                                                   'sa hauteur est $h=-5t^{2}+20t$ (unité\xa0: m). Quelle '
                                                   'hauteur maximale, en m, la balle atteint-elle\xa0?'},
                                  'it': {'prompt': 'Una palla viene lanciata dal suolo. Dopo $t$ secondi la '
                                                   'sua altezza è $h=-5t^{2}+20t$ (unità: m). Qual è '
                                                   "l'altezza massima, in m, raggiunta dalla palla?"}}},
 'kb-m-h225-q3': {'prompt': '$f(x)=x^{3}-3x$. Wie gross ist der kleinste Wert von $f$ auf dem Intervall [0; '
                            '2]?',
                  'correct_answer': '-2',
                  'accepted_answers': ['f(1)=-2', 'y=-2'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{3}-3x$. What is the smallest value of $f$ on '
                                                    'the interval [0; 2]?'},
                                   'fr': {'prompt': '$f(x)=x^{3}-3x$. Quelle est la plus petite valeur de '
                                                    "$f$ sur l'intervalle [0\xa0; 2]\xa0?"},
                                   'it': {'prompt': '$f(x)=x^{3}-3x$. Qual è il valore minimo di $f$ '
                                                    "sull'intervallo [0; 2]?"}}},
 'kb-m-h225-q2': {'prompt': '$f(x)=x^{3}-3x$. Wie gross ist der lokale Maximalwert von $f$?',
                  'correct_answer': '2',
                  'accepted_answers': ['f(-1)=2', 'y=2'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{3}-3x$. What is the local maximum value of '
                                                    '$f$?'},
                                   'fr': {'prompt': '$f(x)=x^{3}-3x$. Quelle est la valeur du maximum local '
                                                    'de $f$\xa0?'},
                                   'it': {'prompt': '$f(x)=x^{3}-3x$. Qual è il valore massimo locale di '
                                                    '$f$?'}}},
 'kb-m-h227-q1': {'prompt': 'Was ist das Maximum von $f(x)=x^{2}-2x$ auf [0; 3]?',
                  'correct_answer': '3',
                  'accepted_answers': ['f(3)=3', 'y=3'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the maximum of $f(x)=x^{2}-2x$ on [0, 3]?'},
                                   'fr': {'prompt': 'Quel est le maximum de $f(x)=x^{2}-2x$ sur [0\xa0; '
                                                    '3]\xa0?'},
                                   'it': {'prompt': 'Qual è il massimo di $f(x)=x^{2}-2x$ su [0; 3]?'}}},
 'kb-m-h032-q3': {'prompt': 'Die Funktion $f(x)=2x+1$ ist steigend. Welchen grössten Wert nimmt $f$ auf dem '
                            'Intervall [1; 4] an?',
                  'correct_answer': '9',
                  'accepted_answers': ['f(4)=9'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The function $f(x)=2x+1$ is increasing. What is the '
                                                    'largest value $f$ takes on the interval [1; 4]?'},
                                   'fr': {'prompt': 'La fonction $f(x)=2x+1$ est croissante. Quelle est la '
                                                    "plus grande valeur prise par $f$ sur l'intervalle [1\xa0"
                                                    '; 4]\xa0?'},
                                   'it': {'prompt': 'La funzione $f(x)=2x+1$ è crescente. Qual è il valore '
                                                    "più grande che $f$ assume sull'intervallo [1; 4]?"}}},
 'kb-m-h226-q2': {'prompt': '$f(x)=x^{2}-4x+1$. Wie gross ist der kleinste Wert von $f$?',
                  'correct_answer': '-3',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{2}-4x+1$. What is the smallest value of $f$?'},
                                   'fr': {'prompt': '$f(x)=x^{2}-4x+1$. Quelle est la plus petite valeur de '
                                                    '$f$\xa0?'},
                                   'it': {'prompt': '$f(x)=x^{2}-4x+1$. Qual è il valore minimo di $f$?'}}},
 'kb-m-h227-q2': {'prompt': 'Was ist das Minimum von $f(x)=x^{3}-3x^{2}$ auf $[-2; 3]$?',
                  'correct_answer': '-20',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the minimum of $f(x)=x^{3}-3x^{2}$ on $[-2, '
                                                    '3]$?'},
                                   'fr': {'prompt': 'Quel est le minimum de $f(x)=x^{3}-3x^{2}$ sur $[-2 ; '
                                                    '3]$\xa0?'},
                                   'it': {'prompt': 'Qual è il minimo di $f(x)=x^{3}-3x^{2}$ su $[-2; '
                                                    '3]$?'}}},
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
 'kb-m-h077-q3': {'prompt': 'Die Funktion $y=\\sin (\\omega x)$ mit $\\omega >0$ hat die kleinste positive '
                            'Periode $4\\pi$. Wie gross ist $\\omega$?',
                  'correct_answer': '1/2',
                  'accepted_answers': ['0.5', 'ω=1/2', 'ω=0.5', '2/4'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The function $y=\\sin (\\omega x)$ with $\\omega >0$ '
                                                    'has smallest positive period $4\\pi$. What is '
                                                    '$\\omega$?'},
                                   'fr': {'prompt': 'La fonction $y=\\sin (\\omega x)$ avec $\\omega >0$ a '
                                                    'pour plus petite période positive $4\\pi$. Que vaut '
                                                    '$\\omega$\xa0?'},
                                   'it': {'prompt': 'La funzione $y=\\sin (\\omega x)$ con $\\omega >0$ ha '
                                                    'periodo minimo positivo $4\\pi$. Quanto vale '
                                                    '$\\omega$?'}}},
 'kb-p-h035-q4': {'prompt': 'Eine Kugel mit der Masse 0.1 kg bewegt sich gleichförmig auf einer Kreisbahn '
                            'mit dem Radius 0.05 m; die Zentripetalkraft beträgt 2.0 N. Wie gross ist die '
                            'Winkelgeschwindigkeit der Kugel in rad/s? (nur den Zahlenwert)',
                  'correct_answer': '20',
                  'accepted_answers': ['20 rad/s', '20 1/s', '20 s^-1', '20 s⁻¹'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A ball of mass 0.1 kg moves uniformly on a circle of '
                                                    'radius 0.05 m; the centripetal force is 2.0 N. What is '
                                                    "the ball's angular velocity in rad/s? (number only)"},
                                   'fr': {'prompt': 'Une bille de masse 0.1 kg décrit un mouvement '
                                                    'circulaire uniforme de rayon 0.05 m\xa0; la force '
                                                    'centripète vaut 2.0 N. Quelle est la vitesse angulaire '
                                                    'de la bille, en rad/s\xa0? (valeur numérique '
                                                    'seulement)'},
                                   'it': {'prompt': 'Una pallina di massa 0.1 kg si muove di moto circolare '
                                                    'uniforme su una circonferenza di raggio 0.05 m; la '
                                                    'forza centripeta è di 2.0 N. Quanto vale la velocità '
                                                    'angolare della pallina in rad/s? (solo il valore '
                                                    'numerico)'}}},
 'kb-p-h033-q3': {'prompt': 'Ein Schwungrad dreht sich mit 180 U/min. Wie gross ist seine '
                            'Winkelgeschwindigkeit in rad/s? ($\\pi = 3.14$, auf zwei Dezimalstellen runden) '
                            '(nur den Zahlenwert)',
                  'correct_answer': '18.84',
                  'accepted_answers': ['18.84 rad/s', '18.84 1/s', '18.84 s^-1', '18.84 s⁻¹'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A flywheel turns at 180 rev/min. What is its angular '
                                                    'velocity in rad/s? (take $\\pi = 3.14$, round to two '
                                                    'decimal places) (number only)'},
                                   'fr': {'prompt': 'Un volant tourne à 180 tr/min. Quelle est sa vitesse '
                                                    'angulaire, en rad/s\xa0? (prendre $\\pi = 3.14$, '
                                                    'arrondir à deux décimales) (valeur numérique '
                                                    'seulement)'},
                                   'it': {'prompt': 'Un volano gira a 180 giri/min. Quanto vale la sua '
                                                    'velocità angolare in rad/s? (usa $\\pi = 3.14$, '
                                                    'arrotonda a due decimali) (solo il valore numerico)'}}},
 'kb-m-h101-q3': {'prompt': 'Die komplexen Zahlen $3 + 4i$ und $9 + 12i$ zeigen in die gleiche Richtung. Wie '
                            'gross ist der Betrag ihrer Summe?',
                  'correct_answer': '20',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The complex numbers $3 + 4i$ and $9 + 12i$ point in the '
                                                    'same direction. What is the modulus of their sum?'},
                                   'fr': {'prompt': 'Les nombres complexes $3 + 4i$ et $9 + 12i$ ont la même '
                                                    'direction et le même sens. Quel est le module de leur '
                                                    'somme\xa0?'},
                                   'it': {'prompt': 'I numeri complessi $3 + 4i$ e $9 + 12i$ hanno la stessa '
                                                    'direzione e lo stesso verso. Qual è il modulo della '
                                                    'loro somma?'}}},
 'kb-m-h098-q1': {'prompt': 'Wie gross ist der Betrag der komplexen Zahl $3 + 4i$?',
                  'correct_answer': '5',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the modulus of the complex number $3 + 4i$?'},
                                   'fr': {'prompt': 'Quel est le module du nombre complexe $3 + 4i$\xa0?'},
                                   'it': {'prompt': 'Qual è il modulo del numero complesso $3 + 4i$?'}}},
 'kb-m-h098-q2': {'prompt': 'Wie gross ist der Betrag der komplexen Zahl $-6$?',
                  'correct_answer': '6',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the modulus of the complex number $-6$?'},
                                   'fr': {'prompt': 'Quel est le module du nombre complexe $-6$\xa0?'},
                                   'it': {'prompt': 'Qual è il modulo del numero complesso $-6$?'}}},
 'kb-p-h132-q3': {'prompt': 'Ein Wechselstrom ist in der ersten Hälfte jeder Periode konstant 1 A und in der '
                            'zweiten Hälfte konstant $-7$ A (Gegenrichtung). Berechne seinen Effektivwert. '
                            '(in A, nur Zahl)',
                  'correct_answer': '5',
                  'accepted_answers': ['5 A'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An alternating current is a constant 1 A in the first '
                                                    'half of each period and a constant $-7$ A (opposite '
                                                    'direction) in the second half. Find its rms value. (in '
                                                    'A, number only)'},
                                   'fr': {'prompt': 'Un courant alternatif vaut constamment 1 A pendant la '
                                                    'première moitié de chaque période et constamment $-7$ A '
                                                    '(sens inverse) pendant la seconde. Calcule sa valeur '
                                                    'efficace. (en A, nombre seulement)'},
                                   'it': {'prompt': 'Una corrente alternata vale costantemente 1 A nella '
                                                    'prima metà di ogni periodo e costantemente $-7$ A '
                                                    '(verso opposto) nella seconda. Calcola il suo valore '
                                                    'efficace. (in A, solo il numero)'}}},
 'kb-p-h131-q3': {'prompt': 'Eine Rechteckspule mit $N = 50$ Windungen und der Fläche $A = 0.01$ m² dreht '
                            'sich in einem homogenen Magnetfeld mit $B = 0.4$ T gleichmässig mit $\\omega = '
                            '100$ rad/s um eine Achse senkrecht zum Feld. Berechne den Scheitelwert $E_{m}$ '
                            'der induzierten Spannung. (in V, nur Zahl)',
                  'correct_answer': '20',
                  'accepted_answers': ['20 V'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A rectangular coil with $N = 50$ turns and area $A = '
                                                    '0.01$ m² rotates uniformly at $\\omega = 100$ rad/s in '
                                                    'a uniform field $B = 0.4$ T about an axis perpendicular '
                                                    'to the field. Find the peak emf $E_{m}$. (in V, number '
                                                    'only)'},
                                   'fr': {'prompt': 'Une bobine rectangulaire de $N = 50$ spires et de '
                                                    'surface $A = 0.01$ m² tourne uniformément à $\\omega = '
                                                    '100$ rad/s dans un champ uniforme $B = 0.4$ T autour '
                                                    "d'un axe perpendiculaire au champ. Calcule la valeur de "
                                                    'crête $E_{m}$ de la tension induite. (en V, nombre '
                                                    'seulement)'},
                                   'it': {'prompt': 'Una bobina rettangolare di $N = 50$ spire e area $A = '
                                                    '0.01$ m² ruota uniformemente a $\\omega = 100$ rad/s in '
                                                    'un campo uniforme $B = 0.4$ T attorno a un asse '
                                                    'perpendicolare al campo. Calcola il valore di picco '
                                                    '$E_{m}$ della f.e.m. indotta. (in V, solo il numero)'}}},
 'kb-p-h011-q1': {'prompt': 'Eine leichte Feder mit der Federkonstante $k = 200$ N/m wird innerhalb der '
                            'Elastizitätsgrenze um 5 cm gedehnt. Wie gross ist die Federkraft in N? (nur '
                            'Zahlenwert)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 N'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A light spring with spring constant $k = 200$ N/m is '
                                                    'stretched by 5 cm within its elastic limit. What is the '
                                                    'spring force in N? (number only)'},
                                   'fr': {'prompt': 'Un ressort léger de raideur $k = 200$ N/m est allongé '
                                                    "de 5 cm dans sa limite d'élasticité. Quelle est la "
                                                    'force du ressort, en N\xa0? (valeur numérique '
                                                    'seulement)'},
                                   'it': {'prompt': 'Una molla leggera con costante elastica $k = 200$ N/m '
                                                    'viene allungata di 5 cm entro il limite elastico. '
                                                    'Quanto vale la forza elastica in N? (solo il valore '
                                                    'numerico)'}}},
 'kb-p-h075-q1': {'prompt': 'An einem Gerät liegen 230 V, es fliessen 0.5 A, und es ist 10 min in Betrieb. '
                            'Wie viel Arbeit in J verrichtet der Strom? (nur Zahl)',
                  'correct_answer': '69000',
                  'accepted_answers': ['69000 J', '69 kJ'],
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'An appliance has 230 V across it, draws 0.5 A and runs '
                                                    'for 10 min. How much work in J does the current do? '
                                                    '(number only)'},
                                   'fr': {'prompt': 'Un appareil est soumis à 230 V, parcouru par 0.5 A et '
                                                    'fonctionne pendant 10 min. Quel travail en J le courant '
                                                    'effectue-t-il\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un apparecchio è alimentato a 230 V, assorbe 0.5 A e '
                                                    'funziona per 10 min. Quanto lavoro in J compie la '
                                                    'corrente? (solo il numero)'}}},
 'kb-p-074-q3': {'prompt': 'Bei einer Spannung von 6 V fliesst 100 s lang ein Strom von 0.5 A. Wie viel '
                           'Arbeit in J verrichtet der Strom? (nur Zahl)',
                 'correct_answer': '300',
                 'accepted_answers': ['300 J'],
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'At a voltage of 6 V, a current of 0.5 A flows for 100 s. '
                                                   'How much work in J does the current do? (number only)'},
                                  'fr': {'prompt': 'Sous une tension de 6 V, un courant de 0.5 A circule '
                                                   'pendant 100 s. Quel travail en J le courant '
                                                   'effectue-t-il\xa0? (nombre seulement)'},
                                  'it': {'prompt': 'Con una tensione di 6 V, una corrente di 0.5 A circola '
                                                   'per 100 s. Quanto lavoro in J compie la corrente? (solo '
                                                   'il numero)'}}},
 'prozentrechnung-l2-c3': {'prompt': 'Eine Jacke kostet CHF 120.–. Die Mehrwertsteuer beträgt 8%. Wie viel '
                                     'kostet die Jacke mit MwSt?',
                           'correct_answer': '129.6',
                           'accepted_answers': ['CHF 129.60',
                                                '129.60 CHF',
                                                '129.60 Fr.',
                                                'Fr. 129.60',
                                                '129.60 Franken'],
                           'subject_id': 'mathematics',
                           'translations': {'en': {'prompt': 'A jacket costs CHF 120. VAT is 8%. How much '
                                                             'does the jacket cost including VAT?'},
                                            'fr': {'prompt': 'Une veste coûte CHF 120.–. La TVA est de 8 %. '
                                                             'Combien coûte la veste TVA comprise ?'},
                                            'it': {'prompt': 'Una giacca costa CHF 120.–. L’IVA è dell’8 %. '
                                                             'Quanto costa la giacca IVA inclusa?'}}},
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
 'kb-m-p197-q2': {'prompt': 'In einer Kiste liegen 50 Äpfel, 15 davon sind faul. Wie viel Prozent der Äpfel '
                            'sind faul?',
                  'correct_answer': '30',
                  'accepted_answers': ['30%', '30 %', '30 Prozent'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A crate holds 50 apples, 15 of which are rotten. What '
                                                    'percentage of the apples are rotten?'},
                                   'fr': {'prompt': 'Une caisse contient 50 pommes, dont 15 sont pourries. '
                                                    'Quel pourcentage des pommes est pourri\xa0?'},
                                   'it': {'prompt': 'In una cassa ci sono 50 mele, 15 delle quali sono '
                                                    'marce. Quale percentuale delle mele è marcia?'}}},
 'kb-m-107-q4': {'prompt': 'Das Histogramm zeigt, wie lange die Personen an einem Schalter warten mussten. '
                           'Wie viel Prozent aller Daten stellt das höchste Rechteck dar? (nur die Zahl, '
                           'ohne %)',
                 'correct_answer': '45',
                 'accepted_answers': ['45%', '45 %', '45 Prozent'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The histogram shows how long people had to wait at a '
                                                   'counter. What percentage of all the data does the '
                                                   'tallest rectangle represent? (number only, without %)'},
                                  'fr': {'prompt': "L'histogramme montre combien de temps des personnes ont "
                                                   'attendu à un guichet. Quel pourcentage de toutes les '
                                                   'données le plus haut rectangle représente-t-il\xa0? '
                                                   '(nombre seulement, sans %)'},
                                  'it': {'prompt': "L'istogramma mostra quanto tempo le persone hanno "
                                                   'aspettato a uno sportello. Quale percentuale di tutti i '
                                                   'dati rappresenta il rettangolo più alto? (solo il '
                                                   'numero, senza %)'}}},
 'kb-m-p197-q3': {'prompt': 'Von 40 Personen bestehen 10 den Test. Wie viel Prozent der Personen bestehen '
                            'den Test?',
                  'correct_answer': '25',
                  'accepted_answers': ['25%', '25 %', '25 Prozent'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Out of 40 people, 10 pass the test. What percentage of '
                                                    'the people pass the test?'},
                                   'fr': {'prompt': 'Sur 40 personnes, 10 réussissent le test. Quel '
                                                    'pourcentage des personnes réussit le test\xa0?'},
                                   'it': {'prompt': 'Su 40 persone, 10 superano il test. Che percentuale '
                                                    'delle persone supera il test?'}}},
 'kb-m-p194-q3': {'prompt': 'Die Klasse 6a hat 24 Kinder, 18 davon singen im Schulchor. Wie viel Prozent der '
                            'Klasse singen im Chor? (Schreibe nur die Zahl vor dem Prozentzeichen.)',
                  'correct_answer': '75',
                  'accepted_answers': ['75%', '75 %', '75 Prozent'],
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Class 6a has 24 pupils, and 18 of them sing in the '
                                                    'school choir. What percentage of the class sings in the '
                                                    'choir? (Write only the number before the percent '
                                                    'sign.)'},
                                   'fr': {'prompt': 'La classe 6a compte 24 élèves, dont 18 chantent dans le '
                                                    "chœur de l'école. Quel pourcentage de la classe chante "
                                                    'dans le chœur\xa0? (Écris seulement le nombre devant le '
                                                    'signe %.)'},
                                   'it': {'prompt': 'La classe 6a ha 24 allievi, 18 dei quali cantano nel '
                                                    'coro della scuola. Che percentuale della classe canta '
                                                    'nel coro? (Scrivi solo il numero prima del segno %.)'}}},
 'kb-zap-stoa-zap1-2016-8d-v1': {'prompt': 'Ein grosser Würfel wird aus 64 gleich grossen Holzwürfelchen '
                                           'gebaut (4 Würfelchen pro Kante) und danach aussen auf allen '
                                           'sechs Seiten blau angestrichen. Dann nimmt man Würfelchen so '
                                           'heraus, dass in drei Richtungen quadratische Löcher ganz durch '
                                           'den Würfel gehen (siehe Skizze). Wie viele Quadrate an der '
                                           'Oberfläche des durchlöcherten Würfels (aussen und in den '
                                           'Löchern) sind unbemalt?',
                                 'correct_answer': '48',
                                 'accepted_answers': ['48 Quadrate'],
                                 'subject_id': 'mathematics',
                                 'translations': {'en': {'prompt': 'A large cube is built from 64 small '
                                                                   'wooden cubes of the same size (4 small '
                                                                   'cubes along each edge) and then painted '
                                                                   'blue on the outside on all six faces. '
                                                                   'Then small cubes are taken out so that '
                                                                   'square holes go right through the cube '
                                                                   'in three directions (see sketch). How '
                                                                   'many squares on the surface of the cube '
                                                                   'with holes (outside and inside the '
                                                                   'holes) are unpainted?'},
                                                  'fr': {'prompt': 'On construit un grand cube avec 64 '
                                                                   'petits cubes en bois de même taille (4 '
                                                                   'petits cubes par arête), puis on le '
                                                                   "peint en bleu à l'extérieur sur ses six "
                                                                   'faces. Ensuite, on retire des petits '
                                                                   'cubes de sorte que des trous carrés '
                                                                   'traversent tout le cube dans trois '
                                                                   'directions (voir le croquis). Combien de '
                                                                   'carrés à la surface du cube troué (à '
                                                                   "l'extérieur et dans les trous) ne sont "
                                                                   'pas peints\xa0?'},
                                                  'it': {'prompt': 'Un grande cubo viene costruito con 64 '
                                                                   'cubetti di legno uguali (4 cubetti per '
                                                                   'spigolo) e poi dipinto di blu '
                                                                   "all'esterno su tutte e sei le facce. Poi "
                                                                   'si tolgono dei cubetti in modo che buchi '
                                                                   'quadrati attraversino tutto il cubo in '
                                                                   'tre direzioni (vedi schizzo). Quanti '
                                                                   'quadrati sulla superficie del cubo '
                                                                   "bucato (all'esterno e nei buchi) non "
                                                                   'sono dipinti?'}}},
 'kb-m-248-q4': {'prompt': 'Strecke, gleichseitiges Dreieck, Quadrat, regelmässiges Fünfeck, Kreis, '
                           'Parallelogramm: Wie viele dieser sechs Figuren sind punktsymmetrisch?',
                 'correct_answer': '4',
                 'accepted_answers': ['4 von 6'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Segment, equilateral triangle, square, regular pentagon, '
                                                   'circle, parallelogram: how many of these six figures are '
                                                   'point-symmetric?'},
                                  'fr': {'prompt': 'Segment, triangle équilatéral, carré, pentagone '
                                                   'régulier, cercle, parallélogramme\xa0: combien de ces '
                                                   'six figures ont un centre de symétrie\xa0?'},
                                  'it': {'prompt': 'Segmento, triangolo equilatero, quadrato, pentagono '
                                                   'regolare, cerchio, parallelogramma: quante di queste sei '
                                                   'figure hanno simmetria centrale?'}}},
 'kb-m-001-q3': {'prompt': 'Wie viele der sieben Zahlen $-5$, 0, 3, $-0.2$, 8, $-\\frac{1}{3}$, 0.5 sind '
                           'negativ?',
                 'correct_answer': '3',
                 'accepted_answers': ['3 Zahlen', '3 negative Zahlen', '3 von 7'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'How many of the seven numbers $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5 are negative?'},
                                  'fr': {'prompt': 'Parmi les sept nombres $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5, combien sont strictement '
                                                   'négatifs\xa0?'},
                                  'it': {'prompt': 'Quanti dei sette numeri $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5 sono negativi?'}}},
 'kb-m-213-q2': {'prompt': 'Wie gross ist der Median der Daten 7, 1, 4, 9, 5?',
                 'correct_answer': '5',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the median of the data 7, 1, 4, 9, 5?'},
                                  'fr': {'prompt': 'Quelle est la médiane des données 7, 1, 4, 9, 5\xa0?'},
                                  'it': {'prompt': 'Qual è la mediana dei dati 7, 1, 4, 9, 5?'}}},
 'kb-m-h130-q2': {'prompt': 'Wie gross ist der Median der Stichprobe 1, 3, 3, 7?',
                  'correct_answer': '3',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the median of the sample 1, 3, 3, 7?'},
                                   'fr': {'prompt': "Quelle est la médiane de l'échantillon 1, 3, 3, 7\xa0?"},
                                   'it': {'prompt': 'Qual è la mediana del campione 1, 3, 3, 7?'}}},
 'kb-m-216-q2': {'prompt': 'Wie gross ist das zweite Quartil (der Median) der Daten 2, 4, 6, 8?',
                 'correct_answer': '5',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the second quartile (the median) of the data 2, '
                                                   '4, 6, 8?'},
                                  'fr': {'prompt': 'Quel est le deuxième quartile (la médiane) des données '
                                                   '2, 4, 6, 8\xa0?'},
                                  'it': {'prompt': 'Qual è il secondo quartile (la mediana) dei dati 2, 4, '
                                                   '6, 8?'}}},
 'kb-m-216-q1': {'prompt': 'Daten 1, 2, …, 8: Bestimme das erste und das dritte Quartil, indem du den Median '
                           'jeder Hälfte nimmst. (Erst das erste, dann das dritte Quartil, durch einen '
                           'Strichpunkt getrennt.)',
                 'correct_answer': '2.5; 6.5',
                 'accepted_answers': ['2.5;6.5',
                                      '2.5 ; 6.5',
                                      '2.5, 6.5',
                                      '5/2; 13/2',
                                      '5/2;13/2',
                                      '2 1/2; 6 1/2'],
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Data 1, 2, …, 8: find the lower and upper quartiles by '
                                                   'taking the median of each half. (First the lower, then '
                                                   'the upper quartile, separated by a semicolon.)'},
                                  'fr': {'prompt': 'Données 1, 2, …, 8\xa0: détermine le premier et le '
                                                   'troisième quartile en prenant la médiane de chaque '
                                                   "moitié. (D'abord le premier, puis le troisième quartile, "
                                                   'séparés par un point-virgule.)'},
                                  'it': {'prompt': 'Dati 1, 2, …, 8: determina il primo e il terzo quartile '
                                                   'prendendo la mediana di ciascuna metà. (Prima il primo, '
                                                   'poi il terzo quartile, separati da un punto e '
                                                   'virgola.)'}}},
 'kb-d-zap-w2-q4': {'prompt': 'Ergänze ein Verb aus der Familie «bringen», das «lehren» bedeutet: Meine '
                              'Tante will mir das Jonglieren ___.',
                    'correct_answer': 'beibringen',
                    'subject_id': 'german',
                    'translations': {'en': {'prompt': 'Fill in a verb from the family “bringen” that means '
                                                      '“to teach”: Meine Tante will mir das Jonglieren ___.'},
                                     'fr': {'prompt': 'Complète avec un verbe de la famille «\xa0bringen\xa0'
                                                      '» qui signifie «\xa0enseigner\xa0»\xa0: Meine Tante '
                                                      'will mir das Jonglieren ___.'},
                                     'it': {'prompt': 'Completa con un verbo della famiglia «bringen» che '
                                                      'significa «insegnare»: Meine Tante will mir das '
                                                      'Jonglieren ___.'}}}}

RIGHT = [
    ("kb-d-zap-w4-q4", "der hohe Turm", "de en fr it"),
    ("kb-d-zap-w4-q4", "Der hohe Turm", "de en fr it"),
    ("kb-d-zap-w4-q4", "Der hohe", "de en fr it"),
    ("kb-d-zap-w4-q4", "hohe Turm", "de en fr it"),
    ("kb-d-zap-w4-q4", "Hohe Turm", "de en fr it"),
    ("kb-d-zap-w2-q6", "Nur ein Missverständnis", "de en fr it"),
    ("kb-d-zap-w2-q6", "nur ein Missverständnis", "de en fr it"),
    ("kb-d-zap-w2-q6", "Ein Missverständnis", "de en fr it"),
    ("kb-d-zap-w2-q6", "Es war nur ein Missverständnis", "de en fr it"),
    ("kb-e-p141-q3", "spring comes before summer", "de en fr it"),
    ("kb-e-p141-q3", "Comes before", "de en fr it"),
    ("kb-e-p141-q3", "before summer", "de en fr it"),
    ("kb-e-p141-q3", "Before Summer", "de en fr it"),
    ("kb-p-h100-q2", "|F|=6 N", "de en fr it"),
    ("kb-p-h100-q2", "|F|=6", "de en fr it"),
    ("kb-p-h100-q2", "F=6 N", "de en fr it"),
    ("kb-p-h100-q2", "|F|=200·0.03=6 N", "de en fr it"),
    ("kb-p-h100-q2", "|F_R|=6 N", "de en fr it"),
    ("kb-p-h100-q2", "F_el=6 N", "de en fr it"),
    ("kb-p-h100-q2", "F_F=6 N", "de en fr it"),
    ("kb-p-h100-q2", "F_Feder=6 N", "de en fr it"),
    ("kb-p-h100-q2", "|F_el|=6 N", "de en fr it"),
    ("kb-p-h100-q2", "F_spring=6 N", "en"),
    ("kb-p-h118-q1", "|F|=0.6", "de en fr it"),
    ("kb-p-h118-q1", "|F|=0.6 N", "de en fr it"),
    ("kb-p-h118-q1", "F=0.6 N", "de en fr it"),
    ("kb-p-h118-q1", "|F|=0.5·4·0.6·0.5=0.6 N", "de en fr it"),
    ("kb-p-h118-q4", "|F|=0.5 N", "de en fr it"),
    ("kb-p-h141-q4", "|F|=40 N", "de en fr it"),
    ("kb-p-h141-q4", "F=40 N", "de en fr it"),
    ("kb-p-h092-q4", "|F|=1000 N", "de en fr it"),
    ("kb-p-h013-q3", "|F|=10 N", "de en fr it"),
    ("kb-p-h013-q3", "|F_R|=10 N", "de en fr it"),
    ("kb-p-035-q3", "|F|=2.5 N", "de en fr it"),
    ("kb-p-035-q3", "|F_res|=2.5 N", "de en fr it"),
    ("kb-p-h016-q1", "|F|=5 N", "de en fr it"),
    ("kb-p-h016-q3", "|F|=10 N", "de en fr it"),
    ("kb-p-h037-q2", "|F|=12000 N", "de en fr it"),
    ("kb-p-h037-q2", "|F_N|=12000 N", "de en fr it"),
    ("kb-p-h051-q4", "|F|=30 N", "de en fr it"),
    ("kb-p-h024-q4", "|F|=0.1 N", "de en fr it"),
    ("kb-p-h025-q1", "|F|=4000 N", "de en fr it"),
    ("kb-p-h025-q1", "|F_B|=4000 N", "de en fr it"),
    ("kb-p-h055-q1", "|E|=3000", "de en fr it"),
    ("kb-p-h055-q1", "|E|=3000 N/C", "de en fr it"),
    ("kb-p-h055-q1", "E=3000 N/C", "de en fr it"),
    ("kb-p-h085-q1", "|B|=0.05 T", "de en fr it"),
    ("kb-p-h085-q1", "B=0.05 T", "de en fr it"),
    ("kb-p-h086-q4", "|ΔΦ|=0.16 Wb", "de en fr it"),
    ("kb-p-h086-q4", "|ΔΦ|=0.16", "de en fr it"),
    ("kb-p-h086-q4", "ΔΦ=0.16 Wb", "de en fr it"),
    ("kb-p-h090-q2", "|p|=5 kg·m/s", "de en fr it"),
    ("kb-p-h090-q2", "|p|=5", "de en fr it"),
    ("kb-p-h090-q2", "p=5", "de en fr it"),
    ("kb-p-h091-q2", "|I|=100", "de en fr it"),
    ("kb-p-h091-q2", "I=100 Ns", "de en fr it"),
    ("kb-p-h172-q4", "|v|=100 km/s", "de en fr it"),
    ("kb-p-h172-q4", "v=100 km/s", "de en fr it"),
    ("kb-p-h097-q2", "|v|=0.4 m/s", "de en fr it"),
    ("kb-p-h023-q4", "|a|=2 m/s²", "de en fr it"),
    ("kb-p-h023-q4", "a=2", "de en fr it"),
    ("kb-p-h169-q2", "λ=100 pm", "de en fr it"),
    ("kb-d-zap-s5-q4", "1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "in 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "im Jahr 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "Im Jahre 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "in the year 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "l'année 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "en 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "nell'anno 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "nel 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "en l'an 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "Jahr 1837", "de en fr it"),
    ("kb-d-zap-s5-q4", "the year 1837", "de en fr it"),
    ("kb-d-zap-l2-q1", "2", "de en fr it"),
    ("kb-d-zap-l2-q1", "[2]", "de en fr it"),
    ("kb-d-zap-l2-q1", "Abschnitt 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "2. Abschnitt", "de en fr it"),
    ("kb-d-zap-l2-q1", "im 2. Abschnitt", "de en fr it"),
    ("kb-d-zap-l2-q1", "im Abschnitt 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "in Abschnitt 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "Abschnitt [2]", "de en fr it"),
    ("kb-d-zap-l2-q1", "im zweiten Abschnitt", "de en fr it"),
    ("kb-d-zap-l2-q1", "zweiter Abschnitt", "de en fr it"),
    ("kb-d-zap-l2-q1", "der zweite Abschnitt", "de en fr it"),
    ("kb-d-zap-l2-q1", "second section", "de en fr it"),
    ("kb-d-zap-l2-q1", "the second section", "de en fr it"),
    ("kb-d-zap-l2-q1", "in section 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "in the second section", "de en fr it"),
    ("kb-d-zap-l2-q1", "la partie 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "partie 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "la deuxième partie", "de en fr it"),
    ("kb-d-zap-l2-q1", "dans la partie 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "2e partie", "de en fr it"),
    ("kb-d-zap-l2-q1", "la parte 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "nella parte 2", "de en fr it"),
    ("kb-d-zap-l2-q1", "la seconda parte", "de en fr it"),
    ("kb-d-zap-l2-q1", "2a parte", "de en fr it"),
    ("kb-d-zap-l1-q1", "7:52 am", "en"),
    ("kb-d-zap-l1-q1", "7:52 a.m.", "en"),
    ("kb-d-zap-l1-q1", "7:52 AM", "en"),
    ("kb-d-zap-l1-q1", "7.52 am", "en"),
    ("kb-d-zap-l1-q1", "7:52am", "en"),
    ("kb-d-zap-l1-q1", "7:52", "de en fr it"),
    ("kb-d-zap-l1-q1", "7 Uhr 52", "de en fr it"),
    ("kb-d-zap-l1-q1", "7:52 Uhr", "de en fr it"),
    ("kb-m-p092-q2", "15:15", "en"),
    ("kb-m-p092-q4", "21:45", "en"),
    ("zap-stoa-zap1-2011-6-v1", "14:56", "en"),
    ("zap-stoa-zap1-2012-6-v1", "10:12 am", "en"),
    ("kb-m-236-q2", "20", "de en fr it"),
    ("kb-m-236-q2", "y=20", "de en fr it"),
    ("kb-m-236-q2", "s=20 m", "de en fr it"),
    ("kb-m-236-q2", "h=20", "de en fr it"),
    ("kb-m-236-q2", "h=20 m", "de en fr it"),
    ("kb-m-236-q2", "h_max=20", "de en fr it"),
    ("kb-m-236-q2", "h_max=20 m", "de en fr it"),
    ("kb-m-236-q2", "hmax=20", "de en fr it"),
    ("kb-m-236-q2", "h(2)=20", "de en fr it"),
    ("kb-m-236-q2", "h(2)=20 m", "de en fr it"),
    ("kb-m-236-q2", "h(2)=-5·4+40=20", "de en fr it"),
    ("kb-m-236-q2", "h(2)=-5·2²+20·2=20 m", "de en fr it"),
    ("kb-m-h225-q3", "f(1)=1-3=-2", "de en fr it"),
    ("kb-m-h225-q3", "f(1)=1^3-3·1=-2", "de en fr it"),
    ("kb-m-h225-q3", "f(1)=-2", "de en fr it"),
    ("kb-m-h225-q3", "y=1-3=-2", "de en fr it"),
    ("kb-m-h225-q3", "y=-2", "de en fr it"),
    ("kb-m-h225-q3", "-2", "de en fr it"),
    ("kb-m-h225-q2", "f(-1)=-1+3=2", "de en fr it"),
    ("kb-m-h225-q2", "f(-1)=2", "de en fr it"),
    ("kb-m-h227-q1", "f(3)=9-6=3", "de en fr it"),
    ("kb-m-h032-q3", "f(4)=2·4+1=9", "de en fr it"),
    ("kb-m-h032-q3", "f(4)=8+1=9", "de en fr it"),
    ("kb-m-h226-q2", "f(2)=4-8+1=-3", "de en fr it"),
    ("kb-m-h226-q2", "f(2)=-3", "de en fr it"),
    ("kb-m-h227-q2", "f(-2)=-8-12=-20", "de en fr it"),
    ("kb-m-h227-q2", "f(-2)=-20", "de en fr it"),
    ("kb-m-233-q4", "4", "de en fr it"),
    ("kb-m-233-q4", "y=4", "de en fr it"),
    ("kb-m-233-q4", "y_S=4", "de en fr it"),
    ("kb-m-233-q4", "y_V=4", "de en fr it"),
    ("kb-m-233-q4", "yS=4", "de en fr it"),
    ("kb-m-233-q4", "f(3)=4", "de en fr it"),
    ("kb-m-233-q4", "y(3)=4", "de en fr it"),
    ("kb-m-h077-q3", "1/2", "de en fr it"),
    ("kb-m-h077-q3", "ω=1/2", "de en fr it"),
    ("kb-m-h077-q3", "w=1/2", "de en fr it"),
    ("kb-m-h077-q3", "w=0.5", "de en fr it"),
    ("kb-m-h077-q3", "2π/(4π)=1/2", "de en fr it"),
    ("kb-m-h077-q3", "ω=2π/(4π)=1/2", "de en fr it"),
    ("kb-m-h077-q3", "ω=2π/4π=1/2", "de en fr it"),
    ("kb-m-h077-q3", "omega=0.5", "de en fr it"),
    ("kb-p-h035-q4", "ω=20", "de en fr it"),
    ("kb-p-h035-q4", "w=20 rad/s", "de en fr it"),
    ("kb-p-h033-q3", "w=18.84", "de en fr it"),
    ("kb-m-h101-q3", "20", "de en fr it"),
    ("kb-m-h101-q3", "z=20", "de en fr it"),
    ("kb-m-h101-q3", "|z|=20", "de en fr it"),
    ("kb-m-h101-q3", "|12+16i|=20", "de en fr it"),
    ("kb-m-h101-q3", "|z1+z2|=20", "de en fr it"),
    ("kb-m-h101-q3", "|z_1+z_2|=20", "de en fr it"),
    ("kb-m-h101-q3", "|z₁+z₂|=20", "de en fr it"),
    ("kb-m-h101-q3", "|3+4i+9+12i|=20", "de en fr it"),
    ("kb-m-h101-q3", "5+15=20", "de en fr it"),
    ("kb-m-h098-q1", "|z|=5", "de en fr it"),
    ("kb-m-h098-q1", "|3+4i|=5", "de en fr it"),
    ("kb-m-h098-q2", "|z|=6", "de en fr it"),
    ("kb-m-h098-q2", "|-6|=6", "de en fr it"),
    ("kb-p-h132-q3", "I_rms=5 A", "de en fr it"),
    ("kb-p-h132-q3", "Irms=5 A", "de en fr it"),
    ("kb-p-h132-q3", "I_eff=5 A", "de en fr it"),
    ("kb-p-h132-q3", "I=5 A", "de en fr it"),
    ("kb-p-h132-q3", "5 A", "de en fr it"),
    ("kb-p-h132-q3", "I_RMS=5", "de en fr it"),
    ("kb-p-h131-q3", "E_m=20 V", "de en fr it"),
    ("kb-p-h131-q3", "20 V", "de en fr it"),
    ("kb-p-h025-q1", "F_B=4000", "de en fr it"),
    ("kb-p-h025-q1", "F_Brems=4000", "de en fr it"),
    ("kb-p-h025-q1", "F_brake=4000", "de en fr it"),
    ("kb-p-h025-q1", "F_B=4000 N", "de en fr it"),
    ("kb-p-h025-q1", "F_R=4000", "de en fr it"),
    ("kb-p-h025-q1", "F=4000", "de en fr it"),
    ("kb-p-h025-q1", "F_Brems=1000·4=4000 N", "de en fr it"),
    ("kb-p-h011-q1", "F_F=10 N", "de en fr it"),
    ("kb-p-h011-q1", "F_el=10 N", "de en fr it"),
    ("kb-p-h011-q1", "F_Feder=10 N", "de en fr it"),
    ("kb-p-h011-q1", "F=10 N", "de en fr it"),
    ("kb-p-h011-q1", "|F|=10 N", "de en fr it"),
    ("kb-p-h075-q1", "W_el=69000", "de en fr it"),
    ("kb-p-h075-q1", "W_el=69000 J", "de en fr it"),
    ("kb-p-h075-q1", "W=69000", "de en fr it"),
    ("kb-p-h075-q1", "W_el=230·0.5·600=69000 J", "de en fr it"),
    ("kb-p-074-q3", "W_el=300 J", "de en fr it"),
    ("prozentrechnung-l2-c3", "8% von 120=9.60; 120+9.60=129.60", "de en fr it"),
    ("prozentrechnung-l2-c3", "8% von 120 = 9.60, 120+9.60 = 129.60", "de en fr it"),
    ("prozentrechnung-l2-c3", "8% of 120=9.60; 120+9.60=129.60", "de en fr it"),
    ("prozentrechnung-l2-c3", "8% de 120=9.60; 120+9.60=129.60", "de en fr it"),
    ("prozentrechnung-l2-c3", "8 % von 120 = 9.6; 9.6+120 = 129.6", "de en fr it"),
    ("prozentrechnung-l2-c3", "120·0.08=9.6; 120+9.6=129.6", "de en fr it"),
    ("kb-m-105-q4", "30% aller Spenden", "de en fr it"),
    ("kb-m-105-q4", "30% der Spenden", "de en fr it"),
    ("kb-m-105-q4", "30 % der Spenden", "de en fr it"),
    ("kb-m-105-q4", "30 Prozent der Spenden", "de en fr it"),
    ("kb-m-105-q4", "30 Prozent aller Spenden", "de en fr it"),
    ("kb-m-105-q4", "30% of all donations", "de en fr it"),
    ("kb-m-105-q4", "30% of the donations", "de en fr it"),
    ("kb-m-105-q4", "30% of all the donations", "de en fr it"),
    ("kb-m-105-q4", "30% de l'ensemble des dons", "de en fr it"),
    ("kb-m-105-q4", "30% des dons", "de en fr it"),
    ("kb-m-105-q4", "30% de tous les dons", "de en fr it"),
    ("kb-m-105-q4", "30% di tutte le donazioni", "de en fr it"),
    ("kb-m-105-q4", "30% delle donazioni", "de en fr it"),
    ("kb-m-p197-q2", "30% der Äpfel", "de en fr it"),
    ("kb-m-p197-q2", "30% aller Äpfel", "de en fr it"),
    ("kb-m-p197-q2", "30% of the apples", "de en fr it"),
    ("kb-m-p197-q2", "30% des pommes", "de en fr it"),
    ("kb-m-p197-q2", "30% delle mele", "de en fr it"),
    ("kb-m-107-q4", "45% aller Daten", "de en fr it"),
    ("kb-m-107-q4", "45% der Daten", "de en fr it"),
    ("kb-m-p197-q3", "25% der Personen", "de en fr it"),
    ("kb-m-p194-q3", "75% der Klasse", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 Quadrate", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 unbemalte Quadrate", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 unpainted squares", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 carrés non peints", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 quadrati non dipinti", "de en fr it"),
    ("kb-m-248-q4", "4 punktsymmetrische Figuren", "de en fr it"),
    ("kb-m-248-q4", "4 Figuren", "de en fr it"),
    ("kb-m-001-q3", "3 negative Zahlen", "de en fr it"),
    ("kb-m-213-q2", "5", "de en fr it"),
    ("kb-m-213-q2", "Q2=5", "de en fr it"),
    ("kb-m-213-q2", "Q_2=5", "de en fr it"),
    ("kb-m-213-q2", "Median=5", "de en fr it"),
    ("kb-m-213-q2", "m=5", "de en fr it"),
    ("kb-m-213-q2", "x=5", "de en fr it"),
    ("kb-m-213-q2", "Z=5", "de en fr it"),
    ("kb-m-h130-q2", "3", "de en fr it"),
    ("kb-m-h130-q2", "Q2=3", "de en fr it"),
    ("kb-m-h130-q2", "Q_2=3", "de en fr it"),
    ("kb-m-h130-q2", "(3+3)/2=3", "de en fr it"),
    ("kb-m-216-q2", "5", "de en fr it"),
    ("kb-m-216-q2", "Q2=5", "de en fr it"),
    ("kb-m-216-q1", "2.5; 6.5", "de en fr it"),
    ("kb-m-216-q1", "Q1=2.5; Q3=6.5", "de en fr it"),
    ("kb-d-zap-w2-q4", "beibringen", "de en fr it"),
]

WRONG = [
    ("kb-d-zap-w4-q4", "die hohe Turm", "de en fr it"),
    ("kb-d-zap-w4-q4", "Die hohe Turm", "de en fr it"),
    ("kb-d-zap-w4-q4", "Der hoche Turm", "de en fr it"),
    ("kb-d-zap-w4-q4", "das hohe Turm", "de en fr it"),
    ("kb-d-zap-w2-q6", "Nur ein Unverständnis", "de en fr it"),
    ("kb-d-zap-w2-q6", "Nur eine Missverständnis", "de en fr it"),
    ("kb-e-p141-q3", "spring comes after summer", "de en fr it"),
    ("kb-e-p141-q3", "After summer", "de en fr it"),
    ("kb-p-h100-q2", "|F|=5 N", "de en fr it"),
    ("kb-p-h100-q2", "|x|=6", "de en fr it"),
    ("kb-p-h100-q2", "|E|=6 N", "de en fr it"),
    ("kb-p-h100-q2", "|F|=-6", "de en fr it"),
    ("kb-p-h100-q2", "F_G=6 N", "de en fr it"),
    ("kb-p-h100-q2", "F_N=6 N", "de en fr it"),
    ("kb-p-h100-q2", "F_B=6 N", "de en fr it"),
    ("kb-p-h118-q1", "|B|=0.6", "de en fr it"),
    ("kb-p-h118-q1", "|F|=1.2 N", "de en fr it"),
    ("kb-p-h118-q4", "|F|=0.7 N", "de en fr it"),
    ("kb-p-h141-q4", "|F|=30 N", "de en fr it"),
    ("kb-p-h141-q4", "|R|=40", "de en fr it"),
    ("kb-p-h013-q3", "|F_N|=10 N", "de en fr it"),
    ("kb-p-h013-q3", "|F_G|=10 N", "de en fr it"),
    ("kb-p-035-q3", "|F_G|=2.5 N", "de en fr it"),
    ("kb-p-h025-q1", "|a|=4000", "de en fr it"),
    ("kb-p-h055-q1", "|F|=3000", "de en fr it"),
    ("kb-p-h055-q1", "F=3000 N/C", "de en fr it"),
    ("kb-p-h055-q1", "|q|=3000", "de en fr it"),
    ("kb-p-h085-q1", "|F|=0.05", "de en fr it"),
    ("kb-p-h085-q1", "F=0.05 T", "de en fr it"),
    ("kb-p-h086-q4", "|F|=0.16", "de en fr it"),
    ("kb-p-h086-q4", "F=0.16", "de en fr it"),
    ("kb-p-h086-q4", "|B|=0.16", "de en fr it"),
    ("kb-p-h090-q2", "|F|=5", "de en fr it"),
    ("kb-p-h090-q2", "F=5", "de en fr it"),
    ("kb-p-h090-q2", "|v|=5", "de en fr it"),
    ("kb-p-h091-q2", "|F|=100", "de en fr it"),
    ("kb-p-h091-q2", "F=100 Ns", "de en fr it"),
    ("kb-p-h172-q4", "|F|=100", "de en fr it"),
    ("kb-p-h172-q4", "F=100 km/s", "de en fr it"),
    ("kb-p-h172-q4", "|p|=100", "de en fr it"),
    ("kb-p-h097-q2", "|p|=0.4", "de en fr it"),
    ("kb-p-h023-q4", "|F|=2", "de en fr it"),
    ("kb-p-h169-q2", "|F|=100", "de en fr it"),
    ("kb-p-h169-q2", "F=100 pm", "de en fr it"),
    ("kb-p-h169-q2", "|p|=100", "de en fr it"),
    ("kb-d-zap-s5-q4", "im Jahr 1836", "de en fr it"),
    ("kb-d-zap-s5-q4", "1836", "de en fr it"),
    ("kb-d-zap-s5-q4", "im Jahr 1838", "de en fr it"),
    ("kb-d-zap-s5-q4", "nell'anno 1836", "de en fr it"),
    ("kb-d-zap-s5-q4", "1837 Jahre", "de en fr it"),
    ("kb-d-zap-s5-q4", "nach 1837", "de en fr it"),
    ("kb-d-zap-l2-q1", "[3]", "de en fr it"),
    ("kb-d-zap-l2-q1", "Abschnitt 3", "de en fr it"),
    ("kb-d-zap-l2-q1", "3. Abschnitt", "de en fr it"),
    ("kb-d-zap-l2-q1", "im dritten Abschnitt", "de en fr it"),
    ("kb-d-zap-l2-q1", "third section", "de en fr it"),
    ("kb-d-zap-l2-q1", "la partie 3", "de en fr it"),
    ("kb-d-zap-l2-q1", "2 Abschnitte", "de en fr it"),
    ("kb-d-zap-l2-q1", "Zeile 2", "de en fr it"),
    ("kb-d-zap-l1-q1", "7:52 pm", "en"),
    ("kb-d-zap-l1-q1", "7:52 p.m.", "en"),
    ("kb-d-zap-l1-q1", "7:45 am", "en"),
    ("kb-d-zap-l1-q1", "7:53", "de en fr it"),
    ("kb-d-zap-l1-q1", "7:52 pm", "de en fr it"),
    ("kb-m-p092-q2", "3:15 am", "en"),
    ("kb-m-p092-q2", "15:15 am", "en"),
    ("kb-m-p092-q2", "3:15 pm", "en"),
    ("kb-m-p092-q4", "9:45 am", "en"),
    ("kb-m-p092-q4", "9:45 pm", "en"),
    ("zap-stoa-zap1-2011-6-v1", "2:56 am", "en"),
    ("zap-stoa-zap1-2011-6-v1", "2:56", "en"),
    ("zap-stoa-zap1-2012-6-v1", "10:12 pm", "en"),
    ("kb-m-236-q2", "h=25", "de en fr it"),
    ("kb-m-236-q2", "h(1)=20", "de en fr it"),
    ("kb-m-236-q2", "h(1)=15", "de en fr it"),
    ("kb-m-236-q2", "t=20", "de en fr it"),
    ("kb-m-236-q2", "h_min=20", "de en fr it"),
    ("kb-m-236-q2", "h(2)=-5·4+30=20", "de en fr it"),
    ("kb-m-236-q2", "h_0=20", "de en fr it"),
    ("kb-m-h225-q3", "f(1)=1-2=-2", "de en fr it"),
    ("kb-m-h225-q3", "f(0)=-2", "de en fr it"),
    ("kb-m-h225-q3", "f(1)=-1", "de en fr it"),
    ("kb-m-h225-q3", "f(0)=1-3=-2", "de en fr it"),
    ("kb-m-h225-q3", "x=-2", "de en fr it"),
    ("kb-m-h225-q3", "x=1", "de en fr it"),
    ("kb-m-h225-q2", "f(2)=2", "de en fr it"),
    ("kb-m-h225-q2", "f(2)=8-6=2", "de en fr it"),
    ("kb-m-h225-q2", "f(1)=2", "de en fr it"),
    ("kb-m-h225-q2", "f(-1)=-1+2=2", "de en fr it"),
    ("kb-m-h225-q2", "f(1)=-1+3=2", "de en fr it"),
    ("kb-m-h227-q1", "f(3)=9-5=3", "de en fr it"),
    ("kb-m-h032-q3", "f(4)=8+2=9", "de en fr it"),
    ("kb-m-h032-q3", "f(3)=9", "de en fr it"),
    ("kb-m-h226-q2", "f(2)=4-8=-3", "de en fr it"),
    ("kb-m-233-q4", "x_S=4", "de en fr it"),
    ("kb-m-233-q4", "f(4)=4", "de en fr it"),
    ("kb-m-233-q4", "x=4", "de en fr it"),
    ("kb-m-233-q4", "f(2)=4", "de en fr it"),
    ("kb-m-233-q4", "y_S=5", "de en fr it"),
    ("kb-m-h077-q3", "W=0.5", "de en fr it"),
    ("kb-m-h077-q3", "T=0.5", "de en fr it"),
    ("kb-m-h077-q3", "w=2", "de en fr it"),
    ("kb-m-h077-q3", "2π/(2π)=1/2", "de en fr it"),
    ("kb-m-h077-q3", "ω=2π/(8π)=1/2", "de en fr it"),
    ("kb-m-h077-q3", "f=0.5", "de en fr it"),
    ("kb-m-h077-q3", "x=0.5", "de en fr it"),
    ("kb-p-h035-q4", "v=20", "de en fr it"),
    ("kb-p-h035-q4", "f=20", "de en fr it"),
    ("kb-m-h101-q3", "|z|=15", "de en fr it"),
    ("kb-m-h101-q3", "|12+15i|=20", "de en fr it"),
    ("kb-m-h101-q3", "|z1-z2|=20", "de en fr it"),
    ("kb-m-h101-q3", "|z1|=20", "de en fr it"),
    ("kb-m-h101-q3", "|3+4i|=20", "de en fr it"),
    ("kb-m-h101-q3", "|z2|=20", "de en fr it"),
    ("kb-m-h098-q1", "|z|=7", "de en fr it"),
    ("kb-m-h098-q1", "|4+3i|=5", "de en fr it"),
    ("kb-m-h098-q2", "|z|=-6", "de en fr it"),
    ("kb-p-h132-q3", "I_0=5 A", "de en fr it"),
    ("kb-p-h132-q3", "I_max=5 A", "de en fr it"),
    ("kb-p-h132-q3", "I_m=5 A", "de en fr it"),
    ("kb-p-h132-q3", "U_eff=5", "de en fr it"),
    ("kb-p-h132-q3", "I0=5", "de en fr it"),
    ("kb-p-h131-q3", "E_rms=20 V", "de en fr it"),
    ("kb-p-h131-q3", "E_eff=20 V", "de en fr it"),
    ("kb-p-h025-q1", "F_G=4000", "de en fr it"),
    ("kb-p-h025-q1", "F_N=4000", "de en fr it"),
    ("kb-p-h025-q1", "F_el=4000", "de en fr it"),
    ("kb-p-h025-q1", "F_B=5000", "de en fr it"),
    ("kb-p-h025-q1", "B=4000", "de en fr it"),
    ("kb-p-h011-q1", "F_G=10 N", "de en fr it"),
    ("kb-p-h011-q1", "F_B=10 N", "de en fr it"),
    ("kb-p-h011-q1", "F_R=10", "de en fr it"),
    ("kb-p-h011-q1", "F_N=10 N", "de en fr it"),
    ("kb-p-h075-q1", "P_el=69000", "de en fr it"),
    ("kb-p-h075-q1", "W_kin=69000", "de en fr it"),
    ("kb-p-h075-q1", "U_el=69000", "de en fr it"),
    ("kb-p-074-q3", "P_el=300", "de en fr it"),
    ("prozentrechnung-l2-c3", "8% von 120=9.70; 120+9.60=129.60", "de en fr it"),
    ("prozentrechnung-l2-c3", "8% von 120=9.60; 120+9.60=130", "de en fr it"),
    ("prozentrechnung-l2-c3", "8% von 120=9.60", "de en fr it"),
    ("prozentrechnung-l2-c3", "7% von 120=9.60; 120+9.60=129.60", "de en fr it"),
    ("kb-m-105-q4", "30% der Klassen", "de en fr it"),
    ("kb-m-105-q4", "30% der Klasse B", "de en fr it"),
    ("kb-m-105-q4", "25% der Spenden", "de en fr it"),
    ("kb-m-105-q4", "30% of the classes", "de en fr it"),
    ("kb-m-105-q4", "30% des classes", "de en fr it"),
    ("kb-m-105-q4", "30% mehr Spenden", "de en fr it"),
    ("kb-m-105-q4", "30% der Klasse", "de en fr it"),
    ("kb-m-p197-q2", "30% der Kisten", "de en fr it"),
    ("kb-m-p197-q2", "30% der Birnen", "de en fr it"),
    ("kb-m-p197-q2", "70% der Äpfel", "de en fr it"),
    ("kb-m-107-q4", "45% der Rechtecke", "de en fr it"),
    ("kb-m-p197-q3", "25% der Tests", "de en fr it"),
    ("kb-m-p194-q3", "75% der Schule", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 bemalte Quadrate", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 painted squares", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 carrés peints", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 quadrati dipinti", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 blaue Quadrate", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 unbemalte Würfel", "de en fr it"),
    ("kb-m-248-q4", "4 achsensymmetrische Figuren", "de en fr it"),
    ("kb-m-001-q3", "3 positive Zahlen", "de en fr it"),
    ("kb-m-213-q2", "Q1=5", "de en fr it"),
    ("kb-m-213-q2", "Q3=5", "de en fr it"),
    ("kb-m-213-q2", "Q_1=5", "de en fr it"),
    ("kb-m-213-q2", "Q_3=5", "de en fr it"),
    ("kb-m-h130-q2", "Q1=3", "de en fr it"),
    ("kb-m-h130-q2", "Q3=3", "de en fr it"),
    ("kb-m-h130-q2", "Q_3=3", "de en fr it"),
    ("kb-m-216-q2", "Q1=5", "de en fr it"),
    ("kb-m-216-q2", "Q3=5", "de en fr it"),
    ("kb-m-216-q1", "Q1=6.5; Q3=2.5", "de en fr it"),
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
    ["|" + "1+" * 300 + "i|=20", "f(1)=" + "1-3=" * 200 + "-2", "h(2)=" + "9^" * 200 + "9=20", "Der " * 300 + "hohe", "h=" + "2" * 400,
     "8% von 120=9.6;" * 60 + "129.6", "2π/" * 200 + "4π=1/2"],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

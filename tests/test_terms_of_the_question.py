"""A pupil's own `x`, `nach 20 Tagen`, `P(A∩B)`, `A(7,3)`, `f(-1)+f(2)`, `v_B` and other terms of the
question (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-180-q1': {'prompt': 'Wie viele Diagonalen hat ein Achteck? (nur die Zahl)',
 'correct_answer': '20',
 'explanation': 'Ein $n$-Eck hat $\\frac{n(n-3)}{2}$ Diagonalen, ein Achteck also $8 \\times 5 : 2 = '
                '20$.',
 'subject_id': 'mathematics',
 'translations': {'en': {'prompt': 'How many diagonals does an octagon have? (number only)'},
                  'fr': {'prompt': 'Combien de diagonales a un octogone\xa0? (seulement le nombre)'},
                  'it': {'prompt': 'Quante diagonali ha un ottagono? (solo il numero)'}}},
 'kb-m-046-q3': {'prompt': 'In einer Werkstatt stellen 28 Personen Schrauben und Muttern her. Jede Person '
                           'schafft pro Tag 12 Schrauben oder 18 Muttern. Zu 1 Schraube gehören 2 Muttern. '
                           'Wie viele Personen müssen Schrauben herstellen, damit Schrauben und Muttern '
                           'jeden Tag genau zusammenpassen?',
                 'correct_answer': '12',
                 'accepted_answers': ['12 Personen', 'x=12'],
                 'explanation': '$x$ Personen stellen Schrauben her, $(28-x)$ Personen Muttern. Es braucht '
                                'doppelt so viele Muttern wie Schrauben: $2\\times 12x=18(28-x)$, also '
                                '$x=12$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In a workshop, 28 workers make bolts and nuts. Each '
                                                   'worker can make 12 bolts or 18 nuts per day. Each bolt '
                                                   'needs 2 nuts. How many workers should make bolts so that '
                                                   'the bolts and nuts made each day match exactly?'},
                                  'fr': {'prompt': 'Dans un atelier, 28 personnes fabriquent des vis et des '
                                                   'écrous. Chacune peut faire 12 vis ou 18 écrous par jour. '
                                                   'Il faut 2 écrous pour 1 vis. Combien de personnes '
                                                   'doivent fabriquer des vis pour que vis et écrous '
                                                   'correspondent exactement chaque jour\xa0?'},
                                  'it': {'prompt': "In un'officina 28 persone producono viti e dadi. Ogni "
                                                   'persona produce al giorno 12 viti oppure 18 dadi. A 1 '
                                                   'vite servono 2 dadi. Quante persone devono produrre viti '
                                                   'affinché ogni giorno viti e dadi corrispondano '
                                                   'esattamente?'}}},
 'kb-m-062-q5': {'prompt': 'Zwei Geraden schneiden sich. Einer der Winkel ist 40° grösser als sein '
                           'Nebenwinkel. Wie viele Grad misst dieser Winkel?',
                 'correct_answer': '110',
                 'accepted_answers': ['110°', '110 °', '110 Grad'],
                 'explanation': 'Der Winkel sei $x^{\\circ}$. Dann gilt $x-(180-x)=40$, $2x=220$, $x=110$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Two lines intersect. One of the angles is 40° larger '
                                                   'than the angle next to it on the straight line. How many '
                                                   'degrees is this angle?'},
                                  'fr': {'prompt': "Deux droites se coupent. L'un des angles mesure 40° de "
                                                   'plus que son angle adjacent supplémentaire. Combien de '
                                                   'degrés mesure cet angle\xa0?'},
                                  'it': {'prompt': 'Due rette si intersecano. Uno degli angoli è di 40° più '
                                                   'ampio del suo angolo adiacente. Quanti gradi misura '
                                                   'questo angolo?'}}},
 'kb-m-017-q5': {'prompt': 'Eine Zahl mal $-\\frac{3}{5}$ ergibt 9. Wie heisst die Zahl?',
                 'correct_answer': '-15',
                 'accepted_answers': ['-45/3'],
                 'explanation': 'Die Zahl $= '
                                '9:\\left(-\\frac{3}{5}\\right)=9\\times\\left(-\\frac{5}{3}\\right)=-15$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A number times $-\\frac{3}{5}$ equals 9. What is the '
                                                   'number?'},
                                  'fr': {'prompt': 'Un nombre multiplié par $-\\frac{3}{5}$ donne 9. Quel '
                                                   'est ce nombre\xa0?'},
                                  'it': {'prompt': 'Un numero moltiplicato per $-\\frac{3}{5}$ dà 9. Qual è '
                                                   'il numero?'}}},
 'kb-m-065-q5': {'prompt': 'Im Dreieck $\\triangle ABC$ gilt $\\angle C=90^{\\circ}$, $AC=3$ cm, $BC=4$ cm '
                           'und $AB=5$ cm. Wie viele cm beträgt der Abstand des Punktes $C$ von der Geraden '
                           '$AB$? (Als Dezimalzahl)',
                 'correct_answer': '2.4',
                 'accepted_answers': ['2.4 cm'],
                 'explanation': 'Der Abstand von $C$ zu $AB$ sei $h$. Die Fläche auf zwei Arten berechnet: '
                                '$\\frac{1}{2}\\times 3\\times 4=\\frac{1}{2}\\times 5\\times h$, also '
                                '$h=\\frac{12}{5}=2.4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In $\\triangle ABC$, $\\angle C=90^{\\circ}$, $AC=3$ cm, '
                                                   '$BC=4$ cm and $AB=5$ cm. How many cm is the distance '
                                                   'from point $C$ to line $AB$? (As a decimal)'},
                                  'fr': {'prompt': 'Dans le triangle $\\triangle ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $AC=3$ cm, $BC=4$ cm et $AB=5$ cm. '
                                                   'Combien de cm mesure la distance du point $C$ à la '
                                                   'droite $AB$\xa0? (En nombre décimal)'},
                                  'it': {'prompt': 'Nel triangolo $\\triangle ABC$, $\\angle C=90^{\\circ}$, '
                                                   '$AC=3$ cm, $BC=4$ cm e $AB=5$ cm. Quanti cm misura la '
                                                   'distanza del punto $C$ dalla retta $AB$? (Come numero '
                                                   'decimale)'}}},
 'kb-m-312-q3': {'prompt': 'Bei einer Baumart stabilisiert sich die relative Häufigkeit der Setzlinge, die '
                           'nach dem Verpflanzen anwachsen, bei 0.9. Wie viele Setzlinge muss man ungefähr '
                           'verpflanzen, damit etwa 1800 anwachsen?',
                 'correct_answer': '2000',
                 'accepted_answers': ['2000 Setzlinge'],
                 'explanation': 'Die Anwachswahrscheinlichkeit ist etwa 0.9. Sind $x$ Setzlinge zu '
                                'verpflanzen, gilt $0.9x=1800$, also $x=2000$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'For a type of tree, the relative frequency of seedlings '
                                                   'that survive transplanting settles at 0.9. About how '
                                                   'many seedlings must be transplanted so that about 1800 '
                                                   'survive?'},
                                  'fr': {'prompt': "Pour une espèce d'arbre, la fréquence des jeunes plants "
                                                   'qui reprennent après transplantation se stabilise à 0.9. '
                                                   'Combien de plants faut-il transplanter environ pour '
                                                   "qu'environ 1800 reprennent\xa0?"},
                                  'it': {'prompt': 'Per una specie di albero, la frequenza relativa delle '
                                                   'piantine che attecchiscono dopo il trapianto si '
                                                   'stabilizza a 0.9. Circa quante piantine bisogna '
                                                   'trapiantare perché ne attecchiscano circa 1800?'}}},
 'kb-m-270-q2': {'prompt': 'Zwei ähnliche Vielecke haben das Ähnlichkeitsverhältnis 2:3. Eine Seite des '
                           'kleineren Vielecks ist 6 cm lang. Berechne die entsprechende Seite des grösseren '
                           'Vielecks (in cm).',
                 'correct_answer': '9',
                 'accepted_answers': ['9 cm'],
                 'explanation': 'Entsprechende Seiten stehen im Ähnlichkeitsverhältnis: '
                                '$\\frac{6}{x}=\\frac{2}{3}$, also $x=9$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Two similar polygons have a scale factor of 2:3. One '
                                                   'side of the smaller polygon is 6 cm. Find the '
                                                   'corresponding side of the larger polygon (in cm).'},
                                  'fr': {'prompt': 'Deux polygones semblables ont un rapport de similitude '
                                                   'de 2:3. Un côté du petit polygone mesure 6 cm. Calcule '
                                                   'le côté correspondant du grand polygone (en cm).'},
                                  'it': {'prompt': 'Due poligoni simili hanno rapporto di similitudine 2:3. '
                                                   'Un lato del poligono più piccolo misura 6 cm. Calcola il '
                                                   'lato corrispondente del poligono più grande (in cm).'}}},
 'kb-m-059-q5': {'prompt': 'Der Supplementwinkel eines Winkels ist 3-mal so gross wie sein Komplementwinkel. '
                           'Wie viele Grad misst der Winkel?',
                 'correct_answer': '45',
                 'accepted_answers': ['45°', '45 Grad'],
                 'explanation': 'Der Winkel sei $x^{\\circ}$. Dann gilt $180-x=3(90-x)$, also $x=45$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The supplement of an angle is 3 times its complement. '
                                                   'How many degrees is the angle?'},
                                  'fr': {'prompt': "Le supplément d'un angle est le triple de son "
                                                   'complément. Combien de degrés mesure cet angle\xa0?'},
                                  'it': {'prompt': 'Il supplementare di un angolo è il triplo del suo '
                                                   "complementare. Quanti gradi misura l'angolo?"}}},
 'kb-m-209-q3': {'prompt': 'Ein Handy-Abo kostet 20 Fr. Grundgebühr pro Monat und 0.1 Fr. pro '
                           'Gesprächsminute. In einem Monat betragen die Kosten 50 Fr. Wie viele Minuten '
                           'wurde telefoniert?',
                 'correct_answer': '300',
                 'accepted_answers': ['300 Minuten', '300 min'],
                 'explanation': 'Kosten $y=20+0.1x$; $y=50$ ergibt $0.1x=30$, $x=300$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A mobile phone plan costs a monthly fee of 20 CHF plus '
                                                   '0.1 CHF per minute of calls. One month the bill is 50 '
                                                   'CHF. How many minutes of calls were made?'},
                                  'fr': {'prompt': 'Un abonnement de téléphone mobile coûte 20 Fr. par mois '
                                                   "plus 0.1 Fr. par minute d'appel. Un mois, la facture "
                                                   "s'élève à 50 Fr. Combien de minutes d'appel y a-t-il "
                                                   'eu\xa0?'},
                                  'it': {'prompt': 'Un abbonamento telefonico costa 20 Fr. al mese più 0.1 '
                                                   'Fr. per ogni minuto di chiamata. In un mese la bolletta '
                                                   'è di 50 Fr. Quanti minuti di chiamata sono stati '
                                                   'fatti?'}}},
 'kb-m-228-q2': {'prompt': 'Verlängert man die Seiten eines Quadrats um 3 cm, so beträgt sein Flächeninhalt '
                           '49 cm². Wie lang war die Seite des ursprünglichen Quadrats? (In cm)',
                 'correct_answer': '4',
                 'accepted_answers': ['4 cm', '4cm'],
                 'explanation': 'Ist die ursprüngliche Seitenlänge $x$, so gilt $(x+3)^{2}=49$, $x+3=\\pm '
                                '7$, $x=4$ oder $x=-10$ (fällt weg). Die ursprüngliche Seite ist also 4 cm '
                                'lang.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'When each side of a square is increased by 3 cm, its '
                                                   'area becomes 49 cm². What was the side length of the '
                                                   'original square? (In cm)'},
                                  'fr': {'prompt': "Si l'on allonge de 3 cm le côté d'un carré, son aire "
                                                   'devient 49 cm². Quelle était la longueur du côté du '
                                                   'carré de départ\xa0? (En cm)'},
                                  'it': {'prompt': 'Se si allunga di 3 cm il lato di un quadrato, la sua '
                                                   'area diventa 49 cm². Quanto misurava il lato del '
                                                   'quadrato iniziale? (In cm)'}}},
 'zap-stoa-zap1-2019-3-v1': {'prompt': 'Eine Ziege gibt täglich 3 Liter Milch. Bäuerin Frei hat 12 Ziegen; '
                                       'erfahrungsgemäss fressen diese eine Weide in 30 Tagen ab. Sie kauft '
                                       'so viele Ziegen dazu, dass sie jeden Tag insgesamt 54 Liter Milch '
                                       'erhält. Nach wie vielen Tagen ist die Weide jetzt abgefressen?',
                             'correct_answer': '20',
                             'accepted_answers': ['20 Tage', '20 d'],
                             'explanation': 'Für 54 Liter pro Tag braucht sie $54 : 3 = 18$ Ziegen.\n'
                                            '12 Ziegen brauchen 30 Tage, also reicht die Weide für $12 '
                                            '\\cdot 30 = 360$ Ziegentage.\n'
                                            '$360 : 18 = 20$ Tage.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Eine Ziege gibt täglich 3 Liter Milch. '
                                                               'Bäuerin Frei hat 12 Ziegen; erfahrungsgemäss '
                                                               'fressen diese eine Weide in 30 Tagen ab. Sie '
                                                               'kauft so viele Ziegen dazu, dass sie jeden '
                                                               'Tag insgesamt 54 Liter Milch erhält. Nach '
                                                               'wie vielen Tagen ist die Weide jetzt '
                                                               'abgefressen?'},
                                              'en': {'prompt': 'A goat gives 3 litres of milk a day. Farmer '
                                                               'Frei has 12 goats; from experience, they '
                                                               'graze a pasture bare in 30 days. She buys '
                                                               'enough extra goats to get 54 litres of milk '
                                                               'in total every day. After how many days is '
                                                               'the pasture now grazed bare?'},
                                              'fr': {'prompt': 'Une chèvre donne 3 litres de lait par jour. '
                                                               'La paysanne Frei a 12 chèvres\xa0; '
                                                               "d'expérience, elles broutent un pâturage en "
                                                               '30 jours. Elle achète autant de chèvres '
                                                               "supplémentaires qu'il faut pour obtenir "
                                                               'chaque jour 54 litres de lait en tout. Au '
                                                               'bout de combien de jours le pâturage est-il '
                                                               'maintenant brouté\xa0?'},
                                              'it': {'prompt': 'Una capra dà 3 litri di latte al giorno. La '
                                                               'contadina Frei ha 12 capre; per esperienza, '
                                                               'queste brucano un pascolo in 30 giorni. '
                                                               'Compra tante capre in più da ottenere ogni '
                                                               'giorno in tutto 54 litri di latte. Dopo '
                                                               'quanti giorni il pascolo è ora brucato?'}}},
 'kb-m-047-q1': {'prompt': 'Lena und Marco sind 100 km voneinander entfernt und fahren mit 30 km/h und 20 '
                           'km/h aufeinander zu. Nach wie vielen Stunden treffen sie sich? (in Stunden)',
                 'correct_answer': '2',
                 'accepted_answers': ['2 h', '2 Std.', '2 Stunden', 't=2', 't=2 h'],
                 'explanation': 'Begegnung: Summe der Wege = Summe der Geschwindigkeiten × Zeit, '
                                '$(30+20)t=100$, also $t=2$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Lena and Marco are 100 km apart and travel towards each '
                                                   'other at 30 km/h and 20 km/h. After how many hours do '
                                                   'they meet? (in hours)'},
                                  'fr': {'prompt': "Lena et Marco sont à 100 km l'un de l'autre et roulent "
                                                   "l'un vers l'autre à 30 km/h et 20 km/h. Après combien "
                                                   "d'heures se rencontrent-ils\xa0? (en heures)"},
                                  'it': {'prompt': 'Lena e Marco distano 100 km e si vengono incontro a 30 '
                                                   'km/h e 20 km/h. Dopo quante ore si incontrano? (in '
                                                   'ore)'}}},
 'kb-m-h276-q4': {'prompt': 'Nach der Einnahme einer Tablette beträgt die Konzentration des Wirkstoffs im '
                            'Blut $c(t)=5t\\cdot e^{-0.5t}$ ($t$ in Stunden, $c$ in mg/l). Nach wie vielen '
                            'Stunden ist die Konzentration am höchsten?',
                  'correct_answer': '2',
                  'explanation': "$c'(t)=5e^{-0.5t}+5t\\cdot(-0.5)e^{-0.5t}=(5-2.5t)\\cdot e^{-0.5t}$. Der "
                                 'Faktor $e^{-0.5t}$ ist nie 0, also $5-2.5t=0$, $t=2$. Vorher steigt $c$, '
                                 'nachher fällt $c$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'After a tablet is taken, the concentration of the drug '
                                                    'in the blood is $c(t)=5t\\cdot e^{-0.5t}$ ($t$ in '
                                                    'hours, $c$ in mg/l). After how many hours is the '
                                                    'concentration highest?'},
                                   'fr': {'prompt': "Après la prise d'un comprimé, la concentration du "
                                                    'médicament dans le sang est $c(t)=5t\\cdot e^{-0.5t}$ '
                                                    "($t$ en heures, $c$ en mg/l). Après combien d'heures la "
                                                    'concentration est-elle maximale\xa0?'},
                                   'it': {'prompt': "Dopo l'assunzione di una compressa, la concentrazione "
                                                    'del farmaco nel sangue è $c(t)=5t\\cdot e^{-0.5t}$ ($t$ '
                                                    'in ore, $c$ in mg/l). Dopo quante ore la concentrazione '
                                                    'è massima?'}}},
 'kb-m-h281-q5': {'prompt': 'Ein Läufer rennt mit konstant 6 m/s. In dem Moment, in dem er an einer '
                            'stehenden Velofahrerin vorbeikommt, fährt sie in dieselbe Richtung los. Ihre '
                            'Geschwindigkeit nach $t$ Sekunden ist $v(t)=1.5t$ m/s. Nach wie vielen Sekunden '
                            'holt sie ihn ein?',
                  'correct_answer': '8',
                  'explanation': 'Beide Wege müssen gleich sein: $\\int_{0}^{t} 1.5s\\,ds=0.75t^{2}$ und '
                                 '$6t$. $0.75t^{2}=6t$ ergibt für $t>0$: $t=8$. Nach 4 s sind nur die '
                                 'Geschwindigkeiten gleich, dann liegt sie noch zurück.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A runner runs at a constant 6 m/s. At the moment he '
                                                    'passes a cyclist who is standing still, she sets off in '
                                                    'the same direction. Her velocity after $t$ seconds is '
                                                    '$v(t)=1.5t$ m/s. After how many seconds does she catch '
                                                    'up with him?'},
                                   'fr': {'prompt': 'Un coureur court à une vitesse constante de 6 m/s. Au '
                                                    "moment où il passe devant une cycliste à l'arrêt, elle "
                                                    'démarre dans la même direction. Sa vitesse après $t$ '
                                                    'secondes est $v(t)=1.5t$ m/s. Après combien de secondes '
                                                    'le rattrape-t-elle\xa0?'},
                                   'it': {'prompt': 'Un corridore corre a 6 m/s costanti. Nel momento in cui '
                                                    'passa davanti a una ciclista ferma, lei parte nella '
                                                    'stessa direzione. La sua velocità dopo $t$ secondi è '
                                                    '$v(t)=1.5t$ m/s. Dopo quanti secondi lo raggiunge?'}}},
 'kb-m-h277-q11': {'prompt': 'Von einem 15 m hohen Turm wird ein Stein senkrecht nach oben geworfen. Seine '
                             'Geschwindigkeit nach $t$ Sekunden ist $v(t)=10-10t$ m/s (nach oben positiv). '
                             'Nach wie vielen Sekunden trifft er am Fuss des Turms auf?',
                   'correct_answer': '3',
                   'explanation': 'Die Höhe ist die Stammfunktion von $v$ mit $h(0)=15$: '
                                  '$h(t)=15+10t-5t^{2}=-5(t-3)(t+1)$. $h(t)=0$ ergibt für $t>0$ nur $t=3$.',
                   'subject_id': 'mathematics',
                   'translations': {'en': {'prompt': 'A stone is thrown vertically upwards from a tower 15 m '
                                                     'high. Its velocity after $t$ seconds is $v(t)=10-10t$ '
                                                     'm/s (upwards is positive). After how many seconds does '
                                                     'it hit the ground at the foot of the tower?'},
                                    'fr': {'prompt': "Du haut d'une tour de 15 m, on lance une pierre "
                                                     'verticalement vers le haut. Sa vitesse après $t$ '
                                                     'secondes est $v(t)=10-10t$ m/s (positive vers le '
                                                     'haut). Après combien de secondes touche-t-elle le sol '
                                                     'au pied de la tour\xa0?'},
                                    'it': {'prompt': 'Da una torre alta 15 m si lancia un sasso '
                                                     "verticalmente verso l'alto. La sua velocità dopo $t$ "
                                                     "secondi è $v(t)=10-10t$ m/s (positiva verso l'alto). "
                                                     'Dopo quanti secondi tocca il suolo ai piedi della '
                                                     'torre?'}}},
 'zap-stoa-zap1-2008-8a-v1': {'prompt': 'Zwei Inline-Skaterinnen fahren gleich schnell auf einer 9 km langen '
                                        'Rundstrecke, aber in entgegengesetzter Richtung. Um 7.40 Uhr '
                                        'kreuzen sie sich zum ersten Mal; bis 7.52 Uhr kreuzen sie sich '
                                        'nicht noch einmal. Um 7.52 Uhr sind sie 6 km voneinander entfernt, '
                                        'gemessen entlang der Strecke über die Stelle, an der sie sich um '
                                        '7.40 Uhr gekreuzt haben.\n'
                                        '\n'
                                        'Mit wie vielen km/h fahren die beiden?',
                              'correct_answer': '15',
                              'accepted_answers': ['15 km/h', '15 kmh'],
                              'explanation': 'Seit 7.40 Uhr hat sich jede gleich weit von der '
                                             'Kreuzungsstelle entfernt; zusammen sind es 6 km, jede ist also '
                                             '3 km gefahren.\n'
                                             'Von 7.40 bis 7.52 Uhr sind es 12 min $= \\frac{1}{5}$ h.\n'
                                             '$3 \\cdot 5 = 15$ km/h.',
                              'subject_id': 'math',
                              'translations': {'de': {'prompt': 'Zwei Inline-Skaterinnen fahren gleich '
                                                                'schnell auf einer 9 km langen Rundstrecke, '
                                                                'aber in entgegengesetzter Richtung. Um 7.40 '
                                                                'Uhr kreuzen sie sich zum ersten Mal; bis '
                                                                '7.52 Uhr kreuzen sie sich nicht noch '
                                                                'einmal. Um 7.52 Uhr sind sie 6 km '
                                                                'voneinander entfernt, gemessen entlang der '
                                                                'Strecke über die Stelle, an der sie sich um '
                                                                '7.40 Uhr gekreuzt haben.\n'
                                                                '\n'
                                                                'Mit wie vielen km/h fahren die beiden?'},
                                               'en': {'prompt': 'Two inline skaters skate equally fast on a '
                                                                '9 km circuit, but in opposite directions. '
                                                                'At 7.40 they pass each other for the first '
                                                                'time; up to 7.52 they do not pass each '
                                                                'other again. At 7.52 they are 6 km apart, '
                                                                'measured along the track through the point '
                                                                'where they passed each other at 7.40.\n'
                                                                '\n'
                                                                'At how many km/h are the two skating?'},
                                               'fr': {'prompt': 'Deux patineuses en roller roulent à la même '
                                                                'vitesse sur un circuit de 9 km, mais en '
                                                                'sens inverse. À 7 h 40, elles se croisent '
                                                                "pour la première fois\xa0; jusqu'à 7 h 52, "
                                                                'elles ne se croisent plus. À 7 h 52, elles '
                                                                "sont à 6 km l'une de l'autre, distance "
                                                                'mesurée le long du circuit en passant par '
                                                                "l'endroit où elles se sont croisées à 7 h "
                                                                '40.\n'
                                                                '\n'
                                                                'À combien de km/h roulent-elles\xa0?'},
                                               'it': {'prompt': 'Due pattinatrici in linea vanno alla stessa '
                                                                'velocità su un circuito di 9 km, ma in '
                                                                'direzioni opposte. Alle 7.40 si incrociano '
                                                                'per la prima volta; fino alle 7.52 non si '
                                                                'incrociano più. Alle 7.52 si trovano a 6 km '
                                                                "l'una dall'altra, misurati lungo il "
                                                                'circuito passando per il punto in cui si '
                                                                'sono incrociate alle 7.40.\n'
                                                                '\n'
                                                                'A quanti km/h vanno le due pattinatrici?'}}},
 'kb-p-h093-q2': {'prompt': 'Eine Person der Masse 60 kg springt mit der waagrechten Geschwindigkeit 4 m/s '
                            'auf einen Wagen der Masse 20 kg, der auf einer reibungsfreien waagrechten '
                            'Fläche steht. Mit wie vielen m/s bewegen sich Person und Wagen danach '
                            'gemeinsam? (nur Zahl)',
                  'correct_answer': '3',
                  'accepted_answers': ['3 m/s'],
                  'explanation': 'In waagrechter Richtung ist die resultierende äussere Kraft null, der '
                                 'Impuls bleibt erhalten: $60 \\times 4 = (60 + 20)v$, $v = 3$ m/s.',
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
 'kb-m-007-q2': {'prompt': 'Wie viele Einheiten ist der Punkt zu $-7$ auf der Zahlengeraden vom Nullpunkt '
                           'entfernt?',
                 'correct_answer': '7',
                 'accepted_answers': ['7 Einheiten'],
                 'explanation': 'Geometrische Bedeutung des Betrags: $|-7|$ ist der Abstand des Punktes zu '
                                '$-7$ vom Nullpunkt, also 7.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'How many units is the point for $-7$ on the number line '
                                                   'from the origin?'},
                                  'fr': {'prompt': "À combien d'unités de l'origine se trouve le point qui "
                                                   'représente $-7$ sur la droite numérique\xa0?'},
                                  'it': {'prompt': "A quante unità dall'origine si trova il punto che "
                                                   'rappresenta $-7$ sulla retta numerica?'}}},
 'kb-m-001-q3': {'prompt': 'Wie viele der sieben Zahlen $-5$, 0, 3, $-0.2$, 8, $-\\frac{1}{3}$, 0.5 sind '
                           'negativ?',
                 'correct_answer': '3',
                 'accepted_answers': ['3 Zahlen', '3 negative Zahlen', '3 von 7'],
                 'explanation': 'Negativ sind $-5$, $-0.2$ und $-\\frac{1}{3}$, also 3 Zahlen; 0 ist nicht '
                                'negativ.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'How many of the seven numbers $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5 are negative?'},
                                  'fr': {'prompt': 'Parmi les sept nombres $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5, combien sont strictement '
                                                   'négatifs\xa0?'},
                                  'it': {'prompt': 'Quanti dei sette numeri $-5$, 0, 3, $-0.2$, 8, '
                                                   '$-\\frac{1}{3}$, 0.5 sono negativi?'}}},
 'kb-m-131-q5': {'prompt': 'Strecke, gleichseitiges Dreieck, allgemeines Parallelogramm, Kreis, '
                           'gleichschenkliges Trapez, Quadrat: Wie viele dieser Figuren sind '
                           'achsensymmetrisch? (Gib eine Zahl ein)',
                 'correct_answer': '5',
                 'explanation': 'Ein (allgemeines) Parallelogramm ist nicht achsensymmetrisch, die übrigen 5 '
                                'schon.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Segment, equilateral triangle, general parallelogram, '
                                                   'circle, isosceles trapezium, square: how many of these '
                                                   'figures are line-symmetric? (Enter a number)'},
                                  'fr': {'prompt': 'Segment, triangle équilatéral, parallélogramme '
                                                   'quelconque, cercle, trapèze isocèle, carré\xa0: combien '
                                                   'de ces figures ont un axe de symétrie\xa0? (Écris un '
                                                   'nombre)'},
                                  'it': {'prompt': 'Segmento, triangolo equilatero, parallelogramma '
                                                   'generico, cerchio, trapezio isoscele, quadrato: quante '
                                                   'di queste figure hanno un asse di simmetria? (Scrivi un '
                                                   'numero)'}}},
 'kb-m-078-q2': {'prompt': 'Wie viele der reellen Zahlen $-2$; 0; $\\sqrt{3}$; $\\frac{1}{2}$; $\\pi$; '
                           '$-\\sqrt{9}$ sind rational?',
                 'correct_answer': '4',
                 'accepted_answers': ['4 rationale Zahlen'],
                 'explanation': '$-\\sqrt{9} = -3$, also sind $-2$, 0, $\\frac{1}{2}$ und $-3$ rational, '
                                '$\\sqrt{3}$ und $\\pi$ sind irrational. Es sind 4.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'How many of the real numbers $-2$; 0; $\\sqrt{3}$; '
                                                   '$\\frac{1}{2}$; $\\pi$; $-\\sqrt{9}$ are rational?'},
                                  'fr': {'prompt': 'Combien des nombres réels $-2$\xa0; 0\xa0; '
                                                   '$\\sqrt{3}$\xa0; $\\frac{1}{2}$\xa0; $\\pi$\xa0; '
                                                   '$-\\sqrt{9}$ sont rationnels\xa0?'},
                                  'it': {'prompt': 'Quanti dei numeri reali $-2$; 0; $\\sqrt{3}$; '
                                                   '$\\frac{1}{2}$; $\\pi$; $-\\sqrt{9}$ sono razionali?'}}},
 'kb-m-077-q3': {'prompt': 'Gegeben sind die Zahlen 3.14; $\\sqrt{5}$; $-\\pi$; 0.1010010001… (zwischen zwei '
                           'aufeinanderfolgenden Einsen steht jeweils eine Null mehr); $\\sqrt{16}$; '
                           '$\\frac{22}{7}$; $\\sqrt[3]{8}$. Wie viele davon sind irrational?',
                 'correct_answer': '3',
                 'accepted_answers': ['3 irrationale Zahlen', '3 Zahlen'],
                 'explanation': '$\\sqrt{5}$, $-\\pi$ und 0.1010010001… (unendlich, nicht periodisch) sind '
                                'irrational; 3.14, $\\sqrt{16} = 4$, $\\frac{22}{7}$ und $\\sqrt[3]{8} = 2$ '
                                'sind rational. Es sind 3.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given the numbers 3.14; $\\sqrt{5}$; $-\\pi$; '
                                                   '0.1010010001… (one more 0 between each pair of '
                                                   'consecutive 1s); $\\sqrt{16}$; $\\frac{22}{7}$; '
                                                   '$\\sqrt[3]{8}$. How many of them are irrational?'},
                                  'fr': {'prompt': 'On donne les nombres 3.14\xa0; $\\sqrt{5}$\xa0; '
                                                   '$-\\pi$\xa0; 0.1010010001… (un 0 de plus à chaque fois '
                                                   'entre deux 1 consécutifs)\xa0; $\\sqrt{16}$\xa0; '
                                                   '$\\frac{22}{7}$\xa0; $\\sqrt[3]{8}$. Combien sont '
                                                   'irrationnels\xa0?'},
                                  'it': {'prompt': 'Sono dati i numeri 3.14; $\\sqrt{5}$; $-\\pi$; '
                                                   "0.1010010001… (tra due 1 consecutivi c'è ogni volta uno "
                                                   '0 in più); $\\sqrt{16}$; $\\frac{22}{7}$; '
                                                   '$\\sqrt[3]{8}$. Quanti sono irrazionali?'}}},
 'zap-stoa-zap1-2023-4-v1': {'prompt': 'Entscheide, ohne die Rechnungen auszuführen, ob die Gleichungen '
                                       'richtig sind.\n'
                                       '(1) $80 \\cdot 347.2 = 100 \\cdot 347.2 - 20 \\cdot 347.2$\n'
                                       '(2) $6524.38 - 136.4 + 63.6 = 6524.38 - 200$\n'
                                       '(3) $57.35 \\cdot 4.8 = 4.8 \\cdot 57.35$\n'
                                       '(4) $932.4 : 45 \\cdot 3 = 932.4 : 15$\n'
                                       'Wie viele der vier Gleichungen sind richtig?',
                             'correct_answer': '3',
                             'accepted_answers': ['3 Gleichungen',
                                                  '3 von 4',
                                                  '3 richtige Gleichungen',
                                                  '3 richtige',
                                                  '3 sind richtig'],
                             'explanation': '(1) richtig: $80 = 100 - 20$ (Verteilgesetz).\n'
                                            '(2) falsch: $-136.4 + 63.6 = -72.8$, nicht $-200$.\n'
                                            '(3) richtig (Vertauschungsgesetz); (4) richtig: $: 45 \\cdot 3$ '
                                            'ist dasselbe wie $: 15$.\n'
                                            'Also sind 3 Gleichungen richtig.',
                             'subject_id': 'math',
                             'translations': {'de': {'prompt': 'Entscheide, ohne die Rechnungen auszuführen, '
                                                               'ob die Gleichungen richtig sind.\n'
                                                               '(1) $80 \\cdot 347.2 = 100 \\cdot 347.2 - 20 '
                                                               '\\cdot 347.2$\n'
                                                               '(2) $6524.38 - 136.4 + 63.6 = 6524.38 - '
                                                               '200$\n'
                                                               '(3) $57.35 \\cdot 4.8 = 4.8 \\cdot 57.35$\n'
                                                               '(4) $932.4 : 45 \\cdot 3 = 932.4 : 15$\n'
                                                               'Wie viele der vier Gleichungen sind '
                                                               'richtig?'},
                                              'en': {'prompt': 'Decide, without doing the calculations, '
                                                               'whether the equations are correct.\n'
                                                               '(1) $80 \\cdot 347.2 = 100 \\cdot 347.2 - 20 '
                                                               '\\cdot 347.2$\n'
                                                               '(2) $6524.38 - 136.4 + 63.6 = 6524.38 - '
                                                               '200$\n'
                                                               '(3) $57.35 \\cdot 4.8 = 4.8 \\cdot 57.35$\n'
                                                               '(4) $932.4 \\div 45 \\cdot 3 = 932.4 \\div '
                                                               '15$\n'
                                                               'How many of the four equations are correct?'},
                                              'fr': {'prompt': 'Décide, sans effectuer les calculs, si les '
                                                               'égalités sont justes.\n'
                                                               '(1) $80 \\cdot 347.2 = 100 \\cdot 347.2 - 20 '
                                                               '\\cdot 347.2$\n'
                                                               '(2) $6524.38 - 136.4 + 63.6 = 6524.38 - '
                                                               '200$\n'
                                                               '(3) $57.35 \\cdot 4.8 = 4.8 \\cdot 57.35$\n'
                                                               '(4) $932.4 : 45 \\cdot 3 = 932.4 : 15$\n'
                                                               'Combien des quatre égalités sont justes\xa0'
                                                               '?'},
                                              'it': {'prompt': 'Decidi, senza eseguire i calcoli, se le '
                                                               'uguaglianze sono corrette.\n'
                                                               '(1) $80 \\cdot 347.2 = 100 \\cdot 347.2 - 20 '
                                                               '\\cdot 347.2$\n'
                                                               '(2) $6524.38 - 136.4 + 63.6 = 6524.38 - '
                                                               '200$\n'
                                                               '(3) $57.35 \\cdot 4.8 = 4.8 \\cdot 57.35$\n'
                                                               '(4) $932.4 : 45 \\cdot 3 = 932.4 : 15$\n'
                                                               'Quante delle quattro uguaglianze sono '
                                                               'corrette?'}}},
 'kb-m-159-q4': {'prompt': 'Mache $\\frac{1}{x^{2}-x}$ und $\\frac{1}{x^{2}-1}$ gleichnamig; der Hauptnenner '
                           'sei das Polynom $P$. Welchen Wert hat $P$ für $x=3$?',
                 'correct_answer': '24',
                 'accepted_answers': ['P=24'],
                 'explanation': '$x^{2}-x=x(x-1)$, $x^{2}-1=(x-1)(x+1)$; Hauptnenner $P=x(x-1)(x+1)$, für '
                                '$x=3$ ist $P=3\\times 2\\times 4=24$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Bring $\\frac{1}{x^{2}-x}$ and $\\frac{1}{x^{2}-1}$ to a '
                                                   'common denominator, and call the lowest common '
                                                   'denominator $P$. What is $P$ for $x=3$?'},
                                  'fr': {'prompt': 'Réduis $\\frac{1}{x^{2}-x}$ et $\\frac{1}{x^{2}-1}$ au '
                                                   'même dénominateur\xa0; on note $P$ le plus petit '
                                                   'dénominateur commun. Que vaut $P$ pour $x=3$\xa0?'},
                                  'it': {'prompt': 'Riduci $\\frac{1}{x^{2}-x}$ e $\\frac{1}{x^{2}-1}$ allo '
                                                   'stesso denominatore; sia $P$ il minimo comune '
                                                   'denominatore. Quanto vale $P$ per $x=3$?'}}},
 'kb-m-080-q5': {'prompt': 'Es gilt $\\sqrt{3} \\approx 1.732$. Berechne einen Näherungswert von $2\\sqrt{3} '
                           '- 1$, auf 0.01 genau.',
                 'correct_answer': '2.46',
                 'explanation': '$2\\sqrt{3} - 1 \\approx 2 \\times 1.732 - 1 = 2.464$, auf 0.01 genau '
                                'gerundet 2.46.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given $\\sqrt{3} \\approx 1.732$, find an approximate '
                                                   'value of $2\\sqrt{3} - 1$, correct to 0.01.'},
                                  'fr': {'prompt': 'On sait que $\\sqrt{3} \\approx 1.732$. Calcule une '
                                                   'valeur approchée de $2\\sqrt{3} - 1$ à 0.01 près.'},
                                  'it': {'prompt': 'Sapendo che $\\sqrt{3} \\approx 1.732$, calcola un '
                                                   'valore approssimato di $2\\sqrt{3} - 1$ a meno di '
                                                   '0.01.'}}},
 'kb-m-023-q2': {'prompt': 'Runde 3.14159 auf 0.01 genau. Wie lautet das Ergebnis?',
                 'correct_answer': '3.14',
                 'explanation': 'Auf 0.01 genau heisst: zwei Nachkommastellen behalten. Die '
                                'Tausendstelziffer 1 ist kleiner als 5, also wird abgerundet: 3.14.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Round 3.14159 to the nearest 0.01. What is the result?'},
                                  'fr': {'prompt': 'Arrondis 3.14159 à 0.01 près. Quel est le résultat\xa0?'},
                                  'it': {'prompt': 'Arrotonda 3.14159 a 0.01. Qual è il risultato?'}}},
 'kb-m-h248-q2': {'prompt': '$A$ und $B$ sind unabhängig, $P(A)=\\frac{1}{2}$, $P(B)=\\frac{1}{4}$. Wie '
                            'gross ist $P(A \\text{ und } B \\text{ treten beide ein})$?',
                  'correct_answer': '1/8',
                  'accepted_answers': ['0.125', '12.5%', '12.5 %'],
                  'explanation': 'Bei Unabhängigkeit darf man multiplizieren: $\\frac{1}{8}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$A$ and $B$ are independent, $P(A)=\\frac{1}{2}$, '
                                                    '$P(B)=\\frac{1}{4}$. What is $P(A \\text{ and } B '
                                                    '\\text{ both occur})$?'},
                                   'fr': {'prompt': '$A$ et $B$ sont indépendants, $P(A)=\\frac{1}{2}$, '
                                                    '$P(B)=\\frac{1}{4}$. Que vaut $P(A \\text{ et } B '
                                                    '\\text{ se réalisent tous deux})$\xa0?'},
                                   'it': {'prompt': '$A$ e $B$ sono indipendenti, $P(A)=\\frac{1}{2}$, '
                                                    '$P(B)=\\frac{1}{4}$. Quanto vale $P(A \\text{ e } B '
                                                    '\\text{ si verificano entrambi})$?'}}},
 'kb-m-h245-q1': {'prompt': '$P(A) = \\frac{1}{2}$, $P(B|A) = \\frac{1}{3}$. Wie gross ist $P(A \\text{ und '
                            '} B \\text{ treten beide ein})$? Gib das Ergebnis als Bruch an.',
                  'correct_answer': '1/6',
                  'explanation': 'Multiplikationssatz: $\\frac{1}{2}\\times\\frac{1}{3} = \\frac{1}{6}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$P(A) = \\frac{1}{2}$, $P(B|A) = \\frac{1}{3}$. What is '
                                                    '$P(A \\text{ and } B \\text{ both happen})$? Give your '
                                                    'answer as a fraction.'},
                                   'fr': {'prompt': '$P(A) = \\frac{1}{2}$, $P(B|A) = \\frac{1}{3}$. Combien '
                                                    'vaut $P(A \\text{ et } B \\text{ se produisent tous '
                                                    'deux})$\xa0? Donne le résultat sous forme de fraction.'},
                                   'it': {'prompt': '$P(A) = \\frac{1}{2}$, $P(B|A) = \\frac{1}{3}$. Quanto '
                                                    'vale $P(A \\text{ e } B \\text{ avvengono entrambi})$? '
                                                    'Scrivi il risultato come frazione.'}}},
 'kb-m-h268-q2': {'prompt': 'Es gilt $P(A\\cap B) = 0.12$ und $P(B) = 0.4$. Wie gross ist $P(A|B)$?',
                  'correct_answer': '0.3',
                  'accepted_answers': ['3/10', '30%', '30 %', '12/40', '6/20'],
                  'explanation': '$P(A|B) = P(A\\cap B) : P(B) = 0.12 : 0.4 = 0.3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$P(A\\cap B) = 0.12$ and $P(B) = 0.4$. What is '
                                                    '$P(A|B)$?'},
                                   'fr': {'prompt': 'On a $P(A\\cap B) = 0.12$ et $P(B) = 0.4$. Que vaut '
                                                    '$P(A|B)$\xa0?'},
                                   'it': {'prompt': 'Si ha $P(A\\cap B) = 0.12$ e $P(B) = 0.4$. Quanto vale '
                                                    '$P(A|B)$?'}}},
 'kb-m-h138-q2': {'prompt': '$P(A)=\\frac{1}{2}$, $P(B)=\\frac{1}{3}$, $P(A\\cap B)=\\frac{1}{6}$. Wie gross '
                            'ist $P(A\\cup B)$? Gib das Ergebnis als Bruch an.',
                  'correct_answer': '2/3',
                  'accepted_answers': ['4/6'],
                  'explanation': 'Sind die Ereignisse nicht unvereinbar, zieht man den gemeinsamen Teil ab: '
                                 '$\\frac{1}{2}+\\frac{1}{3}-\\frac{1}{6}=\\frac{2}{3}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$P(A)=\\frac{1}{2}$, $P(B)=\\frac{1}{3}$, $P(A\\cap '
                                                    'B)=\\frac{1}{6}$. What is $P(A\\cup B)$? Give the '
                                                    'answer as a fraction.'},
                                   'fr': {'prompt': '$P(A)=\\frac{1}{2}$, $P(B)=\\frac{1}{3}$, $P(A\\cap '
                                                    'B)=\\frac{1}{6}$. Que vaut $P(A\\cup B)$\xa0? Donne le '
                                                    'résultat sous forme de fraction.'},
                                   'it': {'prompt': '$P(A)=\\frac{1}{2}$, $P(B)=\\frac{1}{3}$, $P(A\\cap '
                                                    'B)=\\frac{1}{6}$. Quanto vale $P(A\\cup B)$? Scrivi il '
                                                    'risultato come frazione.'}}},
 'kb-m-h069-q3': {'prompt': 'Wie viele Grad hat der Winkel zwischen 0° und 90° mit $\\tan x=1$?',
                  'correct_answer': '45',
                  'accepted_answers': ['45°', '45 °', 'x=45', 'x=45°', '45 Grad'],
                  'explanation': 'Der Tangens von 45° ist 1; in diesem Bereich gibt es keine zweite Lösung.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Between 0° and 90°, how many degrees is the angle with '
                                                    '$\\tan x=1$?'},
                                   'fr': {'prompt': "Entre 0° et 90°, combien de degrés mesure l'angle tel "
                                                    'que $\\tan x=1$\xa0?'},
                                   'it': {'prompt': "Tra 0° e 90°, quanti gradi misura l'angolo con $\\tan "
                                                    'x=1$?'}}},
 'kb-m-116-q4': {'prompt': 'Die beiden spitzen Winkel eines rechtwinkligen Dreiecks unterscheiden sich um '
                           '20°. Wie viele Grad misst der grössere?',
                 'correct_answer': '55',
                 'accepted_answers': ['55°', '55 Grad'],
                 'explanation': 'Die spitzen Winkel seien $x$ und $x+20$. Dann ist $2x+20 = 90$, also $x = '
                                '35$, und der grössere spitze Winkel misst 55°.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The two acute angles of a right-angled triangle differ '
                                                   'by 20°. How many degrees is the larger one?'},
                                  'fr': {'prompt': "Les deux angles aigus d'un triangle rectangle diffèrent "
                                                   'de 20°. Combien de degrés mesure le plus grand\xa0?'},
                                  'it': {'prompt': 'I due angoli acuti di un triangolo rettangolo '
                                                   'differiscono di 20°. Quanti gradi misura il maggiore?'}}},
 'kb-m-p100-q4': {'prompt': 'Ein Winkel von 80° wird in 2 gleich grosse Teile geteilt. Wie viele Grad misst '
                            'jeder Teil?',
                  'correct_answer': '40',
                  'accepted_answers': ['40°', '40 Grad'],
                  'explanation': 'Halbieren heisst durch 2 teilen, also $80^{\\circ} : 2 = 40^{\\circ}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'An angle of 80° is split into 2 equal parts. How many '
                                                    'degrees does each part measure?'},
                                   'fr': {'prompt': 'Un angle de 80° est partagé en 2 parts égales. Combien '
                                                    'de degrés mesure chaque part\xa0?'},
                                   'it': {'prompt': 'Un angolo di 80° viene diviso in 2 parti uguali. Quanti '
                                                    'gradi misura ogni parte?'}}},
 'kb-m-h162-q3': {'prompt': 'Die Ebene $E_{1}$ hat den Normalenvektor $n_{1}=(0, 0, 1)$, die Ebene $E_{2}$ '
                            'den Normalenvektor $n_{2}=(0, 1, 1)$. Wie gross ist der Schnittwinkel der '
                            'beiden Ebenen in Grad?',
                  'correct_answer': '45',
                  'accepted_answers': ['45°', '45 Grad'],
                  'explanation': '$\\cos \\alpha = |n_{1}\\cdot n_{2}| / (|n_{1}|\\cdot|n_{2}|) = 1 / '
                                 '\\left(1\\cdot\\sqrt{2}\\right) = \\frac{\\sqrt{2}}{2}$, also $\\alpha = '
                                 '45^{\\circ}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Plane $E_{1}$ has normal vector $n_{1}=(0, 0, 1)$, '
                                                    'plane $E_{2}$ has normal vector $n_{2}=(0, 1, 1)$. What '
                                                    'is the angle between the two planes in degrees?'},
                                   'fr': {'prompt': 'Le plan $E_{1}$ a pour vecteur normal $n_{1}=(0 ; 0 ; '
                                                    '1)$, le plan $E_{2}$ a pour vecteur normal $n_{2}=(0 ; '
                                                    "1 ; 1)$. Quel est l'angle entre les deux plans, en "
                                                    'degrés\xa0?'},
                                   'it': {'prompt': 'Il piano $E_{1}$ ha vettore normale $n_{1}=(0; 0; 1)$, '
                                                    'il piano $E_{2}$ ha vettore normale $n_{2}=(0; 1; 1)$. '
                                                    "Quanto misura l'angolo tra i due piani, in gradi?"}}},
 'kb-m-h235-q2': {'prompt': '7 verschiedene Bücher werden an Lea, Noah und Mia verteilt, jede Person erhält '
                            '1 Buch. Wie viele Möglichkeiten gibt es?',
                  'correct_answer': '210',
                  'accepted_answers': ['210 Möglichkeiten'],
                  'explanation': 'Die Personen sind verschieden, die Verteilung der Bücher hat also eine '
                                 'Reihenfolge: $A(7,3)=7\\times 6\\times 5=210$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '7 different books are given to Lea, Noah and Mia, 1 '
                                                    'book each. How many ways are there?'},
                                   'fr': {'prompt': 'On distribue 7 livres différents à Lea, Noah et Mia, 1 '
                                                    'livre chacun. Combien de possibilités y a-t-il\xa0?'},
                                   'it': {'prompt': 'Si distribuiscono 7 libri diversi a Lea, Noah e Mia, 1 '
                                                    'libro ciascuno. Quante possibilità ci sono?'}}},
 'kb-m-h235-q3': {'prompt': 'Mit den Ziffern 1, 2, 3 und 4, jede höchstens einmal, sollen dreistellige '
                            'Zahlen gebildet werden. Wie viele gibt es?',
                  'correct_answer': '24',
                  'accepted_answers': ['24 Zahlen'],
                  'explanation': 'Hunderter, Zehner und Einer bilden eine Variation: $A(4,3)=24$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Using the digits 1, 2, 3 and 4, each at most once, how '
                                                    'many three-digit numbers can you form?'},
                                   'fr': {'prompt': 'Avec les chiffres 1, 2, 3 et 4, chacun au plus une '
                                                    'fois, combien de nombres à trois chiffres peut-on '
                                                    'former\xa0?'},
                                   'it': {'prompt': 'Con le cifre 1, 2, 3 e 4, ognuna al massimo una volta, '
                                                    'quanti numeri di tre cifre si possono formare?'}}},
 'kb-m-h234-q1': {'prompt': 'Wie viele Variationen ohne Wiederholung gibt es, wenn man aus 6 verschiedenen '
                            'Elementen 2 auswählt und die Reihenfolge beachtet?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 Möglichkeiten', '30 Variationen'],
                  'explanation': 'Für die erste Stelle gibt es 6, für die zweite noch 5 Möglichkeiten: '
                                 '$6!/(6 - 2)! = 6 \\cdot 5 = 30$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many variations without repetition are there when '
                                                    'you choose 2 out of 6 different elements and the order '
                                                    'matters?'},
                                   'fr': {'prompt': "Combien y a-t-il d'arrangements sans répétition si l'on "
                                                    'choisit 2 éléments parmi 6 éléments différents en '
                                                    "tenant compte de l'ordre\xa0?"},
                                   'it': {'prompt': 'Quante disposizioni senza ripetizione ci sono se si '
                                                    'scelgono 2 elementi tra 6 elementi diversi tenendo '
                                                    "conto dell'ordine?"}}},
 'kb-m-h029-q3': {'prompt': '$f(x)=x^{2}$, $x\\in\\{-1, 2\\}$. Wie gross ist die Summe der beiden '
                            'Funktionswerte?',
                  'correct_answer': '5',
                  'explanation': '$1+4=5$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{2}$, $x\\in\\{-1, 2\\}$. What is the sum of '
                                                    'the two function values?'},
                                   'fr': {'prompt': '$f(x)=x^{2}$, $x\\in\\{-1 ; 2\\}$. Quelle est la somme '
                                                    'des deux valeurs de la fonction\xa0?'},
                                   'it': {'prompt': '$f(x)=x^{2}$, $x\\in\\{-1; 2\\}$. Qual è la somma dei '
                                                    'due valori della funzione?'}}},
 'kb-m-h128-q2': {'prompt': 'Klasse A hat die relative Häufigkeit 0.2, Klasse B 0.35. Wie gross ist die '
                            'Differenz der beiden relativen Häufigkeiten?',
                  'correct_answer': '0.15',
                  'accepted_answers': ['3/20', '15%', '15 %', '15/100', '15 Prozentpunkte'],
                  'explanation': 'Die Differenz ist $0.35 - 0.2 = 0.15$, also 15 Prozentpunkte.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Class A has relative frequency 0.2, class B 0.35. What '
                                                    'is the difference between the two relative '
                                                    'frequencies?'},
                                   'fr': {'prompt': 'La classe A a une fréquence de 0.2, la classe B de '
                                                    '0.35. Quelle est la différence entre les deux '
                                                    'fréquences\xa0?'},
                                   'it': {'prompt': 'La classe A ha frequenza relativa 0.2, la classe B '
                                                    '0.35. Qual è la differenza tra le due frequenze '
                                                    'relative?'}}},
 'kb-p-h001-q3': {'prompt': 'Zwei Züge $A$ und $B$ fahren auf einer geraden Strecke aufeinander zu. Zug $A$ '
                            'fährt mit 30 m/s, Zug $B$ mit 20 m/s (beide gegenüber dem Boden). Wie gross ist '
                            'die Geschwindigkeit von Zug $B$ in m/s, wenn Zug $A$ das Bezugssystem ist? (nur '
                            'den Zahlenwert)',
                  'correct_answer': '50',
                  'accepted_answers': ['50 m/s', '-50', '-50 m/s'],
                  'explanation': 'Fahren die Züge aufeinander zu, ist die Geschwindigkeit von $B$ gegenüber '
                                 '$A$ gleich der Summe der beiden Geschwindigkeiten: $30 + 20 = 50$ m/s. Wer '
                                 '$30 - 20 = 10$ m/s rechnet, behandelt die Bewegung fälschlich als '
                                 'gleichgerichtet.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two trains $A$ and $B$ move towards each other on a '
                                                    'straight track. Train $A$ travels at 30 m/s, train $B$ '
                                                    'at 20 m/s (both relative to the ground). Taking train '
                                                    '$A$ as the frame of reference, what is the speed of '
                                                    'train $B$ in m/s? (number only)'},
                                   'fr': {'prompt': "Deux trains $A$ et $B$ roulent l'un vers l'autre sur "
                                                    'une voie rectiligne. Le train $A$ roule à 30 m/s, le '
                                                    'train $B$ à 20 m/s (tous deux par rapport au sol). Dans '
                                                    'le référentiel du train $A$, quelle est la vitesse du '
                                                    'train $B$ en m/s\xa0? (valeur numérique seulement)'},
                                   'it': {'prompt': "Due treni $A$ e $B$ viaggiano l'uno verso l'altro su un "
                                                    'binario rettilineo. Il treno $A$ viaggia a 30 m/s, il '
                                                    'treno $B$ a 20 m/s (entrambi rispetto al suolo). '
                                                    'Prendendo il treno $A$ come sistema di riferimento, '
                                                    'qual è la velocità del treno $B$ in m/s? (solo il '
                                                    'valore numerico)'}}},
 'kb-p-h043-q3': {'prompt': 'Die Satelliten $A$ und $B$ bewegen sich gleichförmig auf Kreisbahnen um '
                            'denselben Planeten. Der Bahnradius von $B$ ist 4-mal so gross wie der von $A$, '
                            'die Umlaufzeit von $A$ beträgt 3 h. Wie gross ist die Umlaufzeit von $B$ in h? '
                            '(Nur den Zahlenwert angeben.)',
                  'correct_answer': '24',
                  'accepted_answers': ['24 h'],
                  'explanation': 'Aus $T = 2\\pi \\sqrt{\\frac{r^{3}}{GM}}$ folgt, dass $T$ proportional zu '
                                 '$r^{\\frac{3}{2}}$ ist: $T_{B} = 3 \\times 4^{\\frac{3}{2}} = 3 \\times 8 '
                                 '= 24$ h. Wer $T$ proportional zu $r$ annimmt, erhält 12 h.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Satellites $A$ and $B$ move uniformly on circular '
                                                    'orbits around the same planet. The orbital radius of '
                                                    '$B$ is 4 times that of $A$, and the period of $A$ is 3 '
                                                    'h. What is the period of $B$, in h? (Enter the number '
                                                    'only.)'},
                                   'fr': {'prompt': 'Les satellites $A$ et $B$ décrivent des mouvements '
                                                    'circulaires uniformes autour de la même planète. Le '
                                                    "rayon de l'orbite de $B$ vaut 4 fois celui de $A$, et "
                                                    'la période de $A$ est de 3 h. Quelle est la période de '
                                                    '$B$, en h\xa0? (Indique seulement la valeur '
                                                    'numérique.)'},
                                   'it': {'prompt': 'I satelliti $A$ e $B$ si muovono di moto circolare '
                                                    'uniforme attorno allo stesso pianeta. Il raggio '
                                                    "dell'orbita di $B$ è 4 volte quello di $A$ e il periodo "
                                                    'di $A$ è 3 h. Quanto vale il periodo di $B$, in h? '
                                                    '(Indica solo il valore numerico.)'}}},
 'kb-p-h054-q1': {'prompt': 'Zwei ruhende Punktladungen im Vakuum tragen je $2\\times 10^{-6}$ C und sind '
                            '0.2 m voneinander entfernt. Wie gross ist die Coulombkraft zwischen ihnen in N? '
                            '($k = 9\\times 10^{9}$ N·m²/C²; nur Zahl)',
                  'correct_answer': '0.9',
                  'accepted_answers': ['0.9 N'],
                  'explanation': '$F = \\frac{kq_{1}q_{2}}{r^{2}} = 9\\times 10^{9} \\times 2\\times 10^{-6} '
                                 '\\times 2\\times 10^{-6} : 0.2^{2} = 0.036 : 0.04 = 0.9$ N.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two point charges at rest in a vacuum each carry '
                                                    '$2\\times 10^{-6}$ C and are 0.2 m apart. What is the '
                                                    'size of the Coulomb force between them, in N? ($k = '
                                                    '9\\times 10^{9}$ N·m²/C²; number only)'},
                                   'fr': {'prompt': 'Deux charges ponctuelles immobiles dans le vide portent '
                                                    'chacune $2\\times 10^{-6}$ C et sont distantes de 0.2 '
                                                    "m. Quelle est l'intensité de la force de Coulomb entre "
                                                    'elles, en N\xa0? ($k = 9\\times 10^{9}$ N·m²/C²\xa0; '
                                                    'nombre seulement)'},
                                   'it': {'prompt': 'Due cariche puntiformi ferme nel vuoto hanno ciascuna '
                                                    '$2\\times 10^{-6}$ C e distano 0.2 m. Quanto vale la '
                                                    'forza di Coulomb tra loro, in N? ($k = 9\\times 10^{9}$ '
                                                    'N·m²/C²; solo il numero)'}}},
 'kb-p-h062-q1': {'prompt': 'Wie gross ist in einem homogenen Feld die Spannung zwischen zwei Punkten, die '
                            'in Feldrichtung 4 cm voneinander entfernt sind, in V? Die Feldstärke ist $E = '
                            '500$ V/m. (nur Zahl)',
                  'correct_answer': '20',
                  'accepted_answers': ['20 V'],
                  'explanation': '$U = Ed = 500 \\times 0.04 = 20$ V. Achtung: cm in m umrechnen; wer direkt '
                                 '4 einsetzt, erhält 2000.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'In a uniform field, what is the potential difference '
                                                    'between two points 4 cm apart along the field, in V? '
                                                    'The field strength is $E = 500$ V/m. (number only)'},
                                   'fr': {'prompt': 'Dans un champ uniforme, quelle est la différence de '
                                                    'potentiel entre deux points distants de 4 cm dans le '
                                                    "sens du champ, en V\xa0? L'intensité du champ vaut $E = "
                                                    '500$ V/m. (nombre seulement)'},
                                   'it': {'prompt': 'In un campo uniforme, quanto vale la differenza di '
                                                    'potenziale tra due punti distanti 4 cm lungo il campo, '
                                                    "in V? L'intensità del campo è $E = 500$ V/m. (solo il "
                                                    'numero)'}}},
 'kb-p-h047-q3': {'prompt': 'Ein Tisch ist 0.8 m hoch. Eine Kugel der Masse 1 kg befindet sich 0.5 m '
                            'senkrecht über der Tischplatte. Mit dem Boden als Bezugsebene: Wie gross ist '
                            'die potentielle Energie der Kugel in J? ($g = 10$ m/s²; nur den Zahlenwert '
                            'angeben.)',
                  'correct_answer': '13',
                  'accepted_answers': ['13 J'],
                  'explanation': 'Die Kugel ist $h = 0.8 + 0.5 = 1.3$ m über dem Boden, $E_{p} = mgh = 1 '
                                 '\\times 10 \\times 1.3 = 13$ J. Mit der Tischplatte als Bezugsebene wären '
                                 'es 5 J; der Wert hängt also von der Bezugsebene ab.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A table top is 0.8 m above the floor. A ball of mass 1 '
                                                    'kg is held 0.5 m directly above the table top. Taking '
                                                    "the floor as the reference level, what is the ball's "
                                                    'gravitational potential energy, in J? ($g = 10$ m/s²; '
                                                    'enter the number only.)'},
                                   'fr': {'prompt': "Le plateau d'une table est à 0.8 m du sol. Une bille de "
                                                    'masse 1 kg se trouve 0.5 m à la verticale au-dessus du '
                                                    'plateau. En prenant le sol comme plan de référence, '
                                                    "quelle est l'énergie potentielle de pesanteur de la "
                                                    'bille, en J\xa0? ($g = 10$ m/s²\xa0; indique seulement '
                                                    'la valeur numérique.)'},
                                   'it': {'prompt': 'Il piano di un tavolo è a 0.8 m dal pavimento. Una '
                                                    'pallina di massa 1 kg si trova 0.5 m in verticale sopra '
                                                    'il piano del tavolo. Prendendo il pavimento come '
                                                    "livello zero, quanto vale l'energia potenziale "
                                                    'gravitazionale della pallina, in J? ($g = 10$ m/s²; '
                                                    'indica solo il valore numerico.)'}}},
 'kb-p-h058-q2': {'prompt': 'Eine Ladung hat im Punkt $A$ des Feldes die potentielle Energie 0.8 mJ. Beim '
                            'Verschieben von $A$ nach $B$ wird gegen die elektrische Kraft eine Arbeit von '
                            '0.3 mJ verrichtet. Wie gross ist ihre potentielle Energie in $B$ in mJ? (nur '
                            'Zahl)',
                  'correct_answer': '1.1',
                  'accepted_answers': ['1.1 mJ'],
                  'explanation': 'Arbeit gegen die elektrische Kraft heisst: Die elektrische Kraft '
                                 'verrichtet negative Arbeit, $W_{\\text{AB}} = -0.3$ mJ. Aus '
                                 '$W_{\\text{AB}} = E_{\\text{pA}} - E_{\\text{pB}}$ folgt $E_{\\text{pB}} = '
                                 'E_{\\text{pA}} - W_{\\text{AB}} = 0.8 + 0.3 = 1.1$ mJ. Wer die Arbeit '
                                 'gegen die Kraft als Abnahme der potentiellen Energie deutet, erhält 0.5.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A charge has a potential energy of 0.8 mJ at point $A$ '
                                                    'in a field. Moving it from $A$ to $B$, 0.3 mJ of work '
                                                    'is done against the electric force. What is its '
                                                    'potential energy at $B$, in mJ? (number only)'},
                                   'fr': {'prompt': 'Une charge a une énergie potentielle de 0.8 mJ au point '
                                                    "$A$ d'un champ. En la déplaçant de $A$ à $B$, on "
                                                    'fournit un travail de 0.3 mJ contre la force '
                                                    'électrique. Quelle est son énergie potentielle en $B$, '
                                                    'en mJ\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Una carica ha energia potenziale 0.8 mJ nel punto $A$ '
                                                    'di un campo. Spostandola da $A$ a $B$ si compie un '
                                                    'lavoro di 0.3 mJ contro la forza elettrica. Quanto vale '
                                                    'la sua energia potenziale in $B$, in mJ? (solo il '
                                                    'numero)'}}},
 'kb-m-253-q3': {'prompt': '$AB$ ist eine Sehne des Kreises um $O$, die Punkte $C$ und $D$ liegen auf dem '
                           'grossen Bogen $AB$, $\\angle ACB=32^{\\circ}$. Berechne $\\angle ADB$ und '
                           '$\\angle AOB$ (in dieser Reihenfolge, durch Semikolon getrennt).',
                 'correct_answer': '32; 64',
                 'accepted_answers': ['32;64',
                                      '32 ; 64',
                                      '32 ;64',
                                      '32, 64',
                                      '32°, 64°',
                                      '32°,64°',
                                      '32° 64°',
                                      '32 64',
                                      '32°; 64°',
                                      '32°;64°',
                                      '32° ; 64°'],
                 'explanation': 'Umfangswinkel über demselben Bogen sind gleich gross: $\\angle ADB=\\angle '
                                'ACB=32^{\\circ}$; der Zentriwinkel ist doppelt so gross: $\\angle '
                                'AOB=64^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$AB$ is a chord of circle $O$, points $C$ and $D$ lie on '
                                                   'the major arc $AB$, and $\\angle ACB=32^{\\circ}$. Find '
                                                   '$\\angle ADB$ and $\\angle AOB$ (in this order, '
                                                   'separated by a semicolon).'},
                                  'fr': {'prompt': '$AB$ est une corde du cercle de centre $O$, les points '
                                                   '$C$ et $D$ sont sur le grand arc $AB$ et $\\angle '
                                                   'ACB=32^{\\circ}$. Calcule $\\angle ADB$ et $\\angle AOB$ '
                                                   '(dans cet ordre, séparés par un point-virgule).'},
                                  'it': {'prompt': '$AB$ è una corda della circonferenza di centro $O$, i '
                                                   "punti $C$ e $D$ stanno sull'arco maggiore $AB$ e "
                                                   '$\\angle ACB=32^{\\circ}$. Calcola $\\angle ADB$ e '
                                                   "$\\angle AOB$ (in quest'ordine, separati da un punto e "
                                                   'virgola).'}}},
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
                                                   'virgola, solo numeri)'}}}}

RIGHT = [
    ("kb-m-046-q3", "42x=504; x=12", "de en fr it"),
    ("kb-m-046-q3", "24x=18(28-x); x=12", "de en fr it"),
    ("kb-m-046-q3", "x=12", "de en fr it"),
    ("kb-m-046-q3", "2·12x=18(28-x); x=12", "de en fr it"),
    ("kb-m-046-q3", "42x=504 => x=12", "de en fr it"),
    ("kb-m-046-q3", "42x=504; 12", "de en fr it"),
    ("kb-m-046-q3", "24x=504-18x; 42x=504; x=12", "de en fr it"),
    ("kb-m-062-q5", "2x=220; x=110", "de en fr it"),
    ("kb-m-062-q5", "x-(180-x)=40; 2x=220; x=110", "de en fr it"),
    ("kb-m-062-q5", "2x=220; x=110°", "de en fr it"),
    ("kb-m-017-q5", "-3x=45; x=-15", "de en fr it"),
    ("kb-m-065-q5", "5h=12; h=2.4", "de en fr it"),
    ("kb-m-065-q5", "h=2.4", "de en fr it"),
    ("kb-m-312-q3", "0.9x=1800; x=2000", "de en fr it"),
    ("kb-m-270-q2", "2x=18; x=9", "de en fr it"),
    ("kb-m-059-q5", "180-x=3(90-x); x=45", "de en fr it"),
    ("kb-m-059-q5", "2x=90; x=45", "de en fr it"),
    ("kb-m-209-q3", "0.1x=30; x=300", "de en fr it"),
    ("kb-m-209-q3", "20+0.1x=50; x=300", "de en fr it"),
    ("kb-m-228-q2", "(x+3)²=49; x=4", "de en fr it"),
    ("kb-m-228-q2", "x+3=7; x=4", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "20", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "20 Tage", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "nach 20 Tagen", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "Nach 20 Tagen", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "after 20 days", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "après 20 jours", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "au bout de 20 jours", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "dopo 20 giorni", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "nach 20", "de en fr it"),
    ("kb-m-047-q1", "nach 2 Stunden", "de en fr it"),
    ("kb-m-047-q1", "after 2 hours", "de en fr it"),
    ("kb-m-047-q1", "après 2 heures", "de en fr it"),
    ("kb-m-047-q1", "dopo 2 ore", "de en fr it"),
    ("kb-m-047-q1", "nach 2 h", "de en fr it"),
    ("kb-m-h276-q4", "nach 2 Stunden", "de en fr it"),
    ("kb-m-h276-q4", "nach 2 h", "de en fr it"),
    ("kb-m-h276-q4", "after 2 hours", "de en fr it"),
    ("kb-m-h281-q5", "nach 8 Sekunden", "de en fr it"),
    ("kb-m-h281-q5", "nach 8 s", "de en fr it"),
    ("kb-m-h277-q11", "nach 3 Sekunden", "de en fr it"),
    ("kb-m-h277-q11", "après 3 s", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "mit 15 km/h", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "15 km/h", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "at 15 km/h", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "à 15 km/h", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "a 15 km/h", "de en fr it"),
    ("kb-p-h093-q2", "mit 3 m/s", "de en fr it"),
    ("kb-p-h093-q2", "with 3 m/s", "de en fr it"),
    ("kb-p-h093-q2", "à 3 m/s", "de en fr it"),
    ("kb-m-007-q2", "7", "de en fr it"),
    ("kb-m-007-q2", "7 Einheiten entfernt", "de en fr it"),
    ("kb-m-007-q2", "7 Einheiten vom Nullpunkt", "de en fr it"),
    ("kb-m-007-q2", "7 Einheiten vom Nullpunkt entfernt", "de en fr it"),
    ("kb-m-007-q2", "7 units away", "de en fr it"),
    ("kb-m-007-q2", "7 units from the origin", "de en fr it"),
    ("kb-m-007-q2", "7 units away from the origin", "de en fr it"),
    ("kb-m-007-q2", "à 7 unités de l'origine", "de en fr it"),
    ("kb-m-007-q2", "7 unités de l'origine", "de en fr it"),
    ("kb-m-007-q2", "7 unità dall'origine", "de en fr it"),
    ("kb-m-001-q3", "3", "de en fr it"),
    ("kb-m-001-q3", "3 negative", "de en fr it"),
    ("kb-m-001-q3", "3 negativ", "de en fr it"),
    ("kb-m-001-q3", "3 négatifs", "de en fr it"),
    ("kb-m-001-q3", "3 negativi", "de en fr it"),
    ("kb-m-001-q3", "3 nombres strictement négatifs", "de en fr it"),
    ("kb-m-001-q3", "3 strictement négatifs", "de en fr it"),
    ("kb-m-001-q3", "3 negative Zahlen", "de en fr it"),
    ("kb-m-131-q5", "5 achsensymmetrisch", "de en fr it"),
    ("kb-m-131-q5", "5 achsensymmetrische", "de en fr it"),
    ("kb-m-078-q2", "4 rational", "de en fr it"),
    ("kb-m-077-q3", "3 irrational", "de en fr it"),
    ("zap-stoa-zap1-2023-4-v1", "3 richtig", "de en fr it"),
    ("zap-stoa-zap1-2023-4-v1", "3 richtige", "de en fr it"),
    ("kb-m-159-q4", "24", "de en fr it"),
    ("kb-m-159-q4", "P=24", "de en fr it"),
    ("kb-m-159-q4", "P(3)=24", "de en fr it"),
    ("kb-m-159-q4", "P(3)=3·2·4=24", "de en fr it"),
    ("kb-m-080-q5", "2.46", "de en fr it"),
    ("kb-m-080-q5", "2.464≈2.46", "de en fr it"),
    ("kb-m-080-q5", "2·1.732-1=2.464≈2.46", "de en fr it"),
    ("kb-m-080-q5", "2·1.732-1≈2.46", "de en fr it"),
    ("kb-m-080-q5", "2√3-1≈2.46", "de en fr it"),
    ("kb-m-023-q2", "3.14", "de en fr it"),
    ("kb-m-023-q2", "3.14159≈3.14", "de en fr it"),
    ("kb-m-h248-q2", "1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A∩B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(B∩A)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A und B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A and B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A et B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A e B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(AB)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A∩B)=1/2·1/4=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A)·P(B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A)·P(B)=1/2·1/4=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A ∩ B) = 1/8", "de en fr it"),
    ("kb-m-h245-q1", "1/6", "de en fr it"),
    ("kb-m-h245-q1", "P(A∩B)=1/6", "de en fr it"),
    ("kb-m-h245-q1", "P(A und B)=1/6", "de en fr it"),
    ("kb-m-h245-q1", "P(A)·P(B|A)=1/6", "de en fr it"),
    ("kb-m-h245-q1", "P(A∩B)=1/2·1/3=1/6", "de en fr it"),
    ("kb-m-h268-q2", "0.3", "de en fr it"),
    ("kb-m-h268-q2", "P(A|B)=0.3", "de en fr it"),
    ("kb-m-h138-q2", "2/3", "de en fr it"),
    ("kb-m-h138-q2", "P(A∪B)=2/3", "de en fr it"),
    ("kb-m-h069-q3", "45", "de en fr it"),
    ("kb-m-h069-q3", "45°", "de en fr it"),
    ("kb-m-h069-q3", "Winkel=45°", "de en fr it"),
    ("kb-m-h069-q3", "angolo=45°", "de en fr it"),
    ("kb-m-h069-q3", "angle=45°", "de en fr it"),
    ("kb-m-h069-q3", "Winkel=45", "de en fr it"),
    ("kb-m-116-q4", "Winkel=55°", "de en fr it"),
    ("kb-m-116-q4", "angle=55°", "de en fr it"),
    ("kb-m-116-q4", "angolo=55°", "de en fr it"),
    ("kb-m-p100-q4", "Winkel=40°", "de en fr it"),
    ("kb-m-p100-q4", "angolo=40°", "de en fr it"),
    ("kb-m-h162-q3", "Winkel=45°", "de en fr it"),
    ("kb-m-h235-q2", "210", "de en fr it"),
    ("kb-m-h235-q2", "A(7,3)=210", "de en fr it"),
    ("kb-m-h235-q2", "A(7,3)=7·6·5=210", "de en fr it"),
    ("kb-m-h235-q2", "A(7;3)=210", "de en fr it"),
    ("kb-m-h235-q2", "V(7,3)=210", "de en fr it"),
    ("kb-m-h235-q2", "D(7,3)=210", "de en fr it"),
    ("kb-m-h235-q2", "7P3=210", "de en fr it"),
    ("kb-m-h235-q2", "7P3=7·6·5=210", "de en fr it"),
    ("kb-m-h235-q3", "24", "de en fr it"),
    ("kb-m-h235-q3", "A(4,3)=24", "de en fr it"),
    ("kb-m-h235-q3", "A(4,3)=4·3·2=24", "de en fr it"),
    ("kb-m-h235-q3", "4·3·2=24", "de en fr it"),
    ("kb-m-h234-q1", "A(6,2)=30", "de en fr it"),
    ("kb-m-h234-q1", "A(6,2)=6·5=30", "de en fr it"),
    ("kb-m-h234-q1", "V(6,2)=30", "de en fr it"),
    ("kb-m-h029-q3", "5", "de en fr it"),
    ("kb-m-h029-q3", "f(-1)+f(2)=5", "de en fr it"),
    ("kb-m-h029-q3", "f(2)+f(-1)=5", "de en fr it"),
    ("kb-m-h029-q3", "f(-1)+f(2)=1+4=5", "de en fr it"),
    ("kb-m-h128-q2", "0.15", "de en fr it"),
    ("kb-m-h128-q2", "d=0.15", "de en fr it"),
    ("kb-m-h128-q2", "B-A=0.15", "de en fr it"),
    ("kb-m-h128-q2", "0.35-0.2=0.15", "de en fr it"),
    ("kb-m-h128-q2", "B-A=0.35-0.2=0.15", "de en fr it"),
    ("kb-p-h001-q3", "50", "de en fr it"),
    ("kb-p-h001-q3", "v=50", "de en fr it"),
    ("kb-p-h001-q3", "v_B=50", "de en fr it"),
    ("kb-p-h001-q3", "v_rel=50", "de en fr it"),
    ("kb-p-h001-q3", "v_B=50 m/s", "de en fr it"),
    ("kb-p-h043-q3", "24", "de en fr it"),
    ("kb-p-h043-q3", "T_B=24", "de en fr it"),
    ("kb-p-h043-q3", "T=24", "de en fr it"),
    ("kb-p-h054-q1", "0.9", "de en fr it"),
    ("kb-p-h054-q1", "F=0.9 N", "de en fr it"),
    ("kb-p-h054-q1", "F_C=0.9 N", "de en fr it"),
    ("kb-p-h054-q1", "F_el=0.9 N", "de en fr it"),
    ("kb-p-h054-q1", "F_e=0.9 N", "de en fr it"),
    ("kb-p-h062-q1", "20", "de en fr it"),
    ("kb-p-h062-q1", "U=20 V", "de en fr it"),
    ("kb-p-h062-q1", "V=20 V", "de en fr it"),
    ("kb-p-h062-q1", "ΔU=20 V", "de en fr it"),
    ("kb-p-h062-q1", "ΔV=20 V", "de en fr it"),
    ("kb-p-h047-q3", "13", "de en fr it"),
    ("kb-p-h047-q3", "13 J", "de en fr it"),
    ("kb-p-h047-q3", "GPE=13 J", "de en fr it"),
    ("kb-p-h047-q3", "PE=13 J", "de en fr it"),
    ("kb-p-h047-q3", "E_pot=13 J", "de en fr it"),
    ("kb-p-h058-q2", "1.1", "de en fr it"),
    ("kb-m-253-q3", "32; 64", "de en fr it"),
    ("kb-m-253-q3", "32; 64°", "de en fr it"),
    ("kb-m-253-q3", "32°; 64", "de en fr it"),
    ("kb-m-253-q3", "32°; 64°", "de en fr it"),
    ("kb-m-253-q3", "32, 64°", "de en fr it"),
    ("kb-m-295-q1", "90°; 120", "de en fr it"),
    ("kb-m-295-q1", "90°, 120", "de en fr it"),
]

WRONG = [
    ("kb-m-180-q1", "A(5,2)=20", "de en fr it"),
    ("kb-m-180-q1", "D(5,2)=20", "de en fr it"),
    ("kb-m-046-q3", "42x=500; x=12", "de en fr it"),
    ("kb-m-046-q3", "42x=504; x=13", "de en fr it"),
    ("kb-m-046-q3", "42x=504", "de en fr it"),
    ("kb-m-046-q3", "42x=504; y=12", "de en fr it"),
    ("kb-m-046-q3", "x=x; x=12", "de en fr it"),
    ("kb-m-046-q3", "24x=18(27-x); x=12", "de en fr it"),
    ("kb-m-046-q3", "x=13; x=12", "de en fr it"),
    ("kb-m-062-q5", "2x=210; x=110", "de en fr it"),
    ("kb-m-062-q5", "2x=220; x=100", "de en fr it"),
    ("kb-m-017-q5", "-3x=45; x=15", "de en fr it"),
    ("kb-m-017-q5", "3x=45; x=-15", "de en fr it"),
    ("kb-m-065-q5", "5h=12; h=2.5", "de en fr it"),
    ("kb-m-065-q5", "5h=10; h=2.4", "de en fr it"),
    ("kb-m-312-q3", "0.8x=1800; x=2000", "de en fr it"),
    ("kb-m-270-q2", "2x=16; x=9", "de en fr it"),
    ("kb-m-059-q5", "180-x=2(90-x); x=45", "de en fr it"),
    ("kb-m-209-q3", "0.1x=20; x=300", "de en fr it"),
    ("kb-m-228-q2", "x+3=8; x=4", "de en fr it"),
    ("kb-m-228-q2", "(x+3)²=49; x=-10", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "nach 21 Tagen", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "nach 20 Stunden", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "vor 20 Tagen", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "after 19 days", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "nach", "de en fr it"),
    ("zap-stoa-zap1-2019-3-v1", "mit 20 Tagen", "de en fr it"),
    ("kb-m-047-q1", "nach 3 Stunden", "de en fr it"),
    ("kb-m-047-q1", "nach 2 Minuten", "de en fr it"),
    ("kb-m-h276-q4", "nach 4 h", "de en fr it"),
    ("kb-m-h281-q5", "nach 4 s", "de en fr it"),
    ("kb-m-h277-q11", "nach 1 s", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "mit 16 km/h", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "mit 15 m/s", "de en fr it"),
    ("zap-stoa-zap1-2008-8a-v1", "nach 15 km/h", "de en fr it"),
    ("kb-p-h093-q2", "mit 4 m/s", "de en fr it"),
    ("kb-p-h093-q2", "mit 3 km/h", "de en fr it"),
    ("kb-m-007-q2", "7 Einheiten vom Punkt -7 entfernt", "de en fr it"),
    ("kb-m-007-q2", "7 Einheiten von -7 entfernt", "de en fr it"),
    ("kb-m-007-q2", "8 Einheiten entfernt", "de en fr it"),
    ("kb-m-007-q2", "7 cm entfernt", "de en fr it"),
    ("kb-m-007-q2", "7 units from -7", "de en fr it"),
    ("kb-m-007-q2", "-7 Einheiten entfernt", "de en fr it"),
    ("kb-m-001-q3", "3 positive", "de en fr it"),
    ("kb-m-001-q3", "3 positiv", "de en fr it"),
    ("kb-m-001-q3", "4 negative", "de en fr it"),
    ("kb-m-001-q3", "3 positifs", "de en fr it"),
    ("kb-m-001-q3", "3 negative Äpfel", "de en fr it"),
    ("kb-m-001-q3", "3 nicht negativ", "de en fr it"),
    ("kb-m-001-q3", "3 not negative", "de en fr it"),
    ("kb-m-131-q5", "5 punktsymmetrisch", "de en fr it"),
    ("kb-m-078-q2", "4 irrational", "de en fr it"),
    ("kb-m-077-q3", "3 rational", "de en fr it"),
    ("zap-stoa-zap1-2023-4-v1", "3 falsch", "de en fr it"),
    ("zap-stoa-zap1-2023-4-v1", "2 richtig", "de en fr it"),
    ("kb-m-159-q4", "P(4)=24", "de en fr it"),
    ("kb-m-159-q4", "P(3)=25", "de en fr it"),
    ("kb-m-159-q4", "P(3)=3·2·5=24", "de en fr it"),
    ("kb-m-159-q4", "Q(3)=24", "de en fr it"),
    ("kb-m-159-q4", "P(x)=24", "de en fr it"),
    ("kb-m-080-q5", "2.464≈2.47", "de en fr it"),
    ("kb-m-080-q5", "2.464", "de en fr it"),
    ("kb-m-080-q5", "2.464=2.46", "de en fr it"),
    ("kb-m-080-q5", "2.47", "de en fr it"),
    ("kb-m-080-q5", "2.46≈2.464", "de en fr it"),
    ("kb-m-080-q5", "2.474≈2.46", "de en fr it"),
    ("kb-m-023-q2", "3.14159", "de en fr it"),
    ("kb-m-023-q2", "3.14159≈3.15", "de en fr it"),
    ("kb-m-023-q2", "3.15", "de en fr it"),
    ("kb-m-h248-q2", "P(A∪B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A oder B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A∩B)=1/4", "de en fr it"),
    ("kb-m-h248-q2", "P(A)+P(B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A|B)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A∩C)=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A∩B)=1/2·1/3=1/8", "de en fr it"),
    ("kb-m-h248-q2", "P(A)·P(A)=1/8", "de en fr it"),
    ("kb-m-h245-q1", "P(A∪B)=1/6", "de en fr it"),
    ("kb-m-h245-q1", "P(A)·P(B)=1/6", "de en fr it"),
    ("kb-m-h245-q1", "P(B|A)=1/6", "de en fr it"),
    ("kb-m-h245-q1", "P(A)=1/6", "de en fr it"),
    ("kb-m-h268-q2", "P(A∩B)=0.3", "de en fr it"),
    ("kb-m-h268-q2", "P(A und B)=0.3", "de en fr it"),
    ("kb-m-h268-q2", "P(A)·P(B)=0.3", "de en fr it"),
    ("kb-m-h138-q2", "P(A∩B)=2/3", "de en fr it"),
    ("kb-m-h138-q2", "P(A und B)=2/3", "de en fr it"),
    ("kb-m-h069-q3", "Winkel=60°", "de en fr it"),
    ("kb-m-h069-q3", "Winkel=45 cm", "de en fr it"),
    ("kb-m-116-q4", "Winkel=35°", "de en fr it"),
    ("kb-m-p100-q4", "Winkel=80°", "de en fr it"),
    ("kb-m-h162-q3", "Winkel=135°", "de en fr it"),
    ("kb-m-h235-q2", "A(7,2)=210", "de en fr it"),
    ("kb-m-h235-q2", "A(7,3)=200", "de en fr it"),
    ("kb-m-h235-q2", "A(7,3)=7·6·4=210", "de en fr it"),
    ("kb-m-h235-q2", "C(7,3)=210", "de en fr it"),
    ("kb-m-h235-q2", "A=(7,3)=210", "de en fr it"),
    ("kb-m-h235-q2", "A(7,3)", "de en fr it"),
    ("kb-m-h235-q3", "A(4,2)=24", "de en fr it"),
    ("kb-m-h235-q3", "C(4,3)=24", "de en fr it"),
    ("kb-m-h234-q1", "A(6,3)=30", "de en fr it"),
    ("kb-m-h234-q1", "A(5,2)=30", "de en fr it"),
    ("kb-m-h029-q3", "f(-1)+f(3)=5", "de en fr it"),
    ("kb-m-h029-q3", "f(1)+f(2)=5", "de en fr it"),
    ("kb-m-h029-q3", "f(2)=5", "de en fr it"),
    ("kb-m-h029-q3", "f(-1)+f(2)=6", "de en fr it"),
    ("kb-m-h029-q3", "f(-1)+f(2)=1+5=5", "de en fr it"),
    ("kb-m-h029-q3", "g(-1)+g(2)=5", "de en fr it"),
    ("kb-m-h128-q2", "A=0.15", "de en fr it"),
    ("kb-m-h128-q2", "B=0.15", "de en fr it"),
    ("kb-m-h128-q2", "A-B=0.15", "de en fr it"),
    ("kb-m-h128-q2", "B+A=0.15", "de en fr it"),
    ("kb-m-h128-q2", "B-A=0.25", "de en fr it"),
    ("kb-m-h128-q2", "A=0.2", "de en fr it"),
    ("kb-m-h128-q2", "B-A=0.35-0.1=0.15", "de en fr it"),
    ("kb-p-h001-q3", "v_A=50", "de en fr it"),
    ("kb-p-h001-q3", "v_A=50 m/s", "de en fr it"),
    ("kb-p-h001-q3", "v_B=20", "de en fr it"),
    ("kb-p-h001-q3", "a_B=50", "de en fr it"),
    ("kb-p-h043-q3", "T_A=24", "de en fr it"),
    ("kb-p-h054-q1", "F_G=0.9 N", "de en fr it"),
    ("kb-p-h054-q1", "F_N=0.9 N", "de en fr it"),
    ("kb-p-h054-q1", "E=0.9", "de en fr it"),
    ("kb-p-h054-q1", "F_C=0.8 N", "de en fr it"),
    ("kb-p-h054-q1", "C=0.9", "de en fr it"),
    ("kb-p-h062-q1", "ΔE=20 V", "de en fr it"),
    ("kb-p-h062-q1", "E=20", "de en fr it"),
    ("kb-p-h062-q1", "ΔU=20 J", "de en fr it"),
    ("kb-p-h062-q1", "U_0=2000 V", "de en fr it"),
    ("kb-p-h062-q1", "ΔU=2000 V", "de en fr it"),
    ("kb-p-h047-q3", "KE=13 J", "de en fr it"),
    ("kb-p-h047-q3", "E_kin=13 J", "de en fr it"),
    ("kb-p-h047-q3", "GPE=5 J", "de en fr it"),
    ("kb-p-h047-q3", "EPE=13 J", "de en fr it"),
    ("kb-p-h058-q2", "GPE=1.1", "de en fr it"),
    ("kb-m-253-q3", "64; 32°", "de en fr it"),
    ("kb-m-253-q3", "32; 65°", "de en fr it"),
    ("kb-m-253-q3", "32; 64 cm", "de en fr it"),
    ("kb-m-295-q1", "90; 120°", "de en fr it"),
    ("kb-m-295-q1", "120; 90°", "de en fr it"),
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
    ["2x=220; " * 60 + "x=111", "P(A∩" + "B" * 400 + ")=1/8", "f(-1)" + "+f(2)" * 90 + "=6", "3 " + "negativ " * 80,
     "nach " * 100 + "21 Tagen", "A(7,3)=" + "7·" * 200 + "5=211"],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

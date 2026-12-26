"""`3 negative` names what is counted; `120 Minuten` for `Wie viele Sekunden sind 2 Minuten?` does not
(stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-p061-q2': {'prompt': 'Wie viele Sekunden sind 2 Minuten?',
                  'correct_answer': '120',
                  'accepted_answers': ['120 s', '120 Sekunden', '120 sek', '120 sec'],
                  'explanation': '$1\\,\\text{min} = 60$ s, $2\\,\\text{min} = 120$ s.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many seconds are in 2 minutes?'},
                                   'fr': {'prompt': 'Combien de secondes y a-t-il dans 2 minutes\xa0?'},
                                   'it': {'prompt': 'Quanti secondi ci sono in 2 minuti?'}}},
 'kb-m-p061-q3': {'prompt': 'Wie viele Minuten sind 180 Sekunden?',
                  'correct_answer': '3',
                  'accepted_answers': ['3 min', '3 Minuten'],
                  'explanation': '$60\\,\\text{s} = 1$ min. $180 : 60 = 3$, also sind 180 Sekunden 3 '
                                 'Minuten.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many minutes are 180 seconds?'},
                                   'fr': {'prompt': 'Combien de minutes font 180 secondes\xa0?'},
                                   'it': {'prompt': 'Quanti minuti sono 180 secondi?'}}},
 'kb-m-p062-q2': {'prompt': 'Wie viele Minuten sind 2 Stunden?',
                  'correct_answer': '120',
                  'accepted_answers': ['120 min', '120 Minuten'],
                  'explanation': '1 Stunde hat 60 Minuten, also sind 2 Stunden $2 \\times 60 = 120$ Minuten.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many minutes are in 2 hours?'},
                                   'fr': {'prompt': 'Combien de minutes y a-t-il dans 2 heures\xa0?'},
                                   'it': {'prompt': 'Quanti minuti ci sono in 2 ore?'}}},
 'kb-m-p041-q2': {'prompt': 'Wie viele Zentimeter sind 2 Meter?',
                  'correct_answer': '200',
                  'accepted_answers': ['200 cm', '200 Zentimeter'],
                  'explanation': '$2 \\times 100 = 200$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many centimetres is 2 metres?'},
                                   'fr': {'prompt': 'Combien de centimètres font 2 mètres\xa0?'},
                                   'it': {'prompt': 'Quanti centimetri sono 2 metri?'}}},
 'kb-m-p036-q2': {'prompt': 'Wie viele Zehnrappenstücke sind 3 Franken?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 Stück', '30 Zehnrappenstücke', '30 Stk.'],
                  'explanation': '1 Franken sind 10 Zehnrappenstücke, 3 Franken sind 30 Zehnrappenstücke.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many 10-centime coins make 3 francs?'},
                                   'fr': {'prompt': 'Combien de pièces de 10 centimes font 3 francs\xa0?'},
                                   'it': {'prompt': 'Quante monete da 10 centesimi fanno 3 franchi?'}}},
 'kb-m-p036-q3': {'prompt': 'Wie viele Rappen sind 5 Zehnrappenstücke?',
                  'correct_answer': '50',
                  'accepted_answers': ['50 Rp.', '50 Rappen', '50 ct'],
                  'explanation': 'Ein Zehnrappenstück ist 10 Rp. wert, 5 Stück sind 50 Rp.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many centimes are five 10-centime coins?'},
                                   'fr': {'prompt': 'Combien de centimes font 5 pièces de 10 centimes\xa0?'},
                                   'it': {'prompt': 'Quanti centesimi fanno 5 monete da 10 centesimi?'}}},
 'kb-m-p045-q2': {'prompt': 'Nimm an, eine Spanne ist 1 dm lang. Wie viele Zentimeter sind 3 Spannen?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 cm', '30 Zentimeter'],
                  'explanation': '$1\\,\\text{dm} = 10$ cm, 3 Spannen sind also $3 \\cdot 10\\,\\text{cm} = '
                                 '30$ cm.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Assume a hand span is 1 dm long. How many centimetres '
                                                    'are 3 spans?'},
                                   'fr': {'prompt': "Suppose qu'un empan mesure 1 dm. Combien de centimètres "
                                                    'font 3 empans\xa0?'},
                                   'it': {'prompt': 'Supponi che una spanna sia lunga 1 dm. Quanti '
                                                    'centimetri sono 3 spanne?'}}},
 'kb-m-p090-q1': {'prompt': 'Wie viele Quadratdezimeter sind 2 Quadratmeter?',
                  'correct_answer': '200',
                  'accepted_answers': ['200 dm²', '200 Quadratdezimeter', '200 dm2'],
                  'explanation': '1 Quadratmeter sind 100 Quadratdezimeter, also sind 2 Quadratmeter $2 '
                                 '\\cdot 100 = 200$ Quadratdezimeter.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many square decimetres are 2 square metres?'},
                                   'fr': {'prompt': 'Combien de décimètres carrés font 2 mètres carrés\xa0?'},
                                   'it': {'prompt': 'Quanti decimetri quadrati sono 2 metri quadrati?'}}},
 'kb-m-p090-q2': {'prompt': 'Wie viele Quadratmeter sind 500 Quadratdezimeter?',
                  'correct_answer': '5',
                  'accepted_answers': ['5 m²', '5 m2', '5 Quadratmeter', '5 m^2'],
                  'explanation': '$100\\,\\text{Quadratdezimeter} = 1$ Quadratmeter, also '
                                 '$500\\,\\text{Quadratdezimeter} = 5$ Quadratmeter.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many square metres are 500 square decimetres?'},
                                   'fr': {'prompt': 'Combien de mètres carrés font 500 décimètres carrés\xa0'
                                                    '?'},
                                   'it': {'prompt': 'Quanti metri quadrati sono 500 decimetri quadrati?'}}},
 'kb-m-p024-q4': {'prompt': 'Ein Tangram besteht aus 7 Teilen: 5 Dreiecken, 1 Quadrat und 1 Parallelogramm. '
                            'Wie viele Teile des Tangrams sind keine Dreiecke?',
                  'correct_answer': '2',
                  'accepted_answers': ['2 Teile'],
                  'explanation': 'Von den 7 Teilen sind 5 Dreiecke. Keine Dreiecke sind das Quadrat und das '
                                 'Parallelogramm, also 2 Teile.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A tangram has 7 pieces: 5 triangles, 1 square and 1 '
                                                    'parallelogram. How many pieces of the tangram are not '
                                                    'triangles?'},
                                   'fr': {'prompt': 'Un tangram se compose de 7 pièces\xa0: 5 triangles, 1 '
                                                    'carré et 1 parallélogramme. Combien de pièces du '
                                                    'tangram ne sont pas des triangles\xa0?'},
                                   'it': {'prompt': 'Un tangram è formato da 7 pezzi: 5 triangoli, 1 '
                                                    'quadrato e 1 parallelogramma. Quanti pezzi del tangram '
                                                    'non sono triangoli?'}}},
 'kb-m-p103-q2': {'prompt': 'Zwei Geraden stehen senkrecht zueinander und bilden 4 Winkel. Wie viele davon '
                            'sind rechte Winkel?',
                  'correct_answer': '4',
                  'accepted_answers': ['alle 4'],
                  'explanation': 'Stehen zwei Geraden senkrecht zueinander, sind alle 4 Winkel rechte '
                                 'Winkel.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Two lines are perpendicular and form 4 angles. How many '
                                                    'of these 4 angles are right angles?'},
                                   'fr': {'prompt': 'Deux droites perpendiculaires forment 4 angles. Combien '
                                                    'de ces 4 angles sont droits\xa0?'},
                                   'it': {'prompt': 'Due rette perpendicolari formano 4 angoli. Quanti di '
                                                    'questi 4 angoli sono retti?'}}},
 'kb-m-150-q3': {'prompt': 'Vier Umformungen: (1) $(b+2)(b-2)=b^{2}-4$; (2) $b^{2}+6b+9=(b+3)^{2}$; (3) '
                           '$b^{2}-b-6=b(b-1)-6$; (4) $3b^{2}+6b=3b(b+2)$. Wie viele davon sind '
                           'Faktorisierungen? (Gib eine Zahl ein.)',
                 'correct_answer': '2',
                 'explanation': '(2) und (4) schreiben ein Polynom als Produkt von Polynomen, das sind '
                                'Faktorisierungen; (1) ist Ausmultiplizieren, bei (3) steht rechts kein '
                                'Produkt.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Four steps: (1) $(b+2)(b-2)=b^{2}-4$; (2) '
                                                   '$b^{2}+6b+9=(b+3)^{2}$; (3) $b^{2}-b-6=b(b-1)-6$; (4) '
                                                   '$3b^{2}+6b=3b(b+2)$. How many of them are '
                                                   'factorisations? (Enter a number.)'},
                                  'fr': {'prompt': 'Quatre transformations\xa0: (1) $(b+2)(b-2)=b^{2}-4$\xa0'
                                                   '; (2) $b^{2}+6b+9=(b+3)^{2}$\xa0; (3) '
                                                   '$b^{2}-b-6=b(b-1)-6$\xa0; (4) $3b^{2}+6b=3b(b+2)$. '
                                                   'Combien sont des factorisations\xa0? (Donne un nombre.)'},
                                  'it': {'prompt': 'Quattro trasformazioni: (1) $(b+2)(b-2)=b^{2}-4$; (2) '
                                                   '$b^{2}+6b+9=(b+3)^{2}$; (3) $b^{2}-b-6=b(b-1)-6$; (4) '
                                                   '$3b^{2}+6b=3b(b+2)$. Quante sono scomposizioni in '
                                                   'fattori? (Scrivi un numero.)'}}},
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
 'kb-zap-stoa-zap1-2016-8c-v1': {'prompt': 'Jonas klebt aus kleinen Holzwürfelchen einen grossen Würfel mit '
                                           '5 Würfelchen pro Kante zusammen und streicht ihn aussen auf '
                                           'allen Seiten blau an. Danach nimmt er Würfelchen so heraus, dass '
                                           'in drei Richtungen ein durchgehendes Loch durch die Mitte '
                                           'entsteht (siehe Skizze). Wie viele Quadrate des durchlöcherten '
                                           'Würfels sind blau bemalt?',
                                 'correct_answer': '144',
                                 'accepted_answers': ['144 Quadrate'],
                                 'explanation': 'Vor dem Herausnehmen hat jede der 6 Seiten $5 \\cdot 5 = '
                                                '25$ blaue Quadrate, zusammen $6 \\cdot 25 = 150$. Bei jedem '
                                                'der 6 Lochenden fehlt aussen ein blaues Quadrat. Die Wände '
                                                'in den Löchern sind unbemalt. Es bleiben $150 - 6 = 144$ '
                                                'blaue Quadrate.',
                                 'subject_id': 'mathematics',
                                 'translations': {'en': {'prompt': 'Jonas glues small wooden cubes together '
                                                                   'into a large cube with 5 small cubes '
                                                                   'along each edge and paints it blue on '
                                                                   'all its outer faces. Then he takes out '
                                                                   'small cubes so that a hole runs right '
                                                                   'through the middle in three directions '
                                                                   '(see sketch). How many squares of the '
                                                                   'cube with holes are painted blue?'},
                                                  'fr': {'prompt': 'Jonas colle de petits cubes en bois pour '
                                                                   'former un grand cube de 5 petits cubes '
                                                                   'par arête, puis il le peint en bleu sur '
                                                                   'toutes ses faces extérieures. Ensuite, '
                                                                   'il retire des petits cubes de sorte '
                                                                   "qu'un trou traverse le milieu de part en "
                                                                   'part dans trois directions (voir le '
                                                                   'croquis). Combien de carrés du cube '
                                                                   'troué sont peints en bleu\xa0?'},
                                                  'it': {'prompt': 'Jonas incolla dei cubetti di legno '
                                                                   'formando un grande cubo con 5 cubetti '
                                                                   'per spigolo e lo dipinge di blu su tutte '
                                                                   'le facce esterne. Poi toglie dei cubetti '
                                                                   'in modo che un foro attraversi il centro '
                                                                   'da parte a parte in tre direzioni (vedi '
                                                                   'schizzo). Quanti quadrati del cubo '
                                                                   'forato sono dipinti di blu?'}}},
 'kb-zap-stoa-zap1-2016-8d-v1': {'prompt': 'Ein grosser Würfel wird aus 64 gleich grossen Holzwürfelchen '
                                           'gebaut (4 Würfelchen pro Kante) und danach aussen auf allen '
                                           'sechs Seiten blau angestrichen. Dann nimmt man Würfelchen so '
                                           'heraus, dass in drei Richtungen quadratische Löcher ganz durch '
                                           'den Würfel gehen (siehe Skizze). Wie viele Quadrate an der '
                                           'Oberfläche des durchlöcherten Würfels (aussen und in den '
                                           'Löchern) sind unbemalt?',
                                 'correct_answer': '48',
                                 'accepted_answers': ['48 Quadrate'],
                                 'explanation': 'Übrig bleibt nur das Gerüst der 12 Kanten. Jede Kante '
                                                'besteht aus 2 Eckwürfelchen und $4 - 2 = 2$ Würfelchen '
                                                'dazwischen. Die Eckwürfelchen zeigen nur bemalte '
                                                'Aussenflächen. Jedes Würfelchen zwischen zwei Ecken zeigt 2 '
                                                'Quadrate in die Löcher hinein; diese lagen beim Anstreichen '
                                                'innen und sind unbemalt. Also $12 \\cdot 2 \\cdot 2 = 48$ '
                                                'unbemalte Quadrate.',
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
                                                                   'sono dipinti?'}}}}

RIGHT = [
    ("kb-m-p061-q2", "120", "de en fr it"),
    ("kb-m-p061-q2", "120 Sekunden", "de en fr it"),
    ("kb-m-p061-q2", "120 s", "de en fr it"),
    ("kb-m-p061-q2", "120 seconds", "de en fr it"),
    ("kb-m-p061-q2", "120 secondes", "de en fr it"),
    ("kb-m-p061-q2", "120 secondi", "de en fr it"),
    ("kb-m-p061-q3", "3", "de en fr it"),
    ("kb-m-p061-q3", "3 Minuten", "de en fr it"),
    ("kb-m-p061-q3", "3 minutes", "de en fr it"),
    ("kb-m-p062-q2", "120 Minuten", "de en fr it"),
    ("kb-m-p062-q2", "120 minutes", "de en fr it"),
    ("kb-m-p041-q2", "200 Zentimeter", "de en fr it"),
    ("kb-m-p041-q2", "200 cm", "de en fr it"),
    ("kb-m-p036-q2", "30", "de en fr it"),
    ("kb-m-p036-q2", "30 Zehnrappenstücke", "de en fr it"),
    ("kb-m-p036-q3", "50", "de en fr it"),
    ("kb-m-p036-q3", "50 Rappen", "de en fr it"),
    ("kb-m-p045-q2", "30 Zentimeter", "de en fr it"),
    ("kb-m-p045-q2", "30 cm", "de en fr it"),
    ("kb-m-p090-q1", "200 Quadratdezimeter", "de en fr it"),
    ("kb-m-p090-q1", "200 dm²", "de en fr it"),
    ("kb-m-p090-q2", "5 Quadratmeter", "de en fr it"),
    ("kb-m-p090-q2", "5 m²", "de en fr it"),
    ("kb-m-p024-q4", "2", "de en fr it"),
    ("kb-m-p024-q4", "2 Teile", "de en fr it"),
    ("kb-m-p024-q4", "2 pieces", "de en fr it"),
    ("kb-m-p103-q2", "4 rechte Winkel", "de en fr it"),
    ("kb-m-p103-q2", "4 right angles", "de en fr it"),
    ("kb-m-p103-q2", "4 retti", "de en fr it"),
    ("kb-m-150-q3", "2 Faktorisierungen", "de en fr it"),
    ("kb-m-150-q3", "2 factorisations", "de en fr it"),
    ("kb-m-001-q3", "3 negative", "de en fr it"),
    ("kb-m-001-q3", "3 negativ", "de en fr it"),
    ("kb-m-001-q3", "3 négatifs", "de en fr it"),
    ("kb-m-001-q3", "3 strictement négatifs", "de en fr it"),
    ("kb-m-001-q3", "3 negativi", "de en fr it"),
    ("kb-m-001-q3", "3 negative Zahlen", "de en fr it"),
    ("kb-m-078-q2", "4 rational", "de en fr it"),
    ("kb-m-078-q2", "4 rationale", "de en fr it"),
    ("kb-m-078-q2", "4 rationnels", "de en fr it"),
    ("kb-m-078-q2", "4 razionali", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8c-v1", "144 blau bemalt", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8c-v1", "144 painted blue", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 unbemalt", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 unpainted", "de en fr it"),
]

WRONG = [
    ("kb-m-p061-q2", "120 Minuten", "de en fr it"),
    ("kb-m-p061-q2", "120 minutes", "de en fr it"),
    ("kb-m-p061-q2", "120 minuti", "de en fr it"),
    ("kb-m-p061-q2", "120 min", "de en fr it"),
    ("kb-m-p061-q3", "3 Sekunden", "de en fr it"),
    ("kb-m-p061-q3", "3 seconds", "de en fr it"),
    ("kb-m-p061-q3", "3 secondes", "de en fr it"),
    ("kb-m-p061-q3", "3 secondi", "de en fr it"),
    ("kb-m-p062-q2", "120 Stunden", "de en fr it"),
    ("kb-m-p062-q2", "120 hours", "de en fr it"),
    ("kb-m-p062-q2", "120 heures", "de en fr it"),
    ("kb-m-p062-q2", "120 ore", "de en fr it"),
    ("kb-m-p041-q2", "200 Meter", "de en fr it"),
    ("kb-m-p041-q2", "200 metres", "de en fr it"),
    ("kb-m-p041-q2", "200 mètres", "de en fr it"),
    ("kb-m-p041-q2", "200 metri", "de en fr it"),
    ("kb-m-p041-q2", "200 m", "de en fr it"),
    ("kb-m-p036-q2", "30 Franken", "de en fr it"),
    ("kb-m-p036-q2", "30 Fr.", "de en fr it"),
    ("kb-m-p036-q2", "30 francs", "de en fr it"),
    ("kb-m-p036-q2", "30 franchi", "de en fr it"),
    ("kb-m-p036-q3", "50 Zehnrappenstücke", "de en fr it"),
    ("kb-m-p036-q3", "50 coins", "de en fr it"),
    ("kb-m-p036-q3", "50 pièces", "de en fr it"),
    ("kb-m-p036-q3", "50 monete", "de en fr it"),
    ("kb-m-p045-q2", "30 Spannen", "de en fr it"),
    ("kb-m-p045-q2", "30 spans", "de en fr it"),
    ("kb-m-p045-q2", "30 empans", "de en fr it"),
    ("kb-m-p045-q2", "30 spanne", "de en fr it"),
    ("kb-m-p090-q1", "200 Quadratmeter", "de en fr it"),
    ("kb-m-p090-q1", "200 square metres", "de en fr it"),
    ("kb-m-p090-q1", "200 mètres carrés", "de en fr it"),
    ("kb-m-p090-q1", "200 metri quadrati", "de en fr it"),
    ("kb-m-p090-q2", "5 Quadratdezimeter", "de en fr it"),
    ("kb-m-p090-q2", "5 square decimetres", "de en fr it"),
    ("kb-m-p090-q2", "5 décimètres carrés", "de en fr it"),
    ("kb-m-p024-q4", "2 triangles", "de en fr it"),
    ("kb-m-p024-q4", "2 Dreiecke", "de en fr it"),
    ("kb-m-p024-q4", "2 triangoli", "de en fr it"),
    ("kb-m-p103-q2", "4 spitze Winkel", "de en fr it"),
    ("kb-m-p103-q2", "3 rechte Winkel", "de en fr it"),
    ("kb-m-150-q3", "2 Gleichungen", "de en fr it"),
    ("kb-m-150-q3", "3 Faktorisierungen", "de en fr it"),
    ("kb-m-001-q3", "3 positive", "de en fr it"),
    ("kb-m-001-q3", "3 nicht negativ", "de en fr it"),
    ("kb-m-001-q3", "3 not negative", "de en fr it"),
    ("kb-m-078-q2", "4 irrational", "de en fr it"),
    ("kb-m-078-q2", "4 reelle", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8c-v1", "144 rot bemalt", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8c-v1", "144 unbemalt", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 bemalt", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 painted", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 peints", "de en fr it"),
    ("kb-zap-stoa-zap1-2016-8d-v1", "48 dipinti", "de en fr it"),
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
    ["120 " + "Minuten " * 60, "3 " + "negativ" * 400],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

"""A value with its place, the names and the words a question gives, and the steps to a value
(stoa-backend#772, the fifteenth batch of the second review)."""

import pytest

from stoa.services.answer_judging import judge_challenge
from stoa.services.exercise_localization import localized

EXERCISES = {'kb-m-p049-q4': {'prompt': 'Vom Schultor gehst du 40 m nach Norden und dann 10 m nach Süden. Wie '
                            'viele Meter nördlich vom Schultor bist du jetzt?',
                  'correct_answer': '30',
                  'accepted_answers': ['30 m', '30 Meter'],
                  'explanation': 'Nach Süden gehen heisst zurückgehen: $40\\,\\text{m} - '
                                 '10\\,\\text{m} = 30$ m.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From the school gate you walk 40 m north and '
                                                    'then 10 m south. How many metres north of the '
                                                    'school gate are you now?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 metres']},
                                   'fr': {'prompt': "Depuis le portail de l'école, tu marches 40 m "
                                                    'vers le nord, puis 10 m vers le sud. À '
                                                    'combien de mètres au nord du portail es-tu '
                                                    'maintenant\xa0?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 mètres']},
                                   'it': {'prompt': 'Dal cancello della scuola cammini 40 m verso '
                                                    'nord e poi 10 m verso sud. A quanti metri a '
                                                    'nord del cancello sei adesso?',
                                          'correct_answer': '30',
                                          'accepted_answers': ['30 metri']}}},
 'kb-m-019-q4': {'prompt': 'Schreibe $(-3)\\times(-3)\\times(-3)\\times(-3)$ als Potenz $a^{n}$. '
                           'Wie gross ist der Exponent $n$?',
                 'correct_answer': '4',
                 'accepted_answers': ['n=4'],
                 'explanation': '4 Faktoren $(-3)$ ergeben $(-3)^{4}$, der Exponent ist 4.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write $(-3)\\times(-3)\\times(-3)\\times(-3)$ '
                                                   'as a power $a^{n}$. What is the exponent $n$?',
                                         'correct_answer': '4'},
                                  'fr': {'prompt': 'Écris $(-3)\\times(-3)\\times(-3)\\times(-3)$ '
                                                   'sous forme de puissance $a^{n}$. Quel est '
                                                   "l'exposant $n$\xa0?",
                                         'correct_answer': '4'},
                                  'it': {'prompt': 'Scrivi $(-3)\\times(-3)\\times(-3)\\times(-3)$ '
                                                   "come potenza $a^{n}$. Qual è l'esponente $n$?",
                                         'correct_answer': '4'}}},
 'kb-p-h096-q3': {'prompt': 'Auf einer reibungsfreien waagrechten Fläche stösst eine Kugel von 1 '
                            'kg mit 6 m/s nach rechts elastisch und zentral auf eine ruhende Kugel '
                            'von 2 kg. Nach rechts ist positiv. Wie viele m/s beträgt danach die '
                            'Geschwindigkeit der 1-kg-Kugel? (nur Zahl, nach links negativ)',
                  'correct_answer': '-2',
                  'accepted_answers': ['-2 m/s'],
                  'explanation': "$v_{1}' = \\frac{(m_{1} - m_{2})v_{1}}{m_{1} + m_{2}} = (1 - 2) "
                                 '\\times \\frac{6}{3} = -2$ m/s; das Minuszeichen bedeutet nach '
                                 "links. Gleichzeitig ist $v_{2}' = 2 \\times 1 \\times "
                                 '\\frac{6}{3} = 4$ m/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'On a frictionless horizontal surface, a 1 kg '
                                                    'ball moving to the right at 6 m/s collides '
                                                    'elastically head-on with a 2 kg ball at rest. '
                                                    'Taking right as positive, how many m/s is the '
                                                    'velocity of the 1 kg ball afterwards? (number '
                                                    'only, negative for leftwards)',
                                          'correct_answer': '-2'},
                                   'fr': {'prompt': 'Sur une surface horizontale sans frottement, '
                                                    'une bille de 1 kg se déplaçant vers la droite '
                                                    'à 6 m/s subit un choc élastique frontal avec '
                                                    'une bille de 2 kg au repos. Le sens vers la '
                                                    'droite est positif. Combien de m/s vaut '
                                                    'ensuite la vitesse de la bille de 1 kg\xa0? '
                                                    '(nombre seulement, négatif vers la gauche)',
                                          'correct_answer': '-2'},
                                   'it': {'prompt': 'Su una superficie orizzontale senza attrito '
                                                    'una pallina di 1 kg che si muove verso destra '
                                                    'a 6 m/s urta elasticamente e centralmente una '
                                                    'pallina ferma di 2 kg. Preso positivo il '
                                                    'verso verso destra, quanti m/s vale dopo '
                                                    "l'urto la velocità della pallina di 1 kg? "
                                                    '(solo il numero, negativo verso sinistra)',
                                          'correct_answer': '-2'}}},
 'kb-m-h025-q1': {'prompt': 'Für jede reelle Zahl $x$ gilt $x^{2}+1\\ge k$. Wie gross ist der '
                            'grösste mögliche Wert von $k$?',
                  'correct_answer': '1',
                  'accepted_answers': ['k=1'],
                  'explanation': 'Der kleinste Wert von $x^{2}+1$ ist 1. $k$ darf diesen Wert '
                                 'nicht übersteigen, das grösste $k$ ist also 1.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$x^{2}+1\\ge k$ holds for every real number '
                                                    '$x$. What is the largest possible value of '
                                                    '$k$?',
                                          'correct_answer': '1'},
                                   'fr': {'prompt': 'Pour tout réel $x$, on a $x^{2}+1\\ge k$. '
                                                    'Quelle est la plus grande valeur possible de '
                                                    '$k$\xa0?',
                                          'correct_answer': '1'},
                                   'it': {'prompt': 'Per ogni numero reale $x$ vale $x^{2}+1\\ge '
                                                    'k$. Qual è il massimo valore possibile di '
                                                    '$k$?',
                                          'correct_answer': '1'}}},
 'kb-m-258-q1': {'prompt': 'Ein Kegel hat den Grundkreisradius 3 und die Mantellinie 5. Wie gross '
                           'ist seine Mantelfläche? (Die Fläche lässt sich als $k\\pi$ schreiben; '
                           'gib nur den Wert von $k$ an.)',
                 'correct_answer': '15',
                 'accepted_answers': ['k=15'],
                 'explanation': 'Mantelfläche$=\\pi rl=\\pi \\times 3\\times 5=15\\pi$, also '
                                '$k=15$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A cone has base radius 3 and slant height 5. '
                                                   'What is its lateral surface area? (The area '
                                                   'can be written as $k\\pi$; give only the value '
                                                   'of $k$.)',
                                         'correct_answer': '15'},
                                  'fr': {'prompt': 'Un cône a un rayon de base de 3 et une '
                                                   'génératrice de 5. Quelle est son aire '
                                                   "latérale\xa0? (L'aire peut s'écrire $k\\pi$\xa0"
                                                   '; donne seulement la valeur de $k$.)',
                                         'correct_answer': '15'},
                                  'it': {'prompt': 'Un cono ha raggio di base 3 e apotema 5. Qual '
                                                   "è la sua superficie laterale? (L'area si può "
                                                   'scrivere come $k\\pi$; indica solo il valore '
                                                   'di $k$.)',
                                         'correct_answer': '15'}}},
 'kb-m-258-q3': {'prompt': 'Ein Kegel hat den Grundkreisradius 4 und die Mantellinie 6. Seine '
                           'Oberfläche ist $k\\pi$. Bestimme den Wert von $k$.',
                 'correct_answer': '40',
                 'accepted_answers': ['k=40'],
                 'explanation': 'Oberfläche = Mantelfläche + Grundfläche $= \\pi \\times 4 \\times '
                                '6 + \\pi \\times 4^{2} = 24\\pi + 16\\pi = 40\\pi$, also $k = '
                                '40$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A cone has base radius 4 and slant height 6. '
                                                   'Its total surface area is $k\\pi$. Find the '
                                                   'value of $k$.',
                                         'correct_answer': '40'},
                                  'fr': {'prompt': 'Un cône a un rayon de base de 4 et une '
                                                   'génératrice de 6. Son aire totale vaut '
                                                   '$k\\pi$. Détermine la valeur de $k$.',
                                         'correct_answer': '40'},
                                  'it': {'prompt': 'Un cono ha raggio di base 4 e apotema 6. La '
                                                   'sua superficie totale è $k\\pi$. Determina il '
                                                   'valore di $k$.',
                                         'correct_answer': '40'}}},
 'kb-m-258-q4': {'prompt': 'Ein Kegel hat den Grundkreisradius 5 und die Höhe 12. Seine '
                           'Mantelfläche ist $k\\pi$. Bestimme den Wert von $k$.',
                 'correct_answer': '65',
                 'accepted_answers': ['k=65'],
                 'explanation': 'Mantellinie $l=\\sqrt{5^{2}+12^{2}}=13$, Mantelfläche$=\\pi '
                                'rl=65\\pi$, also $k=65$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A cone has base radius 5 and height 12. Its '
                                                   'lateral surface area is $k\\pi$. Find the '
                                                   'value of $k$.',
                                         'correct_answer': '65'},
                                  'fr': {'prompt': 'Un cône a un rayon de base de 5 et une hauteur '
                                                   'de 12. Son aire latérale vaut $k\\pi$. '
                                                   'Détermine la valeur de $k$.',
                                         'correct_answer': '65'},
                                  'it': {'prompt': 'Un cono ha raggio di base 5 e altezza 12. La '
                                                   'sua superficie laterale è $k\\pi$. Determina '
                                                   'il valore di $k$.',
                                         'correct_answer': '65'}}},
 'kb-m-098-q4': {'prompt': 'Ein Laden kauft einen Artikel für 80 Fr. ein und schreibt ihn mit 120 '
                           'Fr. an. Er verkauft ihn zu $p$ % des angeschriebenen Preises. Der '
                           'Gewinn soll mindestens 20 % des Einkaufspreises betragen. Welches ist '
                           'der kleinste mögliche Wert von $p$?',
                 'correct_answer': '80',
                 'accepted_answers': ['80 %', '80%', 'p=80', 'p=80 %', 'p=80%'],
                 'explanation': 'Der Verkaufspreis ist $120\\cdot\\frac{p}{100}=1.2p$ Fr. Ein '
                                'Gewinn von mindestens 20 % heisst Verkaufspreis $\\ge 80\\cdot '
                                '1.2=96$ Fr., also $1.2p\\ge 96$ und $p\\ge 80$. Der Laden muss '
                                'mindestens 80 % des angeschriebenen Preises verlangen.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A shop buys an item for 80 CHF and marks it at '
                                                   '120 CHF. It sells the item at $p$% of the '
                                                   'marked price. The profit must be at least 20% '
                                                   'of the purchase price. What is the smallest '
                                                   'possible value of $p$?',
                                         'correct_answer': '80'},
                                  'fr': {'prompt': 'Un magasin achète un article 80 Fr. et '
                                                   "l'affiche à 120 Fr. Il le vend à $p$ % du prix "
                                                   "affiché. Le bénéfice doit être d'au moins 20 % "
                                                   "du prix d'achat. Quelle est la plus petite "
                                                   'valeur possible de $p$\xa0?',
                                         'correct_answer': '80'},
                                  'it': {'prompt': 'Un negozio compra un articolo a 80 Fr. e lo '
                                                   'espone a 120 Fr. Lo vende al $p$% del prezzo '
                                                   'esposto. Il guadagno deve essere almeno il 20% '
                                                   "del prezzo d'acquisto. Qual è il valore minimo "
                                                   'possibile di $p$?',
                                         'correct_answer': '80'}}},
 'kb-m-h227-q3': {'prompt': '$f(x)=-x^{2}+4$ auf $[-1; 1]$. Wie gross ist der kleinste Wert von '
                            '$f$ auf diesem Intervall?',
                  'correct_answer': '3',
                  'explanation': "$f'(x)=-2x$ ist nur bei $x=0$ gleich 0; dort liegt mit $f(0)=4$ "
                                 'das Maximum. Den kleinsten Wert liefern die Randpunkte: '
                                 '$f(-1)=f(1)=-1+4=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=-x^{2}+4$ on $[-1, 1]$. What is the '
                                                    'smallest value of $f$ on this interval?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': '$f(x)=-x^{2}+4$ sur $[-1 ; 1]$. Quelle est la '
                                                    'plus petite valeur de $f$ sur cet '
                                                    'intervalle\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': '$f(x)=-x^{2}+4$ su $[-1; 1]$. Qual è il '
                                                    'valore minimo di $f$ su questo intervallo?',
                                          'correct_answer': '3'}}},
 'kb-m-h225-q3': {'prompt': '$f(x)=x^{3}-3x$. Wie gross ist der kleinste Wert von $f$ auf dem '
                            'Intervall [0; 2]?',
                  'correct_answer': '-2',
                  'accepted_answers': ['f(1)=-2', 'y=-2'],
                  'explanation': "$f'(x)=3x^{2}-3=0$ ergibt im Intervall $x=1$. Vergleich: "
                                 '$f(0)=0$, $f(1)=1-3=-2$, $f(2)=8-6=2$. Der kleinste Wert ist '
                                 '$-2$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{3}-3x$. What is the smallest value '
                                                    'of $f$ on the interval [0; 2]?',
                                          'correct_answer': '-2',
                                          'accepted_answers': ['f(1)=-2', 'y=-2']},
                                   'fr': {'prompt': '$f(x)=x^{3}-3x$. Quelle est la plus petite '
                                                    "valeur de $f$ sur l'intervalle [0\xa0; 2]\xa0"
                                                    '?',
                                          'correct_answer': '-2',
                                          'accepted_answers': ['f(1)=-2', 'y=-2']},
                                   'it': {'prompt': '$f(x)=x^{3}-3x$. Qual è il valore minimo di '
                                                    "$f$ sull'intervallo [0; 2]?",
                                          'correct_answer': '-2',
                                          'accepted_answers': ['f(1)=-2', 'y=-2']}}},
 'kb-m-h226-q2': {'prompt': '$f(x)=x^{2}-4x+1$. Wie gross ist der kleinste Wert von $f$?',
                  'correct_answer': '-3',
                  'explanation': "$f'(x)=2x-4=0$ ergibt $x=2$. Links davon ist $f'<0$, rechts "
                                 "davon $f'>0$, also hat $f$ bei $x=2$ sein Minimum: "
                                 '$f(2)=4-8+1=-3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{2}-4x+1$. What is the smallest value '
                                                    'of $f$?',
                                          'correct_answer': '-3'},
                                   'fr': {'prompt': '$f(x)=x^{2}-4x+1$. Quelle est la plus petite '
                                                    'valeur de $f$\xa0?',
                                          'correct_answer': '-3'},
                                   'it': {'prompt': '$f(x)=x^{2}-4x+1$. Qual è il valore minimo di '
                                                    '$f$?',
                                          'correct_answer': '-3'}}},
 'kb-m-h078-q3': {'prompt': 'Ein Riesenrad hat einen Radius von 20 m, sein Mittelpunkt liegt 22 m '
                            'über dem Boden. Eine Umdrehung dauert 12 Minuten. Eine Gondel ist zur '
                            'Zeit $t=0$ auf der Höhe des Mittelpunkts und steigt. Wie viele Meter '
                            'über dem Boden ist sie nach 1 Minute?',
                  'correct_answer': '32',
                  'accepted_answers': ['32 m'],
                  'explanation': 'Die Höhe ist $h(t)=22+20\\cdot\\sin '
                                 '\\left(\\frac{2\\pi}{12}\\cdot t\\right)$. Nach 1 Minute hat '
                                 'sich das Rad um $360^{\\circ}/12=30^{\\circ}$ gedreht: '
                                 '$h=22+20\\cdot\\sin \\left(\\frac{\\pi}{6}\\right)=22+20\\cdot '
                                 '0.5=32$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A Ferris wheel has a radius of 20 m and its '
                                                    'centre is 22 m above the ground. One '
                                                    'revolution takes 12 minutes. At time $t=0$ a '
                                                    'gondola is at the height of the centre and '
                                                    'rising. How many metres above the ground is '
                                                    'it after 1 minute?',
                                          'correct_answer': '32'},
                                   'fr': {'prompt': 'Une grande roue a un rayon de 20 m et son '
                                                    'centre est à 22 m du sol. Un tour dure 12 '
                                                    "minutes. À l'instant $t=0$, une nacelle est à "
                                                    'la hauteur du centre et monte. À combien de '
                                                    'mètres du sol se trouve-t-elle après 1 '
                                                    'minute\xa0?',
                                          'correct_answer': '32'},
                                   'it': {'prompt': 'Una ruota panoramica ha raggio 20 m e il suo '
                                                    'centro è a 22 m dal suolo. Un giro dura 12 '
                                                    "minuti. All'istante $t=0$ una cabina si trova "
                                                    "all'altezza del centro e sta salendo. A "
                                                    'quanti metri dal suolo si trova dopo 1 '
                                                    'minuto?',
                                          'correct_answer': '32'}}},
 'kb-m-242-q2': {'prompt': 'Es sollen 600 Werkstücke bearbeitet werden. Werden pro Tag $x$ Stück '
                           'bearbeitet, braucht man $y$ Tage. Wie viele Tage braucht man bei 40 '
                           'Stück pro Tag?',
                 'correct_answer': '15',
                 'accepted_answers': ['15 Tage', 'y=15'],
                 'explanation': 'Die Gesamtmenge ist fest: $x\\cdot y=600$, also '
                                '$y=\\frac{600}{x}$; für $x=40$ ist $y=600:40=15$ Tage.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A batch of 600 parts has to be machined. If '
                                                   '$x$ parts are done per day, it takes $y$ days. '
                                                   'How many days does it take at 40 parts per '
                                                   'day?',
                                         'correct_answer': '15',
                                         'accepted_answers': ['15 days']},
                                  'fr': {'prompt': "Il faut usiner un lot de 600 pièces. Si l'on "
                                                   'en usine $x$ par jour, il faut $y$ jours. '
                                                   'Combien de jours faut-il à raison de 40 pièces '
                                                   'par jour\xa0?',
                                         'correct_answer': '15',
                                         'accepted_answers': ['15 jours']},
                                  'it': {'prompt': 'Bisogna lavorare un lotto di 600 pezzi. '
                                                   'Lavorandone $x$ al giorno servono $y$ giorni. '
                                                   'Quanti giorni servono lavorando 40 pezzi al '
                                                   'giorno?',
                                         'correct_answer': '15',
                                         'accepted_answers': ['15 giorni']}}},
 'kb-m-267-q4': {'prompt': 'Ein Laden kauft einen Artikel für 30 Fr. ein. Bei einem Verkaufspreis '
                           'von 40 Fr. verkauft er täglich 100 Stück; jede Preiserhöhung um 1 Fr. '
                           'senkt den Verkauf um 5 Stück pro Tag (Erhöhungen in ganzen Franken). '
                           'Berechne den grössten Tagesgewinn (in Fr.).',
                 'correct_answer': '1125',
                 'accepted_answers': ['1125 Fr', '1125 CHF', '1125 Franken', 'Fr. 1125'],
                 'explanation': 'Bei einer Erhöhung um $x$ Fr. ist der Gewinn '
                                '$P=(10+x)(100-5x)=-5x^{2}+50x+1000=-5(x-5)^{2}+1125$; das Maximum '
                                '1125 wird bei $x=5$ erreicht.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A shop buys an item for 30 francs. At a '
                                                   'selling price of 40 francs it sells 100 a day; '
                                                   'each price rise of 1 franc means 5 fewer sold '
                                                   'per day (rises in whole francs). Find the '
                                                   'greatest daily profit (in francs).',
                                         'correct_answer': '1125',
                                         'accepted_answers': ['1125 francs']},
                                  'fr': {'prompt': 'Un magasin achète un article 30 francs. Au '
                                                   'prix de vente de 40 francs, il en vend 100 par '
                                                   'jour\xa0; chaque hausse de 1 franc fait '
                                                   'baisser les ventes de 5 articles par jour '
                                                   '(hausses en francs entiers). Calcule le '
                                                   'bénéfice journalier maximal (en francs).',
                                         'correct_answer': '1125',
                                         'accepted_answers': ['1125 francs']},
                                  'it': {'prompt': 'Un negozio acquista un articolo a 30 franchi. '
                                                   'Al prezzo di vendita di 40 franchi ne vende '
                                                   '100 al giorno; ogni aumento di 1 franco fa '
                                                   'vendere 5 pezzi in meno al giorno (aumenti in '
                                                   'franchi interi). Calcola il guadagno '
                                                   'giornaliero massimo (in franchi).',
                                         'correct_answer': '1125',
                                         'accepted_answers': ['1125 franchi']}}},
 'kb-m-h154-q1': {'prompt': '$A(0, 0, 0)$, $B(2, 3, 6)$. Wie lang ist $AB$?',
                  'correct_answer': '7',
                  'explanation': '$\\sqrt{4+9+36}=\\sqrt{49}=7$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$A(0, 0, 0)$, $B(2, 3, 6)$. What is the '
                                                    'length of $AB$?',
                                          'correct_answer': '7'},
                                   'fr': {'prompt': '$A(0 ; 0 ; 0)$, $B(2 ; 3 ; 6)$. Quelle est la '
                                                    'longueur de $AB$\xa0?',
                                          'correct_answer': '7'},
                                   'it': {'prompt': '$A(0; 0; 0)$, $B(2; 3; 6)$. Quanto è lungo '
                                                    '$AB$?',
                                          'correct_answer': '7'}}},
 'kb-m-h101-q1': {'prompt': 'Gegeben sind $z_{1} = 2 + 5i$ und $z_{2} = 3 + 7i$. Wie gross ist '
                            '$|z_{1} + z_{2}|$?',
                  'correct_answer': '13',
                  'explanation': 'Zuerst addieren: $z_{1} + z_{2} = 5 + 12i$. Dann $|5 + 12i| = '
                                 '\\sqrt{25 + 144} = \\sqrt{169} = 13$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Let $z_{1} = 2 + 5i$ and $z_{2} = 3 + 7i$. '
                                                    'What is $|z_{1} + z_{2}|$?',
                                          'correct_answer': '13'},
                                   'fr': {'prompt': 'On donne $z_{1} = 2 + 5i$ et $z_{2} = 3 + '
                                                    '7i$. Combien vaut $|z_{1} + z_{2}|$\xa0?',
                                          'correct_answer': '13'},
                                   'it': {'prompt': 'Siano $z_{1} = 2 + 5i$ e $z_{2} = 3 + 7i$. '
                                                    'Quanto vale $|z_{1} + z_{2}|$?',
                                          'correct_answer': '13'}}},
 'kb-m-289-q4': {'prompt': 'In einem Beutel sind 2 rote und 1 weisse Kugel (bis auf die Farbe '
                           'gleich). Man zieht eine Kugel, notiert die Farbe, legt sie zurück und '
                           'zieht noch eine. Bei zwei gleichen Farben gewinnt Lea, sonst Noah. Wie '
                           'gross ist Leas Gewinnwahrscheinlichkeit? (als vollständig gekürzter '
                           'Bruch)',
                 'correct_answer': '5/9',
                 'explanation': 'Mit Zurücklegen gibt es $3 \\cdot 3 = 9$ gleich wahrscheinliche '
                                'Ergebnisse. Zweimal rot: $2 \\cdot 2 = 4$, zweimal weiss: 1, '
                                'zusammen 5. Lea gewinnt mit $\\frac{5}{9}$ (mehr als '
                                '$\\frac{1}{2}$, das Spiel ist günstig für Lea).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A bag holds 2 red balls and 1 white ball '
                                                   '(identical except for colour). You draw a '
                                                   'ball, note its colour, put it back and draw '
                                                   'again. If both colours match, Lea wins; '
                                                   "otherwise Noah wins. What is Lea's probability "
                                                   'of winning? (Give a fraction in lowest terms)',
                                         'correct_answer': '5/9'},
                                  'fr': {'prompt': 'Un sac contient 2 boules rouges et 1 boule '
                                                   'blanche (identiques sauf la couleur). On tire '
                                                   'une boule, on note sa couleur, on la remet et '
                                                   'on en tire une autre. Si les deux couleurs '
                                                   'sont identiques, Lea gagne\xa0; sinon Noah '
                                                   'gagne. Quelle est la probabilité que Lea '
                                                   'gagne\xa0? (Donne une fraction irréductible)',
                                         'correct_answer': '5/9'},
                                  'it': {'prompt': 'Un sacchetto contiene 2 palline rosse e 1 '
                                                   'bianca (uguali tranne che per il colore). Si '
                                                   'estrae una pallina, si annota il colore, la si '
                                                   "rimette e se ne estrae un'altra. Se i due "
                                                   'colori sono uguali vince Lea, altrimenti vince '
                                                   'Noah. Qual è la probabilità di vincita di Lea? '
                                                   '(Scrivi una frazione ridotta ai minimi '
                                                   'termini)',
                                         'correct_answer': '5/9'}}},
 'kb-m-311-q4': {'prompt': 'Auf drei Karten stehen 1, 2 und 3. Sie werden zufällig in eine Reihe '
                           'gelegt und bilden eine dreistellige Zahl. Wie gross ist die '
                           'Wahrscheinlichkeit, dass diese Zahl gerade ist? (als vollständig '
                           'gekürzter Bruch)',
                 'correct_answer': '1/3',
                 'explanation': 'Das Baumdiagramm ergibt $3 \\cdot 2 \\cdot 1 = 6$ Anordnungen: '
                                '123, 132, 213, 231, 312, 321. Mit 2 an der Einerstelle enden 132 '
                                'und 312, also 2 gerade Zahlen. Wahrscheinlichkeit $\\frac{2}{6} = '
                                '\\frac{1}{3}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Three cards show 1, 2 and 3. They are laid in '
                                                   'a row at random to form a three-digit number. '
                                                   'What is the probability that this number is '
                                                   'even? (Give a fraction in lowest terms)',
                                         'correct_answer': '1/3'},
                                  'fr': {'prompt': 'Trois cartes portent les nombres 1, 2 et 3. On '
                                                   'les aligne au hasard pour former un nombre à '
                                                   'trois chiffres. Quelle est la probabilité que '
                                                   'ce nombre soit pair\xa0? (Donne une fraction '
                                                   'irréductible)',
                                         'correct_answer': '1/3'},
                                  'it': {'prompt': 'Su tre carte ci sono i numeri 1, 2 e 3. Si '
                                                   'mettono in fila a caso formando un numero di '
                                                   'tre cifre. Qual è la probabilità che questo '
                                                   'numero sia pari? (Scrivi una frazione ridotta '
                                                   'ai minimi termini)',
                                         'correct_answer': '1/3'}}},
 'kb-m-312-q2': {'prompt': 'Eine Fabrik kontrolliert stichprobenartig 500 Produkte, davon sind 490 '
                           'einwandfrei. Schätze den Anteil einwandfreier Produkte dieser '
                           'Lieferung (als Dezimalzahl).',
                 'correct_answer': '0.98',
                 'explanation': 'Wahrscheinlichkeit mit der relativen Häufigkeit schätzen: '
                                '$490:500=0.98$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A factory checks a sample of 500 products, and '
                                                   '490 of them pass. Estimate the pass rate of '
                                                   'this batch (as a decimal).',
                                         'correct_answer': '0.98'},
                                  'fr': {'prompt': 'Une usine contrôle un échantillon de 500 '
                                                   'produits, dont 490 sont conformes. Estime le '
                                                   'taux de conformité de ce lot (sous forme '
                                                   'décimale).',
                                         'correct_answer': '0.98'},
                                  'it': {'prompt': 'Una fabbrica controlla un campione di 500 '
                                                   'prodotti, di cui 490 sono conformi. Stima il '
                                                   'tasso di conformità di questo lotto (come '
                                                   'numero decimale).',
                                         'correct_answer': '0.98'}}},
 'kb-m-272-q5': {'prompt': 'Es gilt $\\triangle ABC$ ~ $\\triangle DEF$; die Flächeninhalte sind '
                           '16 cm² und 36 cm². Die Umfänge der beiden Dreiecke unterscheiden sich '
                           'um 10 cm. Berechne den Umfang des grösseren Dreiecks $\\triangle DEF$. '
                           '(Einheit: cm)',
                 'correct_answer': '30',
                 'accepted_answers': ['30 cm'],
                 'explanation': 'Flächenverhältnis 16:36, also Ähnlichkeitsverhältnis 2:3, ebenso '
                                'das Verhältnis der Umfänge. Umfang von $\\triangle ABC$ $2k$, von '
                                '$\\triangle DEF$ $3k$: $3k-2k=10$, $k=10$, der Umfang von '
                                '$\\triangle DEF$ ist 30.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$\\triangle ABC$ ~ $\\triangle DEF$, with '
                                                   'areas of 16 cm² and 36 cm². Their perimeters '
                                                   'differ by 10 cm. Find the perimeter of the '
                                                   'larger triangle $\\triangle DEF$. (Unit: cm)',
                                         'correct_answer': '30'},
                                  'fr': {'prompt': "$\\triangle ABC$ ~ $\\triangle DEF$, d'aires "
                                                   '16 cm² et 36 cm², et leurs périmètres '
                                                   'diffèrent de 10 cm. Calcule le périmètre du '
                                                   'plus grand triangle $\\triangle DEF$. '
                                                   '(Unité\xa0: cm)',
                                         'correct_answer': '30'},
                                  'it': {'prompt': '$\\triangle ABC$ ~ $\\triangle DEF$, con aree '
                                                   'di 16 cm² e 36 cm², e i loro perimetri '
                                                   'differiscono di 10 cm. Calcola il perimetro '
                                                   'del triangolo più grande $\\triangle DEF$. '
                                                   '(Unità: cm)',
                                         'correct_answer': '30'}}},
 'kb-m-271-q4': {'prompt': '$\\triangle ABC$ hat die Seiten 2, 3 und 4. Die kürzeste Seite von '
                           '$\\triangle DEF$ ist 4, und die Seiten von $\\triangle DEF$ sind zu '
                           'den Seiten von $\\triangle ABC$ proportional. Berechne den Umfang von '
                           '$\\triangle DEF$.',
                 'correct_answer': '18',
                 'explanation': 'Die kürzeste Seite entspricht der kürzesten: Das Verhältnis ist '
                                '$\\frac{4}{2}=2$, die Seiten von $\\triangle DEF$ sind 4, 6 und '
                                '8, der Umfang ist 18.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$\\triangle ABC$ has sides 2, 3 and 4. The '
                                                   'shortest side of $\\triangle DEF$ is 4, and '
                                                   'the sides of $\\triangle DEF$ are in '
                                                   'proportion to the sides of $\\triangle ABC$. '
                                                   'Find the perimeter of $\\triangle DEF$.',
                                         'correct_answer': '18'},
                                  'fr': {'prompt': '$\\triangle ABC$ a des côtés de 2, 3 et 4. Le '
                                                   'plus petit côté de $\\triangle DEF$ mesure 4 '
                                                   'et les côtés de $\\triangle DEF$ sont '
                                                   'proportionnels à ceux de $\\triangle ABC$. '
                                                   'Calcule le périmètre de $\\triangle DEF$.',
                                         'correct_answer': '18'},
                                  'it': {'prompt': '$\\triangle ABC$ ha i lati di 2, 3 e 4. Il '
                                                   'lato più corto di $\\triangle DEF$ misura 4 e '
                                                   'i lati di $\\triangle DEF$ sono proporzionali '
                                                   'a quelli di $\\triangle ABC$. Calcola il '
                                                   'perimetro di $\\triangle DEF$.',
                                         'correct_answer': '18'}}},
 'kb-m-072-q4': {'prompt': 'Im $\\triangle ABC$ ist $AB = 5$ cm, $BC = 6$ cm und $AC = 7$ cm. Das '
                           'Dreieck wird in Richtung $BC$ um 2 cm zu $\\triangle DEF$ verschoben. '
                           'Wie viele cm beträgt der Umfang von $\\triangle DEF$?',
                 'correct_answer': '18',
                 'accepted_answers': ['18 cm'],
                 'explanation': 'Eine Verschiebung ändert Form und Grösse nicht, $\\triangle DEF '
                                '\\cong \\triangle ABC$, Umfang $= 5 + 6 + 7 = 18$ cm.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In $\\triangle ABC$, $AB = 5$ cm, $BC = 6$ cm '
                                                   'and $AC = 7$ cm. It is translated 2 cm in the '
                                                   'direction of $BC$ to give $\\triangle DEF$. '
                                                   'What is the perimeter of $\\triangle DEF$ in '
                                                   'cm?',
                                         'correct_answer': '18'},
                                  'fr': {'prompt': 'Dans $\\triangle ABC$, $AB = 5$ cm, $BC = 6$ '
                                                   'cm et $AC = 7$ cm. On le translate de 2 cm, de '
                                                   '$B$ vers $C$, pour obtenir $\\triangle DEF$. '
                                                   'Quel est le périmètre de $\\triangle DEF$ en '
                                                   'cm\xa0?',
                                         'correct_answer': '18'},
                                  'it': {'prompt': 'Nel $\\triangle ABC$, $AB = 5$ cm, $BC = 6$ cm '
                                                   'e $AC = 7$ cm. Lo si trasla di 2 cm, da $B$ '
                                                   'verso $C$, ottenendo $\\triangle DEF$. Quanti '
                                                   'cm misura il perimetro di $\\triangle DEF$?',
                                         'correct_answer': '18'}}},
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
 'kb-m-128-q5': {'prompt': 'In $\\triangle ABC$ schneiden sich die Winkelhalbierenden von $\\angle '
                           'ABC$ und $\\angle ACB$ im Punkt $P$. $P$ hat von $BC$ den Abstand 3, '
                           'der Umfang von $\\triangle ABC$ ist 18. Berechne den Flächeninhalt von '
                           '$\\triangle ABC$.',
                 'correct_answer': '27',
                 'explanation': '$P$ liegt auf beiden Winkelhalbierenden und hat darum von allen '
                                'drei Seiten den Abstand 3. Fläche$=\\tfrac{1}{2}\\times '
                                '3\\times(AB+BC+CA)=\\tfrac{1}{2}\\times 3\\times 18=27$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In $\\triangle ABC$, the bisectors of $\\angle '
                                                   'ABC$ and $\\angle ACB$ meet at $P$. $P$ is at '
                                                   'distance 3 from $BC$ and the perimeter of '
                                                   '$\\triangle ABC$ is 18. Find the area of '
                                                   '$\\triangle ABC$.',
                                         'correct_answer': '27'},
                                  'fr': {'prompt': 'Dans $\\triangle ABC$, les bissectrices de '
                                                   '$\\angle ABC$ et $\\angle ACB$ se coupent en '
                                                   '$P$. La distance de $P$ à $BC$ vaut 3 et le '
                                                   'périmètre de $\\triangle ABC$ vaut 18. Calcule '
                                                   "l'aire de $\\triangle ABC$.",
                                         'correct_answer': '27'},
                                  'it': {'prompt': 'In $\\triangle ABC$ le bisettrici di $\\angle '
                                                   'ABC$ e $\\angle ACB$ si intersecano in $P$. '
                                                   '$P$ ha distanza 3 da $BC$ e il perimetro di '
                                                   "$\\triangle ABC$ è 18. Calcola l'area di "
                                                   '$\\triangle ABC$.',
                                         'correct_answer': '27'}}},
 'kb-m-121-q4': {'prompt': '$\\triangle ABC \\cong \\triangle DEF$, $AB=3$, $BC=4$, der Umfang von '
                           '$\\triangle DEF$ ist 12. Berechne die Länge von $AC$.',
                 'correct_answer': '5',
                 'explanation': 'Kongruente Dreiecke haben den gleichen Umfang; $\\triangle ABC$ '
                                'hat den Umfang 12, also $AC=12-3-4=5$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$\\triangle ABC \\cong \\triangle DEF$, '
                                                   '$AB=3$, $BC=4$, and the perimeter of '
                                                   '$\\triangle DEF$ is 12. Find the length of '
                                                   '$AC$.',
                                         'correct_answer': '5'},
                                  'fr': {'prompt': '$\\triangle ABC \\cong \\triangle DEF$, '
                                                   '$AB=3$, $BC=4$ et le périmètre de $\\triangle '
                                                   'DEF$ vaut 12. Calcule la longueur de $AC$.',
                                         'correct_answer': '5'},
                                  'it': {'prompt': '$\\triangle ABC \\cong \\triangle DEF$, '
                                                   '$AB=3$, $BC=4$ e il perimetro di $\\triangle '
                                                   'DEF$ è 12. Calcola la lunghezza di $AC$.',
                                         'correct_answer': '5'}}},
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
 'kb-m-h078-q2': {'prompt': 'Die Temperatur ändert sich nach $y=10+8\\sin (\\omega t)$. Wie hoch '
                            'ist die Tiefsttemperatur?',
                  'correct_answer': '2',
                  'explanation': 'Das Minimum des Sinus ist $-1$, die Tiefsttemperatur ist '
                                 '$10+8\\times(-1)=10-8=2$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The temperature varies as $y=10+8\\sin '
                                                    '(\\omega t)$. What is the lowest temperature?',
                                          'correct_answer': '2'},
                                   'fr': {'prompt': 'La température varie selon $y=10+8\\sin '
                                                    '(\\omega t)$. Quelle est la température '
                                                    'minimale\xa0?',
                                          'correct_answer': '2'},
                                   'it': {'prompt': 'La temperatura varia secondo $y=10+8\\sin '
                                                    '(\\omega t)$. Qual è la temperatura minima?',
                                          'correct_answer': '2'}}},
 'kb-m-195-q3': {'prompt': 'Was ist der kleinste Wert von $x$ in der Funktion $y=\\sqrt{2x-6}$?',
                 'correct_answer': '3',
                 'accepted_answers': ['x=3'],
                 'explanation': 'Unter der Wurzel gilt $2x-6\\ge 0$, also $x\\ge 3$; der kleinste '
                                'Wert ist 3.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'What is the smallest value $x$ can take in the '
                                                   'function $y=\\sqrt{2x-6}$?',
                                         'correct_answer': '3'},
                                  'fr': {'prompt': 'Quelle est la plus petite valeur de $x$ dans '
                                                   'la fonction $y=\\sqrt{2x-6}$\xa0?',
                                         'correct_answer': '3'},
                                  'it': {'prompt': 'Qual è il valore minimo di $x$ nella funzione '
                                                   '$y=\\sqrt{2x-6}$?',
                                         'correct_answer': '3'}}},
 'kb-m-242-q4': {'prompt': 'Ein Becken fasst 60 m³ und wird mit einer Pumpe gefüllt. Die '
                           'Pumpleistung beträgt $v$ m³/h, die Füllzeit $t$ h. Das Becken soll in '
                           'höchstens 4 Stunden $(t\\le 4)$ voll sein. Wie viele m³/h muss $v$ '
                           'mindestens betragen?',
                 'correct_answer': '15',
                 'accepted_answers': ['15 m³/h', 'v=15'],
                 'explanation': '$vt=60$, also $t=\\frac{60}{v}$. Aus $t\\le 4$ folgt '
                                '$\\frac{60}{v}\\le 4$; mit $v>0$ ergibt sich $v\\ge 15$, also '
                                'mindestens 15 m³/h.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A pool holds 60 m³ and is filled with a pump. '
                                                   'The pump delivers $v$ m³/h and filling takes '
                                                   '$t$ h. The pool must be full within 4 hours '
                                                   '$(t\\le 4)$. What is the smallest possible '
                                                   '$v$, in m³/h?',
                                         'correct_answer': '15'},
                                  'fr': {'prompt': 'Un bassin contient 60 m³ et est rempli par une '
                                                   'pompe. Le débit est de $v$ m³/h et le '
                                                   'remplissage dure $t$ h. Le bassin doit être '
                                                   'plein en 4 heures au plus $(t\\le 4)$. Quelle '
                                                   'est la valeur minimale de $v$, en m³/h\xa0?',
                                         'correct_answer': '15'},
                                  'it': {'prompt': 'Una vasca contiene 60 m³ e viene riempita con '
                                                   'una pompa. La portata è di $v$ m³/h e il '
                                                   'riempimento dura $t$ h. La vasca deve essere '
                                                   'piena entro 4 ore $(t\\le 4)$. Qual è il '
                                                   'valore minimo di $v$, in m³/h?',
                                         'correct_answer': '15'}}},
 'kb-m-h033-q1': {'prompt': '$f(x)=x^{2}-6x+5$. An welcher Stelle wechselt $f$ von fallend zu '
                            'steigend?',
                  'correct_answer': '3',
                  'accepted_answers': ['x=3'],
                  'explanation': 'Quadratisch ergänzen: $f(x)=(x-3)^{2}-4$. Für $x\\le 3$ fällt '
                                 '$f$, für $x\\ge 3$ steigt $f$; der Wechsel liegt bei $x=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{2}-6x+5$. At which value of $x$ does '
                                                    '$f$ change from decreasing to increasing?',
                                          'correct_answer': '3'},
                                   'fr': {'prompt': '$f(x)=x^{2}-6x+5$. En quelle valeur de $x$ la '
                                                    'fonction $f$ passe-t-elle de décroissante à '
                                                    'croissante\xa0?',
                                          'correct_answer': '3'},
                                   'it': {'prompt': '$f(x)=x^{2}-6x+5$. In quale valore di $x$ la '
                                                    'funzione $f$ passa da decrescente a '
                                                    'crescente?',
                                          'correct_answer': '3'}}},
 'kb-m-h194-q2': {'prompt': 'Welches ist der kleinste Wert von $x$ auf der Parabel $y^{2}=4x$?',
                  'correct_answer': '0',
                  'accepted_answers': ['x=0'],
                  'explanation': 'Sie ist nach rechts geöffnet, der Scheitel liegt im Ursprung, '
                                 '$x\\ge 0$: Der kleinste Wert ist 0.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the smallest value of $x$ on the '
                                                    'parabola $y^{2}=4x$?',
                                          'correct_answer': '0'},
                                   'fr': {'prompt': 'Quelle est la plus petite valeur de $x$ sur '
                                                    'la parabole $y^{2}=4x$\xa0?',
                                          'correct_answer': '0'},
                                   'it': {'prompt': 'Qual è il valore minimo di $x$ sulla parabola '
                                                    '$y^{2}=4x$?',
                                          'correct_answer': '0'}}},
 'kb-m-h224-q3': {'prompt': '$f(x)=-x^{2}+6x$. An welcher Stelle $x$ hat $f$ ein Maximum?',
                  'correct_answer': '3',
                  'accepted_answers': ['x=3'],
                  'explanation': "$f'(x)=-2x+6=0$ ergibt $x=3$. Links davon ist $f'>0$, rechts "
                                 "davon $f'<0$, also liegt bei $x=3$ ein Maximum.",
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=-x^{2}+6x$. At which $x$ does $f$ have '
                                                    'a maximum?',
                                          'correct_answer': '3',
                                          'accepted_answers': ['x=3']},
                                   'fr': {'prompt': '$f(x)=-x^{2}+6x$. En quelle valeur de $x$ la '
                                                    'fonction $f$ admet-elle un maximum\xa0?',
                                          'correct_answer': '3',
                                          'accepted_answers': ['x=3']},
                                   'it': {'prompt': '$f(x)=-x^{2}+6x$. In quale punto $x$ la '
                                                    'funzione $f$ ha un massimo?',
                                          'correct_answer': '3',
                                          'accepted_answers': ['x=3']}}},
 'kb-m-268-q3': {'prompt': 'Es gilt $\\frac{x}{y}=\\frac{3}{4}$. Berechne $\\frac{x-y}{x+y}$. '
                           '(Ergebnis als vollständig gekürzter Bruch)',
                 'correct_answer': '-1/7',
                 'explanation': 'Setze $x=3k$, $y=4k$; dann ist '
                                '$\\frac{x-y}{x+y}=\\frac{3k-4k}{3k+4k}=-\\frac{k}{7k}=-\\frac{1}{7}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Given $\\frac{x}{y}=\\frac{3}{4}$, find '
                                                   '$\\frac{x-y}{x+y}$. (Give the answer as a '
                                                   'fraction in lowest terms.)',
                                         'correct_answer': '-1/7'},
                                  'fr': {'prompt': 'On sait que $\\frac{x}{y}=\\frac{3}{4}$. '
                                                   'Calcule $\\frac{x-y}{x+y}$. (Donne le résultat '
                                                   'sous forme de fraction irréductible.)',
                                         'correct_answer': '-1/7'},
                                  'it': {'prompt': 'Si sa che $\\frac{x}{y}=\\frac{3}{4}$. Calcola '
                                                   '$\\frac{x-y}{x+y}$. (Scrivi il risultato come '
                                                   'frazione ridotta ai minimi termini.)',
                                         'correct_answer': '-1/7'}}},
 'kb-m-h225-q1': {'prompt': "$f(x)=x^{2}-4x$. Für welches $x$ ist $f'(x)=0$?",
                  'correct_answer': '2',
                  'accepted_answers': ['x=2'],
                  'explanation': "$f'(x)=2x-4=0$, $x=2$. Links davon fällt die Funktion, rechts "
                                 'davon steigt sie.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "$f(x)=x^{2}-4x$. For which $x$ is $f'(x)=0$?",
                                          'correct_answer': '2'},
                                   'fr': {'prompt': '$f(x)=x^{2}-4x$. Pour quelle valeur de $x$ '
                                                    "a-t-on $f'(x)=0$\xa0?",
                                          'correct_answer': '2'},
                                   'it': {'prompt': '$f(x)=x^{2}-4x$. Per quale $x$ vale '
                                                    "$f'(x)=0$?",
                                          'correct_answer': '2'}}},
 'kb-m-h229-q1': {'prompt': '$f(x)=x^{3}-3x+1$. Wie gross ist der Funktionswert am lokalen Minimum '
                            'von $f$?',
                  'correct_answer': '-1',
                  'accepted_answers': ['f(1)=-1', 'y=-1'],
                  'explanation': "$f'(x)=3x^{2}-3=0$ ergibt $x=\\pm 1$. Bei $x=1$ wechselt $f'$ "
                                 'von negativ zu positiv, also liegt dort das lokale Minimum: '
                                 '$f(1)=1-3+1=-1$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{3}-3x+1$. What is the function value '
                                                    'at the local minimum of $f$?',
                                          'correct_answer': '-1',
                                          'accepted_answers': ['f(1)=-1', 'y=-1']},
                                   'fr': {'prompt': '$f(x)=x^{3}-3x+1$. Quelle est la valeur de '
                                                    '$f$ en son minimum local\xa0?',
                                          'correct_answer': '-1',
                                          'accepted_answers': ['f(1)=-1', 'y=-1']},
                                   'it': {'prompt': '$f(x)=x^{3}-3x+1$. Quanto vale la funzione '
                                                    'nel suo minimo locale?',
                                          'correct_answer': '-1',
                                          'accepted_answers': ['f(1)=-1', 'y=-1']}}},
 'kb-m-h225-q2': {'prompt': '$f(x)=x^{3}-3x$. Wie gross ist der lokale Maximalwert von $f$?',
                  'correct_answer': '2',
                  'accepted_answers': ['f(-1)=2', 'y=2'],
                  'explanation': "$f'(x)=3x^{2}-3=0$ ergibt $x=\\pm 1$. Bei $x=-1$ wechselt $f'$ "
                                 'von positiv zu negativ, also liegt dort das lokale Maximum: '
                                 '$f(-1)=-1+3=2$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{3}-3x$. What is the local maximum '
                                                    'value of $f$?',
                                          'correct_answer': '2',
                                          'accepted_answers': ['f(-1)=2', 'y=2']},
                                   'fr': {'prompt': '$f(x)=x^{3}-3x$. Quelle est la valeur du '
                                                    'maximum local de $f$\xa0?',
                                          'correct_answer': '2',
                                          'accepted_answers': ['f(-1)=2', 'y=2']},
                                   'it': {'prompt': '$f(x)=x^{3}-3x$. Qual è il valore massimo '
                                                    'locale di $f$?',
                                          'correct_answer': '2',
                                          'accepted_answers': ['f(-1)=2', 'y=2']}}},
 'kb-m-169-q1': {'prompt': 'Berechne $\\sqrt{2} \\times \\sqrt{8}$.',
                 'correct_answer': '4',
                 'explanation': '$\\sqrt{2} \\times \\sqrt{8} = \\sqrt{2 \\times 8} = \\sqrt{16} = '
                                '4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $\\sqrt{2} \\times \\sqrt{8}$.',
                                         'correct_answer': '4'},
                                  'fr': {'prompt': 'Calcule $\\sqrt{2} \\times \\sqrt{8}$.',
                                         'correct_answer': '4'},
                                  'it': {'prompt': 'Calcola $\\sqrt{2} \\times \\sqrt{8}$.',
                                         'correct_answer': '4'}}},
 'kb-m-170-q1': {'prompt': 'Berechne $\\sqrt{12} : \\sqrt{3}$.',
                 'correct_answer': '2',
                 'explanation': '$\\sqrt{12} : \\sqrt{3} = \\sqrt{12 : 3} = \\sqrt{4} = 2$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Calculate $\\sqrt{12} \\div \\sqrt{3}$.',
                                         'correct_answer': '2'},
                                  'fr': {'prompt': 'Calcule $\\sqrt{12} : \\sqrt{3}$.',
                                         'correct_answer': '2'},
                                  'it': {'prompt': 'Calcola $\\sqrt{12} : \\sqrt{3}$.',
                                         'correct_answer': '2'}}},
 'kb-m-310-q1': {'prompt': 'In einem Beutel sind 3 Kugeln: 2 rote und 1 weisse. Man zieht zweimal '
                           'nacheinander. Wie gross ist die Wahrscheinlichkeit, zweimal Rot zu '
                           'ziehen, (1) mit Zurücklegen, (2) ohne Zurücklegen? (Antworten zu (1) '
                           'und (2) der Reihe nach, als vollständig gekürzte Brüche, durch ein '
                           'Semikolon getrennt)',
                 'correct_answer': '4/9; 1/3',
                 'accepted_answers': ['4/9;1/3', '4/9 ; 1/3', '4/9 ;1/3', '4/9, 1/3', '4/9 1/3'],
                 'explanation': '(1) Mit Zurücklegen: $3 \\cdot 3 = 9$ Ergebnisse, zweimal rot $2 '
                                '\\cdot 2 = 4$, Wahrscheinlichkeit $\\frac{4}{9}$. (2) Ohne '
                                'Zurücklegen: $3 \\cdot 2 = 6$ Ergebnisse, zweimal rot $2 \\cdot 1 '
                                '= 2$, Wahrscheinlichkeit $\\frac{2}{6} = \\frac{1}{3}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A bag holds 3 balls: 2 red and 1 white. You '
                                                   'draw twice in a row. What is the probability '
                                                   'of red both times (1) with replacement, (2) '
                                                   'without replacement? (Give the answers to (1) '
                                                   'and (2) in order, as fractions in lowest '
                                                   'terms, separated by a semicolon)',
                                         'correct_answer': '4/9; 1/3'},
                                  'fr': {'prompt': 'Un sac contient 3 boules\xa0: 2 rouges et 1 '
                                                   'blanche. On tire deux fois de suite. Quelle '
                                                   "est la probabilité d'obtenir deux fois rouge "
                                                   '(1) avec remise, (2) sans remise\xa0? (Donne '
                                                   "les réponses à (1) et (2) dans l'ordre, en "
                                                   'fractions irréductibles, séparées par un '
                                                   'point-virgule)',
                                         'correct_answer': '4/9; 1/3'},
                                  'it': {'prompt': 'Un sacchetto contiene 3 palline: 2 rosse e 1 '
                                                   'bianca. Si estrae due volte di seguito. Qual è '
                                                   'la probabilità di estrarre due volte una rossa '
                                                   '(1) con reimmissione, (2) senza reimmissione? '
                                                   '(Scrivi le risposte a (1) e (2) in ordine, '
                                                   'come frazioni ridotte ai minimi termini, '
                                                   'separate da un punto e virgola)',
                                         'correct_answer': '4/9; 1/3'}}},
 'kb-p-027-q2': {'prompt': 'Im Messzylinder sind 40 mL Wasser. Nach dem Eintauchen eines kleinen '
                           'Steins steht das Wasser bei 60 mL. Der Stein hat eine Masse von 52 g. '
                           'Wie gross ist seine Dichte in g/cm³? (Nur den Zahlenwert eingeben)',
                 'correct_answer': '2.6',
                 'accepted_answers': ['2.6 g/cm³', '2.6 g/cm^3'],
                 'explanation': '$V = 60 - 40 = 20\\,\\text{mL} = 20$ cm³, $\\rho = 52 : 20 = 2.6$ '
                                'g/cm³.',
                 'subject_id': 'physics',
                 'translations': {'en': {'prompt': 'A measuring cylinder holds 40 mL of water. '
                                                   'After a small stone is dropped in, the water '
                                                   'reaches 60 mL. The stone has a mass of 52 g. '
                                                   'What is its density in g/cm³? (Enter the '
                                                   'number only)',
                                         'correct_answer': '2.6'},
                                  'fr': {'prompt': "Une éprouvette graduée contient 40 mL d'eau. "
                                                   "Après y avoir plongé un petit caillou, l'eau "
                                                   'atteint 60 mL. Le caillou a une masse de 52 g. '
                                                   'Quelle est sa masse volumique en g/cm³\xa0? '
                                                   '(Saisis seulement la valeur)',
                                         'correct_answer': '2.6'},
                                  'it': {'prompt': "Un cilindro graduato contiene 40 mL d'acqua. "
                                                   "Dopo avervi immerso un sassolino, l'acqua "
                                                   'arriva a 60 mL. Il sasso ha una massa di 52 g. '
                                                   'Qual è la sua densità in g/cm³? (Inserisci '
                                                   'solo il valore)',
                                         'correct_answer': '2.6'}}},
 'kb-m-110-q1': {'prompt': 'Ein Dreieck hat die Innenwinkel 30°, 60° und 90°. Was für ein Dreieck '
                           'ist es? (nach Winkeln einteilen)',
                 'correct_answer': 'rechtwinkliges Dreieck',
                 'accepted_answers': ['rechtwinklig',
                                      'rechtwinkliges',
                                      'ein rechtwinkliges Dreieck',
                                      'rechtwinkelig',
                                      'rechtwinkeliges Dreieck'],
                 'explanation': 'Ein Dreieck mit einem Innenwinkel von 90° heisst rechtwinklig, '
                                'also ist es ein rechtwinkliges Dreieck.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A triangle has interior angles of 30°, 60° and '
                                                   '90°. What kind of triangle is it? (classify by '
                                                   'angles)',
                                         'correct_answer': 'right-angled triangle',
                                         'accepted_answers': ['right triangle',
                                                              'right-angled',
                                                              'right']},
                                  'fr': {'prompt': 'Un triangle a des angles intérieurs de 30°, '
                                                   '60° et 90°. Quel type de triangle est-ce\xa0? '
                                                   '(classer selon les angles)',
                                         'correct_answer': 'triangle rectangle',
                                         'accepted_answers': ['rectangle', 'triangle rectangle']},
                                  'it': {'prompt': 'Un triangolo ha angoli interni di 30°, 60° e '
                                                   '90°. Che tipo di triangolo è? (classifica '
                                                   'secondo gli angoli)',
                                         'correct_answer': 'triangolo rettangolo',
                                         'accepted_answers': ['rettangolo',
                                                              'triangolo rettangolo']}}},
 'kb-m-048-q1': {'prompt': 'Ein Artikel kostet im Einkauf 80 Fr. und wird für 100 Fr. verkauft. '
                           'Wie viel Prozent des Einkaufspreises beträgt der Gewinn? (in Prozent)',
                 'correct_answer': '25',
                 'accepted_answers': ['25 %', '25%', '25 Prozent'],
                 'explanation': 'Beträgt der Gewinn $p$ % des Einkaufspreises, dann gilt $80 + 80 '
                                '\\times \\frac{p}{100} = 100$, also $0.8p = 20$ und $p = 25$. '
                                'Probe: 25 % von 80 Fr. sind 20 Fr., und $80 + 20 = 100$ Fr.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'An item has a cost price of CHF 80 and is sold '
                                                   'for CHF 100. What percentage of the cost price '
                                                   'is the profit? (in percent)',
                                         'correct_answer': '25',
                                         'accepted_answers': ['25 %',
                                                              '25%',
                                                              '25 percent',
                                                              '25 per cent']},
                                  'fr': {'prompt': "Un article a un prix d'achat de 80 fr. et est "
                                                   "vendu 100 fr. Quel pourcentage du prix d'achat "
                                                   'représente le bénéfice\xa0? (en pour cent)',
                                         'correct_answer': '25',
                                         'accepted_answers': ['25 %',
                                                              '25%',
                                                              '25 pour cent',
                                                              '25 pourcent']},
                                  'it': {'prompt': "Un articolo ha un prezzo d'acquisto di 80 fr. "
                                                   'e viene venduto a 100 fr. Quale percentuale '
                                                   "del prezzo d'acquisto è il guadagno? (in "
                                                   'percento)',
                                         'correct_answer': '25',
                                         'accepted_answers': ['25 %',
                                                              '25%',
                                                              '25 percento',
                                                              '25 per cento']}}},
 'kb-zap-stoa-zap1-2026-3c-v1': {'prompt': 'Ein Velogeschäft senkt Anfang Oktober alle Preise um '
                                           '$\\frac{1}{4}$. Anfang November werden die bereits '
                                           'gesenkten Preise nochmals um $\\frac{1}{4}$ '
                                           'reduziert.\n'
                                           '\n'
                                           'Anfang Dezember werden die Preise nochmals gesenkt. '
                                           'Eine Velolampe kostete im November 120 Fr. und kostet '
                                           'im Dezember 75 Fr. Um welchen Bruchteil wurde ihr '
                                           'Preis gesenkt? Kürze so weit wie möglich.',
                                 'correct_answer': '3/8',
                                 'explanation': 'Der Preis sinkt um $120 - 75 = 45$ Fr.\n'
                                                '$\\frac{45}{120} = \\frac{3}{8}$.',
                                 'subject_id': 'mathematics',
                                 'translations': {'en': {'prompt': 'A bike shop lowers all prices '
                                                                   'by $\\frac{1}{4}$ at the '
                                                                   'beginning of October. At the '
                                                                   'beginning of November, the '
                                                                   'already reduced prices are '
                                                                   'reduced by another '
                                                                   '$\\frac{1}{4}$.\n'
                                                                   '\n'
                                                                   'At the beginning of December, '
                                                                   'the prices are lowered again. '
                                                                   'A bike light cost 120 CHF in '
                                                                   'November and costs 75 CHF in '
                                                                   'December. By what fraction was '
                                                                   'its price lowered? Reduce as '
                                                                   'far as possible.',
                                                         'correct_answer': '3/8'},
                                                  'fr': {'prompt': 'Un magasin de vélos baisse '
                                                                   'tous ses prix de '
                                                                   '$\\frac{1}{4}$ début octobre. '
                                                                   'Début novembre, les prix déjà '
                                                                   'baissés sont encore réduits de '
                                                                   '$\\frac{1}{4}$.\n'
                                                                   '\n'
                                                                   'Début décembre, les prix sont '
                                                                   'encore baissés. Une lampe de '
                                                                   'vélo coûtait 120 Fr. en '
                                                                   'novembre et coûte 75 Fr. en '
                                                                   'décembre. De quelle fraction '
                                                                   'son prix a-t-il baissé\xa0? '
                                                                   'Simplifie autant que possible.',
                                                         'correct_answer': '3/8'},
                                                  'it': {'prompt': "All'inizio di ottobre un "
                                                                   'negozio di biciclette riduce '
                                                                   'tutti i prezzi di '
                                                                   "$\\frac{1}{4}$. All'inizio di "
                                                                   'novembre i prezzi già ridotti '
                                                                   'vengono ridotti di un altro '
                                                                   '$\\frac{1}{4}$.\n'
                                                                   '\n'
                                                                   "All'inizio di dicembre i "
                                                                   'prezzi vengono ridotti ancora. '
                                                                   'Una luce per bici costava 120 '
                                                                   'Fr. a novembre e costa 75 Fr. '
                                                                   'a dicembre. Di quale frazione '
                                                                   'è stato ridotto il suo prezzo? '
                                                                   'Semplifica il più possibile.',
                                                         'correct_answer': '3/8'}}},
 'zap-bru-anteilsbruch-01': {'prompt': 'Eine Jacke kostet 135 Fr. Im Ausverkauf kostet sie 81 Fr. '
                                       'Um welchen Bruchteil des ursprünglichen Preises ist sie '
                                       'günstiger geworden? Schreibe den Anteil als Bruch, so weit '
                                       'wie möglich gekürzt (Schreibweise a/b).',
                             'correct_answer': '2/5',
                             'explanation': 'Die Jacke ist $135-81=54$ Fr. günstiger.\n'
                                            'Anteil am ursprünglichen Preis: '
                                            '$\\frac{54}{135}=\\frac{2}{5}$ (gekürzt durch $27$).',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A jacket costs 135 CHF. In the '
                                                               'sale it costs 81 CHF. By what '
                                                               'fraction of the original price has '
                                                               'it become cheaper? Give the share '
                                                               'as a fully reduced fraction '
                                                               '(written a/b).',
                                                     'correct_answer': '2/5'},
                                              'fr': {'prompt': 'Une veste coûte 135 fr. Pendant '
                                                               'les soldes, elle coûte 81 fr. De '
                                                               'quelle fraction du prix initial '
                                                               'est-elle devenue moins chère\xa0? '
                                                               'Donne la part sous forme de '
                                                               'fraction irréductible (écriture '
                                                               'a/b).',
                                                     'correct_answer': '2/5'},
                                              'it': {'prompt': 'Una giacca costa 135 fr. Durante i '
                                                               'saldi costa 81 fr. Di quale '
                                                               'frazione del prezzo iniziale è '
                                                               'diventata più economica? Scrivi la '
                                                               'parte come frazione ridotta ai '
                                                               'minimi termini (scrittura a/b).',
                                                     'correct_answer': '2/5'}}},
 'kb-m-p165-q1': {'prompt': 'Ein Blatt wird in gleich grosse Teile geteilt. 5 Teile sind angemalt, '
                            'das sind $\\frac{5}{8}$ des Blatts. In wie viele gleiche Teile wurde '
                            'das Blatt geteilt?',
                  'correct_answer': '8',
                  'accepted_answers': ['8 Teile'],
                  'explanation': 'Der Nenner gibt an, in wie viele gleiche Teile das Ganze geteilt '
                                 'wurde: Das Blatt wurde in 8 Teile geteilt.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A sheet of paper is divided into equal parts. '
                                                    '5 parts are coloured, which is $\\frac{5}{8}$ '
                                                    'of the sheet. Into how many equal parts was '
                                                    'the sheet divided?',
                                          'correct_answer': '8',
                                          'accepted_answers': ['8 parts']},
                                   'fr': {'prompt': 'Une feuille est partagée en parts égales. 5 '
                                                    'parts sont coloriées, ce qui fait '
                                                    '$\\frac{5}{8}$ de la feuille. En combien de '
                                                    'parts égales la feuille a-t-elle été '
                                                    'partagée\xa0?',
                                          'correct_answer': '8',
                                          'accepted_answers': ['8 parts']},
                                   'it': {'prompt': 'Un foglio è diviso in parti uguali. 5 parti '
                                                    'sono colorate, cioè $\\frac{5}{8}$ del '
                                                    'foglio. In quante parti uguali è stato diviso '
                                                    'il foglio?',
                                          'correct_answer': '8',
                                          'accepted_answers': ['8 parti']}}},
 'kb-m-p222-q3': {'prompt': 'Bei einer Quaderschachtel sind gegenüberliegende Flächen gleich '
                            'gross. In wie viele solche Paare gleicher Flächen lassen sich alle '
                            'Flächen der Schachtel einteilen?',
                  'correct_answer': '3',
                  'accepted_answers': ['3 Paare'],
                  'explanation': 'Ein Quader hat 6 Flächen: vorne und hinten, oben und unten, '
                                 'links und rechts. Das sind 3 Paare.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'On a cuboid box, opposite faces are the same '
                                                    'size. Into how many such pairs of equal faces '
                                                    'can all the faces of the box be grouped?',
                                          'correct_answer': '3',
                                          'accepted_answers': ['3 pairs']},
                                   'fr': {'prompt': 'Sur une boîte en forme de pavé, les faces '
                                                    'opposées ont la même taille. En combien de '
                                                    'paires de faces identiques peut-on répartir '
                                                    'toutes les faces de la boîte\xa0?',
                                          'correct_answer': '3',
                                          'accepted_answers': ['3 paires']},
                                   'it': {'prompt': 'In una scatola a forma di parallelepipedo, le '
                                                    'facce opposte hanno la stessa grandezza. In '
                                                    'quante coppie di facce uguali si possono '
                                                    'dividere tutte le facce della scatola?',
                                          'correct_answer': '3',
                                          'accepted_answers': ['3 coppie']}}},
 'kb-p-h174-q4': {'prompt': 'Ein medizinisches radioaktives Isotop hat eine Halbwertszeit von 6 h. '
                            'Nach der Injektion muss man warten, bis seine Aktivität auf '
                            '$\\frac{1}{16}$ des Anfangswerts gesunken ist. Wie viele h muss man '
                            'mindestens warten? (nur Zahl eingeben)',
                  'correct_answer': '24',
                  'accepted_answers': ['24 h'],
                  'explanation': '$\\frac{1}{16} = \\left(\\frac{1}{2}\\right)^{4}$, es braucht '
                                 'also 4 Halbwertszeiten: $4 \\times 6\\,\\text{h} = 24$ h. Die '
                                 'Aktivität ist proportional zur Zahl der noch nicht zerfallenen '
                                 'Kerne, deshalb gilt auch für sie $A = '
                                 'A_{0}\\cdot\\left(\\tfrac{1}{2}\\right)^{t/T_{1/2}}$.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A medical radioactive isotope has a half-life '
                                                    'of 6 h. After the injection, you must wait '
                                                    'until its activity has fallen to '
                                                    '$\\frac{1}{16}$ of the initial value. At '
                                                    'least how many h must you wait? (enter the '
                                                    'number only)',
                                          'correct_answer': '24'},
                                   'fr': {'prompt': 'Un isotope radioactif médical a une demi-vie '
                                                    "de 6 h. Après l'injection, il faut attendre "
                                                    'que son activité soit tombée à '
                                                    '$\\frac{1}{16}$ de sa valeur initiale. '
                                                    'Combien de h faut-il attendre au minimum\xa0? '
                                                    "(n'indique que le nombre)",
                                          'correct_answer': '24'},
                                   'it': {'prompt': 'Un isotopo radioattivo medico ha un tempo di '
                                                    "dimezzamento di 6 h. Dopo l'iniezione bisogna "
                                                    'aspettare che la sua attività sia scesa a '
                                                    '$\\frac{1}{16}$ del valore iniziale. Quante h '
                                                    'bisogna aspettare almeno? (inserisci solo il '
                                                    'numero)',
                                          'correct_answer': '24'}}},
 'kb-m-h196-q3': {'prompt': 'Wie viele Schnittpunkte haben die Ellipse '
                            '$\\frac{x^{2}}{4}+\\frac{y^{2}}{1}=1$ und die Gerade $y=1$?',
                  'correct_answer': '1',
                  'accepted_answers': ['einen', 'eins', 'ein', 'einen Schnittpunkt'],
                  'explanation': 'Für $y=1$ ist $x=0$: Es gibt nur den Schnittpunkt (0, 1), die '
                                 'Gerade berührt die Ellipse.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many intersection points do the ellipse '
                                                    '$\\frac{x^{2}}{4}+\\frac{y^{2}}{1}=1$ and the '
                                                    'line $y=1$ have?',
                                          'correct_answer': '1',
                                          'accepted_answers': ['one intersection point']},
                                   'fr': {'prompt': "Combien de points d'intersection l'ellipse "
                                                    '$\\frac{x^{2}}{4}+\\frac{y^{2}}{1}=1$ et la '
                                                    'droite $y=1$ ont-elles\xa0?',
                                          'correct_answer': '1',
                                          'accepted_answers': ["un point d'intersection"]},
                                   'it': {'prompt': "Quanti punti di intersezione hanno l'ellisse "
                                                    '$\\frac{x^{2}}{4}+\\frac{y^{2}}{1}=1$ e la '
                                                    'retta $y=1$?',
                                          'correct_answer': '1',
                                          'accepted_answers': ['un punto di intersezione']}}},
 'kb-m-h108-q3': {'prompt': 'Im Schrägbild werden Strecken parallel zur $y$-Achse auf die Hälfte '
                            'verkürzt. Eine Strecke der ursprünglichen Figur parallel zur '
                            '$y$-Achse ist im Schrägbild 3 lang. Wie lang war sie ursprünglich?',
                  'correct_answer': '6',
                  'explanation': 'Im Schrägbild ist sie halb so lang, ursprünglich also 6.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'In the oblique drawing, segments parallel to '
                                                    'the $y$-axis are shortened to half. A segment '
                                                    'of the original figure parallel to the '
                                                    '$y$-axis is 3 long in the oblique drawing. '
                                                    'How long was it originally?',
                                          'correct_answer': '6'},
                                   'fr': {'prompt': 'Dans la perspective cavalière, les segments '
                                                    "parallèles à l'axe des $y$ sont réduits de "
                                                    "moitié. Un segment de la figure d'origine "
                                                    "parallèle à l'axe des $y$ mesure 3 dans la "
                                                    'perspective cavalière. Quelle était sa '
                                                    "longueur d'origine\xa0?",
                                          'correct_answer': '6'},
                                   'it': {'prompt': 'Nel disegno in assonometria cavaliera i '
                                                    "segmenti paralleli all'asse $y$ si disegnano "
                                                    'ridotti della metà. Un segmento della figura '
                                                    "originale parallelo all'asse $y$ è lungo 3 "
                                                    'nel disegno. Quanto era lungo in origine?',
                                          'correct_answer': '6'}}},
 'kb-m-p040-q4': {'prompt': 'Ein Papierstreifen ist 1 dm lang. Du schneidest 4 cm ab. Wie viele '
                            'Zentimeter bleiben übrig?',
                  'correct_answer': '6',
                  'accepted_answers': ['6 cm', '6 Zentimeter'],
                  'explanation': '$1\\,\\text{dm} = 10$ cm. $10\\,\\text{cm} - 4\\,\\text{cm} = 6$ '
                                 'cm.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A strip of paper is 1 dm long. You cut off 4 '
                                                    'cm. How many centimetres are left?',
                                          'correct_answer': '6',
                                          'accepted_answers': ['6 centimetres']},
                                   'fr': {'prompt': 'Une bande de papier mesure 1 dm. Tu en coupes '
                                                    '4 cm. Combien de centimètres reste-t-il\xa0?',
                                          'correct_answer': '6',
                                          'accepted_answers': ['6 centimètres']},
                                   'it': {'prompt': 'Una striscia di carta è lunga 1 dm. Ne tagli '
                                                    '4 cm. Quanti centimetri restano?',
                                          'correct_answer': '6',
                                          'accepted_answers': ['6 centimetri']}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-m-p049-q4', ('en',), '30 m from the school gate'),
    ('kb-m-p049-q4', ('en',), '30 m from the gate'),
    ('kb-m-p049-q4', ('en',), '30 m north of the school gate'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)⁴, 4'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^4, 4'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^4, n=4'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_1f=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_1e=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_f=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_f1=-2'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=1 bei x=0'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=1 für x=0'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=1 at x=0'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k_max=1 bei x=0'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), '1 bei x=0'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=1'),
    ('kb-m-258-q1', ('de', 'en', 'fr', 'it'), 'k=15'),
    ('kb-m-258-q3', ('de', 'en', 'fr', 'it'), 'k=40'),
    ('kb-m-258-q4', ('de', 'en', 'fr', 'it'), 'k=65'),
    ('kb-m-098-q4', ('de', 'en', 'fr', 'it'), 'p=80'),
    ('kb-m-098-q4', ('de', 'en', 'fr', 'it'), 'p_min=80'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), 'f=3 bei x=1'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), 'f=3 bei x=-1'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), 'y=3 bei x=1'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), 'f(1)=3'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), '3 bei x=1'),
    ('kb-m-h225-q3', ('de', 'en', 'fr', 'it'), 'f=-2 bei x=1'),
    ('kb-m-h225-q3', ('de', 'en', 'fr', 'it'), 'y=-2 bei x=1'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'f=-3 bei x=2'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'y=-3 bei x=2'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h(1)=32'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h(1)=22+20·sin(30°)=32'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h=32'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h(1)=32 m'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y(40)=15'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y=15 bei x=40'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y=15'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y=15 für x=40'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y(40)=600:40=15'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), 'G(5)=1125'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), 'P(5)=1125'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), 'G=1125'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A,B)=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A;B)=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A, B)=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(B,A)=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), '|AB|=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A,B)=√49=7'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|5+12i|=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|5+12i|=√169=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|z1+z2|=|5+12i|=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|z1+z2|=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|5+12i|=√(5²+12²)=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|z_1+z_2|=|5+12i|=√169=13'),
    ('kb-m-289-q4', ('de', 'en', 'fr', 'it'), 'P(gleiche Farbe)=5/9'),
    ('kb-m-289-q4', ('de', 'en', 'fr', 'it'), 'P(gleich)=5/9'),
    ('kb-m-289-q4', ('de', 'en', 'fr', 'it'), 'P(Lea)=5/9'),
    ('kb-m-289-q4', ('en',), 'P(same colour)=5/9'),
    ('kb-m-289-q4', ('en',), 'P(same color)=5/9'),
    ('kb-m-289-q4', ('en',), 'P(same)=5/9'),
    ('kb-m-289-q4', ('fr',), 'P(même couleur)=5/9'),
    ('kb-m-289-q4', ('it',), 'P(stesso colore)=5/9'),
    ('kb-m-311-q4', ('de', 'en', 'fr', 'it'), 'P(gerade Zahl)=1/3'),
    ('kb-m-311-q4', ('de', 'en', 'fr', 'it'), 'P(gerade)=1/3'),
    ('kb-m-311-q4', ('en',), 'P(even number)=1/3'),
    ('kb-m-311-q4', ('en',), 'P(even)=1/3'),
    ('kb-m-311-q4', ('fr',), 'P(nombre pair)=1/3'),
    ('kb-m-311-q4', ('it',), 'P(numero pari)=1/3'),
    ('kb-m-312-q2', ('de', 'en', 'fr', 'it'), 'P(einwandfrei)=0.98'),
    ('kb-m-312-q2', ('de', 'en', 'fr', 'it'), 'P(einwandfreie Produkte)=0.98'),
    ('kb-m-312-q2', ('de', 'en', 'fr', 'it'), 'P(einwandfreies Produkt)=0.98'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'U_DEF=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'U(DEF)=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'P_DEF=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'U=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'U_DEF=30 cm'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'U(△DEF)=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'P(DEF)=30'),
    ('kb-m-271-q4', ('de', 'en', 'fr', 'it'), 'U_DEF=18'),
    ('kb-m-271-q4', ('de', 'en', 'fr', 'it'), 'U(DEF)=18'),
    ('kb-m-271-q4', ('de', 'en', 'fr', 'it'), 'P_DEF=18'),
    ('kb-m-072-q4', ('de', 'en', 'fr', 'it'), 'U_DEF=18'),
    ('kb-m-072-q4', ('de', 'en', 'fr', 'it'), 'U(DEF)=18'),
    ('kb-m-072-q4', ('de', 'en', 'fr', 'it'), 'P_DEF=18'),
    ('kb-m-h078-q2', ('de', 'en', 'fr', 'it'), 'y_min=2'),
    ('kb-m-h078-q2', ('de', 'en', 'fr', 'it'), 'y=2'),
    ('kb-m-195-q3', ('de', 'en', 'fr', 'it'), 'x_min=3'),
    ('kb-m-195-q3', ('de', 'en', 'fr', 'it'), 'x=3'),
    ('kb-m-242-q4', ('de', 'en', 'fr', 'it'), 'v_min=15'),
    ('kb-m-242-q4', ('de', 'en', 'fr', 'it'), 'v=15'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k_max=1'),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), 'x_S=3'),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), 'x_min=3'),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), 'x=3'),
    ('kb-m-h194-q2', ('de', 'en', 'fr', 'it'), 'x_min=0'),
    ('kb-m-h224-q3', ('de', 'en', 'fr', 'it'), 'x_max=3'),
    ('kb-m-268-q3', ('de', 'en', 'fr', 'it'), '(x-y)/(x+y)=-1/7'),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0; x=2"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4; 2x-4=0; x=2"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), '2x-4=0; x=2'),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0, x=2"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0 => x=2"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0; 2x=4; x=2"),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-6=0; x=3"),
    ('kb-m-h224-q3', ('de', 'en', 'fr', 'it'), "f'(x)=-2x+6=0; x=3"),
    ('kb-m-h229-q1', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-3=0; x=1; f(1)=-1"),
    ('kb-m-h229-q1', ('de', 'en', 'fr', 'it'), "f'(x)=3x^2-3=0; x=1; f(1)=1-3+1=-1"),
    ('kb-m-h225-q2', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-3=0; x=-1; f(-1)=2"),
    ('kb-m-h225-q3', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-3=0; x=1; f(1)=-2"),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0; x=2; f(2)=-3"),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√2·√8=4'),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√2·√8=√16=4'),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√(2·8)=√16=4'),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√2×√8=√16=4'),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√2·√8=√(2·8)=4'),
    ('kb-m-170-q1', ('de', 'en', 'fr', 'it'), '√12:√3=2'),
    ('kb-m-170-q1', ('de', 'en', 'fr', 'it'), '√12:√3=√4=2'),
    ('kb-m-170-q1', ('de', 'en', 'fr', 'it'), '√12/√3=2'),
    ('kb-m-170-q1', ('de', 'en', 'fr', 'it'), '√12/√3=√4=2'),
    ('kb-m-310-q1', ('de', 'en', 'fr', 'it'), '2/3·2/3=4/9; 2/3·1/2=2/6=1/3'),
    ('kb-m-310-q1', ('de', 'en', 'fr', 'it'), '2/3·2/3=4/9; 2/3·1/2=1/3'),
    ('kb-p-027-q2', ('de', 'en', 'fr', 'it'), '60-40=20 also 52:20=2.6'),
    ('kb-p-027-q2', ('de', 'en', 'fr', 'it'), '60-40=20; also 52:20=2.6'),
    ('kb-p-027-q2', ('de', 'en', 'fr', 'it'), '60-40=20 und 52:20=2.6'),
    ('kb-p-027-q2', ('de', 'en', 'fr', 'it'), '60-40=20, also 52:20=2.6'),
    ('kb-p-027-q2', ('en',), '60-40=20 so 52:20=2.6'),
    ('kb-p-027-q2', ('en',), '60-40=20; so 52:20=2.6'),
    ('kb-p-027-q2', ('fr',), '60-40=20 donc 52:20=2.6'),
    ('kb-p-027-q2', ('it',), '60-40=20 quindi 52:20=2.6'),
    ('kb-m-110-q1', ('en',), 'right angle triangle'),
    ('kb-m-110-q1', ('en',), 'right-angle triangle'),
    ('kb-m-110-q1', ('en',), 'right-angled triangle'),
    ('kb-m-110-q1', ('en',), 'a right angle triangle'),
    ('kb-m-110-q1', ('en',), 'right triangle'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25% des Einkaufspreises'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25% vom Einkaufspreis'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25% Gewinn'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25%'),
    ('kb-m-048-q1', ('en',), '25% of the cost price'),
    ('kb-m-048-q1', ('en',), '25% profit'),
    ('kb-m-048-q1', ('fr',), "25% du prix d'achat"),
    ('kb-m-048-q1', ('fr',), '25% de bénéfice'),
    ('kb-m-048-q1', ('it',), "25% del prezzo d'acquisto"),
    ('kb-m-048-q1', ('it',), '25% di guadagno'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), '1125 Fr. Gewinn'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), '1125 Fr. Tagesgewinn'),
    ('kb-m-267-q4', ('en',), '1125 CHF profit'),
    ('kb-m-267-q4', ('en',), '1125 francs profit'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('de', 'en', 'fr', 'it'), '3/8 des Preises'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('de', 'en', 'fr', 'it'), 'um 3/8 des Preises'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('de', 'en', 'fr', 'it'), 'um 3/8'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('en',), '3/8 of the price'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('en',), 'by 3/8 of the price'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('en',), 'by 3/8'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('fr',), '3/8 du prix'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('fr',), 'de 3/8 du prix'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('it',), '3/8 del prezzo'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('it',), 'di 3/8 del prezzo'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), '2/5 des Preises'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), '2/5 des ursprünglichen Preises'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), 'um 2/5 des Preises'),
    ('zap-bru-anteilsbruch-01', ('en',), '2/5 of the price'),
    ('zap-bru-anteilsbruch-01', ('en',), '2/5 of the original price'),
    ('kb-m-p165-q1', ('en',), 'into 8 parts'),
    ('kb-m-p165-q1', ('en',), 'into 8 equal parts'),
    ('kb-m-p165-q1', ('en',), 'in 8 parts'),
    ('kb-m-p165-q1', ('en',), 'into 8'),
    ('kb-m-p165-q1', ('en',), '8 equal parts'),
    ('kb-m-p222-q3', ('en',), 'into 3 pairs'),
    ('kb-m-p222-q3', ('en',), '3 pairs'),
    ('kb-m-p222-q3', ('en',), 'into 3'),
    ('kb-p-h174-q4', ('de', 'en', 'fr', 'it'), '24 Stunden lang'),
    ('kb-p-h174-q4', ('de', 'en', 'fr', 'it'), 'mindestens 24 h'),
    ('kb-p-h174-q4', ('de', 'en', 'fr', 'it'), '24 h'),
    ('kb-p-h174-q4', ('en',), 'for 24 hours'),
    ('kb-p-h174-q4', ('en',), 'for at least 24 hours'),
    ('kb-p-h174-q4', ('en',), 'at least 24 hours'),
    ('kb-p-h174-q4', ('fr',), 'pendant 24 heures'),
    ('kb-p-h174-q4', ('fr',), '24 h au minimum'),
    ('kb-p-h174-q4', ('fr',), 'au minimum 24 h'),
    ('kb-p-h174-q4', ('fr',), '24 heures au minimum'),
    ('kb-p-h174-q4', ('it',), 'per 24 ore'),
    ('kb-p-h174-q4', ('it',), '24 h al minimo'),
    ('kb-p-h174-q4', ('it',), 'almeno 24 ore'),
    ('kb-m-h196-q3', ('de', 'en', 'fr', 'it'), '1 gemeinsamer Punkt'),
    ('kb-m-h196-q3', ('de', 'en', 'fr', 'it'), '1 Schnittpunkt'),
    ('kb-m-h196-q3', ('de', 'en', 'fr', 'it'), 'ein gemeinsamer Punkt'),
    ('kb-m-h196-q3', ('en',), '1 point of intersection'),
    ('kb-m-h196-q3', ('en',), '1 common point'),
    ('kb-m-h196-q3', ('en',), '1 point'),
    ('kb-m-h196-q3', ('en',), '1 intersection point'),
    ('kb-m-h196-q3', ('en',), 'one point of intersection'),
    ('kb-m-h196-q3', ('fr',), '1 point commun'),
    ('kb-m-h196-q3', ('fr',), "1 point d'intersection"),
    ('kb-m-h196-q3', ('fr',), 'un point commun'),
    ('kb-m-h196-q3', ('it',), '1 punto in comune'),
    ('kb-m-h196-q3', ('it',), "1 punto d'intersezione"),
    ('kb-m-h196-q3', ('it',), 'un punto in comune'),
    ('kb-m-h108-q3', ('de', 'en', 'fr', 'it'), '6 lang'),
    ('kb-m-h108-q3', ('en',), '6 long'),
    ('kb-m-h108-q3', ('fr',), '6 de long'),
    ('kb-m-h108-q3', ('it',), '6 di lunghezza'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), '32 m hoch'),
    ('kb-m-h078-q3', ('en',), '32 m high'),
    ('kb-m-h078-q3', ('en',), '32 metres high'),
    ('kb-m-h078-q3', ('fr',), '32 m de haut'),
    ('kb-m-p040-q4', ('de', 'en', 'fr', 'it'), '6 cm Papier'),
    ('kb-m-p040-q4', ('de', 'en', 'fr', 'it'), '6 cm'),
    ('kb-m-p040-q4', ('de', 'en', 'fr', 'it'), '6 cm Papierstreifen'),
    ('kb-m-p040-q4', ('en',), '6 cm of paper'),
    ('kb-m-p040-q4', ('en',), '6 cm of the strip'),
    ('kb-m-p040-q4', ('fr',), '6 cm de papier'),
    ('kb-m-p040-q4', ('it',), '6 cm di carta'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), '32 m über dem Boden'),
    ('kb-m-h078-q3', ('en',), '32 m above the ground'),
    ('kb-m-h078-q3', ('fr',), '32 m au-dessus du sol'),
    ('kb-m-h078-q3', ('fr',), 'à 32 m du sol'),
    ('kb-m-h078-q3', ('fr',), '32 m du sol'),
    ('kb-m-h078-q3', ('it',), '32 m sopra il suolo'),
    ('kb-m-h078-q3', ('it',), '32 m dal suolo'),
    ('kb-m-h078-q3', ('it',), 'a 32 m dal suolo'),
]

WRONG = [
    ('kb-m-p049-q4', ('en',), '30 m from the house'),
    ('kb-m-p049-q4', ('en',), '30 m south of the school gate'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^5, 4'),
    ('kb-m-019-q4', ('de', 'en', 'fr', 'it'), '(-3)^4, 5'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_2f=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_2e=-2'),
    ('kb-p-h096-q3', ('de', 'en', 'fr', 'it'), 'v_1i=-2'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=1 bei x=1'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=1 bei x=5'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), '1 bei x=1'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=1 für x=1'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k=2 bei x=0'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k_max=1 bei x=1'),
    ('kb-m-258-q1', ('de', 'en', 'fr', 'it'), 'k=15 bei x=15'),
    ('kb-m-258-q3', ('de', 'en', 'fr', 'it'), 'k=40 bei x=40'),
    ('kb-m-258-q4', ('de', 'en', 'fr', 'it'), 'k=65 bei x=65'),
    ('kb-m-098-q4', ('de', 'en', 'fr', 'it'), 'p=80 bei x=80'),
    ('kb-m-098-q4', ('de', 'en', 'fr', 'it'), 'p_max=80'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), 'f=3 bei x=3'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), 'y=3 bei x=3'),
    ('kb-m-h227-q3', ('de', 'en', 'fr', 'it'), 'y=3 bei x=0'),
    ('kb-m-h225-q3', ('de', 'en', 'fr', 'it'), 'f=-2 bei x=-2'),
    ('kb-m-h225-q3', ('de', 'en', 'fr', 'it'), 'y=-2 bei x=0'),
    ('kb-m-h225-q3', ('de', 'en', 'fr', 'it'), 'y=-2 bei x=2'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'f=-3 bei x=-3'),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), 'y=-3 bei x=1'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h(2)=32'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h(1)=33'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h(12)=32'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), 'h(32)=1'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y(15)=40'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y(30)=15'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y=15 bei x=15'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y=15 bei x=30'),
    ('kb-m-242-q2', ('de', 'en', 'fr', 'it'), 'y(600)=15'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), 'G(4)=1125'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), 'G(5)=1120'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), 'G(10)=1125'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), 'G(1)=1125'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A,C)=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A,A)=7'),
    ('kb-m-h154-q1', ('de', 'en', 'fr', 'it'), 'd(A,B)=8'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|5+11i|=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|5+12i|=14'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|z1+z2|=|5+11i|=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|5+12i|=√168=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|12+5i|=13'),
    ('kb-m-h101-q1', ('de', 'en', 'fr', 'it'), '|z1-z2|=|5+12i|=13'),
    ('kb-m-289-q4', ('de', 'en', 'fr', 'it'), 'P(verschiedene Farbe)=5/9'),
    ('kb-m-289-q4', ('de', 'en', 'fr', 'it'), 'P(verschieden)=5/9'),
    ('kb-m-289-q4', ('de', 'en', 'fr', 'it'), 'P(Noah)=5/9'),
    ('kb-m-289-q4', ('de', 'en', 'fr', 'it'), 'P(rot)=5/9'),
    ('kb-m-289-q4', ('en',), 'P(different colours)=5/9'),
    ('kb-m-289-q4', ('en',), 'P(different)=5/9'),
    ('kb-m-289-q4', ('fr',), 'P(couleurs différentes)=5/9'),
    ('kb-m-289-q4', ('it',), 'P(colori diversi)=5/9'),
    ('kb-m-311-q4', ('de', 'en', 'fr', 'it'), 'P(ungerade Zahl)=1/3'),
    ('kb-m-311-q4', ('de', 'en', 'fr', 'it'), 'P(ungerade)=1/3'),
    ('kb-m-311-q4', ('de', 'en', 'fr', 'it'), 'P(gerade Zahl)=2/3'),
    ('kb-m-311-q4', ('en',), 'P(odd number)=1/3'),
    ('kb-m-311-q4', ('fr',), 'P(nombre impair)=1/3'),
    ('kb-m-311-q4', ('it',), 'P(numero dispari)=1/3'),
    ('kb-m-312-q2', ('de', 'en', 'fr', 'it'), 'P(defekt)=0.98'),
    ('kb-m-312-q2', ('de', 'en', 'fr', 'it'), 'P(nicht einwandfrei)=0.98'),
    ('kb-m-312-q2', ('de', 'en', 'fr', 'it'), 'P(fehlerhaft)=0.98'),
    ('kb-m-312-q2', ('de', 'en', 'fr', 'it'), 'P(einwandfrei)=0.97'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'U_ABC=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'U(ABC)=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'P_ABC=30'),
    ('kb-m-272-q5', ('de', 'en', 'fr', 'it'), 'A_DEF=30'),
    ('kb-m-271-q4', ('de', 'en', 'fr', 'it'), 'U_ABC=18'),
    ('kb-m-271-q4', ('de', 'en', 'fr', 'it'), 'A_DEF=18'),
    ('kb-m-072-q4', ('de', 'en', 'fr', 'it'), 'U_ABD=18'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'U_ABD=2'),
    ('kb-m-113-q4', ('de', 'en', 'fr', 'it'), 'U_ACD=2'),
    ('kb-m-128-q5', ('de', 'en', 'fr', 'it'), 'U_ABC=27'),
    ('kb-m-121-q4', ('de', 'en', 'fr', 'it'), 'U_DEF=5'),
    ('kb-m-276-q5', ('de', 'en', 'fr', 'it'), 'U_ABC=15'),
    ('kb-m-h078-q2', ('de', 'en', 'fr', 'it'), 'y_max=2'),
    ('kb-m-195-q3', ('de', 'en', 'fr', 'it'), 'x_max=3'),
    ('kb-m-195-q3', ('de', 'en', 'fr', 'it'), 'y_min=3'),
    ('kb-m-242-q4', ('de', 'en', 'fr', 'it'), 'v_max=15'),
    ('kb-m-242-q4', ('de', 'en', 'fr', 'it'), 't_min=15'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'k_min=1'),
    ('kb-m-h025-q1', ('de', 'en', 'fr', 'it'), 'x_max=1'),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), 'y_S=3'),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), 'y_min=3'),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), 'x_max=3'),
    ('kb-m-h194-q2', ('de', 'en', 'fr', 'it'), 'x_max=0'),
    ('kb-m-h194-q2', ('de', 'en', 'fr', 'it'), 'y_min=0'),
    ('kb-m-h224-q3', ('de', 'en', 'fr', 'it'), 'x_min=3'),
    ('kb-m-h224-q3', ('de', 'en', 'fr', 'it'), 'y_max=3'),
    ('kb-m-268-q3', ('de', 'en', 'fr', 'it'), '(x+y)/(x-y)=-1/7'),
    ('kb-m-268-q3', ('de', 'en', 'fr', 'it'), '(x-y)/(x+y)=1/7'),
    ('kb-m-268-q3', ('de', 'en', 'fr', 'it'), '(y-x)/(x+y)=-1/7'),
    ('kb-m-268-q3', ('de', 'en', 'fr', 'it'), 'x-y=-1/7'),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0; x=3"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-5=0; x=2"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-5; 2x-5=0; x=2"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4; 2x-5=0; x=2"),
    ('kb-m-h225-q1', ('de', 'en', 'fr', 'it'), "f'(x)=3x-6=0; x=2"),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-6=0; x=2"),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), "f'(x)=2x-5=0; x=3"),
    ('kb-m-h033-q1', ('de', 'en', 'fr', 'it'), "f'(x)=4x-12=0; x=3"),
    ('kb-m-h224-q3', ('de', 'en', 'fr', 'it'), "f'(x)=2x-6=0; x=3"),
    ('kb-m-h224-q3', ('de', 'en', 'fr', 'it'), "f'(x)=-2x+6=0; x=-3"),
    ('kb-m-h229-q1', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-3=0; x=2; f(2)=-1"),
    ('kb-m-h229-q1', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-4=0; x=1; f(1)=-1"),
    ('kb-m-h229-q1', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-3=0; x=-1; f(-1)=-1"),
    ('kb-m-h225-q2', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-3=0; x=1; f(1)=2"),
    ('kb-m-h225-q3', ('de', 'en', 'fr', 'it'), "f'(x)=3x²-3=0; x=1; f(1)=2"),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0; x=3; f(3)=-3"),
    ('kb-m-h226-q2', ('de', 'en', 'fr', 'it'), "f'(x)=2x-4=0; x=2"),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√2·√8=√15=4'),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√2·√6=4'),
    ('kb-m-169-q1', ('de', 'en', 'fr', 'it'), '√2·√8=√16=5'),
    ('kb-m-170-q1', ('de', 'en', 'fr', 'it'), '√12:√3=√5=2'),
    ('kb-m-170-q1', ('de', 'en', 'fr', 'it'), '√12:√4=2'),
    ('kb-m-170-q1', ('de', 'en', 'fr', 'it'), '√12:√3=3'),
    ('kb-m-310-q1', ('de', 'en', 'fr', 'it'), '2/3·2/3=4/9; 2/3·1/2=2/6=1/4'),
    ('kb-m-310-q1', ('de', 'en', 'fr', 'it'), '2/3·2/3=4/9; 2/3·1/2=2/5=1/3'),
    ('kb-m-310-q1', ('de', 'en', 'fr', 'it'), '2/3·1/2=2/6=1/3; 2/3·2/3=4/9'),
    ('kb-p-027-q2', ('de', 'en', 'fr', 'it'), '60-40=20 also 52:20=2.7'),
    ('kb-p-027-q2', ('de', 'en', 'fr', 'it'), '60-40=21 also 52:20=2.6'),
    ('kb-p-027-q2', ('de', 'en', 'fr', 'it'), '60-40=20 also 52:21=2.6'),
    ('kb-p-027-q2', ('en',), '60-40=20 so 52:20=2.7'),
    ('kb-m-110-q1', ('en',), 'acute angle triangle'),
    ('kb-m-110-q1', ('en',), 'right angle'),
    ('kb-m-110-q1', ('en',), 'obtuse angle triangle'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25% des Verkaufspreises'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25% vom Verkaufspreis'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25% Verlust'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '24% Gewinn'),
    ('kb-m-048-q1', ('de', 'en', 'fr', 'it'), '25 Fr. Gewinn'),
    ('kb-m-048-q1', ('en',), '25% of the selling price'),
    ('kb-m-048-q1', ('en',), '25% loss'),
    ('kb-m-048-q1', ('en',), '25% of the profit'),
    ('kb-m-048-q1', ('fr',), '25% du prix de vente'),
    ('kb-m-048-q1', ('fr',), '25% de perte'),
    ('kb-m-048-q1', ('fr',), '25% du bénéfice'),
    ('kb-m-048-q1', ('it',), '25% del prezzo di vendita'),
    ('kb-m-048-q1', ('it',), '25% di perdita'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), '1125 Fr. Verlust'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), '1125 Fr. Umsatz'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), '1120 Fr. Gewinn'),
    ('kb-m-267-q4', ('de', 'en', 'fr', 'it'), '1125 Gewinn pro Woche'),
    ('kb-m-267-q4', ('en',), '1125 francs loss'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('de', 'en', 'fr', 'it'), '5/8 des Preises'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('de', 'en', 'fr', 'it'), '3/8 des Gewinns'),
    ('kb-zap-stoa-zap1-2026-3c-v1', ('en',), '5/8 of the price'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), '3/5 des Preises'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), '2/5 des Ausverkaufspreises'),
    ('zap-bru-anteilsbruch-01', ('de', 'en', 'fr', 'it'), '2/5 des neuen Preises'),
    ('zap-bru-anteilsbruch-01', ('en',), '2/5 of the sale price'),
    ('zap-bru-anteilsbruch-01', ('en',), '3/5 of the price'),
    ('kb-m-p165-q1', ('en',), 'into 7 parts'),
    ('kb-m-p165-q1', ('en',), 'into 8 sheets'),
    ('kb-m-p222-q3', ('en',), 'into 3 faces'),
    ('kb-m-p222-q3', ('en',), 'into 4 pairs'),
    ('kb-p-h174-q4', ('de', 'en', 'fr', 'it'), '12 Stunden lang'),
    ('kb-p-h174-q4', ('de', 'en', 'fr', 'it'), '24 Tage lang'),
    ('kb-p-h174-q4', ('de', 'en', 'fr', 'it'), 'höchstens 24 h'),
    ('kb-p-h174-q4', ('en',), 'for 12 hours'),
    ('kb-p-h174-q4', ('en',), 'for 24 days'),
    ('kb-p-h174-q4', ('fr',), '24 h au maximum'),
    ('kb-p-h174-q4', ('fr',), 'pendant 24 jours'),
    ('kb-p-h174-q4', ('it',), '24 h al massimo'),
    ('kb-p-h174-q4', ('it',), 'per 24 giorni'),
    ('kb-m-h196-q3', ('de', 'en', 'fr', 'it'), '1 Tangente'),
    ('kb-m-h196-q3', ('de', 'en', 'fr', 'it'), '2 gemeinsame Punkte'),
    ('kb-m-h196-q3', ('de', 'en', 'fr', 'it'), '1 gemeinsame Tangente'),
    ('kb-m-h196-q3', ('en',), '1 tangent'),
    ('kb-m-h196-q3', ('en',), '2 points of intersection'),
    ('kb-m-h196-q3', ('fr',), '1 tangente'),
    ('kb-m-h196-q3', ('fr',), '2 points communs'),
    ('kb-m-h196-q3', ('it',), '1 tangente'),
    ('kb-m-h196-q3', ('it',), '2 punti in comune'),
    ('kb-m-h108-q3', ('de', 'en', 'fr', 'it'), '6 breit'),
    ('kb-m-h108-q3', ('de', 'en', 'fr', 'it'), '6 hoch'),
    ('kb-m-h108-q3', ('de', 'en', 'fr', 'it'), '5 lang'),
    ('kb-m-h108-q3', ('en',), '6 wide'),
    ('kb-m-h108-q3', ('fr',), '6 de large'),
    ('kb-m-h108-q3', ('it',), '6 di larghezza'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), '32 m lang'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), '32 m tief'),
    ('kb-m-h078-q3', ('en',), '32 m long'),
    ('kb-m-h078-q3', ('fr',), '32 m de long'),
    ('kb-m-p040-q4', ('de', 'en', 'fr', 'it'), '6 cm Band'),
    ('kb-m-p040-q4', ('de', 'en', 'fr', 'it'), '6 cm Stoff'),
    ('kb-m-p040-q4', ('de', 'en', 'fr', 'it'), '4 cm Papier'),
    ('kb-m-p040-q4', ('en',), '6 cm of ribbon'),
    ('kb-m-p040-q4', ('fr',), '6 cm de ruban'),
    ('kb-m-p040-q4', ('it',), '6 cm di nastro'),
    ('kb-m-h078-q3', ('de', 'en', 'fr', 'it'), '32 m unter dem Boden'),
    ('kb-m-h078-q3', ('en',), '32 m below the ground'),
    ('kb-m-h078-q3', ('fr',), '32 m au-dessous du sol'),
    ('kb-m-h078-q3', ('fr',), '32 m sous le sol'),
    ('kb-m-h078-q3', ('it',), '32 m sotto il suolo'),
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
        "k=1 bei x=" + "9" * 400,
        "h(1)=" + "1+" * 400 + "31=32",
        "|5+12i|" * 60 + "=13",
        "|5+12i|=" + "√(" * 200 + "169" + ")" * 200 + "=13",
        "f'(x)=" + "2x-4=" * 60 + "0; x=2",
        "f'(x)=2x^999999999-4=0; x=2",
        "f'(x)=2x-4; x=7",
        "√2·√8" + "=4" * 200,
        "2/3·2/3=4/9; " * 100 + "2/3·1/2=1/3",
        "G(9999999999999999999999)=1125",
        "25% " + "vom " * 200 + "Einkaufspreis",
        "P(" + "gerade " * 200 + "Zahl)=1/3",
        "into 8" + " equal" * 200 + " parts",
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

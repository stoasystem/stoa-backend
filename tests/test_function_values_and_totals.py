"""The value of a function by its name and place, an integral as `F(b)-F(a)`, the letter a question
asks for, the net force and its work, and `insgesamt` after a number (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-p085-q3': {'prompt': 'In der Ausleihstatistik der Schulbibliothek steht für das erste Halbjahr: '
                            'Geschichtenbücher 46, Sachbücher 35. Wie viele Bücher wurden im ersten Halbjahr '
                            'insgesamt ausgeliehen?',
                  'correct_answer': '81',
                  'accepted_answers': ['81 Bücher'],
                  'explanation': 'Die beiden Werte der Tabelle zusammenzählen: $46 + 35 = 81$ Bücher.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "The school library's lending table for the first half "
                                                    'of the year shows: storybooks 46, non-fiction books 35. '
                                                    'How many books were lent out altogether in the first '
                                                    'half of the year?'},
                                   'fr': {'prompt': 'Le tableau des prêts de la bibliothèque scolaire '
                                                    'indique pour le premier semestre\xa0: livres '
                                                    "d'histoires 46, documentaires 35. Combien de livres "
                                                    'a-t-on prêtés en tout au premier semestre\xa0?'},
                                   'it': {'prompt': 'La tabella dei prestiti della biblioteca scolastica '
                                                    'indica per il primo semestre: libri di racconti 46, '
                                                    'libri di divulgazione 35. Quanti libri sono stati '
                                                    'prestati in tutto nel primo semestre?'}}},
 'kb-m-h277-q10': {'prompt': 'Für $x$ hergestellte Lampen betragen die Gesamtkosten $K(x)$ Franken. Es ist '
                             "$K'(x)=3x^{2}-12x+20$, und die Fixkosten (Kosten bei $x=0$) sind 50 Franken. "
                             'Wie viele Franken kosten 10 Lampen insgesamt?',
                   'correct_answer': '650',
                   'explanation': '$K(x)=x^{3}-6x^{2}+20x+C$ mit $K(0)=50$, also $C=50$. '
                                  '$K(10)=1000-600+200+50=650$.',
                   'subject_id': 'mathematics',
                   'translations': {'en': {'prompt': 'The total cost of making $x$ lamps is $K(x)$ francs. '
                                                     "$K'(x)=3x^{2}-12x+20$, and the fixed costs (cost at "
                                                     '$x=0$) are 50 francs. How many francs do 10 lamps cost '
                                                     'in total?'},
                                    'fr': {'prompt': 'Le coût total de fabrication de $x$ lampes est de '
                                                     "$K(x)$ francs. On a $K'(x)=3x^{2}-12x+20$ et les coûts "
                                                     'fixes (coût pour $x=0$) sont de 50 francs. Combien de '
                                                     'francs coûtent 10 lampes en tout\xa0?'},
                                    'it': {'prompt': 'Il costo totale per produrre $x$ lampade è di $K(x)$ '
                                                     "franchi. Vale $K'(x)=3x^{2}-12x+20$ e i costi fissi "
                                                     '(costo per $x=0$) sono 50 franchi. Quanti franchi '
                                                     'costano in tutto 10 lampade?'}}},
 'kb-m-h277-q9': {'prompt': 'Ein Bambusspross ist 5 cm hoch. Danach wächst er mit der Geschwindigkeit '
                            "$h'(t)=0.6t$ cm pro Tag ($t$ in Tagen). Wie viele cm hoch ist er nach 10 Tagen?",
                  'correct_answer': '35',
                  'explanation': '$h(t)=0.3t^{2}+C$ mit $h(0)=5$, also $C=5$. $h(10)=30+5=35$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A bamboo shoot is 5 cm tall. From then on it grows at a '
                                                    "rate of $h'(t)=0.6t$ cm per day ($t$ in days). How many "
                                                    'cm tall is it after 10 days?'},
                                   'fr': {'prompt': 'Une pousse de bambou mesure 5 cm. Ensuite, elle grandit '
                                                    "à la vitesse $h'(t)=0.6t$ cm par jour ($t$ en jours). "
                                                    'Combien de cm mesure-t-elle après 10 jours\xa0?'},
                                   'it': {'prompt': 'Un germoglio di bambù è alto 5 cm. Da quel momento '
                                                    "cresce con velocità $h'(t)=0.6t$ cm al giorno ($t$ in "
                                                    'giorni). Quanti cm è alto dopo 10 giorni?'}}},
 'kb-m-p175-q2': {'prompt': 'Das Liniendiagramm zeigt die Temperaturen eines Tages an einem Ort. Um wie '
                            'viele Grad Celsius ist die Temperatur von 8 Uhr bis 12 Uhr gestiegen?',
                  'correct_answer': '6',
                  'accepted_answers': ['6 °C', '6°C', '6 Grad', '6°', '6 Grad Celsius'],
                  'explanation': 'Die steigende Linie zeigt, dass die Temperatur zunimmt, und zwar um $18 - '
                                 '12 = 6$ (Grad Celsius).',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "The line graph shows one day's temperatures at a place. "
                                                    'By how many degrees Celsius did the temperature rise '
                                                    'from 8:00 to 12:00?'},
                                   'fr': {'prompt': "Le graphique en ligne montre les températures d'une "
                                                    'journée en un lieu. De combien de degrés Celsius la '
                                                    'température a-t-elle augmenté entre 8 h et 12 h\xa0?'},
                                   'it': {'prompt': 'Il grafico a linee mostra le temperature di una '
                                                    'giornata in una località. Di quanti gradi Celsius è '
                                                    'aumentata la temperatura dalle 8 alle 12?'}}},
 'kb-m-024-q3': {'prompt': 'Rechne die Binärzahl 1101 in eine Zahl im Zehnersystem um.',
                 'correct_answer': '13',
                 'explanation': '1101 (binär) $= 1\\times 2^{3} + 1\\times 2^{2} + 0\\times 2 + 1 = 8 + 4 + '
                                '0 + 1 = 13$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Convert the binary number 1101 to a number in base 10.'},
                                  'fr': {'prompt': 'Convertis le nombre binaire 1101 en nombre en base 10.'},
                                  'it': {'prompt': 'Converti il numero binario 1101 in un numero in base '
                                                   '10.'}}},
 'kb-m-h276-q2': {'prompt': 'Ein Rechteck liegt mit zwei Seiten auf den Koordinatenachsen. Die Ecke $P$ '
                            'liegt auf der Geraden $y=8-2x$ im ersten Quadranten (siehe Abbildung). Wie '
                            'gross ist der Flächeninhalt des Rechtecks höchstens?',
                  'correct_answer': '8',
                  'explanation': "$A(x)=x\\cdot(8-2x)=8x-2x^{2}$, $A'(x)=8-4x=0$ ergibt $x=2$. Dort wechselt "
                                 "$A'$ von positiv zu negativ. $A(2)=2\\cdot 4=8$.",
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A rectangle has two sides on the coordinate axes. Its '
                                                    'corner $P$ lies on the line $y=8-2x$ in the first '
                                                    'quadrant (see figure). What is the largest possible '
                                                    'area of the rectangle?'},
                                   'fr': {'prompt': 'Un rectangle a deux côtés sur les axes de coordonnées. '
                                                    'Son sommet $P$ est sur la droite $y=8-2x$ dans le '
                                                    "premier quadrant (voir figure). Quelle est l'aire "
                                                    'maximale du rectangle\xa0?'},
                                   'it': {'prompt': 'Un rettangolo ha due lati sugli assi cartesiani. Il '
                                                    'vertice $P$ si trova sulla retta $y=8-2x$ nel primo '
                                                    "quadrante (vedi figura). Qual è l'area massima del "
                                                    'rettangolo?'}}},
 'kb-m-h276-q5': {'prompt': 'Aus einem quadratischen Karton mit 12 cm Seitenlänge schneidest du an jeder '
                            'Ecke ein gleich grosses Quadrat mit der Seitenlänge $x$ weg und faltest den '
                            'Rest zu einer oben offenen Schachtel. Wie viele cm³ fasst die Schachtel '
                            'höchstens?',
                  'correct_answer': '128',
                  'explanation': "$V(x)=x(12-2x)^{2}$, $V'(x)=(12-2x)(12-6x)$. Zwischen 0 und 6 ist "
                                 "$V'(x)=0$ nur bei $x=2$; dort wechselt $V'$ von positiv zu negativ. "
                                 '$V(2)=2\\cdot 8^{2}=128$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'From a square piece of card with side 12 cm you cut an '
                                                    'equal square of side $x$ from each corner and fold the '
                                                    'rest into a box that is open at the top. How many cm³ '
                                                    'can the box hold at most?'},
                                   'fr': {'prompt': 'Dans un carton carré de 12 cm de côté, tu découpes à '
                                                    'chaque coin un carré de même taille, de côté $x$, puis '
                                                    'tu plies le reste pour former une boîte ouverte en '
                                                    'haut. Combien de cm³ la boîte peut-elle contenir au '
                                                    'maximum\xa0?'},
                                   'it': {'prompt': 'Da un cartone quadrato di lato 12 cm ritagli a ogni '
                                                    'angolo un quadrato uguale di lato $x$ e pieghi il resto '
                                                    'in una scatola aperta in alto. Quanti cm³ può contenere '
                                                    'al massimo la scatola?'}}},
 'kb-m-h276-q6': {'prompt': 'Ein Reststück einer Holzplatte wird unten von der $x$-Achse und oben von der '
                            'Parabel $y=12-x^{2}$ begrenzt ($x$ und $y$ in dm). Daraus wird ein Rechteck '
                            'gesägt, dessen untere Seite auf der $x$-Achse liegt (siehe Abbildung). Wie '
                            'viele dm² misst das Rechteck höchstens?',
                  'correct_answer': '32',
                  'explanation': 'Mit der rechten oberen Ecke $(x, 12-x^{2})$ ist die Breite $2x$: '
                                 "$A(x)=2x(12-x^{2})=24x-2x^{3}$. $A'(x)=24-6x^{2}=0$ ergibt $x=2$; dort "
                                 "wechselt $A'$ von positiv zu negativ. $A(2)=4\\cdot 8=32$.",
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A leftover piece of a wooden board is bounded below by '
                                                    'the $x$-axis and above by the parabola $y=12-x^{2}$ '
                                                    '($x$ and $y$ in dm). A rectangle with its lower side on '
                                                    'the $x$-axis is sawn out of it (see figure). What is '
                                                    'the largest possible area of the rectangle in dm²?'},
                                   'fr': {'prompt': 'Une chute de panneau de bois est limitée en bas par '
                                                    "l'axe des $x$ et en haut par la parabole $y=12-x^{2}$ "
                                                    '($x$ et $y$ en dm). On y scie un rectangle dont le côté '
                                                    "inférieur est sur l'axe des $x$ (voir figure). Quelle "
                                                    "est l'aire maximale du rectangle, en dm²\xa0?"},
                                   'it': {'prompt': 'Un avanzo di un pannello di legno è limitato in basso '
                                                    "dall'asse $x$ e in alto dalla parabola $y=12-x^{2}$ "
                                                    '($x$ e $y$ in dm). Se ne sega un rettangolo con il lato '
                                                    "inferiore sull'asse $x$ (vedi figura). Quanti dm² "
                                                    'misura al massimo il rettangolo?'}}},
 'kb-m-h228-q1': {'prompt': 'Ein rechteckiger Garten hat den Umfang 32 m. Wie gross ist seine Fläche '
                            'höchstens (in m²)?',
                  'correct_answer': '64',
                  'accepted_answers': ['64 m²'],
                  'explanation': 'Ist eine Seite $x$ m lang, so ist die andere $(16-x)$ m lang, und die '
                                 "Fläche ist $A(x)=x(16-x)=16x-x^{2}$. $A'(x)=16-2x=0$ ergibt $x=8$; links "
                                 "davon ist $A'>0$, rechts davon $A'<0$, also liegt dort das Maximum. "
                                 '$A(8)=8\\cdot 8=64$, die grösste Fläche ist 64 m².',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A rectangular garden has a perimeter of 32 m. What is '
                                                    'the largest possible area (in m²)?'},
                                   'fr': {'prompt': 'Un jardin rectangulaire a un périmètre de 32 m. Quelle '
                                                    'est son aire maximale (en m²)\xa0?'},
                                   'it': {'prompt': 'Un giardino rettangolare ha perimetro 32 m. Qual è la '
                                                    'sua area massima (in m²)?'}}},
 'kb-m-h281-q2': {'prompt': 'Die Abbildung zeigt die Geschwindigkeit $v$ (in m/s) eines Lifts in '
                            'Abhängigkeit von der Zeit $t$ (in s). Wie viele Meter legt er in den 7 Sekunden '
                            'zurück?',
                  'correct_answer': '10',
                  'explanation': 'Der Weg ist die Fläche unter dem Graphen: $\\frac{2\\cdot 2}{2}+3\\cdot '
                                 '2+\\frac{2\\cdot 2}{2}=2+6+2=10$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the velocity $v$ (in m/s) of a lift as '
                                                    'a function of time $t$ (in s). How many metres does it '
                                                    'travel in the 7 seconds?'},
                                   'fr': {'prompt': "La figure montre la vitesse $v$ (en m/s) d'un ascenseur "
                                                    'en fonction du temps $t$ (en s). Combien de mètres '
                                                    'parcourt-il pendant les 7 secondes\xa0?'},
                                   'it': {'prompt': 'La figura mostra la velocità $v$ (in m/s) di un '
                                                    'ascensore in funzione del tempo $t$ (in s). Quanti '
                                                    'metri percorre nei 7 secondi?'}}},
 'kb-m-h278-q9': {'prompt': 'Wasser fliesst in ein leeres Becken. Die Zuflussrate beträgt $r(t)=12-2t$ Liter '
                            'pro Minute ($t$ in Minuten, $0\\le t\\le 6$). Wie viele Liter sind nach 6 '
                            'Minuten im Becken?',
                  'correct_answer': '36',
                  'explanation': 'Die Wassermenge ist die Fläche unter dem Graphen von $r$ von 0 bis 6. Es '
                                 'ist ein Dreieck mit Breite 6 und Höhe 12: $\\frac{6\\cdot 12}{2}=36$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Water flows into an empty basin. The inflow rate is '
                                                    '$r(t)=12-2t$ litres per minute ($t$ in minutes, $0\\le '
                                                    't\\le 6$). How many litres are in the basin after 6 '
                                                    'minutes?'},
                                   'fr': {'prompt': "De l'eau coule dans un bassin vide. Le débit est de "
                                                    '$r(t)=12-2t$ litres par minute ($t$ en minutes, $0\\le '
                                                    't\\le 6$). Combien de litres y a-t-il dans le bassin '
                                                    'après 6 minutes\xa0?'},
                                   'it': {'prompt': "In una vasca vuota scorre dell'acqua. La portata è "
                                                    '$r(t)=12-2t$ litri al minuto ($t$ in minuti, $0\\le '
                                                    't\\le 6$). Quanti litri ci sono nella vasca dopo 6 '
                                                    'minuti?'}}},
 'kb-m-h276-q3': {'prompt': 'Eine Firma stellt $x$ Hundert Taschen her, mit $0\\le x\\le 8$. Der Gewinn in '
                            'tausend Franken beträgt $G(x)=-x^{3}+6x^{2}+15x-20$. Bei wie vielen Taschen ist '
                            'der Gewinn am grössten?',
                  'correct_answer': '500',
                  'explanation': "$G'(x)=-3x^{2}+12x+15=-3(x-5)(x+1)$, im erlaubten Bereich 0 nur bei $x=5$. "
                                 '$G(5)=80$ ist grösser als die Randwerte $G(0)=-20$ und $G(8)=-28$. $x=5$ '
                                 'bedeutet 500 Taschen.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A company makes $x$ hundred bags, with $0\\le x\\le 8$. '
                                                    'The profit in thousands of francs is '
                                                    '$G(x)=-x^{3}+6x^{2}+15x-20$. For how many bags is the '
                                                    'profit greatest?'},
                                   'fr': {'prompt': 'Une entreprise fabrique $x$ centaines de sacs, avec '
                                                    '$0\\le x\\le 8$. Le bénéfice en milliers de francs est '
                                                    '$G(x)=-x^{3}+6x^{2}+15x-20$. Pour combien de sacs le '
                                                    'bénéfice est-il maximal\xa0?'},
                                   'it': {'prompt': "Un'azienda produce $x$ centinaia di borse, con $0\\le "
                                                    'x\\le 8$. Il guadagno in migliaia di franchi è '
                                                    '$G(x)=-x^{3}+6x^{2}+15x-20$. Per quante borse il '
                                                    'guadagno è massimo?'}}},
 'kb-m-h279-q3': {'prompt': 'Berechne $\\int_{0}^{2} 3x^{2}\\,dx$.',
                  'correct_answer': '8',
                  'explanation': '$F(x)=x^{3}$ ist eine Stammfunktion. $F(2)-F(0)=8-0=8$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $\\int_{0}^{2} 3x^{2}\\,dx$.'},
                                   'fr': {'prompt': 'Calcule $\\int_{0}^{2} 3x^{2}\\,dx$.'},
                                   'it': {'prompt': 'Calcola $\\int_{0}^{2} 3x^{2}\\,dx$.'}}},
 'kb-m-h279-q4': {'prompt': 'Berechne $\\int_{1}^{4} 2x\\,dx$.',
                  'correct_answer': '15',
                  'explanation': '$F(x)=x^{2}$ ist eine Stammfunktion. $F(4)-F(1)=16-1=15$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $\\int_{1}^{4} 2x\\,dx$.'},
                                   'fr': {'prompt': 'Calcule $\\int_{1}^{4} 2x\\,dx$.'},
                                   'it': {'prompt': 'Calcola $\\int_{1}^{4} 2x\\,dx$.'}}},
 'kb-m-h279-q5': {'prompt': 'Berechne $\\int_{1}^{3}(3x^{2}-2x)\\,dx$.',
                  'correct_answer': '18',
                  'explanation': '$F(x)=x^{3}-x^{2}$ ist eine Stammfunktion. $F(3)-F(1)=(27-9)-(1-1)=18$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $\\int_{1}^{3}(3x^{2}-2x)\\,dx$.'},
                                   'fr': {'prompt': 'Calcule $\\int_{1}^{3}(3x^{2}-2x)\\,dx$.'},
                                   'it': {'prompt': 'Calcola $\\int_{1}^{3}(3x^{2}-2x)\\,dx$.'}}},
 'kb-m-h279-q6': {'prompt': 'Berechne $\\int_{-1}^{2}(x^{2}+1)\\,dx$.',
                  'correct_answer': '6',
                  'explanation': '$F(x)=\\frac{1}{3}x^{3}+x$ ist eine Stammfunktion. '
                                 '$F(2)-F(-1)=\\left(\\frac{8}{3}+2\\right)-\\left(-\\frac{1}{3}-1\\right)=\\frac{14}{3}+\\frac{4}{3}=6$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $\\int_{-1}^{2}(x^{2}+1)\\,dx$.'},
                                   'fr': {'prompt': 'Calcule $\\int_{-1}^{2}(x^{2}+1)\\,dx$.'},
                                   'it': {'prompt': 'Calcola $\\int_{-1}^{2}(x^{2}+1)\\,dx$.'}}},
 'kb-m-h279-q7': {'prompt': 'Berechne $\\int_{0}^{\\pi}\\sin(x)\\,dx$.',
                  'correct_answer': '2',
                  'explanation': '$F(x)=-\\cos(x)$ ist eine Stammfunktion. $F(\\pi)-F(0)=1-(-1)=2$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $\\int_{0}^{\\pi}\\sin(x)\\,dx$.'},
                                   'fr': {'prompt': 'Calcule $\\int_{0}^{\\pi}\\sin(x)\\,dx$.'},
                                   'it': {'prompt': 'Calcola $\\int_{0}^{\\pi}\\sin(x)\\,dx$.'}}},
 'kb-m-h279-q8': {'prompt': 'Berechne $\\int_{0}^{\\ln(5)} e^{x}\\,dx$.',
                  'correct_answer': '4',
                  'explanation': '$F(x)=e^{x}$ ist eine Stammfunktion. $F(\\ln(5))-F(0)=5-1=4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Calculate $\\int_{0}^{\\ln(5)} e^{x}\\,dx$.'},
                                   'fr': {'prompt': 'Calcule $\\int_{0}^{\\ln(5)} e^{x}\\,dx$.'},
                                   'it': {'prompt': 'Calcola $\\int_{0}^{\\ln(5)} e^{x}\\,dx$.'}}},
 'kb-m-h280-q2': {'prompt': 'Die Abbildung zeigt den Graphen von $f(x)=3-\\frac{3}{4}x^{2}$. Wie gross ist '
                            'die markierte Fläche zwischen dem Graphen und der $x$-Achse?',
                  'correct_answer': '8',
                  'explanation': 'Nullstellen: $-2$ und $2$. '
                                 '$\\int_{-2}^{2}\\left(3-\\frac{3}{4}x^{2}\\right)dx=\\left[3x-\\frac{1}{4}x^{3}\\right]_{-2}^{2}=4-(-4)=8$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the graph of '
                                                    '$f(x)=3-\\frac{3}{4}x^{2}$. What is the shaded area '
                                                    'between the graph and the $x$-axis?'},
                                   'fr': {'prompt': 'La figure montre le graphe de '
                                                    "$f(x)=3-\\frac{3}{4}x^{2}$. Quelle est l'aire colorée "
                                                    "entre le graphe et l'axe des $x$\xa0?"},
                                   'it': {'prompt': 'La figura mostra il grafico di '
                                                    "$f(x)=3-\\frac{3}{4}x^{2}$. Quanto misura l'area "
                                                    "evidenziata tra il grafico e l'asse $x$?"}}},
 'kb-m-h280-q4': {'prompt': 'Die Abbildung zeigt die Graphen von $f(x)=\\frac{1}{2}x^{2}$ und $g(x)=x+4$. '
                            'Wie gross ist die markierte Fläche?',
                  'correct_answer': '18',
                  'explanation': 'Schnittstellen: $x=-2$ und $x=4$. Die Gerade liegt oben: '
                                 '$\\int_{-2}^{4}\\left(x+4-\\frac{1}{2}x^{2}\\right)dx=\\left[\\frac{1}{2}x^{2}+4x-\\frac{1}{6}x^{3}\\right]_{-2}^{4}=\\frac{40}{3}-\\left(-\\frac{14}{3}\\right)=18$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the graphs of $f(x)=\\frac{1}{2}x^{2}$ '
                                                    'and $g(x)=x+4$. What is the shaded area?'},
                                   'fr': {'prompt': 'La figure montre les graphes de '
                                                    '$f(x)=\\frac{1}{2}x^{2}$ et $g(x)=x+4$. Quelle est '
                                                    "l'aire colorée\xa0?"},
                                   'it': {'prompt': 'La figura mostra i grafici di $f(x)=\\frac{1}{2}x^{2}$ '
                                                    "e $g(x)=x+4$. Quanto misura l'area evidenziata?"}}},
 'kb-m-h225-q3': {'prompt': '$f(x)=x^{3}-3x$. Wie gross ist der kleinste Wert von $f$ auf dem Intervall [0; '
                            '2]?',
                  'correct_answer': '-2',
                  'accepted_answers': ['f(1)=-2', 'y=-2'],
                  'explanation': "$f'(x)=3x^{2}-3=0$ ergibt im Intervall $x=1$. Vergleich: $f(0)=0$, "
                                 '$f(1)=1-3=-2$, $f(2)=8-6=2$. Der kleinste Wert ist $-2$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$f(x)=x^{3}-3x$. What is the smallest value of $f$ on '
                                                    'the interval [0; 2]?'},
                                   'fr': {'prompt': '$f(x)=x^{3}-3x$. Quelle est la plus petite valeur de '
                                                    "$f$ sur l'intervalle [0\xa0; 2]\xa0?"},
                                   'it': {'prompt': '$f(x)=x^{3}-3x$. Qual è il valore minimo di $f$ '
                                                    "sull'intervallo [0; 2]?"}}},
 'kb-m-h227-q1': {'prompt': 'Was ist das Maximum von $f(x)=x^{2}-2x$ auf [0; 3]?',
                  'correct_answer': '3',
                  'accepted_answers': ['f(3)=3', 'y=3'],
                  'explanation': "$f'(x)=2x-2$, stationäre Stelle $x=1$. $f(0)=0$, $f(1)=-1$, $f(3)=3$, das "
                                 'Maximum ist 3.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the maximum of $f(x)=x^{2}-2x$ on [0, 3]?'},
                                   'fr': {'prompt': 'Quel est le maximum de $f(x)=x^{2}-2x$ sur [0\xa0; '
                                                    '3]\xa0?'},
                                   'it': {'prompt': 'Qual è il massimo di $f(x)=x^{2}-2x$ su [0; 3]?'}}},
 'kb-m-h238-q2': {'prompt': 'Wie viel ist $C(6,2) + C(6,3)$?',
                  'correct_answer': '35',
                  'explanation': '$C(6,2)=\\frac{6\\cdot 5}{2\\cdot 1}=15$ und $C(6,3)=\\frac{6\\cdot '
                                 '5\\cdot 4}{3\\cdot 2\\cdot 1}=20$, also $15 + 20 = 35$. Das passt zur '
                                 'Regel des Pascalschen Dreiecks: $C(6,2)+C(6,3)=C(7,3)=35$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is $C(6,2) + C(6,3)$?'},
                                   'fr': {'prompt': 'Combien vaut $C(6,2) + C(6,3)$\xa0?'},
                                   'it': {'prompt': 'Quanto vale $C(6,2) + C(6,3)$?'}}},
 'kb-m-h278-q4': {'prompt': 'Es ist $\\int_{0}^{3} f(x)\\,dx=5$ und $\\int_{3}^{8} f(x)\\,dx=-2$. Wie gross '
                            'ist $\\int_{0}^{8} f(x)\\,dx$?',
                  'correct_answer': '3',
                  'explanation': 'Integrale über aneinandergrenzende Intervalle darf man addieren: '
                                 '$5+(-2)=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$\\int_{0}^{3} f(x)\\,dx=5$ and $\\int_{3}^{8} '
                                                    'f(x)\\,dx=-2$. What is $\\int_{0}^{8} f(x)\\,dx$?'},
                                   'fr': {'prompt': 'On a $\\int_{0}^{3} f(x)\\,dx=5$ et $\\int_{3}^{8} '
                                                    'f(x)\\,dx=-2$. Que vaut $\\int_{0}^{8} f(x)\\,dx$\xa0?'},
                                   'it': {'prompt': 'Vale $\\int_{0}^{3} f(x)\\,dx=5$ e $\\int_{3}^{8} '
                                                    'f(x)\\,dx=-2$. Quanto vale $\\int_{0}^{8} '
                                                    'f(x)\\,dx$?'}}},
 'kb-m-h281-q3': {'prompt': 'Ein Auto bremst. Seine Geschwindigkeit nach $t$ Sekunden ist $v(t)=20-4t$ m/s, '
                            'bis es stillsteht. Wie viele Meter fährt es vom Beginn des Bremsens bis zum '
                            'Stillstand?',
                  'correct_answer': '50',
                  'explanation': '$20-4t=0$ ergibt $t=5$. '
                                 '$\\int_{0}^{5}(20-4t)\\,dt=\\left[20t-2t^{2}\\right]_{0}^{5}=100-50=50$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A car is braking. Its velocity after $t$ seconds is '
                                                    '$v(t)=20-4t$ m/s until it stops. How many metres does '
                                                    'it travel from the start of braking until it stops?'},
                                   'fr': {'prompt': 'Une voiture freine. Sa vitesse après $t$ secondes est '
                                                    "$v(t)=20-4t$ m/s jusqu'à l'arrêt. Combien de mètres "
                                                    "parcourt-elle du début du freinage jusqu'à l'arrêt\xa0"
                                                    '?'},
                                   'it': {'prompt': "Un'auto frena. La sua velocità dopo $t$ secondi è "
                                                    "$v(t)=20-4t$ m/s fino all'arresto. Quanti metri "
                                                    "percorre dall'inizio della frenata fino all'arresto?"}}},
 'kb-m-h279-q9': {'prompt': 'Für welche Zahl $b>0$ gilt $\\int_{0}^{b}(2x+1)\\,dx=12$?',
                  'correct_answer': '3',
                  'explanation': '$\\int_{0}^{b}(2x+1)\\,dx=b^{2}+b$. Aus $b^{2}+b=12$ folgt $(b-3)(b+4)=0$, '
                                 'also $b=3$, weil $b>0$ ist.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'For which number $b>0$ is '
                                                    '$\\int_{0}^{b}(2x+1)\\,dx=12$?'},
                                   'fr': {'prompt': 'Pour quel nombre $b>0$ a-t-on '
                                                    '$\\int_{0}^{b}(2x+1)\\,dx=12$\xa0?'},
                                   'it': {'prompt': 'Per quale numero $b>0$ vale '
                                                    '$\\int_{0}^{b}(2x+1)\\,dx=12$?'}}},
 'kb-m-h278-q8': {'prompt': 'Für welche Zahl $k>0$ gilt $\\int_{0}^{k}(x-3)\\,dx=0$?',
                  'correct_answer': '6',
                  'explanation': 'Der Graph von $y=x-3$ schneidet die $x$-Achse bei 3. Das Dreieck darunter '
                                 'von 0 bis 3 und das Dreieck darüber von 3 bis 6 sind gleich gross (je 4.5) '
                                 'und heben sich auf. Also ist $k=6$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'For which number $k>0$ is $\\int_{0}^{k}(x-3)\\,dx=0$?'},
                                   'fr': {'prompt': 'Pour quel nombre $k>0$ a-t-on '
                                                    '$\\int_{0}^{k}(x-3)\\,dx=0$\xa0?'},
                                   'it': {'prompt': 'Per quale numero $k>0$ vale '
                                                    '$\\int_{0}^{k}(x-3)\\,dx=0$?'}}},
 'kb-m-h275-q2': {'prompt': 'An welcher positiven Stelle $a$ geht die Tangente an den Graphen von '
                            '$f(x)=x^{2}+9$ durch den Ursprung $(0, 0)$?',
                  'correct_answer': '3',
                  'explanation': 'Tangente an der Stelle $a$: $y=2a(x-a)+a^{2}+9$. Einsetzen von $x=0$, '
                                 '$y=0$: $-2a^{2}+a^{2}+9=0$, also $a^{2}=9$, $a=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'At which positive $a$ does the tangent to the graph of '
                                                    '$f(x)=x^{2}+9$ at $x=a$ pass through the origin $(0, '
                                                    '0)$?'},
                                   'fr': {'prompt': 'Pour quel $a$ positif la tangente au graphe de '
                                                    "$f(x)=x^{2}+9$ en $x=a$ passe-t-elle par l'origine "
                                                    '$(0\\,;\\,0)$\xa0?'},
                                   'it': {'prompt': 'Per quale $a$ positivo la tangente al grafico di '
                                                    "$f(x)=x^{2}+9$ in $x=a$ passa per l'origine $(0; "
                                                    '0)$?'}}},
 'kb-m-h276-q1': {'prompt': "Die Abbildung zeigt den Graphen der Ableitung $f'$. An welcher Stelle $x$ hat "
                            '$f$ ein lokales Maximum?',
                  'correct_answer': '-1',
                  'explanation': "$f'$ ist 0 bei $x=-1$ und $x=3$. Bei $x=-1$ wechselt $f'$ von positiv zu "
                                 'negativ: $f$ steigt zuerst und fällt dann, dort liegt ein Maximum. Bei '
                                 '$x=3$ liegt ein Minimum.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "The figure shows the graph of the derivative $f'$. At "
                                                    'which $x$ does $f$ have a local maximum?'},
                                   'fr': {'prompt': "La figure montre le graphe de la dérivée $f'$. En quel "
                                                    '$x$ la fonction $f$ a-t-elle un maximum local\xa0?'},
                                   'it': {'prompt': "La figura mostra il grafico della derivata $f'$. Per "
                                                    'quale $x$ la funzione $f$ ha un massimo locale?'}}},
 'kb-p-h024-q4': {'prompt': 'Ein Körper der Masse 500 g erfährt durch eine horizontale resultierende Kraft '
                            'eine Beschleunigung von 20 cm/s². Wie gross ist die resultierende Kraft in N? '
                            '(nur den Zahlenwert)',
                  'correct_answer': '0.1',
                  'accepted_answers': ['0.1 N'],
                  'explanation': 'Zuerst in SI-Einheiten umrechnen: $m = 0.5$ kg, $a = 0.2$ m/s², $F = ma = '
                                 '0.5 \\times 0.2 = 0.1$ N. Wer direkt $500 \\times 20$ rechnet, erhält das '
                                 'falsche Ergebnis 10\u202f000.',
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
 'kb-p-h050-q1': {'prompt': 'Ein Körper mit der Masse 2 kg wird durch die resultierende Kraft von 2 m/s auf '
                            '6 m/s beschleunigt. Wie viel Arbeit in J verrichtet die resultierende Kraft am '
                            'Körper? (nur Zahl)',
                  'correct_answer': '32',
                  'accepted_answers': ['32 J'],
                  'explanation': 'Nach dem Arbeit-Energie-Satz gilt $W_{\\text{res}} = '
                                 '\\tfrac{1}{2}mv_{2}^{2} - \\tfrac{1}{2}mv_{1}^{2} = 0.5 \\times 2 \\times '
                                 '(36 - 4) = 32$ J.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'The net force on an object of mass 2 kg speeds it up '
                                                    'from 2 m/s to 6 m/s. How much work in J does the net '
                                                    'force do on the object? (number only)'},
                                   'fr': {'prompt': "Sous l'action de la force résultante, un objet de masse "
                                                    '2 kg passe de 2 m/s à 6 m/s. Quel travail en J la force '
                                                    "résultante effectue-t-elle sur l'objet\xa0? (nombre "
                                                    'seulement)'},
                                   'it': {'prompt': 'Per effetto della forza risultante, un corpo di massa 2 '
                                                    'kg passa da 2 m/s a 6 m/s. Quanto lavoro in J compie la '
                                                    'forza risultante sul corpo? (solo il numero)'}}},
 'kb-p-h023-q2': {'prompt': 'Ein Klotz der Masse 4 kg liegt auf einer waagrechten Fläche. Er wird mit 20 N '
                            'waagrecht nach rechts gezogen und erfährt gleichzeitig eine Gleitreibungskraft '
                            'von 8 N. Wie viele m/s² beträgt seine Beschleunigung? (nur Zahlenwert)',
                  'correct_answer': '3',
                  'accepted_answers': ['3 m/s²', '3 m/s^2'],
                  'explanation': '$F_{\\text{res}} = F - f = 20 - 8 = 12$ N, $a = \\frac{F_{\\text{res}}}{m} '
                                 '= \\frac{12}{4} = 3$ m/s². In $F = ma$ ist $F$ die resultierende Kraft auf '
                                 'den Körper; $\\frac{20}{4} = 5$ wäre falsch.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A 4 kg block lies on a horizontal surface. It is pulled '
                                                    'to the right by a horizontal force of 20 N and at the '
                                                    'same time experiences a kinetic friction force of 8 N. '
                                                    'What is the magnitude of its acceleration in m/s²? '
                                                    '(number only)'},
                                   'fr': {'prompt': 'Un bloc de 4 kg est posé sur une surface horizontale. '
                                                    'Il est tiré vers la droite par une force horizontale de '
                                                    '20 N et subit en même temps une force de frottement de '
                                                    'glissement de 8 N. Quelle est la valeur de son '
                                                    'accélération en m/s²\xa0? (valeur numérique seulement)'},
                                   'it': {'prompt': 'Un blocco di 4 kg è appoggiato su una superficie '
                                                    'orizzontale. Viene tirato verso destra da una forza '
                                                    'orizzontale di 20 N e subisce contemporaneamente una '
                                                    'forza di attrito radente di 8 N. Qual è il modulo della '
                                                    'sua accelerazione in m/s²? (solo il valore numerico)'}}},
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
 'kb-m-h277-q6': {'prompt': '$F$ ist die Stammfunktion von $f(x)=\\cos(x)$ mit $F(0)=2$. Wie gross ist '
                            '$F\\!\\left(\\frac{\\pi}{2}\\right)$?',
                  'correct_answer': '3',
                  'explanation': '$F(x)=\\sin(x)+C$. Aus $F(0)=2$ folgt $C=2$. '
                                 '$F\\!\\left(\\frac{\\pi}{2}\\right)=1+2=3$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$F$ is the antiderivative of $f(x)=\\cos(x)$ with '
                                                    '$F(0)=2$. What is '
                                                    '$F\\!\\left(\\frac{\\pi}{2}\\right)$?'},
                                   'fr': {'prompt': '$F$ est la primitive de $f(x)=\\cos(x)$ telle que '
                                                    '$F(0)=2$. Que vaut '
                                                    '$F\\!\\left(\\frac{\\pi}{2}\\right)$\xa0?'},
                                   'it': {'prompt': '$F$ è la primitiva di $f(x)=\\cos(x)$ con $F(0)=2$. '
                                                    'Quanto vale $F\\!\\left(\\frac{\\pi}{2}\\right)$?'}}},
 'kb-m-024-q5': {'prompt': 'Addiere die Binärzahlen 1011 und 110. Wie lautet die Summe als Zahl im '
                           'Zehnersystem?',
                 'correct_answer': '17',
                 'explanation': 'Stellenweise von rechts addieren; bei $1+1$ schreibt man 0 und überträgt 1: '
                                '$1011 + 110 = 10001$ (binär). Umgerechnet: 10001 (binär) $= 16 + 1 = 17$. '
                                'Kontrolle: $11 + 6 = 17$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Add the binary numbers 1011 and 110. What is the sum as '
                                                   'a number in base 10?'},
                                  'fr': {'prompt': 'Additionne les nombres binaires 1011 et 110. Quelle est '
                                                   'la somme en nombre en base 10\xa0?'},
                                  'it': {'prompt': 'Addiziona i numeri binari 1011 e 110. Quanto vale la '
                                                   'somma come numero in base 10?'}}},
 'kb-m-235-q2': {'prompt': 'Bestimme den kleinsten Wert von $y=2(x+1)^{2}-4$.',
                 'correct_answer': '-4',
                 'accepted_answers': ['y=-4'],
                 'explanation': '$a=2>0$, die Parabel ist nach oben geöffnet; der Scheitelpunkt $(-1,-4)$ '
                                'ist der tiefste Punkt, der kleinste Wert ist $-4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Find the minimum value of $y=2(x+1)^{2}-4$.'},
                                  'fr': {'prompt': 'Trouve la valeur minimale de $y=2(x+1)^{2}-4$.'},
                                  'it': {'prompt': 'Trova il valore minimo di $y=2(x+1)^{2}-4$.'}}},
 'kb-m-h028-q2': {'prompt': 'Wie viele der ganzen Zahlen von 1 bis 5 liegen in der Definitionsmenge von '
                            '$f(x)=\\sqrt{x-1}$?',
                  'correct_answer': '5',
                  'accepted_answers': ['5 ganze Zahlen'],
                  'explanation': 'Der Radikand muss grösser oder gleich 0 sein, also $x\\ge 1$. Von 1 bis 5 '
                                 'sind das alle 5 ganzen Zahlen.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'How many of the integers from 1 to 5 lie in the domain '
                                                    'of $f(x)=\\sqrt{x-1}$?'},
                                   'fr': {'prompt': "Combien d'entiers de 1 à 5 appartiennent à l'ensemble "
                                                    'de définition de $f(x)=\\sqrt{x-1}$\xa0?'},
                                   'it': {'prompt': 'Quanti interi da 1 a 5 appartengono al dominio di '
                                                    '$f(x)=\\sqrt{x-1}$?'}}},
 'kb-m-h275-q1': {'prompt': 'Die Abbildung zeigt den Graphen von $f$ und seine Tangente $t$ im Punkt $P(2, '
                            '2)$. Die Gerade $n$ geht durch $P$ und steht senkrecht auf $t$ (nicht '
                            'gezeichnet). Welche Steigung hat $n$?',
                  'correct_answer': '-0.5',
                  'accepted_answers': ['-1/2'],
                  'explanation': 'Die Tangente geht durch $(1, 0)$ und $(2, 2)$, ihre Steigung ist 2. Für '
                                 'senkrechte Geraden gilt $m_{1}\\cdot m_{2}=-1$, also hat $n$ die Steigung '
                                 '$-\\frac{1}{2}$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the graph of $f$ and its tangent $t$ '
                                                    'at the point $P(2, 2)$. The line $n$ passes through $P$ '
                                                    'and is perpendicular to $t$ (not drawn). What is the '
                                                    'slope of $n$?'},
                                   'fr': {'prompt': 'La figure montre le graphe de $f$ et sa tangente $t$ au '
                                                    'point $P(2\\,;\\,2)$. La droite $n$ passe par $P$ et '
                                                    'est perpendiculaire à $t$ (non dessinée). Quelle est la '
                                                    'pente de $n$\xa0?'},
                                   'it': {'prompt': 'La figura mostra il grafico di $f$ e la sua tangente '
                                                    '$t$ nel punto $P(2; 2)$. La retta $n$ passa per $P$ ed '
                                                    'è perpendicolare a $t$ (non disegnata). Qual è la '
                                                    'pendenza di $n$?'}}},
 'kb-m-h280-q3': {'prompt': 'Die Abbildung zeigt den Graphen von $f(x)=3x^{2}-6x$. Wie gross ist der Inhalt '
                            'der markierten Fläche?',
                  'correct_answer': '4',
                  'explanation': '$\\int_{0}^{2}(3x^{2}-6x)\\,dx=\\left[x^{3}-3x^{2}\\right]_{0}^{2}=8-12=-4$. '
                                 'Das Integral ist negativ, weil die Fläche unter der $x$-Achse liegt. Ein '
                                 'Flächeninhalt ist positiv, also 4.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the graph of $f(x)=3x^{2}-6x$. What is '
                                                    'the area of the shaded region?'},
                                   'fr': {'prompt': 'La figure montre le graphe de $f(x)=3x^{2}-6x$. Quelle '
                                                    "est l'aire de la surface colorée\xa0?"},
                                   'it': {'prompt': 'La figura mostra il grafico di $f(x)=3x^{2}-6x$. Quanto '
                                                    "misura l'area della superficie evidenziata?"}}},
 'kb-m-313-q1': {'prompt': 'Blutgruppen der Lernenden einer kleinen Schule: Gruppe A 20 Personen, B 15, O '
                           '10, AB 5. Eine Person wird zufällig ausgewählt. Wie gross ist die '
                           'Wahrscheinlichkeit, dass sie Blutgruppe O hat? (Gib das Ergebnis als vollständig '
                           'gekürzten Bruch an.)',
                 'correct_answer': '1/5',
                 'explanation': 'Die Schule hat $20+15+10+5=50$ Lernende, davon 10 mit Blutgruppe O. Die '
                                'Wahrscheinlichkeit ist $\\frac{10}{50}=\\frac{1}{5}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Blood groups of the students at a small school: group A '
                                                   '20 students, B 15, O 10, AB 5. A student is chosen at '
                                                   'random. What is the probability that the student has '
                                                   'blood group O? (Give the result as a fraction in lowest '
                                                   'terms.)'},
                                  'fr': {'prompt': "Groupes sanguins des élèves d'une petite école\xa0: "
                                                   'groupe A 20 élèves, B 15, O 10, AB 5. On choisit un '
                                                   "élève au hasard. Quelle est la probabilité qu'il soit du "
                                                   'groupe O\xa0? (Donne le résultat sous forme de fraction '
                                                   'irréductible.)'},
                                  'it': {'prompt': 'Gruppi sanguigni degli allievi di una piccola scuola: '
                                                   'gruppo A 20 allievi, B 15, O 10, AB 5. Si sceglie un '
                                                   'allievo a caso. Qual è la probabilità che abbia il '
                                                   'gruppo O? (Scrivi il risultato come frazione ridotta ai '
                                                   'minimi termini.)'}}},
 'kb-m-h247-q1': {'prompt': 'Maschine $A$ stellt $\\frac{3}{5}$ aller Produkte her, davon sind '
                            '$\\frac{1}{10}$ defekt; Maschine $B$ stellt $\\frac{2}{5}$ aller Produkte her, '
                            'davon sind $\\frac{1}{5}$ defekt. Ein gezogenes Produkt ist defekt. Wie gross '
                            'ist die Wahrscheinlichkeit, dass es von $A$ stammt? Gib das Ergebnis als Bruch '
                            'an.',
                  'correct_answer': '3/7',
                  'accepted_answers': ['150/350', '75/175', '30/70', '15/35', '6/14'],
                  'explanation': 'Der Zähler ist $\\frac{3}{50}$, der Nenner $\\frac{7}{50}$, das Ergebnis '
                                 '$\\frac{3}{7}$.',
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
 'kb-m-h247-q2': {'prompt': 'Aus Kiste 1 zieht man Rot mit Wahrscheinlichkeit $\\frac{2}{3}$, aus Kiste 2 '
                            'mit $\\frac{1}{3}$; beide Kisten sind gleich wahrscheinlich. Gezogen wurde Rot. '
                            'Wie gross ist die Wahrscheinlichkeit, dass die Kugel aus Kiste 1 stammt? Gib '
                            'das Ergebnis als Bruch an.',
                  'correct_answer': '2/3',
                  'accepted_answers': ['12/18', '6/9', '4/6'],
                  'explanation': 'Zähler $\\frac{1}{3}$, Nenner $\\frac{1}{2}$, das Ergebnis ist '
                                 '$\\frac{2}{3}$.',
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
 'kb-m-h277-q5': {'prompt': '$F$ ist eine Stammfunktion von $f$. Die Abbildung zeigt den Graphen von $F$ und '
                            'seine Tangente $t$ im Punkt $P(2, 3)$. Wie gross ist $f(2)$?',
                  'correct_answer': '1',
                  'explanation': "Es gilt $f(2)=F'(2)$, das ist die Steigung der Tangente. Sie geht durch "
                                 '$(0, 1)$ und $(2, 3)$: $\\frac{3-1}{2-0}=1$. Der Wert 3 ist $F(2)$, nicht '
                                 '$f(2)$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$F$ is an antiderivative of $f$. The figure shows the '
                                                    'graph of $F$ and its tangent $t$ at the point $P(2, '
                                                    '3)$. What is $f(2)$?'},
                                   'fr': {'prompt': '$F$ est une primitive de $f$. La figure montre le '
                                                    'graphe de $F$ et sa tangente $t$ au point '
                                                    '$P(2\\,;\\,3)$. Que vaut $f(2)$\xa0?'},
                                   'it': {'prompt': '$F$ è una primitiva di $f$. La figura mostra il grafico '
                                                    'di $F$ e la sua tangente $t$ nel punto $P(2; 3)$. '
                                                    'Quanto vale $f(2)$?'}}},
 'kb-m-h277-q4': {'prompt': '$F$ ist die Stammfunktion von $f(x)=4x+1$ mit $F(0)=3$. Wie gross ist $F(2)$?',
                  'correct_answer': '13',
                  'explanation': '$F(x)=2x^{2}+x+C$. Aus $F(0)=3$ folgt $C=3$. $F(2)=8+2+3=13$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$F$ is the antiderivative of $f(x)=4x+1$ with $F(0)=3$. '
                                                    'What is $F(2)$?'},
                                   'fr': {'prompt': '$F$ est la primitive de $f(x)=4x+1$ telle que $F(0)=3$. '
                                                    'Que vaut $F(2)$\xa0?'},
                                   'it': {'prompt': '$F$ è la primitiva di $f(x)=4x+1$ con $F(0)=3$. Quanto '
                                                    'vale $F(2)$?'}}},
 'kb-m-h277-q8': {'prompt': "Es ist $f''(x)=6x$, $f'(0)=-2$ und $f(1)=4$. Wie gross ist $f(3)$?",
                  'correct_answer': '26',
                  'explanation': "$f'(x)=3x^{2}+C$ mit $f'(0)=-2$, also $f'(x)=3x^{2}-2$. Dann ist "
                                 '$f(x)=x^{3}-2x+D$ mit $f(1)=-1+D=4$, also $D=5$. $f(3)=27-6+5=26$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "$f''(x)=6x$, $f'(0)=-2$ and $f(1)=4$. What is $f(3)$?"},
                                   'fr': {'prompt': "On a $f''(x)=6x$, $f'(0)=-2$ et $f(1)=4$. Que vaut "
                                                    '$f(3)$\xa0?'},
                                   'it': {'prompt': "Vale $f''(x)=6x$, $f'(0)=-2$ e $f(1)=4$. Quanto vale "
                                                    '$f(3)$?'}}},
 'kb-m-h272-q5': {'prompt': 'Die Abbildung zeigt die Graphen von $f$ und $g$. Es ist $h(x)=f(x)\\cdot g(x)$. '
                            "Wie gross ist $h'(2)$?",
                  'correct_answer': '-5',
                  'explanation': "Ablesen: $f(2)=3$, $f'(2)=1$, $g(2)=1$, $g'(2)=-2$. Produktregel: "
                                 "$h'(2)=1\\cdot 1+3\\cdot(-2)=-5$.",
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the graphs of $f$ and $g$. Let '
                                                    "$h(x)=f(x)\\cdot g(x)$. What is $h'(2)$?"},
                                   'fr': {'prompt': 'La figure montre les graphes de $f$ et de $g$. On pose '
                                                    "$h(x)=f(x)\\cdot g(x)$. Que vaut $h'(2)$\xa0?"},
                                   'it': {'prompt': 'La figura mostra i grafici di $f$ e $g$. Sia '
                                                    "$h(x)=f(x)\\cdot g(x)$. Quanto vale $h'(2)$?"}}},
 'kb-m-h272-q3': {'prompt': "$f(x)=x^{2}\\cdot(x-3)$. Wie gross ist $f'(3)$?",
                  'correct_answer': '9',
                  'explanation': "Produktregel: $f'(x)=2x\\cdot(x-3)+x^{2}\\cdot 1$. Bei $x=3$: $6\\cdot "
                                 '0+9=9$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': "$f(x)=x^{2}\\cdot(x-3)$. What is $f'(3)$?"},
                                   'fr': {'prompt': "$f(x)=x^{2}\\cdot(x-3)$. Que vaut $f'(3)$\xa0?"},
                                   'it': {'prompt': "$f(x)=x^{2}\\cdot(x-3)$. Quanto vale $f'(3)$?"}}},
 'kb-m-p191-q4': {'prompt': 'Ein Kreis hat den Radius 6 cm. Wie lang ist der Kreisbogen zu einem '
                            'Mittelpunktswinkel von 60°? Rechne mit $\\pi \\approx 3.14$. (Antwort in cm als '
                            'Dezimalzahl)',
                  'correct_answer': '6.28',
                  'accepted_answers': ['6.28 cm'],
                  'explanation': 'Ganzer Umfang: $2 \\times 6 \\times 3.14 = 37.68$ cm. 60° ist '
                                 '$\\frac{1}{6}$ von 360°, also ist der Bogen $37.68 : 6 = 6.28$ cm.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'A circle has a radius of 6 cm. How long is the arc for '
                                                    'a central angle of 60°? Use $\\pi \\approx 3.14$. '
                                                    '(Answer in cm as a decimal)'},
                                   'fr': {'prompt': 'Un cercle a un rayon de 6 cm. Quelle est la longueur de '
                                                    "l'arc correspondant à un angle au centre de 60°\xa0? "
                                                    'Prends $\\pi \\approx 3.14$. (Réponds en cm par un '
                                                    'nombre décimal)'},
                                   'it': {'prompt': "Un cerchio ha il raggio di 6 cm. Quanto è lungo l'arco "
                                                    'corrispondente a un angolo al centro di 60°? Usa $\\pi '
                                                    '\\approx 3.14$. (Rispondi in cm con un numero '
                                                    'decimale)'}}},
 'kb-m-h280-q5': {'prompt': 'Die Abbildung zeigt die Graphen von $f(x)=4x-x^{2}$ und $g(x)=x$. Wie gross ist '
                            'die markierte Fläche?',
                  'correct_answer': '4.5',
                  'accepted_answers': ['9/2'],
                  'explanation': 'Schnittstellen: $4x-x^{2}=x$ ergibt $x=0$ und $x=3$. '
                                 '$\\int_{0}^{3}(3x-x^{2})\\,dx=\\left[\\frac{3}{2}x^{2}-\\frac{1}{3}x^{3}\\right]_{0}^{3}=13.5-9=4.5$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The figure shows the graphs of $f(x)=4x-x^{2}$ and '
                                                    '$g(x)=x$. What is the shaded area?'},
                                   'fr': {'prompt': 'La figure montre les graphes de $f(x)=4x-x^{2}$ et '
                                                    "$g(x)=x$. Quelle est l'aire colorée\xa0?"},
                                   'it': {'prompt': 'La figura mostra i grafici di $f(x)=4x-x^{2}$ e '
                                                    "$g(x)=x$. Quanto misura l'area evidenziata?"}}}}

RIGHT = [
    ("kb-m-p085-q3", "81", "de en fr it"),
    ("kb-m-p085-q3", "81 Bücher", "de en fr it"),
    ("kb-m-p085-q3", "81 Bücher insgesamt", "de en fr it"),
    ("kb-m-p085-q3", "insgesamt 81", "de en fr it"),
    ("kb-m-p085-q3", "insgesamt 81 Bücher", "de en fr it"),
    ("kb-m-p085-q3", "81 insgesamt", "de en fr it"),
    ("kb-m-p085-q3", "81 books altogether", "de en fr it"),
    ("kb-m-p085-q3", "81 books in total", "de en fr it"),
    ("kb-m-p085-q3", "81 in total", "de en fr it"),
    ("kb-m-p085-q3", "81 altogether", "de en fr it"),
    ("kb-m-p085-q3", "altogether 81 books", "de en fr it"),
    ("kb-m-p085-q3", "a total of 81 books", "de en fr it"),
    ("kb-m-p085-q3", "81 livres en tout", "de en fr it"),
    ("kb-m-p085-q3", "81 livres au total", "de en fr it"),
    ("kb-m-p085-q3", "en tout 81 livres", "de en fr it"),
    ("kb-m-p085-q3", "81 en tout", "de en fr it"),
    ("kb-m-p085-q3", "81 libri in tutto", "de en fr it"),
    ("kb-m-p085-q3", "81 libri in totale", "de en fr it"),
    ("kb-m-p085-q3", "in tutto 81 libri", "de en fr it"),
    ("kb-m-p085-q3", "81 in tutto", "de en fr it"),
    ("kb-m-p085-q3", "zusammen 81", "de en fr it"),
    ("kb-m-p085-q3", "zusammen 81 Bücher", "de en fr it"),
    ("kb-m-p085-q3", "81 Bücher zusammen", "de en fr it"),
    ("kb-m-p085-q3", "Total 81", "de en fr it"),
    ("kb-m-h277-q10", "650", "de en fr it"),
    ("kb-m-h277-q10", "650 Franken insgesamt", "de en fr it"),
    ("kb-m-h277-q10", "650 francs in total", "de en fr it"),
    ("kb-m-h277-q10", "K=650", "de en fr it"),
    ("kb-m-h277-q10", "K(10)=650", "de en fr it"),
    ("kb-m-h277-q10", "K(10)=1000-600+200+50=650", "de en fr it"),
    ("kb-m-h277-q10", "K(10)=650 Fr.", "de en fr it"),
    ("kb-m-h277-q9", "35", "de en fr it"),
    ("kb-m-h277-q9", "35 cm", "de en fr it"),
    ("kb-m-h277-q9", "h(10)=35", "de en fr it"),
    ("kb-m-h277-q9", "h(10)=30+5=35", "de en fr it"),
    ("kb-m-h277-q9", "h=35", "de en fr it"),
    ("kb-m-h277-q9", "h=35 cm", "de en fr it"),
    ("kb-m-h277-q9", "h(10)=35 cm", "de en fr it"),
    ("kb-m-p175-q2", "6", "de en fr it"),
    ("kb-m-p175-q2", "6 °C", "de en fr it"),
    ("kb-m-024-q3", "13", "de en fr it"),
    ("kb-m-024-q3", "1101=13", "de en fr it"),
    ("kb-m-024-q3", "1101_2=13", "de en fr it"),
    ("kb-m-h276-q2", "8", "de en fr it"),
    ("kb-m-h276-q2", "A(2)=8", "de en fr it"),
    ("kb-m-h276-q2", "A(2)=4·2=8", "de en fr it"),
    ("kb-m-h276-q2", "A=8", "de en fr it"),
    ("kb-m-h276-q2", "A(2)=2·4=8", "de en fr it"),
    ("kb-m-h276-q5", "128", "de en fr it"),
    ("kb-m-h276-q5", "V(2)=128", "de en fr it"),
    ("kb-m-h276-q5", "V=128", "de en fr it"),
    ("kb-m-h276-q5", "V(2)=2·8^2=128", "de en fr it"),
    ("kb-m-h276-q5", "V(2)=128 cm³", "de en fr it"),
    ("kb-m-h276-q6", "32", "de en fr it"),
    ("kb-m-h276-q6", "A(2)=32", "de en fr it"),
    ("kb-m-h276-q6", "A(2)=4·8=32", "de en fr it"),
    ("kb-m-h276-q6", "A=32", "de en fr it"),
    ("kb-m-h228-q1", "64", "de en fr it"),
    ("kb-m-h228-q1", "A(8)=64", "de en fr it"),
    ("kb-m-h228-q1", "A(8)=8·8=64", "de en fr it"),
    ("kb-m-h228-q1", "A=64", "de en fr it"),
    ("kb-m-h281-q2", "10", "de en fr it"),
    ("kb-m-h281-q2", "s(7)=10", "de en fr it"),
    ("kb-m-h281-q2", "s=10", "de en fr it"),
    ("kb-m-h281-q2", "10 m", "de en fr it"),
    ("kb-m-h281-q2", "s(7)=10 m", "de en fr it"),
    ("kb-m-h278-q9", "36", "de en fr it"),
    ("kb-m-h276-q3", "500", "de en fr it"),
    ("kb-m-h279-q3", "8", "de en fr it"),
    ("kb-m-h279-q3", "F(2)-F(0)=8", "de en fr it"),
    ("kb-m-h279-q3", "F(2)-F(0)=8-0=8", "de en fr it"),
    ("kb-m-h279-q3", "8-0=8", "de en fr it"),
    ("kb-m-h279-q4", "15", "de en fr it"),
    ("kb-m-h279-q4", "F(4)-F(1)=15", "de en fr it"),
    ("kb-m-h279-q4", "F(4)-F(1)=16-1=15", "de en fr it"),
    ("kb-m-h279-q5", "18", "de en fr it"),
    ("kb-m-h279-q5", "F(3)-F(1)=18", "de en fr it"),
    ("kb-m-h279-q5", "F(3)-F(1)=(27-9)-(1-1)=18", "de en fr it"),
    ("kb-m-h279-q5", "F(3)-F(1)=18-0=18", "de en fr it"),
    ("kb-m-h279-q6", "6", "de en fr it"),
    ("kb-m-h279-q6", "F(2)-F(-1)=6", "de en fr it"),
    ("kb-m-h279-q6", "F(2)-F(-1)=14/3+4/3=6", "de en fr it"),
    ("kb-m-h279-q7", "2", "de en fr it"),
    ("kb-m-h279-q7", "F(π)-F(0)=2", "de en fr it"),
    ("kb-m-h279-q7", "F(pi)-F(0)=2", "de en fr it"),
    ("kb-m-h279-q7", "-cos(pi)+cos(0)=2", "de en fr it"),
    ("kb-m-h279-q7", "-cos(π)+cos(0)=2", "de en fr it"),
    ("kb-m-h279-q7", "F(π)-F(0)=1-(-1)=2", "de en fr it"),
    ("kb-m-h279-q8", "4", "de en fr it"),
    ("kb-m-h279-q8", "F(ln(5))-F(0)=4", "de en fr it"),
    ("kb-m-h279-q8", "F(ln5)-F(0)=4", "de en fr it"),
    ("kb-m-h279-q8", "F(ln(5))-F(0)=5-1=4", "de en fr it"),
    ("kb-m-h280-q2", "8", "de en fr it"),
    ("kb-m-h280-q2", "F(2)-F(-2)=8", "de en fr it"),
    ("kb-m-h280-q2", "4-(-4)=8", "de en fr it"),
    ("kb-m-h280-q2", "A=8", "de en fr it"),
    ("kb-m-h280-q2", "F(2)-F(-2)=4-(-4)=8", "de en fr it"),
    ("kb-m-h280-q4", "18", "de en fr it"),
    ("kb-m-h280-q4", "A=18", "de en fr it"),
    ("kb-m-h280-q4", "F(4)-F(-2)=18", "de en fr it"),
    ("kb-m-h225-q3", "-2", "de en fr it"),
    ("kb-m-h225-q3", "f(1)=-2", "de en fr it"),
    ("kb-m-h225-q3", "-2 bei x=1", "de en fr it"),
    ("kb-m-h225-q3", "y=-2 bei x=1", "de en fr it"),
    ("kb-m-h227-q1", "3", "de en fr it"),
    ("kb-m-h227-q1", "f(3)=3", "de en fr it"),
    ("kb-m-h227-q1", "3 bei x=3", "de en fr it"),
    ("kb-m-h238-q2", "35", "de en fr it"),
    ("kb-m-h278-q4", "3", "de en fr it"),
    ("kb-m-h278-q4", "F(8)-F(0)=3", "de en fr it"),
    ("kb-m-h281-q3", "50", "de en fr it"),
    ("kb-m-h281-q3", "s=50", "de en fr it"),
    ("kb-m-h281-q3", "50 m", "de en fr it"),
    ("kb-m-h281-q3", "s(5)=50", "de en fr it"),
    ("kb-m-h279-q9", "b=3", "de en fr it"),
    ("kb-m-h279-q9", "3", "de en fr it"),
    ("kb-m-h278-q8", "k=6", "de en fr it"),
    ("kb-m-h278-q8", "6", "de en fr it"),
    ("kb-m-h275-q2", "a=3", "de en fr it"),
    ("kb-m-h275-q2", "x=3", "de en fr it"),
    ("kb-m-h275-q2", "3", "de en fr it"),
    ("kb-m-h276-q1", "x=-1", "de en fr it"),
    ("kb-m-h276-q1", "-1", "de en fr it"),
    ("kb-p-h024-q4", "F_res=0.1", "de en fr it"),
    ("kb-p-h024-q4", "F_net=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "F_ris=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "F_tot=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "F_rés=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "F=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "R=0.1", "de en fr it"),
    ("kb-p-h024-q4", "ΣF=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "F_ges=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "F_net=0.5·0.2=0.1 N", "de en fr it"),
    ("kb-p-h050-q1", "W=32 J", "de en fr it"),
    ("kb-p-h050-q1", "W_net=32 J", "de en fr it"),
    ("kb-p-h050-q1", "W_res=32 J", "de en fr it"),
    ("kb-p-h050-q1", "W_tot=32 J", "de en fr it"),
    ("kb-p-h050-q1", "W_ris=32 J", "de en fr it"),
    ("kb-p-h050-q1", "W_rés=32 J", "de en fr it"),
    ("kb-p-h050-q1", "W_ges=32 J", "de en fr it"),
    ("kb-p-h023-q2", "3", "de en fr it"),
    ("kb-p-h023-q2", "a=3", "de en fr it"),
    ("kb-p-h023-q2", "a=12/4=3", "de en fr it"),
    ("kb-m-h281-q4", "14", "de en fr it"),
    ("kb-m-h281-q4", "14 Grad", "de en fr it"),
    ("kb-m-h281-q4", "14 °C", "de en fr it"),
    ("kb-m-h281-q4", "14°C", "de en fr it"),
    ("kb-m-h281-q4", "14 Grad Celsius", "de en fr it"),
    ("kb-m-h281-q4", "14 degrees Celsius", "de en fr it"),
    ("kb-m-h281-q4", "14 degrés Celsius", "de en fr it"),
    ("kb-m-h281-q4", "14 gradi Celsius", "de en fr it"),
    ("kb-m-h277-q6", "3", "de en fr it"),
    ("kb-m-h277-q6", "F(pi/2)=3", "de en fr it"),
    ("kb-m-h277-q6", "F(π/2)=3", "de en fr it"),
    ("kb-m-h277-q6", "F(π/2)=1+2=3", "de en fr it"),
    ("kb-m-024-q5", "17", "de en fr it"),
    ("kb-m-024-q5", "1011+110=10001=17", "de en fr it"),
    ("kb-m-024-q5", "10001=17", "de en fr it"),
    ("kb-m-024-q5", "1011+110=10001; 17", "de en fr it"),
    ("kb-m-024-q5", "11+6=17", "de en fr it"),
    ("kb-m-024-q5", "10001; 17", "de en fr it"),
    ("kb-m-024-q5", "1011+110=10001, also 17", "de en fr it"),
    ("kb-m-024-q5", "10001_2=17", "de en fr it"),
    ("kb-m-024-q5", "(10001)_2=17", "de en fr it"),
    ("kb-m-235-q2", "-4", "de en fr it"),
    ("kb-m-235-q2", "y=-4", "de en fr it"),
    ("kb-m-235-q2", "-4 bei x=-1", "de en fr it"),
    ("kb-m-235-q2", "y=-4 bei x=-1", "de en fr it"),
    ("kb-m-235-q2", "-4 at x=-1", "de en fr it"),
    ("kb-m-235-q2", "y=-4 at x=-1", "de en fr it"),
    ("kb-m-235-q2", "-4 pour x=-1", "de en fr it"),
    ("kb-m-235-q2", "-4 per x=-1", "de en fr it"),
    ("kb-m-235-q2", "-4 en x=-1", "de en fr it"),
    ("kb-m-235-q2", "-4 für x=-1", "de en fr it"),
    ("kb-m-235-q2", "y=-4 (x=-1)", "de en fr it"),
    ("kb-m-h028-q2", "5", "de en fr it"),
    ("kb-m-h028-q2", "alle 5", "de en fr it"),
    ("kb-m-h028-q2", "alle fünf", "de en fr it"),
    ("kb-m-h028-q2", "all 5", "de en fr it"),
    ("kb-m-h028-q2", "all 5 integers", "de en fr it"),
    ("kb-m-h028-q2", "all five", "de en fr it"),
    ("kb-m-h028-q2", "alle 5 Zahlen", "de en fr it"),
    ("kb-m-h028-q2", "tous les 5", "de en fr it"),
    ("kb-m-h028-q2", "les 5", "de en fr it"),
    ("kb-m-h028-q2", "tutti e 5", "de en fr it"),
    ("kb-m-h028-q2", "tutti e cinque", "de en fr it"),
    ("kb-m-h028-q2", "alle 5 ganzen Zahlen", "de en fr it"),
    ("kb-m-h275-q1", "-1/2", "de en fr it"),
    ("kb-m-h275-q1", "m=-1/2", "de en fr it"),
    ("kb-m-h275-q1", "m_n=-1/2", "de en fr it"),
    ("kb-m-h275-q1", "m_1=-1/2", "de en fr it"),
    ("kb-m-h275-q1", "-0.5", "de en fr it"),
    ("kb-m-h275-q1", "mn=-1/2", "de en fr it"),
    ("kb-m-h280-q3", "4", "de en fr it"),
    ("kb-m-h280-q3", "A=4", "de en fr it"),
    ("kb-m-h280-q3", "|-4|=4", "de en fr it"),
    ("kb-m-h280-q3", "A=|8-12|=4", "de en fr it"),
    ("kb-m-h280-q3", "A=|-4|=4", "de en fr it"),
    ("kb-m-h280-q3", "|8-12|=4", "de en fr it"),
    ("kb-m-313-q1", "1/5", "de en fr it"),
    ("kb-m-313-q1", "P(O)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(blood group O)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(Blutgruppe O)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(groupe O)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(gruppo O)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(o)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(E)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(O)=10/50=1/5", "de en fr it"),
    ("kb-m-h247-q1", "3/7", "de en fr it"),
    ("kb-m-h247-q1", "P(A|D)=3/7", "de en fr it"),
    ("kb-m-h247-q1", "P(A|defekt)=3/7", "de en fr it"),
    ("kb-m-h247-q2", "P(K1|R)=2/3", "de en fr it"),
    ("kb-m-h277-q5", "1", "de en fr it"),
    ("kb-m-h277-q5", "f(2)=1", "de en fr it"),
    ("kb-m-h277-q5", "f(2)=F'(2)=1", "de en fr it"),
    ("kb-m-h277-q5", "m=1", "de en fr it"),
    ("kb-m-h277-q4", "13", "de en fr it"),
    ("kb-m-h277-q4", "F(2)=13", "de en fr it"),
    ("kb-m-h277-q4", "F(2)=8+2+3=13", "de en fr it"),
    ("kb-m-h277-q8", "26", "de en fr it"),
    ("kb-m-h277-q8", "f(3)=26", "de en fr it"),
    ("kb-m-h277-q8", "f(3)=27-6+5=26", "de en fr it"),
    ("kb-m-h272-q5", "-5", "de en fr it"),
    ("kb-m-h272-q5", "h'(2)=-5", "de en fr it"),
    ("kb-m-h272-q3", "9", "de en fr it"),
    ("kb-m-h272-q3", "f'(3)=9", "de en fr it"),
    ("kb-m-p191-q4", "6.28", "de en fr it"),
    ("kb-m-p191-q4", "6.28 cm", "de en fr it"),
    ("kb-m-p191-q4", "b=6.28", "de en fr it"),
    ("kb-m-p191-q4", "l=6.28", "de en fr it"),
    ("kb-m-p191-q4", "s=6.28", "de en fr it"),
    ("kb-m-p191-q4", "L=6.28", "de en fr it"),
    ("kb-m-p191-q4", "b=6.28 cm", "de en fr it"),
    ("kb-m-p191-q4", "37.68:6=6.28", "de en fr it"),
    ("kb-m-h280-q5", "4.5", "de en fr it"),
    ("kb-m-h280-q5", "9/2", "de en fr it"),
    ("kb-m-h280-q5", "A=4.5", "de en fr it"),
    ("kb-m-h280-q5", "F=4.5", "de en fr it"),
    ("kb-m-h280-q5", "S=4.5", "de en fr it"),
]

WRONG = [
    ("kb-m-p085-q3", "82 Bücher insgesamt", "de en fr it"),
    ("kb-m-p085-q3", "insgesamt 80", "de en fr it"),
    ("kb-m-p085-q3", "81 Hefte insgesamt", "de en fr it"),
    ("kb-m-p085-q3", "81 pens altogether", "de en fr it"),
    ("kb-m-p085-q3", "46 insgesamt", "de en fr it"),
    ("kb-m-p085-q3", "insgesamt", "de en fr it"),
    ("kb-m-h277-q10", "K(10)=640", "de en fr it"),
    ("kb-m-h277-q10", "K(5)=650", "de en fr it"),
    ("kb-m-h277-q10", "K(0)=650", "de en fr it"),
    ("kb-m-h277-q10", "K'(10)=650", "de en fr it"),
    ("kb-m-h277-q10", "C(10)=650", "de en fr it"),
    ("kb-m-h277-q10", "k'(10)=650", "de en fr it"),
    ("kb-m-h277-q9", "h(10)=30", "de en fr it"),
    ("kb-m-h277-q9", "h(5)=35", "de en fr it"),
    ("kb-m-h277-q9", "h'(10)=35", "de en fr it"),
    ("kb-m-h277-q9", "h(0)=35", "de en fr it"),
    ("kb-m-h277-q9", "h(10)=30+4=35", "de en fr it"),
    ("kb-m-p175-q2", "6 K", "de en fr it"),
    ("kb-m-p175-q2", "6 bei x=1", "de en fr it"),
    ("kb-m-024-q3", "1100=13", "de en fr it"),
    ("kb-m-024-q3", "1101=14", "de en fr it"),
    ("kb-m-024-q3", "1101", "de en fr it"),
    ("kb-m-h276-q2", "A(3)=8", "de en fr it"),
    ("kb-m-h276-q2", "A(4)=8", "de en fr it"),
    ("kb-m-h276-q2", "A'(2)=8", "de en fr it"),
    ("kb-m-h276-q2", "P(2)=8", "de en fr it"),
    ("kb-m-h276-q2", "A(2)=4·3=8", "de en fr it"),
    ("kb-m-h276-q2", "A(2)=9", "de en fr it"),
    ("kb-m-h276-q5", "V(3)=128", "de en fr it"),
    ("kb-m-h276-q5", "A(2)=128", "de en fr it"),
    ("kb-m-h276-q5", "V(2)=2·7^2=128", "de en fr it"),
    ("kb-m-h276-q6", "A(3)=32", "de en fr it"),
    ("kb-m-h276-q6", "V(2)=32", "de en fr it"),
    ("kb-m-h228-q1", "A(16)=64", "de en fr it"),
    ("kb-m-h228-q1", "A(4)=64", "de en fr it"),
    ("kb-m-h228-q1", "U(8)=64", "de en fr it"),
    ("kb-m-h281-q2", "s(5)=10", "de en fr it"),
    ("kb-m-h281-q2", "v(7)=10", "de en fr it"),
    ("kb-m-h281-q2", "s(2)=10", "de en fr it"),
    ("kb-m-h281-q2", "v=10", "de en fr it"),
    ("kb-m-h281-q2", "t=10", "de en fr it"),
    ("kb-m-h278-q9", "r(6)=36", "de en fr it"),
    ("kb-m-h276-q3", "G(5)=500", "de en fr it"),
    ("kb-m-h279-q3", "F(2)-F(1)=8", "de en fr it"),
    ("kb-m-h279-q3", "F(0)-F(2)=8", "de en fr it"),
    ("kb-m-h279-q3", "F(2)-F(0)=9-0=8", "de en fr it"),
    ("kb-m-h279-q3", "F(2)-F(0)=9", "de en fr it"),
    ("kb-m-h279-q3", "F(3)-F(0)=8", "de en fr it"),
    ("kb-m-h279-q3", "f(2)-f(0)=8", "de en fr it"),
    ("kb-m-h279-q3", "F(2)=8", "de en fr it"),
    ("kb-m-h279-q3", "F(2)+F(0)=8", "de en fr it"),
    ("kb-m-h279-q4", "F(4)-F(0)=15", "de en fr it"),
    ("kb-m-h279-q4", "F(1)-F(4)=15", "de en fr it"),
    ("kb-m-h279-q4", "f(4)-f(1)=15", "de en fr it"),
    ("kb-m-h279-q5", "F(3)-F(0)=18", "de en fr it"),
    ("kb-m-h279-q6", "F(2)-F(1)=6", "de en fr it"),
    ("kb-m-h279-q6", "F(2)+F(-1)=6", "de en fr it"),
    ("kb-m-h279-q7", "F(0)-F(π)=2", "de en fr it"),
    ("kb-m-h279-q7", "F(2π)-F(0)=2", "de en fr it"),
    ("kb-m-h279-q8", "F(5)-F(0)=4", "de en fr it"),
    ("kb-m-h279-q8", "F(ln(4))-F(0)=4", "de en fr it"),
    ("kb-m-h280-q2", "F(2)-F(0)=8", "de en fr it"),
    ("kb-m-h280-q2", "F(-2)-F(2)=8", "de en fr it"),
    ("kb-m-h280-q2", "f=8", "de en fr it"),
    ("kb-m-h280-q2", "f(2)=8", "de en fr it"),
    ("kb-m-h280-q4", "f=18", "de en fr it"),
    ("kb-m-h280-q4", "g=18", "de en fr it"),
    ("kb-m-h280-q4", "F(4)-F(0)=18", "de en fr it"),
    ("kb-m-h225-q3", "-2 bei x=-2", "de en fr it"),
    ("kb-m-h225-q3", "f(-2)=-2", "de en fr it"),
    ("kb-m-h225-q3", "-2 bei x=2", "de en fr it"),
    ("kb-m-h227-q1", "3 bei x=-1", "de en fr it"),
    ("kb-m-h227-q1", "f(-1)=3", "de en fr it"),
    ("kb-m-h238-q2", "C=35", "de en fr it"),
    ("kb-m-h278-q4", "F(3)-F(0)=3", "de en fr it"),
    ("kb-m-h278-q4", "F(8)-F(3)=3", "de en fr it"),
    ("kb-m-h281-q3", "v=50", "de en fr it"),
    ("kb-m-h281-q3", "v(5)=50", "de en fr it"),
    ("kb-m-h279-q9", "c=3", "de en fr it"),
    ("kb-m-h279-q9", "a=3", "de en fr it"),
    ("kb-m-h279-q9", "x=3", "de en fr it"),
    ("kb-m-h279-q9", "b=4", "de en fr it"),
    ("kb-m-h279-q9", "f=3", "de en fr it"),
    ("kb-m-h278-q8", "m=6", "de en fr it"),
    ("kb-m-h278-q8", "x=6", "de en fr it"),
    ("kb-m-h278-q8", "a=6", "de en fr it"),
    ("kb-m-h275-q2", "b=3", "de en fr it"),
    ("kb-m-h275-q2", "y=3", "de en fr it"),
    ("kb-m-h275-q2", "m=3", "de en fr it"),
    ("kb-m-h275-q2", "f=3", "de en fr it"),
    ("kb-m-h276-q1", "y=-1", "de en fr it"),
    ("kb-m-h276-q1", "a=-1", "de en fr it"),
    ("kb-p-h024-q4", "F_G=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "F_N=0.1 N", "de en fr it"),
    ("kb-p-h024-q4", "W_net=0.1", "de en fr it"),
    ("kb-p-h024-q4", "a_net=0.1", "de en fr it"),
    ("kb-p-h050-q1", "F_net=32", "de en fr it"),
    ("kb-p-h050-q1", "W_G=32 J", "de en fr it"),
    ("kb-p-h050-q1", "P_net=32", "de en fr it"),
    ("kb-p-h023-q2", "F_net=3", "de en fr it"),
    ("kb-p-h023-q2", "F_res=3", "de en fr it"),
    ("kb-m-h281-q4", "14 K", "de en fr it"),
    ("kb-m-h281-q4", "14 °F", "de en fr it"),
    ("kb-m-h281-q4", "14 Kelvin", "de en fr it"),
    ("kb-m-h281-q4", "14 degrees Fahrenheit", "de en fr it"),
    ("kb-m-h281-q4", "15 °C", "de en fr it"),
    ("kb-m-h281-q4", "T(6)=14", "de en fr it"),
    ("kb-m-h277-q6", "f(π/2)=3", "de en fr it"),
    ("kb-m-h277-q6", "f(pi/2)=3", "de en fr it"),
    ("kb-m-h277-q6", "F(pi)=3", "de en fr it"),
    ("kb-m-h277-q6", "f=3", "de en fr it"),
    ("kb-m-024-q5", "1011+110=10011=17", "de en fr it"),
    ("kb-m-024-q5", "10011=17", "de en fr it"),
    ("kb-m-024-q5", "10001", "de en fr it"),
    ("kb-m-024-q5", "1011+110=10001", "de en fr it"),
    ("kb-m-024-q5", "1011+110=1121", "de en fr it"),
    ("kb-m-024-q5", "1011+111=10001=17", "de en fr it"),
    ("kb-m-024-q5", "10001=18", "de en fr it"),
    ("kb-m-024-q5", "1011+110=17+1", "de en fr it"),
    ("kb-m-235-q2", "-4 bei x=1", "de en fr it"),
    ("kb-m-235-q2", "-4 bei x=-4", "de en fr it"),
    ("kb-m-235-q2", "y=-4 bei x=1", "de en fr it"),
    ("kb-m-235-q2", "x=-4 bei y=-1", "de en fr it"),
    ("kb-m-235-q2", "-1 bei x=-4", "de en fr it"),
    ("kb-m-235-q2", "-4 bei y=-1", "de en fr it"),
    ("kb-m-h028-q2", "alle 4", "de en fr it"),
    ("kb-m-h028-q2", "alle", "de en fr it"),
    ("kb-m-h028-q2", "all 6", "de en fr it"),
    ("kb-m-h275-q1", "m_t=-1/2", "de en fr it"),
    ("kb-m-h275-q1", "m_n=1/2", "de en fr it"),
    ("kb-m-h275-q1", "m_f=-1/2", "de en fr it"),
    ("kb-m-h275-q1", "n=-1/2", "de en fr it"),
    ("kb-m-h280-q3", "-4", "de en fr it"),
    ("kb-m-h280-q3", "|-4|=5", "de en fr it"),
    ("kb-m-h280-q3", "A=|8-13|=4", "de en fr it"),
    ("kb-m-h280-q3", "|-5|=4", "de en fr it"),
    ("kb-m-h280-q3", "f=4", "de en fr it"),
    ("kb-m-h280-q3", "|-4|=-4", "de en fr it"),
    ("kb-m-313-q1", "P(A)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(B)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(AB)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(Blutgruppe A)=1/5", "de en fr it"),
    ("kb-m-313-q1", "P(0)=1/4", "de en fr it"),
    ("kb-m-h247-q1", "P(B)=3/7", "de en fr it"),
    ("kb-m-h247-q1", "P(D|A)=3/7", "de en fr it"),
    ("kb-m-h247-q2", "P(K2|R)=2/3", "de en fr it"),
    ("kb-m-h277-q5", "F(2)=1", "de en fr it"),
    ("kb-m-h277-q5", "F=1", "de en fr it"),
    ("kb-m-h277-q5", "f(3)=1", "de en fr it"),
    ("kb-m-h277-q5", "F(2)=3", "de en fr it"),
    ("kb-m-h277-q4", "f(2)=13", "de en fr it"),
    ("kb-m-h277-q4", "F(0)=13", "de en fr it"),
    ("kb-m-h277-q4", "F(3)=13", "de en fr it"),
    ("kb-m-h277-q4", "f=13", "de en fr it"),
    ("kb-m-h277-q8", "f'(3)=26", "de en fr it"),
    ("kb-m-h277-q8", "f''(3)=26", "de en fr it"),
    ("kb-m-h277-q8", "f(1)=26", "de en fr it"),
    ("kb-m-h272-q5", "h(2)=-5", "de en fr it"),
    ("kb-m-h272-q5", "f'(2)=-5", "de en fr it"),
    ("kb-m-h272-q5", "g'(2)=-5", "de en fr it"),
    ("kb-m-h272-q3", "f(3)=9", "de en fr it"),
    ("kb-m-p191-q4", "U=6.28", "de en fr it"),
    ("kb-m-p191-q4", "C=6.28", "de en fr it"),
    ("kb-m-p191-q4", "u=6.28", "de en fr it"),
    ("kb-m-p191-q4", "c=6.28", "de en fr it"),
    ("kb-m-p191-q4", "P=6.28", "de en fr it"),
    ("kb-m-p191-q4", "p=6.28", "de en fr it"),
    ("kb-m-p191-q4", "r=6.28", "de en fr it"),
    ("kb-m-h280-q5", "f=4.5", "de en fr it"),
    ("kb-m-h280-q5", "g=4.5", "de en fr it"),
    ("kb-m-h280-q5", "f(3)=4.5", "de en fr it"),
]


@pytest.mark.parametrize(("exercise", "answer", "locales"), RIGHT)
def test_answer_is_right(exercise: str, answer: str, locales: str) -> None:
    for locale in locales.split():
        assert judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


@pytest.mark.parametrize(("exercise", "answer", "locales"), WRONG)
def test_answer_is_wrong(exercise: str, answer: str, locales: str) -> None:
    for locale in locales.split():
        assert not judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


@pytest.mark.parametrize("explanation", [None, 5, "", "$", "$=8$", "$A(2)=$", "$\\int_{0}^{2}=$"])
def test_an_explanation_without_the_value_names_nothing(explanation: object) -> None:
    row = {**EXERCISES["kb-m-h276-q2"], "explanation": explanation}
    assert not judge_challenge("A(2)=8", row)
    assert judge_challenge("A=8", row)


@pytest.mark.parametrize(
    "answer",
    ["A(" + "2" * 400 + ")=8", "|" + "9" * 400 + "|=8", "1" * 400 + "=17", "alle " + "5" * 400, "9" * 400 + " °C",
     "insgesamt " * 60 + "81 x", "F(2)-" * 60 + "F(0)=9", "-4 bei x=" + "1" * 400],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

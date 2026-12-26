"""Percent equations, steps with `π` and an own unknown, indices of a speed, multiples and
prepositions; one name for two things and degrees on a length are wrong (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-234-q4': {'prompt': 'Die Parabel $y=x^{2}-2x+m$ schneidet die $x$-Achse im Punkt (3,0). '
                           'Bestimme $m$ und die $x$-Koordinate des anderen Schnittpunkts. (In '
                           'dieser Reihenfolge, durch ein Semikolon getrennt.)',
                 'correct_answer': '-3; -1',
                 'accepted_answers': ['-3;-1',
                                      '-3 ; -1',
                                      '-3 ;-1',
                                      '-3, -1',
                                      'm=-3, x=-1',
                                      'm=-3; x=-1'],
                 'explanation': '(3,0) einsetzen: $9-6+m=0$, $m=-3$. Die Lösungen von '
                                '$x^{2}-2x-3=0$ haben die Summe 2, die andere Lösung ist also '
                                '$2-3=-1$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The parabola $y=x^{2}-2x+m$ meets the $x$-axis '
                                                   'at the point (3,0). Find $m$ and the '
                                                   '$x$-coordinate of the other intersection '
                                                   'point. (In this order, separated by a '
                                                   'semicolon.)'},
                                  'fr': {'prompt': "La parabole $y=x^{2}-2x+m$ coupe l'axe des $x$ "
                                                   "au point (3\xa0; 0). Trouve $m$ et l'abscisse "
                                                   "de l'autre point d'intersection. (Dans cet "
                                                   'ordre, séparés par un point-virgule.)'},
                                  'it': {'prompt': "La parabola $y=x^{2}-2x+m$ interseca l'asse "
                                                   "$x$ nel punto (3; 0). Trova $m$ e l'ascissa "
                                                   "dell'altro punto di intersezione. (In "
                                                   "quest'ordine, separati da un punto e "
                                                   'virgola.)'}}},
 'kb-m-246-q3': {'prompt': 'Im Koordinatensystem wird der Punkt $B(-3; 4)$ um den Ursprung $O$ im '
                           "Uhrzeigersinn um 90° gedreht und geht in $B'$ über. Gib die "
                           "Koordinaten von $B'$ an ($x$-Koordinate, dann $y$-Koordinate, durch "
                           'ein Semikolon getrennt).',
                 'correct_answer': '4; 3',
                 'accepted_answers': ['4;3',
                                      '4 ; 3',
                                      '4 ;3',
                                      '4, 3',
                                      '(4, 3)',
                                      '(4; 3)',
                                      '(4;3)',
                                      '(4|3)',
                                      '4 3',
                                      "B'(4; 3)",
                                      "B'(4|3)",
                                      '(4,3)',
                                      '4,3',
                                      "B'(4,3)",
                                      "B'(4, 3)"],
                 'explanation': 'Bei einer Drehung um den Ursprung im Uhrzeigersinn um 90° geht '
                                "$(x,y)$ in $(y,-x)$ über, also ist $B'$ der Punkt (4; 3).",
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In a coordinate system, the point $B(-3; 4)$ '
                                                   'is rotated 90° clockwise about the origin $O$ '
                                                   "to give $B'$. Give the coordinates of $B'$ "
                                                   '($x$-coordinate, then $y$-coordinate, '
                                                   'separated by a semicolon).'},
                                  'fr': {'prompt': 'Dans un repère, le point B(-3\xa0; 4) tourne '
                                                   "de 90° dans le sens des aiguilles d'une montre "
                                                   "autour de l'origine $O$ et devient $B'$. Donne "
                                                   "les coordonnées de $B'$ (abscisse puis "
                                                   'ordonnée, séparées par un point-virgule).'},
                                  'it': {'prompt': 'In un sistema di coordinate, il punto $B(-3; '
                                                   '4)$ viene ruotato di 90° in senso orario '
                                                   "attorno all'origine $O$ e diventa $B'$. Indica "
                                                   "le coordinate di $B'$ (ascissa, poi ordinata, "
                                                   'separate da un punto e virgola).'}}},
 'kb-m-246-q4': {'prompt': 'Im Koordinatensystem wird der Punkt $P(4 | 3)$ um den Punkt $C(1 | 1)$ '
                           "im Gegenuhrzeigersinn um 90° gedreht und geht in $P'$ über. Gib die "
                           "Koordinaten von $P'$ an: zuerst die $x$-Koordinate, dann die "
                           '$y$-Koordinate, durch ein Semikolon getrennt (z. B. 2; 5).',
                 'correct_answer': '-1; 4',
                 'accepted_answers': ['-1;4',
                                      '(-1; 4)',
                                      '(-1;4)',
                                      '-1, 4',
                                      '(-1, 4)',
                                      '(-1 | 4)',
                                      '(-1|4)',
                                      '-1 | 4',
                                      '-1|4',
                                      'P′(-1 | 4)',
                                      'P′(-1|4)',
                                      "P'(-1 | 4)",
                                      "P'(-1|4)",
                                      'P′(-1; 4)',
                                      'P′(-1;4)',
                                      "P'(-1; 4)",
                                      "P'(-1;4)",
                                      'P(-1; 4)',
                                      'P(-1 | 4)',
                                      '-1 ; 4'],
                 'explanation': 'Der Vektor von $C$ nach $P$ ist $(3 | 2)$; um 90° im '
                                'Gegenuhrzeigersinn gedreht ergibt er $(-2 | 3)$; dazu die '
                                "Koordinaten von $C$ addieren: $P'(-1 | 4)$.",
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In a coordinate system, the point $P(4, 3)$ is '
                                                   'rotated 90° anticlockwise about the point '
                                                   "$C(1, 1)$ to give $P'$. Give the coordinates "
                                                   "of $P'$: first the $x$-coordinate, then the "
                                                   '$y$-coordinate, separated by a semicolon (e.g. '
                                                   '2; 5).'},
                                  'fr': {'prompt': 'Dans un repère, le point $P(4\xa0; 3)$ tourne '
                                                   'de 90° dans le sens inverse des aiguilles '
                                                   "d'une montre autour du point $C(1\xa0; 1)$ et "
                                                   "devient $P'$. Donne les coordonnées de $P'$\xa0"
                                                   ": d'abord l'abscisse, puis l'ordonnée, "
                                                   'séparées par un point-virgule (p. ex. 2\xa0; '
                                                   '5).'},
                                  'it': {'prompt': 'In un sistema di coordinate, il punto $P(4; '
                                                   '3)$ viene ruotato di 90° in senso antiorario '
                                                   "attorno al punto $C(1; 1)$ e diventa $P'$. "
                                                   "Indica le coordinate di $P'$: prima l'ascissa, "
                                                   "poi l'ordinata, separate da un punto e virgola "
                                                   '(p. es. 2; 5).'}}},
 'kb-m-290-q5': {'prompt': 'Auf einer Seite der Fahrbahn stehen 40 m Strassenrand für Parkplätze '
                           'zur Verfügung. Jeder Parkplatz ist 2.5 m breit (senkrechter Abstand '
                           'benachbarter Markierungslinien). Senkrechtparkplätze brauchen je 2.5 m '
                           'Strassenrand; bei Schrägparkplätzen bilden die Linien mit der Fahrbahn '
                           'einen spitzen Winkel von 30°. Wie viele Senkrecht- und wie viele '
                           'Schrägparkplätze haben höchstens Platz? (In dieser Reihenfolge, durch '
                           'ein Semikolon getrennt)',
                 'correct_answer': '16; 8',
                 'accepted_answers': ['16;8', '16 ; 8', '16 ;8', '16, 8', '16 8', '16 und 8'],
                 'explanation': 'Senkrecht: $40:2.5=16$ Parkplätze. Schräg braucht jeder '
                                '$2.5:\\sin 30^{\\circ}=5$ m Strassenrand, $40:5=8$ Parkplätze.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'On one side of the roadway, 40 m of kerb is '
                                                   'available for parking. Each space is 2.5 m '
                                                   'wide (perpendicular distance between '
                                                   'neighbouring marking lines). Perpendicular '
                                                   'spaces take 2.5 m of kerb each; for angled '
                                                   'spaces the lines make an acute angle of 30° '
                                                   'with the roadway. What is the largest number '
                                                   'of perpendicular spaces and of angled spaces? '
                                                   '(In this order, separated by a semicolon)'},
                                  'fr': {'prompt': "D'un côté de la chaussée, 40 m de bord de "
                                                   'route sont disponibles pour des places de '
                                                   'parc. Chaque place a 2.5 m de large (distance '
                                                   'perpendiculaire entre lignes voisines). Les '
                                                   'places en bataille occupent chacune 2.5 m de '
                                                   'bord de route\xa0; pour les places en épi, les '
                                                   'lignes forment un angle aigu de 30° avec la '
                                                   'chaussée. Combien de places en bataille et '
                                                   'combien de places en épi peut-on aménager au '
                                                   'plus\xa0? (Dans cet ordre, séparés par un '
                                                   'point-virgule)'},
                                  'it': {'prompt': 'Su un lato della carreggiata sono disponibili '
                                                   '40 m di bordo strada per i parcheggi. Ogni '
                                                   'posto è largo 2.5 m (distanza perpendicolare '
                                                   'tra linee vicine). I posti a pettine occupano '
                                                   'ciascuno 2.5 m di bordo strada; per i posti a '
                                                   'spina di pesce le linee formano un angolo '
                                                   'acuto di 30° con la carreggiata. Quanti posti '
                                                   'a pettine e quanti a spina di pesce si possono '
                                                   "ricavare al massimo? (In quest'ordine, "
                                                   'separati da un punto e virgola)'}}},
 'kb-m-085-q2': {'prompt': 'Der Brunnen auf dem Pausenplatz ist der Ursprung, die $x$-Achse zeigt '
                           'nach Osten, die $y$-Achse nach Norden, 1 Einheit entspricht 10 m. Die '
                           'Bibliothek liegt 30 m östlich und 40 m nördlich des Brunnens und hat '
                           'die Koordinaten $(a, b)$. Gib $a$ und $b$ an, durch einen Strichpunkt '
                           'getrennt.',
                 'correct_answer': '3; 4',
                 'accepted_answers': ['3;4',
                                      '3 ; 4',
                                      '3, 4',
                                      '(3; 4)',
                                      '(3;4)',
                                      '(3, 4)',
                                      'a = 3; b = 4',
                                      'a=3;b=4',
                                      'a = 3, b = 4',
                                      '(3|4)',
                                      '3|4'],
                 'explanation': '30 m nach Osten sind $30:10=3$ Einheiten, 40 m nach Norden sind 4 '
                                'Einheiten, also (3, 4).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The fountain in the school playground is the '
                                                   'origin, the positive $x$-axis points east, the '
                                                   'positive $y$-axis points north, and 1 unit '
                                                   'stands for 10 m. The library is 30 m east and '
                                                   '40 m north of the fountain and has coordinates '
                                                   '($a$, $b$). Give $a$ and $b$, separated by a '
                                                   'semicolon.'},
                                  'fr': {'prompt': "La fontaine de la cour de l'école est "
                                                   "l'origine, l'axe des $x$ positif pointe vers "
                                                   "l'est, l'axe des $y$ positif vers le nord, et "
                                                   '1 unité représente 10 m. La bibliothèque est à '
                                                   "30 m à l'est et 40 m au nord de la fontaine et "
                                                   'a pour coordonnées ($a$\xa0; $b$). Donne $a$ '
                                                   'et $b$, séparés par un point-virgule.'},
                                  'it': {'prompt': 'La fontana del cortile della scuola è '
                                                   "l'origine, l'asse $x$ positivo punta a est, "
                                                   "l'asse $y$ positivo a nord e 1 unità "
                                                   'corrisponde a 10 m. La biblioteca si trova 30 '
                                                   'm a est e 40 m a nord della fontana e ha '
                                                   'coordinate $(a; b)$. Scrivi $a$ e $b$, '
                                                   'separati da un punto e virgola.'}}},
 'kb-m-100-q1': {'prompt': 'Bücher werden an $x$ Schülerinnen und Schüler verteilt. Bekommt jede '
                           'Person 3 Bücher, bleiben 8 übrig; bekommt jede Person 5 Bücher, erhält '
                           'die letzte Person mindestens 1, aber weniger als 5 Bücher. Welche '
                           'ganzzahligen Werte kann $x$ annehmen? (Gib alle Werte aufsteigend an, '
                           'durch ein Semikolon getrennt)',
                 'correct_answer': '5; 6',
                 'accepted_answers': ['5;6',
                                      '6; 5',
                                      '6;5',
                                      '5, 6',
                                      '6, 5',
                                      '5 und 6',
                                      '5 oder 6',
                                      'x=5; x=6',
                                      'x=5;x=6',
                                      'x=5 oder x=6',
                                      '{5; 6}',
                                      '{5;6}',
                                      'x=5 und x=6'],
                 'explanation': 'Es sind $3x+8$ Bücher. Die letzte Person erhält '
                                '$3x+8-5(x-1)=13-2x$ Bücher, also $1\\le 13-2x<5$. Daraus folgt '
                                '$4<x\\le 6$; $x$ ist ganzzahlig, also $x=5$ oder 6.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Some books are shared among $x$ students. With '
                                                   '3 books each, 8 are left over; with 5 books '
                                                   'each, the last student gets at least 1 but '
                                                   'fewer than 5 books. Which integer values can '
                                                   '$x$ take? (Give all values in increasing '
                                                   'order, separated by a semicolon)'},
                                  'fr': {'prompt': 'On répartit des livres entre $x$ élèves. Avec '
                                                   '3 livres chacun, il en reste 8\xa0; avec 5 '
                                                   'livres chacun, le dernier élève en reçoit au '
                                                   'moins 1 mais moins de 5. Quelles valeurs '
                                                   'entières $x$ peut-il prendre\xa0? (Donne '
                                                   "toutes les valeurs dans l'ordre croissant, "
                                                   'séparées par un point-virgule)'},
                                  'it': {'prompt': 'Si distribuiscono dei libri a $x$ allievi. Con '
                                                   '3 libri a testa ne avanzano 8; con 5 libri a '
                                                   "testa l'ultimo allievo ne riceve almeno 1 ma "
                                                   'meno di 5. Quali valori interi può assumere '
                                                   '$x$? (Indica tutti i valori in ordine '
                                                   'crescente, separati da un punto e virgola)'}}},
 'kb-m-h025-q3': {'prompt': 'Der kleinste Wert von $y=x^{2}+2x+k$ ist 3. Bestimme $k$.',
                  'correct_answer': '4',
                  'accepted_answers': ['k=4'],
                  'explanation': 'Quadratisch ergänzt: $y=(x+1)^{2}+k-1$. Der kleinste Wert ist '
                                 '$k-1$ (für $x=-1$); aus $k-1=3$ folgt $k=4$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The minimum value of $y=x^{2}+2x+k$ is 3. '
                                                    'Find $k$.'},
                                   'fr': {'prompt': 'La valeur minimale de $y=x^{2}+2x+k$ est 3. '
                                                    'Trouve $k$.'},
                                   'it': {'prompt': 'Il valore minimo di $y=x^{2}+2x+k$ è 3. Trova '
                                                    '$k$.'}}},
 'kb-m-219-q3': {'prompt': 'Bringe die Gleichung $2x(x-1)=3-x$ auf die allgemeine Form '
                           '$ax^{2}+bx+c=0$ $(a>0)$ und gib $a$, $b$, $c$ an (durch ein Semikolon '
                           'getrennt).',
                 'correct_answer': '2; -1; -3',
                 'accepted_answers': ['2;-1;-3',
                                      '2 ; -1 ; -3',
                                      '2 ;-1 ;-3',
                                      '2, -1, -3',
                                      'a=2; b=-1; c=-3',
                                      'a=2;b=-1;c=-3',
                                      'a=2, b=-1, c=-3',
                                      '2x²-x-3=0'],
                 'explanation': 'Klammern auflösen: $2x^{2}-2x=3-x$; alles auf eine Seite bringen '
                                'und zusammenfassen: $2x^{2}-x-3=0$, also $a=2$, $b=-1$, $c=-3$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Write the equation $2x(x-1)=3-x$ in the '
                                                   'general form $ax^{2}+bx+c=0$ $(a>0)$ and give '
                                                   '$a$, $b$, $c$ (separated by a semicolon).'},
                                  'fr': {'prompt': "Mets l'équation $2x(x-1)=3-x$ sous la forme "
                                                   'générale $ax^{2}+bx+c=0$ $(a>0)$ et donne $a$, '
                                                   '$b$, $c$ (séparés par un point-virgule).'},
                                  'it': {'prompt': "Porta l'equazione $2x(x-1)=3-x$ nella forma "
                                                   'generale $ax^{2}+bx+c=0$ $(a>0)$ e indica $a$, '
                                                   '$b$, $c$ (separati da un punto e virgola).'}}},
 'kb-m-156-q3': {'prompt': 'Für welche $x$ ist der Bruchterm $\\frac{x+1}{x^{2}-4}$ nicht '
                           'definiert? (Mehrere Lösungen durch Semikolon trennen.)',
                 'correct_answer': '2; -2',
                 'answers_unordered': True,
                 'explanation': 'Nicht definiert heisst, der Nenner ist 0: $x^{2}-4=0$, also $x=2$ '
                                'oder $x=-2$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'For which $x$ is the algebraic fraction '
                                                   '$\\frac{x+1}{x^{2}-4}$ undefined? (Separate '
                                                   'several answers with a semicolon.)'},
                                  'fr': {'prompt': 'Pour quelles valeurs de $x$ la fraction '
                                                   "rationnelle $\\frac{x+1}{x^{2}-4}$ n'est-elle "
                                                   'pas définie\xa0? (Sépare plusieurs réponses '
                                                   'par un point-virgule.)'},
                                  'it': {'prompt': 'Per quali $x$ la frazione algebrica '
                                                   '$\\frac{x+1}{x^{2}-4}$ non ha significato? '
                                                   '(Separa più risposte con un punto e '
                                                   'virgola.)'}}},
 'kb-m-245-q2': {'prompt': "$\\triangle ABC$ wird um $O$ gedreht und geht in $\\triangle A'B'C'$ "
                           'über. Es gilt $AB=7$ und $\\angle A=40^{\\circ}$. Gib die Länge von '
                           "$A'B'$ und die Grösse von $\\angle A'$ an (in dieser Reihenfolge, "
                           'durch ein Semikolon getrennt).',
                 'correct_answer': '7; 40',
                 'accepted_answers': ['7;40',
                                      '7 ; 40',
                                      '7 ;40',
                                      '7, 40',
                                      '7, 40°',
                                      '7; 40°',
                                      '7;40°',
                                      '7 ; 40°',
                                      '7; 40 Grad'],
                 'explanation': 'Figur und Bildfigur sind kongruent, entsprechende Strecken und '
                                "Winkel sind gleich, also $A'B'=AB=7$ und $\\angle A'=\\angle "
                                'A=40^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$\\triangle ABC$ is rotated about $O$ to give '
                                                   "$\\triangle A'B'C'$. $AB=7$ and $\\angle "
                                                   "A=40^{\\circ}$. Give the length of $A'B'$ and "
                                                   "the size of $\\angle A'$ (in that order, "
                                                   'separated by a semicolon).'},
                                  'fr': {'prompt': '$\\triangle ABC$ tourne autour de $O$ et '
                                                   "devient $\\triangle A'B'C'$. On a $AB=7$ et "
                                                   '$\\angle A=40^{\\circ}$. Donne la longueur de '
                                                   "$A'B'$ et la mesure de $\\angle A'$ (dans cet "
                                                   'ordre, séparées par un point-virgule).'},
                                  'it': {'prompt': '$\\triangle ABC$ viene ruotato attorno a $O$ e '
                                                   "diventa $\\triangle A'B'C'$. Si ha $AB=7$ e "
                                                   '$\\angle A=40^{\\circ}$. Indica la lunghezza '
                                                   "di $A'B'$ e l'ampiezza di $\\angle A'$ (in "
                                                   "quest'ordine, separate da un punto e "
                                                   'virgola).'}}},
 'kb-m-278-q3': {'prompt': 'Im rechtwinkligen Dreieck $ABC$ ist $\\angle C=90^{\\circ}$, $BC=6$, '
                           '$\\tan A=\\frac{3}{4}$. Berechne die Längen von $AC$ und $AB$. (In '
                           'dieser Reihenfolge, durch ein Semikolon getrennt)',
                 'correct_answer': '8; 10',
                 'accepted_answers': ['8;10',
                                      '8 ; 10',
                                      '8 ;10',
                                      '8, 10',
                                      '8 10',
                                      'AC=8, AB=10',
                                      'AC=8,AB=10',
                                      'AC=8; AB=10',
                                      'AC=8;AB=10'],
                 'explanation': 'Aus $\\tan A=\\frac{BC}{AC}=\\frac{3}{4}$ folgt $AC=8$; nach dem '
                                'Satz des Pythagoras ist $AB=\\sqrt{36+64}=10$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the right-angled triangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=6$, $\\tan '
                                                   'A=\\frac{3}{4}$. Find the lengths of $AC$ and '
                                                   '$AB$. (In this order, separated by a '
                                                   'semicolon)'},
                                  'fr': {'prompt': 'Dans le triangle rectangle $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=6$, $\\tan '
                                                   'A=\\frac{3}{4}$. Calcule les longueurs $AC$ et '
                                                   '$AB$. (Dans cet ordre, séparées par un '
                                                   'point-virgule)'},
                                  'it': {'prompt': 'Nel triangolo rettangolo $ABC$, $\\angle '
                                                   'C=90^{\\circ}$, $BC=6$, $\\tan '
                                                   'A=\\frac{3}{4}$. Calcola le lunghezze di $AC$ '
                                                   "e $AB$. (In quest'ordine, separate da un punto "
                                                   'e virgola)'}}},
 'kb-m-253-q3': {'prompt': '$AB$ ist eine Sehne des Kreises um $O$, die Punkte $C$ und $D$ liegen '
                           'auf dem grossen Bogen $AB$, $\\angle ACB=32^{\\circ}$. Berechne '
                           '$\\angle ADB$ und $\\angle AOB$ (in dieser Reihenfolge, durch '
                           'Semikolon getrennt).',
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
                 'explanation': 'Umfangswinkel über demselben Bogen sind gleich gross: $\\angle '
                                'ADB=\\angle ACB=32^{\\circ}$; der Zentriwinkel ist doppelt so '
                                'gross: $\\angle AOB=64^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': '$AB$ is a chord of circle $O$, points $C$ and '
                                                   '$D$ lie on the major arc $AB$, and $\\angle '
                                                   'ACB=32^{\\circ}$. Find $\\angle ADB$ and '
                                                   '$\\angle AOB$ (in this order, separated by a '
                                                   'semicolon).'},
                                  'fr': {'prompt': '$AB$ est une corde du cercle de centre $O$, '
                                                   'les points $C$ et $D$ sont sur le grand arc '
                                                   '$AB$ et $\\angle ACB=32^{\\circ}$. Calcule '
                                                   '$\\angle ADB$ et $\\angle AOB$ (dans cet '
                                                   'ordre, séparés par un point-virgule).'},
                                  'it': {'prompt': '$AB$ è una corda della circonferenza di centro '
                                                   "$O$, i punti $C$ e $D$ stanno sull'arco "
                                                   'maggiore $AB$ e $\\angle ACB=32^{\\circ}$. '
                                                   'Calcola $\\angle ADB$ e $\\angle AOB$ (in '
                                                   "quest'ordine, separati da un punto e "
                                                   'virgola).'}}},
 'kb-p-h092-q2': {'prompt': 'Ein Körper der Masse 2 kg ruht auf einer reibungsfreien waagrechten '
                            'Fläche. Eine konstante waagrechte Kraft von 6 N wirkt 3 s lang auf '
                            'ihn. Wie viele m/s beträgt seine Endgeschwindigkeit? (nur Zahl)',
                  'correct_answer': '9',
                  'accepted_answers': ['9 m/s'],
                  'explanation': 'Aus $Ft = mv - 0$ folgt $v = \\frac{Ft}{m} = 6 \\times 3 / 2 = '
                                 '9$ m/s. Wer die Masse vergisst und nur Ft rechnet, erhält 18.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A body of mass 2 kg is at rest on a '
                                                    'frictionless horizontal surface. A constant '
                                                    'horizontal force of 6 N acts on it for 3 s. '
                                                    'How many m/s is its final speed? (number '
                                                    'only)'},
                                   'fr': {'prompt': 'Un corps de 2 kg est au repos sur une surface '
                                                    'horizontale sans frottement. Une force '
                                                    'horizontale constante de 6 N agit sur lui '
                                                    'pendant 3 s. Combien de m/s vaut sa vitesse '
                                                    'finale\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un corpo di massa 2 kg è fermo su una '
                                                    'superficie orizzontale senza attrito. Una '
                                                    'forza orizzontale costante di 6 N agisce su '
                                                    'di esso per 3 s. Quanti m/s vale la sua '
                                                    'velocità finale? (solo il numero)'}}},
 'kb-p-h128-q3': {'prompt': 'Zwei waagrechte parallele Schienen haben den Abstand 0.4 m, Reibung '
                            'wird vernachlässigt, das homogene Magnetfeld $B = 1.0$ T steht '
                            'senkrecht zur Schienenebene. Ein Metallstab der Masse 0.1 kg startet '
                            'aus der Ruhe unter einer konstanten waagrechten Zugkraft $F = 0.8$ N; '
                            'der Gesamtwiderstand des Kreises beträgt 0.8 Ω. Welche '
                            'Endgeschwindigkeit erreicht der Stab in m/s? (nur Zahl)',
                  'correct_answer': '4',
                  'accepted_answers': ['4 m/s'],
                  'explanation': 'Bei der Endgeschwindigkeit ist die Beschleunigung null: $F = BIL '
                                 '= \\frac{B^{2}L^{2}v}{R}$, also $v = \\frac{FR}{B^{2}L^{2}} = '
                                 '0.8 \\times 0.8 : (1 \\times 0.16) = 4$ m/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Two horizontal parallel rails are 0.4 m '
                                                    'apart, friction is negligible, and the '
                                                    'uniform field $B = 1.0$ T is perpendicular to '
                                                    'the plane of the rails. A 0.1 kg metal rod '
                                                    'starts from rest under a constant horizontal '
                                                    'pull $F = 0.8$ N; the total resistance of the '
                                                    'circuit is 0.8 Ω. What terminal velocity does '
                                                    'the rod reach in m/s? (number only)'},
                                   'fr': {'prompt': 'Deux rails parallèles horizontaux sont '
                                                    'distants de 0.4 m, sans frottement, dans un '
                                                    'champ uniforme $B = 1.0$ T perpendiculaire à '
                                                    'leur plan. Une tige métallique de 0.1 kg part '
                                                    "du repos sous l'effet d'une force de traction "
                                                    'horizontale constante $F = 0.8$ N\xa0; la '
                                                    'résistance totale du circuit est 0.8 Ω. '
                                                    'Quelle vitesse limite la tige atteint-elle en '
                                                    'm/s\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Due binari paralleli orizzontali distano 0.4 '
                                                    "m, l'attrito è trascurabile e il campo "
                                                    'uniforme $B = 1.0$ T è perpendicolare al loro '
                                                    'piano. Una sbarra metallica di 0.1 kg parte '
                                                    'da ferma sotto una forza di trazione '
                                                    'orizzontale costante $F = 0.8$ N; la '
                                                    'resistenza totale del circuito è 0.8 Ω. Quale '
                                                    'velocità limite raggiunge la sbarra in m/s? '
                                                    '(solo il numero)'}}},
 'kb-m-p196-q2': {'prompt': 'Wie viel sind 10% von 200?',
                  'correct_answer': '20',
                  'explanation': '$200\\times 0.1 = 20$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 10% of 200?'},
                                   'fr': {'prompt': 'Combien font 10% de 200\xa0?'},
                                   'it': {'prompt': 'Quanto fa il 10% di 200?'}}},
 'kb-m-295-q2': {'prompt': 'In einem Kreisdiagramm macht ein Teil 40 % des Ganzen aus. Wie gross '
                           'ist sein Mittelpunktswinkel in Grad?',
                 'correct_answer': '144',
                 'accepted_answers': ['144°', '144 Grad'],
                 'explanation': 'Mittelpunktswinkel $= 40\\,\\% \\times 360^{\\circ} = '
                                '144^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In a pie chart one part makes up 40% of the '
                                                   'whole. What is its central angle in degrees?'},
                                  'fr': {'prompt': 'Dans un diagramme circulaire, une partie '
                                                   'représente 40 % du total. Quel est son angle '
                                                   'au centre en degrés\xa0?'},
                                  'it': {'prompt': 'In un diagramma a torta una parte corrisponde '
                                                   'al 40% del totale. Quanto misura il suo angolo '
                                                   'al centro in gradi?'}}},
 'prozentrechnung-l1-c1': {'prompt': 'Berechne 25% von 80.',
                           'correct_answer': '20',
                           'explanation': '25% von 80 = 0.25 × 80 = 20.',
                           'subject_id': 'mathematics',
                           'translations': {'en': {'prompt': 'Calculate 25% of 80.'},
                                            'fr': {'prompt': 'Calcule 25 % de 80.'},
                                            'it': {'prompt': 'Calcola il 25 % di 80.'}}},
 'kb-m-p196-q1': {'prompt': 'Wie viel sind 25% von 80?',
                  'correct_answer': '20',
                  'explanation': '$80\\times 0.25 = 20$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 25% of 80?'},
                                   'fr': {'prompt': 'Combien font 25% de 80\xa0?'},
                                   'it': {'prompt': 'Quanto fa il 25% di 80?'}}},
 'kb-m-p194-q2': {'prompt': 'Wie viel sind 50% von 100?',
                  'correct_answer': '50',
                  'explanation': 'Die Hälfte von 100 ist 50.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 50% of 100?'},
                                   'fr': {'prompt': 'Combien font 50% de 100\xa0?'},
                                   'it': {'prompt': 'Quanto fa il 50% di 100?'}}},
 'kb-m-p205-q1': {'prompt': 'Wie viel sind 20% von 50?',
                  'correct_answer': '10',
                  'explanation': '$50\\times 20\\% = 50\\times 0.2 = 10$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is 20% of 50?'},
                                   'fr': {'prompt': 'Combien font 20% de 50\xa0?'},
                                   'it': {'prompt': 'Quanto fa il 20% di 50?'}}},
 'kb-m-h059-q3': {'prompt': 'Der Radius ist 3, der Mittelpunktswinkel 120°. Wie lang ist der '
                            'Bogen? Gib das Ergebnis exakt mit $\\pi$ an.',
                  'correct_answer': '2π',
                  'accepted_answers': ['2pi', '2·π', '2*π', '2×π'],
                  'explanation': 'Die Formel $l=|\\alpha |r$ gilt nur im Bogenmass. Zuerst '
                                 'umrechnen: $120^{\\circ}=\\frac{120}{180}\\times\\pi '
                                 '=\\frac{2\\pi}{3}$. Dann $l=\\frac{2\\pi}{3}\\times 3=2\\pi$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The radius is 3 and the central angle is '
                                                    '120°. What is the arc length? Give the exact '
                                                    'result in terms of $\\pi$.'},
                                   'fr': {'prompt': "Le rayon vaut 3 et l'angle au centre 120°. "
                                                    "Quelle est la longueur de l'arc\xa0? Donne le "
                                                    'résultat exact avec $\\pi$.'},
                                   'it': {'prompt': "Il raggio è 3 e l'angolo al centro 120°. "
                                                    "Quanto è lungo l'arco? Dai il risultato "
                                                    'esatto con $\\pi$.'}}},
 'kb-m-h066-q3': {'prompt': 'Wie gross ist die kleinste positive Periode von $y=\\sin x$? ($x$ im '
                            'Bogenmass)',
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
                  'explanation': 'Der Sinus wiederholt sich erstmals nach einer vollen Umdrehung: '
                                 '$T=2\\pi$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'What is the smallest positive period of '
                                                    '$y=\\sin x$? ($x$ in radians)'},
                                   'fr': {'prompt': 'Quelle est la plus petite période positive de '
                                                    '$y=\\sin x$\xa0? ($x$ en radians)'},
                                   'it': {'prompt': 'Qual è il periodo minimo positivo di $y=\\sin '
                                                    'x$? ($x$ in radianti)'}}},
 'kb-m-256-q3': {'prompt': 'Ein Bogen ist $4\\pi$ lang, der Radius des Kreises ist 6. Berechne den '
                           'Zentriwinkel des Bogens (in Grad).',
                 'correct_answer': '120',
                 'accepted_answers': ['120°', '120 Grad', 'α=120°'],
                 'explanation': 'Der ganze Umfang ist $2 \\cdot \\pi \\cdot 6 = 12\\pi$. Der Bogen '
                                '$4\\pi$ ist davon $\\frac{4\\pi}{12\\pi} = \\frac{1}{3}$, also '
                                'ist der Zentriwinkel $\\frac{1}{3} \\cdot 360^{\\circ} = '
                                '120^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'An arc has length $4\\pi$ and the radius of '
                                                   'its circle is 6. Find the central angle of the '
                                                   'arc (in degrees).'},
                                  'fr': {'prompt': 'Un arc mesure $4\\pi$ et le rayon du cercle '
                                                   "est 6. Calcule l'angle au centre de cet arc "
                                                   '(en degrés).'},
                                  'it': {'prompt': 'Un arco è lungo $4\\pi$ e il raggio della '
                                                   "circonferenza è 6. Calcola l'angolo al centro "
                                                   "dell'arco (in gradi)."}}},
 'kb-m-257-q4': {'prompt': 'Ein Kreissektor hat die Bogenlänge $4\\pi$ und den Radius 5, sein '
                           'Flächeninhalt ist $k\\pi$. Berechne $k$.',
                 'correct_answer': '10',
                 'accepted_answers': ['k=10'],
                 'explanation': '$\\text{Sektorfläche} = \\text{Bogenlänge} \\cdot \\text{Radius} '
                                ': 2 = 4\\pi \\cdot 5 : 2 = 10\\pi$, also $k = 10$. (Kontrolle: '
                                'Der Umfang ist $10\\pi$, der Bogen $4\\pi$ ist $\\frac{2}{5}$ '
                                'davon; $\\frac{2}{5} \\cdot 25\\pi = 10\\pi$.)',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'A sector has arc length $4\\pi$ and radius 5, '
                                                   'and its area is $k\\pi$. Find $k$.'},
                                  'fr': {'prompt': 'Un secteur a un arc de longueur $4\\pi$ et un '
                                                   'rayon de 5\xa0; son aire vaut $k\\pi$. Calcule '
                                                   '$k$.'},
                                  'it': {'prompt': 'Un settore ha un arco lungo $4\\pi$ e raggio '
                                                   '5; la sua area è $k\\pi$. Calcola $k$.'}}},
 'kb-m-115-q3': {'prompt': 'Die Innenwinkel eines Dreiecks stehen im Verhältnis 2:3:4. Wie viele '
                           'Grad misst der grösste Winkel?',
                 'correct_answer': '80',
                 'accepted_answers': ['80°', '80 Grad'],
                 'explanation': 'Grösster Winkel $= 180^{\\circ}\\times 4:(2+3+4) = 80^{\\circ}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'The interior angles of a triangle are in the '
                                                   'ratio 2:3:4. How many degrees is the largest '
                                                   'angle?'},
                                  'fr': {'prompt': "Les angles intérieurs d'un triangle sont dans "
                                                   'le rapport 2:3:4. Combien de degrés mesure le '
                                                   'plus grand angle\xa0?'},
                                  'it': {'prompt': 'Gli angoli interni di un triangolo stanno nel '
                                                   "rapporto 2:3:4. Quanti gradi misura l'angolo "
                                                   'maggiore?'}}},
 'kb-m-192-q1': {'prompt': 'Im Rechteck $ABCD$ ist $AB=5$ und $AD=3$. Es wird entlang $AE$ '
                           'gefaltet, sodass $B$ auf den Punkt $F$ der Seite $CD$ fällt. Berechne '
                           '$CF$. ($E$ liegt auf $BC$; gib nur die Länge von $CF$ an.)',
                 'correct_answer': '1',
                 'explanation': 'Nach dem Falten ist $AF=AB=5$. Im rechtwinkligen Dreieck $ADF$ '
                                'ist $DF=\\sqrt{5^{2}-3^{2}}=4$, also $CF=CD-DF=5-4=1$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'In the rectangle $ABCD$, $AB=5$ and $AD=3$. It '
                                                   'is folded along $AE$ so that $B$ lands on the '
                                                   'point $F$ on side $CD$. Find $CF$. ($E$ lies '
                                                   'on $BC$; give only the length of $CF$.)'},
                                  'fr': {'prompt': 'Dans le rectangle $ABCD$, $AB=5$ et $AD=3$. On '
                                                   'le plie le long de $AE$ de sorte que $B$ tombe '
                                                   'sur le point $F$ du côté $CD$. Calcule $CF$. '
                                                   '($E$ est sur $BC$\xa0; donne seulement la '
                                                   'longueur de $CF$.)'},
                                  'it': {'prompt': 'Nel rettangolo $ABCD$, $AB=5$ e $AD=3$. Lo si '
                                                   'piega lungo $AE$ in modo che $B$ cada nel '
                                                   'punto $F$ del lato $CD$. Calcola $CF$. ($E$ si '
                                                   'trova su $BC$; indica solo la lunghezza di '
                                                   '$CF$.)'}}},
 'kb-m-h195-q1': {'prompt': 'Der Querschnitt einer Antenne ist $y^{2}=16x$ (Einheit: Meter). Wie '
                            'weit ist der Brennpunkt vom Scheitel entfernt (in m)?',
                  'correct_answer': '4',
                  'accepted_answers': ['4 m', '4 Meter'],
                  'explanation': '$2p=16$, $p=8$, der Abstand vom Brennpunkt zum Scheitel ist '
                                 '$\\frac{p}{2}=4$ m.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The cross-section of an antenna is '
                                                    '$y^{2}=16x$, in metres. How far is the focus '
                                                    'from the vertex (in m)?'},
                                   'fr': {'prompt': "La section d'une antenne est $y^{2}=16x$, en "
                                                    'mètres. À quelle distance du sommet se trouve '
                                                    'le foyer (en m)\xa0?'},
                                   'it': {'prompt': "La sezione di un'antenna è $y^{2}=16x$, in "
                                                    'metri. Quanto dista il fuoco dal vertice (in '
                                                    'm)?'}}},
 'kb-m-h082-q3': {'prompt': '$a=(4, 4)$, $b=(1, 0)$. Berechne den Betrag von $a-b$.',
                  'correct_answer': '5',
                  'explanation': '$a-b=(4-1, 4-0)=(3, 4)$. Betrag: '
                                 '$\\sqrt{3^{2}+4^{2}}=\\sqrt{25}=5$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': '$a=(4, 4)$, $b=(1, 0)$. Find the magnitude of '
                                                    '$a-b$.'},
                                   'fr': {'prompt': '$a=(4 ; 4)$, $b=(1 ; 0)$. Calcule la norme de '
                                                    '$a-b$.'},
                                   'it': {'prompt': '$a=(4; 4)$, $b=(1; 0)$. Calcola il modulo di '
                                                    '$a-b$.'}}},
 'kb-m-h103-q4': {'prompt': 'Berechne $\\frac{1+i}{1-i}$.',
                  'correct_answer': 'i',
                  'accepted_answers': ['0+i', '1i', '0+1i'],
                  'explanation': 'Mit dem konjugierten Nenner $(1+i)$ erweitern: '
                                 '$\\frac{(1+i)^{2}}{(1-i)(1+i)} = \\frac{2i}{2} = i$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Compute $\\frac{1+i}{1-i}$.'},
                                   'fr': {'prompt': 'Calcule $\\frac{1+i}{1-i}$.'},
                                   'it': {'prompt': 'Calcola $\\frac{1+i}{1-i}$.'}}},
 'kb-p-h176-q4': {'prompt': 'Bei der Spaltung eines Uran-235-Kerns werden im Mittel etwa 200 MeV '
                            'frei, $1\\,\\text{MeV} = 1.6\\times 10^{-13}$ J. Angenommen, 235 g '
                            'Uran-235 ($6.0\\times 10^{23}$ Kerne) werden vollständig gespalten: '
                            'Wie viele $\\times 10^{13}$ J werden insgesamt frei? (nur Zahl '
                            'eingeben)',
                  'correct_answer': '1.92',
                  'accepted_answers': ['1.92×10¹³ J',
                                       '1.92 × 10^13 J',
                                       '1.92*10^13 J',
                                       '1.9',
                                       '1.92×10¹³',
                                       '1.92×10^13',
                                       '1.92e13',
                                       '1.92e13 J'],
                  'explanation': 'Pro Kern werden $200\\,\\text{MeV} = 3.2\\times 10^{-11}$ J '
                                 'frei, insgesamt $E = 6.0\\times 10^{23} \\times 3.2\\times '
                                 '10^{-11}\\,\\text{J} = 1.92\\times 10^{13}$ J; das entspricht '
                                 'etwa der Verbrennungsenergie von 650 t Steinkohle. Die '
                                 'Umrechnung von MeV in J darf man nicht vergessen.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Each fission of a uranium-235 nucleus '
                                                    'releases on average about 200 MeV, '
                                                    '$1\\,\\text{MeV} = 1.6\\times 10^{-13}$ J. '
                                                    'Suppose 235 g of uranium-235 ($6.0\\times '
                                                    '10^{23}$ nuclei) undergo fission completely: '
                                                    'how many $\\times 10^{13}$ J are released in '
                                                    'total? (enter the number only)'},
                                   'fr': {'prompt': "La fission d'un noyau d'uranium 235 libère en "
                                                    'moyenne environ 200 MeV, $1\\,\\text{MeV} = '
                                                    "1.6\\times 10^{-13}$ J. Si 235 g d'uranium "
                                                    '235 ($6.0\\times 10^{23}$ noyaux) subissent '
                                                    'entièrement la fission, combien de $\\times '
                                                    '10^{13}$ J sont libérés au total\xa0? '
                                                    "(n'indique que le nombre)"},
                                   'it': {'prompt': 'La fissione di un nucleo di uranio 235 libera '
                                                    'in media circa 200 MeV, $1\\,\\text{MeV} = '
                                                    '1.6\\times 10^{-13}$ J. Se 235 g di uranio '
                                                    '235 ($6.0\\times 10^{23}$ nuclei) subiscono '
                                                    'tutti la fissione, quanti $\\times 10^{13}$ J '
                                                    'vengono liberati in totale? (inserisci solo '
                                                    'il numero)'}}},
 'kb-p-h148-q3': {'prompt': 'Die Temperatur einer bestimmten Gasmenge steigt von 27 °C auf 127 °C. '
                            'Auf das Wievielfache steigt die mittlere kinetische Energie der '
                            'Wärmebewegung der Moleküle? (absolute Temperatur $T = t + 273$ K, auf '
                            'zwei Dezimalstellen runden, nur Zahl eingeben)',
                  'correct_answer': '1.33',
                  'explanation': 'Die mittlere kinetische Energie ist proportional zur absoluten '
                                 'Temperatur: $\\frac{127 + 273}{27 + 273} = \\frac{400}{300} '
                                 '\\approx 1.33$. Das Verhältnis der Celsius-Temperaturen '
                                 '$\\frac{127}{27} \\approx 4.7$ ist falsch.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'The temperature of a fixed mass of gas rises '
                                                    'from 27 °C to 127 °C. By what factor does the '
                                                    "average kinetic energy of the molecules' "
                                                    'thermal motion increase? (Absolute '
                                                    'temperature $T = t + 273$ K; round to two '
                                                    'decimal places, enter the number only)'},
                                   'fr': {'prompt': "La température d'une masse donnée de gaz "
                                                    'passe de 27 °C à 127 °C. Par quel facteur '
                                                    "l'énergie cinétique moyenne de l'agitation "
                                                    'thermique des molécules est-elle '
                                                    'multipliée\xa0? (température absolue $T = t + '
                                                    "273$ K, arrondis à deux décimales, n'indique "
                                                    'que le nombre)'},
                                   'it': {'prompt': 'La temperatura di una data massa di gas sale '
                                                    'da 27 °C a 127 °C. Per quale fattore viene '
                                                    "moltiplicata l'energia cinetica media del "
                                                    'moto di agitazione termica delle molecole? '
                                                    '(temperatura assoluta $T = t + 273$ K, '
                                                    'arrotonda a due decimali, inserisci solo il '
                                                    'numero)'}}},
 'kb-p-h041-q3': {'prompt': 'Ein Planet hat die 8-fache Masse und den 2-fachen Radius der Erde. '
                            'Das Wievielfache der Fallbeschleunigung an der Erdoberfläche beträgt '
                            'die Fallbeschleunigung an seiner Oberfläche? (nur Zahl)',
                  'correct_answer': '2',
                  'explanation': '$g = \\frac{GM}{R^{2}}$, also $\\frac{g_{P}}{g_{E}} = 8 : 2^{2} '
                                 '= 2$. Wer vergisst, den Radius zu quadrieren, erhält 4; wer $g$ '
                                 'irrtümlich proportional zum Radius annimmt, erhält 16.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A planet has 8 times the mass and 2 times the '
                                                    'radius of the Earth. How many times the '
                                                    "gravitational acceleration at the Earth's "
                                                    'surface is the gravitational acceleration at '
                                                    'its surface? (number only)'},
                                   'fr': {'prompt': 'Une planète a une masse 8 fois et un rayon 2 '
                                                    'fois plus grands que ceux de la Terre. '
                                                    "L'accélération de la pesanteur à sa surface "
                                                    'vaut combien de fois celle à la surface de la '
                                                    'Terre\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un pianeta ha una massa 8 volte e un raggio 2 '
                                                    "volte quelli della Terra. L'accelerazione di "
                                                    'gravità sulla sua superficie è pari a quante '
                                                    'volte quella sulla superficie terrestre? '
                                                    '(solo il numero)'}}},
 'kb-m-h112-q1': {'prompt': 'Der Radius einer Kugel wird verdoppelt. Das Wievielfache des '
                            'ursprünglichen Volumens hat die Kugel jetzt?',
                  'correct_answer': '8',
                  'accepted_answers': ['8-fach',
                                       '8-mal',
                                       '8 mal',
                                       '8x',
                                       'das 8-fache',
                                       '8 fach',
                                       '8-fache',
                                       'achtfach',
                                       'achtmal',
                                       'das Achtfache',
                                       'Achtfache',
                                       '8×'],
                  'explanation': 'Das Volumen wächst mit der dritten Potenz des Radius: $2^{3}=8$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'The radius of a sphere is doubled. How many '
                                                    'times the original volume does the sphere now '
                                                    'have?'},
                                   'fr': {'prompt': "On double le rayon d'une boule. Par combien "
                                                    'son volume est-il multiplié\xa0?'},
                                   'it': {'prompt': 'Il raggio di una sfera viene raddoppiato. Per '
                                                    'quanto viene moltiplicato il suo volume?'}}},
 'kb-m-287-q1': {'prompt': 'Du wirfst zwei Münzen. Wie gross ist die Wahrscheinlichkeit, dass '
                           'beide Kopf zeigen? (faire Münzen; als vollständig gekürzter Bruch)',
                 'correct_answer': '1/4',
                 'explanation': 'Mit Tabelle oder Baumdiagramm erhält man (Kopf, Kopf), (Kopf, '
                                'Zahl), (Zahl, Kopf), (Zahl, Zahl): 4 gleich wahrscheinliche '
                                'Ergebnisse. Zweimal Kopf ist nur 1 davon, Wahrscheinlichkeit '
                                '$\\frac{1}{4}$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'You toss two coins. What is the probability '
                                                   'that both show heads? (Fair coins; give a '
                                                   'fraction in lowest terms)'},
                                  'fr': {'prompt': 'Tu lances deux pièces. Quelle est la '
                                                   "probabilité d'obtenir face avec les deux\xa0? "
                                                   '(Pièces équilibrées\xa0; donne une fraction '
                                                   'irréductible)'},
                                  'it': {'prompt': 'Lanci due monete. Qual è la probabilità che '
                                                   'escano due teste? (Monete equilibrate; scrivi '
                                                   'una frazione ridotta ai minimi termini)'}}},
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
 'kb-p-h042-q4': {'prompt': 'Nimm für die erste kosmische Geschwindigkeit der Erde 8 km/s an. Ein '
                            'Planet hat $\\frac{1}{8}$ der Erdmasse und $\\frac{1}{2}$ des '
                            'Erdradius. Wie gross ist seine erste kosmische Geschwindigkeit in '
                            'km/s? (nur Zahl)',
                  'correct_answer': '4',
                  'accepted_answers': ['4 km/s'],
                  'explanation': '$v = \\sqrt{\\frac{GM}{R}}$, also $\\frac{v_{P}}{v_{E}} = '
                                 '\\sqrt{\\frac{\\frac{1}{8}}{\\frac{1}{2}}} = '
                                 '\\sqrt{\\frac{1}{4}} = \\frac{1}{2}$ und damit $v_{P} = 4$ km/s.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': "Take the Earth's first cosmic velocity as 8 "
                                                    'km/s. A planet has $\\frac{1}{8}$ of the '
                                                    "Earth's mass and $\\frac{1}{2}$ of its "
                                                    "radius. What is the planet's first cosmic "
                                                    'velocity in km/s? (number only)'},
                                   'fr': {'prompt': 'On prend 8 km/s pour la première vitesse '
                                                    'cosmique de la Terre. Une planète a une masse '
                                                    'égale à $\\frac{1}{8}$ de celle de la Terre '
                                                    'et un rayon égal à $\\frac{1}{2}$ de celui de '
                                                    'la Terre. Quelle est sa première vitesse '
                                                    'cosmique en km/s\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Si prenda 8 km/s come prima velocità cosmica '
                                                    'della Terra. Un pianeta ha $\\frac{1}{8}$ '
                                                    'della massa terrestre e $\\frac{1}{2}$ del '
                                                    'raggio terrestre. Qual è la sua prima '
                                                    'velocità cosmica in km/s? (solo il numero)'}}},
 'kb-p-h097-q3': {'prompt': 'Eine Rakete mit der Gesamtmasse 500 kg ruht im Weltraum und stösst '
                            'schlagartig 20 kg Gas nach hinten aus; das Gas hat gegenüber dem '
                            'Inertialsystem, in dem die Rakete vorher ruhte, die Geschwindigkeit '
                            '240 m/s. Wie viele m/s beträgt danach die Geschwindigkeit der Rakete? '
                            '(nur Zahl)',
                  'correct_answer': '10',
                  'accepted_answers': ['10 m/s'],
                  'explanation': 'Flugrichtung der Rakete positiv, Impulserhaltung: $0 = (500 - '
                                 '20)v - 20 \\times 240$, $v = \\frac{4800}{480} = 10$ m/s. '
                                 'Achtung: Nach dem Ausstoss hat die Rakete die Masse 480 kg, '
                                 'nicht 500 kg; mit 500 erhält man 9.6.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'A rocket of total mass 500 kg is at rest in '
                                                    'space and suddenly ejects 20 kg of gas '
                                                    'backwards; the gas moves at 240 m/s relative '
                                                    'to the inertial frame in which the rocket was '
                                                    "at rest. How many m/s is the rocket's speed "
                                                    'afterwards? (number only)'},
                                   'fr': {'prompt': 'Une fusée de masse totale 500 kg est au repos '
                                                    "dans l'espace et éjecte brusquement 20 kg de "
                                                    "gaz vers l'arrière\xa0; le gaz a une vitesse "
                                                    'de 240 m/s par rapport au référentiel '
                                                    'galiléen dans lequel la fusée était au repos. '
                                                    'Combien de m/s vaut ensuite la vitesse de la '
                                                    'fusée\xa0? (nombre seulement)'},
                                   'it': {'prompt': 'Un razzo di massa totale 500 kg è fermo nello '
                                                    "spazio ed espelle all'improvviso 20 kg di gas "
                                                    "all'indietro; il gas ha una velocità di 240 "
                                                    'm/s rispetto al sistema inerziale in cui il '
                                                    'razzo era fermo. Quanti m/s vale poi la '
                                                    'velocità del razzo? (solo il numero)'}}},
 'kb-p-h009-q4': {'prompt': 'Von einem Dachrand fällt in gleichen Zeitabständen je ein '
                            'Wassertropfen. Wenn der 1. Tropfen gerade den Boden erreicht, löst '
                            'sich der 5. Tropfen gerade vom Dachrand. Der Dachrand ist 3.2 m über '
                            'dem Boden. Wie gross ist in diesem Moment der Abstand zwischen dem 2. '
                            'und dem 3. Tropfen in m? (nur Zahlenwert)',
                  'correct_answer': '1',
                  'accepted_answers': ['1 m'],
                  'explanation': 'Zwischen dem 1. und dem 5. Tropfen liegen 4 gleiche '
                                 'Zeitabstände. Bei einer gleichmässig beschleunigten Bewegung aus '
                                 'der Ruhe verhalten sich die Wege in aufeinanderfolgenden '
                                 'gleichen Zeitabschnitten wie 1:3:5:7, zusammen 16 Teile; ein '
                                 'Teil ist $\\frac{3.2}{16} = 0.2$ m. Von oben gezählt ist der '
                                 'Abschnitt zwischen dem 2. und dem 3. Tropfen der 3. Abschnitt '
                                 'mit 5 Teilen: $5 \\times 0.2 = 1$ m.',
                  'subject_id': 'physics',
                  'translations': {'en': {'prompt': 'Water drips from the edge of a roof at equal '
                                                    'time intervals. When the 1st drop just '
                                                    'reaches the ground, the 5th drop is just '
                                                    'leaving the roof edge. The roof edge is 3.2 m '
                                                    'above the ground. What is the distance '
                                                    'between the 2nd and the 3rd drop at this '
                                                    'moment, in m? (number only)'},
                                   'fr': {'prompt': "Des gouttes d'eau tombent du bord d'un toit à "
                                                    "intervalles de temps égaux. À l'instant où la "
                                                    '1re goutte atteint le sol, la 5e goutte se '
                                                    'détache du bord du toit. Le bord du toit est '
                                                    'à 3.2 m du sol. Quelle est à cet instant la '
                                                    'distance entre la 2e et la 3e goutte, en m\xa0'
                                                    '? (valeur numérique seulement)'},
                                   'it': {'prompt': "Da un cornicione cade una goccia d'acqua a "
                                                    "intervalli di tempo uguali. Nell'istante in "
                                                    'cui la 1ª goccia tocca il suolo, la 5ª goccia '
                                                    'si stacca dal cornicione. Il cornicione è a '
                                                    "3.2 m dal suolo. Quanto vale in quell'istante "
                                                    'la distanza tra la 2ª e la 3ª goccia, in m? '
                                                    '(solo il valore numerico)'}}},
 'kb-m-101-q2': {'prompt': 'Wer den Bus statt des Autos nimmt, stösst pro Fahrtag 1.5 kg '
                           '$\\text{CO}_{2}$ weniger aus. An wie vielen Fahrtagen muss man in '
                           'einem Jahr mindestens den Bus nehmen, damit man mindestens 250 kg '
                           '$\\text{CO}_{2}$ einspart?',
                 'correct_answer': '167',
                 'accepted_answers': ['167 Tage', '167 Fahrtage', 'x=167'],
                 'explanation': 'Bei $x$ Fahrtagen gilt $1.5x\\ge 250$, also '
                                '$x\\ge\\frac{250}{1.5}\\approx 166.7$. $x$ ist ganzzahlig, also '
                                'mindestens 167 Fahrtage (an 166 Tagen wären es nur 249 kg).',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Taking the bus instead of the car saves 1.5 kg '
                                                   'of $\\text{CO}_{2}$ per travel day. On how '
                                                   'many travel days in a year must you take the '
                                                   'bus at least to save at least 250 kg of '
                                                   '$\\text{CO}_{2}$?'},
                                  'fr': {'prompt': 'Prendre le bus au lieu de la voiture permet '
                                                   "d'émettre 1.5 kg de $\\text{CO}_{2}$ de moins "
                                                   'par jour de trajet. Combien de jours par an '
                                                   'faut-il au minimum prendre le bus pour '
                                                   'économiser au moins 250 kg de '
                                                   '$\\text{CO}_{2}$\xa0?'},
                                  'it': {'prompt': "Prendendo l'autobus invece dell'auto si "
                                                   'emettono 1.5 kg di $\\text{CO}_{2}$ in meno '
                                                   'per giorno di viaggio. In quanti giorni '
                                                   "all'anno bisogna prendere l'autobus come "
                                                   'minimo per risparmiare almeno 250 kg di '
                                                   '$\\text{CO}_{2}$?'}}},
 'kb-m-046-q1': {'prompt': 'Lena braucht allein 6 Tage für eine Arbeit, Marco allein 12 Tage. Wie '
                           'viele Tage brauchen sie zusammen? (Einheit: Tage)',
                 'correct_answer': '4',
                 'accepted_answers': ['4 Tage', 'x=4'],
                 'explanation': 'Zusammen brauchen sie $x$ Tage; die ganze Arbeit ist 1. Dann gilt '
                                '$\\left(\\frac{1}{6}+\\frac{1}{12}\\right)x=1$, also '
                                '$\\left(\\frac{1}{4}\\right)x=1$ und $x=4$.',
                 'subject_id': 'mathematics',
                 'translations': {'en': {'prompt': 'Lena needs 6 days to do a job alone, Marco '
                                                   'needs 12 days. How many days do they need '
                                                   'together? (Unit: days)'},
                                  'fr': {'prompt': 'Lena met 6 jours pour faire un travail seule, '
                                                   'Marco 12 jours. Combien de jours leur faut-il '
                                                   'ensemble\xa0? (Unité\xa0: jours)'},
                                  'it': {'prompt': 'Lena impiega 6 giorni a svolgere un lavoro da '
                                                   'sola, Marco 12 giorni. Quanti giorni impiegano '
                                                   'insieme? (Unità: giorni)'}}},
 'zap-stoa-zap1-2018-6-v1': {'prompt': 'Eine Maschine schneidet Kordeln für Turnsäckli; jedes '
                                       'Turnsäckli braucht 2 Kordeln von je 90 cm. In die Maschine '
                                       'wird eine Rolle mit 216 m Kordel eingelegt. Nachdem die '
                                       'Kordeln für 40 Turnsäckli geschnitten sind, merkt die '
                                       'Kontrolleurin, dass die Maschine auf 96 cm pro Kordel '
                                       'eingestellt war. Auf welche Länge in cm muss sie die '
                                       'Maschine jetzt einstellen, damit die Rolle trotzdem für '
                                       'gleich viele Turnsäckli reicht wie ursprünglich geplant?',
                             'correct_answer': '87',
                             'accepted_answers': ['87 cm', '87 Zentimeter', '0.87 m'],
                             'explanation': 'Geplant: $21600$ cm $: 180$ cm $= 120$ Turnsäckli.\n'
                                            'Verbraucht: $40 \\cdot 2 \\cdot 96 = 7680$ cm; es '
                                            'bleiben $13920$ cm für $80$ Turnsäckli.\n'
                                            '$13920 : 80 = 174$ cm pro Turnsäckli, also $174 : 2 = '
                                            '87$ cm pro Kordel.',
                             'subject_id': 'math',
                             'translations': {'en': {'prompt': 'A machine cuts cords for gym bags; '
                                                               'each gym bag needs 2 cords of 90 '
                                                               'cm each. A roll with 216 m of cord '
                                                               'is loaded into the machine. After '
                                                               'the cords for 40 gym bags have '
                                                               'been cut, the inspector notices '
                                                               'that the machine was set to 96 cm '
                                                               'per cord. To what length in cm '
                                                               'must she now set the machine so '
                                                               'that the roll is still enough for '
                                                               'as many gym bags as originally '
                                                               'planned?'},
                                              'fr': {'prompt': 'Une machine coupe des cordelettes '
                                                               'pour des sacs de gym\xa0; chaque '
                                                               'sac de gym a besoin de 2 '
                                                               'cordelettes de 90 cm chacune. On '
                                                               'place dans la machine un rouleau '
                                                               'de 216 m de cordelette. Après 40 '
                                                               'sacs de gym terminés, la '
                                                               'contrôleuse remarque que la '
                                                               'machine était réglée sur 96 cm par '
                                                               'cordelette. Sur quelle longueur en '
                                                               'cm doit-elle maintenant régler la '
                                                               'machine pour que le rouleau donne '
                                                               'quand même autant de sacs que '
                                                               'prévu au départ\xa0?'},
                                              'it': {'prompt': 'Una macchina taglia cordoncini per '
                                                               'sacchetti della ginnastica; ogni '
                                                               'sacchetto ha bisogno di 2 '
                                                               'cordoncini di 90 cm ciascuno. '
                                                               'Nella macchina viene inserito un '
                                                               'rotolo con 216 m di cordoncino. '
                                                               'Dopo 40 sacchetti finiti, la '
                                                               'controllora si accorge che la '
                                                               'macchina era regolata su 96 cm per '
                                                               'cordoncino. Su quale lunghezza in '
                                                               'cm deve ora regolare la macchina '
                                                               'perché dal rotolo escano comunque '
                                                               'tanti sacchetti quanti previsti '
                                                               "all'inizio?"}}},
 'kb-m-h018-q4': {'prompt': 'Es gilt $a-b=5$. Welche der beiden Zahlen ist grösser, $a$ oder $b$?',
                  'correct_answer': 'a',
                  'accepted_answers': ['a>b', 'b<a', 'a ist grösser', 'a ist grösser als b'],
                  'explanation': 'Die Differenz $a-b=5$ ist positiv, also ist $a$ grösser als $b$ '
                                 '$(a>b)$.',
                  'subject_id': 'mathematics',
                  'translations': {'en': {'prompt': 'Given $a-b=5$. Which of the two numbers is '
                                                    'larger, $a$ or $b$?'},
                                   'fr': {'prompt': 'On a $a-b=5$. Lequel des deux nombres est le '
                                                    'plus grand, $a$ ou $b$\xa0?'},
                                   'it': {'prompt': 'Vale $a-b=5$. Quale dei due numeri è '
                                                    'maggiore, $a$ o $b$?'}}}}

# (exercise, languages of the reader, answer)
RIGHT = [
    ('kb-m-234-q4', ('de', 'en', 'fr', 'it'), 'm=-3; x=-1'),
    ('kb-m-234-q4', ('de', 'en', 'fr', 'it'), '-3; -1'),
    ('kb-m-234-q4', ('de', 'en', 'fr', 'it'), 'm=-3; -1'),
    ('kb-m-246-q3', ('de', 'en', 'fr', 'it'), 'x=4; y=3'),
    ('kb-m-246-q3', ('de', 'en', 'fr', 'it'), '4; 3'),
    ('kb-m-246-q3', ('de', 'en', 'fr', 'it'), '(4|3)'),
    ('kb-m-246-q4', ('de', 'en', 'fr', 'it'), 'x=-1; y=4'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), '16; 8'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), 'm=16; n=8'),
    ('kb-m-085-q2', ('de', 'en', 'fr', 'it'), 'a=3; b=4'),
    ('kb-m-100-q1', ('de', 'en', 'fr', 'it'), 'x=5; x=6'),
    ('kb-m-h025-q3', ('de', 'en', 'fr', 'it'), 'k=3+1; k=4'),
    ('kb-m-219-q3', ('de', 'en', 'fr', 'it'), 'a=2; b=-1; c=-3'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x=2; x=-2'),
    ('kb-m-156-q3', ('de', 'en', 'fr', 'it'), 'x=2 oder x=-2'),
    ('kb-m-245-q2', ('de', 'en', 'fr', 'it'), '7; 40'),
    ('kb-m-245-q2', ('de', 'en', 'fr', 'it'), '7; 40°'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), '8; 10'),
    ('kb-m-253-q3', ('de', 'en', 'fr', 'it'), '32°; 64'),
    ('kb-m-253-q3', ('de', 'en', 'fr', 'it'), '32°; 64°'),
    ('kb-m-253-q3', ('de', 'en', 'fr', 'it'), '32; 64°'),
    ('kb-m-253-q3', ('de', 'en', 'fr', 'it'), '32; 64'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), '9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v=9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v_E=9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v_End=9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v_f=9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v_final=9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v_e=9 m/s'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), '4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v=4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v_E=4'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '10%=20'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '100%=200; 10%=20'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '1%=2; 10%=20'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '10% = 20'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '40%=144°'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '10%=36°; 40%=144°'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '10%=36; 36·4=144'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '40%=144'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '100%=360°; 40%=144°'),
    ('prozentrechnung-l1-c1', ('de', 'en', 'fr', 'it'), '25%=20'),
    ('kb-m-p196-q1', ('de', 'en', 'fr', 'it'), '25%=20'),
    ('kb-m-p194-q2', ('de', 'en', 'fr', 'it'), '50%=50'),
    ('kb-m-p205-q1', ('de', 'en', 'fr', 'it'), '20%=10'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2*pi'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2·pi'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2×pi'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), 'l=2*pi'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2pi'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2*π'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2 pi'),
    ('kb-m-h066-q3', ('de', 'en', 'fr', 'it'), '2*pi'),
    ('kb-m-h066-q3', ('de', 'en', 'fr', 'it'), '2·pi'),
    ('kb-m-h066-q3', ('de', 'en', 'fr', 'it'), 'T=2*pi'),
    ('kb-m-256-q3', ('de', 'en', 'fr', 'it'), '4π/12π=1/3; 1/3·360=120'),
    ('kb-m-256-q3', ('de', 'en', 'fr', 'it'), '4pi/12pi=1/3; 1/3·360=120'),
    ('kb-m-256-q3', ('de', 'en', 'fr', 'it'), '4π/(12π)=1/3; 1/3·360=120°'),
    ('kb-m-257-q4', ('de', 'en', 'fr', 'it'), '4π·5:2=10π; k=10'),
    ('kb-m-257-q4', ('de', 'en', 'fr', 'it'), '4π·5/2=10π; k=10'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4x=80'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4·20=80'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180, x=20, 4x=80'),
    ('kb-m-192-q1', ('de', 'en', 'fr', 'it'), 'x²=16; x=4; 5-4=1'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), 'p/2=4'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), 'p=8; p/2=4'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), '2p=16; p=8; p/2=4'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), '2p=16; p=8; 8/2=4'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '|a-b|=√25=5'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '|a-b|=√(3²+4²)=5'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '|a-b|=5'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '√(3²+4²)=5'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '|a-b|=√(3²+4²)=√25=5'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '2i/2=i'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '(1+i)²/2=i'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '(1+i)²=2i; 2i/2=i'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '2i·0.5=i'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '2i:2=i'),
    ('kb-p-h176-q4', ('de', 'en', 'fr', 'it'), '6·10^23·3.2·10^-11=1.92·10^13'),
    ('kb-p-h176-q4', ('de', 'en', 'fr', 'it'), '1.92·10^13'),
    ('kb-p-h176-q4', ('de', 'en', 'fr', 'it'), '6·10^23·3.2·10^-11=1.92·10^13 J'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '127+273=400; 27+273=300; 400/300=1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '127+273=400; 27+273=300; 400/300≈1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '400/300=1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33 mal'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33-fach'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), 'Faktor 1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '×1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33 times'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33x'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), 'by a factor of 1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33 fois'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33 volte'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), 'facteur 1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), 'fattore 1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), 'um den Faktor 1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), 'das 1.33-fache'),
    ('kb-p-h041-q3', ('de', 'en', 'fr', 'it'), 'Faktor 2'),
    ('kb-p-h041-q3', ('de', 'en', 'fr', 'it'), 'by a factor of 2'),
    ('kb-m-h112-q1', ('de', 'en', 'fr', 'it'), 'Faktor 8'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(KK)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(K,K)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(Kopf, Kopf)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(2 Kopf)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(beide Kopf)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(Kopf und Kopf)=1/4'),
    ('kb-m-287-q1', ('en',), 'P(HH)=1/4'),
    ('kb-m-287-q1', ('en',), 'P(both heads)=1/4'),
    ('kb-m-287-q1', ('en',), 'P(2 heads)=1/4'),
    ('kb-m-287-q1', ('en',), 'P(heads, heads)=1/4'),
    ('kb-m-287-q1', ('fr',), 'P(FF)=1/4'),
    ('kb-m-287-q1', ('fr',), 'P(face, face)=1/4'),
    ('kb-m-287-q1', ('fr',), 'P(2 faces)=1/4'),
    ('kb-m-287-q1', ('it',), 'P(testa, testa)=1/4'),
    ('kb-m-287-q1', ('it',), 'P(2 teste)=1/4'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_V=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_Verlust=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_loss=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_V=1000 W'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_perte=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_perdita=1000'),
    ('kb-p-h042-q4', ('de', 'en', 'fr', 'it'), 'v_P=4'),
    ('kb-p-h042-q4', ('de', 'en', 'fr', 'it'), 'v_Planet=4'),
    ('kb-p-h042-q4', ('de', 'en', 'fr', 'it'), 'v=4'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_R=10'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_Rakete=10'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v=10'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_rocket=10'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_fusée=10'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_razzo=10'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δs=1 m'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δh=1 m'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δx=1 m'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δy=1 m'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δd=1'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 's=1 m'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'd=1 m'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'x≥167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'x>=167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), '1.5x≥250; x≥167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'mindestens 167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), '1.5x≥250; x=167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'an 167 Tagen'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'an 167 Fahrtagen'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), '167 Tage'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'pendant 167 jours'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'on 167 days'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'per 167 giorni'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '4 days together'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '4 jours ensemble'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '4 giorni insieme'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '4 Tage zusammen'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), 'together 4 days'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), 'ensemble 4 jours'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'to 87 cm'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'à 87 cm'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'sur 87 cm'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'a 87 cm'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'su 87 cm'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'auf 87 cm'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), '87 cm pro Kordel'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), '87 cm per cord'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), '87 cm par cordelette'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), '87 cm'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a ist die grössere'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a ist die grössere Zahl'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a is bigger'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a est le plus grand'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a è più grande'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a ist grösser'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a is larger'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a est plus grand'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a is the larger number'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a è il più grande'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a is the bigger one'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a is greater'),
]

WRONG = [
    ('kb-m-234-q4', ('de', 'en', 'fr', 'it'), 'm=-3; m=-1'),
    ('kb-m-234-q4', ('de', 'en', 'fr', 'it'), 'x=-3; x=-1'),
    ('kb-m-234-q4', ('de', 'en', 'fr', 'it'), 'm=-3, m=-1'),
    ('kb-m-246-q3', ('de', 'en', 'fr', 'it'), 'x=4; x=3'),
    ('kb-m-246-q3', ('de', 'en', 'fr', 'it'), 'y=4; y=3'),
    ('kb-m-246-q4', ('de', 'en', 'fr', 'it'), 'x=-1; x=4'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), 'm=16; m=8'),
    ('kb-m-290-q5', ('de', 'en', 'fr', 'it'), 'x=16; x=8'),
    ('kb-m-085-q2', ('de', 'en', 'fr', 'it'), 'm=3; m=4'),
    ('kb-m-085-q2', ('de', 'en', 'fr', 'it'), 'a=3; a=4'),
    ('kb-m-h025-q3', ('de', 'en', 'fr', 'it'), 'k=3+1; k=5'),
    ('kb-m-219-q3', ('de', 'en', 'fr', 'it'), 'a=2; a=-1; a=-3'),
    ('kb-m-245-q2', ('de', 'en', 'fr', 'it'), '7°; 40'),
    ('kb-m-245-q2', ('de', 'en', 'fr', 'it'), '7°; 40°'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), '8°; 10'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), '8°; 10°'),
    ('kb-m-278-q3', ('de', 'en', 'fr', 'it'), '8; 10°'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v_0=9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v_A=9'),
    ('kb-p-h092-q2', ('de', 'en', 'fr', 'it'), 'v0=9'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v_0=4'),
    ('kb-p-h128-q3', ('de', 'en', 'fr', 'it'), 'v_0=4 m/s'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '5%=20'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '1%=3; 10%=20'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '100%=20'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '100%=100; 10%=20'),
    ('kb-m-p196-q2', ('de', 'en', 'fr', 'it'), '10%=30'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '30%=144'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '10%=30; 40%=144'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '10%=36; 36·4=145'),
    ('kb-m-295-q2', ('de', 'en', 'fr', 'it'), '10%=36; 36·5=144'),
    ('prozentrechnung-l1-c1', ('de', 'en', 'fr', 'it'), '20%=20'),
    ('prozentrechnung-l1-c1', ('de', 'en', 'fr', 'it'), '25%=80'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '3*pi'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2*p'),
    ('kb-m-h059-q3', ('de', 'en', 'fr', 'it'), '2*pie'),
    ('kb-m-h066-q3', ('de', 'en', 'fr', 'it'), '3*pi'),
    ('kb-m-h066-q3', ('de', 'en', 'fr', 'it'), '2*p'),
    ('kb-m-256-q3', ('de', 'en', 'fr', 'it'), '4π/12π=1/4; 1/3·360=120'),
    ('kb-m-256-q3', ('de', 'en', 'fr', 'it'), '4π/12π=1/3; 1/3·360=130'),
    ('kb-m-257-q4', ('de', 'en', 'fr', 'it'), '4π·5:2=12π; k=10'),
    ('kb-m-257-q4', ('de', 'en', 'fr', 'it'), '4π·5:2=10π; k=11'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 3x=80'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180; x=20; x=80'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180; x=30; 4x=80'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180; x=20; 4·20=90'),
    ('kb-m-115-q3', ('de', 'en', 'fr', 'it'), '9x=180; x=20'),
    ('kb-m-192-q1', ('de', 'en', 'fr', 'it'), 'x²=16; x=4; 5-4=2'),
    ('kb-m-192-q1', ('de', 'en', 'fr', 'it'), 'x²=17; x=4; 5-4=1'),
    ('kb-m-192-q1', ('de', 'en', 'fr', 'it'), 'x²=16; x=4; x=1'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), 'p=4'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), 'p/2=8'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), 'p=16; p/2=4'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), '2p=16; p=4'),
    ('kb-m-h195-q1', ('de', 'en', 'fr', 'it'), '2p=8; p=4'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '|a-b|=√24=5'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '|a+b|=√25=5'),
    ('kb-m-h082-q3', ('de', 'en', 'fr', 'it'), '|a-b|=√(3²+5²)=5'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '2i/2=2i'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '4i/2=i'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '(1+i)²=3i; 2i/2=i'),
    ('kb-m-h103-q4', ('de', 'en', 'fr', 'it'), '2i/0=i'),
    ('kb-p-h176-q4', ('de', 'en', 'fr', 'it'), '6·10^23·3.2·10^-11=1.82·10^13'),
    ('kb-p-h176-q4', ('de', 'en', 'fr', 'it'), '6·10^23·3.2·10^-11=1.92'),
    ('kb-p-h176-q4', ('de', 'en', 'fr', 'it'), '6·10^23·3.2·10^-11=1.92·10^12'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '127+273=400; 27+273=300; 400/300=1.4'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '127+273=410; 27+273=300; 400/300=1.33'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), 'Faktor 1.4'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.33 K'),
    ('kb-p-h148-q3', ('de', 'en', 'fr', 'it'), '1.34 mal'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(ZZ)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(KZ)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(HT)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(2 Zahl)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(K)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(KKK)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(both tails)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(CC)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(Zahl, Zahl)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(Kopf, Zahl)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(PP)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(2 piles)=1/4'),
    ('kb-m-287-q1', ('de', 'en', 'fr', 'it'), 'P(pile, pile)=1/4'),
    ('kb-m-287-q1', ('en',), 'P(TT)=1/4'),
    ('kb-m-287-q1', ('en',), 'P(both tails)=1/4'),
    ('kb-m-287-q1', ('fr',), 'P(PP)=1/4'),
    ('kb-m-287-q1', ('fr',), 'P(TT)=1/4'),
    ('kb-m-287-q1', ('it',), 'P(CC)=1/4'),
    ('kb-m-287-q1', ('de',), 'P(TT)=1/4'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_Nutz=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_N=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_ges=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'R_ges=1000'),
    ('kb-p-h135-q3', ('de', 'en', 'fr', 'it'), 'P_0=1000'),
    ('kb-p-h042-q4', ('de', 'en', 'fr', 'it'), 'v_S=4'),
    ('kb-p-h042-q4', ('de', 'en', 'fr', 'it'), 'v_Stern=4'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_G=10'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_Gas=10'),
    ('kb-p-h097-q3', ('de', 'en', 'fr', 'it'), 'v_gas=10'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δv=1 m'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δt=1'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δs=2 m'),
    ('kb-p-h009-q4', ('de', 'en', 'fr', 'it'), 'Δs=1 s'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'x>167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'x≤167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'x≥166'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'in 167 Tagen'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'x<167'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'nach 167 Tagen'),
    ('kb-m-101-q2', ('de', 'en', 'fr', 'it'), 'after 167 days'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '4 days alone'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '4 weeks together'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '4 jours seul'),
    ('kb-m-046-q1', ('de', 'en', 'fr', 'it'), '5 days together'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'to 87 m'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), '87 cm pro Meter'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), '87 cm per metre'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'um 87 cm'),
    ('zap-stoa-zap1-2018-6-v1', ('de', 'en', 'fr', 'it'), 'by 87 cm'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'b ist grösser'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a ist die kleinere Zahl'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a is smaller'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a est le plus petit'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'b is bigger'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'a ist nicht grösser'),
    ('kb-m-h018-q4', ('de', 'en', 'fr', 'it'), 'b ist die grössere'),
]


@pytest.mark.parametrize(("exercise", "locales", "answer"), RIGHT)
def test_right_in_another_form(exercise: str, locales: tuple[str, ...], answer: str) -> None:
    for locale in locales:
        assert judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


@pytest.mark.parametrize(("exercise", "locales", "answer"), WRONG)
def test_wrong_stays_wrong(exercise: str, locales: tuple[str, ...], answer: str) -> None:
    for locale in locales:
        assert not judge_challenge(answer, EXERCISES[exercise], locale=locale), locale


def _read_in(locale: str, exercise: str) -> dict[str, object]:
    """The exercise as a reader of one language gets it."""
    row = EXERCISES[exercise]
    return {
        **{name: value for name, value in row.items() if name != "translations"},
        "stored_prompt": row["prompt"], "prompt": row["translations"][locale]["prompt"],
    }


def test_two_tails_are_heads_in_italian_only() -> None:
    assert judge_challenge("P(TT)=1/4", _read_in("it", "kb-m-287-q1"), locale="it")
    assert not judge_challenge("P(TT)=1/4", _read_in("en", "kb-m-287-q1"), locale="en")


@pytest.mark.parametrize(
    "answer",
    [
        "10%=20; " * 200 + "10%=20",
        "10%=20; 20" + "+0" * 400 + "=20",
        "4π/12π=1/3; " * 9 + "1/3·360=" + "9" * 200,
        "9x=180; x=20; " + "4·" * 300 + "20=80",
        "x" * 300 + "=180; x=20; 4x=80",
        "9^9^9^9x=180; x=20; 4x=80",
        "10^999·10^999=1.92·10^13",
        "6·" * 300 + "10^23=1.92·10^13",
        "2i" + "/2" * 400 + "=i",
        "|" + "a-" * 300 + "b|=√25=5",
        "P(" + "K," * 300 + "K)=1/4",
        "v_" + "P" * 500 + "=4",
        "an " * 200 + "167 Tagen",
        "Faktor " * 200 + "1.33",
        "m=-3; " * 200 + "m=-1",
        "7°; " * 300 + "40",
    ],
    ids=lambda answer: answer[:12],
)
def test_a_long_answer_is_soon_wrong(answer: str) -> None:
    for exercise in EXERCISES.values():
        assert not judge_challenge(answer, exercise)

"""The event named in `P(…)=` is the one asked for, and no other (stoa-backend#772)."""

import pytest

from stoa.services.answer_judging import judge_challenge

EXERCISES = {'kb-m-289-q4': {'prompt': 'In einem Beutel sind 2 rote und 1 weisse Kugel (bis auf die Farbe gleich). Man '
                           'zieht eine Kugel, notiert die Farbe, legt sie zurück und zieht noch eine. Bei '
                           'zwei gleichen Farben gewinnt Lea, sonst Noah. Wie gross ist Leas '
                           'Gewinnwahrscheinlichkeit? (als vollständig gekürzter Bruch)',
                 'correct_answer': '5/9',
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
 'kb-m-h246-q4': {'prompt': 'Eine Wanderin wählt einen von drei Wegen, mit den Wahrscheinlichkeiten '
                            '$\\frac{1}{2}$, $\\frac{1}{3}$ und $\\frac{1}{6}$. Auf diesen Wegen erreicht '
                            'sie die Hütte mit den Wahrscheinlichkeiten 1, $\\frac{1}{2}$ und 0. Wie gross '
                            'ist die Wahrscheinlichkeit, dass sie die Hütte erreicht? Gib das Ergebnis als '
                            'Bruch an.',
                  'correct_answer': '2/3',
                  'accepted_answers': ['8/12', '4/6'],
                  'translations': {'en': {'prompt': 'A hiker chooses one of three paths with probabilities '
                                                    '$\\frac{1}{2}$, $\\frac{1}{3}$ and $\\frac{1}{6}$. On '
                                                    'these paths she reaches the hut with probabilities 1, '
                                                    '$\\frac{1}{2}$ and 0. What is the probability that she '
                                                    'reaches the hut? Give the answer as a fraction.'},
                                   'fr': {'prompt': "Une randonneuse choisit l'un de trois chemins avec les "
                                                    'probabilités $\\frac{1}{2}$, $\\frac{1}{3}$ et '
                                                    '$\\frac{1}{6}$. Sur ces chemins, elle atteint la cabane '
                                                    'avec les probabilités 1, $\\frac{1}{2}$ et 0. Quelle '
                                                    "est la probabilité qu'elle atteigne la cabane\xa0? "
                                                    'Donne le résultat sous forme de fraction.'},
                                   'it': {'prompt': "Un'escursionista sceglie uno di tre sentieri con "
                                                    'probabilità $\\frac{1}{2}$, $\\frac{1}{3}$ e '
                                                    '$\\frac{1}{6}$. Su questi sentieri raggiunge la capanna '
                                                    'con probabilità 1, $\\frac{1}{2}$ e 0. Qual è la '
                                                    'probabilità che raggiunga la capanna? Scrivi il '
                                                    'risultato come frazione.'}}},
 'kb-m-h254-q1': {'prompt': 'Die Erfolgswahrscheinlichkeit ist bei jedem Versuch $\\frac{1}{5}$, und die '
                            'Versuche sind unabhängig. Wie gross ist die Misserfolgswahrscheinlichkeit?',
                  'correct_answer': '4/5',
                  'accepted_answers': ['0.8', '80%', '80 %'],
                  'translations': {'en': {'prompt': 'The probability of success is $\\frac{1}{5}$ in every '
                                                    'trial, and the trials are independent. What is the '
                                                    'probability of failure?'},
                                   'fr': {'prompt': 'La probabilité de succès vaut $\\frac{1}{5}$ à chaque '
                                                    'épreuve, et les épreuves sont indépendantes. Quelle est '
                                                    "la probabilité d'échec\xa0?"},
                                   'it': {'prompt': 'La probabilità di successo è $\\frac{1}{5}$ in ogni '
                                                    'prova, e le prove sono indipendenti. Quanto vale la '
                                                    'probabilità di insuccesso?'}}},
 'kb-m-315-q3': {'prompt': 'Zwei Glücksräder sind je in 3 gleich grosse Felder mit den Zahlen 1, 2, 3 '
                           'geteilt. Beide werden gleichzeitig gedreht. Ist die Summe der beiden Zahlen '
                           'gerade, gewinnt Lena, ist sie ungerade, gewinnt Noah. Wie gross ist die '
                           'Wahrscheinlichkeit, dass Lena gewinnt? (Gib das Ergebnis als vollständig '
                           'gekürzten Bruch an.)',
                 'correct_answer': '5/9',
                 'translations': {'en': {'prompt': 'Two spinners are each divided into 3 equal sections '
                                                   'numbered 1, 2, 3. Both are spun at the same time. If the '
                                                   'sum of the two numbers is even, Lena wins; if it is odd, '
                                                   'Noah wins. What is the probability that Lena wins? (Give '
                                                   'the result as a fraction in lowest terms.)'},
                                  'fr': {'prompt': 'Deux roues sont chacune divisées en 3 secteurs égaux '
                                                   'numérotés 1, 2, 3. On les fait tourner en même temps. Si '
                                                   'la somme des deux nombres est paire, Lena gagne, si elle '
                                                   'est impaire, Noah gagne. Quelle est la probabilité que '
                                                   'Lena gagne\xa0? (Donne le résultat sous forme de '
                                                   'fraction irréductible.)'},
                                  'it': {'prompt': 'Due ruote sono divise ciascuna in 3 settori uguali '
                                                   'numerati 1, 2, 3. Si fanno girare contemporaneamente. Se '
                                                   'la somma dei due numeri è pari vince Lena, se è dispari '
                                                   'vince Noah. Qual è la probabilità che vinca Lena? '
                                                   '(Scrivi il risultato come frazione ridotta ai minimi '
                                                   'termini.)'}}},
 'kb-m-309-q3': {'prompt': 'In einem Beutel sind 1 rote und 2 weisse Kugeln (bis auf die Farbe gleich). Luca '
                           'sagt: «Es gibt nur zwei Ergebnisse, rot oder weiss, also ist die '
                           'Wahrscheinlichkeit für Rot $\\frac{1}{2}$.» Wie gross ist die richtige '
                           'Wahrscheinlichkeit, eine rote Kugel zu ziehen? (als vollständig gekürzter Bruch)',
                 'correct_answer': '1/3',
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
 'kb-m-287-q1': {'prompt': 'Du wirfst zwei Münzen. Wie gross ist die Wahrscheinlichkeit, dass beide Kopf '
                           'zeigen? (faire Münzen; als vollständig gekürzter Bruch)',
                 'correct_answer': '1/4',
                 'translations': {'en': {'prompt': 'You toss two coins. What is the probability that both '
                                                   'show heads? (Fair coins; give a fraction in lowest '
                                                   'terms)'},
                                  'fr': {'prompt': 'Tu lances deux pièces. Quelle est la probabilité '
                                                   "d'obtenir face avec les deux\xa0? (Pièces équilibrées\xa0"
                                                   '; donne une fraction irréductible)'},
                                  'it': {'prompt': 'Lanci due monete. Qual è la probabilità che escano due '
                                                   'teste? (Monete equilibrate; scrivi una frazione ridotta '
                                                   'ai minimi termini)'}}}}

RIGHT = [
    ("kb-m-289-q4", "de", "P(Lea)=5/9"),
    ("kb-m-289-q4", "de", "P(Lea gewinnt)=5/9"),
    ("kb-m-289-q4", "de", "P(Lea wins)=5/9"),
    ("kb-m-289-q4", "de", "P(Lea) = 5/9"),
    ("kb-m-h246-q4", "de", "P(Hütte)=2/3"),
    ("kb-m-h246-q4", "de", "P(Hütte erreicht)=2/3"),
    ("kb-m-h246-q4", "en", "P(hut)=2/3"),
    ("kb-m-h254-q1", "de", "P(Misserfolg)=4/5"),
    ("kb-m-h254-q1", "en", "P(failure)=4/5"),
    ("kb-m-h254-q1", "fr", "P(échec)=4/5"),
    ("kb-m-h254-q1", "it", "P(insuccesso)=4/5"),
    ("kb-m-315-q3", "de", "P(Lena)=5/9"),
    ("kb-m-315-q3", "de", "P(Lena gewinnt)=5/9"),
    ("kb-m-309-q3", "de", "P(rot)=1/3"),
    ("kb-m-287-q1", "de", "1/4"),
]

WRONG = [
    ("kb-m-289-q4", "de", "P(Noah)=5/9"),
    ("kb-m-289-q4", "de", "P(Noah gewinnt)=5/9"),
    ("kb-m-289-q4", "de", "P(Lea)=4/9"),
    ("kb-m-289-q4", "de", "P(Lea verliert)=5/9"),
    ("kb-m-289-q4", "de", "P(rot)=5/9"),
    ("kb-m-289-q4", "de", "P(Lea gewinnt nicht)=5/9"),
    ("kb-m-h246-q4", "de", "P(Wanderin)=2/3"),
    ("kb-m-h246-q4", "de", "P(Weg)=2/3"),
    ("kb-m-h246-q4", "de", "P(Hütte)=1/3"),
    ("kb-m-h246-q4", "de", "P(Hütte nicht erreicht)=2/3"),
    ("kb-m-h254-q1", "de", "P(Erfolg)=4/5"),
    ("kb-m-h254-q1", "en", "P(success)=4/5"),
    ("kb-m-h254-q1", "fr", "P(succès)=4/5"),
    ("kb-m-h254-q1", "it", "P(successo)=4/5"),
    ("kb-m-315-q3", "de", "P(Noah)=5/9"),
    ("kb-m-315-q3", "de", "P(Noah gewinnt)=5/9"),
    ("kb-m-309-q3", "de", "P(weiss)=1/3"),
    ("kb-m-287-q1", "de", "P(Kopf)=1/4"),
]


@pytest.mark.parametrize(("exercise", "locale", "answer"), RIGHT)
def test_event_asked_for_is_right(exercise: str, locale: str, answer: str) -> None:
    assert judge_challenge(answer, EXERCISES[exercise], locale=locale)


@pytest.mark.parametrize(("exercise", "locale", "answer"), WRONG)
def test_event_of_another_kind_is_wrong(exercise: str, locale: str, answer: str) -> None:
    assert not judge_challenge(answer, EXERCISES[exercise], locale=locale)

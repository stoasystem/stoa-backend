"""The event of a probability in the words of the question (stoa-backend#772).

- **the same colour**: `P(gleiche Farbe)=1/3`, also for the one who wins with two alike;
- **what the number is**: `P(gerade Zahl)=1/3`; **the share of what is so**: `P(einwandfrei)=0.98`;
- **so many of a colour**: `P(2 rote)=5/14`, `P(rot, rot)=5/14`, `P(RR)=5/14`;
- **both coins**: `P(KK)=1/4`, `P(both heads)=1/4`;
- **all of them**: `P(X=4)=1/16`, `P(4 Erfolge)=1/16`, `P(all succeed)=1/16`;
- **a hit**: `P(trifft)=0.62` for a `Trefferwahrscheinlichkeit`;
- **so many hits**: `P(X=0)=8/125`, `P(kein Treffer)=8/125` for `dreimal nicht zu treffen`;
- **under a condition**: `P(>3|gerade)=2/3`.

Another event, another number or another condition is no reading. What a reading leaves is judged
like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import written_form

_LONGEST = 120
_EVENT = re.compile(r"p\((.+)\)=([^=]+)")
_NUMBERS = {"zwei": 2, "drei": 3, "vier": 4}


def _same_colour(event: str, prompts: list[str]) -> bool:
    question = written_form.question(prompts[0])
    wins = re.search(r"\bbei zwei gleichen farben gewinnt (\w+)", written_form.low(prompts[0]))
    asked = "dass beide die gleiche farbe haben" in question or wins is not None and f"{wins.group(1)}s gewinnwahrscheinlichkeit" in question
    return asked and (
        re.fullmatch(
            r"(?:beide |both )?(?:die |the |la |lo )?(?:gleiche farbe|same colou?r|même couleur|stesso colore)"
            r"|(?:beide )?(?:gleichfarbig|gleich)|same|même|stesso",
            event,
        ) is not None
    )


_THE_NUMBER_IS = (
    re.compile(r"\bdass (?:diese|dieser|dieses|die|der|das) (?P<noun>\w+) (?:der \w+ )?(?P<kind>\w+) ist\b"),
    re.compile(r"\bthat (?:this|the) (?P<noun>\w+) (?:of the \w+ )?is (?P<kind>\w+)(?= ?[?,.])"),
    re.compile(r"\bque (?:ce|cette|le|la) (?P<noun>\w+) (?:des \w+ )?soit (?P<kind>\w+)(?= ?[?,.])"),
    re.compile(r"\bche (?:questo|questa|il|la) (?P<noun>\w+) (?:de(?:i|l|lle|gli) \w+ )?sia (?P<kind>\w+)(?= ?[?,.])"),
)


def _such_a_number(event: str, prompts: list[str]) -> bool:
    """`P(gerade Zahl)`, `P(nombre pair)` for the chance that this number is even."""
    if not _THE_NUMBER_IS[0].search(written_form.question(prompts[0])):
        return False
    for prompt in prompts:
        for at, said in enumerate(form.search(written_form.question(prompt)) for form in _THE_NUMBER_IS):
            if said is None:
                continue
            noun, kind = re.escape(said.group("noun")), re.escape(said.group("kind"))
            # `Produkt gerade`, `gerades Produkt`, `product even`.
            before = rf"|{kind}{'(?:e?[srn])?' if at == 0 else ''} {noun}" if at < 2 else ""
            if re.fullmatch(rf"{noun}(?: (?:ist|is|est|è))? {kind}{before}", event):
                return True
    return False


def _share_of_such(event: str, prompts: list[str]) -> bool:
    """`P(einwandfrei)` for the `Anteil einwandfreier Produkte`."""
    asked = re.search(r"\bschätze den anteil ([^\W\d_]{3,})er ([^\W\d_]+?)e? dieser\b", written_form.question(prompts[0]))
    return asked is not None and re.fullmatch(rf"{asked.group(1)}(?:e[srn]?)?(?: {asked.group(2)}e?)?", event) is not None


_WORTH_FOR = re.compile(r"\b(\d) (?:bei|for|pour|per) ([^\W\d_]+)")


def _stands_for(event: str, prompts: list[str]) -> bool:
    """`P(Kopf)`, `P(X=1)=P(Kopf)` where `$X$` is 1 for heads and `$P(X=1)$` is asked for."""
    asked = re.search(r"\bwie gross ist \$p\(x ?= ?(\d)\)\$", written_form.question(prompts[0]))
    if asked is None or "zufallsvariable $x$ ist" not in written_form.low(prompts[0]):
        return False
    said = event.removeprefix(f"x={asked.group(1)})=p(")
    meant, others = set(), set()
    for prompt in prompts:
        for value, word in _WORTH_FOR.findall(written_form.low(prompt)):
            (meant if value == asked.group(1) else others).update({word, word.removesuffix("s"), word[0]})
    return said in meant - others  # `P(T)`: tails, or `testa`


_DRAWS_SO_MANY = (
    re.compile(r"\bwahrscheinlichkeit, (\d) (?P<colour>[^\W\d_]+?)e (?P<noun>[^\W\d_]+) zu ziehen\b"),
    re.compile(r"\bdrawing (\d) (?P<colour>[^\W\d_]+) (?P<noun>[^\W\d_]+)"),
    re.compile(r"\btirer (\d) (?P<noun>[^\W\d_]+) (?P<colour>[^\W\d_]+?)s\b"),
    re.compile(r"\bestrarre (\d) (?P<noun>[^\W\d_]+) (?P<colour>[^\W\d_]+?)[ei]\b"),
)
_OF_A_COLOUR = re.compile(r"\b\d ([^\W\d_]+?)e(?: [^\W\d_]+)? und \d ([^\W\d_]+?)e\b")


def _so_many(event: str, prompts: list[str]) -> bool:
    asked = [draws.search(written_form.question(prompt)) for draws in _DRAWS_SO_MANY for prompt in prompts]
    if not any(draws and draws.re is _DRAWS_SO_MANY[0] for draws in asked):
        return False
    for draws in filter(None, asked):
        number, colour, noun = int(draws.group(1)), draws.group("colour"), draws.group("noun")
        one = rf"{re.escape(colour)}(?:e[nrs]?|s|es|a|o|i)?"
        if number > 4:
            continue
        if re.fullmatch(rf"{number} ?(?:mal |x |× ?)?(?:{one}(?: {noun})?|{noun} {one})", event) or re.fullmatch(
            rf"{one}(?:(?: ?[,;.·+-] ?| (?:und|and|et|e) (?:dann )?){one}){{{number - 1}}}", event
        ):
            return True
    given = _OF_A_COLOUR.search(written_form.low(prompts[0]))
    first = next(draws for draws in asked if draws)
    letter = first.group("colour")[0]
    return (
        given is not None
        and first.group("colour") in given.groups()
        and given.group(1)[0] != given.group(2)[0]
        and re.fullmatch(rf"{letter}(?:[ ,;·]?{letter}){{{int(first.group(1)) - 1}}}|{first.group(1)} ?{letter}", event) is not None
    )


_BOTH_COINS = (
    re.compile(r"\bdass beide (\w+) zeigen\b"), re.compile(r"\bthat both show (\w+)"),
    re.compile(r"\bd'obtenir (\w+) avec les deux\b"), re.compile(r"\bche escano due (\w+)"),
)


def _both_coins(event: str, prompts: list[str]) -> bool:
    """`KK`, `Kopf, Kopf`, `both heads` for two coins that both show heads."""
    if not _BOTH_COINS[0].search(written_form.question(prompts[0])):
        return False
    for at, prompt in enumerate(prompts):
        for shown in filter(None, (coins.search(written_form.question(prompt)) for coins in _BOTH_COINS)):
            side = shown.group(1)
            one = f"(?:{side}|{re.sub('s$', '', side)}|{re.sub('e$', 'a', side)}{'' if side.endswith('s') else f'|{side}s'})"
            both = r"(?:2|2 ?(?:x|mal|×)|two|both|beide|zwei|zweimal|deux|due|entrambe)"
            if re.fullmatch(rf"{both} {one}|{one}(?: ?[,;+·-] ?| (?:und|and|et|e) ){one}", event):
                return True
            # `TT` is `testa` in Italian and `tails` in English.
            if re.fullmatch(rf"{side[0]}[ ,;·]*{side[0]}|2 ?{side[0]}", event) and (side[0] != "t" or at == 1):
                return True
    return False


_HIT = re.compile(
    r"(?:sie |er |she |he |elle |il |lei )?(?:trifft|treffer|hits?|scor(?:es?|ing)|marque[r]?|touche[r]?|panier|segna(?:re)?|canestro"
    r"|colpisce|colpire|korb)"
)
_HITS = r"(?:treffer|hits?|mal treffen|mal trifft)"
_NO_HIT = re.compile(r"x=0|0 " + _HITS + r"|keine? treffer|no hits?|nie treffen|trifft nie|dreimal nicht(?: treffen)?|3 ?(?:mal nicht|misses)")


_ALL = re.compile(r"\bdass alle (\d) (?:versuche )?(gelingen|defekt sind)\?")
_SUCCEED = r"erfolge?|erfolgreich|gelingen|treffer|success(?:es)?|succeed|successful|succès|réussi(?:s|es|ssent)?|successi|riescono"
_DEFECTIVE = r"defekte?|defective|défectueu(?:x|ses?)|difettos[ie]|difettati?"


def _all_of_them(event: str, prompts: list[str]) -> bool:
    asked = _ALL.search(written_form.question(prompts[0]))
    if asked is None:
        return False
    number, words = asked.group(1), _SUCCEED if asked.group(2) == "gelingen" else _DEFECTIVE
    return "$X" not in prompts[0] and event.replace(" ", "") == f"x={number}" or re.fullmatch(
        rf"(?:{number}|(?:alle|all|tous|toutes|tutti|tutte)(?: {number})?) (?:versuche |sind |are )?(?:{words})", event
    ) is not None


def _hits(event: str, prompts: list[str]) -> bool:
    question = written_form.question(prompts[0])
    if re.search(r"\b(?:ihre|seine|die) trefferwahrscheinlichkeit\b", question) and "nicht" not in question:
        return _HIT.fullmatch(event) is not None
    times = re.search(r"\b(zwei|drei|vier) unabhängigen schüssen (\w+)mal (nicht )?zu treffen\b", question)
    if times is None or times.group(1) != times.group(2):
        return False
    if times.group(3):
        return _NO_HIT.fullmatch(event) is not None and (times.group(1) == "drei" or "3" not in event and "drei" not in event)
    return re.fullmatch(rf"x={_NUMBERS[times.group(1)]}|{_NUMBERS[times.group(1)]} {_HITS}", event) is not None


_GREATER = r"(?:(?:x|zahl|augenzahl) ?)?(?:>|grösser als |greater than |supérieure? à |maggiore di ) ?"


def _under_a_condition(event: str, prompts: list[str]) -> bool:
    said, bar, given = (part.strip() for part in event.partition("|"))
    asked = re.search(r"\bunter dieser bedingung die wahrscheinlichkeit, dass sie grösser als (\d+) ist\b",
                      written_form.question(prompts[0]))
    if not bar or asked is None or not re.fullmatch(_GREATER + asked.group(1), said):
        return False
    known = {
        found.group(1)
        for prompt in prompts
        if (found := re.search(r"\b(?:augenzahl ist|result is|résultat est|risultato è) ([^\W\d_]+)[.;,]", written_form.low(prompt)))
    }
    return re.sub(r"^(?:x|zahl|augenzahl) (?:ist )?", "", given) in known


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """The value of a normalized `P(…)=…` whose event the question asks for. The first prompt is
    the German one."""
    asked = list(dict.fromkeys(prompts))
    said = _EVENT.fullmatch(answer) if len(answer) <= _LONGEST else None
    if said is None or not asked or re.search(r"wahrscheinlichkeit|\bschätze den anteil\b|\bzufallsvariable \$x\$ ist\b", written_form.low(asked[0])) is None:
        return
    event = said.group(1).strip()
    if any(rule(event, asked) for rule in (_same_colour, _stands_for, _such_a_number, _share_of_such, _both_coins, _so_many, _all_of_them, _hits, _under_a_condition)):
        yield said.group(2)

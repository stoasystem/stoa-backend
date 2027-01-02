"""Words a pupil puts around a value (stoa-backend#772).

- **two values, each with its name**: `Velofahrerin 12 km/h und Fussgänger 6 km/h`, `10%: 20 kg;20%: 30 kg`,
  `16 Senkrechtparkplätze;8 Schrägparkplätze`;
- **how long**: `6 lang` for the length of a chord, `1/4 m pro Stück`;
- **the time in the afternoon**: `4:00 pm`, `4 h de l'après-midi`;
- **the way it goes**: `0.8 m/s nach rechts`, where the prompt counts that way as positive.

Names in the wrong order and another direction are no reading. What a reading leaves is judged like
any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import asked_form, written_form

_LONGEST = 120
_NUMBER = r"\d+(?:\.\d+)?"
_AND = r"(?:, | (?:und|and|et|e) )"


def _each_with_its_name(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`Velofahrerin 12 km/h;Fussgänger 6 km/h` with the sign between two values."""
    one = rf"[^\W\d_][^\W\d_ ]{{2,}} {_NUMBER}(?: [^\W\d_][^\s,;]*)?"
    said = re.fullmatch(rf"({one}){_AND}({one})", answer)
    if said is not None:
        yield f"{said.group(1)};{said.group(2)}"


_PERCENT_FIRST = re.compile(r"\(zuerst (\d+) ?\\?%, dann (\d+) ?\\?%")


def _by_its_percentage(answer: str, prompts: list[str]) -> Iterator[str]:
    """`20 kg;30 kg` of `10%: 20 kg;20%: 30 kg`, in any order."""
    wanted = _PERCENT_FIRST.search(written_form.low(prompts[0]))
    items = [item.strip() for item in re.split(r";|, ", answer)]
    if wanted is None or len(items) != 2:
        return
    values = {}
    for item in items:
        said = re.fullmatch(rf"(\d+) ?%(?:: ?| |=)({_NUMBER}(?: [^\W\d_]+)?)", item)
        after = re.fullmatch(rf"({_NUMBER} [^\W\d_]+) (?:mit|with|à|al|zu|of|von|de) (\d+) ?%", item)
        if said is not None:
            values[said.group(1)] = said.group(2)
        elif after is not None:
            values[after.group(2)] = after.group(1)
    if values.keys() == set(wanted.groups()):
        yield ";".join(values[percent] for percent in wanted.groups())


_TWO_KINDS = (
    re.compile(r"\bwie viele ([^\W\d_]+)- und wie viele ([^\W\d_]+)"),
    re.compile(r"\bnumber of ([^\W\d_]+) ([^\W\d_]+) and of ([^\W\d_]+) \2"),
    re.compile(r"\bcombien de ([^\W\d_]+) (en [^\W\d_]+) et combien de \1 (en [^\W\d_]+)"),
    re.compile(r"\bquanti ([^\W\d_]+) (a pettine) e quanti (a spina(?: di pesce)?)"),
)


def _kinds(prompts: list[str]) -> Iterator[tuple[str, str, str]]:
    """Each language's two kinds of a thing in the order they are asked for, and the thing."""
    for at, form in enumerate(_TWO_KINDS):
        for prompt in prompts:
            found = form.search(written_form.question(prompt))
            if found is None:
                continue
            if at == 0:
                first, second = found.groups()
                thing = next((second[cut:] for cut in range(3, len(second) - 3) if re.search(rf"\b{second[cut:]}\b", written_form.low(prompt))), "")
                if thing:
                    yield f"{first}{thing}", second, thing
            elif at == 1:
                yield f"{found.group(1)} {found.group(2)}", f"{found.group(3)} {found.group(2)}", found.group(2)
            else:
                yield f"{found.group(1)} {found.group(2)}", f"{found.group(1)} {found.group(3)}", found.group(1)


def _so_many_of_each(answer: str, prompts: list[str]) -> Iterator[str]:
    """`16;8` of `16 Senkrechtparkplätze;8 Schrägparkplätze` and of `16 Parkplätze;8 Parkplätze`."""
    said = re.fullmatch(r"(\d+) ([^\d;,]+?)(?:;|, | (?:und|and|et|e) )(\d+) ([^\d;,]+)", answer)
    if said is None or not _TWO_KINDS[0].search(written_form.question(prompts[0])):
        return
    one, first, two, second = said.groups()
    for asked_first, asked_second, thing in _kinds(prompts):
        if (first, second) in {(asked_first, asked_second), (thing, thing)}:
            yield f"{one};{two}"
            return


_LONG = r"lang|long|de long(?:ueur)?|in length|di lunghezza|lung[oa]"
_A_PIECE = (r"stück", r"(?:pro|je) stück|(?:per|a|each) piece|par morceau|(?:per|al|a) pezzo")


def _as_long(answer: str, prompts: list[str]) -> Iterator[str]:
    """`6 lang` for the length of a chord, `1/4 m lang` and `1/4 m pro Stück` for that of a piece."""
    question = written_form.question(prompts[0])
    said = re.fullmatch(rf"([\d.]+(?:/[1-9]\d*)?(?: ([^\W\d_]+))?) (?:({_LONG})|{_A_PIECE[1]})", answer)
    if said is None or said.group(2) is not None and asked_form.unit_written(said.group(2)) not in {"mm", "cm", "dm", "m", "km"}:
        return
    if said.group(3) is None:
        fits = re.search(rf"\bist jedes {_A_PIECE[0]} lang\b", question) is not None
    else:
        fits = re.search(r"\b(?:berechne|bestimme|wie gross ist) die länge (?:von|der (?:sehne|strecke|seite)) \$[a-z]{2}\$|\bwie viele \w*meter ist jedes \w+ lang\b", question) is not None
    if fits:
        yield said.group(1)


_OF_THE_AFTERNOON = (
    r"pm|p\.m\.?|(?:in the|in der|am|de l'|del|di|dans l'|nel) ?(?:afternoon|nachmittag|après-midi|pomeriggio)|nachmittags"
)


def _in_the_afternoon(answer: str, prompts: list[str]) -> Iterator[str]:
    """`4` of `4:00 pm`, `4 o'clock in the afternoon`, `4 h de l'après-midi` and `4h00`."""
    if not re.search(r"\bwie viel uhr nachmittags\b", written_form.question(prompts[0])):
        return
    said = re.fullmatch(
        rf"(?:um |at |à |le |alle )?(1[0-2]|[1-9])(?::00?|\.00?| ?h ?00?)?(?: ?(?:uhr|o'clock|h|heures?|ore))? (?:{_OF_THE_AFTERNOON})",
        answer.replace("’", "'"),
    ) or re.fullmatch(r"(1[0-2]|[1-9]) ?h ?00?", answer)
    if said is not None:
        yield said.group(1)


_WAYS = {"rechts": "nach rechts|to the right|(?:vers|à) (?:la )?droite|(?:verso|a) destra",
         "links": "nach links|to the left|(?:vers|à) (?:la )?gauche|(?:verso|a) sinistra"}


def _the_positive_way(answer: str, prompts: list[str]) -> Iterator[str]:
    """`0.8 m/s` of `0.8 m/s nach rechts` where `Nach rechts ist positiv`."""
    text = written_form.low(prompts[0])
    way = re.search(r"\bnach (rechts|links) ist positiv\b", text)
    if way is None or "betrag" in written_form.question(prompts[0]):
        return
    said = re.fullmatch(rf"((?:[a-z]=)?{_NUMBER}(?: m/s)?) (?:{_WAYS[way.group(1)]})", answer)
    if said is not None:
        yield said.group(1)


_RULES = (_each_with_its_name, _by_its_percentage, _so_many_of_each, _as_long, _in_the_afternoon, _the_positive_way)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

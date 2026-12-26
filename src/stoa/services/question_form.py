"""Right answers written in the terms of the question (stoa-backend#772).

- **both events**: `P(A∩B)=1/8` and `P(A und B)=1/8` where the question is the chance that `$A$` and
  `$B$` both happen, and `P(A)·P(B)=1/8` where the prompt says they are independent;
- **the sum of the values** of the prompt's function: `f(-1)+f(2)=5`, at its places only;
- **the difference of what has a letter**: `B-A=0.15` for `Klasse A` and `Klasse B`, worked out;
- **a value at a place**: `P(3)=24` for `$P$` at `$x=3$`;
- **the property that is counted**: `3 negative` for `Wie viele der Zahlen sind negativ?`.

What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import written_form

_LONGEST = 160
_NUMBER = r"-?\d+(?:\.\d+)?"

_BOTH = re.compile(r"P\(([A-Z]) \\text\{ ?und ?\} ([A-Z]) \\text\{ ?treten beide ein ?\}\)")
_JOINT = re.compile(r"p\(([a-z]) ?(?:∩|∧|und|and|et|e) ?([a-z])\)=(.+)")
_PRODUCT = re.compile(r"(p\([a-z|]+\))·(p\([a-z|]+\))=(.+)")


def _both_events(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = _BOTH.search(written_form.sentence_asked(prompts[0]))
    if asked is None:
        return
    first, second = (event.lower() for event in asked.groups())
    joint = _JOINT.fullmatch(answer)
    if joint is not None and {joint.group(1), joint.group(2)} == {first, second}:
        yield joint.group(3)
    product = _PRODUCT.fullmatch(answer)
    if product is None:
        return
    given = re.sub(r"\s|\\mid", lambda sign: "|" if sign.group(0) == "\\mid" else "", prompts[0]).lower()
    factors = {product.group(1), product.group(2)}
    right = [
        {f"p({one})", f"p({other}|{one})"} for one, other in ((first, second), (second, first))
        if f"p({other}|{one})" in given
    ]
    if "unabhängig" in given:
        right.append({f"p({first})", f"p({second})"})
    if factors in right:
        yield product.group(3)


_PLACES = re.compile(rf"\$x ?\\in ?\\\{{({_NUMBER})[,;] ?({_NUMBER})\\\}}\$")
_SUM_OF_VALUES = re.compile(rf"([a-z])\(({_NUMBER})\)\+\1\(({_NUMBER})\)=(.+)")


def _sum_of_values(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _SUM_OF_VALUES.fullmatch(answer)
    places = _PLACES.search(prompts[0])
    if (
        said is not None
        and places is not None
        and re.search(r"\bsumme der (?:beiden )?funktionswerte\b", written_form.question(prompts[0]))
        and f"${said.group(1)}(x)=" in prompts[0]
        and sorted(said.group(2, 3)) == sorted(places.groups())
    ):
        yield said.group(4)


_WITH_A_LETTER = re.compile(rf"\b[A-ZÄÖÜ][a-zäöü]+ ([A-Z])\b[^$?]*?({_NUMBER})")
_ASKS_DIFFERENCE = re.compile(r"\b(?:differenz|unterschied) (?:der|zwischen)\b")


def values_by_letter(prompt: str) -> dict[str, str]:
    """`A` with 0.2 and `B` with 0.35 for `Klasse A hat … 0.2, Klasse B 0.35`, where the question is
    their difference: neither letter is the name of that."""
    if not _ASKS_DIFFERENCE.search(written_form.question(prompt)):
        return {}
    found = _WITH_A_LETTER.findall(prompt)
    values = {letter.lower(): value for letter, value in found}
    return values if len(found) == len(values) == 2 else {}


def _difference(answer: str, prompts: list[str]) -> Iterator[str]:
    said = re.fullmatch(rf"([a-z])-([a-z])=((?:.*=)?({_NUMBER}).*)", answer)
    if said is None:
        return
    values = values_by_letter(prompts[0])
    if set(said.group(1, 2)) == set(values) and abs(
        float(values[said.group(1)]) - float(values[said.group(2)]) - float(said.group(4))
    ) < 1e-9:
        yield said.group(3)


_VALUE_FOR = re.compile(rf"\$([A-Z])\$ für \$([a-z]) ?= ?({_NUMBER})\$")


def _at_its_place(answer: str, prompts: list[str]) -> Iterator[str]:
    asked = _VALUE_FOR.search(written_form.sentence_asked(prompts[0]))
    if asked is not None and answer.startswith(start := f"{asked.group(1).lower()}({asked.group(3)})="):
        yield f"{asked.group(1).lower()}={answer[len(start) :]}"


_COUNTS_WHAT_IS_SO = re.compile(r"\bwie viele\b[^?]*\bsind (?:\w+ )?([a-zäöüé]{4,}) ?\?")
_SO_MANY = re.compile(r"(\d+) (?:(?:zahlen|numbers|nombres|numeri) )?((?:[^\W\d_]+ )?[^\W\d_]{4,})")
_NOT = re.compile(r"\b(?:nicht|kein\w*|not|non|pas|no)$")


def _so_many(answer: str, prompts: list[str]) -> Iterator[str]:
    said = _SO_MANY.fullmatch(answer)
    if said is None or not _COUNTS_WHAT_IS_SO.search(written_form.question(prompts[0])):
        return
    for at, prompt in enumerate(prompts):
        question = written_form.question(prompt)
        words = re.sub(r"(?<=\w{4})e$", "", said.group(2)) if at == 0 else said.group(2)
        found = re.search(rf"\b{re.escape(words)} ?\?", question)
        if found is not None and not _NOT.search(question[: found.start()].rstrip()):
            yield said.group(1)
            return


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer says without the terms of the question. The first prompt is the
    German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in (_both_events, _sum_of_values, _difference, _at_its_place, _so_many):
        yield from rule(answer, asked)

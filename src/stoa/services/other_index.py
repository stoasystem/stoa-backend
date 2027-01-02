"""An answer whose name is that of another quantity than the asked one (stoa-backend#772).

- **the whole for its part**: `F=5` for `$F_{2}$`, where the prompt has a force `$F$` too;
- **the other body**: `v_2=-2` for the first of two balls;
- **a state for the change**: `Q_1=20` for `Um wie viele μC nimmt die Ladung zu?`;
- **another place in a row**: `a_14=4080` for `Figur 15`, `h_4=0.1` for the fifth class;
- **another sum**: `S_9=100` and `a_10=100` for the 10 terms of `1+3+5+…+19`;
- **friction at rest**: `μ_0=0.5` for a body that moves;
- **a part of the fraction**: `a=2/3` where the prompt wants the form `a/b`.

A name without an index is not looked at but in the first and the last case.
"""

from __future__ import annotations

from functools import lru_cache
import re

from stoa.services import written_form

_NAMED = re.compile(r"([^\W\d_])'?_?(\d*)'?(?: ?= ?)[^=].*")
_ORDINALS = {
    stem: number for number, stem in enumerate(
        ("erst", "zweit", "dritt", "viert", "fünft", "sechst", "siebt", "acht", "neunt", "zehnt"), start=1
    )
}
_IN_A_ROW = "figur|klasse|bild|muster|zahl|glied|punktquadrat"
_BY_NUMBER = re.compile(rf"\b(?:{_IN_A_ROW}) (\d+)\b|\b(\d+)\. (?:{_IN_A_ROW})\b")
_BY_ORDINAL = re.compile(rf"\b({'|'.join(_ORDINALS)})e[nrs]? (?:{_IN_A_ROW})\b")
_CHANGES = re.compile(
    r"\bum wie ?viele?\b[^?]*\b(?:zu|ab|zugenommen|abgenommen|ändert|steigt|sinkt|wächst|grösser|kleiner)\b"
    r"|\bwie gross ist (?:der betrag )?(?:der|die) \w*änderung\b"
)
_BY_MASS = re.compile(r"\bder (\d+(?:\.\d+)?)-kg-\w+")
_FORM_A_B = re.compile(r"(?<![\w$/])a/b(?![\w$/])")


def wants_a_over_b(prompt: str) -> bool:
    """Whether `a/b` is only the way a fraction is to be written, and no letter has a value."""
    return _FORM_A_B.search(prompt) is not None and re.search(r"\$[^$]*(?<![a-zA-Z\\])[ab](?![a-zA-Z])[^$]*\$", prompt) is None


_SUM_TO = re.compile(r"\bWie gross ist \$(\d{1,4})\+(\d{1,4})\+(?:\d{1,4}\+)*\\[lc]?dots\+(\d{1,4})\$")


@lru_cache(maxsize=1024)
def terms_of_the_sum(prompt: str) -> int | None:
    """How many terms the sum `$1+3+5+\\ldots+19$` has that the prompt asks for."""
    asked = _SUM_TO.search(prompt)
    if asked is None:
        return None
    first, second, last = map(int, asked.groups())
    return (last - first) // (second - first) + 1 if second > first and (last - first) % (second - first) == 0 else None


@lru_cache(maxsize=1024)
def _refused(prompt: str) -> tuple[frozenset[str], int | None, frozenset[int]]:
    """The letters without an index that are something else; the one index that fits, where one
    is asked for; and those that do not."""
    question = written_form.question(prompt)
    whole = {
        letter.lower()
        for letter, _index in re.findall(r"\$\s*([A-Za-z])_\{?(\d)\}?\s*\$", written_form.sentence_asked(prompt))
        if re.search(rf"\$\s*{letter}\s*(?:=[^$]*)?\$", prompt)
        and len(set(re.findall(rf"\$\s*{letter}_\{{?(\d)\}}?\s*\$", prompt))) > 1
    }
    if re.search(r"\bmagnetischer? fluss\b", question) and "$" not in question:
        whole |= {"b"}  # the flux density
    if wants_a_over_b(prompt):
        whole |= {"a", "b"}
    if _CHANGES.search(question) and "$" not in question:
        return frozenset(whole), None, frozenset({1, 2})
    if "gleitreibungszahl" in question:
        return frozenset(whole), None, frozenset({0})
    rows = [int(first or second) for first, second in _BY_NUMBER.findall(question)]
    rows += [_ORDINALS[stem] for stem in _BY_ORDINAL.findall(question)]
    if len(set(rows)) == 1:
        return frozenset(whole), rows[0], frozenset()
    if len(set(rows)) > 1:
        return frozenset(whole), None, frozenset(range(1, max(rows) + 1))
    ball = _BY_MASS.search(question)
    masses = list(dict.fromkeys(re.findall(r"\bvon (\d+(?:\.\d+)?) kg\b", prompt)))
    if ball is not None and len(masses) == 2 and ball.group(1) in masses:
        return frozenset(whole), None, frozenset({2 - masses.index(ball.group(1))})
    return frozenset(whole), None, frozenset()


def names_another(answer: str, by_author: frozenset[tuple[str, ...]], prompt: str) -> bool:
    """Whether a normalized answer names its value as another quantity of the prompt."""
    said = _NAMED.fullmatch(answer)
    if said is None or ";" in answer or (said.group(1) + said.group(2),) in by_author:
        return False
    letters, only, others = _refused(prompt)
    if not said.group(2):
        return said.group(1) in letters
    index = int(said.group(2)[:6])
    if (terms := terms_of_the_sum(prompt)) is not None:
        return said.group(1) not in "sσ" or index != terms
    return index in others or only is not None and index != only

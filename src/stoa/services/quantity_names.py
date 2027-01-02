"""More names a question gives for its value (stoa-backend#772).

- **chances**: `q=1-p=4/5` for a failure, `P(Kopf und 6)=1/12`, `P(A∩B)=1/12` for two things at once;
- **after a change**: `v'=0.8` for a common velocity, `f_D=10 MHz` for the deuterons;
- **areas and ratios**: `A_ABD=15 cm²`, `|b|/|a|=2`;
- **places**: `x_max=5`, `a=5` for the greatest `$x$` of an ellipse, `x_S=7`, `f(0)=3`, `y=3 bei x=0`;
- **functions**: `Δy=-2`, `f'(x)=0` for a constant; **counts**: `n(A∪B)=4+5-2=7`, `24 dreistellige Zahlen`.

Another triangle, event or place is no reading. What a reading leaves is judged like any other answer.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import re

from stoa.services import asked_phrases, working_form, written_form

_LONGEST = 120
_NUMBER = r"-?\d+(?:\.\d+)?"
_worked_out = asked_phrases._worked_out


def _failure(answer: str, prompts: list[str]) -> Iterator[str]:
    """`q=4/5`, `1-p=4/5`, `q=1-p=1-1/5=4/5` for the chance of a failure."""
    said = re.fullmatch(r"(?:q=)?(?:1-p=)?([^a-z]+)", answer)
    if said is not None and answer[0] in "q1" and "misserfolgswahrscheinlichkeit" in written_form.question(prompts[0]) and (
        re.search(r"\$[^$]*(?<![A-Za-z\\])q(?![A-Za-z])", prompts[0]) is None
    ) and re.match(r"q=|1-p=", answer) and (value := _worked_out(said.group(1))) is not None:
        yield value


_AFTER_THE_COLLISION = re.compile(r"\bgemeinsame geschwindigkeit\b")


def _together(answer: str, prompts: list[str]) -> Iterator[str]:
    """`v'=0.8`, `v_f=0.8` for the common velocity of two bodies that stick together."""
    said = re.fullmatch(r"(?:v'|v_?(?:f|e|end|fin|ende|nach|ges|g))=(.+)", answer)
    if said is not None and _AFTER_THE_COLLISION.search(written_form.question(prompts[0])):
        yield f"v={said.group(1)}"


def _retuned(answer: str, prompts: list[str]) -> Iterator[str]:
    """`f'=10 MHz` and `f_D=10 MHz` for the frequency a cyclotron needs for deuterons."""
    text = written_form.low(prompts[0])
    if not re.search(r"\bmuss die frequenz eingestellt werden\b", written_form.question(prompts[0])):
        return
    now = re.search(r"\bsollen nun ([^\W\d_])[^\W\d_]+ beschleunigt werden\b", text)
    said = re.fullmatch(rf"f(?:'|_?neu|_?{now.group(1) if now else 'neu'})=(.+)", answer)
    if said is not None:
        yield f"f={said.group(1)}"


_BY_LAMPS = re.compile(r"\bzwei (?:lampen|glühlampen|widerstände) (?:sind|werden) parallel\b")


def _both_branches(answer: str, prompts: list[str]) -> Iterator[str]:
    """`I_1+I_2=0.8` for the main line of two lamps without letters."""
    said = re.fullmatch(r"(?:i(?:_?ges)?=)?i_?1\+i_?2=(.+)", answer)
    if said is not None and _BY_LAMPS.search(written_form.low(prompts[0])) and "hauptleitung" in written_form.question(prompts[0]) and (
        value := _worked_out(said.group(1))
    ) is not None:
        yield f"i={value}"


_AREA_OF = re.compile(r"\b(?:fläche|flächeninhalt) (?:von|des dreiecks) \$(?:\\triangle ?)?([a-z]{3})\$")


def _area_of_this_one(answer: str, prompts: list[str]) -> Iterator[str]:
    """`A_ABD=15 cm²`, `A(ABD)=15`, `Fläche ABD = 15 cm²`."""
    asked = _AREA_OF.search(written_form.question(prompts[0]))
    said = re.fullmatch(
        r"(?:[as]_?\(?|(?:fläche|flächeninhalt|area|aire|superficie) (?:(?:of|von|de|du|di|del) )?(?:the )?(?:(?:dreieck|triangle|triangolo) |△ ?)?)"
        r"(?:△ ?)?([a-z]{3})\)?=(.+)", answer,
    )
    if asked is not None and said is not None and sorted(said.group(1)) == sorted(asked.group(1)) and (
        value := _worked_out(said.group(2))
    ) is not None:
        yield value


_TO_GET_BOTH = (
    re.compile(r"\bwahrscheinlichkeit, ([^\W\d_]+) und (?:eine?n? )?([^\W\d_]+) zu erhalten\b"),
    re.compile(r"\bprobability of getting ([^\W\d_]+) and (?:an? )?([^\W\d_]+)"),
    re.compile(r"\bprobabilité d'obtenir ([^\W\d_]+) et (?:une? )?([^\W\d_]+)"),
    re.compile(r"\bprobabilità di ottenere ([^\W\d_]+) e (?:una? )?([^\W\d_]+)"),
)
_DIGITS = {
    word: str(number) for number, words in enumerate(
        ("eins one un uno", "zwei two deux due", "drei three trois tre", "vier four quatre quattro", "fünf five cinq cinque",
         "sechs six sei"), start=1,
    ) for word in words.split()
}


def _as_digit(word: str) -> str:
    return _DIGITS.get(word.removesuffix("en") if word == "sechsen" else word, word)


def _both_at_once(answer: str, prompts: list[str]) -> Iterator[str]:
    """`P(Kopf und 6)=1/12`, `P(A∩B)=1/12` where the prompt gives the two events no letters."""
    said = re.fullmatch(r"p\(([^()]+)\)=([^p]+)", answer)
    if said is None or not _TO_GET_BOTH[0].search(written_form.question(prompts[0])):
        return
    event, rest = said.group(1).strip(), said.group(2)
    parts = [re.sub(r"^(?:eine?n?|an?|une?|una?) ", "", part.strip()) for part in re.split(r" (?:und|and|et|e) | ?[∩∧,;] ?", event)]
    if len(parts) != 2:
        return
    named = re.search(r"\$", prompts[0]) is None and "∩" in event and sorted(parts) == ["a", "b"]
    wanted = [found.groups() for prompt in prompts for form in _TO_GET_BOTH if (found := form.search(written_form.question(prompt)))]
    if (named or sorted(map(_as_digit, parts)) in [sorted(map(_as_digit, each)) for each in wanted]) and (
        value := _worked_out(rest)
    ) is not None:
        yield value


def _ratio_of_sizes(answer: str, prompts: list[str]) -> Iterator[str]:
    """`|b|/|a|=2` for how many times `$|a|$` the size `$|b|$` is."""
    asked = re.search(r"\bdas wievielfache von \$\|([a-z])\|\$ ist \$\|([a-z])\|\$", written_form.question(prompts[0]))
    said = re.fullmatch(r"\|([a-z])\|[/:]\|([a-z])\|=(.+)", answer)
    if asked is not None and said is not None and (said.group(2), said.group(1)) == asked.groups() and (
        value := _worked_out(said.group(3))
    ) is not None:
        yield value


_ELLIPSE = re.compile(r"ellipse \$\\frac\{x\^\{?2\}?\}\{(\d+)\} ?\+ ?\\frac\{y\^\{?2\}?\}\{(\d+)\} ?= ?1\$")


def _farthest(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x_max=5`, and `a=5` for the half axis, for the greatest `$x$` of a point of an ellipse."""
    question = written_form.question(prompts[0])
    asked = re.search(r"\b(grösste|kleinste) \$([xy])\$-koordinate eines punktes\b", question)
    said = re.fullmatch(r"([a-z](?:_?(?:max|min))?)=(.+)", answer)
    if asked is None or said is None:
        return
    end, axis = "max" if asked.group(1) == "grösste" else "min", asked.group(2)
    names = {f"{axis}_{end}", f"{axis}{end}"}
    ellipse = _ELLIPSE.search(question)
    if ellipse is not None and end == "max" and re.search(r"\$[^$]*(?<![a-z\\])[ab](?![a-z])", question) is None:
        across, up = map(int, ellipse.groups())
        names.add("a" if (across > up) == (axis == "x") else "b")
    if said.group(1) in names and (value := _worked_out(said.group(2))) is not None:
        yield value


def _of_the_intersection(answer: str, prompts: list[str]) -> Iterator[str]:
    """`x_S=7` for the `$x$` of a point where two lines meet."""
    asked = re.search(r"\bwelche \$([xy])\$-koordinate hat der schnittpunkt\b", written_form.question(prompts[0]))
    said = re.fullmatch(r"([xy])_?s=(.+)", answer)
    if asked is not None and said is not None and said.group(1) == asked.group(1):
        yield f"{said.group(1)}={said.group(2)}"


def _where_it_cuts(answer: str, prompts: list[str]) -> Iterator[str]:
    """`f(0)=3`, `y=3 bei x=0` and `x=0;y=3` for where a line cuts the `$y$`-axis."""
    if not re.search(r"\bwie (?:gross|lautet) ist der \$y\$-achsenabschnitt\b|\bwie lautet der \$y\$-achsenabschnitt\b", written_form.question(prompts[0])):
        return
    said = (
        re.fullmatch(r"[fy]\(0\)=([^a-z;]+)", answer)
        or re.fullmatch(r"(?:y=)?([^a-z;]+?) (?:bei|für|at|for|when|pour|en|quand|per|in|con|quando) x=0", answer)
        or re.fullmatch(r"x=0[;,] ?y=([^a-z;]+)", answer)
    )
    if said is not None and (value := _worked_out(said.group(1))) is not None:
        yield value


_LINEAR = re.compile(r"\$f\(x\) ?= ?(-?\d*)x(?: ?[+\-] ?\d+)?\$")
_RISE = re.compile(r"\$f\(x_\{?2\}?\) ?- ?f\(x_\{?1\}?\)\$, wenn \$x_\{?2\}? ?- ?x_\{?1\}? ?= ?(-?\d+(?:\.\d+)?)\$")


def _rise(answer: str, prompts: list[str]) -> Iterator[str]:
    """`Δy=-2` and `f(x_2)-f(x_1)=-(x_2-x_1)=-2` for `$f(x)=-x$`."""
    text = written_form.low(prompts[0])
    asked = _RISE.search(text)
    if asked is None:
        return
    change = re.fullmatch(r"[△δ] ?[yf]=(.+)", answer)
    if change is not None:
        yield change.group(1)
    law = _LINEAR.search(text)
    said = re.fullmatch(rf"f\(x_?2\)-f\(x_?1\)=(-?\d*) ?·?\(x_?2-x_?1\)=(?:([^a-z]+)=)?({_NUMBER})", answer)
    if law is None or said is None:
        return
    slope, factor = (f"{part}1" if part in {"", "-"} else part for part in (law.group(1), said.group(1)))
    if slope == factor and working_form._same([f"({slope})·({asked.group(1)})", *([said.group(2)] if said.group(2) else []), said.group(3)]):
        yield said.group(3)


def _of_a_constant(answer: str, prompts: list[str]) -> Iterator[str]:
    """`f'(x)=0` where `$f(x)=7$` and `$f'(5)$` is asked for."""
    said = re.fullmatch(r"f'\(x\)=(.+)", answer)
    if said is not None and re.search(r"\$f\(x\) ?= ?-?\d+(?:\.\d+)?\$", prompts[0]) and re.search(
        r"\bwie gross ist \$f'\(-?\d+\)\$", written_form.question(prompts[0]).replace("’", "'").replace("^{\\prime}", "'")
    ):
        yield said.group(1)


def _size_worked_out(answer: str, _prompts: list[str]) -> Iterator[str]:
    """`n(A∪B)=4+5-2=7` as `n(A∪B)=7`."""
    said = re.fullmatch(r"((?:n|card|#)\([a-z]?[∪∩][a-z]\)|n\([a-z] ?[∪∩] ?[a-z]\))=([^a-z]+=\d+)", answer)
    if said is not None and (value := _worked_out(said.group(2))) is not None:
        yield f"{said.group(1)}={value}"


def _of_so_many_digits(answer: str, prompts: list[str]) -> Iterator[str]:
    """`24 dreistellige Zahlen` where such are to be made and the question is how many there are."""
    said = re.fullmatch(r"(\d+) ((?:zwei|drei|vier|fünf)stellige) zahlen", answer)
    if said is not None and re.search(r"\bwie viele gibt es\?", written_form.question(prompts[0])) and (
        set(re.findall(r"\b(\w+stellige)n? zahlen\b", written_form.low(prompts[0]))) == {said.group(2)}
    ):
        yield f"{said.group(1)} zahlen"


_RULES = (
    _failure, _together, _retuned, _both_branches, _area_of_this_one, _both_at_once, _ratio_of_sizes, _farthest, _of_the_intersection,
    _where_it_cuts, _rise, _of_a_constant, _size_worked_out, _of_so_many_digits,
)


def readings(answer: str, prompts: Iterable[str]) -> Iterator[str]:
    """What a normalized answer comes to. The first prompt is the German one."""
    asked = list(dict.fromkeys(prompts))
    if not asked or len(answer) > _LONGEST:
        return
    for rule in _RULES:
        yield from rule(answer, asked)

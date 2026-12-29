"""The reading text several exercises ask about (#807).

An exercise may carry a `passage`: `{"title": ..., "text": ...}`, a text longer
than a prompt can hold, whose paragraphs are separated by blank lines. Every
exercise of a set carries the same one, so wherever one is asked on its own - a
star quiz, a review - its text comes with it, and a client that sees the same
passage twice in a row knows it is the same text.

The passage is what is being read, not wording around it: it stays in the
language it was written in for every reader, and a translation has none. The
question about it is the `prompt`, which is translated as usual.
"""

from __future__ import annotations

from collections.abc import Mapping

from stoa.services.curriculum_issues import Issue, IssueCode

#: The exercise field.
FIELD = "passage"
#: What a passage holds; both are required.
FIELDS = ("title", "text")
MAX_TITLE_LENGTH = 200
#: About 1200 words of German; a ZAP reading text has up to about 850.
MAX_TEXT_LENGTH = 8000


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def normalize(value: object) -> object:
    """An authored passage in stored form, None for an exercise without one.

    What is not a mapping is kept as it is, for `issues` to name."""
    if value in (None, "", {}):
        return None
    if not isinstance(value, Mapping):
        return value
    return {name: _text(value.get(name)).replace("\r\n", "\n") for name in FIELDS}


def shown(exercise: Mapping[str, object]) -> dict[str, str] | None:
    """The passage as a student is sent it; None where there is none or it is not whole."""
    passage = exercise.get(FIELD)
    if not isinstance(passage, Mapping):
        return None
    out = {name: _text(passage.get(name)) for name in FIELDS}
    return out if all(out.values()) else None


def issues(exercise: Mapping[str, object]) -> list[Issue]:
    """What is wrong with an exercise's passage."""
    passage = exercise.get(FIELD)
    if passage is None:
        return []
    fields = passage if isinstance(passage, Mapping) else {}
    missing = [name for name in FIELDS if not _text(fields.get(name))]
    if missing:
        return [Issue.of(IssueCode.PASSAGE_FIELD_MISSING, fields=", ".join(missing))]
    limits = {"title": MAX_TITLE_LENGTH, "text": MAX_TEXT_LENGTH}
    return [
        Issue.of(IssueCode.PASSAGE_TOO_LONG, field=name, limit=limit)
        for name, limit in limits.items()
        if len(_text(fields.get(name))) > limit
    ]

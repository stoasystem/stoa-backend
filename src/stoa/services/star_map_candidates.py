"""The stars an Ask answer may name: the student's map, as the model is shown it.

An answer names knowledge points (#142) and, later, the star the student wants
to go to (#124). Both are chosen by the model from one list and checked against
that same list, so this module is the only place either is decided:

* `for_student` reads the list once for each attempt at an answer, just before
  the model is asked, and the same list then checks what the model picked. It
  is not stored with the command: a few hundred stars would be most of the
  item, paid for on every write of it.
* `find` is the whitelist. The model names a star by the short `ref` it was
  shown; anything that is not one of those refs names no star, however much it
  looks like a unit id. `find_topic` is the same for a topic (a nebula), which
  the model is shown as a heading over its stars.

Every star the map draws is on the list, in every subject: a question asked in
the maths conversation may well be about a physics star. A star is drawn when it
has at least one active lesson, the same rule `knowledge_map_service` follows.

The model is shown a short `ref` (`k1`, `k2`, ...) rather than the unit id: the
ids are long slugs, and the whole sky is a few hundred stars sent with every
question, paid for out of the student's own token allowance.

The lighthouse chat (#756) is checked the same way, over a list of its own:
`lighthouses_for_student` gives the far places a student may be recommended as
a lighthouse, each with a ref (`l1`, `l2`, ...) the model answers with, and
`find_lighthouse` is its whitelist.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Mapping, Sequence
from typing import Any, TypedDict

from stoa.services import (
    constellation_zones,
    knowledge_map_service,
    knowledge_mastery_service,
    student_evidence,
)

logger = logging.getLogger(__name__)

#: How long a warm runtime keeps the half of the map that is the same for every
#: student - the catalog and its lesson index - before reading it again. A
#: change to the curriculum reaches the list this much later at most.
CONTENT_TTL_SECONDS = 300

#: locale -> (read at, catalog and lesson index)
_content: dict[str, tuple[float, student_evidence.Content]] = {}


class Candidate(TypedDict):
    """One star the model may name."""

    #: What the model is shown and answers with. Stable only within one list.
    ref: str
    unitId: str
    #: In the language the list was read in, which is the answer's language.
    name: str
    subjectId: str
    topicId: str
    #: The topic's title, in the same language as `name`.
    topicName: str
    #: `lit`, `in_progress` or `ready`, as the map draws it.
    state: str


def from_catalog(
    catalog: Mapping[str, Any],
    states: Mapping[str, knowledge_mastery_service.UnitMastery],
) -> list[Candidate]:
    """The list from facts already read. Pure; in course order: subject, chapter, unit."""
    topics = [topic for topic in catalog.get("topics") or () if isinstance(topic, Mapping)]
    topic_order = {str(topic.get("id") or ""): int(topic.get("order") or 0) for topic in topics}
    topic_names = {
        str(topic.get("id") or ""): str(topic.get("title") or topic.get("id") or "")
        for topic in topics
    }
    units = [unit for unit in catalog.get("units") or () if isinstance(unit, Mapping)]
    drawn = [
        unit
        for unit in units
        if (judged := states.get(str(unit.get("id") or ""))) is not None
        and judged.lesson_count > 0
        and str(unit.get("id") or "")
    ]
    drawn.sort(
        key=lambda unit: (
            str(unit.get("subjectId") or ""),
            topic_order.get(str(unit.get("topicId") or ""), 0),
            str(unit.get("topicId") or ""),
            int(unit.get("order") or 0),
            str(unit.get("id") or ""),
        )
    )
    return [
        Candidate(
            ref=f"k{index}",
            unitId=str(unit["id"]),
            name=str(unit.get("title") or unit["id"]),
            subjectId=str(unit.get("subjectId") or ""),
            topicId=str(unit.get("topicId") or ""),
            topicName=topic_names.get(str(unit.get("topicId") or ""), str(unit.get("topicId") or "")),
            state=states[str(unit["id"])].state.value,
        )
        for index, unit in enumerate(drawn, start=1)
    ]


def _shared_content(locale: str) -> student_evidence.Content:
    """The catalog and lesson index in `locale`, read at most once per TTL."""
    now = time.monotonic()
    cached = _content.get(locale)
    if cached is not None and now - cached[0] < CONTENT_TTL_SECONDS:
        return cached[1]
    # Built now rather than on first use, so it is kept from the time it was read.
    content = student_evidence.Content(locale=locale).built()
    _content[locale] = (now, content)
    return content


def for_student(student_id: str, *, locale: str) -> list[Candidate] | None:
    """Every star on this student's map, or None when the map cannot be read.

    None is not an empty map: an answer given without the list cannot have
    matched anything, so nothing it names may be taken for a gap in the
    knowledge base either. Of the student, only the three facts a star's state
    is judged from are read on every call - the lessons finished, the exercises
    answered right, the star quizzes passed; the content is shared
    (`CONTENT_TTL_SECONDS`).
    """
    try:
        content = _shared_content(locale)
        evidence = student_evidence.for_student(student_id, locale=locale, content=content)
        states = knowledge_mastery_service.unit_states(evidence)
        return from_catalog(content.catalog, states)
    except Exception:  # noqa: BLE001
        # An answer without the list is far better than no answer at all.
        logger.warning("star_map_candidates_unavailable", exc_info=True)
        return None


def find(candidates: Sequence[Candidate] | None, ref: object) -> Candidate | None:
    """The star `ref` names, if it is one the model was shown; otherwise None."""
    if not candidates or not isinstance(ref, str):
        return None
    wanted = ref.strip()
    return next((candidate for candidate in candidates if candidate["ref"] == wanted), None)


def topic_refs(candidates: Sequence[Candidate]) -> dict[str, str]:
    """Each topic's ref (`t1`, `t2`, ...) by topic id, in the order the list holds them."""
    refs: dict[str, str] = {}
    for candidate in candidates:
        refs.setdefault(candidate["topicId"], f"t{len(refs) + 1}")
    return refs


def find_topic(candidates: Sequence[Candidate] | None, ref: object) -> list[Candidate]:
    """The stars of the topic `ref` names, in course order; none for any other ref."""
    if not candidates or not isinstance(ref, str):
        return []
    wanted = ref.strip()
    topic = next((topic_id for topic_id, shown in topic_refs(candidates).items() if shown == wanted), None)
    return [candidate for candidate in candidates if topic is not None and candidate["topicId"] == topic]


# ── Lighthouse candidates (#756) ─────────────────────────────────────────────

#: How many school years past the student's a zone may start and still be in
#: view: the learning network's `VIEW_YEARS_AHEAD` (stoa-frontend #828,
#: `layoutNetwork.ts`). A zone starting later is under the nebula, and only
#: such a zone is far enough away to be a lighthouse.
VIEW_YEARS_AHEAD = 2


class LighthouseCandidate(TypedDict):
    """One far place the lighthouse chat may recommend."""

    #: What the model is shown and answers with. Stable only within one list.
    ref: str
    #: `zone` for a constellation zone; `horizon` is kept for the horizon
    #: chapters (#754), which no list holds yet.
    kind: str
    id: str
    subjectId: str
    #: In the language the list was read in.
    name: str
    #: The HarmoS years of the zone's stars, `{"from", "to"}`, or None.
    years: dict[str, int] | None


def _outside_view(years: dict[str, int] | None, student_year: int | None) -> bool:
    """Whether a zone is beyond the student's view, as the learning network bands it.

    A zone no star of which says its year is under the nebula. With no year
    for the student, the network clouds nothing else; the chat then offers
    every zone, as nothing is known to be in view either.
    """
    if years is None or student_year is None:
        return True
    return years["from"] > student_year + VIEW_YEARS_AHEAD


def lighthouses_from(
    catalog: Mapping[str, Any],
    states: Mapping[str, knowledge_mastery_service.UnitMastery],
    *,
    student_year: int | None,
    lighthouses: Sequence[str],
    locale: str,
) -> list[LighthouseCandidate]:
    """The lighthouse list from facts already read. Pure; in map order.

    A candidate is a constellation zone (#753) that is outside the student's
    view (`_outside_view`), not lit (some star of it drawn and not lit) and
    not already one of the student's `lighthouses`. Its stars are the ones the
    map draws (an active lesson), as `from_catalog` takes them.
    """
    drawn = {
        unit_id
        for unit_id, judged in states.items()
        if judged.lesson_count > 0 and unit_id
    }
    years_of = knowledge_map_service.star_years(catalog)
    taken = set(lighthouses)
    out: list[LighthouseCandidate] = []
    for zone in constellation_zones.zones():
        stars = [unit_id for unit_id in zone["units"] if unit_id in drawn]
        if not stars or zone["id"] in taken:
            continue
        if all(states[unit_id].state == knowledge_mastery_service.LearningState.LIT for unit_id in stars):
            continue
        known = [years_of[unit_id] for unit_id in stars if unit_id in years_of]
        years = {"from": min(known), "to": max(known)} if known else None
        if not _outside_view(years, student_year):
            continue
        names = zone["names"]
        out.append(
            LighthouseCandidate(
                ref=f"l{len(out) + 1}",
                kind="zone",
                id=str(zone["id"]),
                subjectId=str(zone["subjectId"]),
                name=str(names.get(locale) or names.get("de") or zone["id"]),
                years=years,
            )
        )
    out.extend(_horizon_candidates(start=len(out) + 1, taken=taken, locale=locale))
    return out


def _horizon_candidates(
    *, start: int, taken: set[str], locale: str
) -> list[LighthouseCandidate]:
    """Horizon chapters (#754) as candidates: none until they exist.

    They are names and dependencies with no exercises above the whole network,
    so every one is outside the view and none can be lit; only `taken` will
    leave one out. Refs continue from `start`.

    Once #754 is merged (branch `claude/754-horizon-chapters-328b4a`), this
    reads `horizon_chapters.chapters()` - `{id, subjectId, names, zoneIds}`,
    ids starting `horizon-`, possibly none - as `kind="horizon"` candidates.
    """
    del start, taken, locale
    return []


def lighthouses_for_student(
    student_id: str,
    *,
    locale: str,
    student_year: int | None,
    lighthouses: Sequence[str],
) -> list[LighthouseCandidate] | None:
    """The lighthouse list for this student, or None when it cannot be read.

    Read like `for_student`: the content shared for `CONTENT_TTL_SECONDS`, of
    the student the three facts a star's state is judged from.
    """
    try:
        content = _shared_content(locale)
        evidence = student_evidence.for_student(student_id, locale=locale, content=content)
        states = knowledge_mastery_service.unit_states(evidence)
        return lighthouses_from(
            content.catalog,
            states,
            student_year=student_year,
            lighthouses=lighthouses,
            locale=locale,
        )
    except Exception:  # noqa: BLE001
        logger.warning("lighthouse_candidates_unavailable", exc_info=True)
        return None


def find_lighthouse(
    candidates: Sequence[LighthouseCandidate] | None, ref: object
) -> LighthouseCandidate | None:
    """The candidate `ref` names, if it is one the model was shown; otherwise None."""
    if not candidates or not isinstance(ref, str):
        return None
    wanted = ref.strip()
    return next((candidate for candidate in candidates if candidate["ref"] == wanted), None)

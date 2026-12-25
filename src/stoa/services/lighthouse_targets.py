"""A student's lighthouses (#755): the far goals they chose, at most two.

A lighthouse points at one place on the learning network the student wants to
head for: a constellation area or a horizon chapter. The student sets them on
their own profile (`PATCH /students/me/profile`, `lighthouses`); only the
student's own profile carries them, no parent, teacher or admin view.

What a lighthouse may point at is decided here and nowhere else, by
`known_ids`. That set is read from two sources, one per kind of target, so each
can be swapped for its real table without touching the profile route:

* `_constellation_area_ids` - the zones of `constellation_zones` (#753).
* `_horizon_chapter_ids` - the chapters of `horizon_chapters` (#754).

They are the ids `star_map_candidates.lighthouses_from` recommends and the star
map draws, so whatever a student can pick can be stored.

A write is checked against the set as it stands then. A lighthouse already
stored is read back as stored: a target that later disappears is the client's
to show as gone, and a profile read never waits on the curriculum. A chapter
that became a zone of its own is the exception: `MOVED` names its new id, on
reading and on writing, so a student who had chosen it keeps their lighthouse.
"""

from __future__ import annotations

from collections.abc import Iterable

from stoa.services import constellation_zones, horizon_chapters
from stoa.services.account_errors import AccountErrorCode, AccountViolation

#: How many lighthouses a student may have at once.
MAX_LIGHTHOUSES = 2

#: The field a refusal names, as the client sent it.
FIELD = "lighthouses"

#: Targets that went on under another id: a horizon chapter whose subject matter
#: got stars, and with them a zone (integral calculus, #807).
MOVED: dict[str, str] = {
    "horizon-math-integral-calculus": "math-integral",
}


def _constellation_area_ids() -> frozenset[str]:
    return frozenset(zone["id"] for zone in constellation_zones.zones())


def _horizon_chapter_ids() -> frozenset[str]:
    return horizon_chapters.chapter_ids()


def known_ids() -> frozenset[str]:
    """Every id a lighthouse may point at now."""
    return _constellation_area_ids() | _horizon_chapter_ids()


def _current(ids: Iterable[str]) -> list[str]:
    """The ids under the names they have now, each once, in order."""
    return list(dict.fromkeys(MOVED.get(item, item) for item in ids))


def to_store(sent: Iterable[str]) -> list[str]:
    """The lighthouses a profile write stores, in the order sent.

    Ids are trimmed and a repeated one counts once. An empty list clears them.
    More than `MAX_LIGHTHOUSES` is refused with `lighthouse_limit_exceeded`, an
    id that names no target with `lighthouse_target_unknown`; either way
    nothing in the request is written.
    """
    ids = _current(item.strip() for item in sent)
    if len(ids) > MAX_LIGHTHOUSES:
        raise AccountViolation(
            AccountErrorCode.LIGHTHOUSE_LIMIT_EXCEEDED,
            params={"limit": MAX_LIGHTHOUSES},
            fields=[FIELD],
        )
    if not ids:
        return []
    known = known_ids()
    if any(item not in known for item in ids):
        raise AccountViolation(AccountErrorCode.LIGHTHOUSE_TARGET_UNKNOWN, fields=[FIELD])
    return ids


def stored(value: object) -> list[str]:
    """The lighthouses a profile row holds; none when it holds no readable list."""
    if not isinstance(value, list):
        return []
    return _current(item for item in value if isinstance(item, str) and item)[:MAX_LIGHTHOUSES]

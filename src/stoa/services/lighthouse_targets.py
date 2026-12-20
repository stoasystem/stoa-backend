"""A student's lighthouses (#755): the far goals they chose, at most two.

A lighthouse points at one place on the learning network the student wants to
head for: a constellation area or a horizon chapter. The student sets them on
their own profile (`PATCH /students/me/profile`, `lighthouses`); only the
student's own profile carries them, no parent, teacher or admin view.

What a lighthouse may point at is decided here and nowhere else, by
`known_ids`. That set is read from two sources, one per kind of target, so each
can be swapped for its real table without touching the profile route:

* `_constellation_area_ids` - until the constellation area table moves to the
  backend (#753), the drawn topics (nebulae) of the student catalog, the
  nearest thing the backend has today. Once #753 lands, the area ids.
* `_horizon_chapter_ids` - none until horizon chapters exist (#754).

A write is checked against the set as it stands then. A lighthouse already
stored is read back as stored: a target that later disappears is the client's
to show as gone, and a profile read never waits on the curriculum.
"""

from __future__ import annotations

from collections.abc import Iterable

from stoa.services import curriculum_service
from stoa.services.account_errors import AccountErrorCode, AccountViolation

#: How many lighthouses a student may have at once.
MAX_LIGHTHOUSES = 2

#: The field a refusal names, as the client sent it.
FIELD = "lighthouses"


def _constellation_area_ids() -> frozenset[str]:
    """Interim (#753): the topics the student catalog draws, by id."""
    topics = curriculum_service.list_catalog().get("topics") or ()
    return frozenset(
        str(topic["id"]) for topic in topics if isinstance(topic, dict) and topic.get("id")
    )


def _horizon_chapter_ids() -> frozenset[str]:
    """Interim (#754): there are no horizon chapters yet."""
    return frozenset()


def known_ids() -> frozenset[str]:
    """Every id a lighthouse may point at now."""
    return _constellation_area_ids() | _horizon_chapter_ids()


def to_store(sent: Iterable[str]) -> list[str]:
    """The lighthouses a profile write stores, in the order sent.

    Ids are trimmed and a repeated one counts once. An empty list clears them.
    More than `MAX_LIGHTHOUSES` is refused with `lighthouse_limit_exceeded`, an
    id that names no target with `lighthouse_target_unknown`; either way
    nothing in the request is written.
    """
    ids = list(dict.fromkeys(item.strip() for item in sent))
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
    return [item for item in value if isinstance(item, str) and item][:MAX_LIGHTHOUSES]

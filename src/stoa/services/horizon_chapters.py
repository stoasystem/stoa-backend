"""The horizon chapters of the learning network: far chapters with no exercises (#754).

A horizon chapter is a chapter beyond the top of what STOA teaches (Fourier
analysis, signal processing, ...): it has a name in the four languages and the
constellation zones it builds on, and nothing else. The learning network
(stoasystem/stoa-frontend#826, ADR 0008) draws it above the zones as something
a student can pick as a lighthouse (#755); it cannot be entered, has no stars
and no practice sets, and so never counts towards mastery or recommendations.
Nothing outside the star map's `horizonChapters` and the lighthouse targets
reads this table.

The table is `horizon_chapters.json`, in map order. Its list is reviewed by a
person before it is filled in (#754), so it may be empty. A chapter is
`{"id", "subjectId", "names": {de, en, fr, it}, "zoneIds"}`:

* `id` starts with `horizon-` and is no zone's id, so a lighthouse id says
  which of the two it is;
* `zoneIds` are the zones it sits on, at least one. They are zones of its own
  subject, or across mathematics and physics: the only subjects the network
  draws lines between. A chapter never sits on another chapter.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import cache
import json
from pathlib import Path
from typing import Any

from stoa.services import constellation_zones

CHAPTERS_FILE = Path(__file__).with_name("horizon_chapters.json")
ID_PREFIX = "horizon-"
#: Subjects whose zones a chapter of the other may sit on (ADR 0008: the
#: network draws cross-subject lines only between these two).
CROSSING_SUBJECTS = frozenset({"math", "physics"})


class HorizonChapterTableError(ValueError):
    """The table breaks one of the rules above; the message says where."""


def parse(data: Mapping[str, Any]) -> tuple[dict[str, Any], ...]:
    """The chapters of a table as `horizon_chapters.json` holds it, checked.

    Raises `HorizonChapterTableError` on the first chapter that breaks a rule.
    """
    zone_subject = {zone["id"]: zone["subjectId"] for zone in constellation_zones.zones()}
    subjects = set(zone_subject.values())
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for chapter in data.get("chapters") or ():
        chapter_id = chapter.get("id")
        where = f"horizon chapter {chapter_id!r}"
        if not isinstance(chapter_id, str) or not chapter_id.startswith(ID_PREFIX):
            raise HorizonChapterTableError(f"{where}: the id must start with {ID_PREFIX!r}")
        if chapter_id in seen or chapter_id in zone_subject:
            raise HorizonChapterTableError(f"{where}: the id is already taken")
        seen.add(chapter_id)
        subject = chapter.get("subjectId")
        if subject not in subjects:
            raise HorizonChapterTableError(f"{where}: no zone has subject {subject!r}")
        names = chapter.get("names") or {}
        missing = [locale for locale in constellation_zones.LOCALES if not names.get(locale)]
        if missing:
            raise HorizonChapterTableError(f"{where}: no name in {', '.join(missing)}")
        zone_ids = list(chapter.get("zoneIds") or ())
        if not zone_ids or len(zone_ids) != len(set(zone_ids)):
            raise HorizonChapterTableError(f"{where}: zoneIds must be one or more distinct zones")
        for zone_id in zone_ids:
            if zone_id not in zone_subject:
                raise HorizonChapterTableError(f"{where}: {zone_id!r} is no zone")
            if zone_subject[zone_id] != subject and not (
                {zone_subject[zone_id], subject} <= CROSSING_SUBJECTS
            ):
                raise HorizonChapterTableError(
                    f"{where}: {zone_id!r} is a zone of {zone_subject[zone_id]!r}"
                )
        out.append(
            {
                "id": chapter_id,
                "subjectId": subject,
                "names": {locale: names[locale] for locale in constellation_zones.LOCALES},
                "zoneIds": zone_ids,
            }
        )
    return tuple(out)


@cache
def chapters() -> tuple[dict[str, Any], ...]:
    """Every horizon chapter, as the table has it, in map order."""
    return parse(json.loads(CHAPTERS_FILE.read_text(encoding="utf-8")))


def chapter_ids() -> frozenset[str]:
    """The ids a lighthouse may name besides a zone's (#755)."""
    return frozenset(chapter["id"] for chapter in chapters())


def for_map() -> list[dict[str, Any]]:
    """The chapters as the star map sends them: `{chapterId, subjectId, names, zoneIds}`.

    Every chapter, whatever subject the map is focused on and whatever is
    published, like the zones: the network has the same nodes for everyone.
    """
    return [
        {
            "chapterId": chapter["id"],
            "subjectId": chapter["subjectId"],
            "names": dict(chapter["names"]),
            "zoneIds": list(chapter["zoneIds"]),
        }
        for chapter in chapters()
    ]

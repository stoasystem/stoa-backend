"""The constellation zones of the learning network: which stars go together (#753).

A zone is a group of stars of one subject that the learning network
(stoasystem/stoa-frontend#826) draws as one node. The table is here and only
here, in `constellation_zones.json`: its id, its subject, its name in the four
languages and its stars in the order they are learnt. It was taken from the
frontend's `REGIONS_137` (`constellationSky.data.ts`), which stays until the
frontend reads this instead.

What a zone has beyond its stars is worked out from them, never stored:

* its **years**: the earliest and latest school year of its stars, each star
  being the year `knowledge_map_service._star_years` gives it;
* its **dependencies**: zone A comes before zone B when some star in A is a
  prerequisite of some star in B.

Pure over what the caller hands in, so the star map can call it with the sky
it has already read.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from functools import cache
import json
from pathlib import Path
from typing import Any

ZONES_FILE = Path(__file__).with_name("constellation_zones.json")
LOCALES = ("de", "en", "fr", "it")


@cache
def zones() -> tuple[dict[str, Any], ...]:
    """Every zone, as the table has it, in map order."""
    data = json.loads(ZONES_FILE.read_text(encoding="utf-8"))
    return tuple(data["zones"])


@cache
def zone_of_unit() -> dict[str, str]:
    """star id -> the id of the zone it is in."""
    return {unit_id: zone["id"] for zone in zones() for unit_id in zone["units"]}


def dependencies(edges: Iterable[Mapping[str, str]]) -> list[dict[str, str]]:
    """Zone edges from star edges (`{"from": before, "to": after}`), each once.

    An edge inside one zone, or with an end in no zone, says nothing about
    the order of zones and is left out.
    """
    place = zone_of_unit()
    found: set[tuple[str, str]] = set()
    for edge in edges:
        before, after = place.get(str(edge["from"])), place.get(str(edge["to"]))
        if before and after and before != after:
            found.add((before, after))
    order = {zone["id"]: index for index, zone in enumerate(zones())}
    return [
        {"from": before, "to": after}
        for before, after in sorted(found, key=lambda pair: (order[pair[0]], order[pair[1]]))
    ]


def cycles(edges: Iterable[Mapping[str, str]]) -> list[list[str]]:
    """The groups of zones that depend on each other round a loop, each in map order.

    The strongly connected components of more than one zone; empty when the
    zones can be put in an order. A zone depending on itself is not possible:
    `dependencies` leaves out edges inside a zone.
    """
    following: dict[str, list[str]] = {}
    for edge in edges:
        following.setdefault(edge["from"], []).append(edge["to"])
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    groups: list[list[str]] = []

    def visit(zone_id: str) -> None:
        index[zone_id] = low[zone_id] = len(index)
        stack.append(zone_id)
        on_stack.add(zone_id)
        for after in following.get(zone_id, ()):
            if after not in index:
                visit(after)
                low[zone_id] = min(low[zone_id], low[after])
            elif after in on_stack:
                low[zone_id] = min(low[zone_id], index[after])
        if low[zone_id] == index[zone_id]:
            group = []
            while True:
                member = stack.pop()
                on_stack.discard(member)
                group.append(member)
                if member == zone_id:
                    break
            if len(group) > 1:
                groups.append(group)

    order = [zone["id"] for zone in zones()]
    for zone_id in order:
        if zone_id not in index:
            visit(zone_id)
    position = {zone_id: place for place, zone_id in enumerate(order)}
    return sorted(
        (sorted(group, key=position.__getitem__) for group in groups),
        key=lambda group: position[group[0]],
    )


def for_map(
    *,
    unit_ids: Sequence[str],
    star_years: Mapping[str, int],
    edges: Iterable[Mapping[str, str]],
) -> dict[str, Any]:
    """The zones as the star map sends them, over the stars it sends.

    `unit_ids` are the stars on the map: a zone lists only those, in the
    table's order, and a zone with none of them is still sent, empty, so the
    network has the same nodes whatever is published. `years` is
    `{"from", "to"}` over its stars' years, or None when none of them has one.
    `edges` are the map's prerequisite edges.
    """
    present = set(unit_ids)
    out = []
    for zone in zones():
        stars = [unit_id for unit_id in zone["units"] if unit_id in present]
        years = [star_years[unit_id] for unit_id in stars if unit_id in star_years]
        out.append(
            {
                "zoneId": zone["id"],
                "subjectId": zone["subjectId"],
                "names": {locale: zone["names"][locale] for locale in LOCALES},
                "unitIds": stars,
                "years": {"from": min(years), "to": max(years)} if years else None,
            }
        )
    return {"zones": out, "zoneDependencies": dependencies(edges)}

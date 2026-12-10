#!/usr/bin/env python3
"""Give the seeded ZAP exercises their English, French and Italian text (card 139).

The exercises `scripts/seed_practice.py` writes were German only, so a reader in
English, French or Italian saw the prompt, options, feedback and topic heading in
German. The seed now writes `translations` onto every live exercise, read from
`scripts/seed_practice_translations.json`, and renames the star
`prozentrechnung-u2`, whose name was the same as the knowledge-base star
`prozentrechnung-verhaeltnisse-und-proportionalitaet`. This writes exactly that
onto the table, and nothing else the seed would write:

- an exercise row: its `translations`, and - since they are part of its content -
  its new content hash and version, and its hint non-derivability decision
  reissued against them; then its pointer, re-aimed at the new version;
- the unit row `prozentrechnung-u2`: its `title`, `titles` and `description`.

An exercise whose stored text is not the seed's is left alone and listed: its
translation would not match what it says. Every write is conditional on what was
read (the exercise's content hash, the pointer's, the unit's title), so a row
changed meanwhile is skipped and counted, and a second run picks up whatever is
left. The report also counts, per unit, every live exercise in the table that
still has no text in one of the three languages, these and any other.

The seed stamp (PRACTICE / CURRICULUM_SEED) is not touched: after `--apply`,
`check_curriculum_seed.py` reports the table behind the code until the seed is
run once more in its stamped mode.

    python scripts/backfill_seed_translations.py            # report only, writes nothing
    python scripts/backfill_seed_translations.py --apply    # writes what the report lists
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

ROOT = Path(__file__).resolve().parent.parent
for folder in (ROOT, ROOT / "src"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from scripts import seed_practice  # noqa: E402
from stoa.db.repositories import practice_repo  # noqa: E402
from stoa.security.aws_operator_identity import require_sso_operator_session  # noqa: E402
from stoa.services import curriculum_cache  # noqa: E402

DEFAULT_AWS_ACCOUNT_ID = "562923011260"
RENAMED_UNITS = ("prozentrechnung-u2",)
UNIT_FIELDS = ("title", "titles", "description")
#: What an exercise row holds beside its content; the rest must be the seed's.
_NOT_COMPARED = frozenset(
    {*practice_repo._CHALLENGE_METADATA_FIELDS, "translations", "rollout_state"}
)


def _same(left: Any, right: Any) -> bool:
    def encoded(value: Any) -> str:
        return json.dumps(value, sort_keys=True, ensure_ascii=False, default=seed_practice._json_default)

    return encoded(left) == encoded(right)


def _content(row: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in row.items() if key not in _NOT_COMPARED}


def _missing_locales(row: Mapping[str, Any]) -> list[str]:
    translations = row.get("translations")
    translations = translations if isinstance(translations, Mapping) else {}
    return [
        locale
        for locale in seed_practice.TRANSLATED_LOCALES
        if not isinstance(translations.get(locale), Mapping)
        or not str(translations[locale].get("prompt") or "").strip()
    ]


def _live(row: Mapping[str, Any]) -> bool:
    return str(row.get("rollout_state") or "active").lower() not in {"archived", "preview"}


def stored_challenges(table: Any) -> Iterator[dict[str, Any]]:
    """Every exercise row of the practice partition, page by page."""
    request: dict[str, Any] = {
        "KeyConditionExpression": Key("PK").eq("PRACTICE") & Key("SK").begins_with("CHALLENGE#")
    }
    while True:
        response = table.query(**request)
        yield from response.get("Items", [])
        last = response.get("LastEvaluatedKey")
        if not last:
            break
        request["ExclusiveStartKey"] = last


def _get(table: Any, pk: str, sk: str) -> dict[str, Any] | None:
    return table.get_item(Key={"PK": pk, "SK": sk}).get("Item")


@dataclass
class Plan:
    """What a run would write, and why the rest is left alone."""

    challenges: list[tuple[dict[str, Any], dict[str, Any]]] = field(default_factory=list)
    pointers: list[tuple[dict[str, Any] | None, dict[str, Any]]] = field(default_factory=list)
    units: list[tuple[dict[str, Any], dict[str, Any]]] = field(default_factory=list)
    settled: Counter[str] = field(default_factory=Counter)
    refused: list[str] = field(default_factory=list)
    untranslated: Counter[str] = field(default_factory=Counter)

    def report(self) -> str:
        lines = [
            f"Exercises: to write {len(self.challenges)} | already translated {self.settled['challenge']}",
            f"Pointers: to write {len(self.pointers)} | in place {self.settled['pointer']}",
            f"Units renamed: to write {len(self.units)} | in place {self.settled['unit']}",
            f"Left alone: {len(self.refused)}",
        ]
        lines += [f"  {reason}" for reason in self.refused]
        for row, _ in self.challenges:
            lines.append(f"  write {row['challenge_id']}")
        for row, wanted in self.units:
            lines.append(f"  rename {row['unit_id']}: {row.get('title')!r} -> {wanted['title']!r}")
        total = sum(self.untranslated.values())
        lines.append(f"Live exercises without en/fr/it after this run: {total}")
        lines += [f"  {unit}: {count}" for unit, count in sorted(self.untranslated.items())]
        return "\n".join(lines)


def reissued(stored: Mapping[str, Any], translations: Mapping[str, Any]) -> dict[str, Any]:
    """The stored exercise with `translations`, re-versioned, its decision reissued."""
    canonical = practice_repo.version_challenge({**stored, "translations": translations})
    decision = dict(stored.get("hint_non_derivability_decision") or {})
    if decision:
        decision["challenge_version"] = canonical["challenge_version"]
        decision["content_hash"] = canonical["challenge_content_hash"]
        canonical["hint_non_derivability_decision"] = decision
    return canonical


def plan(
    challenges: Iterable[Mapping[str, Any]],
    pointers: Mapping[str, Mapping[str, Any] | None],
    units: Mapping[str, Mapping[str, Any] | None],
) -> Plan:
    """Compare the stored rows with the seed's and decide what to write."""
    result = Plan()
    wanted_rows = seed_practice.seed_rows()
    wanted = {
        row["challenge_id"]: row
        for row in wanted_rows
        if row["PK"] == "PRACTICE" and row["SK"].startswith("CHALLENGE#") and "translations" in row
    }
    stored_by_id: dict[str, dict[str, Any]] = {}
    for row in challenges:
        if row.get("entity_type") == practice_repo.CHALLENGE_POINTER_ENTITY:
            continue
        stored_by_id[str(row.get("challenge_id"))] = dict(row)

    after: dict[str, dict[str, Any]] = dict(stored_by_id)
    for challenge_id, seed_row in wanted.items():
        stored = stored_by_id.get(challenge_id)
        if stored is None:
            result.refused.append(f"{challenge_id}: not in the table")
            continue
        if stored["SK"] != seed_row["SK"]:
            result.refused.append(f"{challenge_id}: stored under {stored['SK']}, not {seed_row['SK']}")
            continue
        if not _same(_content(stored), _content(seed_row)):
            differing = sorted(
                key for key in set(_content(stored)) | set(_content(seed_row))
                if not _same(stored.get(key), seed_row.get(key))
            )
            result.refused.append(f"{challenge_id}: stored text is not the seed's ({', '.join(differing)})")
            continue
        current = practice_repo.version_challenge(stored)
        if _same(stored.get("translations"), seed_row["translations"]) and (
            current["challenge_content_hash"] == stored.get("challenge_content_hash")
        ):
            result.settled["challenge"] += 1
            target = stored
        else:
            target = reissued(stored, seed_row["translations"])
            result.challenges.append((stored, target))
            after[challenge_id] = target
        pointer = pointers.get(challenge_id)
        expected = practice_repo.challenge_pointer(target)
        if pointer is not None and all(_same(pointer.get(k), v) for k, v in expected.items()):
            result.settled["pointer"] += 1
        else:
            result.pointers.append((dict(pointer) if pointer else None, expected))

    for unit_id in RENAMED_UNITS:
        seed_unit = next(row for row in wanted_rows if row["SK"] == f"UNIT#{unit_id}")
        stored_unit = units.get(unit_id)
        if stored_unit is None:
            result.refused.append(f"{unit_id}: not in the table")
        elif all(_same(stored_unit.get(name), seed_unit.get(name)) for name in UNIT_FIELDS):
            result.settled["unit"] += 1
        else:
            result.units.append((dict(stored_unit), {name: seed_unit[name] for name in UNIT_FIELDS}))

    for row in after.values():
        if _live(row) and _missing_locales(row):
            result.untranslated[str(row.get("unit_id") or "(no unit)")] += 1
    return result


def _conditional(write: Any, **request: Any) -> bool:
    try:
        write(**request)
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") != "ConditionalCheckFailedException":
            raise
        return False
    return True


def challenge_request(stored: Mapping[str, Any], target: Mapping[str, Any]) -> dict[str, Any]:
    fields = ("translations", "challenge_content_hash", "challenge_version", "hint_non_derivability_decision")
    present = [name for name in fields if name in target]
    names = {f"#f{index}": name for index, name in enumerate(present)}
    values = {f":f{index}": target[name] for index, name in enumerate(present)}
    names["#hash"] = "challenge_content_hash"
    if "challenge_content_hash" in stored:
        condition = "#hash = :read"
        values[":read"] = stored["challenge_content_hash"]
    else:
        condition = "attribute_exists(SK) AND attribute_not_exists(#hash)"
    return {
        "Key": {"PK": stored["PK"], "SK": stored["SK"]},
        "UpdateExpression": "SET " + ", ".join(f"#f{i} = :f{i}" for i in range(len(present))),
        "ConditionExpression": condition,
        "ExpressionAttributeNames": names,
        "ExpressionAttributeValues": values,
    }


def pointer_request(stored: Mapping[str, Any] | None, expected: Mapping[str, Any]) -> dict[str, Any]:
    if stored is None:
        return {"Item": dict(expected), "ConditionExpression": "attribute_not_exists(SK)"}
    return {
        "Item": dict(expected),
        "ConditionExpression": "#hash = :read",
        "ExpressionAttributeNames": {"#hash": "challenge_content_hash"},
        "ExpressionAttributeValues": {":read": stored.get("challenge_content_hash")},
    }


def unit_request(stored: Mapping[str, Any], wanted: Mapping[str, Any]) -> dict[str, Any]:
    names = {f"#f{index}": name for index, name in enumerate(UNIT_FIELDS)}
    values = {f":f{index}": wanted[name] for index, name in enumerate(UNIT_FIELDS)}
    names["#title"] = "title"
    values[":read"] = stored.get("title")
    return {
        "Key": {"PK": stored["PK"], "SK": stored["SK"]},
        "UpdateExpression": "SET " + ", ".join(f"#f{i} = :f{i}" for i in range(len(UNIT_FIELDS))),
        "ConditionExpression": "#title = :read",
        "ExpressionAttributeNames": names,
        "ExpressionAttributeValues": values,
    }


def apply(table: Any, planned: Plan) -> Counter[str]:
    """Write every planned row; a row changed since it was read is skipped.

    An exercise goes before its pointer, and a pointer whose exercise was skipped
    is not written: it would aim at a version the table does not hold."""
    outcome: Counter[str] = Counter()
    skipped: set[str] = set()
    for stored, target in planned.challenges:
        if _conditional(table.update_item, **challenge_request(stored, target)):
            outcome["exercises written"] += 1
        else:
            skipped.add(str(stored["challenge_id"]))
            outcome["exercises changed meanwhile, skipped"] += 1
    for stored, expected in planned.pointers:
        if expected["challenge_id"] in skipped:
            outcome["pointers held back"] += 1
        elif _conditional(table.put_item, **pointer_request(stored, expected)):
            outcome["pointers written"] += 1
        else:
            outcome["pointers changed meanwhile, skipped"] += 1
    for stored, wanted in planned.units:
        if _conditional(table.update_item, **unit_request(stored, wanted)):
            outcome["units written"] += 1
        else:
            outcome["units changed meanwhile, skipped"] += 1
    curriculum_cache.touch_catalog_stamp(table)
    return outcome


def read_plan(table: Any) -> Plan:
    challenges = list(stored_challenges(table))
    ids = {str(row.get("challenge_id")) for row in challenges}
    pointers = {
        challenge_id: _get(table, practice_repo.CHALLENGE_POINTER_PK, f"CHALLENGE#{challenge_id}")
        for challenge_id in sorted(ids & set(seed_practice.authored_translations()))
    }
    units = {unit_id: _get(table, "PRACTICE", f"UNIT#{unit_id}") for unit_id in RENAMED_UNITS}
    return plan(challenges, pointers, units)


def run(table: Any, *, apply_writes: bool) -> int:
    planned = read_plan(table)
    print(planned.report())
    if not apply_writes:
        print("[REPORT ONLY] Nothing written. Run again with --apply to write these rows.")
        return 0
    outcome = apply(table, planned)
    print(" | ".join(f"{name}: {count}" for name, count in sorted(outcome.items())) or "Nothing to write.")
    return 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("--table", default=os.environ.get("STOA_TABLE", "stoa-main"))
    parser.add_argument("--region", default=os.environ.get("AWS_DEFAULT_REGION", "eu-central-2"))
    parser.add_argument("--profile", default=os.environ.get("AWS_PROFILE", "stoa"))
    parser.add_argument(
        "--account-id", default=os.environ.get("AWS_ACCOUNT_ID", DEFAULT_AWS_ACCOUNT_ID)
    )
    parser.add_argument("--apply", action="store_true", help="write what the report lists")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    session = require_sso_operator_session(
        profile_name=args.profile,
        region_name=args.region,
        expected_account_id=args.account_id,
    )
    table = session.resource("dynamodb", region_name=args.region).Table(args.table)
    return run(table, apply_writes=args.apply)


if __name__ == "__main__":
    raise SystemExit(main())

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
  reissued against them; and in the same transaction its pointer, re-aimed at
  the new version;
- the unit row `prozentrechnung-u2`: its `title`, `titles` and `description`;
  the topic row `prozentrechnung`: its `description`, which named the star.

An exercise whose stored text is not the seed's, or that is not live in the
table, is left alone and listed: its translation would not match what it says,
or someone took it out. Every write is conditional on what was read (the
exercise's content hash, the pointer's, every renamed field), so a row changed
meanwhile is skipped and counted, the run exits 1, and a second run picks up
whatever is left. The report also counts, per unit, every live exercise in the table that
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
from boto3.dynamodb.types import TypeSerializer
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
#: The rows renamed with the star, and the fields of each this writes.
RENAMED: dict[str, tuple[str, ...]] = {
    "UNIT#prozentrechnung-u2": ("title", "titles", "description"),
    "TOPIC#prozentrechnung": ("description",),
}
#: What an exercise row holds beside its content; the rest must be the seed's.
_NOT_COMPARED = frozenset(
    {*practice_repo._CHALLENGE_METADATA_FIELDS, "translations", "rollout_state"}
)
_serialize = TypeSerializer().serialize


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

    #: (stored exercise, exercise with translations, stored pointer or None)
    challenges: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]] = field(
        default_factory=list
    )
    #: Pointers alone, of an exercise already translated: (stored or None, wanted).
    pointers: list[tuple[dict[str, Any] | None, dict[str, Any]]] = field(default_factory=list)
    #: (stored row, the renamed fields as the seed writes them)
    renamed: list[tuple[dict[str, Any], dict[str, Any]]] = field(default_factory=list)
    settled: Counter[str] = field(default_factory=Counter)
    refused: list[str] = field(default_factory=list)
    untranslated: Counter[str] = field(default_factory=Counter)

    def report(self) -> str:
        lines = [
            f"Exercises: to write {len(self.challenges)} | already translated {self.settled['challenge']}",
            f"Pointers alone: to write {len(self.pointers)} | in place {self.settled['pointer']}",
            f"Renamed rows: to write {len(self.renamed)} | in place {self.settled['renamed']}",
            f"Left alone: {len(self.refused)}",
        ]
        lines += [f"  {reason}" for reason in self.refused]
        for row, _target, _pointer in self.challenges:
            lines.append(f"  write {row['challenge_id']}")
        for row, wanted in self.renamed:
            for name, value in wanted.items():
                lines.append(f"  rename {row['SK']} {name}: {row.get(name)!r} -> {value!r}")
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
    renamed: Mapping[str, Mapping[str, Any] | None],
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
        if not _live(stored):
            result.refused.append(
                f"{challenge_id}: not live in the table (rollout_state={stored.get('rollout_state')})"
            )
            continue
        if not _same(_content(stored), _content(seed_row)):
            differing = sorted(
                key for key in set(_content(stored)) | set(_content(seed_row))
                if not _same(stored.get(key), seed_row.get(key))
            )
            result.refused.append(f"{challenge_id}: stored text is not the seed's ({', '.join(differing)})")
            continue
        pointer = pointers.get(challenge_id)
        pointer = dict(pointer) if pointer else None
        current = practice_repo.version_challenge(stored)
        if _same(stored.get("translations"), seed_row["translations"]) and (
            current["challenge_content_hash"] == stored.get("challenge_content_hash")
        ):
            result.settled["challenge"] += 1
            expected = practice_repo.challenge_pointer(stored)
            if pointer is not None and all(_same(pointer.get(k), v) for k, v in expected.items()):
                result.settled["pointer"] += 1
            else:
                result.pointers.append((pointer, expected))
            continue
        target = reissued(stored, seed_row["translations"])
        result.challenges.append((stored, target, pointer))
        after[challenge_id] = target

    seed_by_key = {row["SK"]: row for row in wanted_rows if row["PK"] == "PRACTICE"}
    for sort_key, fields in RENAMED.items():
        seed_row = seed_by_key[sort_key]
        stored_row = renamed.get(sort_key)
        if stored_row is None:
            result.refused.append(f"{sort_key}: not in the table")
        elif all(_same(stored_row.get(name), seed_row.get(name)) for name in fields):
            result.settled["renamed"] += 1
        else:
            result.renamed.append((dict(stored_row), {name: seed_row[name] for name in fields}))

    for row in after.values():
        if _live(row) and _missing_locales(row):
            result.untranslated[str(row.get("unit_id") or "(no unit)")] += 1
    return result


def _equals_read(
    names: dict[str, str], values: dict[str, Any], read: Mapping[str, Any], fields: Iterable[str]
) -> str:
    """A condition that each of `fields` still holds what was read."""
    clauses = ["attribute_exists(SK)"]
    for index, name in enumerate(fields):
        names[f"#r{index}"] = name
        if name in read:
            values[f":r{index}"] = read[name]
            clauses.append(f"#r{index} = :r{index}")
        else:
            clauses.append(f"attribute_not_exists(#r{index})")
    return " AND ".join(clauses)


def challenge_update(stored: Mapping[str, Any], target: Mapping[str, Any]) -> dict[str, Any]:
    fields = ("translations", "challenge_content_hash", "challenge_version", "hint_non_derivability_decision")
    present = [name for name in fields if name in target]
    names = {f"#f{index}": name for index, name in enumerate(present)}
    values = {f":f{index}": target[name] for index, name in enumerate(present)}
    condition = _equals_read(names, values, stored, ("challenge_content_hash", "rollout_state"))
    return {
        "Key": {"PK": stored["PK"], "SK": stored["SK"]},
        "UpdateExpression": "SET " + ", ".join(f"#f{i} = :f{i}" for i in range(len(present))),
        "ConditionExpression": condition,
        "ExpressionAttributeNames": names,
        "ExpressionAttributeValues": values,
    }


def pointer_put(stored: Mapping[str, Any] | None, expected: Mapping[str, Any]) -> dict[str, Any]:
    if stored is None:
        return {"Item": dict(expected), "ConditionExpression": "attribute_not_exists(SK)"}
    names: dict[str, str] = {}
    values: dict[str, Any] = {}
    condition = _equals_read(names, values, stored, ("challenge_content_hash", "target_sk"))
    request: dict[str, Any] = {
        "Item": dict(expected), "ConditionExpression": condition, "ExpressionAttributeNames": names,
    }
    if values:
        request["ExpressionAttributeValues"] = values
    return request


def renamed_update(stored: Mapping[str, Any], wanted: Mapping[str, Any]) -> dict[str, Any]:
    fields = list(wanted)
    names = {f"#f{index}": name for index, name in enumerate(fields)}
    values = {f":f{index}": wanted[name] for index, name in enumerate(fields)}
    condition = _equals_read(names, values, stored, fields)
    return {
        "Key": {"PK": stored["PK"], "SK": stored["SK"]},
        "UpdateExpression": "SET " + ", ".join(f"#f{i} = :f{i}" for i in range(len(fields))),
        "ConditionExpression": condition,
        "ExpressionAttributeNames": names,
        "ExpressionAttributeValues": values,
    }


def _wire(action: str, body: Mapping[str, Any], table_name: str) -> dict[str, Any]:
    encoded: dict[str, Any] = {**body, "TableName": table_name}
    for name in ("Item", "Key", "ExpressionAttributeValues"):
        if name in encoded:
            encoded[name] = {key: _serialize(value) for key, value in encoded[name].items()}
    return {action: encoded}


def transact(table: Any, operations: list[tuple[str, Mapping[str, Any]]]) -> bool:
    """Write `operations` all or none; False when a condition refused them."""
    table_name = str(getattr(table, "name", "") or "stoa-main")
    items = [_wire(action, body, table_name) for action, body in operations]
    execute = getattr(table, "transact_write_items", None)
    if not callable(execute):
        execute = table.meta.client.transact_write_items
    try:
        execute(TransactItems=items)
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") != "TransactionCanceledException":
            raise
        reasons = [reason.get("Code", "?") for reason in error.response.get("CancellationReasons", [])]
        print(f"  cancelled: {', '.join(reasons) or 'no reason given'}", file=sys.stderr)
        return False
    return True


def apply(table: Any, planned: Plan) -> Counter[str]:
    """Write every planned row; one changed since it was read is skipped.

    An exercise and its pointer go in one transaction, each on condition of what
    was read: both change or neither does, so no reader ever finds a pointer
    aimed at a version the table does not hold."""
    outcome: Counter[str] = Counter()
    try:
        _apply_rows(table, planned, outcome)
    finally:
        curriculum_cache.touch_catalog_stamp(table)
    return outcome


def _apply_rows(table: Any, planned: Plan, outcome: Counter[str]) -> None:
    for stored, target, pointer in planned.challenges:
        if transact(table, [
            ("Update", challenge_update(stored, target)),
            ("Put", pointer_put(pointer, practice_repo.challenge_pointer(target))),
        ]):
            outcome["exercises written with their pointer"] += 1
        else:
            outcome["exercises changed meanwhile, skipped"] += 1
    for stored, expected in planned.pointers:
        if transact(table, [("Put", pointer_put(stored, expected))]):
            outcome["pointers written"] += 1
        else:
            outcome["pointers changed meanwhile, skipped"] += 1
    for stored, wanted in planned.renamed:
        if transact(table, [("Update", renamed_update(stored, wanted))]):
            outcome["renamed rows written"] += 1
        else:
            outcome["renamed rows changed meanwhile, skipped"] += 1


def read_plan(table: Any) -> Plan:
    challenges = list(stored_challenges(table))
    ids = {str(row.get("challenge_id")) for row in challenges}
    pointers = {
        challenge_id: _get(table, practice_repo.CHALLENGE_POINTER_PK, f"CHALLENGE#{challenge_id}")
        for challenge_id in sorted(ids & set(seed_practice.authored_translations()))
    }
    renamed = {sort_key: _get(table, "PRACTICE", sort_key) for sort_key in RENAMED}
    return plan(challenges, pointers, renamed)


def run(table: Any, *, apply_writes: bool) -> int:
    """0 when everything planned was written (or only reported); 1 when a write
    was skipped and the run has to be repeated."""
    planned = read_plan(table)
    print(planned.report())
    if not apply_writes:
        print("[REPORT ONLY] Nothing written. Run again with --apply to write these rows.")
        return 0
    outcome = apply(table, planned)
    print(" | ".join(f"{name}: {count}" for name, count in sorted(outcome.items())) or "Nothing to write.")
    skipped = sum(count for name, count in outcome.items() if "skipped" in name)
    if skipped:
        print(f"{skipped} write(s) skipped because the row changed meanwhile: run again (请重跑).")
        return 1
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

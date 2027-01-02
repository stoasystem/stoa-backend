#!/usr/bin/env python3
"""Compare what each lesson's pointer names with the rows students read (#786).

A lesson's pointer (`CURRICULUM_POINTER#`) names its live version; students read
the lesson and exercise rows in the practice partition. A release writes the one,
then the other, so one that was cut off leaves them apart. `lesson_release`
finishes such a release when it is called again, but only a release it started:
one from before it counts as finished. So this runs before that module is deployed,
and what it finds is mended first. It reports, for a lesson with a live version:

- `version missing`: the pointer names a version that is not stored;
- `lesson row missing`, `exercise rows missing`: students do not see it, or not all;
- `other version`: a row was written from a version that is not the live one;
- `extra exercise rows`: exercises the live version does not have;
- `lookup wrong`: an exercise's id does not lead to its row, so it cannot be answered;

and for the rest:

- `offline but readable`: nothing is live, yet rows a release wrote are still there;
- `lookup without a row`: an exercise id is held by a row that is gone;
- `release unfinished`: started under `lesson_release` and cut off; the same call
  again finishes it.

A live lesson is mended by rolling it back to its own live version, while the code
from before `lesson_release` is still deployed: POST
/admin/curriculum/lessons/{id}/rollback with `versionId` and
`expectedPublishedVersionId` both the live version, and a `reason`. The console has no
button for it. Once `lesson_release` is deployed that call changes nothing for such a
lesson; withdraw it and roll back to the version instead. The others one by one.

Run it again right after that deployment, and release nothing while it goes on: a
release the old code has begun can still write over one of the new code.

    uv run python scripts/check_lesson_releases.py --profile stoa

Read-only: queries and batch reads, no scan, no write. It names lessons, versions and
exercise ids, no content. Lessons released while it runs may show up as a difference;
run it again to see whether one stays. Exit code 1 when anything is reported.
"""

from __future__ import annotations

import argparse
import os
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from boto3.dynamodb.conditions import Key

ROOT = Path(__file__).resolve().parent.parent
for folder in (ROOT, ROOT / "src"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from stoa.db import table as db_table  # noqa: E402
from stoa.db.repositories.curriculum_ops_repo import (  # noqa: E402
    LISTING_INDEX,
    POINTER_LISTING,
    PRACTICE_PK,
)
from stoa.db.repositories.practice_repo import CHALLENGE_POINTER_PK  # noqa: E402
from stoa.security.aws_operator_identity import require_sso_operator_session  # noqa: E402

DEFAULT_AWS_ACCOUNT_ID = "562923011260"

KINDS = (
    "version missing",
    "lesson row missing",
    "exercise rows missing",
    "other version",
    "extra exercise rows",
    "lookup wrong",
    "offline but readable",
    "lookup without a row",
    "release unfinished",
)

type Row = Mapping[str, Any]


@dataclass
class Report:
    live: int = 0
    exercises: int = 0
    seed_only: int = 0
    counts: Counter[str] = field(default_factory=Counter)
    findings: list[str] = field(default_factory=list)

    def add(self, kind: str, lesson_id: str, detail: str) -> None:
        self.counts[kind] += 1
        self.findings.append(f"{kind}: {lesson_id}: {detail}")

    @property
    def total(self) -> int:
        return sum(self.counts.values())

    def text(self) -> str:
        lines = [
            f"Lessons with a live version: {self.live}, with {self.exercises} exercises",
            f"Lessons no release wrote (the seed's), not compared: {self.seed_only}",
        ]
        lines += [f"  {kind}: {self.counts[kind]}" for kind in KINDS]
        lines.append(f"Differences: {self.total}")
        lines += [f"  {line}" for line in self.findings]
        return "\n".join(lines)


def _pages(table: Any, **request: Any) -> Iterator[Row]:
    while True:
        response = table.query(**request)
        yield from response.get("Items", [])
        last = response.get("LastEvaluatedKey")
        if not last:
            return
        request["ExclusiveStartKey"] = last


def _some(values: Iterable[str]) -> str:
    values = sorted(values)
    return ", ".join(values[:8]) + (f" and {len(values) - 8} more" if len(values) > 8 else "")


def _leads_to(lookup: Row | None, row: Row) -> bool:
    """Whether the practice reads would follow this lookup to this row."""
    return (
        lookup is not None
        and lookup.get("target_sk") == row["SK"]
        and lookup.get("challenge_version") == row.get("challenge_version")
        and lookup.get("challenge_content_hash") == row.get("challenge_content_hash")
    )


def check(table: Any, batch: Any = None) -> Report:
    """`batch` answers the batch reads; the table itself does for a double."""
    batch = table if batch is None else batch
    # Pointers first, the versions they name next, the rows last.
    listed = {
        str(row["PK"]).removeprefix("CURRICULUM_POINTER#")
        for row in _pages(
            table,
            IndexName=LISTING_INDEX,
            KeyConditionExpression=Key("listing").eq(POINTER_LISTING),
        )
    }
    lessons: dict[str, Row] = {}
    exercises: dict[str, dict[str, Row]] = defaultdict(dict)
    sort_keys: set[str] = set()
    for prefix in ("LESSON#", "CHALLENGE#"):
        for row in _pages(
            table,
            KeyConditionExpression=Key("PK").eq(PRACTICE_PK) & Key("SK").begins_with(prefix),
            ProjectionExpression=(
                "SK, lesson_id, challenge_id, version_id, manifest_id, "
                "challenge_version, challenge_content_hash"
            ),
            ConsistentRead=True,
        ):
            sort_key = str(row["SK"])
            sort_keys.add(sort_key)
            if prefix == "LESSON#":
                lessons[sort_key.removeprefix(prefix)] = row
            else:
                lesson_id = str(row.get("lesson_id") or sort_key.split("#")[1])
                exercises[lesson_id][str(row.get("challenge_id") or sort_key)] = row
    lookups = {
        str(row["SK"]).removeprefix("CHALLENGE#"): row
        for row in _pages(
            table,
            KeyConditionExpression=Key("PK").eq(CHALLENGE_POINTER_PK),
            ProjectionExpression="SK, target_sk, challenge_version, challenge_content_hash",
            ConsistentRead=True,
        )
    }
    ids = sorted(listed | set(lessons) | set(exercises))
    pointers = db_table.get_many(
        [{"PK": f"CURRICULUM_POINTER#{lesson_id}", "SK": "META"} for lesson_id in ids],
        table=batch,
        consistent=True,
    )
    named = {
        lesson_id: str(pointer["published_version_id"])
        for lesson_id in ids
        if (pointer := pointers.get((f"CURRICULUM_POINTER#{lesson_id}", "META")))
        and pointer.get("published_version_id")
    }
    versions = db_table.get_many(
        [
            {"PK": f"CURRICULUM_VERSION#{lesson_id}", "SK": f"VERSION#{version_id}"}
            for lesson_id, version_id in named.items()
        ],
        table=batch,
        consistent=True,
    )

    report = Report()
    for lesson_id in ids:
        pointer = pointers.get((f"CURRICULUM_POINTER#{lesson_id}", "META")) or {}
        lesson, stored = lessons.get(lesson_id), exercises.get(lesson_id, {})
        if pointer.get("unfinished_release"):
            report.add("release unfinished", lesson_id, str(pointer["unfinished_release"]))
        live = named.get(lesson_id)
        if live is None:
            written = [row for row in (lesson, *stored.values()) if row and row.get("manifest_id")]
            if written:
                was = pointer.get("withdrawn_version_id") or "no version on the pointer"
                report.add(
                    "offline but readable", lesson_id, f"{len(written)} rows left, was {was}"
                )
            elif lesson or stored:
                report.seed_only += 1
            continue
        report.live += 1
        version = versions.get((f"CURRICULUM_VERSION#{lesson_id}", f"VERSION#{live}"))
        if version is None:
            report.add("version missing", lesson_id, live)
            continue
        expected = {
            str(item.get("exercise_id") or item.get("challenge_id"))
            for item in version.get("exercises") or []
        }
        report.exercises += len(expected)
        if lesson is None:
            report.add("lesson row missing", lesson_id, f"live {live}")
        if missing := expected - set(stored):
            report.add("exercise rows missing", lesson_id, f"live {live}: {_some(missing)}")
        if extra := set(stored) - expected:
            report.add("extra exercise rows", lesson_id, f"live {live}: {_some(extra)}")
        others = {
            name: str(row.get("version_id") or "none")
            for name, row in (("the lesson row", lesson), *stored.items())
            if row and name not in extra and row.get("version_id") != live
        }
        if others:
            found = _some(set(others.values()))
            report.add("other version", lesson_id, f"live {live}, found {found}: {_some(others)}")
        wrong = {
            name
            for name in expected & set(stored)
            if not _leads_to(lookups.get(name), stored[name])
        }
        if wrong:
            report.add("lookup wrong", lesson_id, _some(wrong))
    for exercise_id, lookup in sorted(lookups.items()):
        if lookup.get("target_sk") not in sort_keys:
            report.add("lookup without a row", exercise_id, str(lookup.get("target_sk")))
    return report


def run(table: Any, batch: Any = None) -> int:
    report = check(table, batch)
    print(report.text())
    print("[READ ONLY] Nothing written.")
    return 1 if report.total else 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("--table", default=os.environ.get("STOA_TABLE", "stoa-main"))
    parser.add_argument("--region", default=os.environ.get("AWS_DEFAULT_REGION", "eu-central-2"))
    parser.add_argument("--profile", default=os.environ.get("AWS_PROFILE", "stoa"))
    parser.add_argument(
        "--account-id", default=os.environ.get("AWS_ACCOUNT_ID", DEFAULT_AWS_ACCOUNT_ID)
    )
    return parser.parse_args(argv)


def tables(resource: Any, name: str) -> tuple[Any, Any]:
    """The table, and what answers its batch reads on the same verified session.

    Given the table alone, `db_table.get_many` reads on the default credentials."""
    return resource.Table(name), SimpleNamespace(name=name, batch_get_item=resource.batch_get_item)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    session = require_sso_operator_session(
        profile_name=args.profile,
        region_name=args.region,
        expected_account_id=args.account_id,
    )
    return run(*tables(session.resource("dynamodb", region_name=args.region), args.table))


if __name__ == "__main__":
    raise SystemExit(main())

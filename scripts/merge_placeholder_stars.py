#!/usr/bin/env python3
"""Move what hangs under the nineteen placeholder stars to the real stars (#753).

Mathematics began with nineteen stars of its own (`zahlen-u1` ... `daten-u2`).
The knowledge base has a star with the content of each, so they are merged:
`seed_practice.MERGED_STARS` says into which. The seed moves its own lessons and
writes the nineteen star rows archived; this moves the rest of the table:

- **content**: every lesson the curriculum workflow published under one of them,
  with its exercises (re-versioned, their pointers re-aimed) and its stored
  versions, so publishing or rolling back a version keeps the lesson where it
  is now. A moved lesson becomes an `extension` of its star, listed after the
  star's own lessons: it is entrance-exam practice of the sixth primary class,
  and most of the stars are taught earlier, so it must neither hold a star back
  nor put out one a student has lit;
- **students**: the star id on their answers, answer rollups and lesson progress,
  and on the knowledge points their Ask questions named. An answer counts by its
  exercise and a completed lesson by its lesson, so both count for the real star.

A `LIT#` row stays: that student did light that star on that day, and the real
star holds more than the placeholder did, so it is not lit by it.

    python scripts/merge_placeholder_stars.py            # dry run: reports, writes nothing
    python scripts/merge_placeholder_stars.py --apply    # writes what the dry run reported

Run the seed first (`seed_practice.py --knowledge-base-live`), from the same
commit; `--apply` refuses while a placeholder star is still live. Every write is
conditional on what was read: a row changed meanwhile is skipped and counted, the
run exits 1, and a second run picks up what is left. A run with nothing left to
move reports nothing to write.

Nothing printed names a person.
"""

from __future__ import annotations

import argparse
import os
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
for folder in (ROOT, ROOT / "src"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from scripts import seed_practice  # noqa: E402
from stoa.db import table as db_table  # noqa: E402
from stoa.db.repositories import account_deletion_repo, practice_repo  # noqa: E402
from stoa.security.aws_operator_identity import require_sso_operator_session  # noqa: E402
from stoa.services import curriculum_cache, curriculum_translations, student_evidence  # noqa: E402

Row = dict[str, Any]

DEFAULT_AWS_ACCOUNT_ID = "562923011260"
MERGED_STARS = seed_practice.MERGED_STARS
_SHORTENING = "brueche-brueche-kuerzen-addieren-und-subtrahieren"
_TIME = "groessen-zeit-uhrzeit-und-zeitdauer"
#: The published lessons that go to another star than the rest of their placeholder's:
#: adding fractions, and writing a share as a shortened fraction, out of "Brüche
#: rechnen"; units of time out of "Masseinheiten umrechnen".
LESSON_STARS: dict[str, str] = {
    "zap-bru-addition": _SHORTENING,
    "zap-bru-anteilsbruch": _SHORTENING,
    "zap1-bru-anteil-zahlenstrahl": _SHORTENING,
    "zap1-gr-zeit-umrechnen": _TIME,
    "zap1-gr-zeit-gleichung": _TIME,
}
#: Added to a moved lesson's order. The real stars number theirs up to 561, and
#: the moved ones run from 101, so they follow without meeting any.
ORDER_SHIFT = 600
SCAN_SEGMENTS = 8
#: Star ids changed in one student transaction, beside the fence and registry rows.
BATCH = 25


def seeded_lesson_stars() -> dict[str, str]:
    """The star the seed hangs each of its lessons under."""
    return {
        str(row["lesson_id"]): str(row["unit_id"])
        for row in seed_practice.seed_rows()
        if row["PK"] == "PRACTICE" and row["SK"].startswith("LESSON#")
    }


class Stars:
    """Where a lesson, or a placeholder star named without one, went."""

    def __init__(self) -> None:
        self._of_lesson = {**seeded_lesson_stars(), **LESSON_STARS}

    def __call__(self, unit_id: object, lesson_id: object = "") -> str:
        old = str(unit_id or "")
        if old not in MERGED_STARS:
            return old
        return self._of_lesson.get(str(lesson_id or ""), MERGED_STARS[old])


@dataclass
class Plan:
    """What a run would write."""

    live_placeholders: list[str] = field(default_factory=list)
    unseeded_lessons: list[str] = field(default_factory=list)
    lessons: list[tuple[Row, dict[str, Any]]] = field(default_factory=list)
    challenges: list[tuple[Row, Row]] = field(default_factory=list)
    versions: list[tuple[Row, dict[str, Any]]] = field(default_factory=list)
    #: student id -> the rows to change
    attempts: dict[str, list[Row]] = field(default_factory=lambda: defaultdict(list))
    rollups: dict[str, list[Row]] = field(default_factory=lambda: defaultdict(list))
    progress: dict[str, list[Row]] = field(default_factory=lambda: defaultdict(list))
    asked: dict[str, list[Row]] = field(default_factory=lambda: defaultdict(list))
    answers: dict[str, list[Row]] = field(default_factory=lambda: defaultdict(list))
    lit: Counter[str] = field(default_factory=Counter)
    problems: list[str] = field(default_factory=list)

    @property
    def students(self) -> list[str]:
        return sorted({*self.attempts, *self.rollups, *self.progress, *self.asked, *self.answers})

    @property
    def nothing(self) -> bool:
        return not (self.lessons or self.challenges or self.versions or self.students)


def _is_placeholder(unit_id: object) -> bool:
    return str(unit_id or "") in MERGED_STARS


def moved_challenge(stored: Mapping[str, Any], star: str) -> Row:
    """The exercise under `star`, re-versioned, and its hint decision reissued."""
    canonical = practice_repo.version_challenge({**stored, "unit_id": star})
    decision = dict(stored.get("hint_non_derivability_decision") or {})
    if decision:
        decision["challenge_version"] = canonical["challenge_version"]
        decision["content_hash"] = canonical["challenge_content_hash"]
        canonical["hint_non_derivability_decision"] = decision
    return canonical


def _moved_place(lesson: Mapping[str, Any], star: str) -> dict[str, Any]:
    return {"unit_id": star, "order": int(lesson.get("order") or 0) + ORDER_SHIFT, "extension": True}


def _points(row: Mapping[str, Any]) -> list[Any]:
    structured = row.get("structured")
    points = structured.get("knowledgePoints") if isinstance(structured, Mapping) else None
    return points if isinstance(points, list) else []


def plan(rows: Iterable[Row], stars: Stars | None = None) -> Plan:
    """What of these rows still names a placeholder star, and what it becomes."""
    star_of = stars or Stars()
    seeded = seeded_lesson_stars()
    found = Plan()
    for row in rows:
        pk, sk = str(row.get("PK") or ""), str(row.get("SK") or "")
        kind, _, owner = pk.partition("#")
        unit_id = row.get("unit_id")
        if pk == "PRACTICE" and _is_placeholder(unit_id):
            lesson_id = str(row.get("lesson_id") or "")
            star = star_of(unit_id, lesson_id)
            if sk.startswith("UNIT#"):
                if str(row.get("rollout_state") or "").lower() != seed_practice.RETIRED:
                    found.live_placeholders.append(str(unit_id))
            elif lesson_id in seeded:
                if sk.startswith("LESSON#"):
                    found.unseeded_lessons.append(lesson_id)
            elif sk.startswith("LESSON#"):
                found.lessons.append((row, _moved_place(row, star)))
            elif sk.startswith("CHALLENGE#"):
                found.challenges.append((row, moved_challenge(row, star)))
                found.problems += [
                    f"{row.get('challenge_id')}: skill {skill} hangs under "
                    f"{curriculum_translations.skill_unit_id(str(skill))}, not {star}"
                    for skill in row.get("skills") or ()
                    if curriculum_translations.skill_unit_id(str(skill)) != star
                ]
        elif kind == "CURRICULUM_VERSION":
            lesson = row.get("lesson")
            if isinstance(lesson, Mapping) and _is_placeholder(lesson.get("unit_id")):
                star = star_of(lesson["unit_id"], row.get("public_id") or lesson.get("lesson_id"))
                found.versions.append((row, _moved_place(lesson, star)))
        elif kind == "ATTEMPTS" and _is_placeholder(unit_id):
            into = found.attempts if sk.startswith("ATTEMPT#") else found.rollups
            into[owner].append(row)
        elif kind == "PROGRESS" and _is_placeholder(unit_id):
            found.progress[owner].append(row)
        elif kind == "ACTIVITY" and _is_placeholder(unit_id):
            found.lit[str(unit_id)] += 1
        elif kind == "CONV":
            student_id = str(row.get("student_id") or "")
            if any(_is_placeholder(unit) for unit in row.get("unit_ids") or ()):
                found.asked[student_id].append(row)
            elif any(
                isinstance(point, Mapping) and _is_placeholder(point.get("unitId"))
                for point in _points(row)
            ):
                found.answers[student_id].append(row)
    return found


def report(found: Plan) -> str:
    def total(rows: Mapping[str, Sequence[Row]]) -> int:
        return sum(len(some) for some in rows.values())

    lines = [
        f"Content: lessons {len(found.lessons)} | exercises {len(found.challenges)}"
        f" | stored versions {len(found.versions)}",
        f"Students: {len(found.students)} | answers {total(found.attempts)}"
        f" | rollups {total(found.rollups)} | lesson progress {total(found.progress)}"
        f" | Ask records {total(found.asked)} | Ask answers {total(found.answers)}",
        f"Lighting rows kept as they are: {sum(found.lit.values())}",
    ]
    moved: dict[tuple[str, str], list[str]] = defaultdict(list)
    for row, place in found.lessons:
        moved[(str(row["unit_id"]), place["unit_id"])].append(str(row["lesson_id"]))
    for (old, star), lessons in sorted(moved.items()):
        lines.append(f"  {old} -> {star}: {', '.join(sorted(lessons))}")
    if found.live_placeholders or found.unseeded_lessons:
        lines.append(
            f"The seed has to run first: {len(found.live_placeholders)} placeholder stars are"
            f" still live, {len(found.unseeded_lessons)} seeded lessons still hang under one."
        )
    lines += [f"  problem: {problem}" for problem in found.problems]
    return "\n".join(lines)


# ── Writing ───────────────────────────────────────────────────────────────


def _set_place(
    row: Mapping[str, Any], place: Mapping[str, Any], *, old: str, within: str = ""
) -> dict[str, Any]:
    """An Update setting `place` on the row, or inside its map `within`, while it is still under `old`."""
    names = {f"#f{index}": name for index, name in enumerate(place)}
    values: dict[str, Any] = {f":f{index}": value for index, value in enumerate(place.values())}
    path = ""
    if within:
        names["#within"] = within
        path = "#within."
    unit = list(place).index("unit_id")
    return {
        "Key": {"PK": row["PK"], "SK": row["SK"]},
        "UpdateExpression": "SET " + ", ".join(f"{path}#f{i} = :f{i}" for i in range(len(place))),
        "ConditionExpression": f"{path}#f{unit} = :old",
        "ExpressionAttributeNames": names,
        "ExpressionAttributeValues": {**values, ":old": old},
    }


def _challenge_operations(stored: Row, target: Row) -> list[dict[str, Any]]:
    """The exercise and its pointer, both or neither, while each is what was read."""
    old_hash = stored.get("challenge_content_hash")
    unchanged = {
        "ConditionExpression": "challenge_content_hash = :old",
        "ExpressionAttributeValues": {":old": old_hash},
    }
    return [
        {"Put": {"Item": target, **unchanged}},
        {"Put": {"Item": practice_repo.challenge_pointer(target), **unchanged}},
    ]


def apply_content(table: Any, found: Plan) -> Counter[str]:
    def one(name: str, operations: list[dict[str, Any]]) -> str:
        try:
            db_table.transact(operations, table=table)
            return name
        except db_table.WriteRefused:
            return f"{name}, changed since read: skipped"

    work = [
        *(("exercise", _challenge_operations(*pair)) for pair in found.challenges),
        *(
            ("lesson", [{"Update": _set_place(row, place, old=str(row["unit_id"]))}])
            for row, place in found.lessons
        ),
        *(
            (
                "version",
                [{"Update": _set_place(row, place, old=str(row["lesson"]["unit_id"]), within="lesson")}],
            )
            for row, place in found.versions
        ),
    ]
    with ThreadPoolExecutor(max_workers=8) as pool:
        outcome = Counter(pool.map(lambda item: one(*item), work))
    if work:
        curriculum_cache.touch_catalog_stamp(table)
    return outcome


def _unit_update(row: Row, star: str) -> dict[str, Any]:
    return {"Update": _set_place(row, {"unit_id": star}, old=str(row["unit_id"]))}


def _asked_update(row: Row, star_of: Stars) -> dict[str, Any]:
    stars = list(dict.fromkeys(star_of(unit) for unit in row["unit_ids"]))
    return {
        "Update": {
            "Key": {"PK": row["PK"], "SK": row["SK"]},
            "UpdateExpression": "SET unit_ids = :new",
            "ConditionExpression": "unit_ids = :old",
            "ExpressionAttributeValues": {":new": stars, ":old": list(row["unit_ids"])},
        }
    }


def _answer_update(row: Row, star_of: Stars) -> dict[str, Any]:
    old = _points(row)
    new = [
        {**point, "unitId": star_of(point.get("unitId"))}
        if isinstance(point, Mapping) and _is_placeholder(point.get("unitId"))
        else point
        for point in old
    ]
    return {
        "Update": {
            "Key": {"PK": row["PK"], "SK": row["SK"]},
            "UpdateExpression": "SET structured.knowledgePoints = :new",
            "ConditionExpression": "structured.knowledgePoints = :old",
            "ExpressionAttributeValues": {":new": new, ":old": old},
        }
    }


def _rollup_operations(
    student_id: str,
    old: Row,
    star: str,
    there: Row | None,
    expected: student_evidence.AttemptRollup | None,
    generation: int,
) -> list[dict[str, Any]]:
    """The rollup under its new star, and the old one gone, in one transaction.

    An answer given since the content moved has already started the row under the
    new star, so the two are joined; which exercises are still open is read off
    the answers, the only place that says which answer came last."""
    lesson_id = str(old.get("lesson_id") or "")
    key = practice_repo.attempt_rollup_key(student_id, lesson_id, star)
    item: Row = {**old, **key, "unit_id": star, "account_fence_generation": generation}
    if there is not None:
        for name in ("right_alone", "right_asked"):
            joined = {*(old.get(name) or ()), *(there.get(name) or ())}
            if joined:
                item[name] = joined
        item["last_judged_at"] = max(
            str(old.get("last_judged_at") or ""), str(there.get("last_judged_at") or "")
        )
        item.pop("wrong_open", None)
        if expected is not None and expected.wrong_open:
            item["wrong_open"] = set(expected.wrong_open)
    if there is None:
        put: dict[str, Any] = {"Item": item, "ConditionExpression": "attribute_not_exists(PK)"}
    else:
        put = {
            "Item": item,
            "ConditionExpression": "last_judged_at = :at",
            "ExpressionAttributeValues": {":at": there.get("last_judged_at")},
        }
    return [
        {"Put": put},
        {
            "Delete": {
                "Key": {"PK": old["PK"], "SK": old["SK"]},
                "ConditionExpression": "last_judged_at = :at",
                "ExpressionAttributeValues": {":at": old.get("last_judged_at")},
            }
        },
    ]


def apply_student(table: Any, found: Plan, student_id: str, star_of: Stars) -> Counter[str]:
    outcome: Counter[str] = Counter()
    try:
        generation = int(
            account_deletion_repo.require_active_account_fence(student_id, table=table)["generation"]
        )

        def write(name: str, operations: list[dict[str, Any]], count: int) -> None:
            try:
                db_table.fenced(student_id, operations, generation=generation, table=table)
                outcome[name] += count
            except db_table.WriteRefused:
                outcome[f"{name}, changed since read: skipped"] += count

        for name, updates in (
            ("answers", [_unit_update(row, star_of(row["unit_id"], row.get("lesson_id")))
                         for row in found.attempts.get(student_id, ())]),
            ("lesson progress", [_unit_update(row, star_of(row["unit_id"], row.get("lesson_id")))
                                 for row in found.progress.get(student_id, ())]),
            ("Ask records", [_asked_update(row, star_of) for row in found.asked.get(student_id, ())]),
            ("Ask answers", [_answer_update(row, star_of) for row in found.answers.get(student_id, ())]),
        ):
            for start in range(0, len(updates), BATCH):
                some = updates[start : start + BATCH]
                write(name, some, len(some))

        rollups = found.rollups.get(student_id, [])
        if rollups:
            stored = {
                (str(row.get("lesson_id") or ""), str(row.get("unit_id") or "")): row
                for row in practice_repo.list_attempt_rollups(student_id, table=table)
                if row.get("entity_type") == practice_repo.ATTEMPT_ROLLUP_ENTITY
            }
            expected = student_evidence.expected_attempt_rollups(
                practice_repo.list_attempt_facts(student_id, table=table)
            )
            for row in rollups:
                lesson_id = str(row.get("lesson_id") or "")
                star = star_of(row["unit_id"], lesson_id)
                old = stored.get((lesson_id, str(row["unit_id"])))
                if old is None:
                    continue
                write(
                    "rollups",
                    _rollup_operations(
                        student_id, old, star, stored.get((lesson_id, star)),
                        expected.get((lesson_id, star)), generation,
                    ),
                    1,
                )
    except account_deletion_repo.AccountDeletionConflict:
        outcome["student, account not writable: skipped"] += 1
    return outcome


# ── Running ───────────────────────────────────────────────────────────────


def read_rows(table: Any) -> list[Row]:
    """The rows of the partitions a star id is written in, from one scan in segments.

    No index finds a star id across the students, so this reads the table once."""
    kinds = ("PRACTICE", "CURRICULUM_VERSION#", "ATTEMPTS#", "PROGRESS#", "ACTIVITY#", "CONV#")

    def segment(number: int) -> list[Row]:
        found: list[Row] = []
        request: dict[str, Any] = {"Segment": number, "TotalSegments": SCAN_SEGMENTS}
        while True:
            response = table.scan(**request)
            found += [
                row for row in response.get("Items", ()) if str(row.get("PK") or "").startswith(kinds)
            ]
            last = response.get("LastEvaluatedKey")
            if not last:
                return found
            request["ExclusiveStartKey"] = last

    with ThreadPoolExecutor(max_workers=SCAN_SEGMENTS) as pool:
        return [row for rows in pool.map(segment, range(SCAN_SEGMENTS)) for row in rows]


def run(table: Any, *, apply_writes: bool, rows: Iterable[Row] | None = None) -> int:
    star_of = Stars()
    found = plan(read_rows(table) if rows is None else rows, star_of)
    print(report(found))
    if found.problems:
        print("Nothing written: an exercise would hang under a star its skill does not.")
        return 1
    if not apply_writes:
        print("[DRY RUN] Nothing written. Run again with --apply to write these rows.")
        return 0
    if found.live_placeholders or found.unseeded_lessons:
        print("Nothing written: run the seed first.")
        return 1
    if found.nothing:
        print("Nothing to write.")
        return 0
    # Content first: an answer given from now on is written under the real star.
    outcome = apply_content(table, found)
    for student_id in found.students:
        outcome.update(apply_student(table, found, student_id, star_of))
    print(" | ".join(f"{name}: {number}" for name, number in sorted(outcome.items())))
    return 1 if any("skipped" in name for name in outcome) else 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n", 1)[0])
    parser.add_argument("--table", default=os.environ.get("STOA_TABLE", "stoa-main"))
    parser.add_argument("--region", default=os.environ.get("AWS_DEFAULT_REGION", "eu-central-2"))
    parser.add_argument("--profile", default=os.environ.get("AWS_PROFILE", "stoa"))
    parser.add_argument(
        "--account-id", default=os.environ.get("AWS_ACCOUNT_ID", DEFAULT_AWS_ACCOUNT_ID)
    )
    parser.add_argument("--apply", action="store_true", help="write what the dry run reports")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    # The gateway's transactions go through a client of its own, on the default session.
    os.environ["AWS_PROFILE"] = args.profile
    os.environ["AWS_DEFAULT_REGION"] = args.region
    session = require_sso_operator_session(
        profile_name=args.profile,
        region_name=args.region,
        expected_account_id=args.account_id,
    )
    table = session.resource("dynamodb", region_name=args.region).Table(args.table)
    db_table.install(table)
    return run(table, apply_writes=args.apply)


if __name__ == "__main__":
    raise SystemExit(main())

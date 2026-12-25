"""DynamoDB access patterns for internal curriculum authoring workflows."""

from __future__ import annotations

import time
from collections.abc import Callable, Iterable, Iterator, Mapping
from decimal import Decimal
from itertools import islice
from typing import NamedTuple, Protocol, SupportsInt, runtime_checkable
from uuid import uuid4

from boto3.dynamodb.conditions import Attr, Key

from stoa.db import table as db_table
from stoa.db.dynamodb import omit_none_attributes
from stoa.db.repositories import practice_repo


VERSION_ENTITY = "curriculum_version"
POINTER_ENTITY = "curriculum_pointer"
MANIFEST_ENTITY = "curriculum_publish_manifest"
AUDIT_ENTITY = "curriculum_audit_event"
MIGRATION_ENTITY = "curriculum_migration_evidence"

# The worklist reads versions and pointers through GSI-Listing (card 133), not a
# scan: a version is listed under when it was last touched, a pointer in a
# list of its own. Every write of either row sets the keys.
LISTING_INDEX = "GSI-Listing"
VERSION_LISTING = "curriculum_version"
POINTER_LISTING = "curriculum_pointer"
_LISTING_INDEX_KEY = ("PK", "SK", "listing", "listed_at")
_LISTED_AT_UNKNOWN = "1970-01-01T00:00:00Z"


type CurriculumItem = dict[str, object]


@runtime_checkable
class _GetTable(Protocol):
    def get_item(self, **kwargs: object) -> object: ...


@runtime_checkable
class _PutTable(Protocol):
    def put_item(self, **kwargs: object) -> object: ...


@runtime_checkable
class _QueryTable(Protocol):
    def query(self, **kwargs: object) -> object: ...


@runtime_checkable
class _UpdateTable(Protocol):
    def update_item(self, **kwargs: object) -> object: ...


@runtime_checkable
class _DeleteTable(Protocol):
    def delete_item(self, **kwargs: object) -> object: ...


class StalePointerError(RuntimeError):
    """Raised when a conditional publish/rollback pointer update loses a race."""


class ReleaseOvertakenError(RuntimeError):
    """Raised when a write of a release comes after a later release took its place."""


class ExerciseIdConflictError(RuntimeError):
    """Raised when an exercise id already resolves to another lesson's exercise."""


def _mapping(value: object) -> CurriculumItem:
    if not isinstance(value, Mapping):
        raise RuntimeError("curriculum dependency unavailable")
    item: CurriculumItem = {}
    for key, member in value.items():
        if not isinstance(key, str):
            raise RuntimeError("curriculum dependency unavailable")
        item[key] = member
    return item


def _get_item(table: object, **kwargs: object) -> CurriculumItem:
    if not isinstance(table, _GetTable):
        raise RuntimeError("curriculum dependency unavailable")
    return _mapping(table.get_item(**kwargs))


def _put_item(table: object, **kwargs: object) -> object:
    if not isinstance(table, _PutTable):
        raise RuntimeError("curriculum dependency unavailable")
    item = kwargs.get("Item")
    if isinstance(item, Mapping):
        # A fresh draft has no review state yet, and `review_state` keys
        # GSI-ReviewState; the table refuses it as NULL.
        kwargs["Item"] = omit_none_attributes(item)
    return table.put_item(**kwargs)


def _query(table: object, **kwargs: object) -> CurriculumItem:
    if not isinstance(table, _QueryTable):
        raise RuntimeError("curriculum dependency unavailable")
    return _mapping(table.query(**kwargs))


def _update_item(table: object, **kwargs: object) -> CurriculumItem:
    if not isinstance(table, _UpdateTable):
        raise RuntimeError("curriculum dependency unavailable")
    return _mapping(table.update_item(**kwargs))


def _practice_rows(table: object, **request: object) -> list[CurriculumItem]:
    """Every row one practice query admits, across at most `PRACTICE_PAGE_BUDGET` pages."""
    if not isinstance(table, _QueryTable):
        raise RuntimeError("curriculum dependency unavailable")
    items: list[CurriculumItem] = []
    started_at: dict[str, object] | None = None
    for page in islice(db_table.pages("query", table=table, **request), PRACTICE_PAGE_BUDGET):
        items.extend(_items(page.items))
        if page.last_key is None:
            return items
        if page.last_key == started_at:
            raise RuntimeError("practice pagination did not move forward")
        started_at = page.last_key
    raise RuntimeError("practice pagination exceeded the bounded page limit")


def _delete_item(table: object, **kwargs: object) -> object:
    if not isinstance(table, _DeleteTable):
        raise RuntimeError("curriculum dependency unavailable")
    return table.delete_item(**kwargs)


def _items(value: object) -> list[CurriculumItem]:
    if not isinstance(value, list):
        raise RuntimeError("curriculum dependency unavailable")
    return [_mapping(item) for item in value]


def _integer(value: object) -> int:
    if isinstance(value, (str, bytes, bytearray, SupportsInt)):
        return int(value)
    raise RuntimeError("curriculum dependency unavailable")


def _listed_at(item: Mapping[str, object]) -> str:
    # `updated_at`, the worklist's order; one without it sorts last, as before.
    value = item.get("updated_at")
    return value if isinstance(value, str) and value else _LISTED_AT_UNKNOWN


def listing_fields(item: Mapping[str, object]) -> dict[str, str]:
    """The GSI-Listing keys a version or pointer row carries; none for any other row."""
    entity_type = item.get("entity_type")
    if entity_type == VERSION_ENTITY:
        return {"listing": VERSION_LISTING, "listed_at": _listed_at(item)}
    if entity_type == POINTER_ENTITY:
        return {"listing": POINTER_LISTING, "listed_at": _listed_at(item)}
    return {}


def _version_row(item: CurriculumItem) -> CurriculumItem:
    row: CurriculumItem = {
        "PK": f"CURRICULUM_VERSION#{item['public_id']}",
        "SK": f"VERSION#{item['version_id']}",
        "entity_type": VERSION_ENTITY,
        **item,
    }
    return {**row, **listing_fields(row)}


def put_version(item: CurriculumItem) -> None:
    _put_item(db_table.table(), Item=_version_row(item))


def put_released_version(item: CurriculumItem, release_id: str) -> None:
    """Store the state a release gave its version, while that release is the latest."""
    _write_for_release(item["public_id"], release_id, [{"Put": {"Item": _version_row(item)}}])


# Every read of a lesson's versions, pointer and manifests is strongly consistent.
# The workflow reads back what it has just written - submit-review, then approve
# in the same request - and an eventually consistent read could still see the
# state before the write: a bulk publish was refused `not_in_review` that way
# right after its own submit-review, publishing the ZAP1 batch (#423).


def get_version(public_id: str, version_id: str) -> CurriculumItem | None:
    table = db_table.table()
    resp = _get_item(
        table,
        Key={
            "PK": f"CURRICULUM_VERSION#{public_id}",
            "SK": f"VERSION#{version_id}",
        },
        ConsistentRead=True,
    )
    item = resp.get("Item")
    return _mapping(item) if item is not None else None


def list_versions(public_id: str) -> list[CurriculumItem]:
    """Every version of one lesson, across every page."""
    table = db_table.table()
    rows = db_table.rows(
        "query",
        table=table,
        KeyConditionExpression=(
            Key("PK").eq(f"CURRICULUM_VERSION#{public_id}") & Key("SK").begins_with("VERSION#")
        ),
        ConsistentRead=True,
    )
    return _items(rows)


def get_manifest(public_id: str, manifest_id: str) -> CurriculumItem | None:
    table = db_table.table()
    resp = _get_item(
        table,
        Key={"PK": f"CURRICULUM_MANIFEST#{public_id}", "SK": f"MANIFEST#{manifest_id}"},
        ConsistentRead=True,
    )
    item = resp.get("Item")
    return _mapping(item) if item is not None else None


def get_pointer(public_id: str) -> CurriculumItem | None:
    table = db_table.table()
    resp = _get_item(
        table, Key={"PK": f"CURRICULUM_POINTER#{public_id}", "SK": "META"}, ConsistentRead=True
    )
    item = resp.get("Item")
    return _mapping(item) if item is not None else None


def put_pointer(item: CurriculumItem) -> None:
    """Set the named fields on a lesson's pointer and keep every field it does not name.

    A new draft names only `draft_version_id`. Replacing the row erased the published
    version and manifest, so the next publish that named the live version as expected
    was refused as stale. Sent as a transaction to be tried again when a release of
    the lesson holds the row: the draft it names is already stored."""
    fields = {
        "entity_type": POINTER_ENTITY,
        **{key: value for key, value in item.items() if value is not None},
    }
    fields.update(listing_fields(fields))
    names = {f"#f{index}": key for index, key in enumerate(sorted(fields))}
    values: CurriculumItem = {f":f{index}": fields[key] for index, key in enumerate(sorted(fields))}
    _transact(
        [
            {
                "Update": {
                    "Key": {"PK": f"CURRICULUM_POINTER#{item['public_id']}", "SK": "META"},
                    "UpdateExpression": "SET "
                    + ", ".join(f"{name} = :{name[1:]}" for name in names),
                    "ExpressionAttributeNames": names,
                    "ExpressionAttributeValues": values,
                }
            }
        ]
    )


_TRANSACT_ATTEMPTS = 5
_TRANSACT_WAIT_SECONDS = 0.05
# Nothing wrong with the request: it can go through a moment later.
_PASSING_REASONS = frozenset(
    {db_table.ReasonKind.TRANSACTION_CONFLICT, db_table.ReasonKind.RETRYABLE}
)


def _transact(operations: list[dict[str, object]]) -> None:
    """One transaction; tried again while the table is busy.

    Two releases of a lesson at once both name its pointer, and the table turns one
    of them away without looking at its condition. The client retries neither that
    nor a throttled operation inside a transaction."""
    for attempt in range(1, _TRANSACT_ATTEMPTS + 1):
        try:
            return db_table.transact(operations)
        except db_table.WriteRefused as exc:
            if exc.failed_conditions:
                raise
            busy = bool(exc.causes) and exc.causes <= _PASSING_REASONS
            if not busy or attempt == _TRANSACT_ATTEMPTS:
                # Still busy, or a fault in the request: nothing was written, and nothing says
                # another version went live.
                raise db_table.TableUnavailable(exc.code) from exc
        time.sleep(_TRANSACT_WAIT_SECONDS * attempt)


_WITHDRAWAL_ID_PREFIX = "withdrawal_"


def new_withdrawal_id() -> str:
    return f"{_WITHDRAWAL_ID_PREFIX}{uuid4().hex}"


def is_withdrawal_id(release_id: str) -> bool:
    return release_id.startswith(_WITHDRAWAL_ID_PREFIX)


def _write_for_release(
    public_id: object, release_id: str, operations: list[dict[str, object]]
) -> None:
    """Write these rows if `release_id` is still the lesson's latest release.

    Raises `ReleaseOvertakenError`, with nothing written, once a later release has
    moved the pointer: no release can write over the one that replaced it, however
    slow it is. Any other condition that fails is `WriteRefused`.

    The manifest is checked beside `release_id` because code from before releases
    were marked, which answers for a moment during a deployment, moves the pointer
    without touching the latter."""
    manifest = (
        "attribute_not_exists(#manifest_id)"
        if is_withdrawal_id(release_id)
        else "#manifest_id = :release_id"
    )
    check: dict[str, object] = {
        "ConditionCheck": {
            "Key": {"PK": f"CURRICULUM_POINTER#{public_id}", "SK": "META"},
            "ConditionExpression": f"#release_id = :release_id AND {manifest}",
            "ExpressionAttributeNames": {
                "#release_id": "release_id",
                "#manifest_id": "manifest_id",
            },
            "ExpressionAttributeValues": {":release_id": release_id},
        }
    }
    try:
        _transact([check, *operations])
    except db_table.WriteRefused as exc:
        if 0 in exc.failed_conditions:
            raise ReleaseOvertakenError(release_id) from exc
        raise


def _move_pointer(
    seen: CurriculumItem,
    fields: CurriculumItem,
    *,
    removed: tuple[str, ...],
    manifest: CurriculumItem | None = None,
) -> None:
    """Set and remove pointer fields, with the manifest, if it is still as `seen`.

    As seen means the same live version put there by the same release: a version
    taken offline and brought back in between is another release."""
    public_id = fields["public_id"]
    guards = ("published_version_id", "manifest_id", "release_id")
    names = {f"#{name}": name for name in (*fields, *removed, *guards)}
    values: CurriculumItem = {f":{name}": value for name, value in fields.items()}
    conditions = []
    for name in guards:
        if seen.get(name) is None:
            conditions.append(f"attribute_not_exists(#{name})")
        else:
            conditions.append(f"#{name} = :seen_{name}")
            values[f":seen_{name}"] = seen[name]
    operations: list[dict[str, object]] = [
        {
            "Update": {
                "Key": {"PK": f"CURRICULUM_POINTER#{public_id}", "SK": "META"},
                "UpdateExpression": (
                    "SET " + ", ".join(f"#{name} = :{name}" for name in fields)
                    + " REMOVE " + ", ".join(f"#{name}" for name in removed)
                ),
                "ConditionExpression": " AND ".join(conditions),
                "ExpressionAttributeNames": names,
                "ExpressionAttributeValues": values,
            }
        }
    ]
    if manifest is not None:
        row = {
            "PK": f"CURRICULUM_MANIFEST#{public_id}",
            "SK": f"MANIFEST#{manifest['manifest_id']}",
            "entity_type": MANIFEST_ENTITY,
            **manifest,
        }
        operations.append({"Put": {"Item": row}})
    try:
        _transact(operations)
    except db_table.WriteRefused as exc:
        raise StalePointerError("Published pointer changed") from exc


def start_release(manifest: CurriculumItem, *, seen: CurriculumItem) -> None:
    """Make a version live: its manifest and the pointer that names it, or neither.

    The pointer moves only if it is still as `seen`, else `StalePointerError`.
    `release_id` says which release the lesson's rows are written for, and
    `unfinished_release` that they are still to be written; `finish_release` takes
    that away. A pointer without it is finished."""
    created_at = str(manifest["created_at"])
    _move_pointer(
        seen,
        {
            "entity_type": POINTER_ENTITY,
            "public_id": manifest["public_id"],
            "published_version_id": manifest["lesson_version_id"],
            "manifest_id": manifest["manifest_id"],
            "release_id": manifest["manifest_id"],
            "unfinished_release": manifest["manifest_id"],
            "updated_by": manifest["created_by"],
            "updated_at": created_at,
            "listing": POINTER_LISTING,
            "listed_at": created_at or _LISTED_AT_UNKNOWN,
        },
        removed=("withdrawn_version_id", "withdrawal_reason"),
        manifest=manifest,
    )


def start_withdrawal(
    *,
    public_id: str,
    version_id: str,
    withdrawal_id: str,
    seen: CurriculumItem,
    actor_id: str,
    updated_at: str,
    reason: str,
) -> None:
    """Leave a lesson without a live version, if its pointer is still as `seen`.

    The practice rows are still to be removed: `unfinished_release` as in
    `start_release`. The reason stays on the pointer for whoever finishes; a
    withdrawal has no manifest to keep it."""
    _move_pointer(
        seen,
        {
            "public_id": public_id,
            "withdrawn_version_id": version_id,
            "withdrawal_reason": reason,
            "release_id": withdrawal_id,
            "unfinished_release": withdrawal_id,
            "updated_by": actor_id,
            "updated_at": updated_at,
        },
        removed=("published_version_id", "manifest_id"),
    )


def finish_release(public_id: str, release_id: str) -> None:
    """Mark a release or withdrawal finished, unless a later one has taken its place."""
    try:
        _transact(
            [
                {
                    "Update": {
                        "Key": {"PK": f"CURRICULUM_POINTER#{public_id}", "SK": "META"},
                        "UpdateExpression": "REMOVE #unfinished_release",
                        "ConditionExpression": "#unfinished_release = :release_id",
                        "ExpressionAttributeNames": {"#unfinished_release": "unfinished_release"},
                        "ExpressionAttributeValues": {":release_id": release_id},
                    }
                }
            ]
        )
    except db_table.WriteRefused:
        pass


def put_migration_evidence(item: CurriculumItem) -> None:
    table = db_table.table()
    _put_item(
        table,
        Item={
            "PK": f"CURRICULUM_MIGRATION#{item['migration_id']}",
            "SK": "EVIDENCE",
            "entity_type": MIGRATION_ENTITY,
            **item,
        },
    )


def get_migration_evidence(migration_id: str) -> CurriculumItem | None:
    table = db_table.table()
    resp = _get_item(
        table,
        Key={
            "PK": f"CURRICULUM_MIGRATION#{migration_id}",
            "SK": "EVIDENCE",
        },
        ConsistentRead=True,
    )
    item = resp.get("Item")
    return _mapping(item) if item is not None else None


# Authoring fields that never reach a runtime row. A student hint is a reviewed
# template bound to the content hash; the practice reads refuse to render one next
# to free text, and the seed refuses to write it.
_AUTHORING_ONLY_EXERCISE_FIELDS = frozenset({"hint", "hints"})
# What an exercise takes from its lesson: the practice reads select and project
# challenges by these, and `build_exercise_preview` requires subject and topic.
_LESSON_CONTEXT_FIELDS = ("subject_id", "topic_id", "unit_id", "grade_level")


def _version_exercises(version: CurriculumItem) -> list[CurriculumItem]:
    raw_exercises = version.get("exercises")
    if raw_exercises is None:
        return []
    if not isinstance(raw_exercises, list):
        raise RuntimeError("curriculum dependency unavailable")
    return [_mapping(exercise) for exercise in raw_exercises]


def _exercise_id(exercise: CurriculumItem) -> str:
    return str(exercise.get("exercise_id") or exercise.get("challenge_id"))


def _challenge_sort_key(public_id: object, exercise_id: str) -> str:
    return f"CHALLENGE#{public_id}#{exercise_id}"


def published_challenge_rows(
    version: CurriculumItem, manifest: CurriculumItem
) -> list[CurriculumItem]:
    """The runtime challenge rows a published version stands for, versioned as stored.

    The hash covers the row exactly as the table will hold it - no top-level None,
    no float - because the practice reads recompute it from what they read back."""
    public_id = version["public_id"]
    raw_lesson = version.get("lesson")
    lesson = {} if raw_lesson is None else _mapping(raw_lesson)
    rows: list[CurriculumItem] = []
    seen: set[str] = set()
    for index, exercise in enumerate(_version_exercises(version), start=1):
        exercise_id = _exercise_id(exercise)
        if exercise_id in seen:
            raise RuntimeError("duplicate exercise id in a published version")
        seen.add(exercise_id)
        item = {
            key: value
            for key, value in exercise.items()
            if key not in _AUTHORING_ONLY_EXERCISE_FIELDS
        }
        for field in _LESSON_CONTEXT_FIELDS:
            if lesson.get(field):
                item[field] = lesson[field]
        item["challenge_id"] = exercise_id
        item["exercise_id"] = exercise_id
        item["lesson_id"] = public_id
        item["status"] = "active"
        item["rollout_state"] = "active"
        item["version_id"] = version["version_id"]
        item["manifest_id"] = manifest["manifest_id"]
        item["order"] = _integer(item.get("order") or index)
        item["PK"] = PRACTICE_PK
        item["SK"] = _challenge_sort_key(public_id, exercise_id)
        stored = practice_repo.version_challenge(omit_none_attributes(_mapping(_storable(item))))
        # Outside the hash: where the row sits in GSI-TopicShelf (#513).
        rows.append({**stored, **practice_repo.topic_shelf_fields(stored)})
    return rows


def assert_exercise_ids_available(version: CurriculumItem) -> None:
    """Refuse a version whose exercise id already resolves to another lesson's row.

    Challenge ids are global: the lookup pointer is keyed by the id alone. Taking one
    over would repoint a seeded or published exercise at this lesson's row. Called
    before the published pointer moves, so a refusal leaves nothing half-published."""
    table = db_table.table()
    public_id = version["public_id"]
    for exercise in _version_exercises(version):
        exercise_id = _exercise_id(exercise)
        resp = _get_item(
            table,
            Key={"PK": practice_repo.CHALLENGE_POINTER_PK, "SK": f"CHALLENGE#{exercise_id}"},
            ConsistentRead=True,
        )
        pointer = resp.get("Item")
        if pointer is None:
            continue
        if _mapping(pointer).get("target_sk") != _challenge_sort_key(public_id, exercise_id):
            raise ExerciseIdConflictError(exercise_id)


def _lesson_challenge_rows(table: object, public_id: object) -> list[CurriculumItem]:
    """Every challenge row under one lesson, read raw: rows an earlier projection
    wrote unversioned must still be found to be retired."""
    return _practice_rows(
        table,
        KeyConditionExpression=Key("PK").eq(PRACTICE_PK)
        & Key("SK").begins_with(_challenge_sort_key(public_id, "")),
        # Another release may have written these a moment ago; one missed here is
        # never retired.
        ConsistentRead=True,
    )


def put_published_projection(version: CurriculumItem, manifest: CurriculumItem) -> None:
    """Make the practice partition hold exactly this version of the lesson.

    Each exercise becomes a versioned challenge row with its lookup pointer, the way
    the seed writes them, and the exercises an earlier projection wrote that this
    version no longer has are retired with their pointers. Every write holds only
    while `manifest` is the lesson's latest release, else `ReleaseOvertakenError`."""
    table = db_table.table()
    public_id = version["public_id"]
    release_id = str(manifest["manifest_id"])
    assert_exercise_ids_available(version)
    rows = published_challenge_rows(version, manifest)
    previous = _lesson_challenge_rows(table, public_id)

    for row in rows:
        _put_challenge(public_id, release_id, row)

    raw_lesson = version.get("lesson")
    lesson = {} if raw_lesson is None else _mapping(raw_lesson)
    lesson["lesson_id"] = public_id
    lesson["status"] = "active"
    lesson["rollout_state"] = "active"
    lesson["version_id"] = version["version_id"]
    lesson["manifest_id"] = manifest["manifest_id"]
    lesson["challenge_count"] = len(rows)
    lesson["exercise_index"] = practice_repo.exercise_index(rows)
    if "titles" not in lesson:
        kept = _kept_titles(table, public_id, lesson.get("title"))
        if kept is not None:
            lesson["titles"] = kept
    lesson_row = {"PK": PRACTICE_PK, "SK": f"LESSON#{public_id}", **lesson}
    lesson_row.update(practice_repo.topic_shelf_fields(lesson_row))
    _write_for_release(public_id, release_id, [{"Put": {"Item": lesson_row}}])

    kept = {row["SK"] for row in rows}
    _retire_challenge_rows(
        public_id, release_id, [row for row in previous if row.get("SK") not in kept]
    )


def _own_lookup(target_sk: object) -> dict[str, object]:
    """The condition that an exercise's lookup is free or already leads to this row."""
    return {
        "ConditionExpression": "attribute_not_exists(target_sk) OR target_sk = :target_sk",
        "ExpressionAttributeValues": {":target_sk": target_sk},
    }


def _put_challenge(public_id: object, release_id: str, row: CurriculumItem) -> None:
    """An exercise's row and its lookup together: neither is ever there alone."""
    lookup = practice_repo.challenge_pointer(row)
    try:
        _write_for_release(
            public_id,
            release_id,
            [
                {"Put": {"Item": row}},
                {"Put": {"Item": lookup, **_own_lookup(row["SK"])}},
            ],
        )
    except db_table.WriteRefused as exc:
        # Another lesson took the id since `assert_exercise_ids_available`.
        raise ExerciseIdConflictError(row["challenge_id"]) from exc


def remove_published_projection(public_id: str, release_id: str) -> int:
    """Take a lesson out of the practice partition: students no longer see it.

    The lesson row and every challenge row with its lookup pointer go, which frees
    the exercise ids. Answers, review cards and progress are kept. Returns how many
    challenge rows were removed. Every write holds only while `release_id` is the
    lesson's latest release, else `ReleaseOvertakenError`."""
    previous = _lesson_challenge_rows(db_table.table(), public_id)
    _retire_challenge_rows(public_id, release_id, previous)
    lesson_key = {"PK": PRACTICE_PK, "SK": f"LESSON#{public_id}"}
    _write_for_release(public_id, release_id, [{"Delete": {"Key": lesson_key}}])
    return len(previous)


def _retire_challenge_rows(
    public_id: object, release_id: str, rows: Iterable[CurriculumItem]
) -> None:
    """Delete these challenge rows together with the lookups that lead to them."""
    for row in rows:
        sort_key = row["SK"]
        delete_row: dict[str, object] = {"Delete": {"Key": {"PK": PRACTICE_PK, "SK": sort_key}}}
        challenge_id = row.get("challenge_id")
        if isinstance(challenge_id, str):
            lookup_key = {
                "PK": practice_repo.CHALLENGE_POINTER_PK,
                "SK": f"CHALLENGE#{challenge_id}",
            }
            delete_lookup: dict[str, object] = {
                "Delete": {"Key": lookup_key, **_own_lookup(sort_key)}
            }
            try:
                _write_for_release(public_id, release_id, [delete_row, delete_lookup])
                continue
            except db_table.WriteRefused:
                pass  # The id leads to another lesson's exercise now: that one stays.
        _write_for_release(public_id, release_id, [delete_row])


def _kept_titles(table: object, public_id: str, title: object) -> object | None:
    """The names in every language the lesson's row carries, for a version without its own.

    A version written before lessons carried `titles` (#661) - a rollback to it,
    or a manifest of then applied again - would otherwise take the names the
    backfill gave the row away. They are kept only while the German name is
    the same: a lesson renamed in German has to be named again in the others.
    """
    stored = _get_item(table, Key={"PK": PRACTICE_PK, "SK": f"LESSON#{public_id}"}).get("Item")
    if not isinstance(stored, Mapping):
        return None
    titles = stored.get("titles")
    if isinstance(titles, Mapping) and title and titles.get("de") == title:
        return titles
    return None


def get_practice_unit(unit_id: str) -> CurriculumItem | None:
    table = db_table.table()
    resp = _get_item(table, Key={"PK": "PRACTICE", "SK": f"UNIT#{unit_id}"})
    item = resp.get("Item")
    return _mapping(item) if item is not None else None


def list_practice_units() -> list[CurriculumItem]:
    """Every unit row, across every page: the knowledge base brings two hundred."""
    table = db_table.table()
    return _practice_rows(
        table,
        KeyConditionExpression=Key("PK").eq(PRACTICE_PK) & Key("SK").begins_with("UNIT#"),
    )


def append_audit_event(public_id: str, event: CurriculumItem) -> None:
    table = db_table.table()
    _put_item(
        table,
        Item={
            "PK": f"CURRICULUM_AUDIT#{public_id}",
            "SK": f"EVENT#{event['event_id']}",
            "entity_type": AUDIT_ENTITY,
            **event,
        },
    )


def append_audit_event_once(public_id: str, event: CurriculumItem) -> bool:
    """Record an event under an id its caller derives, and say whether it was new."""
    try:
        db_table.put(
            table=db_table.table(),
            Item=omit_none_attributes(
                {
                    "PK": f"CURRICULUM_AUDIT#{public_id}",
                    "SK": f"EVENT#{event['event_id']}",
                    "entity_type": AUDIT_ENTITY,
                    **event,
                }
            ),
            ConditionExpression="attribute_not_exists(PK)",
        )
    except db_table.WriteRefused:
        return False
    return True


def list_audit_events(public_id: str, limit: int = 50) -> list[CurriculumItem]:
    table = db_table.table()
    resp = _query(
        table,
        KeyConditionExpression=(
            Key("PK").eq(f"CURRICULUM_AUDIT#{public_id}") & Key("SK").begins_with("EVENT#")
        ),
        Limit=limit,
        ScanIndexForward=False,
    )
    return _items(resp.get("Items", []))


class WorklistRows(NamedTuple):
    """Every lesson version, newest first, and each lesson's live version.

    `published_version_ids` maps a lesson's public id to the version its pointer
    names, for every lesson that has one. It comes from the pointer rows, not from
    the versions, so it stays right after a rollback and for a lesson whose live
    version is too old to make the worklist's cut (#111)."""

    versions: list[CurriculumItem]
    published_version_ids: dict[str, str]


def _listed(table: object, listing: str) -> Iterator[CurriculumItem]:
    """One list of GSI-Listing, newest first, a page at a time."""
    if not isinstance(table, _QueryTable):
        raise RuntimeError("curriculum dependency unavailable")
    for page in islice(
        db_table.pages(
            "query",
            table=table,
            key=_LISTING_INDEX_KEY,
            IndexName=LISTING_INDEX,
            KeyConditionExpression=Key("listing").eq(listing),
            ScanIndexForward=False,
        ),
        db_table.SCAN_PAGE_BUDGET,
    ):
        yield from _items(page.items)
        if page.last_key is None:
            return
    raise db_table.TableUnavailable("page_budget_spent")


def list_worklist(
    *,
    want: int | None = None,
    keep: Callable[[CurriculumItem, dict[str, str]], bool] | None = None,
) -> WorklistRows:
    """The lesson versions newest first, and every lesson's live version.

    Two queries of GSI-Listing (card 133). Every pointer is read; versions are
    read newest first until `want` of them pass `keep`, which is given the
    version and the live versions, so a page of the worklist reads about as
    many versions as it shows. Eventually consistent, as the scan it replaces was.
    """
    table = db_table.table()
    published_version_ids: dict[str, str] = {}
    for item in _listed(table, POINTER_LISTING):
        if item.get("entity_type") != POINTER_ENTITY:
            continue
        public_id = item.get("public_id") or str(item.get("PK", "")).removeprefix("CURRICULUM_POINTER#")
        published = item.get("published_version_id")
        if isinstance(public_id, str) and public_id and isinstance(published, str):
            published_version_ids[public_id] = published
    versions: list[CurriculumItem] = []
    kept = 0
    for item in _listed(table, VERSION_LISTING):
        if item.get("entity_type") != VERSION_ENTITY:
            continue
        versions.append(item)
        if keep is None or keep(item, published_version_ids):
            kept += 1
            if want is not None and kept >= want:
                break
    # Sorted again: a version listed under the fallback time has no `updated_at`.
    newest = sorted(versions, key=lambda item: str(item.get("updated_at", "")), reverse=True)
    return WorklistRows(newest, published_version_ids)


def list_active_assignment_refs(public_id: str, limit: int = 100) -> list[CurriculumItem]:
    table = db_table.table()
    # This one answers "is anything still using this lesson?". A miss here
    # does not shorten a list; it turns a no into a yes.
    rows = db_table.rows(
        "scan",
        table=table,
        want=limit,
        FilterExpression=(
            Attr("entity_type").eq("learning_assignment")
            & Attr("lesson_id").eq(public_id)
            & Attr("status").is_in(["recommended", "assigned", "started"])
        ),
    )
    return _items(rows)


# ── Starmap layout (stoasystem/stoa-backend#60) ───────────────────────────


PRACTICE_PK = "PRACTICE"
PRACTICE_PAGE_BUDGET = 50


def _storable(value: object) -> object:
    """One value in the form the table accepts; it refuses a float."""
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, Mapping):
        return {str(key): _storable(member) for key, member in value.items()}
    if isinstance(value, (list, tuple)):
        return [_storable(member) for member in value]
    return value


def list_practice_rows() -> list[CurriculumItem]:
    """Every row in the practice content partition, across every page.

    The starmap layout reads subjects, topics, units, lessons and skills in one
    pass. A first-page-only read would drop whichever of them the table hands
    back last, and a layout computed from part of a subject is wrong everywhere,
    not just where the rows went missing.
    """
    table = db_table.table()
    return _practice_rows(table, KeyConditionExpression=Key("PK").eq(PRACTICE_PK))


def set_practice_attributes(sort_key: str, attributes: Mapping[str, object]) -> None:
    """Write layout attributes onto one practice row that already exists."""
    if not attributes:
        return
    table = db_table.table()
    names: dict[str, str] = {}
    values: CurriculumItem = {}
    assignments: list[str] = []
    for index, name in enumerate(sorted(attributes)):
        names[f"#a{index}"] = name
        values[f":a{index}"] = _storable(attributes[name])
        assignments.append(f"#a{index} = :a{index}")
    _update_item(
        table,
        Key={"PK": PRACTICE_PK, "SK": sort_key},
        UpdateExpression="SET " + ", ".join(assignments),
        ConditionExpression="attribute_exists(SK)",
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
    )

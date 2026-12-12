"""DynamoDB access patterns for internal curriculum authoring workflows."""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Iterator, Mapping
from decimal import Decimal
from itertools import islice
from typing import NamedTuple, Protocol, SupportsInt, runtime_checkable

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


def put_version(item: CurriculumItem) -> None:
    table = db_table.table()
    row: CurriculumItem = {
        "PK": f"CURRICULUM_VERSION#{item['public_id']}",
        "SK": f"VERSION#{item['version_id']}",
        "entity_type": VERSION_ENTITY,
        **item,
    }
    _put_item(table, Item={**row, **listing_fields(row)})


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
    was refused as stale."""
    table = db_table.table()
    fields = {
        "entity_type": POINTER_ENTITY,
        **{key: value for key, value in item.items() if value is not None},
    }
    fields.update(listing_fields(fields))
    names = {f"#f{index}": key for index, key in enumerate(sorted(fields))}
    values: CurriculumItem = {f":f{index}": fields[key] for index, key in enumerate(sorted(fields))}
    _update_item(
        table,
        Key={"PK": f"CURRICULUM_POINTER#{item['public_id']}", "SK": "META"},
        UpdateExpression="SET " + ", ".join(f"{name} = :{name[1:]}" for name in names),
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
    )


def set_published_pointer(
    *,
    public_id: str,
    version_id: str,
    manifest_id: str,
    expected_published_version_id: str | None,
    actor_id: str,
    updated_at: str,
) -> CurriculumItem:
    table = db_table.table()
    names = {
        "#published_version_id": "published_version_id",
        "#manifest_id": "manifest_id",
        "#updated_at": "updated_at",
        "#updated_by": "updated_by",
        "#entity_type": "entity_type",
        "#public_id": "public_id",
        "#listing": "listing",
        "#listed_at": "listed_at",
    }
    values: CurriculumItem = {
        ":version_id": version_id,
        ":manifest_id": manifest_id,
        ":updated_at": updated_at,
        ":updated_by": actor_id,
        ":entity_type": POINTER_ENTITY,
        ":public_id": public_id,
        ":listing": POINTER_LISTING,
        ":listed_at": updated_at or _LISTED_AT_UNKNOWN,
    }
    condition = "attribute_not_exists(#published_version_id)"
    if expected_published_version_id is not None:
        condition = "#published_version_id = :expected"
        values[":expected"] = expected_published_version_id
    if not isinstance(table, _UpdateTable):
        raise RuntimeError("curriculum dependency unavailable")
    try:
        attributes = db_table.update(
            table=table,
            Key={"PK": f"CURRICULUM_POINTER#{public_id}", "SK": "META"},
            UpdateExpression=(
                "SET #entity_type = :entity_type, #public_id = :public_id, "
                "#published_version_id = :version_id, #manifest_id = :manifest_id, "
                "#updated_at = :updated_at, #updated_by = :updated_by, "
                "#listing = :listing, #listed_at = :listed_at"
            ),
            ConditionExpression=condition,
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=values,
            ReturnValues="ALL_NEW",
        )
    except db_table.WriteRefused as exc:
        raise StalePointerError("Published pointer changed") from exc
    return _mapping(attributes)


def put_manifest(item: CurriculumItem) -> None:
    table = db_table.table()
    _put_item(
        table,
        Item={
            "PK": f"CURRICULUM_MANIFEST#{item['public_id']}",
            "SK": f"MANIFEST#{item['manifest_id']}",
            "entity_type": MANIFEST_ENTITY,
            **item,
        },
    )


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
    )


def put_published_projection(version: CurriculumItem, manifest: CurriculumItem) -> None:
    """Make the practice partition hold exactly this version of the lesson.

    Each exercise becomes a versioned challenge row with its lookup pointer, the way
    the seed writes them, and the exercises an earlier projection wrote that this
    version no longer has are retired with their pointers."""
    table = db_table.table()
    public_id = version["public_id"]
    assert_exercise_ids_available(version)
    rows = published_challenge_rows(version, manifest)
    previous = _lesson_challenge_rows(table, public_id)

    for row in rows:
        _put_item(table, Item=row)
        _put_item(table, Item=practice_repo.challenge_pointer(row))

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
    _put_item(table, Item={**lesson_row, **practice_repo.topic_shelf_fields(lesson_row)})

    _retire_challenge_rows(table, previous, keep={row["SK"] for row in rows})


def withdraw_published_projection(
    *, public_id: str, expected_published_version_id: str, actor_id: str, updated_at: str
) -> int:
    """Take a lesson out of the practice partition: students no longer see it.

    The pointer gives up its live version first, on the condition that it is still
    the one expected, so a publish racing this one is refused rather than undone.
    Then the lesson row and every challenge row with its lookup pointer go, which
    frees the exercise ids. Answers, review cards and progress are kept. Returns
    how many challenge rows were removed."""
    table = db_table.table()
    if not isinstance(table, _UpdateTable):
        raise RuntimeError("curriculum dependency unavailable")
    try:
        db_table.update(
            table=table,
            Key={"PK": f"CURRICULUM_POINTER#{public_id}", "SK": "META"},
            UpdateExpression=(
                "SET #withdrawn_version_id = :expected, #updated_at = :updated_at, "
                "#updated_by = :updated_by REMOVE #published_version_id, #manifest_id"
            ),
            ConditionExpression="#published_version_id = :expected",
            ExpressionAttributeNames={
                "#withdrawn_version_id": "withdrawn_version_id",
                "#published_version_id": "published_version_id",
                "#manifest_id": "manifest_id",
                "#updated_at": "updated_at",
                "#updated_by": "updated_by",
            },
            ExpressionAttributeValues={
                ":expected": expected_published_version_id,
                ":updated_at": updated_at,
                ":updated_by": actor_id,
            },
        )
    except db_table.WriteRefused as exc:
        raise StalePointerError("Published pointer changed") from exc
    previous = _lesson_challenge_rows(table, public_id)
    _retire_challenge_rows(table, previous, keep=set())
    _delete_item(table, Key={"PK": PRACTICE_PK, "SK": f"LESSON#{public_id}"})
    return len(previous)


def _retire_challenge_rows(
    table: object, rows: Iterable[CurriculumItem], *, keep: Collection[object]
) -> None:
    """Delete these challenge rows, except those whose sort key is kept, with the
    lookup pointers that still point at them."""
    for row in rows:
        sort_key = row.get("SK")
        if sort_key in keep:
            continue
        _delete_item(table, Key={"PK": PRACTICE_PK, "SK": sort_key})
        challenge_id = row.get("challenge_id")
        if not isinstance(challenge_id, str):
            continue
        if not isinstance(table, _DeleteTable):
            raise RuntimeError("curriculum dependency unavailable")
        try:
            db_table.delete(
                table=table,
                Key={"PK": practice_repo.CHALLENGE_POINTER_PK, "SK": f"CHALLENGE#{challenge_id}"},
                ConditionExpression=Attr("target_sk").eq(sort_key),
            )
        except db_table.WriteRefused:
            # No pointer was ever written for it, or the id now points elsewhere.
            pass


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

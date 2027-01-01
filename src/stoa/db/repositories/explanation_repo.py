"""The rows of explanations (#814): drafts, what is published, and what a student read.

Content rows name no account; they live in the explanation's own partition:

* `EXPLANATION#<unit>/VERSION#<version>` (`explanation_version`): one draft
  version, its document as JSON (`document_json`), never changed after it is
  written. Version ids sort by when they were made.
* `EXPLANATION#<unit>/PUBLISHED` (`explanation_published`): the copy students
  read - the version id and its document. At most one per unit.
* `EXPLANATION#<unit>/AUDIT#<at>#<id>` (`explanation_audit_event`): a publish
  or a withdrawal, with the versions and the reason.
* `EXPLANATION_TOC/UNIT#<unit>` (`explanation_toc_entry`): the small row the
  table of contents is read from, one per published explanation, written and
  removed in the same transaction as the published copy, so the two never
  disagree.
* `EXPLANATION_IMPORT#<import>/META` (`explanation_import`): what an import
  wrote, which a publish reads.

A student's reading is in the student's own partition,
`STUDENT#<student>/EXPLANATION_READ#<unit>` (`explanation_read`), written
behind the account fence and deleted with the account. It records only that and
when: never what was shown, and nothing else reads it as evidence of learning.
"""

from __future__ import annotations

import json
from typing import Any, Final

from boto3.dynamodb.conditions import Key

from stoa.db import owner_registry
from stoa.db import table as db_table
from stoa.db.repositories import account_deletion_repo


VERSION_ENTITY: Final = "explanation_version"
PUBLISHED_ENTITY: Final = "explanation_published"
AUDIT_ENTITY: Final = "explanation_audit_event"
TOC_ENTITY: Final = "explanation_toc_entry"
IMPORT_ENTITY: Final = "explanation_import"
READ_ENTITY: Final = "explanation_read"

TOC_PK: Final = "EXPLANATION_TOC"
READ_PREFIX: Final = "EXPLANATION_READ#"
VERSION_PREFIX: Final = "VERSION#"
AUDIT_PREFIX: Final = "AUDIT#"
PUBLISHED_SK: Final = "PUBLISHED"

#: The summary fields a published copy and its table-of-contents row share.
SUMMARY_FIELDS: Final = ("unit_id", "version_id", "subject_id", "zone_id", "form", "has_video")


class PublishConflict(RuntimeError):
    """What is published is no longer what the caller expected; nothing was written."""


class AccountNotWritable(RuntimeError):
    """The student's account is being deleted."""


def content_partition(unit_id: str) -> str:
    return f"EXPLANATION#{unit_id}"


def import_key(import_id: str) -> dict[str, str]:
    return {"PK": f"EXPLANATION_IMPORT#{import_id}", "SK": "META"}


def read_key(student_id: str, unit_id: str) -> dict[str, str]:
    if not student_id:
        raise ValueError("student_id is required")
    return {"PK": f"STUDENT#{student_id}", "SK": f"{READ_PREFIX}{unit_id}"}


# -- versions and imports ---------------------------------------------------------------


def version_item(
    *,
    unit_id: str,
    version_id: str,
    subject_id: str,
    zone_id: str,
    form: str,
    document: dict[str, Any],
    content_hash: str,
    import_id: str,
    created_at: str,
) -> dict[str, Any]:
    return {
        "PK": content_partition(unit_id),
        "SK": f"{VERSION_PREFIX}{version_id}",
        "entity_type": VERSION_ENTITY,
        "unit_id": unit_id,
        "version_id": version_id,
        "subject_id": subject_id,
        "zone_id": zone_id,
        "form": form,
        "document_json": _json(document),
        "content_hash": content_hash,
        "import_id": import_id,
        "created_at": created_at,
    }


def write_import(versions: list[dict[str, Any]], evidence: dict[str, Any]) -> None:
    """Write an import's new versions and its record, each version only once."""
    operations: list[dict[str, Any]] = [
        {"Put": {"Item": item, "ConditionExpression": "attribute_not_exists(PK)"}}
        for item in versions
    ]
    record = {**import_key(evidence["import_id"]), "entity_type": IMPORT_ENTITY, **evidence}
    operations.append({"Put": {"Item": record}})
    # Content names no account: `registered` only commits it, in transactions
    # of at most the table's limit, the record last.
    for start in range(0, len(operations), db_table.TRANSACTION_ITEM_LIMIT):
        db_table.registered(operations[start : start + db_table.TRANSACTION_ITEM_LIMIT])


def get_import(import_id: str) -> dict[str, Any] | None:
    item = db_table.get(Key=import_key(import_id), ConsistentRead=True)
    return item if item and item.get("entity_type") == IMPORT_ENTITY else None


def get_version(unit_id: str, version_id: str) -> dict[str, Any] | None:
    item = db_table.get(
        Key={"PK": content_partition(unit_id), "SK": f"{VERSION_PREFIX}{version_id}"},
        ConsistentRead=True,
    )
    return _with_document(item) if item and item.get("entity_type") == VERSION_ENTITY else None


def list_versions(unit_id: str) -> list[dict[str, Any]]:
    """Every version of the explanation, oldest first."""
    items = db_table.rows(
        "query",
        KeyConditionExpression=Key("PK").eq(content_partition(unit_id))
        & Key("SK").begins_with(VERSION_PREFIX),
        ConsistentRead=True,
    )
    return [_with_document(item) for item in items if item.get("entity_type") == VERSION_ENTITY]


def list_audit(unit_id: str, limit: int) -> list[dict[str, Any]]:
    """The newest `limit` publishes and withdrawals, newest first."""
    if limit <= 0:
        return []
    items = db_table.rows(
        "query",
        want=limit,
        KeyConditionExpression=Key("PK").eq(content_partition(unit_id))
        & Key("SK").begins_with(AUDIT_PREFIX),
        ScanIndexForward=False,
    )
    return [item for item in items if item.get("entity_type") == AUDIT_ENTITY]


# -- publishing -------------------------------------------------------------------------


def get_published(unit_id: str, *, consistent: bool = False) -> dict[str, Any] | None:
    item = db_table.get(
        Key={"PK": content_partition(unit_id), "SK": PUBLISHED_SK}, ConsistentRead=consistent
    )
    return _with_document(item) if item and item.get("entity_type") == PUBLISHED_ENTITY else None


def list_toc() -> list[dict[str, Any]]:
    """Every published explanation's table-of-contents row."""
    items = db_table.rows("query", KeyConditionExpression=Key("PK").eq(TOC_PK))
    return [item for item in items if item.get("entity_type") == TOC_ENTITY]


def publish(
    version: dict[str, Any],
    *,
    expected_version_id: str | None,
    has_video: bool,
    published_at: str,
    audit: dict[str, Any],
) -> None:
    """Make `version` the one students read, if `expected_version_id` still is.

    `None` expects nothing published. The published copy, the table-of-contents
    row and the audit event are one transaction; the version must still exist.
    """
    unit_id = version["unit_id"]
    summary = {
        "unit_id": unit_id,
        "version_id": version["version_id"],
        "subject_id": version["subject_id"],
        "zone_id": version["zone_id"],
        "form": version["form"],
        "has_video": has_video,
        "published_at": published_at,
    }
    published = {
        "PK": content_partition(unit_id),
        "SK": PUBLISHED_SK,
        "entity_type": PUBLISHED_ENTITY,
        **summary,
        "document_json": version["document_json"],
    }
    operations = [
        {
            "ConditionCheck": {
                "Key": {"PK": version["PK"], "SK": version["SK"]},
                "ConditionExpression": "attribute_exists(PK)",
            }
        },
        {"Put": {"Item": published, **_expecting(expected_version_id)}},
        {"Put": {"Item": {"PK": TOC_PK, "SK": f"UNIT#{unit_id}", "entity_type": TOC_ENTITY, **summary}}},
        {"Put": {"Item": _audit_item(unit_id, audit)}},
    ]
    _commit(operations)


def withdraw(unit_id: str, *, expected_version_id: str, audit: dict[str, Any]) -> None:
    """Take the published copy away, if `expected_version_id` is still the one."""
    operations = [
        {
            "Delete": {
                "Key": {"PK": content_partition(unit_id), "SK": PUBLISHED_SK},
                **_expecting(expected_version_id),
            }
        },
        {"Delete": {"Key": {"PK": TOC_PK, "SK": f"UNIT#{unit_id}"}}},
        {"Put": {"Item": _audit_item(unit_id, audit)}},
    ]
    _commit(operations)


def _expecting(version_id: str | None) -> dict[str, Any]:
    if version_id is None:
        return {"ConditionExpression": "attribute_not_exists(PK)"}
    return {
        "ConditionExpression": "version_id = :expected",
        "ExpressionAttributeValues": {":expected": version_id},
    }


def _audit_item(unit_id: str, audit: dict[str, Any]) -> dict[str, Any]:
    return {
        "PK": content_partition(unit_id),
        "SK": f"{AUDIT_PREFIX}{audit['at']}#{audit['event_id']}",
        "entity_type": AUDIT_ENTITY,
        "unit_id": unit_id,
        **{name: value for name, value in audit.items() if value is not None},
    }


def _commit(operations: list[dict[str, Any]]) -> None:
    try:
        db_table.registered(operations)
    except db_table.WriteRefused as exc:
        if any(reason.kind is db_table.ReasonKind.CONDITION_FAILED for reason in exc.reasons):
            raise PublishConflict("published version changed") from exc
        raise


# -- reading ----------------------------------------------------------------------------


def mark_read(student_id: str, unit_id: str, *, at: str) -> dict[str, Any]:
    """Record that the student read this explanation; the first time is kept."""
    key = read_key(student_id, unit_id)
    operation = {
        "Update": {
            "Key": key,
            "UpdateExpression": (
                "SET entity_type=:entity, student_id=:student, unit_id=:unit, "
                "last_read_at=:at, first_read_at=if_not_exists(first_read_at, :at)"
            ),
            "ExpressionAttributeValues": {
                ":entity": READ_ENTITY,
                ":student": student_id,
                ":unit": unit_id,
                ":at": at,
            },
        }
    }
    try:
        db_table.fenced(
            student_id,
            [operation],
            any_generation=True,
            rows=owner_registry.rows_after(key, [operation]),
        )
    except account_deletion_repo.AccountDeletionConflict as exc:
        raise AccountNotWritable("account is not writable") from exc
    stored = db_table.get(Key=key, ConsistentRead=True) or {}
    return {
        "unit_id": unit_id,
        "first_read_at": stored.get("first_read_at", at),
        "last_read_at": stored.get("last_read_at", at),
    }


def reads(student_id: str) -> dict[str, str]:
    """unit id -> when the student first read its explanation."""
    items = db_table.rows(
        "query",
        KeyConditionExpression=Key("PK").eq(f"STUDENT#{student_id}")
        & Key("SK").begins_with(READ_PREFIX),
    )
    return {
        str(item["unit_id"]): str(item.get("first_read_at") or "")
        for item in items
        if item.get("entity_type") == READ_ENTITY and item.get("unit_id")
    }


def get_read(student_id: str, unit_id: str) -> str | None:
    item = db_table.get(Key=read_key(student_id, unit_id))
    if not item or item.get("entity_type") != READ_ENTITY:
        return None
    return str(item.get("first_read_at") or "") or None


# -- helpers ----------------------------------------------------------------------------


def _json(document: dict[str, Any]) -> str:
    return json.dumps(document, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def _with_document(item: dict[str, Any]) -> dict[str, Any]:
    row = dict(item)
    try:
        row["document"] = json.loads(row.get("document_json") or "{}")
    except ValueError:
        row["document"] = {}
    return row

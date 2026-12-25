"""The learning session's rows on the table: its record and its messages.

The only module that reaches the table for `CONV#{id}`/`CONV` and
`CONV#{id}`/`MSG#…` rows (#226, step 1 of #205). The record's fenced writes
moved here from `attachment_repo` with their bodies unchanged; the reads moved
from the question package's transcript module, `routers/teachers.py`, `moderation_service`,
`teacher_assistance_service` and `upload_code_repo`, each of which queried the
partition itself. The records of one student, read on `GSI-StudentId`, are
listed here too (#431); the conversations router, the parent pages and the
weekly report each queried the index themselves.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Any, cast

from boto3.dynamodb.conditions import Attr, Key

from stoa.db import table as db_table
from stoa.security.attachment_errors import AttachmentDecisionError, AttachmentErrorCode

RECORD_SORT_KEY = "CONV"
MESSAGE_PREFIX = "MSG#"
# A read on GSI-StudentId continues from the index's key as well as the table's.
STUDENT_INDEX_KEY = ("PK", "SK", "student_id", "created_at")


class SessionWriteRefused(Exception):
    """A row of the session that will not be written.

    Either the caller named no student or no fence generation to write it
    under, or the table turned the record's fenced write down (the cause is
    chained). No route answers it with a code of its own.
    """


def conv_pk(conv_id: str) -> str:
    return f"CONV#{conv_id}"


def msg_sk(msg_id: str) -> str:
    return f"{MESSAGE_PREFIX}{msg_id}"


def record_key(conversation_id: str) -> dict[str, str]:
    return {"PK": conv_pk(conversation_id), "SK": RECORD_SORT_KEY}


def table() -> Any:
    """The table the session's rows live on, for a transaction that spans them."""
    return db_table.table()


# ── Reads ─────────────────────────────────────────────────────────────────────


def get_record(conversation_id: str) -> dict[str, object] | None:
    """The record, read strongly; `None` when there is none."""
    response = db_table.table().get_item(Key=record_key(conversation_id), ConsistentRead=True)
    if not isinstance(response, Mapping):
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    item = response.get("Item")
    if item is None:
        return None
    if not isinstance(item, dict):
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    return dict(item)


def get_message(conversation_id: str, message_id: str) -> object:
    """One message row as stored, read strongly; `None` when there is none."""
    return db_table.table().get_item(
        Key={"PK": conv_pk(conversation_id), "SK": msg_sk(message_id)},
        ConsistentRead=True,
    ).get("Item")


def message_page(conversation_id: str, cursor: object | None) -> object:
    """One page of the message rows, strongly read, ascending by sort key."""
    try:
        page = next(
            db_table.pages(
                "query",
                table=db_table.table(),
                start=cast(Mapping[str, object] | None, cursor),
                KeyConditionExpression=(
                    Key("PK").eq(conv_pk(conversation_id))
                    & Key("SK").begins_with("MSG#")
                ),
                ScanIndexForward=True,
                ConsistentRead=True,
            )
        )
    except (db_table.TableUnavailable, db_table.PageTokenInvalid) as exc:
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE) from exc
    response: dict[str, object] = {"Items": page.items}
    if page.last_key is not None:
        response["LastEvaluatedKey"] = page.last_key
    return response


def student_record_pages(student_id: str, *, page_size: int | None) -> Iterator[db_table.Page]:
    """The student's records on `GSI-StudentId`, newest first, page by page.

    The index carries every row holding the student id - messages, usage
    events, reports - so the filter keeps only the records. `page_size` is the
    query's `Limit`: rows looked at per page, not records found. `None` leaves
    it to the table (1 MB a page).
    """
    request: dict[str, object] = {
        "IndexName": "GSI-StudentId",
        "KeyConditionExpression": Key("student_id").eq(student_id),
        "FilterExpression": Attr("entity_type").eq("conversation"),
        "ScanIndexForward": False,
    }
    if page_size is not None:
        request["Limit"] = page_size
    return db_table.pages(
        "query", key=STUDENT_INDEX_KEY, table=db_table.table(), **request
    )


#: For a filter over index rows of every kind: leaves out the messages no
#: assistant wrote, and nothing else.
NO_MESSAGE_BUT_ANSWERS = Attr("entity_type").ne("conversation_message") | Attr("role").eq("assistant")


def is_record(row: Mapping[str, Any]) -> bool:
    """Whether an index row is a session's record: `student_record_pages`' filter."""
    return row.get("entity_type") == "conversation"


def is_record_or_answer(row: Mapping[str, Any]) -> bool:
    """Whether an index row is a record or an assistant message: `student_rows_between`'s filter."""
    return is_record(row) or (
        row.get("entity_type") == "conversation_message" and row.get("role") == "assistant"
    )


def student_rows_between(student_id: str, low: str, high: str) -> Iterator[dict[str, Any]]:
    """The student's records and assistant messages created between `low` and `high`.

    Read on `GSI-StudentId`, oldest first, every page: the bounds are compared
    as the stored strings, inclusive at both ends, so the caller widens them
    and judges each row's moment itself.
    """
    reads = db_table.pages(
        "query",
        key=STUDENT_INDEX_KEY,
        table=db_table.table(),
        IndexName="GSI-StudentId",
        KeyConditionExpression=(
            Key("student_id").eq(student_id) & Key("created_at").between(low, high)
        ),
        FilterExpression=Attr("entity_type").eq("conversation")
        | (Attr("entity_type").eq("conversation_message") & Attr("role").eq("assistant")),
        ScanIndexForward=True,
    )
    for page in reads:
        yield from page.items


# ── Fenced writes of the record (moved from attachment_repo) ──────────────────


def build_conversation_write_transaction(
    *,
    item: dict[str, object],
    owner_id: str,
    generation: int,
    mode: str = "put",
) -> list[dict[str, object]]:
    """Build one owner-stamped conversation write, to be sent behind the permanent fence.

    Returns the write alone; the transaction it goes in is sent through
    `db_table.fenced(owner_id, ..., generation=generation)`, which checks the fence.
    Message rows no longer go through it: `append` (in `_write`) makes them.
    """
    if not owner_id or type(generation) is not int or generation <= 0:
        raise SessionWriteRefused("no owner or fence generation")
    stamped = {
        **item,
        "owner_id": owner_id,
        "student_id": owner_id,
        "account_fence_generation": generation,
    }
    if not isinstance(stamped.get("PK"), str) or not isinstance(stamped.get("SK"), str):
        raise SessionWriteRefused("no key")
    if mode == "put":
        mutation = {
            "Put": {
                "Item": stamped,
                "ConditionExpression": "attribute_not_exists(PK) AND attribute_not_exists(SK)",
            }
        }
    elif mode == "replace":
        mutation = {
            "Put": {
                "Item": stamped,
                "ConditionExpression": (
                    "attribute_exists(PK) AND attribute_exists(SK) AND "
                    "(owner_id=:owner OR student_id=:owner)"
                ),
                "ExpressionAttributeValues": {":owner": owner_id},
            }
        }
    else:
        raise SessionWriteRefused("unknown mode")
    return [mutation]


def _conversation_write(
    *,
    item: dict[str, object],
    owner_id: str,
    generation: int,
    mode: str,
    table: object | None,
) -> dict[str, object]:
    operations = build_conversation_write_transaction(
        item=item, owner_id=owner_id, generation=generation, mode=mode
    )
    stamped = dict(cast(dict[str, dict[str, object]], operations[0]["Put"])["Item"])
    target = table or db_table.table()
    if not db_table.transactional(target) and hasattr(target, "put_item") and mode == "put":
        # Narrow compatibility for inherited in-memory fakes. Production tables
        # always execute the fenced transaction below.
        db_table.put(table=target, Item=stamped)
    else:
        try:
            db_table.fenced(owner_id, operations, generation=generation, table=target)
        except (db_table.WriteRefused, db_table.TableUnavailable) as exc:
            raise SessionWriteRefused("record write refused") from exc
    return stamped


def create_conversation_record(
    item: dict[str, object],
    *,
    owner_id: str,
    generation: int = 1,
    table: object | None = None,
) -> dict[str, object]:
    return _conversation_write(
        item=item, owner_id=owner_id, generation=generation, mode="put", table=table
    )


def owns_conversation(
    conversation_id: str, owner_id: str, *, table: object | None = None
) -> bool:
    """Whether this learning session exists, is the owner's own, and is not deleted.

    A record the table does not answer with is `UPLOAD_SERVICE_UNAVAILABLE`,
    as it is for `get_record`.
    """
    target = table or db_table.table()
    try:
        item = db_table.get(
            table=target,
            Key={"PK": f"CONV#{conversation_id}", "SK": "CONV"},
            ConsistentRead=True,
        )
    except db_table.TableUnavailable:
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE) from None
    return (
        item is not None
        and item.get("entity_type") == "conversation"
        and item.get("student_id") == owner_id
        and item.get("status") != "deleted"
    )


def retitle_conversation(
    conversation_id: str,
    *,
    title: str,
    expected_title: str,
    now_iso: str,
    table: object | None = None,
) -> bool:
    """Replace a conversation's placeholder title with the question it holds.

    Conditional on the placeholder still being present, so a title a student
    chose is never overwritten. Returns whether the title was adopted.
    """
    target = table or db_table.table()
    update_item = getattr(target, "update_item", None)
    if not callable(update_item):
        return False
    try:
        update_item(
            Key={"PK": f"CONV#{conversation_id}", "SK": "CONV"},
            UpdateExpression="SET title=:title, updated_at=:now",
            ConditionExpression="title=:expected",
            ExpressionAttributeValues={
                ":title": title,
                ":expected": expected_title,
                ":now": now_iso,
            },
        )
    except Exception:
        return False
    return True

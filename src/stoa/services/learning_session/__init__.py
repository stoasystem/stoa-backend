"""A learning session: a student's conversation, its record and its messages.

The partition `CONV#{id}` holds the record (`SK=CONV`) and the messages
(`SK` under `_store.MESSAGE_PREFIX`) every role writes. The package is being given its one owner in
three steps (#205). Step 1 (#226) moved the reads and the record here: the
conversation reads from the question package's transcript module (now gone), the
message queries of the teacher routes, moderation and the AI teacher tools, the
record read of the phone upload codes, and the record's fenced writes from
`attachment_repo`. `_store` is the only module that reaches the table for these
rows. Step 2 (#227) moved the message writers here: every message row is
made by `append`. The entry points:

- `open` starts a session for a student behind their account fence and returns
  its stored record.
- `read` is the record, or `None`; `owned_by` says whether it is the student's.
- `retitle` replaces a placeholder title.
- `list_for_student` is one student's records, newest first, within a page
  budget, saying whether any were left unread (#431).
- `between` is one student's records and assistant answers created in a
  stretch of time, every one of them (#693). `between_among` and
  `records_among` answer the same from index rows a caller has read already
  (`student_history`).
- `history` is every message, oldest first, as `Message` values, a question
  sent again read once; the student's `ChatMessage` and the teacher's
  `MessageOut` are built from them.
- `history_rows` and `anchored_history` are the question's: the checked rows
  it fingerprints, and the exact snapshot a committed command names;
  `committed_message` is the one checked row its replay reads back.
- `append` is the put that adds a message, by any role, to the caller's
  transaction.
- `asked_about` says whether the student asked Ask about one exercise in
  the session (#449).

A record or message the session cannot be read back from raises
`AttachmentDecisionError` (`UPLOAD_SERVICE_UNAVAILABLE`). A row the session
will not write, or whose fenced write the table refuses, raises
`SessionWriteRefused` (#658).
"""

import uuid
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta, timezone
from itertools import islice
from typing import Any, NamedTuple, Protocol, cast

from stoa.db.repositories import account_deletion_repo
from stoa.security.attachment_errors import AttachmentDecisionError, AttachmentErrorCode
from stoa.services.learning_session import _history, _store, _write
from stoa.services.learning_session._history import Message, message_from_row
from stoa.services.learning_session._write import Role, append
from stoa.services.learning_session._store import (
    NO_MESSAGE_BUT_ANSWERS,
    SessionWriteRefused,
    build_conversation_write_transaction,
    conv_pk,
)

__all__ = [
    "Answer",
    "DynamoConversationTable",
    "Message",
    "NO_MESSAGE_BUT_ANSWERS",
    "STUDENT_LIST_PAGE_BUDGET",
    "StudentPeriod",
    "StudentSessions",
    "Role",
    "SessionWriteRefused",
    "active_conversation_generation",
    "anchored_history",
    "append",
    "asked_about",
    "between",
    "between_among",
    "build_conversation_write_transaction",
    "committed_message",
    "conv_pk",
    "conversation_grade",
    "conversation_subject",
    "conversation_response_items",
    "history",
    "history_fingerprint",
    "history_rows",
    "list_for_student",
    "open",
    "owned_by",
    "read",
    "records_among",
    "required_conversation_text",
    "retitle",
    "stored_message",
    "without_resent_questions",
]


class DynamoConversationTable(Protocol):
    def query(self, **kwargs: object) -> dict[str, object]: ...

    def get_item(self, **kwargs: object) -> dict[str, object]: ...


# ── The record ───────────────────────────────────────────────────────────────


def active_conversation_generation(owner_id: str, table: Any) -> int:
    """Resolve one exact active generation before a private conversation effect."""
    try:
        fence = account_deletion_repo.require_active_account_fence(owner_id, table=table)
    except account_deletion_repo.AccountDeletionConflict:
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_NOT_FOUND) from None
    return int(fence["generation"])


def _record(
    conversation_id: str,
    student_id: str,
    *,
    subject: str | None,
    grade: str,
    title: str,
    now: str,
) -> dict[str, object]:
    """The record `open` stores, before the owner and fence are stamped on it.

    A session opened for no particular subject (#729) stores no `subject`.
    """
    record: dict[str, object] = {
        **_store.record_key(conversation_id),
        "conversation_id": conversation_id,
        "student_id": student_id,
        "entity_type": "conversation",
        "grade": grade,
        "title": title,
        "created_at": now,
        "updated_at": now,
    }
    if subject:
        record["subject"] = subject
    return record


def open(
    student_id: str, *, subject: str | None, grade: str, title: str, now: str
) -> dict[str, object]:
    """Start a session for the student, behind their account fence.

    `subject` is a canonical subject id, or None for a session asked from the
    star map's home, which answers a question of any subject (#729).

    Returns the record as stored: owner-stamped, with the fence generation it
    was written under in `account_fence_generation`. A student whose account
    is being deleted is refused (`UPLOAD_NOT_FOUND`).
    """
    conversation_id = str(uuid.uuid4())
    table = _store.table()
    record = _record(
        conversation_id, student_id, subject=subject, grade=grade, title=title, now=now
    )
    generation = active_conversation_generation(student_id, table)
    return _store.create_conversation_record(
        record,
        owner_id=student_id,
        generation=generation,
        table=table,
    )


def read(conversation_id: str) -> dict | None:
    """The session's record, read strongly; `None` when there is none."""
    return _store.get_record(conversation_id)


def owned_by(conversation_id: str, student_id: str) -> bool:
    """Whether this learning session exists, is the student's own, and is not deleted."""
    return _store.owns_conversation(conversation_id, student_id)


def retitle(conversation_id: str, *, title: str, expected_title: str, now_iso: str) -> bool:
    """Replace the title if it is still `expected_title`; whether it was."""
    return _store.retitle_conversation(
        conversation_id, title=title, expected_title=expected_title, now_iso=now_iso
    )


# Index pages one listing reads before it stops and says it was cut short.
STUDENT_LIST_PAGE_BUDGET = 25


class StudentSessions(NamedTuple):
    """Records in hand, newest first, plus whether older ones were left unread."""

    items: list[dict]
    truncated: bool


def list_for_student(
    student_id: str,
    *,
    limit: int,
    page_budget: int = STUDENT_LIST_PAGE_BUDGET,
    page_size: int | None = None,
) -> StudentSessions:
    """The student's session records, newest first, at most `limit` of them.

    `GSI-StudentId` holds every row carrying the student id, so a page can be
    spent entirely on rows the filter drops and still leave records behind the
    continuation key. The key is followed, but only for `page_budget` pages, so
    a heavy history cannot turn a list into an unbounded walk. `truncated` is
    true when the list stopped before the index ended: at `limit` with more
    behind it, or with the budget spent. Descending order means a truncated
    list is the most recent records.

    `page_size` is the query's `Limit` - rows looked at per page, before the
    filter. It changes how far a budget reaches, so a caller that has always
    passed one keeps passing it. A page the table hands back malformed raises
    `db_table.TableUnavailable`.
    """
    items: list[dict] = []
    reads = _store.student_record_pages(student_id, page_size=page_size)
    for page in islice(reads, page_budget):
        items.extend(page.items)
        if page.last_key is None:
            return StudentSessions(items[:limit], len(items) > limit)
        if len(items) >= limit:
            return StudentSessions(items[:limit], True)
    return StudentSessions(items[:limit], True)


class Answer(NamedTuple):
    """One assistant answer of a student's session, as `between` reads it."""

    conversation_id: str
    #: When the answer was written, as stored.
    created_at: str
    #: Whether it answered a new question: `structured.kind == "answer"`; a
    #: follow-up (`followUp`) and an answer stored without a structure did not.
    new_question: bool
    #: The session's subject, as stored on its record; empty without a record
    #: and for a session opened for no subject (#729).
    subject: str
    #: The unit ids of the stars the answer named as its knowledge points
    #: (`structured.knowledgePoints[].unitId`), in its order; a point it wrote
    #: freely names none. What a question of a session with no subject is
    #: counted under (#731).
    units: tuple[str, ...] = ()


class StudentPeriod(NamedTuple):
    """What one student's sessions hold for one stretch of time."""

    #: The session records created in the stretch, oldest first.
    records: list[dict]
    #: The assistant answers written in the stretch, oldest first.
    answers: list[Answer]


def between(student_id: str, start: datetime, end: datetime) -> StudentPeriod:
    """The student's sessions and assistant answers created in `[start, end)` (#693).

    One range read of `GSI-StudentId` on `created_at`, every page, no cap. A
    session started before `start` whose answers fall inside it is read by its
    record, strongly, for its subject. A row whose moment cannot be read falls
    in no stretch.
    """
    return _period(
        _store.student_rows_between(student_id, *_index_range(start, end)), student_id, start, end
    )


def between_among(
    rows: Iterable[Mapping[str, Any]], student_id: str, start: datetime, end: datetime
) -> StudentPeriod:
    """What `between` answers, from index rows already read, oldest first."""
    low, high = _index_range(start, end)
    return _period(
        (
            row
            for row in rows
            if _store.is_record_or_answer(row) and low <= str(row.get("created_at") or "") <= high
        ),
        student_id,
        start,
        end,
    )


def records_among(rows: Iterable[Mapping[str, Any]], limit: int) -> list[dict]:
    """The first `limit` session records among index rows already read."""
    return list(islice((dict(row) for row in rows if _store.is_record(row)), limit))


def _index_range(start: datetime, end: datetime) -> tuple[str, str]:
    """The `created_at` range of the index that holds `[start, end)`.

    The index compares stored strings; a day either side covers any offset a
    writer used, and `_period` judges each row's moment.
    """
    return (
        (start - timedelta(days=1)).astimezone(timezone.utc).isoformat(),
        (end + timedelta(days=1)).astimezone(timezone.utc).isoformat(),
    )


def _period(
    rows: Iterable[Mapping[str, Any]], student_id: str, start: datetime, end: datetime
) -> StudentPeriod:
    records: list[dict] = []
    messages: list[dict] = []
    for row in rows:
        if row.get("student_id") != student_id or not _within(row.get("created_at"), start, end):
            continue
        if row.get("entity_type") == "conversation":
            records.append(dict(row))
        else:
            messages.append(dict(row))
    subjects = {str(row.get("conversation_id") or ""): row.get("subject") for row in records}
    answers: list[Answer] = []
    for row in messages:
        conversation_id = str(row.get("conversation_id") or "")
        if conversation_id not in subjects:
            record = _store.get_record(conversation_id) if conversation_id else None
            subjects[conversation_id] = (record or {}).get("subject")
        structured = row.get("structured")
        answers.append(
            Answer(
                conversation_id=conversation_id,
                created_at=str(row["created_at"]),
                new_question=isinstance(structured, Mapping) and structured.get("kind") == "answer",
                subject=str(subjects[conversation_id] or ""),
                units=_named_units(structured),
            )
        )
    return StudentPeriod(records, answers)


def _named_units(structured: object) -> tuple[str, ...]:
    """The unit ids of the stars a stored answer named; a malformed point names none."""
    points = structured.get("knowledgePoints") if isinstance(structured, Mapping) else None
    return tuple(
        unit
        for point in (points if isinstance(points, list) else ())
        if isinstance(point, Mapping)
        and isinstance(unit := point.get("unitId"), str)
        and unit
    )


def _within(raw: object, start: datetime, end: datetime) -> bool:
    if not isinstance(raw, str) or not raw:
        return False
    try:
        moment = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return False
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return start <= moment < end


def conversation_response_items(
    response: Mapping[str, object],
) -> list[dict[str, object]]:
    raw_items = response.get("Items", [])
    if not isinstance(raw_items, list) or any(
        not isinstance(item, dict) for item in raw_items
    ):
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    return [dict(cast(Mapping[str, object], item)) for item in raw_items]


def required_conversation_text(record: Mapping[str, object], field: str) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value:
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    return value


def conversation_subject(record: Mapping[str, object]) -> str:
    """The subject the session was opened for, or "" for none (#729).

    A session asked from the star map's home is not tied to one subject: its
    record stores no `subject`, and its answers are given for any subject the
    platform teaches. A value of the wrong type is still refused, as
    `required_conversation_text` would.
    """
    value = record.get("subject")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    return value


def conversation_grade(record: Mapping[str, object]) -> str:
    """The year group the conversation was opened for, which may be none yet.

    A grade is asked for on the learning profile, not when an account is opened,
    so a student an administrator opened has none and the console sends an empty
    one. Creation accepted it, every later read refused it, and the conversation
    existed in a state it could never be read out of: the assistant's reply
    failed with `upload_service_unavailable` on a request with no upload in it.

    Blank is safe downstream - a grade of whitespace produces a reply - so what
    was wrong was refusing here what the door accepted. A value of the wrong
    type is still refused.
    """
    value = record.get("grade")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    return value


# ── The messages ─────────────────────────────────────────────────────────────


def asked_about(conversation_id: str, *, student_id: str, challenge_id: str) -> bool:
    """Whether the student asked Ask about this exercise in this session (#449).

    A question asked beside an exercise keeps its id (`practice_challenge_id`
    on the student's message). Only this session counts: a question about the
    same exercise in another session does not, and neither does a session
    that is not the student's own. Every message is read, strongly, every page.
    """
    if not challenge_id or not owned_by(conversation_id, student_id):
        return False
    return any(
        row.get("role") == "student"
        and row.get("student_id") == student_id
        and row.get("practice_challenge_id") == challenge_id
        for row in history_rows(conversation_id)
    )


def history(conversation_id: str) -> list[Message]:
    """Every message of the session, oldest first, each row checked.

    Read strongly, every page, ordered by `created_at` then id. A question
    sent again is read once (`without_resent_questions`).
    """
    return without_resent_questions(
        [message_from_row(row) for row in history_rows(conversation_id)]
    )


def without_resent_questions(messages: list[Message]) -> list[Message]:
    """The messages, with a question the student sent again read once (#389).

    When an answer fails, the student's message is already stored, and
    sending it again ("Erneut senden") stores it a second time under a new
    key. A student message followed directly by another of the same text,
    quote and attachments is that first copy: nothing answered it, and the
    second one carries all it said, so the first is left out. The rows stay
    as written; every view of the session reads through here.
    """
    kept: list[Message] = []
    for index, message in enumerate(messages):
        following = messages[index + 1] if index + 1 < len(messages) else None
        if (
            following is not None
            and message.role == "student"
            and following.role == "student"
            and message.content == following.content
            and message.quote == following.quote
            and message.attachment_ids == following.attachment_ids
        ):
            continue
        kept.append(message)
    return kept


def history_rows(conversation_id: str) -> list[dict]:
    """The checked rows `history` is made of, as the question fingerprints them."""
    return _history._load_anchored_message_history(
        conversation_id=conversation_id,
        owner_id=None,
        expected_message_ids=None,
        expected_fingerprint=None,
    )


def anchored_history(
    conversation_id: str,
    *,
    owner_id: str,
    message_ids: list[str],
    fingerprint: str,
) -> list[dict]:
    """Exactly the rows `message_ids` names, in that order, proven by `fingerprint`.

    Every row must be `owner_id`'s; a row missing, repeated or changed since
    the fingerprint was taken is refused.
    """
    return _history._load_anchored_message_history(
        conversation_id=conversation_id,
        owner_id=owner_id,
        expected_message_ids=message_ids,
        expected_fingerprint=fingerprint,
    )


def history_fingerprint(rows: list[dict]) -> str:
    """The fingerprint `anchored_history` proves a snapshot of `rows` by."""
    return _history._history_snapshot_fingerprint(rows)


def stored_message(conversation_id: str, message_id: str) -> object:
    """One message row as stored, unchecked; `None` when there is none."""
    return _store.get_message(conversation_id, message_id)


def committed_message(
    conversation_id: str, message_id: str, *, student_id: str
) -> dict[str, object]:
    """One message row of the student's, read strongly and checked.

    Refused with `UPLOAD_SERVICE_UNAVAILABLE` when there is no such row or the
    row is not a message of this session that is the student's.
    """
    row = _store.get_message(conversation_id, message_id)
    if row is None:
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    checked = _write.validate_message_row(
        row, conversation_id=conversation_id, owner_id=student_id
    )
    if checked.get("message_id") != message_id:
        raise AttachmentDecisionError(AttachmentErrorCode.UPLOAD_SERVICE_UNAVAILABLE)
    return checked

"""The upload rows: `UPLOAD#{id}` / `META` and its parts, `PART#{n:06d}`.

The only module that builds an upload key or writes an upload row. Every
state change goes through `_transition` or `_fenced_transition`: a conditional
update on the owner, the state and the version, the fenced one also on the
operation fence a takeover replaces. Rows are read and written through the
table gateway (`stoa.db.table`, #210); a write whose condition does not hold
comes back as its `WriteRefused`. The store checks its own rows and reports
its own failures as `UploadStoreConflict` (#658).
"""

from __future__ import annotations

import base64
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from decimal import Decimal
import logging
import sys
from typing import Literal

from botocore.exceptions import ClientError

from stoa.db import table as db_table
from stoa.config import UPLOAD_ROW_RETENTION_SECONDS
from stoa.db.repositories import account_deletion_repo
from stoa.models.attachment import UploadStatus

logger = logging.getLogger(__name__)


def _in_flight_cause() -> tuple[str, str]:
    """The class of the exception being handled and the provider's own code, never more.

    A provider error carries account coordinates in its message, so only its
    `Error.Code` is taken; a refused request also says which rule it broke,
    with anything id-shaped taken out. Anything else is named by class alone.
    """
    cause = sys.exception()
    if cause is None:
        return "none", "raised"
    from_gateway = isinstance(cause, (db_table.WriteRefused, db_table.TableUnavailable))
    # The gateway's outcomes carry the provider's error as their cause.
    provider = cause.__cause__ if from_gateway else cause
    if isinstance(provider, ClientError):
        error = provider.response.get("Error")
        if isinstance(error, Mapping):
            code = str(error.get("Code") or "unknown")
            if code == "ValidationException":
                code = f"{code}: {db_table.safe_validation_message(provider)}"
            return type(cause).__name__, code
    return type(cause).__name__, cause.code if from_gateway else "-"


class UploadStoreConflict(Exception):
    """One of the upload's rows could not be read, written or trusted.

    `category` says which. `dependency_failure`: the table could not be asked,
    or answered with something that is no row. `chunk_conflict`: the part is
    already pinned to other bytes. Any other (`conditional_conflict`, and the
    `invalid_*` ones for a provider's coordinate or acknowledgement): a row or
    an answer is not what the step was built on. The upload's own boundary
    (`_lifecycle._store_call`) answers the first as
    `upload_service_unavailable` and the others as `upload_not_found`; signing
    a part answers a `chunk_conflict` as `upload_chunk_conflict` and anything
    else as unavailable.

    Most sites raise this `from None`: a provider's words are not an answer to
    give a student. The cause is still in flight while this is constructed, so
    it is written down once here, by class and code alone, with the line that
    decided.
    """

    def __init__(self, category: str = "conditional_conflict") -> None:
        super().__init__(category)
        self.category = category
        cause, detail = _in_flight_cause()
        raiser = sys._getframe(1)
        # A conflict is ordinary control flow; a dependency failure is the one
        # nobody can otherwise see.
        log = logger.warning if category == "dependency_failure" else logger.info
        log(
            "upload_store_conflict category=%s site=%s:%s cause=%s detail=%s",
            category,
            raiser.f_code.co_name,
            raiser.f_lineno,
            cause,
            detail,
        )


def _one_page(
    read: Literal["query"],
    *,
    start: Mapping[str, object] | None = None,
    table: object | None,
    **request: object,
) -> db_table.Page:
    """One page of a query, from `start`. An answer that is not a page is a dependency failure.

    The upload store only queries: nothing here scans the table (#654).
    """
    try:
        return next(db_table.pages(read, start=start or None, table=table, **request))
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None


def _transact(operations: list[dict[str, object]], *, table: object | None) -> None:
    """One transaction of the upload's own rows, outside any account fence.

    A refusal is this store's conflict, as a refused single write is; anything
    else a `dependency_failure` one.
    """
    try:
        db_table.transact(operations, table=table)
    except db_table.WriteRefused:
        raise UploadStoreConflict() from None
    except Exception:
        raise UploadStoreConflict("dependency_failure") from None


def _read(key: dict[str, str], *, table: object | None) -> dict[str, object] | None:
    """The row at `key`, read strongly; a table that does not answer is a dependency failure."""
    try:
        return db_table.get(table=table, Key=key, ConsistentRead=True)
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None


# ── What a stored row and a provider's answer must look like (#658) ──────────
#
# The upload's own checks, moved here from `attachment_repo`. An upload row
# that is not what the step was built on is a `conditional_conflict`; a
# provider coordinate or checksum that is not one is refused before any state
# can advance.


def _required_text(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise UploadStoreConflict("conditional_conflict")
    return value


def _required_integer(value: object, *, minimum: int = 0) -> int:
    # DynamoDB returns every stored number as Decimal.
    if isinstance(value, bool):
        raise UploadStoreConflict("conditional_conflict")
    if isinstance(value, int):
        result = value
    elif isinstance(value, Decimal) and value == value.to_integral_value():
        result = int(value)
    else:
        raise UploadStoreConflict("conditional_conflict")
    if result < minimum:
        raise UploadStoreConflict("conditional_conflict")
    return result


def _require_provider_coordinate(value: object) -> str:
    """Reject malformed provider success coordinates before state can advance."""
    if not isinstance(value, str) or not value.strip():
        raise UploadStoreConflict("invalid_provider_coordinate")
    return value


def _require_positive_integer(value: object) -> int:
    # Applied to stored part numbers and lengths as well as caller-supplied ones,
    # and DynamoDB returns every stored number as Decimal.
    if isinstance(value, bool):
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    if isinstance(value, int):
        result = value
    elif isinstance(value, Decimal) and value == value.to_integral_value():
        result = int(value)
    else:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    if result <= 0:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    return result


def _require_canonical_sha256(value: object) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    return value


def _require_provider_sha256(value: object, *, expected_hex: str) -> str:
    if not isinstance(value, str) or not value:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (TypeError, ValueError):
        raise UploadStoreConflict(
            "invalid_provider_acknowledgement"
        ) from None
    if len(decoded) != 32 or base64.b64encode(decoded).decode("ascii") != value:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    if decoded.hex() != _require_canonical_sha256(expected_hex):
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    return value


# ── The cleanup's index (#611) ───────────────────────────────────────────────
#
# The cleanup sweep reads its uploads from here instead of scanning the whole
# table. It shares the sparse index the generation sweep reads (#502), in a bucket of
# its own. An upload row carries `sweep_bucket` and `sweep_due_at` exactly
# while it is in a state the cleanup may come to act on:
#
# - refused or handed to cleanup (`invalid`, `expired`, `cleanup_pending`): due
#   at once, whatever the time;
# - any other unspent state (issuing to validated): due when its usable window
#   ends. A state change inside that window does not move it, and neither does
#   an operation lease, taken or renewed: a lease lasts two minutes and may
#   outlive the window, so the reader filters on it (`LEASE_LAPSED`) instead of every lease write keeping the key right.
#
# The write that creates the row sets both; a write that refuses it or hands it
# to cleanup makes it due at once; a write that spends it, protects it or
# finishes its cleanup removes them. Account deletion deletes the row.
CLEANUP_INDEX = "GSI-SweepPending"
CLEANUP_BUCKET = "upload_cleanup"
CLEANUP_INDEX_FIELDS = ("sweep_bucket", "sweep_due_at")
# The index's sort key for an upload the cleanup may take whatever the time.
CLEANUP_DUE_AT_ONCE = "1970-01-01T00:00:00Z"
CLEANUP_DUE_AT_ONCE_STATES = frozenset(
    {UploadStatus.INVALID, UploadStatus.EXPIRED, UploadStatus.CLEANUP_PENDING}
)
CLEANUP_DUE_PAST_USABLE_STATES = frozenset(
    {
        UploadStatus.PENDING_UPLOAD,
        UploadStatus.VALIDATING,
        UploadStatus.VALIDATED,
        UploadStatus.ISSUING,
        UploadStatus.ASSEMBLING,
        UploadStatus.PROMOTING,
    }
)
# A continuation key of the index: the base table's key and the index's own.
CLEANUP_INDEX_PAGE_KEY = ("PK", "SK", *CLEANUP_INDEX_FIELDS)


def cleanup_due_at(epoch: int) -> str:
    """The index's sort key for the epoch second `epoch`: UTC, so it sorts as text."""
    return datetime.fromtimestamp(epoch, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def cleanup_index_fields(item: Mapping[str, object]) -> dict[str, str]:
    """The index keys the upload row `item` should carry; none when it should carry none."""
    state = item.get("status")
    if state in CLEANUP_DUE_AT_ONCE_STATES:
        due_at = CLEANUP_DUE_AT_ONCE
    elif state in CLEANUP_DUE_PAST_USABLE_STATES:
        due_at = cleanup_due_at(usable_until(item))
    else:
        return {}
    return {"sweep_bucket": CLEANUP_BUCKET, "sweep_due_at": due_at}


def upload_key(upload_id: str) -> dict[str, str]:
    return {"PK": f"UPLOAD#{upload_id}", "SK": "META"}


def upload_part_key(upload_id: str, part_number: int) -> dict[str, str]:
    return {"PK": f"UPLOAD#{upload_id}", "SK": f"PART#{part_number:06d}"}


def create_upload_intent(item: dict[str, object], *, table: object | None = None) -> None:
    owner_id = str(item.get("owner_id") or "")
    generation = item.get("account_fence_generation")
    if type(generation) is not int or generation <= 0:
        raise UploadStoreConflict("conditional_conflict")
    upload_id = _required_text(item.get("upload_id"))
    try:
        db_table.fenced(
            owner_id,
            [
                {
                    "Put": {
                        "Item": {
                            **upload_key(upload_id),
                            **item,
                            **cleanup_index_fields(item),
                        },
                        "ConditionExpression": (
                            "attribute_not_exists(PK) AND attribute_not_exists(SK)"
                        ),
                    }
                },
            ],
            generation=generation,
            table=table,
        )
    except (
        account_deletion_repo.AccountDeletionConflict,
        db_table.WriteRefused,
        db_table.TableUnavailable,
    ) as exc:
        raise UploadStoreConflict("conditional_conflict") from exc


def prepare_staging_issuance(item: dict[str, object], *, table: object | None = None) -> None:
    """Persist the never-reused staging coordinate before provider mutation."""
    required = {
        "staging_object_key",
        "operation_kind",
        "operation_fence",
        "operation_lease_expires_at",
    }
    if item.get("status") != "issuing" or not required.issubset(item):
        raise UploadStoreConflict("invalid_operation_state")
    create_upload_intent(item, table=table)


def record_staging_multipart(
    upload_id: str,
    owner_id: str,
    version: int,
    *,
    operation_fence: str,
    multipart_upload_id: object,
    table: object | None = None,
) -> bool:
    multipart_upload_id = _require_provider_coordinate(multipart_upload_id)
    return _fenced_transition(
        upload_id, owner_id, "issuing", "pending_upload", version, operation_fence,
        attributes={"multipart_upload_id": multipart_upload_id},
        remove_operation=True, table=table,
    )


def mark_upload_issuance_failed(
    upload_id: str,
    owner_id: str,
    version: int,
    *,
    table: object | None = None,
) -> bool:
    """An issuance that failed hands its row to cleanup: a multipart may exist."""
    return _transition(
        upload_id,
        owner_id,
        "issuing",
        "cleanup_pending",
        version,
        None,
        attributes={"validation_failure": "service_unavailable"},
        table=table,
    )


def get_upload_part(
    upload_id: str, part_number: int, *, table: object | None = None
) -> dict[str, object] | None:
    return _read(upload_part_key(upload_id, part_number), table=table)


PRESIGNED_PART_OWNER = "presigned"


def pin_upload_part(
    upload_id: str,
    part_number: int,
    checksum_sha256: str,
    length: int,
    now_epoch: int,
    *,
    table: object | None = None,
) -> dict[str, object]:
    """Fix the bytes a part may hold before a URL is signed for it.

    The browser writes the part on S3 itself, so there is no lease to hold: the
    row only pins the length and SHA-256 the URL is signed for, and a request for
    the same part with other bytes is a `chunk_conflict`. Completion records what
    S3 acknowledged against this row.
    """
    part_number = _require_positive_integer(part_number)
    checksum_sha256 = _require_canonical_sha256(checksum_sha256)
    length = _require_positive_integer(length)
    if isinstance(now_epoch, bool) or not isinstance(now_epoch, int) or now_epoch < 0:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    intent = get_upload_intent(upload_id, table=table)
    if intent is None:
        raise UploadStoreConflict("conditional_conflict")
    intent_usable_until = usable_until(intent)
    if intent_usable_until <= now_epoch:
        raise UploadStoreConflict("conditional_conflict")
    item = {
        **upload_part_key(upload_id, part_number),
        "upload_id": upload_id,
        "part_number": part_number,
        "status": "uploading",
        "checksum_sha256": checksum_sha256,
        "content_length": length,
        "lease_owner": PRESIGNED_PART_OWNER,
        "expires_at": intent_usable_until + UPLOAD_ROW_RETENTION_SECONDS,
        "attempt": 1,
    }
    try:
        db_table.put(
            table=table,
            Item=item,
            ConditionExpression="attribute_not_exists(PK) AND attribute_not_exists(SK)",
        )
        return item
    except db_table.WriteRefused:
        pass
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None
    current = get_upload_part(upload_id, part_number, table=table)
    if not current:
        raise UploadStoreConflict("dependency_failure")
    if (
        current.get("checksum_sha256") != checksum_sha256
        or _required_integer(current.get("content_length", -1)) != length
    ):
        raise UploadStoreConflict("chunk_conflict")
    return current


def complete_upload_part(
    upload_id: str,
    part_number: int,
    lease_owner: str,
    *,
    provider_etag: str,
    provider_checksum: str,
    expected_checksum_sha256: str,
    content_length: int,
    table: object | None = None,
) -> bool:
    part_number = _require_positive_integer(part_number)
    _require_provider_coordinate(lease_owner)
    provider_etag = _require_provider_coordinate(provider_etag)
    expected_checksum_sha256 = _require_canonical_sha256(expected_checksum_sha256)
    provider_checksum = _require_provider_sha256(
        provider_checksum, expected_hex=expected_checksum_sha256
    )
    content_length = _require_positive_integer(content_length)
    try:
        db_table.update(
            table=table,
            Key=upload_part_key(upload_id, part_number),
            UpdateExpression=(
                "SET #status=:completed, provider_etag=:etag, "
                "provider_checksum=:provider_checksum REMOVE lease_expires_at"
            ),
            ConditionExpression=(
                "#status=:uploading AND lease_owner=:owner AND "
                "checksum_sha256=:checksum AND content_length=:length"
            ),
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={
                ":uploading": "uploading",
                ":completed": "completed",
                ":owner": lease_owner,
                ":etag": provider_etag,
                ":provider_checksum": provider_checksum,
                ":checksum": expected_checksum_sha256,
                ":length": content_length,
            },
        )
    except db_table.WriteRefused:
        return False
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None
    return True


def list_upload_parts(upload_id: str, *, table: object | None = None) -> list[dict[str, object]]:
    from boto3.dynamodb.conditions import Key

    # One page: an upload's parts are far fewer than a page holds.
    raw_items = _one_page(
        "query",
        table=table,
        KeyConditionExpression=Key("PK").eq(f"UPLOAD#{upload_id}") & Key("SK").begins_with("PART#"),
        ConsistentRead=True,
    ).items
    items = [dict(item) for item in raw_items]
    if any(not isinstance(name, str) for item in items for name in item):
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    validated: list[dict[str, object]] = []
    seen: set[int] = set()
    for item in items:
        part_number = _require_positive_integer(item.get("part_number"))
        if part_number in seen:
            raise UploadStoreConflict("invalid_provider_acknowledgement")
        seen.add(part_number)
        _require_canonical_sha256(item.get("checksum_sha256"))
        _require_positive_integer(item.get("content_length"))
        if item.get("status") == "completed":
            _require_provider_coordinate(item.get("provider_etag"))
            _require_provider_sha256(
                item.get("provider_checksum"),
                expected_hex=_require_canonical_sha256(item.get("checksum_sha256")),
            )
        validated.append(item)
    return sorted(
        validated,
        key=lambda item: _require_positive_integer(item.get("part_number")),
    )


def claim_staging_assembly(
    upload_id: str,
    owner_id: str,
    version: int,
    now_epoch: int,
    *,
    operation_fence: str,
    multipart_upload_id: str,
    ordered_part_count: int,
    part_ledger_digest: str,
    table: object | None = None,
) -> bool:
    operation_fence = _require_provider_coordinate(operation_fence)
    multipart_upload_id = _require_provider_coordinate(multipart_upload_id)
    ordered_part_count = _require_positive_integer(ordered_part_count)
    part_ledger_digest = _require_canonical_sha256(part_ledger_digest)
    return _transition(
        upload_id,
        owner_id,
        "pending_upload",
        "assembling",
        version,
        now_epoch,
        attributes={
            "operation_kind": "staging_assembly",
            "operation_fence": operation_fence,
            "operation_lease_expires_at": now_epoch + 120,
            "multipart_upload_id": multipart_upload_id,
            "assembly_part_count": ordered_part_count,
            "assembly_ledger_digest": part_ledger_digest,
            "operation_takeover_count": 0,
        },
        table=table,
    )


def recover_staging_completion(
    upload_id: str,
    owner_id: str,
    version: int,
    *,
    operation_fence: str,
    staging_version_id: object,
    staging_etag: object,
    table: object | None = None,
) -> bool:
    operation_fence = _require_provider_coordinate(operation_fence)
    staging_version_id = _require_provider_coordinate(staging_version_id)
    staging_etag = _require_provider_coordinate(staging_etag)
    return _fenced_transition(
        upload_id, owner_id, "assembling", "validating", version, operation_fence,
        attributes={
            "staging_version_id": staging_version_id,
            "staging_etag": staging_etag,
        },
        remove_operation=True, table=table,
    )


def claim_stale_upload_operation(
    upload_id: str,
    owner_id: str,
    version: int,
    operation_kind: str,
    previous_fence: str,
    new_fence: str,
    now_epoch: int,
    *,
    table: object | None = None,
) -> dict[str, object] | None:
    """Bounded lease takeover that fences every pre-restart worker."""
    try:
        taken = db_table.update(
            table=table,
            Key=upload_key(upload_id),
            UpdateExpression=(
                "SET operation_fence=:new_fence, operation_lease_expires_at=:lease, "
                "operation_takeover_count=if_not_exists(operation_takeover_count,:zero)+:one, "
                "#version=:next"
            ),
            ConditionExpression=(
                "#owner=:owner AND #version=:version AND operation_kind=:kind AND "
                "operation_fence=:previous_fence AND operation_lease_expires_at<=:now AND "
                "(attribute_not_exists(operation_takeover_count) OR operation_takeover_count<:max)"
            ),
            ExpressionAttributeNames={"#owner": "owner_id", "#version": "version"},
            ExpressionAttributeValues={
                ":owner": owner_id,
                ":version": version,
                ":next": version + 1,
                ":kind": operation_kind,
                ":previous_fence": previous_fence,
                ":new_fence": new_fence,
                ":now": now_epoch,
                ":lease": now_epoch + 120,
                ":zero": 0,
                ":one": 1,
                ":max": 2,
            },
            ReturnValues="ALL_NEW",
        )
    except db_table.WriteRefused:
        return None
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None
    return taken or None


def get_upload_intent(upload_id: str, *, table: object | None = None) -> dict[str, object] | None:
    return _read(upload_key(upload_id), table=table)


def query_upload_cleanup_candidates(
    now_epoch: int,
    *,
    limit: int,
    exclusive_start_key: dict[str, object] | None = None,
    table: object | None = None,
) -> tuple[list[dict[str, object]], dict[str, object] | None]:
    """One bounded page of the uploads due for cleanup at `now_epoch`, earliest due first (#611).

    A query of the cleanup's bucket of `GSI-SweepPending`, so what a run reads
    follows how many uploads are due, not how large the table is. The index
    says which rows are uploads and when their window ends; the filter, the
    condition `claim_upload_cleanup` claims by, still decides, so an entry a
    write left behind costs a read and nothing else. Eventually consistent;
    the claim that follows is conditional.
    """
    query: dict[str, object] = {
        "IndexName": CLEANUP_INDEX,
        "Limit": limit,
        "KeyConditionExpression": "sweep_bucket=:bucket AND sweep_due_at<=:due",
        "FilterExpression": (
            "#status IN (:invalid,:expired,:cleanup_pending) OR ("
            "#status IN (:pending,:validating,:validated,:issuing,:assembling,:promoting) "
            "AND " + PAST_USABLE + " AND " + LEASE_LAPSED + ")"
        ),
        "ExpressionAttributeNames": {"#status": "status"},
        "ExpressionAttributeValues": {
            ":bucket": CLEANUP_BUCKET,
            ":due": cleanup_due_at(now_epoch),
            ":invalid": "invalid",
            ":expired": "expired",
            ":cleanup_pending": "cleanup_pending",
            ":pending": "pending_upload",
            ":validating": "validating",
            ":validated": "validated",
            ":issuing": "issuing",
            ":assembling": "assembling",
            ":promoting": "promoting",
            ":now": now_epoch,
        },
    }
    try:
        page = next(
            db_table.pages(
                "query",
                start=exclusive_start_key or None,
                table=table,
                key=CLEANUP_INDEX_PAGE_KEY,
                **query,
            )
        )
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None
    return page.items, page.last_key


def claim_upload_cleanup(
    upload_id: str,
    version: int,
    now_epoch: int,
    reason: str,
    *,
    table: object | None = None,
) -> dict[str, object] | None:
    """Conditionally make one eligible intent non-consumable for cleanup.

    Eligible is refused or already claimed, or any other unspent state once its
    usable window is over and no operation lease is still live on it: a worker
    holding one may still have a provider write in flight, which no fence stops
    (#268).
    """
    return _apply_transition(
        _transition_request(
            upload_id,
            version=version,
            target=UploadStatus.CLEANUP_PENDING,
            condition=(
                "#status IN (:invalid,:expired,:cleanup_pending) OR ("
                "#status IN (:pending,:validating,:validated,:issuing,:assembling,:promoting) "
                "AND " + PAST_USABLE + " AND " + LEASE_LAPSED + ")"
            ),
            values={
                ":invalid": UploadStatus.INVALID.value,
                ":expired": UploadStatus.EXPIRED.value,
                ":cleanup_pending": UploadStatus.CLEANUP_PENDING.value,
                ":pending": UploadStatus.PENDING_UPLOAD.value,
                ":validating": UploadStatus.VALIDATING.value,
                ":validated": UploadStatus.VALIDATED.value,
                ":issuing": UploadStatus.ISSUING.value,
                ":assembling": UploadStatus.ASSEMBLING.value,
                ":promoting": UploadStatus.PROMOTING.value,
                ":now": now_epoch,
            },
            attributes={"cleanup_reason": reason},
        ),
        table=table,
        return_new=True,
    )


def block_upload_cleanup(
    upload_id: str, version: int, *, now_epoch: int, table: object | None = None
) -> bool:
    return _cleanup_update(
        upload_id,
        version,
        "SET #status=:blocked, #version=:next, expires_at=:retire "
        "REMOVE " + ", ".join(CLEANUP_INDEX_FIELDS),
        {
            ":blocked": "cleanup_blocked",
            ":next": version + 1,
            ":retire": _retire_at(now_epoch),
        },
        table=table,
    )


def complete_upload_cleanup(
    upload_id: str,
    version: int,
    cleaned_at: str,
    *,
    now_epoch: int,
    table: object | None = None,
) -> bool:
    return (
        _apply_transition(
            _transition_request(
                upload_id,
                version=version,
                sources=(UploadStatus.CLEANUP_PENDING,),
                target=UploadStatus.CLEANUP_COMPLETE,
                condition=(
                    "cleanup_multipart_aborted=:true AND cleanup_staging_deleted=:true AND "
                    "cleanup_immutable_deleted=:true AND cleanup_parts_absent=:true"
                ),
                values={":true": True},
                attributes={"cleaned_at": cleaned_at, "expires_at": _retire_at(now_epoch)},
                remove=(
                    "staging_object_key", "staging_version_id", "staging_etag",
                    "multipart_upload_id", "immutable_object_key", "immutable_version_id",
                    "immutable_etag", "operation_kind", "operation_fence",
                    "operation_lease_expires_at", "operation_takeover_count",
                    "cleanup_multipart_aborted",
                    "cleanup_staging_deleted", "cleanup_immutable_deleted",
                    "cleanup_multipart_cursor", "cleanup_staging_cursor",
                    "cleanup_immutable_cursor", "cleanup_multipart_mutation_attempts",
                    "cleanup_staging_mutation_attempts", "cleanup_immutable_mutation_attempts",
                    "cleanup_multipart_reconciliation_pages",
                    "cleanup_staging_reconciliation_pages",
                    "cleanup_immutable_reconciliation_pages", "cleanup_part_cursor",
                    "cleanup_parts_absent",
                    # The staging copy it owed went with the rest (#653).
                    "staging_cleanup_status",
                ),
            ),
            table=table,
        )
        is not None
    )


def mark_cleanup_multipart_aborted(
    upload_id: str, version: int, *, table: object | None = None
) -> bool:
    return _cleanup_progress(upload_id, version, "cleanup_multipart_aborted", table=table)


def mark_cleanup_staging_deleted(
    upload_id: str, version: int, *, table: object | None = None
) -> bool:
    return _cleanup_progress(upload_id, version, "cleanup_staging_deleted", table=table)


def mark_cleanup_immutable_deleted(
    upload_id: str, version: int, *, table: object | None = None
) -> bool:
    return _cleanup_progress(upload_id, version, "cleanup_immutable_deleted", table=table)


def defer_cleanup_reconciliation(
    upload_id: str,
    version: int,
    kind: str,
    cursor: dict[str, str],
    *,
    mutation_attempted: bool,
    pages: int,
    table: object | None = None,
) -> bool:
    """Persist one bounded provider listing continuation under its cleanup generation."""
    if kind not in {"multipart", "staging", "immutable"}:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    if (
        not isinstance(cursor, dict)
        or not cursor
        or any(not isinstance(value, str) or not value.strip() for value in cursor.values())
    ):
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    pages = _require_positive_integer(pages)
    mutation_increment = 1 if mutation_attempted is True else 0
    return _cleanup_update(
        upload_id,
        version,
        (
            f"SET cleanup_{kind}_cursor=:cursor, #version=:next, "
            f"cleanup_{kind}_mutation_attempts="
            f"if_not_exists(cleanup_{kind}_mutation_attempts,:zero)+:mutation, "
            f"cleanup_{kind}_reconciliation_pages="
            f"if_not_exists(cleanup_{kind}_reconciliation_pages,:zero)+:pages"
        ),
        {
            ":cursor": cursor,
            ":next": version + 1,
            ":zero": 0,
            ":mutation": mutation_increment,
            ":pages": pages,
        },
        table=table,
    )


def scrub_upload_parts(
    upload_id: str,
    version: int,
    *,
    limit: int,
    exclusive_start_key: dict[str, object] | None = None,
    table: object | None = None,
) -> tuple[int, dict[str, object] | None] | None:
    """Delete one bounded PART page only while the cleanup generation is current."""
    from boto3.dynamodb.conditions import Key

    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 24:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    page = _one_page(
        "query",
        start=exclusive_start_key,
        table=table,
        KeyConditionExpression=Key("PK").eq(f"UPLOAD#{upload_id}")
        & Key("SK").begins_with("PART#"),
        ConsistentRead=True,
        Limit=limit,
    )
    items = page.items
    if not items:
        return 0, None
    operations: list[dict[str, object]] = [
        {
            "ConditionCheck": {
                "Key": upload_key(upload_id),
                "ConditionExpression": "#status=:pending AND #version=:version",
                "ExpressionAttributeNames": {"#status": "status", "#version": "version"},
                "ExpressionAttributeValues": {
                    ":pending": "cleanup_pending",
                    ":version": version,
                },
            }
        }
    ]
    for item in items:
        key = {"PK": item.get("PK"), "SK": item.get("SK")}
        if (
            key["PK"] != f"UPLOAD#{upload_id}"
            or not isinstance(key["SK"], str)
            or not key["SK"].startswith("PART#")
        ):
            raise UploadStoreConflict("dependency_failure")
        operations.append({"Delete": {"Key": key}})
    _transact(operations, table=table)
    return len(items), page.last_key


def advance_cleanup_part_scrub(
    upload_id: str,
    version: int,
    cursor: dict[str, object] | None,
    *,
    table: object | None = None,
) -> bool:
    if cursor is None:
        expression = "SET #version=:next REMOVE cleanup_part_cursor"
        values: dict[str, object] = {":next": version + 1}
    elif isinstance(cursor, dict) and cursor:
        expression = "SET cleanup_part_cursor=:cursor, #version=:next"
        values = {":cursor": cursor, ":next": version + 1}
    else:
        raise UploadStoreConflict("invalid_provider_acknowledgement")
    return _cleanup_update(upload_id, version, expression, values, table=table)


def mark_cleanup_parts_absent(
    upload_id: str, version: int, *, table: object | None = None
) -> bool:
    return _cleanup_update(
        upload_id,
        version,
        "SET cleanup_parts_absent=:true, #version=:next REMOVE cleanup_part_cursor",
        {":true": True, ":next": version + 1},
        table=table,
    )


def record_cleanup_staging_version(
    upload_id: str, version: int, version_id: str, etag: str, *, table: object | None = None
) -> bool:
    version_id = _require_provider_coordinate(version_id)
    etag = _require_provider_coordinate(etag)
    return _cleanup_update(
        upload_id,
        version,
        "SET staging_version_id=:target, staging_etag=:etag, #version=:next",
        {":target": version_id, ":etag": etag, ":next": version + 1},
        table=table,
    )


def record_cleanup_immutable_version(
    upload_id: str, version: int, version_id: str, etag: str, *, table: object | None = None
) -> bool:
    version_id = _require_provider_coordinate(version_id)
    etag = _require_provider_coordinate(etag)
    return _cleanup_update(
        upload_id,
        version,
        "SET immutable_version_id=:target, immutable_etag=:etag, #version=:next",
        {":target": version_id, ":etag": etag, ":next": version + 1},
        table=table,
    )


def _cleanup_progress(
    upload_id: str, version: int, field: str, *, table: object | None
) -> bool:
    kind = {
        "cleanup_multipart_aborted": "multipart",
        "cleanup_staging_deleted": "staging",
        "cleanup_immutable_deleted": "immutable",
    }[field]
    return _cleanup_update(
        upload_id,
        version,
        (
            f"SET {field}=:true, #version=:next "
            f"REMOVE cleanup_{kind}_cursor"
        ),
        {":true": True, ":next": version + 1},
        table=table,
    )


def _cleanup_update(
    upload_id: str,
    version: int,
    update_expression: str,
    values: dict[str, object],
    *,
    table: object | None,
) -> bool:
    try:
        db_table.update(
            table=table,
            Key=upload_key(upload_id),
            UpdateExpression=update_expression,
            ConditionExpression="#status=:pending AND #version=:version",
            ExpressionAttributeNames={"#status": "status", "#version": "version"},
            ExpressionAttributeValues={
                **values,
                ":pending": "cleanup_pending",
                ":version": version,
            },
        )
    except db_table.WriteRefused:
        return False
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None
    return True


def claim_account_upload_cleanup(
    upload: dict[str, object],
    *,
    owner_id: str,
    account_fence_generation: int,
    table: object | None = None,
) -> dict[str, object] | None:
    """Make any account-owned upload non-consumable under the account fence.

    The upload goes on naming the attachment it became (`durable_attachment_id`):
    while that attachment is there the cleanup leaves the upload to it, and once
    it is gone the cleanup takes the upload (#636).
    """
    upload_id = _required_text(upload.get("upload_id"))
    upload_version = _required_integer(upload.get("version"), minimum=1)
    operations: list[dict[str, object]] = [
        {
            "ConditionCheck": {
                "Key": account_deletion_repo.account_fence_key(owner_id),
                "ConditionExpression": "#status=:pending AND generation=:generation",
                "ExpressionAttributeNames": {"#status": "status"},
                "ExpressionAttributeValues": {
                    ":pending": "deletion_pending",
                    ":generation": account_fence_generation,
                },
            }
        },
        {
            "Update": _transition_request(
                upload_id,
                version=upload_version,
                owner_id=owner_id,
                target=UploadStatus.CLEANUP_PENDING,
                condition="#status<>:complete",
                values={":complete": UploadStatus.CLEANUP_COMPLETE.value},
                attributes={"cleanup_reason": "account_closure"},
            )
        },
    ]
    try:
        _transact(operations, table=table)
    except UploadStoreConflict:
        return None
    current = get_upload_intent(upload_id, table=table)
    if (
        not current
        or current.get("owner_id") != owner_id
        or current.get("status") != "cleanup_pending"
    ):
        return None
    return current


def delete_account_upload_tombstone(
    upload_id: str,
    *,
    owner_id: str,
    account_fence_generation: int,
    table: object | None = None,
) -> bool:
    operations: list[dict[str, object]] = [
        {
            "ConditionCheck": {
                "Key": account_deletion_repo.account_fence_key(owner_id),
                "ConditionExpression": "#status=:pending AND generation=:generation",
                "ExpressionAttributeNames": {"#status": "status"},
                "ExpressionAttributeValues": {
                    ":pending": "deletion_pending",
                    ":generation": account_fence_generation,
                },
            }
        },
        {
            "Delete": {
                "Key": upload_key(upload_id),
                "ConditionExpression": "owner_id=:owner AND #status=:complete",
                "ExpressionAttributeNames": {"#status": "status"},
                "ExpressionAttributeValues": {
                    ":owner": owner_id,
                    ":complete": "cleanup_complete",
                },
            }
        },
    ]
    try:
        _transact(operations, table=table)
    except UploadStoreConflict:
        return False
    return True


def begin_immutable_promotion(
    upload_id: str,
    owner_id: str,
    version: int,
    now_epoch: int,
    *,
    operation_fence: str,
    immutable_object_key: str,
    content_sha256: str,
    content_length: int,
    detected_type: str,
    image_width: int | None,
    image_height: int | None,
    table: object | None = None,
) -> bool:
    """Fence and persist the exact immutable target before PutObject."""
    operation_fence = _require_provider_coordinate(operation_fence)
    immutable_object_key = _require_provider_coordinate(immutable_object_key)
    content_sha256 = _require_canonical_sha256(content_sha256)
    content_length = _require_positive_integer(content_length)
    detected_type = _require_provider_coordinate(detected_type)
    return _transition(
        upload_id,
        owner_id,
        "validating",
        "promoting",
        version,
        now_epoch,
        attributes={
            "operation_kind": "immutable_promotion",
            "operation_fence": operation_fence,
            "operation_lease_expires_at": now_epoch + 120,
            "operation_takeover_count": 0,
            "immutable_object_key": immutable_object_key,
            "content_sha256": content_sha256,
            "content_length": content_length,
            "detected_type": detected_type,
            "image_width": image_width,
            "image_height": image_height,
        },
        table=table,
    )


def record_immutable_version(
    upload_id: str,
    owner_id: str,
    version: int,
    *,
    operation_fence: str,
    immutable_version_id: object,
    immutable_etag: object,
    validated_at: str,
    table: object | None = None,
) -> bool:
    operation_fence = _require_provider_coordinate(operation_fence)
    immutable_version_id = _require_provider_coordinate(immutable_version_id)
    immutable_etag = _require_provider_coordinate(immutable_etag)
    return _fenced_transition(
        upload_id,
        owner_id,
        "promoting",
        "validated",
        version,
        operation_fence,
        attributes={
            "immutable_version_id": immutable_version_id,
            "immutable_etag": immutable_etag,
            "validated_at": validated_at,
            "staging_cleanup_status": "pending",
        },
        remove_operation=True,
        table=table,
    )


def clear_staging_coordinates(
    upload_id: str,
    owner_id: str,
    version: int,
    *,
    table: object | None = None,
) -> bool:
    """Forget a promoted upload's staging copy, once it is proven gone."""
    return (
        _apply_transition(
            _transition_request(
                upload_id,
                version=version,
                owner_id=owner_id,
                sources=(UploadStatus.VALIDATED,),
                target=UploadStatus.VALIDATED,
                remove=(
                    "staging_object_key", "staging_version_id", "staging_etag",
                    "multipart_upload_id", "staging_cleanup_status",
                ),
            ),
            table=table,
        )
        is not None
    )


def mark_invalid(
    upload_id: str, owner_id: str, version: int, failure_category: str, *, table: object | None = None
) -> bool:
    return _transition(
        upload_id,
        owner_id,
        "validating",
        "invalid",
        version,
        None,
        attributes={"validation_failure": failure_category},
        table=table,
    )


# An upload's usable window (#250). The table's TTL attribute is `expires_at`,
# so a row written before `usable_until` existed carries its window there.
USABLE = "(usable_until > :now OR (attribute_not_exists(usable_until) AND expires_at > :now))"


PAST_USABLE = (
    "(usable_until <= :now OR (attribute_not_exists(usable_until) AND expires_at <= :now))"
)
# No operation is under way on the row: none was leased, or its lease has run out.
LEASE_LAPSED = (
    "(attribute_not_exists(operation_lease_expires_at) OR operation_lease_expires_at <= :now)"
)


def usable_until(item: Mapping[str, object]) -> int:
    """Until when an upload may still be used, as the epoch second it ends."""
    stored = item.get("usable_until")
    if stored is None:
        stored = item.get("expires_at", 0)
    return _required_integer(stored)


def _retire_at(now_epoch: int) -> int:
    """When an upload row that ends at `now_epoch` leaves the table, by its TTL."""
    return now_epoch + UPLOAD_ROW_RETENTION_SECONDS


def _transition_request(
    upload_id: str,
    *,
    version: int,
    target: str,
    sources: Sequence[str] = (),
    owner_id: str | None = None,
    operation_fence: str | None = None,
    usable_at: int | None = None,
    condition: str | None = None,
    values: Mapping[str, object] | None = None,
    attributes: Mapping[str, object] | None = None,
    remove: Sequence[str] = (),
) -> dict[str, object]:
    """The conditional update that moves one upload row to `target`, as a request.

    Every state change of an upload row is one of these. It holds on the version
    (and moves it one on), and as asked on the owner, the source states, the
    operation fence, the usable window at `usable_at`, and a further `condition`
    over its own `values`. `attributes` are set and `remove` removed with it.

    It keeps the row's place in the cleanup's index (#611): a target the
    cleanup takes at once is due at once, a target it never takes leaves the
    index, and any other keeps the due time the row was created with.
    """
    names: dict[str, str] = {"#status": "status", "#version": "version"}
    expression_values: dict[str, object] = {
        ":target": str(target),
        ":version": version,
        ":next": version + 1,
    }
    conditions: list[str] = []
    if owner_id is not None:
        names["#owner"] = "owner_id"
        expression_values[":owner"] = owner_id
        conditions.append("#owner=:owner")
    if sources:
        placeholders = [f":source{index}" for index in range(len(sources))]
        expression_values.update(zip(placeholders, (str(source) for source in sources)))
        conditions.append(
            "#status=" + placeholders[0]
            if len(placeholders) == 1
            else "#status IN (" + ",".join(placeholders) + ")"
        )
    conditions.append("#version=:version")
    if operation_fence is not None:
        names["#fence"] = "operation_fence"
        expression_values[":fence"] = operation_fence
        conditions.append("#fence=:fence")
    if usable_at is not None:
        expression_values[":now"] = usable_at
        conditions.append(USABLE)
    if condition is not None:
        conditions.append("(" + condition + ")")
    expression_values.update(values or {})
    update = "SET #status=:target, #version=:next"
    for index, (name, value) in enumerate((attributes or {}).items()):
        names[f"#a{index}"] = name
        expression_values[f":a{index}"] = value
        update += f", #a{index}=:a{index}"
    if str(target) in CLEANUP_DUE_AT_ONCE_STATES:
        expression_values[":sweep_bucket"] = CLEANUP_BUCKET
        expression_values[":sweep_due_at"] = CLEANUP_DUE_AT_ONCE
        update += ", sweep_bucket=:sweep_bucket, sweep_due_at=:sweep_due_at"
    elif str(target) not in CLEANUP_DUE_PAST_USABLE_STATES:
        remove = (*remove, *CLEANUP_INDEX_FIELDS)
    if remove:
        update += " REMOVE " + ", ".join(remove)
    return {
        "Key": upload_key(upload_id),
        "UpdateExpression": update,
        "ConditionExpression": " AND ".join(conditions),
        "ExpressionAttributeNames": names,
        "ExpressionAttributeValues": expression_values,
    }


def _apply_transition(
    request: dict[str, object], *, table: object | None, return_new: bool = False
) -> dict[str, object] | None:
    """Make one transition; the row as it now is (or `{}`), `None` when its condition failed."""
    try:
        row = db_table.update(
            table=table,
            **request,
            **({"ReturnValues": "ALL_NEW"} if return_new else {}),
        )
    except db_table.WriteRefused:
        return None
    except db_table.TableUnavailable:
        raise UploadStoreConflict("dependency_failure") from None
    if not return_new:
        return {}
    return row or None


def _transition(
    upload_id: str,
    owner_id: str,
    source: str,
    target: str,
    version: int,
    now_epoch: int | None,
    *,
    attributes: dict[str, object] | None = None,
    table: object | None = None,
) -> bool:
    return (
        _apply_transition(
            _transition_request(
                upload_id,
                version=version,
                target=target,
                sources=(source,),
                owner_id=owner_id,
                usable_at=now_epoch,
                attributes=attributes,
            ),
            table=table,
        )
        is not None
    )


def _fenced_transition(
    upload_id: str,
    owner_id: str,
    source: str,
    target: str,
    version: int,
    operation_fence: str,
    *,
    attributes: dict[str, object] | None = None,
    remove_operation: bool = False,
    table: object | None = None,
) -> bool:
    return (
        _apply_transition(
            _transition_request(
                upload_id,
                version=version,
                target=target,
                sources=(source,),
                owner_id=owner_id,
                operation_fence=operation_fence,
                attributes=attributes,
                remove=(
                    (
                        "operation_kind",
                        "operation_fence",
                        "operation_lease_expires_at",
                        "operation_takeover_count",
                    )
                    if remove_operation
                    else ()
                ),
            ),
            table=table,
        )
        is not None
    )


def consume_operation(
    upload: Mapping[str, object],
    *,
    attachment_id: str,
    now_epoch: int,
    owner_id: str,
    new_owner_id: str | None = None,
    account_fence_generation: int | None = None,
) -> dict[str, object]:
    """The update that spends a validated upload on the attachment it becomes.

    It belongs in the caller's transaction, next to that attachment's put: the
    upload is spent only if the message or reply that carries it is written.
    With `new_owner_id` the upload changes hands as it is spent (a teacher's
    reply image becomes the student's, #145), and `account_fence_generation`
    is the new owner's.
    """
    attributes: dict[str, object] = {
        "durable_attachment_id": attachment_id,
        "expires_at": now_epoch + UPLOAD_ROW_RETENTION_SECONDS,
    }
    if new_owner_id is not None:
        attributes.update(
            owner_id=new_owner_id,
            student_id=new_owner_id,
            account_fence_generation=account_fence_generation,
        )
    return {
        "Update": _transition_request(
            _required_text(upload.get("upload_id")),
            version=_required_integer(upload.get("version"), minimum=1),
            owner_id=owner_id,
            sources=(UploadStatus.VALIDATED,),
            target=UploadStatus.CONSUMED,
            usable_at=now_epoch,
            attributes=attributes,
        )
    }

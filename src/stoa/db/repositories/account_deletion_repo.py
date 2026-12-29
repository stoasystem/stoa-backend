"""Permanent account lifecycle fence and resumable deletion command persistence."""

from __future__ import annotations

import logging

from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime, timedelta
from hashlib import sha256
import json
from bisect import bisect_right
from collections.abc import Iterator
from typing import Any, Iterable, Mapping, Protocol, runtime_checkable


from stoa.db import data_catalog, owner_registry
from stoa.db import table as db_table
from stoa.db.dynamodb import stored_int
from stoa.db.repositories import account_email_claim_repo


type AccountDeletionItem = dict[str, object]


logger = logging.getLogger(__name__)


@runtime_checkable
class _GetTable(Protocol):
    def get_item(self, **kwargs: object) -> object: ...


@runtime_checkable
class _UpdateTable(Protocol):
    def update_item(self, **kwargs: object) -> object: ...


def _dependency_mapping(value: object) -> AccountDeletionItem:
    if not isinstance(value, Mapping):
        raise AccountDeletionConflict("malformed account deletion dependency response")
    result: AccountDeletionItem = {}
    for key, member in value.items():
        if not isinstance(key, str):
            raise AccountDeletionConflict(
                "malformed account deletion dependency response"
            )
        result[key] = member
    return result


def _get_item(table: object, **kwargs: object) -> AccountDeletionItem:
    if not isinstance(table, _GetTable):
        raise AccountDeletionConflict("account deletion dependency unavailable")
    return _dependency_mapping(table.get_item(**kwargs))


def _update_item(table: object, **kwargs: object) -> dict[str, Any]:
    """One conditional update through the gateway; the attributes it hands back.

    A condition that does not hold is `db_table.WriteRefused`; anything else the
    table answers is `db_table.TableUnavailable`.
    """
    if not isinstance(table, _UpdateTable):
        raise AccountDeletionConflict("account deletion dependency unavailable")
    return db_table.update(table=table, **kwargs)


class AccountDeletionConflict(RuntimeError):
    """A lifecycle mutation did not match the permanent fence generation."""


class AccountNotWritable(AccountDeletionConflict):
    """The owner's account fence is missing, not active, or not the generation the
    write was made under. Nothing was written. `stoa.db.table.fenced` raises it,
    whether it found this out reading the fence or from the transaction itself.
    """


class DeletionCommandClaimLost(AccountDeletionConflict):
    """The deletion worker no longer owns the exact durable command state."""


class AccountDeletionRowConflict(AccountDeletionConflict):
    """A scanned private row changed before its narrow deletion mutation."""


@dataclass(frozen=True, slots=True)
class DeletionCommandClaim:
    """Opaque lease/CAS coordinates; never contains student content."""

    command_id: str
    generation: int
    lease_owner: str
    lease_expires_at: int
    command_version: int
    branch_results_digest: str
    # The command's account, so the command is read by its key rather than found
    # by a scan of the whole table (#397). A claim made from a row without one
    # (only test doubles) falls back to the lookup by id.
    user_id: str | None = None


def _valid_lifecycle_timestamp(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AccountDeletionConflict("invalid lifecycle timestamp")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise AccountDeletionConflict("invalid lifecycle timestamp") from exc
    offset = parsed.utcoffset() if parsed.tzinfo is not None else None
    if offset is None or offset.total_seconds() != 0:
        raise AccountDeletionConflict("invalid lifecycle timestamp")
    return value


def _canonical_number(value: object) -> object:
    """A stored number written the way it was before the table returned it.

    The digest is computed on the way in from `int`, and checked on the way
    back out against `Decimal`, which `json.dumps` refuses outright. So the
    check could never pass against a real table: every continuation raised
    "invalid deletion branch results" and no deletion ever advanced past the
    pass the request itself made. Rendering a whole Decimal as the `int` it was
    reproduces the digest that was stored.
    """
    if isinstance(value, Decimal):
        if value.is_finite() and value == value.to_integral_value():
            return int(value)
        return float(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def branch_results_digest(results: Mapping[str, Any]) -> str:
    if not isinstance(results, Mapping):
        raise AccountDeletionConflict("invalid deletion branch results")
    try:
        canonical = json.dumps(
            dict(results),
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
            default=_canonical_number,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise AccountDeletionConflict("invalid deletion branch results") from exc
    return sha256(canonical).hexdigest()


def _positive_int(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise AccountDeletionConflict(f"invalid {field}")
    return value


def _claim_from_command(command: Mapping[str, Any]) -> DeletionCommandClaim:
    owner = _required(command.get("lease_owner"), "lease_owner")
    digest = _required(command.get("branch_results_digest"), "branch_results_digest")
    if len(digest) != 64:
        raise AccountDeletionConflict("invalid branch results digest")
    raw_version = command.get("command_version") or command.get("version")
    user_id = command.get("user_id")
    return DeletionCommandClaim(
        command_id=_required(command.get("command_id"), "command_id"),
        generation=_positive_int(stored_int(command.get("generation")), "generation"),
        lease_owner=owner,
        lease_expires_at=_positive_int(
            stored_int(command.get("lease_expires_at")), "lease expiry"
        ),
        command_version=_positive_int(stored_int(raw_version), "command version"),
        branch_results_digest=digest,
        user_id=user_id.strip() if isinstance(user_id, str) and user_id.strip() else None,
    )


def account_fence_key(user_id: str) -> dict[str, str]:
    value = _required(user_id, "user_id")
    return {"PK": f"USER#{value}", "SK": "ACCOUNT_FENCE"}


def deletion_command_key(user_id: str, command_id: str) -> dict[str, str]:
    return {
        "PK": f"USER#{_required(user_id, 'user_id')}",
        "SK": f"DELETE_COMMAND#{_required(command_id, 'command_id')}",
    }


# Every accepted, unfinished deletion has one row in this partition, written in
# the transaction that accepts it and deleted in the one that finalizes it, so
# the scheduled job finds them all with one strong query instead of a cursor
# walk over the whole table (#397). That walk, kept for the commands accepted
# before the registry existed, is gone (#611): a command without a row here is
# one the job does not find.
PENDING_REGISTRY_PK = "ACCOUNT_DELETION_PENDING"


def pending_registry_key(user_id: str, command_id: str) -> dict[str, str]:
    return {
        "PK": PENDING_REGISTRY_PK,
        "SK": f"{_required(user_id, 'user_id')}#{_required(command_id, 'command_id')}",
    }


def _pending_registry_item(
    user_id: str, command_id: str, accepted_at: str | None
) -> dict[str, Any]:
    # The account is named under attributes of its own, never `user_id` or
    # `owner_id`: the deletion's sweeps match rows on those, and this row is
    # bookkeeping, not the account's data.
    item: dict[str, Any] = {
        **pending_registry_key(user_id, command_id),
        "entity_type": "account_deletion_pending",
        "deletion_user_id": user_id,
        "deletion_command_id": command_id,
    }
    if isinstance(accepted_at, str) and accepted_at:
        item["accepted_at"] = accepted_at
    return item


# How long a replay of `DELETE /auth/me` can still find its command. The access
# token it carries lives one hour, so a day leaves room to spare.
DELETION_REPLAY_TTL = timedelta(days=1)


def deletion_replay_key(issuer_hash: str, subject_hash: str) -> dict[str, str]:
    return {
        "PK": (
            f"DELETE_REPLAY#{_required(issuer_hash, 'issuer_hash')}"
            f"#{_required(subject_hash, 'subject_hash')}"
        ),
        "SK": "COMMAND",
    }


def _deletion_replay_item(command: Mapping[str, Any], accepted_at: str) -> dict[str, Any] | None:
    """The pointer from a self-deletion's sign-in identity to its command (#805).

    None for an operator's deletion, which no token replays. It says nothing the
    command does not keep for good; like the pending row, it names the account
    under an attribute of its own, so no deletion takes it for the account's data.
    """
    issuer_hash, subject_hash = command.get("issuer_hash"), command.get("subject_hash")
    if not issuer_hash or not subject_hash:
        return None
    expires_at = datetime.fromisoformat(accepted_at) + DELETION_REPLAY_TTL
    return {
        **deletion_replay_key(str(issuer_hash), str(subject_hash)),
        "entity_type": "account_deletion_replay",
        "deletion_user_id": command["user_id"],
        "deletion_command_id": command["command_id"],
        "expires_at": int(expires_at.timestamp()),
    }


@dataclass(frozen=True, slots=True)
class PendingDeletion:
    user_id: str
    command_id: str


def list_pending_deletions(*, table: Any | None = None) -> list[PendingDeletion]:
    """Every registered unfinished deletion: a strong query of one small partition."""
    target = table or db_table.table()
    found: list[PendingDeletion] = []
    seen: set[tuple[str, str]] = set()
    try:
        for page in db_table.pages(
            "query",
            table=target,
            ConsistentRead=True,
            KeyConditionExpression="PK = :pk",
            ExpressionAttributeValues={":pk": PENDING_REGISTRY_PK},
        ):
            for item in page.items:
                user_id = item.get("deletion_user_id")
                command_id = item.get("deletion_command_id")
                if not isinstance(user_id, str) or not user_id:
                    continue
                if not isinstance(command_id, str) or not command_id:
                    continue
                if (user_id, command_id) not in seen:
                    seen.add((user_id, command_id))
                    found.append(PendingDeletion(user_id, command_id))
            if page.last_key is None:
                break
    except (db_table.PageTokenInvalid, db_table.TableUnavailable) as exc:
        raise AccountDeletionConflict("pending deletion registry unavailable") from exc
    return found


def unregister_pending_deletion(
    *, user_id: str, command_id: str, table: Any | None = None
) -> None:
    """Drop a registry row whose command is finished or gone."""
    try:
        db_table.delete(
            table=table or db_table.table(), Key=pending_registry_key(user_id, command_id)
        )
    except (db_table.WriteRefused, db_table.TableUnavailable) as exc:
        raise AccountDeletionConflict("pending deletion registry unavailable") from exc


def query_account_partition(
    user_id: str, *, table: Any | None = None
) -> list[dict[str, Any]]:
    """Every row under `USER#{user_id}`, read strongly from the base table.

    The rows whose key the account itself determines: its profile, fence,
    identity inventory and deletion bookkeeping. The deletion's first run acts
    on some of these at once (#397); completeness still rests on the full scans.
    """
    target = table or db_table.table()
    rows: list[dict[str, Any]] = []
    try:
        for page in db_table.pages(
            "query",
            table=target,
            ConsistentRead=True,
            KeyConditionExpression="PK = :pk",
            ExpressionAttributeValues={":pk": f"USER#{_required(user_id, 'user_id')}"},
        ):
            rows.extend(dict(item) for item in page.items)
            if page.last_key is None:
                break
    except (db_table.PageTokenInvalid, db_table.TableUnavailable) as exc:
        raise AccountDeletionConflict("account partition unavailable") from exc
    return rows


def get_row(key: Mapping[str, Any], *, table: Any | None = None) -> dict[str, Any] | None:
    """One row by its full key, strongly."""
    response = _get_item(
        table or db_table.table(),
        Key={"PK": _required(key.get("PK"), "PK"), "SK": _required(key.get("SK"), "SK")},
        ConsistentRead=True,
    )
    item = response.get("Item")
    return dict(item) if isinstance(item, Mapping) else None


def active_fence_condition(
    user_id: str, generation: int | None = None
) -> dict[str, Any]:
    """The condition a write behind `user_id`'s fence carries.

    Writes call `stoa.db.table.fenced`, which adds it; only the deletion flow,
    whose transactions also hold a closing account's deletion fence, uses it
    directly.
    """
    values: dict[str, Any] = {":active": "active"}
    expression = "#status=:active"
    if generation is not None:
        if isinstance(generation, bool) or not isinstance(generation, int) or generation <= 0:
            raise AccountDeletionConflict("invalid fence generation")
        expression += " AND generation=:generation"
        values[":generation"] = generation
    return {
        "ConditionCheck": {
            "Key": account_fence_key(user_id),
            "ConditionExpression": expression,
            "ExpressionAttributeNames": {"#status": "status"},
            "ExpressionAttributeValues": values,
        }
    }


def get_account_fence(
    user_id: str, *, table: Any | None = None
) -> dict[str, Any] | None:
    response = _get_item(
        table or db_table.table(),
        Key=account_fence_key(user_id), ConsistentRead=True
    )
    item = response.get("Item")
    return dict(item) if isinstance(item, Mapping) else None


def require_active_account_fence(
    user_id: str,
    generation: int | None = None,
    *,
    table: Any | None = None,
) -> dict[str, Any]:
    fence = get_account_fence(user_id, table=table)
    raw_gen = fence.get("generation") if fence else None
    try:
        fence_generation = int(raw_gen) if raw_gen is not None else 0
    except (TypeError, ValueError):
        fence_generation = 0
    if (
        not fence
        or fence.get("status") != "active"
        or fence_generation <= 0
        or (generation is not None and fence_generation != generation)
    ):
        raise AccountNotWritable("account is not writable")
    # Return a fence dict with a normalised int generation so callers don't
    # receive a Decimal from DynamoDB.
    return {**fence, "generation": fence_generation}


def ensure_active_account_fence(
    user_id: str,
    *,
    now_iso: str,
    table: Any | None = None,
) -> dict[str, Any]:
    """Backfill only one existing active canonical profile; never infer missing as active."""
    now_iso = _valid_lifecycle_timestamp(now_iso)
    target = table or db_table.table()
    existing = get_account_fence(user_id, table=target)
    if existing:
        return require_active_account_fence(user_id, table=target)
    profile_response = _get_item(
        target,
        Key={"PK": f"USER#{user_id}", "SK": "PROFILE"}, ConsistentRead=True
    )
    profile = profile_response.get("Item")
    if (
        not isinstance(profile, Mapping)
        or profile.get("user_id") != user_id
        or profile.get("role") not in {"student", "parent", "teacher", "admin"}
        or (profile.get("account_status") or profile.get("status")) != "active"
    ):
        raise AccountDeletionConflict("legacy account fence cannot be backfilled")
    item = {
        **account_fence_key(user_id),
        "entity_type": "account_fence",
        "schema_version": "account-fence.v1",
        "user_id": user_id,
        "status": "active",
        "generation": 1,
        "version": 1,
        "created_at": now_iso,
        "updated_at": now_iso,
    }
    operations = [
        {
            "ConditionCheck": {
                "Key": {"PK": f"USER#{user_id}", "SK": "PROFILE"},
                "ConditionExpression": (
                    "attribute_exists(PK) AND user_id=:user AND "
                    "#role IN (:student,:parent,:teacher,:admin) AND "
                    "account_status=:active"
                ),
                "ExpressionAttributeNames": {"#role": "role"},
                "ExpressionAttributeValues": {
                    ":user": user_id,
                    ":student": "student",
                    ":parent": "parent",
                    ":teacher": "teacher",
                    ":admin": "admin",
                    ":active": "active",
                },
            }
        },
        {
            "Put": {
                "Item": item,
                "ConditionExpression": "attribute_not_exists(PK) AND attribute_not_exists(SK)",
            }
        },
    ]
    db_table.transact(operations, table=target)
    return require_active_account_fence(user_id, table=target)


# Every profile is listed in GSI-Listing under one name, by when it was created,
# so the console's account list is a query and not a table scan (card 133). A
# profile with no creation time is listed among the oldest. The deletion
# tombstone keeps neither key, so a closed account leaves the list with it.
ACCOUNT_LISTING = "account_profile"
ACCOUNT_LISTED_AT_UNKNOWN = "1970-01-01T00:00:00+00:00"
ACCOUNT_LISTING_FIELDS = ("listing", "listed_at")


def account_listing_fields(profile: Mapping[str, Any]) -> dict[str, str]:
    """The GSI-Listing keys a profile row carries; never empty."""
    created_at = profile.get("created_at")
    if isinstance(created_at, str) and created_at:
        return {"listing": ACCOUNT_LISTING, "listed_at": created_at}
    return {"listing": ACCOUNT_LISTING, "listed_at": ACCOUNT_LISTED_AT_UNKNOWN}


def materialize_profile_with_fence(
    profile: dict[str, Any], *, now_iso: str
) -> list[dict[str, Any]]:
    """The operations that create one profile row and its active account fence.

    Returned, not committed: the caller sends them in one transaction with whatever
    else has to be decided in the same commit, such as the email claim that makes the
    profile unique. This module stays the only one that knows the two rows' shape.
    """
    now_iso = _valid_lifecycle_timestamp(now_iso)
    user_id = _required(profile.get("user_id"), "user_id")
    profile_item = {
        "PK": f"USER#{user_id}",
        "SK": "PROFILE",
        **profile,
        **account_listing_fields(profile),
        "version": 1,
    }
    fence = {
        **account_fence_key(user_id),
        "entity_type": "account_fence",
        "schema_version": "account-fence.v1",
        "user_id": user_id,
        "status": "active",
        "generation": 1,
        "version": 1,
        "created_at": now_iso,
        "updated_at": now_iso,
    }
    return [
        {
            "Put": {
                "Item": profile_item,
                "ConditionExpression": "attribute_not_exists(PK) AND attribute_not_exists(SK)",
            }
        },
        {
            "Put": {
                "Item": fence,
                "ConditionExpression": "attribute_not_exists(PK) AND attribute_not_exists(SK)",
            }
        },
    ]


def get_deletion_command(
    user_id: str, command_id: str, *, table: Any | None = None
) -> dict[str, Any] | None:
    response = _get_item(
        table or db_table.table(),
        Key=deletion_command_key(user_id, command_id), ConsistentRead=True
    )
    item = response.get("Item")
    return dict(item) if isinstance(item, Mapping) else None


def begin_account_deletion(
    *,
    user_id: str,
    command: dict[str, Any],
    now_iso: str,
    table: Any | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    now_iso = _valid_lifecycle_timestamp(now_iso)
    target = table or db_table.table()
    current = get_account_fence(user_id, table=target)
    if not current:
        raise AccountDeletionConflict("missing account fence")
    bound_command_id = current.get("command_id")
    if current.get("status") in {"deletion_pending", "deleted"} and isinstance(
        bound_command_id, str
    ):
        persisted = get_deletion_command(user_id, bound_command_id, table=target)
        if persisted and persisted.get("fingerprint") == command.get("fingerprint"):
            return current, persisted
        raise AccountDeletionConflict("deletion replay conflict")
    if current.get("status") != "active" or stored_int(current.get("generation")) is None:
        raise AccountDeletionConflict("account is not deletable")
    generation = int(current["generation"])
    command = {
        **deletion_command_key(user_id, str(command["command_id"])),
        **command,
        "entity_type": "account_deletion_command",
        "schema_version": "account-deletion-command.v1",
        "user_id": user_id,
        "generation": generation,
        "status": "pending",
        "accepted_at": now_iso,
        "created_at": now_iso,
        "updated_at": now_iso,
        "version": 1,
        "command_version": 1,
        "branch_results": {},
        "branch_results_digest": branch_results_digest({}),
    }
    next_fence = {
        **current,
        "status": "deletion_pending",
        "command_id": command["command_id"],
        "command_fingerprint": command["fingerprint"],
        "deletion_accepted_at": now_iso,
        "updated_at": now_iso,
        "version": int(current.get("version") or 1) + 1,
    }
    replay = _deletion_replay_item(command, now_iso)
    try:
        _transact(
            [
                {
                    "Put": {
                        "Item": next_fence,
                        "ConditionExpression": (
                            "#status=:active AND generation=:generation AND #version=:version"
                        ),
                        "ExpressionAttributeNames": {"#status": "status", "#version": "version"},
                        "ExpressionAttributeValues": {
                            ":active": "active",
                            ":generation": generation,
                            ":version": int(current.get("version") or 1),
                        },
                    }
                },
                {
                    "Put": {
                        "Item": command,
                        "ConditionExpression": "attribute_not_exists(PK) AND attribute_not_exists(SK)",
                    }
                },
                # Accepted and registered in one commit: the scheduled job
                # finds every unfinished command by this row (#397).
                {
                    "Put": {
                        "Item": _pending_registry_item(
                            user_id, str(command["command_id"]), now_iso
                        )
                    }
                },
                *([{"Put": {"Item": replay}}] if replay else []),
            ],
            table=target,
        )
    except AccountDeletionConflict:
        raced = get_account_fence(user_id, table=target)
        command_id = raced.get("command_id") if raced else None
        persisted = (
            get_deletion_command(user_id, str(command_id), table=target)
            if command_id
            else None
        )
        if persisted and persisted.get("fingerprint") == command.get("fingerprint"):
            return dict(raced), persisted  # type: ignore[arg-type]
        raise
    return next_fence, command


# -- the owner registry path (#397) ---------------------------------------------------

# A position after the last row of one partition. Never sent to the table: a
# cursor holding it resumes at the next partition.
PARTITION_DONE = "￿REGISTRY_PARTITION_DONE"

REGISTRY_PAGE_ROWS = 100


@dataclass(frozen=True, slots=True)
class RegistryScope:
    """Where a v2 deletion reads: every partition that can hold the account's rows.

    The derived partitions (`owner_registry.derived_partitions`) and every
    partition registered under `USER#{id}` (`OWNS#` and `REFERENCED_IN#`), in
    sorted order, so a `{PK, SK}` cursor is a position in this list and still
    a key the gateway checks like any other.
    """

    user_id: str
    partitions: tuple[str, ...]


def owner_partitions(user_id: str, *, table: Any | None = None) -> tuple[str, ...]:
    """The account's derived partitions and its registry, read strongly.

    Once the fence has left `active` no fenced write for the account can land,
    so no registry row can be added: the set read here is closed.
    """
    registered = {
        str(row["registered_pk"])
        for row in query_account_partition(user_id, table=table)
        if owner_registry.is_registry_row(row)
        and isinstance(row.get("registered_pk"), str)
        and row["registered_pk"]
    }
    return tuple(sorted(set(owner_registry.derived_partitions(user_id)) | registered))


def registry_pages(
    scope: RegistryScope,
    *,
    start: Mapping[str, object] | None,
    table: object | None,
    **request: object,
) -> Iterator[db_table.Page]:
    """The pages of one pass over `scope`'s partitions, each queried strongly.

    `request` is what a sweep would have scanned with (`FilterExpression`,
    its names and values, `Limit`); each partition is queried with the same.
    Small partitions are gathered into one page of up to `Limit` (or
    `REGISTRY_PAGE_ROWS`) rows. A page ends where a partition's query stopped,
    or after a whole partition (`SK` = `PARTITION_DONE`); the last page has no
    `last_key`. A cursor naming a partition the scope does not hold resumes at
    the next one in order.
    """
    request = {name: value for name, value in request.items() if name != "ConsistentRead"}
    wanted = int(request.get("Limit") or REGISTRY_PAGE_ROWS)  # type: ignore[call-overload]
    partitions = scope.partitions
    resume: dict[str, Any] | None = None
    if start is None:
        index = 0
    else:
        position = db_table.page_key(start)
        pk, sk = str(position["PK"]), str(position["SK"])
        if sk != PARTITION_DONE and pk in partitions:
            index, resume = partitions.index(pk), {"PK": pk, "SK": sk}
        else:
            index = bisect_right(partitions, pk)
    target = table if table is not None else db_table.table()
    if index >= len(partitions):
        yield db_table.Page([], None)
        return
    while index < len(partitions):
        items: list[dict[str, Any]] = []
        last: dict[str, Any] | None = None
        while index < len(partitions) and len(items) < wanted:
            pk = partitions[index]
            page = next(
                db_table.pages(
                    "query",
                    start=resume,
                    table=target,
                    ConsistentRead=True,
                    **_partition_query(pk, request),
                )
            )
            items.extend(page.items)
            if page.last_key is not None:
                resume = dict(page.last_key)
                last = resume
                break
            index, resume = index + 1, None
            last = {"PK": pk, "SK": PARTITION_DONE}
        yield db_table.Page(items, last if index < len(partitions) else None)


def _partition_query(pk: str, request: Mapping[str, object]) -> dict[str, object]:
    query = dict(request)
    if query.get("FilterExpression") is not None and not isinstance(
        query["FilterExpression"], str
    ):
        from boto3.dynamodb.conditions import Key

        query["KeyConditionExpression"] = Key("PK").eq(pk)
        return query
    query["KeyConditionExpression"] = "#registry_pk = :registry_pk"
    query["ExpressionAttributeNames"] = {
        **dict(query.get("ExpressionAttributeNames") or {}),  # type: ignore[call-overload]
        "#registry_pk": "PK",
    }
    query["ExpressionAttributeValues"] = {
        **dict(query.get("ExpressionAttributeValues") or {}),  # type: ignore[call-overload]
        ":registry_pk": pk,
    }
    return query


def delete_owner_registry(user_id: str, *, table: Any | None = None) -> int:
    """Remove the account's registry rows, once its deletion is final."""
    target = table or db_table.table()
    removed = 0
    for row in query_account_partition(user_id, table=target):
        if not owner_registry.is_registry_row(row):
            continue
        try:
            db_table.delete(table=target, Key={"PK": row["PK"], "SK": row["SK"]})
        except (db_table.WriteRefused, db_table.TableUnavailable) as exc:
            raise AccountDeletionConflict("owner registry cleanup unavailable") from exc
        removed += 1
    return removed


def find_deletion_command_for_identity(
    issuer_hash: str, subject_hash: str, *, table: Any | None = None
) -> dict[str, Any] | None:
    """Recover the one replay command after its active binding is terminalized.

    It runs only when `DELETE /auth/me` is replayed once the deletion has
    terminalized the token's binding, whose evidence row deliberately keeps no
    account id (#397). The command is then found by the pointer its acceptance
    wrote under the token's hashes (#805), and must still carry those hashes.
    """
    target = table or db_table.table()
    pointer = _get_item(
        target, Key=deletion_replay_key(issuer_hash, subject_hash), ConsistentRead=True
    ).get("Item")
    if not isinstance(pointer, Mapping):
        return None
    command = get_deletion_command(
        str(pointer.get("deletion_user_id") or ""),
        str(pointer.get("deletion_command_id") or ""),
        table=target,
    )
    if command is None:
        return None
    if command.get("issuer_hash") != issuer_hash or command.get("subject_hash") != subject_hash:
        raise AccountDeletionConflict("ambiguous deletion identity")
    return command


def _email_claim_release(
    item: Mapping[str, Any], user_id: str, *, table: Any
) -> list[dict[str, Any]]:
    """Give the address back in the same commit that ends the account holding it.

    The tombstone drops `email`, so once it lands nothing in the table can derive the
    claim key again and the pair stays taken by an account that no longer exists. A
    pair the claim repository refuses to spell was never claimable, so there is
    nothing to release.

    A claim standing in another account's name is read out here rather than left for
    the condition to refuse: inside a transaction a refusal cancels the tombstone too,
    and the branch would retry the same commit forever. Skipping it converges, and the
    condition still decides the gap between this read and the commit.
    """
    if item.get("SK") != "PROFILE" or item.get("user_id") != user_id:
        return []
    email = str(item.get("email") or "")
    role = str(item.get("role") or "")
    try:
        account_email_claim_repo.claim_key(email=email, role=role)
    except ValueError:
        # The pair cannot be spelled, so it was never claimable. A claim store
        # that is merely unavailable must not land here: that would read as
        # "nothing to give back" and leave the address taken for good.
        return []
    claim = account_email_claim_repo.get_claim(email=email, role=role, table=table)
    if claim is None or claim.get("account_id") != user_id:
        return []
    return [
        account_email_claim_repo.release_operation(
            email=email, role=role, account_id=user_id
        )
    ]


def replace_with_deletion_tombstone(
    item: Mapping[str, Any],
    *,
    user_id: str,
    generation: int,
    now_iso: str,
    table: Any | None = None,
) -> None:
    """Replace the closing account's profile with its tombstone, giving its address back.

    The profile's own lifecycle writer (`user_repo.PROFILE_WRITER_REGISTRY`). What
    the tombstone keeps is the catalog's (`user_profile`'s `Tombstone`); the
    address claim is released in the same commit.
    """
    target = table or db_table.table()
    pk = _required(item.get("PK"), "PK")
    sk = _required(item.get("SK"), "SK")
    entity = str(item.get("entity_type") or "private_row")
    keeps = _profile_tombstone_keeps()
    candidate = {
        "PK": pk,
        "SK": sk,
        "entity_type": f"{entity}_deletion_tombstone",
        "schema_version": "account-deletion-tombstone.v1",
        "status": "deleted",
        "owner_deletion_generation": generation,
        "deleted_at": now_iso,
    }
    for field in ("question_id", "session_id", "created_at"):
        if field in item:
            candidate[field] = item[field]
    tombstone = {key: value for key, value in candidate.items() if key in keeps}
    _transact(
        [
            deletion_fence_condition(user_id, generation),
            {
                "Put": {
                    "Item": tombstone,
                    "ConditionExpression": (
                        "attribute_exists(PK) AND attribute_exists(SK) AND "
                        "(owner_id=:owner OR student_id=:owner OR user_id=:owner)"
                    ),
                    "ExpressionAttributeValues": {":owner": user_id},
                }
            },
            *_email_claim_release(item, user_id, table=target),
        ],
        table=target,
    )


def _profile_tombstone_keeps() -> frozenset[str]:
    action = data_catalog.DELETIONS.get("user_profile")
    if action is None or not isinstance(action.owner, data_catalog.Tombstone):
        raise AccountDeletionConflict("the catalog does not tombstone the profile")
    return action.owner.keeps


_TEACHER_QUESTION_LINK_FIELDS = (
    "teacher_id",
    "teacher_takeover_claim_id",
    "session_id",
    "teacher_started_at",
    "teacher_taken_over_at",
    "teacher_first_replied_at",
    "teacher_first_reply_seconds",
    "teacher_first_reply_sla_bucket",
)
_TEACHER_DISPATCH_LINK_FIELDS = (
    "dispatched_teacher_id",
    "dispatch_accepted_at",
    "dispatch_deadline_at",
)


def scrub_teacher_question_reference(
    item: Mapping[str, Any],
    *,
    teacher_user_id: str,
    generation: int,
    table: Any | None = None,
) -> None:
    """CAS-remove one deleting teacher without deleting student question data."""
    teacher_id = _teacher_reference_coordinate(teacher_user_id, "teacher user_id")
    pk = _teacher_reference_coordinate(item.get("PK"), "question PK")
    sk = _teacher_reference_coordinate(item.get("SK"), "question SK")
    question_id = _teacher_reference_coordinate(
        item.get("question_id"), "question_id"
    )
    student_id = _teacher_reference_coordinate(item.get("student_id"), "student_id")
    status = _teacher_reference_coordinate(item.get("status"), "question status")
    if (
        pk != f"QUESTION#{question_id}"
        or sk != "META"
        or item.get("entity_type") != "question"
        or item.get("schema_version") != "question.v1"
        or student_id == teacher_id
    ):
        raise AccountDeletionRowConflict("teacher question identity changed")
    version = _teacher_reference_version(item.get("version"), "question version")
    history_value = item.get("previous_dispatch_teacher_ids", [])
    if not isinstance(history_value, (list, tuple)) or any(
        not isinstance(value, str) or not value for value in history_value
    ):
        raise AccountDeletionRowConflict("invalid teacher dispatch history")
    history = list(history_value)
    owns_question = item.get("teacher_id") == teacher_id
    owns_dispatch = item.get("dispatched_teacher_id") == teacher_id
    in_history = teacher_id in history
    if not (owns_question or owns_dispatch or in_history):
        raise AccountDeletionRowConflict("teacher question reference changed")

    names: dict[str, str] = {"#status": "status", "#version": "version"}
    values: dict[str, Any] = {
        ":pk": pk,
        ":sk": sk,
        ":entity": "question",
        ":schema": "question.v1",
        ":student": student_id,
        ":teacher": teacher_id,
        ":status": status,
        ":version": version,
        ":next_version": version + 1,
    }
    set_parts = ["#version=:next_version"]
    remove_fields: list[str] = []
    if owns_question:
        remove_fields.extend(_TEACHER_QUESTION_LINK_FIELDS)
    if owns_dispatch or owns_question:
        remove_fields.extend(_TEACHER_DISPATCH_LINK_FIELDS)
        if "dispatch_status" in item:
            names["#dispatch_status"] = "dispatch_status"
            values[":closed_dispatch"] = "revoked"
            set_parts.append("#dispatch_status=:closed_dispatch")
    if owns_question or owns_dispatch:
        values[":next_status"] = "resolved"
        set_parts.append("#status=:next_status")

    next_history = [value for value in history if value != teacher_id]
    if next_history != history:
        if next_history:
            names["#previous_dispatch_teacher_ids"] = "previous_dispatch_teacher_ids"
            values[":next_history"] = next_history
            set_parts.append("#previous_dispatch_teacher_ids=:next_history")
        else:
            remove_fields.append("previous_dispatch_teacher_ids")
    for field in dict.fromkeys(remove_fields):
        names[f"#{field}"] = field
    expression = "SET " + ", ".join(set_parts)
    if remove_fields:
        expression += " REMOVE " + ", ".join(
            f"#{field}" for field in dict.fromkeys(remove_fields)
        )
    try:
        _transact(
            [
                deletion_fence_condition(teacher_id, generation),
                {
                    "Update": {
                        "Key": {"PK": pk, "SK": sk},
                        "UpdateExpression": expression,
                        "ConditionExpression": (
                            "attribute_exists(PK) AND attribute_exists(SK) AND "
                            "PK=:pk AND SK=:sk AND entity_type=:entity AND "
                            "schema_version=:schema AND student_id=:student AND "
                            "#status=:status AND #version=:version AND "
                            "(teacher_id=:teacher OR dispatched_teacher_id=:teacher OR "
                            "contains(previous_dispatch_teacher_ids,:teacher))"
                        ),
                        "ExpressionAttributeNames": names,
                        "ExpressionAttributeValues": values,
                    }
                },
            ],
            table=table or db_table.table(),
        )
    except AccountDeletionConflict as exc:
        raise AccountDeletionRowConflict(
            "teacher question changed during cleanup"
        ) from exc


def is_deletion_tombstone(row: Mapping[str, Any]) -> bool:
    """Whether a row is a tombstone an account deletion left in a row's place.

    Every deletion tombstone marks itself `status=deleted` with the deletion's
    generation; live rows never carry `owner_deletion_generation`. Some keep
    the row's keys and even its owner (the conversation and practice
    tombstones), so a deletion scan that matches on keys or owner alone finds
    its own tombstones again unless it skips them (stoasystem/stoa-backend#78).
    """
    return row.get("status") == "deleted" and row.get("owner_deletion_generation") is not None


def catalog_tombstone(
    row: Mapping[str, Any],
    *,
    keeps: frozenset[str],
    generation: int,
    now_iso: str,
    keep_status: bool = False,
) -> dict[str, Any]:
    """What the catalog says stays of `row` once it is tombstoned (#641).

    Only the fields in `keeps` that the row holds, and then the deletion's own
    marks, each only where `keeps` admits it: the generation
    (`owner_deletion_generation`, `privacy_generation`), `privacy_deleted`,
    the time (`deleted_at`, `updated_at`), and the status. A family that marks
    its tombstone `privacy_deleted` (moderation, reports) keeps the row's own
    status, as does `keep_status` (a delivery's provider receipt); any other
    becomes `deleted`, which with the generation is what `is_deletion_tombstone`
    recognises. A row's `version`, where kept, moves on by one.
    """
    stamp = _valid_lifecycle_timestamp(value=now_iso)
    tombstone: dict[str, Any] = {
        key: value for key, value in row.items() if key in keeps and value is not None
    }
    tombstone["PK"] = _required(row.get("PK"), "PK")
    tombstone["SK"] = _required(row.get("SK"), "SK")
    marks: dict[str, Any] = {
        "owner_deletion_generation": generation,
        "privacy_generation": generation,
        "privacy_deleted": True,
        "deleted_at": stamp,
        "updated_at": stamp,
    }
    tombstone.update({key: value for key, value in marks.items() if key in keeps})
    if "status" in keeps and "privacy_deleted" not in keeps and not keep_status:
        tombstone["status"] = "deleted"
    if "version" in keeps:
        tombstone["version"] = (stored_int(row.get("version")) or 1) + 1
    if not set(tombstone) <= keeps:
        raise AccountDeletionConflict("tombstone keeps a field the catalog does not")
    return tombstone


def _owner_condition(
    row: Mapping[str, Any], account: str
) -> tuple[str, dict[str, str], dict[str, Any]]:
    """A condition that holds while `row` is still `account`'s own, by the catalog.

    One clause per attribute the catalog says it is owned through, joined by
    OR: a nested path (`metadata.student_id`) is compared where it is, so a
    notification owned only through its metadata is tombstoned as well as one
    owned through `owner_id`. A row owned by its key (`USAGE#{id}`) needs no
    clause: its key cannot change.
    """
    attributes = data_catalog.owning_attributes(row, account)
    if not attributes or attributes & {"PK", "SK"}:
        return "attribute_exists(PK)", {}, {}
    names: dict[str, str] = {}
    values: dict[str, Any] = {":owner": account}
    clauses: list[str] = []
    for index, attribute in enumerate(sorted(attributes)):
        if attribute == "scope":
            names["#owner_scope"] = "scope"
            values[":owner_scope"] = row.get("scope")
            clauses.append("#owner_scope=:owner_scope")
            continue
        path = []
        for depth, part in enumerate(attribute.split(".")):
            name = f"#owner{index}_{depth}"
            names[name] = part
            path.append(name)
        clauses.append(f"{'.'.join(path)}=:owner")
    if ":owner_scope" in values and len(clauses) == 1:
        values.pop(":owner")
    return f"attribute_exists(PK) AND ({' OR '.join(clauses)})", names, values


def tombstone_owned_row(
    row: Mapping[str, Any],
    *,
    account: str,
    generation: int,
    keeps: frozenset[str],
    now_iso: str,
    keep_status: bool = False,
    extra_operations: Iterable[dict[str, Any]] = (),
    table: Any | None = None,
) -> dict[str, Any]:
    """Replace one of the closing account's rows by its catalog tombstone (#641).

    Behind the account's deletion fence, and only while the row is still the
    account's by the attributes the catalog says own it. `extra_operations`
    commit with it (the profile's address claim).
    """
    tombstone = catalog_tombstone(
        row, keeps=keeps, generation=generation, now_iso=now_iso, keep_status=keep_status
    )
    condition, names, values = _owner_condition(row, deletion_account(account))
    put: dict[str, Any] = {"Item": tombstone, "ConditionExpression": condition}
    if names:
        put["ExpressionAttributeNames"] = names
    if values:
        put["ExpressionAttributeValues"] = values
    _transact(
        [deletion_fence_condition(account, generation), {"Put": put}, *extra_operations],
        table=table or db_table.table(),
    )
    return tombstone


def persist_deletion_progress(
    command: Mapping[str, Any],
    progress: Mapping[str, Any],
    *,
    claim: DeletionCommandClaim,
    now_epoch: int,
    now_iso: str,
    table: Any | None = None,
) -> DeletionCommandClaim:
    """Write where a catalog deletion stands onto its command, under the claim (#641).

    Guarded as a renewal is: only the run holding the current lease and
    version writes, so two runs can never both move one deletion on.
    """
    if not isinstance(claim, DeletionCommandClaim):
        raise DeletionCommandClaimLost("opaque deletion claim required")
    now_epoch = _positive_int(now_epoch, "current epoch")
    stamp = _valid_lifecycle_timestamp(value=now_iso)
    try:
        _update_item(
            table or db_table.table(),
            Key={"PK": command["PK"], "SK": command["SK"]},
            UpdateExpression=(
                "SET deletion_progress=:progress, updated_at=:now, "
                "command_version=command_version+:one, #version=#version+:one"
            ),
            ConditionExpression=(
                "#status=:running AND generation=:generation AND lease_owner=:owner "
                "AND command_version=:command_version AND lease_expires_at>=:now_epoch"
            ),
            ExpressionAttributeNames={"#status": "status", "#version": "version"},
            ExpressionAttributeValues={
                ":progress": dict(progress),
                ":running": "running",
                ":generation": claim.generation,
                ":owner": claim.lease_owner,
                ":command_version": claim.command_version,
                ":now_epoch": now_epoch,
                ":now": stamp,
                ":one": 1,
            },
        )
    except db_table.WriteRefused as exc:
        raise DeletionCommandClaimLost("deletion progress claim lost") from exc
    except db_table.TableUnavailable as exc:
        raise AccountDeletionConflict("deletion progress unavailable") from exc
    return DeletionCommandClaim(
        command_id=claim.command_id,
        generation=claim.generation,
        lease_owner=claim.lease_owner,
        lease_expires_at=claim.lease_expires_at,
        command_version=claim.command_version + 1,
        branch_results_digest=claim.branch_results_digest,
        user_id=claim.user_id,
    )


def finalize_catalog_deletion(
    *,
    command: Mapping[str, Any],
    fence: Mapping[str, Any],
    claim: DeletionCommandClaim,
    catalog_sha256: str,
    external_receipts: Iterable[Mapping[str, Any]],
    now_epoch: int,
    now_iso: str,
    table: Any | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """End one catalog deletion: the command complete, the fence deleted, unregistered (#641).

    One transaction, conditional on the claim still being this run's and on
    the command still being sealed with `catalog_sha256`; the caller has
    already found nothing left to do under that catalog.
    """
    stamp = _valid_lifecycle_timestamp(value=now_iso)
    now_epoch = _positive_int(now_epoch, "current epoch")
    if not isinstance(claim, DeletionCommandClaim):
        raise DeletionCommandClaimLost("opaque deletion claim required")
    user_id = _required(command.get("user_id"), "user_id")
    command_id = _required(command.get("command_id"), "command_id")
    generation = stored_int(command.get("generation"))
    storage_version = stored_int(command.get("version"))
    fence_version = stored_int(fence.get("version"))
    if (
        generation is None
        or generation <= 0
        or storage_version is None
        or storage_version <= 0
        or fence_version is None
        or fence_version <= 0
        or command.get("catalog_sha256") != catalog_sha256
        or fence.get("status") != "deletion_pending"
        or fence.get("generation") != generation
        or fence.get("command_id") != command_id
    ):
        raise AccountDeletionConflict("catalog deletion cannot be finalized")
    terminal_command: dict[str, Any] = {
        "PK": command["PK"],
        "SK": command["SK"],
        "entity_type": "account_deletion_command",
        "schema_version": "account-deletion-command.v3",
        "flow": command.get("flow"),
        "command_id": command_id,
        "user_id": user_id,
        "generation": generation,
        "status": "complete",
        "accepted_at": command.get("accepted_at", ""),
        "completed_at": stamp,
        "catalog_sha256": catalog_sha256,
        "receipt": {"command_id": command_id, "status": "deleted", "completed_at": stamp},
        "accounting_identity": command.get("accounting_identity")
        or f"DELETE_ACCOUNTING#{command_id}",
        "external_receipts": [
            {key: receipt[key] for key in ("channel", "status", "count", "claim") if key in receipt}
            for receipt in external_receipts
        ],
        "version": storage_version + 1,
        "command_version": claim.command_version + 1,
    }
    for field in (
        "issuer_hash",
        "subject_hash",
        "fingerprint",
        "method",
        "path",
        "request_body_sha256",
        "initiated_by",
        "reason",
    ):
        if field in command:
            terminal_command[field] = command[field]
    terminal_fence = {
        "PK": fence["PK"],
        "SK": fence["SK"],
        "entity_type": "account_fence",
        "schema_version": "account-fence.v2",
        "user_id": user_id,
        "status": "deleted",
        "generation": generation,
        "command_id": command_id,
        "catalog_sha256": catalog_sha256,
        "deletion_accepted_at": fence.get("deletion_accepted_at")
        or command.get("accepted_at", ""),
        "deleted_at": stamp,
        "updated_at": stamp,
        "version": fence_version + 1,
    }
    target = table or db_table.table()
    try:
        _transact(
            [
                {
                    "Put": {
                        "Item": terminal_command,
                        "ConditionExpression": (
                            "#status=:running AND generation=:generation "
                            "AND command_version=:command_version "
                            "AND lease_owner=:lease_owner AND lease_expires_at>=:now_epoch "
                            "AND catalog_sha256=:catalog"
                        ),
                        "ExpressionAttributeNames": {"#status": "status"},
                        "ExpressionAttributeValues": {
                            ":running": "running",
                            ":generation": generation,
                            ":command_version": claim.command_version,
                            ":lease_owner": claim.lease_owner,
                            ":now_epoch": now_epoch,
                            ":catalog": catalog_sha256,
                        },
                    }
                },
                {
                    "Put": {
                        "Item": terminal_fence,
                        "ConditionExpression": (
                            "#status=:pending AND generation=:generation AND "
                            "#version=:fence_version AND command_id=:command"
                        ),
                        "ExpressionAttributeNames": {"#status": "status", "#version": "version"},
                        "ExpressionAttributeValues": {
                            ":pending": "deletion_pending",
                            ":generation": generation,
                            ":fence_version": fence_version,
                            ":command": command_id,
                        },
                    }
                },
                {"Delete": {"Key": pending_registry_key(user_id, command_id)}},
            ],
            table=target,
        )
    except AccountDeletionConflict:
        replay_command = get_deletion_command(user_id, command_id, table=target)
        replay_fence = get_account_fence(user_id, table=target)
        if (
            replay_command
            and replay_fence
            and replay_command.get("status") == "complete"
            and replay_fence.get("status") == "deleted"
            and replay_command.get("catalog_sha256") == catalog_sha256
            and replay_fence.get("command_id") == command_id
        ):
            return replay_command, replay_fence
        raise
    return terminal_command, terminal_fence


def _teacher_reference_version(value: object, field: str) -> int:
    parsed = stored_int(value)
    if parsed is None or parsed <= 0:
        raise AccountDeletionRowConflict(f"invalid {field}")
    return parsed


def _teacher_reference_coordinate(value: object, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise AccountDeletionRowConflict(f"invalid {field}")
    return value


def deletion_fence_condition(user_id: str, generation: int) -> dict[str, Any]:
    return {
        "ConditionCheck": {
            "Key": account_fence_key(user_id),
            "ConditionExpression": "#status=:pending AND generation=:generation",
            "ExpressionAttributeNames": {"#status": "status"},
            "ExpressionAttributeValues": {
                ":pending": "deletion_pending",
                ":generation": generation,
            },
        }
    }


def require_deletion_account_fence(
    user_id: str, generation: int, *, table: Any | None = None
) -> dict[str, Any]:
    fence = get_account_fence(user_id, table=table)
    if (
        not fence
        or fence.get("status") != "deletion_pending"
        or fence.get("generation") != generation
    ):
        raise AccountDeletionConflict("account deletion fence changed")
    return fence


def delete_owned_row(
    item: Mapping[str, Any],
    *,
    user_id: str,
    generation: int,
    table: Any | None = None,
) -> None:
    """Remove one owned row, and never the profile.

    A profile is replaced by a tombstone, never deleted: the tombstone is what
    a replayed deletion recognises and what stops the address being handed to
    the next account by accident. Nothing here refused that before, and the
    only thing keeping it from happening was the order of the branches in the
    caller's if/elif. A rearrangement there would have deleted profiles
    silently, and no scanner that reads literals could have seen it coming.
    """
    if str(item.get("SK") or "") == "PROFILE":
        raise AccountDeletionConflict("a profile row is tombstoned, never deleted")
    target = table or db_table.table()
    _transact(
        [
            deletion_fence_condition(user_id, generation),
            {
                "Delete": {
                    "Key": {"PK": item["PK"], "SK": item["SK"]},
                    "ConditionExpression": "attribute_exists(PK) AND attribute_exists(SK)",
                }
            },
        ],
        table=target,
    )


def scrub_parent_profile_child(
    item: Mapping[str, Any],
    *,
    child_user_id: str,
    generation: int,
    table: Any | None = None,
) -> None:
    """CAS-remove one closing child without replacing any unrelated profile field."""
    parent_id = _required(item.get("user_id"), "parent user_id")
    if parent_id == child_user_id:
        raise AccountDeletionConflict("student profile requires tombstone replacement")
    target: Any = table or db_table.table()
    current = dict(item)
    for attempt in range(1, 4):
        require_deletion_account_fence(child_user_id, generation, table=target)
        parent_fence = require_active_account_fence(parent_id, table=target)
        if current.get("user_id") != parent_id:
            raise AccountDeletionRowConflict("parent profile identity changed")
        removed, replacements = _parent_profile_child_scrub_changes(
            current, child_user_id
        )
        if not removed and not replacements:
            if attempt == 1:
                raise AccountDeletionRowConflict("closing child reference changed")
            return
        expected_version = current.get("version")
        if expected_version is not None:
            expected_version = _positive_int(
                stored_int(expected_version), "parent profile version"
            )
        try:
            operations = [
                deletion_fence_condition(child_user_id, generation),
                active_fence_condition(parent_id, int(parent_fence["generation"])),
                _parent_profile_scrub_operation(
                    current,
                    parent_id=parent_id,
                    expected_version=expected_version,
                    removed=removed,
                    replacements=replacements,
                ),
            ]
            _transact(operations, table=target)
            return
        except AccountDeletionConflict as exc:
            if attempt == 3:
                raise AccountDeletionRowConflict(
                    "parent profile changed during bounded scrub"
                ) from exc
            response = _get_item(
                target,
                Key={"PK": f"USER#{parent_id}", "SK": "PROFILE"},
                ConsistentRead=True,
            )
            refreshed = response.get("Item")
            if not isinstance(refreshed, Mapping):
                raise AccountDeletionRowConflict("parent profile disappeared") from exc
            current = dict(refreshed)


def _parent_profile_child_scrub_changes(
    profile: Mapping[str, Any], child_user_id: str
) -> tuple[tuple[str, ...], dict[str, Any]]:
    removed = tuple(
        field
        for field in ("child_user_id", "student_id", "child_id")
        if profile.get(field) == child_user_id
    )
    replacements: dict[str, Any] = {}
    for field in ("children", "child_summaries", "student_summaries"):
        value = profile.get(field)
        if isinstance(value, list):
            filtered = [
                entry
                for entry in value
                if not (
                    isinstance(entry, Mapping)
                    and child_user_id
                    in {
                        entry.get("user_id"),
                        entry.get("student_id"),
                        entry.get("child_id"),
                    }
                )
            ]
            if filtered != value:
                replacements[field] = filtered
        elif isinstance(value, Mapping):
            filtered_map = {
                key: entry
                for key, entry in value.items()
                if key != child_user_id
                and not (
                    isinstance(entry, Mapping)
                    and child_user_id
                    in {
                        entry.get("user_id"),
                        entry.get("student_id"),
                        entry.get("child_id"),
                    }
                )
            }
            if filtered_map != value:
                replacements[field] = filtered_map
    return removed, replacements


def _parent_profile_scrub_operation(
    profile: Mapping[str, Any],
    *,
    parent_id: str,
    expected_version: int | None,
    removed: tuple[str, ...],
    replacements: Mapping[str, Any],
) -> dict[str, Any]:
    names = {"#version": "version"}
    values: dict[str, Any] = {":parent": parent_id}
    identity_condition = "user_id=:parent AND "
    set_parts: list[str] = []
    for index, (field, value) in enumerate(replacements.items()):
        name = f"#scrub_set_{index}"
        token = f":scrub_set_{index}"
        names[name] = field
        values[token] = value
        set_parts.append(f"{name}={token}")
    remove_parts: list[str] = []
    for index, field in enumerate(removed):
        name = f"#scrub_remove_{index}"
        names[name] = field
        remove_parts.append(name)
    if expected_version is None:
        condition = "attribute_not_exists(#version)"
        next_version = 1
    else:
        condition = "#version=:expected_version"
        values[":expected_version"] = expected_version
        next_version = expected_version + 1
    values[":next_version"] = next_version
    expression = "SET #version=:next_version"
    if set_parts:
        expression += ", " + ", ".join(set_parts)
    if remove_parts:
        expression += " REMOVE " + ", ".join(remove_parts)
    return {
        "Update": {
            "Key": {"PK": profile["PK"], "SK": profile["SK"]},
            "UpdateExpression": expression,
            "ConditionExpression": (
                "attribute_exists(PK) AND attribute_exists(SK) AND "
                + identity_condition
                + condition
            ),
            "ExpressionAttributeNames": names,
            "ExpressionAttributeValues": values,
        }
    }


def create_provider_revoke_debt(
    *,
    user_id: str,
    generation: int,
    now_iso: str,
    table: Any | None = None,
) -> None:
    now_iso = _valid_lifecycle_timestamp(now_iso)
    item = {
        "PK": f"USER#{user_id}",
        "SK": f"PROVIDER_REVOKE#{generation:020d}",
        "entity_type": "provider_identity_revoke_debt",
        "user_id": user_id,
        "generation": generation,
        "status": "pending",
        "operations": ["attributes", "groups", "sessions"],
        "created_at": now_iso,
    }
    target = table or db_table.table()
    try:
        _transact(
            [
                deletion_fence_condition(user_id, generation),
                {
                    "Put": {
                        "Item": item,
                        "ConditionExpression": (
                            "attribute_not_exists(PK) AND attribute_not_exists(SK)"
                        ),
                    }
                },
            ],
            table=target,
        )
    except AccountDeletionConflict:
        response = _get_item(
            target,
            Key={"PK": item["PK"], "SK": item["SK"]}, ConsistentRead=True
        )
        existing = response.get("Item")
        # A replay compares what was stored with what would be written. The
        # operations come back from the table as a list whatever sequence
        # wrote them; comparing a tuple against that list never matched, so
        # every pass after the first refused its own debt and the deletion
        # could never finish (stoasystem/stoa-backend#78).
        if not isinstance(existing, Mapping) or any(
            existing.get(field) != item[field]
            for field in ("user_id", "generation", "entity_type")
        ) or list(existing.get("operations") or ()) != list(item["operations"]):
            raise


def complete_provider_revoke_debt(
    *,
    user_id: str,
    generation: int,
    now_iso: str,
    table: Any | None = None,
) -> None:
    now_iso = _valid_lifecycle_timestamp(now_iso)
    target = table or db_table.table()
    key = {"PK": f"USER#{user_id}", "SK": f"PROVIDER_REVOKE#{generation:020d}"}
    try:
        _transact(
            [
                deletion_fence_condition(user_id, generation),
                {
                    "Update": {
                        "Key": key,
                        "UpdateExpression": "SET #status=:complete, completed_at=:now",
                        "ConditionExpression": (
                            "user_id=:user AND generation=:generation AND #status=:pending"
                        ),
                        "ExpressionAttributeNames": {"#status": "status"},
                        "ExpressionAttributeValues": {
                            ":user": user_id,
                            ":generation": generation,
                            ":pending": "pending",
                            ":complete": "complete",
                            ":now": now_iso,
                        },
                    }
                },
            ],
            table=target,
        )
    except AccountDeletionConflict:
        response = _get_item(target, Key=key, ConsistentRead=True)
        existing = response.get("Item")
        if (
            not isinstance(existing, Mapping)
            or existing.get("user_id") != user_id
            or existing.get("generation") != generation
            or existing.get("status") != "complete"
        ):
            raise


PROVIDER_REVOKE_UNUSED = "nothing_to_revoke"


def close_unused_provider_revoke_debt(
    *,
    user_id: str,
    generation: int,
    closed_at: str,
    table: Any | None = None,
) -> bool:
    """Close a revoke debt that no provider identity ever answered to.

    A debt can be opened before it is known whether the account has a provider
    identity. An account that was invited and never signed in has none, so
    nothing revoked it and the row said `pending` for good. Called once the
    deletion has found nothing left: a debt still pending then is recorded as
    `nothing_to_revoke`, which says what happened instead of claiming a revoke.
    A debt already closed either way is left alone. Returns whether it wrote.
    """
    closed_at = _valid_lifecycle_timestamp(closed_at)
    target = table or db_table.table()
    key = {"PK": f"USER#{user_id}", "SK": f"PROVIDER_REVOKE#{generation:020d}"}
    existing = get_row(key, table=target)
    if (
        existing is None
        or existing.get("user_id") != user_id
        or existing.get("generation") != generation
        or existing.get("status") != "pending"
    ):
        return False
    _transact(
        [
            deletion_fence_condition(user_id, generation),
            {
                "Update": {
                    "Key": key,
                    "UpdateExpression": "SET #status=:unused, completed_at=:now",
                    "ConditionExpression": (
                        "user_id=:user AND generation=:generation AND #status=:pending"
                    ),
                    "ExpressionAttributeNames": {"#status": "status"},
                    "ExpressionAttributeValues": {
                        ":user": user_id,
                        ":generation": generation,
                        ":pending": "pending",
                        ":unused": PROVIDER_REVOKE_UNUSED,
                        ":now": closed_at,
                    },
                }
            },
        ],
        table=target,
    )
    return True


def claim_deletion_command(
    command: Mapping[str, Any],
    *,
    lease_owner: str,
    now_epoch: int,
    lease_expires_at: int,
    now_iso: str,
    table: Any | None = None,
) -> DeletionCommandClaim | None:
    lease_owner = _required(lease_owner, "lease_owner")
    now_epoch = _positive_int(now_epoch, "current epoch")
    lease_expires_at = _positive_int(lease_expires_at, "lease expiry")
    if lease_expires_at <= now_epoch:
        raise AccountDeletionConflict("lease must expire after current epoch")
    now_iso = _valid_lifecycle_timestamp(now_iso)
    # Always the conditional update on the table, never a same-named method:
    # the claim is what lets exactly one run continue a command (ticket 13).
    target = table or db_table.table()
    initial_version = _positive_int(
        stored_int(command.get("command_version") or command.get("version")),
        "command version",
    )
    empty_digest = branch_results_digest({})
    try:
        attributes = _update_item(
            target,
            Key={"PK": command["PK"], "SK": command["SK"]},
            UpdateExpression=(
                "SET #status=:running, lease_owner=:owner, lease_expires_at=:expiry, "
                "updated_at=:now, branch_results=if_not_exists(branch_results,:empty), "
                "branch_results_digest=if_not_exists(branch_results_digest,:empty_digest), "
                "command_version=if_not_exists(command_version,:initial_version)+:one, "
                "#version=#version+:one"
            ),
            ConditionExpression=(
                "generation=:generation AND (#status=:pending OR "
                "(#status=:running AND lease_expires_at<:now_epoch))"
            ),
            ExpressionAttributeNames={"#status": "status", "#version": "version"},
            ExpressionAttributeValues={
                ":running": "running",
                ":pending": "pending",
                ":generation": int(command["generation"]),
                ":owner": lease_owner,
                ":expiry": lease_expires_at,
                ":now_epoch": now_epoch,
                ":now": now_iso,
                ":one": 1,
                ":empty": {},
                ":empty_digest": empty_digest,
                ":initial_version": initial_version,
            },
            ReturnValues="ALL_NEW",
        )
    except db_table.WriteRefused:
        return None
    except db_table.TableUnavailable as exc:
        raise AccountDeletionConflict("deletion claim unavailable") from exc
    if not attributes:
        raise AccountDeletionConflict("malformed deletion claim")
    return _claim_from_command(attributes)


def renew_deletion_command_claim(
    command: Mapping[str, Any],
    *,
    claim: DeletionCommandClaim,
    now_epoch: int,
    lease_expires_at: int,
    now_iso: str,
    table: Any | None = None,
) -> DeletionCommandClaim:
    if not isinstance(claim, DeletionCommandClaim):
        raise DeletionCommandClaimLost("opaque deletion claim required")
    now_epoch = _positive_int(now_epoch, "current epoch")
    lease_expires_at = _positive_int(lease_expires_at, "lease expiry")
    if lease_expires_at <= now_epoch:
        raise AccountDeletionConflict("lease must expire after current epoch")
    now_iso = _valid_lifecycle_timestamp(now_iso)
    # Always the conditional update on the table: the renewal keeps the claim
    # alive, so it is guarded the way the claim is.
    target = table or db_table.table()
    try:
        _update_item(
            target,
            Key={"PK": command["PK"], "SK": command["SK"]},
            UpdateExpression=(
                "SET lease_expires_at=:expiry, updated_at=:now, "
                "command_version=command_version+:one, #version=#version+:one"
            ),
            ConditionExpression=(
                "#status=:running AND generation=:generation AND lease_owner=:owner "
                "AND command_version=:command_version "
                "AND branch_results_digest=:branch_results_digest "
                "AND lease_expires_at>=:now_epoch"
            ),
            ExpressionAttributeNames={"#status": "status", "#version": "version"},
            ExpressionAttributeValues={
                ":running": "running",
                ":generation": claim.generation,
                ":owner": claim.lease_owner,
                ":command_version": claim.command_version,
                ":branch_results_digest": claim.branch_results_digest,
                ":now_epoch": now_epoch,
                ":expiry": lease_expires_at,
                ":now": now_iso,
                ":one": 1,
            },
        )
    except db_table.WriteRefused as exc:
        raise DeletionCommandClaimLost("deletion renewal lost") from exc
    except db_table.TableUnavailable as exc:
        raise AccountDeletionConflict("deletion renewal unavailable") from exc
    return DeletionCommandClaim(
        command_id=claim.command_id,
        generation=claim.generation,
        lease_owner=claim.lease_owner,
        lease_expires_at=lease_expires_at,
        command_version=claim.command_version + 1,
        branch_results_digest=claim.branch_results_digest,
        user_id=claim.user_id,
    )


def release_deletion_command_claim(
    command: Mapping[str, Any],
    *,
    claim: DeletionCommandClaim,
    now_epoch: int,
    updated_at: str,
    table: Any | None = None,
) -> DeletionCommandClaim:
    """End this run's lease now, so the next run need not wait for it to expire.

    Guarded exactly as the renewal is: only the holder of the current version
    can give it up. The command stays `running`, and a claim takes a running
    command whose lease has passed (#397). The time is validated as every
    lifecycle writer's is.
    """
    if not isinstance(claim, DeletionCommandClaim):
        raise DeletionCommandClaimLost("opaque deletion claim required")
    now_epoch = _positive_int(now_epoch, "current epoch")
    released_at = _positive_int(max(now_epoch - 1, 1), "lease expiry")
    updated_at = _valid_lifecycle_timestamp(updated_at)
    target = table or db_table.table()
    try:
        _update_item(
            target,
            Key={"PK": command["PK"], "SK": command["SK"]},
            UpdateExpression=(
                "SET lease_expires_at=:released, updated_at=:now, "
                "command_version=command_version+:one, #version=#version+:one"
            ),
            ConditionExpression=(
                "#status=:running AND generation=:generation AND lease_owner=:owner "
                "AND command_version=:command_version "
                "AND branch_results_digest=:branch_results_digest "
                "AND lease_expires_at>=:now_epoch"
            ),
            ExpressionAttributeNames={"#status": "status", "#version": "version"},
            ExpressionAttributeValues={
                ":running": "running",
                ":generation": claim.generation,
                ":owner": claim.lease_owner,
                ":command_version": claim.command_version,
                ":branch_results_digest": claim.branch_results_digest,
                ":now_epoch": now_epoch,
                ":released": released_at,
                ":now": updated_at,
                ":one": 1,
            },
        )
    except db_table.WriteRefused as exc:
        raise DeletionCommandClaimLost("deletion release lost") from exc
    except db_table.TableUnavailable as exc:
        raise AccountDeletionConflict("deletion release unavailable") from exc
    return DeletionCommandClaim(
        command_id=claim.command_id,
        generation=claim.generation,
        lease_owner=claim.lease_owner,
        lease_expires_at=released_at,
        command_version=claim.command_version + 1,
        branch_results_digest=claim.branch_results_digest,
        user_id=claim.user_id,
    )


def _transact(operations: Iterable[dict[str, Any]], *, table: Any | None = None) -> None:
    """One deletion-flow transaction: here a refusal is a deletion conflict.

    The deletion worker and its replays tell outcomes apart by re-reading the rows
    they meant to change, not by the table's reasons, so both outcomes are reported
    the one way the flow already handles.
    """
    try:
        db_table.transact(operations, table=table)
    except db_table.WriteRefused as exc:
        raise AccountDeletionConflict("conditional account lifecycle conflict") from exc
    except db_table.TableUnavailable as exc:
        raise AccountDeletionConflict("account lifecycle dependency unavailable") from exc


def _required(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AccountDeletionConflict(f"{name} is required")
    return value.strip()


def deletion_account(user_id: object) -> str:
    """The account a deletion scan is for, as its command and fence keys hold it.

    Stripped like every other key part here (`_required`); the data type
    catalog then compares it with each row's ids exactly as stored. Never a
    value holding a key separator, which no account id does.
    """
    account = _required(user_id, "user_id")
    if not data_catalog.is_account_id(account):
        raise AccountDeletionConflict("user_id is not an account id")
    return account


def normalized_identity_hash(value: str) -> str:
    return sha256(_required(value, "identity").encode("utf-8")).hexdigest()

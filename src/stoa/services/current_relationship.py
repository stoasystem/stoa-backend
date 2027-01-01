"""The one judge of whether a parent-student relationship holds right now.

A relationship is stored as a link: one row on the parent's side
(`PARENT#<parent>/CHILD#<student>`) and its mirror on the student's side
(`STUDENT#<student>/PARENT#<parent>`). This module is the only reader of those
rows for the question "may this parent see this student now", and the only
place that closes one. Every reader that shows one party the other's private
data, or bills one for the other, asks it and nothing else (#208).

The judge answers in three states:

- **current**: both rows are active, agree with each other, and both accounts
  are usable. The answer carries where it came from and the rows' version
  (`link_updated_at`, which every write to the pair advances).
- **known**: the pair is stored on both sides but is not current - pending,
  rejected, revoked, half-agreeing, or an account is not usable. A party to it
  is refused rather than told the student does not exist.
- **unknown**: nothing is stored for the pair.

A student profile's `parent_id` is not a relationship and is never read here.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Final

from boto3.dynamodb.conditions import Attr, Key

from stoa.db import table as db_table
from stoa.db.repositories import parent_link_repo, user_repo


SOURCE_LINK: Final = parent_link_repo.ENTITY_TYPE

ROLE_PARENT: Final = "parent"
ROLE_STUDENT: Final = "student"


class Standing(StrEnum):
    CURRENT = "current"
    KNOWN = "known"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class Verdict:
    """The judge's answer about one parent-student pair.

    `source` and `version` are set whenever rows were found; only a `CURRENT`
    verdict grants anything. `status` is what the parent's side stores.
    """

    standing: Standing
    parent_id: str
    student_id: str
    relationship: str | None = None
    status: str | None = None
    source: str | None = None
    version: str | None = None

    @property
    def is_current(self) -> bool:
        return self.standing is Standing.CURRENT

    @property
    def is_known(self) -> bool:
        """Current or known: a party to it gets a refusal, not a 404."""
        return self.standing is not Standing.UNKNOWN

    def about(self, parent_id: str, student_id: str) -> bool:
        return self.parent_id == parent_id and self.student_id == student_id


def usable_account(profile: Mapping[str, Any] | None, user_id: str, role: str) -> bool:
    """An account that is this user's, holds this role, and is active."""
    if not profile:
        return False
    status = profile.get("account_status") or profile.get("status")
    return (
        profile.get("user_id") == user_id
        and profile.get("role") == role
        and status == "active"
    )


def _about_pair(row: Mapping[str, Any] | None, parent_id: str, student_id: str) -> bool:
    return bool(
        row and row.get("parent_id") == parent_id and row.get("student_id") == student_id
    )


def _rows_current(forward: Mapping[str, Any], reverse: Mapping[str, Any]) -> bool:
    """Both sides active and saying the same thing about the same write."""
    return (
        forward.get("status") == parent_link_repo.STATUS_ACTIVE
        and reverse.get("status") == parent_link_repo.STATUS_ACTIVE
        and bool(forward.get("link_updated_at"))
        and all(
            forward.get(field) == reverse.get(field)
            for field in ("relationship", "link_updated_at")
        )
    )


def _verdict_from_rows(
    standing: Standing,
    parent_id: str,
    student_id: str,
    forward: Mapping[str, Any],
) -> Verdict:
    return Verdict(
        standing=standing,
        parent_id=parent_id,
        student_id=student_id,
        relationship=str(forward.get("relationship") or "child"),
        status=str(forward.get("status") or ""),
        source=SOURCE_LINK,
        version=str(forward.get("link_updated_at") or "") or None,
    )


def _judge_rows(
    parent_id: str,
    student_id: str,
    forward: Mapping[str, Any] | None,
    reverse: Mapping[str, Any] | None,
    *,
    table: Any | None,
    profile_of: Callable[[str], Mapping[str, Any] | None] | None = None,
) -> Verdict:
    if not _about_pair(forward, parent_id, student_id) or not _about_pair(
        reverse, parent_id, student_id
    ):
        return Verdict(Standing.UNKNOWN, parent_id, student_id)
    assert forward is not None and reverse is not None
    if not _rows_current(forward, reverse):
        return _verdict_from_rows(Standing.KNOWN, parent_id, student_id, forward)
    if profile_of is None:
        def profile_of(user_id: str) -> Mapping[str, Any] | None:
            return user_repo.get_user(user_id, table=table)
    # The rows first, then the parent, then the student: a pair refused early
    # never reads the next profile, so a failure reading it cannot turn that
    # refusal into an error (#85).
    if not usable_account(profile_of(parent_id), parent_id, ROLE_PARENT):
        return _verdict_from_rows(Standing.KNOWN, parent_id, student_id, forward)
    if not usable_account(profile_of(student_id), student_id, ROLE_STUDENT):
        return _verdict_from_rows(Standing.KNOWN, parent_id, student_id, forward)
    return _verdict_from_rows(Standing.CURRENT, parent_id, student_id, forward)


def judge(parent_id: str, student_id: str, *, table: Any | None = None) -> Verdict:
    """Whether this parent and this student are in a relationship right now.

    Every read takes the table it is given, so a test that hands one in can be
    sure nothing here reaches for the ambient table.
    """
    if not parent_id or not student_id:
        return Verdict(Standing.UNKNOWN, parent_id or "", student_id or "")
    forward = parent_link_repo.get_parent_side_link(parent_id, student_id, table=table)
    reverse = parent_link_repo.get_student_side_link(student_id, parent_id, table=table)
    return _judge_rows(parent_id, student_id, forward, reverse, table=table)


def _judged(
    pairs: list[tuple[str, str]],
    *,
    table: Any | None,
    verdict_of: Callable[[str, str], Verdict] | None = None,
) -> list[Verdict]:
    verdicts: list[Verdict] = []
    seen: set[tuple[str, str]] = set()
    for parent_id, student_id in pairs:
        if not parent_id or not student_id or (parent_id, student_id) in seen:
            continue
        seen.add((parent_id, student_id))
        if verdict_of is None:
            verdicts.append(judge(parent_id, student_id, table=table))
        else:
            verdicts.append(verdict_of(parent_id, student_id))
    return verdicts


def _profile_key(user_id: str) -> dict[str, str]:
    return {"PK": f"USER#{user_id}", "SK": "PROFILE"}


def _link_keys(parent_id: str, student_id: str) -> tuple[dict[str, str], dict[str, str]]:
    """The two rows `judge` reads for a pair, keyed as `parent_link_repo` keys them."""
    if not parent_id.strip():
        raise ValueError("parent_id is required")
    if not student_id.strip():
        raise ValueError("student_id is required")
    parent_id, student_id = parent_id.strip(), student_id.strip()
    return (
        parent_link_repo.parent_side_key(parent_id, student_id),
        parent_link_repo.student_side_key(student_id, parent_id),
    )


@dataclass(frozen=True, slots=True)
class _BatchRead:
    """The link rows and profiles of many pairs, read in one batched round."""

    rows: dict[tuple[str, str], dict[str, Any]]

    def row(self, key: Mapping[str, str]) -> dict[str, Any] | None:
        return self.rows.get((key["PK"], key["SK"]))

    def profile(self, user_id: str) -> dict[str, Any] | None:
        return self.row(_profile_key(user_id))

    def verdict(self, parent_id: str, student_id: str, *, table: Any | None) -> Verdict:
        """What `judge` answers for this pair, from the rows read here."""
        if not parent_id or not student_id:
            return Verdict(Standing.UNKNOWN, parent_id or "", student_id or "")
        forward_key, reverse_key = _link_keys(parent_id, student_id)
        return _judge_rows(
            parent_id,
            student_id,
            self.row(forward_key),
            self.row(reverse_key),
            table=table,
            profile_of=self.profile,
        )


def _read_pairs(
    pairs: Iterable[tuple[str, str]], *, table: Any | None, also: Iterable[str] = ()
) -> _BatchRead:
    keys: list[dict[str, str]] = []
    for parent_id, student_id in pairs:
        if not parent_id or not student_id:
            continue
        keys += [
            *_link_keys(parent_id, student_id),
            _profile_key(parent_id),
            _profile_key(student_id),
        ]
    keys += [_profile_key(user_id) for user_id in also if user_id]
    # Consistent, as `judge`'s own reads are.
    return _BatchRead(db_table.get_many(keys, table=table, consistent=True))


def judge_many(
    pairs: Iterable[tuple[str, str]], *, table: Any | None = None
) -> dict[tuple[str, str], Verdict]:
    """`judge` for many pairs at once, by pair.

    The same rules over the same rows: each verdict is the one `judge` gives its
    pair, but every row and profile is read in one batched round instead of up to
    four reads per pair. Unlike `judge`, the profiles are read whether or not a
    pair's rows already refuse it, so a failure reading any of them fails the batch.
    """
    wanted = list(dict.fromkeys(pairs))
    read = _read_pairs(wanted, table=table)
    return {
        (parent_id, student_id): read.verdict(parent_id, student_id, table=table)
        for parent_id, student_id in wanted
    }


@dataclass(frozen=True, slots=True)
class CurrentRelationships:
    """`children_of` and `parents_of` for many accounts, and the profiles read for them.

    `profiles` holds every profile the batch read, by user id: both sides of every
    pair judged, and any account named in `also`.
    """

    children: dict[str, list[Verdict]]
    parents: dict[str, list[Verdict]]
    profiles: dict[str, dict[str, Any]]


def current_relationships_of(
    *,
    parent_ids: Iterable[str] = (),
    student_ids: Iterable[str] = (),
    also: Iterable[str] = (),
    table: Any | None = None,
) -> CurrentRelationships:
    """`children_of` each parent and `parents_of` each student, from one batched read.

    One link query per account, as each of those makes, then every pair's two
    rows and two profiles in one `db_table.get_many`. Each list is the one
    `children_of` / `parents_of` answers for that account.
    """
    parent_pairs = {
        parent_id: _parent_side_pairs(parent_id, table=table, active_only=True)
        for parent_id in dict.fromkeys(parent_ids)
        if parent_id
    }
    student_pairs = {
        student_id: [
            (str(row.get("parent_id") or ""), student_id)
            for row in parent_link_repo.list_links_for_student(student_id, table=table)
            if row.get("status") == parent_link_repo.STATUS_ACTIVE
        ]
        for student_id in dict.fromkeys(student_ids)
        if student_id
    }
    every_pair = [
        pair
        for pairs in (*parent_pairs.values(), *student_pairs.values())
        for pair in pairs
    ]
    read = _read_pairs(every_pair, table=table, also=also)

    def verdict_of(parent_id: str, student_id: str) -> Verdict:
        return read.verdict(parent_id, student_id, table=table)

    def current(pairs: list[tuple[str, str]]) -> list[Verdict]:
        return [
            verdict
            for verdict in _judged(pairs, table=table, verdict_of=verdict_of)
            if verdict.is_current
        ]

    return CurrentRelationships(
        children={parent_id: current(pairs) for parent_id, pairs in parent_pairs.items()},
        parents={student_id: current(pairs) for student_id, pairs in student_pairs.items()},
        profiles={
            pk.removeprefix("USER#"): row
            for (pk, sk), row in read.rows.items()
            if sk == "PROFILE" and pk.startswith("USER#")
        },
    )


def _parent_side_pairs(
    parent_id: str, *, table: Any | None, active_only: bool = False
) -> list[tuple[str, str]]:
    return [
        (parent_id, str(row.get("student_id") or ""))
        for row in parent_link_repo.list_links_for_parent(parent_id, table=table)
        if not active_only or row.get("status") == parent_link_repo.STATUS_ACTIVE
    ]


def children_of(parent_id: str, *, table: Any | None = None) -> list[Verdict]:
    """Every student this parent is currently in a relationship with.

    A listed side that is not active cannot be current, so it is not judged:
    a parent's pending and refused requests cost the list nothing.
    """
    if not parent_id:
        return []
    pairs = _parent_side_pairs(parent_id, table=table, active_only=True)
    return [verdict for verdict in _judged(pairs, table=table) if verdict.is_current]


def parents_of(student_id: str, *, table: Any | None = None) -> list[Verdict]:
    """Every parent currently in a relationship with this student."""
    if not student_id:
        return []
    pairs = [
        (str(row.get("parent_id") or ""), student_id)
        for row in parent_link_repo.list_links_for_student(student_id, table=table)
        if row.get("status") == parent_link_repo.STATUS_ACTIVE
    ]
    return [verdict for verdict in _judged(pairs, table=table) if verdict.is_current]


def known_children_of(parent_id: str, *, table: Any | None = None) -> list[Verdict]:
    """Every pair the parent's side stores, current or not, each judged.

    For the administrator's view of an account, which has to show a
    relationship that is no longer current in order to close it.
    """
    if not parent_id:
        return []
    return [
        verdict
        for verdict in _judged(_parent_side_pairs(parent_id, table=table), table=table)
        if verdict.is_known
    ]


def candidate_pairs(*, table: Any | None = None) -> list[tuple[str, str]]:
    """Every (parent, student) pair whose parent side says active, unjudged.

    Candidates, not relationships: a job that runs over every family lists
    them here and asks `judge` about each before acting on one. The parents
    come from the account listing, then each parent's own `CHILD#` rows: a
    pair whose parent account is not listed as a parent could never be judged
    current, so it is no candidate either.
    """
    target = table or db_table.table()
    parent_ids = [
        str(row.get("user_id") or "")
        for row in db_table.rows(
            "query",
            table=target,
            key=user_repo.ACCOUNT_LIST_INDEX_KEY,
            **user_repo.listed_profiles_request(Attr("role").eq(ROLE_PARENT)),
        )
    ]
    pairs: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for listed in dict.fromkeys(parent_ids):
        if not listed:
            continue
        # Every page of the parent's side, as the scan read every page.
        for row in db_table.rows(
            "query",
            table=target,
            KeyConditionExpression=Key("PK").eq(f"PARENT#{listed}")
            & Key("SK").begins_with("CHILD#"),
            FilterExpression=Attr("entity_type").eq(SOURCE_LINK)
            & Attr("status").eq(parent_link_repo.STATUS_ACTIVE),
        ):
            parent_id = row.get("parent_id")
            student_id = row.get("student_id")
            if not isinstance(parent_id, str) or not isinstance(student_id, str):
                continue
            if (parent_id, student_id) not in seen:
                seen.add((parent_id, student_id))
                pairs.append((parent_id, student_id))
    return pairs


# --- Closing a relationship ---------------------------------------------------


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _stored_sides(
    parent_id: str, student_id: str, *, table: Any | None
) -> tuple[Mapping[str, Any] | None, Mapping[str, Any] | None]:
    """The parent's and the student's side of the pair, each None unless it is about it."""
    forward = parent_link_repo.get_parent_side_link(parent_id, student_id, table=table)
    reverse = parent_link_repo.get_student_side_link(student_id, parent_id, table=table)
    return (
        forward if _about_pair(forward, parent_id, student_id) else None,
        reverse if _about_pair(reverse, parent_id, student_id) else None,
    )


def _is_open(*sides: Mapping[str, Any] | None) -> bool:
    return any(side and side.get("status") == parent_link_repo.STATUS_ACTIVE for side in sides)


def open_link(
    parent_id: str, student_id: str, *, table: Any | None = None
) -> Verdict | None:
    """The link `revoke` would close, or None when it has nothing to close.

    Known, never current: an open link may still name an account that is no
    longer usable. Ask `judge` whether it grants anything.
    """
    if not parent_id or not student_id:
        return None
    forward, reverse = _stored_sides(parent_id, student_id, table=table)
    stored = forward or reverse
    if stored is None or not _is_open(forward, reverse):
        return None
    return _verdict_from_rows(Standing.KNOWN, parent_id, student_id, stored)


def revoke(
    parent_id: str,
    student_id: str,
    *,
    actor_id: str,
    now: str | None = None,
    table: Any | None = None,
) -> Verdict | None:
    """Close both sides of a link in one transaction.

    Only a link is closed here; a pair with no open side has nothing to revoke
    and answers `None`. A link whose account is no longer usable, but whose rows
    are still active, is closed all the same: that is exactly the relationship
    an administrator has to be able to end. Each side is conditioned on the
    status and version that was read, so a racer on either side refuses the
    whole write with `parent_link_repo.ParentLinkConflict` and nothing commits.
    """
    if not parent_id or not student_id:
        return None
    forward, reverse = _stored_sides(parent_id, student_id, table=table)
    if not _is_open(forward, reverse):
        return None
    closed = parent_link_repo.close_link(
        parent_id=parent_id,
        student_id=student_id,
        parent_side=forward,
        student_side=reverse,
        updated_by=actor_id,
        link_updated_at=now or _now(),
        table=table,
    )
    return _verdict_from_rows(Standing.KNOWN, parent_id, student_id, closed)


# --- Where a parent's copy of a report may go ----------------------------------

RECIPIENT_RELATIONSHIP_REVOKED: Final = "relationship_revoked"
RECIPIENT_MISSING: Final = "recipient_missing"


@dataclass(frozen=True)
class ParentRecipient:
    """Where a parent's copy of a child's report may go right now.

    Exactly one of `email` and `refusal` is set. The two refusals are kept
    apart because they call for different people: a relationship that ended
    is correct as it is, a current parent with no address needs fixing.
    """

    email: str | None = None
    refusal: str | None = None


def current_parent_recipient(parent_id: str, student_id: str) -> ParentRecipient:
    """Judge the relationship now and read the parent's address from their profile.

    Called at the moment of sending, never earlier: anything stored alongside
    the report says who was entitled when it was written, not who is now.
    """
    if not judge(parent_id, student_id).is_current:
        return ParentRecipient(refusal=RECIPIENT_RELATIONSHIP_REVOKED)
    parent = user_repo.get_user(parent_id) or {}
    email = str(parent.get("email") or "").strip()
    if not email:
        return ParentRecipient(refusal=RECIPIENT_MISSING)
    return ParentRecipient(email=email)

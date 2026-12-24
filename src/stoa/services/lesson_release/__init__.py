"""Which version of a lesson students read: putting one live, taking it offline (#784).

A lesson's pointer names its live version; students read the lesson and exercise
rows written from that version. The two cannot be written at once, so a release is
several writes in a fixed order: the pointer (with the release's manifest), the
rows, the record (the version's state, the audit entry, the analytics), and last
the mark that it is finished. The entry points:

- `go_live` makes a version the live one, by publish or by rollback;
- `go_offline` leaves the lesson without a live version;
- `current` is what is live now, and whether its release was finished;
  `shown_state` is the state to show for any version beside the live one, and
  `rollback_refusal` and `finish_refusal` why a version could not be rolled back
  to, or its cut-off release finished.

What a caller can rely on:

- **The pointer decides, and the same call again finishes the job.** A repeat is
  recognised before anything else is checked: the first attempt may already have
  changed what those checks read. Repeating a finished release changes nothing
  and records nothing. A pointer written before releases were marked counts as
  finished.
- **The latest release wins.** Every write of a release holds only while the
  pointer still names that release, so a slow one cannot write over the one that
  replaced it. Overtaken, it stops; the later release writes all the rows.
- **One release, one manifest, one audit entry.** The manifest keeps who started
  it; the audit entry names who finished it, or replaced it unfinished. Every
  refusal is audited too, except a version that does not exist.
- **Going live stores `published`** on the version, whichever way it went live.
  Whether it is live is still only the pointer's to say.

Who may release, and whether the content is fit to, is `curriculum_ops_service`'s.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal
from uuid import uuid4

from stoa.db.repositories import curriculum_ops_repo
from stoa.rule_violation import RuleViolation
from stoa.services import curriculum_analytics_service, curriculum_cache
from stoa.services.curriculum_errors import CurriculumErrorCode

__all__ = [
    "Actor",
    "Current",
    "Offline",
    "Release",
    "current",
    "finish_refusal",
    "go_live",
    "go_offline",
    "rollback_refusal",
    "shown_state",
]

type Operation = Literal["publish", "rollback"]
type _Row = dict[str, Any]

# The stored states a version may go live from.
_RELEASABLE: dict[str, frozenset[str]] = {
    "publish": frozenset({"approved"}),
    "rollback": frozenset({"approved", "published", "superseded", "archived"}),
}
_NOT_RELEASABLE = {
    "publish": CurriculumErrorCode.NOT_APPROVED,
    "rollback": CurriculumErrorCode.ROLLBACK_TARGET_NOT_PUBLISHABLE,
}
# How often a release starts over because another one of the same lesson, which left
# the same version live, came in between.
_START_ATTEMPTS = 3


@dataclass(frozen=True, slots=True)
class Actor:
    """Who releases, as the manifest and the audit trail name them."""

    id: str
    role: str | None
    capabilities: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Release:
    """A version that is live. `changed` is False when it already was, finished."""

    version: _Row
    manifest: _Row
    pointer: _Row
    changed: bool


@dataclass(frozen=True, slots=True)
class Offline:
    """A lesson that is offline. `changed` is False when it already was, finished."""

    withdrawn_version_id: str
    removed_exercises: int
    changed: bool


@dataclass(frozen=True, slots=True)
class Current:
    """A lesson's live version, as its pointer has it."""

    public_id: str
    pointer: _Row

    @property
    def version_id(self) -> str | None:
        """The live version; None for a lesson never published or taken offline."""
        return _text(self.pointer.get("published_version_id"))

    @property
    def withdrawn_version_id(self) -> str | None:
        """The version that was live when the lesson went offline, while it is."""
        return _text(self.pointer.get("withdrawn_version_id")) if self.version_id is None else None

    @property
    def finished(self) -> bool:
        """Whether the rows students read were written, or removed, to the end."""
        return self.pointer.get("unfinished_release") is None

    @property
    def unmarked(self) -> bool:
        """Whether an unfinished release was replaced by one that left no mark.

        Code from before `lesson_release` moves the pointer and leaves the earlier
        mark on it, during a deployment or after one is taken back. The mark then
        says nothing about the version the pointer names, and cannot finish it."""
        mark = self.pointer.get("unfinished_release")
        if mark is None:
            return False
        if self.version_id is None:
            return not curriculum_ops_repo.is_withdrawal_id(str(mark))
        return mark != self.pointer.get("manifest_id")

    def manifest(self) -> _Row:
        """The live release's manifest, read now; empty when nothing is live."""
        manifest_id = _text(self.pointer.get("manifest_id"))
        if self.version_id is None or manifest_id is None:
            return {}
        return curriculum_ops_repo.get_manifest(self.public_id, manifest_id) or {}

    def replaced_version_id(self) -> str | None:
        """The version that was live before this one, None when nothing was."""
        return _text(self.manifest().get("previous_published_version_id"))


def current(public_id: str) -> Current:
    return Current(public_id, curriculum_ops_repo.get_pointer(public_id) or {})


def shown_state(version: _Row, live_version_id: str | None) -> Any:
    """The state to show for a version of a lesson whose live version is given (#111).

    Read against the pointer rather than stored: the live version is `published`,
    and one that was published and has since been replaced is `superseded`."""
    stored = version.get("state")
    # A lesson without a live version has nothing to be replaced by.
    if live_version_id is None:
        return stored
    if version.get("version_id") == live_version_id:
        return "published"
    if stored == "published":
        return "superseded"
    return stored


def rollback_refusal(version: _Row) -> CurriculumErrorCode | None:
    """Why this version could not be put live again now, for a dry run."""
    return _refusal(version, "rollback")


def finish_refusal(version: _Row) -> CurriculumErrorCode | None:
    """Why a cut-off release of this version could not be finished now, for a dry run."""
    return _ids_taken(version)


def go_live(
    public_id: str,
    version_id: str,
    actor: Actor,
    *,
    operation: Operation,
    expected_live_version_id: str | None,
    reason: str | None,
    check: Callable[[_Row], None] | None = None,
) -> Release:
    """Make this version the one students read, or finish doing so.

    `expected_live_version_id` is the version the caller saw live, None for none:
    refused `stale_pointer` when another is. `check` is the caller's own test of
    the version's content; it raises `RuleViolation` to refuse, and is not asked
    about a release that has already started."""
    version = _version(public_id, version_id)
    now_live = current(public_id)
    if now_live.version_id == version_id:
        return _repeated(now_live, version, actor)
    if now_live.withdrawn_version_id == version_id:
        # Its withdrawal may have been cut off before this was stored.
        version = {**version, "state": "archived"}

    def refused(code: CurriculumErrorCode) -> None:
        _audit_refusal(public_id, actor, operation, version, code)

    code = _refusal(version, operation)
    if code is not None:
        refused(code)
        raise RuleViolation(code, internal_detail=f"state={version.get('state')}")
    if check is not None:
        try:
            check(version)
        except RuleViolation as violation:
            refused(violation.code)
            raise
    for _ in range(_START_ATTEMPTS):
        if now_live.version_id != expected_live_version_id:
            break
        _record_replaced(now_live, actor)
        if now_live.withdrawn_version_id == version_id:
            version = {**version, "state": "archived"}
        manifest = _manifest(
            public_id, version, actor, operation, expected_live_version_id, reason
        )
        try:
            curriculum_ops_repo.start_release(manifest, seen=now_live.pointer)
        except curriculum_ops_repo.StalePointerError:
            now_live = current(public_id)
            if now_live.version_id == version_id:
                # The same release, sent twice at once: the other one got there first.
                return _repeated(now_live, version, actor)
            continue
        return _finish_live(public_id, version, manifest, actor)
    refused(CurriculumErrorCode.STALE_POINTER)
    raise RuleViolation(CurriculumErrorCode.STALE_POINTER)


def go_offline(
    public_id: str, actor: Actor, *, expected_live_version_id: str, reason: str
) -> Offline:
    """Leave the lesson without a live version, or finish doing so.

    Students no longer see it or its exercises, and the exercise ids are free.
    Refused while the lesson has active assignments."""
    now_live = current(public_id)
    if now_live.withdrawn_version_id == expected_live_version_id:
        return _repeated_offline(now_live, actor, reason)

    def refused(code: CurriculumErrorCode) -> RuleViolation:
        _audit_refusal(public_id, actor, "withdraw", version, code)
        return RuleViolation(code)

    if now_live.version_id != expected_live_version_id:
        version = {
            "version_id": expected_live_version_id,
            **(curriculum_ops_repo.get_version(public_id, expected_live_version_id) or {}),
        }
        raise refused(CurriculumErrorCode.STALE_POINTER)
    # Read before the pointer moves: without the version, nothing could finish it.
    version = _version(public_id, expected_live_version_id)
    if curriculum_ops_repo.list_active_assignment_refs(public_id):
        raise refused(CurriculumErrorCode.ACTIVE_ASSIGNMENTS_BLOCK_ARCHIVE)
    for _ in range(_START_ATTEMPTS):
        if now_live.version_id != expected_live_version_id:
            break
        _record_replaced(now_live, actor)
        withdrawal_id = curriculum_ops_repo.new_withdrawal_id()
        try:
            curriculum_ops_repo.start_withdrawal(
                public_id=public_id,
                version_id=expected_live_version_id,
                withdrawal_id=withdrawal_id,
                seen=now_live.pointer,
                actor_id=actor.id,
                updated_at=_now(),
                reason=reason,
            )
        except curriculum_ops_repo.StalePointerError:
            now_live = current(public_id)
            if now_live.withdrawn_version_id == expected_live_version_id:
                # The same withdrawal, sent twice at once.
                return _repeated_offline(now_live, actor, reason)
            continue
        return _finish_offline(public_id, expected_live_version_id, withdrawal_id, actor, reason)
    raise refused(CurriculumErrorCode.STALE_POINTER)


# -- finishing --------------------------------------------------------------------------


def _repeated(now_live: Current, version: _Row, actor: Actor) -> Release:
    manifest = now_live.manifest() or {"manifest_id": now_live.pointer.get("manifest_id")}
    if now_live.finished:
        return Release(version, manifest, now_live.pointer, changed=False)
    if now_live.unmarked:
        # Nothing to go on with, so the version is released once more.
        operation: Operation = "rollback" if manifest.get("operation") == "rollback" else "publish"
        manifest = _manifest(
            now_live.public_id,
            version,
            actor,
            operation,
            _text(manifest.get("previous_published_version_id")),
            _text(manifest.get("reason")),
        )
        try:
            curriculum_ops_repo.start_release(manifest, seen=now_live.pointer)
        except curriculum_ops_repo.StalePointerError as exc:
            code = CurriculumErrorCode.STALE_POINTER
            _audit_refusal(now_live.public_id, actor, operation, version, code)
            raise RuleViolation(code) from exc
    return _finish_live(now_live.public_id, version, manifest, actor)


def _finish_live(public_id: str, version: _Row, manifest: _Row, actor: Actor) -> Release:
    """Everything after the pointer moved; every step can be done again."""
    release_id = str(manifest["manifest_id"])
    try:
        curriculum_ops_repo.put_published_projection(version, manifest)
        _store_published(version, manifest, actor)
    except curriculum_ops_repo.ReleaseOvertakenError:
        pass  # Whoever replaced it recorded it, and writes the rows.
    except curriculum_ops_repo.ExerciseIdConflictError as exc:
        # Another lesson took an id after the check. The pointer has moved, so the
        # release stays unfinished until a repeat succeeds or another replaces it.
        code = CurriculumErrorCode.EXERCISE_ID_CONFLICT
        _audit_refusal(public_id, actor, str(manifest.get("operation") or "publish"), version, code)
        raise RuleViolation(code) from exc
    finally:
        curriculum_cache.touch_catalog_stamp()
    _record_live(public_id, version, manifest, actor)
    curriculum_ops_repo.finish_release(public_id, release_id)
    pointer = {
        "public_id": public_id,
        "published_version_id": version["version_id"],
        "manifest_id": release_id,
        "updated_at": manifest.get("created_at"),
    }
    return Release(_version(public_id, version["version_id"]), manifest, pointer, changed=True)


def _repeated_offline(now_live: Current, actor: Actor, reason: str) -> Offline:
    version_id = str(now_live.withdrawn_version_id)
    if now_live.finished:
        return Offline(version_id, 0, changed=False)
    public_id = now_live.public_id
    withdrawal_id = str(now_live.pointer["unfinished_release"])
    if now_live.unmarked:
        # As in `_repeated`: the lesson is taken offline once more.
        withdrawal_id = curriculum_ops_repo.new_withdrawal_id()
        try:
            curriculum_ops_repo.start_withdrawal(
                public_id=public_id,
                version_id=version_id,
                withdrawal_id=withdrawal_id,
                seen=now_live.pointer,
                actor_id=actor.id,
                updated_at=_now(),
                reason=reason,
            )
        except curriculum_ops_repo.StalePointerError as exc:
            code = CurriculumErrorCode.STALE_POINTER
            _audit_refusal(public_id, actor, "withdraw", _version(public_id, version_id), code)
            raise RuleViolation(code) from exc
    else:
        reason = _text(now_live.pointer.get("withdrawal_reason")) or reason
    return _finish_offline(public_id, version_id, withdrawal_id, actor, reason)


def _finish_offline(
    public_id: str, version_id: str, withdrawal_id: str, actor: Actor, reason: str
) -> Offline:
    version, removed = _version(public_id, version_id), 0
    try:
        removed = curriculum_ops_repo.remove_published_projection(public_id, withdrawal_id)
        _store_archived(version, withdrawal_id, reason, actor)
    except curriculum_ops_repo.ReleaseOvertakenError:
        pass  # As in `_finish_live`.
    finally:
        curriculum_cache.touch_catalog_stamp()
    _record_offline(public_id, version, withdrawal_id, actor, reason)
    curriculum_ops_repo.finish_release(public_id, withdrawal_id)
    return Offline(version_id, removed, changed=True)


def _record_replaced(replaced: Current, actor: Actor) -> None:
    """Record the unfinished release or withdrawal this one is about to replace.

    It moved the pointer, so it happened, and once replaced it can write nothing
    more: its version gets its state and it gets its audit entry here. Its rows need
    nothing, the new release writes its own. The new one starts only if the pointer
    is still as read here, so no release is replaced without this."""
    if replaced.finished or replaced.unmarked:
        return
    public_id = replaced.public_id
    version_id = replaced.version_id or replaced.withdrawn_version_id
    version = curriculum_ops_repo.get_version(public_id, version_id) if version_id else None
    if version is None:
        return
    try:
        if replaced.version_id is None:
            withdrawal_id = str(replaced.pointer["unfinished_release"])
            reason = _text(replaced.pointer.get("withdrawal_reason"))
            _store_archived(version, withdrawal_id, reason, actor)
            _record_offline(public_id, version, withdrawal_id, actor, reason)
        elif manifest := replaced.manifest():
            _store_published(version, manifest, actor)
            _record_live(public_id, version, manifest, actor)
    except curriculum_ops_repo.ReleaseOvertakenError:
        pass  # Replaced already: that release recorded it, and this one is stale.


def _store_published(version: _Row, manifest: _Row, actor: Actor) -> None:
    fields = {"state": "published", "published_at": manifest.get("created_at")}
    _store_state(version, fields, str(manifest["manifest_id"]), actor)


def _store_archived(version: _Row, withdrawal_id: str, reason: str | None, actor: Actor) -> None:
    fields = {"state": "archived", "archive_reason": reason}
    _store_state(version, fields, withdrawal_id, actor)


def _store_state(version: _Row, fields: _Row, release_id: str, actor: Actor) -> None:
    """Store on the version what its release makes of it, while that is the latest."""
    if all(version.get(name) == value for name, value in fields.items()):
        return  # an earlier attempt got this far
    updated = {**version, **fields, "updated_by": actor.id, "updated_at": _now()}
    if fields["state"] == "published":
        updated.pop("archive_reason", None)
    curriculum_ops_repo.put_released_version(updated, release_id)


# -- records ----------------------------------------------------------------------------


def _manifest(
    public_id: str,
    version: _Row,
    actor: Actor,
    operation: Operation,
    replaces: str | None,
    reason: str | None,
) -> _Row:
    return {
        "manifest_id": f"manifest_{uuid4().hex}",
        "public_id": public_id,
        "operation": operation,
        "lesson_version_id": version["version_id"],
        "exercise_version_ids": [
            {
                "exercise_id": item["exercise_id"],
                "version_id": version["version_id"],
                "order": item["order"],
            }
            for item in version.get("exercises") or []
        ],
        "previous_published_version_id": replaces,
        # What the version was before: a repeat finds it already `published`.
        "from_state": version.get("state"),
        "created_by": actor.id,
        "created_at": _now(),
        "reason": reason,
    }


def _record_live(public_id: str, version: _Row, manifest: _Row, actor: Actor) -> None:
    _record(
        public_id,
        str(manifest["manifest_id"]),
        actor,
        version,
        operation=str(manifest.get("operation") or "publish"),
        signal="publish",
        states=(_text(manifest.get("from_state")) or version.get("state"), "published"),
        reason=_text(manifest.get("reason")),
    )


def _record_offline(
    public_id: str, version: _Row, withdrawal_id: str, actor: Actor, reason: str | None
) -> None:
    _record(
        public_id,
        withdrawal_id,
        actor,
        version,
        operation="withdraw",
        signal="withdraw",
        states=("published", "archived"),
        reason=reason,
    )


def _record(
    public_id: str,
    release_id: str,
    actor: Actor,
    version: _Row,
    *,
    operation: str,
    signal: str,
    states: tuple[str | None, str],
    reason: str | None,
) -> None:
    """The release's audit entry, once, and with it the analytics.

    The entry's id comes from the release, so a repeat finds it there. The counter
    behind the analytics cannot be written once, so it follows a new entry only:
    cut off in between, a release is missing from it rather than counted twice."""
    event = _event(
        public_id, f"event_{release_id}", actor, operation, version["version_id"], states, reason
    )
    if curriculum_ops_repo.append_audit_event_once(public_id, event):
        curriculum_analytics_service.record_publish_event(version, operation=signal)


def _audit_refusal(
    public_id: str, actor: Actor, operation: str, version: _Row, code: Any
) -> None:
    state = version.get("state")
    event = _event(
        public_id,
        f"event_{uuid4().hex}",
        actor,
        f"{operation}_refused",
        version["version_id"],
        (state, state),
        str(code.value),
    )
    curriculum_ops_repo.append_audit_event(public_id, event)


def _event(
    public_id: str,
    event_id: str,
    actor: Actor,
    operation: str,
    version_id: str,
    states: tuple[str | None, str | None],
    reason: str | None,
) -> _Row:
    return {
        "event_id": event_id,
        "public_id": public_id,
        "version_id": version_id,
        "operation": operation,
        "from_state": states[0],
        "to_state": states[1],
        "reason": reason,
        "actor_id": actor.id,
        "actor_role": actor.role,
        "actor_capabilities": list(actor.capabilities),
        "created_at": _now(),
    }


# -- reading ----------------------------------------------------------------------------


def _refusal(version: _Row, operation: Operation) -> CurriculumErrorCode | None:
    if version.get("state") not in _RELEASABLE[operation]:
        return _NOT_RELEASABLE[operation]
    return _ids_taken(version)


def _ids_taken(version: _Row) -> CurriculumErrorCode | None:
    try:
        curriculum_ops_repo.assert_exercise_ids_available(version)
    except curriculum_ops_repo.ExerciseIdConflictError:
        return CurriculumErrorCode.EXERCISE_ID_CONFLICT
    return None


def _version(public_id: str, version_id: str) -> _Row:
    version = curriculum_ops_repo.get_version(public_id, version_id)
    if not version:
        raise RuleViolation(CurriculumErrorCode.CURRICULUM_VERSION_NOT_FOUND)
    return version


def _text(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _now() -> str:
    return datetime.now(UTC).isoformat()

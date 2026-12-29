"""Explanations: how they are imported, published and withdrawn, and what a student reads (#814).

An explanation teaches one knowledge point (`explanation_content` says what it
holds). It goes the way lessons go, in three steps an operator runs:

1. **Dry run** (`dry_run_import`): a manifest of explanation documents is
   checked and each row says what an import would do - `create` (the unit has
   no version yet), `update` (a new version), `skip` (the same content as the
   newest version) or `error` (a shape the content rules refuse, or a unit that
   is on no constellation zone of the star map) - and which languages it lacks.
2. **Import** (`apply_import`): with the dry run's import id and confirmation
   code, the new versions are written as drafts. Drafts may lack languages.
   Nothing a student reads changes.
3. **Publish** (`publish_import`): the import's drafts become what students
   read, unit by unit. A draft missing anything in any of the four languages is
   refused, naming what is missing; a publish that would replace what students
   read now must name those units (`confirm_replacements`), as lessons do.

**Withdraw** (`withdraw`) takes a published explanation away; its drafts stay.

Students read only what is published: the table of contents
(`table_of_contents`, book = subject, chapter = constellation zone, section =
knowledge point, in the star map's order), one explanation (`explanation`),
and they may record that they read one (`mark_read`). Reading is never
evidence of learning (stoasystem/stoa-frontend ADR 0004): the read row is
read by nothing but these two reads - no star lights, no recommendation moves.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
import hashlib
import json
import logging
from typing import Any
from uuid import uuid4

from stoa.db.repositories import explanation_repo
from stoa.services import constellation_zones, curriculum_names, curriculum_service
from stoa.services import explanation_content


logger = logging.getLogger(__name__)

#: The most explanations one manifest carries.
MAX_IMPORT_ROWS = 100
#: The largest document one explanation may be, as compact JSON. An item holds
#: at most 400 KB; this leaves room for the rest of the row.
MAX_DOCUMENT_CHARS = 300_000
#: How much of an explanation's words Ask is given: the part, and the whole.
MAX_ASK_PART_CHARS = 2500
MAX_ASK_TEXT_CHARS = 4500


@dataclass
class Refused(Exception):
    """A request the rules decline. `message` names units and fields, never content."""

    code: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        return self.message


# -- dry run and import -----------------------------------------------------------------


def dry_run_import(manifest: Mapping[str, Any]) -> dict[str, Any]:
    """What importing `manifest` would do, row by row; writes nothing."""
    documents = _documents(manifest)
    rows = _analysed(documents)
    summary = _summary(rows)
    return {
        "importId": _import_id(manifest),
        "confirmationCode": _confirmation_code(manifest),
        "summary": summary,
        "rows": rows,
        "importReady": summary["errors"] == 0,
    }


def apply_import(
    import_id: str, confirmation_code: str, manifest: Mapping[str, Any]
) -> dict[str, Any]:
    """Write the manifest's new versions as drafts, as the dry run said."""
    if import_id != _import_id(manifest) or confirmation_code != _confirmation_code(manifest):
        raise Refused(
            "confirmation_mismatch",
            "importId or confirmationCode is not the one the dry run gave for this manifest.",
        )
    existing = explanation_repo.get_import(import_id)
    if existing:
        return {**_import_response(existing), "idempotent": True}
    preview = dry_run_import(manifest)
    if not preview["importReady"]:
        raise Refused(
            "import_not_ready",
            f"{preview['summary']['errors']} row(s) have errors; run the dry run and fix them.",
            {"rows": [row for row in preview["rows"] if row["action"] == "error"]},
        )
    now = _now()
    stamp = datetime.fromisoformat(now).strftime("%Y%m%dT%H%M%S%fZ")
    documents = {document["unitId"]: document for document in _documents(manifest)}
    versions: list[dict[str, Any]] = []
    written: list[dict[str, Any]] = []
    for row in preview["rows"]:
        version_id = row.get("versionId")
        if row["action"] in ("create", "update"):
            document = documents[row["unitId"]]
            digest = explanation_content.content_hash(document)
            version_id = f"{stamp}-{digest[:10]}"
            versions.append(
                explanation_repo.version_item(
                    unit_id=row["unitId"],
                    version_id=version_id,
                    subject_id=row["subjectId"],
                    zone_id=row["zoneId"],
                    form=row["form"],
                    document=document,
                    content_hash=digest,
                    import_id=import_id,
                    created_at=now,
                )
            )
        written.append({"unitId": row["unitId"], "versionId": version_id, "action": row["action"]})
    evidence = {
        "import_id": import_id,
        "rows": written,
        "summary": preview["summary"],
        "applied_at": now,
        "operator_note": _note(manifest),
    }
    explanation_repo.write_import(versions, evidence)
    return {**_import_response(evidence), "idempotent": False}


def get_import(import_id: str) -> dict[str, Any]:
    evidence = explanation_repo.get_import(import_id)
    if not evidence:
        raise Refused("import_not_found", f"There is no explanation import {import_id}.")
    return _import_response(evidence)


def _documents(manifest: Mapping[str, Any]) -> list[Any]:
    documents = manifest.get("explanations") if isinstance(manifest, Mapping) else None
    if not isinstance(documents, list) or not documents:
        raise Refused("invalid_manifest", "The manifest needs a non-empty `explanations` list.")
    if len(documents) > MAX_IMPORT_ROWS:
        raise Refused(
            "invalid_manifest", f"One manifest carries at most {MAX_IMPORT_ROWS} explanations."
        )
    return documents


def _analysed(documents: Sequence[Any]) -> list[dict[str, Any]]:
    zone_of = constellation_zones.zone_of_unit()
    subject_of = {zone["id"]: zone["subjectId"] for zone in constellation_zones.zones()}
    seen: set[str] = set()
    rows: list[dict[str, Any]] = []
    for index, document in enumerate(documents):
        issues = explanation_content.issues(document)
        unit_id = document.get("unitId") if isinstance(document, Mapping) else None
        unit_id = unit_id if isinstance(unit_id, str) else ""
        zone_id = zone_of.get(unit_id)
        if unit_id and zone_id is None:
            issues.append({"field": "unitId", "code": "not_on_a_constellation_zone"})
        if unit_id and unit_id in seen:
            issues.append({"field": "unitId", "code": "repeated_in_manifest"})
        seen.add(unit_id)
        if not issues and len(_compact(document)) > MAX_DOCUMENT_CHARS:
            issues.append({"field": "", "code": "too_large"})
        row: dict[str, Any] = {
            "row": index + 1,
            "unitId": unit_id or None,
            "zoneId": zone_id,
            "subjectId": subject_of.get(zone_id) if zone_id else None,
        }
        if issues:
            rows.append({**row, "action": "error", "issues": issues})
            continue
        digest = explanation_content.content_hash(document)
        versions = explanation_repo.list_versions(unit_id)
        newest = versions[-1] if versions else None
        live = explanation_repo.get_published(unit_id, consistent=True)
        if newest and newest.get("content_hash") == digest:
            action, version_id = "skip", newest["version_id"]
        else:
            action, version_id = ("update" if versions else "create"), None
        rows.append(
            {
                **row,
                "action": action,
                "versionId": version_id,
                "form": document["form"],
                "liveVersionId": live["version_id"] if live else None,
                "hasVideo": explanation_content.has_video(document),
                "missingLocales": explanation_content.missing_locales(document),
                "issues": [],
                "warnings": explanation_content.warnings(document),
            }
        )
    return rows


def _summary(rows: Iterable[Mapping[str, Any]]) -> dict[str, int]:
    counts = {"create": 0, "update": 0, "skip": 0, "errors": 0, "incomplete": 0}
    for row in rows:
        action = row["action"]
        counts["errors" if action == "error" else action] += 1
        if row.get("missingLocales"):
            counts["incomplete"] += 1
    return counts


def _import_response(evidence: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "importId": evidence["import_id"],
        "appliedAt": evidence.get("applied_at"),
        "summary": evidence.get("summary"),
        "rows": list(evidence.get("rows") or []),
    }


# -- publishing -------------------------------------------------------------------------


def publish_plan(
    import_id: str,
    *,
    only_unit_ids: Sequence[str] | None = None,
    exclude_unit_ids: Sequence[str] = (),
) -> dict[str, Any]:
    """What publishing the import's drafts would do now; writes nothing.

    `toPublish` would go live; `blocked` lacks something in a language and would
    be refused, with what it lacks; `replacements` would replace what students
    read now; `alreadyLive` are live as they are.
    """
    evidence = explanation_repo.get_import(import_id)
    if not evidence:
        raise Refused("import_not_found", f"There is no explanation import {import_id}.")
    wanted = None if only_unit_ids is None else set(only_unit_ids)
    left_out = set(exclude_unit_ids)
    to_publish: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    already: list[str] = []
    for row in evidence.get("rows") or []:
        unit_id, version_id = row.get("unitId"), row.get("versionId")
        if not unit_id or not version_id:
            continue
        if (wanted is not None and unit_id not in wanted) or unit_id in left_out:
            continue
        version = explanation_repo.get_version(unit_id, version_id)
        if version is None:
            continue
        live = explanation_repo.get_published(unit_id, consistent=True)
        live_id = live["version_id"] if live else None
        if live_id == version_id:
            already.append(unit_id)
            continue
        missing = explanation_content.missing_locales(version["document"])
        entry = {"unitId": unit_id, "versionId": version_id, "liveVersionId": live_id}
        if missing:
            blocked.append({**entry, "missingLocales": missing})
        else:
            to_publish.append(entry)
    unknown = sorted((wanted or set()) - {row.get("unitId") for row in evidence.get("rows") or []})
    plan = {
        "importId": import_id,
        "toPublish": to_publish,
        "blocked": blocked,
        "replacements": [entry["unitId"] for entry in to_publish if entry["liveVersionId"]],
        "alreadyLive": already,
        "notInImport": unknown,
    }
    plan["confirmationCode"] = _plan_code(plan)
    return plan


def publish_import(
    import_id: str,
    *,
    only_unit_ids: Sequence[str] | None = None,
    exclude_unit_ids: Sequence[str] = (),
    confirmation_code: str,
    confirm_replacements: Sequence[str] = (),
    reason: str = "",
) -> dict[str, Any]:
    """Publish the import's drafts as the plan the person agreed to said."""
    plan = publish_plan(import_id, only_unit_ids=only_unit_ids, exclude_unit_ids=exclude_unit_ids)
    if plan["blocked"]:
        raise Refused(
            "missing_locales",
            "Not published: "
            + "; ".join(_missing_sentence(entry) for entry in plan["blocked"])
            + ". Add what is missing and import again, or leave these units out.",
            {"blocked": plan["blocked"]},
        )
    if confirmation_code != plan["confirmationCode"]:
        raise Refused(
            "plan_changed",
            "What would be published changed since the dry run; nothing was published. "
            "Run the dry run again.",
        )
    if sorted(set(confirm_replacements)) != sorted(plan["replacements"]):
        raise Refused(
            "replacements_not_confirmed",
            "confirmReplacements must name exactly the units the dry run listed under "
            f"replacements: {', '.join(plan['replacements']) or 'none'}.",
        )
    published: list[dict[str, Any]] = []
    for entry in plan["toPublish"]:
        version = explanation_repo.get_version(entry["unitId"], entry["versionId"])
        if version is None:
            return _stopped(plan, published, entry, "the draft is gone")
        now = _now()
        try:
            explanation_repo.publish(
                version,
                expected_version_id=entry["liveVersionId"],
                has_video=explanation_content.has_video(version["document"]),
                published_at=now,
                audit=_audit("publish", version["version_id"], entry["liveVersionId"], now, reason)
                | {"import_id": import_id},
            )
        except explanation_repo.PublishConflict:
            return _stopped(plan, published, entry, "another version went live since the dry run")
        except Exception:
            # Whatever else failed, the units already live stay live: say which they are.
            logger.exception("explanation publish stopped at %s", entry["unitId"])
            return _stopped(plan, published, entry, "the table refused the write; try again")
        published.append({"unitId": entry["unitId"], "versionId": entry["versionId"]})
    return {"importId": import_id, "published": published, "stopped": None}


def _stopped(
    plan: Mapping[str, Any],
    published: list[dict[str, Any]],
    entry: Mapping[str, Any],
    why: str,
) -> dict[str, Any]:
    return {
        "importId": plan["importId"],
        "published": published,
        "stopped": {"unitId": entry["unitId"], "reason": why},
    }


def _missing_sentence(entry: Mapping[str, Any]) -> str:
    gaps = ", ".join(
        f"{locale} ({len(fields)} field{'s' if len(fields) != 1 else ''}: {', '.join(fields[:5])}"
        + (", ..." if len(fields) > 5 else "")
        + ")"
        for locale, fields in entry["missingLocales"].items()
    )
    return f"{entry['unitId']} lacks {gaps}"


def withdraw(unit_id: str, *, expected_version_id: str, reason: str) -> dict[str, Any]:
    """Take the published explanation of `unit_id` away; its drafts stay."""
    live = explanation_repo.get_published(unit_id, consistent=True)
    if live is None:
        raise Refused("not_published", f"{unit_id} has no published explanation.")
    if live["version_id"] != expected_version_id:
        raise Refused(
            "stale_version",
            f"The published version of {unit_id} is now {live['version_id']}, not the one the "
            "dry run showed; nothing was changed. Run the dry run again.",
        )
    now = _now()
    try:
        explanation_repo.withdraw(
            unit_id,
            expected_version_id=expected_version_id,
            audit=_audit("withdraw", None, expected_version_id, now, reason),
        )
    except explanation_repo.PublishConflict:
        raise Refused(
            "stale_version",
            f"The published version of {unit_id} changed just now; nothing was changed.",
        ) from None
    return {"unitId": unit_id, "withdrawnVersionId": expected_version_id, "withdrawnAt": now}


def state(unit_id: str, *, audit_limit: int = 10) -> dict[str, Any]:
    """One explanation's versions, what is published and its latest events."""
    live = explanation_repo.get_published(unit_id, consistent=True)
    live_id = live["version_id"] if live else None
    versions = explanation_repo.list_versions(unit_id)
    return {
        "unitId": unit_id,
        "zoneId": constellation_zones.zone_of_unit().get(unit_id),
        "liveVersionId": live_id,
        "publishedAt": live.get("published_at") if live else None,
        "versions": [
            {
                "versionId": version["version_id"],
                "createdAt": version.get("created_at"),
                "importId": version.get("import_id"),
                "form": version.get("form"),
                "hasVideo": explanation_content.has_video(version["document"]),
                "missingLocales": explanation_content.missing_locales(version["document"]),
                "live": version["version_id"] == live_id,
            }
            for version in reversed(versions)
        ],
        "audit": [
            {
                "action": event.get("action"),
                "at": event.get("at"),
                "versionId": event.get("version_id"),
                "previousVersionId": event.get("previous_version_id"),
                "importId": event.get("import_id"),
                "reason": event.get("reason"),
            }
            for event in explanation_repo.list_audit(unit_id, audit_limit)
        ],
    }


def _audit(
    action: str, version_id: str | None, previous: str | None, at: str, reason: str
) -> dict[str, Any]:
    return {
        "event_id": uuid4().hex,
        "action": action,
        "version_id": version_id,
        "previous_version_id": previous,
        "reason": reason.strip() or None,
        "at": at,
    }


# -- what a student reads ---------------------------------------------------------------


def table_of_contents(student_id: str, locale: str) -> dict[str, Any]:
    """Every published explanation, as books, chapters and sections in map order.

    A book is a subject, a chapter a constellation zone, a section a knowledge
    point. Only published explanations are in it; a chapter or book with none
    is not. `read` says whether the student recorded reading it.
    """
    published = {entry["unit_id"]: entry for entry in explanation_repo.list_toc()}
    if not published:
        return {"books": []}
    read = explanation_repo.reads(student_id)
    names = _names(locale)
    books: list[dict[str, Any]] = []
    by_subject: dict[str, dict[str, Any]] = {}
    for zone in constellation_zones.zones():
        sections = [
            _section(published[unit_id], names, read.get(unit_id))
            for unit_id in zone["units"]
            if unit_id in published
        ]
        if not sections:
            continue
        book = by_subject.get(zone["subjectId"])
        if book is None:
            book = {"subjectId": zone["subjectId"], "chapters": []}
            by_subject[zone["subjectId"]] = book
            books.append(book)
        book["chapters"].append(
            {"zoneId": zone["id"], "name": _zone_name(zone, locale), "sections": sections}
        )
    return {"books": books}


def explanation(student_id: str, unit_id: str, locale: str) -> dict[str, Any] | None:
    """The published explanation of `unit_id` in `locale`, or None when none is published."""
    published = explanation_repo.get_published(unit_id)
    if published is None:
        return None
    read_at = explanation_repo.get_read(student_id, unit_id)
    document = published["document"]
    return {
        "unitId": unit_id,
        "subjectId": published.get("subject_id"),
        "zoneId": published.get("zone_id"),
        "name": _names(locale).name(unit_id),
        "form": published.get("form"),
        "versionId": published.get("version_id"),
        "publishedAt": published.get("published_at"),
        "hasVideo": bool(published.get("has_video")),
        "read": read_at is not None,
        "readAt": read_at,
        "parts": explanation_content.localized(document, locale),
    }


def mark_read(student_id: str, unit_id: str) -> dict[str, Any] | None:
    """Record that the student read `unit_id`'s explanation; None if none is published.

    Only the read row is written. It counts for nothing else: not a lesson
    done, not an answer, not a lighting.
    """
    if explanation_repo.get_published(unit_id) is None:
        return None
    stored = explanation_repo.mark_read(student_id, unit_id, at=_now())
    return {"unitId": unit_id, "read": True, "readAt": stored["first_read_at"]}


def ask_context(unit_id: str, part_id: str | None, locale: str) -> dict[str, Any] | None:
    """What Ask is told about the explanation a question is asked from (#814).

    None when `unit_id` has no published explanation or `part_id` names no part
    of it: a student can only ask from what they can read. The words are the
    published ones in `locale`, cut to length; never a video address.
    """
    published = explanation_repo.get_published(unit_id)
    if published is None:
        return None
    document = published["document"]
    part_ids = [part.get("id") for part in document.get("parts") or []]
    if part_id is not None and part_id not in part_ids:
        return None
    context: dict[str, Any] = {
        "unitId": unit_id,
        "unitName": _names(locale).name(unit_id),
        "form": published.get("form"),
        "versionId": published.get("version_id"),
        "partCount": len(part_ids),
        "explanationText": explanation_content.plain_text(document, locale)[:MAX_ASK_TEXT_CHARS],
    }
    if part_id is not None:
        context["partId"] = part_id
        context["partNumber"] = part_ids.index(part_id) + 1
        context["partText"] = explanation_content.plain_text(
            document, locale, part_id=part_id
        )[:MAX_ASK_PART_CHARS]
    return context


def _section(
    entry: Mapping[str, Any], names: curriculum_names.Names, read_at: str | None
) -> dict[str, Any]:
    return {
        "unitId": entry["unit_id"],
        "name": names.name(entry["unit_id"]),
        "form": entry.get("form"),
        "hasVideo": bool(entry.get("has_video")),
        "read": read_at is not None,
        "readAt": read_at or None,
    }


def _names(locale: str) -> curriculum_names.Names:
    try:
        catalog = curriculum_service.list_catalog(locale=locale)
    except Exception:  # noqa: BLE001
        # A table of contents without names is better than none; the client
        # shows its own placeholder for a missing name.
        logger.warning("explanation names unavailable", exc_info=True)
        catalog = {}
    return curriculum_names.for_reader(locale, catalog=catalog)


def _zone_name(zone: Mapping[str, Any], locale: str) -> str:
    names = zone.get("names") or {}
    return names.get(locale) or names.get("de") or ""


# -- helpers ----------------------------------------------------------------------------


def _compact(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def _note(manifest: Mapping[str, Any]) -> str | None:
    note = manifest.get("operatorNote")
    return note.strip()[:500] if isinstance(note, str) and note.strip() else None


def _import_id(manifest: Mapping[str, Any]) -> str:
    digest = hashlib.sha256(_compact(manifest.get("explanations")).encode("utf-8")).hexdigest()
    return f"explimport_{digest[:24]}"


def _confirmation_code(manifest: Mapping[str, Any]) -> str:
    digest = hashlib.sha256(
        ("confirm:" + _compact(manifest.get("explanations"))).encode("utf-8")
    ).hexdigest()
    return digest[:12]


def _plan_code(plan: Mapping[str, Any]) -> str:
    basis = _compact([plan["importId"], plan["toPublish"]])
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:12]


def _now() -> str:
    return datetime.now(UTC).isoformat()

"""#426: an agent imports, publishes and rolls back curriculum through operator calls.

Everything runs the real migration and curriculum services against one table
double seeded with the real practice seed, as `test_curriculum_publish_projection`
does, so a lesson an operator call publishes is one students could read.
"""

from __future__ import annotations

from functools import partial
from typing import Any

import pytest

from test_curriculum_publish_projection import install_seeded_table
from test_operator_calls import (
    AUDIT_KEY,
    FUNCTION_ARN,
    SIGNED,
    _audit_rows,
    _business_rows_added,
    _call,
    _rows,
    _sts_xml,
)

from stoa.db.repositories import adaptive_learning_repo, curriculum_ops_repo, practice_repo
from stoa.operator_calls import caller_identity, catalog, curriculum, entry
from stoa.services import curriculum_analytics_service, curriculum_ops_service


CONSOLE = {
    "sub": "console-admin-1",
    "role": "admin",
    "capabilities": {
        curriculum_ops_service.AUTHOR_CAPABILITY: "granted",
        curriculum_ops_service.REVIEWER_CAPABILITY: "granted",
        curriculum_ops_service.PUBLISHER_CAPABILITY: "granted",
    },
}
NEW_1 = "zap1-op-test-001"
LIVE = "zap1-op-test-002"
NEW_2 = "zap1-op-test-003"


@pytest.fixture
def table(monkeypatch: pytest.MonkeyPatch):
    return install_seeded_table(monkeypatch)


@pytest.fixture
def publish_events(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    events: list[tuple[str, str]] = []
    monkeypatch.setattr(
        curriculum_analytics_service,
        "record_publish_event",
        lambda version, *, operation: events.append((str(version["public_id"]), operation)),
    )
    return events


def _exercise(public_id: str, number: int = 1, answer: str = "1") -> dict[str, Any]:
    return {
        "exerciseId": f"{public_id}-q{number:02d}",
        "type": "text_input",
        "prompt": f"Berechne {number}/4 + {4 - number}/4.",
        "answerKey": answer,
        "explanation": f"{number}/4 + {4 - number}/4 = 4/4 = 1.",
        "difficulty": "practice",
        "skills": ["brueche-addieren"],
    }


def _lesson(public_id: str, *, title: str = "Brüche addieren", answer: str = "1", **extra: Any):
    return {
        "publicLessonId": public_id,
        "title": title,
        "objective": "Gleichnamige Brüche addieren.",
        "subjectId": "math",
        "topicId": "brueche",
        "unitId": "brueche-brueche-kuerzen-addieren-und-subtrahieren",
        "gradeLevel": "grade_6_primary",
        "language": "de",
        "difficulty": "practice",
        "publish": False,
        "exercises": [_exercise(public_id, answer=answer)],
        **extra,
    }


def _manifest(*lessons: dict[str, Any], note: str = "ZAP1 test batch") -> dict[str, Any]:
    return {
        "source": {"sourceId": "zap1", "sourceVersion": "2026-11", "sourceType": "manifest"},
        "operatorNote": note,
        "lessons": list(lessons),
    }


def _console_publish(public_id: str, *, answer: str = "1", expected: str | None = None) -> str:
    """A lesson put live by hand in the console, as batch 1 was."""
    payload = _lesson(public_id, answer=answer)
    payload.pop("publish")
    version_id = curriculum_ops_service.create_lesson_draft(payload, CONSOLE)["versionId"]
    curriculum_ops_service.submit_review(public_id, version_id, CONSOLE)
    curriculum_ops_service.approve(public_id, version_id, CONSOLE)
    curriculum_ops_service.publish(
        public_id, version_id, CONSOLE, expected_published_version_id=expected
    )
    return version_id


def _live(public_id: str) -> str | None:
    return (curriculum_ops_repo.get_pointer(public_id) or {}).get("published_version_id")


def _ok(answer: dict) -> dict:
    assert answer["ok"] is True, answer
    return answer["result"]


def _refused(answer: dict, code: str) -> str:
    assert answer["ok"] is False, answer
    assert answer["error"]["code"] == code, answer
    return answer["error"]["message"]


def _batch() -> tuple[dict[str, Any], str]:
    """NEW_1, then LIVE (live now, so an update), then NEW_2."""
    live_version = _console_publish(LIVE)
    manifest = _manifest(
        _lesson(NEW_1), _lesson(LIVE, title="Brüche addieren (neu)", answer="4/4"), _lesson(NEW_2)
    )
    return manifest, live_version


def _apply(manifest: dict[str, Any], **fields: Any) -> dict:
    check = _ok(_call("dry_run_curriculum_migration", {"manifest": manifest}))
    arguments = {
        "migrationId": check["migrationId"],
        "confirmationCode": check["confirmationCode"],
        "manifest": manifest,
        "confirmUpdates": [row["publicLessonId"] for row in check["updates"]],
        "dryRun": False,
    }
    arguments.update(fields)
    return _call("apply_curriculum_migration", arguments)


def _publish(migration_id: str, *, dry: bool, **fields: Any) -> dict:
    return _call(
        "publish_curriculum_drafts", {"migrationId": migration_id, "dryRun": dry, **fields}
    )


def _confirmed_publish(migration_id: str, **fields: Any) -> dict:
    plan = _ok(_publish(migration_id, dry=True))
    return _publish(
        migration_id,
        dry=False,
        confirmationCode=plan["confirmationCode"],
        confirmReplacements=[row["publicLessonId"] for row in plan["replacements"]],
        **fields,
    )


# -- the catalog ----------------------------------------------------------------------


def test_the_curriculum_operations_are_listed_with_their_rehearsal() -> None:
    for name in (
        "apply_curriculum_migration",
        "publish_curriculum_drafts",
        "rollback_lesson",
        "archive_lesson_version",
        "withdraw_lesson",
    ):
        spec = catalog.OPERATIONS_BY_NAME[name]
        assert spec.effect is catalog.Effect.WRITE
        assert "dryRun=true" in spec.description and "confirm with the person" in spec.description
        assert "dryRun" in spec.input_schema()["required"]
    assert "confirmUpdates" in catalog.OPERATIONS_BY_NAME["apply_curriculum_migration"].description
    assert (
        "confirmReplacements"
        in catalog.OPERATIONS_BY_NAME["publish_curriculum_drafts"].description
    )
    for name in ("get_lesson_state", "get_migration", "dry_run_curriculum_migration"):
        assert catalog.OPERATIONS_BY_NAME[name].effect is catalog.Effect.READ


# -- who may call ---------------------------------------------------------------------


@pytest.mark.parametrize("operation", ["apply_curriculum_migration", "publish_curriculum_drafts"])
def test_an_unverified_caller_imports_and_publishes_nothing(table, operation) -> None:
    manifest, _ = _batch()
    before = _rows(table)

    def refuse(*_args: object, **_kwargs: object) -> str:
        raise caller_identity.CallerNotVerified(
            "This is the wrong account; run 'aws sso login --sso-session stoa'."
        )

    answer = entry.handle(
        {
            "operation": operation,
            "arguments": {
                "migrationId": "migration_x",
                "confirmationCode": "confirm_x",
                "manifest": manifest,
                "dryRun": False,
            },
            "callerIdentity": SIGNED,
        },
        invoked_function_arn=FUNCTION_ARN,
        region="eu-central-2",
        verify=refuse,
        audit_key=lambda: AUDIT_KEY,
    )

    _refused(answer, "caller_not_verified")
    assert _rows(table) == before


def test_a_call_from_another_account_is_refused_before_anything_runs(table) -> None:
    manifest, _ = _batch()
    before = _rows(table)

    answer = entry.handle(
        {
            "operation": "dry_run_curriculum_migration",
            "arguments": {"manifest": manifest},
            "callerIdentity": SIGNED,
        },
        invoked_function_arn=FUNCTION_ARN,
        region="eu-central-2",
        # STS says the signer belongs to another AWS account than the production function.
        verify=partial(
            caller_identity.verify,
            post=lambda *_: caller_identity.StsAnswer(200, _sts_xml(account="111122223333")),
        ),
        audit_key=lambda: AUDIT_KEY,
    )

    _refused(answer, "caller_not_verified")
    assert _rows(table) == before


# -- dry run and import ---------------------------------------------------------------


def test_the_dry_run_lists_updates_of_live_lessons_on_their_own_and_writes_nothing(table) -> None:
    manifest, live_version = _batch()
    before = _rows(table)

    result = _ok(_call("dry_run_curriculum_migration", {"manifest": manifest}))

    assert result["summary"]["creates"] == 2 and result["summary"]["updates"] == 1
    assert result["updates"] == [
        {
            "publicLessonId": LIVE,
            "title": "Brüche addieren (neu)",
            "currentPublishedVersionId": live_version,
        }
    ]
    assert result["publishReady"] is True and result["alreadyApplied"] is False
    assert [row["action"] for row in result["rows"]] == ["create", "update", "create"]
    assert "exercises" not in result["rows"][0]  # counts, not content
    assert _business_rows_added(table, before) == set()
    (row,) = _audit_rows(table)
    assert row["action"] == "dry_run_curriculum_migration"
    assert row["target_id"] == result["migrationId"]
    assert "updates:1" in row["evidence_reference"]


def test_an_import_with_unconfirmed_updates_is_refused_and_writes_nothing(table) -> None:
    manifest, live_version = _batch()
    before = _rows(table)

    message = _refused(_apply(manifest, confirmUpdates=[]), "updates_not_confirmed")

    assert LIVE in message
    assert _business_rows_added(table, before) == set()
    assert _live(LIVE) == live_version
    assert _audit_rows(table)[-1]["result_code"] == "updates_not_confirmed"


def test_confirming_a_lesson_that_is_not_an_update_is_refused_too(table) -> None:
    manifest, _ = _batch()

    _refused(_apply(manifest, confirmUpdates=[LIVE, NEW_1]), "updates_not_confirmed")


def test_an_import_with_the_wrong_confirmation_code_is_refused(table) -> None:
    manifest, _ = _batch()
    before = _rows(table)

    _refused(_apply(manifest, confirmationCode="confirm_0000000000000000"), "confirmation_mismatch")

    # The code belongs to the manifest: a changed manifest needs a new dry run.
    check = _ok(_call("dry_run_curriculum_migration", {"manifest": manifest}))
    changed = _manifest(*manifest["lessons"], note="edited after the dry run")
    answer = _call(
        "apply_curriculum_migration",
        {
            "migrationId": check["migrationId"],
            "confirmationCode": check["confirmationCode"],
            "manifest": changed,
            "confirmUpdates": [LIVE],
            "dryRun": False,
        },
    )
    _refused(answer, "confirmation_mismatch")
    assert _business_rows_added(table, before) == set()


def test_rows_marked_publish_are_refused_so_nothing_goes_live_on_import(table) -> None:
    manifest = _manifest(_lesson(NEW_1, publish=True))

    message = _refused(_apply(manifest), "publish_rows_not_allowed")

    assert NEW_1 in message
    assert _live(NEW_1) is None


def test_a_rehearsed_import_says_whether_it_would_be_refused(table) -> None:
    manifest, _ = _batch()
    check = _ok(_call("dry_run_curriculum_migration", {"manifest": manifest}))
    before = _rows(table)

    result = _ok(
        _call(
            "apply_curriculum_migration",
            {
                "migrationId": check["migrationId"],
                "confirmationCode": check["confirmationCode"],
                "manifest": manifest,
                "dryRun": True,
            },
        )
    )

    assert result["wouldBeRefused"]["code"] == "updates_not_confirmed"
    assert _business_rows_added(table, before) == set()
    assert _audit_rows(table)[-1]["dry_run"] is True


def test_a_confirmed_import_writes_drafts_as_the_operator_and_nothing_goes_live(table) -> None:
    manifest, live_version = _batch()

    result = _ok(_apply(manifest))

    assert result["status"] == "applied" and result["idempotent"] is False
    assert result["confirmedUpdates"] == [LIVE]
    assert {row["publicLessonId"]: row["previousPublishedVersionId"] for row in result["rows"]} == {
        NEW_1: None,
        LIVE: live_version,
        NEW_2: None,
    }
    for row in result["rows"]:
        version = curriculum_ops_repo.get_version(row["publicLessonId"], row["versionId"])
        assert version is not None
        assert version["state"] == "draft"
        assert version["created_by"] == catalog.OPERATOR_ACTOR_ID
    assert _live(LIVE) == live_version and _live(NEW_1) is None
    row = _audit_rows(table)[-1]
    assert row["action"] == "apply_curriculum_migration" and row["dry_run"] is False
    assert row["target_id"] == result["migrationId"]
    assert f"updates confirmed: {LIVE}" in row["evidence_reference"]

    # The same manifest again changes nothing.
    assert _ok(_apply(manifest))["idempotent"] is True


def test_get_migration_reads_the_import_back(table) -> None:
    manifest, _ = _batch()
    applied = _ok(_apply(manifest))

    result = _ok(_call("get_migration", {"migrationId": applied["migrationId"]}))

    assert result["status"] == "applied"
    assert result["appliedBy"] == catalog.OPERATOR_ACTOR_ID
    assert [row["publicLessonId"] for row in result["rows"]] == [NEW_1, LIVE, NEW_2]
    _refused(_call("get_migration", {"migrationId": "migration_missing"}), "migration_not_found")


def test_a_manifest_over_the_limit_is_refused(table, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(catalog, "MAX_MANIFEST_BYTES", 100)

    _refused(
        _call("dry_run_curriculum_migration", {"manifest": _manifest(_lesson(NEW_1))}),
        "manifest_too_large",
    )


# -- publish --------------------------------------------------------------------------


def test_the_publish_dry_run_lists_replacements_and_moves_nothing(table) -> None:
    manifest, live_version = _batch()
    migration_id = _ok(_apply(manifest))["migrationId"]
    before = _rows(table)

    plan = _ok(_publish(migration_id, dry=True))

    assert plan["toPublish"] == 3 and plan["skipped"] == 0
    assert [(row["publicLessonId"], row["replacesVersionId"]) for row in plan["replacements"]] == [
        (LIVE, live_version)
    ]
    assert plan["rows"][0]["steps"] == ["submit-review", "approve", "publish"]
    assert _business_rows_added(table, before) == set()


def test_a_publish_needs_the_dry_runs_code_and_its_replacements_confirmed(table) -> None:
    manifest, live_version = _batch()
    migration_id = _ok(_apply(manifest))["migrationId"]
    plan = _ok(_publish(migration_id, dry=True))
    before = _rows(table)

    _refused(_publish(migration_id, dry=False), "confirmation_required")
    _refused(
        _publish(migration_id, dry=False, confirmationCode="confirm_0000000000000000"),
        "plan_changed",
    )
    message = _refused(
        _publish(migration_id, dry=False, confirmationCode=plan["confirmationCode"]),
        "replacements_not_confirmed",
    )

    assert LIVE in message
    assert _business_rows_added(table, before) == set()
    assert _live(LIVE) == live_version


def test_a_confirmed_publish_puts_every_lesson_live_as_the_operator(table, publish_events) -> None:
    manifest, live_version = _batch()
    migration_id = _ok(_apply(manifest))["migrationId"]
    publish_events.clear()

    result = _ok(_confirmed_publish(migration_id))

    assert result["status"] == "completed"
    assert result["published"] == [NEW_1, LIVE, NEW_2]
    assert sorted(publish_events) == sorted(
        [(NEW_1, "publish"), (LIVE, "publish"), (NEW_2, "publish")]
    )
    state = _ok(_call("get_lesson_state", {"publicLessonId": LIVE}))
    assert state["previousPublishedVersionId"] == live_version
    assert state["pointerUpdatedBy"] == catalog.OPERATOR_ACTOR_ID
    states = {version["versionId"]: version["state"] for version in state["versions"]}
    assert states[live_version] == "superseded"
    assert states[state["publishedVersionId"]] == "published"
    assert state["events"][0]["operation"] == "publish"
    assert state["events"][0]["actorId"] == catalog.OPERATOR_ACTOR_ID
    row = [r for r in _audit_rows(table) if r["action"] == "publish_curriculum_drafts"][-1]
    assert row["dry_run"] is False and row["target_id"] == migration_id
    assert "published:3/3" in row["evidence_reference"]

    # Run again: everything is already published, so nothing moves.
    again = _ok(_publish(migration_id, dry=True))
    assert again["toPublish"] == 0
    assert {row["skipReason"] for row in again["rows"]} == {"already published"}


def test_only_and_exclude_narrow_the_publish(table) -> None:
    manifest, _ = _batch()
    migration_id = _ok(_apply(manifest))["migrationId"]

    plan = _ok(_publish(migration_id, dry=True, onlyLessonIds=[NEW_1, NEW_2], excludeLessonIds=[NEW_2]))

    assert [row["publicLessonId"] for row in plan["rows"]] == [NEW_1]
    _refused(_publish(migration_id, dry=True, onlyLessonIds=["not-in-it"]), "unknown_lessons")


def test_a_publish_stops_where_another_version_went_live_meanwhile(
    table, publish_events, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest, live_version = _batch()
    migration_id = _ok(_apply(manifest))["migrationId"]
    plan = _ok(_publish(migration_id, dry=True))
    real_publish = curriculum_ops_service.publish
    console_version: list[str] = []

    def publish_then_someone_else_does(public_id: str, *args: Any, **kwargs: Any):
        answer = real_publish(public_id, *args, **kwargs)
        if public_id == NEW_1:
            # While the run goes on, someone puts another version of LIVE live by hand.
            console_version.append(_console_publish(LIVE, answer="2/2", expected=live_version))
        return answer

    monkeypatch.setattr(curriculum_ops_service, "publish", publish_then_someone_else_does)

    result = _ok(
        _publish(
            migration_id,
            dry=False,
            confirmationCode=plan["confirmationCode"],
            confirmReplacements=[LIVE],
        )
    )

    assert result["status"] == "stopped"
    assert result["published"] == [NEW_1]
    assert result["stoppedAt"]["publicLessonId"] == LIVE
    assert result["stoppedAt"]["step"] == "publish"
    assert result["stoppedAt"]["code"] == "stale_pointer"
    # The version put live by hand stays live; the lesson after it was not touched.
    assert _live(LIVE) == console_version[0]
    assert _live(NEW_2) is None
    new_2 = next(row for row in result["rows"] if row["publicLessonId"] == NEW_2)
    assert new_2["done"] == []
    row = _audit_rows(table)[-1]
    assert f"stopped:{LIVE}:stale_pointer" in row["evidence_reference"]

    # A new dry run no longer offers to replace what is live now.
    again = _ok(_publish(migration_id, dry=True))
    live_row = next(row for row in again["rows"] if row["publicLessonId"] == LIVE)
    assert live_row["steps"] == [] and "a person has to decide" in live_row["skipReason"]
    assert again["replacements"] == []


def test_a_draft_not_ready_or_sent_back_stays_and_says_why(table) -> None:
    unexplained = {**_exercise(NEW_1), "explanation": ""}
    migration = _ok(_apply(_manifest(_lesson(NEW_1, exercises=[unexplained]), _lesson(NEW_2))))
    versions = {row["publicLessonId"]: row["versionId"] for row in migration["rows"]}
    curriculum_ops_service.submit_review(NEW_2, versions[NEW_2], CONSOLE)
    curriculum_ops_service.request_changes(NEW_2, versions[NEW_2], CONSOLE, "Prompt unklar")

    plan = _ok(_publish(migration["migrationId"], dry=True))

    assert plan["toPublish"] == 0
    assert {row["publicLessonId"]: row["skipReason"] for row in plan["rows"]} == {
        NEW_1: "validation issues: exercises[0].explanation",
        NEW_2: "a reviewer asked for changes",
    }


def test_a_publish_goes_on_from_the_step_a_draft_had_reached(table) -> None:
    migration = _ok(_apply(_manifest(_lesson(NEW_1), _lesson(NEW_2))))
    versions = {row["publicLessonId"]: row["versionId"] for row in migration["rows"]}
    for public_id in (NEW_1, NEW_2):
        curriculum_ops_service.submit_review(public_id, versions[public_id], CONSOLE)
    curriculum_ops_service.approve(NEW_2, versions[NEW_2], CONSOLE)

    plan = _ok(_publish(migration["migrationId"], dry=True))
    assert {row["publicLessonId"]: row["steps"] for row in plan["rows"]} == {
        NEW_1: ["approve", "publish"],
        NEW_2: ["publish"],
    }

    assert _ok(_confirmed_publish(migration["migrationId"]))["published"] == [NEW_1, NEW_2]
    assert _live(NEW_1) == versions[NEW_1] and _live(NEW_2) == versions[NEW_2]


def test_a_long_publish_pauses_within_the_time_limit(table, monkeypatch: pytest.MonkeyPatch) -> None:
    manifest, _ = _batch()
    migration_id = _ok(_apply(manifest))["migrationId"]
    ticks = iter([0.0, 0.0, curriculum.PUBLISH_TIME_BUDGET_SECONDS + 1] + [99.0] * 10)
    monkeypatch.setattr(curriculum, "_clock", lambda: next(ticks))

    result = _ok(_confirmed_publish(migration_id))

    assert result["status"] == "paused"
    assert result["published"] == [NEW_1]
    assert result["stoppedAt"]["code"] == "time_budget"
    assert _live(LIVE) != _live(NEW_1)


# -- rollback -------------------------------------------------------------------------


def test_a_rollback_puts_the_previous_version_back_after_a_dry_run(table, publish_events) -> None:
    first = _console_publish(LIVE)
    second = _console_publish(LIVE, answer="4/4", expected=first)
    publish_events.clear()

    plan = _ok(
        _call("rollback_lesson", {"publicLessonId": LIVE, "reason": "Wrong key.", "dryRun": True})
    )
    assert plan["liveVersionId"] == second and plan["rollbackToVersionId"] == first
    assert plan["wouldBeRefused"] is None
    assert _live(LIVE) == second

    _refused(
        _rollback(LIVE, dry=False, versionId=first),
        "expected_version_required",
    )
    _refused(
        _call(
            "rollback_lesson",
            {
                "publicLessonId": LIVE,
                "versionId": first,
                "reason": "Wrong key.",
                "expectedPublishedVersionId": first,
                "dryRun": False,
            },
        ),
        "stale_pointer",
    )
    result = _ok(
        _call(
            "rollback_lesson",
            {
                "publicLessonId": LIVE,
                "versionId": first,
                "reason": "Wrong key.",
                "expectedPublishedVersionId": second,
                "dryRun": False,
            },
        )
    )

    assert result["status"] == "rolled_back"
    assert _live(LIVE) == first
    assert publish_events == [(LIVE, "publish")]
    row = _audit_rows(table)[-1]
    assert row["action"] == "rollback_lesson" and row["target_id"] == LIVE
    assert "Wrong key." in row["evidence_reference"]


def test_a_lesson_never_published_has_nothing_to_roll_back(table) -> None:
    _refused(
        _call("rollback_lesson", {"publicLessonId": NEW_1, "reason": "x", "dryRun": True}),
        "not_published",
    )
    first = _console_publish(LIVE)
    _refused(
        _call("rollback_lesson", {"publicLessonId": LIVE, "reason": "x", "dryRun": True}),
        "no_previous_version",
    )
    _refused(
        _call(
            "rollback_lesson",
            {"publicLessonId": LIVE, "versionId": first, "reason": "x", "dryRun": True},
        ),
        "already_live",
    )


# -- archive (#727) -------------------------------------------------------------------


def _old_draft(public_id: str) -> str:
    """A draft an earlier import left behind next to the live version."""
    payload = _lesson(public_id, title="Brüche addieren (alt)", answer="2")
    payload.pop("publish")
    return curriculum_ops_service.create_lesson_draft(payload, CONSOLE)["versionId"]


def _archive(public_id: str, version_id: str, *, dry: bool) -> dict:
    return _call(
        "archive_lesson_version",
        {
            "publicLessonId": public_id,
            "versionId": version_id,
            "reason": "Old draft.",
            "dryRun": dry,
        },
    )


def test_an_old_draft_is_archived_after_a_dry_run_and_the_live_version_stays(
    table, publish_events
) -> None:
    live = _console_publish(LIVE)
    draft = _old_draft(LIVE)
    publish_events.clear()
    before = dict(table.rows)

    plan = _ok(_archive(LIVE, draft, dry=True))
    assert plan["state"] == "draft" and plan["liveVersionId"] == live
    assert plan["title"] == "Brüche addieren (alt)"
    assert plan["wouldBeRefused"] is None
    assert _business_rows_added(table, before) == set()
    assert curriculum_ops_repo.get_version(LIVE, draft)["state"] == "draft"

    result = _ok(_archive(LIVE, draft, dry=False))

    assert result["status"] == "archived"
    stored = curriculum_ops_repo.get_version(LIVE, draft)
    assert stored["state"] == "archived" and stored["archive_reason"] == "Old draft. (agent)"
    assert stored["updated_by"] == catalog.OPERATOR_ACTOR_ID
    assert _live(LIVE) == live
    assert publish_events == [(LIVE, "archive")]
    row = _audit_rows(table)[-1]
    assert row["action"] == "archive_lesson_version" and row["target_id"] == LIVE
    assert draft in row["evidence_reference"] and "Old draft." in row["evidence_reference"]
    _refused(_archive(LIVE, draft, dry=True), "already_archived")


def test_the_live_version_and_unknown_versions_are_not_archived(table) -> None:
    live = _console_publish(LIVE)
    _refused(_archive(LIVE, live, dry=True), "live_version")
    _refused(_archive(LIVE, live, dry=False), "live_version")
    _refused(_archive(LIVE, "lessonv_no_such", dry=True), "version_not_found")
    assert curriculum_ops_repo.get_version(LIVE, live)["state"] == "published"


def _assign_live_lesson(table) -> None:
    row = {
        "PK": "ASSIGNMENT#a1",
        "SK": "META",
        "entity_type": "learning_assignment",
        "lesson_id": LIVE,
        "status": "assigned",
        "created_at": "2026-12-24T10:00:00Z",
    }
    table.rows[("ASSIGNMENT#a1", "META")] = {**row, **adaptive_learning_repo.listing_fields(row)}


def test_active_assignments_are_named_by_the_dry_run_and_refuse_the_archive(table) -> None:
    _console_publish(LIVE)
    draft = _old_draft(LIVE)
    _assign_live_lesson(table)

    plan = _ok(_archive(LIVE, draft, dry=True))
    assert plan["wouldBeRefused"]["code"] == "active_assignments_block_archive"

    _refused(_archive(LIVE, draft, dry=False), "active_assignments_block_archive")
    assert curriculum_ops_repo.get_version(LIVE, draft)["state"] == "draft"


def test_an_unknown_lesson_is_not_found(table) -> None:
    _refused(_call("get_lesson_state", {"publicLessonId": "no-such-lesson"}), "lesson_not_found")


# -- withdraw (#742) ------------------------------------------------------------------


def _withdraw(public_id: str, *, dry: bool, expected: str | None = None) -> dict:
    return _call(
        "withdraw_lesson",
        {
            "publicLessonId": public_id,
            "reason": "Every exercise is a twin of one in a ZAP lesson.",
            "dryRun": dry,
            **({"expectedPublishedVersionId": expected} if expected else {}),
        },
    )


def test_a_live_lesson_goes_offline_after_a_dry_run_and_keeps_what_students_did(
    table, publish_events
) -> None:
    live = _console_publish(LIVE)
    exercise = f"{LIVE}-q01"
    assert practice_repo.get_challenge(exercise) is not None
    card_key = ("REVIEW#student_1", f"CARD#{exercise}")
    table.rows[card_key] = {"PK": card_key[0], "SK": card_key[1], "challenge_id": exercise}
    publish_events.clear()
    before = dict(table.rows)

    plan = _ok(_withdraw(LIVE, dry=True))
    assert plan["liveVersionId"] == live and plan["exerciseIds"] == [exercise]
    assert plan["exerciseCount"] == 1 and plan["wouldBeRefused"] is None
    assert _business_rows_added(table, before) == set()
    assert practice_repo.get_challenge(exercise) is not None

    _refused(_withdraw(LIVE, dry=False), "expected_version_required")
    _refused(_withdraw(LIVE, dry=False, expected="lessonv_other"), "stale_pointer")
    assert _live(LIVE) == live

    result = _ok(_withdraw(LIVE, dry=False, expected=live))

    assert result["status"] == "withdrawn" and result["removedExercises"] == 1
    assert _live(LIVE) is None
    assert curriculum_ops_repo.get_pointer(LIVE)["withdrawn_version_id"] == live
    stored = curriculum_ops_repo.get_version(LIVE, live)
    assert stored["state"] == "archived"
    assert stored["archive_reason"].startswith("Every exercise is a twin")
    assert practice_repo.get_challenge(exercise) is None
    assert ("PRACTICE", f"LESSON#{LIVE}") not in table.rows
    assert not [key for key in table.rows if key[0] == "PRACTICE" and LIVE in key[1]]
    assert ("PRACTICE_CHALLENGE_LOOKUP", f"CHALLENGE#{exercise}") not in table.rows
    assert card_key in table.rows
    assert publish_events == [(LIVE, "withdraw")]
    row = _audit_rows(table)[-1]
    assert row["action"] == "withdraw_lesson" and row["target_id"] == LIVE
    _refused(_withdraw(LIVE, dry=True), "not_published")


def test_a_withdrawn_lessons_exercise_ids_can_be_used_again(table) -> None:
    live = _console_publish(LIVE)
    _ok(_withdraw(LIVE, dry=False, expected=live))

    again = _console_publish(LIVE, answer="4/4")

    assert _live(LIVE) == again
    assert practice_repo.get_challenge(f"{LIVE}-q01")["correct_answer"] == "4/4"


def test_active_assignments_refuse_taking_a_lesson_offline(table) -> None:
    live = _console_publish(LIVE)
    _assign_live_lesson(table)

    plan = _ok(_withdraw(LIVE, dry=True))
    assert plan["wouldBeRefused"]["code"] == "active_assignments_block_archive"

    _refused(_withdraw(LIVE, dry=False, expected=live), "active_assignments_block_archive")
    assert _live(LIVE) == live
    assert practice_repo.get_challenge(f"{LIVE}-q01") is not None


# -- releases that were cut off, and lessons brought back (#786) -------------------------


class _Killed(BaseException):
    pass


def _cut_off(monkeypatch: pytest.MonkeyPatch, call) -> None:
    """Run `call` and kill it right after the pointer moved, before any row is written."""
    with monkeypatch.context() as patch:

        def killed(*args: Any, **kwargs: Any) -> None:
            raise _Killed

        patch.setattr(curriculum_ops_repo, "put_published_projection", killed)
        patch.setattr(curriculum_ops_repo, "remove_published_projection", killed)
        with pytest.raises(_Killed):
            call()


def _rollback(public_id: str, *, dry: bool, **extra: Any) -> dict:
    return _call(
        "rollback_lesson",
        {"publicLessonId": public_id, "reason": "Wrong key.", "dryRun": dry, **extra},
    )


def _answer(public_id: str) -> str | None:
    challenge = practice_repo.get_challenge(f"{public_id}-q01")
    return challenge["correct_answer"] if challenge else None


def test_a_bulk_publish_finishes_a_lesson_whose_publication_was_cut_off(table, monkeypatch) -> None:
    migration = _ok(_apply(_manifest(_lesson(NEW_1), _lesson(NEW_2))))
    versions = {row["publicLessonId"]: row["versionId"] for row in migration["rows"]}
    curriculum_ops_service.submit_review(NEW_1, versions[NEW_1], CONSOLE)
    curriculum_ops_service.approve(NEW_1, versions[NEW_1], CONSOLE)
    _cut_off(
        monkeypatch,
        lambda: curriculum_ops_service.publish(
            NEW_1, versions[NEW_1], CONSOLE, expected_published_version_id=None
        ),
    )
    assert _live(NEW_1) == versions[NEW_1] and practice_repo.get_lesson(NEW_1) is None
    state = _ok(_call("get_lesson_state", {"publicLessonId": NEW_1}))
    assert state["releaseFinished"] is False

    plan = _ok(_publish(migration["migrationId"], dry=True))
    rows = {row["publicLessonId"]: row for row in plan["rows"]}
    assert rows[NEW_1]["state"] == "publish_unfinished" and rows[NEW_1]["steps"] == ["publish"]
    assert plan["toPublish"] == 2

    assert _ok(_confirmed_publish(migration["migrationId"]))["published"] == [NEW_1, NEW_2]
    assert _answer(NEW_1) == "1"
    state = _ok(_call("get_lesson_state", {"publicLessonId": NEW_1}))
    assert state["releaseFinished"] is True
    assert _ok(_publish(migration["migrationId"], dry=True))["toPublish"] == 0


def test_a_rollback_that_was_cut_off_is_finished_by_the_same_call(table, monkeypatch) -> None:
    first = _console_publish(LIVE)
    second = _console_publish(LIVE, answer="4/4", expected=first)
    call = partial(
        _rollback, LIVE, dry=False, versionId=first, expectedPublishedVersionId=second
    )
    _cut_off(monkeypatch, call)
    assert _live(LIVE) == first and _answer(LIVE) == "4/4"
    dry = _ok(_rollback(LIVE, dry=True, versionId=first))
    assert dry["finishesCutOffRelease"] is True and dry["wouldBeRefused"] is None

    result = _ok(call())

    assert result["status"] == "rolled_back" and result["publishedVersionId"] == first
    assert _live(LIVE) == first and _answer(LIVE) == "1"
    _refused(_rollback(LIVE, dry=True, versionId=first), "already_live")


def test_a_lesson_taken_offline_is_brought_back(table, monkeypatch) -> None:
    live = _console_publish(LIVE)
    _ok(_withdraw(LIVE, dry=False, expected=live))
    state = _ok(_call("get_lesson_state", {"publicLessonId": LIVE}))
    assert state["publishedVersionId"] is None and state["withdrawnVersionId"] == live

    plan = _ok(_rollback(LIVE, dry=True))
    assert plan["liveVersionId"] is None and plan["rollbackToVersionId"] == live
    assert plan["wouldBeRefused"] is None
    assert plan["missingTitleLocales"] == ["en", "fr", "it"]
    _refused(
        _rollback(LIVE, dry=False, versionId=live, expectedPublishedVersionId=live),
        "stale_pointer",
    )
    # The version the dry run showed has to be named: by now it could be another.
    _refused(_rollback(LIVE, dry=False), "version_required")

    call = partial(_rollback, LIVE, dry=False, versionId=live)
    _cut_off(monkeypatch, call)
    result = _ok(call())

    assert result["publishedVersionId"] == live and _live(LIVE) == live
    assert _answer(LIVE) == "1"


def test_a_lesson_whose_exercise_ids_were_taken_is_not_brought_back(table) -> None:
    live = _console_publish(LIVE)
    _ok(_withdraw(LIVE, dry=False, expected=live))
    payload = {**_lesson(NEW_1), "exercises": [_exercise(LIVE)]}
    payload.pop("publish")
    draft = curriculum_ops_service.create_lesson_draft(payload, CONSOLE)["versionId"]
    curriculum_ops_service.submit_review(NEW_1, draft, CONSOLE)
    curriculum_ops_service.approve(NEW_1, draft, CONSOLE)
    curriculum_ops_service.publish(NEW_1, draft, CONSOLE, expected_published_version_id=None)

    assert _ok(_rollback(LIVE, dry=True))["wouldBeRefused"]["code"] == "exercise_id_conflict"
    _refused(_rollback(LIVE, dry=False, versionId=live), "exercise_id_conflict")
    assert _live(LIVE) is None


def test_a_withdrawal_that_was_cut_off_is_finished_by_the_same_call(table, monkeypatch) -> None:
    live = _console_publish(LIVE)
    call = partial(_withdraw, LIVE, dry=False, expected=live)
    _cut_off(monkeypatch, call)
    assert _live(LIVE) is None and _answer(LIVE) == "1"
    dry = _ok(_withdraw(LIVE, dry=True))
    assert dry["finishesCutOffWithdrawal"] is True and dry["withdrawnVersionId"] == live
    _refused(_withdraw(LIVE, dry=False), "expected_version_required")
    _refused(_withdraw(LIVE, dry=False, expected="lessonv_other"), "stale_pointer")

    result = _ok(call())

    assert result["status"] == "withdrawn" and result["removedExercises"] == 1
    assert _answer(LIVE) is None and practice_repo.get_lesson(LIVE) is None
    # The answer may have been lost: the same call once more says so again.
    assert _ok(call())["removedExercises"] == 0


def test_finishing_a_withdrawal_does_not_take_a_lesson_offline_that_came_back(
    table, monkeypatch
) -> None:
    live = _console_publish(LIVE)
    _cut_off(monkeypatch, partial(_withdraw, LIVE, dry=False, expected=live))
    finish = {
        "publicLessonId": LIVE,
        "reason": "Finish it.",
        "dryRun": False,
        "withdrawnVersionId": live,
    }
    before = dict(table.rows)
    _ok(_rollback(LIVE, dry=False, versionId=live))

    _refused(_call("withdraw_lesson", finish), "stale_pointer")
    assert _live(LIVE) == live and _answer(LIVE) == "1"

    table.rows.clear()
    table.rows.update(before)
    assert _ok(_call("withdraw_lesson", finish))["status"] == "withdrawn"
    assert _answer(LIVE) is None


def test_a_bulk_publish_leaves_a_lesson_whose_withdrawal_was_cut_off(table, monkeypatch) -> None:
    migration = _ok(_apply(_manifest(_lesson(NEW_1))))
    version = migration["rows"][0]["versionId"]
    curriculum_ops_service.submit_review(NEW_1, version, CONSOLE)
    curriculum_ops_service.approve(NEW_1, version, CONSOLE)
    _cut_off(
        monkeypatch,
        lambda: curriculum_ops_service.publish(
            NEW_1, version, CONSOLE, expected_published_version_id=None
        ),
    )
    confirmed = _ok(_publish(migration["migrationId"], dry=True))["confirmationCode"]
    _cut_off(monkeypatch, partial(_withdraw, NEW_1, dry=False, expected=version))

    plan = _ok(_publish(migration["migrationId"], dry=True))

    assert plan["toPublish"] == 0 and plan["rows"][0]["skipReason"] == "archived"
    assert plan["confirmationCode"] != confirmed


def test_the_dry_run_says_when_a_cut_off_release_cannot_be_finished(table, monkeypatch) -> None:
    """Another lesson took its exercise id before its rows were written."""
    migration = _ok(_apply(_manifest(_lesson(NEW_1), _lesson(NEW_2))))
    version = {row["publicLessonId"]: row["versionId"] for row in migration["rows"]}[NEW_1]
    curriculum_ops_service.submit_review(NEW_1, version, CONSOLE)
    curriculum_ops_service.approve(NEW_1, version, CONSOLE)
    _cut_off(
        monkeypatch,
        lambda: curriculum_ops_service.publish(
            NEW_1, version, CONSOLE, expected_published_version_id=None
        ),
    )
    payload = {**_lesson(LIVE), "exercises": [_exercise(NEW_1)]}
    payload.pop("publish")
    draft = curriculum_ops_service.create_lesson_draft(payload, CONSOLE)["versionId"]
    curriculum_ops_service.submit_review(LIVE, draft, CONSOLE)
    curriculum_ops_service.approve(LIVE, draft, CONSOLE)
    curriculum_ops_service.publish(LIVE, draft, CONSOLE, expected_published_version_id=None)

    dry = _ok(_rollback(NEW_1, dry=True, versionId=version))
    assert dry["finishesCutOffRelease"] is True
    assert dry["wouldBeRefused"]["code"] == "exercise_id_conflict"
    plan = _ok(_publish(migration["migrationId"], dry=True))
    assert plan["toPublish"] == 1
    assert _ok(_confirmed_publish(migration["migrationId"]))["published"] == [NEW_2]

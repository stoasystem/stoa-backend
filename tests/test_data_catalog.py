"""The data type catalog is complete (#587).

`stoa.db.data_catalog` lists every kind of row and the accounts it points to.
Account deletion (#588), the owner registry (#589) and its sweep (#590) read it
and nothing else, so there is no second rule left to compare it with. Three
gates hold it in place:

1. **Closed world.** Every `entity_type` the code writes
   (`entity_type_scan.written_entity_types`) has an entry, and every entry is a
   type the code writes - or one it no longer writes but whose rows the
   deletion still reaches (`no_longer_written`, matching `NO_LONGER_WRITTEN`),
   or a `legacy` type the deletion reaches and nothing here writes.
2. **Writer fields.** Every attribute a writer puts beside an `entity_type`
   that looks like an account id (`looks_like_account`) is declared in that
   type's entry, as a pointer or as a reasoned `NotPointer`. A writer whose
   fields the scan cannot see (a spread of a parameter) is listed in
   `FIELDS_READ_BY_HAND` with where the fields come from; its entry was
   declared by reading the code.
3. **Pointers read.** For every entry, a synthetic row with an id in each
   declared pointer is read as naming it.

The comparison with the rules before #588-#589 (`scripts/compare_data_catalog.py`)
ran over production before each step and is retired with #590.

A new kind of row fails 1 until it has an entry; a new account field on a
writer fails 2 until it is declared or reasoned away.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

import pytest

from entity_type_scan import ROOT, written_entity_types, written_fields
from stoa.db import data_catalog
from stoa.db.data_catalog import (
    CATALOG,
    OWNER,
    REFERENCE,
    UNTYPED,
    DataType,
    Field,
    Ids,
    KeyId,
    ScopeId,
    Summaries,
)

PROBE = "probe-587"
OTHER = "other-587"


# -- 1. closed world ------------------------------------------------------------------------


def _writer_modules(writers: set[str]) -> set[str]:
    return {
        writer.split("::")[0]
        .removeprefix("src/")
        .removesuffix(".py")
        .removesuffix("/__init__")
        .replace("/", ".")
        for writer in writers
    }


# Writers whose `entity_type` the scan cannot resolve, and what they write
# (moved from the branch gate, #642).
UNRESOLVED_WRITERS: dict[str, str] = {
    # `{entity}_deletion_tombstone`: the profile's tombstone (`user_repo`'s
    # lifecycle writer); every other tombstone keeps its row's own type.
    "src/stoa/db/repositories/account_deletion_repo.py::replace_with_deletion_tombstone": (
        "deletion_flow"
    ),
    # A parameter: its callers pass `entity_type="billing_projection"` and the
    # like, which the scan reads at the call.
    "src/stoa/db/repositories/billing_fact_repo.py::_activation_item": "keyword_at_callers",
    # `kind.entity_type`: the `CounterKind(entity_type=...)` constants in the
    # same module, which the scan reads.
    "src/stoa/db/repositories/weekly_counter.py::write": "keyword_at_callers",
}

# Types nothing writes any more whose stored rows may still be in the table: the
# deletion still reaches them through the catalog. Each says what retired it.
NO_LONGER_WRITTEN: dict[str, str] = {
    # #518 retired the teacher assistance summary
    # (`GET /teachers/questions/{id}/assistance-summary`), its only writer.
    "teacher_assistance_summary_seed": "#518",
    # #518 retired the routes that made and reviewed AI exercise drafts. Drafts
    # already stored can still be set as an assignment (`sourceType: ai_draft`),
    # which only updates them (`ai_teacher_tools_service.mark_delivered`).
    "ai_teacher_draft": "#518",
    # #675 retired `POST /adaptive/students/{id}/memory/refresh`, the only writer.
    # The rows it stored are cleaned out once, but the deletion still reaches any.
    "learning_memory_snapshot": "#675",
    # #684 removed the payment expiry reminder's writers, which nothing called. The
    # read moved to `billing_fact_repo`; the notification sweep still takes any row.
    "payment_expiry_reminder": "#684",
    # #687 sends the weekly report email through the notification ledger; its own
    # send record, which never stopped a duplicate, is no longer written.
    "report_email_intent": "#687",
    # #642 removed the old deletion branches, which left these in place of what
    # they removed; the catalog's tombstone keeps the row's own type instead.
    "identity_deletion_evidence": "#642",
    "practice_deletion_tombstone": "#642",
    "practice_accounting_tombstone": "#642",
    "ai_teacher_draft_deletion_tombstone": "#642",
    "teacher_session_deletion_tombstone": "#642",
}


def test_every_written_entity_type_has_a_catalog_entry():
    found, _ = written_entity_types(ROOT)
    missing = {name: sorted(found[name]) for name in sorted(found.keys() - CATALOG.keys())}
    assert not missing, (
        "rows written with an entity_type the data type catalog does not list: add an entry "
        f"to stoa.db.data_catalog (its account pointers, or none) - {missing}"
    )
    assert len(found) >= 130


def test_the_catalog_lists_only_types_the_code_writes_or_the_deletion_still_reaches():
    found, _ = written_entity_types(ROOT)
    stale = sorted(
        name
        for name, entry in CATALOG.items()
        if entry.lifecycle == "written" and name not in found
    )
    assert not stale, f"listed as written, but nothing in src/stoa writes it: {stale}"
    written_again = sorted(
        name for name, entry in CATALOG.items() if entry.lifecycle != "written" and name in found
    )
    assert not written_again, f"written again: mark it `written`: {written_again}"
    retired = {name for name, entry in CATALOG.items() if entry.lifecycle == "no_longer_written"}
    assert retired == set(NO_LONGER_WRITTEN), (
        "`no_longer_written` entries and NO_LONGER_WRITTEN must agree"
    )


def test_a_legacy_type_is_one_the_deletion_still_reaches():
    """No writer here, so the one thing that reads it is the deletion, through its entry."""
    unreached = sorted(
        name
        for name, entry in CATALOG.items()
        if entry.lifecycle == "legacy" and (not entry.accounts or entry.deletion is None)
    )
    assert not unreached, f"no writer and the deletion does not reach it: remove it: {unreached}"


def test_every_unresolved_writer_is_reviewed():
    _, unresolved = written_entity_types(ROOT)
    assert sorted(unresolved - UNRESOLVED_WRITERS.keys()) == [], (
        "a writer whose entity_type the scan cannot read: say in UNRESOLVED_WRITERS what "
        "it writes, and list those types"
    )
    assert sorted(UNRESOLVED_WRITERS.keys() - unresolved) == [], "stale UNRESOLVED_WRITERS"


def test_the_scan_sees_a_new_entity_type(tmp_path):
    source = tmp_path / "src" / "stoa"
    (source / "db").mkdir(parents=True)
    (source / "db" / "kinds.py").write_text('SHARED = "shared_row"\n', encoding="utf-8")
    (source / "new_repo.py").write_text(
        "\n".join(
            [
                "from stoa.db import kinds",
                'LOCAL = "constant_row"',
                "",
                "def put_one(table, owner):",
                '    table.put_item(Item={"PK": owner, "SK": "A", "entity_type": "literal_row"})',
                '    table.put_item(Item={"PK": owner, "SK": "B", "entity_type": LOCAL})',
                '    table.put_item(Item={"PK": owner, "SK": "C", "entity_type": kinds.SHARED})',
                "",
                "def count(table, owner):",
                "    table.update_item(",
                '        Key={"PK": owner, "SK": "D"},',
                '        UpdateExpression="SET entity_type = :entity ADD hits :one",',
                '        ExpressionAttributeValues={":entity": "updated_row", ":one": 1},',
                "    )",
                "",
                "def only_reads(table, owner):",
                "    table.update_item(",
                '        Key={"PK": owner, "SK": "E"},',
                '        UpdateExpression="SET hits = :one",',
                '        ConditionExpression="entity_type = :entity",',
                '        ExpressionAttributeValues={":entity": "read_row", ":one": 1},',
                "    )",
                "",
                "def tombstone(table, item):",
                '    table.put_item(Item={**item, "entity_type": f"{item[\'kind\']}_gone"})',
                "",
            ]
        ),
        encoding="utf-8",
    )
    found, unresolved = written_entity_types(tmp_path)
    assert set(found) == {"literal_row", "constant_row", "shared_row", "updated_row"}
    assert unresolved == {"src/stoa/new_repo.py::tombstone"}


def test_each_entry_names_the_module_that_writes_it():
    found, _ = written_entity_types(ROOT)
    wrong = {
        name: (entry.module, sorted(_writer_modules(found[name])))
        for name, entry in CATALOG.items()
        if name in found and entry.module not in _writer_modules(found[name])
    }
    assert not wrong, wrong


def test_untyped_kinds_are_recognized_by_key_and_never_shadow_a_type():
    assert not {entry.name for entry in UNTYPED} & CATALOG.keys()
    assert all(entry.untyped_key is not None for entry in UNTYPED)
    assert all(entry.untyped_key is None for entry in CATALOG.values())
    # A typed row is never matched by its key.
    row = {"PK": "USER#a", "SK": "PROFILE", "entity_type": "somebody_elses_type"}
    assert data_catalog.data_type_of(row) is None
    assert data_catalog.data_type_of({"PK": "USER#a", "SK": "PROFILE"}).name == "user_profile"
    # A row tagged with an untyped kind's own name is that kind, if its key agrees.
    tagged = {"PK": "USER#a", "SK": "PROFILE", "entity_type": "user_profile"}
    assert data_catalog.data_type_of(tagged).name == "user_profile"
    assert data_catalog.data_type_of({**tagged, "SK": "OTHER"}) is None


def test_rows_that_belong_to_no_account_are_known_and_name_nobody():
    """Shared rows with no `entity_type` are listed, so only a new kind is unknown (#397)."""
    shared = {
        "curriculum_content": [
            {"PK": "PRACTICE", "SK": "CHALLENGE#l1#c1", "lesson_id": "l1"},
            {"PK": "PRACTICE", "SK": "LESSON#l1"},
            {"PK": "PRACTICE", "SK": "CURRICULUM_SEED"},
        ],
        "listing_backfill_marker": [{"PK": "LISTING_BACKFILL", "SK": "LISTING#teachers"}],
        "upload_part": [{"PK": "UPLOAD#u1", "SK": "PART#000001", "upload_id": "u1"}],
    }
    for name, rows in shared.items():
        for row in rows:
            entry = data_catalog.data_type_of(row)
            assert entry is not None and entry.name == name, row
            assert entry.accounts == () and entry.deletion is None
            assert data_catalog.mentions({**row, "student_id": PROBE, "owner_id": PROBE}) == {}


def test_the_shared_curriculum_partition_is_matched_whole():
    """`PRACTICE` is one partition; a student's `PRACTICE#...` rows are still theirs."""
    theirs = {"PK": f"PRACTICE#{PROBE}", "SK": "LESSON#l1", "student_id": PROBE}
    assert data_catalog.data_type_of(theirs).name == "legacy_untyped_practice"
    assert data_catalog.mentions(theirs) == {PROBE: OWNER}
    attempt = {"PK": "PRACTICE_ATTEMPT#a1", "SK": "META", "student_id": PROBE}
    assert data_catalog.mentions(attempt) == {PROBE: OWNER}
    # Neither is the other two shared kinds' business.
    assert data_catalog.data_type_of({"PK": "LISTING_BACKFILL#x", "SK": "LISTING#t"}) is None
    assert data_catalog.data_type_of({"PK": "UPLOAD#u1", "SK": "META"}) is None


def test_every_type_that_points_to_an_account_says_what_its_deletion_does():
    """One action for each role a type's pointers declare, none for the others (#639).

    A type that points to no account has no deletion; one whose rows can be an
    account's own says what happens to them (`Delete`, `Tombstone`, `Keep`);
    one whose rows can name an account says what happens to the name (`Scrub`,
    `Keep`). That the flow does each action is `tests/test_account_deletion_flow.py`'s.
    """
    wrong = {}
    for entry in (*CATALOG.values(), *UNTYPED):
        roles = {pointer.role for pointer in entry.accounts}
        deletion = entry.deletion
        owner = deletion.owner if deletion else None
        reference = deletion.reference if deletion else None
        if not roles and deletion is not None:
            wrong[entry.name] = "points to no account, yet has a deletion"
        elif (OWNER in roles) != (owner is not None):
            wrong[entry.name] = f"owner role {OWNER in roles}, owner action {owner}"
        elif (REFERENCE in roles) != (reference is not None):
            wrong[entry.name] = f"reference role {REFERENCE in roles}, reference action {reference}"
        elif owner is not None and not isinstance(
            owner, (data_catalog.Delete, data_catalog.Tombstone, data_catalog.Keep)
        ):
            wrong[entry.name] = f"not an owner action: {owner}"
        elif reference is not None and not isinstance(
            reference, (data_catalog.Scrub, data_catalog.Keep)
        ):
            wrong[entry.name] = f"not a reference action: {reference}"
    assert not wrong, wrong
    assert sorted(data_catalog.DELETIONS.keys() - {e.name for e in (*CATALOG.values(), *UNTYPED)}) == []


def test_a_tombstone_keeps_its_key_and_says_what_it_is():
    for name, deletion in data_catalog.DELETIONS.items():
        if isinstance(deletion.owner, data_catalog.Tombstone):
            assert {"PK", "SK", "entity_type", "status"} <= deletion.owner.keeps, name


# -- 2. writer fields -----------------------------------------------------------------------

# Attribute names that hold an account id, or may: every one a writer writes
# must be declared by its type, as a pointer or a reasoned `NotPointer`.
ACCOUNT_FIELDS = frozenset(
    {
        "owner_id",
        "student_id",
        "user_id",
        "child_id",
        "child_user_id",
        "target_user_id",
        "parent_id",
        "teacher_id",
        "dispatched_teacher_id",
        "beneficiary_id",
        "beneficiary_ids",
        "account_id",
        "actor",
        "actor_id",
        "recipient_id",
        "reporter_id",
        "reviewer_id",
        "grantor_id",
        "registry_account",
        "deletion_user_id",
        "scope",
        "children",
        "child_summaries",
        "student_summaries",
        "filters",
    }
)
ACCOUNT_SUFFIXES = (
    "_by",
    "_user_id",
    "_teacher_id",
    "_teacher_ids",
    "_student_id",
    "_parent_id",
    "_admin_id",
)


def looks_like_account(attribute: str) -> bool:
    name = attribute.removeprefix("metadata.")
    return name in ACCOUNT_FIELDS or name.endswith(ACCOUNT_SUFFIXES)


# Types with a writer whose fields the scan cannot see, and where they come
# from; each entry was declared by reading that code.
FIELDS_READ_BY_HAND: Mapping[str, str] = {
    # report_repo writers take a dict from their service.
    "REPORT_AUDIT_EVENT": "report_recovery_service._write_report_audit: parent/student_id, actor",
    "REPORT_RECOVERY_JOB": "report_recovery_job_service: created_by, filters{parent/student_id}",
    "REPORT_RECOVERY_JOB_AUDIT_EVENT": "report_recovery_job_service._audit: actor, metadata{...}",
    "REPORT_RECOVERY_JOB_TARGET": "report_recovery_job_service: parent_id, student_id",
    "AUDIT_RETENTION_EVENT": "no caller (KEPT no_caller)",
    "AUDIT_RETENTION_IMMUTABLE_MANIFEST": "no caller (KEPT no_caller)",
    "LEGAL_HOLD_AUDIT_EVENT": "no caller (KEPT no_caller)",
    "LEGAL_HOLD_METADATA": "no caller (KEPT no_caller)",
    "LEGAL_HOLD_REVIEW_METADATA": "no caller (KEPT no_caller)",
    "REPORT_ARTIFACT_EDIT_DRAFT": "no caller (KEPT no_caller)",
    "REPORT_ARTIFACT_ROLLBACK_PREVIEW": "no caller (KEPT no_caller)",
    "REPORT_EDIT_DRAFT": "no caller (KEPT no_caller)",
    "RETENTION_APPROVAL_AUDIT_EVENT": "no caller (KEPT no_caller)",
    "RETENTION_APPROVAL_METADATA": "no caller (KEPT no_caller)",
    "SUPPORT_CRM_MESSAGE_EVENT": "no caller (KEPT no_caller)",
    "SUPPORT_CRM_MESSAGE_FEED": "no caller (KEPT no_caller)",
    "SUPPORT_HANDOFF_AUDIT_EVENT": "no caller (KEPT no_caller)",
    "SUPPORT_HANDOFF_DELIVERY": "no caller (KEPT no_caller)",
    "SUPPORT_HANDOFF_DELIVERY_AUDIT_EVENT": "no caller (KEPT no_caller)",
    "SUPPORT_HANDOFF_DELIVERY_FEED": "no caller (KEPT no_caller)",
    # Everything else.
    "account_deletion_command": "account_deletion_repo: the command dict carries user_id",
    "account_invitation": "account_invitation_service: account_id, invited_by",
    "authorization_probe_aggregate": "security_audit_repo.project_audit_event: actor fingerprints",
    "capability_grant_revision": "capability_repo: a legacy revision copied as it was stored",
    "curriculum_analytics_signal": "curriculum_analytics_service: metadata.studentHash, a digest",
    "curriculum_audit_event": "curriculum_ops_service: authored-content audit, operator fields",
    "curriculum_migration_evidence": "curriculum_ops_service: migration evidence, operator fields",
    "curriculum_pointer": "curriculum_ops_repo: manifest, version, updated_by",
    "curriculum_publish_manifest": "curriculum_ops_service: authored-content manifest",
    "curriculum_version": "curriculum_ops_service: authored-content version",
    "explanation_audit_event": "explanations._audit: action, versions, reason, at; no account",
    "explanation_import": "explanations.apply_import: import id, rows of unit/version ids",
    "learning_assignment": "adaptive_learning_service: student_id, created_by; repo adds owner_id",
    "moderation_event": "moderation_service._event: actor_id, student_id",
    "practice_quiz_paper": "practice_repo: the quiz scope's lesson/unit ids",
    "privileged_identity_command": "privileged_identity_service: target_id (a digest), approved_by",
    "provider_usage_evidence": "allowance_repo: cache token counts",
    "security_audit_event": "security_audit_repo.project_audit_event: actor fingerprints",
    "subscription_billing": "subscription_service: the stored billing row, re-put",
    "subscription_billing_event": "subscription_service: parent_id, provider fields",
    "teacher_activation_command": "teacher_application_service: user_id, verified_email",
    "teacher_activation_invitation": "teacher_application_service: application ids",
    "teacher_application_review": "teacher_application_service: reviewer_id",
    "teacher_application_version": "teacher_application_service: the applicant's answers",
    "upload_code": "upload_code_service: owner_id",
}


def _declared(entry: DataType) -> set[str]:
    attributes = {pointer.attribute for pointer in entry.accounts}
    return attributes | {item.attribute for item in entry.not_pointers}


def test_every_account_field_a_writer_writes_is_declared():
    fields = written_fields(ROOT)
    undeclared = {
        name: sorted(
            attribute
            for attribute in written.fields
            if looks_like_account(attribute) and attribute not in _declared(CATALOG[name])
        )
        for name, written in sorted(fields.items())
    }
    undeclared = {name: found for name, found in undeclared.items() if found}
    assert not undeclared, (
        "writers write these account-looking attributes, which their catalog entry neither "
        "declares as a pointer nor lists as a NotPointer with its reason: "
        f"{json.dumps(undeclared, indent=1)}"
    )


def test_every_writer_the_scan_cannot_read_is_read_by_hand():
    fields = written_fields(ROOT)
    opaque = {name for name, written in fields.items() if written.opaque}
    assert sorted(opaque - FIELDS_READ_BY_HAND.keys()) == [], (
        "a writer spreads a dict the scan cannot follow: read its fields, declare them in the "
        "catalog entry, and say in FIELDS_READ_BY_HAND where they come from"
    )
    assert sorted(FIELDS_READ_BY_HAND.keys() - opaque) == [], "stale FIELDS_READ_BY_HAND"


def test_a_field_is_a_pointer_or_not_never_both():
    both = {
        name: sorted(
            {pointer.attribute for pointer in entry.accounts}
            & {item.attribute for item in entry.not_pointers}
        )
        for name, entry in CATALOG.items()
    }
    assert not {name: found for name, found in both.items() if found}
    assert all(item.reason.strip() for entry in CATALOG.values() for item in entry.not_pointers)


def test_nothing_writes_target_user_id():
    """`target_user_id` leaves the rules (#586 decision 4) because no writer sets it."""
    import subprocess

    hits = subprocess.run(
        ["git", "grep", "-n", "target_user_id", "--", "src/stoa"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.splitlines()
    readers = {"src/stoa/db/repositories/account_deletion_repo.py"}
    assert {line.split(":", 1)[0] for line in hits} <= readers, hits
    assert not any("target_user_id" in written.fields for written in written_fields(ROOT).values())


def test_the_scan_reads_the_fields_beside_an_entity_type(tmp_path):
    source = tmp_path / "src" / "stoa"
    source.mkdir(parents=True)
    (source / "repo.py").write_text(
        "\n".join(
            [
                "def put(table, owner, extra):",
                "    base = {'student_id': owner}",
                "    item = {'PK': owner, 'SK': 'A', 'entity_type': 'kind_a', **base,",
                "            'metadata': {'parent_id': owner}}",
                "    item['teacher_id'] = owner",
                "    table.put_item(Item=item)",
                "    table.put_item(Item={'entity_type': 'kind_b', **extra})",
                "",
                "def count(table, owner):",
                "    table.update_item(",
                "        Key={'PK': owner, 'SK': 'C'},",
                "        UpdateExpression='SET entity_type = :e, #o = :o ADD hits :one',",
                "        ExpressionAttributeNames={'#o': 'owner_id'},",
                "        ExpressionAttributeValues={':e': 'kind_c', ':o': owner, ':one': 1},",
                "    )",
                "",
            ]
        ),
        encoding="utf-8",
    )
    fields = written_fields(tmp_path)
    assert {"PK", "SK", "student_id", "metadata", "metadata.parent_id", "teacher_id"} <= fields[
        "kind_a"
    ].fields
    assert fields["kind_b"].opaque == {"src/stoa/repo.py::put": ["extra"]}
    assert fields["kind_c"].fields == {"owner_id", "hits"}


# -- the rule functions ------------------------------------------------------------------------


def test_ids_are_exact_and_never_hold_a_key_separator():
    row = {"PK": "CONV#c", "SK": "CONV", "entity_type": "conversation"}
    assert data_catalog.mentions({**row, "student_id": " padded "}) == {" padded ": OWNER}
    for value in ("a#b", "operator:agent_mcp", "a/b", "", "   ", 7, None):
        assert data_catalog.mentions({**row, "student_id": value}) == {}
    with pytest.raises(ValueError):
        data_catalog.names(row, "operator:agent_mcp")
    assert data_catalog.names({**row, "student_id": "s"}, "s")
    assert not data_catalog.names({**row, "student_id": "s"}, " s")


def test_owner_wins_over_reference():
    row = {
        "PK": "CONV#c",
        "SK": "REQUEST",
        "entity_type": "help_request",
        "student_id": "s",
        "teacher_id": "s",
        "previous_dispatch_teacher_ids": ["t1", "t2"],
    }
    assert data_catalog.mentions(row) == {"s": OWNER, "t1": REFERENCE, "t2": REFERENCE}


def test_each_pointer_shape_reads_its_ids():
    profile = {
        "PK": "USER#p",
        "SK": "PROFILE",
        "user_id": "p",
        "children": {"c1": {"user_id": "c2"}},
        "child_summaries": [{"student_id": "c3"}, {"child_id": "c4"}, "not-an-entry"],
    }
    assert data_catalog.mentions(profile) == {
        "p": OWNER,
        "c1": REFERENCE,
        "c2": REFERENCE,
        "c3": REFERENCE,
        "c4": REFERENCE,
    }
    grant = {"PK": "CAP#g", "SK": "V", "entity_type": "capability_grant_current", "user_id": "a"}
    assert data_catalog.mentions({**grant, "scope": "student:s"}) == {"a": OWNER, "s": OWNER}
    assert data_catalog.mentions({**grant, "scope": "student/s"}) == {"a": OWNER, "s": OWNER}
    assert data_catalog.mentions({**grant, "scope": "s"}) == {"a": OWNER}
    assert data_catalog.mentions({**grant, "scope": "global"}) == {"a": OWNER}
    sign_in = {"PK": "USER#u", "SK": "SIGNIN#jti", "entity_type": "auth_sign_in_session"}
    assert data_catalog.mentions(sign_in) == {"u": OWNER}
    link = {"PK": "PARENT#p", "SK": "CHILD#s", "entity_type": "parent_student_link"}
    assert data_catalog.mentions(link) == {"s": OWNER}
    event = {
        "PK": "NOTIFICATION#e",
        "SK": "META",
        "entity_type": "notification_event",
        "owner_id": "o",
        "metadata": {"student_id": "s", "teacher_id": "t", "filters": {"student_id": "x"}},
    }
    assert data_catalog.mentions(event) == {"o": OWNER, "s": OWNER, "t": REFERENCE}
    job = {
        "PK": "REPORT_RECOVERY_JOB#j",
        "SK": "AUDIT#1#e",
        "entity_type": "REPORT_RECOVERY_JOB_AUDIT_EVENT",
        "metadata": {"filters": {"parent_id": "p"}, "result_filters": ["ignored"]},
    }
    assert data_catalog.mentions(job) == {"p": OWNER}


def test_an_unknown_row_names_nobody_unless_asked_strictly():
    row = {"PK": "SOMETHING#x", "SK": "NEW", "entity_type": "brand_new_kind", "owner_id": "o"}
    assert data_catalog.mentions(row) == {}
    with pytest.raises(data_catalog.UnknownDataType):
        data_catalog.mentions_strict(row)
    untyped = {"PK": "NOBODY_KNOWS#x", "SK": "ROW", "owner_id": "o"}
    with pytest.raises(data_catalog.UnknownDataType):
        data_catalog.mentions_strict(untyped)
    tombstone = {
        "PK": "QUESTION#q",
        "SK": "META",
        "entity_type": "question_deletion_tombstone",
        "status": "deleted",
    }
    assert data_catalog.data_type_of(tombstone) is data_catalog.DELETION_TOMBSTONES
    assert data_catalog.mentions_strict(tombstone) == {}


# -- 3. pointers read ---------------------------------------------------------------------------------

# A key of each kind as its writer builds it, where today's rules read the key
# (a practice partition, a report family, a link SK). `{a}` is the account the
# key names. Any other entry gets a neutral key no rule reads.
SAMPLE_KEYS: Mapping[str, tuple[str, str]] = {
    "auth_sign_in_session": ("USER#{a}", "SIGNIN#jti"),
    "parent_student_link": ("PARENT#{o}", "CHILD#{a}"),
    "rate_admission_operation": ("USAGE#{a}", "VOICE_QUOTA_OP#op"),
    "rate_counter": ("USAGE#{a}", "VOICE#2026-11"),
    "chat_quota_operation": ("USAGE#{a}", "CHAT_QUOTA_OP#c"),
    "usage_ledger_event": ("USAGE_LEDGER#{a}", "EVENT#ask#2026-11#k"),
    "practice_progress": ("PROGRESS#{a}", "LESSON#l"),
    "study_day": ("ACTIVITY#{a}", "STUDY_DAY#2026-11-01"),
    "lit_unit": ("ACTIVITY#{a}", "LIT_UNIT#u"),
    "lit_ledger": ("ACTIVITY#{a}", "LIT_LEDGER"),
    "practice_quiz_paper": ("QUIZ#{a}", "QUIZ_PAPER#q"),
    "practice_quiz_credential": ("QUIZ#{a}", "QUIZ_CREDENTIAL#c"),
    "practice_star_quiz_cooldown": ("QUIZ#{a}", "STAR_QUIZ_COOLDOWN#u#q"),
    "practice_star_quiz_loss": ("QUIZ#{a}", "STAR_QUIZ_LOST#u#q"),
    "practice_star_quiz_pass": ("QUIZ#{a}", "STAR_QUIZ_PASS#u"),
    "review_card": ("REVIEW#{a}", "CARD#c"),
    "learning_memory_snapshot": ("LEARNING_MEMORY#{a}", "SUBJECT#math#TOPIC#t"),
    "curriculum_signal_owner_manifest": ("CURRICULUM_SIGNAL_OWNER#{a}", "SIGNAL#s"),
    "conversation": ("CONV#c", "CONV"),
    "conversation_message": ("CONV#c", "MSG#m"),
    "conversation_teacher_note": ("CONV#c", "NOTE#n"),
    "message_command": ("CONV#c", "MESSAGE_COMMAND#i"),
    "help_request": ("CONV#c", "HELP_REQUEST"),
    "asked_knowledge_points": ("CONV#c", "KNOWLEDGE#m"),
    "attachment_association": ("ATTACHMENT#t", "REF#CONVERSATION#c#MESSAGE#m"),
    "REPORT_AUDIT_EVENT": ("REPORT#r", "AUDIT#2026-11-01#e"),
    "REPORT_RECOVERY_JOB": ("REPORT_RECOVERY_JOB#j", "SUMMARY"),
    "REPORT_RECOVERY_JOB_AUDIT_EVENT": ("REPORT_RECOVERY_JOB#j", "AUDIT#2026-11-01#e"),
    "REPORT_RECOVERY_JOB_TARGET": ("REPORT_RECOVERY_JOB#j", "TARGET#00000#t"),
    "report_email_intent": ("USER#{a}", "REPORT_EMAIL#op"),
    "report_object_intent": ("USER#{a}", "REPORT_OBJECT#op#pdf"),
    "user_profile": ("USER#{a}", "PROFILE"),
    "practice_attempt": ("ATTEMPTS#{a}", "ATTEMPT#x"),
    "practice_attempt_rollup": ("ATTEMPTS#{a}", "ROLLUP#L#l#U#u"),
    "practice_attempt_rollup_state": ("ATTEMPTS#{a}", "ROLLUP#!STATE"),
    "usage_counter": ("USAGE#{a}", "QUESTION#2026-11-01"),
    "attachment_storage_usage": ("STORAGE#{a}", "USAGE"),
    "report_summary": ("REPORT#r", "SUMMARY"),
    "legacy_untyped_progress": ("PROGRESS#{a}", "TOPIC#t"),
    "legacy_untyped_review": ("REVIEW#{a}", "CARD#c"),
    "legacy_untyped_activity": ("ACTIVITY#{a}", "DAY#2026-11-01"),
    "legacy_untyped_quiz": ("QUIZ#{a}", "QUIZ#q"),
    "legacy_untyped_usage_ledger": ("USAGE_LEDGER#{a}", "EVENT#e"),
    "legacy_untyped_practice": ("PRACTICE#p", "META"),
    "legacy_untyped_practice_attempt": ("PRACTICE_ATTEMPT#p", "META"),
    "legacy_untyped_practice_progress": ("PRACTICE_PROGRESS#p", "META"),
}

KEY_ACCOUNT = "keyed-587"


def _base(entry: DataType) -> dict[str, Any]:
    pk, sk = SAMPLE_KEYS.get(entry.name, (f"PARITY#{entry.name}", "ROW"))
    row: dict[str, Any] = {
        "PK": pk.format(a=KEY_ACCOUNT, o=OTHER),
        "SK": sk.format(a=KEY_ACCOUNT, o=OTHER),
    }
    if entry.untyped_key is None:
        row["entity_type"] = (
            entry.name if not entry.name.startswith("*") else "question_deletion_tombstone"
        )
    return row


def _set(row: dict[str, Any], path: str, value: Any) -> None:
    *parents, last = path.split(".")
    holder = row
    for name in parents:
        holder = holder.setdefault(name, {})
    holder[last] = value


def _probe(entry: DataType, label: str, **changes: Any) -> tuple[str, dict[str, Any]]:
    row = _base(entry)
    for path, value in changes.items():
        _set(row, path.replace("__", "."), value)
    return label, row


def _pointer_probes(entry: DataType) -> list[tuple[str, dict[str, Any]]]:
    """Rows of `entry`'s kind, each with `PROBE` in one of its declared pointers."""
    rows: list[tuple[str, dict[str, Any]]] = []
    for pointer in entry.accounts:
        match pointer:
            case Field(path=path):
                rows.append(_probe(entry, path, **{path.replace(".", "__"): PROBE}))
            case Ids(path=path):
                rows.append(_probe(entry, path, **{path: [OTHER, PROBE]}))
            case Summaries(path=path):
                rows.append(_probe(entry, f"{path}{{}}", **{path: {PROBE: {"user_id": OTHER}}}))
                rows.append(_probe(entry, f"{path}[]", **{path: [{"student_id": PROBE}]}))
            case KeyId(key=key, prefix=prefix):
                rows.append(_probe(entry, key, **{key: f"{prefix}{PROBE}"}))
            case ScopeId(prefixes=prefixes):
                for prefix in prefixes:
                    rows.append(_probe(entry, f"scope {prefix}", scope=f"{prefix}{PROBE}"))
    return rows


def _entries() -> list[DataType]:
    return [*CATALOG.values(), *UNTYPED]


@pytest.mark.parametrize("entry", _entries(), ids=lambda entry: entry.name)
def test_every_declared_pointer_is_read(entry):
    for label, row in _pointer_probes(entry):
        assert PROBE in data_catalog.mentions(row), (label, row)

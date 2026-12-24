from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from stoa.routers import admin
from actor_helpers import install_actor_overrides
from stoa.services import curriculum_migration_service, curriculum_ops_service
from stoa.services.curriculum_errors import CurriculumErrorCode
from rule_violation_helpers import assert_violation


def _app_for_user(user: dict) -> FastAPI:
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    install_actor_overrides(app, user)
    return app


def _operator_user(*capabilities: str, role: str = "teacher", sub: str = "migration-operator-1") -> dict:
    return {
        "sub": sub,
        "role": role,
        "capabilities": {capability: "granted" for capability in capabilities},
    }


def _manifest(
    *,
    public_id: str = "lesson-migration-1",
    expected_published_version_id=None,
    publish: bool | None = False,
) -> dict:
    row = {
        "publicLessonId": public_id,
        "title": "Migration lesson",
        "objective": "Solve migration equations.",
        "description": "Imported from approved source material.",
        "subjectId": "math",
        "topicId": "linear-equations",
        "unitId": "unit-linear",
        "gradeLevel": "lower_secondary",
        "difficulty": "standard",
        "estimatedMinutes": 15,
        "language": "neutral",
        "publish": publish,
        "rollbackHint": "restore previous published pointer",
        "exercises": [
            {
                "exerciseId": "exercise-migration-1",
                "prompt": "Solve x + 2 = 7.",
                "answerKey": "x = 5",
                "explanation": "Subtract 2 from both sides.",
                "difficulty": "standard",
                "order": 1,
            }
        ],
    }
    if expected_published_version_id is not ...:
        row["expectedPublishedVersionId"] = expected_published_version_id
    return {
        "source": {
            "sourceId": "approved-curriculum-pack",
            "sourceVersion": "2026-07",
            "sourceType": "manifest",
        },
        "operatorNote": "approved import",
        "lessons": [row],
    }


def _install_curriculum_repo(monkeypatch):
    versions: dict[tuple[str, str], dict] = {}
    pointers: dict[str, dict] = {}
    # What students read; an import must leave it alone.
    projections: list[tuple[dict, dict]] = []
    audits: list[tuple[str, dict]] = []
    evidence: dict[str, dict] = {}
    repo = curriculum_migration_service.curriculum_ops_repo

    def put_version(item):
        versions[(item["public_id"], item["version_id"])] = dict(item)

    def get_version(public_id, version_id):
        item = versions.get((public_id, version_id))
        return dict(item) if item else None

    monkeypatch.setattr(repo, "put_version", put_version)
    monkeypatch.setattr(repo, "get_version", get_version)
    monkeypatch.setattr(repo, "get_pointer", lambda public_id: dict(pointers.get(public_id, {})))
    monkeypatch.setattr(
        repo,
        "put_published_projection",
        lambda version, manifest: projections.append((dict(version), dict(manifest))),
    )
    monkeypatch.setattr(repo, "append_audit_event", lambda public_id, event: audits.append((public_id, dict(event))))
    monkeypatch.setattr(repo, "put_migration_evidence", lambda item: evidence.update({item["migration_id"]: dict(item)}))
    monkeypatch.setattr(repo, "get_migration_evidence", lambda migration_id: evidence.get(migration_id))
    # The migrated lesson's unit has to exist for the attribution check it now carries.
    unit = {
        "unit_id": "unit-linear",
        "topic_id": "linear-equations",
        "subject_id": "math",
        "prerequisite_unit_ids": [],
    }
    monkeypatch.setattr(
        repo,
        "get_practice_unit",
        lambda unit_id: dict(unit) if unit_id == unit["unit_id"] else None,
    )
    monkeypatch.setattr(repo, "list_practice_units", lambda: [dict(unit)])
    return {
        "versions": versions,
        "pointers": pointers,
        "projections": projections,
        "audits": audits,
        "evidence": evidence,
    }


def test_curriculum_migration_dry_run_is_non_mutating(monkeypatch):
    state = _install_curriculum_repo(monkeypatch)
    client = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY))
    )

    response = client.post("/admin/curriculum/migrations/dry-run", json=_manifest())

    assert response.status_code == 200
    body = response.json()
    assert body["publishReady"] is True
    assert body["summary"] == {
        "total": 1,
        "creates": 1,
        "updates": 0,
        "skips": 0,
        "conflicts": 0,
        "errors": 0,
        "missingTitles": 1,
    }
    # The manifest names its lesson in German only (#661).
    assert body["rows"][0]["missingTitleLocales"] == ["en", "fr", "it"]
    assert body["rows"][0]["action"] == "create"
    assert state["versions"] == {}
    assert state["pointers"] == {}
    assert state["evidence"] == {}


def test_curriculum_migration_requires_operator_or_publisher_capability(monkeypatch):
    state = _install_curriculum_repo(monkeypatch)
    ordinary_teacher = TestClient(_app_for_user({"sub": "teacher-1", "role": "teacher"}))
    student_with_capability = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY, role="student"))
    )

    denied_teacher = ordinary_teacher.post("/admin/curriculum/migrations/dry-run", json=_manifest())
    denied_student = student_with_capability.post("/admin/curriculum/migrations/dry-run", json=_manifest())

    assert denied_teacher.status_code == 403
    assert denied_teacher.json()["detail"]["code"] == "action_not_allowed"
    assert denied_student.status_code == 403
    assert state["versions"] == {}


def test_curriculum_migration_apply_writes_content_evidence_and_audit(monkeypatch):
    state = _install_curriculum_repo(monkeypatch)
    client = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY))
    )
    manifest = _manifest()

    dry_run = client.post("/admin/curriculum/migrations/dry-run", json=manifest).json()
    applied = client.post(
        f"/admin/curriculum/migrations/{dry_run['migrationId']}/apply",
        json={"manifest": manifest, "confirmationToken": dry_run["confirmationToken"]},
    )
    evidence = client.get(f"/admin/curriculum/migrations/{dry_run['migrationId']}")

    assert applied.status_code == 200
    assert applied.json()["status"] == "applied"
    assert applied.json()["idempotent"] is False
    # A draft for the review flow: nothing is live yet.
    assert state["pointers"] == {} and state["projections"] == []
    [version] = state["versions"].values()
    assert version["version_id"].startswith("lessonv_mig_")
    assert version["state"] == "draft" and version["review_state"] is None
    assert [event["operation"] for _, event in state["audits"]] == ["migration_apply"]
    assert state["evidence"][dry_run["migrationId"]]["rows"][0]["rollback"]["newVersionId"].startswith("lessonv_mig_")
    assert evidence.status_code == 200
    assert evidence.json()["migrationId"] == dry_run["migrationId"]


def test_curriculum_migration_apply_is_idempotent_after_evidence(monkeypatch):
    state = _install_curriculum_repo(monkeypatch)
    client = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY))
    )
    manifest = _manifest()
    dry_run = client.post("/admin/curriculum/migrations/dry-run", json=manifest).json()
    payload = {"manifest": manifest, "confirmationToken": dry_run["confirmationToken"]}

    first = client.post(f"/admin/curriculum/migrations/{dry_run['migrationId']}/apply", json=payload)
    second = client.post(f"/admin/curriculum/migrations/{dry_run['migrationId']}/apply", json=payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["idempotent"] is True
    assert len(state["versions"]) == 1
    assert len(state["audits"]) == 1
    assert len(state["evidence"]) == 1


def test_curriculum_migration_apply_requires_confirmation_token(monkeypatch):
    state = _install_curriculum_repo(monkeypatch)
    client = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY))
    )
    manifest = _manifest()
    dry_run = client.post("/admin/curriculum/migrations/dry-run", json=manifest).json()

    response = client.post(
        f"/admin/curriculum/migrations/{dry_run['migrationId']}/apply",
        json={"manifest": manifest, "confirmationToken": "wrong-token"},
    )

    assert_violation(response, CurriculumErrorCode.MIGRATION_CONFIRMATION_MISMATCH)
    assert state["versions"] == {}


def test_curriculum_migration_reports_conflicts_and_blocks_apply(monkeypatch):
    state = _install_curriculum_repo(monkeypatch)
    state["pointers"]["lesson-migration-1"] = {
        "public_id": "lesson-migration-1",
        "published_version_id": "current-version",
    }
    client = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY))
    )
    manifest = _manifest(expected_published_version_id="stale-version")

    dry_run = client.post("/admin/curriculum/migrations/dry-run", json=manifest)
    applied = client.post(
        f"/admin/curriculum/migrations/{dry_run.json()['migrationId']}/apply",
        json={"manifest": manifest, "confirmationToken": dry_run.json()["confirmationToken"]},
    )

    assert dry_run.status_code == 200
    assert dry_run.json()["publishReady"] is False
    assert dry_run.json()["summary"]["conflicts"] == 1
    assert dry_run.json()["rows"][0]["conflicts"][0]["code"] == "published_pointer_mismatch"
    assert applied.status_code == 409
    assert state["versions"] == {}


@pytest.mark.parametrize("field", ["publish", "publishIntent", "publish_intent"])
def test_a_manifest_that_asks_to_publish_is_refused_and_writes_nothing(monkeypatch, field):
    state = _install_curriculum_repo(monkeypatch)
    client = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.PUBLISHER_CAPABILITY))
    )
    manifest = _manifest(publish=None)
    manifest["lessons"][0][field] = True

    dry_run = client.post("/admin/curriculum/migrations/dry-run", json=manifest)
    applied = client.post(
        f"/admin/curriculum/migrations/{dry_run.json()['migrationId']}/apply",
        json={"manifest": manifest, "confirmationToken": dry_run.json()["confirmationToken"]},
    )

    assert dry_run.status_code == 200
    assert dry_run.json()["publishReady"] is False
    assert dry_run.json()["rows"][0]["action"] == "conflict"
    assert dry_run.json()["rows"][0]["conflicts"] == [{"code": "publish_not_allowed"}]
    assert_violation(applied, CurriculumErrorCode.MIGRATION_NOT_READY)
    assert state["versions"] == {} and state["pointers"] == {} and state["projections"] == []
    assert state["evidence"] == {} and state["audits"] == []


def test_a_manifest_keeps_the_id_it_was_applied_under(monkeypatch):
    """The id is a hash of the manifest; a changed one would import an applied manifest again."""
    _install_curriculum_repo(monkeypatch)
    operator = _operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY)

    preview = curriculum_migration_service.dry_run(_manifest(), operator)

    assert preview["migrationId"] == "migration_11a5be872a0105c5"


def test_curriculum_migration_reports_validation_failures(monkeypatch):
    state = _install_curriculum_repo(monkeypatch)
    client = TestClient(
        _app_for_user(_operator_user(curriculum_ops_service.MIGRATION_OPERATOR_CAPABILITY))
    )
    manifest = _manifest()
    manifest["lessons"][0]["exercises"] = []

    response = client.post("/admin/curriculum/migrations/dry-run", json=manifest)

    assert response.status_code == 200
    assert response.json()["publishReady"] is False
    assert response.json()["summary"]["errors"] == 1
    assert response.json()["rows"][0]["validationIssues"][0]["field"] == "exercises"
    assert state["versions"] == {}

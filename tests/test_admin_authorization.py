from __future__ import annotations

from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
import pytest

from audit_helpers import MemoryAuthorizationAuditSink
from stoa.deps import get_actor, get_authorization_audit_sink
from stoa.main import app as main_app
from stoa.routers import admin, notifications as notifications_router
from stoa.services import notifications
from stoa.routers.admin import privileged_identities as admin_privileged_identities, recovery_jobs as admin_recovery_jobs, users as admin_users
from stoa.db.repositories import parent_link_repo, report_repo
from stoa.security.admin_authorization import admin_operation, classify_admin_route
from stoa.security.authorization import ResourceRef, operator_capability_permits, project_support_lookup
from stoa.security.identity import AccountStatus, Actor, CanonicalRole, CapabilityGrant
from stoa.services.current_relationship import Standing, Verdict
from rule_violation_helpers import assert_violation


def _actor(*capabilities: str, scope: str = "global") -> Actor:
    return Actor(
        "admin-1",
        "https://identity.test",
        "admin-subject",
        CanonicalRole.ADMIN,
        AccountStatus.ACTIVE,
        "admin",
        tuple(CapabilityGrant(capability, scope, 1) for capability in capabilities),
    )


def _actor_with_grants(capability: str, *scopes: str) -> Actor:
    actor = _actor(capability)
    return Actor(
        actor.user_id, actor.issuer, actor.subject, actor.role, actor.account_status,
        actor.cognito_group,
        tuple(CapabilityGrant(capability, scope, index + 1) for index, scope in enumerate(scopes)),
    )


def _registered_admin_routes() -> list[tuple[str, str, APIRoute]]:
    rows = []
    for route in main_app.routes:
        if not isinstance(route, APIRoute) or not route.path.startswith("/admin"):
            continue
        for method in sorted(route.methods - {"HEAD", "OPTIONS"}):
            rows.append((method, route.path, route))
    return rows


REGISTERED_ADMIN_ROUTES = _registered_admin_routes()


@pytest.mark.parametrize("method,path,route", REGISTERED_ADMIN_ROUTES)
def test_registered_admin_router_has_exact_executable_policy_and_controls(method, path, route):
    policy = classify_admin_route(method, path)
    assert policy.capability
    assert policy.purpose.value
    assert policy.action.value
    assert sum(dep.call is admin_operation for dep in route.dependant.dependencies) == 1

    ref = ResourceRef(policy.resource_type, "global", "admin-1", relationship_known=True)
    assert operator_capability_permits(
        _actor(policy.capability),
        capability=policy.capability,
        resource=ref,
        action=policy.action,
        purpose=policy.purpose,
    )
    assert not operator_capability_permits(
        _actor("wrong_capability"),
        capability=policy.capability,
        resource=ref,
        action=policy.action,
        purpose=policy.purpose,
    )


def test_registered_admin_router_table_is_complete_across_main_registrations():
    keys = [(method, path) for method, path, _route in REGISTERED_ADMIN_ROUTES]
    assert len(keys) == len(set(keys)) == 90
    assert ("GET", "/admin/notifications") in keys
    assert ("GET", "/admin/notifications/delivery-status") in keys
    assert ("PATCH", "/admin/curriculum/units/{unit_id}") not in keys
    # Card 002-D: every account command is an admin-capability route, not a role check.
    for account_route in (
        ("POST", "/admin/users"),
        ("POST", "/admin/users/invitations"),
        ("POST", "/admin/trial-invitations"),
        ("POST", "/admin/users/invitations/{invitation_id}/reissue"),
        ("DELETE", "/admin/users/invitations/{invitation_id}"),
        ("POST", "/admin/users/{user_id}/password-reset"),
        ("POST", "/admin/users/{user_id}/status"),
        ("POST", "/admin/users/parent-links"),
        # #239: setting or extending an account's usage period.
        ("POST", "/admin/users/{user_id}/usage-period/extensions"),
        ("PUT", "/admin/users/{user_id}/usage-period"),
    ):
        assert account_route in keys, account_route
        assert classify_admin_route(*account_route).capability == "admin_identity_manager"
    # Reading a period, and the ending-soon list, are support lookups - not the
    # usage-ledger inspector the `/admin/usage` prefix would otherwise give it.
    for lookup_route in (
        ("GET", "/admin/users/{user_id}/usage-period"),
        ("GET", "/admin/usage-periods"),
    ):
        assert lookup_route in keys, lookup_route
        assert classify_admin_route(*lookup_route).capability == "student_support_lookup"
    assert all(classify_admin_route(method, path) for method, path in keys)


def test_identity_user_usage_subscription_binding_and_curriculum_capabilities_are_distinct():
    expected = {
        ("POST", "/admin/privileged-identities/admins"): "admin_identity_manager",
        ("GET", "/admin/users"): "student_support_lookup",
        ("GET", "/admin/usage/students/{student_id}/events"): "usage_event_inspector",
        ("POST", "/admin/subscriptions/billing/{parent_id}/refunds"): "billing_refund_executor",
        ("POST", "/admin/parent-links/revoke"): "parent_binding_repairer",
        ("POST", "/admin/curriculum/lessons/{public_lesson_id}/publish"): "curriculum_publisher",
    }
    assert {
        key: classify_admin_route(*key).capability
        for key in expected
    } == expected


REVOKE = "/admin/parent-links/revoke"
REVOKE_BODY = {
    "parent_id": "parent-1",
    "student_id": "student-1",
    "reason": "guardian withdrew consent",
}


def _closed_verdict(parent_id: str, student_id: str) -> Verdict:
    return Verdict(
        Standing.KNOWN,
        parent_id,
        student_id,
        relationship="child",
        status="rejected",
        source="parent_student_link",
        version="2026-11-07T00:00:00+00:00",
    )


def _stub_revoke(monkeypatch, effects: list, *, conflict: bool = False) -> None:
    def revoke(parent_id, student_id, **values):
        effects.append(("revoke", parent_id, student_id))
        if conflict:
            raise parent_link_repo.ParentLinkConflict("parent link close refused")
        return _closed_verdict(parent_id, student_id)

    monkeypatch.setattr(admin_users.current_relationship, "revoke", revoke)
    monkeypatch.setattr(
        admin_users, "_record_account_admin_event", lambda **values: effects.append(("audit", values))
    )


def _revoke_app(actor: Actor, sink: MemoryAuthorizationAuditSink | None = None) -> FastAPI:
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = (
        (lambda: sink) if sink is not None else MemoryAuthorizationAuditSink
    )
    app.dependency_overrides[get_actor] = lambda: actor
    return app


def test_parent_link_revoke_requires_canonical_admin_and_redacts_conflict(monkeypatch):
    effects: list = []
    _stub_revoke(monkeypatch, effects, conflict=True)
    payload = {
        "parent_id": "parent-private-canary",
        "student_id": "student-private-canary",
        "reason": "approved lifecycle command private-canary",
    }
    parent = Actor(
        "parent-1",
        "https://identity.test",
        "parent-subject",
        CanonicalRole.PARENT,
        AccountStatus.ACTIVE,
        "parent",
        (CapabilityGrant("parent_binding_repairer", "global", 1),),
    )

    denied = TestClient(_revoke_app(parent)).post(REVOKE, json=payload)
    assert denied.status_code == 403
    assert effects == []

    conflict = TestClient(_revoke_app(_actor("parent_binding_repairer"))).post(
        REVOKE, json=payload
    )
    body = assert_violation(conflict, "link_revoke_conflict")
    assert set(body) >= {"code", "message", "correlationId"}
    assert "private-canary" not in conflict.text
    assert [kind for kind, *_ in effects] == ["revoke"]


def test_support_lookup_projection_is_d15_only():
    projection = project_support_lookup(
        account={"account_status": "active", "email": "secret@example.test", "answers": ["secret"]},
        binding={"status": "active", "report": "private"},
        denial_code="none",
        correlation_id="corr-1",
        support_id="support-1",
    )
    assert set(projection) == {"accountState", "bindingState", "denialCode", "correlationId", "supportId"}
    assert "secret" not in repr(projection)


def test_report_target_scope_denies_before_lookup_or_mutation(monkeypatch):
    calls = []
    monkeypatch.setattr(
        report_repo,
        "get_report_for_child_by_week",
        lambda *args: calls.append(args),
    )
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    app.dependency_overrides[get_actor] = lambda: _actor(
        "report_metadata_reader", scope="student:student-other"
    )
    response = TestClient(app).get(
        "/admin/reports/parent-1/student-1/2026-06-01/ops"
    )
    assert response.status_code == 403
    assert calls == []


def test_parent_link_body_target_exact_scope_allows_before_mutation(monkeypatch):
    effects: list = []
    _stub_revoke(monkeypatch, effects)
    app = _revoke_app(_actor("parent_binding_repairer", scope="student:student-1"))

    response = TestClient(app).post(REVOKE, json=REVOKE_BODY)

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "rejected"
    assert [kind for kind, *_ in effects] == ["revoke", "audit"]


def test_parent_link_other_student_scope_denies_before_any_write(monkeypatch):
    effects: list = []
    _stub_revoke(monkeypatch, effects)
    app = _revoke_app(_actor("parent_binding_repairer", scope="student:student-other"))

    response = TestClient(app).post(REVOKE, json=REVOKE_BODY)

    assert response.status_code == 403
    assert effects == []


def test_parent_link_wrong_capability_denies_before_any_relationship_read_or_write(
    monkeypatch,
):
    effects: list = []
    _stub_revoke(monkeypatch, effects)
    sink = MemoryAuthorizationAuditSink()
    app = _revoke_app(_actor("student_support_lookup"), sink)

    response = TestClient(app).post(REVOKE, json=REVOKE_BODY)

    assert response.status_code == 403
    assert effects == []
    assert len(sink.events) == 1


def test_parent_link_revoke_persists_target_audit_before_effect(monkeypatch):
    sink = MemoryAuthorizationAuditSink()
    effects: list = []

    def revoke(parent_id, student_id, **values):
        effects.append(("revoke", len(sink.events)))
        return _closed_verdict(parent_id, student_id)

    monkeypatch.setattr(admin_users.current_relationship, "revoke", revoke)
    monkeypatch.setattr(admin_users, "_record_account_admin_event", lambda **values: None)
    app = _revoke_app(_actor("parent_binding_repairer", scope="student:student-1"), sink)

    assert TestClient(app).post(REVOKE, json=REVOKE_BODY).status_code == 200
    # The authorization decision was durable before the link was touched.
    assert effects == [("revoke", 1)]
    assert len(sink.events) == 1


def test_bulk_body_targets_are_all_of_and_duplicate_safe(monkeypatch):
    mutations = []
    monkeypatch.setattr(report_repo, "get_report_for_child_by_week", lambda *args: mutations.append(("lookup", args)) or {
        "report_id": "report-1", "parent_id": args[0], "student_id": args[1], "week_start": args[2]
    })
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    app.dependency_overrides[get_actor] = lambda: _actor_with_grants(
        "report_recovery_operator", "student:student-1"
    )
    client = TestClient(app)
    payload = {"reports": [
        {"parent_id": "parent-1", "student_id": "student-1", "week_start": "2026-06-01"},
        {"parent_id": "parent-2", "student_id": "student-2", "week_start": "2026-06-08"},
    ]}
    for reports in (payload["reports"], list(reversed(payload["reports"]))):
        assert client.post(
            "/admin/reports/bulk-resend", json={"reports": reports}
        ).status_code == 403
        assert mutations == []
    duplicate = {"reports": [payload["reports"][0], payload["reports"][0]]}
    assert client.post("/admin/reports/bulk-resend", json=duplicate).status_code == 403
    assert mutations == []
    assert client.post("/admin/reports/bulk-resend", json={"reports": []}).status_code == 422
    assert client.post(
        "/admin/reports/bulk-resend", json={"reports": [payload["reports"][0]] * 26}
    ).status_code == 422
    assert client.post(
        "/admin/reports/bulk-resend",
        json={"reports": [{"parent_id": "parent-1", "student_id": "student-1"}]},
    ).status_code == 422
    assert mutations == []


def test_bulk_body_targets_persist_every_allow_before_first_effect(monkeypatch):
    sink = MemoryAuthorizationAuditSink()
    effects = []
    monkeypatch.setattr(report_repo, "get_report_for_child_by_week", lambda *args: effects.append(args) or None)
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = lambda: sink
    app.dependency_overrides[get_actor] = lambda: _actor_with_grants(
        "report_recovery_operator", "student:student-1", "student:student-2"
    )
    reports = [
        {"parent_id": "parent-1", "student_id": "student-1", "week_start": "2026-06-01"},
        {"parent_id": "parent-2", "student_id": "student-2", "week_start": "2026-06-08"},
    ]
    response = TestClient(app).post("/admin/reports/bulk-resend", json={"reports": reports})
    assert response.status_code == 200
    assert len(effects) == len(sink.events) == 2
    assert len({row["resource_fingerprint"] for row in sink.events.values()}) == 2


@pytest.mark.parametrize("reverse_targets", [False, True])
def test_later_body_target_audit_failure_prevents_entire_bulk_effect(
    monkeypatch, reverse_targets
):
    class FailSecondSink(MemoryAuthorizationAuditSink):
        def persist_authorization_decision(self, **values):
            if len(self.events) == 1:
                raise RuntimeError("later-audit-outage")
            return super().persist_authorization_decision(**values)

    effects = []
    sink = FailSecondSink()
    monkeypatch.setattr(report_repo, "get_report_for_child_by_week", lambda *args: effects.append(args))
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = lambda: sink
    app.dependency_overrides[get_actor] = lambda: _actor("report_recovery_operator")
    reports = [
        {"parent_id": "parent:a", "student_id": "student-1", "week_start": "b"},
        {"parent_id": "parent", "student_id": "student-1", "week_start": "a:b"},
    ]
    if reverse_targets:
        reports.reverse()
    response = TestClient(app).post("/admin/reports/bulk-resend", json={"reports": reports})
    assert response.status_code == 503
    assert effects == []


def test_recovery_resolver_later_denial_prevents_preview_effect(monkeypatch):
    effects = []
    targets = [
        {"parent_id": "parent-1", "student_id": "student-1", "week_start": "2026-06-01", "report_id": "report-1"},
        {"parent_id": "parent-2", "student_id": "student-2", "week_start": "2026-06-08", "report_id": "report-2"},
    ]
    monkeypatch.setattr(
        admin_recovery_jobs.report_recovery_job_service,
        "_collect_targets",
        lambda **_kwargs: (targets, 1),
    )
    monkeypatch.setattr(
        admin_recovery_jobs.report_recovery_job_service,
        "preview_resend_job",
        lambda **kwargs: effects.append(kwargs),
    )
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    app.dependency_overrides[get_actor] = lambda: _actor_with_grants(
        "report_recovery_operator", "student:student-1"
    )
    response = TestClient(app).post(
        "/admin/reports/recovery-jobs/resend-email/preview",
        json={"reason": "bounded preview", "filters": {"status": "email_failed"}},
    )
    assert response.status_code == 403
    assert effects == []


def test_recovery_job_identifier_is_resolved_and_outage_fails_before_cancel(monkeypatch):
    mutations = []
    monkeypatch.setattr(
        admin_recovery_jobs.report_recovery_job_service,
        "cancel_recovery_job",
        lambda *args, **kwargs: mutations.append((args, kwargs)),
    )
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    app.dependency_overrides[get_actor] = lambda: _actor("report_recovery_operator")

    monkeypatch.setattr(report_repo, "get_recovery_job", lambda job_id: None)
    assert TestClient(app).post("/admin/reports/recovery-jobs/missing/cancel").status_code == 404
    monkeypatch.setattr(
        report_repo,
        "get_recovery_job",
        lambda job_id: (_ for _ in ()).throw(RuntimeError("store unavailable")),
    )
    response = TestClient(app).post("/admin/reports/recovery-jobs/job-1/cancel")
    assert response.status_code == 503
    assert mutations == []


def test_admin_role_and_break_glass_cannot_provision_privilege(monkeypatch):
    calls = []
    monkeypatch.setattr(admin_privileged_identities.privileged_identity_service, "provision_admin", lambda **kwargs: calls.append(kwargs))
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    app.dependency_overrides[get_actor] = lambda: _actor("student_data_break_glass")
    response = TestClient(app).post(
        "/admin/privileged-identities/admins",
        json={
            "command_id": "command-1",
            "target_email": "target@example.test",
            "issuer": "https://identity.test",
            "subject": "target-subject",
            "reason": "approved command",
        },
    )
    assert response.status_code == 403
    assert calls == []


@pytest.mark.parametrize(
    "path,capability,wrong",
    [
        ("/admin/notifications", "notification_event_inspector", "notification_delivery_health_reader"),
        ("/admin/notifications/delivery-status", "notification_delivery_health_reader", "notification_event_inspector"),
    ],
)
def test_notification_admin_routes_require_distinct_exact_capabilities(monkeypatch, path, capability, wrong):
    monkeypatch.setattr(notifications, "list_admin_events", lambda **kwargs: [])
    monkeypatch.setattr(
        notifications,
        "delivery_status",
        lambda **kwargs: {
            "websocketConfigured": False,
            "websocketMode": "disabled",
            "preferenceCategories": [],
            "preferenceChannels": [],
            "recentEventCount": 0,
            "categoryCounts": {},
            "realtimeDecisionCounts": {},
        },
    )
    app = FastAPI()
    app.include_router(notifications_router.admin_router, prefix="/admin")
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    app.dependency_overrides[get_actor] = lambda: _actor(wrong)
    assert TestClient(app).get(path).status_code == 403
    app.dependency_overrides[get_actor] = lambda: _actor()
    assert TestClient(app).get(path).status_code == 403
    app.dependency_overrides[get_actor] = lambda: _actor("student_data_break_glass")
    assert TestClient(app).get(path).status_code == 403
    app.dependency_overrides[get_actor] = lambda: _actor(capability)
    assert TestClient(app).get(path).status_code == 200

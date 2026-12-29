"""Card 002-D: the admin account console, invitation activation and link answers."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from actor_helpers import install_actor_overrides
from test_account_provisioning import FakeAccountTable, RecordingProvider

from stoa import aws
from stoa.aws import Kind
from stoa.db import table as db_table
from stoa.config import Settings
from stoa import config
from stoa.db.repositories import (
    account_deletion_repo,
    parent_link_repo,
)
from stoa.routers import admin, auth, parents, students
from stoa.routers.admin import users as admin_users
from stoa.services import locale_service, message_catalog, one_off_email
from stoa.security.route_inventory import explicit_route_classification, inventory_application
from stoa.services import (
    account_numbering_service,
    account_provisioning_service,
    current_relationship,
    parent_link_service,
)
from rule_violation_helpers import assert_violation


INVENTORY_PATH = Path(__file__).resolve().parents[1] / "docs/security/route-authorization-inventory.json"

# Written out by hand so a wrong route wiring cannot agree with the assertion.
NEW_ROUTES = {
    ("POST", "/admin/users"): "admin-capability",
    ("POST", "/admin/users/invitations"): "admin-capability",
    ("POST", "/admin/users/invitations/{invitation_id}/reissue"): "admin-capability",
    ("DELETE", "/admin/users/invitations/{invitation_id}"): "admin-capability",
    ("POST", "/admin/users/{user_id}/password-reset"): "admin-capability",
    ("POST", "/admin/users/{user_id}/status"): "admin-capability",
    ("POST", "/admin/users/parent-links"): "admin-capability",
    ("POST", "/admin/parent-links/revoke"): "admin-capability",
    ("POST", "/parents/me/children/requests"): "authorized",
    ("POST", "/students/me/parent-requests"): "authorized",
    ("POST", "/auth/invitations/claim"): "public",
    ("GET", "/parents/me/children/requests"): "authorized",
    ("POST", "/parents/me/children/requests/{student_id}/confirm"): "authorized",
    ("POST", "/parents/me/children/requests/{student_id}/reject"): "authorized",
    ("GET", "/students/me/parent-requests"): "authorized",
    ("POST", "/students/me/parent-requests/{parent_id}/confirm"): "authorized",
    ("POST", "/students/me/parent-requests/{parent_id}/reject"): "authorized",
}

# Every administrator command this card added, with a body good enough to reach the
# authorization dependency. None of them may answer anything but 403 to a non-admin.
ADMIN_COMMANDS = (
    ("GET", "/admin/users", None),
    ("POST", "/admin/users", {"role": "student", "email": "x@stoa.test"}),
    ("POST", "/admin/users/invitations", {"role": "student", "email": "x@stoa.test"}),
    ("POST", "/admin/users/invitations/inv-1/reissue", {}),
    ("DELETE", "/admin/users/invitations/inv-1", None),
    ("POST", "/admin/users/user-1/password-reset", {"reason": "support call"}),
    ("POST", "/admin/users/user-1/status", {"status": "suspended", "reason": "abuse"}),
    ("PATCH", "/admin/users/user-1", {"name": "New Name"}),
    (
        "POST",
        "/admin/users/parent-links",
        {"parent_id": "parent-a", "student_id": "student-b"},
    ),
    (
        "POST",
        "/admin/parent-links/revoke",
        {"parent_id": "parent-a", "student_id": "student-b", "reason": "support call"},
    ),
)


def build_app_without_analytics() -> FastAPI:
    """Main's router graph minus the one router that is not part of this change.

    `analytics.py` is an uncommitted third-party route whose own declaration does not
    validate, so the registered app cannot be projected at all. Rebuilding the rest in
    main's exact include order keeps this card's drift check executable.
    """
    from stoa.routers import (
        adaptive,
        billing,
        conversations,
        explanations,
        files,
        monitoring,
        notifications,
        practice,
        questions,
        teacher_applications,
        teachers,
        upload_codes,
    )

    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    app.include_router(monitoring.router, prefix="/monitoring")
    app.include_router(conversations.router, prefix="/conversations")
    app.include_router(conversations.teacher_help_router, prefix="/teacher-help")
    app.include_router(practice.router, prefix="/practice")
    app.include_router(explanations.router, prefix="/explanations")
    app.include_router(questions.router, prefix="/questions")
    app.include_router(students.router, prefix="/students")
    app.include_router(teachers.router, prefix="/teachers")
    app.include_router(teacher_applications.router, prefix="/teacher-applications")
    app.include_router(parents.router, prefix="/parents")
    app.include_router(billing.router, prefix="/billing")
    app.include_router(notifications.router, prefix="/notifications")
    app.include_router(notifications.admin_router, prefix="/admin")
    app.include_router(adaptive.router, prefix="/adaptive")
    app.include_router(admin.router, prefix="/admin")
    app.include_router(files.router, prefix="/files")
    app.include_router(upload_codes.files_router, prefix="/files")
    app.include_router(upload_codes.conversation_router, prefix="/conversations")
    app.include_router(upload_codes.student_router, prefix="/upload-codes")
    app.include_router(upload_codes.router, prefix="/upload-codes")

    @app.get("/health")
    @explicit_route_classification("public", "load-balancer health probe")
    def health_check() -> dict[str, str]:
        return {"status": "ok", "version": "0.1.0"}

    return app


class AccountAdminTable(FakeAccountTable):
    """The provisioning double plus the one accessor this card's assertions read.

    The scan, the prefix query and the atomic counter used to be written out here.
    All three now come from the shared double, which applies `Limit` to rows read
    rather than rows matched - the local scan said in its own docstring that it did
    not, and that gap is the defect card 018 chased in production.
    """

    def audit_events(self) -> list[dict[str, Any]]:
        return [
            deepcopy(row)
            for key, row in self.rows.items()
            if key[0].startswith("SECURITY_AUDIT#")
        ]


def _filter_holds(condition: Any, item: dict[str, Any]) -> bool:
    """Evaluate the boto3 condition tree the route sends, rather than assuming it."""
    built = condition.get_expression()
    operator = built["operator"]
    if operator == "AND":
        return all(_filter_holds(value, item) for value in built["values"])
    if operator == "OR":
        return any(_filter_holds(value, item) for value in built["values"])
    assert operator == "=", f"unsupported filter operator: {operator}"
    return item.get(built["values"][0].name) == built["values"][1]


def _key_terms(expression: Any) -> dict[tuple[str, str], str]:
    terms: dict[tuple[str, str], str] = {}
    pending = [expression]
    while pending:
        built = pending.pop().get_expression()
        if built["operator"] == "AND":
            pending.extend(built["values"])
            continue
        terms[(built["values"][0].name, built["operator"])] = built["values"][1]
    return terms


@pytest.fixture
def table(monkeypatch: pytest.MonkeyPatch) -> AccountAdminTable:
    fake = AccountAdminTable()
    db_table.install(fake)
    parent_link_service.set_account_number_resolver(account_numbering_service.resolve_account_id)
    return fake


def _settings() -> Settings:
    return Settings(cognito_user_pool_id="eu-central-2_test", aws_region="eu-central-2")


class RecordingPasswordAdministrator:
    def __init__(self, *, failure: Exception | None = None) -> None:
        self.calls: list[dict[str, Any]] = []
        self.failure = failure

    def admin_set_user_password(self, **kwargs: Any) -> dict[str, Any]:
        if self.failure is not None:
            raise self.failure
        self.calls.append(kwargs)
        return {}


def _admin_user() -> dict[str, Any]:
    return {"sub": "admin-1", "role": "admin", "accountStatus": "active"}


def _app(
    user: dict[str, Any],
    *,
    provider: Any | None = None,
    password_provider: Any | None = None,
) -> FastAPI:
    app = FastAPI()
    app.include_router(admin.router, prefix="/admin")
    app.include_router(auth.router, prefix="/auth")
    app.include_router(parents.router, prefix="/parents")
    app.include_router(students.router, prefix="/students")
    install_actor_overrides(app, user)
    config.install(_settings())
    app.dependency_overrides[admin_users.get_account_identity_provider] = lambda: (
        provider or RecordingProvider()
    )
    app.dependency_overrides[auth.get_account_identity_provider] = lambda: (
        provider or RecordingProvider()
    )
    app.dependency_overrides[admin_users.get_account_password_administrator] = lambda: (
        password_provider or RecordingPasswordAdministrator()
    )
    return app


def _seed_profile(
    table: AccountAdminTable,
    user_id: str,
    role: str,
    *,
    status: str = "active",
    account_number: str = "",
    email: str | None = None,
    date_of_birth: str = "2000-01-01",
) -> None:
    table.rows[(f"USER#{user_id}", "PROFILE")] = {
        "PK": f"USER#{user_id}",
        "SK": "PROFILE",
        "user_id": user_id,
        "role": role,
        "account_status": status,
        "email": email or f"{user_id}@stoa.test",
        "name": user_id,
        "account_number": account_number,
        # Card 008: an adult unless the test says otherwise, because a row with
        # no birthday reads as a minor and is kept off the self-service path.
        **({"date_of_birth": date_of_birth} if date_of_birth else {}),
        "created_at": "2026-03-01T09:00:00+00:00",
        # Card 133: listed in GSI-Listing, as every profile written now is.
        "listing": account_deletion_repo.ACCOUNT_LISTING,
        "listed_at": "2026-03-01T09:00:00+00:00",
        "version": 1,
    }
    table.rows[(f"USER#{user_id}", "ACCOUNT_FENCE")] = {
        "PK": f"USER#{user_id}",
        "SK": "ACCOUNT_FENCE",
        "generation": 1,
        "status": "active",
    }


# ---------------------------------------------------------------------------
# Authorization: only an administrator reaches these commands
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("role", ["student", "parent", "teacher"])
@pytest.mark.parametrize("method,path,body", ADMIN_COMMANDS)
def test_非管理员调用每一个账号管理端点都是403(
    table: AccountAdminTable, role: str, method: str, path: str, body: dict[str, Any] | None
) -> None:
    client = TestClient(_app({"sub": f"{role}-1", "role": role}))
    response = client.request(method, path, json=body)
    assert response.status_code == 403, (method, path, role, response.text)


@pytest.mark.parametrize("method,path,body", ADMIN_COMMANDS)
def test_管理员本人不会被这道判据挡住(
    table: AccountAdminTable, method: str, path: str, body: dict[str, Any] | None
) -> None:
    _seed_profile(table, "user-1", "student")
    client = TestClient(_app(_admin_user()))
    response = client.request(method, path, json=body)
    assert response.status_code != 403, (method, path, response.text)


# ---------------------------------------------------------------------------
# Route inventory
# ---------------------------------------------------------------------------


def test_新端点全部进清单且分类正确() -> None:
    checked = {
        (row["method"], row["path"]): row for row in json.loads(INVENTORY_PATH.read_text())
    }
    for key, classification in NEW_ROUTES.items():
        assert key in checked, key
        assert checked[key]["classification"] == classification, key


def test_清单与去掉analytics的运行时投影逐条一致() -> None:
    """This card's own drift check, independent of the uncommitted analytics router.

    The registered app is covered by the repository-wide projection test. This one
    keeps answering even while `analytics.py` is being edited outside this card.
    """
    runtime = [item.projection() for item in inventory_application(build_app_without_analytics())]
    checked = [
        row
        for row in json.loads(INVENTORY_PATH.read_text())
        if row["family"] != "analytics"
    ]
    assert checked == runtime


# ---------------------------------------------------------------------------
# Invitation claim: rate limit and the enumeration guard it protects
# ---------------------------------------------------------------------------


def _issue(table: AccountAdminTable, email: str = "invitee@stoa.test") -> dict[str, Any]:
    return account_provisioning_service.invite_account(
        actor={
            "user_id": "admin-1",
            "role": "admin",
            "account_status": "active",
            "current_grants": [
                {
                    "capability": "admin_identity_manager",
                    "scope": "global",
                    "status": "active",
                    "version": 1,
                }
            ],
        },
        role="student",
        email=email,
        full_name="Alex Muster",
        now=lambda: datetime.now(UTC),
    )


def test_认领端点未认证即可调用并激活账号(table: AccountAdminTable) -> None:
    issued = _issue(table)
    client = TestClient(_app({"sub": "nobody", "role": "student"}))

    response = client.post(
        "/auth/invitations/claim",
        json={"token": issued["activationToken"], "password": "Startpass1"},
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "active"
    assert response.json()["accountNumber"] == issued["accountNumber"]


def test_认领端点挂了限流_按调用方地址计数(table: AccountAdminTable) -> None:
    client = TestClient(_app({"sub": "nobody", "role": "student"}))
    body = {"token": "x" * 40, "password": "Startpass1"}

    statuses = [
        client.post("/auth/invitations/claim", json=body).status_code
        for _ in range(auth.INVITATION_CLAIM_MAX_ATTEMPTS + 1)
    ]

    assert statuses[:-1] == [409] * auth.INVITATION_CLAIM_MAX_ATTEMPTS
    assert statuses[-1] == 429
    counters = [
        row
        for key, row in table.rows.items()
        if key[0].startswith("INVITATION_CLAIM_THROTTLE#")
    ]
    assert len(counters) == 1
    assert counters[0]["attempts"] == auth.INVITATION_CLAIM_MAX_ATTEMPTS + 1


def test_限流先于令牌校验计数_成功的认领也付同样的代价(table: AccountAdminTable) -> None:
    issued = _issue(table)
    client = TestClient(_app({"sub": "nobody", "role": "student"}))

    client.post(
        "/auth/invitations/claim",
        json={"token": issued["activationToken"], "password": "Startpass1"},
    )

    counters = [
        row
        for key, row in table.rows.items()
        if key[0].startswith("INVITATION_CLAIM_THROTTLE#")
    ]
    assert counters and counters[0]["attempts"] == 1


def test_限流计数器写不进去时拒绝而不是放行(
    table: AccountAdminTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(**_kwargs: Any) -> dict[str, Any]:
        raise RuntimeError("counter unavailable")

    monkeypatch.setattr(table, "update_item", refuse)
    client = TestClient(_app({"sub": "nobody", "role": "student"}))

    response = client.post(
        "/auth/invitations/claim", json={"token": "y" * 40, "password": "Startpass1"}
    )

    assert response.status_code == 429


def test_不存在的令牌与已用过的令牌在路由层逐字节相同(table: AccountAdminTable) -> None:
    """The service answers both with identical bytes; the route may not narrow that."""
    issued = _issue(table)
    client = TestClient(_app({"sub": "nobody", "role": "student"}))
    client.post(
        "/auth/invitations/claim",
        json={"token": issued["activationToken"], "password": "Startpass1"},
    )

    spent = client.post(
        "/auth/invitations/claim",
        json={"token": issued["activationToken"], "password": "Startpass1"},
    )
    never_issued = client.post(
        "/auth/invitations/claim",
        json={"token": "z" * len(issued["activationToken"]), "password": "Startpass1"},
    )

    assert_violation(spent, "invitation_invalid")
    assert _without_correlation_id(spent) == _without_correlation_id(never_issued)


def _without_correlation_id(response) -> bytes:
    """The body's bytes, with the one per-request value taken out."""
    return response.content.replace(
        response.headers["X-Correlation-ID"].encode("ascii"), b"<correlation-id>"
    )


def test_路由层没有自己的令牌拒绝分支(table: AccountAdminTable) -> None:
    """Building a second rejection body in the route is how the guard gets hollowed out.

    The service answers every unusable digest with one payload. A route that looks the
    token up itself, or raises its own error, reintroduces the oracle no matter what
    the service does.
    """
    source = Path(auth.__file__).read_text()
    claim_source = source[source.index("def claim_invitation("):]

    assert "HTTPException" not in claim_source
    assert "account_invitation_repo" not in source
    assert "invitation_invalid" not in source
    assert "not_found" not in claim_source


def test_过期令牌与未知令牌仍然是两条服务层自己的答案(table: AccountAdminTable) -> None:
    """Expiry is the one distinction the service itself makes; the route adds none."""
    issued = account_provisioning_service.invite_account(
        actor={
            "user_id": "admin-1",
            "role": "admin",
            "account_status": "active",
            "current_grants": [
                {
                    "capability": "admin_identity_manager",
                    "scope": "global",
                    "status": "active",
                    "version": 1,
                }
            ],
        },
        role="student",
        email="expired@stoa.test",
        invitation_expiry_seconds=60,
        now=lambda: datetime(2026, 3, 1, 9, 0, tzinfo=UTC),
    )
    client = TestClient(_app({"sub": "nobody", "role": "student"}))

    response = client.post(
        "/auth/invitations/claim",
        json={"token": issued["activationToken"], "password": "Startpass1"},
    )

    assert_violation(response, "invitation_expired")


# ---------------------------------------------------------------------------
# Administrator password reset: the audit row is the whole point
# ---------------------------------------------------------------------------


def test_重置密码恰好多一条审计且内容正确(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student", account_number="S26-0007")
    provider = RecordingPasswordAdministrator()
    client = TestClient(_app(_admin_user(), password_provider=provider))
    before = len(table.audit_events())

    response = client.post(
        "/admin/users/student-9/password-reset", json={"reason": "support call 4711"}
    )

    assert response.status_code == 200, response.text
    assert response.json()["mustChangePasswordAtNextSignIn"] is True
    after = table.audit_events()
    assert len(after) == before + 1
    event = [row for row in after if row["event_type"] == "account_password_reset"]
    assert len(event) == 1
    assert event[0]["actor_id"] == "admin-1"
    assert event[0]["target_id"] == "student-9"
    assert event[0]["action"] == "reset_account_password"
    assert event[0]["reason_code"] == "support call 4711"
    assert event[0]["evidence_reference"] == "account-number:S26-0007"
    assert provider.calls == [
        {
            "UserPoolId": "eu-central-2_test",
            "Username": "student-9@stoa.test",
            "Password": response.json()["temporaryPassword"],
            "Permanent": True,
        }
    ]


def test_重置密码的明文不会进审计(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student")
    client = TestClient(_app(_admin_user()))

    response = client.post("/admin/users/student-9/password-reset", json={"reason": "support"})

    password = response.json()["temporaryPassword"]
    assert password not in table.dump()


def test_身份提供方失败时不写审计也不谎报成功(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student")
    provider = RecordingPasswordAdministrator(failure=RuntimeError("cognito down"))
    client = TestClient(_app(_admin_user(), password_provider=provider))
    before = len(table.audit_events())

    response = client.post("/admin/users/student-9/password-reset", json={"reason": "support"})

    assert response.status_code == 503
    assert len(table.audit_events()) == before


def test_重置不存在的账号是404(table: AccountAdminTable) -> None:
    client = TestClient(_app(_admin_user()))
    response = client.post("/admin/users/ghost/password-reset", json={"reason": "support"})
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Card 006: an administrator may not take a peer administrator's credential
# ---------------------------------------------------------------------------


def test_管理员重置自己的密码是允许的(table: AccountAdminTable) -> None:
    """The negative control that stops this becoming a rule that refuses everything.

    An administrator resetting its own password is the only in-product recovery
    there is, so it has to keep working even though the target is an admin.
    """
    _seed_profile(table, "admin-1", "admin", account_number="A26-0001")
    provider = RecordingPasswordAdministrator()
    client = TestClient(_app(_admin_user(), password_provider=provider))

    response = client.post(
        "/admin/users/admin-1/password-reset", json={"reason": "lost my own password"}
    )

    assert response.status_code == 200, response.text
    assert response.json()["mustChangePasswordAtNextSignIn"] is True
    assert len(provider.calls) == 1
    assert response.json()["temporaryPassword"] not in table.dump()
    assert [row["event_type"] for row in table.audit_events()] == ["account_password_reset"]


def test_管理员不能重置另一个管理员的密码(table: AccountAdminTable) -> None:
    _seed_profile(table, "admin-1", "admin")
    _seed_profile(table, "admin-2", "admin")
    provider = RecordingPasswordAdministrator()
    client = TestClient(_app(_admin_user(), password_provider=provider))

    response = client.post(
        "/admin/users/admin-2/password-reset", json={"reason": "i want their session"}
    )

    assert response.status_code == 409, response.text
    assert response.json()["detail"]["code"] == "account_peer_admin_password_reset_forbidden"
    # No credential was minted and none was handed back.
    assert provider.calls == []
    assert "temporaryPassword" not in response.text
    # The target account is untouched: no forced-change obligation was raised on it.
    assert "must_change_password" not in table.rows[("USER#admin-2", "PROFILE")]


def test_多一个active管理员也挡得住(table: AccountAdminTable) -> None:
    """The judgement is about whose credential this is, not about console survival.

    The lifecycle's last-administrator guard would let this through - two other
    administrators stay active - so a rule copied from the status endpoint would not
    refuse here.
    """
    _seed_profile(table, "admin-1", "admin")
    _seed_profile(table, "admin-2", "admin")
    _seed_profile(table, "admin-3", "admin")
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/admin-2/password-reset", json={"reason": "support"}
    )

    assert response.status_code == 409, response.text
    assert response.json()["detail"]["code"] == "account_peer_admin_password_reset_forbidden"


def test_被挡下的重置留痕恰好一条且内容正确(table: AccountAdminTable) -> None:
    _seed_profile(table, "admin-1", "admin")
    _seed_profile(table, "admin-2", "admin")
    client = TestClient(_app(_admin_user()))

    client.post("/admin/users/admin-2/password-reset", json={"reason": "support"})

    denied = [
        row
        for row in table.audit_events()
        if row["event_type"] == "account_password_reset_denied"
    ]
    assert len(denied) == 1
    assert denied[0]["actor_id"] == "admin-1"
    assert denied[0]["target_id"] == "admin-2"
    assert denied[0]["action"] == "reset_account_password"
    assert denied[0]["reason_code"] == "account_peer_admin_password_reset_forbidden"
    assert denied[0]["evidence_reference"] == (
        "account_password_reset_denied:account_peer_admin_password_reset_forbidden"
    )
    assert not [
        row for row in table.audit_events() if row["event_type"] == "account_password_reset"
    ]


def test_重置非管理员账号不受这条判据影响(table: AccountAdminTable) -> None:
    """Second negative control: the refusal is keyed on the target's role."""
    _seed_profile(table, "admin-1", "admin")
    for user_id, role in (("student-9", "student"), ("teacher-3", "teacher"), ("parent-2", "parent")):
        _seed_profile(table, user_id, role)
    client = TestClient(_app(_admin_user()))

    for user_id in ("student-9", "teacher-3", "parent-2"):
        response = client.post(
            f"/admin/users/{user_id}/password-reset", json={"reason": "support"}
        )
        assert response.status_code == 200, response.text


# ---------------------------------------------------------------------------
# Status machine
# ---------------------------------------------------------------------------


def _change_status(client: TestClient, user_id: str, status: str) -> Any:
    return client.post(
        f"/admin/users/{user_id}/status", json={"status": status, "reason": "support ticket"}
    )


# The route only maps the command onto `account_lifecycle.transition`; the table,
# the guards and the audit row are pinned in tests/test_account_lifecycle.py. Here
# the answer is the status code and the code, nothing else.


def test_停用与启用往返(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student")
    client = TestClient(_app(_admin_user()))

    suspended = _change_status(client, "student-9", "suspended")
    assert suspended.status_code == 200, suspended.text
    assert suspended.json()["previousStatus"] == "active"

    restored = _change_status(client, "student-9", "active")
    assert restored.status_code == 200, restored.text
    assert restored.json()["accountStatus"] == "active"


def test_归档是终态且没有物理删除的路径(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student")
    client = TestClient(_app(_admin_user()))
    assert _change_status(client, "student-9", "archived").status_code == 200

    revive = _change_status(client, "student-9", "active")

    assert_violation(revive, "account_status_transition_invalid")
    assert not any(
        route.methods == {"DELETE"} and "/admin/users/{user_id}" == route.path
        for route in admin.router.routes
        if hasattr(route, "methods")
    )


def test_被邀请的账号不能被管理员直接激活(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student", status="invited")
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "student-9", "active")

    assert_violation(response, "account_status_transition_invalid")


def test_状态切到原状态是409(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student", status="suspended")
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "student-9", "suspended")

    assert_violation(response, "account_status_unchanged")


def test_没有状态的旧行不再当作active放行(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student")
    del table.rows[("USER#student-9", "PROFILE")]["account_status"]
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "student-9", "suspended")

    assert_violation(response, "account_status_unexpected")


def test_改不存在的账号是404(table: AccountAdminTable) -> None:
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "student-404", "suspended")

    assert_violation(response, "account_not_found")


def test_重复的停用第二次是409(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student")
    client = TestClient(_app(_admin_user()))

    first = _change_status(client, "student-9", "suspended")
    second = _change_status(client, "student-9", "suspended")

    assert first.status_code == 200
    assert_violation(second, "account_status_unchanged")


def test_只剩一个active管理员时停用自己是409(table: AccountAdminTable) -> None:
    _seed_profile(table, "admin-1", "admin")
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "admin-1", "suspended")

    assert_violation(response, "account_self_deactivation_forbidden")


def test_自己归档自己同样被挡(table: AccountAdminTable) -> None:
    _seed_profile(table, "admin-1", "admin")
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "admin-1", "archived")

    assert_violation(response, "account_self_deactivation_forbidden")


def test_停用最后一个active管理员是409(table: AccountAdminTable) -> None:
    """Not self: the actor is an administrator whose own account is already down."""
    _seed_profile(table, "admin-1", "admin", status="suspended")
    _seed_profile(table, "admin-2", "admin")
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "admin-2", "suspended")

    assert_violation(response, "account_last_active_admin")


def test_还有两个active管理员时可以停用其中一个(table: AccountAdminTable) -> None:
    """The negative control: a rule that refused everything would also pass above."""
    _seed_profile(table, "admin-1", "admin")
    _seed_profile(table, "admin-2", "admin")
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "admin-2", "suspended")

    assert response.status_code == 200, response.text


def test_最后一个管理员的判据不牵连普通账号(table: AccountAdminTable) -> None:
    _seed_profile(table, "admin-1", "admin")
    _seed_profile(table, "student-9", "student")
    client = TestClient(_app(_admin_user()))

    response = _change_status(client, "student-9", "suspended")

    assert response.status_code == 200, response.text


# ---------------------------------------------------------------------------
# Profile edit
# ---------------------------------------------------------------------------


def test_编辑资料留下改前改后(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-9", "student")
    client = TestClient(_app(_admin_user()))

    response = client.patch("/admin/users/student-9", json={"name": "Neuer Name", "grade": "8"})

    assert response.status_code == 200, response.text
    event = [
        row for row in table.audit_events() if row["event_type"] == "account_profile_edited"
    ]
    assert len(event) == 1
    assert event[0]["actor_id"] == "admin-1"
    assert event[0]["target_id"] == "student-9"
    assert event[0]["action"] == "update_account_profile"
    assert "name:student-9->Neuer Name" in event[0]["evidence_reference"]
    assert "grade:None->8" in event[0]["evidence_reference"]


# ---------------------------------------------------------------------------
# Account list
# ---------------------------------------------------------------------------


def test_列表按角色分组并显示确认过的绑定(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent", account_number="P26-0001")
    _seed_profile(table, "student-b", "student", account_number="S26-0001")
    _seed_profile(table, "teacher-c", "teacher", account_number="T26-0001")
    parent_link_service.assign_link(
        parent_id="parent-a", student_id="student-b", actor_id="admin-1"
    )
    client = TestClient(_app(_admin_user()))

    payload = client.get("/admin/users").json()

    assert payload["groups"] == {"parent": 1, "student": 1, "teacher": 1}
    rows = {row["userId"]: row for row in payload["items"]}
    assert rows["parent-a"]["linkedAccounts"] == [
        {"userId": "student-b", "accountNumber": "S26-0001", "status": "active"}
    ]
    assert rows["student-b"]["linkedAccounts"] == [
        {"userId": "parent-a", "accountNumber": "P26-0001", "status": "active"}
    ]
    assert rows["teacher-c"]["linkedAccounts"] == []


def test_未确认的关联不会出现在绑定列里(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent", account_number="P26-0001")
    _seed_profile(table, "student-b", "student", account_number="S26-0001")
    parent_link_repo.create_link(
        parent_id="parent-a",
        student_id="student-b",
        status=parent_link_repo.STATUS_PENDING,
        initiator_role=parent_link_repo.INITIATOR_PARENT,
        created_by="parent-a",
        linked_at="2026-03-01T09:00:00+00:00",
    )
    client = TestClient(_app(_admin_user()))

    rows = {row["userId"]: row for row in client.get("/admin/users").json()["items"]}

    assert rows["parent-a"]["linkedAccounts"] == []
    assert rows["student-b"]["linkedAccounts"] == []


def test_列表可按角色状态与关键字筛选(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-b", "student", account_number="S26-0001")
    _seed_profile(table, "student-c", "student", account_number="S26-0002", status="suspended")
    client = TestClient(_app(_admin_user()))

    by_status = client.get("/admin/users", params={"status": "suspended"}).json()
    by_keyword = client.get("/admin/users", params={"q": "S26-0001"}).json()

    assert [row["userId"] for row in by_status["items"]] == ["student-c"]
    assert [row["userId"] for row in by_keyword["items"]] == ["student-b"]


def test_列表只发名单上的字段_后加的字段不会自动发布给客服档(
    table: AccountAdminTable,
) -> None:
    """The capability behind this route is the support desk, not the identity manager.

    The row is the account's whole record, so publishing it wholesale means every
    field a later card adds publishes itself too. The last field below stands for
    exactly that card: it is not a secret today and still must not be answered.
    """
    _seed_profile(table, "student-b", "student", account_number="S26-0001")
    row = table.rows[("USER#student-b", "PROFILE")]
    row["stripe_customer_id"] = "cus_SECRET"
    row["cognito_sub"] = "sub-SECRET"
    row["password_change_code_hash"] = "HASH-SECRET"
    row["field_a_later_card_added"] = "NOT-REVIEWED-BY-THIS-CARD"
    # A child born the day this test runs stays a child for as long as the rule
    # says so. A fixed birthday would have made this assertion expire.
    row["date_of_birth"] = datetime.now(UTC).date().isoformat()
    client = TestClient(_app(_admin_user()))

    response = client.get("/admin/users")

    assert response.status_code == 200, response.text
    assert set(response.json()["items"][0]) == {
        "userId",
        "accountNumber",
        "name",
        "email",
        "role",
        "accountStatus",
        "createdAt",
        "lastLoginAt",
        "linkedAccounts",
        "isMinor",
        "minorKnown",
        # #239: the account's own usage period end date, named on purpose.
        "usagePeriodEndsAt",
    }
    for leaked in (
        "cus_SECRET",
        "sub-SECRET",
        "HASH-SECRET",
        "NOT-REVIEWED-BY-THIS-CARD",
        "field_a_later_card_added",
        # Card 008: the console is answered with the judgement, never the date.
        row["date_of_birth"],
        "date_of_birth",
    ):
        assert leaked not in response.text, leaked
    assert response.json()["items"][0]["isMinor"] is True
    assert response.json()["items"][0]["minorKnown"] is True


def test_没人说过生日的账号不算知道是未成年(table: AccountAdminTable) -> None:
    """`isMinor` is fail-closed, so on its own it calls every account a minor.

    The console showed that judgement as a fact about the person and labelled
    administrators minors. The answer stays fail-closed for every protection
    decision; `minorKnown` is what lets the console say it does not know. The
    date itself still never leaves.
    """
    _seed_profile(table, "admin-no-dob", "admin", account_number="A26-0002", date_of_birth="")
    client = TestClient(_app(_admin_user()))

    response = client.get("/admin/users")

    assert response.status_code == 200, response.text
    listed = response.json()["items"][0]
    assert listed["isMinor"] is True
    assert listed["minorKnown"] is False
    assert "date_of_birth" not in response.text


def test_分页按limit切页_下一页不重不漏(table: AccountAdminTable) -> None:
    for index in range(10):
        _seed_profile(
            table, f"student-{index:02d}", "student", account_number=f"S26-{index:04d}"
        )
    client = TestClient(_app(_admin_user()))

    seen: list[str] = []
    pages: list[int] = []
    cursor: str | None = None
    while True:
        params: dict[str, Any] = {"limit": 3}
        if cursor:
            params["cursor"] = cursor
        payload = client.get("/admin/users", params=params).json()
        assert len(payload["items"]) <= 3, payload
        if not pages:
            assert payload["nextCursor"], payload
        seen.extend(str(row["userId"]) for row in payload["items"])
        pages.append(len(payload["items"]))
        cursor = payload["nextCursor"]
        assert len(pages) <= 10, pages
        if not cursor:
            break

    # Counting alone would pass while a page repeated a row the next one dropped.
    # Newest first (card 133); the same creation time falls back to key order,
    # reversed, on the double.
    assert seen == sorted(seen, reverse=True)
    assert len(seen) == len(set(seen))
    assert set(seen) == {f"student-{index:02d}" for index in range(10)}
    assert pages == [3, 3, 3, 1]


def test_被邀请的账号带上可重发的invitationId(table: AccountAdminTable) -> None:
    issued = _issue(table)
    client = TestClient(_app(_admin_user()))

    rows = {row["userId"]: row for row in client.get("/admin/users").json()["items"]}

    assert rows[issued["userId"]]["accountStatus"] == "invited"
    assert rows[issued["userId"]]["invitationId"] == issued["invitationId"]


def test_列表给出的invitationId能直接重发_而账号id不能(
    table: AccountAdminTable, ses: RecordingSes
) -> None:
    issued = _issue(table)
    client = TestClient(_app(_admin_user()))
    row = client.get("/admin/users").json()["items"][0]

    accepted = client.post(
        f"/admin/users/invitations/{row['invitationId']}/reissue", json={}
    )
    refused = client.post(f"/admin/users/invitations/{issued['userId']}/reissue", json={})

    assert accepted.status_code == 200, accepted.text
    assert refused.status_code == 404
    assert refused.json()["detail"]["code"] == "invitation_not_found"


def test_重发之后列表给出的是新的invitationId(
    table: AccountAdminTable, ses: RecordingSes
) -> None:
    issued = _issue(table)
    client = TestClient(_app(_admin_user()))

    reissued = client.post(
        f"/admin/users/invitations/{issued['invitationId']}/reissue", json={}
    ).json()
    row = client.get("/admin/users").json()["items"][0]

    assert row["invitationId"] == reissued["invitationId"]
    assert row["invitationId"] != issued["invitationId"]


def test_列表带出的是邀请编号而不是令牌(table: AccountAdminTable) -> None:
    """An invitation id is a handle; the token and its digest are the credential."""
    issued = _issue(table)
    client = TestClient(_app(_admin_user()))

    response = client.get("/admin/users")

    assert issued["activationToken"] not in response.text
    assert "token_digest" not in response.text


# ---------------------------------------------------------------------------
# Link answers from both sides
# ---------------------------------------------------------------------------


def _pending(table: AccountAdminTable, initiator: str) -> None:
    _seed_profile(table, "parent-a", "parent", account_number="P26-0001")
    _seed_profile(table, "student-b", "student", account_number="S26-0001")
    parent_link_repo.create_link(
        parent_id="parent-a",
        student_id="student-b",
        status=parent_link_repo.STATUS_PENDING,
        initiator_role=initiator,
        created_by="parent-a" if initiator == parent_link_repo.INITIATOR_PARENT else "student-b",
        # 相对当下播种：请求满 14 天就会过期，写死的日期迟早会自己走出窗口。
        linked_at=(datetime.now(UTC) - timedelta(days=1)).isoformat(),
    )


def test_学生确认家长发起的请求后关联生效(table: AccountAdminTable) -> None:
    _pending(table, parent_link_repo.INITIATOR_PARENT)
    client = TestClient(_app({"sub": "student-b", "role": "student"}))

    listed = client.get("/students/me/parent-requests")
    confirmed = client.post("/students/me/parent-requests/parent-a/confirm")

    assert [item["parentId"] for item in listed.json()["items"]] == ["parent-a"]
    assert confirmed.status_code == 200, confirmed.text
    assert current_relationship.judge("parent-a", "student-b").is_current


def test_发起方不能自己确认自己的请求(table: AccountAdminTable) -> None:
    _pending(table, parent_link_repo.INITIATOR_PARENT)
    client = TestClient(_app({"sub": "parent-a", "role": "parent"}))

    response = client.post("/parents/me/children/requests/student-b/confirm")

    assert_violation(response, "link_confirmation_not_allowed")
    assert not current_relationship.judge("parent-a", "student-b").is_current


def test_家长确认学生发起的请求后关联生效(table: AccountAdminTable) -> None:
    _pending(table, parent_link_repo.INITIATOR_STUDENT)
    client = TestClient(_app({"sub": "parent-a", "role": "parent"}))

    listed = client.get("/parents/me/children/requests")
    confirmed = client.post("/parents/me/children/requests/student-b/confirm")

    assert [item["studentId"] for item in listed.json()["items"]] == ["student-b"]
    assert confirmed.status_code == 200, confirmed.text
    assert current_relationship.judge("parent-a", "student-b").is_current


def test_拒绝后关联不生效(table: AccountAdminTable) -> None:
    _pending(table, parent_link_repo.INITIATOR_PARENT)
    client = TestClient(_app({"sub": "student-b", "role": "student"}))

    rejected = client.post("/students/me/parent-requests/parent-a/reject")

    assert rejected.status_code == 200, rejected.text
    assert not current_relationship.judge("parent-a", "student-b").is_current


def test_待确认请求不出现在别人的列表里(table: AccountAdminTable) -> None:
    _pending(table, parent_link_repo.INITIATOR_PARENT)
    _seed_profile(table, "student-c", "student")
    client = TestClient(_app({"sub": "student-c", "role": "student"}))

    assert client.get("/students/me/parent-requests").json()["items"] == []


def test_编号解析器已接线_不退化成拿用户号当编号猜(table: AccountAdminTable) -> None:
    _seed_profile(table, "student-b", "student")
    number = account_numbering_service.allocate_account_number(
        role="student", account_id="student-b", created_at=datetime(2026, 3, 1, tzinfo=UTC)
    )

    assert parent_link_service._resolve_account_number(number) == "student-b"
    assert parent_link_service._resolve_account_number("S26-9999") is None


# ---------------------------------------------------------------------------
# Revoking a link: one write over both sides, audited (#208)
# ---------------------------------------------------------------------------

REVOKE = "/admin/parent-links/revoke"


def _revoke_body(**overrides: str) -> dict[str, str]:
    return {
        "parent_id": "parent-a",
        "student_id": "student-b",
        "reason": "guardian withdrew consent",
        **overrides,
    }


def _link_sides(table: AccountAdminTable) -> list[dict[str, Any] | None]:
    return [
        table.rows.get((key["PK"], key["SK"]))
        for key in (
            parent_link_repo.parent_side_key("parent-a", "student-b"),
            parent_link_repo.student_side_key("student-b", "parent-a"),
        )
    ]


def _revocations(table: AccountAdminTable) -> list[dict[str, Any]]:
    return [row for row in table.audit_events() if row["event_type"] == "parent_link_revoked"]


def test_管理员撤销关联两侧一次关闭且留痕(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    parent_link_service.assign_link(
        parent_id="parent-a", student_id="student-b", actor_id="admin-1"
    )
    client = TestClient(_app(_admin_user()))

    response = client.post(REVOKE, json=_revoke_body())

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["parent_id"] == "parent-a"
    assert body["student_id"] == "student-b"
    assert body["status"] == parent_link_repo.STATUS_REJECTED
    assert not current_relationship.judge("parent-a", "student-b").is_current
    parent_side, student_side = _link_sides(table)
    assert parent_side is not None and student_side is not None
    assert parent_side["status"] == student_side["status"] == parent_link_repo.STATUS_REJECTED
    assert parent_side["link_updated_at"] == student_side["link_updated_at"] == body[
        "link_updated_at"
    ]
    assert parent_side["updated_by"] == "admin-1"
    events = _revocations(table)
    assert len(events) == 1
    assert events[0]["actor_id"] == "admin-1"
    assert events[0]["target_id"] == "student-b"
    assert events[0]["action"] == "revoke_parent_link"
    assert events[0]["reason_code"] == "guardian withdrew consent"
    assert events[0]["evidence_reference"] == "parent-link:parent-a->student-b"


def test_没有关联行的关系不能撤(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    client = TestClient(_app(_admin_user()))

    response = client.post(REVOKE, json=_revoke_body())

    assert_violation(response, "link_not_open")
    assert _link_sides(table) == [None, None]
    assert _revocations(table) == []


def test_已经关掉的关联不能再撤一次(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    parent_link_service.assign_link(
        parent_id="parent-a", student_id="student-b", actor_id="admin-1"
    )
    client = TestClient(_app(_admin_user()))
    assert client.post(REVOKE, json=_revoke_body()).status_code == 200
    closed = deepcopy(_link_sides(table))

    again = client.post(REVOKE, json=_revoke_body())

    assert_violation(again, "link_not_open")
    assert _link_sides(table) == closed
    assert len(_revocations(table)) == 1


@pytest.mark.parametrize("unusable", ["student-b", "parent-a"])
def test_账号不可用但关联仍是active的照样能撤(
    table: AccountAdminTable, unusable: str
) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    parent_link_service.assign_link(
        parent_id="parent-a", student_id="student-b", actor_id="admin-1"
    )
    table.rows[(f"USER#{unusable}", "PROFILE")]["account_status"] = "suspended"
    assert not current_relationship.judge("parent-a", "student-b").is_current
    client = TestClient(_app(_admin_user()))

    response = client.post(REVOKE, json=_revoke_body())

    assert response.status_code == 200, response.text
    assert all(
        side is not None and side["status"] == parent_link_repo.STATUS_REJECTED
        for side in _link_sides(table)
    )
    assert len(_revocations(table)) == 1


def test_一侧在读写之间变了两侧都不变也不留痕(
    table: AccountAdminTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    parent_link_service.assign_link(
        parent_id="parent-a", student_id="student-b", actor_id="admin-1"
    )
    read_student_side = parent_link_repo.get_student_side_link

    def racing_read(student_id: str, parent_id: str, **kwargs: Any) -> Any:
        # The student side is read, then a racer rewrites it before the close.
        side = read_student_side(student_id, parent_id, **kwargs)
        key = parent_link_repo.student_side_key(student_id, parent_id)
        table.rows[(key["PK"], key["SK"])]["link_updated_at"] = "2026-11-02T00:00:00+00:00"
        return side

    monkeypatch.setattr(parent_link_repo, "get_student_side_link", racing_read)
    before = deepcopy(_link_sides(table))
    client = TestClient(_app(_admin_user()))

    response = client.post(REVOKE, json=_revoke_body())

    assert_violation(response, "link_revoke_conflict")
    parent_side, student_side = _link_sides(table)
    # The parent side is exactly as it was; the student side is the racer's.
    assert parent_side == before[0]
    assert parent_side is not None and parent_side["status"] == parent_link_repo.STATUS_ACTIVE
    assert student_side == {**before[1], "link_updated_at": "2026-11-02T00:00:00+00:00"}
    assert _revocations(table) == []


def test_撤销请求必须写理由且不收多余字段(table: AccountAdminTable) -> None:
    client = TestClient(_app(_admin_user()))

    missing_reason = client.post(
        REVOKE, json={"parent_id": "parent-a", "student_id": "student-b"}
    )
    extra_field = client.post(REVOKE, json={**_revoke_body(), "status": "active"})

    assert missing_reason.status_code == 422
    assert extra_field.status_code == 422


# ---------------------------------------------------------------------------
# Creating links: administrator assignment and self-service requests
# ---------------------------------------------------------------------------


def test_管理员分配的关联直接生效且留痕(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/parent-links",
        json={"parent_id": "parent-a", "student_id": "student-b"},
    )

    assert response.status_code == 200, response.text
    assert current_relationship.judge("parent-a", "student-b").is_current
    event = [row for row in table.audit_events() if row["event_type"] == "parent_link_assigned"]
    assert len(event) == 1
    assert event[0]["actor_id"] == "admin-1"
    assert event[0]["target_id"] == "student-b"
    assert event[0]["action"] == "assign_parent_link"


def test_管理员不能给不存在的学生建关联(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/parent-links",
        json={"parent_id": "parent-a", "student_id": "ghost"},
    )

    assert_violation(response, "link_target_not_found")


def test_家长凭学号发起的请求只到pending(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    number = account_numbering_service.allocate_account_number(
        role="student", account_id="student-b", created_at=datetime(2026, 3, 1, tzinfo=UTC)
    )
    client = TestClient(_app({"sub": "parent-a", "role": "parent"}))

    response = client.post(
        "/parents/me/children/requests", json={"studentNumber": number}
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "pending"
    assert not current_relationship.judge("parent-a", "student-b").is_current


def test_学生凭家长号发起的请求只到pending(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "student-b", "student")
    number = account_numbering_service.allocate_account_number(
        role="parent", account_id="parent-a", created_at=datetime(2026, 3, 1, tzinfo=UTC)
    )
    client = TestClient(_app({"sub": "student-b", "role": "student"}))

    response = client.post("/students/me/parent-requests", json={"parentNumber": number})

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "pending"
    assert not current_relationship.judge("parent-a", "student-b").is_current


def test_未分配的编号发起请求是404(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    client = TestClient(_app({"sub": "parent-a", "role": "parent"}))

    response = client.post(
        "/parents/me/children/requests", json={"studentNumber": "S26-9999"}
    )

    assert_violation(response, "link_target_not_found")


def test_自助发起关联挂了频次上限(table: AccountAdminTable) -> None:
    """Uncapped requests are a harassment path: one pending row blocks assignment."""
    _seed_profile(table, "parent-a", "parent")
    client = TestClient(_app({"sub": "parent-a", "role": "parent"}))

    statuses = [
        client.post(
            "/parents/me/children/requests", json={"studentNumber": "S26-9999"}
        ).status_code
        for _ in range(parents.PARENT_LINK_REQUEST_MAX_PER_WINDOW + 1)
    ]

    assert statuses[:-1] == [404] * parents.PARENT_LINK_REQUEST_MAX_PER_WINDOW
    assert statuses[-1] == 429
    limited = client.post("/parents/me/children/requests", json={"studentNumber": "S26-9999"})
    assert_violation(limited, "link_request_rate_limited")
    assert limited.headers["Retry-After"] == str(parents.PARENT_LINK_REQUEST_WINDOW_SECONDS)


def test_频次上限按发起人分桶_不牵连别人(table: AccountAdminTable) -> None:
    _seed_profile(table, "parent-a", "parent")
    _seed_profile(table, "parent-b", "parent")
    exhausted = TestClient(_app({"sub": "parent-a", "role": "parent"}))
    for _ in range(parents.PARENT_LINK_REQUEST_MAX_PER_WINDOW + 1):
        exhausted.post("/parents/me/children/requests", json={"studentNumber": "S26-9999"})

    other = TestClient(_app({"sub": "parent-b", "role": "parent"}))
    response = other.post(
        "/parents/me/children/requests", json={"studentNumber": "S26-9999"}
    )

    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Invitation delivery: one role-neutral template, four languages
# ---------------------------------------------------------------------------


class RecordingSes:
    def __init__(self, *, failure: Exception | None = None) -> None:
        self.sent: list[dict[str, Any]] = []
        self.failure = failure

    def send_email(self, **kwargs: Any) -> dict[str, Any]:
        if self.failure is not None:
            raise self.failure
        self.sent.append(kwargs)
        return {"MessageId": "ses-1"}


@pytest.fixture
def ses(monkeypatch: pytest.MonkeyPatch) -> RecordingSes:
    client = RecordingSes()
    aws.install({Kind.SES: client})
    return client


def test_邀请端点真的把信交给了SES并带上激活链接(
    table: AccountAdminTable, ses: RecordingSes
) -> None:
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/invitations",
        json={"role": "parent", "email": "neu@stoa.test", "fullName": "Änne Müller", "locale": "de"},
    )

    assert response.status_code == 200, response.text
    assert response.json()["invitationDelivered"] is True
    assert len(ses.sent) == 1
    message = ses.sent[0]
    assert message["Destination"]["ToAddresses"] == ["neu@stoa.test"]
    body = message["Message"]["Body"]["Html"]["Data"]
    assert "/activate?token=" in body
    assert response.json()["activationToken"] in body


def test_四语邮件各自成文且用对了变音字符() -> None:
    subjects = {}
    for locale in ("de", "fr", "it", "en"):
        email = one_off_email.account_invitation_message(
            activation_token="tok", expires_at="2026-03-04T09:00:00+00:00", locale=locale
        )
        subjects[locale] = email.subject
        assert "/activate?token=tok" in email.html
        assert "/activate?token=tok" in email.text
    assert len(set(subjects.values())) == 4
    assert subjects["de"] == message_catalog.text("email.account_invitation.subject", "de")
    # Swiss time and a month in words, never the raw timestamp (#374).
    de = one_off_email.account_invitation_message(
        activation_token="tok", expires_at="2026-03-04T09:00:00+00:00", locale="de"
    )
    assert "4. März 2026, 10:00" in de.text
    assert "2026-03-04T09" not in de.html
    assert "é" in one_off_email.account_invitation_message(
        activation_token="tok", expires_at="x", locale="fr"
    ).html


def test_没给角色时邮件不点角色_给了角色只说那一个角色(
) -> None:
    role_words = {
        role: message_catalog.text(f"email.account_invitation.role.{role}", "de")
        for role in ("student", "parent", "teacher", "admin")
    }
    plain = one_off_email.account_invitation_message(
        activation_token="tok", expires_at="x", locale="de"
    )
    assert not any(line in plain.text for line in role_words.values())
    for role, line in role_words.items():
        email = one_off_email.account_invitation_message(
            activation_token="tok", expires_at="x", locale="de", role=role
        )
        assert line in email.text
        assert [other for other in role_words.values() if other in email.text] == [line]


def test_发信失败不谎称已送达_账号仍然建成(
    table: AccountAdminTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    failing = RecordingSes(failure=RuntimeError("ses rejected"))
    aws.install({Kind.SES: failing})
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/invitations", json={"role": "student", "email": "neu@stoa.test"}
    )

    assert response.status_code == 200, response.text
    assert response.json()["invitationDelivered"] is False
    assert response.json()["activationToken"]
    assert any(
        row["event_type"] == "account_invitation_delivery_failed" for row in table.audit_events()
    )


FOUR = ("de", "fr", "it", "en")


def test_未指定语言时四种语言都写_每种一个按钮(table: AccountAdminTable, ses: RecordingSes) -> None:
    """Nobody knows yet which language a new invitee reads, so the email says it in all four."""
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/invitations",
        json={"role": "student", "email": "neu@stoa.test", "fullName": "Anna Muster"},
    )

    assert response.status_code == 200, response.text
    message = ses.sent[0]["Message"]
    subject = message["Subject"]["Data"]
    html = message["Body"]["Html"]["Data"]
    text = message["Body"]["Text"]["Data"]
    token = response.json()["activationToken"]
    for lang in FOUR:
        assert message_catalog.text("email.account_invitation.title", lang) in subject
        for key in ("intro", "next_step", "action", "footer"):
            assert message_catalog.text(f"email.account_invitation.{key}", lang) in text
        assert message_catalog.text("email.account_invitation.role.student", lang) in text
        assert message_catalog.text("email.common.link_fallback", lang) in html
        assert message_catalog.text("email.common.greeting", lang, name="Anna Muster") in text
        assert f'lang="{lang}"' in html
    # Each section has its own button, all to the one single-use link.
    assert html.count(f"/activate?token={token}") == 3 * len(FOUR)  # button, fallback href, fallback text
    # German first, then French, Italian, English.
    positions = [
        text.index(message_catalog.text("email.account_invitation.intro", lang)) for lang in FOUR
    ]
    assert positions == sorted(positions)


def test_管理员界面是英语时_邀请信仍不按管理员的语言(table: AccountAdminTable, ses: RecordingSes) -> None:
    """Who sent the invitation does not decide its language; the invitee's does (#374)."""
    client = TestClient(_app(_admin_user()))

    locale_service.set_request_locale("en")
    try:
        # The administrator's screen speaks English; the delivery still names no language.
        assert admin_users._invitation_delivery(None).keywords["locale"] is None
        assert admin_users._invitation_delivery("es").keywords["locale"] is None
        assert admin_users._invitation_delivery("fr").keywords["locale"] == "fr"
        response = client.post(
            "/admin/users/invitations", json={"role": "student", "email": "neu@stoa.test"}
        )
    finally:
        locale_service.set_request_locale(None)

    assert response.status_code == 200, response.text
    subject = ses.sent[0]["Message"]["Subject"]["Data"]
    assert all(
        message_catalog.text("email.account_invitation.title", lang) in subject for lang in FOUR
    )


def test_指定了语言时只写那一种(table: AccountAdminTable, ses: RecordingSes) -> None:
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/invitations",
        json={"role": "student", "email": "neu@stoa.test", "locale": "it"},
    )

    assert response.status_code == 200, response.text
    message = ses.sent[0]["Message"]
    assert message["Subject"]["Data"] == message_catalog.text(
        "email.account_invitation.subject", "it"
    )
    text = message["Body"]["Text"]["Data"]
    assert message_catalog.text("email.account_invitation.intro", "de") not in text


def test_邀请信带纯文本版本_回复地址是有人看的邮箱_并说出角色(
    table: AccountAdminTable, ses: RecordingSes
) -> None:
    client = TestClient(_app(_admin_user()))

    response = client.post(
        "/admin/users/invitations",
        json={"role": "parent", "email": "neu@stoa.test", "fullName": "Anna Muster", "locale": "de"},
    )

    assert response.status_code == 200, response.text
    message = ses.sent[0]
    assert message["ReplyToAddresses"] == ["info@stoaedu.ch"]
    text = message["Message"]["Body"]["Text"]["Data"]
    assert "Guten Tag Anna Muster" in text
    assert message_catalog.text("email.account_invitation.role.parent", "de") in text
    assert response.json()["activationToken"] in text

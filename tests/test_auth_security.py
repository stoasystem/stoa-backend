"""Authentication security contracts with no AWS credentials or network access."""

import base64
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import hmac
import json
from pathlib import Path

from cryptography.hazmat.primitives import serialization
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
import jwt
from jwt.algorithms import RSAAlgorithm
from pydantic import ValidationError

from security.conftest import (
    FailingSecurityRepository,
    FakeAsyncJwksTransport,
    InMemorySecurityRepository,
    RepositoryUnavailable,
)
from stoa import aws
from stoa.aws import Kind
from stoa.config import Settings
from stoa import config
from stoa.deps import (
    get_actor,
    get_current_user,
    get_identity_repository,
    get_jwks_key_provider,
    get_verified_token,
    require_role,
)
from stoa.models.user import RegisterRequest
from stoa.routers import auth
from stoa.security.errors import SecurityDecisionError, SecurityErrorCode
from stoa.security.jwks import JwksKeyProvider
from stoa.security.tokens import VerifiedAccessToken, verify_access_token


def test_public_identity_runtime_uses_only_canonical_teacher_vocabulary():
    legacy_teacher_term = "tu" + "tor"
    runtime_files = (
        Path("src/stoa/routers/auth.py"),
        Path("src/stoa/services/public_identity_service.py"),
        Path("src/stoa/db/repositories/public_identity_repo.py"),
    )
    for path in runtime_files:
        assert legacy_teacher_term not in path.read_text().casefold()


def _access_token(keyset, *, issuer=None, client_id="student-client", token_use="access"):
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "iss": issuer or keyset.issuer,
            "sub": "subject-1",
            "client_id": client_id,
            "token_use": token_use,
            "cognito:groups": ["students"],
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=5)).timestamp()),
        },
        keyset.private_key,
        algorithm="RS256",
        headers={"kid": keyset.kid},
    )

def test_t472_02_jwks_keysets_are_issuer_and_kid_isolated(rsa_jwks_keysets):
    first, second = rsa_jwks_keysets
    assert first.issuer != second.issuer
    assert first.kid != second.kid
    assert first.jwks["keys"][0]["n"] != second.jwks["keys"][0]["n"]


def test_t472_01_rejected_auth_path_can_assert_zero_cognito_mutations(fake_cognito):
    fake_cognito.assert_zero_mutations()


@pytest.mark.asyncio
async def test_t472_02_jwks_transport_records_refresh_rotation_and_isolation(rsa_jwks_keysets):
    first, second = rsa_jwks_keysets
    rotated = {"keys": [{**first.jwks["keys"][0], "kid": "primary-kid-v2"}]}
    transport = FakeAsyncJwksTransport(
        {first.issuer: [first.jwks, rotated], second.issuer: second.jwks}
    )
    assert await transport.fetch(first.issuer) == first.jwks
    assert await transport.fetch(first.issuer) == rotated
    assert await transport.fetch(second.issuer) == second.jwks
    assert transport.calls == [first.issuer, first.issuer, second.issuer]


@pytest.mark.asyncio
async def test_t472_02_provider_isolates_same_kid_between_issuers(rsa_jwks_keysets):
    first, second = rsa_jwks_keysets
    shared_kid = "shared-kid"
    first_jwks = {"keys": [{**first.jwks["keys"][0], "kid": shared_kid}]}
    second_jwks = {"keys": [{**second.jwks["keys"][0], "kid": shared_kid}]}
    transport = FakeAsyncJwksTransport({first.issuer: first_jwks, second.issuer: second_jwks})
    provider = JwksKeyProvider(transport, ttl_seconds=60, max_stale_seconds=120)

    first_key = await provider.get_key(first.issuer, shared_kid)
    second_key = await provider.get_key(second.issuer, shared_kid)

    assert RSAAlgorithm.to_jwk(first_key, as_dict=True)["n"] != RSAAlgorithm.to_jwk(second_key, as_dict=True)["n"]
    assert transport.calls == [first.issuer, second.issuer]


@pytest.mark.asyncio
async def test_t472_02_unknown_kid_refreshes_once_and_supports_rotation(rsa_jwks_keysets):
    first, _ = rsa_jwks_keysets
    rotated = {"keys": [{**first.jwks["keys"][0], "kid": "primary-kid-v2"}]}
    transport = FakeAsyncJwksTransport({first.issuer: [first.jwks, rotated]})
    provider = JwksKeyProvider(transport, ttl_seconds=60, max_stale_seconds=120)

    await provider.get_key(first.issuer, first.kid)
    rotated_key = await provider.get_key(first.issuer, "primary-kid-v2")

    assert RSAAlgorithm.to_jwk(rotated_key, as_dict=True)["n"] == first.jwks["keys"][0]["n"]
    assert transport.calls == [first.issuer, first.issuer]


@pytest.mark.asyncio
async def test_t472_02_known_key_outage_is_bounded_and_unknown_key_fails_closed(
    rsa_jwks_keysets,
):
    first, _ = rsa_jwks_keysets
    current = 0.0
    transport = FakeAsyncJwksTransport(
        {first.issuer: [first.jwks, RuntimeError("offline"), RuntimeError("offline")]}
    )
    provider = JwksKeyProvider(
        transport,
        ttl_seconds=10,
        max_stale_seconds=20,
        monotonic=lambda: current,
    )
    cached = await provider.get_key(first.issuer, first.kid)
    current = 11.0
    assert await provider.get_key(first.issuer, first.kid) is cached
    current = 21.0
    with pytest.raises(SecurityDecisionError) as exc_info:
        await provider.get_key(first.issuer, first.kid)
    assert exc_info.value.code is SecurityErrorCode.IDENTITY_PROVIDER_UNAVAILABLE

    unknown_transport = FakeAsyncJwksTransport(
        {first.issuer: [first.jwks, RuntimeError("offline")]}
    )
    unknown_provider = JwksKeyProvider(
        unknown_transport,
        ttl_seconds=10,
        max_stale_seconds=20,
    )
    await unknown_provider.get_key(first.issuer, first.kid)
    with pytest.raises(SecurityDecisionError) as unknown_error:
        await unknown_provider.get_key(first.issuer, "unknown-kid")
    assert unknown_error.value.code is SecurityErrorCode.IDENTITY_PROVIDER_UNAVAILABLE
    assert len(unknown_transport.calls) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("overrides", "expected_code"),
    [
        ({"issuer": "https://identity.test/wrong"}, SecurityErrorCode.INVALID_TOKEN),
        ({"client_id": "wrong-client"}, SecurityErrorCode.INVALID_TOKEN),
        ({"token_use": "id"}, SecurityErrorCode.INVALID_TOKEN),
    ],
)
async def test_t472_02_verifier_rejects_wrong_issuer_client_and_token_use(
    rsa_jwks_keysets, overrides, expected_code
):
    first, _ = rsa_jwks_keysets
    transport = FakeAsyncJwksTransport({first.issuer: first.jwks})
    provider = JwksKeyProvider(transport, ttl_seconds=60, max_stale_seconds=120)
    token = _access_token(first, **overrides)

    with pytest.raises(SecurityDecisionError) as exc_info:
        await verify_access_token(
            token,
            allowed_issuers={first.issuer},
            allowed_client_ids={"student-client"},
            key_provider=provider,
        )
    assert exc_info.value.code is expected_code
    assert exc_info.value.public_body().keys() == {"code", "message", "correlationId"}


@pytest.mark.asyncio
async def test_t472_02_verifier_accepts_only_bound_access_token(rsa_jwks_keysets):
    first, _ = rsa_jwks_keysets
    provider = JwksKeyProvider(
        FakeAsyncJwksTransport({first.issuer: first.jwks}),
        ttl_seconds=60,
        max_stale_seconds=120,
    )

    verified = await verify_access_token(
        _access_token(first),
        allowed_issuers={first.issuer},
        allowed_client_ids={"student-client"},
        key_provider=provider,
    )

    assert (verified.issuer, verified.subject, verified.client_id) == (
        first.issuer,
        "subject-1",
        "student-client",
    )


def _claims(keyset, *, issued=0, expires=300, **overrides):
    now = int(datetime.now(timezone.utc).timestamp())
    claims = {
        "iss": keyset.issuer,
        "sub": "subject-1",
        "client_id": "student-client",
        "token_use": "access",
        "iat": now + issued,
        "exp": now + expires,
    }
    claims.update(overrides)
    return {key: value for key, value in claims.items() if value is not None}


def _signed(keyset, claims, *, key=None):
    return jwt.encode(
        claims, key or keyset.private_key, algorithm="RS256", headers={"kid": keyset.kid}
    )


def _hs256_with_public_key(keyset, claims):
    """The algorithm-confusion token: HMAC keyed with the public key's PEM."""
    def part(value: object) -> str:
        return base64.urlsafe_b64encode(json.dumps(value).encode()).rstrip(b"=").decode()

    signing_input = f"{part({'alg': 'HS256', 'kid': keyset.kid})}.{part(claims)}"
    pem = keyset.private_key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    digest = hmac.new(pem, signing_input.encode(), hashlib.sha256).digest()
    return f"{signing_input}.{base64.urlsafe_b64encode(digest).rstrip(b'=').decode()}"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("case", "expected"),
    [
        # Issued a moment "ahead" of this host's clock: accepted, as python-jose
        # accepted it. PyJWT refuses it unless told not to compare `iat` with the clock.
        ("iat_ahead_of_the_clock", None),
        ("expired", SecurityErrorCode.TOKEN_EXPIRED),
        ("no_exp", SecurityErrorCode.INVALID_TOKEN),
        ("no_iat", SecurityErrorCode.INVALID_TOKEN),
        ("other_issuer_claimed", SecurityErrorCode.INVALID_TOKEN),
        ("signed_by_another_key", SecurityErrorCode.INVALID_TOKEN),
        ("hs256_with_the_public_key", SecurityErrorCode.INVALID_TOKEN),
        ("not_a_token", SecurityErrorCode.INVALID_TOKEN),
    ],
)
async def test_the_verifier_decides_each_token_as_it_did_on_python_jose(
    rsa_jwks_keysets, case, expected
):
    first, second = rsa_jwks_keysets
    provider = JwksKeyProvider(
        FakeAsyncJwksTransport({first.issuer: first.jwks, second.issuer: second.jwks}),
        ttl_seconds=60,
        max_stale_seconds=120,
    )
    token = {
        "iat_ahead_of_the_clock": lambda: _signed(first, _claims(first, issued=30)),
        "expired": lambda: _signed(first, _claims(first, issued=-600, expires=-60)),
        "no_exp": lambda: _signed(first, _claims(first, exp=None)),
        "no_iat": lambda: _signed(first, _claims(first, iat=None)),
        "other_issuer_claimed": lambda: _signed(first, _claims(first, iss=second.issuer)),
        "signed_by_another_key": lambda: _signed(first, _claims(first), key=second.private_key),
        "hs256_with_the_public_key": lambda: _hs256_with_public_key(first, _claims(first)),
        "not_a_token": lambda: "not-a-token",
    }[case]()

    async def verify() -> VerifiedAccessToken:
        return await verify_access_token(
            token,
            allowed_issuers={first.issuer, second.issuer},
            allowed_client_ids={"student-client"},
            key_provider=provider,
        )

    if expected is None:
        assert (await verify()).subject == "subject-1"
        return
    with pytest.raises(SecurityDecisionError) as refused:
        await verify()
    assert refused.value.code is expected


@pytest.mark.asyncio
async def test_a_jwk_carrying_its_private_part_yields_only_the_public_key(rsa_jwks_keysets):
    first, _ = rsa_jwks_keysets
    private_jwk = {**RSAAlgorithm.to_jwk(first.private_key, as_dict=True), "kid": first.kid}
    provider = JwksKeyProvider(
        FakeAsyncJwksTransport({first.issuer: {"keys": [private_jwk]}}),
        ttl_seconds=60,
        max_stale_seconds=120,
    )

    key = await provider.get_key(first.issuer, first.kid)

    assert not hasattr(key, "sign")
    assert RSAAlgorithm.to_jwk(key, as_dict=True)["n"] == first.jwks["keys"][0]["n"]


def test_t472_02_dependency_path_denies_suspension_next_request_without_mutation():
    class MutableRepository:
        def __init__(self):
            self.status = "active"
            self.calls = []

        async def get_session_revocation(self, _issuer, _subject, _origin_jti):
            """No sign-in of this fixture was ever signed out."""
            return None

        async def get_binding(self, issuer, subject):
            self.calls.append(("get_binding", issuer, subject))
            return {"status": "active", "user_id": "student-1"}

        async def get_account_fence(self, user_id):
            self.calls.append(("get_account_fence", user_id))
            return {"status": "active", "generation": 1}

        async def get_account(self, user_id):
            self.calls.append(("get_account", user_id))
            return {"role": "student", "account_status": self.status}

        async def get_current_grants(self, user_id):
            self.calls.append(("get_current_grants", user_id))
            return []

    repository = MutableRepository()
    verified = VerifiedAccessToken(
        issuer="https://identity.test/primary",
        subject="subject-1",
        client_id="student-client",
        groups=("students",),
    )
    handler_calls = []
    app = FastAPI()

    @app.get("/protected")
    async def protected(user=Depends(require_role("student"))):
        handler_calls.append(user["sub"])
        return {"userId": user["sub"]}

    app.dependency_overrides[get_verified_token] = lambda: verified
    app.dependency_overrides[get_identity_repository] = lambda: repository
    client = TestClient(app)

    assert client.get("/protected").status_code == 200
    repository.status = "suspended"
    denied = client.get("/protected")
    assert denied.status_code == 403
    assert denied.json()["detail"]["code"] == "account_disabled"
    assert handler_calls == ["student-1"]
    assert {operation for operation, *_ in repository.calls} <= {
        "get_binding",
        "get_account_fence",
        "get_account",
        "get_current_grants",
    }


@pytest.mark.asyncio
async def test_t472_02_legacy_adapter_projects_only_resolved_actor_authority():
    from stoa.security.identity import AccountStatus, Actor, CanonicalRole, CapabilityGrant

    actor = Actor(
        user_id="admin-1",
        issuer="https://identity.test/primary",
        subject="provider-subject",
        role=CanonicalRole.ADMIN,
        account_status=AccountStatus.ACTIVE,
        cognito_group="admin",
        current_grants=(CapabilityGrant("student_support_lookup", "student:*", 4),),
    )

    legacy = await get_current_user(actor)
    assert legacy == {
        "sub": "admin-1",
        "user_id": "admin-1",
        "cognito_sub": "provider-subject",
        "role": "admin",
        "account_status": "active",
        "capabilities": {"student_support_lookup": "granted"},
        "must_change_password": False,
    }


@pytest.mark.asyncio
async def test_t472_07_repository_missing_fact_is_distinct_from_outage_and_timeout():
    assert await InMemorySecurityRepository().get("missing") is None
    with pytest.raises(RepositoryUnavailable):
        await FailingSecurityRepository().get("student-1")
    with pytest.raises(TimeoutError):
        await FailingSecurityRepository(timeout=True).get("student-1")


@pytest.mark.parametrize(
    "public_role",
    [
        "admin",
        "teacher",
        "tutor",
        "Admin",
        "TEACHER",
        "Ｔｅａｃｈｅｒ",
        "teachers",
        "teacher ",
        " unknown ",
    ],
    ids=lambda value: f"T-472-01-SEC-001-reject-{value.encode('unicode_escape').decode()}",
)
def test_t472_01_sec001_public_registration_rejects_privilege_without_mutation(
    public_role, monkeypatch, fake_cognito
):
    """Red until Plan 03: exercise the reachable API and both mutation boundaries."""
    database_mutations = []
    aws.install({Kind.COGNITO: fake_cognito})
    monkeypatch.setattr(auth.user_repo, "get_user_by_email", lambda _email: None)
    monkeypatch.setattr(auth.user_repo, "put_user", database_mutations.append)
    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    config.install(Settings(
        aws_region="eu-central-2",
        cognito_user_pool_id="offline-pool",
        cognito_student_client_id="student-client",
        cognito_parent_client_id="parent-client",
        cognito_teacher_client_id="teacher-client",
        cognito_admin_client_id="admin-client",
    ))

    response = TestClient(app).post(
        "/auth/register",
        json={
            "email": "attacker@example.com",
            "password": "ValidPass123!",
            "role": public_role,
        },
    )

    assert response.status_code in {400, 403, 422}
    fake_cognito.assert_zero_mutations()
    assert database_mutations == []


@pytest.mark.parametrize(
    "payload_patch",
    [
        {"roles": ["student", "admin"]},
        {"userRole": "teacher"},
        {"profile": {"role": "admin"}},
        {"profile": {"nested": {"roles": ["teacher"]}}},
    ],
)
def test_t472_01_registration_rejects_extra_or_nested_role_selectors_before_calls(
    payload_patch, monkeypatch, fake_cognito
):
    repository_calls = []
    aws.install({Kind.COGNITO: fake_cognito})
    monkeypatch.setattr(auth.user_repo, "put_user", repository_calls.append)
    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    config.install(Settings(
        aws_region="eu-central-2",
        cognito_user_pool_id="offline-pool",
        cognito_student_client_id="student-client",
        cognito_parent_client_id="parent-client",
        cognito_teacher_client_id="teacher-client",
        cognito_admin_client_id="admin-client",
    ))
    payload = {
        "email": "attacker@example.com",
        "password": "ValidPass123!",
        "role": "student",
        **payload_patch,
    }

    response = TestClient(app).post("/auth/register", json=payload)

    assert response.status_code == 422
    fake_cognito.assert_zero_mutations()
    assert repository_calls == []


@pytest.mark.parametrize("role", ["teacher", "admin", "tutor", "unknown"])
def test_t472_01_confirmation_rejects_non_public_registration_commands_without_mutation(
    role, monkeypatch, fake_cognito
):
    repository_mutations = []
    aws.install({Kind.COGNITO: fake_cognito})
    monkeypatch.setattr(
        auth.user_repo,
        "get_user_by_email",
        lambda _email: {
            "user_id": "privileged-1",
            "email": "privileged@example.com",
            "role": role,
            "registration_command": "public_self_service",
            "registration_role": role,
            "email_verification_status": "pending_verification",
            "email_verification_required": True,
        },
    )
    monkeypatch.setattr(
        auth.user_repo,
        "update_email_verification_state",
        lambda *args, **kwargs: repository_mutations.append((args, kwargs)),
    )
    monkeypatch.setattr(
        auth.public_identity_service,
        "require_public_identity_command",
        lambda _email: (_ for _ in ()).throw(
            auth.public_identity_service.PublicIdentityCommandConflict("invalid public role")
        ),
    )
    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")
    config.install(Settings(
        aws_region="eu-central-2",
        cognito_user_pool_id="offline-pool",
        cognito_student_client_id="student-client",
        cognito_parent_client_id="parent-client",
        cognito_teacher_client_id="teacher-client",
        cognito_admin_client_id="admin-client",
    ))

    response = TestClient(app).post(
        "/auth/email-verification/confirm",
        json={"email": "privileged@example.com", "confirmationCode": "123456"},
    )

    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "identity_conflict"
    fake_cognito.assert_zero_mutations()
    assert repository_mutations == []


@pytest.mark.parametrize(
    "claim_case",
    ["wrong-client", "wrong-issuer", "id-token", "expired", "unknown-kid", "jwks-outage"],
    ids=lambda value: f"T-472-02-SEC-004-{value}",
)
def test_t472_02_sec004_token_validation_cases_are_executable(claim_case):
    """Red until Plan 02 supplies the isolated token verifier."""
    from stoa.security.tokens import verify_token_case

    decision = verify_token_case(claim_case)
    assert decision.allowed is False
    assert decision.safe_code in {
        "invalid_token",
        "token_expired",
        "identity_provider_unavailable",
    }


@pytest.mark.parametrize(
    "raw_age",
    ["026", "0222222", 0, -1, 121, 222222, 1.5, "abc", True, 10**100],
)
def test_registration_refuses_every_bad_age(raw_age):
    """A bad age is refused by the model, so it never reaches the route."""
    with pytest.raises(ValidationError):
        RegisterRequest.model_validate(
            {
                "role": "student",
                "name": "Probe",
                "email": "probe@example.com",
                "password": "ValidPass123!",
                "profile": {
                    "age": raw_age,
                    "school": "X",
                    "grade": "8",
                    "parentName": "Parent",
                    "parentEmail": "parent@example.com",
                },
            }
        )


@pytest.mark.parametrize("blank", ["", "   "])
def test_registration_reads_a_blank_age_as_unanswered(blank):
    """Blank means the field was left empty, and the key is dropped.

    Carrying the empty string through reached int() in the route and raised
    there, after the Cognito account had already been created.
    """
    request = RegisterRequest.model_validate(
        {
            "role": "student",
            "name": "Probe",
            "email": "probe@example.com",
            "password": "ValidPass123!",
            "profile": {
                "age": blank,
                "school": "X",
                "grade": "8",
                "parentName": "Parent",
                "parentEmail": "parent@example.com",
            },
        }
    )

    assert "age" not in request.profile


def test_registration_requires_parent_contact_for_a_minor():
    """Under 18 without a guardian is refused by the server, not just the form."""
    with pytest.raises(ValidationError):
        RegisterRequest.model_validate(
            {
                "role": "student",
                "name": "Probe",
                "email": "minor@example.com",
                "password": "ValidPass123!",
                "profile": {"age": 17, "school": "X", "grade": "8"},
            }
        )


def test_validation_failures_never_echo_the_password():
    """The 422 body repeats what was sent unless something strips it.

    Exercised against the real application, because the handler that does the
    stripping is registered on it and every other registration test builds its
    own app without one.
    """
    from stoa.main import app as real_app

    secret = "PlaintextSecret123!"
    response = TestClient(real_app).post(
        "/auth/register",
        json={
            "role": "student",
            "name": "Probe",
            "email": "probe@example.com",
            "password": secret,
            "profile": {"age": 222222, "school": "X", "grade": "8"},
        },
    )

    assert response.status_code == 422
    assert secret not in response.text


# ---------------------------------------------------------------------------
# NP-04: logout must end the session for the backend too, not only for Cognito
# ---------------------------------------------------------------------------


class _DynamoShapedIdentityRepository:
    """Model the real table: numbers read back as Decimal, not int."""

    def __init__(self, issuer: str, subject: str):
        self.binding: dict[str, object] = {
            "status": "active",
            "user_id": "student-1",
            "issuer": issuer,
            "subject": subject,
        }
        self.revocations: list[tuple[str, str, int]] = []

    async def get_session_revocation(self, _issuer, _subject, _origin_jti):
        """No sign-in of this fixture was ever signed out."""
        return None

    async def get_binding(self, issuer, subject):
        if (issuer, subject) != (self.binding["issuer"], self.binding["subject"]):
            return None
        return dict(self.binding)

    async def get_account_fence(self, user_id):
        return {"status": "active", "generation": Decimal(1)}

    async def get_account(self, user_id):
        return {"role": "student", "account_status": "active"}

    async def get_current_grants(self, user_id):
        return []

    async def record_session_revocation(self, issuer, subject, revoked_before):
        self.revocations.append((issuer, subject, int(revoked_before)))
        current = self.binding.get("revoked_before")
        if current is None or int(current) < int(revoked_before):
            self.binding["revoked_before"] = Decimal(int(revoked_before))
        return int(self.binding["revoked_before"])


def _logout_settings(keyset) -> Settings:
    return Settings(
        aws_region="eu-central-2",
        cognito_user_pool_id="offline-pool",
        cognito_student_client_id="student-client",
        cognito_allowed_issuers=[keyset.issuer],
        cognito_access_client_ids=["student-client"],
    )


def _signed_token(keyset, *, issued_at: int, kid: str | None = None):
    return jwt.encode(
        {
            "iss": keyset.issuer,
            "sub": "subject-1",
            "client_id": "student-client",
            "token_use": "access",
            "cognito:groups": ["students"],
            "iat": issued_at,
            "exp": issued_at + 3600,
        },
        keyset.private_key,
        algorithm="RS256",
        headers={"kid": kid or keyset.kid},
    )


def _logout_app(keyset, repository):
    provider = JwksKeyProvider(
        FakeAsyncJwksTransport({keyset.issuer: keyset.jwks}),
        ttl_seconds=3600,
        max_stale_seconds=7200,
    )
    app = FastAPI()
    app.include_router(auth.router, prefix="/auth")

    @app.get("/protected")
    async def protected(actor=Depends(get_actor)):
        return {"userId": actor.user_id}

    config.install(_logout_settings(keyset))
    app.dependency_overrides[get_jwks_key_provider] = lambda: provider
    app.dependency_overrides[get_identity_repository] = lambda: repository
    return app


def test_logout_revokes_existing_token_at_protected_backend_route(
    rsa_jwks_keysets, fake_cognito, monkeypatch
):
    keyset, _ = rsa_jwks_keysets
    repository = _DynamoShapedIdentityRepository(keyset.issuer, "subject-1")
    aws.install({Kind.COGNITO: fake_cognito})
    client = TestClient(_logout_app(keyset, repository))

    now = int(datetime.now(timezone.utc).timestamp())
    stolen = _signed_token(keyset, issued_at=now - 60)
    headers = {"Authorization": f"Bearer {stolen}"}

    assert client.get("/protected", headers=headers).status_code == 200

    logout = client.post("/auth/logout", json={"access_token": stolen})
    assert logout.status_code == 204
    assert [operation for operation, _ in fake_cognito.calls] == ["global_sign_out"]
    assert repository.revocations and repository.revocations[0][:2] == (
        keyset.issuer,
        "subject-1",
    )

    replayed = client.get("/protected", headers=headers)
    assert replayed.status_code == 401
    assert replayed.json()["detail"]["code"] == "invalid_token"


def test_logout_leaves_a_later_legitimate_sign_in_usable(
    rsa_jwks_keysets, fake_cognito, monkeypatch
):
    """Negative control: the cut-off must not outlive the session it ended."""
    keyset, _ = rsa_jwks_keysets
    repository = _DynamoShapedIdentityRepository(keyset.issuer, "subject-1")
    aws.install({Kind.COGNITO: fake_cognito})
    client = TestClient(_logout_app(keyset, repository))

    now = int(datetime.now(timezone.utc).timestamp())
    old_token = _signed_token(keyset, issued_at=now - 60)
    assert client.post("/auth/logout", json={"access_token": old_token}).status_code == 204
    assert (
        client.get("/protected", headers={"Authorization": f"Bearer {old_token}"}).status_code
        == 401
    )

    fresh = _signed_token(keyset, issued_at=now + 60)
    reissued = client.get("/protected", headers={"Authorization": f"Bearer {fresh}"})
    assert reissued.status_code == 200, reissued.json()
    assert reissued.json() == {"userId": "student-1"}


def test_logout_does_not_record_a_cut_off_for_an_unverifiable_token(
    rsa_jwks_keysets, fake_cognito, monkeypatch
):
    keyset, other = rsa_jwks_keysets
    repository = _DynamoShapedIdentityRepository(keyset.issuer, "subject-1")
    aws.install({Kind.COGNITO: fake_cognito})
    client = TestClient(_logout_app(keyset, repository))

    forged = _signed_token(other, issued_at=int(datetime.now(timezone.utc).timestamp()))
    assert client.post("/auth/logout", json={"access_token": forged}).status_code == 204
    assert repository.revocations == []
    assert "revoked_before" not in repository.binding


@pytest.mark.asyncio
async def test_revoked_session_is_refused_before_the_deletion_command_is_built():
    from stoa.deps import get_deletion_command

    repository = _DynamoShapedIdentityRepository("https://identity.test/primary", "subject-1")
    repository.binding["revoked_before"] = Decimal(2000)
    verified = VerifiedAccessToken(
        issuer="https://identity.test/primary",
        subject="subject-1",
        client_id="student-client",
        groups=("students",),
        issued_at=1999,
    )
    with pytest.raises(SecurityDecisionError) as refused:
        await get_deletion_command(verified=verified, repository=repository)
    assert refused.value.status_code == 401
    assert refused.value.code == "invalid_token"


def test_unreadable_session_cut_off_fails_closed():
    from stoa.security.identity import enforce_session_not_revoked

    verified = VerifiedAccessToken(
        issuer="https://identity.test/primary",
        subject="subject-1",
        client_id="student-client",
        groups=("students",),
        issued_at=10_000,
    )
    enforce_session_not_revoked(verified, {"revoked_before": Decimal(9_999)})
    with pytest.raises(SecurityDecisionError) as refused:
        enforce_session_not_revoked(verified, {"revoked_before": object()})
    assert refused.value.code is SecurityErrorCode.INVALID_TOKEN


@pytest.mark.asyncio
async def test_verified_access_token_carries_the_issued_at_it_will_be_judged_by(
    rsa_jwks_keysets,
):
    keyset, _ = rsa_jwks_keysets
    provider = JwksKeyProvider(
        FakeAsyncJwksTransport({keyset.issuer: keyset.jwks}),
        ttl_seconds=3600,
        max_stale_seconds=7200,
    )
    issued_at = int(datetime.now(timezone.utc).timestamp()) - 30
    verified = await verify_access_token(
        _signed_token(keyset, issued_at=issued_at),
        allowed_issuers={keyset.issuer},
        allowed_client_ids={"student-client"},
        key_provider=provider,
    )
    assert verified.issued_at == issued_at


# ---------------------------------------------------------------------------
# NP-11: unknown kids must not buy one outbound JWKS fetch per request
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_unknown_jwt_kids_do_not_force_one_external_fetch_per_request(
    rsa_jwks_keysets,
):
    keyset, _ = rsa_jwks_keysets
    transport = FakeAsyncJwksTransport({keyset.issuer: keyset.jwks})
    current = 0.0

    provider = JwksKeyProvider(
        transport,
        ttl_seconds=300,
        max_stale_seconds=600,
        unknown_kid_cooldown_seconds=30,
        monotonic=lambda: current,
    )

    await provider.get_key(keyset.issuer, keyset.kid)
    assert len(transport.calls) == 1

    for index in range(10):
        current += 1.0
        with pytest.raises(SecurityDecisionError) as refused:
            await provider.get_key(keyset.issuer, f"attacker-kid-{index}")
        assert refused.value.code is SecurityErrorCode.INVALID_TOKEN

    assert len(transport.calls) == 2


@pytest.mark.asyncio
async def test_unknown_kid_cooldown_still_discovers_a_real_key_rotation(
    rsa_jwks_keysets,
):
    """Negative control: a cooldown that also blocks rotation is a permanent cache."""
    keyset, _ = rsa_jwks_keysets
    rotated = {"keys": [{**keyset.jwks["keys"][0], "kid": "primary-kid-v2"}]}
    transport = FakeAsyncJwksTransport(
        {keyset.issuer: [keyset.jwks, keyset.jwks, rotated]}
    )
    current = 0.0

    provider = JwksKeyProvider(
        transport,
        ttl_seconds=300,
        max_stale_seconds=600,
        unknown_kid_cooldown_seconds=30,
        monotonic=lambda: current,
    )

    await provider.get_key(keyset.issuer, keyset.kid)
    for index in range(5):
        current += 1.0
        with pytest.raises(SecurityDecisionError):
            await provider.get_key(keyset.issuer, f"attacker-kid-{index}")
    assert len(transport.calls) == 2

    current += 30.0
    rotated_key = await provider.get_key(keyset.issuer, "primary-kid-v2")
    assert RSAAlgorithm.to_jwk(rotated_key, as_dict=True)["n"] == keyset.jwks["keys"][0]["n"]
    assert len(transport.calls) == 3


@pytest.mark.asyncio
async def test_a_rotation_arriving_with_no_wasted_fetch_is_not_delayed_at_all(
    rsa_jwks_keysets,
):
    keyset, _ = rsa_jwks_keysets
    rotated = {"keys": [{**keyset.jwks["keys"][0], "kid": "primary-kid-v2"}]}
    transport = FakeAsyncJwksTransport({keyset.issuer: [keyset.jwks, rotated]})
    current = 0.0

    provider = JwksKeyProvider(
        transport,
        ttl_seconds=300,
        max_stale_seconds=600,
        unknown_kid_cooldown_seconds=30,
        monotonic=lambda: current,
    )

    await provider.get_key(keyset.issuer, keyset.kid)
    current += 1.0
    rotated_key = await provider.get_key(keyset.issuer, "primary-kid-v2")
    assert RSAAlgorithm.to_jwk(rotated_key, as_dict=True)["n"] == keyset.jwks["keys"][0]["n"]
    assert len(transport.calls) == 2


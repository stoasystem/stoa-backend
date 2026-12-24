"""The interface mode on the student profile (#803): by year group, simple or full.

The student's own choice of interface is kept on the profile, so it follows
them to another device. The backend stores the choice and nothing else: which
interface `auto` means for a year group is the client's to work out.
"""

from __future__ import annotations

from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from stoa.deps import get_actor, get_authorization_audit_sink
from stoa.main import RequestLocaleMiddleware
from stoa.routers import students
from stoa.security import declared_authorization
from stoa.security.identity import AccountStatus, Actor, CanonicalRole
from stoa.services import learning_profile_service, locale_service, message_catalog

from audit_helpers import MemoryAuthorizationAuditSink


LOCALES = ("de", "en", "fr", "it")
CODES = ["auto", "simple", "full"]


@pytest.fixture
def stored() -> dict[str, Any]:
    """The profile row, as a student who never chose an interface has it."""
    return {
        "user_id": "student-1",
        "role": "student",
        "account_status": "active",
        "name": "Student One",
        "grade": "grade_4_primary",
        "primary_subjects": ["math"],
        "created_at": "2026-07-15T00:00:00Z",
        "updated_at": "2026-07-15T00:00:00Z",
    }


@pytest.fixture
def writes() -> list[dict[str, Any]]:
    return []


@pytest.fixture
def client_for(monkeypatch, stored, writes):
    """A client signed in under a role, on a row that keeps what is written to it."""
    for module in (declared_authorization, students):
        monkeypatch.setattr(
            module.user_repo, "get_user", lambda user_id, **_kwargs: dict(stored)
        )

    def _update(user_id, **kwargs):
        writes.append(kwargs)
        names = kwargs.get("expression_attribute_names") or {}
        values = kwargs["expression_attribute_values"]
        for part in kwargs["update_expression"].removeprefix("SET ").split(", "):
            field, value = part.split(" = ")
            stored[names.get(field, field)] = values[value]
        return dict(stored)

    monkeypatch.setattr(students.user_repo, "update_profile_fields", _update)

    def _client(role: CanonicalRole = CanonicalRole.STUDENT) -> TestClient:
        user_id = "student-1" if role is CanonicalRole.STUDENT else "someone-else"
        actor = Actor(
            user_id,
            "https://identity.test",
            f"{user_id}-subject",
            role,
            AccountStatus.ACTIVE,
            role.value,
            (),
        )
        app = FastAPI()
        app.include_router(students.router, prefix="/students")
        app.add_middleware(RequestLocaleMiddleware)
        app.dependency_overrides[get_actor] = lambda: actor
        app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
        return TestClient(app)

    yield _client
    locale_service.set_request_locale(None)


@pytest.fixture
def client(client_for) -> TestClient:
    return client_for()


def _read(client: TestClient) -> str:
    response = client.get("/students/me/profile")
    assert response.status_code == 200
    return response.json()["interfaceMode"]


def test_a_profile_without_the_field_reads_as_auto(client, stored):
    assert "interface_mode" not in stored
    assert _read(client) == "auto"


@pytest.mark.parametrize(
    ("value", "read_as"),
    [
        ("auto", "auto"),
        ("simple", "simple"),
        ("full", "full"),
        (None, "auto"),
        ("", "auto"),
        ("Simple", "auto"),
        ("withdrawn", "auto"),
        (3, "auto"),
    ],
)
def test_a_stored_value_nobody_can_read_is_auto(client, stored, value, read_as):
    stored["interface_mode"] = value
    assert _read(client) == read_as


@pytest.mark.parametrize("code", CODES)
def test_every_mode_is_stored_as_its_code_and_read_back(client, stored, code):
    response = client.patch("/students/me/profile", json={"interfaceMode": code})
    assert response.status_code == 200
    assert response.json()["interfaceMode"] == code
    assert stored["interface_mode"] == code
    assert _read(client) == code


@pytest.mark.parametrize("grade", ["grade_1_primary", "grade_9_secondary", ""])
def test_auto_is_sent_as_auto_whatever_the_year_group(client, stored, grade):
    """The backend never works out which interface a year group gets."""
    stored["grade"] = grade
    assert _read(client) == "auto"


@pytest.mark.parametrize("blank", ["", "   "])
def test_clearing_the_mode_goes_back_to_auto(client, stored, blank):
    stored["interface_mode"] = "simple"
    response = client.patch("/students/me/profile", json={"interfaceMode": blank})
    assert response.status_code == 200
    assert response.json()["interfaceMode"] == "auto"
    assert stored["interface_mode"] == "auto"


@pytest.mark.parametrize("sent", ["Simple", "full x", "junior", "concise"])
@pytest.mark.parametrize("locale", LOCALES)
def test_an_unknown_mode_is_refused_and_nothing_is_written(client, writes, sent, locale):
    response = client.patch(
        "/students/me/profile",
        json={"interfaceMode": sent, "name": "Renamed"},
        headers={"Accept-Language": locale},
    )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail["code"] == "profile_choice_unknown"
    assert detail["fields"] == ["interfaceMode"]
    assert detail["message"] == message_catalog.TEXT["error.profile_choice_unknown"][locale]
    # Not even the valid field beside it.
    assert writes == []


@pytest.mark.parametrize("body", [{"name": "Renamed"}, {"answerStyle": "vivid"}])
def test_a_write_that_does_not_name_the_mode_leaves_it_alone(client, stored, writes, body):
    stored["interface_mode"] = "full"
    response = client.patch("/students/me/profile", json=body)
    assert response.status_code == 200
    assert response.json()["interfaceMode"] == "full"
    assert "interface_mode" not in writes[0]["update_expression"]


@pytest.mark.parametrize(
    ("locale", "labels"),
    [
        ("de", ["Automatisch nach Klasse", "Einfach", "Vollständig"]),
        ("en", ["Automatic, by year group", "Simple", "Full"]),
        ("fr", ["Automatique, selon le degré scolaire", "Simple", "Complet"]),
        ("it", ["Automatico, in base alla classe", "Semplice", "Completo"]),
    ],
)
def test_the_choices_are_offered_in_order_in_the_reader_s_language(client, locale, labels):
    headers = {"Accept-Language": locale}
    for response in (
        client.get("/students/me/profile", headers=headers),
        client.patch("/students/me/profile", json={"interfaceMode": "simple"}, headers=headers),
    ):
        assert response.status_code == 200
        choices = response.json()["choices"]
        assert choices["interfaceMode"] == [
            {"code": code, "label": label} for code, label in zip(CODES, labels, strict=True)
        ]
        # Sent in the wire's spelling only.
        assert "interface_mode" not in choices


@pytest.mark.parametrize("role", [CanonicalRole.PARENT, CanonicalRole.TEACHER, CanonicalRole.ADMIN])
def test_only_the_student_can_set_their_mode(client_for, writes, role):
    response = client_for(role).patch("/students/me/profile", json={"interfaceMode": "simple"})
    assert response.status_code >= 400
    assert writes == []


def test_the_codes_are_declared_once_auto_first():
    assert learning_profile_service.PROFILE_CHOICES["interface_mode"] == tuple(CODES)
    assert learning_profile_service.DEFAULT_INTERFACE_MODE == "auto"

"""Lighthouses (#755): a student's far goals, at most two, on their own profile.

Each lighthouse is the id of a constellation area or a horizon chapter, checked
against `lighthouse_targets.known_ids` when written. A third one, or an id that
names nothing, is refused with its own code and nothing in the request is
written. Only the student's own profile carries them.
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
from stoa.services import (
    constellation_zones,
    horizon_chapters,
    lighthouse_targets,
    locale_service,
    message_catalog,
)

from audit_helpers import MemoryAuthorizationAuditSink


KNOWN = frozenset({"algebra", "geometrie", "funktionen"})


def _actor(user_id="student-1", role=CanonicalRole.STUDENT):
    return Actor(
        user_id,
        "https://identity.test",
        f"{user_id}-subject",
        role,
        AccountStatus.ACTIVE,
        role.value,
        (),
    )


def _profile(**fields: Any) -> dict[str, Any]:
    return {
        "user_id": "student-1",
        "role": "student",
        "account_status": "active",
        "name": "Student One",
        "grade": "grade_7_secondary",
        "primary_subjects": ["math"],
        "created_at": "2026-07-15T00:00:00Z",
        "updated_at": "2026-07-15T00:00:00Z",
        **fields,
    }


def _profile_app(monkeypatch, profile: dict[str, Any], actor: Actor):
    writes: list[dict] = []
    monkeypatch.setattr(
        declared_authorization.user_repo, "get_user", lambda user_id, **_kwargs: dict(profile)
    )
    monkeypatch.setattr(students.user_repo, "get_user", lambda user_id, **_kwargs: dict(profile))
    monkeypatch.setattr(lighthouse_targets, "known_ids", lambda: KNOWN)

    def _update(user_id, **kwargs):
        writes.append(kwargs)
        stored = dict(profile)
        values = kwargs.get("expression_attribute_values") or {}
        if ":lh" in values:
            stored["lighthouses"] = values[":lh"]
        if ":n" in values:
            stored["name"] = values[":n"]
        return stored

    monkeypatch.setattr(students.user_repo, "update_profile_fields", _update)
    app = FastAPI()
    app.include_router(students.router, prefix="/students")
    app.add_middleware(RequestLocaleMiddleware)
    app.dependency_overrides[get_actor] = lambda: actor
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    return TestClient(app), writes


@pytest.fixture
def profile_client(monkeypatch):
    client, writes = _profile_app(monkeypatch, _profile(), _actor())
    yield client, writes
    locale_service.set_request_locale(None)


# ── Writing ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize(
    ("sent", "kept"),
    [
        (["algebra"], ["algebra"]),
        (["geometrie", "algebra"], ["geometrie", "algebra"]),
        ([" algebra ", "algebra"], ["algebra"]),
        ([], []),
    ],
)
def test_up_to_two_known_lighthouses_are_stored_in_the_order_sent(profile_client, sent, kept):
    client, writes = profile_client
    response = client.patch("/students/me/profile", json={"lighthouses": sent})

    assert response.status_code == 200
    assert response.json()["lighthouses"] == kept
    assert writes[0]["expression_attribute_values"][":lh"] == kept
    assert "lighthouses = :lh" in writes[0]["update_expression"]


@pytest.mark.parametrize("locale", ["de", "en", "fr", "it"])
def test_a_third_lighthouse_is_refused_and_nothing_is_written(profile_client, locale):
    client, writes = profile_client
    response = client.patch(
        "/students/me/profile",
        json={"lighthouses": ["algebra", "geometrie", "funktionen"], "name": "Renamed"},
        headers={"Accept-Language": locale},
    )

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail["code"] == "lighthouse_limit_exceeded"
    assert detail["fields"] == ["lighthouses"]
    assert detail["message"] == message_catalog.TEXT["error.lighthouse_limit_exceeded"][
        locale
    ].format(limit=2)
    assert writes == []


@pytest.mark.parametrize(
    "sent",
    [["atlantis"], ["algebra", "atlantis"], [""], ["ALGEBRA"]],
)
def test_a_lighthouse_naming_no_target_is_refused_and_nothing_is_written(profile_client, sent):
    client, writes = profile_client
    response = client.patch(
        "/students/me/profile", json={"lighthouses": sent, "name": "Renamed"}
    )

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail["code"] == "lighthouse_target_unknown"
    assert detail["fields"] == ["lighthouses"]
    assert writes == []


def test_a_write_that_does_not_name_lighthouses_leaves_them_alone(profile_client):
    client, writes = profile_client
    response = client.patch("/students/me/profile", json={"name": "Renamed"})

    assert response.status_code == 200
    assert "lighthouses" not in writes[0]["update_expression"]
    assert ":lh" not in writes[0]["expression_attribute_values"]


def test_clearing_does_not_read_the_targets(monkeypatch):
    """Taking every lighthouse down works even while the curriculum cannot be read."""

    def _unreadable() -> frozenset[str]:
        raise RuntimeError("curriculum unavailable")

    monkeypatch.setattr(lighthouse_targets, "known_ids", _unreadable)
    assert lighthouse_targets.to_store([]) == []


# ── Reading ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize(
    ("stored", "read_as"),
    [
        (None, []),
        ("algebra", []),
        (["algebra"], ["algebra"]),
        (["algebra", 3, "", "geometrie"], ["algebra", "geometrie"]),
        (["a", "b", "c"], ["a", "b"]),
    ],
)
def test_the_profile_reads_back_what_is_stored(monkeypatch, stored, read_as):
    profile = _profile() if stored is None else _profile(lighthouses=stored)
    client, _ = _profile_app(monkeypatch, profile, _actor())
    try:
        response = client.get("/students/me/profile")
    finally:
        locale_service.set_request_locale(None)

    assert response.status_code == 200
    assert response.json()["lighthouses"] == read_as


@pytest.mark.parametrize("role", [CanonicalRole.PARENT, CanonicalRole.TEACHER, CanonicalRole.ADMIN])
def test_only_the_student_can_set_their_lighthouses(monkeypatch, role):
    client, writes = _profile_app(monkeypatch, _profile(), _actor("someone-else", role))
    try:
        response = client.patch("/students/me/profile", json={"lighthouses": ["algebra"]})
    finally:
        locale_service.set_request_locale(None)
    assert response.status_code >= 400
    assert writes == []


def test_no_parent_teacher_or_admin_view_carries_lighthouses():
    from stoa.main import app

    schemas = app.openapi()["components"]["schemas"]
    carrying = {
        name for name, schema in schemas.items() if "lighthouses" in schema.get("properties", {})
    }
    assert carrying == {"StudentProfileResponse", "UpdateStudentProfileRequest"}


# ── The targets ──────────────────────────────────────────────────────────────

def test_targets_are_the_constellation_zones_and_the_horizon_chapters():
    known = lighthouse_targets.known_ids()

    assert {zone["id"] for zone in constellation_zones.zones()} <= known
    assert horizon_chapters.chapter_ids() <= known
    # A topic is no place on the learning network.
    assert "geometrie" not in known


def test_what_the_star_map_draws_can_be_stored():
    picked = ["math-vectors", "horizon-math-linear-algebra"]

    assert lighthouse_targets.to_store(picked) == picked


def test_a_chapter_that_became_a_zone_keeps_its_lighthouse():
    """Integral calculus left the horizon for a zone of its own (#807)."""
    old, new = "horizon-math-integral-calculus", "math-integral"

    assert lighthouse_targets.stored([old, "math-vectors"]) == [new, "math-vectors"]
    assert lighthouse_targets.stored([old, new]) == [new]
    assert lighthouse_targets.to_store([old]) == [new]


def test_a_moved_target_has_left_its_old_id_and_is_known_under_the_new_one():
    known = lighthouse_targets.known_ids()

    assert set(lighthouse_targets.MOVED) & known == set()
    assert set(lighthouse_targets.MOVED.values()) <= known

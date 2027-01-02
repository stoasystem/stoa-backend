"""A parent reads how far their child has come: the child's own home, read-only."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest
from fastapi.testclient import TestClient

from fakes import student_evidence as fake_evidence
from stoa.db.repositories import practice_repo
from stoa.routers import parents
from stoa.services import child_progress, knowledge_map_service, learning_profile_service
from stoa.services.knowledge_mastery_service import LitFact, LitSource
from test_parent_children import _app_for_user, _current_link  # noqa: F401

# A Wednesday; its Zurich week began on Monday 2026-06-01.
NOW = datetime(2026, 6, 3, 12, 0, tzinfo=UTC)
URL = "/parents/me/children/child-1/learning-progress"

CATALOG: dict[str, Any] = {
    "subjects": [
        {"id": "math", "name": "Mathematik", "order": 1},
        {"id": "physics", "name": "Physik", "order": 2},
    ],
    "topics": [
        {"id": "t", "subjectId": "math", "title": "Brüche", "order": 0},
        {"id": "p", "subjectId": "physics", "title": "Licht", "order": 0},
    ],
    "units": [
        {"id": f"m{n}", "subjectId": "math", "topicId": "t", "title": f"Stern {n}", "order": n}
        for n in range(1, 4)
    ]
    + [{"id": "p1", "subjectId": "physics", "topicId": "p", "title": "Brechung", "order": 1}],
    "lessons": [
        {"id": f"l-{unit}", "unitId": unit, "subjectId": subject, "topicId": topic}
        for unit, subject, topic in (
            ("m1", "math", "t"), ("m2", "math", "t"), ("m3", "math", "t"), ("p1", "physics", "p"),
        )
    ],
}


def _done(lesson: str, unit: str, at: str) -> dict[str, Any]:
    return {
        "lesson_id": lesson, "unit_id": unit, "subject_id": "math",
        "status": "completed", "completed_at": at,
    }


def _evidence(**facts: Any):
    return fake_evidence.evidence("child-1", catalog=CATALOG, now=NOW, **facts)


def _started():
    """Two stars lit by their quiz, one this week and one before the ledger opened."""
    return _evidence(
        star_quiz_passed=["m1", "m2"],
        lit=[
            LitFact("m1", "2026-05-20T10:00:00+00:00", LitSource.BACKFILLED, True),
            LitFact("m2", "2026-06-02T10:00:00+00:00", LitSource.QUIZ, True),
        ],
        ledger_open=True,
        progress=[
            # Sunday 23:30 in Zurich: still the week before.
            _done("l-m1", "m1", "2026-05-31T21:30:00+00:00"),
            # Monday 00:30 in Zurich: this week.
            _done("l-m2", "m2", "2026-05-31T22:30:00+00:00"),
        ],
        study_days=["2026-06-02", "2026-06-03"],
        review_due={"m1": 2},
    )


def test_a_parent_reads_the_stars_the_weeks_and_the_latest_lightings(monkeypatch):
    fake_evidence.install(monkeypatch, _started())

    response = TestClient(_app_for_user({"sub": "parent-local", "role": "parent"})).get(URL)

    assert response.status_code == 200
    body = response.json()
    # Physics is neither taken nor lit, so it is not listed.
    assert body["subjects"] == [
        {
            "subjectId": "math", "lit": 2, "inProgress": 0, "total": 3,
            "next": {"unitId": "m3", "title": "Stern 3", "started": False},
        }
    ]
    assert body["weeks"] == [
        {"weekStart": "2026-05-11", "starsLit": 0, "lessonsCompleted": 0, "studyDays": 0},
        {"weekStart": "2026-05-18", "starsLit": 0, "lessonsCompleted": 0, "studyDays": 0},
        {"weekStart": "2026-05-25", "starsLit": 0, "lessonsCompleted": 1, "studyDays": 1},
        {"weekStart": "2026-06-01", "starsLit": 1, "lessonsCompleted": 1, "studyDays": 3},
    ]
    # The backfilled lighting has no moment of its own.
    assert body["recentlyLit"] == [
        {"unitId": "m2", "title": "Stern 2", "subjectId": "math", "litAt": "2026-06-02T10:00:00+00:00"}
    ]
    assert (body["studyStreak"], body["practisedToday"], body["reviewDue"]) == (4, True, 2)


def test_the_parent_s_numbers_are_the_child_s_own_map_s():
    profile = {"primary_subjects": ["math"], "grade": "grade_8_secondary"}
    chosen = learning_profile_service.chosen_subjects(profile)
    sky = knowledge_map_service.knowledge_map(
        _started(), student_grade=profile["grade"], chosen_subject_ids=chosen,
        record_lightings=False,
    )
    mine = child_progress.for_parent(
        _started(), student_grade=profile["grade"], chosen_subject_ids=chosen
    )

    assert [(s["subjectId"], s["lit"], s["total"]) for s in mine["subjects"]] == [
        (g["subjectId"], g["lit"], g["total"]) for g in sky["galaxies"] if g["enrolled"]
    ]
    assert mine["subjects"][0]["next"]["unitId"] == next(
        star["unitId"] for star in sky["stars"] if star["recommendation"]
    )


def test_a_parent_s_read_writes_nothing_to_the_child(monkeypatch):
    written: list[str] = []
    monkeypatch.setattr(practice_repo, "record_lit_unit", lambda *a, **k: written.append("lit"))
    monkeypatch.setattr(practice_repo, "open_lit_ledger", lambda *a, **k: written.append("ledger"))
    monkeypatch.setattr(
        practice_repo, "mark_attempt_rollups_complete", lambda *a, **k: written.append("marker")
    )
    # A star lit by its quiz that the child's own map has not recorded yet.
    fake_evidence.install(monkeypatch, _evidence(star_quiz_passed=["m1"]))

    body = TestClient(_app_for_user({"sub": "parent-local", "role": "parent"})).get(URL).json()

    assert body["subjects"][0]["lit"] == 1
    assert body["recentlyLit"] == []
    assert written == []


def test_a_child_who_has_not_started_has_their_ticked_subject_and_nothing_else():
    body = child_progress.for_parent(_evidence(), chosen_subject_ids=["mathematics"])

    assert [(s["subjectId"], s["lit"], s["total"]) for s in body["subjects"]] == [("math", 0, 3)]
    assert body["subjects"][0]["next"]["unitId"] == "m1"
    assert body["recentlyLit"] == [] and body["studyStreak"] == 0


@pytest.mark.parametrize(("standing", "refused"), [("known", 403), ("unknown", 404)])
def test_it_needs_a_current_relationship(monkeypatch, standing, refused):
    def fail(*_args, **_kwargs):
        raise AssertionError("child evidence should not be read")

    monkeypatch.setattr(parents.student_evidence, "for_student", fail)
    app = _app_for_user({"sub": "parent-local", "role": "parent", "standing": standing})

    assert TestClient(app).get(URL).status_code == refused

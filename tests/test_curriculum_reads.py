"""The star map, the catalog and the learning profile read the curriculum once (#496).

The routes a student, a parent or a school opens built the student catalog
with `curriculum_service.list_catalog`, which read every unit row once per
topic (27 queries of all 237 units), and `student_evidence.Content` then read
every lesson row a second time for the exercise index. At production size the
star map read some 9,600 rows per load, the parent pages some 8,000, though the
curriculum they draw is under 2,000 rows.

The curriculum is still read whole where a route draws it whole - the bar is
one read of each kind of row per request, not none. The responses are
unchanged: they were recorded from origin/main `85d92d76` on the same fixture
and are compared field for field. The two learning profiles' weak topics were
recorded again when they began to come from `weak_topics` (#673): each carries
its `score`, and topics of equal score come newest first. The parent's two
pages and the two learning profiles were recorded again when readers were
named by one rule (#662): an entry's subject is the canonical id, a finished
lesson is called by its name, and a subject's `label` is the message catalog's
`subject.<id>` in the reader's language. The star map and the stars around
one were recorded again when each star began to say its `schoolYear` (#751):
nothing else changed. Each star again when it began to carry its gap
evidence (#762): `wrongAnswers` and `starQuizLost` are new.
The three star maps were recorded
again when they began to carry the constellation zones (#753): `zones` and
`zoneDependencies` are new, every other field is as it was; and again when
they began to carry the horizon chapters (#754): `horizonChapters` is new, and
empty. And again when the big zones were cut finer (2026-12-22): only `zones`,
`zoneDependencies` and `horizonChapters` differ. And again when the last zone
loops went (2026-12-24): six stars changed zone and two stars lost a
prerequisite, so only `zones`, `zoneDependencies`, `prerequisites` and those two
stars' own prerequisites differ. The star maps and the two catalogs were recorded
again for the three calculus stars (#807): three more units, their five
prerequisites, the zone `math-integral` with its two dependencies, and integral
calculus no longer among `horizonChapters`; nothing else changed.

To record them again: `STOA_RECORD_CURRICULUM_READS=1 pytest
tests/test_curriculum_reads.py -k responses_are_the_ones_main_gave`.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest
import time_machine
from fastapi import FastAPI
from fastapi.testclient import TestClient

from audit_helpers import MemoryAuthorizationAuditSink
from fakes.admission import seed_plan
from fakes.ask_question import _actor
from fakes.published_curriculum import ReadCountingTable, curriculum_rows
from stoa.db import table as db_table
from stoa.db.repositories import asked_knowledge_repo, practice_repo
from stoa.deps import get_actor, get_authorization_audit_sink
from stoa.routers import adaptive, parents, practice, students
from stoa.security.authorization import AuthorizedResource, ResourceRef, ResourceType
from stoa.security.identity import CanonicalRole

STUDENT = "student-1"
PARENT = "parent-1"
GOLDEN = Path(__file__).parent / "fixtures" / "curriculum_reads_496.json"
RECORD = bool(os.environ.get("STOA_RECORD_CURRICULUM_READS"))
SMALL, LARGE = 0.05, 0.25
READ_AT = "2026-11-18T12:00:00+00:00"
#: Lessons the student finished, the first of each of these many mathematics lessons.
FINISHED = 12

#: name -> (who asks, path). `{lesson}` is a mathematics lesson the student has
#: not finished, `{topic}` its topic.
ROUTES: dict[str, tuple[str, str]] = {
    "star_map": ("student", "/practice/knowledge-map"),
    "star_map_skeleton": ("student", "/practice/knowledge-map?view=skeleton"),
    "star_map_math": ("student", "/practice/knowledge-map?subjectId=math"),
    "stars_around": ("student", "/practice/knowledge-map/stars?subjectId=math"),
    "catalog": ("student", "/practice/curriculum/catalog"),
    "catalog_math": ("student", "/practice/curriculum/catalog?subjectId=math"),
    "lesson": ("student", "/practice/lessons/{lesson}"),
    "roadmap": ("student", "/practice/math/{topic}/roadmap"),
    "learning_profile": ("teacher", f"/students/{STUDENT}/learning-profile"),
    "parent_summary": ("parent", f"/parents/me/children/{STUDENT}/summary"),
    "parent_learning_profile": ("parent", f"/parents/me/children/{STUDENT}/learning-profile"),
    "parent_history": ("parent", f"/parents/me/children/{STUDENT}/history"),
}


def _table(monkeypatch: pytest.MonkeyPatch, scale: float) -> tuple[ReadCountingTable, dict[str, Any]]:
    table = ReadCountingTable()
    rows = curriculum_rows(scale)
    table.seed(*rows)
    table.seed_active_account(STUDENT)
    table.seed(
        {
            "PK": f"USER#{STUDENT}",
            "SK": "PROFILE",
            "user_id": STUDENT,
            "role": "student",
            "account_status": "active",
            "grade": "Grade 6",
            "subjects": ["mathematics", "physics"],
        }
    )
    maths = sorted(
        (
            row
            for row in rows
            if str(row["SK"]).startswith("LESSON#")
            and str(row["lesson_id"]).startswith("kb-mathematics-")
        ),
        key=lambda row: int(str(row["lesson_id"]).rsplit("l", 1)[1]),
    )
    for index, lesson in enumerate(maths[:FINISHED]):
        table.seed(
            {
                "PK": f"PROGRESS#{STUDENT}",
                "SK": f"LESSON#{lesson['lesson_id']}",
                "entity_type": "practice_progress",
                "student_id": STUDENT,
                "lesson_id": lesson["lesson_id"],
                "subject_id": lesson["subject_id"],
                "topic_id": lesson["topic_id"],
                "unit_id": lesson["unit_id"],
                "status": "completed",
                "completed_at": f"2026-11-{1 + index:02d}T10:00:00+00:00",
            }
        )
    for index, (subject, names) in enumerate(
        [("mathematics", ["brueche", "gleichungen"]), ("physics", ["Energie"])]
    ):
        put = asked_knowledge_repo.record_put(
            conversation_id=f"earlier-{index}",
            message_id="answer",
            student_id=STUDENT,
            subject=subject,
            points=[(name, None) for name in names],
            asked_at=f"2026-11-1{index}T10:00:00+00:00",
        )
        assert put is not None
        table.seed(put["Put"]["Item"])
    db_table.install(table)
    seed_plan(monkeypatch)
    table.reset_reads()
    return table, maths[FINISHED + 1]


def _client(who: str) -> TestClient:
    app = FastAPI()
    app.include_router(practice.router, prefix="/practice")
    app.include_router(students.router, prefix="/students")
    app.include_router(parents.router, prefix="/parents")
    app.include_router(adaptive.router, prefix="/adaptive")
    actor = {
        "student": lambda: _actor(),
        "teacher": lambda: _actor(role=CanonicalRole.TEACHER, user_id="teacher-1"),
        "parent": lambda: _actor(role=CanonicalRole.PARENT, user_id=PARENT),
    }[who]
    app.dependency_overrides[get_actor] = actor
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    if who == "parent":
        # Who may see the child is not what these tests are about: the child is given.
        child = AuthorizedResource(
            ref=ResourceRef(ResourceType.STUDENT, STUDENT, STUDENT),
            value={"user_id": STUDENT, "role": "student", "grade": "Grade 6", "name": "Mia"},
        )
        app.dependency_overrides[parents._parent_child_read] = lambda: child
        app.dependency_overrides[adaptive._parent_progress] = lambda: child
    if who == "teacher":
        _let_the_teacher_read(app)
    return TestClient(app, raise_server_exceptions=False)


def _let_the_teacher_read(app: FastAPI) -> None:
    for route in students.router.routes:
        if getattr(route, "path", "") == "/{student_id}/learning-profile":
            for dependency in route.dependant.dependencies:
                if dependency.call is not None and dependency.name not in {"actor", "user"}:
                    app.dependency_overrides[dependency.call] = lambda: AuthorizedResource(
                        ref=ResourceRef(ResourceType.STUDENT, STUDENT, STUDENT),
                        value={"user_id": STUDENT, "role": "student"},
                    )


def _get(name: str, lesson: dict[str, Any]) -> Any:
    who, template = ROUTES[name]
    path = template.format(lesson=lesson["lesson_id"], topic=lesson["topic_id"])
    response = _client(who).get(path)
    assert response.status_code == 200, f"{name}: {response.status_code} {response.text}"
    return response.json()


def test_the_responses_are_the_ones_main_gave(monkeypatch: pytest.MonkeyPatch) -> None:
    _table_, lesson = _table(monkeypatch, SMALL)

    with time_machine.travel(READ_AT, tick=False):
        responses = json.loads(
            json.dumps({name: _get(name, lesson) for name in ROUTES}, sort_keys=True)
        )

    if RECORD:
        # One route a line, so a recording shows as the routes that changed.
        lines = ",\n".join(
            f'"{name}": '
            + json.dumps(responses[name], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            for name in sorted(responses)
        )
        GOLDEN.write_text("{\n" + lines + "\n}\n", encoding="utf-8", newline="\n")
    recorded = json.loads(GOLDEN.read_text(encoding="utf-8"))
    assert set(responses) == set(recorded)
    for name in recorded:
        assert responses[name] == recorded[name], name
    # The fixture draws what changed: units under their topics, lessons with
    # their exercises counted from the lesson rows.
    assert recorded["catalog"]["units"] and recorded["catalog"]["lessons"]


def _catalog_rows(table: ReadCountingTable) -> int:
    """Subjects, topics, units and lessons: what one read of the curriculum is."""
    return sum(
        1
        for (pk, sk) in table.rows
        if pk == "PRACTICE" and sk.split("#", 1)[0] in {"SUBJECT", "TOPIC", "UNIT", "LESSON"}
    )


#: What a route reads beyond the curriculum: the student's own rows and the
#: one lesson's exercises. It does not grow with the curriculum.
OWN_ROWS = 120


@pytest.mark.parametrize("name", list(ROUTES))
def test_the_curriculum_is_read_at_most_once(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    read: dict[float, tuple[int, int, str]] = {}
    for scale in (SMALL, LARGE):
        table, lesson = _table(monkeypatch, scale)
        with time_machine.travel(READ_AT, tick=False):
            _get(name, lesson)
        read[scale] = (table.total_rows_scanned, _catalog_rows(table), table.report())

    reports = "\n\n".join(f"scale {scale}:\n{report}" for scale, (_, _, report) in read.items())
    for rows, catalog, _report in read.values():
        assert rows <= catalog + OWN_ROWS, reports
    # And what it reads grows with the curriculum by no more than one read of it.
    (small_rows, small_catalog, _), (large_rows, large_catalog, _) = read[SMALL], read[LARGE]
    assert large_rows - small_rows <= large_catalog - small_catalog, reports


# ── One topic's lessons, through GSI-TopicShelf (#513) ─────────────────────
#
# The roadmap, the lesson page and lesson completion still read every lesson
# row (the roadmap every unit row too) to find one topic's. They read that
# topic's through the index now: what they read beyond the topic's own units
# and lessons is the same however large the curriculum.

COMPLETION_GOLDEN = Path(__file__).parent / "fixtures" / "curriculum_reads_513.json"
TOPIC_ROUTES = ("roadmap", "lesson", "complete")


def _complete(monkeypatch: pytest.MonkeyPatch, lesson: dict[str, Any]) -> Any:
    # Whether every exercise was answered is not what these tests are about.
    monkeypatch.setattr(practice_repo, "unanswered_challenge_ids", lambda *_a, **_k: [])
    response = _client("student").post(f"/practice/lessons/{lesson['lesson_id']}/complete")
    assert response.status_code == 200, response.text
    return response.json()


def _topic_rows(table: ReadCountingTable, topic_id: str) -> int:
    """The topic's own units and lessons: what a route drawing the topic must read."""
    return sum(
        1
        for (pk, sk), row in table.rows.items()
        if pk == "PRACTICE"
        and sk.split("#", 1)[0] in {"UNIT", "LESSON"}
        and row.get("topic_id") == topic_id
    )


def test_completion_answers_as_main_did(monkeypatch: pytest.MonkeyPatch) -> None:
    _table_, lesson = _table(monkeypatch, SMALL)

    with time_machine.travel(READ_AT, tick=False):
        response = _complete(monkeypatch, lesson)

    recorded = json.loads(COMPLETION_GOLDEN.read_text(encoding="utf-8"))
    assert response == recorded["complete"]


@pytest.mark.parametrize("name", TOPIC_ROUTES)
def test_one_topic_is_read_not_the_curriculum(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    read: dict[float, ReadCountingTable] = {}
    beyond: dict[float, int] = {}
    for scale in (SMALL, LARGE):
        table, lesson = _table(monkeypatch, scale)
        with time_machine.travel(READ_AT, tick=False):
            if name == "complete":
                _complete(monkeypatch, lesson)
            else:
                _get(name, lesson)
        topic_rows = _topic_rows(table, lesson["topic_id"])
        read[scale] = table
        beyond[scale] = table.total_rows_scanned - topic_rows
        assert table.total_rows_scanned <= topic_rows + OWN_ROWS, table.report()
        assert not any(operation == "scan" for operation, *_ in table.reads), table.report()

    reports = "\n\n".join(f"scale {scale}:\n{table.report()}" for scale, table in read.items())
    assert beyond[SMALL] == beyond[LARGE], reports

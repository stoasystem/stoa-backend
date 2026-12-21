"""The nineteen placeholder stars merged into the real ones (#753)."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from fakes.dynamodb import FakeTable
from scripts import merge_placeholder_stars as merge
from scripts import seed_practice
from stoa.db import table as db_table
from stoa.db.repositories import practice_repo
from stoa.services import curriculum_translations, knowledge_base_catalog, student_evidence

STUDENT = "student-753"
SHORTEN = "brueche-brueche-kuerzen-addieren-und-subtrahieren"
MULTIPLY = "brueche-brueche-multiplizieren-und-dividieren"


@pytest.fixture(autouse=True)
def _no_waiting(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(db_table, "_sleep", lambda _seconds: None)
    # The double scans whole whatever segment it is asked for.
    monkeypatch.setattr(merge, "SCAN_SEGMENTS", 1)


def _published(lesson_id: str, unit_id: str, skill: str, order: int) -> list[dict[str, Any]]:
    """One lesson as a curriculum publish leaves it: row, exercise, pointer, version."""
    lesson = {
        "lesson_id": lesson_id, "unit_id": unit_id, "topic_id": "brueche",
        "title": lesson_id, "order": order,
    }
    exercise = practice_repo.version_challenge({
        "PK": "PRACTICE", "SK": f"CHALLENGE#{lesson_id}#{lesson_id}-c1",
        "challenge_id": f"{lesson_id}-c1", "lesson_id": lesson_id, "unit_id": unit_id,
        "topic_id": "brueche", "prompt": "1/2 + 1/4 = ?", "correct_answer": "3/4",
        "skills": [skill], "order": 1,
    })
    return [
        {"PK": "PRACTICE", "SK": f"LESSON#{lesson_id}", "version_id": "v1", **lesson},
        exercise,
        practice_repo.challenge_pointer(exercise),
        {
            "PK": f"CURRICULUM_VERSION#{lesson_id}", "SK": "VERSION#v1",
            "public_id": lesson_id, "version_id": "v1", "lesson": dict(lesson),
        },
    ]


@pytest.fixture
def table(fake_table: FakeTable) -> FakeTable:
    fake_table.seed_active_account(STUDENT)
    fake_table.seed(
        *(row for row in seed_practice.seed_rows(knowledge_base="live")),
        *_published("zap-bru-addition", "brueche-u2", "brueche-addieren", 105),
        *_published("zap-bru-ganzes", "brueche-u2", "brueche-ganzes-bestimmen", 103),
        {
            "PK": f"PROGRESS#{STUDENT}", "SK": "LESSON#zap-bru-addition", "owner_id": STUDENT,
            "student_id": STUDENT, "lesson_id": "zap-bru-addition", "unit_id": "brueche-u2",
            "status": "completed",
        },
        {
            "PK": f"ACTIVITY#{STUDENT}", "SK": "LIT#brueche-u2", "unit_id": "brueche-u2",
            "student_id": STUDENT, "lit_at": "2026-10-09T01:49:16+00:00",
        },
        {
            "PK": "CONV#c1", "SK": "KNOWLEDGE#m1", "student_id": STUDENT,
            "unit_ids": ["brueche-u2", MULTIPLY, "groessen-u1"],
        },
        {
            "PK": "CONV#c1", "SK": "MSG#m1", "student_id": STUDENT,
            "structured": {"answer": "3/4", "knowledgePoints": [
                {"name": "Brüche rechnen", "unitId": "brueche-u2"}, {"name": "Frei", "unitId": None},
            ]},
        },
    )
    for lesson, correct, minute in (
        ("zap-bru-addition", False, 0), ("zap-bru-addition", True, 1), ("zap-bru-ganzes", False, 2),
    ):
        practice_repo.put_attempt(
            STUDENT, f"{lesson}-c1", "3/4", correct, lesson_id=lesson, unit_id="brueche-u2",
            created_at=f"2026-12-01T10:0{minute}:00+00:00",
        )
    practice_repo.mark_attempt_rollups_complete(STUDENT)
    return fake_table


def _row(table: FakeTable, pk: str, sk: str) -> dict[str, Any]:
    return table.rows[(pk, sk)]


def _evidence_agrees(table: FakeTable) -> None:
    stored = student_evidence.stored_attempt_rollups(practice_repo.list_attempt_rollups(STUDENT))
    assert stored == student_evidence.expected_attempt_rollups(
        practice_repo.list_attempt_facts(STUDENT)
    )


def test_every_placeholder_goes_to_a_real_star_of_its_own_topic() -> None:
    topic = {unit["unit_id"]: unit["topic_id"] for unit in knowledge_base_catalog.units()}

    assert set(merge.MERGED_STARS) == set(knowledge_base_catalog.ZAP_UNITS)
    for old, star in {**merge.MERGED_STARS, **merge.LESSON_STARS}.items():
        if old in merge.MERGED_STARS:
            assert topic[star] == old.rsplit("-u", 1)[0]
        assert star in topic


def test_no_skill_and_no_seeded_content_is_left_under_a_placeholder() -> None:
    owners = set(curriculum_translations.SKILL_UNITS["mathematics"].values())
    assert owners & set(merge.MERGED_STARS) == set()

    for row in seed_practice.seed_rows(knowledge_base="live"):
        if row.get("unit_id") not in merge.MERGED_STARS:
            continue
        assert row["SK"].startswith("UNIT#"), row["SK"]
        assert row["rollout_state"] == seed_practice.RETIRED
        assert row["prerequisite_unit_ids"] == []


def test_a_dry_run_writes_nothing(table: FakeTable, capsys: pytest.CaptureFixture[str]) -> None:
    before = deepcopy(table.rows)

    assert merge.run(table, apply_writes=False) == 0

    assert table.rows == before
    printed = capsys.readouterr().out
    assert "lessons 2 | exercises 2 | stored versions 2" in printed
    assert "answers 3 | rollups 2 | lesson progress 1 | Ask records 1 | Ask answers 1" in printed
    assert STUDENT not in printed


def test_the_lessons_move_whole_as_extensions_after_the_stars_own(table: FakeTable) -> None:
    assert merge.run(table, apply_writes=True) == 0

    for lesson_id, star, order in (
        ("zap-bru-addition", SHORTEN, 705), ("zap-bru-ganzes", MULTIPLY, 703),
    ):
        for held in (
            _row(table, "PRACTICE", f"LESSON#{lesson_id}"),
            _row(table, f"CURRICULUM_VERSION#{lesson_id}", "VERSION#v1")["lesson"],
        ):
            assert (held["unit_id"], held["order"], held["extension"]) == (star, order, True)
            assert held["title"] == lesson_id
        exercise = _row(table, "PRACTICE", f"CHALLENGE#{lesson_id}#{lesson_id}-c1")
        assert exercise["unit_id"] == star
        assert practice_repo.get_challenge(f"{lesson_id}-c1")["unit_id"] == star


def test_a_students_evidence_follows_its_lesson(table: FakeTable) -> None:
    merge.run(table, apply_writes=True)

    units = {
        (row["lesson_id"], row["unit_id"])
        for (pk, _sk), row in table.rows.items()
        if pk == f"ATTEMPTS#{STUDENT}" and "lesson_id" in row
    }
    assert units == {("zap-bru-addition", SHORTEN), ("zap-bru-ganzes", MULTIPLY)}
    _evidence_agrees(table)
    assert _row(table, f"PROGRESS#{STUDENT}", "LESSON#zap-bru-addition")["unit_id"] == SHORTEN
    assert _row(table, f"ACTIVITY#{STUDENT}", "LIT#brueche-u2")["unit_id"] == "brueche-u2"
    assert _row(table, "CONV#c1", "KNOWLEDGE#m1")["unit_ids"] == [
        MULTIPLY, "groessen-gewicht-hohlmasse-und-geld",
    ]
    assert _row(table, "CONV#c1", "MSG#m1")["structured"] == {
        "answer": "3/4",
        "knowledgePoints": [
            {"name": "Brüche rechnen", "unitId": MULTIPLY}, {"name": "Frei", "unitId": None},
        ],
    }


def test_an_answer_given_under_the_new_star_meanwhile_is_joined(table: FakeTable) -> None:
    practice_repo.put_attempt(
        STUDENT, "zap-bru-ganzes-c1", "3/4", True, lesson_id="zap-bru-ganzes", unit_id=MULTIPLY,
        created_at="2026-12-02T10:00:00+00:00",
    )

    assert merge.run(table, apply_writes=True) == 0

    _evidence_agrees(table)


def test_a_second_run_finds_nothing_to_write(
    table: FakeTable, capsys: pytest.CaptureFixture[str]
) -> None:
    merge.run(table, apply_writes=True)
    after = deepcopy(table.rows)
    capsys.readouterr()

    assert merge.run(table, apply_writes=True) == 0

    assert "Nothing to write." in capsys.readouterr().out
    assert table.rows == after


def test_nothing_is_written_before_the_seed_has_run(table: FakeTable) -> None:
    _row(table, "PRACTICE", "UNIT#brueche-u2")["rollout_state"] = "active"
    before = deepcopy(table.rows)

    assert merge.run(table, apply_writes=True) == 1

    assert table.rows == before


def test_an_exercise_changed_since_it_was_read_is_skipped(table: FakeTable) -> None:
    rows = deepcopy(list(table.rows.values()))
    key = ("PRACTICE", "CHALLENGE#zap-bru-ganzes#zap-bru-ganzes-c1")
    table.rows[key] = practice_repo.version_challenge({**table.rows[key], "prompt": "Neu"})

    assert merge.run(table, apply_writes=True, rows=rows) == 1

    assert table.rows[key]["prompt"] == "Neu"
    assert merge.run(table, apply_writes=True) == 1  # its pointer still names the old version

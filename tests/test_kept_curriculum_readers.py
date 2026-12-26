"""What is made of the kept curriculum changes with it, and only with it (#832).

The Ask list of stars used to keep a copy of its own for five minutes without
looking at the catalog stamp, and the names of the whole curriculum were
worked out again for every request.
"""

from __future__ import annotations

from typing import Any

import pytest

from fakes.published_curriculum import ReadCountingTable, curriculum_rows
from stoa.db import table as db_table
from stoa.services import curriculum_cache, curriculum_names, star_map_candidates, student_evidence

STUDENT = "student-1"


@pytest.fixture
def table() -> ReadCountingTable:
    table = ReadCountingTable()
    table.seed(*curriculum_rows(0.05))
    db_table.install(table)
    curriculum_cache.touch_catalog_stamp()
    return table


def _shown() -> dict[str, str]:
    # `conftest` answers this for tests that ask a question; read the map itself.
    found = _FOR_STUDENT(STUDENT, locale="de")
    assert found is not None
    return {star["unitId"]: star["name"] for star in found}


_FOR_STUDENT = star_map_candidates.for_student


def _lessons_of(table: ReadCountingTable, unit_id: str) -> list[dict[str, Any]]:
    return [row for row in table.rows.values() if str(row["SK"]).startswith("LESSON#") and row.get("unit_id") == unit_id]


def _built(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The languages a whole curriculum's name table is made in, as it is made."""
    made: list[str] = []
    real = curriculum_names.for_reader

    def for_reader(locale: str, *, catalog: Any = None, rows: Any = ()) -> curriculum_names.Names:
        if catalog is not None:
            made.append(locale)
        return real(locale, catalog=catalog, rows=rows)

    monkeypatch.setattr(curriculum_names, "for_reader", for_reader)
    return made


def test_a_withdrawn_star_is_off_the_next_answers_list(
    table: ReadCountingTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = _shown()
    star = next(iter(before))
    table.seed(*({**row, "rollout_state": "archived", "status": "archived"} for row in _lessons_of(table, star)))
    curriculum_cache.touch_catalog_stamp()

    after = _shown()

    assert star not in after
    assert set(after) == set(before) - {star}


def test_a_second_answer_reads_the_stamp_and_none_of_the_curriculum(
    table: ReadCountingTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    _shown()
    table.reset_reads()

    _shown()

    assert table.total_items_read == 1, table.report()


def test_the_names_are_worked_out_once_per_language_and_again_for_a_new_curriculum(
    table: ReadCountingTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = _built(monkeypatch)

    for locale in ("de", "fr", "de", "fr"):
        student_evidence.Content(locale=locale).names(locale)
    assert made == ["de", "fr"]

    curriculum_cache.touch_catalog_stamp()
    student_evidence.Content(locale="de").names("de")
    assert made == ["de", "fr", "de"]


def test_the_kept_names_say_what_names_made_for_one_request_say(table: ReadCountingTable) -> None:
    for locale in ("de", "en", "fr", "it"):
        content = student_evidence.Content(locale=locale)
        kept = content.names(locale)
        fresh = curriculum_names.for_reader(locale, catalog=content.catalog, rows=content.named_rows)
        ids = [str(row["id"]) for key in ("topics", "units", "lessons") for row in content.rows(key)]
        titles = [str(row["title"]) for key in ("topics", "units", "lessons") for row in content.rows(key)]

        assert ids
        assert [kept.name(item) for item in ids] == [fresh.name(item) for item in ids]
        assert [kept.resolve(item) for item in ids + titles] == [fresh.resolve(item) for item in ids + titles]


def test_a_reader_changing_its_catalog_does_not_change_the_kept_names(table: ReadCountingTable) -> None:
    content = student_evidence.Content(locale="de")
    unit = content.units[0]
    title = str(unit["title"])
    for row in content.catalog["units"]:
        row["title"] = "geändert"

    names = content.names("de")
    for row in content.catalog["units"]:
        row["title"] = "noch einmal"

    assert names.name(unit["id"]) == title
    assert names.resolve("geändert") is None
    assert student_evidence.Content(locale="de").names("de").name(unit["id"]) == title


def test_a_catalog_handed_in_or_in_another_language_has_names_of_its_own(
    table: ReadCountingTable, monkeypatch: pytest.MonkeyPatch
) -> None:
    handed = student_evidence.Content(
        locale="de", catalog={"units": [{"id": "own", "title": "Eigener"}]}, named_rows=[]
    )
    assert handed.names("de").name("own") == "Eigener"

    student_evidence.Content(locale="de").names("en")
    made = _built(monkeypatch)
    student_evidence.Content(locale="en").names("en")
    assert made == ["en"], "names made for a German catalog are not kept for English readers"

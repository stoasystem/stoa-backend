"""An old Ask record that names a retired star is read as the star it became.

Nineteen stars of mathematics were merged into knowledge-base stars and
archived (#753). The Ask records and question rows written before hold the
star's title as the answer wrote it, in the language it was asked in, and those
names were not rewritten. The catalog no longer shows the retired star, so its
title was taken for a free name: a parent reading in German was shown "Solving
simple equations". `curriculum_names.resolve` now takes any spelling of a
retired star to the star that holds its content (`knowledge_base_catalog.MERGED_STARS`).

The curriculum here is the one the seed writes, archived rows included, behind
the real reads and the parent's three routes.
"""

from __future__ import annotations

from collections.abc import Iterator
from functools import cache
from typing import Any

import pytest
import time_machine
from fastapi import FastAPI
from fastapi.testclient import TestClient

from actor_helpers import install_actor_overrides
from fakes.published_curriculum import ReadCountingTable
from scripts import seed_practice
from stoa.db import table as db_table
from stoa.db.repositories import asked_knowledge_repo
from stoa.main import RequestLocaleMiddleware
from stoa.routers import adaptive, parents
from stoa.services import curriculum_cache, curriculum_names, curriculum_service, locale_service
from stoa.services.knowledge_base_catalog import MERGED_STARS, ZAP_UNITS

CHILD = "child-753"
PARENT = "parent-753"
LOCALES = curriculum_names.LOCALES
READ_AT = "2026-12-24T12:00:00+00:00"
FREE = "Kopfrechnen mit Zehnerpotenzen"

EQUATIONS = MERGED_STARS["gleichungen-u1"]
MULTIPLYING = MERGED_STARS["brueche-u2"]
SHORTENING = MERGED_STARS["brueche-u1"]


@cache
def _rows() -> tuple[dict[str, Any], ...]:
    return tuple(seed_practice.seed_rows())


@cache
def _titles() -> dict[str, dict[str, str]]:
    """Every star's names as its row carries them, the retired ones' too."""
    return {row["unit_id"]: row["titles"] for row in _rows() if row["SK"].startswith("UNIT#")}


#: What the child asked, oldest first: the names an answer wrote, and when.
ASKED = [
    # The three names production showed a parent reading in German.
    ("2026-12-01T10:00:00+00:00", ["Solving simple equations", "Calculating with fractions"]),
    ("2026-12-02T10:00:00+00:00", ["Understanding and reducing fractions"]),
    # The same retired star, in another language and by its id.
    ("2026-12-03T10:00:00+00:00", ["Résoudre des équations simples"]),
    ("2026-12-04T10:00:00+00:00", ["gleichungen-u1"]),
    # The star it became, named by its own title.
    ("2026-12-05T10:00:00+00:00", [_titles()[EQUATIONS]["it"]]),
    ("2026-12-06T10:00:00+00:00", [FREE]),
]


@pytest.fixture
def client() -> Iterator[TestClient]:
    table = ReadCountingTable()
    table.seed(*_rows())
    for user_id, role in ((CHILD, "student"), (PARENT, "parent")):
        table.seed_active_account(user_id)
        table.seed(
            {
                "PK": f"USER#{user_id}",
                "SK": "PROFILE",
                "user_id": user_id,
                "role": role,
                "account_status": "active",
                "name": user_id,
            }
        )
    for index, (asked_at, names) in enumerate(ASKED):
        put = asked_knowledge_repo.record_put(
            conversation_id=f"conversation-{index}",
            message_id="answer",
            student_id=CHILD,
            subject="mathematics",
            points=[(name, None) for name in names],
            asked_at=asked_at,
        )
        assert put is not None
        table.seed(put["Put"]["Item"])
    db_table.install(table)
    curriculum_cache.forget()
    app = FastAPI()
    app.include_router(parents.router, prefix="/parents")
    app.include_router(adaptive.router, prefix="/adaptive")
    app.add_middleware(RequestLocaleMiddleware)
    install_actor_overrides(app, {"sub": PARENT, "role": "parent"})
    with time_machine.travel(READ_AT, tick=False):
        yield TestClient(app)
    curriculum_cache.forget()
    locale_service.set_request_locale(None)


def _get(client: TestClient, path: str, locale: str) -> dict[str, Any]:
    response = client.get(path, headers={"Accept-Language": locale})
    assert response.status_code == 200, response.text
    return response.json()


def _expected(locale: str) -> list[tuple[str, str, int, str]]:
    """The weak topics in order: id, name, count, newest evidence."""
    titles = _titles()
    return [
        (EQUATIONS, titles[EQUATIONS][locale], 4, "2026-12-05T10:00:00+00:00"),
        (FREE.casefold(), FREE, 1, "2026-12-06T10:00:00+00:00"),
        (SHORTENING, titles[SHORTENING][locale], 1, "2026-12-02T10:00:00+00:00"),
        (MULTIPLYING, titles[MULTIPLYING][locale], 1, "2026-12-01T10:00:00+00:00"),
    ]


def _read(topics: list[dict[str, Any]]) -> list[tuple[str, str, int, str]]:
    return [
        (topic["topicId"], topic["label"], topic["count"], topic["latestEvidenceAt"])
        for topic in topics
    ]


@pytest.mark.parametrize("locale", LOCALES)
def test_the_parent_summary_names_the_star_a_retired_one_became(
    client: TestClient, locale: str
) -> None:
    summary = _get(client, f"/parents/me/children/{CHILD}/summary", locale)

    assert summary["weakTopics"] == [name for _id, name, _count, _at in _expected(locale)]


@pytest.mark.parametrize("locale", LOCALES)
def test_the_learning_profile_counts_a_retired_star_as_the_one_it_became(
    client: TestClient, locale: str
) -> None:
    profile = _get(client, f"/parents/me/children/{CHILD}/learning-profile", locale)

    assert _read(profile["weakTopics"]) == _expected(locale)


@pytest.mark.parametrize("locale", LOCALES)
def test_the_adaptive_progress_counts_a_retired_star_as_the_one_it_became(
    client: TestClient, locale: str
) -> None:
    progress = _get(client, f"/adaptive/parents/me/children/{CHILD}/progress", locale)

    assert _read(progress["weakAreas"]) == _expected(locale)


# ── Every retired star ──────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def names() -> curriculum_names.Names:
    """The seeded curriculum's names, as a German reader's request builds them."""
    by_kind = {
        kind: [row for row in _rows() if row["SK"].startswith(f"{kind}#")]
        for kind in ("SUBJECT", "TOPIC", "UNIT", "LESSON")
    }
    snapshot = curriculum_cache.Snapshot(
        subjects=tuple(by_kind["SUBJECT"]),
        topics=tuple(by_kind["TOPIC"]),
        units=tuple(by_kind["UNIT"]),
        lessons=tuple(by_kind["LESSON"]),
        challenges={},
    )
    catalog = curriculum_service.list_catalog(locale="de", snapshot=snapshot)
    return curriculum_names.for_reader(
        "de", catalog=catalog, rows=[*snapshot.topics, *snapshot.units, *snapshot.lessons]
    )


@pytest.mark.parametrize("retired", MERGED_STARS)
def test_every_spelling_of_a_retired_star_resolves_to_the_star_it_became(
    names: curriculum_names.Names, retired: str
) -> None:
    titles = _titles()[retired]
    assert list(titles) == list(LOCALES)

    for spelling in (retired, ZAP_UNITS[retired], *titles.values()):
        assert names.resolve(spelling) == MERGED_STARS[retired], spelling
        assert names.resolve(curriculum_names.slug(spelling)) == MERGED_STARS[retired], spelling


def test_a_row_that_records_a_retired_star_counts_for_where_its_lesson_went(
    names: curriculum_names.Names,
) -> None:
    # Adding fractions left "Brüche rechnen" for the other star.
    assert names.resolve("brueche", unit_id="brueche-u2", lesson_id="brueche-l3") == SHORTENING
    # With no lesson the curriculum knows, the star it was merged into; not the bare topic.
    assert names.resolve("brueche", unit_id="brueche-u2", lesson_id="gone") == MULTIPLYING
    assert names.resolve("brueche", unit_id="brueche-u2") == MULTIPLYING


# ── What must not change ────────────────────────────────────────────────────


def _small(*units: tuple[str, str]) -> dict[str, Any]:
    return {
        "units": [
            {"id": unit_id, "subjectId": "math", "topicId": "gleichungen", "title": title}
            for unit_id, title in units
        ]
    }


RETIRED_ROW = {
    "unit_id": "gleichungen-u1",
    "topic_id": "gleichungen",
    "title": "Einfache Gleichungen lösen",
    "titles": {"de": "Einfache Gleichungen lösen", "en": "Solving simple equations"},
}


def test_a_retired_title_a_live_star_now_carries_names_the_live_star() -> None:
    catalog = _small((EQUATIONS, "Lineare Gleichungen"), ("other", "Solving simple equations"))
    names = curriculum_names.for_reader("en", catalog=catalog, rows=[RETIRED_ROW])

    assert names.resolve("Solving simple equations") == "other"
    assert names.resolve("Einfache Gleichungen lösen") == EQUATIONS


def test_a_retired_star_resolves_to_nothing_the_catalog_does_not_show() -> None:
    names = curriculum_names.for_reader("en", catalog=_small(("other", "Etwas")), rows=[RETIRED_ROW])

    assert names.resolve("Solving simple equations") is None
    assert names.resolve("gleichungen-u1", unit_id="gleichungen-u1") is None


def test_a_star_still_in_the_catalog_is_itself() -> None:
    catalog = _small(("gleichungen-u1", "Einfache Gleichungen lösen"), (EQUATIONS, "Lineare Gleichungen"))
    names = curriculum_names.for_reader("en", catalog=catalog, rows=[RETIRED_ROW])

    assert names.resolve("gleichungen-u1") == "gleichungen-u1"
    assert names.resolve("Solving simple equations") == "gleichungen-u1"

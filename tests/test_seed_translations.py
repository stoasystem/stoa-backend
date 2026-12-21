"""Card 139: the seeded ZAP exercises read in the reader's language, and the
backfill writes that onto a table seeded before it, and nothing else."""

from __future__ import annotations

import re
from typing import Any

import pytest

from fakes.dynamodb import FakeTable
from scripts import backfill_seed_translations as backfill
from scripts import seed_practice
from stoa.db import table as db_table
from stoa.db.repositories import practice_repo
from stoa.services import (
    answer_judging,
    exercise_localization,
    knowledge_base_catalog,
    practice_projection_service,
)

LOCALES = ("en", "fr", "it")
SHOWN_TEXT = ("prompt", "explanation", "correct_feedback", "incorrect_feedback", "topic_title")
# German words and letters none of the three translations has any business holding.
GERMAN = re.compile(
    r"[äöüÄÖÜß]|\b(und|der|die|das|ist|von|mit|nicht|richtig|genau|korrekt|berechne|"
    r"löse|welche[rsn]?|wie|viele|viel|schüler|liter|franken|tage|stunden|jahre|denn|nein|ja|"
    r"kürze|hat|sind|eine?[nr]?|gleichung|bruch|brüche|fläche|umfang)\b",
    re.IGNORECASE,
)


def _seeded_challenges() -> list[dict[str, Any]]:
    return [
        row for row in seed_practice.seed_rows()
        if row["PK"] == "PRACTICE" and row["SK"].startswith("CHALLENGE#")
    ]


def _live() -> list[dict[str, Any]]:
    return [row for row in _seeded_challenges() if row.get("rollout_state") != seed_practice.RETIRED]


def test_every_live_seeded_exercise_is_translated_and_none_is_left_over() -> None:
    live = {row["challenge_id"] for row in _live()}
    assert live == set(seed_practice.authored_translations())
    retired = [row for row in _seeded_challenges() if row.get("rollout_state") == seed_practice.RETIRED]
    assert retired and all("translations" not in row for row in retired)


@pytest.mark.parametrize("locale", LOCALES)
def test_no_german_reaches_a_reader_in_another_language(locale: str) -> None:
    for row in _live():
        shown = exercise_localization.localized(row, locale)
        preview = practice_projection_service.build_challenge_preview(row, locale)
        assert shown["prompt"] != row["prompt"], row["challenge_id"]
        assert preview["prompt"] == shown["prompt"]
        assert preview["topic"] == seed_practice.TRANSLATED_TITLES[row["topic_id"]][locale]
        texts = [shown[name] for name in SHOWN_TEXT]
        texts += list(shown.get("options") or [])
        # Accepted answers are not shown; they keep the German writings on purpose.
        texts.append(shown["correct_answer"])
        for text in texts:
            assert not GERMAN.search(str(text)), f"{row['challenge_id']} {locale}: {text!r}"


def test_no_live_prompt_starts_with_an_exam_label() -> None:
    """Six prompts of the ZAP lessons began with "(ZAP)" or "(ZAP 2024)", in
    every language: the lesson already says it holds ZAP tasks, nothing in the
    repository ties the years to a paper, and the exercises moved out of the
    retired ZAP star had already lost theirs. A source belongs in a tag."""
    for row in _live():
        prompts = [row["prompt"], *(text["prompt"] for text in row["translations"].values())]
        assert not [prompt for prompt in prompts if prompt.startswith("(")], row["challenge_id"]


@pytest.mark.parametrize("locale", LOCALES)
def test_translation_does_not_change_what_counts_as_right(locale: str) -> None:
    for row in _live():
        assert exercise_localization.translation_issues(row, max_text=2000) == []
        shown = exercise_localization.localized(row, locale)
        accepted = shown.get("accepted_answers", [])
        # The stored key, the translated key and every stored alternative count.
        for answer in (row["correct_answer"], shown["correct_answer"], *row.get("accepted_answers", [])):
            assert answer_judging.judge(answer, shown["correct_answer"], accepted), row["challenge_id"]
        if row.get("options"):
            index = row["options"].index(row["correct_answer"])
            assert shown["options"][index] == shown["correct_answer"]
            assert len(shown["options"]) == len(row["options"])


def test_the_ratio_star_is_no_longer_named_like_the_knowledge_base_one() -> None:
    unit = next(row for row in seed_practice.seed_rows() if row["SK"] == "UNIT#prozentrechnung-u2")
    star = next(
        u for u in knowledge_base_catalog.units()
        if u["unit_id"] == "prozentrechnung-verhaeltnisse-und-proportionalitaet"
    )
    assert unit["title"] == unit["titles"]["de"] == "Verhältnisse und Dreisatz"
    for locale in ("de", *LOCALES):
        assert unit["titles"][locale] != star["titles"][locale]


# -- backfill ---------------------------------------------------------------------


OLD_UNIT = {
    "title": "Verhältnisse und Proportionalität",
    "titles": {"de": "Verhältnisse und Proportionalität", "en": "Ratios and proportionality",
               "fr": "Proportions et proportionnalité", "it": "Rapporti e proporzionalità"},
    "description": "Verhältnisse, direkte und indirekte Proportionalität.",
}
OLD_TOPIC = {"description": "Prozentwert, Grundwert, Verhältnisse und Proportionalität – ZAP-typisch."}
UNIT_KEY = ("PRACTICE", "UNIT#prozentrechnung-u2")
TOPIC_KEY = ("PRACTICE", "TOPIC#prozentrechnung")


def _before_card_139() -> list[dict[str, Any]]:
    """The seeded rows as the table holds them before this card."""
    rows = []
    for row in seed_practice.seed_rows():
        if row["PK"] == "PRACTICE" and row["SK"].startswith("CHALLENGE#"):
            stored = _versioned({k: v for k, v in row.items() if k != "translations"})
            rows += [stored, practice_repo.challenge_pointer(stored)]
        elif (row["PK"], row["SK"]) == UNIT_KEY:
            rows.append({**row, **OLD_UNIT})
        elif (row["PK"], row["SK"]) == TOPIC_KEY:
            rows.append({**row, **OLD_TOPIC})
    return rows


def _versioned(row: dict[str, Any]) -> dict[str, Any]:
    canonical = practice_repo.version_challenge(row)
    decision = dict(row["hint_non_derivability_decision"])
    decision["challenge_version"] = canonical["challenge_version"]
    decision["content_hash"] = canonical["challenge_content_hash"]
    canonical["hint_non_derivability_decision"] = decision
    return canonical


@pytest.fixture
def table() -> FakeTable:
    table = FakeTable()
    table.seed(*_before_card_139())
    db_table.install(table)
    return table


def _key(challenge_id: str) -> tuple[str, str]:
    return ("PRACTICE", next(row["SK"] for row in _live() if row["challenge_id"] == challenge_id))


def _pointer_key(challenge_id: str) -> tuple[str, str]:
    return (practice_repo.CHALLENGE_POINTER_PK, f"CHALLENGE#{challenge_id}")


def test_report_only_writes_nothing(table: FakeTable, capsys: pytest.CaptureFixture[str]) -> None:
    before = {key: dict(row) for key, row in table.rows.items()}

    assert backfill.run(table, apply_writes=False) == 0

    assert table.rows == before
    out = capsys.readouterr().out
    assert "Exercises: to write 53 | already translated 0" in out
    assert "Pointers alone: to write 0 | in place 0" in out
    assert "Renamed rows: to write 2 | in place 0" in out
    assert "Live exercises without en/fr/it after this run: 0" in out
    assert "[REPORT ONLY]" in out


def test_apply_writes_what_the_seed_writes_and_a_second_run_finds_nothing(table: FakeTable) -> None:
    assert backfill.run(table, apply_writes=True) == 0

    wanted = {(row["PK"], row["SK"]): row for row in seed_practice.seed_rows()}
    for row in _live():
        stored = table.rows[(row["PK"], row["SK"])]
        for name in ("translations", "challenge_content_hash", "challenge_version", "prompt", "options"):
            assert backfill._same(stored.get(name), row.get(name)), (row["challenge_id"], name)
        found = practice_repo.get_challenge(row["challenge_id"])
        assert found is not None and found["challenge_version"] == row["challenge_version"]
        assert practice_projection_service.approved_directional_hint(found) is not None
    for key in (UNIT_KEY, TOPIC_KEY):
        for name in backfill.RENAMED[key[1]]:
            assert backfill._same(table.rows[key][name], wanted[key][name])

    again = backfill.read_plan(table)
    assert (again.challenges, again.pointers, again.renamed, again.refused) == ([], [], [], [])
    assert again.settled == {"challenge": 53, "pointer": 53, "renamed": 2}


def test_an_exercise_whose_text_is_not_the_seeds_is_left_alone(table: FakeTable) -> None:
    table.rows[_key("brueche-l3-c1")]["prompt"] = "Berechne: 1/5 + 2/5 = ?"

    planned = backfill.read_plan(table)

    assert any(
        reason.startswith("brueche-l3-c1: stored text is not the seed's (prompt)")
        for reason in planned.refused
    )
    assert "brueche-l3-c1" not in {row["challenge_id"] for row, _, _ in planned.challenges}
    assert planned.untranslated == {"brueche-brueche-kuerzen-addieren-und-subtrahieren": 1}


def test_an_exercise_taken_out_of_the_table_is_left_alone(table: FakeTable) -> None:
    table.rows[_key("brueche-l3-c1")]["rollout_state"] = "archived"

    planned = backfill.read_plan(table)

    assert "brueche-l3-c1: not live in the table (rollout_state=archived)" in planned.refused
    assert "brueche-l3-c1" not in {row["challenge_id"] for row, _, _ in planned.challenges}
    assert planned.untranslated == {}


def test_an_exercise_changed_meanwhile_is_skipped_with_its_pointer(table: FakeTable) -> None:
    planned = backfill.read_plan(table)
    stored, _target, _pointer = planned.challenges[0]
    table.rows[(stored["PK"], stored["SK"])]["challenge_content_hash"] = "0" * 64
    pointer_before = dict(table.rows[_pointer_key(stored["challenge_id"])])

    outcome = backfill.apply(table, planned)

    assert outcome["exercises changed meanwhile, skipped"] == 1
    assert outcome["exercises written with their pointer"] == 52
    assert "translations" not in table.rows[(stored["PK"], stored["SK"])]
    assert table.rows[_pointer_key(stored["challenge_id"])] == pointer_before


def test_an_exercise_archived_meanwhile_is_skipped(table: FakeTable) -> None:
    planned = backfill.read_plan(table)
    stored, _target, _pointer = planned.challenges[0]
    table.rows[(stored["PK"], stored["SK"])]["rollout_state"] = "archived"

    outcome = backfill.apply(table, planned)

    assert outcome["exercises changed meanwhile, skipped"] == 1
    assert "translations" not in table.rows[(stored["PK"], stored["SK"])]


def test_a_pointer_changed_meanwhile_keeps_its_exercise_unwritten(table: FakeTable) -> None:
    planned = backfill.read_plan(table)
    stored, _target, _pointer = planned.challenges[0]
    challenge_id = stored["challenge_id"]
    table.rows[_pointer_key(challenge_id)]["challenge_content_hash"] = "1" * 64
    exercise_before = dict(table.rows[(stored["PK"], stored["SK"])])

    outcome = backfill.apply(table, planned)

    assert outcome["exercises changed meanwhile, skipped"] == 1
    assert table.rows[(stored["PK"], stored["SK"])] == exercise_before
    assert table.rows[_pointer_key(challenge_id)]["challenge_content_hash"] == "1" * 64


@pytest.mark.parametrize("name", ["title", "titles", "description"])
def test_a_renamed_row_changed_meanwhile_is_skipped(table: FakeTable, name: str) -> None:
    planned = backfill.read_plan(table)
    changed = {"title": "X", "titles": {"de": "X"}, "description": "X"}[name]
    table.rows[UNIT_KEY][name] = changed

    outcome = backfill.apply(table, planned)

    assert outcome["renamed rows changed meanwhile, skipped"] == 1
    assert outcome["renamed rows written"] == 1
    unit = table.rows[UNIT_KEY]
    assert unit[name] == changed
    for other in ("title", "titles", "description"):
        if other != name:
            assert unit[other] == OLD_UNIT[other]


def test_a_skipped_write_makes_the_run_exit_1(
    table: FakeTable, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    read_plan = backfill.read_plan

    def stale(target: FakeTable) -> backfill.Plan:
        planned = read_plan(target)
        target.rows[UNIT_KEY]["title"] = "changed by someone else"
        return planned

    monkeypatch.setattr(backfill, "read_plan", stale)

    assert backfill.run(table, apply_writes=True) == 1
    assert "请重跑" in capsys.readouterr().out

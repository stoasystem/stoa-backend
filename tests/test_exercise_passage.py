"""A reading text several exercises ask about comes with each of them (#807)."""

from __future__ import annotations

import json
import re
from types import SimpleNamespace

import pytest

from stoa.db.repositories import practice_repo
from stoa.models.practice import ReviewCard
from stoa.routers.admin.curriculum import CurriculumExerciseDraftRequest
from stoa.services import (
    ask_answer,
    curriculum_ops_service,
    exercise_passage,
    practice_projection_service,
    review_service,
    student_evidence,
)
from stoa.services.curriculum_issues import Issue, IssueCode

PASSAGE = {"title": "Sieben Minuten", "text": "Die Uhr ging nach.\n\nImmer sieben Minuten."}
EXERCISE = {
    "exerciseId": "lesson-1-q1", "type": "text_input", "prompt": "Wie viele Minuten?",
    "answerKey": "7", "explanation": "x",
}
ROW = {
    "challenge_id": "c1", "lesson_id": "l1", "subject_id": "german", "topic_id": "t1",
    "type": "text_input", "prompt": "Wie viele Minuten?", "correct_answer": "7", "passage": PASSAGE,
    "translations": {"fr": {"prompt": "Combien de minutes ?", "correct_answer": "7"}},
}


def _stored(**extra: object) -> dict:
    return curriculum_ops_service._exercise_payloads("lesson-1", [{**EXERCISE, **extra}])[0]  # noqa: SLF001


def test_authoring_stores_the_passage_trimmed() -> None:
    stored = _stored(passage={"title": " Sieben Minuten ", "text": "Eins.\r\n\r\nZwei.\n"})
    assert stored["passage"] == {"title": "Sieben Minuten", "text": "Eins.\n\nZwei."}
    assert exercise_passage.issues(stored) == []


@pytest.mark.parametrize("nothing", [None, {}, ""])
def test_an_exercise_without_a_passage_stores_no_field(nothing: object) -> None:
    assert "passage" not in _stored(passage=nothing)
    assert "passage" not in _stored()


@pytest.mark.parametrize(
    ("passage", "issue"),
    [
        ({"title": "Nur ein Titel"}, Issue.of(IssueCode.PASSAGE_FIELD_MISSING, fields="text")),
        ("Nur ein Text", Issue.of(IssueCode.PASSAGE_FIELD_MISSING, fields="title, text")),
        (
            {"title": "T", "text": "x" * (exercise_passage.MAX_TEXT_LENGTH + 1)},
            Issue.of(IssueCode.PASSAGE_TOO_LONG, field="text", limit=exercise_passage.MAX_TEXT_LENGTH),
        ),
    ],
)
def test_a_bad_passage_is_a_validation_issue(passage: object, issue: Issue) -> None:
    stored = _stored(passage=passage)
    assert exercise_passage.issues(stored) == [issue]
    found = curriculum_ops_service._validation_issues({}, [stored], level="draft")  # noqa: SLF001
    assert [item for item in found if item["field"] == "exercises[0].passage"]


def test_the_console_accepts_a_passage() -> None:
    assert CurriculumExerciseDraftRequest.model_validate({**EXERCISE, "passage": PASSAGE}).passage


@pytest.mark.parametrize("locale", ["de", "fr"])
def test_every_reader_gets_the_passage_as_written(locale: str) -> None:
    challenge = practice_projection_service.build_challenge_preview(ROW, locale)
    exercise = practice_projection_service.build_exercise_preview(ROW, locale)
    assert challenge["passage"] == exercise["passage"] == PASSAGE
    assert challenge["prompt"] == ("Combien de minutes ?" if locale == "fr" else "Wie viele Minuten?")


def test_an_exercise_without_one_is_sent_without_the_field() -> None:
    row = {key: value for key, value in ROW.items() if key != "passage"}
    assert "passage" not in practice_projection_service.build_challenge_preview(row, "de")


def test_a_review_card_brings_the_passage(monkeypatch: pytest.MonkeyPatch) -> None:
    cards = [{"challenge_id": "c1", "due_at": "2026-12-01T00:00:00+00:00"}]
    monkeypatch.setattr(
        student_evidence, "for_student", lambda *_a, **_k: SimpleNamespace(due_cards_on_stars=cards)
    )
    monkeypatch.setattr(practice_repo, "get_challenges_by_id", lambda _ids: {"c1": ROW})
    [card] = review_service.due_review(student_id="s1", locale="fr")["items"]
    assert card["passage"] == PASSAGE and card["prompt"] == "Combien de minutes ?"
    assert ReviewCard.model_validate(card).passage


def _payload(block: str) -> dict:
    found = re.search(r"\{.*\}", block, re.DOTALL)
    assert found
    return json.loads(found.group(0))


def test_the_assistant_reads_the_whole_passage() -> None:
    text = "Ein Satz. " * 700 + "DER SCHLUSS"
    mistakes = [{"prompt": "p", "studentAnswer": "a"}]
    context = {
        "challengePrompt": "Wie endet es?", "recentMistakes": mistakes,
        "challengePassage": {"title": "T", "text": text},
    }
    payload = _payload(ask_answer.build_practice_context_block(context))
    assert payload["challengePassage"]["text"] == text
    assert payload["recentMistakes"] == mistakes

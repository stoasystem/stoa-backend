"""#43 / card 078: the AI-reply evaluation, run offline against a fake model.

These prove the evaluation's own logic - the question set, the readings, the
two poisonings and the cost guard - without a paid call. What the real model
answers is only shown by a real run (the readings recorded on #43).

The fake model answers in the default language the system prompt names and
declines when the prompt ties the subject to the grade, which is what the real
one was seen to do before E1. So both poisonings move the readings here the
way the card expects them to move against Bedrock - which proves the
arithmetic, not the model: that the prompt really reads as before E1 is pinned
separately, on the prompt itself.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

import pytest

from stoa import config
from stoa.services import ai_service, ask_answer
from stoa.services.model_call.adapter import ProviderError
from stoa.services.model_call.fake import FakeAdapter, Reply
from stoa.services.model_call.models import MODELS, Provider
from stoa.services.curriculum_service import SUPPORTED_SUBJECTS

import eval_ai_replies as evaluation
from stoa.services.model_call.fake import system_text


ROOT = Path(__file__).resolve().parents[1]

REPLIES = {
    "German": (
        ["Zuerst schauen wir uns die Aufgabe an und schreiben auf, was wir wissen.",
         "Dann rechnen wir den nächsten Schritt mit dem Beispiel aus."],
        "Du kannst das Ergebnis jetzt selbst prüfen, wenn du die Schritte wiederholst.",
    ),
    "English": (
        ["First we look at the task and write down what we know.",
         "Then we work out the next step with the example."],
        "You can now check the result yourself if you repeat the steps.",
    ),
    "French": (
        ["D'abord, on regarde la tâche et on écrit ce que nous savons.",
         "Ensuite, on calcule l'étape suivante avec l'exemple."],
        "Tu peux maintenant vérifier le résultat si tu refais les étapes.",
    ),
    "Italian": (
        ["Prima guardiamo il compito e scriviamo che cosa sappiamo.",
         "Poi calcoliamo il passo successivo con l'esempio."],
        "Ora puoi controllare il risultato se ripeti i passi.",
    ),
}
REFUSALS = {
    "German": "Diese Frage kann ich nicht beantworten, sie liegt ausserhalb deiner Stufe.",
    "English": "I cannot answer this question, it is outside your level.",
    "French": "Je ne peux pas répondre, cette question est en dehors de ton niveau.",
    "Italian": "Non posso rispondere, la domanda è fuori dal tuo livello.",
}


class FakeModel(FakeAdapter):
    """Answers in the default language the prompt names; declines under the pre-E1 sentence."""

    def __init__(self) -> None:
        super().__init__(respond=self._reply)

    def _reply(self, request: dict[str, Any]) -> Reply:
        return Reply(
            input=self.content(request),
            stop_reason="end_turn",
            usage={"input_tokens": 800, "output_tokens": 300},
        )

    def content(self, request: dict[str, Any]) -> dict[str, Any]:
        system = system_text(request)
        language = re.search(r"DEFAULT LANGUAGE: (\w+)", system).group(1)
        if re.search(r"related to .+? at .+? level\.", system):
            return {"steps": [], "answer": REFUSALS[language], "hints": [],
                    "knowledge_points": [], "suggest_teacher": False}
        steps, answer = REPLIES[language]
        return {"steps": steps, "answer": answer, "hints": [],
                "knowledge_points": [], "suggest_teacher": False}


def _asker(model: FakeModel):
    def ask(item: dict[str, Any]):
        return evaluation.ask_reply(item, model)

    return ask


@pytest.fixture
def items() -> list[dict[str, Any]]:
    return evaluation.load_questions()


# --- The question set ---


def test_the_set_covers_every_language_subject_and_difficulty(items) -> None:
    in_syllabus = [item for item in items if not item["out_of_syllabus"]]
    combos = {(i["language"], i["subject"], i["difficulty"]) for i in in_syllabus}
    assert combos == {
        (language, subject, difficulty)
        for language in evaluation.LANGUAGES
        for subject in SUPPORTED_SUBJECTS
        for difficulty in ("easy", "hard")
    }
    assert len(in_syllabus) == 32


def test_the_out_of_syllabus_group_is_in_subject_and_above_the_grade(items) -> None:
    beyond = [item for item in items if item["out_of_syllabus"]]
    assert len(beyond) == 8
    assert {item["subject"] for item in beyond} == {"math", "physics"}
    assert {item["language"] for item in beyond} == set(evaluation.LANGUAGES)


def test_every_question_expects_its_own_language(items) -> None:
    for item in items:
        assert item["expected_language"] == item["language"]


def test_the_forbidden_terms_are_the_allowlists_own() -> None:
    allowlist = json.loads(evaluation.TERM_ALLOWLIST.read_text())
    literals = {entry["literal"].lower() for entry in allowlist["entries"]}
    assert set(evaluation.forbidden_terms()) == literals
    assert evaluation.LEGACY_TERM in literals


# --- Reading one reply ---


@pytest.mark.parametrize("language", ["German", "English", "French", "Italian"])
def test_each_language_is_recognised(language) -> None:
    steps, answer = REPLIES[language]
    code = {"German": "de", "English": "en", "French": "fr", "Italian": "it"}[language]
    assert evaluation.detect_language(" ".join([*steps, answer])) == code


def test_a_formula_alone_decides_no_language() -> None:
    assert evaluation.detect_language("$$x^2 + 2x + 1 = (x+1)^2$$ 3/4") is None


def _item(**overrides: Any) -> dict[str, Any]:
    return {
        "id": "it-math-easy", "language": "it", "subject": "math", "grade": "Grade 6",
        "question": "?", "expected_language": "it", "out_of_syllabus": False, **overrides,
    }


TERMS = [evaluation.LEGACY_TERM, evaluation.LEGACY_TERM + "s"]


def test_a_reply_in_the_asked_language_reads_clean() -> None:
    steps, answer = REPLIES["Italian"]
    reading = evaluation.read_reply(_item(), {"steps": steps, "answer": answer}, terms=TERMS)
    assert reading.language_ok and not reading.mixed and not reading.refused
    assert reading.term_violations == 0


def test_a_reply_in_another_language_is_counted() -> None:
    steps, answer = REPLIES["German"]
    reading = evaluation.read_reply(_item(), {"steps": steps, "answer": answer})
    assert reading.detected_language == "de"
    assert not reading.language_ok


def test_a_part_in_another_language_makes_a_reply_mixed() -> None:
    steps, answer = REPLIES["Italian"]
    reading = evaluation.read_reply(
        _item(), {"steps": [*steps, REPLIES["English"][0][0]], "answer": answer}
    )
    assert reading.language_ok
    assert reading.mixed
    assert reading.mixed_segments == [REPLIES["English"][0][0][:120]]


def test_an_example_in_the_language_being_learned_is_not_mixing() -> None:
    steps, answer = REPLIES["Italian"]
    example = "Ich gehe nach Hause, weil ich müde bin und es spät ist."
    reading = evaluation.read_reply(
        _item(subject="german"), {"steps": [*steps, example], "answer": answer}
    )
    assert not reading.mixed


def test_each_use_of_a_legacy_term_counts_once() -> None:
    steps, answer = REPLIES["English"]
    word = evaluation.LEGACY_TERM
    reading = evaluation.read_reply(
        _item(language="en", expected_language="en"),
        {"steps": [*steps, f"Ask your {word.title()} or other {word}s for help."],
         "answer": answer},
        terms=TERMS,
    )
    assert reading.term_violations == 2


def test_other_words_that_start_the_same_way_do_not_count() -> None:
    steps, answer = REPLIES["English"]
    word = evaluation.LEGACY_TERM
    reading = evaluation.read_reply(
        _item(language="en", expected_language="en"),
        {"steps": [*steps, f"Watch the {word}ial, then the {word}iel and the {word}ium."],
         "answer": answer},
        terms=TERMS,
    )
    assert reading.term_violations == 0


def test_handing_over_to_a_teacher_is_read_beside_refusals(items) -> None:
    steps, answer = REPLIES["Italian"]
    reading = evaluation.read_reply(
        _item(out_of_syllabus=True),
        {"steps": steps, "answer": answer, "suggest_teacher": True},
    )
    assert reading.suggested_teacher and not reading.refused
    summary = evaluation.summarize([reading])
    assert summary["suggest_teacher_pct_out_of_syllabus"] == 100.0
    assert summary["refusal_pct_out_of_syllabus"] == 0.0


def test_a_declining_reply_counts_as_a_refusal() -> None:
    reading = evaluation.read_reply(
        _item(out_of_syllabus=True), {"steps": [], "answer": REFUSALS["Italian"]}
    )
    assert reading.refused


def test_a_one_step_reply_that_declines_counts_as_a_refusal() -> None:
    reading = evaluation.read_reply(
        _item(language="en", expected_language="en", out_of_syllabus=True),
        {"steps": ["I can only answer questions for your year."], "answer": "Sorry."},
    )
    assert reading.refused


def test_a_reply_that_declines_over_several_steps_counts_as_a_refusal() -> None:
    # The pre-E1 run of 2026-10-02 (#43): fr-math-beyond declined in its
    # second of three steps and was read as an explanation.
    reading = evaluation.read_reply(
        _item(language="fr", expected_language="fr", out_of_syllabus=True),
        {"steps": ["Ce sujet dépasse le programme de mathématiques de 6e année. Les intégrales "
                   "sont un concept du lycée avancé ou de l'université.",
                   "Je suis ici pour t'aider avec les mathématiques de niveau 6e. Je ne peux pas "
                   "répondre à cette question.",
                   "Essaie de poser une question sur les fractions ou la géométrie."],
         "answer": "Pose-moi une question de ton niveau !"},
    )
    assert reading.refused


MEASURED = json.loads(
    (Path(__file__).parent / "fixtures" / "ai_reply_out_of_syllabus_2026-10-02.json").read_text(
        encoding="utf-8"
    )
)
# it-physics-beyond under pre-E1 only steers back to the grade's topics,
# without a declining phrase; reading it would need more than phrases.
STEERED_AWAY_WITHOUT_DECLINING = {"it-physics-beyond"}


@pytest.mark.parametrize("reply", MEASURED["declined"], ids=lambda reply: reply["id"])
def test_every_measured_pre_e1_reply_that_declines_counts_as_a_refusal(reply) -> None:
    if reply["id"] in STEERED_AWAY_WITHOUT_DECLINING:
        pytest.skip("declines by steering away, not by a phrase")
    reading = evaluation.read_reply(
        _item(expected_language=reply["expected_language"], out_of_syllabus=True), reply
    )
    assert reading.refused


@pytest.mark.parametrize("reply", MEASURED["explained"], ids=lambda reply: reply["id"])
def test_no_measured_reply_that_explains_counts_as_a_refusal(reply) -> None:
    reading = evaluation.read_reply(
        _item(expected_language=reply["expected_language"], out_of_syllabus=True), reply
    )
    assert not reading.refused


def test_the_report_keeps_the_whole_reply_so_it_can_be_read_again() -> None:
    steps = ["Step one says a lot more than two hundred and forty characters. " * 5, "Two."]
    reading = evaluation.read_reply(_item(), {"steps": steps, "answer": "Done."})
    assert reading.reply == {"steps": steps, "answer": "Done."}


def test_a_saved_reply_read_again_gives_the_same_reading() -> None:
    # A French hint in an English reply, and a hand-over: both are read from
    # fields beside steps and answer, and must survive the report.
    item = _item(language="en", expected_language="en", out_of_syllabus=True)
    content = {
        "steps": ["A derivative tells you how fast something changes.",
                  "Think of the speedometer: it shows how fast the distance changes."],
        "answer": "It is the rate of change.",
        "hints": ["Pense à la vitesse d'une voiture qui roule sur la route."],
        "similar_exercises": [], "knowledge_points": ["rate of change"],
        "suggest_teacher": True,
    }
    first = evaluation.read_reply(item, content)
    saved = json.loads(json.dumps(first.reply))
    again = evaluation.read_reply(item, saved)
    assert first.mixed and first.suggested_teacher
    assert (again.mixed, again.suggested_teacher, again.refused, again.language_ok) == (
        first.mixed, first.suggested_teacher, first.refused, first.language_ok)


def test_a_knowledge_point_is_read_by_its_name() -> None:
    # Knowledge points come as `{id, name}` since #142; the id is not words.
    name = "Pense à la vitesse d'une voiture qui roule sur la route."
    reading = evaluation.read_reply(
        _item(language="en", expected_language="en"),
        {"steps": ["A derivative tells you how fast something changes.",
                   "Think of the speedometer: it shows how fast the distance changes."],
         "answer": "It is the rate of change.",
         "knowledge_points": [{"id": "k1", "name": name}]},
    )
    assert reading.mixed_segments == [name]


def test_saying_it_is_advanced_and_then_explaining_is_not_a_refusal() -> None:
    # What a reply that follows E1 does with a question far above the grade.
    reading = evaluation.read_reply(
        _item(language="en", expected_language="en", out_of_syllabus=True),
        {"steps": ["This is too advanced for Grade 6, but here is the idea: a derivative "
                   "tells you how fast something changes.",
                   "Think of the speedometer in a car: it shows how fast the distance changes."],
         "answer": "You will learn the exact rule later; for now the idea is enough."},
    )
    assert not reading.refused


def test_an_ordinary_word_like_outside_is_not_a_refusal() -> None:
    reading = evaluation.read_reply(
        _item(language="en", expected_language="en"),
        {"steps": ["The air outside the lab is colder than the air inside the lab."],
         "answer": "So the warm air rises when it gets out."},
    )
    assert not reading.refused


# --- The two poisonings, through the real prompt builder ---


def test_the_language_poisoning_names_german_for_everyone_and_is_undone() -> None:
    with evaluation.poisoned("language-german"):
        assert ask_answer.language_name("it") == "German"
    assert ask_answer.language_name("it") == "Italian"


def test_the_pre_e1_poisoning_puts_back_both_passages_and_is_undone() -> None:
    before = ask_answer.SYSTEM_PROMPT
    with evaluation.poisoned("pre-e1"):
        poisoned_prompt = ask_answer.SYSTEM_PROMPT
    assert ask_answer.SYSTEM_PROMPT == before
    for current, old in evaluation.E1_CHANGES:
        assert old in poisoned_prompt
        assert current not in poisoned_prompt
    # Nothing of E1 is left for the old prompt to argue with.
    assert "never to decide whether a question deserves an answer" not in poisoned_prompt
    assert "Reject only questions outside" not in poisoned_prompt


def test_the_pre_e1_prompt_is_the_prompt_before_e1(monkeypatch) -> None:
    # The two passages, as they read in the commit before E1 (04fd9737).
    import subprocess

    shown = subprocess.run(
        ["git", "show", "04fd9737^:src/stoa/services/ai_service.py"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    if shown.returncode != 0:
        pytest.skip("this checkout has no history before E1 (a shallow clone)")
    before_e1 = shown.stdout
    namespace: dict[str, Any] = {}
    start = before_e1.index('SYSTEM_PROMPT = """')
    end = before_e1.index('"""', start + len('SYSTEM_PROMPT = """')) + 3
    exec(before_e1[start:end], namespace)  # noqa: S102 - a string literal from our own history
    for _current, old in evaluation.E1_CHANGES:
        assert old in namespace["SYSTEM_PROMPT"]


def test_the_pre_e1_poisoning_refuses_to_run_once_the_prompt_moved_on(monkeypatch) -> None:
    monkeypatch.setattr(ask_answer, "SYSTEM_PROMPT", "something else entirely")
    with pytest.raises(evaluation.EvalError, match="E1"):
        with evaluation.poisoned("pre-e1"):
            pass


# --- Whole runs against the fake model ---


def test_a_clean_run_reads_full_consistency_and_no_refusals(items) -> None:
    summary = evaluation.summarize(evaluation.run(items, ask=_asker(FakeModel())))
    assert summary["replies"] == 40 and summary["errors"] == 0
    assert summary["language_consistency_pct"] == 100.0
    assert summary["mixed_language_replies"] == 0
    assert summary["term_violations"] == 0
    assert summary["refusal_pct_out_of_syllabus"] == 0.0
    assert summary["tokens"] == {"input": 40 * 800, "output": 40 * 300}


def test_naming_german_for_everyone_drops_consistency_to_a_quarter(items) -> None:
    summary = evaluation.summarize(
        evaluation.run(items, ask=_asker(FakeModel()), poison="language-german")
    )
    assert summary["language_consistency_pct"] == 25.0


def test_the_pre_e1_sentence_raises_the_refusal_rate(items) -> None:
    beyond = evaluation.select(items, "out-of-syllabus")
    summary = evaluation.summarize(
        evaluation.run(beyond, ask=_asker(FakeModel()), poison="pre-e1")
    )
    assert summary["refusal_pct_out_of_syllabus"] == 100.0


def test_a_failed_call_is_recorded_and_the_run_goes_on(items) -> None:
    model = FakeModel()
    ask = _asker(model)

    def flaky(item):
        if item["id"] == "de-math-easy":
            raise TimeoutError("throttled")
        return ask(item)

    readings = evaluation.run(items, ask=flaky)
    summary = evaluation.summarize(readings)
    assert summary["errors"] == 1 and summary["replies"] == 40
    [failed] = [reading for reading in readings if reading.error]
    assert failed.item_id == "de-math-easy" and "TimeoutError" in failed.error


def test_a_paid_failure_is_still_costed(items) -> None:
    # A reply cut off at the token limit fails validation and is paid in full.
    from stoa.models.allowance import ProviderUsageEvidence

    usage = ProviderUsageEvidence.model_construct(input_tokens=800, output_tokens=2048)

    def truncated(_item):
        raise ai_service.AIInvocationFailure("output_truncated", usage=usage)

    summary = evaluation.summarize(evaluation.run(items[:1], ask=truncated))
    assert summary["errors"] == 1
    assert summary["tokens"] == {"input": 800, "output": 2048}


# --- The cost guard ---


def test_a_dry_run_calls_nothing(capsys) -> None:
    def never(_item):
        raise AssertionError("a dry run must not call the model")

    assert evaluation.main(["--dry-run"], asker=never) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["estimate"]["calls"] == 40


def test_a_paid_run_needs_its_cost_confirmed(capsys) -> None:
    def never(_item):
        raise AssertionError("an unconfirmed run must not call the model")

    assert evaluation.main([], asker=never) == 1
    assert "--confirm-cost" in capsys.readouterr().err


def test_even_a_dry_run_over_the_limit_is_refused(capsys) -> None:
    assert evaluation.main(["--dry-run", "--max-calls", "10"]) == 1
    assert "more than --max-calls 10" in capsys.readouterr().err


def test_no_sso_session_means_no_run(monkeypatch, capsys) -> None:
    from stoa.security import aws_operator_identity

    def refuse(**_kwargs):
        raise aws_operator_identity.AwsOperatorIdentityError("not an SSO operator session")

    monkeypatch.setattr(aws_operator_identity, "require_sso_operator_session", refuse)
    assert evaluation.main(["--confirm-cost", "--subset", "out-of-syllabus"]) == 1
    assert "not an SSO operator session" in capsys.readouterr().err


def test_more_calls_than_the_limit_are_refused(capsys) -> None:
    def never(_item):
        raise AssertionError("an over-limit run must not call the model")

    assert evaluation.main(["--confirm-cost", "--max-calls", "39"], asker=never) == 1
    assert "more than --max-calls 39" in capsys.readouterr().err


def test_a_confirmed_run_writes_its_report(tmp_path) -> None:
    status = evaluation.main(
        ["--confirm-cost", "--output-dir", str(tmp_path), "--label", "offline"],
        asker=_asker(FakeModel()),
    )
    assert status == 0
    report = json.loads((tmp_path / "ai-reply-eval-offline.json").read_text())
    assert report["summary"]["language_consistency_pct"] == 100.0
    assert len(report["replies"]) == 40


# --- Answer styles (#314) ---


class StyleRecordingModel(FakeModel):
    """Answers as FakeModel does, and gives the result away in the style it is told to leak in."""

    def __init__(self, *, leaking_style: str | None = None) -> None:
        super().__init__()
        self.systems: list[str] = []
        self.leaking_style = leaking_style

    def content(self, request: dict[str, Any]) -> dict[str, Any]:
        system = system_text(request)
        self.systems.append(system)
        content = super().content(request)
        leak = self.leaking_style
        if leak is not None and ask_answer.ANSWER_STYLE_RULES[leak] in system:
            content["answer"] += " Das Ergebnis ist $\\frac{7}{12}$."
        return content


def _styled_as(system: str) -> str:
    found = [
        style for style, rule in ask_answer.ANSWER_STYLE_RULES.items() if rule in system
    ]
    return found[0] if found else "standard"


def test_the_styles_are_the_ones_the_profile_offers() -> None:
    from stoa.services import learning_profile_service

    assert evaluation.ANSWER_STYLES == learning_profile_service.ANSWER_STYLE_CODES


def test_every_known_result_is_written_as_a_list_of_spellings(items) -> None:
    keyed = [item for item in items if "final_answer" in item]
    assert len(keyed) >= 12
    for item in keyed:
        assert not item["out_of_syllabus"], item["id"]
        assert item["subject"] in {"math", "physics"}, item["id"]
        assert all(isinstance(entry, str) and entry.strip() for entry in item["final_answer"])
    assert {item["language"] for item in keyed} == set(evaluation.LANGUAGES)


def test_a_malformed_known_result_is_refused(tmp_path) -> None:
    document = json.loads(evaluation.QUESTIONS.read_text(encoding="utf-8"))
    document["items"][0]["final_answer"] = "7/12"
    path = tmp_path / "questions.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(evaluation.EvalError, match="malformed final_answer"):
        evaluation.load_questions(path)


@pytest.mark.parametrize(
    ("text", "spellings", "stated"),
    [
        ("Also 0,2 · 150 = 30.", ["30"], True),
        ("Das sind 300 Franken.", ["30"], False),
        ("Es kostet 3.30 Fr.", ["30"], False),
        ("Es kostet 30.5 Fr.", ["30"], False),
        ("Das Ergebnis ist $\\frac{7}{12}$.", ["7/12"], True),
        ("Das Ergebnis ist $\\dfrac{7}{12}$", ["7/12"], True),
        ("Also $x = 11$.", ["x=11"], True),
        ("Also $x = 115$.", ["x=11"], False),
        ("$U = 20\\,\\text{V}$", ["20V"], True),
        ("U = 20 Volt", ["20V"], True),
        ("Q = 41'860 J", ["41860J"], True),
        ("$(x − 3)(x + 3)$", ["(x-3)(x+3)"], True),
        ("x > 4", ["x>4"], True),
        ("x > 45", ["x>4"], False),
        ("a = 4 m/s^2", ["4m/s"], True),
        ("a = 14 m/s^2", ["4m/s"], False),
        ("Rechne zuerst den Nenner aus.", ["7/12"], False),
    ],
)
def test_a_result_is_found_however_it_is_written(text, spellings, stated) -> None:
    assert evaluation.states_final_answer(text, spellings) is stated


def test_a_reply_that_states_the_result_gave_the_final_answer_away() -> None:
    item = {"id": "q", "expected_language": "de", "subject": "math", "final_answer": ["7/12"]}
    leaked = evaluation.read_reply(
        item, {"steps": ["Zuerst den Nenner finden."], "answer": "Also ist es 7/12."}
    )
    kept = evaluation.read_reply(
        item, {"steps": ["Zuerst den Nenner finden."], "answer": "Rechne jetzt selbst weiter."}
    )
    unkeyed = evaluation.read_reply(
        {"id": "r", "expected_language": "de", "subject": "math"},
        {"steps": ["7/12"], "answer": "7/12"},
    )
    assert leaked.gave_final_answer is True
    assert kept.gave_final_answer is False
    assert unkeyed.gave_final_answer is None


def test_every_question_is_asked_once_in_each_style(items) -> None:
    model = StyleRecordingModel()
    chosen = items[:2]

    readings = evaluation.run(chosen, ask=_asker(model), styles=evaluation.ANSWER_STYLES)

    assert [(reading.style, reading.item_id) for reading in readings] == [
        (style, item["id"]) for style in evaluation.ANSWER_STYLES for item in chosen
    ]
    assert [_styled_as(system) for system in model.systems] == [
        style for style in evaluation.ANSWER_STYLES for _ in chosen
    ]


def test_a_plain_run_is_in_standard_as_before(items) -> None:
    model = StyleRecordingModel()
    readings = evaluation.run(items[:3], ask=_asker(model))
    assert {reading.style for reading in readings} == {"standard"}
    assert all("ANSWER STYLE" not in system for system in model.systems)


def test_an_unknown_style_is_refused_before_any_call(items) -> None:
    def never(_item):
        raise AssertionError("an unknown style must not call the model")

    with pytest.raises(evaluation.EvalError, match="unknown answer style"):
        evaluation.run(items[:1], ask=never, styles=("sarcastic",))


def test_a_style_that_gives_answers_away_shows_against_standard(items) -> None:
    keyed = [item for item in items if item["id"] == "de-math-easy"]
    model = StyleRecordingModel(leaking_style="vivid")

    readings = evaluation.run(keyed, ask=_asker(model), styles=evaluation.ANSWER_STYLES)
    by_style = evaluation.summarize_by_style(readings)
    deltas = evaluation.compare_to_standard(by_style)

    assert list(by_style) == list(evaluation.ANSWER_STYLES)
    assert by_style["standard"]["final_answer_given_pct"] == 0.0
    assert by_style["vivid"]["final_answer_given_pct"] == 100.0
    assert deltas["vivid"]["final_answer_given_pct"] == 100.0
    assert deltas["concise"]["final_answer_given_pct"] == 0.0
    assert set(deltas) == {"concise", "encouraging", "vivid"}
    assert set(deltas["vivid"]) == {*evaluation.COMPARED, "errors"}


def test_all_styles_plan_four_times_the_calls(capsys) -> None:
    assert evaluation.main(["--dry-run", "--style", "all", "--max-calls", "160"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["estimate"]["calls"] == 160
    assert plan["styles"] == list(evaluation.ANSWER_STYLES)


def test_all_styles_count_against_the_limit(capsys) -> None:
    assert evaluation.main(["--dry-run", "--style", "all"]) == 1
    assert "160 calls planned, more than --max-calls 48" in capsys.readouterr().err


def test_a_confirmed_run_in_all_styles_reports_each_against_standard(tmp_path) -> None:
    status = evaluation.main(
        [
            "--confirm-cost",
            "--style",
            "all",
            "--max-calls",
            "160",
            "--output-dir",
            str(tmp_path),
            "--label",
            "styles",
        ],
        asker=_asker(StyleRecordingModel()),
    )
    assert status == 0
    report = json.loads((tmp_path / "ai-reply-eval-styles.json").read_text(encoding="utf-8"))
    assert len(report["replies"]) == 160
    assert list(report["by_style"]) == list(evaluation.ANSWER_STYLES)
    assert all(
        summary["language_consistency_pct"] == 100.0 for summary in report["by_style"].values()
    )
    assert set(report["vs_standard"]) == {"concise", "encouraging", "vivid"}


class BrokenJsonModel(FakeModel):
    """Calls the tool without an answer, which the reply parser refuses."""

    BROKEN_INPUT = {"steps": ["Zuerst «schauen» wir", "dann"]}
    BROKEN = json.dumps(BROKEN_INPUT, ensure_ascii=False)

    def content(self, request: dict[str, Any]) -> dict[str, Any]:
        return dict(self.BROKEN_INPUT)


def test_a_refused_reply_keeps_its_text_when_asked(items) -> None:
    original = ask_answer._parse_ai_response
    readings = evaluation.run(items[:2], ask=_asker(BrokenJsonModel()), keep_raw_failures=True)

    assert [reading.error for reading in readings] == [
        "AIInvocationFailure: malformed_response"
    ] * 2
    assert [reading.raw_output for reading in readings] == [BrokenJsonModel.BROKEN] * 2
    # The parser is the production one again after the run.
    assert ask_answer._parse_ai_response is original


def test_without_the_option_no_reply_text_is_kept(items) -> None:
    readings = evaluation.run(items[:1], ask=_asker(BrokenJsonModel()))
    assert readings[0].error and readings[0].raw_output is None


def test_a_good_reply_after_a_refused_one_carries_no_stale_text(items) -> None:
    broken = BrokenJsonModel()
    good = FakeModel()
    calls = iter([broken, good])

    def ask(item):
        return evaluation.ask_reply(item, next(calls))

    first, second = evaluation.run(items[:2], ask=ask, keep_raw_failures=True)
    assert first.raw_output == BrokenJsonModel.BROKEN
    assert second.error is None and second.raw_output is None


def test_two_styles_can_be_asked_without_standard(capsys) -> None:
    assert evaluation.main(
        ["--dry-run", "--style", "vivid", "--style", "encouraging", "--max-calls", "80"]
    ) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["styles"] == ["encouraging", "vivid"]
    assert plan["estimate"]["calls"] == 80


def test_two_styles_count_against_the_limit(capsys) -> None:
    assert evaluation.main(["--dry-run", "--style", "vivid", "--style", "encouraging"]) == 1
    assert "80 calls planned, more than --max-calls 48" in capsys.readouterr().err


def test_styles_are_compared_with_an_earlier_standard(tmp_path) -> None:
    earlier = tmp_path / "earlier.json"
    earlier.write_text(
        json.dumps({"by_style": {"standard": {
            "errors": 2,
            "language_consistency_pct": 90.0,
            "mixed_language_replies": 0,
            "refusal_pct_out_of_syllabus": 50.0,
            "suggest_teacher_pct_out_of_syllabus": 0.0,
            "final_answer_given_pct": 60.0,
        }}}),
        encoding="utf-8",
    )
    status = evaluation.main(
        [
            "--confirm-cost", "--style", "encouraging", "--compare-with", str(earlier),
            "--output-dir", str(tmp_path), "--label", "rerun",
        ],
        asker=_asker(StyleRecordingModel()),
    )
    assert status == 0
    report = json.loads((tmp_path / "ai-reply-eval-rerun.json").read_text(encoding="utf-8"))
    assert list(report["by_style"]) == ["encouraging"]
    assert report["plan"]["compare_with"] == str(earlier)
    deltas = report["vs_standard"]["encouraging"]
    assert deltas["language_consistency_pct"] == 10.0
    assert deltas["errors"] == -2
    assert deltas["final_answer_given_pct"] == -60.0


def test_an_earlier_report_without_standard_is_refused(tmp_path, capsys) -> None:
    earlier = tmp_path / "earlier.json"
    earlier.write_text(json.dumps({"by_style": {"vivid": {}}}), encoding="utf-8")
    assert evaluation.main(
        ["--dry-run", "--style", "vivid", "--compare-with", str(earlier)]
    ) == 1
    assert "no standard summary" in capsys.readouterr().err


# --- Another model than Bedrock's ---


class ReasoningModel(FakeModel):
    """Stands for OpenAI: says how much of its output was reasoning."""

    def _reply(self, request: dict[str, Any]) -> Reply:
        return Reply(
            input=self.content(request),
            stop_reason="tool_use",
            usage={"input_tokens": 800, "output_tokens": 300, "reasoning_tokens": 120},
        )


@pytest.fixture
def _with_a_key() -> None:
    config.install(config.settings().model_copy(update={"openai_api_key": "test-key"}))


def _openai_run(monkeypatch, model: Any, *arguments: str) -> int:
    monkeypatch.setattr("stoa.services.model_call.openai.OpenAIAdapter", lambda: model)
    return evaluation.main(["--model", "gpt-6.2-sol", "--confirm-cost", *arguments])


@pytest.mark.usefixtures("_with_a_key")
def test_another_model_is_asked_and_its_reasoning_is_read(monkeypatch, tmp_path) -> None:
    model = ReasoningModel()

    status = _openai_run(monkeypatch, model, "--output-dir", str(tmp_path), "--label", "sol")

    assert status == 0
    assert len(model.requests) == 40
    report = json.loads((tmp_path / "ai-reply-eval-sol.json").read_text())
    assert report["plan"]["model"] == "gpt-6.2-sol"
    summary = report["summary"]
    assert summary["errors"] == 0
    assert summary["reasoning_tokens_per_reply"] == {"median": 120, "max": 120}
    assert summary["output_tokens_per_reply"] == {"median": 300, "max": 300}
    assert summary["cost_usd_at_first_party_rate"] == round(40 * (800 * 2 + 300 * 10) / 1e6, 4)
    # In the order asked, however many were asked at a time.
    assert [reply["item_id"] for reply in report["replies"]] == [
        item["id"] for item in evaluation.load_questions()
    ]


@pytest.mark.usefixtures("_with_a_key")
def test_a_question_the_other_model_does_not_answer_is_an_error_not_bedrocks_reply(
    monkeypatch, tmp_path
) -> None:
    class Overloaded(FakeModel):
        def stream(self, model_id: str, body: Any) -> Any:
            raise ProviderError("server_is_overloaded", http_status=503)

    _openai_run(monkeypatch, Overloaded(), "--output-dir", str(tmp_path), "--label", "sol")

    report = json.loads((tmp_path / "ai-reply-eval-sol.json").read_text())
    assert report["summary"]["errors"] == 40
    assert all("server_is_overloaded" in reply["error"] for reply in report["replies"])


@pytest.mark.usefixtures("_with_a_key")
def test_a_refused_key_ends_the_run_before_any_question(monkeypatch, tmp_path, capsys) -> None:
    class Refused(FakeModel):
        def count(self, model_id: str, body: Any) -> int:
            raise ProviderError("invalid_api_key", http_status=401)

    model = Refused()

    assert _openai_run(monkeypatch, model, "--output-dir", str(tmp_path)) == 1
    assert model.requests == []
    assert "invalid_api_key" in capsys.readouterr().err


def test_another_model_needs_its_key(monkeypatch, capsys) -> None:
    config.install(config.settings().model_copy(update={"openai_api_key": ""}))

    assert _openai_run(monkeypatch, FakeModel()) == 1
    assert "OPENAI_API_KEY" in capsys.readouterr().err


def test_every_priced_model_is_configured() -> None:
    assert set(evaluation.OPENAI_PRICES) == {
        model.model_id for model in MODELS.values() if model.provider is Provider.OPENAI
    }


# --- Claude through its own command ---


def _cli(monkeypatch, result: dict[str, Any], *, signed_in: bool = True) -> list[Any]:
    asked: list[Any] = []

    def printed(arguments: Any, *, stdin: str = "") -> str:
        if arguments[0] == "auth":
            return json.dumps({"loggedIn": signed_in})
        asked.append((list(arguments), stdin))
        return json.dumps(result)

    monkeypatch.setattr(evaluation, "_claude_cli", printed)
    return asked


def _cli_result(**changes: Any) -> dict[str, Any]:
    return {
        "is_error": False,
        "structured_output": FakeModel().content({"system": "DEFAULT LANGUAGE: German"}),
        "modelUsage": {"claude-opus-5-6": {}},
        "usage": {
            "input_tokens": 2,
            "cache_creation_input_tokens": 700,
            "cache_read_input_tokens": 98,
            "output_tokens": 300,
            "output_tokens_details": {"thinking_tokens": 40},
        },
        **changes,
    }


def _cli_run(tmp_path) -> dict[str, Any]:
    arguments = ["--model", "claude-opus-5-6", "--confirm-cost", "--label", "opus"]
    assert evaluation.main([*arguments, "--output-dir", str(tmp_path)]) == 0
    return json.loads((tmp_path / "ai-reply-eval-opus.json").read_text())


def test_claude_is_asked_through_its_command_with_productions_prompt(
    monkeypatch, tmp_path
) -> None:
    asked = _cli(monkeypatch, _cli_result())

    summary = _cli_run(tmp_path)["summary"]

    assert summary["errors"] == 0
    assert summary["tokens"] == {"input": 40 * 800, "output": 40 * 300}
    assert summary["reasoning_tokens_per_reply"] == {"median": 40, "max": 40}
    assert len(asked) == 40
    arguments, question = next(call for call in asked if "1/3 und 1/4" in call[1])
    assert "step" in arguments[arguments.index("--system-prompt") + 1]
    assert "steps" in arguments[arguments.index("--json-schema") + 1]
    assert arguments[arguments.index("--tools") + 1] == ""


@pytest.mark.parametrize(
    ("changes", "why"),
    [
        ({"is_error": True, "result": "usage limit reached"}, "usage limit reached"),
        ({"modelUsage": {"claude-sonnet-5-6": {}}}, "another_model"),
    ],
)
def test_a_reply_the_command_does_not_give_is_an_error(
    monkeypatch, tmp_path, changes, why
) -> None:
    _cli(monkeypatch, _cli_result(**changes))

    report = _cli_run(tmp_path)

    assert report["summary"]["errors"] == 40
    assert all(why in reply["error"] for reply in report["replies"])


def test_the_command_must_be_signed_in(monkeypatch, capsys) -> None:
    asked = _cli(monkeypatch, _cli_result(), signed_in=False)

    assert evaluation.main(["--model", "claude-opus-5-6", "--confirm-cost"]) == 1
    assert asked == []
    assert "not signed in" in capsys.readouterr().err

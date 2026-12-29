"""The Ask answer comes back as one forced tool call, not as hand-written JSON (#412).

Asked to write its answer as a JSON string, the model now and then left a `"`
unescaped inside a step - German quotes a word that way - and the whole reply
failed to parse (#389, about one German answer in ten). The answer is now
handed over as the input of one tool the request forces, so the JSON is the
API's to write, and the steps are read from that input as it streams.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any

import pytest

from fakes.ask_question import _client, _generation, _send
from fakes.ask_question import _no_memory_personalisation  # noqa: F401 - the fixture
from fakes.ask_question import model as model  # noqa: F401 - the fixture
from fakes.ask_question import table as table  # noqa: F401 - the fixture
from fakes.model import FakeModel, Prose, install
from stoa.services import ai_service, ask_answer, model_call
from stoa.services.model_call.adapter import Stream

# Straight, German and French quotation marks, all inside step strings.
QUOTED_STEPS = [
    'Das Wort "von" bedeutet hier eine Multiplikation.',
    "Im Satz „Wer entscheidet?“ steht das Verb am Ende.",
    "Auf Französisch heisst «diviser» teilen.",
]
QUOTED_REPLY: dict[str, Any] = {
    "language": "de",
    "steps": QUOTED_STEPS,
    "answer": 'Also ist "3/5 von 20" gleich 12, und „von“ heisst «mal».',
    "hints": ['Was heisst "von" hier?'],
    "similar_exercises": ["Berechne 2/3 von 9."],
    "knowledge_points": ["Brüche"],
    "suggest_teacher": False,
}


def _invoke(model: FakeModel, *, reported: list[tuple[int, str]] | None = None):
    """Ask `model` for the answer tool's input as `ask_answer` does, and read it as an answer."""
    install(model)
    steps = reported if reported is not None else []
    result = model_call.call(
        system="system",
        messages=[{"role": "user", "content": "Frage"}],
        tool=ask_answer.answer_tool(star_map=False),
        max_tokens=1024,
        temperature=ask_answer.ANSWER_TEMPERATURE,
        deadline=time.monotonic() + 90,
        on_partial=ask_answer._step_reporter(lambda index, step: steps.append((index, step))),
    )
    return ask_answer.provider_result(result, effect_id="effect-412")


# ── The request ──────────────────────────────────────────────────────────────


def test_the_answer_is_asked_for_as_one_forced_tool_call() -> None:
    model = FakeModel(QUOTED_REPLY)

    _invoke(model)

    request = model.requests[-1]
    tool = ask_answer.answer_tool(star_map=False)
    [sent] = request["tools"]
    assert sent["name"] == tool.name
    assert sent["input_schema"] == tool.input_schema
    assert request["tool_choice"] == {"type": "tool", "name": tool.name}
    # Constrained to the schema, and streamed as the model writes it, so a
    # step can be shown the moment it closes.
    assert sent["strict"] is True
    assert sent["eager_input_streaming"] is True


def test_the_tool_asks_for_every_section_of_an_answer() -> None:
    schema = ask_answer.answer_tool(star_map=False).input_schema

    assert set(schema["required"]) == {
        "language", "steps", "answer", "hints", "similar_exercises",
        "knowledge_points", "suggest_teacher", "quick_replies", "common_mistakes",
    }
    assert schema["additionalProperties"] is False
    assert "target_unit_id" not in schema["properties"]


def test_the_quick_replies_are_texts_with_no_constraint_beyond_those_already_used() -> None:
    # #430: the schema only uses what the rest of it already does; how many
    # there may be and how long each is are the checks' to decide.
    schema = ask_answer.answer_tool(star_map=False).input_schema
    quick = schema["properties"]["quick_replies"]

    assert {key: value for key, value in quick.items() if key != "description"} == {
        "type": "array", "items": {"type": "string"},
    }
    assert quick == {**schema["properties"]["steps"], "description": quick["description"]}


def _keywords(node: object) -> set[str]:
    """Every JSON Schema keyword a schema uses, at any depth (property names aside)."""
    if isinstance(node, list):
        return set().union(*(_keywords(item) for item in node)) if node else set()
    if not isinstance(node, dict):
        return set()
    found = set(node)
    for key, value in node.items():
        if key == "properties":
            found |= set().union(*(_keywords(item) for item in value.values()))
        elif key in {"items", "anyOf"}:
            found |= _keywords(value)
    return found


def test_the_common_mistakes_use_no_keyword_the_schema_did_not_already_use() -> None:
    # #430: each entry is an object written the way a knowledge point is, and
    # its category a nullable string like a knowledge point's id; how many
    # there may be, how long each is and which categories exist are the
    # checks' to decide, not an `enum` or a length here.
    schema = ask_answer.answer_tool(star_map=True).input_schema
    mistakes = schema["properties"]["common_mistakes"]
    rest = {
        **schema,
        "properties": {
            name: value for name, value in schema["properties"].items() if name != "common_mistakes"
        },
    }

    assert {key: value for key, value in mistakes.items() if key != "description"} == {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "error_cause": {"type": ["string", "null"]},
            },
            "required": ["text", "error_cause"],
            "additionalProperties": False,
        },
    }
    assert _keywords(mistakes) <= _keywords(rest)
    point = schema["properties"]["knowledge_points"]["items"]["anyOf"][1]
    assert mistakes["items"]["properties"]["error_cause"] == point["properties"]["id"]
    assert set(mistakes["items"]) == set(point)


def test_with_a_star_map_the_tool_also_takes_the_star_to_go_to() -> None:
    schema = ask_answer.answer_tool(star_map=True).input_schema

    assert "target_unit_id" in schema["properties"]
    assert "target_unit_id" not in schema["required"]


def test_the_prompt_no_longer_asks_for_hand_written_json() -> None:
    assert "Respond ONLY with valid JSON" not in ask_answer.SYSTEM_PROMPT
    assert ask_answer.ANSWER_TOOL_NAME in ask_answer.SYSTEM_PROMPT
    for style in ("concise", "encouraging", "vivid"):
        rule = ask_answer.answer_style_rule(style)
        assert "two backslashes" not in rule
        assert "straight double quote" not in rule


# ── Quotes inside the steps ──────────────────────────────────────────────────


def test_steps_with_quotation_marks_come_back_whole() -> None:
    result = _invoke(FakeModel(QUOTED_REPLY))

    assert result.content["steps"] == QUOTED_STEPS
    assert result.content["answer"] == QUOTED_REPLY["answer"]
    assert result.content["hints"] == QUOTED_REPLY["hints"]


@pytest.mark.parametrize("pieces", [1, 2, 7, 40, 400])
def test_each_quoted_step_is_reported_once_and_whole(pieces: int) -> None:
    model = FakeModel(QUOTED_REPLY)
    model.pieces = pieces
    reported: list[tuple[int, str]] = []

    _invoke(model, reported=reported)

    assert reported == list(enumerate(QUOTED_STEPS))


def test_text_outside_the_tool_call_is_not_read_as_the_answer() -> None:
    class WithPreamble(FakeModel):
        def stream(self, model_id: str, body: Any) -> Stream:
            sent = super().stream(model_id, body)
            events = list(sent.events)
            preamble = {"type": "content_block_delta", "index": 1,
                        "delta": {"type": "text_delta", "text": '{"steps": ["falsch"]}'}}
            events.insert(1, preamble)
            return Stream(request_id=sent.request_id, events=events)

    model = WithPreamble(QUOTED_REPLY)
    reported: list[tuple[int, str]] = []

    result = _invoke(model, reported=reported)

    assert result.content["steps"] == QUOTED_STEPS
    assert reported == list(enumerate(QUOTED_STEPS))


# ── A tool input that cannot be used ─────────────────────────────────────────


def _cut_after_two_steps() -> str:
    text = json.dumps(QUOTED_REPLY, ensure_ascii=False)
    return text[: text.index(QUOTED_STEPS[2]) - 1]


def test_tool_input_that_never_closes_is_malformed() -> None:
    with pytest.raises(ai_service.AIInvocationFailure) as failure:
        _invoke(FakeModel(_cut_after_two_steps()))

    assert failure.value.category == "malformed_response"
    # It was paid for: the usage rides on the failure.
    assert failure.value.usage is not None


@pytest.mark.parametrize("missing", ["steps", "answer"])
def test_tool_input_without_a_section_is_malformed(missing: str) -> None:
    reply = {key: value for key, value in QUOTED_REPLY.items() if key != missing}

    with pytest.raises(ai_service.AIInvocationFailure) as failure:
        _invoke(FakeModel(reply))

    assert failure.value.category == "malformed_response"
    assert failure.value.usage is not None


@pytest.mark.parametrize(
    ("key", "value"),
    [("steps", "Erst kürzen."), ("steps", [1, 2]), ("answer", ["12"]), ("answer", None)],
)
def test_tool_input_of_the_wrong_shape_is_malformed(key: str, value: object) -> None:
    with pytest.raises(ai_service.AIInvocationFailure) as failure:
        _invoke(FakeModel({**QUOTED_REPLY, key: value}))

    assert failure.value.category == "malformed_response"


def test_a_reply_that_calls_no_tool_is_malformed() -> None:
    prose = Prose(json.dumps(QUOTED_REPLY, ensure_ascii=False))

    with pytest.raises(ai_service.AIInvocationFailure) as failure:
        _invoke(FakeModel(prose))

    assert failure.value.category == "malformed_response"
    assert failure.value.usage is not None


def test_an_unusable_reply_is_logged_as_a_parse_failure(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.WARNING, logger="stoa.private_telemetry")

    with pytest.raises(ai_service.AIInvocationFailure):
        _invoke(FakeModel(_cut_after_two_steps()))

    assert "event_category=model_output_parse_failed" in caplog.text


# ── Through the Ask command ──────────────────────────────────────────────────


def test_a_quoted_answer_is_stored_with_its_steps(table, model) -> None:
    model.outcomes = [QUOTED_REPLY]
    client = _client()

    response = _send(client, "key-1")

    assert response.status_code == 200, response.text
    generation = _generation(client, "key-1")
    assert generation["steps"] == QUOTED_STEPS


def test_an_unfinished_tool_input_fails_without_steps_and_names_no_upload(table, model) -> None:
    # Two whole steps arrive and are published, then the input never closes.
    model.outcomes = [_cut_after_two_steps()]
    client = _client()

    response = _send(client, "key-1")

    assert "upload_service_unavailable" not in response.text
    assert "message_failed" in response.text
    generation = _generation(client, "key-1")
    assert generation["status"] == "failed"
    assert generation["failureCategory"] == "malformed_response"
    assert generation["steps"] == []


# ── A text with no words in it (#507) ────────────────────────────────────────
#
# The model opened a German quotation with „ and closed it with a straight ",
# which ends the JSON string: the step stopped before its closing quote, and
# the leftover ` , ` became a step of its own. The input is valid JSON and
# satisfies the schema, so it is read; a text with no letter or digit in it is
# left out, while streaming and in the stored answer alike, and the quotation
# it cut off is closed with its own mark (#540).

CUT_STEPS = [
    "Die Ableitung misst, wie schnell sich eine Funktion ändert.",
    "Für eine Funktion $f(x)$ fragt die Ableitung $f'(x)$: „Wenn ich $x$ ein kleines "
    "bisschen vergrößere, wie stark verändert sich dann $f(x)$?",
    " , ",
    "Ein einfaches Beispiel: $f(x) = x^2$ hat die Ableitung $f'(x) = 2x$.",
    "Bei $x = 3$ wächst $f$ also etwa sechsmal so schnell wie $x$.",
]
WORDED_STEPS = [CUT_STEPS[0], CUT_STEPS[1] + "“", *CUT_STEPS[3:]]
CUT_REPLY: dict[str, Any] = {**QUOTED_REPLY, "steps": CUT_STEPS}


def test_a_step_cut_short_by_a_straight_quote_leaves_no_stray_step_in_the_answer() -> None:
    result = _invoke(FakeModel(CUT_REPLY))

    assert result.content["steps"] == WORDED_STEPS


@pytest.mark.parametrize("pieces", [1, 2, 7, 40, 400])
def test_a_stray_step_of_punctuation_is_never_streamed(pieces: int) -> None:
    model = FakeModel(CUT_REPLY)
    model.pieces = pieces
    reported: list[tuple[int, str]] = []

    _invoke(model, reported=reported)

    # Numbered as the stored answer numbers them, with no gap.
    assert reported == list(enumerate(WORDED_STEPS))


def test_the_partial_input_reads_no_step_of_punctuation() -> None:
    text = json.dumps(CUT_REPLY, ensure_ascii=False)
    after_stray = text[: text.index(CUT_STEPS[3]) - 1]
    after_next = text[: text.index(CUT_STEPS[4]) - 1]

    # The step now ends with its closed quotation, so the text after it could
    # still be the rest of the sentence: it is shown once that text is known.
    assert ask_answer.completed_steps(after_stray) == WORDED_STEPS[:1]
    assert ask_answer.completed_steps(after_next) == WORDED_STEPS[:3]
    assert ask_answer.completed_steps(text) == WORDED_STEPS


@pytest.mark.parametrize("stray", ["", "   ", " , ", "?!", "„", "…", " – ", "$$", "\n"])
def test_no_text_without_a_letter_or_digit_is_kept(stray: str) -> None:
    reply = {
        **QUOTED_REPLY,
        "steps": [stray, *QUOTED_STEPS, stray],
        "hints": [stray, *QUOTED_REPLY["hints"]],
        "similar_exercises": [stray, *QUOTED_REPLY["similar_exercises"], stray],
        "knowledge_points": [stray, *QUOTED_REPLY["knowledge_points"]],
        "quick_replies": [stray, "Noch ein Beispiel?"],
    }

    content = _invoke(FakeModel(reply)).content

    assert content["steps"] == QUOTED_STEPS
    assert content["hints"] == QUOTED_REPLY["hints"]
    assert content["similar_exercises"] == QUOTED_REPLY["similar_exercises"]
    assert content["knowledge_points"] == QUOTED_REPLY["knowledge_points"]
    assert content["quick_replies"] == ["Noch ein Beispiel?"]


def test_an_answer_without_a_letter_or_digit_is_left_empty() -> None:
    content = _invoke(FakeModel({**QUOTED_REPLY, "answer": " , "})).content

    assert content["answer"] == ""
    assert content["steps"] == QUOTED_STEPS


def test_a_short_text_with_a_digit_or_a_letter_is_kept() -> None:
    reply = {**QUOTED_REPLY, "steps": ["12", "x", "π", *QUOTED_STEPS], "answer": "7"}

    content = _invoke(FakeModel(reply)).content

    assert content["steps"] == ["12", "x", "π", *QUOTED_STEPS]
    assert content["answer"] == "7"


def test_a_reply_of_punctuation_only_is_malformed() -> None:
    reply = {**QUOTED_REPLY, "steps": [" , ", "…"], "answer": " , "}

    with pytest.raises(ai_service.AIInvocationFailure) as failure:
        _invoke(FakeModel(reply))

    assert failure.value.category == "malformed_response"


def test_the_prompt_names_the_quotation_marks_to_use() -> None:
    prompt = ask_answer.SYSTEM_PROMPT
    assert "«…»" in prompt
    assert "„…“" in prompt
    assert "never a straight double quote" in prompt


def test_a_cut_answer_is_stored_and_published_without_the_stray_step(
    table, model, monkeypatch: pytest.MonkeyPatch
) -> None:
    from stoa.services.ask_question import _store

    published: list[list[str]] = []
    record = _store.record_generation_progress

    def recording(*args: Any, **kwargs: Any) -> Any:
        published.append(list(kwargs["steps"]))
        return record(*args, **kwargs)

    monkeypatch.setattr(_store, "record_generation_progress", recording)
    model.outcomes = [CUT_REPLY]
    model.pieces = 7
    client = _client()

    response = _send(client, "key-1")

    assert response.status_code == 200, response.text
    assert published, "no step was published while streaming"
    assert published[-1] == WORDED_STEPS
    assert all(step.strip(" ,") for steps in published for step in steps)
    generation = _generation(client, "key-1")
    assert generation["steps"] == WORDED_STEPS
    assert "3.  , " not in response.text


# ── A sentence a straight quote cut in two (#540) ────────────────────────────
#
# Seen in the production smoke on 2026-11-20: the model opened „aufhalten with
# „ and closed it with a straight ", so the step stopped inside the quotation
# and the rest of the sentence, `; bis man sie misst.`, came back as a step of
# its own. It has words in it, so the #507 check kept it. The two are one step
# again, the quotation closed with its own mark.

SPLIT_STEPS = [
    "Die Quantenphysik beschreibt, wie sich die allerkleinsten Teilchen verhalten.",
    "Bei winzigen Teilchen ist das ganz anders – sie können sich an mehreren Orten "
    "gleichzeitig „aufhalten",
    "; bis man sie misst.",
    "Ein bekanntes Beispiel: Licht verhält sich manchmal wie eine Welle.",
]
JOINED_STEPS = [
    SPLIT_STEPS[0],
    "Bei winzigen Teilchen ist das ganz anders – sie können sich an mehreren Orten "
    "gleichzeitig „aufhalten“; bis man sie misst.",
    SPLIT_STEPS[3],
]
SPLIT_REPLY: dict[str, Any] = {**QUOTED_REPLY, "steps": SPLIT_STEPS}


def test_a_sentence_cut_in_two_by_a_straight_quote_is_one_step_again() -> None:
    result = _invoke(FakeModel(SPLIT_REPLY))

    assert result.content["steps"] == JOINED_STEPS


@pytest.mark.parametrize("pieces", [1, 2, 7, 40, 400])
def test_a_sentence_cut_in_two_is_streamed_as_one_step(pieces: int) -> None:
    model = FakeModel(SPLIT_REPLY)
    model.pieces = pieces
    reported: list[tuple[int, str]] = []

    _invoke(model, reported=reported)

    # The step that stops inside the quotation is held back until the rest
    # arrives, so no step is ever shown cut, and the numbering never shifts.
    assert reported == list(enumerate(JOINED_STEPS))


def test_the_partial_input_holds_back_a_step_that_stops_inside_a_quotation() -> None:
    text = json.dumps(SPLIT_REPLY, ensure_ascii=False)
    before_rest = text[: text.index(SPLIT_STEPS[2]) - 1]
    before_next = text[: text.index(SPLIT_STEPS[3]) - 1]

    assert ask_answer.completed_steps(before_rest) == JOINED_STEPS[:1]
    assert ask_answer.completed_steps(before_next) == JOINED_STEPS[:2]
    assert ask_answer.completed_steps(text) == JOINED_STEPS


def test_a_step_that_ends_inside_a_quotation_at_the_end_is_shown_when_the_array_closes() -> None:
    steps = ["Erster Schritt.", "Er sagte: „Teile beide Seiten durch 2"]
    text = json.dumps({**QUOTED_REPLY, "steps": steps}, ensure_ascii=False)

    assert ask_answer.completed_steps(text) == steps
    assert _invoke(FakeModel({**QUOTED_REPLY, "steps": steps})).content["steps"] == steps


@pytest.mark.parametrize(
    ("cut", "rest", "joined"),
    [
        ("Man sagt „aufhalten", ", bis man misst.", "Man sagt „aufhalten“, bis man misst."),
        ("Man sagt „aufhalten", " bis man misst.", "Man sagt „aufhalten“ bis man misst."),
        ("Man sagt „aufhalten", "bis man misst.", "Man sagt „aufhalten“ bis man misst."),
        ("On dit «diviser", " : partager.", "On dit «diviser» : partager."),
        ("We call it “the slope", ", which is 2.", "We call it “the slope”, which is 2."),
        ("Die Frage „Wie stark?", " , ", "Die Frage „Wie stark?“"),
    ],
)
def test_the_rest_of_the_sentence_is_joined_after_the_closing_mark(
    cut: str, rest: str, joined: str
) -> None:
    reply = {**QUOTED_REPLY, "steps": ["Los geht's.", cut, rest, "Fertig."]}

    assert _invoke(FakeModel(reply)).content["steps"] == ["Los geht's.", joined, "Fertig."]


@pytest.mark.parametrize(
    "steps",
    [
        # Every quotation closed: German, French and English marks.
        QUOTED_STEPS,
        ["Im Satz „Wer entscheidet?“ steht das Verb am Ende.", "; ist hier Satzzeichen."],
        ["We say “slope”.", ", then a new step."],
        # One left open, but the next text begins as a step of its own.
        ["Er sagte: „Teile durch 2", "Dann bleibt x = 6."],
        ["Er sagte: „Teile durch 2", "$x = 6$ ist die Lösung."],
    ],
)
def test_steps_that_were_not_cut_are_left_as_they_are(steps: list[str]) -> None:
    assert _invoke(FakeModel({**QUOTED_REPLY, "steps": steps})).content["steps"] == steps


def test_every_text_list_is_rejoined() -> None:
    reply = {
        **QUOTED_REPLY,
        "hints": ["Denk an „aufhalten", "; das hilft.", "Noch ein Tipp."],
        "similar_exercises": ["Erkläre «Welle", ", dann «Teilchen»."],
        "quick_replies": ["Was heisst „Dualismus", "?"],
    }

    content = _invoke(FakeModel(reply)).content

    assert content["hints"] == ["Denk an „aufhalten“; das hilft.", "Noch ein Tipp."]
    assert content["similar_exercises"] == ["Erkläre «Welle», dann «Teilchen»."]
    assert content["quick_replies"] == ["Was heisst „Dualismus“?"]


# ── A sentence cut in two right after its quotation ──────────────────────────
#
# Stored in production on 2026-12-25: the model closed the quotation with the
# right mark and wrote a straight " after it as well. The step ends with a
# closed quotation, and the rest of the sentence came back as the next step.

CLOSED_SPLIT_STEPS = [
    "Licht kommt in kleinen Päckchen.",
    "Man nennt sie **Quanten** (von lateinisch „quantum“",
    " = wie viel).",
    "Ein Päckchen Licht heisst „Photon“",
    "Je höher die Frequenz, desto mehr Energie hat es.",
    "Man sagt auch „Lichtteilchen“",
]
CLOSED_JOINED_STEPS = [
    CLOSED_SPLIT_STEPS[0],
    "Man nennt sie **Quanten** (von lateinisch „quantum“ = wie viel).",
    *CLOSED_SPLIT_STEPS[3:],
]
CLOSED_SPLIT_REPLY: dict[str, Any] = {
    **QUOTED_REPLY,
    "steps": CLOSED_SPLIT_STEPS,
    "hints": [
        "Stell dir ein Elektron wie einen Nebel vor: Erst wenn du es „anschaust“",
        " (misst), entscheidet es sich, wo es genau ist.",
    ],
}


def test_a_sentence_cut_right_after_its_quotation_is_one_text_again() -> None:
    content = _invoke(FakeModel(CLOSED_SPLIT_REPLY)).content

    assert content["steps"] == CLOSED_JOINED_STEPS
    assert content["hints"] == [
        "Stell dir ein Elektron wie einen Nebel vor: Erst wenn du es „anschaust“ (misst), "
        "entscheidet es sich, wo es genau ist."
    ]


@pytest.mark.parametrize("pieces", [1, 2, 7, 40, 400])
def test_a_sentence_cut_right_after_its_quotation_is_streamed_as_one_step(pieces: int) -> None:
    model = FakeModel(CLOSED_SPLIT_REPLY)
    model.pieces = pieces
    reported: list[tuple[int, str]] = []

    _invoke(model, reported=reported)

    assert reported == list(enumerate(CLOSED_JOINED_STEPS))


@pytest.mark.parametrize(
    "steps",
    [
        CUT_STEPS,
        SPLIT_STEPS,
        CLOSED_SPLIT_STEPS,
        ["Von „quantum“", " , ", " = wie viel, also «Menge»", ", kurz „q“", ".", "Fertig."],
        ["Von „quantum“", "", " – ", " = wie viel.", "Man sagt „q“", "…", " Fertig."],
    ],
)
def test_no_step_shown_from_a_partial_input_changes_later(steps: list[str]) -> None:
    reply = {**QUOTED_REPLY, "steps": steps}
    final = _invoke(FakeModel(reply)).content["steps"]
    text = json.dumps(reply, ensure_ascii=False)

    for length in range(len(text) + 1):
        shown = ask_answer.completed_steps(text[:length])
        assert shown == final[: len(shown)]
    assert shown == final
    # Read back from the store, the same steps are counted.
    assert ask_answer.StructuredAnswer(kind="answer", steps=final).steps == final


@pytest.mark.parametrize(
    ("pieces", "joined"),
    [
        (["Von „quantum“", ", also Menge."], "Von „quantum“, also Menge."),
        (["Von „quantum“", " Menge auf Deutsch."], "Von „quantum“ Menge auf Deutsch."),
        (["Du dis « diviser »", " : partager."], "Du dis « diviser » : partager."),
        (["Si dice «dividere»", ", cioè spartire."], "Si dice «dividere», cioè spartire."),
        (["We call it “the slope”", ", which is 2."], "We call it “the slope”, which is 2."),
        # A leftover without words adds only the marks that end the sentence.
        (["Man sagt „Photon“", " , "], "Man sagt „Photon“"),
        (["Man sagt „Photon“", " – "], "Man sagt „Photon“"),
        (["(Man sagt „Photon“", ")."], "(Man sagt „Photon“)."),
        # Cut more than once, after a closed and inside an open quotation.
        (
            ["Erst „Welle“", ", dann „Teilchen“", " , ", " und «beides", " zugleich."],
            "Erst „Welle“, dann „Teilchen“ und «beides» zugleich.",
        ),
    ],
)
def test_the_rest_of_the_sentence_is_joined_without_a_second_mark(
    pieces: list[str], joined: str
) -> None:
    reply = {**QUOTED_REPLY, "steps": ["Los geht's.", *pieces, "Fertig."]}

    assert _invoke(FakeModel(reply)).content["steps"] == ["Los geht's.", joined, "Fertig."]


@pytest.mark.parametrize(
    "steps",
    [
        ["Man nennt das „kürzen“", "Teile beide Zahlen durch 2."],
        ["Man nennt das „kürzen“", "$6/8 = 3/4$ ist gekürzt."],
        ["Man nennt das „kürzen“", "**Dann** teilst du."],
        ["Man nennt das „kürzen“", "„Erweitern“ ist das Gegenteil."],
        # A small letter alone may begin a step of its own.
        ["Man nennt das „kürzen“", "x ist dann 3."],
        ["On dit «simplifier»", "a) Divise par 2."],
        ["We call it “the slope”", "y grows by 2."],
        # The quotation is not the end of the text.
        ["Man nennt das „kürzen“.", " Teile durch 2."],
    ],
)
def test_separate_steps_after_a_closed_quotation_are_not_joined(steps: list[str]) -> None:
    assert _invoke(FakeModel({**QUOTED_REPLY, "steps": steps})).content["steps"] == steps

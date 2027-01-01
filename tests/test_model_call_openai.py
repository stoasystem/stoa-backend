"""模型调用 over several models: OpenAI's on its monthly credit, then Bedrock's.

OpenAI is an `httpx.MockTransport` that answers in the Responses API's wire
format; Bedrock is the in-memory `FakeAdapter`.
"""

from __future__ import annotations

from collections.abc import Callable
import json
import time
from typing import Any

import httpx
import pytest

from stoa import config
from stoa.config import Settings
from stoa.services import ask_answer, model_call
from stoa.services.model_call import openai
from stoa.services.model_call.fake import FakeAdapter
from stoa.services.model_call.models import MODELS, ModelConfig, Provider

KEY = "test-openai-key"
TERRA = MODELS["gpt-6.1-terra"]
SOL = MODELS["gpt-6.2-sol"]
INPUT = {"text": "Hallo"}
USAGE = {
    "input_tokens": 100,
    "input_tokens_details": {"cached_tokens": 60, "cache_write_tokens": 10},
    "output_tokens": 20,
}
TOOL = model_call.Tool(
    name="give_it",
    description="Give it.",
    input_schema={
        "type": "object",
        "properties": {"text": {"type": "string"}},
        "required": ["text"],
        "additionalProperties": False,
    },
    strict=True,
)


def _sse(*events: dict[str, Any]) -> httpx.Response:
    text = "".join(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events)
    return httpx.Response(200, headers={"x-request-id": "req_openai"}, text=text)


CREATED = {"type": "response.created", "response": {"id": "resp_1", "model": "gpt-test-1"}}


def _reply(*, last: dict[str, Any] | None = None) -> httpx.Response:
    text = json.dumps(INPUT)
    return _sse(
        CREATED,
        {"type": "response.output_item.added", "output_index": 1,
         "item": {"type": "function_call", "name": "give_it", "arguments": ""}},
        {"type": "response.function_call_arguments.delta", "output_index": 1, "delta": text[:5]},
        {"type": "response.function_call_arguments.delta", "output_index": 1, "delta": text[5:]},
        last or {"type": "response.completed", "response": {"usage": USAGE}},
    )


def _refused(status: int, code: str, message: str = "No.") -> httpx.Response:
    return httpx.Response(status, json={"error": {"code": code, "message": message}})


class OpenAI:
    """The two endpoints the adapter calls, and what they were sent."""

    def __init__(
        self,
        reply: Callable[[], httpx.Response] = _reply,
        count: Callable[[], httpx.Response] = lambda: httpx.Response(
            200, json={"object": "response.input_tokens", "input_tokens": 100}
        ),
    ) -> None:
        self.reply, self.count = reply, count
        self.sent: list[dict[str, Any]] = []
        self.counted: list[dict[str, Any]] = []
        self.keys: set[str] = set()

    def adapter(self) -> openai.OpenAIAdapter:
        return openai.OpenAIAdapter(httpx.MockTransport(self._handle))

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.keys.add(request.headers["authorization"])
        body = json.loads(request.content)
        if request.url.path == "/v1/responses/input_tokens":
            self.counted.append(body)
            return self.count()
        assert request.url.path == "/v1/responses"
        self.sent.append(body)
        return self.reply()


@pytest.fixture(autouse=True)
def _key() -> None:
    config.install(
        config.settings().model_copy(
            update={"openai_api_key": KEY, "preferred_model_ids": [TERRA.model_id]}
        )
    )


def _call(provider: OpenAI, bedrock: FakeAdapter, **kwargs: Any) -> model_call.Result:
    model_call.install(bedrock, openai=provider.adapter())
    kwargs.setdefault("messages", [{"role": "user", "content": "Frage"}])
    kwargs.setdefault("tool", TOOL)
    return model_call.call(
        system="System.",
        system_tail="Tail.",
        max_tokens=512,
        temperature=0.4,
        deadline=time.monotonic() + 90,
        **kwargs,
    )


def test_openai_answers_and_bedrock_is_not_sent_anything() -> None:
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)
    partials: list[str] = []

    result = _call(provider, bedrock, on_partial=partials.append)

    assert isinstance(result, model_call.Answered)
    assert json.loads(result.tool_input) == INPUT
    assert partials[-1] == json.dumps(INPUT)
    assert bedrock.requests == []
    assert provider.keys == {f"Bearer {KEY}"}
    usage = result.usage
    assert (usage.input_tokens, usage.output_tokens) == (100, 20)
    assert (usage.cache_read_input_tokens, usage.cache_write_input_tokens) == (60, 10)
    assert (usage.model, usage.inference_profile_id) == ("gpt-test-1", TERRA.model_id)


def test_the_request_is_the_same_question_in_the_responses_format() -> None:
    provider = OpenAI()
    image = {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "AA"}}

    _call(
        provider,
        FakeAdapter(),
        messages=[
            {"role": "user", "content": "Eins"},
            {"role": "assistant", "content": "Zwei"},
            {"role": "user", "content": [image, {"type": "text", "text": "Drei"}]},
        ],
    )

    assert provider.sent == [
        {
            "model": "gpt-6.1-terra",
            "instructions": "System.Tail.",
            "input": [
                {"role": "user", "content": "Eins"},
                {"role": "assistant", "content": "Zwei"},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_image",
                            "image_url": "data:image/png;base64,AA",
                            "detail": "auto",
                        },
                        {"type": "input_text", "text": "Drei"},
                    ],
                },
            ],
            "tools": [
                {
                    "type": "function",
                    "name": "give_it",
                    "description": "Give it.",
                    "strict": True,
                    "parameters": dict(TOOL.input_schema),
                }
            ],
            "tool_choice": {"type": "function", "name": "give_it"},
            "parallel_tool_calls": False,
            "max_output_tokens": 512,
            "reasoning": {"effort": "none"},
            "store": False,
            "stream": True,
        }
    ]


def test_the_ask_tools_optional_star_is_required_for_openai() -> None:
    provider = OpenAI()

    _call(provider, FakeAdapter(), tool=ask_answer.answer_tool(star_map=True))

    schema = provider.sent[0]["tools"][0]["parameters"]
    assert set(schema["required"]) == set(schema["properties"])
    assert schema["properties"]["target_unit_id"]["type"] == ["string", "null"]


@pytest.mark.parametrize("code", sorted(openai.SPENT_CODES))
def test_a_spent_credit_goes_to_bedrock_and_is_remembered(code: str) -> None:
    provider, bedrock = OpenAI(lambda: _refused(429, code)), FakeAdapter(answer=INPUT)

    first = _call(provider, bedrock)
    second = _call(provider, bedrock)

    assert isinstance(first, model_call.Answered)
    assert isinstance(second, model_call.Answered)
    assert len(bedrock.requests) == 2
    assert len(provider.sent) == 1


def test_openai_is_tried_again_after_a_while() -> None:
    _call(OpenAI(lambda: _refused(429, "credit_balance_exhausted")), FakeAdapter(answer=INPUT))

    assert not openai.available()
    assert openai.available(lambda: time.time() + openai.RECHECK_SECONDS + 1)


def test_any_other_refusal_goes_to_bedrock_for_that_call_only() -> None:
    provider, bedrock = OpenAI(lambda: _refused(429, "rate_limit_exceeded")), FakeAdapter(answer=INPUT)

    _call(provider, bedrock)
    _call(provider, bedrock)

    assert len(provider.sent) == len(bedrock.requests) == 2


def test_a_refused_key_is_not_logged(caplog: pytest.LogCaptureFixture) -> None:
    provider = OpenAI(lambda: _refused(401, "invalid_api_key", "Incorrect key: test-op***key"))

    assert isinstance(_call(provider, FakeAdapter(answer=INPUT)), model_call.Answered)
    assert "invalid_api_key" in caplog.text
    assert "Incorrect" not in caplog.text


@pytest.mark.parametrize("admission", [None, lambda *_: model_call.Admit()])
def test_a_key_that_cannot_be_sent_goes_to_bedrock(
    admission: model_call.AdmissionHook | None, caplog: pytest.LogCaptureFixture
) -> None:
    config.install(config.settings().model_copy(update={"openai_api_key": "密钥 falsch"}))
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)

    assert isinstance(_call(provider, bedrock, admission=admission), model_call.Answered)
    assert provider.sent == provider.counted == []
    assert "MalformedApiKey" in caplog.text
    assert "falsch" not in caplog.text


def test_one_admission_at_the_higher_count_covers_both() -> None:
    asked: list[tuple[int, int]] = []

    def admit(input_tokens: int, output_limit: int) -> model_call.Admit:
        asked.append((input_tokens, output_limit))
        return model_call.Admit()

    provider = OpenAI(lambda: _refused(429, "credit_balance_exhausted"))
    bedrock = FakeAdapter(answer=INPUT)
    result = _call(provider, bedrock, admission=admit)
    assert isinstance(result, model_call.Answered)
    assert asked == [(100 + TERRA.count_headroom, 512)]

    openai.reset_for_test()
    bedrock.input_tokens = 900
    _call(OpenAI(), bedrock, admission=admit)
    assert asked[1:] == [(900, 512)]


def test_a_credit_spent_at_the_count_goes_to_bedrock_without_being_sent() -> None:
    provider = OpenAI(count=lambda: _refused(429, "credit_balance_exhausted"))
    bedrock = FakeAdapter(answer=INPUT)

    result = _call(provider, bedrock, admission=lambda *_: model_call.Admit())

    assert isinstance(result, model_call.Answered)
    assert provider.sent == []
    assert not openai.available()


def test_a_reply_that_has_started_is_not_begun_again_on_bedrock() -> None:
    failed = {"type": "response.failed", "response": {"error": {"code": "server_error"}}}
    bedrock = FakeAdapter(answer=INPUT)

    result = _call(OpenAI(lambda: _reply(last=failed)), bedrock)

    assert result == model_call.NotSent("provider_error", retryable=True)
    assert bedrock.requests == []


def test_a_stream_that_breaks_off_is_not_an_answer() -> None:
    result = _call(OpenAI(lambda: _sse(CREATED)), FakeAdapter())

    assert result == model_call.NotSent("provider_error", retryable=True)


def test_a_reply_cut_off_at_the_output_limit_is_paid_and_unusable() -> None:
    cut = {
        "type": "response.incomplete",
        "response": {"incomplete_details": {"reason": "max_output_tokens"}, "usage": USAGE},
    }

    result = _call(OpenAI(lambda: _reply(last=cut)), FakeAdapter())

    assert isinstance(result, model_call.PaidUnusable)
    assert result.category == model_call.INCOMPLETE_OUTPUT


def test_without_a_key_only_bedrock_is_asked() -> None:
    config.install(config.settings().model_copy(update={"openai_api_key": " "}))
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)

    _call(provider, bedrock)

    assert provider.sent == []
    assert len(bedrock.requests) == 1


# ── What one model needs is its configuration ────────────────────────────────


def _prefer(*model_ids: str) -> None:
    config.install(config.settings().model_copy(update={"preferred_model_ids": list(model_ids)}))


def test_a_model_that_reasons_is_given_room_for_it_and_the_room_is_reserved() -> None:
    _prefer(SOL.model_id)
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)
    asked: list[int] = []

    def admit(_input_tokens: int, output_limit: int) -> model_call.Admit:
        asked.append(output_limit)
        return model_call.Admit()

    _call(provider, bedrock, admission=admit)

    [sent] = provider.sent
    assert sent["model"] == "gpt-6.2-sol"
    assert sent["reasoning"] == {"effort": "medium"}
    assert sent["max_output_tokens"] == 512 + SOL.reasoning_tokens
    assert asked == [512 + SOL.reasoning_tokens]


def test_bedrock_keeps_its_own_limit_and_temperature_after_a_model_that_reasons() -> None:
    _prefer(SOL.model_id)
    bedrock = FakeAdapter(answer=INPUT)

    _call(OpenAI(lambda: _refused(429, "credit_balance_exhausted")), bedrock)

    [sent] = bedrock.requests
    assert (sent["max_tokens"], sent["temperature"]) == (512, 0.4)
    assert "reasoning_effort" not in sent


def test_the_preferred_models_are_asked_in_order() -> None:
    _prefer(SOL.model_id, TERRA.model_id)
    provider, bedrock = OpenAI(lambda: _refused(503, "server_is_overloaded")), FakeAdapter(answer=INPUT)

    assert isinstance(_call(provider, bedrock), model_call.Answered)
    assert [sent["model"] for sent in provider.sent] == [SOL.model_id, TERRA.model_id]
    assert len(bedrock.requests) == 1


def test_a_preferred_model_without_a_configuration_is_left_out() -> None:
    _prefer("gpt-unknown")
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)

    assert isinstance(_call(provider, bedrock), model_call.Answered)
    assert provider.sent == []


def test_a_retry_asks_only_the_models_its_reservation_covers() -> None:
    _prefer(SOL.model_id)
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)

    result = _call(provider, bedrock, admission=lambda *_: model_call.Admit(90, 512))

    assert isinstance(result, model_call.Answered)
    assert provider.sent == []
    assert len(bedrock.requests) == 1


def test_a_reservation_that_covers_no_model_sends_nothing() -> None:
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)

    result = _call(provider, bedrock, admission=lambda *_: model_call.Admit(1, 1))

    assert isinstance(result, model_call.NotSent)
    assert provider.sent == bedrock.requests == []


@pytest.mark.parametrize(
    "fields", [{"reasoning_effort": "low"}, {"reasoning_effort": "none", "reasoning_tokens": 1}]
)
def test_reasoning_and_its_room_are_configured_together(fields: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="reasoning_tokens"):
        ModelConfig(model_id="m", provider=Provider.OPENAI, **fields)


def _room_for(output_tokens: int, asked: list[int]) -> model_call.AdmissionHook:
    def admit(_input_tokens: int, output_limit: int) -> model_call.Admit | model_call.Refuse:
        asked.append(output_limit)
        if output_limit > output_tokens:
            return model_call.Refuse("allowance_exhausted", too_large=True)
        return model_call.Admit()

    return admit


def test_an_allowance_too_small_for_a_model_that_reasons_still_gets_an_answer() -> None:
    _prefer(SOL.model_id)
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)
    asked: list[int] = []

    result = _call(provider, bedrock, admission=_room_for(1000, asked))

    assert isinstance(result, model_call.Answered)
    assert asked == [512 + SOL.reasoning_tokens, 512]
    assert provider.sent == []
    assert len(bedrock.requests) == 1


def test_an_allowance_too_small_for_every_model_is_refused() -> None:
    _prefer(SOL.model_id)
    provider, bedrock = OpenAI(), FakeAdapter(answer=INPUT)
    asked: list[int] = []

    result = _call(provider, bedrock, admission=_room_for(100, asked))

    assert result == model_call.NotSent("allowance_exhausted", retryable=True)
    assert asked == [512 + SOL.reasoning_tokens, 512]
    assert provider.sent == bedrock.requests == []


def test_any_other_refusal_is_not_asked_again() -> None:
    _prefer(SOL.model_id)
    asked: list[int] = []

    def refuse(_input_tokens: int, output_limit: int) -> model_call.Refuse:
        asked.append(output_limit)
        return model_call.Refuse("lease_lost")

    assert _call(OpenAI(), FakeAdapter(), admission=refuse) == model_call.NotSent(
        "lease_lost", retryable=True
    )
    assert len(asked) == 1


def test_the_default_model_has_a_configuration() -> None:
    [model_id] = Settings.model_fields["preferred_model_ids"].default
    assert MODELS[model_id] is SOL


# ── A model's own prompt and answer format ───────────────────────────────────


def _configure(monkeypatch: pytest.MonkeyPatch, **fields: Any) -> ModelConfig:
    model = ModelConfig(**{**TERRA.model_dump(), **fields})
    monkeypatch.setitem(MODELS, TERRA.model_id, model)
    return model


def _json_reply() -> httpx.Response:
    text = json.dumps(INPUT)
    return _sse(
        CREATED,
        {"type": "response.output_item.added", "output_index": 1, "item": {"type": "message"}},
        {"type": "response.output_text.delta", "output_index": 1, "delta": text[:5]},
        {"type": "response.output_text.delta", "output_index": 1, "delta": text[5:]},
        {"type": "response.completed", "response": {"usage": USAGE}},
    )


def test_each_model_is_sent_the_prompt_written_for_it() -> None:
    own = model_call.Prompt("Own.", " Own tail.", TOOL)
    shared = model_call.Prompt("System.", "Tail.", TOOL)
    provider = OpenAI(lambda: _refused(429, "rate_limit_exceeded"))
    bedrock = FakeAdapter(answer=INPUT)

    result = _call(
        provider,
        bedrock,
        admission=lambda *_: model_call.Admit(),
        prompt_for=lambda model: own if model.provider is Provider.OPENAI else shared,
    )

    assert isinstance(result, model_call.Answered)
    assert provider.sent[0]["instructions"] == provider.counted[0]["instructions"] == "Own. Own tail."
    assert "Own." not in json.dumps(bedrock.requests[0])


def test_a_model_may_be_asked_for_json_text_instead_of_the_tool(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _configure(monkeypatch, answer_format="json_schema")
    provider, partials = OpenAI(_json_reply), []

    result = _call(
        provider,
        FakeAdapter(),
        admission=lambda *_: model_call.Admit(),
        on_partial=partials.append,
        prompt_for=lambda _model: model_call.Prompt("System.", "Tail.", TOOL),
    )

    assert isinstance(result, model_call.Answered)
    assert json.loads(result.tool_input) == INPUT
    assert partials == [json.dumps(INPUT)[:5], json.dumps(INPUT)]
    (sent,), (counted,) = provider.sent, provider.counted
    assert not {"tools", "tool_choice", "parallel_tool_calls"} & set(sent)
    assert sent["text"] == counted["text"] == {
        "format": {
            "type": "json_schema",
            "name": "give_it",
            "description": "Give it.",
            "strict": True,
            "schema": dict(TOOL.input_schema),
        }
    }


def test_json_text_is_not_an_answer_from_a_model_that_was_given_the_tool() -> None:
    result = _call(OpenAI(_json_reply), FakeAdapter())

    assert isinstance(result, model_call.PaidUnusable)
    assert result.category == model_call.MALFORMED_RESPONSE


@pytest.mark.parametrize(
    "setting",
    [{"answer_format": "json_schema"}, {"verbosity": "low"}, {"system_as": "developer_message"}],
)
def test_a_bedrock_model_cannot_be_given_openais_settings(setting: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="only the OpenAI adapter"):
        ModelConfig(model_id="m", provider=Provider.BEDROCK, **setting)


def test_a_caller_with_one_prompt_is_asked_for_the_tool_it_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _configure(monkeypatch, answer_format="json_schema")
    provider = OpenAI()

    assert isinstance(_call(provider, FakeAdapter()), model_call.Answered)
    assert provider.sent[0]["tool_choice"]["name"] == "give_it"


def test_the_system_prompt_can_lead_the_input_with_its_shared_part_cached(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _configure(monkeypatch, system_as="developer_message", verbosity="low")
    provider = OpenAI()

    _call(provider, FakeAdapter(), admission=lambda *_: model_call.Admit())

    (sent,), (counted,) = provider.sent, provider.counted
    shared, tail = ({"type": "input_text", "text": text} for text in ("System.", "Tail."))
    question = {"role": "user", "content": "Frage"}
    assert "instructions" not in sent
    # The count is asked the same words, without the settings of the reply.
    assert counted["input"] == [{"role": "developer", "content": [shared, tail]}, question]
    cached = {**shared, "prompt_cache_breakpoint": {"mode": "explicit"}}
    assert sent["input"] == [{"role": "developer", "content": [cached, tail]}, question]
    assert sent["prompt_cache_options"] == {"mode": "explicit"}
    assert sent["text"] == {"verbosity": "low"}


@pytest.mark.parametrize("star_map", [False, True])
@pytest.mark.parametrize("style", ["standard", "vivid"])
def test_the_ask_prompt_follows_the_models_configuration(star_map: bool, style: str) -> None:
    asker = ask_answer.Asker(
        student_id="s", subject="math", grade="Grade 6", locale="de", answer_style=style
    )
    system, tail = ask_answer.system_prompts(asker, star_map=star_map)
    tool = ask_answer.answer_tool(star_map=star_map)

    def prompt(**fields: Any) -> model_call.Prompt:
        model = ModelConfig(**{**TERRA.model_dump(), **fields})
        return ask_answer.model_prompt(model, system=system, system_tail=tail, tool=tool)

    assert prompt() == model_call.Prompt(system, tail, tool)

    for version in ("revised", "outcome_first"):
        held = prompt(prompt=version)
        assert "Never give the final answer directly" not in held.system
        assert "leave the last step to the student" in held.system
        assert "never the result" in held.tool.input_schema["properties"]["answer"]["description"]
        assert ("k1" in held.system) == star_map
        assert held.system_tail == tail
        as_json = prompt(prompt=version, answer_format="json_schema")
        assert "300 words" in as_json.system
        assert not {"{", "}"} & set(as_json.system.partition("Knowledge points: the")[0])
    # The shared tool is left as every other model gets it.
    assert ask_answer.answer_tool(star_map=star_map) == tool

    for version in ("standard", "revised", "outcome_first"):
        as_json = prompt(prompt=version, answer_format="json_schema")
        assert "give_answer" not in as_json.system + as_json.system_tail
        assert "tool call" not in as_json.system
        assert '"language" is the code of the language' in as_json.system

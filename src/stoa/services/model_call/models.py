"""The models a call may be asked of, one `ModelConfig` each.

`model_call.call` treats every model alike. Whatever one model needs that
another does not is a field here, so a model is added or tuned by its entry in
`MODELS` and nothing else; a new provider also needs its adapter.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Provider(StrEnum):
    BEDROCK = "bedrock"
    OPENAI = "openai"


class ModelConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", protected_namespaces=())

    model_id: str = Field(min_length=1)
    provider: Provider
    # Whether the request may set a temperature; left out when not.
    accepts_temperature: bool = True
    # How much the model reasons before it answers; None sends nothing.
    reasoning_effort: Literal["none", "low", "medium", "high", "xhigh", "max"] | None = None
    # Output tokens given to reasoning, on top of what the caller allows the
    # answer: the provider has one limit for both. They are reserved from, and
    # what is used of them charged to, the same allowance as the answer.
    reasoning_tokens: int = Field(default=0, ge=0)
    # Added to the counted input when it is reserved, for a provider whose
    # count may come out under what the reply is billed. A reply that read
    # more than was reserved cannot be settled.
    count_headroom: int = Field(default=0, ge=0)
    # Which version of a prompt the model is given, where the caller has more
    # than one (`ask_answer.model_prompt`): models read the same words differently.
    prompt: Literal["standard", "hold_back_result"] = "standard"
    # How the answer is asked for: as the forced call of the caller's tool, or
    # as JSON text held to the tool's schema.
    answer_format: Literal["tool", "json_schema"] = "tool"

    @model_validator(mode="after")
    def _reasoning_has_room(self) -> Self:
        reasons = self.reasoning_effort not in (None, "none")
        if reasons != (self.reasoning_tokens > 0):
            raise ValueError("a model that reasons needs reasoning_tokens, and only such a model")
        return self

    @model_validator(mode="after")
    def _format_is_supported(self) -> Self:
        if self.answer_format == "json_schema" and self.provider is not Provider.OPENAI:
            raise ValueError("only the OpenAI adapter asks for JSON text")
        return self


MODELS: dict[str, ModelConfig] = {
    config.model_id: config
    for config in (
        ModelConfig(model_id="eu.anthropic.claude-sonnet-4-6", provider=Provider.BEDROCK),
        # The count is asked without the forced tool choice, and a reply was billed
        # 78 input tokens over it (measured 2026-12-23): hence the headroom.
        ModelConfig(
            model_id="gpt-6.1-terra",
            provider=Provider.OPENAI,
            accepts_temperature=False,
            reasoning_effort="none",
            count_headroom=256,
        ),
        # Its reasoning cannot be turned off. 4000 is a first guess, not measured:
        # with an answer's 4096 it still fits the free trial's weekly output.
        ModelConfig(
            model_id="gpt-6.2-sol",
            provider=Provider.OPENAI,
            accepts_temperature=False,
            reasoning_effort="low",
            reasoning_tokens=4000,
            count_headroom=256,
        ),
        # Not asked unless PREFERRED_MODEL_IDS names it; its room is sol's guess.
        ModelConfig(
            model_id="gpt-6.3-astra",
            provider=Provider.OPENAI,
            accepts_temperature=False,
            reasoning_effort="low",
            reasoning_tokens=4000,
            count_headroom=256,
        ),
    )
}


__all__ = ["MODELS", "ModelConfig", "Provider"]

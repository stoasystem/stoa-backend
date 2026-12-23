"""Ask one configured OpenAI model two synthetic questions, as production would, and print the cost.

    PYTHONPATH=src python scripts/probe_openai_model_call.py [model id]

One question is text, one carries an image. Each line ends in how many input
tokens the reply was billed over its count, which is what the model's
`count_headroom` has to cover. Reads OPENAI_API_KEY from the environment or
`.env`, and never prints it. No student data is sent; Bedrock is not called.
"""

from __future__ import annotations

import base64
from collections.abc import Mapping
import io
import sys
import time
from typing import Any

from PIL import Image, ImageDraw
from probe_ask_answer_request import ask_bodies

from stoa import config
from stoa.services import ask_answer, model_call
from stoa.services.model_call.adapter import MalformedStream, ProviderError
from stoa.services.model_call.models import MODELS, ModelConfig, Provider
from stoa.services.model_call.openai import OpenAIAdapter


def _with_image(body: Mapping[str, Any]) -> dict[str, Any]:
    """The same question with a photo-sized picture of an exercise."""
    picture = Image.new("RGB", (1200, 900), "white")
    ImageDraw.Draw(picture).text((100, 400), "1/2 + 1/3 = ?", fill="black", font_size=120)
    data = io.BytesIO()
    picture.save(data, "PNG")
    *earlier, last = body["messages"]
    image = {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": "image/png",
            "data": base64.b64encode(data.getvalue()).decode("ascii"),
        },
    }
    content = [image, {"type": "text", "text": last["content"]}]
    return {**body, "messages": [*earlier, {**last, "content": content}]}


def _ask(name: str, model: ModelConfig, body: dict[str, Any]) -> bool:
    started = time.monotonic()
    try:
        connection = OpenAIAdapter().connect(90)
        counted = connection.count(model.model_id, model_call._count_body(body))
        stream = connection.stream(model.model_id, body)
        result = model_call._read(
            stream.events,
            request_id=stream.request_id,
            tool_name=body["tool_choice"]["name"],
            inference_profile_id=model.model_id,
            cost_class=model_call.CostClass.PROVIDER_COST_ONLY,
            deadline=started + 90,
            clock=time.monotonic,
            on_partial=None,
            correlation_id=None,
        )
    except (ProviderError, MalformedStream) as error:
        print(f"FAIL {name}: {error} {getattr(error, 'message', '')}")
        return False
    if isinstance(result, model_call.NotSent):
        print(f"FAIL {name}: not answered, {result.category}")
        return False
    usage = result.usage
    over = usage.input_tokens - counted
    print(
        f"{name}: model={usage.model} seconds={time.monotonic() - started:.1f} "
        f"output={usage.output_tokens}/{body['max_tokens']} "
        f"cache_read={usage.cache_read_input_tokens} cache_write={usage.cache_write_input_tokens} "
        f"counted={counted} input={usage.input_tokens} over={over}"
    )
    if isinstance(result, model_call.PaidUnusable):
        print(f"FAIL {name}: paid and unusable, {result.category}")
        return False
    print(result.tool_input)
    if over > model.count_headroom:
        print(f"FAIL {name}: over the count_headroom of {model.count_headroom}")
        return False
    print(f"PASS {name}")
    return True


def _as_told(model: ModelConfig, body: dict[str, Any]) -> dict[str, Any]:
    """The Ask request in the words `model` is configured to be told it in."""
    shared, *tail = (block["text"] for block in body["system"])
    tool = body["tools"][0]
    prompt = ask_answer.model_prompt(
        model,
        system=shared,
        system_tail="".join(tail),
        tool=model_call.Tool(
            name=tool["name"],
            description=tool["description"],
            input_schema=tool["input_schema"],
            strict=tool["strict"],
        ),
    )
    return {
        **body,
        "system": [{"type": "text", "text": text} for text in (prompt.system, prompt.system_tail)],
        "tools": [
            {
                **tool,
                "description": prompt.tool.description,
                "input_schema": prompt.tool.input_schema,
            }
        ],
    }


def main(arguments: list[str]) -> int:
    settings = config.settings()
    model = MODELS.get(arguments[0] if arguments else settings.preferred_model_ids[0])
    if model is None or model.provider is not Provider.OPENAI:
        print("not an OpenAI model with a ModelConfig")
        return 2
    if not settings.openai_api_key.strip():
        print("OPENAI_API_KEY is not set")
        return 2
    body = model_call._body_for(model, _as_told(model, ask_bodies()[1]), adapts_prompt=True)
    passed = [_ask("text", model, body), _ask("image", model, _with_image(body))]
    return 0 if all(passed) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

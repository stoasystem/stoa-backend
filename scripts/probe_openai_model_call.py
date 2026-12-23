"""Ask one configured model a synthetic Ask question, as production would, and print its cost.

    PYTHONPATH=src python scripts/probe_openai_model_call.py [model id]

For OpenAI's models: reads OPENAI_API_KEY from the environment or `.env`, and
never prints it. No student data is sent, and Bedrock is not called.
"""

from __future__ import annotations

import sys
import time

from probe_ask_answer_request import ask_bodies

from stoa import config
from stoa.services import model_call
from stoa.services.model_call.adapter import MalformedStream, ProviderError
from stoa.services.model_call.models import MODELS, Provider
from stoa.services.model_call.openai import OpenAIAdapter


def main(arguments: list[str]) -> int:
    settings = config.settings()
    model = MODELS.get(arguments[0] if arguments else settings.preferred_model_ids[0])
    if model is None or model.provider is not Provider.OPENAI:
        print("not an OpenAI model with a ModelConfig")
        return 2
    if not settings.openai_api_key.strip():
        print("OPENAI_API_KEY is not set")
        return 2
    body = model_call._body_for(model, ask_bodies()[1])
    connection = OpenAIAdapter().connect(90)
    started = time.monotonic()
    try:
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
        print(f"FAIL {error} {getattr(error, 'message', '')}")
        return 1
    if isinstance(result, model_call.NotSent):
        print(f"FAIL not answered: {result.category}")
        return 1
    usage = result.usage
    print(f"model={usage.model} seconds={time.monotonic() - started:.1f}")
    print(f"counted={counted} input={usage.input_tokens}")
    print(f"output={usage.output_tokens} of {body['max_tokens']}, reasoning included")
    print(f"cache_read={usage.cache_read_input_tokens} cache_write={usage.cache_write_input_tokens}")
    if isinstance(result, model_call.PaidUnusable):
        print(f"FAIL paid and unusable: {result.category}")
        return 1
    print(result.tool_input)
    if usage.input_tokens > counted + model.count_headroom:
        print("FAIL the reply read more than would be reserved: raise count_headroom")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

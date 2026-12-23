"""Ask OpenAI one synthetic Ask question, as production would, and print what it cost.

Reads OPENAI_API_KEY from the environment or `.env`; the key is never printed.
No student data is sent, and Bedrock is not called. Costs a fraction of a cent.

    PYTHONPATH=src python scripts/probe_openai_model_call.py
"""

from __future__ import annotations

import sys
import time

from probe_ask_answer_request import ask_bodies

from stoa import config
from stoa.services import model_call
from stoa.services.model_call.adapter import MalformedStream, ProviderError
from stoa.services.model_call.openai import OpenAIAdapter


def main() -> int:
    settings = config.settings()
    if not settings.openai_api_key.strip():
        print("OPENAI_API_KEY is not set")
        return 2
    counted_body, sent_body = ask_bodies()
    connection = OpenAIAdapter().connect(90)
    started = time.monotonic()
    try:
        counted = connection.count(settings.openai_model_id, counted_body)
        stream = connection.stream(settings.openai_model_id, sent_body)
        result = model_call._read(
            stream.events,
            request_id=stream.request_id,
            tool_name=sent_body["tool_choice"]["name"],
            inference_profile_id=settings.openai_model_id,
            cost_class=model_call.CostClass.PROVIDER_COST_ONLY,
            deadline=started + 90,
            clock=time.monotonic,
            on_partial=None,
            correlation_id=None,
        )
    except (ProviderError, MalformedStream) as error:
        print(f"FAIL {error} {getattr(error, 'message', '')}")
        return 1
    if not isinstance(result, model_call.Answered):
        print(f"FAIL {type(result).__name__} {result.category}")
        return 1
    usage = result.usage
    reserved = counted + model_call._OPENAI_COUNT_HEADROOM
    print(f"model={usage.model} seconds={time.monotonic() - started:.1f}")
    print(f"counted={counted} input={usage.input_tokens} output={usage.output_tokens}")
    print(f"cache_read={usage.cache_read_input_tokens} cache_write={usage.cache_write_input_tokens}")
    print(result.tool_input)
    if usage.input_tokens > reserved:
        print(f"FAIL the reply read more than the {reserved} tokens that would be reserved")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())

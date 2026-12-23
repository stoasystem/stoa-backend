"""The OpenAI adapter of 模型调用: the Responses API, paid for by a monthly credit.

It speaks the same bodies and events as the Bedrock adapter, so the call reads
both the same way: `request_body` turns the body the call built into a
Responses request, and `_events` turns the Responses stream back. What has no
counterpart is left out: the cache point, for a model whose system prompt goes
in `instructions` (OpenAI caches a shared prefix by itself). What differs from model to model is not decided here but by the
model's `ModelConfig`, before the body gets here.

The credit is a monthly grant that is not topped up. Once OpenAI says it is
spent, `available` is False for `RECHECK_SECONDS` and the calls go to Bedrock;
then one call tries again, so the next grant is picked up without anyone
knowing its date. This is remembered per process: each Lambda container finds
out once, from a refusal that costs nothing.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
import json
import time
from typing import Any

import httpx

from stoa import config
from stoa.services.model_call.adapter import MalformedStream, ProviderError, Stream

BASE_URL = "https://api.openai.com/v1"
RECHECK_SECONDS = 3600

# The 429s that say the money is gone, not that the calls come too fast.
SPENT_CODES = frozenset(
    {
        "credit_balance_exhausted",
        "insufficient_quota",
        "organization_spend_limit_exceeded",
        "project_spend_limit_exceeded",
        "api_key_spend_limit_exceeded",
        "organization_usage_limit_exceeded",
    }
)

_CONNECT_TIMEOUT_SECONDS = 5
# Kept back from the time left, as the Bedrock adapter does.
_READ_MARGIN_SECONDS = 5
# A count that is slow is not worth waiting for: Bedrock can take the call.
_COUNT_TIMEOUT_SECONDS = 5
_MAX_ERROR_BYTES = 64 * 1024

_spent_until = 0.0


def available(now: Callable[[], float] = time.time) -> bool:
    """Whether a call may try OpenAI: a key is set and the credit is not known to be spent."""
    return bool(config.settings().openai_api_key.strip()) and now() >= _spent_until


def _mark_spent(now: Callable[[], float] = time.time) -> None:
    global _spent_until
    _spent_until = now() + RECHECK_SECONDS


def reset_for_test() -> None:
    global _spent_until
    _spent_until = 0.0


# ── The request ───────────────────────────────────────────────────────────────


def request_body(model_id: str, body: Mapping[str, Any]) -> dict[str, Any]:
    """The Responses request that asks what `body` asks."""
    request = {
        **_counted_fields(model_id, body),
        **(
            {}
            if _asks_for_json(body)
            else {
                "tool_choice": {"type": "function", "name": body["tool_choice"]["name"]},
                "parallel_tool_calls": False,
            }
        ),
        "max_output_tokens": body["max_tokens"],
        "store": False,
        "stream": True,
    }
    if "verbosity" in body:
        request["text"] = {**request.get("text", {}), "verbosity": body["verbosity"]}
    if body.get("system_as") == "developer_message":
        # One cache point, at the end of the part every call of its kind
        # shares, as on Bedrock: the student's own part and question are not
        # paid a cache write for.
        shared = request["input"][0]["content"][0]
        shared["prompt_cache_breakpoint"] = {"mode": "explicit"}
        request["prompt_cache_options"] = {"mode": "explicit"}
    if "temperature" in body:
        request["temperature"] = body["temperature"]
    if "reasoning_effort" in body:
        request["reasoning"] = {"effort": body["reasoning_effort"]}
    return request


def _asks_for_json(body: Mapping[str, Any]) -> bool:
    """Whether the answer comes as JSON text rather than as the tool's input."""
    return body.get("answer_format") == "json_schema"


def _counted_fields(model_id: str, body: Mapping[str, Any]) -> dict[str, Any]:
    """The part of the request that is input tokens, which is all the count takes."""
    tools = [
        {
            "type": "function",
            "name": tool["name"],
            "description": tool["description"],
            "strict": tool["strict"],
            "parameters": (
                _strict_schema(tool["input_schema"]) if tool["strict"] else tool["input_schema"]
            ),
        }
        for tool in body["tools"]
    ]
    messages = [
        {"role": message["role"], "content": _content(message["content"])}
        for message in body["messages"]
    ]
    fields: dict[str, Any] = {"model": model_id}
    if body.get("system_as") == "developer_message":
        system = [{"type": "input_text", "text": block["text"]} for block in body["system"]]
        fields["input"] = [{"role": "developer", "content": system}, *messages]
    else:
        fields["instructions"] = "".join(block["text"] for block in body["system"])
        fields["input"] = messages
    if not _asks_for_json(body):
        return {**fields, "tools": tools}
    (tool,) = tools
    schema = {"type": "json_schema", "schema": tool["parameters"]}
    schema.update({key: tool[key] for key in ("name", "description", "strict")})
    return {**fields, "text": {"format": schema}}


def _content(content: Any) -> Any:
    if isinstance(content, str):
        return content
    parts: list[dict[str, Any]] = []
    for block in content:
        source = block.get("source") or {}
        if block.get("type") == "text":
            parts.append({"type": "input_text", "text": block["text"]})
        elif block.get("type") == "image" and source.get("type") == "base64":
            parts.append(
                {
                    "type": "input_image",
                    "image_url": f"data:{source['media_type']};base64,{source['data']}",
                    "detail": "auto",
                }
            )
        else:
            raise ProviderError("UnsupportedContentBlock")
    return parts


def _strict_schema(schema: Any) -> Any:
    """`schema` with every property required, as OpenAI's strict mode wants it.

    A property the schema leaves optional may be null instead.
    """
    if isinstance(schema, list):
        return [_strict_schema(item) for item in schema]
    if not isinstance(schema, Mapping):
        return schema
    properties = schema.get("properties")
    if not isinstance(properties, Mapping):
        return {key: _strict_schema(value) for key, value in schema.items()}
    required = schema.get("required") or []
    return {
        **schema,
        "properties": {
            name: _strict_schema(value) if name in required else _nullable(_strict_schema(value))
            for name, value in properties.items()
        },
        "required": list(properties),
    }


def _nullable(schema: Mapping[str, Any]) -> dict[str, Any]:
    kind = schema.get("type")
    if isinstance(kind, list) and "null" in kind:
        return dict(schema)
    return {"anyOf": [dict(schema), {"type": "null"}]}


# ── The adapter ───────────────────────────────────────────────────────────────


class OpenAIConnection:
    def __init__(self, client: httpx.Client) -> None:
        self._client = client

    def count(self, model_id: str, body: Mapping[str, Any]) -> int:
        response = self._send(
            "/responses/input_tokens",
            _counted_fields(model_id, body),
            timeout=_COUNT_TIMEOUT_SECONDS,
        )
        try:
            raw = response.read()
        except httpx.HTTPError as error:
            raise ProviderError(type(error).__name__) from None
        finally:
            response.close()
        try:
            count = json.loads(raw).get("input_tokens")
        except (ValueError, AttributeError):
            count = None
        if type(count) is not int or count < 0:
            raise ProviderError("MalformedCountResponse", http_status=response.status_code)
        return count

    def stream(self, model_id: str, body: Mapping[str, Any]) -> Stream:
        response = self._send("/responses", request_body(model_id, body))
        return Stream(
            # The reply's usage is not read without one.
            request_id=response.headers.get("x-request-id", "").strip() or "openai-unidentified",
            events=_events(
                response, text_as=body["tool_choice"]["name"] if _asks_for_json(body) else None
            ),
        )

    def _send(
        self, path: str, payload: Mapping[str, Any], *, timeout: float | None = None
    ) -> httpx.Response:
        request = self._client.build_request(
            "POST",
            f"{BASE_URL}{path}",
            json=payload,
            timeout=self._client.timeout if timeout is None else timeout,
        )
        try:
            response = self._client.send(request, stream=True)
        except httpx.HTTPError as error:
            raise ProviderError(type(error).__name__) from None
        if response.status_code != 200:
            raise _refusal(response)
        return response


def _refusal(response: httpx.Response) -> ProviderError:
    raw = b""
    try:
        for chunk in response.iter_bytes():
            raw += chunk
            if len(raw) > _MAX_ERROR_BYTES:
                break
        payload = json.loads(raw)
    except (httpx.HTTPError, ValueError):
        payload = None
    finally:
        response.close()
    details = payload.get("error") if isinstance(payload, Mapping) else None
    return _error(
        details,
        http_status=response.status_code,
        request_id=response.headers.get("x-request-id") or None,
    )


def _error(
    details: Any, *, http_status: int | None = None, request_id: str | None = None
) -> ProviderError:
    """What OpenAI said about a failed call; a spent credit is remembered."""
    details = details if isinstance(details, Mapping) else {}
    code, kind = details.get("code"), details.get("type")
    if code in SPENT_CODES or kind in SPENT_CODES:
        _mark_spent()
    return ProviderError(
        str(code or kind or "OpenAIError"),
        http_status=http_status,
        request_id=request_id,
        # A refused key is quoted in part in the text of its refusal.
        message="" if http_status == 401 else str(details.get("message") or ""),
    )


def _payloads(response: httpx.Response) -> Iterator[Mapping[str, Any]]:
    """The JSON of each server-sent event."""
    data: list[str] = []
    for line in response.iter_lines():
        if line.startswith("data:"):
            data.append(line[5:].strip())
        elif not line and data:
            text, data = "\n".join(data), []
            if text == "[DONE]":
                return
            try:
                payload = json.loads(text)
            except ValueError:
                raise MalformedStream() from None
            if not isinstance(payload, Mapping):
                raise MalformedStream()
            yield payload


def _events(
    response: httpx.Response, *, text_as: str | None = None
) -> Iterator[Mapping[str, Any]]:
    """The stream as the events the call reads; it ends only on OpenAI's own last event.

    `text_as` names the tool whose input the reply's text is, when it was asked for as JSON.
    """
    text_index: object = None
    try:
        for payload in _payloads(response):
            kind = payload.get("type")
            if kind == "response.created":
                created = payload.get("response") or {}
                yield {
                    "type": "message_start",
                    "message": {"id": created.get("id"), "model": created.get("model")},
                }
            elif kind == "response.output_item.added":
                item = payload.get("item") or {}
                if item.get("type") == "function_call":
                    yield {
                        "type": "content_block_start",
                        "index": payload.get("output_index"),
                        "content_block": {"type": "tool_use", "name": item.get("name")},
                    }
            elif kind == "response.output_text.delta" and text_as is not None:
                if text_index is None:
                    text_index = payload.get("output_index")
                    yield {
                        "type": "content_block_start",
                        "index": text_index,
                        "content_block": {"type": "tool_use", "name": text_as},
                    }
                yield {
                    "type": "content_block_delta",
                    "index": payload.get("output_index"),
                    "delta": {
                        "type": "input_json_delta",
                        "partial_json": payload.get("delta", ""),
                    },
                }
            elif kind == "response.function_call_arguments.delta":
                yield {
                    "type": "content_block_delta",
                    "index": payload.get("output_index"),
                    "delta": {
                        "type": "input_json_delta",
                        "partial_json": payload.get("delta", ""),
                    },
                }
            elif kind in ("response.completed", "response.incomplete"):
                finished = payload.get("response") or {}
                yield {
                    "type": "message_delta",
                    # Whatever cut a reply short, its tool input is unfinished,
                    # and the call's word for that is the output limit's.
                    "delta": {
                        "stop_reason": "tool_use" if kind == "response.completed" else "max_tokens"
                    },
                    "usage": _usage(finished.get("usage")),
                }
                return
            elif kind == "response.failed":
                raise _error((payload.get("response") or {}).get("error"))
            elif kind == "error":
                raise _error(payload.get("error") or payload)
    except httpx.HTTPError as error:
        raise ProviderError(type(error).__name__) from None
    finally:
        response.close()
    raise ProviderError("StreamInterrupted")


def _usage(usage: Any) -> dict[str, Any]:
    """The usage under the names the call reads, whose input count leaves the cache out."""
    if not isinstance(usage, Mapping):
        return {}
    details = usage.get("input_tokens_details") or {}
    read = details.get("cached_tokens") or 0
    written = details.get("cache_write_tokens") or 0
    total = usage.get("input_tokens")
    if type(total) is not int or type(read) is not int or type(written) is not int:
        return {}
    return {
        "input_tokens": total - read - written,
        "cache_read_input_tokens": read,
        "cache_creation_input_tokens": written,
        "output_tokens": usage.get("output_tokens"),
        # Already in `output_tokens`; the evaluation reads how much of it this was.
        "reasoning_tokens": (usage.get("output_tokens_details") or {}).get("reasoning_tokens"),
    }


class OpenAIAdapter:
    def __init__(self, transport: httpx.BaseTransport | None = None) -> None:
        self._transport = transport

    def connect(self, remaining_seconds: float) -> OpenAIConnection:
        key = config.settings().openai_api_key.strip()
        if not key.isascii() or not key.isprintable() or " " in key:
            # It cannot be sent as a header, whose error would quote it.
            raise ProviderError("MalformedApiKey")
        return OpenAIConnection(
            httpx.Client(
                transport=self._transport,
                headers={"Authorization": f"Bearer {key}"},
                timeout=httpx.Timeout(
                    max(1.0, remaining_seconds - _READ_MARGIN_SECONDS),
                    connect=_CONNECT_TIMEOUT_SECONDS,
                ),
            )
        )


__all__ = ["OpenAIAdapter", "OpenAIConnection", "available", "request_body", "reset_for_test"]

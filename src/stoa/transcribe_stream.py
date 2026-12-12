"""Amazon Transcribe streaming over its WebSocket API, for one finished recording (#732).

boto3 has no client for Transcribe streaming (it is a bidirectional event
stream), the old `amazon-transcribe` SDK is deprecated and its successor is a
developer preview. What one recording needs is small, so it is spoken here:

1. A SigV4-presigned `wss://transcribestreaming.<region>.amazonaws.com:8443/
   stream-transcription-websocket` URL carrying the stream's parameters
   (media encoding, sample rate, the languages to tell apart).
2. The audio, as AWS event stream messages (`AudioEvent`), one binary
   WebSocket frame each, then an empty `AudioEvent` that ends the stream.
3. The service's messages back: `TranscriptEvent`s, partial and final, until it
   closes the stream, or one exception message (`BadRequestException`, ...).

`Client.start_stream_transcription` does all three and gives back the results
that stand at the end, in time order, in the shape of the service's
`TranscriptEvent` JSON (`settle`). A result is replaced by any later one whose
time span overlaps it, partial or final: while it tells the language apart the
service sends the same words again under a new `ResultId`, so keeping results
by id repeated the opening of short clips (measured 2026-12-12, #478's probe).
A stream that ends without a pause after the last words closes with that
segment still partial, and it is the whole of what was said, so it is kept. A provider error
is raised as botocore's `ClientError`, with the service's exception type as its
code, so callers handle it the way they handle any other AWS error. A
connection that fails or a stream that runs past `read_timeout` is a
`BotoCoreError`.

`stoa.aws` builds it (`Kind.TRANSCRIBE_STREAMING`), from the shared boto3
session's credentials; tests install a double there instead.

Nothing here logs or keeps the audio, and no error raised carries text of the
service's, which could quote what it was sent.
"""

from __future__ import annotations

import json
import struct
import time
import zlib
from collections.abc import Callable, Iterator, Sequence
from typing import Any, Final
from urllib.parse import urlencode

from botocore.auth import SigV4QueryAuth
from botocore.awsrequest import AWSRequest
from botocore.config import Config
from botocore.eventstream import EventStreamBuffer
from botocore.exceptions import (
    ClientError,
    EndpointConnectionError,
    NoCredentialsError,
    ReadTimeoutError,
)
from websockets.exceptions import (
    ConnectionClosed,
    ConnectionClosedOK,
    InvalidHandshake,
    InvalidStatus,
)
from websockets.sync.client import connect as ws_connect

OPERATION: Final = "StartStreamTranscriptionWebSocket"
_PATH: Final = "/stream-transcription-websocket"
_PORT: Final = 8443
# The longest a presigned URL may live; it is used within the second it is made.
_EXPIRES: Final = 300

# Opens a WebSocket: (url, open_timeout) -> a connection with send, recv(timeout), close.
Connect = Callable[[str, float], Any]


def _connect(url: str, open_timeout: float) -> Any:
    return ws_connect(
        url,
        open_timeout=open_timeout,
        close_timeout=1,
        compression=None,
        proxy=None,
        max_size=None,
        user_agent_header=None,
        # The service does not answer pings while it works through the audio;
        # left on, the client's keepalive drops a long stream (measured 2026-12-12).
        ping_interval=None,
    )


# ── Event stream encoding ────────────────────────────────────────────────────

_STRING: Final = 7


def _header(name: str, value: str) -> bytes:
    raw_name, raw_value = name.encode(), value.encode()
    return (
        struct.pack(">B", len(raw_name))
        + raw_name
        + struct.pack(">BH", _STRING, len(raw_value))
        + raw_value
    )


_AUDIO_HEADERS: Final = (
    _header(":content-type", "application/octet-stream")
    + _header(":event-type", "AudioEvent")
    + _header(":message-type", "event")
)


def audio_event(chunk: bytes) -> bytes:
    """One `AudioEvent` message carrying `chunk`; an empty one ends the stream."""
    total = 12 + len(_AUDIO_HEADERS) + len(chunk) + 4
    prelude = struct.pack(">II", total, len(_AUDIO_HEADERS))
    head = prelude + struct.pack(">I", zlib.crc32(prelude))
    message = head + _AUDIO_HEADERS + chunk
    return message + struct.pack(">I", zlib.crc32(message))


def chunks(audio: bytes, chunk_bytes: int) -> Iterator[bytes]:
    for start in range(0, len(audio), chunk_bytes):
        yield audio[start : start + chunk_bytes]


# ── The client ───────────────────────────────────────────────────────────────


def _endpoint(region: str) -> str:
    return f"https://transcribestreaming.{region}.amazonaws.com:{_PORT}{_PATH}"


def _error(code: str, request_id: str = "") -> ClientError:
    response: Any = {"Error": {"Code": code, "Message": ""}, "ResponseMetadata": {"RequestId": request_id}}
    return ClientError(response, OPERATION)


# A handshake turned down before the stream starts names no exception type when
# the service leaves out `x-amzn-ErrorType`; its status says which one it is.
_STATUS_CODES: Final = {
    400: "BadRequestException",
    403: "AccessDeniedException",
    429: "LimitExceededException",
    500: "InternalFailureException",
    503: "ServiceUnavailableException",
}


def _handshake_error(exc: InvalidStatus) -> ClientError:
    response = exc.response
    headers = response.headers
    named = str(headers.get("x-amzn-ErrorType") or "").split(":", 1)[0].strip()
    code = named or _STATUS_CODES.get(response.status_code, f"Http{response.status_code}")
    return _error(code, str(headers.get("x-amzn-RequestId") or ""))


class Client:
    """Transcribe streaming in one region, signed with the given boto3 session's credentials."""

    def __init__(
        self,
        session: Any,
        region: str,
        config: Config | None = None,
        *,
        connect: Connect = _connect,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.session = session
        self.region = region
        self.connect_timeout = float(getattr(config, "connect_timeout", None) or 2)
        # The whole stream's limit, from the first byte sent to the last result.
        self.read_timeout = float(getattr(config, "read_timeout", None) or 20)
        self._connect = connect
        self._clock = clock

    def presigned_url(self, params: dict[str, str]) -> str:
        credentials = self.session.get_credentials()
        if credentials is None:
            raise NoCredentialsError()
        frozen = credentials.get_frozen_credentials()
        request = AWSRequest(method="GET", url=f"{_endpoint(self.region)}?{urlencode(params)}")
        SigV4QueryAuth(frozen, "transcribe", self.region, expires=_EXPIRES).add_auth(request)
        return "wss://" + str(request.url).removeprefix("https://")

    def start_stream_transcription(
        self,
        *,
        audio: bytes,
        media_encoding: str,
        media_sample_rate_hertz: int,
        language_options: Sequence[str],
        chunk_bytes: int,
    ) -> dict[str, Any]:
        """Stream `audio` and return `{"Results": [results], "ResponseMetadata": ...}`.

        The language is told apart among `language_options` (one dialect per
        language, at least two), as `IdentifyLanguage` does.
        """
        params = {
            "media-encoding": media_encoding,
            "sample-rate": str(media_sample_rate_hertz),
            "identify-language": "true",
            "language-options": ",".join(language_options),
        }
        url = self.presigned_url(params)
        endpoint = _endpoint(self.region)
        deadline = self._clock() + self.read_timeout
        try:
            connection = self._connect(url, self.connect_timeout)
        except InvalidStatus as exc:
            raise _handshake_error(exc) from None
        except (OSError, InvalidHandshake, TimeoutError):
            raise EndpointConnectionError(endpoint_url=endpoint) from None
        request_id = ""
        response = getattr(connection, "response", None)
        if response is not None:
            request_id = str(response.headers.get("x-amzn-RequestId") or "")
        try:
            self._send(connection, audio, chunk_bytes)
            results = self._receive(connection, deadline, endpoint, request_id)
        finally:
            connection.close()
        return {"Results": results, "ResponseMetadata": {"RequestId": request_id}}

    def _send(self, connection: Any, audio: bytes, chunk_bytes: int) -> None:
        try:
            for chunk in chunks(audio, chunk_bytes):
                connection.send(audio_event(chunk))
            connection.send(audio_event(b""))
        except ConnectionClosed:
            # The service ended the stream early; why is in what it sent before.
            pass

    def _receive(
        self, connection: Any, deadline: float, endpoint: str, request_id: str
    ) -> list[dict[str, Any]]:
        buffer = EventStreamBuffer()
        results: list[dict[str, Any]] = []
        while True:
            remaining = deadline - self._clock()
            if remaining <= 0:
                raise ReadTimeoutError(endpoint_url=endpoint)
            try:
                frame = connection.recv(timeout=remaining)
            except TimeoutError:
                raise ReadTimeoutError(endpoint_url=endpoint) from None
            except ConnectionClosedOK:
                # The service closes the stream once the last result is sent.
                return results
            except ConnectionClosed:
                raise EndpointConnectionError(endpoint_url=endpoint) from None
            if isinstance(frame, str):
                frame = frame.encode()
            buffer.add_data(frame)
            messages: Iterator[Any] = iter(buffer)
            for message in messages:
                headers = message.headers
                if headers.get(":message-type") == "exception":
                    raise _error(str(headers.get(":exception-type") or "unknown"), request_id)
                if headers.get(":event-type") != "TranscriptEvent":
                    continue
                payload = json.loads(message.payload or b"{}")
                for result in payload.get("Transcript", {}).get("Results", []) or []:
                    if isinstance(result, dict):
                        results = settle(results, result)


def _span(result: dict[str, Any]) -> tuple[float, float] | None:
    try:
        return float(result["StartTime"]), float(result["EndTime"])
    except (KeyError, TypeError, ValueError):
        return None


def settle(results: list[dict[str, Any]], new: dict[str, Any]) -> list[dict[str, Any]]:
    """`results` with `new` in its place: every earlier result it overlaps in time goes.

    Without times, a result with the same `ResultId` is the one replaced.
    """
    span = _span(new)

    def replaced(old: dict[str, Any]) -> bool:
        if old.get("ResultId") is not None and old.get("ResultId") == new.get("ResultId"):
            return True
        other = _span(old)
        if span is None or other is None:
            return False
        return other[0] < span[1] and span[0] < other[1] or other[0] >= span[0]

    kept = [old for old in results if not replaced(old)]
    kept.append(new)
    kept.sort(key=lambda result: (_span(result) or (float("inf"), 0.0))[0])
    return kept

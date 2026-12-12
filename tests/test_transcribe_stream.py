"""#732: Transcribe streaming's WebSocket protocol, spoken by `stoa.transcribe_stream`.

No network: the connection is a double that reads what the client sends with
botocore's own event stream decoder and answers with messages framed the way the
service frames them. What these pin down: the presigned URL (host, port, region,
the stream's parameters, a signature), the audio as `AudioEvent` messages ending
with an empty one, the final results kept and partial ones dropped, and every
way it can go wrong becoming a `ClientError` with the service's exception type
or a `BotoCoreError`.
"""

from __future__ import annotations

import json
import struct
import zlib
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
from botocore.credentials import Credentials
from botocore.eventstream import EventStreamBuffer
from botocore.exceptions import (
    ClientError,
    EndpointConnectionError,
    NoCredentialsError,
    ReadTimeoutError,
)
from websockets.datastructures import Headers
from websockets.exceptions import ConnectionClosedError, ConnectionClosedOK, InvalidStatus
from websockets.frames import Close
from websockets.http11 import Response

from stoa import transcribe_stream

AUDIO = bytes(range(256)) * 25  # 6,400 bytes: two 3,200-byte chunks
REQUEST = {
    "audio": AUDIO,
    "media_encoding": "pcm",
    "media_sample_rate_hertz": 16_000,
    "language_options": ["de-CH", "fr-FR", "it-IT", "en-GB"],
    "chunk_bytes": 3_200,
}


class _Session:
    def __init__(self, credentials: Credentials | None) -> None:
        self.credentials = credentials

    def get_credentials(self) -> Credentials | None:
        return self.credentials


def _message(headers: dict[str, str], payload: bytes = b"") -> bytes:
    """A message as the service frames it."""
    encoded = b"".join(transcribe_stream._header(name, value) for name, value in headers.items())
    prelude = struct.pack(">II", 12 + len(encoded) + len(payload) + 4, len(encoded))
    body = prelude + struct.pack(">I", zlib.crc32(prelude)) + encoded + payload
    return body + struct.pack(">I", zlib.crc32(body))


def transcript_event(*results: dict[str, Any]) -> bytes:
    payload = json.dumps({"Transcript": {"Results": list(results)}}).encode()
    return _message(
        {
            ":content-type": "application/json",
            ":event-type": "TranscriptEvent",
            ":message-type": "event",
        },
        payload,
    )


def exception_event(kind: str) -> bytes:
    return _message(
        {
            ":content-type": "application/json",
            ":exception-type": kind,
            ":message-type": "exception",
        },
        json.dumps({"Message": "Your stream is SECRET-AUDIO-TEXT"}).encode(),
    )


def _result(
    text: str, *, partial: bool, result_id: str = "r", span: tuple[float, float] | None = None
) -> dict[str, Any]:
    timed = {"StartTime": span[0], "EndTime": span[1]} if span else {}
    return {
        **timed,
        "ResultId": result_id,
        "IsPartial": partial,
        "LanguageCode": "fr-FR",
        "Alternatives": [{"Transcript": text, "Items": []}],
    }


_CLOSED_OK = ConnectionClosedOK(Close(1000, ""), Close(1000, ""), True)


class FakeConnection:
    """The service's end of the WebSocket: answers once the stream has ended."""

    def __init__(self, *answers: Any, request_id: str = "stream-request-1") -> None:
        self.answers = list(answers)
        self.sent: list[bytes] = []
        self.closed = False
        self.response = Response(101, "Switching Protocols", Headers({"x-amzn-RequestId": request_id}))
        self.timeouts: list[float | None] = []

    def send(self, frame: bytes) -> None:
        self.sent.append(frame)

    def recv(self, timeout: float | None = None) -> bytes:
        self.timeouts.append(timeout)
        if not self.answers:
            raise _CLOSED_OK
        answer = self.answers.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return answer

    def close(self) -> None:
        self.closed = True

    def events(self) -> list[Any]:
        buffer = EventStreamBuffer()
        for frame in self.sent:
            buffer.add_data(frame)
        return list(buffer)


def _client(connection: Any, *, urls: list[str] | None = None, **kwargs: Any):
    def connect(url: str, open_timeout: float) -> Any:
        if urls is not None:
            urls.append(url)
        if isinstance(connection, BaseException):
            raise connection
        return connection

    session = _Session(Credentials("AKIDTEST", "secret", "session-token"))
    return transcribe_stream.Client(session, "eu-central-2", connect=connect, **kwargs)


# ── The URL ──────────────────────────────────────────────────────────────────


def test_the_url_is_presigned_for_zurich_with_the_streams_parameters() -> None:
    urls: list[str] = []
    _client(FakeConnection(), urls=urls).start_stream_transcription(**REQUEST)

    [url] = urls
    parts = urlsplit(url)
    assert (parts.scheme, parts.hostname, parts.port, parts.path) == (
        "wss",
        "transcribestreaming.eu-central-2.amazonaws.com",
        8443,
        "/stream-transcription-websocket",
    )
    query = {name: values[0] for name, values in parse_qs(parts.query).items()}
    assert query["media-encoding"] == "pcm"
    assert query["sample-rate"] == "16000"
    assert query["identify-language"] == "true"
    assert query["language-options"] == "de-CH,fr-FR,it-IT,en-GB"
    assert "language-code" not in query  # the two cannot be combined
    assert query["X-Amz-Algorithm"] == "AWS4-HMAC-SHA256"
    assert query["X-Amz-Credential"].startswith("AKIDTEST/")
    assert query["X-Amz-Credential"].endswith("/eu-central-2/transcribe/aws4_request")
    assert query["X-Amz-Expires"] == "300"
    assert query["X-Amz-Security-Token"] == "session-token"
    assert len(query["X-Amz-Signature"]) == 64
    # The audio is in the stream, never the URL.
    assert "audio" not in url


def test_without_credentials_nothing_is_connected() -> None:
    urls: list[str] = []
    client = transcribe_stream.Client(
        _Session(None), "eu-central-2", connect=lambda url, timeout: urls.append(url)
    )
    with pytest.raises(NoCredentialsError):
        client.start_stream_transcription(**REQUEST)
    assert urls == []


# ── The stream ───────────────────────────────────────────────────────────────


def test_the_audio_goes_as_audio_events_in_chunks_then_an_empty_one() -> None:
    connection = FakeConnection()
    _client(connection).start_stream_transcription(**REQUEST)

    events = connection.events()
    assert [event.payload for event in events] == [AUDIO[:3_200], AUDIO[3_200:], b""]
    for event in events:
        assert event.headers == {
            ":content-type": "application/octet-stream",
            ":event-type": "AudioEvent",
            ":message-type": "event",
        }
    assert connection.closed


def test_each_results_last_version_is_kept_in_order() -> None:
    connection = FakeConnection(
        transcript_event(_result("Comment", partial=True, result_id="a")),
        transcript_event(_result("Comment calculer", partial=False, result_id="a")),
        transcript_event(),
        transcript_event(_result("trois fois", partial=True, result_id="b")),
        transcript_event(_result("trois fois quatre ?", partial=False, result_id="b")),
    )
    response = _client(connection).start_stream_transcription(**REQUEST)

    assert [r["Alternatives"][0]["Transcript"] for r in response["Results"]] == [
        "Comment calculer",
        "trois fois quatre ?",
    ]
    assert response["ResponseMetadata"] == {"RequestId": "stream-request-1"}


def test_a_stream_that_ends_on_a_partial_result_keeps_its_last_version() -> None:
    """Measured 2026-12-12: a clip without a pause at the end never gets its final result."""
    connection = FakeConnection(
        transcript_event(_result("How do I", partial=True, result_id="a")),
        transcript_event(_result("How do I calculate 3 x 4?", partial=True, result_id="a")),
        transcript_event(),
    )
    response = _client(connection).start_stream_transcription(**REQUEST)

    assert [r["Alternatives"][0]["Transcript"] for r in response["Results"]] == [
        "How do I calculate 3 x 4?"
    ]


def test_words_sent_again_under_a_new_id_replace_what_they_overlap() -> None:
    """#478's probe, 2026-12-12: the opening came back three times on a 4-second clip."""
    connection = FakeConnection(
        transcript_event(
            _result("Ich verstehe die Bruchrechnung nicht.", partial=False, result_id="a", span=(0.1, 2.0))
        ),
        transcript_event(
            _result("Ich verstehe die Bruchrechnung nicht. Wie kür", partial=True, result_id="b", span=(0.1, 2.9))
        ),
        transcript_event(
            _result(
                "Ich verstehe die Bruchrechnung nicht. Wie kürze ich einen Bruch?",
                partial=False,
                result_id="c",
                span=(0.1, 4.0),
            )
        ),
    )
    response = _client(connection).start_stream_transcription(**REQUEST)

    assert [r["Alternatives"][0]["Transcript"] for r in response["Results"]] == [
        "Ich verstehe die Bruchrechnung nicht. Wie kürze ich einen Bruch?"
    ]


def test_results_that_follow_each_other_in_time_are_all_kept_in_order() -> None:
    connection = FakeConnection(
        transcript_event(_result("Erster Satz.", partial=False, result_id="a", span=(0.0, 2.0))),
        transcript_event(_result("Zweiter", partial=True, result_id="b", span=(2.5, 3.0))),
        transcript_event(_result("Zweiter Satz.", partial=False, result_id="b", span=(2.5, 4.0))),
        transcript_event(_result("Dritter", partial=True, result_id="c", span=(4.5, 5.0))),
    )
    response = _client(connection).start_stream_transcription(**REQUEST)

    assert [r["Alternatives"][0]["Transcript"] for r in response["Results"]] == [
        "Erster Satz.",
        "Zweiter Satz.",
        "Dritter",
    ]


def test_two_messages_in_one_frame_and_one_message_over_two_are_both_read() -> None:
    first = transcript_event(_result("eins", partial=False, result_id="1"))
    second = transcript_event(_result("zwei", partial=False, result_id="2"))
    joined = first + second
    connection = FakeConnection(joined[:10], joined[10:])
    response = _client(connection).start_stream_transcription(**REQUEST)

    assert [r["Alternatives"][0]["Transcript"] for r in response["Results"]] == ["eins", "zwei"]


# ── What goes wrong ──────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "kind",
    ["BadRequestException", "LimitExceededException", "InternalFailureException"],
)
def test_an_exception_message_is_a_client_error_with_its_type_and_no_text(kind: str) -> None:
    connection = FakeConnection(exception_event(kind), request_id="req-9")
    with pytest.raises(ClientError) as raised:
        _client(connection).start_stream_transcription(**REQUEST)

    assert raised.value.response["Error"]["Code"] == kind
    assert raised.value.response["ResponseMetadata"]["RequestId"] == "req-9"
    assert "SECRET-AUDIO-TEXT" not in str(raised.value)
    assert connection.closed


def test_a_stream_closed_while_sending_still_reads_why() -> None:
    class ClosesEarly(FakeConnection):
        def send(self, frame: bytes) -> None:
            raise ConnectionClosedError(Close(1011, ""), None)

    connection = ClosesEarly(exception_event("BadRequestException"))
    with pytest.raises(ClientError) as raised:
        _client(connection).start_stream_transcription(**REQUEST)
    assert raised.value.response["Error"]["Code"] == "BadRequestException"


@pytest.mark.parametrize(
    ("status", "headers", "code"),
    [
        (403, {}, "AccessDeniedException"),
        (400, {}, "BadRequestException"),
        (429, {}, "LimitExceededException"),
        (503, {}, "ServiceUnavailableException"),
        (418, {}, "Http418"),
        (403, {"x-amzn-ErrorType": "UnrecognizedClientException:http://internal"}, "UnrecognizedClientException"),
    ],
)
def test_a_refused_handshake_is_a_client_error(
    status: int, headers: dict[str, str], code: str
) -> None:
    refused = InvalidStatus(
        Response(status, "No", Headers({**headers, "x-amzn-RequestId": "hs-1"}), b"SECRET")
    )
    with pytest.raises(ClientError) as raised:
        _client(refused).start_stream_transcription(**REQUEST)

    assert raised.value.response["Error"]["Code"] == code
    assert raised.value.response["ResponseMetadata"]["RequestId"] == "hs-1"
    assert "SECRET" not in str(raised.value)


@pytest.mark.parametrize("failure", [OSError("unreachable"), TimeoutError()])
def test_a_connection_that_cannot_open_is_an_endpoint_error(failure: Exception) -> None:
    with pytest.raises(EndpointConnectionError):
        _client(failure).start_stream_transcription(**REQUEST)


def test_a_connection_that_breaks_is_an_endpoint_error() -> None:
    connection = FakeConnection(ConnectionClosedError(Close(1011, ""), None))
    with pytest.raises(EndpointConnectionError):
        _client(connection).start_stream_transcription(**REQUEST)
    assert connection.closed


def test_the_whole_stream_has_one_deadline() -> None:
    now = [100.0]

    class Slow(FakeConnection):
        def recv(self, timeout: float | None = None) -> bytes:
            self.timeouts.append(timeout)
            now[0] += 15  # every answer takes 15 s
            return transcript_event(_result("langsam", partial=True))

    connection = Slow()
    client = _client(connection, clock=lambda: now[0])
    client.read_timeout = 20
    with pytest.raises(ReadTimeoutError):
        client.start_stream_transcription(**REQUEST)

    assert connection.timeouts == [20, 5]
    assert connection.closed


def test_a_recv_that_times_out_is_a_read_timeout() -> None:
    connection = FakeConnection(TimeoutError())
    with pytest.raises(ReadTimeoutError):
        _client(connection).start_stream_transcription(**REQUEST)


# ── Encoding ─────────────────────────────────────────────────────────────────


def test_an_audio_event_is_what_botocores_decoder_reads_back() -> None:
    buffer = EventStreamBuffer()
    buffer.add_data(transcribe_stream.audio_event(b"\x01\x02\x03"))
    [message] = list(buffer)
    assert message.payload == b"\x01\x02\x03"
    assert message.headers[":event-type"] == "AudioEvent"

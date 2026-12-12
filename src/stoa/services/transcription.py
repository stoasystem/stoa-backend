"""Speech to text for a voice question: one interface, two implementations (#477, #732).

`Transcriber` is the seam: it takes a recording and its container and gives back
what was said, in the language it was said in. Changing the model or who runs it
changes this file and nothing that calls it. `build()` gives the one the
settings name (`voice_transcriber`).

`VoxtralTranscriber` asks Mistral's Voxtral Small on Bedrock, through Converse,
in the one region it is called in (`voice_transcription_region`, Ireland). What
it sends is fixed by ADR-010: the recording as an `audio` block and the
transcription prompt, nothing else - no student, no conversation, no system
prompt naming either. `request()` builds exactly that, and the tests read it.
Voxtral reaches end of life on 2027-03-30.

`TranscribeTranscriber` replaces it (#732): Amazon Transcribe streaming in
Zurich (`transcribe_streaming_region`), which only transcribes, so there is no
prompt to send. It is sent the recording's samples and the stream's settings
(16 kHz PCM, the languages to tell apart), nothing else; `stream_request()`
builds exactly that.

The recording lives only in this call. It is not logged: a failure is logged by
the provider's error code and request id alone, and the exception raised carries
no text of the provider's, which could quote what it was sent.
"""

from __future__ import annotations

from typing import Any, Final, Protocol

from botocore.exceptions import BotoCoreError, ClientError

from stoa import aws, config, log_facts
from stoa.services import voice_audio
from stoa.services.voice_audio import Container

logger = log_facts.get_logger(__name__)

# Without "do not translate" Voxtral answers a French question in English
# (#469, measured 2026-11-16). It must not answer the question either: Voxtral
# Mini did, which is why Small is used.
PROMPT: Final = (
    "Transcribe this recording exactly as it is spoken, in the language it is "
    "spoken in. Do not translate it. Do not answer, explain, summarise or correct "
    "it. Reply with the transcription only."
)
MAX_TOKENS: Final = 1024


class TranscriptionFailed(RuntimeError):
    """The transcriber did not give a transcription; nothing about the recording is in it.

    `refused` is set when the provider turned the request down (the model not
    taking audio or not this container, or not letting this account call it)
    rather than failing to answer: the case #478 alarms on.
    """

    def __init__(self, reason: str, *, refused: bool = False) -> None:
        super().__init__(reason)
        self.reason = reason
        self.refused = refused


class Transcriber(Protocol):
    def transcribe(self, audio: bytes, container: Container) -> str:
        """What was said, as text in the spoken language. Raises `TranscriptionFailed`."""
        ...


# Bedrock turning the request down, as opposed to failing to answer it: every
# voice question will fail the same way until someone changes something, so
# each one is logged as refused and pages (#478). Measured on the account
# 2026-11-20: a container the model does not take ("doesn't support the audio
# format ... mp3, wav"), a model that takes no audio, and a model id that is not
# (or no longer) there are all `ValidationException`; a model the account may
# not call is `AccessDeniedException`. Throttling and timeouts heal on their own.
_REFUSALS: Final = frozenset({"ValidationException", "AccessDeniedException"})

# The same split for Transcribe streaming (#732), from its API reference: a
# stream it will not take (encoding, sample rate, a language it does not
# know) is `BadRequestException`, a role that may not call it is
# `AccessDeniedException`. `LimitExceededException` (too many streams at once),
# `InternalFailureException` and `ServiceUnavailableException` heal on their own.
_STREAM_REFUSALS: Final = frozenset({"BadRequestException", "AccessDeniedException"})


def request(audio: bytes, container: Container, *, model_id: str) -> dict[str, Any]:
    """The whole Converse request for one recording: the audio and the prompt, nothing more."""
    return {
        "modelId": model_id,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"audio": {"format": container.value, "source": {"bytes": audio}}},
                    {"text": PROMPT},
                ],
            }
        ],
        "inferenceConfig": {"maxTokens": MAX_TOKENS, "temperature": 0},
    }


def _text(response: Any) -> str:
    try:
        content = response["output"]["message"]["content"]
    except (KeyError, TypeError) as exc:
        raise TranscriptionFailed("response without a message") from exc
    if not isinstance(content, list):
        raise TranscriptionFailed("response without content")
    return "".join(
        block["text"] for block in content if isinstance(block, dict) and isinstance(block.get("text"), str)
    ).strip()


def _client_error(
    exc: ClientError, refusals: frozenset[str], *, model_id: str, container: Container
) -> TranscriptionFailed:
    """Log a provider error by its code and request id alone, and say whether it refused."""
    error = exc.response.get("Error", {}) if isinstance(exc.response, dict) else {}
    code = str(error.get("Code") or "unknown")
    metadata = exc.response.get("ResponseMetadata", {}) if isinstance(exc.response, dict) else {}
    refused = code in refusals
    logger.warning(
        "voice transcription %s",
        "refused" if refused else "failed",
        extra={
            "event": "voice_transcription_refused" if refused else "voice_transcription_failed",
            "provider_error_code": code,
            "provider_request_id": str(metadata.get("RequestId") or ""),
            "model_id": model_id,
            "audio_format": container.value,
        },
    )
    return TranscriptionFailed(code, refused=refused)


def _connection_error(
    exc: BotoCoreError, *, model_id: str, container: Container
) -> TranscriptionFailed:
    logger.warning(
        "voice transcription failed",
        extra={
            "event": "voice_transcription_failed",
            "provider_error_code": type(exc).__name__,
            "model_id": model_id,
            "audio_format": container.value,
        },
    )
    return TranscriptionFailed(type(exc).__name__)


class VoxtralTranscriber:
    """Voxtral Small on Bedrock Converse, in the voice transcription region."""

    def __init__(self, *, model_id: str | None = None) -> None:
        self.model_id = model_id or config.settings().voice_transcription_model_id

    def transcribe(self, audio: bytes, container: Container) -> str:
        client = aws.client(aws.Kind.VOICE_TRANSCRIPTION)
        try:
            response = client.converse(**request(audio, container, model_id=self.model_id))
        except ClientError as exc:
            raise _client_error(
                exc, _REFUSALS, model_id=self.model_id, container=container
            ) from None
        except BotoCoreError as exc:
            raise _connection_error(exc, model_id=self.model_id, container=container) from None
        return _text(response)


# What the logs name Transcribe streaming as, where they name Voxtral's model id.
TRANSCRIBE_MODEL_ID: Final = "amazon-transcribe-streaming"


# The service asks for chunks of 50-200 ms; 100 ms of 16 kHz mono is 3,200 bytes.
STREAM_CHUNK_SECONDS: Final = 0.1


def stream_request(audio: bytes, container: Container, *, languages: tuple[str, ...]) -> dict[str, Any]:
    """The whole stream for one recording: its samples and how to read them, nothing more."""
    return {
        "audio": voice_audio.pcm(audio),
        "media_encoding": "pcm",
        "media_sample_rate_hertz": voice_audio.SAMPLE_RATE,
        "language_options": list(languages),
        "chunk_bytes": round(voice_audio.BYTES_PER_SECOND * STREAM_CHUNK_SECONDS),
    }


def _stream_text(response: Any) -> str:
    """The final results' best alternatives, in order, joined by a space."""
    try:
        results = response["Results"]
    except (KeyError, TypeError) as exc:
        raise TranscriptionFailed("response without results") from exc
    if not isinstance(results, list):
        raise TranscriptionFailed("response without results")
    parts: list[str] = []
    for result in results:
        alternatives = result.get("Alternatives") if isinstance(result, dict) else None
        if not isinstance(alternatives, list) or not alternatives:
            continue
        best = alternatives[0]
        if isinstance(best, dict) and isinstance(best.get("Transcript"), str):
            parts.append(best["Transcript"].strip())
    return " ".join(part for part in parts if part)


class TranscribeTranscriber:
    """Amazon Transcribe streaming, in the transcribe streaming region (#732)."""

    model_id = TRANSCRIBE_MODEL_ID

    def __init__(self, *, languages: tuple[str, ...] | None = None) -> None:
        self.languages = tuple(languages or config.settings().transcribe_streaming_languages)

    def transcribe(self, audio: bytes, container: Container) -> str:
        client = aws.client(aws.Kind.TRANSCRIBE_STREAMING)
        try:
            response = client.start_stream_transcription(
                **stream_request(audio, container, languages=self.languages)
            )
        except ClientError as exc:
            raise _client_error(
                exc, _STREAM_REFUSALS, model_id=self.model_id, container=container
            ) from None
        except BotoCoreError as exc:
            raise _connection_error(exc, model_id=self.model_id, container=container) from None
        return _stream_text(response)


def build(name: str | None = None) -> Transcriber:
    """The transcriber `name` says, or the one the settings name (`voice_transcriber`)."""
    chosen = name or config.settings().voice_transcriber
    if chosen == "transcribe":
        return TranscribeTranscriber()
    if chosen == "voxtral":
        return VoxtralTranscriber()
    raise ValueError(f"no transcriber {chosen!r}")

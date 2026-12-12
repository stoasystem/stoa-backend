"""The voice transcription's Transcribe streaming double (#732).

`TranscribeTranscriber` asks `aws.client(Kind.TRANSCRIBE_STREAMING)`; tests install
`FakeTranscribeStream` there with `stoa.aws.install`. The WebSocket protocol under
the real client is tested on its own, in `tests/test_transcribe_stream.py`.
"""

from __future__ import annotations

from typing import Any


def results(*transcripts: str, language: str = "de-CH") -> list[dict[str, Any]]:
    """Final results as the service sends them, one per transcript."""
    return [
        {
            "ResultId": f"result-{index}",
            "IsPartial": False,
            "LanguageCode": language,
            "Alternatives": [{"Transcript": transcript, "Items": []}],
        }
        for index, transcript in enumerate(transcripts)
    ]


class FakeTranscribeStream:
    """`stoa.transcribe_stream.Client`, as `aws.client` hands it out.

    `start_stream_transcription` records every request it is sent, whole, and
    answers with the next of `outcomes`: a string is the one final result's
    transcript, a list is the results themselves, an exception is raised from
    the call. With none left it answers `transcript`.
    """

    def __init__(self, *outcomes: Any, transcript: str = "Wie rechne ich 3 mal 4?") -> None:
        self.outcomes: list[Any] = list(outcomes)
        self.transcript = transcript
        self.requests: list[dict[str, Any]] = []

    def start_stream_transcription(self, **request: Any) -> dict[str, Any]:
        self.requests.append(request)
        outcome = self.outcomes.pop(0) if self.outcomes else self.transcript
        if isinstance(outcome, BaseException):
            raise outcome
        found = results(outcome) if isinstance(outcome, str) else outcome
        return {
            "Results": found,
            "ResponseMetadata": {"RequestId": f"stream-{len(self.requests)}"},
        }

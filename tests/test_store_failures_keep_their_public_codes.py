"""What a student is told when the question's or the session's own rows fail (#658).

Written against the code as it was while the question's store and the learning
session reported their failures with the attachment repository's conflict, and
kept unchanged when each took to raising its own: the public code and the HTTP
status of every failure are the same.

No test here names the exception a store raises. Each failure is taken through
the boundary production takes it through (`_conversation_repository_call` for a
question, `_gateway_call` for an upload, the route itself for a new
conversation) and judged by what comes out of it.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest
from botocore.exceptions import ClientError

from fakes.admission import seed_period_active
from fakes.ask_question import _actor, _client, _message_command
from fakes.ask_question import table as table  # noqa: F401 - the fixture
from fakes.dynamodb import FakeTable, transaction_canceled
from stoa.db import table as db_table
from stoa.security.attachment_errors import AttachmentDecisionError
from stoa.services import attachment_service, learning_session
from stoa.services.ask_question import _replay
from stoa.services.ask_question import _store as ask_question_store

UNAVAILABLE = ("upload_service_unavailable", 503)
CONFLICT = ("upload_not_found", 404)


def _provider_error(code: str, operation: str = "UpdateItem") -> ClientError:
    return ClientError({"Error": {"Code": code, "Message": "store-private-canary"}}, operation)


def _answered(answer: Any, request: dict[str, Any]) -> Any:
    if callable(answer):
        answer = answer(request)
    if isinstance(answer, BaseException):
        raise answer
    return answer


class _Store:
    """A table that answers each kind of call as scripted: a value, or an error to raise."""

    def __init__(self, *, get: Any = None, update: Any = None, transact: Any = None) -> None:
        self._get = {} if get is None else get
        self._update = update
        self._transact = transact

    def get_item(self, **request: Any) -> Any:
        return _answered(self._get, request)

    def update_item(self, **request: Any) -> Any:
        return _answered(self._update, request)

    def transact_write_items(self, **request: Any) -> Any:
        return _answered(self._transact, request)


def _question_boundary(operation: Callable[[], object]) -> tuple[str, int]:
    """What the student is told when `operation` fails inside a question's request."""
    with pytest.raises(AttachmentDecisionError) as refused:
        _replay._conversation_repository_call(operation)
    assert "private-canary" not in str(refused.value)
    return refused.value.code.value, refused.value.status_code


def _upload_boundary(operation: Callable[[], object]) -> tuple[str, int]:
    """What the student is told when `operation` fails inside an upload's request."""
    with pytest.raises(AttachmentDecisionError) as refused:
        attachment_service._gateway_call(operation)
    return refused.value.code.value, refused.value.status_code


@pytest.fixture
def _no_pause(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(db_table, "_sleep", lambda _seconds: None)


# ── The question's command row ────────────────────────────────────────────────

_COMMAND = {"conversation_id": "conv-1", "idempotency_key": "message-key"}
_OWNED = {**_COMMAND, "owner_id": "student-1"}
_LEASED = {**_OWNED, "lease_owner": "lease-1"}


def _counter_read(answer: Any) -> Callable[[dict[str, Any]], Any]:
    """No command yet; the chat quota counter is read as `answer`."""

    def get(request: dict[str, Any]) -> Any:
        if str(request["Key"]["SK"]).startswith("MESSAGE_COMMAND#"):
            return {}
        return answer

    return get


def _claim(table: object) -> object:  # noqa: F811 - a table double, not the fixture
    return ask_question_store.claim_message_command_and_quota(
        command=_message_command(),
        owner_id="student-1",
        quota_period="2026-07-17",
        limit=8,
        expires_at=1784505599,
        table=table,
    )


def _record_context(table: object) -> object:  # noqa: F811
    return ask_question_store.record_message_generation_context(
        **_OWNED, context={"language": "de"}, table=table
    )


def _reject(table: object) -> object:  # noqa: F811
    return ask_question_store.reject_message_command_and_compensate(
        **_OWNED,
        fingerprint="f" * 64,
        error_code="upload_not_found",
        now_iso="2026-07-18T00:00:01+00:00",
        table=table,
    )


_QUESTION_FAILURES: dict[str, tuple[Callable[[], object], tuple[str, int]]] = {
    # Reading the command.
    "command_read_has_no_entry": (
        lambda: ask_question_store.get_message_command(**_COMMAND, table=object()),
        UNAVAILABLE,
    ),
    "command_read_is_not_an_answer": (
        lambda: ask_question_store.get_message_command(**_COMMAND, table=_Store(get="garbage")),
        UNAVAILABLE,
    ),
    "command_read_is_not_a_row": (
        lambda: ask_question_store.get_message_command(
            **_COMMAND, table=_Store(get={"Item": {1: "not a name"}})
        ),
        UNAVAILABLE,
    ),
    "command_result_read_fails": (
        lambda: ask_question_store.read_message_command_result(
            **_OWNED,
            fingerprint="f" * 64,
            table=_Store(get=RuntimeError("store-private-canary")),
        ),
        UNAVAILABLE,
    ),
    # Claiming it: the quota counter beside it.
    "claim_counter_read_fails": (
        lambda: _claim(_Store(get=_counter_read(RuntimeError("store-private-canary")))),
        UNAVAILABLE,
    ),
    "claim_counter_read_is_not_an_answer": (
        lambda: _claim(_Store(get=_counter_read("garbage"))),
        UNAVAILABLE,
    ),
    "claim_counter_is_not_a_number": (
        lambda: _claim(_Store(get=_counter_read({"Item": {"count": "many"}}))),
        CONFLICT,
    ),
    "claim_counter_is_negative": (
        lambda: _claim(_Store(get=_counter_read({"Item": {"count": -1}}))),
        CONFLICT,
    ),
    "claim_counter_is_a_flag": (
        lambda: _claim(_Store(get=_counter_read({"Item": {"count": True}}))),
        CONFLICT,
    ),
    # The generation context.
    "context_refused": (
        lambda: _record_context(
            _Store(update=_provider_error("ConditionalCheckFailedException"))
        ),
        CONFLICT,
    ),
    "context_table_unavailable": (
        lambda: _record_context(_Store(update=_provider_error("InternalServerError"))),
        UNAVAILABLE,
    ),
    "context_not_handed_back": (lambda: _record_context(_Store(update={})), UNAVAILABLE),
    "context_handed_back_malformed": (
        lambda: _record_context(
            _Store(update={"Attributes": {"generation_context": "not a mapping"}})
        ),
        UNAVAILABLE,
    ),
    # Reopening a failed command.
    "reopen_table_unavailable": (
        lambda: ask_question_store.reopen_failed_message_command(
            **_OWNED,
            attempt=1,
            now_iso="2026-07-18T00:00:01+00:00",
            table=_Store(update=_provider_error("InternalServerError")),
        ),
        UNAVAILABLE,
    ),
    # A write under the lease.
    "provider_invocation_table_unavailable": (
        lambda: ask_question_store.record_provider_invocation(
            **_LEASED,
            lease_attempt=1,
            now_epoch=160,
            table=_Store(update=_provider_error("InternalServerError")),
        ),
        UNAVAILABLE,
    ),
    "lease_renewal_table_unavailable": (
        lambda: ask_question_store.renew_message_ai_lease(
            **_LEASED,
            now_epoch=160,
            expires_at=280,
            table=_Store(transact=_provider_error("InternalServerError", "TransactWriteItems")),
        ),
        UNAVAILABLE,
    ),
    "lease_renewal_transport_fails": (
        lambda: ask_question_store.renew_message_ai_lease(
            **_LEASED,
            now_epoch=160,
            expires_at=280,
            table=_Store(transact=TimeoutError("store-private-canary")),
        ),
        UNAVAILABLE,
    ),
    # Rejecting a claimed command whose row cannot be read as one.
    "reject_command_without_its_id": (
        lambda: _reject(_Store(get={"Item": _message_command(counter_value=3, command_id="")})),
        CONFLICT,
    ),
    "reject_command_without_its_period": (
        lambda: _reject(_Store(get={"Item": _message_command(counter_value=3, quota_period=None)})),
        CONFLICT,
    ),
    "reject_command_without_its_count": (
        lambda: _reject(_Store(get={"Item": _message_command(counter_value=0)})),
        CONFLICT,
    ),
}


@pytest.mark.parametrize("failure", sorted(_QUESTION_FAILURES))
def test_a_question_store_failure_keeps_its_public_code(failure: str, _no_pause: None) -> None:
    operation, expected = _QUESTION_FAILURES[failure]

    assert _question_boundary(operation) == expected


@pytest.mark.parametrize(
    "command",
    [
        _message_command(usage_action=""),
        _message_command(counter_value=0),
        _message_command(counter_value=3, expires_at="soon"),
        _message_command(counter_value=3, conversation_id=None),
    ],
)
def test_a_command_that_cannot_be_committed_fails_the_message_as_unavailable(
    table: FakeTable,  # noqa: F811
    command: dict[str, Any],
) -> None:
    """The command's part of the message transaction is built inside the binding."""

    def command_operations(**keywords: Any) -> list[dict[str, object]]:
        return ask_question_store.message_committed_operations(command, **keywords)

    with pytest.raises(AttachmentDecisionError) as refused:
        attachment_service.bind_message_attachments(
            message_id="student-message-1",
            # The message's own put is well formed; it is the command that fails.
            message_put=lambda ids, generation: {
                "Put": {"Item": {"PK": "CONV#conv-1", "SK": "MSG#student-message-1"}}
            },
            conversation_id="conv-1",
            actor=_actor(),
            prepared=[],
            effective_plan="free_trial",
            command_operations=command_operations,
        )

    assert (refused.value.code.value, refused.value.status_code) == UNAVAILABLE


# ── The learning session's record ─────────────────────────────────────────────


class _UnreadableRecords(FakeTable):
    """The shared double, answering a read of a session's record with `answer`."""

    def __init__(self, answer: Any) -> None:
        super().__init__()
        self._answer = answer

    def get_item(self, **kwargs: Any) -> Any:
        if kwargs["Key"]["SK"] == "CONV":
            return _answered(self._answer, kwargs)
        return super().get_item(**kwargs)


@pytest.mark.parametrize(
    "answer",
    ["garbage", {"Item": "not a row"}, {"Item": {1: "not a name"}}],
    ids=["not_an_answer", "not_a_row", "not_a_named_row"],
)
def test_an_unreadable_session_record_makes_the_upload_unavailable(answer: Any) -> None:
    """An upload bound to a conversation asks whether it is the student's own."""
    db_table.install(_UnreadableRecords(answer))

    assert (
        _upload_boundary(lambda: learning_session.owned_by("conv-1", "student-1")) == UNAVAILABLE
    )


def test_a_session_record_read_that_raises_makes_the_upload_unavailable() -> None:
    db_table.install(_UnreadableRecords(RuntimeError("store-private-canary")))

    assert (
        _upload_boundary(lambda: learning_session.owned_by("conv-1", "student-1")) == UNAVAILABLE
    )


@pytest.mark.parametrize(
    "refusal",
    [
        transaction_canceled(["None", "ConditionalCheckFailed"]),
        _provider_error("InternalServerError", "TransactWriteItems"),
    ],
    ids=["record_condition", "table_unavailable"],
)
def test_a_new_conversation_whose_record_is_refused_is_a_server_error(
    table: FakeTable,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
    refusal: ClientError,
    _no_pause: None,
) -> None:
    """No route answers this one with a code: the write's refusal is not caught."""
    seed_period_active(monkeypatch)

    def refuse(**_request: Any) -> None:
        raise refusal

    monkeypatch.setattr(table, "transact_write_items", refuse)

    response = _client().post("/conversations", json={"subject": "Mathematik", "grade": "Sek1"})

    assert response.status_code == 500
    assert response.text == "Internal Server Error"

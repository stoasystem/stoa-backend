"""The question's shared test setup (#204, decision 12).

Every test of the question path that runs the real route, entry points and
repository builds on this: the conversation table (the shared `FakeTable`,
reached everywhere the question reads it), the model (`FakeModel`, the
in-memory model-call adapter, behind the real allowance admission), and who answers a committed question (`invokes`
records what would reach the generation worker; without it the answer is
generated in the request). Only the model call and the entitlement read are
replaced.

Test modules import the fixtures by name, one per line, the way this repository
imports fixtures (`from fakes.ask_question import table as table  # noqa: F401`),
and never define a fixture of the same name.

The helpers further down were each imported by one test file from another;
they are collected here so no question-path test imports another test file.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import time
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Callable

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from audit_helpers import MemoryAuthorizationAuditSink
from fakes.admission import seed_plan
from fakes.model import FakeModel, Reply
from fakes.model import install as install_model
from fakes.dynamodb import FakeTable
from fakes.learning_session import patch_session_table, seed_conversation
from stoa import aws
from stoa import config
from stoa.aws import Kind
from stoa.deps import get_actor, get_authorization_audit_sink
from stoa.jobs import conversation_generation
from stoa.routers import conversations
from stoa.security.identity import AccountStatus, Actor, CanonicalRole
from stoa.services import (
    allowance_service,
    ask_answer,
    ask_question,
    attachment_service,
    curriculum_cache,
    curriculum_service,
    knowledge_mastery_service,
    locale_service,
    model_call,
    star_map_candidates,
    student_evidence,
)
from stoa.services.ask_question import _admission, _store, dispatch
from stoa.services.ask_question.models import SendMessageRequest, message_request_fingerprint
from stoa.services.document_extraction_service import (
    DocumentExtractionFailure,
    extract_attachment_text,
)
from stoa.services.document_parser_worker import ParserResult
from stoa.services.uploads import _store as upload_store
from test_token_allowances import AtomicAllowanceTable  # re-exported for the question tests

CONV = "conv-1"
STUDENT = "student-1"
QUESTION = "Wie kürze ich Brüche?"
ANSWER = {
    "steps": ["Zähler und Nenner teilen", "Durch den ggT"],
    "answer": "So kürzt man.",
    "hints": [],
}
WORKER_ALIAS = "arn:aws:lambda:eu-central-2:111122223333:function:stoa-conversation-generation:production"


# ── The student and the conversation ────────────────────────────────────────


def _actor(role=CanonicalRole.STUDENT, user_id=STUDENT, grants=()) -> Actor:
    return Actor(
        user_id,
        "https://identity.test",
        f"{user_id}-subject",
        role,
        AccountStatus.ACTIVE,
        role.value,
        tuple(grants),
    )


@pytest.fixture(autouse=True)
def _no_memory_personalisation(stub_memory_summary) -> None:
    """The prompt enrichment reads three tables; keep it out."""


def sweep_index_as_written(row: dict[str, Any]) -> dict[str, Any]:
    """A command row with the sweep's index attributes its store writes would leave.

    The store sets `sweep_bucket` and `sweep_due_at` on every write into a state
    the sweep acts on and removes them on every write out (#502), the due time
    from the time that write recorded. A test that plants a command, or moves
    its times back to stand for time gone by, is planting what those writes
    would have left: the same row, due when its own times make it due. The
    writes themselves are held to the rule in `tests/test_sweep_pending_index.py`.
    """
    if row.get("entity_type") != "message_command":
        return row
    row = {key: value for key, value in row.items() if key not in _store.SWEEP_INDEX_FIELDS}
    status = row.get("status")
    due: str | None = None

    def after(field: str, delay: timedelta) -> str:
        # A time the store cannot read is due at once, as the store writes it.
        try:
            moment = datetime.fromisoformat(str(row.get(field)).replace("Z", "+00:00"))
        except ValueError:
            return _store.sweep_due_at(datetime(2000, 1, 1, tzinfo=UTC))
        return _store.sweep_due_at(moment + delay)

    if status == "message_committed":
        due = after("message_committed_at", _store.UNCLAIMED_AFTER)
    elif status == "ai_running" and row.get("expiresAt") is not None:
        due = _store.sweep_due_at(datetime.fromtimestamp(int(row["expiresAt"]), UTC))
    elif "allowance_settled_at" in row:
        due = None
    elif status == "failed" and row.get("failure_category") in _store.SETTLE_AFTER:
        due = after("failed_at", _store.SETTLE_AFTER[str(row["failure_category"])])
    elif status == "terminal_failed":
        due = after("terminal_at", _store.SETTLE_TERMINAL_AFTER)
    if due is not None:
        row.update(sweep_bucket=_store.SWEEP_PENDING_BUCKET, sweep_due_at=due)
    return row


class _Table(FakeTable):
    """The shared double.

    A command planted here carries the sweep's index attributes as its store
    writes would have left them (`sweep_index_as_written`).
    """

    def seed(self, *items: dict[str, Any]) -> None:
        super().seed(*(sweep_index_as_written(item) for item in items))


@pytest.fixture
def table(monkeypatch: pytest.MonkeyPatch) -> FakeTable:
    """The student's conversation, on the table every read of the question reaches."""
    table = _Table()
    table.seed_active_account(STUDENT)
    seed_conversation(table, conversation_id=CONV, student_id=STUDENT)
    # Every read and write of the question reaches it through the table gateway.
    patch_session_table(monkeypatch, table)
    seed_plan(monkeypatch)
    monkeypatch.setattr(conversations.user_repo, "get_user", lambda *_a, **_k: {})
    # Answered in the request unless a test hands the answer to the worker.
    config.install(
        config.settings().model_copy(update={"conversation_generation_function_name": ""})
    )
    return table


def _command_key(conversation_id: str, key: str) -> dict[str, str]:
    """Where the question's command row for `key` is kept."""
    return _store.message_command_key(conversation_id, key)


def _command_row(table: FakeTable, key: str, conversation_id: str = CONV) -> dict[str, Any]:
    return table.rows[tuple(_command_key(conversation_id, key).values())]


def _messages(table: FakeTable, role: str) -> list[dict[str, Any]]:
    return [
        row
        for (pk, sk), row in table.rows.items()
        if pk == f"CONV#{CONV}" and sk.startswith("MSG#") and row.get("role") == role
    ]


# ── The model ────────────────────────────────────────────────────────────────

# When the allowance figures below were taken.
NOW = datetime(2026, 3, 25, 12, 0, tzinfo=timezone.utc)

# Taken before any test replaces them, so a test may point them at a second table.
_ALLOWANCE = (
    allowance_service.reserve_token_allowance,
    allowance_service.record_provider_usage,
    allowance_service.finalize_token_allowance,
    allowance_service.restore_user_allowance,
    allowance_service.week_exhausted,
    allowance_service.week_allowance_version,
)


def _patch_allowance_table(
    monkeypatch: pytest.MonkeyPatch,
    table: AtomicAllowanceTable,
) -> None:
    """Have the token allowance the answer is admitted by read and write `table`."""
    reserve, observe, finalize, restore, exhausted, week_version = _ALLOWANCE
    monkeypatch.setattr(
        allowance_service,
        "reserve_token_allowance",
        lambda **kwargs: reserve(**kwargs, table=table),
    )
    monkeypatch.setattr(
        allowance_service,
        "record_provider_usage",
        lambda **kwargs: observe(**kwargs, table=table),
    )
    monkeypatch.setattr(
        allowance_service,
        "finalize_token_allowance",
        lambda **kwargs: finalize(**kwargs, table=table),
    )
    monkeypatch.setattr(
        allowance_service,
        "restore_user_allowance",
        lambda **kwargs: restore(**kwargs, table=table),
    )
    monkeypatch.setattr(
        allowance_service,
        "week_exhausted",
        lambda **kwargs: exhausted(**kwargs, table=table),
    )
    monkeypatch.setattr(
        allowance_service,
        "week_allowance_version",
        lambda **kwargs: week_version(**kwargs, table=table),
    )



def charge_failures_as_paid(monkeypatch: pytest.MonkeyPatch) -> None:
    """Have every failed answer count as a reply the provider charged for.

    Its evidence is observed and the reservation restored without touching the
    ledger, as `_admission`'s meter does with a real one.
    """
    paid = _admission.UsageEvidence(
        effect_id="0" * 64,
        evidence_id="paid-failure",
        request_id_digest="1" * 64,
        model_id_digest="2" * 64,
        input_tokens=1,
        output_tokens=1,
    )
    monkeypatch.setattr(
        _admission.UsageEvidence,
        "from_failure",
        classmethod(lambda _cls, *_a, **_k: paid),
    )
    monkeypatch.setattr(_admission.Meter, "observe", lambda _self, _evidence: None)
    monkeypatch.setattr(_admission.Meter, "restore", lambda _self, _evidence: None)

@pytest.fixture
def model(monkeypatch: pytest.MonkeyPatch) -> FakeModel:
    """The model the answer is asked of, behind the real allowance admission."""
    model = FakeModel(answer=ANSWER)
    _patch_allowance_table(monkeypatch, AtomicAllowanceTable())
    install_model(model)
    return model


def default_language(model: FakeModel, index: int = -1) -> str:
    """The language the model was told to fall back on, as its code."""
    match = re.search(r"DEFAULT LANGUAGE: \w+ \((\w+)\)", model.system(index))
    assert match is not None
    return match.group(1)


# ── The routes ───────────────────────────────────────────────────────────────


def _client(actor: Actor | None = None) -> TestClient:
    app = FastAPI()

    @app.middleware("http")
    async def bind_locale(request, call_next):
        locale_service.set_request_locale(
            locale_service.locale_from_accept_language(
                request.headers.get("accept-language")
            )
        )
        return await call_next(request)

    app.include_router(conversations.router, prefix="/conversations")
    app.dependency_overrides[get_actor] = lambda: actor or _actor()
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    return TestClient(app, raise_server_exceptions=False)


def _send(client: TestClient, key: str, *, language: str = "fr", content: str = QUESTION):
    return client.post(
        f"/conversations/{CONV}/messages/stream",
        json={"content": content, "idempotencyKey": key},
        headers={"Accept-Language": language},
    )


def _events(response) -> list[tuple[str, dict[str, Any]]]:
    events = []
    for block in response.text.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines())
        events.append((lines["event"], json.loads(lines["data"])))
    return events


def _generation(client: TestClient, key: str | None) -> dict[str, Any]:
    suffix = f"?idempotencyKey={key}" if key is not None else ""
    response = client.get(f"/conversations/{CONV}/generation{suffix}")
    assert response.status_code == 200, response.text
    return response.json()


# ── Who answers a committed question ─────────────────────────────────────────


class _Invokes:
    """Stands in for the asynchronous Lambda invoke; records every event."""

    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []
        self.failure: BaseException | None = None

    def __call__(self, event: dict[str, Any]) -> None:
        self.events.append(event)
        if self.failure is not None:
            raise self.failure


@pytest.fixture
def invokes(monkeypatch: pytest.MonkeyPatch) -> _Invokes:
    """The generation worker answers: what would reach it is recorded, not sent."""
    invokes = _Invokes()
    monkeypatch.setattr(dispatch, "override", dispatch.LambdaWorker(invoke=invokes))
    return invokes


def _request(key: str, *, content: str = QUESTION, **fields: Any) -> SendMessageRequest:
    return SendMessageRequest.model_validate(
        {"content": content, "idempotencyKey": key, **fields}
    )


def _submit(
    key: str,
    *,
    content: str = QUESTION,
    conversation: dict[str, Any] | None = None,
    **fields: Any,
) -> ask_question.Answered | ask_question.Accepted:
    """`ask_question.submit` as the message route calls it for the student."""
    body = _request(key, content=content, **fields)
    return ask_question.submit(
        _actor(),
        conversation or {"subject": "Mathematik", "grade": "Grade 6"},
        body,
        message_request_fingerprint(body),
        conversation_id=CONV,
        student_id=STUDENT,
    )


def _commit(key: str, *, content: str = QUESTION, **fields: Any) -> ask_question.Accepted:
    """Store the student's message and its command, and leave the answer to the worker."""
    previous = dispatch.override
    dispatch.override = dispatch.LambdaWorker(invoke=lambda _event: None)
    try:
        accepted = _submit(key, content=content, **fields)
    finally:
        dispatch.override = previous
    assert isinstance(accepted, ask_question.Accepted)
    return accepted


# ── The worker ───────────────────────────────────────────────────────────────


class _Killed(BaseException):
    """The Lambda stopped here: nothing after this line ran."""


def _deliver(key: str) -> dict[str, Any]:
    return conversation_generation.handler(
        {"conversation_id": CONV, "idempotency_key": key}, None
    )


def _expire_lease(table, key: str) -> None:
    row = dict(_command_row(table, key))
    assert row["status"] == "ai_running"
    row["expiresAt"] = 1
    table.seed(row)


def _running(table, key: str, *, attempt: int, claimed_minutes_ago: float) -> None:
    """An attempt that died: claimed then, its five-minute lease run out since."""
    now = datetime.now(UTC)
    row = dict(_command_row(table, key))
    claimed = now - timedelta(minutes=claimed_minutes_ago)
    row.update(
        status="ai_running",
        attempt=attempt,
        leaseOwner="died",
        claimedAt=int(claimed.timestamp()),
        expiresAt=int((claimed + timedelta(minutes=5)).timestamp()),
    )
    table.seed(row)


def _called(then: Any = None) -> Any:
    """The model was asked (the allowance client recorded the call) and then did `then`."""
    return ANSWER if then is None else then


def _minutes_ago(minutes: float) -> str:
    return (datetime.now(UTC) - timedelta(minutes=minutes)).isoformat()


def _last_attempt_kept_its_answer(
    table, model, monkeypatch: pytest.MonkeyPatch, key: str
) -> None:
    """The answer was stored, then the Lambda died; that attempt was the last."""
    _commit(key)
    model.outcomes = [_called()]
    renew = _store.renew_message_ai_lease

    def die(**_: Any) -> bool:
        raise _Killed()

    monkeypatch.setattr(_store, "renew_message_ai_lease", die)
    with pytest.raises(_Killed):
        _deliver(key)
    monkeypatch.setattr(_store, "renew_message_ai_lease", renew)
    row = dict(_command_row(table, key))
    assert row["provider_result_json"]
    row.update(attempt=3, provider_invoked_attempt=3, provider_result_attempt=3)
    table.seed(row)


# ── The question's own rows, reached by the tests outside its store's (#220) ──
#
# Only `tests/test_ask_question_store.py` imports `ask_question._store`. Every
# other test that injects a fault into it, wraps one of its functions or builds
# one of its results goes through these.

CommandResult = _store.MessageCommandResult
Disposition = _store.MessageCommandDisposition


def store_call(name: str) -> Callable[..., Any]:
    """The store's function `name` as it is now, for a test that wraps it."""
    return getattr(_store, name)


def patch_store(monkeypatch: pytest.MonkeyPatch, name: str, replacement: Any) -> None:
    """The store's function `name` is `replacement` for the rest of the test."""
    store_call(name)  # a name the store does not have is a typo, not a patch
    monkeypatch.setattr(_store, name, replacement)


def fail_store(
    monkeypatch: pytest.MonkeyPatch, name: str, failure: BaseException, *, from_call: int = 1
) -> None:
    """The store's function `name` runs as it does until its `from_call`-th call,
    which raises `failure`, as does every call after it."""
    real = store_call(name)
    calls = {"count": 0}

    def failing(*args: Any, **kwargs: Any) -> Any:
        calls["count"] += 1
        if calls["count"] >= from_call:
            raise failure
        return real(*args, **kwargs)

    patch_store(monkeypatch, name, failing)


# ── Rows the store's tests share with the tests they were moved from (#220) ──


def _message_command(**overrides: Any) -> dict[str, Any]:
    """A message command as the table stores it, claimed and not yet committed."""
    value: dict[str, Any] = {
        "entity_type": "message_command",
        "schema_version": "message-command.v2",
        "command_id": "command-1",
        "conversation_id": "conv-1",
        "owner_id": "student-1",
        "idempotency_key": "message-key",
        "fingerprint": "f" * 64,
        "status": "claimed",
        "student_message_id": "student-message-1",
        "assistant_message_id": "assistant-message-1",
        "deterministic_attachment_ids": ["attachment-1"],
        "requested_attachments": [
            {"kind": "upload", "id": "upload-1", "attachment_id": "attachment-1"}
        ],
        "quota_period": "2026-07-17",
        "usage_action": "chat_message",
        "usage_resource_id": "student-message-1",
        "usage_idempotency_key": "chat_message:student-message-1",
        "usage_event_id": (
            "student-1:chat_message:2026-07-17:chat_message:student-message-1"
        ),
        "history_anchor_message_id": "student-message-1",
        "history_anchor_created_at": "2026-07-17T23:59:59+00:00",
        "attempt": 0,
        "created_at": "2026-07-17T23:59:59+00:00",
        "expires_at": 1784505599,
    }
    value.update(overrides)
    return value


# The account and conversation of the conversation deletion tests.
DELETED_STUDENT = "student-conversation-delete"
PRIVATE_CONVERSATION = "conversation-private"
DELETION_NOW = "2026-07-18T01:00:00+00:00"


def _private_message(sk: str = "MSG#student", **overrides: Any) -> dict[str, Any]:
    """A private row of `PRIVATE_CONVERSATION`, by default its student's message."""
    item = {
        "PK": f"CONV#{PRIVATE_CONVERSATION}",
        "SK": sk,
        "entity_type": "conversation_message",
        "schema_version": "conversation-message.v1",
        "message_id": sk.split("#", 1)[-1],
        "conversation_id": PRIVATE_CONVERSATION,
        "student_id": DELETED_STUDENT,
        "owner_id": DELETED_STUDENT,
        "account_fence_generation": 7,
        "role": "student",
        "content": "private message canary",
        "attachment_ids": ["attachment-private"],
        "subject": "private subject",
        "grade": "private grade",
        "created_at": DELETION_NOW,
    }
    item.update(overrides)
    return item


# ── A provider answering with fixed text, for the allowance tests ───────────


def _command() -> dict[str, object]:
    """One message command in the shape the table hands it back."""
    command: dict[str, object] = {
        "command_id": "message-command-1",
        "conversation_id": "conversation-1",
        "student_id": "student-1",
        "owner_id": "student-1",
        "assistant_message_id": "assistant-message-1",
        "account_fence_generation": Decimal(1),
        "created_at": NOW.isoformat(),
    }
    command.update(
        _admission.allowance_identity(
            command,
            {
                "effectivePlan": "free_trial",
                "source": "free_trial_activation",
                "grantId": "free-trial-grant-1",
                "allowanceVersion": Decimal(7),
            },
        )
    )
    command["allowance_version"] = Decimal(str(command["allowance_version"]))
    return command


_COMPLETE = json.dumps(
    {
        "steps": ["Schritt eins", "Schritt zwei"],
        "answer": "Die vollständige Antwort",
        "hints": ["Ein Hinweis"],
        "similar_exercises": [],
        "knowledge_points": ["Brüche"],
        "suggest_teacher": False,
    },
    ensure_ascii=False,
)


def _provider(*, text: str, stop_reason: str) -> FakeModel:
    """A model replying with fixed tool input `text`, cut short when `stop_reason` says so."""
    model = FakeModel(
        Reply(
            input=text,
            stop_reason=stop_reason,
            usage={"input_tokens": 70, "output_tokens": 2048},
        )
    )
    model.pieces = max(1, -(-len(text) // 16))
    return model


def _ask_admitted(admission: Any) -> Any:
    """Ask the installed model for an answer under `admission`, as `ask_answer` does.

    Returns the answer as `ask_answer` reads it; raises `AIInvocationFailure`.
    """
    result = model_call.call(
        system="Answer the question.",
        messages=[{"role": "user", "content": "Wie kürze ich Brüche?"}],
        tool=ask_answer.answer_tool(star_map=False),
        max_tokens=2048,
        temperature=ask_answer.ANSWER_TEMPERATURE,
        deadline=time.monotonic() + 90,
        admission=admission,
        on_partial=lambda _partial: None,
    )
    return ask_answer.provider_result(result, effect_id=admission.effect_id)


def _run_message_command(
    monkeypatch: pytest.MonkeyPatch, *, text: str, stop_reason: str, key: str = "truncation-key"
) -> tuple[AtomicAllowanceTable, Any]:
    """Submit one question answered in the request by a provider replying `text`.

    Needs the `table` fixture. The answer goes through the real AI service and
    the real allowance client; the allowance is kept on the table returned.
    Returns that table and what `submit` returned or raised.
    """
    allowance = AtomicAllowanceTable()
    _patch_allowance_table(monkeypatch, allowance)
    install_model(_provider(text=text, stop_reason=stop_reason))
    monkeypatch.setattr(dispatch, "override", dispatch.in_process)
    try:
        outcome: Any = _submit(key)
    except Exception as exc:
        outcome = exc
    return allowance, outcome


# ── What the model is shown and writes (#132, #142) ─────────────────────────


def _student_turn(body: dict[str, Any]) -> str:
    return str([turn for turn in body["messages"] if turn["role"] == "user"][-1]["content"])


def _done(response) -> dict[str, Any]:
    assert response.status_code == 200, response.text
    [done] = [data for name, data in _events(response) if name == "message_done"]
    return done


def _read_back(client) -> list[dict[str, Any]]:
    response = client.get(f"/conversations/{CONV}")
    assert response.status_code == 200, response.text
    return response.json()["messages"]


def _assistant(messages: list[dict[str, Any]]) -> dict[str, Any]:
    [assistant] = [message for message in messages if message["role"] == "assistant"]
    return assistant



# One answer per language, for the sections tests (#132).
ANSWERS: dict[str, tuple[dict[str, Any], str]] = {
    "de": (
        {
            "steps": ["Zähler und Nenner durch den ggT teilen", "Das Ergebnis prüfen"],
            "answer": "So kürzt man einen Bruch.",
            "hints": ["Was ist der ggT von 6 und 8?", "Beide Zahlen sind gerade."],
            "similar_exercises": ["Kürze 9/12."],
            "knowledge_points": ["Brüche kürzen", "Grösster gemeinsamer Teiler"],
            "suggest_teacher": True,
            "quick_replies": ["Den ersten Schritt verstehe ich nicht", "Noch eine Aufgabe wie diese"],
            "common_mistakes": [
                {"text": "Nur den Zähler kürzen: $6/8 \\neq 3/8$.", "error_cause": "structural"},
                {"text": "Durch eine Zahl teilen, die nicht beide teilt.", "error_cause": None},
            ],
        },
        "Hinweis",
    ),
    "en": (
        {
            "steps": ["Divide top and bottom by the GCD", "Check the result"],
            "answer": "That is how you simplify a fraction.",
            "hints": ["What is the GCD of 6 and 8?", "Both numbers are even."],
            "similar_exercises": ["Simplify 9/12."],
            "knowledge_points": ["Simplifying fractions", "Greatest common divisor"],
            "suggest_teacher": True,
            "quick_replies": ["I don't get the first step", "Another one like this, please"],
            "common_mistakes": [
                {"text": "Dividing only the top: $6/8 \\neq 3/8$.", "error_cause": "structural"},
                {"text": "Dividing by a number that does not divide both.", "error_cause": None},
            ],
        },
        "Hint",
    ),
    "fr": (
        {
            "steps": ["Diviser le numérateur et le dénominateur par le PGCD", "Vérifier"],
            "answer": "Voilà comment on simplifie une fraction.",
            "hints": ["Quel est le PGCD de 6 et 8 ?", "Les deux nombres sont pairs."],
            "similar_exercises": ["Simplifie 9/12."],
            "knowledge_points": ["Simplifier des fractions", "Plus grand commun diviseur"],
            "suggest_teacher": True,
            "quick_replies": ["Je ne comprends pas la première étape", "Encore un exercice comme celui-ci"],
            "common_mistakes": [
                {"text": "Ne diviser que le numérateur : $6/8 \\neq 3/8$.", "error_cause": "structural"},
                {"text": "Diviser par un nombre qui ne divise pas les deux.", "error_cause": None},
            ],
        },
        "Indice",
    ),
    "it": (
        {
            "steps": ["Dividere numeratore e denominatore per il MCD", "Controllare"],
            "answer": "Così si semplifica una frazione.",
            "hints": ["Qual è il MCD di 6 e 8?", "Entrambi i numeri sono pari."],
            "similar_exercises": ["Semplifica 9/12."],
            "knowledge_points": ["Semplificare le frazioni", "Massimo comun divisore"],
            "suggest_teacher": True,
            "quick_replies": ["Non capisco il primo passo", "Un altro esercizio così"],
            "common_mistakes": [
                {"text": "Dividere solo il numeratore: $6/8 \\neq 3/8$.", "error_cause": "structural"},
                {"text": "Dividere per un numero che non li divide entrambi.", "error_cause": None},
            ],
        },
        "Indizio",
    ),
}



# ── The student's star map, as the model is shown it (#142) ──────────────────

_READ_THE_MAP = star_map_candidates.for_student

LOCALES = ("de", "en", "fr", "it")

# The catalog as `curriculum_service.list_catalog` builds it, one title per
# language. `ohne-lektion` has no active lesson, so the map does not draw it.
TITLES: dict[str, dict[str, str]] = {
    "brueche-kuerzen": {
        "de": "Brüche kürzen",
        "en": "Simplifying fractions",
        "fr": "Simplifier des fractions",
        "it": "Semplificare le frazioni",
    },
    "teiler-vielfache": {
        "de": "Teiler und Vielfache",
        "en": "Divisors and multiples",
        "fr": "Diviseurs et multiples",
        "it": "Divisori e multipli",
    },
    "kraefte": {
        "de": "Kräfte und Bewegung",
        "en": "Forces and motion",
        "fr": "Forces et mouvement",
        "it": "Forze e moto",
    },
    "ohne-lektion": {
        "de": "Noch ohne Lektion",
        "en": "No lesson yet",
        "fr": "Pas encore de leçon",
        "it": "Ancora senza lezione",
    },
}
STATES = {
    "brueche-kuerzen": knowledge_mastery_service.LearningState.LIT,
    "teiler-vielfache": knowledge_mastery_service.LearningState.IN_PROGRESS,
    "kraefte": knowledge_mastery_service.LearningState.READY,
    "ohne-lektion": knowledge_mastery_service.LearningState.READY,
}
SUBJECT_OF = {
    "brueche-kuerzen": ("math", "brueche"),
    "teiler-vielfache": ("math", "brueche"),
    "kraefte": ("physics", "mechanik"),
    "ohne-lektion": ("math", "brueche"),
}

TOPICS: dict[str, dict[str, str]] = {
    "brueche": {"de": "Brüche", "en": "Fractions", "fr": "Fractions", "it": "Frazioni"},
    "mechanik": {"de": "Mechanik", "en": "Mechanics", "fr": "Mécanique", "it": "Meccanica"},
}

# What the model writes on its own, in the language of the answer.
FREE: dict[str, str] = {
    "de": "Brüche im Alltag",
    "en": "Fractions in everyday life",
    "fr": "Les fractions au quotidien",
    "it": "Le frazioni nella vita quotidiana",
}


def _catalog(*, locale: str = "de", **_kwargs: Any) -> dict[str, Any]:
    return {
        "subjects": [{"id": "math", "order": 1}, {"id": "physics", "order": 2}],
        "topics": [
            {"id": "brueche", "subjectId": "math", "title": TOPICS["brueche"][locale], "order": 1},
            {"id": "mechanik", "subjectId": "physics", "title": TOPICS["mechanik"][locale], "order": 1},
        ],
        "units": [
            {
                "id": unit_id,
                "subjectId": SUBJECT_OF[unit_id][0],
                "topicId": SUBJECT_OF[unit_id][1],
                "title": titles[locale],
                "order": order,
            }
            for order, (unit_id, titles) in enumerate(TITLES.items(), start=1)
        ],
        "lessons": [],
    }


def _states(student_id: str, **_kwargs: Any) -> dict[str, knowledge_mastery_service.UnitMastery]:
    return {
        unit_id: knowledge_mastery_service.UnitMastery(
            unit_id=unit_id,
            topic_id=SUBJECT_OF[unit_id][1],
            subject_id=SUBJECT_OF[unit_id][0],
            state=state,
            progress=0.0,
            unmet_exercises=0,
            lesson_count=0 if unit_id == "ohne-lektion" else 1,
            lessons_done=0,
            next_lesson=None,
        )
        for unit_id, state in STATES.items()
    }


class _Reads:
    """How often each read the map is made of was made."""

    def __init__(self) -> None:
        self.curriculum = 0
        self.states = 0


@pytest.fixture
def star_map(monkeypatch: pytest.MonkeyPatch) -> _Reads:
    """The map as its reads would return it for this student, counted."""
    reads = _Reads()

    read = curriculum_cache.read

    def curriculum() -> curriculum_cache.Snapshot:
        reads.curriculum += 1
        return read()

    def states(evidence: Any) -> dict[str, knowledge_mastery_service.UnitMastery]:
        reads.states += 1
        return _states(evidence.student_id)

    monkeypatch.setattr(star_map_candidates, "for_student", _READ_THE_MAP)
    monkeypatch.setattr(curriculum_cache, "read", curriculum)
    monkeypatch.setattr(curriculum_service, "list_catalog", _catalog)
    monkeypatch.setattr(student_evidence, "indexed_lessons", lambda *_rows: {})
    monkeypatch.setattr(knowledge_mastery_service, "unit_states", states)
    return reads


# ── A provider that answers from the stars it was shown ─────────────────────


def _shown_stars(body: dict[str, Any]) -> dict[str, str]:
    """The stars the model was shown, by name, as `ref` - read the way a model would."""
    turn = _student_turn(body)
    match = re.search(r"<(star_map-[0-9a-f]+)>\n(.*?)\n</\1>", turn, re.DOTALL)
    if match is None:
        return {}
    stars = {}
    for line in match.group(2).splitlines():
        if line.startswith("#"):
            continue  # a subject or topic heading
        parts = [part.strip() for part in line.split("|")]
        if len(parts) == 3:
            stars[parts[1]] = parts[0]
    return stars


Answer = Callable[[dict[str, Any]], dict[str, Any]]


class _Bedrock(FakeModel):
    """The model, each answer written from the request it is sent by the next of `answers`."""

    def __init__(self) -> None:
        super().__init__(respond=lambda request: self.answers.pop(0)(request))
        self.answers: list[Answer] = []
        self.pieces = 1

    @property
    def bodies(self) -> list[dict[str, Any]]:
        return self.requests


@pytest.fixture
def bedrock(table, monkeypatch: pytest.MonkeyPatch) -> _Bedrock:
    provider = _Bedrock()
    _patch_allowance_table(monkeypatch, AtomicAllowanceTable())
    install_model(provider)
    return provider


def _answer(points: Callable[[dict[str, str]], list[Any]]) -> Answer:
    """A new question's answer, naming `points(stars shown)` as its knowledge points."""

    def write(request: dict[str, Any]) -> dict[str, Any]:
        return {
            "steps": ["Zähler und Nenner durch den ggT teilen", "Das Ergebnis prüfen"],
            "answer": "So kürzt man einen Bruch.",
            "hints": ["Was ist der ggT von 6 und 8?"],
            "similar_exercises": ["Kürze 9/12."],
            "knowledge_points": points(_shown_stars(request)),
            "suggest_teacher": False,
        }

    return write


def _follow_up(request: dict[str, Any]) -> dict[str, Any]:
    return {
        "steps": [],
        "answer": "Der ggT ist die grösste Zahl, die beide teilt.",
        "hints": [],
        "similar_exercises": [],
        "knowledge_points": [],
        "suggest_teacher": False,
    }


# ── Attachments: the private bucket and the parser ───────────────────────────


class _Body:
    def __init__(self, data: bytes) -> None:
        self._stream = io.BytesIO(data)

    def read(self, size: int = -1) -> bytes:
        return self._stream.read(size)

    def close(self) -> None:
        self._stream.close()


class _Bucket:
    """The private bucket, holding each upload's exact immutable version."""

    def __init__(self) -> None:
        self.objects: dict[tuple[str, str], bytes] = {}

    def put(self, key: str, version: str, data: bytes) -> None:
        self.objects[(key, version)] = data

    def get_object(self, *, Bucket: str, Key: str, VersionId: str):  # noqa: N803 - boto3 casing
        data = self.objects[(Key, VersionId)]
        return {
            "Body": _Body(data),
            "ETag": f"etag-{Key}",
            "ContentLength": len(data),
        }


@pytest.fixture
def bucket(model: FakeModel, monkeypatch: pytest.MonkeyPatch) -> _Bucket:
    """The private bucket uploads are read from; the model is still `model`."""
    bucket = _Bucket()
    aws.install({Kind.S3: bucket})
    install_model(model)
    return bucket


def _parse_in_process(monkeypatch: pytest.MonkeyPatch) -> None:
    """The extraction the parser process runs, without the process.

    The process sets rlimits, which only exist on POSIX; on Windows it always
    answers `service_unavailable`. What it extracts is the same either way.
    """

    def parse(data: Any, media_type: str, **_kwargs: Any) -> ParserResult:
        data.seek(0)
        try:
            return ParserResult(text=extract_attachment_text(data.read(), media_type))
        except DocumentExtractionFailure as error:
            return ParserResult(category=error.category)

    monkeypatch.setattr(attachment_service, "parse_document_isolated", parse)


@pytest.fixture(autouse=True)
def _parser_in_process(monkeypatch: pytest.MonkeyPatch) -> None:
    """`_parse_in_process` for every test of a module that imports this."""
    _parse_in_process(monkeypatch)


def _upload(
    table: FakeTable,
    bucket: _Bucket,
    upload_id: str,
    data: bytes,
    *,
    filename: str,
    media_type: str,
    declared_length: int | None = None,
) -> None:
    key = f"objects/private/{upload_id}"
    bucket.put(key, "immutable-version", data)
    table.seed(
        {
            **upload_store.upload_key(upload_id),
            "upload_id": upload_id,
            "owner_id": STUDENT,
            "immutable_object_key": key,
            "immutable_version_id": "immutable-version",
            "immutable_etag": f"etag-{key}",
            "content_sha256": hashlib.sha256(data).hexdigest(),
            "original_filename": filename,
            "detected_type": media_type,
            "content_length": len(data) if declared_length is None else declared_length,
            "status": "validated",
            "expected_kind": "conversation_attachment",
            "version": 3,
            "expires_at": 4_000_000_000,
        }
    )

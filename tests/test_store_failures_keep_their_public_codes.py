"""What a student is told when the question's, the session's or the upload's own rows fail (#658).

Written against the code as it was while the question's store, the learning
session and the upload's store reported their failures with the attachment
repository's conflict, and kept unchanged when each took to raising its own:
the public code and the HTTP status of every failure are the same.

No test here names the exception a store raises. Each failure is taken through
the boundary production takes it through (`_conversation_repository_call` for a
question, `_gateway_call` for a session read inside an upload, the files routes
for an upload's own rows, the route itself for a new conversation) and judged
by what comes out of it.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
import hashlib
from io import BytesIO
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image
import pytest
from botocore.exceptions import ClientError

from fakes.admission import seed_period_active
from fakes.ask_question import _actor, _client, _message_command
from fakes.ask_question import table as table  # noqa: F401 - the fixture
from fakes.dynamodb import FakeTable, transaction_canceled
from fakes.rekognition import FakeRekognition
from fakes.s3 import MultipartS3
from stoa import aws, config
from stoa.aws import Kind
from stoa.config import Settings
from stoa.db import table as db_table
from stoa.deps import get_actor
from stoa.models.attachment import AttachmentReference
from stoa.routers import files
from stoa.security.attachment_errors import AttachmentDecisionError
from stoa.services import attachment_service, learning_session, uploads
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


# ── The upload's own rows ─────────────────────────────────────────────────────
#
# The real files routes and the real upload store, on the shared table double
# and the multipart S3 double. A rule picks the one call to the table that
# fails, and how; every case checks that its rule was the call that failed.

_BUCKET = "images-bucket-canary"
_SERVER_ERROR = ("", 500)
_CHUNK_CONFLICT = ("upload_chunk_conflict", 409)

Rule = Callable[[str, dict[str, Any]], Any]


class _UploadRows(FakeTable):
    """The shared double; `rule` answers the calls it picks, the double the rest."""

    def __init__(self) -> None:
        super().__init__()
        self.rule: Rule | None = None
        self.ruled = 0

    def _ruled(self, called: str, request: dict[str, Any]) -> tuple[bool, Any]:
        answer = self.rule(called, request) if self.rule is not None else None
        if answer is None:
            return False, None
        self.ruled += 1
        if isinstance(answer, BaseException):
            raise answer
        return True, answer

    def get_item(self, **kwargs: Any) -> Any:
        ruled, answer = self._ruled("get_item", kwargs)
        return answer if ruled else super().get_item(**kwargs)

    def put_item(self, **kwargs: Any) -> Any:
        ruled, answer = self._ruled("put_item", kwargs)
        return answer if ruled else super().put_item(**kwargs)

    def update_item(self, **kwargs: Any) -> Any:
        ruled, answer = self._ruled("update_item", kwargs)
        return answer if ruled else super().update_item(**kwargs)

    def query(self, **kwargs: Any) -> Any:
        ruled, answer = self._ruled("query", kwargs)
        return answer if ruled else super().query(**kwargs)

    def transact_write_items(self, **kwargs: Any) -> Any:
        ruled, answer = self._ruled("transact_write_items", kwargs)
        return answer if ruled else super().transact_write_items(**kwargs)


def _when(
    called: str, answer: Any = None, *, row: str = "", target: str = "", from_call: int = 1
) -> Rule:
    """Answer `called` with `answer` (the table being unavailable, unless given).

    Narrowed to the rows whose sort key starts with `row`, to the transition
    whose target state is `target`, and to the matching calls from the
    `from_call`-th on.
    """
    seen = 0

    def rule(operation: str, request: dict[str, Any]) -> Any:
        nonlocal seen
        if operation != called:
            return None
        named = request.get("Key") or request.get("Item") or {}
        if row and not str(named.get("SK", "")).startswith(row):
            return None
        if target and (request.get("ExpressionAttributeValues") or {}).get(":target") != target:
            return None
        seen += 1
        if seen < from_call:
            return None
        if answer is None:
            return _provider_error("InternalServerError", called)
        return answer(request) if callable(answer) else answer

    return rule


def _png() -> bytes:
    output = BytesIO()
    Image.new("RGB", (8, 8), (10, 120, 200)).save(output, "PNG")
    return output.getvalue()


class _Upload:
    """One student's upload, driven through the files routes."""

    def __init__(self, data: bytes | None = None) -> None:
        self.data = _png() if data is None else data
        self.table = _UploadRows()
        self.table.seed_active_account(_actor().user_id)
        self.s3 = MultipartS3(_BUCKET)
        db_table.install(self.table)
        aws.install(
            {
                Kind.S3: self.s3,
                Kind.S3_PRESIGN: self.s3,
                Kind.REKOGNITION_MODERATION: FakeRekognition(),
            }
        )
        config.install(Settings(s3_images_bucket=_BUCKET))
        app = FastAPI()
        app.include_router(files.router, prefix="/files")
        app.dependency_overrides[get_actor] = _actor
        # A failure no route answers with a code is seen as the 500 it is.
        self.client = TestClient(app, raise_server_exceptions=False)
        self.upload_id = ""

    def start(self) -> Any:
        response = self.client.post(
            "/files/intents",
            json={
                "purpose": "question_image",
                "filename": "work.png",
                "contentType": "image/png",
                "sizeBytes": len(self.data),
            },
        )
        if response.status_code == 200:
            self.upload_id = response.json()["uploadId"]
        return response

    def sign(self, data: bytes | None = None) -> Any:
        data = self.data if data is None else data
        return self.client.post(
            f"/files/{self.upload_id}/parts/1",
            json={"sizeBytes": len(data), "checksumSha256": hashlib.sha256(data).hexdigest()},
        )

    def send(self) -> None:
        signed = self.sign().json()
        assert (
            self.s3.browser_put(signed["url"], signed["method"], signed["headers"], self.data)
            == 200
        )

    def complete(self) -> Any:
        return self.client.post(f"/files/{self.upload_id}/complete", json={"partCount": 1})

    def row(self) -> dict[str, Any]:
        return self.table.rows[(f"UPLOAD#{self.upload_id}", "META")]

    def part(self) -> dict[str, Any]:
        return self.table.rows[(f"UPLOAD#{self.upload_id}", "PART#000001")]


def _told(response: Any) -> tuple[str, int]:
    assert "private-canary" not in response.text
    if response.status_code == 500:
        assert response.text == "Internal Server Error"
        return _SERVER_ERROR
    return response.json()["detail"]["code"], response.status_code


def _ruled_out(upload: _Upload, rule: Rule, request: Callable[[], Any]) -> tuple[str, int]:
    """What the student is told by `request` while `rule` holds; the rule must have held."""
    upload.table.rule = rule
    upload.table.ruled = 0
    told = _told(request())
    assert upload.table.ruled >= 1
    return told


def _malformed_part(request: dict[str, Any]) -> dict[str, Any]:
    return {"Items": [{"PK": "UPLOAD#x", "SK": "PART#000001", "part_number": 1}]}


def test_an_upload_that_cannot_be_written_is_unavailable(_no_pause: None) -> None:
    upload = _Upload()

    assert _ruled_out(upload, _when("transact_write_items"), upload.start) == UNAVAILABLE


_SIGNING_FAILURES: dict[str, tuple[Rule, tuple[str, int]]] = {
    "upload_read_unavailable": (_when("get_item", row="META"), UNAVAILABLE),
    "upload_read_is_not_an_answer": (_when("get_item", "garbage", row="META"), UNAVAILABLE),
    # The upload is the student's when the request starts and gone when its part is pinned.
    "upload_gone_before_its_part_is_pinned": (
        _when("get_item", {}, row="META", from_call=2),
        UNAVAILABLE,
    ),
    "part_write_unavailable": (_when("put_item", row="PART#"), UNAVAILABLE),
}


@pytest.mark.parametrize("failure", sorted(_SIGNING_FAILURES))
def test_a_store_failure_while_signing_a_part_keeps_its_public_code(
    failure: str, _no_pause: None
) -> None:
    rule, expected = _SIGNING_FAILURES[failure]
    upload = _Upload()
    assert upload.start().status_code == 200

    assert _ruled_out(upload, rule, upload.sign) == expected


_SIGNING_AGAIN_FAILURES: dict[str, tuple[Rule, tuple[str, int]]] = {
    # The part is already pinned, so the put is refused and the pinned row is read.
    "pinned_part_read_unavailable": (_when("get_item", row="PART#"), UNAVAILABLE),
    "pinned_part_is_gone": (_when("get_item", {}, row="PART#"), UNAVAILABLE),
}


@pytest.mark.parametrize("failure", sorted(_SIGNING_AGAIN_FAILURES))
def test_a_store_failure_while_signing_a_part_again_keeps_its_public_code(
    failure: str, _no_pause: None
) -> None:
    rule, expected = _SIGNING_AGAIN_FAILURES[failure]
    upload = _Upload()
    assert upload.start().status_code == 200
    assert upload.sign().status_code == 200

    assert _ruled_out(upload, rule, upload.sign) == expected


def test_a_part_signed_for_other_bytes_is_a_chunk_conflict() -> None:
    upload = _Upload()
    assert upload.start().status_code == 200
    assert upload.sign().status_code == 200

    assert _told(upload.sign(bytes(reversed(upload.data)))) == _CHUNK_CONFLICT


def test_a_pinned_part_whose_length_cannot_be_read_is_unavailable() -> None:
    upload = _Upload()
    assert upload.start().status_code == 200
    assert upload.sign().status_code == 200
    upload.part()["content_length"] = "long"

    assert _told(upload.sign()) == UNAVAILABLE


def test_an_upload_whose_window_cannot_be_read_is_a_server_error() -> None:
    """No route answers this one with a code: the row's refusal is not caught."""
    upload = _Upload()
    assert upload.start().status_code == 200
    upload.row()["usable_until"] = "soon"

    assert _told(upload.sign()) == _SERVER_ERROR
    assert _told(upload.complete()) == _SERVER_ERROR


_COMPLETION_FAILURES: dict[str, tuple[Rule, tuple[str, int]]] = {
    "upload_read_unavailable": (_when("get_item", row="META"), UNAVAILABLE),
    "part_listing_unavailable": (_when("query"), UNAVAILABLE),
    "part_listing_is_not_a_page": (_when("query", {"Items": "not a page"}), UNAVAILABLE),
    "part_listing_holds_a_malformed_part": (_when("query", _malformed_part), CONFLICT),
    "part_acknowledgement_unavailable": (_when("update_item", row="PART#"), UNAVAILABLE),
    "part_relisting_unavailable": (_when("query", from_call=2), UNAVAILABLE),
    "assembly_claim_unavailable": (_when("update_item", target="assembling"), UNAVAILABLE),
    "staging_completion_unavailable": (_when("update_item", target="validating"), UNAVAILABLE),
    "promotion_claim_unavailable": (_when("update_item", target="promoting"), UNAVAILABLE),
    "promotion_record_unavailable": (_when("update_item", target="validated"), UNAVAILABLE),
}


@pytest.mark.parametrize("failure", sorted(_COMPLETION_FAILURES))
def test_a_store_failure_while_completing_an_upload_keeps_its_public_code(
    failure: str, _no_pause: None
) -> None:
    rule, expected = _COMPLETION_FAILURES[failure]
    upload = _Upload()
    assert upload.start().status_code == 200
    upload.send()

    assert _ruled_out(upload, rule, upload.complete) == expected


def test_a_refused_file_that_cannot_be_marked_so_is_unavailable(_no_pause: None) -> None:
    upload = _Upload(b"not an image at all")
    assert upload.start().status_code == 200
    upload.send()

    assert (
        _ruled_out(upload, _when("update_item", target="invalid"), upload.complete) == UNAVAILABLE
    )


_RECOVERY_FAILURES: dict[str, tuple[str, Rule, tuple[str, int]]] = {
    # A completion that stopped before the named transition is taken up by the next one.
    "assembly_takeover_unavailable": (
        "validating",
        _when("update_item", row="META"),
        UNAVAILABLE,
    ),
    "promotion_takeover_unavailable": (
        "validated",
        _when("update_item", row="META"),
        UNAVAILABLE,
    ),
}


@pytest.mark.parametrize("failure", sorted(_RECOVERY_FAILURES))
def test_a_store_failure_while_recovering_a_completion_keeps_its_public_code(
    failure: str, _no_pause: None
) -> None:
    stopped_before, rule, expected = _RECOVERY_FAILURES[failure]
    upload = _Upload()
    assert upload.start().status_code == 200
    upload.send()
    assert _ruled_out(upload, _when("update_item", target=stopped_before), upload.complete) == (
        UNAVAILABLE
    )
    # The operation's lease has run out, so the next completion may take it over.
    upload.row()["operation_lease_expires_at"] = 1

    assert _ruled_out(upload, rule, upload.complete) == expected


# ── A ready upload, spent on a message or a reply ─────────────────────────────


def _ready_upload() -> _Upload:
    upload = _Upload()
    assert upload.start().status_code == 200
    upload.send()
    assert upload.complete().status_code == 200
    return upload


def _prepare(upload: _Upload) -> object:
    return attachment_service.prepare_message_attachments(
        [AttachmentReference(uploadId=upload.upload_id)], _actor()
    )


def test_a_ready_upload_that_cannot_be_read_makes_the_message_unavailable(
    _no_pause: None,
) -> None:
    upload = _ready_upload()
    upload.table.rule = _when("get_item", row="META")

    assert _question_boundary(lambda: _prepare(upload)) == UNAVAILABLE
    assert upload.table.ruled >= 1


def test_a_ready_upload_whose_window_cannot_be_read_is_not_found_by_the_message() -> None:
    upload = _ready_upload()
    upload.row()["usable_until"] = "soon"

    assert _question_boundary(lambda: _prepare(upload)) == CONFLICT


@pytest.mark.parametrize("version", [None, 0, "three", True], ids=repr)
def test_an_upload_that_cannot_be_spent_is_not_found_by_the_message(version: object) -> None:
    upload = _ready_upload()
    row = {**upload.row(), "version": version}

    assert (
        _question_boundary(
            lambda: attachment_service.bind_message_attachments(
                message_id="student-message-1",
                message_put=lambda ids, generation: {
                    "Put": {"Item": {"PK": "CONV#conv-1", "SK": "MSG#student-message-1"}}
                },
                conversation_id="conv-1",
                actor=_actor(),
                prepared=[("upload", row)],
                effective_plan="free_trial",
            )
        )
        == CONFLICT
    )


def test_a_reply_image_that_cannot_be_spent_is_answered_with_no_code() -> None:
    """A teacher's reply has no boundary of its own for this: it is a server error."""
    upload = _ready_upload()
    row = {**upload.row(), "version": 0}

    with pytest.raises(Exception) as refused:  # noqa: B017, PT011 - whichever the store raises
        attachment_service.reply_image_operations(
            [row],
            teacher_id=_actor().user_id,
            student_id="student-2",
            account_fence_generation=1,
            conversation_id="conv-1",
            message_id="reply-1",
        )

    assert not isinstance(refused.value, AttachmentDecisionError)


# ── Cleaning an upload ────────────────────────────────────────────────────────


def test_a_store_failure_while_cleaning_an_upload_is_tried_again(_no_pause: None) -> None:
    upload = _ready_upload()
    upload.row()["usable_until"] = 1
    upload.table.rule = _when("update_item", row="META")

    outcome = uploads.cleanup(
        dict(upload.row()),
        s3=upload.s3,
        settings=config.settings(),
        now=datetime(2030, 1, 1, tzinfo=UTC),
    )

    assert outcome == "retryable"
    assert upload.table.ruled >= 1

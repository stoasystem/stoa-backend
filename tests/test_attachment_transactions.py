"""How a message's binding transaction speaks to DynamoDB and reads its answer.

`attachment_repo.commit_message_attachment_transaction` sorts a refusal from the
error code and the ordered cancellation reasons alone. The transaction remembers
which of its operations charges the storage quota: that condition failing alone
is a quota the student is told about, any other condition a conflict it
conceals, and everything else a dependency the caller may retry (#657). Nothing
of the provider's message gets through. The quota condition and the read beside
the write are checked against moto, a real parser, since the table doubles never
parse a condition or serialize twice. Moved here from
`test_attachment_security.py` (#254).
"""

from collections.abc import Callable

import boto3
import pytest
from botocore.exceptions import ClientError
from moto import mock_aws

from stoa.db import table as db_table
from stoa.db.repositories import attachment_repo

OWNER = "student-1"
Outcome = attachment_repo.AttachmentTransactionOutcome


def _transaction_cancel_error(
    codes: list[str], *, include_private_diagnostics: bool = True
) -> ClientError:
    reasons: list[dict[str, object]] = []
    for index, code in enumerate(codes):
        reason: dict[str, object] = {"Code": code}
        if include_private_diagnostics:
            reason.update(
                {
                    "Message": f"provider-message-private-canary-{index}",
                    "Item": {
                        "PK": {"S": "UPLOAD#private-key-canary"},
                        "owner_id": {"S": "foreign-owner-private-canary"},
                        "immutable_object_key": {"S": "provider/private-coordinate"},
                    },
                }
            )
        reasons.append(reason)
    error = ClientError(
        {
            "Error": {
                "Code": "TransactionCanceledException",
                "Message": "Amazon DynamoDB private-provider-canary",
            },
        },
        "TransactWriteItems",
    )
    object.__setattr__(
        error,
        "response",
        {
            "Error": {
                "Code": "TransactionCanceledException",
                "Message": "Amazon DynamoDB private-provider-canary",
            },
            "CancellationReasons": reasons,
        },
    )
    return error


# The account fence check the gateway puts in front of the message's operations.
FENCE = 0


def _cancelled(marks: dict[int, str]) -> Callable[[int], Exception]:
    """A cancellation with `marks` as the reasons of those positions of what was sent.

    One reason per item sent, the fence check in front and the owner registry
    rows behind included, as DynamoDB gives them.
    """

    def error(sent: int) -> Exception:
        codes = ["None"] * sent
        for position, code in marks.items():
            codes[position] = code
        return _transaction_cancel_error(codes)

    return error


class _RefusingClient:
    def __init__(self, error: Callable[[int], Exception]) -> None:
        self.error = error

    def transact_write_items(self, *, TransactItems):
        raise self.error(len(TransactItems))


class _HighLevelRefusingTable:
    name = "private-table-name-canary"

    def __init__(self, error: Callable[[int], Exception]) -> None:
        self.client = _RefusingClient(error)

    def transact_write_items(self, *, TransactItems):
        return self.client.transact_write_items(TransactItems=TransactItems)


class _LowLevelRefusingTable:
    name = "private-table-name-canary"

    def __init__(self, error: Callable[[int], Exception]) -> None:
        self.client = _RefusingClient(error)
        self.meta = type("Meta", (), {"client": self.client})()


def _binding(*, fresh: bool = True) -> attachment_repo.MessageAttachmentTransaction:
    """A message bound to one saved attachment and, when `fresh`, one new file.

    With the question's own two operations behind, as `ask_question` hands them.
    """
    attachment = {
        "attachment_id": "attachment-fresh",
        "owner_id": OWNER,
        "student_id": OWNER,
        "entity_type": "attachment",
        "status": "active",
        "content_length": 40,
    }
    consume = {
        "Update": {
            "Key": {"PK": "UPLOAD#upload-1", "SK": "META"},
            "UpdateExpression": "SET #status=:consumed",
            "ConditionExpression": "#status=:validated",
            "ExpressionAttributeNames": {"#status": "status"},
            "ExpressionAttributeValues": {":consumed": "consumed", ":validated": "validated"},
        }
    }
    return attachment_repo.build_message_attachment_transaction(
        message_put={
            "Put": {
                "Item": {
                    "PK": "CONV#conv-1",
                    "SK": "MSG#message-1",
                    "entity_type": "conversation_message",
                    "student_id": OWNER,
                }
            }
        },
        fresh=[(consume, attachment)] if fresh else [],
        reused=[{"attachment_id": "attachment-saved", "owner_id": OWNER}],
        associations=[
            {
                **attachment_repo.association_key(
                    "attachment-saved", "conversation", "conv-1", "message-1"
                ),
                "entity_type": "attachment_association",
                "attachment_id": "attachment-saved",
                "owner_id": OWNER,
                "student_id": OWNER,
            }
        ],
        owner_id=OWNER,
        limit_bytes=100,
        now_iso="2026-07-17T00:00:00+00:00",
        trailing_operations=[
            {"Put": {"Item": {"PK": f"USAGE_LEDGER#{OWNER}", "SK": "EVENT#1"}}},
            {
                "Update": {
                    "Key": {"PK": "CONV#conv-1", "SK": "MESSAGE_COMMAND#key"},
                    "UpdateExpression": "SET #status=:committed",
                    "ConditionExpression": "#status=:claimed",
                    "ExpressionAttributeNames": {"#status": "status"},
                    "ExpressionAttributeValues": {":committed": "message_committed", ":claimed": "claimed"},
                }
            },
        ],
    )


def _outcome(
    transaction: attachment_repo.MessageAttachmentTransaction,
    error: Callable[[int], Exception],
    *,
    table: object | None = None,
) -> attachment_repo.AttachmentTransactionError:
    with pytest.raises(attachment_repo.AttachmentTransactionError) as captured:
        attachment_repo.commit_message_attachment_transaction(
            transaction,
            owner=OWNER,
            generation=1,
            table=table or _HighLevelRefusingTable(error),
        )
    return captured.value


def test_the_binding_transaction_knows_where_it_charges_the_storage_quota() -> None:
    transaction = _binding()
    position = transaction.storage_quota_position
    assert position is not None
    # After the message, the upload's consume, the attachment, the saved
    # attachment's reference and the association; before the question's own.
    assert position == 5 and len(transaction.operations) == 8
    charged = transaction.operations[position]["Update"]
    assert charged["Key"] == attachment_repo.storage_key(OWNER)
    assert charged["ExpressionAttributeValues"][":size"] == 40

    # A message that brings no fresh file charges nothing, so nothing of it can
    # be the quota's refusal.
    reuse_only = _binding(fresh=False)
    assert reuse_only.storage_quota_position is None
    assert all(
        operation.get("Update", {}).get("Key") != attachment_repo.storage_key(OWNER)
        for operation in reuse_only.operations
    )


@pytest.mark.parametrize("low_level", [False, True])
@pytest.mark.parametrize("failed", range(8))
def test_one_failed_condition_is_the_quota_only_at_the_quota_update_and_redacted(
    low_level, failed, monkeypatch
) -> None:
    """Storage full: the quota update's condition alone. Any other one is concealed."""
    transaction = _binding()
    error = _cancelled({FENCE + 1 + failed: "ConditionalCheckFailed"})
    table: object
    if low_level:
        table = _LowLevelRefusingTable(error)
        # Transactions go through a client built for the purpose, so the double
        # is supplied the same way rather than through the table's own client.
        monkeypatch.setattr(db_table, "client", lambda: table.client)
    else:
        table = _HighLevelRefusingTable(error)

    raised = _outcome(transaction, error, table=table)

    expected = (
        Outcome.QUOTA_EXCEEDED
        if failed == transaction.storage_quota_position
        else Outcome.CONCEALED_RESOURCE_CONFLICT
    )
    assert raised.outcome is expected
    rendered = str(raised)
    for canary in (
        "provider-message-private-canary",
        "private-key-canary",
        "foreign-owner-private-canary",
        "provider/private-coordinate",
        "Amazon DynamoDB",
        "private-table-name-canary",
    ):
        assert canary not in rendered


def test_the_quota_beside_another_failed_condition_is_a_concealed_conflict() -> None:
    """Hidden conflict: telling a student their storage is full would be half the answer."""
    transaction = _binding()
    quota = FENCE + 1 + (transaction.storage_quota_position or 0)

    both = _outcome(
        transaction,
        _cancelled({quota: "ConditionalCheckFailed", FENCE + 2: "ConditionalCheckFailed"}),
    )

    assert both.outcome is Outcome.CONCEALED_RESOURCE_CONFLICT


def test_a_message_without_a_fresh_file_is_never_told_its_storage_is_full() -> None:
    transaction = _binding(fresh=False)

    for failed in range(len(transaction.operations)):
        raised = _outcome(transaction, _cancelled({FENCE + 1 + failed: "ConditionalCheckFailed"}))
        assert raised.outcome is Outcome.CONCEALED_RESOURCE_CONFLICT


def test_an_account_fence_that_no_longer_holds_is_a_concealed_conflict() -> None:
    raised = _outcome(_binding(), _cancelled({FENCE: "ConditionalCheckFailed"}))

    assert raised.outcome is Outcome.CONCEALED_RESOURCE_CONFLICT


@pytest.mark.parametrize(
    "code",
    [
        "TransactionConflict",
        "ProvisionedThroughputExceeded",
        "ThrottlingError",
        # A reason that waiting will not fix, and one nobody has named yet: the
        # client is still told to retry - it has nothing better to do - and the
        # gateway writes the refusal down as an error (#271).
        "ValidationError",
        "ItemCollectionSizeLimitExceeded",
        "SomethingNew",
    ],
)
@pytest.mark.parametrize("beside_the_quota", [False, True])
def test_a_reason_that_is_no_condition_is_retryable_whatever_else_failed(
    code, beside_the_quota, monkeypatch
) -> None:
    """Retry: nothing was decided about the message, the quota's condition included."""
    monkeypatch.setattr(db_table, "_sleep", lambda _seconds: None)
    transaction = _binding()
    marks = {FENCE + 1: code}
    if beside_the_quota:
        marks[FENCE + 1 + (transaction.storage_quota_position or 0)] = "ConditionalCheckFailed"

    assert _outcome(transaction, _cancelled(marks)).outcome is Outcome.RETRYABLE_DEPENDENCY


def test_a_busy_account_fence_is_retryable(monkeypatch) -> None:
    monkeypatch.setattr(db_table, "_sleep", lambda _seconds: None)

    raised = _outcome(_binding(), _cancelled({FENCE: "TransactionConflict"}))

    assert raised.outcome is Outcome.RETRYABLE_DEPENDENCY


@pytest.mark.parametrize("reasons", ["none_named", "missing", "short"])
def test_a_cancellation_whose_reasons_cannot_be_read_is_retryable(reasons) -> None:
    def error(sent: int) -> Exception:
        if reasons == "missing":
            return ClientError(
                {"Error": {"Code": "TransactionCanceledException", "Message": "private"}},
                "TransactWriteItems",
            )
        if reasons == "short":
            # Fewer reasons than items: they cannot be lined up with the operations.
            return _transaction_cancel_error(["ConditionalCheckFailed"])
        return _transaction_cancel_error(["None"] * sent)

    assert _outcome(_binding(), error).outcome is Outcome.RETRYABLE_DEPENDENCY


def test_generic_transaction_client_error_is_retryable_and_redacted() -> None:
    error = ClientError(
        {
            "Error": {
                "Code": "InternalServerError",
                "Message": "raw-provider-reason-private-canary",
            }
        },
        "TransactWriteItems",
    )

    raised = _outcome(_binding(), lambda _sent: error)

    assert raised.outcome is Outcome.RETRYABLE_DEPENDENCY
    assert "raw-provider-reason-private-canary" not in str(raised)


def test_generic_transport_is_retryable_and_redacted() -> None:
    raised = _outcome(
        _binding(),
        lambda _sent: TimeoutError("generic-transaction-provider-table-private-canary"),
    )

    assert raised.outcome is Outcome.RETRYABLE_DEPENDENCY
    assert "private-canary" not in str(raised)


@pytest.mark.parametrize(
    "error,category",
    [
        (_cancelled({0: "ConditionalCheckFailed"}), "conditional_conflict"),
        (_cancelled({0: "TransactionConflict"}), "conditional_conflict"),
        (lambda _sent: TimeoutError("own-transaction-private-canary"), "dependency_failure"),
    ],
)
def test_the_attachments_own_unfenced_transaction_answers_with_the_repository_conflict(
    error, category
) -> None:
    """`transact` is what is left for letting go of a reference and finishing a deletion."""
    with pytest.raises(attachment_repo.AttachmentRepositoryConflict) as captured:
        attachment_repo.transact(
            [{"Delete": {"Key": {"PK": "ATTACHMENT#a", "SK": "REF#x"}}}],
            table=_HighLevelRefusingTable(error),
        )

    assert captured.value.category == category
    assert "private-canary" not in str(captured.value)


@mock_aws
def test_the_quota_condition_is_a_dialect_the_provider_speaks():
    """Against a parser, not a double: the condition must actually be valid.

    `used_bytes+:size<=:limit` is a syntax error - DynamoDB allows arithmetic
    only in an UpdateExpression's SET - so every attempt to attach a file to a
    message was answered 503 and the production table has never held one
    attachment row. The hand-written table doubles never parse a condition,
    which is how this shipped and stayed green.
    """
    table = boto3.resource("dynamodb", region_name="eu-central-2").create_table(
        TableName="quota-dialect",
        KeySchema=[
            {"AttributeName": "PK", "KeyType": "HASH"},
            {"AttributeName": "SK", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "PK", "AttributeType": "S"},
            {"AttributeName": "SK", "AttributeType": "S"},
        ],
        BillingMode="PAY_PER_REQUEST",
    )

    def charge(owner: str, size: int, limit: int) -> None:
        condition, headroom = attachment_repo._storage_quota_condition(limit, size)
        table.update_item(
            Key=attachment_repo.storage_key(owner),
            UpdateExpression=(
                "SET used_bytes=if_not_exists(used_bytes,:zero)+:size, limit_bytes=:limit"
            ),
            ConditionExpression=condition,
            ExpressionAttributeValues={
                ":zero": 0,
                ":size": size,
                ":limit": limit,
                ":headroom": headroom,
            },
        )

    charge("first-upload", 40, 100)
    assert table.get_item(Key=attachment_repo.storage_key("first-upload"))["Item"][
        "used_bytes"
    ] == 40

    # It still fits, and then it does not.
    charge("first-upload", 50, 100)
    with pytest.raises(ClientError) as refused:
        charge("first-upload", 50, 100)
    assert refused.value.response["Error"]["Code"] == "ConditionalCheckFailedException"

    # A file bigger than the whole quota is refused even with no usage row yet:
    # "nothing used so far" must not be what lets it through.
    with pytest.raises(ClientError) as oversized:
        charge("never-used", 200, 100)
    assert oversized.value.response["Error"]["Code"] == "ConditionalCheckFailedException"


@mock_aws
def test_reading_attachments_survives_the_resource_clients_second_serialization():
    """The read beside the write kept the client that serializes twice.

    `db_table.client` exists because the resource table's own client carries
    request transformations, so items already in wire format have every key
    turned into a map. That was known and worked around for `transact` while
    `get_attachments` went on using `target.meta.client`, and the fault sat
    unreachable until the first attachment row in the production table's
    history was written - then reading that conversation answered 500.

    A hand-written double cannot show this: the transformation belongs to
    boto3's resource, so the table has to be a real one.
    """
    resource = boto3.resource("dynamodb", region_name="eu-central-2")
    resource.create_table(
        TableName="stoa-main",
        KeySchema=[
            {"AttributeName": "PK", "KeyType": "HASH"},
            {"AttributeName": "SK", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "PK", "AttributeType": "S"},
            {"AttributeName": "SK", "AttributeType": "S"},
        ],
        BillingMode="PAY_PER_REQUEST",
    )
    table = resource.Table("stoa-main")
    attachment_id = "be47a9e0-0db5-52ea-937a-2a8dcea1baf7"
    table.put_item(
        Item={
            **attachment_repo.attachment_key(attachment_id),
            "entity_type": "attachment",
            "attachment_id": attachment_id,
            "owner_id": "student-1",
            "status": "active",
        }
    )

    found = attachment_repo.get_attachments([attachment_id], table=table)
    assert list(found) == [attachment_id]
    assert found[attachment_id]["owner_id"] == "student-1"

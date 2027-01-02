"""What an agent may ask the API function to do for an operator, and nothing else (#383).

An operator call is a direct invocation of the `stoa-api` function, made with the
operator's AWS SSO credentials by the local MCP server
(`scripts/stoa_admin_mcp.py`). This module is the contract both sides read: the
event key, how the caller proves who they are, and the closed list of
operations with their arguments. It imports nothing from the application, so the
MCP server can read it without loading the API.

Every operation says whether it only reads or changes data. One that changes
data takes a `dryRun` switch and tells the agent to confirm with the person
before it runs; `tests/test_operator_calls.py` holds both rules and the list
itself, so adding an operation is a decision a reviewer sees.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


# The top-level key of a direct invocation that is an operator call. API Gateway
# builds the top level of every event it sends itself, so no HTTP request can
# put this key there.
OPERATOR_CALL_KEY = "stoaOperatorCall"

# Who the audit trail names for every operator call; never a web account id.
OPERATOR_ACTOR_ID = "operator:agent_mcp"

# The caller proves who they are with a GetCallerIdentity request signed by
# their own SSO credentials, which the function sends to STS itself. Only the
# signature travels: the endpoint, the body and the content type are fixed here,
# so a signed request can only ever ask STS who signed it.
STS_BODY = "Action=GetCallerIdentity&Version=2011-06-15"
STS_CONTENT_TYPE = "application/x-www-form-urlencoded; charset=utf-8"
SIGNED_HEADERS = ("authorization", "x-amz-date", "x-amz-security-token")


def sts_endpoint(region: str) -> str:
    return f"https://sts.{region}.amazonaws.com/"


class Effect(StrEnum):
    READ = "read"
    WRITE = "write"


AccountRole = Literal["student", "parent", "teacher", "admin"]
AccountState = Literal[
    "invited",
    "pending_verification",
    "pending_review",
    "active",
    "suspended",
    "revoked",
    "archived",
    "provisioning_failed",
]


class _Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FindAccountsArguments(_Arguments):
    query: str | None = Field(
        default=None,
        max_length=120,
        description=(
            "Part of a name, email address, account number (e.g. S26-0001) or account id."
        ),
    )
    role: AccountRole | None = None
    status: AccountState | None = None
    limit: int = Field(default=20, ge=1, le=50)
    cursor: str | None = Field(
        default=None,
        max_length=2000,
        description="nextCursor from the previous page, to continue the same search.",
    )


# What an agent may open by invitation. Administrators are not on it: opening one
# stays with the console and the bootstrap script (#380, decision 3).
InvitableRole = Literal["student", "parent", "teacher"]
# The languages an activation email is written in (`locale_service.SUPPORTED_LOCALES`).
EmailLocale = Literal["de", "en", "fr", "it"]

DRY_RUN_DESCRIPTION = (
    "true: only report what would happen; nothing is created, sent or changed. "
    "false: do it. Run with true first and show the person the answer."
)
_EXPIRY_DESCRIPTION = (
    "How long the activation link stays valid, in seconds (60 to 1209600). "
    "Default 259200 (three days)."
)
_LOCALE_DESCRIPTION = (
    "Language of the activation email. Leave it out when the invitee's language is not "
    "known: the email then says everything in German, French, Italian and English."
)
_INVITATION_ID_DESCRIPTION = (
    "The invitation id, e.g. accountinvite_..., as get_account shows it."
)
_INVITED_ACCOUNT_NUMBER_DESCRIPTION = (
    "Account number of an invited account (e.g. S26-0001); its open invitation is used."
)


class InviteAccountArguments(_Arguments):
    role: InvitableRole
    email: str = Field(min_length=3, max_length=320)
    fullName: str = Field(default="", max_length=120)
    dateOfBirth: str | None = Field(
        default=None, max_length=32, description="YYYY-MM-DD, if known."
    )
    expirySeconds: int | None = Field(
        default=None, ge=60, le=1209600, description=_EXPIRY_DESCRIPTION
    )
    locale: EmailLocale | None = Field(default=None, description=_LOCALE_DESCRIPTION)
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


class SendTrialInvitationArguments(_Arguments):
    email: str = Field(min_length=3, max_length=320)
    locale: EmailLocale = Field(default="de", description="Language of the letter.")
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


class _InvitationKey(_Arguments):
    invitationId: str | None = Field(
        default=None, min_length=1, max_length=128, description=_INVITATION_ID_DESCRIPTION
    )
    accountNumber: str | None = Field(
        default=None,
        min_length=1,
        max_length=32,
        description=_INVITED_ACCOUNT_NUMBER_DESCRIPTION,
    )

    @model_validator(mode="after")
    def _exactly_one_key(self) -> "_InvitationKey":
        given = [value for value in (self.invitationId, self.accountNumber) if value]
        if len(given) != 1:
            raise ValueError("name exactly one of invitationId or accountNumber")
        return self


class ReissueInvitationArguments(_InvitationKey):
    expirySeconds: int | None = Field(
        default=None, ge=60, le=1209600, description=_EXPIRY_DESCRIPTION
    )
    locale: EmailLocale | None = Field(default=None, description=_LOCALE_DESCRIPTION)
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


class RevokeInvitationArguments(_InvitationKey):
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


class DeleteAccountArguments(_Arguments):
    accountNumber: str = Field(
        min_length=1,
        max_length=32,
        description="Account number of the account to delete, e.g. S26-0001.",
    )
    reason: str = Field(
        min_length=1,
        max_length=300,
        description=(
            "One sentence saying why, e.g. 'Parent asked by email to close the trial "
            "account.' Kept with the deletion record and the audit trail, so name no "
            "person and no address in it."
        ),
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)
    confirmAccountNumber: str | None = Field(
        default=None,
        max_length=32,
        description=(
            "Required when dryRun is false: the account number again, exactly as in "
            "accountNumber, typed after the person confirmed the dry run."
        ),
    )

    @model_validator(mode="after")
    def _reason_says_something(self) -> "DeleteAccountArguments":
        if not self.reason.strip():
            raise ValueError("reason must not be blank")
        return self


class _ParentStudentPair(_Arguments):
    parentAccountNumber: str = Field(
        min_length=1, max_length=32, description="Account number of the parent, e.g. P26-0001."
    )
    studentAccountNumber: str = Field(
        min_length=1, max_length=32, description="Account number of the student, e.g. S26-0001."
    )


class LinkParentStudentArguments(_ParentStudentPair):
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


class UnlinkParentStudentArguments(_ParentStudentPair):
    reason: str = Field(
        min_length=1,
        max_length=200,
        description=(
            "Why, e.g. 'Linked to the wrong child.' Kept in the audit trail; name no "
            "person and no address."
        ),
    )
    expectedLinkVersion: str | None = Field(
        default=None,
        max_length=64,
        description=(
            "Required when dryRun is false: the linkVersion the dry run showed. Refused "
            "if the link changed since."
        ),
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _reason_says_something(self) -> "UnlinkParentStudentArguments":
        if not self.reason.strip():
            raise ValueError("reason must not be blank")
        return self


class GetAccountArguments(_Arguments):
    userId: str | None = Field(default=None, min_length=1, max_length=128)
    accountNumber: str | None = Field(default=None, min_length=1, max_length=32)
    email: str | None = Field(default=None, min_length=3, max_length=254)

    @model_validator(mode="after")
    def _exactly_one_key(self) -> "GetAccountArguments":
        given = [value for value in (self.userId, self.accountNumber, self.email) if value]
        if len(given) != 1:
            raise ValueError("name exactly one of userId, accountNumber or email")
        return self


# The review states of the console's teacher application queue (#386).
TeacherApplicationReviewState = Literal["pending_review", "approved", "rejected"]


class ListTeacherApplicationsArguments(_Arguments):
    reviewState: TeacherApplicationReviewState = "pending_review"
    limit: int = Field(default=20, ge=1, le=50)


class CountReviewQueuesArguments(_Arguments):
    pass


class ReportEmailStatsArguments(_Arguments):
    weekStart: str = Field(
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="The Monday the weekly reports were written for, YYYY-MM-DD.",
    )


_PERIOD_ACCOUNT_DESCRIPTION = (
    "Account number of the student or parent whose usage period it is, e.g. P26-0001."
)
_EXPECTED_VERSION_DESCRIPTION = (
    "The usage period version get_usage_period or the dry run showed. Required when "
    "dryRun is false: the change is refused if the period moved since."
)
# The service's vocabulary (`usage_period.PeriodUnit`, `PeriodSource`,
# `PAYMENT_REFERENCE_MAX_LENGTH`); a test holds the two together.
PeriodUnit = Literal["months", "days"]
PeriodSource = Literal["paid", "gifted"]
# `models.billing.PurchasablePlanId`, held together by the same test.
PackageId = Literal["student", "teacher_supported", "online_classroom"]


class GetUsagePeriodArguments(_Arguments):
    accountNumber: str = Field(
        min_length=1, max_length=32, description=_PERIOD_ACCOUNT_DESCRIPTION
    )
    recordLimit: int = Field(
        default=10, ge=1, le=50, description="How many of the newest records to show."
    )
    cursor: str | None = Field(
        default=None,
        max_length=2048,
        description="nextCursor from the previous answer, for older records.",
    )


class GetTeacherHelpAllowanceArguments(_Arguments):
    accountNumber: str = Field(
        min_length=1,
        max_length=32,
        description="Account number of the student, e.g. S26-0001.",
    )


# `teacher_support_allowance_service.ASSIGNED_WEEKLY_CASES_MAXIMUM`; a test holds them together.
MAX_WEEKLY_CASES = 200


class SetTeacherHelpAllowanceArguments(_Arguments):
    accountNumber: str = Field(
        min_length=1,
        max_length=32,
        description="Account number of the student, e.g. S26-0001.",
    )
    weeklyCases: int | None = Field(
        default=None,
        ge=0,
        le=MAX_WEEKLY_CASES,
        description="Text answers a week. Leave it out to keep the figure as it is.",
    )
    weeklyClassroomCases: int | None = Field(
        default=None,
        ge=0,
        le=MAX_WEEKLY_CASES,
        description="Online classrooms a week. Leave it out to keep the figure as it is.",
    )
    reason: str = Field(
        min_length=1,
        max_length=200,
        description=(
            "Why, e.g. 'Bought the online classroom package.' Kept in the audit trail; "
            "name no person and no address."
        ),
    )
    expectedVersion: int | None = Field(
        default=None,
        ge=0,
        description=(
            "Required when dryRun is false: the version the dry run showed. Refused if "
            "the figures changed since."
        ),
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _changes_something_and_says_why(self) -> "SetTeacherHelpAllowanceArguments":
        if self.weeklyCases is None and self.weeklyClassroomCases is None:
            raise ValueError("give weeklyCases, weeklyClassroomCases or both")
        if not self.reason.strip():
            raise ValueError("reason must not be blank")
        return self


class ExtendUsagePeriodArguments(_Arguments):
    accountNumber: str = Field(
        min_length=1, max_length=32, description=_PERIOD_ACCOUNT_DESCRIPTION
    )
    unit: PeriodUnit = Field(description="A paid extension is counted in months.")
    amount: int = Field(ge=1, le=366)
    source: PeriodSource = Field(
        description="paid: an offline payment was received. gifted: no payment."
    )
    paymentReference: str | None = Field(
        default=None,
        max_length=200,
        description=(
            "Required when source is paid: the offline payment's reference as the "
            "bookkeeping knows it, e.g. an invoice number. No account or card numbers."
        ),
    )
    note: str | None = Field(
        default=None,
        max_length=1000,
        description="Optional note kept on the record; name no person and no address.",
    )
    packageId: PackageId | None = Field(
        default=None,
        description=(
            "The package paid for. Required on a parent's first paid extension, which "
            "emails the parent a welcome letter naming it. Never on a gift. It is kept "
            "on the record only and does not change the student's plan."
        ),
    )
    expectedVersion: int | None = Field(
        default=None, ge=0, description=_EXPECTED_VERSION_DESCRIPTION
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


class SetUsagePeriodArguments(_Arguments):
    accountNumber: str = Field(
        min_length=1, max_length=32, description=_PERIOD_ACCOUNT_DESCRIPTION
    )
    endsOn: date = Field(
        description="The last day the account may be used (YYYY-MM-DD, Zurich time)."
    )
    reason: str = Field(
        min_length=1,
        max_length=1000,
        description=(
            "Why the end date is put on this day, e.g. 'Corrects a month entered by "
            "mistake.' Kept on the record; name no person and no address."
        ),
    )
    expectedVersion: int | None = Field(
        default=None, ge=0, description=_EXPECTED_VERSION_DESCRIPTION
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


# -- curriculum (#426) ---------------------------------------------------------------

# The largest migration manifest one call carries, as compact JSON. A direct
# invocation takes at most 6 MB of payload; this leaves room for the rest of the
# call. The knowledge-base manifests run to a few hundred KB.
MAX_MANIFEST_BYTES = 4_000_000
# How many lessons one publish call moves. The run stops between lessons when it
# reaches this, and a new dry run and call go on from there.
MAX_PUBLISH_LESSONS = 60

_LESSON_ID_DESCRIPTION = "The lesson's publicLessonId, e.g. zap1-brueche-addieren-001."
_MIGRATION_ID_DESCRIPTION = (
    "The migrationId dry_run_curriculum_migration gave for the manifest, e.g. migration_..."
)
_MANIFEST_DESCRIPTION = (
    "The migration manifest, as the console's migration import takes it: source, "
    "operatorNote and lessons. At most 4 MB as JSON. The stoa-admin MCP server also "
    "takes manifestPath, a local .json file it reads into this field, so the agent "
    "need not paste it."
)
_LESSON_LIST_DESCRIPTION = "publicLessonIds; at most 500."


def _lesson_ids(values: list[str] | None) -> list[str] | None:
    if values is None:
        return None
    cleaned = [value.strip() for value in values]
    if any(not value for value in cleaned):
        raise ValueError("a publicLessonId must not be blank")
    return cleaned


class GetLessonStateArguments(_Arguments):
    publicLessonId: str = Field(min_length=1, max_length=160, description=_LESSON_ID_DESCRIPTION)
    auditLimit: int = Field(
        default=10, ge=0, le=50, description="How many of the newest lifecycle events to show."
    )


class GetMigrationArguments(_Arguments):
    migrationId: str = Field(min_length=1, max_length=64, description=_MIGRATION_ID_DESCRIPTION)


class DryRunCurriculumMigrationArguments(_Arguments):
    manifest: dict[str, Any] = Field(description=_MANIFEST_DESCRIPTION)


class ApplyCurriculumMigrationArguments(_Arguments):
    migrationId: str = Field(min_length=1, max_length=64, description=_MIGRATION_ID_DESCRIPTION)
    confirmationCode: str = Field(
        min_length=1,
        max_length=64,
        description="The confirmationCode the dry run gave for this same manifest.",
    )
    manifest: dict[str, Any] = Field(description=_MANIFEST_DESCRIPTION)
    confirmUpdates: list[str] = Field(
        default_factory=list,
        max_length=500,
        description=(
            "Required when the dry run listed `updates`: exactly those publicLessonIds, "
            "after the person agreed that each of those live lessons gets a new version. "
            "Leave empty when it listed none."
        ),
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _clean_updates(self) -> "ApplyCurriculumMigrationArguments":
        self.confirmUpdates = _lesson_ids(self.confirmUpdates) or []
        return self


class PublishCurriculumDraftsArguments(_Arguments):
    migrationId: str = Field(min_length=1, max_length=64, description=_MIGRATION_ID_DESCRIPTION)
    onlyLessonIds: list[str] | None = Field(
        default=None,
        max_length=500,
        description="Publish only these lessons of the migration. " + _LESSON_LIST_DESCRIPTION,
    )
    excludeLessonIds: list[str] = Field(
        default_factory=list,
        max_length=500,
        description="Leave these lessons of the migration out. " + _LESSON_LIST_DESCRIPTION,
    )
    confirmationCode: str | None = Field(
        default=None,
        max_length=64,
        description=(
            "Required when dryRun is false: the confirmationCode of the dry run the "
            "person agreed to. Refused if the plan changed since."
        ),
    )
    confirmReplacements: list[str] = Field(
        default_factory=list,
        max_length=500,
        description=(
            "Required when the dry run listed `replacements`: exactly those "
            "publicLessonIds, after the person agreed that each replaces the version "
            "students see now. Leave empty when it listed none."
        ),
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _clean_lists(self) -> "PublishCurriculumDraftsArguments":
        self.onlyLessonIds = _lesson_ids(self.onlyLessonIds)
        self.excludeLessonIds = _lesson_ids(self.excludeLessonIds) or []
        self.confirmReplacements = _lesson_ids(self.confirmReplacements) or []
        return self


class RollbackLessonArguments(_Arguments):
    publicLessonId: str = Field(min_length=1, max_length=160, description=_LESSON_ID_DESCRIPTION)
    versionId: str | None = Field(
        default=None,
        min_length=1,
        max_length=128,
        description=(
            "The version to put live again. Required when dryRun is false: the dry run's "
            "rollbackToVersionId. Leave it out of a dry run for the version that was live "
            "before the current one, or for a lesson taken offline the one that was live "
            "then."
        ),
    )
    reason: str = Field(
        min_length=1,
        max_length=300,
        description="Why, e.g. 'Exercise 3 has a wrong answer key.' Kept in the lesson's audit.",
    )
    expectedPublishedVersionId: str | None = Field(
        default=None,
        max_length=128,
        description=(
            "Required when dryRun is false: the live version the dry run showed. Leave "
            "it out when the dry run showed none, for a lesson that is offline. "
            "Refused if another version went live since."
        ),
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _reason_says_something(self) -> "RollbackLessonArguments":
        if not self.reason.strip():
            raise ValueError("reason must not be blank")
        return self


class WithdrawLessonArguments(_Arguments):
    publicLessonId: str = Field(min_length=1, max_length=160, description=_LESSON_ID_DESCRIPTION)
    reason: str = Field(
        min_length=1,
        max_length=300,
        description=(
            "Why, e.g. 'Every exercise is a twin of one in a ZAP lesson (#742).' Kept in "
            "the lesson's audit."
        ),
    )
    expectedPublishedVersionId: str | None = Field(
        default=None,
        max_length=128,
        description="Required when dryRun is false: the live version the dry run showed. "
        "Refused if another version went live since.",
    )
    withdrawnVersionId: str | None = Field(
        default=None,
        max_length=128,
        description="Instead of expectedPublishedVersionId when the dry run says "
        "finishesCutOffWithdrawal: the withdrawnVersionId it showed. Refused if the "
        "lesson has come back since.",
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _reason_says_something(self) -> "WithdrawLessonArguments":
        if not self.reason.strip():
            raise ValueError("reason must not be blank")
        return self


class ArchiveLessonVersionArguments(_Arguments):
    publicLessonId: str = Field(min_length=1, max_length=160, description=_LESSON_ID_DESCRIPTION)
    versionId: str = Field(
        min_length=1,
        max_length=128,
        description="The version to archive. Never the live one: students do not see it.",
    )
    reason: str = Field(
        min_length=1,
        max_length=300,
        description=(
            "Why, e.g. 'Draft from the superseded batch-3 import.' Kept in the lesson's audit."
        ),
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _reason_says_something(self) -> "ArchiveLessonVersionArguments":
        if not self.reason.strip():
            raise ValueError("reason must not be blank")
        return self


# -- explanations (#814) ------------------------------------------------------------

_UNIT_ID_DESCRIPTION = "The knowledge point (unit) the explanation teaches, e.g. math-fractions-intro."
_IMPORT_ID_DESCRIPTION = (
    "The importId dry_run_explanation_import gave for the manifest, e.g. explimport_..."
)
_EXPLANATION_MANIFEST_DESCRIPTION = (
    "The explanation manifest: operatorNote and explanations, a list of explanation "
    "documents ({unitId, form: steps|page, parts: [{id, heading?, blocks}]}), every text "
    "in de, en, fr and it. At most 100 explanations and 4 MB as JSON. The stoa-admin MCP "
    "server also takes manifestPath, a local .json file it reads into this field."
)
_UNIT_LIST_DESCRIPTION = "Unit ids; at most 100."


def _unit_ids(values: list[str] | None) -> list[str] | None:
    if values is None:
        return None
    cleaned = [value.strip() for value in values]
    if any(not value for value in cleaned):
        raise ValueError("a unit id must not be blank")
    return cleaned


class GetExplanationStateArguments(_Arguments):
    unitId: str = Field(min_length=1, max_length=160, description=_UNIT_ID_DESCRIPTION)
    auditLimit: int = Field(
        default=10, ge=0, le=50, description="How many of the newest publishes and withdrawals to show."
    )


class DryRunExplanationImportArguments(_Arguments):
    manifest: dict[str, Any] = Field(description=_EXPLANATION_MANIFEST_DESCRIPTION)


class ApplyExplanationImportArguments(_Arguments):
    importId: str = Field(min_length=1, max_length=64, description=_IMPORT_ID_DESCRIPTION)
    confirmationCode: str = Field(
        min_length=1,
        max_length=64,
        description="The confirmationCode the dry run gave for this same manifest.",
    )
    manifest: dict[str, Any] = Field(description=_EXPLANATION_MANIFEST_DESCRIPTION)
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)


class PublishExplanationDraftsArguments(_Arguments):
    importId: str = Field(min_length=1, max_length=64, description=_IMPORT_ID_DESCRIPTION)
    onlyUnitIds: list[str] | None = Field(
        default=None,
        max_length=100,
        description="Publish only these explanations of the import. " + _UNIT_LIST_DESCRIPTION,
    )
    excludeUnitIds: list[str] = Field(
        default_factory=list,
        max_length=100,
        description="Leave these explanations of the import out. " + _UNIT_LIST_DESCRIPTION,
    )
    confirmationCode: str | None = Field(
        default=None,
        max_length=64,
        description=(
            "Required when dryRun is false: the confirmationCode of the dry run the "
            "person agreed to. Refused if the plan changed since."
        ),
    )
    confirmReplacements: list[str] = Field(
        default_factory=list,
        max_length=100,
        description=(
            "Required when the dry run listed `replacements`: exactly those unit ids, "
            "after the person agreed that each replaces the explanation students read "
            "now. Leave empty when it listed none."
        ),
    )
    reason: str = Field(
        default="",
        max_length=300,
        description="Optional, e.g. 'Pilot: fractions and decimals.' Kept in each explanation's audit.",
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _clean_lists(self) -> "PublishExplanationDraftsArguments":
        self.onlyUnitIds = _unit_ids(self.onlyUnitIds)
        self.excludeUnitIds = _unit_ids(self.excludeUnitIds) or []
        self.confirmReplacements = _unit_ids(self.confirmReplacements) or []
        return self


class WithdrawExplanationArguments(_Arguments):
    unitId: str = Field(min_length=1, max_length=160, description=_UNIT_ID_DESCRIPTION)
    reason: str = Field(
        min_length=1,
        max_length=300,
        description="Why, e.g. 'The video in French has the wrong subtitles.' Kept in the audit.",
    )
    expectedPublishedVersionId: str | None = Field(
        default=None,
        max_length=128,
        description="Required when dryRun is false: the published version the dry run showed. "
        "Refused if another version went live since.",
    )
    dryRun: bool = Field(strict=True, description=DRY_RUN_DESCRIPTION)

    @model_validator(mode="after")
    def _reason_says_something(self) -> "WithdrawExplanationArguments":
        if not self.reason.strip():
            raise ValueError("reason must not be blank")
        return self


@dataclass(frozen=True, slots=True)
class OperationSpec:
    name: str
    effect: Effect
    title: str
    description: str
    arguments: type[BaseModel]
    # Takes something away that the person may still need (an invitation link, an account).
    destructive: bool = False

    def input_schema(self) -> dict[str, Any]:
        return self.arguments.model_json_schema()


OPERATIONS: tuple[OperationSpec, ...] = (
    OperationSpec(
        name="find_accounts",
        effect=Effect.READ,
        title="Find STOA accounts",
        description=(
            "Read only. Lists STOA accounts as the admin console does: account id, "
            "account number, name, email, role, account status, linked parent or "
            "student accounts, usage period end and any open invitation id. Filter by "
            "role, status and a text query matching name, email, account number or "
            "account id. Returns at most `limit` accounts; pass `nextCursor` back as "
            "`cursor` for the next page. Every call is recorded in the audit trail."
        ),
        arguments=FindAccountsArguments,
    ),
    OperationSpec(
        name="get_account",
        effect=Effect.READ,
        title="Show one STOA account",
        description=(
            "Read only. Shows one STOA account, named by exactly one of userId, "
            "accountNumber or email: the fields find_accounts lists, plus its usage "
            "period (end date, state, version), for a student the effective period and "
            "who pays for it, and its deletion: none, in_progress (with the accepted "
            "time) or completed. Every call is recorded in the audit trail."
        ),
        arguments=GetAccountArguments,
    ),
    OperationSpec(
        name="invite_account",
        effect=Effect.WRITE,
        title="Invite a STOA account",
        description=(
            "Changes data. Before calling, confirm with the person: show them the role, "
            "email address and email language, run with dryRun=true first, and only "
            "call with dryRun=false once they have said yes to that answer. Opens one "
            "student, parent or teacher account in state invited and emails its "
            "single-use activation link, as the admin console's invitation does. A dry "
            "run says what would be created and sent, or why it would be refused (for "
            "example the address already holds an account of that role, named by its "
            "account number). Answers with the account number, userId, role, status "
            "and invitation id; never the activation link. Every call, dry runs "
            "included, is recorded in the audit trail."
        ),
        arguments=InviteAccountArguments,
    ),
    OperationSpec(
        name="send_trial_invitation",
        effect=Effect.WRITE,
        title="Invite parents to try STOA",
        description=(
            "Changes data. Before calling, confirm with the person: show them the email "
            "address and language, run with dryRun=true first, and only call with "
            "dryRun=false once they have said yes to that answer. Emails one address the "
            "letter inviting parents to try STOA for free, with a link to the website's "
            "request form. Opens no account and carries no activation link: use "
            "invite_account for that. Refused when the address already holds a parent "
            "account. Every real run sends another email. Every call, dry runs included, "
            "is recorded in the audit trail, without the address."
        ),
        arguments=SendTrialInvitationArguments,
    ),
    OperationSpec(
        name="reissue_invitation",
        effect=Effect.WRITE,
        title="Reissue a STOA invitation",
        description=(
            "Changes data. Before calling, confirm with the person: run with "
            "dryRun=true first, show them the answer, and only call with dryRun=false "
            "once they have said yes. Replaces the open invitation of an account that "
            "is still invited (named by invitationId or accountNumber): the old "
            "activation link stops working and a new one is emailed; the account and "
            "its number stay. A dry run reports the invitation's current state and "
            "whether it can be reissued. Answers with the account number, userId, "
            "role, status and the new invitation id; never the activation link. Every "
            "call, dry runs included, is recorded in the audit trail."
        ),
        arguments=ReissueInvitationArguments,
        destructive=True,
    ),
    OperationSpec(
        name="revoke_invitation",
        effect=Effect.WRITE,
        title="Revoke a STOA invitation",
        description=(
            "Changes data. Before calling, confirm with the person: run with "
            "dryRun=true first, show them the answer, and only call with dryRun=false "
            "once they have said yes. Retires an unused invitation (named by "
            "invitationId or accountNumber) so its activation link stops working; the "
            "account itself stays invited. A dry run reports the invitation's current "
            "state and whether it can be revoked. Every call, dry runs included, is "
            "recorded in the audit trail."
        ),
        arguments=RevokeInvitationArguments,
        destructive=True,
    ),
    OperationSpec(
        name="delete_account",
        effect=Effect.WRITE,
        title="Delete a STOA account",
        description=(
            "Changes data. Irreversible. Before calling, confirm with the person: run "
            "with dryRun=true first, show them the whole answer, and only call with "
            "dryRun=false, repeating the number as confirmAccountNumber, once they have "
            "said yes to deleting that account. Deletes one student or parent account "
            "in any state except archived or provisioning_failed, or a teacher account "
            "that is still invited, through the same deletion pipeline as an account "
            "closing itself: its data is erased, its parent-student links end, and its "
            "email address is released once the deletion completes. Refused for a "
            "teacher past invited, an administrator or any account holding an admin "
            "capability, an account already being "
            "deleted, and an account with an active paid subscription (settle billing "
            "first). An open invitation is revoked as part of the deletion. A dry run "
            "shows the account number, role, state, linked accounts, usage period and "
            "whether it can be deleted, or why not. The real run answers with the "
            "deletion command id, accepted time and status; get_account then shows "
            "the deletion in progress and, later, completed. Every call, dry runs "
            "included, is recorded in the audit trail with its reason."
        ),
        arguments=DeleteAccountArguments,
        destructive=True,
    ),
    OperationSpec(
        name="link_parent_student",
        effect=Effect.WRITE,
        title="Link a STOA parent and student",
        description=(
            "Changes data. Gives the parent sight of the student's learning data. Before "
            "calling, confirm with the person: run with dryRun=true first, show them both "
            "accounts and the student's usage period before and after, and only call with "
            "dryRun=false once they have said yes. Links one parent and one student "
            "account as the admin console does: the link is active at once and nobody is "
            "asked to confirm it. A parent's usage period then reaches the student. Both "
            "accounts must be active, so an invited one is activated first. Refused when "
            "they are already linked or a request between them is still waiting. Every "
            "call, dry runs included, is recorded in the audit trail."
        ),
        arguments=LinkParentStudentArguments,
    ),
    OperationSpec(
        name="unlink_parent_student",
        effect=Effect.WRITE,
        title="End a STOA parent-student link",
        description=(
            "Changes data. Before calling, confirm with the person: run with dryRun=true "
            "first, show them both accounts and the student's usage period before and "
            "after (the student may lose access), and only call with dryRun=false, passing "
            "the linkVersion the dry run showed as expectedLinkVersion, once they have said "
            "yes. Ends the active link of one parent and one student, with a reason, as the "
            "admin console does: the parent no longer sees the student's data and the "
            "parent's usage period no longer reaches the student. Both accounts stay, and "
            "link_parent_student can link them again. Every call, dry runs included, is "
            "recorded in the audit trail."
        ),
        arguments=UnlinkParentStudentArguments,
        destructive=True,
    ),
    OperationSpec(
        name="list_teacher_applications",
        effect=Effect.READ,
        title="List teacher applications",
        description=(
            "Read only. Lists teacher applications in one review state (pending_review, "
            "approved or rejected; default pending_review), oldest first, as the "
            "console's reviewer queue does: application id, version, status, review "
            "state, submitted time, name, subjects and verified email. Never the "
            "applicant's statement, documents or attachments. Returns at most `limit` "
            "applications; `more` says whether there are others. Every call is "
            "recorded in the audit trail."
        ),
        arguments=ListTeacherApplicationsArguments,
    ),
    OperationSpec(
        name="count_review_queues",
        effect=Effect.READ,
        title="Count STOA review queues",
        description=(
            "Read only. Counts what is waiting for an administrator: teacher "
            "applications pending review, and moderation cases open or in review. "
            "Numbers only, no cases or applications. Every call is recorded in the "
            "audit trail."
        ),
        arguments=CountReviewQueuesArguments,
    ),
    OperationSpec(
        name="report_email_stats",
        effect=Effect.READ,
        title="Weekly report email statistics",
        description=(
            "Read only. Counts the weekly parent reports of one week (weekStart, the "
            "Monday, YYYY-MM-DD) by email delivery state: sent, failed, pending, "
            "notStarted and other, as the console's report operations list shows "
            "them. Covers weekly report emails only, not invitation or verification "
            "emails. Numbers only: no address, name or error text. `complete` is "
            "false if the count stopped before reading every report. Every call is "
            "recorded in the audit trail."
        ),
        arguments=ReportEmailStatsArguments,
    ),
    OperationSpec(
        name="get_usage_period",
        effect=Effect.READ,
        title="Show a STOA usage period",
        description=(
            "Read only. Shows the usage period of one student or parent account, named "
            "by accountNumber, as the admin console does: its own end date, state "
            "(active, expired or none) and version; the students it reaches with each "
            "one's effective period and who pays for it (for a parent, every child it "
            "is currently linked to; for a student, the student); and the newest set "
            "and extension records, `recordLimit` at a time (pass `nextCursor` back as "
            "`cursor` for older ones). Every call is recorded in the audit trail."
        ),
        arguments=GetUsagePeriodArguments,
    ),
    OperationSpec(
        name="get_teacher_help_allowance",
        effect=Effect.READ,
        title="Show a student's teacher-help requests this week",
        description=(
            "Read only. Shows, for one student named by accountNumber, how many "
            "requests for a human teacher this Zurich week (Monday to Monday) has "
            "used and how many are left, read the way the request route reads them. "
            "Text answers and online classrooms are two weekly allowances: the "
            "top-level weeklyCases, usedCases, remainingCases, canRequestNow and "
            "blockedReasons are the text answers, and classroom carries the same for "
            "online classrooms. Also resetsAt, the plan a parent's purchase gives "
            "(planId, else null) and the figures assigned to the student (by default "
            "or by an administrator), the account status and effective usage period. "
            "blockedReasons name account_not_active, usage_period_ended, "
            "teacher_support_allowance_exhausted or teacher_support_not_included. "
            "Every call is recorded in the audit trail."
        ),
        arguments=GetTeacherHelpAllowanceArguments,
    ),
    OperationSpec(
        name="set_teacher_help_allowance",
        effect=Effect.WRITE,
        title="Set a student's weekly teacher-help requests",
        description=(
            "Changes data. Before calling, confirm with the person: run with dryRun=true "
            "first, show them the weekly figures before and after and what is left this "
            "week, and only call with dryRun=false, passing the version the dry run showed "
            "as expectedVersion, once they have said yes. Sets how many text answers "
            "(weeklyCases) and online classrooms (weeklyClassroomCases) a student may ask "
            "a human teacher for each Zurich week, from this week on, as the admin console "
            "does; a figure left out stays. What this week already used still counts. 0 "
            "takes that kind of help away. When a parent's purchase sets the student's "
            "week, the figures are stored but do not apply while it stands, and "
            "`appliesNow` is false. Every call, dry runs included, is recorded in the "
            "audit trail."
        ),
        arguments=SetTeacherHelpAllowanceArguments,
        destructive=True,
    ),
    OperationSpec(
        name="extend_usage_period",
        effect=Effect.WRITE,
        title="Extend a STOA usage period",
        description=(
            "Changes data. Before calling, confirm with the person: run with "
            "dryRun=true first, show them the end date before and after and every "
            "student it reaches, and only call with dryRun=false, passing the version "
            "the dry run showed as expectedVersion, once they have said yes. Extends a "
            "student's or parent's usage period by months or days, counted from today "
            "or the current end, whichever is later, as the admin console does. A paid "
            "extension is counted in months and names its offline payment; a gift may "
            "be days. A parent's first paid extension also names packageId, and the "
            "real run then emails the parent the welcome letter; `welcomeEmail` answers "
            "sent, failed or null when none was due. A parent's period reaches each child it is currently linked to, "
            "unless the child's own or another parent's period ends later. A dry run "
            "answers with the period before and after and each student's effective "
            "period before and after; the real run also with the record it kept. Every "
            "call, dry runs included, is recorded in the audit trail."
        ),
        arguments=ExtendUsagePeriodArguments,
    ),
    OperationSpec(
        name="set_usage_period",
        effect=Effect.WRITE,
        title="Set a STOA usage period's end date",
        description=(
            "Changes data. Can end a period early. Before calling, confirm with the "
            "person: run with dryRun=true first, show them the end date before and "
            "after and every student it reaches (and who would lose access), and only "
            "call with dryRun=false, passing the version the dry run showed as "
            "expectedVersion, once they have said yes. Puts the end of a student's or "
            "parent's usage period on the given day, with a reason, as the admin "
            "console does: to correct a mistake or end a period early. A dry run "
            "answers with the period before and after and each student's effective "
            "period before and after; the real run also with the record it kept. Every "
            "call, dry runs included, is recorded in the audit trail."
        ),
        arguments=SetUsagePeriodArguments,
        destructive=True,
    ),
    OperationSpec(
        name="get_lesson_state",
        effect=Effect.READ,
        title="Show a curriculum lesson's versions",
        description=(
            "Read only. Shows one curriculum lesson, named by publicLessonId, as the "
            "console's curriculum desk does: the live version (publishedVersionId, the "
            "one students see, and the version that was live before it), whether its "
            "release was finished (releaseFinished), the version taken offline if it "
            "was (withdrawnVersionId), every version "
            "with its state (draft, in_review, changes_requested, approved, published, "
            "superseded or archived), title, migration and last change, and the newest "
            "lifecycle events. Lesson content and exercises are not included. Every "
            "call is recorded in the audit trail."
        ),
        arguments=GetLessonStateArguments,
    ),
    OperationSpec(
        name="get_migration",
        effect=Effect.READ,
        title="Show a curriculum migration",
        description=(
            "Read only. Shows the record of an applied curriculum migration, named by "
            "migrationId: status, source, who applied it and when, the summary, and "
            "each row's lesson, action (create, update or skip), status and the "
            "version it wrote, with the version that was live before it. Every call is "
            "recorded in the audit trail."
        ),
        arguments=GetMigrationArguments,
    ),
    OperationSpec(
        name="dry_run_curriculum_migration",
        effect=Effect.READ,
        title="Check a curriculum migration manifest",
        description=(
            "Read only. Writes no content. Checks a migration manifest as the console's "
            "migration dry run does and answers with its migrationId and "
            "confirmationCode, a summary, and each row's action: create (a new lesson), "
            "update (a new version of a lesson that is live now), skip (content "
            "unchanged), error (validation issues) or conflict (expectedPublishedVersionId "
            "does not match, or the row is marked publish). `updates` lists every update row with the version live "
            "now: show it to the person on its own, because applying writes a new "
            "version of each and publishing replaces what students see. "
            "`publishReady` is false while there are errors or conflicts. Every call is "
            "recorded in the audit trail."
        ),
        arguments=DryRunCurriculumMigrationArguments,
    ),
    OperationSpec(
        name="apply_curriculum_migration",
        effect=Effect.WRITE,
        title="Import a curriculum migration as drafts",
        description=(
            "Changes data. Before calling, confirm with the person: run "
            "dry_run_curriculum_migration (or this with dryRun=true), show them the "
            "summary and every row in `updates`, and only call with dryRun=false, "
            "passing the migrationId and confirmationCode of that dry run and, in "
            "confirmUpdates, exactly the lessons `updates` listed, once they have said "
            "yes. Imports the manifest as drafts: every create and update row becomes a "
            "new draft version, nothing goes live, and rows marked publish in the "
            "manifest are refused (publish with publish_curriculum_drafts instead). "
            "Refused while the manifest has errors or conflicts, when the code does "
            "not match the manifest, or when confirmUpdates is not exactly the update "
            "rows. Applying the same manifest again changes nothing and says so. Every "
            "call, dry runs included, is recorded in the audit trail with the migration."
        ),
        arguments=ApplyCurriculumMigrationArguments,
    ),
    OperationSpec(
        name="publish_curriculum_drafts",
        effect=Effect.WRITE,
        title="Publish a curriculum migration's drafts",
        description=(
            "Changes data. Students see the result. Before calling, confirm with the "
            "person: run with dryRun=true first, show them how many lessons would go "
            "live, which are skipped and why, and every row in `replacements`, and only "
            "call with dryRun=false, passing the dry run's confirmationCode and, in "
            "confirmReplacements, exactly the lessons `replacements` listed, once they "
            "have said yes. Moves the drafts an applied migration wrote (narrowed by "
            "onlyLessonIds and excludeLessonIds) through review, approval and "
            "publication, lesson after lesson, as the console's buttons do; a lesson "
            "already published, sent back for changes or failing validation is skipped. "
            "A lesson whose publication was cut off is listed as publish_unfinished and "
            "published again, which finishes it. "
            "A replacement is published only if the version live when the migration "
            "was applied is still live. The first refusal, such as another version "
            "having gone live in between, stops the run there: the answer says which "
            "lessons were published and where it stopped; run the dry run again to go "
            "on. One call publishes at most 60 lessons and pauses after about 18 seconds, saying where; a new dry run goes on from there. Every call, dry runs included, is "
            "recorded in the audit trail with the migration and the lessons."
        ),
        arguments=PublishCurriculumDraftsArguments,
    ),
    OperationSpec(
        name="rollback_lesson",
        effect=Effect.WRITE,
        title="Roll back a curriculum lesson",
        description=(
            "Changes data. Students see the result. Before calling, confirm with the "
            "person: run with dryRun=true first, show them which version is live now "
            "and which would be live after, and only call with dryRun=false, passing "
            "the latter as versionId and the former as expectedPublishedVersionId, once "
            "they have said yes. Puts an earlier version of one lesson live again, as "
            "the console's rollback does: by default the version that was live before "
            "the current one, or the versionId given. Also brings back a lesson that "
            "was taken offline, by default the version that was live then; once back, the "
            "lesson has no default and the version has to be named. Refused if "
            "another version went live since the dry run, or if another lesson has taken "
            "an exercise id the version uses. A call that was cut off can be sent again "
            "as it was: it finishes the release (`finishesCutOffRelease`). Every call, dry runs included, is recorded in the "
            "audit trail with its reason."
        ),
        arguments=RollbackLessonArguments,
        destructive=True,
    ),
    OperationSpec(
        name="archive_lesson_version",
        effect=Effect.WRITE,
        title="Archive a curriculum lesson version",
        description=(
            "Changes data. Students see no change. Before calling, confirm with the "
            "person: run with dryRun=true first, show them the version (state, title, "
            "migration, when it was made) next to the live one, and only call with "
            "dryRun=false once they have said yes. Archives one version of a lesson that "
            "is not live, such as a draft an older import left behind, as the console's "
            "archive does, so nobody can send it to review by mistake. Refused for the "
            "live version, for a version already archived, and while the lesson has "
            "active assignments (the dry run says so). There is no unarchive. Every "
            "call, dry runs included, is recorded in the audit trail with its reason."
        ),
        arguments=ArchiveLessonVersionArguments,
        destructive=True,
    ),
    OperationSpec(
        name="withdraw_lesson",
        effect=Effect.WRITE,
        title="Take a curriculum lesson offline",
        description=(
            "Changes data. Students see the result. Before calling, confirm with the "
            "person: run with dryRun=true first, show them the live version (title, "
            "migration, exercises) that would go offline, and only call with "
            "dryRun=false, passing the live version the dry run showed as "
            "expectedPublishedVersionId, once they have said yes. Takes a live lesson "
            "out of practice: the lesson and its exercises disappear for students, the "
            "live version is archived and the exercise ids are freed. Answers, review "
            "cards and progress are kept; a review card whose exercise is gone is no "
            "longer offered. For a lesson that should not exist any more, such as a "
            "practice set whose exercises all live on in another lesson. Refused if "
            "another version went live since the dry run, for a lesson with no live "
            "version, and while the lesson has active assignments (the dry run says "
            "so). A call that was cut off can be sent again as it was: it finishes the "
            "withdrawal (`finishesCutOffWithdrawal`). To bring the lesson back, use "
            "rollback_lesson. Every call, dry runs included, is "
            "recorded in the audit trail with its reason."
        ),
        arguments=WithdrawLessonArguments,
        destructive=True,
    ),
    OperationSpec(
        name="get_explanation_state",
        effect=Effect.READ,
        title="Show an explanation's versions",
        description=(
            "Read only. Shows the explanation of one knowledge point, named by unitId: "
            "its constellation zone, the version students read (liveVersionId, null when "
            "none is published), every version newest first with the languages it lacks "
            "and whether it has a video, and the newest publishes and withdrawals. Every "
            "call is recorded in the audit trail."
        ),
        arguments=GetExplanationStateArguments,
    ),
    OperationSpec(
        name="dry_run_explanation_import",
        effect=Effect.READ,
        title="Check an explanation manifest",
        description=(
            "Read only. Checks an explanation manifest without writing anything and "
            "answers with an importId, a confirmationCode, a summary and each row's "
            "action: create (the knowledge point has no explanation yet), update (a new "
            "version), skip (the same as its newest version) or error (with the fields "
            "and codes at fault, e.g. a block type that does not exist or a unit on no "
            "constellation zone). missingLocales lists, per language, the fields with "
            "nothing in it: such a draft can be imported but not published. Every call "
            "is recorded in the audit trail."
        ),
        arguments=DryRunExplanationImportArguments,
    ),
    OperationSpec(
        name="apply_explanation_import",
        effect=Effect.WRITE,
        title="Import explanations as drafts",
        description=(
            "Changes data. Students see no change. Before calling, confirm with the "
            "person: run dry_run_explanation_import (or this with dryRun=true), show them "
            "the summary and the rows, and only call with dryRun=false, passing the same "
            "manifest, importId and confirmationCode, once they have said yes. Writes "
            "the new versions as drafts; refused while any row has an error. Importing "
            "the same manifest again changes nothing. Publish with "
            "publish_explanation_drafts. Every call, dry runs included, is recorded in "
            "the audit trail."
        ),
        arguments=ApplyExplanationImportArguments,
    ),
    OperationSpec(
        name="publish_explanation_drafts",
        effect=Effect.WRITE,
        title="Publish an import's explanations",
        description=(
            "Changes data. Students see the result. Before calling, confirm with the "
            "person: run with dryRun=true first, show them which explanations would be "
            "published (toPublish), which replace one students read now (replacements), "
            "and which are blocked because a language is missing (blocked, with what is "
            "missing), and only call with dryRun=false, passing the dry run's "
            "confirmationCode and, in confirmReplacements, exactly the replacements, "
            "once they have said yes. Refused while any selected explanation lacks "
            "anything in de, en, fr or it, including a video's address or subtitles: "
            "leave it out with excludeUnitIds or import it again complete. Publishes one "
            "explanation after another and stops at the first that changed since the "
            "dry run, saying how far it got. Every call, dry runs included, is recorded "
            "in the audit trail."
        ),
        arguments=PublishExplanationDraftsArguments,
    ),
    OperationSpec(
        name="withdraw_explanation",
        effect=Effect.WRITE,
        title="Withdraw an explanation",
        description=(
            "Changes data. Students see the result. Before calling, confirm with the "
            "person: run with dryRun=true first, show them the published version that "
            "would be withdrawn, and only call with dryRun=false, passing that version "
            "as expectedPublishedVersionId, once they have said yes. The explanation "
            "disappears from the students' table of contents and can no longer be "
            "opened; its drafts and the students' read marks are kept. To bring it back, "
            "publish a draft again. Refused if another version went live since the dry "
            "run. Every call, dry runs included, is recorded in the audit trail with its "
            "reason."
        ),
        arguments=WithdrawExplanationArguments,
        destructive=True,
    ),
)

OPERATIONS_BY_NAME: dict[str, OperationSpec] = {spec.name: spec for spec in OPERATIONS}

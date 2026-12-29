import base64
import binascii
from dataclasses import dataclass
import hashlib
import re
import threading
from typing import Dict, List, Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


LOCAL_REPORTS_BUCKET_PLACEHOLDER = "stoa-reports"
PRODUCTION_ENVIRONMENTS = {"production", "prod"}
UPLOAD_INTENT_TTL_SECONDS = 1800
# How long an upload row stays on the table once it has ended (#250): the
# table's TTL attribute is `expires_at`, so it is set only then, never while
# the upload is in use. The usable window is `usable_until`.
UPLOAD_ROW_RETENTION_SECONDS = 7 * 24 * 3600
IMAGE_MAX_BYTES = 10 * 1024 * 1024
DOCUMENT_MAX_BYTES = 50 * 1024 * 1024
IMAGE_MAX_EDGE = 4096
# Claude takes at most 5 MiB of base64 for one image, which is 3.75 MiB of the
# image itself. A conversation image is handed to the model whole, so a larger
# one is refused before the message is sent.
MODEL_IMAGE_MAX_BYTES = 5 * 1024 * 1024 * 3 // 4
# Bedrock refuses an InvokeModel body over 25,000,000 bytes. Four full-size
# images are 20 MiB of base64 (about 21 MB), which leaves room for the prompt,
# the history and any document text in the same request.
MESSAGE_IMAGES_MAX_BYTES = 4 * MODEL_IMAGE_MAX_BYTES
FREE_STORAGE_BYTES = 5 * 1024 * 1024 * 1024
PAID_STORAGE_BYTES = 15 * 1024 * 1024 * 1024
# Switzerland puts majority at 18. Another jurisdiction may put it elsewhere, so
# every decision reads this setting instead of writing the number down again.
# STOA assigns accounts; it does not sell them, and for now it will not. One
# name for the freeze, read by the routers that refuse and by the services that
# must not answer with facts those routes refuse -- a service importing a router
# to find out would be the dependency running backwards.
BILLING_AND_SUBSCRIPTION_ENABLED = False

ADULT_AGE_YEARS = 18
DEVELOPMENT_AUDIT_KEY = "stoa-development-authorization-audit-key-change-me"
AUDIT_KEY_MINIMUM_BYTES = 32
_AUDIT_PLACEHOLDER_MARKERS = (
    "changeme",
    "default",
    "development",
    "example",
    "insecure",
    "placeholder",
    "sample",
)


@dataclass(frozen=True, slots=True)
class ValidatedAuthorizationAuditKey:
    key_id: str
    secret: bytes


def _audit_key_error(category: str) -> ValueError:
    """Return a category-only error that is safe to log during startup."""
    return ValueError(f"authorization_audit_key_{category}")


def parse_authorization_audit_secret(secret: str) -> bytes:
    """Decode one audit secret without silently accepting malformed encodings."""
    value = str(secret)
    try:
        if value.startswith("hex:"):
            encoded = value[4:]
            if not encoded or len(encoded) % 2 or not re.fullmatch(r"[0-9a-fA-F]+", encoded):
                raise _audit_key_error("malformed")
            return bytes.fromhex(encoded)
        if value.startswith("base64:"):
            encoded = value[7:]
            if not encoded:
                raise _audit_key_error("malformed")
            return base64.b64decode(encoded, validate=True)
        return value.encode("utf-8")
    except (binascii.Error, UnicodeError) as exc:
        raise _audit_key_error("malformed") from exc


def _has_repeated_pattern(material: bytes) -> bool:
    return any(
        len(material) % width == 0 and material == material[:width] * (len(material) // width)
        for width in range(1, min(8, len(material) // 2) + 1)
    )


def validate_authorization_audit_keyring(
    active_key_id: str,
    active_secret: str,
    previous_keys: Dict[str, str] | None = None,
    *,
    allow_development_default: bool = False,
) -> tuple[ValidatedAuthorizationAuditKey, tuple[ValidatedAuthorizationAuditKey, ...]]:
    """Normalize and validate a unique, 256-bit-or-stronger audit keyring."""
    raw_entries = [(active_key_id, active_secret), *((previous_keys or {}).items())]
    validated: list[ValidatedAuthorizationAuditKey] = []
    key_ids: set[str] = set()
    material_digests: set[bytes] = set()

    for raw_key_id, raw_secret in raw_entries:
        key_id = str(raw_key_id).strip()
        if not key_id:
            raise _audit_key_error("id_missing")
        if key_id in key_ids:
            raise _audit_key_error("id_duplicate")

        secret_text = str(raw_secret)
        if allow_development_default and len(raw_entries) == 1 and secret_text == DEVELOPMENT_AUDIT_KEY:
            material = secret_text.encode("utf-8")
        else:
            material = parse_authorization_audit_secret(secret_text)
            marker_text = "".join(chr(byte).lower() for byte in material if chr(byte).isalnum())
            if len(material) < AUDIT_KEY_MINIMUM_BYTES:
                raise _audit_key_error("weak")
            if len(set(material)) < 8 or _has_repeated_pattern(material):
                raise _audit_key_error("weak")
            if secret_text == DEVELOPMENT_AUDIT_KEY or any(
                marker in marker_text for marker in _AUDIT_PLACEHOLDER_MARKERS
            ):
                raise _audit_key_error("placeholder")

        digest = hashlib.sha256(material).digest()
        if digest in material_digests:
            raise _audit_key_error("material_duplicate")
        key_ids.add(key_id)
        material_digests.add(digest)
        validated.append(ValidatedAuthorizationAuditKey(key_id, material))

    return validated[0], tuple(validated[1:])


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        hide_input_in_errors=True,
    )

    # App
    environment: str = "development"
    # Exact origins only. The preview hostname serves the frontend redesign
    # against this same API; it is listed here rather than through
    # CORS_ORIGINS because that variable replaces the whole list, and a list
    # written without the production origin shuts production out.
    cors_origins: List[str] = [
        "http://localhost:5173",
        "https://app.stoaedu.ch",
        "https://app-planet.stoaedu.ch",
    ]
    # Origin used to build links inside outbound email. Must be an exact origin so a
    # misconfigured value cannot redirect an activation link to an attacker host.
    app_base_url: str = "https://app.stoaedu.ch"
    # Origin of this API, for the RFC 8058 one-click unsubscribe address in the
    # `List-Unsubscribe` header of notification emails (#363): a mail client POSTs
    # to it directly, so it cannot go through the frontend.
    api_base_url: str = "https://api.stoaedu.ch"

    # AWS
    aws_region: str = "eu-central-2"
    aws_account_id: str = ""
    # Set by Lambda, not by us: "snap-start" while a SnapStart snapshot is being
    # made (#828). `stoa.startup` reads it.
    aws_lambda_initialization_type: str = ""

    # DynamoDB
    dynamodb_table_name: str = "stoa-main"
    # Measure what each HTTP request reads from the table (#610): every read
    # asks for its consumed capacity and the request ends with one
    # `dynamodb_read_metering` log line. Off unless DYNAMODB_READ_METERING=true;
    # meant to be switched on for a measurement and off again.
    dynamodb_read_metering: bool = False

    # A chat help request no teacher took within this long is ended by the
    # dispatch sweep and its weekly case given back (#87).
    teacher_help_expiry_seconds: int = 24 * 60 * 60
    # One nobody could be offered, waiting longer than this, is reported to
    # operations by every dispatch sweep until it is taken or ends (#88).
    teacher_help_alert_after_seconds: int = 30 * 60

    # S3
    s3_images_bucket: str = "stoa-images"
    s3_reports_bucket: str = LOCAL_REPORTS_BUCKET_PLACEHOLDER
    s3_presign_expiry_seconds: int = 300
    upload_intent_ttl_seconds: int = UPLOAD_INTENT_TTL_SECONDS
    image_max_bytes: int = IMAGE_MAX_BYTES
    document_max_bytes: int = DOCUMENT_MAX_BYTES
    image_max_edge: int = IMAGE_MAX_EDGE
    # Where a student or parent whose usage period is ending writes to renew it
    # (#239); payment is offline, so this address is the whole renewal flow.
    renewal_contact_email: str = "info@stoaedu.ch"
    adult_age_years: int = ADULT_AGE_YEARS
    free_attachment_storage_bytes: int = FREE_STORAGE_BYTES
    paid_attachment_storage_bytes: int = PAID_STORAGE_BYTES
    immutable_audit_storage_mode: str = "disabled"
    immutable_audit_storage_cdk_managed: bool = False
    immutable_audit_storage_resource: str = ""
    immutable_audit_storage_prefix: str = ""

    # Cognito
    cognito_user_pool_id: str = ""
    cognito_student_client_id: str = ""
    cognito_parent_client_id: str = ""
    cognito_teacher_client_id: str = ""
    cognito_admin_client_id: str = ""
    cognito_allowed_issuers: List[str] = []
    cognito_access_client_ids: List[str] = []
    cognito_jwks_connect_timeout_seconds: float = 2.0
    cognito_jwks_read_timeout_seconds: float = 3.0
    cognito_jwks_ttl_seconds: int = 300
    cognito_jwks_max_stale_seconds: int = 900
    # One wasted JWKS fetch per issuer per window; a real rotation is still
    # discovered on its first request.
    cognito_jwks_unknown_kid_cooldown_seconds: int = 30
    # 72 hours: the invitation is delivered by email, so it must survive a human
    # round-trip. It stays single-use and same-email bound regardless of lifetime.
    teacher_activation_invitation_expiry_seconds: int = 259200

    # Authorization evidence. Production must replace the local-only key.
    authorization_audit_active_key_id: str = "development-v1"
    authorization_audit_active_key: str = DEVELOPMENT_AUDIT_KEY
    authorization_audit_previous_keys: Dict[str, str] = {}
    authorization_audit_probe_window_seconds: int = 300
    authorization_audit_probe_ttl_seconds: int = 86400
    authorization_audit_probe_count_cap: int = 100
    authorization_audit_probe_id_cap: int = 256

    @property
    def allowed_cognito_issuers(self) -> tuple[str, ...]:
        configured = tuple(value.strip().rstrip("/") for value in self.cognito_allowed_issuers)
        if configured:
            return configured
        if not self.cognito_user_pool_id.strip():
            return ()
        return (
            f"https://cognito-idp.{self.aws_region}.amazonaws.com"
            f"/{self.cognito_user_pool_id.strip()}",
        )

    @property
    def allowed_cognito_access_clients(self) -> tuple[str, ...]:
        configured = tuple(value.strip() for value in self.cognito_access_client_ids)
        if configured:
            return configured
        return tuple(
            value.strip()
            for value in (
                self.cognito_student_client_id,
                self.cognito_parent_client_id,
                self.cognito_teacher_client_id,
                self.cognito_admin_client_id,
            )
            if value.strip()
        )

    @model_validator(mode="after")
    def validate_cognito_security_configuration(self) -> "Settings":
        issuers = self.allowed_cognito_issuers
        clients = self.allowed_cognito_access_clients
        if len(set(issuers)) != len(issuers) or len(set(clients)) != len(clients):
            raise ValueError("Cognito issuer and access-client allowlists must be unique")
        if any(not value.startswith("https://") for value in issuers):
            raise ValueError("Cognito issuers must be absolute HTTPS URLs")
        if self.cognito_jwks_connect_timeout_seconds <= 0 or self.cognito_jwks_read_timeout_seconds <= 0:
            raise ValueError("Cognito JWKS timeouts must be positive")
        if self.cognito_jwks_ttl_seconds <= 0:
            raise ValueError("Cognito JWKS TTL must be positive")
        if self.cognito_jwks_max_stale_seconds < self.cognito_jwks_ttl_seconds:
            raise ValueError("Cognito JWKS maximum stale window must be at least its TTL")
        if not 0 < self.cognito_jwks_unknown_kid_cooldown_seconds <= self.cognito_jwks_ttl_seconds:
            raise ValueError("Cognito JWKS unknown-kid cooldown must be positive and at most its TTL")
        if self.is_production and (not issuers or not clients):
            raise ValueError("Production requires Cognito issuer and access-client allowlists")
        if self.is_production:
            validate_authorization_audit_keyring(
                self.authorization_audit_active_key_id,
                self.authorization_audit_active_key,
                self.authorization_audit_previous_keys,
            )
        else:
            # Local startup keeps the explicit development-only default. Any
            # configured keyring still follows the production parsing contract.
            validate_authorization_audit_keyring(
                self.authorization_audit_active_key_id,
                self.authorization_audit_active_key,
                self.authorization_audit_previous_keys,
                allow_development_default=True,
            )
        if self.authorization_audit_probe_window_seconds <= 0:
            raise ValueError("Authorization audit probe window must be positive")
        if self.authorization_audit_probe_ttl_seconds < self.authorization_audit_probe_window_seconds:
            raise ValueError("Authorization audit probe TTL must cover at least one window")
        if self.authorization_audit_probe_count_cap <= 0 or self.authorization_audit_probe_id_cap <= 0:
            raise ValueError("Authorization audit probe bounds must be positive")
        return self

    @model_validator(mode="after")
    def validate_source_bucket_and_analytics_limits(self) -> "Settings":
        if self.trusted_proxy_hops < 0:
            raise ValueError("trusted_proxy_hops must not be negative")
        if self.analytics_ingest_window_seconds <= 0:
            raise ValueError("analytics_ingest_window_seconds must be positive")
        if self.analytics_ingest_max_events_per_window <= 0:
            raise ValueError("analytics_ingest_max_events_per_window must be positive")
        if self.analytics_payload_max_entries <= 0:
            raise ValueError("analytics_payload_max_entries must be positive")
        if self.analytics_payload_max_value_length <= 0:
            raise ValueError("analytics_payload_max_value_length must be positive")
        if min(
            self.upload_code_window_seconds,
            self.upload_code_refusals_max_per_window,
            self.upload_code_refusals_hard_max_per_window,
            self.upload_code_issue_max_per_window,
        ) <= 0:
            raise ValueError("upload code limits must be positive")
        return self

    @model_validator(mode="after")
    def validate_image_moderation_configuration(self) -> "Settings":
        # ADR-010 allows images to be processed in the EU and nowhere else.
        if not re.fullmatch(r"eu-[a-z]+-\d", self.image_moderation_region):
            raise ValueError("image_moderation_region must be an EU region")
        if not 0 < self.image_moderation_min_confidence <= 100:
            raise ValueError("image_moderation_min_confidence must be in (0, 100]")
        if not self.image_moderation_blocked_labels:
            raise ValueError("image_moderation_blocked_labels must not be empty")
        return self

    @model_validator(mode="after")
    def validate_billing_callback_configuration(self) -> "Settings":
        from stoa.services.billing_callback_service import BillingWebOriginPolicy

        BillingWebOriginPolicy.from_settings(self)
        return self

    @model_validator(mode="after")
    def validate_plan_identity_configuration(self) -> "Settings":
        if self.free_attachment_storage_bytes != FREE_STORAGE_BYTES:
            raise ValueError("free_attachment_storage_bytes_locked")
        if self.paid_attachment_storage_bytes != PAID_STORAGE_BYTES:
            raise ValueError("paid_attachment_storage_bytes_locked")

        api_key = self.stripe_api_key.strip()
        if not self.is_production:
            if api_key.startswith("sk_live_"):
                raise ValueError("stripe_live_api_key_forbidden")
            if self.stripe_live_charges_enabled:
                raise ValueError("stripe_live_charges_forbidden")

        paid_price_ids = (
            self.stripe_student_price_id.strip(),
            self.stripe_teacher_supported_price_id.strip(),
            self.stripe_online_classroom_price_id.strip(),
        )
        checkout_configured = bool(api_key) or any(paid_price_ids)
        if checkout_configured and not all(paid_price_ids):
            raise ValueError("stripe_paid_price_ids_missing")
        if checkout_configured and len(set(paid_price_ids)) != len(paid_price_ids):
            raise ValueError("stripe_paid_price_ids_duplicate")
        return self

    @property
    def cognito_jwks_url(self) -> str:
        issuer = self.allowed_cognito_issuers[0] if self.allowed_cognito_issuers else ""
        return f"{issuer}/.well-known/jwks.json"

    @property
    def is_production(self) -> bool:
        return self.environment.strip().lower() in PRODUCTION_ENVIRONMENTS

    @property
    def report_artifacts_bucket(self) -> str:
        bucket = self.s3_reports_bucket.strip()
        if self.is_production and (
            not bucket or bucket == LOCAL_REPORTS_BUCKET_PLACEHOLDER
        ):
            raise ValueError(
                "S3_REPORTS_BUCKET must be configured by CDK in production"
            )
        return bucket or LOCAL_REPORTS_BUCKET_PLACEHOLDER

    # Bedrock
    # EU cross-region inference profile — no manual model access approval needed
    bedrock_model_id: str = "eu.anthropic.claude-sonnet-4-6"
    # The application inference profile the model is invoked through, by ARN,
    # so the bill can tell the product from development (#612). Empty: invoke
    # `bedrock_model_id` itself. Tokens are always counted on `bedrock_model_id`.
    bedrock_inference_profile_arn: str = ""
    # The output cap of an Ask answer, and so what one question reserves of the
    # weekly allowance before the model is called. 2048 cut off a multi-step
    # derivative answer, LaTeX and all (#531); the prompt's length budget keeps
    # most answers far below 4096. The weekly report caps itself lower.
    bedrock_max_tokens: int = 4096

    # Models asked ahead of `bedrock_model_id`, in order, each while its provider
    # can be reached; what each one needs is its entry in `model_call.models`.
    # OpenAI can be reached with a key, until its monthly credit is spent. The
    # key is never in source control; empty, only Bedrock is asked.
    preferred_model_ids: list[str] = ["gpt-6.2-sol"]
    openai_api_key: str = ""

    # Voice questions (#469, #477). Which transcriber the endpoint uses (#732):
    # Voxtral Small on Bedrock in Ireland, or Amazon Transcribe streaming in
    # Zurich. Voxtral's model card lists it as Legacy, end of life 2027-03-30,
    # and Bedrock has no other model in Europe that takes audio through
    # Converse (checked 2026-12-12), so the endpoint uses Transcribe: on #478's
    # stand-in recordings (Polly and FLEURS) it neither translated nor answered,
    # where Voxtral translated 10 of 15 FLEURS clips, and the API role may call
    # it (stoa-infra#44). Voxtral stays selectable until it is switched off.
    voice_transcriber: Literal["voxtral", "transcribe"] = "transcribe"
    # Voxtral: Zurich has no model that listens, and ADR-010 lets only the
    # recording and the transcription prompt leave.
    voice_transcription_region: str = "eu-west-1"
    voice_transcription_model_id: str = "mistral.voxtral-small-24b-2507"
    # Transcribe streaming: in Switzerland, so the recording stays here. It
    # tells the spoken language apart among these, one dialect per language.
    transcribe_streaming_region: str = "eu-central-2"
    transcribe_streaming_languages: tuple[str, ...] = ("de-CH", "fr-FR", "it-IT", "en-GB")
    # How many recordings a student may have transcribed per UTC day. A call
    # the model failed is given back.
    voice_transcription_daily_limit: int = 30

    # How many replies Murmi may write a student per UTC day in the lighthouse
    # chat (#756), counted apart from Ask. The opening line is not counted, and
    # a reply the model failed is given back.
    lighthouse_chat_daily_limit: int = 20

    # Image moderation (#138). Rekognition is not offered in Zurich, so every
    # uploaded image -- the image alone -- is shown to DetectModerationLabels in
    # Frankfurt (ADR-010). A label at or above the confidence below, whose own
    # name or any ancestor in the moderation taxonomy is listed here, refuses
    # the upload. Alcohol, tobacco, drugs and gambling are deliberately absent.
    image_moderation_region: str = "eu-central-1"
    image_moderation_min_confidence: float = 80.0
    image_moderation_blocked_labels: List[str] = [
        "Explicit",
        "Non-Explicit Nudity",
        "Obstructed Intimate Parts",
        "Graphic Violence",
        "Visually Disturbing",
        "Hate Symbols",
        "Rude Gestures",
    ]

    # Limits (per role per day)
    free_tier_daily_question_limit: int = 5
    standard_tier_daily_question_limit: int = 30
    premium_tier_daily_question_limit: int = 100

    # Conversation message limits per day. Free users get enough room for a
    # first simple exchange; paid tiers keep the broader product allowance.
    free_tier_daily_chat_message_limit: int = 8
    standard_tier_daily_chat_message_limit: int = 80
    premium_tier_daily_chat_message_limit: int = 200

    # Legacy fallback for code paths that do not yet resolve plan entitlements.
    daily_chat_message_limit: int = 80

    # Practice hint limits per day
    free_tier_daily_hint_limit: int = 2
    standard_tier_daily_hint_limit: int = 30
    premium_tier_daily_hint_limit: int = 80

    # Legacy fallback for code paths that do not yet resolve plan entitlements.
    daily_hint_limit: int = 30

    # Reverse-proxy topology, declared rather than assumed. 0 means the handler is
    # reached straight from API Gateway, which rewrites the peer address to the real
    # client, so every forwarding header stays caller-controlled noise. Putting a CDN
    # or proxy in front without raising this collapses every per-source rate bucket
    # into one shared bucket, and nothing else in the system would notice.
    trusted_proxy_hops: int = 0

    # Public analytics ingestion. Unauthenticated writes are capped per source per
    # window; the default leaves room for a shared NAT egress while still bounding
    # one host to a fixed write rate.
    analytics_ingest_window_seconds: int = 60
    analytics_ingest_max_events_per_window: int = 600
    analytics_payload_max_entries: int = 32
    analytics_payload_max_value_length: int = 256
    # Usage events go to their own table (card 134). Empty: events are dropped
    # and counted, never written to the main table.
    analytics_table_name: str = ""
    # HMAC key for the pseudonym an event carries instead of the account id.
    # Empty: no pseudonym, only the browser session.
    analytics_pseudonym_key: str = ""
    # One CloudWatch EMF line per request (`Stoa/Features`).
    request_metrics: bool = True
    # The deployed release, as the pipeline names it.
    stoa_release_id: str = ""
    # The synthetic probe's account (card 134). Empty: the probe does not run.
    stoa_probe_email: str = ""
    stoa_probe_password: str = Field(default="", repr=False)
    stoa_probe_base_url: str = "https://api.stoaedu.ch"

    # Phone upload codes (#146). The phone is not signed in, so refused codes and
    # tokens are counted per source; one that verifies is never counted, so a
    # script behind a school's NAT cannot lock the school's phones out. The code
    # is 256 random bits, so this bounds load, not guessing. Minting is capped per
    # student, so one account cannot fill the table.
    upload_code_window_seconds: int = 600
    upload_code_refusals_max_per_window: int = 30
    # Far past that, a source is a flood: it is refused before any other work
    # for the rest of the window, valid code or not.
    upload_code_refusals_hard_max_per_window: int = 300
    upload_code_issue_max_per_window: int = 20

    # SQS
    teacher_queue_url: str = ""

    # Lambda targets
    weekly_report_function_name: str = "stoa-weekly-report"
    # The conversation generation worker's alias (#18). Set, a message's answer
    # is generated by the worker and the request returns once the message is
    # stored; empty, the answer is generated in the request. Unsetting it is
    # the rollback.
    conversation_generation_function_name: str = ""

    # WebSocket realtime notifications
    websocket_api_endpoint: str = ""
    websocket_connection_ttl_seconds: int = 600
    websocket_live_routes_configured: bool = False
    websocket_live_connect_route: str = "$connect"
    websocket_live_disconnect_route: str = "$disconnect"
    websocket_live_message_route: str = "message"
    websocket_live_deployed: bool = False
    websocket_live_smoke_passed: bool = False
    websocket_stale_cleanup_enabled: bool = True

    # Provider-backed notifications (v4.9)
    notification_email_sender: str = "noreply@stoaedu.ch"
    # Every email names this address as Reply-To, so "just reply" reaches a
    # mailbox somebody reads (#374).
    notification_email_reply_to: str = "info@stoaedu.ch"
    # The logo at the top of every email (#374). Mail clients fetch it themselves,
    # so it must be a stable public HTTPS address.
    email_logo_url: str = "https://app.stoaedu.ch/email/stoa-logo.png"
    # Where the images of the letters to parents live: the white logo and the QR
    # codes (`services/email_letter.py`), public for the same reason.
    email_assets_base_url: str = "https://app.stoaedu.ch/email"
    notification_push_provider: str = ""
    notification_push_provider_approved: bool = False
    notification_push_provider_api_key: str = ""
    notification_push_provider_endpoint_url: str = ""
    notification_push_template: str = "notification_push_v1"
    notification_push_send_enabled: bool = False

    # Payment provider integration (v3.9)
    stripe_api_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_student_price_id: str = ""
    stripe_teacher_supported_price_id: str = ""
    stripe_online_classroom_price_id: str = ""
    stripe_webhook_endpoint_url: str = ""
    stripe_checkout_web_origins: List[str] = ["http://localhost:5173"]
    stripe_checkout_result_path: str = "/billing/checkout/result"
    stripe_live_charges_enabled: bool = False
    stripe_refunds_enabled: bool = False
    stripe_twint_enabled: bool = True
    stripe_twint_capability_confirmed: bool = False
    stripe_allow_unsigned_test_webhooks: bool = False

    # Virtual classroom (#467): the shared whiteboard (a self-hosted WBO) and
    # Daily voice for a help request. Any one empty, entering the classroom is
    # `classroom_unavailable` and the help request carries on without it. The
    # secret is WBO's `AUTH_SECRET_KEY`; neither secret is ever in source control.
    wbo_base_url: str = ""
    wbo_auth_secret: str = ""
    daily_api_key: str = ""

    # Support handoff delivery (v4.5)
    support_internal_queue_approved: bool = False
    support_third_party_provider_approved: bool = False
    support_third_party_provider_api_key: str = ""
    support_third_party_provider_endpoint_url: str = ""
    support_third_party_provider_fail_delivery: bool = False
    support_crm_messaging_approved: bool = False
    support_crm_destination_approved: bool = False
    support_crm_fail_delivery: bool = False
    support_crm_approved_templates: List[str] = [
        "support_receipt",
        "status_update",
        "resolution",
        "escalation",
    ]
    support_crm_opt_out_delivery_ids: List[str] = []

    # BI / observability activation (v5.18)
    bi_warehouse_live_configured: bool = False
    bi_warehouse_export_enabled: bool = False
    apm_provider: str = ""
    apm_alert_destination_approved: bool = False
    apm_alerts_enabled: bool = False

    # Outside production, best-effort notifications are off unless switched on
    # with STOA_ENABLE_BEST_EFFORT_NOTIFICATIONS=true. Production always sends.
    stoa_enable_best_effort_notifications: bool = False


# Configuration has two access paths (#359): a service takes `settings` as a
# parameter, or calls `settings()` when it needs a value. Routes ask for
# `Depends(settings)`. Nothing reads the configuration at import.
_lock = threading.Lock()
_current: Settings | None = None


def settings() -> Settings:
    """The configuration: built from the environment on first use, then reused."""
    global _current
    current = _current
    if current is None:
        with _lock:
            if _current is None:
                _current = Settings()
            current = _current
    return current


def install(value: Settings | None) -> None:
    """Make `value` what `settings()` returns; `None` builds from the environment again.

    For tests, instead of changing attributes of a shared `Settings`. The autouse
    fixture in `tests/conftest.py` calls `install(None)` around every test.
    """
    global _current
    with _lock:
        _current = value

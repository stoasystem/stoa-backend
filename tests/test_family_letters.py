"""The two letters to parents: what they carry, and when each one is sent."""

from __future__ import annotations

from html import escape
from typing import Any

import pytest
from fastapi.testclient import TestClient

from test_account_admin_endpoints import (
    AccountAdminTable,
    _admin_user,
    _app,
    _seed_profile,
    table as _account_admin_table,
)
from test_operator_calls import _audit_rows, _call, _seed_account

from rule_violation_helpers import assert_violation
from stoa import aws, config
from stoa.aws import Kind
from stoa.models.billing import PurchasablePlanId
from stoa.operator_calls import catalog
from stoa.services import email_letter, locale_service, message_catalog, one_off_email

admin_table = _account_admin_table
LOCALES = sorted(locale_service.SUPPORTED_LOCALES)
PARENT = "parent-1"
STUDENT = "student-1"


class _Ses:
    def __init__(self, *, fails: bool = False) -> None:
        self.sent: list[dict[str, Any]] = []
        self.fails = fails

    def send_email(self, **kwargs: Any) -> dict[str, str]:
        if self.fails:
            raise RuntimeError("SES unavailable")
        self.sent.append(kwargs)
        return {"MessageId": "m-1"}


@pytest.fixture
def ses():
    double = _Ses()
    aws.install({Kind.SES: double})
    yield double
    aws.install(None)


def _client(ses: _Ses) -> TestClient:
    client = TestClient(_app(_admin_user()))
    aws.install({Kind.SES: ses})
    return client


def _pay(client: TestClient, user_id: str, *, version: int, **fields: Any) -> Any:
    body = {
        "unit": "months",
        "amount": 1,
        "source": "paid",
        "paymentReference": "Invoice 1",
        "expectedVersion": version,
        **fields,
    }
    return client.post(f"/admin/users/{user_id}/usage-period/extensions", json=body)


# -- what they say ----------------------------------------------------------------------


@pytest.mark.parametrize("locale", LOCALES)
def test_both_letters_wear_the_letter_frame_and_name_their_address(locale: str) -> None:
    form = one_off_email.TRIAL_FORM_URLS[locale]
    app = config.settings().app_base_url + "/"
    for email, url, qr in (
        (one_off_email.trial_invitation_message(locale=locale), form, f"qr-trial-form-{locale}.png"),
        (one_off_email.welcome_message(package_id="student", locale=locale), app, "qr-app.png"),
    ):
        assert f'<html lang="{locale}">' in email.html
        assert f'href="{url}"' in email.html
        assert f"/{qr}" in email.html
        assert "/stoa-logo-white.png" in email.html
        assert url in email.text
        assert "<" not in email.text
        assert "1. " in email.text
        assert "{" not in email.text
        for name in email_letter.SIGNATORIES:
            assert name in email.html and name in email.text


@pytest.mark.parametrize("package", list(PurchasablePlanId))
@pytest.mark.parametrize("locale", LOCALES)
def test_the_welcome_names_every_package_that_can_be_bought(locale: str, package) -> None:
    email = one_off_email.welcome_message(package_id=package.value, locale=locale)
    name = message_catalog.text(f"email.welcome.package.{package.value}", locale)
    assert escape(name) in email.html


def test_the_bold_sentence_of_the_invitation_is_bold() -> None:
    focus = message_catalog.text("email.trial_invitation.focus", "de")
    assert f"<strong>{focus}</strong>" in one_off_email.trial_invitation_message(locale="de").html


# -- the welcome after a first payment --------------------------------------------------


def test_a_parents_first_payment_is_welcomed_once_in_their_language(
    admin_table: AccountAdminTable, ses: _Ses
) -> None:
    _seed_profile(admin_table, PARENT, "parent")
    profile = admin_table.rows[(f"USER#{PARENT}", "PROFILE")]
    profile["preferred_locale"] = "fr"
    client = _client(ses)
    url = f"/admin/users/{PARENT}/usage-period"
    assert client.get(url).json()["packageRequired"] is True

    first = _pay(client, PARENT, version=1, packageId="online_classroom")

    assert first.status_code == 200, first.text
    assert first.json()["welcomeEmail"] == "sent"
    assert first.json()["record"]["packageId"] == "online_classroom"
    [mail] = ses.sent
    assert mail["Destination"] == {"ToAddresses": [profile["email"]]}
    name = message_catalog.text("email.welcome.package.online_classroom", "fr")
    assert name in mail["Message"]["Body"]["Text"]["Data"]
    read = client.get(url).json()
    assert read["packageRequired"] is False
    assert read["records"][0]["packageId"] == "online_classroom"

    renewal = _pay(client, PARENT, version=2)

    assert renewal.status_code == 200, renewal.text
    assert renewal.json()["welcomeEmail"] is None
    assert len(ses.sent) == 1


def test_a_first_payment_without_a_package_is_refused_before_anything_is_written(
    admin_table: AccountAdminTable, ses: _Ses
) -> None:
    _seed_profile(admin_table, PARENT, "parent")
    client = _client(ses)

    assert_violation(_pay(client, PARENT, version=1), "usage_period_package_required")

    assert client.get(f"/admin/users/{PARENT}/usage-period").json()["records"] == []
    assert ses.sent == []


def test_a_gift_neither_welcomes_nor_uses_up_the_first_payment(
    admin_table: AccountAdminTable, ses: _Ses
) -> None:
    _seed_profile(admin_table, PARENT, "parent")
    client = _client(ses)
    gift = {"source": "gifted", "paymentReference": None}

    assert _pay(client, PARENT, version=1, **gift).json()["welcomeEmail"] is None
    assert _pay(client, PARENT, version=2, packageId="student", **gift).status_code == 422
    assert ses.sent == []
    paid = _pay(client, PARENT, version=2, packageId="student")
    assert paid.json()["welcomeEmail"] == "sent"


def test_a_student_paying_for_themself_gets_no_letter_to_parents(
    admin_table: AccountAdminTable, ses: _Ses
) -> None:
    _seed_profile(admin_table, STUDENT, "student")

    answer = _pay(_client(ses), STUDENT, version=1)

    assert answer.status_code == 200, answer.text
    assert answer.json()["welcomeEmail"] is None
    assert ses.sent == []


def test_a_welcome_that_cannot_be_sent_leaves_the_payment_standing(
    admin_table: AccountAdminTable,
) -> None:
    _seed_profile(admin_table, PARENT, "parent")
    client = _client(_Ses(fails=True))
    try:
        answer = _pay(client, PARENT, version=1, packageId="student")
    finally:
        aws.install(None)

    assert answer.status_code == 200, answer.text
    assert answer.json()["welcomeEmail"] == "failed"
    assert answer.json()["version"] == 2


def test_an_agent_rehearses_the_welcome_and_then_sends_it(fake_table, ses: _Ses) -> None:
    _seed_account(fake_table, PARENT, "parent", "P26-0001", version=3)
    arguments = {
        "accountNumber": "P26-0001",
        "unit": "months",
        "amount": 1,
        "source": "paid",
        "paymentReference": "Invoice 1",
    }

    unnamed = _call("extend_usage_period", {**arguments, "dryRun": True})
    assert unnamed["error"]["code"] == "usage_period_package_required"

    arguments["packageId"] = "teacher_supported"
    dry = _call("extend_usage_period", {**arguments, "dryRun": True})
    assert "welcome letter naming the package teacher_supported" in dry["result"]["summary"]
    assert ses.sent == []

    real = _call("extend_usage_period", {**arguments, "expectedVersion": 3, "dryRun": False})
    assert real["result"]["welcomeEmail"] == "sent"
    assert len(ses.sent) == 1


def test_the_agents_packages_are_the_ones_that_can_be_bought() -> None:
    schema = catalog.ExtendUsagePeriodArguments.model_json_schema()["properties"]
    assert set(schema["packageId"]["anyOf"][0]["enum"]) == {p.value for p in PurchasablePlanId}


# -- the trial invitation ---------------------------------------------------------------


def test_the_console_invites_one_address_and_opens_no_account(
    admin_table: AccountAdminTable, ses: _Ses
) -> None:
    client = _client(ses)
    before = set(admin_table.rows)

    answer = client.post("/admin/trial-invitations", json={"email": " New@Stoa.test "})

    assert answer.status_code == 200, answer.text
    assert answer.json() == {"sent": True, "locale": "de"}
    [mail] = ses.sent
    assert mail["Destination"] == {"ToAddresses": ["new@stoa.test"]}
    added = [admin_table.rows[key] for key in set(admin_table.rows) - before]
    assert all(row.get("event_type") == "trial_invitation_sent" for row in added)
    assert "new@stoa.test" not in str(added).lower()


def test_an_address_with_a_parent_account_is_not_invited(
    admin_table: AccountAdminTable, ses: _Ses
) -> None:
    _seed_profile(admin_table, PARENT, "parent")
    address = admin_table.rows[(f"USER#{PARENT}", "PROFILE")]["email"]

    answer = _client(ses).post("/admin/trial-invitations", json={"email": address})

    assert_violation(answer, "account_exists")
    assert ses.sent == []


def test_a_failed_invitation_says_so(admin_table: AccountAdminTable) -> None:
    client = _client(_Ses(fails=True))
    try:
        answer = client.post("/admin/trial-invitations", json={"email": "new@stoa.test"})
    finally:
        aws.install(None)
    assert_violation(answer, "trial_invitation_delivery_failed")


def test_an_agent_rehearses_the_invitation_and_then_sends_it(fake_table, ses: _Ses) -> None:
    arguments = {"email": "new@stoa.test", "locale": "it"}

    dry = _call("send_trial_invitation", {**arguments, "dryRun": True})
    assert dry["result"]["email"] == "new@stoa.test"
    assert ses.sent == []

    real = _call("send_trial_invitation", {**arguments, "dryRun": False})
    assert real["result"]["emailLanguage"] == "it"
    assert len(ses.sent) == 1
    assert "new@stoa.test" not in str(_audit_rows(fake_table))

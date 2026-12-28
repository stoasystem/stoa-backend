"""When the two letters to parents go out: the trial invitation and the welcome.

What they say is in `one_off_email`; this decides whether one is sent and to
whom. The admin console and the operator calls both come through here.
"""

from __future__ import annotations

import logging
from typing import Literal

from stoa.db.repositories import user_repo
from stoa.services import (
    account_provisioning_service,
    locale_service,
    one_off_email,
    usage_period,
)
from stoa.services.account_errors import AccountErrorCode, AccountViolation

logger = logging.getLogger(__name__)

WelcomeResult = Literal["sent", "failed"]


def trial_address(email: str) -> str:
    """The address a trial invitation would go to; one with a parent account is refused."""
    checked = account_provisioning_service.check_invitation(role="parent", email=email)
    if checked["holder"]:
        raise AccountViolation(AccountErrorCode.ACCOUNT_EXISTS)
    return str(checked["email"])


def invite_to_trial(email: str, *, locale: str) -> None:
    """Mail one address the trial invitation. Opens no account and stores nothing."""
    address = trial_address(email)
    try:
        one_off_email.send_trial_invitation_email(address, locale=locale)
    except Exception as exc:
        logger.warning("trial invitation not sent: %s", type(exc).__name__)
        raise AccountViolation(AccountErrorCode.TRIAL_INVITATION_DELIVERY_FAILED) from exc


def welcome_after(
    change: usage_period.PeriodChange, *, table: object | None = None
) -> WelcomeResult | None:
    """Welcome a parent whose first payment `change` recorded; None when it was not one.

    The payment stands whether or not the letter goes out, so a failure is
    answered, not raised. Written in the language the parent stored.
    """
    package_id = change.record.package_id
    if not change.first_payment or package_id is None:
        return None
    try:
        profile = user_repo.get_user(change.record.user_id, table=table) or {}
        address = str(profile.get("email") or "").strip()
        if not address:
            raise LookupError("the parent has no email address")
        one_off_email.send_welcome_email(
            address,
            package_id=package_id,
            locale=locale_service.effective_locale(dict(profile)),
        )
    except Exception as exc:
        logger.warning("welcome email not sent: %s", type(exc).__name__)
        return "failed"
    return "sent"

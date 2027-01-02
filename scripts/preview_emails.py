"""Render every email STOA sends, in every language, to HTML files (#374).

Nothing is sent and nothing is read from AWS: each email is rendered from sample
values, so a person can open the files and look at them. One HTML file and one
plain-text file per email and language, plus an index page linking them all.

    python scripts/preview_emails.py --out <directory>
"""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

from stoa.services import (
    locale_service,
    one_off_email,
    password_change_code_service,
    report_service,
)
from stoa.services.email_layout import to_text
# The two notification emails are rendered inside the notification package
# (#687); this script shows them as the channel sends them.
from stoa.services.notifications import _email
from stoa.services.email_unsubscribe import EmailKind

SAMPLE_USER = "user_preview"
EXPIRES = "2026-11-13T13:50:20+00:00"


def _weekly_report(locale: str) -> str:
    payload = {
        "parent": {"id": SAMPLE_USER, "name": "Anna Muster"},
        "student": {"id": "student_preview", "name": "Lea"},
        "week": {"start": "2026-11-02", "end": "2026-11-08"},
    }
    content = {
        "summary": "Lea hat diese Woche 14 Aufgaben gelöst und zwei neue Sterne erreicht.",
        "recommendations": ["Bruchrechnen wiederholen", "Täglich 10 Minuten Kopfrechnen"],
        "weakTopics": [{"topic": "Brüche kürzen", "note": "3 von 5 Aufgaben richtig"}],
        "teacherNote": "Sehr gute Fortschritte beim Textverständnis.",
    }
    return report_service.render_weekly_report_html(payload, content, locale=locale)


def emails(locale: str) -> dict[str, tuple[str, str]]:
    """Name -> (subject, html) for every email, in one language."""
    invitation = one_off_email.account_invitation_message(
        activation_token="preview-token",
        expires_at=EXPIRES,
        full_name="Anna Muster",
        locale=locale,
        role="parent",
    )
    teacher = one_off_email.teacher_invitation_message(
        activation_token="preview-token", expires_at=EXPIRES, full_name="Marco Rossi", locale=locale
    )
    code = password_change_code_service.code_email("482913", locale=locale)
    dispatch = _email.dispatch_reminder_message(
        subject_name="Mathematik",
        request_id="request_preview",
        minutes=10,
        locale=locale,
    )
    # The unsubscribe line is added at send time, by the email channel.
    dispatch_html = _email.with_unsubscribe_footer(
        dispatch.html,
        recipient_user_id=SAMPLE_USER,
        kind=EmailKind.DISPATCH_REMINDER,
        locale=locale,
    )
    waiting = _email.waiting_request_message(subject_name="Mathematik", locale=locale)
    waiting_html = _email.with_unsubscribe_footer(
        waiting.html,
        recipient_user_id=SAMPLE_USER,
        kind=EmailKind.DISPATCH_REMINDER,
        locale=locale,
    )
    weekly_html = _email.with_unsubscribe_footer(
        _weekly_report(locale),
        recipient_user_id=SAMPLE_USER,
        kind=EmailKind.WEEKLY_REPORT,
        locale=locale,
    )
    trial = one_off_email.trial_invitation_message(locale=locale)
    welcome = one_off_email.welcome_message(package_id="teacher_supported", locale=locale)
    return {
        "trial_invitation": (trial.subject, trial.html),
        "welcome": (welcome.subject, welcome.html),
        "account_invitation": (invitation.subject, invitation.html),
        "teacher_activation": (teacher.subject, teacher.html),
        "password_code": (code.subject, code.html),
        "dispatch_reminder": (dispatch.subject, dispatch_html),
        "waiting_request": (waiting.subject, waiting_html),
        "weekly_report": (report_service.weekly_report_subject("Lea", locale), weekly_html),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, type=Path, help="directory to write the files into")
    args = parser.parse_args()
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    for locale in sorted(locale_service.SUPPORTED_LOCALES):
        for name, (subject, html) in emails(locale).items():
            stem = f"{name}.{locale}"
            (out / f"{stem}.html").write_text(html, encoding="utf-8", newline="\n")
            (out / f"{stem}.txt").write_text(to_text(html), encoding="utf-8", newline="\n")
            rows.append(
                f'<tr><td>{escape(name)}</td><td>{locale}</td><td>{escape(subject)}</td>'
                f'<td><a href="{stem}.html">HTML</a> · <a href="{stem}.txt">Text</a></td></tr>'
            )
    (out / "index.html").write_text(
        "<!doctype html><meta charset=utf-8><title>STOA emails</title>"
        "<style>body{font:14px system-ui;margin:24px}td{padding:4px 10px;border-bottom:1px solid #ddd}</style>"
        f"<h1>STOA emails</h1><table>{''.join(rows)}</table>",
        encoding="utf-8",
        newline="\n",
    )
    print(f"{len(rows)} emails written to {out}")


if __name__ == "__main__":
    main()

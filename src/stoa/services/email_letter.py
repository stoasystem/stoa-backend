"""The letter frame: the two emails STOA writes to parents as a letter.

The trial invitation and the welcome after a first payment follow a printed
design of their own - black header with the white logo, serif headings in red,
numbered steps, a button beside a QR code, and the founders' signature - and not
the card `email_layout` draws around the everyday emails. The rules are the same
ones: tables and inline styles only, every text escaped here, and the plain-text
part read off the HTML by `email_layout.to_text`.

The images are PNG files the web app serves under `email_assets_base_url`. The
QR codes hold the same address as the button beside them, so a changed address
needs a new image too.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

from stoa import config
from stoa.services import email_layout, message_catalog

_INK = "#1f1d20"
_MUTED = "#5f5b60"
_RED = "#9d2235"
_HEADER = "#151417"
_GOLD = "#c8a474"
_PANEL = "#f1f1f1"
_PAGE = "#f4f2ef"
# Prata and Inter are the design's fonts. No web font is loaded: a mail client
# that has neither shows the nearest font it does have.
_SERIF = "Prata,Didot,'Bodoni MT','Playfair Display',Georgia,serif"
_SANS = "Inter,Helvetica,Arial,sans-serif"
_TABLE = '<table role="presentation" cellpadding="0" cellspacing="0"'

SIGNATORIES = ("Apostolos Sioros", "Zhiyuan Deng")
CONTACT_EMAIL = "info@stoaedu.ch"
CONTACT_PHONE = "+41 78 332 37 96"
WEBSITE = "https://stoaedu.ch/"


@dataclass(frozen=True, slots=True)
class Text:
    """A paragraph, with one phrase of it set in bold when `strong` names it."""

    text: str
    strong: str = ""


@dataclass(frozen=True, slots=True)
class Heading:
    text: str


@dataclass(frozen=True, slots=True)
class Steps:
    """Numbered steps, counted from 1."""

    items: tuple[Text, ...]


@dataclass(frozen=True, slots=True)
class Facts:
    """Label and value pairs in a grey panel."""

    items: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class Highlight:
    """One line in a grey panel underlined in red: the package a family bought."""

    text: str


@dataclass(frozen=True, slots=True)
class ActionWithQr:
    """The button, and beside it a QR code (a file name) holding the same address."""

    label: str
    url: str
    qr_file: str


Block = Text | Heading | Steps | Facts | Highlight | ActionWithQr


def _asset(name: str) -> str:
    base = config.settings().email_assets_base_url.rstrip("/")
    return escape(f"{base}/{name}", quote=True)


def _inline(text: Text) -> str:
    whole = escape(text.text)
    strong = escape(text.strong)
    return whole.replace(strong, f"<strong>{strong}</strong>", 1) if strong else whole


def _p(content: str, *, margin: str = "0 0 14px") -> str:
    return f'<p style="margin:{margin};font-size:16px;line-height:1.55;color:{_INK};">{content}</p>'


def _steps(items: tuple[Text, ...]) -> str:
    # The space after the number keeps it apart from its step in the plain-text part.
    rows = "".join(
        f'<tr><td width="30" valign="top" style="padding:0 0 8px;font-size:16px;line-height:1.5;'
        f'font-weight:700;color:{_RED};">{number}. </td>'
        f'<td valign="top" style="padding:0 0 8px;font-size:16px;line-height:1.5;color:{_INK};">'
        f"{_inline(item)}</td></tr>"
        for number, item in enumerate(items, start=1)
    )
    return f'{_TABLE} width="100%" style="margin:0 0 8px;">{rows}</table>'


def _facts(items: tuple[tuple[str, str], ...]) -> str:
    rows = "".join(
        f'<tr><td width="110" valign="top" style="padding:4px 12px 4px 20px;font-size:16px;'
        f'line-height:1.5;font-weight:700;color:{_INK};">{escape(label)} </td>'
        f'<td valign="top" style="padding:4px 20px 4px 0;font-size:16px;line-height:1.5;'
        f'color:{_INK};">{escape(value)}</td></tr>'
        for label, value in items
    )
    return (
        f'{_TABLE} width="100%" style="margin:22px 0;background:{_PANEL};">'
        f'<tr><td colspan="2" height="14" style="font-size:0;line-height:0;"></td></tr>{rows}'
        '<tr><td colspan="2" height="14" style="font-size:0;line-height:0;"></td></tr></table>'
    )


def _action(block: ActionWithQr, lang: str) -> str:
    # Two tables side by side: on a narrow screen the QR code moves under the button.
    href = escape(block.url, quote=True)
    note = "<br>".join(
        escape(line) for line in message_catalog.text("email.letter.qr", lang).split("\n")
    )
    return (
        f'{_TABLE} width="100%" style="margin:14px 0 4px;"><tr><td>'
        f'{_TABLE} align="left" style="margin:8px 22px 14px 0;"><tr>'
        f'<td bgcolor="{_RED}" style="background:{_RED};">'
        f'<a href="{href}" style="display:inline-block;padding:14px 26px;font-family:{_SANS};'
        f"font-size:16px;line-height:22px;font-weight:600;color:#ffffff;"
        f'text-decoration:none;">{escape(block.label)}</a></td></tr></table>'
        f'{_TABLE} align="left" style="margin:0 0 14px;"><tr>'
        f'<td><img src="{_asset(block.qr_file)}" width="70" height="70" alt="" '
        'style="display:block;border:0;"></td>'
        f'<td style="padding-left:18px;"><p data-text-part="skip" style="margin:0;font-size:14px;'
        f'line-height:1.45;color:{_MUTED};">{note}</p></td>'
        "</tr></table></td></tr></table>"
    )


def _block(block: Block, lang: str) -> str:
    match block:
        case Text():
            return _p(_inline(block))
        case Heading(text=text):
            return (
                f'<h2 style="margin:22px 0 8px;font-family:{_SERIF};font-size:21px;'
                f'line-height:1.3;font-weight:400;color:{_RED};">{escape(text)}</h2>'
            )
        case Steps(items=items):
            return _steps(items)
        case Facts(items=items):
            return _facts(items)
        case Highlight(text=text):
            return (
                f'{_TABLE} width="100%" style="margin:0 0 14px;"><tr>'
                f'<td bgcolor="{_PANEL}" style="padding:12px 20px;background:{_PANEL};'
                f"border-bottom:2px solid {_RED};font-size:16px;line-height:1.4;font-weight:700;"
                f'color:{_INK};">{escape(text)}</td></tr></table>'
            )
        case ActionWithQr():
            return _action(block, lang)
    raise TypeError(f"not a letter block: {block!r}")


def _signature(lang: str) -> str:
    names = "<br>".join(f"<strong>{escape(name)}</strong>" for name in SIGNATORIES)
    link = f"color:{_INK};text-decoration:none;"
    return (
        f'{_TABLE} width="100%" style="margin:26px 0 32px;"><tr>'
        f'<td valign="bottom" style="font-size:16px;line-height:1.5;color:{_INK};">'
        f'{escape(message_catalog.text("email.letter.signoff", lang))}<br>{names}</td>'
        f'<td valign="bottom" align="right" style="font-size:14px;line-height:1.5;color:{_INK};">'
        f'<br><a href="mailto:{CONTACT_EMAIL}" style="{link}">{CONTACT_EMAIL}</a><br>'
        # Plain text, not a tel: link: the text part would spell the address out twice.
        f'<span style="white-space:nowrap;">{CONTACT_PHONE}</span><br>'
        f'<a href="{WEBSITE}" style="{link}">stoaedu.ch</a></td></tr></table>'
    )


def render(
    *, subject: str, title: str, blocks: tuple[Block, ...], locale: str
) -> email_layout.Rendered:
    """One letter to parents, as HTML and plain text. `locale` is a supported language."""
    label = escape(message_catalog.text("email.letter.label", locale))
    body = _p(escape(message_catalog.text("email.letter.salutation", locale))) + "".join(
        _block(block, locale) for block in blocks
    )
    html = f"""<!doctype html>
<html lang="{escape(locale, quote=True)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{escape(subject)}</title>
</head>
<body style="margin:0;padding:0;background:{_PAGE};">
{_TABLE} width="100%" style="background:{_PAGE};">
<tr><td align="center">
{_TABLE} width="100%" style="max-width:680px;background:#ffffff;font-family:{_SANS};color:{_INK};">
<tr><td bgcolor="{_HEADER}" style="padding:12px 36px;background:{_HEADER};border-bottom:4px solid {_RED};">
{_TABLE}><tr>
<td style="padding-right:16px;border-right:1px solid #5a585c;"><img src="{_asset("stoa-logo-white.png")}" width="94" height="48" alt="STOA" style="display:block;border:0;color:#ffffff;"></td>
<td style="padding-left:16px;font-size:13px;letter-spacing:1.4px;font-weight:600;color:{_GOLD};">{label}</td>
</tr></table>
</td></tr>
<tr><td style="padding:24px 36px 0;">
<h1 style="margin:0 0 20px;font-family:{_SERIF};font-size:32px;line-height:1.25;font-weight:400;color:{_INK};">{escape(title)}</h1>
{body}
{_signature(locale)}
</td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""
    return email_layout.Rendered(subject=subject, html=html, text=email_layout.to_text(html))

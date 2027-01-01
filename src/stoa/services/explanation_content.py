"""What an explanation holds, checked and shown in one reader's language (#814).

An **explanation** (Erklärung) teaches one knowledge point (a unit, a star of the
star map) before the student practises it. It is apart from a lesson's
explanation cards (`lesson_sections`): it hangs on the unit, not on a lesson,
and it has a form of its own.

A stored explanation document is:

    {unitId, form: "steps" | "page", parts: [{id, heading?, blocks: [block, ...]}]}

`steps` is shown one part per screen (the primary tier's step-by-step way);
`page` shows every part on one long page, each part a section with its heading
(the secondary tier's way). The form goes with the content, not with the
reader's tier (stoasystem/stoa-frontend#929, decision 4).

Every text a student reads is a map of the four languages, `{de, en, fr, it}`.
A block is one of:

* `text`: `text` - prose, may hold LaTeX between `$`;
* `formula`: `latex` - one displayed formula, the same in every language;
* `figure`: `svg` (checked by `figure_svg`, the same in every language), `alt`,
  optional `caption`;
* `fraction`: a shape cut into `parts` equal pieces with `shaded` of them
  shaded; `interactive` lets the student shade it themself, the target being
  `shaded`; optional `prompt`;
* `lineGraph`: a straight line `y = slope*x + intercept` on a grid of
  `xRange` by `yRange`; `draggable` lets the student move it, toward `target`
  when there is one; optional `prompt`;
* `check`: a self-check question - `prompt`, 2-6 `options`, `correctOption`
  (its index), optional `hints` (one per option, shown when it is chosen;
  `null` for none) and `explanation`. It is not graded and never recorded;
* `video`: one video per language, `sources: {de|en|fr|it: {src, captions,
  poster?}}`, each with voice and subtitles in that language; optional `title`.

A document may be stored as a draft with languages missing. It may be
published only when nothing is missing in any of the four languages,
`missing_locales` naming what is; a video counts as missing in a language that
has no `src` or no `captions`.

`issues` says what is wrong with the shape - an unknown block, a missing field,
a figure the allowlist refuses; a document with any issue is not stored.
`localized` is what a reader in one language is sent: every text in their
language (German where one is missing, which a published explanation never
has), each video the one in their language.
"""

from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
import math
from typing import Any, TypeGuard
from urllib.parse import urlsplit

from stoa.services import figure_svg


LOCALES: tuple[str, ...] = ("de", "en", "fr", "it")
FORMS: tuple[str, ...] = ("steps", "page")
BLOCK_TYPES: tuple[str, ...] = (
    "text",
    "formula",
    "figure",
    "fraction",
    "lineGraph",
    "check",
    "video",
)
FRACTION_SHAPES: tuple[str, ...] = ("circle", "bar", "rect")

MAX_PARTS = 30
MAX_BLOCKS = 20
MAX_TEXT = 4000
MAX_LATEX = 1000
MAX_URL = 1000
MAX_ID = 64
MIN_OPTIONS = 2
MAX_OPTIONS = 6
MAX_FRACTION_PARTS = 24
MAX_GRID = 100

_DOCUMENT_FIELDS = frozenset({"unitId", "form", "parts"})
_PART_FIELDS = frozenset({"id", "heading", "blocks"})
_BLOCK_FIELDS: dict[str, tuple[frozenset[str], frozenset[str]]] = {
    # type -> (required, optional)
    "text": (frozenset({"text"}), frozenset()),
    "formula": (frozenset({"latex"}), frozenset()),
    "figure": (frozenset({"svg", "alt"}), frozenset({"caption"})),
    "fraction": (
        frozenset({"parts", "shaded", "shape"}),
        frozenset({"interactive", "prompt"}),
    ),
    "lineGraph": (
        frozenset({"xRange", "yRange", "line"}),
        frozenset({"target", "draggable", "prompt"}),
    ),
    "check": (
        frozenset({"prompt", "options", "correctOption"}),
        frozenset({"hints", "explanation"}),
    ),
    "video": (frozenset({"sources"}), frozenset({"title"})),
}
_VIDEO_FIELDS = frozenset({"src", "captions", "poster"})
_LINE_FIELDS = frozenset({"slope", "intercept"})


# -- the shape ------------------------------------------------------------------------


def issues(document: object) -> list[dict[str, str]]:
    """What is wrong with the document's shape, as `{field, code}`; empty if nothing.

    Missing languages are not issues: a draft may lack them (`missing_locales`).
    """
    if not isinstance(document, Mapping):
        return [_issue("", "not_an_object")]
    found: list[dict[str, str]] = []
    for name in sorted(set(document) - _DOCUMENT_FIELDS):
        found.append(_issue(name, "unknown_field"))
    if not _plain_id(document.get("unitId"), limit=160):
        found.append(_issue("unitId", "missing"))
    if document.get("form") not in FORMS:
        found.append(_issue("form", "not_steps_or_page"))
    parts = document.get("parts")
    if not isinstance(parts, list) or not parts:
        return [*found, _issue("parts", "missing")]
    if len(parts) > MAX_PARTS:
        found.append(_issue("parts", "too_many"))
    seen: set[str] = set()
    for index, part in enumerate(parts):
        where = f"parts[{index}]"
        if not isinstance(part, Mapping):
            found.append(_issue(where, "not_an_object"))
            continue
        for name in sorted(set(part) - _PART_FIELDS):
            found.append(_issue(f"{where}.{name}", "unknown_field"))
        part_id = part.get("id")
        if not _plain_id(part_id, limit=MAX_ID):
            found.append(_issue(f"{where}.id", "missing"))
        elif part_id in seen:
            found.append(_issue(f"{where}.id", "repeated"))
        else:
            seen.add(part_id)
        if "heading" in part:
            found.extend(_text_issues(f"{where}.heading", part["heading"]))
        blocks = part.get("blocks")
        if not isinstance(blocks, list) or not blocks:
            found.append(_issue(f"{where}.blocks", "missing"))
            continue
        if len(blocks) > MAX_BLOCKS:
            found.append(_issue(f"{where}.blocks", "too_many"))
        for number, block in enumerate(blocks):
            found.extend(_block_issues(f"{where}.blocks[{number}]", block))
    return found


def _block_issues(where: str, block: object) -> list[dict[str, str]]:
    if not isinstance(block, Mapping):
        return [_issue(where, "not_an_object")]
    kind = block.get("type")
    if kind not in _BLOCK_FIELDS:
        return [_issue(f"{where}.type", "unknown_block")]
    required, optional = _BLOCK_FIELDS[kind]
    found = [
        _issue(f"{where}.{name}", "unknown_field")
        for name in sorted(set(block) - required - optional - {"type"})
    ]
    found.extend(_issue(f"{where}.{name}", "missing") for name in sorted(required - set(block)))
    if found:
        return found
    check = _BLOCK_CHECKS[kind]
    return check(where, block)


def _text_block(where: str, block: Mapping[str, Any]) -> list[dict[str, str]]:
    return _text_issues(f"{where}.text", block["text"])


def _formula_block(where: str, block: Mapping[str, Any]) -> list[dict[str, str]]:
    latex = block["latex"]
    if not isinstance(latex, str) or not latex.strip():
        return [_issue(f"{where}.latex", "missing")]
    if len(latex) > MAX_LATEX:
        return [_issue(f"{where}.latex", "too_long")]
    return []


def _figure_block(where: str, block: Mapping[str, Any]) -> list[dict[str, str]]:
    found = [
        _issue(f"{where}.svg", f"figure_{issue.code.value}")
        for issue in figure_svg.figure_issues(block["svg"])
    ]
    found.extend(_text_issues(f"{where}.alt", block["alt"]))
    if "caption" in block:
        found.extend(_text_issues(f"{where}.caption", block["caption"]))
    return found


def _fraction_block(where: str, block: Mapping[str, Any]) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    parts, shaded = block["parts"], block["shaded"]
    if not _whole(parts) or not 2 <= parts <= MAX_FRACTION_PARTS:
        found.append(_issue(f"{where}.parts", "out_of_range"))
    elif not _whole(shaded) or not 0 <= shaded <= parts:
        found.append(_issue(f"{where}.shaded", "out_of_range"))
    if block["shape"] not in FRACTION_SHAPES:
        found.append(_issue(f"{where}.shape", "unknown_shape"))
    if "interactive" in block and not isinstance(block["interactive"], bool):
        found.append(_issue(f"{where}.interactive", "not_true_or_false"))
    if "prompt" in block:
        found.extend(_text_issues(f"{where}.prompt", block["prompt"]))
    return found


def _line_graph_block(where: str, block: Mapping[str, Any]) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    for name in ("xRange", "yRange"):
        span = block[name]
        if (
            not isinstance(span, list)
            or len(span) != 2
            or not all(_number(value) for value in span)
            or not span[0] < span[1]
            or any(abs(value) > MAX_GRID for value in span)
        ):
            found.append(_issue(f"{where}.{name}", "not_a_range"))
    for name in ("line", "target"):
        if name in block and not _line(block[name]):
            found.append(_issue(f"{where}.{name}", "not_a_line"))
    if "draggable" in block and not isinstance(block["draggable"], bool):
        found.append(_issue(f"{where}.draggable", "not_true_or_false"))
    if "prompt" in block:
        found.extend(_text_issues(f"{where}.prompt", block["prompt"]))
    return found


def _check_block(where: str, block: Mapping[str, Any]) -> list[dict[str, str]]:
    found = _text_issues(f"{where}.prompt", block["prompt"])
    options = block["options"]
    if not isinstance(options, list) or not MIN_OPTIONS <= len(options) <= MAX_OPTIONS:
        return [*found, _issue(f"{where}.options", "two_to_six")]
    for index, option in enumerate(options):
        found.extend(_text_issues(f"{where}.options[{index}]", option))
    correct = block["correctOption"]
    if not _whole(correct) or not 0 <= correct < len(options):
        found.append(_issue(f"{where}.correctOption", "out_of_range"))
    if "hints" in block:
        hints = block["hints"]
        if not isinstance(hints, list) or len(hints) != len(options):
            found.append(_issue(f"{where}.hints", "one_per_option"))
        else:
            for index, hint in enumerate(hints):
                if hint is not None:
                    found.extend(_text_issues(f"{where}.hints[{index}]", hint))
    if "explanation" in block:
        found.extend(_text_issues(f"{where}.explanation", block["explanation"]))
    return found


def _video_block(where: str, block: Mapping[str, Any]) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    sources = block["sources"]
    if not isinstance(sources, Mapping) or not sources:
        return [_issue(f"{where}.sources", "missing")]
    for locale, source in sources.items():
        at = f"{where}.sources.{locale}"
        if locale not in LOCALES:
            found.append(_issue(at, "unsupported_language"))
            continue
        if not isinstance(source, Mapping):
            found.append(_issue(at, "not_an_object"))
            continue
        for name in sorted(set(source) - _VIDEO_FIELDS):
            found.append(_issue(f"{at}.{name}", "unknown_field"))
        for name in ("src", "captions", "poster"):
            if name in source and source[name] is not None and not _https(source[name]):
                found.append(_issue(f"{at}.{name}", "not_an_https_address"))
    if "title" in block:
        found.extend(_text_issues(f"{where}.title", block["title"]))
    return found


_BLOCK_CHECKS = {
    "text": _text_block,
    "formula": _formula_block,
    "figure": _figure_block,
    "fraction": _fraction_block,
    "lineGraph": _line_graph_block,
    "check": _check_block,
    "video": _video_block,
}


def _text_issues(where: str, value: object) -> list[dict[str, str]]:
    """A text map's shape: languages it may hold, strings, not too long."""
    if not isinstance(value, Mapping):
        return [_issue(where, "not_a_language_map")]
    found: list[dict[str, str]] = []
    for locale, text in value.items():
        if locale not in LOCALES:
            found.append(_issue(f"{where}.{locale}", "unsupported_language"))
        elif text is not None and not isinstance(text, str):
            found.append(_issue(f"{where}.{locale}", "not_text"))
        elif isinstance(text, str) and len(text) > MAX_TEXT:
            found.append(_issue(f"{where}.{locale}", "too_long"))
    return found


# -- the four languages ---------------------------------------------------------------


def missing_locales(document: Mapping[str, Any]) -> dict[str, list[str]]:
    """language -> the fields that have nothing in it, for a well-shaped document.

    Empty when every text and every video is there in all four languages, which
    is what publishing asks.
    """
    missing: dict[str, list[str]] = {}

    def text(where: str, value: object) -> None:
        shown = value if isinstance(value, Mapping) else {}
        for locale in LOCALES:
            if not _said(shown.get(locale)):
                missing.setdefault(locale, []).append(where)

    for index, part in enumerate(document.get("parts") or []):
        where = f"parts[{index}]"
        if "heading" in part:
            text(f"{where}.heading", part["heading"])
        for number, block in enumerate(part.get("blocks") or []):
            at = f"{where}.blocks[{number}]"
            for name in _texts_of(block):
                text(f"{at}.{name}", _at(block, name))
            if block.get("type") == "video":
                sources = block.get("sources") or {}
                for locale in LOCALES:
                    source = sources.get(locale)
                    if not isinstance(source, Mapping) or not (
                        _said(source.get("src")) and _said(source.get("captions"))
                    ):
                        missing.setdefault(locale, []).append(f"{at}.sources")
    return {locale: missing[locale] for locale in LOCALES if locale in missing}


def _texts_of(block: Mapping[str, Any]) -> list[str]:
    """The paths of a block's language maps, as `name` or `name[index]`."""
    kind = block.get("type")
    names = [
        name
        for name in ("text", "alt", "caption", "prompt", "explanation", "title")
        if name in block
    ]
    if kind == "check":
        names.extend(f"options[{index}]" for index in range(len(block.get("options") or [])))
        hints = block.get("hints") or []
        names.extend(f"hints[{index}]" for index, hint in enumerate(hints) if hint is not None)
    return names


def _at(block: Mapping[str, Any], path: str) -> object:
    if "[" not in path:
        return block.get(path)
    name, _, rest = path.partition("[")
    return (block.get(name) or [])[int(rest.rstrip("]"))]


# -- what a reader is sent ------------------------------------------------------------


def localized(document: Mapping[str, Any], locale: str) -> list[dict[str, Any]]:
    """The document's parts as a reader in `locale` is sent them, in order."""
    parts: list[dict[str, Any]] = []
    for part in document.get("parts") or []:
        shown: dict[str, Any] = {"id": part["id"]}
        if "heading" in part:
            shown["heading"] = _in(part["heading"], locale)
        shown["blocks"] = [_localized_block(block, locale) for block in part["blocks"]]
        parts.append(shown)
    return parts


def _localized_block(block: Mapping[str, Any], locale: str) -> dict[str, Any]:
    kind = block["type"]
    shown: dict[str, Any] = {"type": kind}
    if kind == "text":
        shown["text"] = _in(block["text"], locale)
    elif kind == "formula":
        shown["latex"] = block["latex"]
    elif kind == "figure":
        shown["svg"] = block["svg"]
        shown["alt"] = _in(block["alt"], locale)
        if "caption" in block:
            shown["caption"] = _in(block["caption"], locale)
    elif kind == "fraction":
        shown.update(
            parts=block["parts"],
            shaded=block["shaded"],
            shape=block["shape"],
            interactive=bool(block.get("interactive", False)),
        )
    elif kind == "lineGraph":
        shown.update(
            xRange=list(block["xRange"]),
            yRange=list(block["yRange"]),
            line=dict(block["line"]),
            draggable=bool(block.get("draggable", False)),
        )
        if "target" in block:
            shown["target"] = dict(block["target"])
    elif kind == "check":
        shown["options"] = [_in(option, locale) for option in block["options"]]
        shown["correctOption"] = block["correctOption"]
        if "hints" in block:
            shown["hints"] = [
                None if hint is None else _in(hint, locale) for hint in block["hints"]
            ]
    elif kind == "video":
        language = locale if _playable(block["sources"].get(locale)) else "de"
        source = block["sources"].get(language) or {}
        shown.update(language=language, src=source.get("src"), captions=source.get("captions"))
        if source.get("poster"):
            shown["poster"] = source["poster"]
    for name in ("prompt", "explanation", "title"):
        if name in block:
            shown[name] = _in(block[name], locale)
    return shown


def warnings(document: Mapping[str, Any]) -> list[dict[str, str]]:
    """What may read wrong to some students though it does not block publishing.

    A figure is the same picture in every language, so words drawn inside it
    reach every student in one language only.
    """
    found: list[dict[str, str]] = []
    for index, part in enumerate(document.get("parts") or []):
        for number, block in enumerate(part.get("blocks") or []):
            if block.get("type") == "figure" and figure_svg.has_text(block.get("svg") or ""):
                found.append(
                    _issue(f"parts[{index}].blocks[{number}].svg", "figure_text_in_one_language")
                )
    return found


def has_video(document: Mapping[str, Any]) -> bool:
    return any(
        block.get("type") == "video"
        for part in document.get("parts") or []
        for block in part.get("blocks") or []
    )


def plain_text(document: Mapping[str, Any], locale: str, *, part_id: str | None = None) -> str:
    """The words of the document (or of one part) in `locale`, for Ask to read.

    Headings, prose, formulas, figure descriptions, what a fraction or a line
    graph shows and self-check questions, one per line; never a video address.
    """
    lines: list[str] = []
    for part in document.get("parts") or []:
        if part_id is not None and part.get("id") != part_id:
            continue
        if "heading" in part:
            lines.append(_in(part["heading"], locale))
        for block in part.get("blocks") or []:
            kind = block.get("type")
            if kind == "formula":
                lines.append(f"$${block['latex']}$$")
                continue
            if kind == "fraction":
                lines.append(_fraction_words(block))
            elif kind == "lineGraph":
                lines.append(_line_graph_words(block))
            for name in ("title", "prompt", "text", "alt", "caption"):
                if name in block:
                    lines.append(_in(block[name], locale))
            if kind == "check":
                lines.extend(f"- {_in(option, locale)}" for option in block["options"])
    return "\n".join(line for line in lines if line)


def _fraction_words(block: Mapping[str, Any]) -> str:
    who = "the student shades it" if block.get("interactive") else "shown as drawn"
    return (
        f"[fraction: a {block['shape']} cut into {block['parts']} equal parts, "
        f"{block['shaded']} shaded ({block['shaded']}/{block['parts']}); {who}]"
    )


def _equation(line: Mapping[str, Any]) -> str:
    slope, intercept = line["slope"], line["intercept"]
    sign = "-" if intercept < 0 else "+"
    return f"y = {slope:g}x {sign} {abs(intercept):g}"


def _line_graph_words(block: Mapping[str, Any]) -> str:
    line = block["line"]
    (x_low, x_high), (y_low, y_high) = block["xRange"], block["yRange"]
    words = (
        f"[line graph: {_equation(line)} (slope {line['slope']:g}, "
        f"intercept {line['intercept']:g}) on x {x_low:g}..{x_high:g}, y {y_low:g}..{y_high:g}"
    )
    target = block.get("target")
    if block.get("draggable"):
        words += "; the student drags the line"
        if isinstance(target, Mapping):
            words += f" toward {_equation(target)}"
    elif isinstance(target, Mapping):
        words += f"; target {_equation(target)}"
    return words + "]"


def content_hash(document: Mapping[str, Any]) -> str:
    """A fingerprint of the document's content, the same for the same content."""
    canonical = json.dumps(document, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


# -- small helpers --------------------------------------------------------------------


def _issue(field: str, code: str) -> dict[str, str]:
    return {"field": field, "code": code}


def _said(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip())


def _in(value: object, locale: str) -> str:
    shown = value if isinstance(value, Mapping) else {}
    for language in (locale, "de", *LOCALES):
        text = shown.get(language)
        if _said(text):
            return text
    return ""


def _playable(source: object) -> bool:
    return (
        isinstance(source, Mapping) and _said(source.get("src")) and _said(source.get("captions"))
    )


def _plain_id(value: object, *, limit: int) -> TypeGuard[str]:
    return (
        isinstance(value, str)
        and 0 < len(value) <= limit
        and value == value.strip()
        and all(char.isalnum() or char in "-_." for char in value)
    )


def _whole(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value)


def _line(value: object) -> bool:
    return (
        isinstance(value, Mapping)
        and set(value) == _LINE_FIELDS
        and all(_number(value[name]) and abs(value[name]) <= MAX_GRID for name in _LINE_FIELDS)
    )


def _https(value: object) -> bool:
    if not isinstance(value, str) or not value or len(value) > MAX_URL:
        return False
    parts = urlsplit(value)
    return parts.scheme == "https" and bool(parts.hostname) and not parts.username

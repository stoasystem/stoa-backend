"""Explanations a student reads before practising (#814).

Three reads of what is published, nothing else: the table of contents, one
explanation, and recording that the student read one. A draft is in none of
them. Reading is never evidence of learning (stoasystem/stoa-frontend ADR
0004): `POST .../read` writes only the read mark, which no star, mastery or
recommendation reads.

The student is always the caller (`actor.user_id`); no request names another
student. The language is the reader's (`locale_service.reader_locale`).
"""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from stoa.security.authorization import AuthorizationAction, ResourceType
from stoa.security.declared_authorization import SELF, STUDENT_SELF, authorized
from stoa.security.identity import Actor
from stoa.services import explanations, locale_service
from stoa.services.practice_errors import PracticeErrorCode, PracticeViolation


router = APIRouter()

_explanation_read = authorized(
    ResourceType.PRACTICE, AuthorizationAction.READ, SELF, STUDENT_SELF
)
_explanation_update = authorized(
    ResourceType.PRACTICE, AuthorizationAction.UPDATE, SELF, STUDENT_SELF
)


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class ExplanationSection(_Model):
    unitId: str
    name: str | None = Field(
        default=None, description="The knowledge point's name in the reader's language."
    )
    form: Literal["steps", "page"]
    hasVideo: bool
    read: bool
    readAt: str | None = None


class ExplanationChapter(_Model):
    zoneId: str = Field(description="The constellation zone this chapter is.")
    name: str
    sections: list[ExplanationSection]


class ExplanationBook(_Model):
    subjectId: str
    chapters: list[ExplanationChapter]


class ExplanationContents(_Model):
    """Only published explanations; a chapter or book without one is left out."""

    books: list[ExplanationBook]


class ExplanationPart(_Model):
    id: str
    heading: str | None = None
    blocks: list[dict[str, Any]] = Field(
        description=(
            "In order. Each has a `type`: text {text}, formula {latex}, figure {svg, alt, "
            "caption?}, fraction {parts, shaded, shape, interactive, prompt?}, lineGraph "
            "{xRange, yRange, line {slope, intercept}, target?, draggable, prompt?}, check "
            "{prompt, options, correctOption, hints?, explanation?}, video {language, src, "
            "captions, poster?, title?}. Texts are in the reader's language; a video is "
            "the one in the reader's language."
        )
    )


class Explanation(_Model):
    unitId: str
    subjectId: str | None = None
    zoneId: str | None = None
    name: str | None = None
    form: Literal["steps", "page"]
    versionId: str
    publishedAt: str | None = None
    hasVideo: bool
    read: bool
    readAt: str | None = None
    parts: list[ExplanationPart]


class ExplanationRead(_Model):
    unitId: str
    read: Literal[True]
    readAt: str


@router.get("", response_model=ExplanationContents, response_model_exclude_none=True)
async def table_of_contents(actor: Actor = Depends(_explanation_read)):
    """Every published explanation, by subject (book), constellation zone (chapter)
    and knowledge point (section), in the star map's order."""
    return explanations.table_of_contents(
        actor.user_id, locale_service.reader_locale(actor.user_id)
    )


@router.get("/{unit_id}", response_model=Explanation, response_model_exclude_none=True)
async def get_explanation(unit_id: str, actor: Actor = Depends(_explanation_read)):
    """The published explanation of one knowledge point; 404 when none is published."""
    shown = explanations.explanation(
        actor.user_id, unit_id, locale_service.reader_locale(actor.user_id)
    )
    if shown is None:
        raise PracticeViolation(PracticeErrorCode.EXPLANATION_NOT_FOUND)
    return shown


@router.post("/{unit_id}/read", response_model=ExplanationRead)
async def mark_explanation_read(unit_id: str, actor: Actor = Depends(_explanation_update)):
    """Record that the student read this explanation. Sending it again keeps the
    first time. It lights no star and changes no recommendation."""
    recorded = explanations.mark_read(actor.user_id, unit_id)
    if recorded is None:
        raise PracticeViolation(PracticeErrorCode.EXPLANATION_NOT_FOUND)
    return recorded

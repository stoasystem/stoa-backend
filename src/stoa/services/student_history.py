"""One student's rows on the student index, for one request.

`GSI-StudentId` holds every row that carries a student id. The parent's
dashboard and the learning profile ask it five things - the retired flow's
questions, what the Ask answers named, the help requests, a stretch of the
sessions and the newest sessions - and each has its own read, in the module
that owns the rows. Most of those reads go through all of the student's
partition, so a page that needs several paid for the same walk several times.

`StudentHistory` answers all five. `for_student` gives one that uses the
owners' own reads. `read_beside` walks the index once, side by side with the
practice partitions and the curriculum the same page needs, and then answers
from the rows it kept. Which row is which stays the owner's to say
(`question_repo.is_question_record`, `asked_knowledge_repo.among`,
`help_requests.among`, `learning_session.between_among` / `records_among`).

**The answers are those of the owners' own reads.** Three of these stop after
a number of index pages. The walk's page is the questions' (`PAGE_ROWS` rows,
or the table's 1 MB), so their ten pages are the walk's first ten. The other
two take pages of 1 MB, and one of those reaches at least as far as a page of
the walk: what the walk found within their budget, they find as well. Where
the walk cannot show that - a student past the budget with too few rows found
within it - the owner's own read is made, as it was before.

The walk carries back only `FIELDS`, and not the rows none of the five wants
that make up most of the index: the practice answers and the student's own
messages. A reader that needs another field adds it there.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from itertools import islice
from typing import Any

from boto3.dynamodb.conditions import Attr, Key

from stoa.db import table as db_table
from stoa.db.repositories import asked_knowledge_repo, question_repo
from stoa.services import curriculum_cache, help_requests, learning_session, student_evidence

#: Most questions of the retired flow a page reads, newest first.
QUESTION_LIMIT = 500
#: Rows one page of the walk looks at: the `Limit` of the questions' own read.
PAGE_ROWS = QUESTION_LIMIT
#: A walk that has not ended after this many pages answers nothing; the
#: owners' own reads, each with its own bound, do.
WALK_PAGE_BUDGET = 1000
#: The practice partitions the dashboard and the learning profile judge from.
PRACTICE_PARTITIONS = ("progress", "attempts")

#: What the walk carries back of a row, by who reads it.
FIELDS = (
    # Every reader: which row it is, whose, when, and whether a deletion took it.
    "PK",
    "SK",
    "entity_type",
    "student_id",
    "created_at",
    "status",
    "owner_deletion_generation",
    # Sessions, their answers and their help requests.
    "conversation_id",
    "subject",
    "role",
    "structured",
    "escalation_status",
    "escalated_at",
    # What the Ask answers named, and the retired flow's questions.
    "knowledge_points",
    "unit_ids",
    "question_id",
    "source",
    "topic_seeds",
    "student_feedback",
)

#: What is kept of an answer's `structured`, which also holds the whole answer.
ANSWER_FIELDS = ("kind", "knowledgePoints")

type Row = dict[str, Any]


@dataclass(frozen=True, slots=True)
class _Walk:
    """The whole index of one student, newest first, page by page."""

    pages: tuple[tuple[Row, ...], ...]

    def rows(self, first_pages: int | None = None) -> list[Row]:
        return [row for page in self.pages[:first_pages] for row in page]

    def within(
        self, page_budget: int, enough: int, find: Callable[[Sequence[Row]], list[Row]]
    ) -> list[Row] | None:
        """What a read of `page_budget` 1 MB pages finds; None when the walk cannot say."""
        found = find(self.rows(page_budget))
        return found if len(found) >= enough or len(self.pages) <= page_budget else None


def _projection() -> dict[str, Any]:
    names = {f"#h{number}": field for number, field in enumerate(FIELDS)}
    return {"ProjectionExpression": ", ".join(names), "ExpressionAttributeNames": names}


def _without_text(row: Row) -> Row:
    """An answer's row without what it says: its text is let go with its page."""
    structured = row.get("structured")
    if isinstance(structured, Mapping):
        row["structured"] = {name: structured[name] for name in ANSWER_FIELDS if name in structured}
    return row


def _walk(student_id: str, *, table: Any | None = None) -> _Walk | None:
    """Every row of the student some reader may want; None past `WALK_PAGE_BUDGET`."""
    pages: list[tuple[Row, ...]] = []
    for page in islice(
        db_table.pages(
            "query",
            table=table if table is not None else db_table.table(),
            key=question_repo.STUDENT_INDEX_KEY,
            IndexName="GSI-StudentId",
            KeyConditionExpression=Key("student_id").eq(student_id),
            # Leaves out what is certainly nobody's: a practice answer, which
            # is stored without an entity type, and a message that is not an
            # assistant's. Every other row is the owners' to judge.
            FilterExpression=(
                Attr("entity_type").exists() | Attr("challenge_id").not_exists()
            )
            & learning_session.NO_MESSAGE_BUT_ANSWERS,
            Limit=PAGE_ROWS,
            ScanIndexForward=False,
            **_projection(),
        ),
        WALK_PAGE_BUDGET,
    ):
        pages.append(tuple(_without_text(row) for row in page.items))
        if page.last_key is None:
            return _Walk(tuple(pages))
    return None


class StudentHistory:
    """What the student index says of one student; see the module's description."""

    def __init__(self, student_id: str, walk: _Walk | Exception | None = None) -> None:
        self.student_id = student_id
        self._outcome = walk

    def _walked(self) -> _Walk | None:
        """The walk, if one was made; a walk that failed fails whoever asks for it."""
        if isinstance(self._outcome, Exception):
            raise self._outcome
        return self._outcome

    def questions(self) -> list[Row]:
        """The retired flow's question rows, newest first."""
        walk = self._walked()
        rows = (
            learning_session.conversation_response_items(
                question_repo.list_questions_by_student(self.student_id, limit=QUESTION_LIMIT)
            )
            if walk is None
            else walk.rows(question_repo.QUESTION_READ_MAX_PAGES)
        )
        return [row for row in rows if question_repo.is_question_record(row)][:QUESTION_LIMIT]

    def asked(self) -> list[Row]:
        """What the student's Ask answers named, newest first."""
        walk = self._walked()
        found = None if walk is None else walk.within(
            asked_knowledge_repo.READ_PAGE_BUDGET,
            asked_knowledge_repo.READ_LIMIT,
            asked_knowledge_repo.among,
        )
        return asked_knowledge_repo.list_for_student(self.student_id) if found is None else found

    def help_requests(self) -> dict[str, Row]:
        """The student's help requests, ended ones too, by session id."""
        walk = self._walked()
        if walk is None:
            return help_requests.for_student(self.student_id)
        return help_requests.among(reversed(walk.rows()), self.student_id)

    def sessions_between(self, start: datetime, end: datetime) -> learning_session.StudentPeriod:
        """The sessions and assistant answers created in `[start, end)`, oldest first."""
        walk = self._walked()
        if walk is None:
            return learning_session.between(self.student_id, start, end)
        return learning_session.between_among(reversed(walk.rows()), self.student_id, start, end)

    def newest_sessions(self, limit: int) -> list[Row]:
        """The student's `limit` newest session records."""
        walk = self._walked()
        found = None if walk is None else walk.within(
            learning_session.STUDENT_LIST_PAGE_BUDGET,
            limit,
            lambda rows: learning_session.records_among(rows, limit),
        )
        if found is None:
            return learning_session.list_for_student(self.student_id, limit=limit).items
        return found


def for_student(student_id: str) -> StudentHistory:
    """A history that reads each thing as it is asked for, by its owner's read."""
    return StudentHistory(student_id)


def read_beside(
    evidence: student_evidence.StudentEvidence,
    partitions: Iterable[str] = PRACTICE_PARTITIONS,
) -> StudentHistory:
    """Walk the index of `evidence`'s student while `evidence` reads these partitions.

    The curriculum is read beside them (`StudentEvidence.read_all`). A read
    that failed is raised where its rows are asked for; the curriculum's, here.
    """
    student_id = evidence.student_id
    practice, walk = curriculum_cache.run_all(
        [
            lambda: evidence.read_all(tuple(partitions)),
            lambda: curriculum_cache.with_table(_walk, student_id),
        ]
    )
    if isinstance(practice, Exception):
        raise practice
    return StudentHistory(student_id, walk)

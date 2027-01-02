"""A review session for one knowledge point (#70).

The star map offers "review N questions" on a unit; opening it has to hand back
that unit's cards and no others. The selection therefore happens before the
page is cut, and `dueCount` is the size of the selected set rather than the
length of the page -- otherwise a unit whose cards sort behind a fuller one
comes back empty while its badge says there is work.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import pytest

from fakes.dynamodb import FakeTable

from stoa.db import table as db_table
from stoa.db.repositories import curriculum_ops_repo, practice_repo, review_repo
from stoa.models.practice import DEFAULT_CHALLENGE_TYPE
from stoa.services import (
    curriculum_cache,
    curriculum_service,
    knowledge_map_service,
    practice_projection_service,
    review_service,
    student_evidence,
)
from stoa.services.review_scheduler import CardState

NOW = datetime(2026, 3, 2, 9, 0, tzinfo=timezone.utc)
STUDENT = "student-1"

LESSONS = [
    {"id": "lesson-a", "unitId": "unit-a", "subjectId": "math", "topicId": "t1"},
    {"id": "lesson-b", "unitId": "unit-b", "subjectId": "math", "topicId": "t1"},
    {"id": "lesson-c", "unitId": "unit-c", "subjectId": "math", "topicId": "t1"},
]

UNITS = [
    {"id": unit_id, "topicId": "t1", "subjectId": "math", "title": unit_id}
    for unit_id in ("unit-a", "unit-b", "unit-c")
]
SUBJECTS = [{"id": "math", "title": "Mathematik"}]
TOPICS = [{"id": "t1", "subjectId": "math", "title": "Thema"}]

CATALOG = {"subjects": SUBJECTS, "topics": TOPICS, "units": UNITS, "lessons": LESSONS}


def use_table(monkeypatch) -> FakeTable:
    table = FakeTable()
    table.seed_active_account(STUDENT)
    db_table.install(table)
    monkeypatch.setattr(review_repo, "_write_generation", lambda *a, **k: 1)
    monkeypatch.setattr(curriculum_service, "list_catalog", lambda **kwargs: CATALOG)
    return table


def use_challenges(monkeypatch, challenges: dict[str, dict[str, Any]]) -> None:
    monkeypatch.setattr(
        review_service.practice_repo,
        "get_challenges_by_id",
        lambda ids: {found: challenges[found] for found in ids if found in challenges},
    )


def challenge(challenge_id: str, lesson_id: str) -> dict[str, Any]:
    return {
        "challenge_id": challenge_id,
        "lesson_id": lesson_id,
        "subject_id": "math",
        "topic_id": "t1",
        "prompt": f"Frage {challenge_id}",
        "options": ["1", "2"],
        "type": "multiple_choice",
    }


def put_card(challenge_id: str, *, due_at: datetime, lesson_id: str = "") -> None:
    review_repo.save_card(
        STUDENT,
        challenge_id,
        CardState(
            stability=1.0,
            difficulty=5.0,
            due_at=due_at,
            last_reviewed_at=due_at - timedelta(days=1),
            reps=1,
            lapses=0,
        ),
        lesson_id=lesson_id,
        subject_id="math",
        topic_id="t1",
    )


def seed_a_and_b(monkeypatch) -> None:
    """Twenty cards on unit A sorting ahead of the single card on unit B."""
    challenges: dict[str, dict[str, Any]] = {}
    for index in range(20):
        card_id = f"a-{index:02d}"
        put_card(card_id, due_at=NOW - timedelta(hours=20 - index), lesson_id="lesson-a")
        challenges[card_id] = challenge(card_id, "lesson-a")
    put_card("b-0", due_at=NOW - timedelta(minutes=1), lesson_id="lesson-b")
    challenges["b-0"] = challenge("b-0", "lesson-b")
    use_challenges(monkeypatch, challenges)


def test_a_unit_behind_a_fuller_one_still_hands_back_its_own_card(monkeypatch) -> None:
    """The acceptance example: A fills the page, B must not come back empty."""
    use_table(monkeypatch)
    seed_a_and_b(monkeypatch)

    result = review_service.due_review(student_id=STUDENT, now=NOW, unit_id="unit-b")

    assert [item["challengeId"] for item in result["items"]] == ["b-0"]
    assert result["dueCount"] == 1


def test_the_due_count_is_the_whole_set_not_the_page(monkeypatch) -> None:
    use_table(monkeypatch)
    challenges: dict[str, dict[str, Any]] = {}
    for index in range(25):
        card_id = f"c-{index:02d}"
        put_card(card_id, due_at=NOW - timedelta(hours=25 - index), lesson_id="lesson-c")
        challenges[card_id] = challenge(card_id, "lesson-c")
    use_challenges(monkeypatch, challenges)

    result = review_service.due_review(student_id=STUDENT, now=NOW, unit_id="unit-c")

    assert result["dueCount"] == 25
    assert len(result["items"]) == 20
    assert [item["challengeId"] for item in result["items"]] == [
        f"c-{index:02d}" for index in range(20)
    ]


def test_the_unit_count_agrees_with_the_star_map_badge(monkeypatch) -> None:
    """`dueCount` and the map's `reviewDue` must be one number, not two.

    Both come from one rule in the student evidence (#214): a card counts
    toward its own lesson's unit and nowhere else.
    """
    use_table(monkeypatch)
    seed_a_and_b(monkeypatch)

    badges = student_evidence.for_student(STUDENT, now=NOW).review_due_by_unit

    for unit_id in ("unit-a", "unit-b", "unit-c"):
        counted = review_service.due_review(
            student_id=STUDENT, now=NOW, unit_id=unit_id
        )["dueCount"]
        assert counted == badges.get(unit_id, 0), unit_id


def test_a_card_is_placed_by_its_lesson_until_its_question_is_withdrawn(monkeypatch) -> None:
    """The card's own `lesson_id` places it, wherever its question is listed now.

    It used to count even once the question was gone: a number nobody could
    bring down, since such a card can never be answered. Now a question no
    lesson lists any more counts nowhere.
    """
    table = use_table(monkeypatch)
    put_card("moved", due_at=NOW - timedelta(hours=2), lesson_id="lesson-b")
    put_card("orphan", due_at=NOW - timedelta(hours=1), lesson_id="lesson-b")
    store_lesson(table, "lesson-b", "other")
    store_lesson(table, "lesson-c", "moved")
    store_challenge(table, "moved", "lesson-c")

    assert asked("unit-b") == (["moved"], 1)
    assert asked("unit-c") == ([], 0)


def test_a_card_without_a_lesson_belongs_to_no_unit(monkeypatch) -> None:
    """No lookup through its question: one rule, the same one the badge counts by (#214).

    Every card in production carries its lesson; one that does not is counted
    nowhere rather than placed by a second, per-card read.
    """
    use_table(monkeypatch)
    put_card("loose", due_at=NOW - timedelta(hours=1))
    use_challenges(monkeypatch, {"loose": challenge("loose", "lesson-b")})

    for unit_id in ("unit-a", "unit-b", "unit-c"):
        result = review_service.due_review(student_id=STUDENT, now=NOW, unit_id=unit_id)
        assert result["items"] == []
        assert result["dueCount"] == 0
    assert student_evidence.for_student(STUDENT, now=NOW).review_due_by_unit == {}


def test_a_card_outside_the_active_curriculum_belongs_to_no_unit(monkeypatch) -> None:
    use_table(monkeypatch)
    put_card("retired", due_at=NOW - timedelta(hours=1), lesson_id="lesson-withdrawn")
    use_challenges(monkeypatch, {"retired": challenge("retired", "lesson-withdrawn")})

    for unit_id in ("unit-a", "unit-b", "unit-c"):
        result = review_service.due_review(
            student_id=STUDENT, now=NOW, unit_id=unit_id
        )
        assert result["items"] == []
        assert result["dueCount"] == 0


NOTHING = {"dueCount": 0, "scheduledCount": 0, "nextDueAt": ""}


def _due_on_the_stars() -> int:
    """The star map's own answer: its stars' `reviewDue` added up."""
    sky = knowledge_map_service.knowledge_map(student_evidence.for_student(STUDENT, now=NOW))
    return sum(star["reviewDue"] for star in sky["stars"])


def test_a_live_lesson_under_a_star_the_map_does_not_show_is_not_counted(monkeypatch) -> None:
    use_table(monkeypatch)
    seed_a_and_b(monkeypatch)
    monkeypatch.setattr(
        curriculum_service, "list_catalog", lambda **_kwargs: {**CATALOG, "units": UNITS[1:]}
    )

    summary = review_service.review_summary(student_id=STUDENT, now=NOW)

    assert summary["dueCount"] == _due_on_the_stars() == 1
    assert summary["scheduledCount"] == 1


def test_the_reminder_says_what_the_stars_say(monkeypatch) -> None:
    """One rule (#838): its due count is the stars' due counts added up."""
    use_table(monkeypatch)
    seed_a_and_b(monkeypatch)
    soon, later = NOW + timedelta(hours=2), NOW + timedelta(days=3)
    put_card("a-later", due_at=later, lesson_id="lesson-a")
    put_card("b-soon", due_at=soon, lesson_id="lesson-b")
    # None of these has a star: due, and waiting sooner than any that has.
    put_card("retired", due_at=NOW - timedelta(days=1), lesson_id="lesson-withdrawn")
    put_card("loose", due_at=NOW - timedelta(days=1))
    put_card("retired-soon", due_at=NOW + timedelta(hours=1), lesson_id="lesson-withdrawn")

    summary = review_service.review_summary(student_id=STUDENT, now=NOW)

    assert summary["dueCount"] == _due_on_the_stars() == 21
    assert summary["scheduledCount"] == 23
    assert summary["nextDueAt"] == soon.isoformat()


def test_cards_of_a_withdrawn_lesson_alone_call_for_nothing(monkeypatch) -> None:
    """They are kept, and count again once the lesson is back."""
    use_table(monkeypatch)
    put_card("retired", due_at=NOW - timedelta(hours=1), lesson_id="lesson-withdrawn")

    assert review_service.review_summary(student_id=STUDENT, now=NOW) == NOTHING

    back = {"id": "lesson-withdrawn", "unitId": "unit-c"}
    monkeypatch.setattr(
        curriculum_service,
        "list_catalog",
        lambda **_kwargs: {**CATALOG, "lessons": [*LESSONS, back]},
    )
    assert review_service.review_summary(student_id=STUDENT, now=NOW)["dueCount"] == 1


def test_the_reminder_counts_the_same_from_cards_read_whole(monkeypatch) -> None:
    use_table(monkeypatch)
    seed_a_and_b(monkeypatch)
    whole = student_evidence.for_student(STUDENT, now=NOW)
    assert len(whole.due_cards) == 21

    assert (
        whole.review_schedule
        == student_evidence.for_student(STUDENT, now=NOW).review_schedule
        == student_evidence.ReviewSchedule(due=21, scheduled=21, next_due_at="")
    )


@pytest.mark.parametrize("broken", ["cards", "catalog"])
def test_a_reminder_that_cannot_be_counted_says_nothing(
    monkeypatch, caplog: pytest.LogCaptureFixture, broken: str
) -> None:
    use_table(monkeypatch)
    seed_a_and_b(monkeypatch)

    def fail(*_args: Any, **_kwargs: Any) -> Any:
        raise RuntimeError("unavailable")

    if broken == "cards":
        monkeypatch.setattr(review_repo, "list_card_dues", fail)
    else:
        monkeypatch.setattr(curriculum_service, "list_catalog", fail)

    assert review_service.review_summary(student_id=STUDENT, now=NOW) == NOTHING
    assert "Review summary unavailable" in caplog.text


def test_without_a_unit_the_answer_is_what_it_always_was(monkeypatch) -> None:
    use_table(monkeypatch)
    seed_a_and_b(monkeypatch)

    result = review_service.due_review(student_id=STUDENT, now=NOW)

    # The old page: the first twenty due cards, soonest first, counted by page.
    assert [item["challengeId"] for item in result["items"]] == [
        f"a-{index:02d}" for index in range(20)
    ]
    assert result["dueCount"] == 20
    assert result["generatedAt"] == NOW.isoformat()


# ── the page is cut after what cannot be asked, not before ──


def store_challenge(table: FakeTable, challenge_id: str, lesson_id: str) -> None:
    """One question as a publish writes it: the versioned row and its pointer."""
    row = practice_repo.version_challenge(
        {
            "PK": "PRACTICE",
            "SK": f"CHALLENGE#{lesson_id}#{challenge_id}",
            **challenge(challenge_id, lesson_id),
        }
    )
    table.put_item(Item=row)
    table.put_item(Item=practice_repo.challenge_pointer(row))


def put_cards(prefix: str, count: int, *, days_ago: int, lesson_id: str = "lesson-a") -> list[str]:
    """`count` due cards, oldest first, all of them before those of a smaller `days_ago`."""
    ids = [f"{prefix}-{index:04d}" for index in range(count)]
    for index, card_id in enumerate(ids):
        put_card(
            card_id,
            due_at=NOW - timedelta(days=days_ago) + timedelta(seconds=index),
            lesson_id=lesson_id,
        )
    return ids


def asked(unit_id: str | None = None) -> tuple[list[str], int]:
    result = review_service.due_review(student_id=STUDENT, now=NOW, unit_id=unit_id)
    return [item["challengeId"] for item in result["items"]], result["dueCount"]


@pytest.mark.parametrize("unit_id", [None, "unit-a"])
def test_withdrawn_questions_at_the_front_do_not_use_up_the_page(
    monkeypatch, unit_id: str | None
) -> None:
    table = use_table(monkeypatch)
    put_cards("gone", 25, days_ago=9)
    live = put_cards("live", 30, days_ago=2)
    for card_id in live:
        store_challenge(table, card_id, "lesson-a")

    # A unit's own count stays the whole set, the star's badge.
    assert asked(unit_id) == (live[:20], 20 if unit_id is None else 55)
    # Passing a card over leaves it as it was.
    assert sum(pk == f"REVIEW#{STUDENT}" for pk, _sk in table.rows) == 55


def test_withdrawn_questions_in_between_keep_the_order(monkeypatch) -> None:
    table = use_table(monkeypatch)
    cards = put_cards("mixed", 60, days_ago=2)
    for card_id in cards[::2]:
        store_challenge(table, card_id, "lesson-a")

    assert asked() == (cards[::2][:20], 20)


def test_fewer_left_than_the_page_holds_are_all_handed_out(monkeypatch) -> None:
    table = use_table(monkeypatch)
    put_cards("gone", 150, days_ago=9)
    live = put_cards("live", 3, days_ago=2)
    for card_id in live:
        store_challenge(table, card_id, "lesson-a")

    assert asked() == (live, 3)


def test_cards_no_star_offers_are_not_asked_either(monkeypatch) -> None:
    """The list asks what the summary counts: one placement rule (`card_unit`)."""
    table = use_table(monkeypatch)
    unplaced = [
        *put_cards("retired", 25, days_ago=9, lesson_id="lesson-withdrawn"),
        *put_cards("loose", 2, days_ago=8, lesson_id=""),
        *put_cards("unshown", 2, days_ago=7, lesson_id="lesson-a"),
    ]
    live = put_cards("live", 4, days_ago=2, lesson_id="lesson-b")
    for card_id in [*unplaced, *live]:
        store_challenge(table, card_id, "lesson-b")
    monkeypatch.setattr(
        curriculum_service, "list_catalog", lambda **_kwargs: {**CATALOG, "units": UNITS[1:]}
    )

    assert asked() == (live, 4)
    assert review_service.review_summary(student_id=STUDENT, now=NOW)["dueCount"] == 4


def test_a_question_whose_pointer_outlived_it_is_passed_over(monkeypatch) -> None:
    table = use_table(monkeypatch)
    dangling, stale, live = put_cards("card", 3, days_ago=2)
    for card_id in (dangling, stale, live):
        store_challenge(table, card_id, "lesson-a")
    del table.rows[("PRACTICE", f"CHALLENGE#lesson-a#{dangling}")]
    table.rows[("PRACTICE", f"CHALLENGE#lesson-a#{stale}")]["prompt"] = "anders"

    assert practice_repo.get_challenge(dangling) is practice_repo.get_challenge(stale) is None
    assert asked() == ([live], 1)


@pytest.mark.parametrize(
    ("gone", "live", "dangling", "batches"),
    [
        # Most students: the first page's pointers, then its rows.
        (0, 30, False, 2),
        # All withdrawn: pointers only, 20 and then a hundred at a time.
        (1000, 0, False, 11),
        # The worst case: every pointer still there, every row gone.
        (1000, 0, True, 22),
    ],
)
def test_the_look_up_reads_in_batches_not_card_by_card(
    monkeypatch, gone: int, live: int, dangling: bool, batches: int
) -> None:
    table = use_table(monkeypatch)
    for card_id in put_cards("gone", gone, days_ago=9) if dangling else ():
        store_challenge(table, card_id, "lesson-a")
        del table.rows[("PRACTICE", f"CHALLENGE#lesson-a#{card_id}")]
    if not dangling:
        put_cards("gone", gone, days_ago=9)
    for card_id in put_cards("live", live, days_ago=2):
        store_challenge(table, card_id, "lesson-a")
    reads = {"batch_get_item": 0, "get_item": 0}
    for name in reads:
        real = getattr(table, name)

        def counted(*args: Any, _name: str = name, _real: Any = real, **kwargs: Any) -> Any:
            reads[_name] += 1
            return _real(*args, **kwargs)

        monkeypatch.setattr(table, name, counted)

    assert asked()[1] == min(live, 20)
    # The one single read is the catalog stamp (`curriculum_cache`).
    assert reads == {"batch_get_item": batches, "get_item": 1}


def test_a_question_the_batch_left_unread_is_asked_for_again_not_taken_for_withdrawn(
    monkeypatch,
) -> None:
    table = use_table(monkeypatch)
    live = put_cards("live", 5, days_ago=2)
    for card_id in live:
        store_challenge(table, card_id, "lesson-a")
    real = table.batch_get_item
    sizes: list[int] = []

    def two_at_a_time(**kwargs: Any) -> dict[str, Any]:
        [(name, request)] = kwargs["RequestItems"].items()
        sizes.append(len(request["Keys"]))
        answer = real(RequestItems={name: {**request, "Keys": request["Keys"][:2]}})
        if left := request["Keys"][2:]:
            answer["UnprocessedKeys"] = {name: {"Keys": left}}
        return answer

    monkeypatch.setattr(table, "batch_get_item", two_at_a_time)

    assert asked() == (live, 5)
    assert sizes == [5, 3, 1, 5, 3, 1]


def test_an_id_asked_for_twice_is_read_once(monkeypatch) -> None:
    table = use_table(monkeypatch)
    store_challenge(table, "live", "lesson-a")

    assert list(practice_repo.get_challenges_by_id(["live", "live", "gone", ""])) == ["live"]
    sizes = [
        len(asked_for["Keys"])
        for operation, request in table.requests
        if operation == "batch_get_item"
        for asked_for in request["RequestItems"].values()
    ]
    assert sizes == [2, 1]


# ── a withdrawn question is counted nowhere, told by the kept lesson rows ──


def store_lesson(table: FakeTable, lesson_id: str, *listed: str, **fields: Any) -> None:
    """A lesson row with the index a publish writes of the questions `listed`."""
    index = practice_repo.exercise_index({"challenge_id": found} for found in listed)
    row = {"lesson_id": lesson_id, "unit_id": "u", "exercise_index": index, **fields}
    table.seed({"PK": "PRACTICE", "SK": f"LESSON#{lesson_id}", **row})
    curriculum_cache.forget()


def seed_listed_and_withdrawn(table: FakeTable) -> tuple[list[str], list[str]]:
    """On lesson A: thirty withdrawn cards, then three live ones. One of each waits."""
    gone = put_cards("gone", 30, days_ago=9)
    live = put_cards("live", 3, days_ago=2)
    put_card("gone-later", due_at=NOW + timedelta(hours=1), lesson_id="lesson-a")
    put_card("live-later", due_at=NOW + timedelta(hours=5), lesson_id="lesson-a")
    for card_id in [*live, "live-later"]:
        store_challenge(table, card_id, "lesson-a")
    return gone, live


def test_every_number_leaves_withdrawn_questions_out(monkeypatch) -> None:
    table = use_table(monkeypatch)
    _gone, live = seed_listed_and_withdrawn(table)
    store_lesson(table, "lesson-a", *live, "live-later")

    assert review_service.review_summary(student_id=STUDENT, now=NOW) == {
        "dueCount": 3,
        "scheduledCount": 4,
        "nextDueAt": (NOW + timedelta(hours=5)).isoformat(),
    }
    evidence = student_evidence.for_student(STUDENT, now=NOW)
    assert evidence.review_due_by_unit == {"unit-a": 3}
    assert _due_on_the_stars() == 3
    assert asked("unit-a") == asked() == (live, 3)
    # Told from cards read whole as from their due times alone.
    assert len(evidence.due_cards) == 33 and evidence.review_schedule.due == 3
    # Nothing of the student's went.
    assert sum(pk == f"REVIEW#{STUDENT}" for pk, _sk in table.rows) == 35


def test_telling_the_withdrawn_costs_no_read(monkeypatch) -> None:
    def reads(*listed: str) -> dict[str, int]:
        table = use_table(monkeypatch)
        put_cards("gone", 300, days_ago=9)
        for lesson in LESSONS:
            store_lesson(table, str(lesson["id"]), *listed)
        table.calls.clear()
        due = review_service.review_summary(student_id=STUDENT, now=NOW)["dueCount"]
        assert due == (300 if listed else 0)
        return {name: count for name, count in table.calls.items() if count}

    every = [f"gone-{index:04d}" for index in range(300)]
    # The cards, the four kinds of curriculum row, and the catalog stamp.
    assert reads() == reads(*every) == {"query": 5, "get_item": 1}


@pytest.mark.parametrize(
    "fields",
    [
        {"exercise_index": None},
        {"exercise_index": "damaged"},
        {"exercise_index": [{"id": "live-0000"}, {"skills": []}]},
        {"exercise_index": None, "rollout_state": "draft"},
    ],
    ids=["none", "no list", "an entry without an id", "none, and not read through"],
)
@pytest.mark.parametrize("lesson_id", ["lesson-a", "lesson-c"])
def test_a_lesson_that_cannot_say_what_it_lists_hides_no_card(
    monkeypatch, lesson_id: str, fields: dict[str, Any]
) -> None:
    """As before the index was asked: counted, and passed over when the page is made.

    Also when it is another lesson: the card's question may have moved there.
    """
    table = use_table(monkeypatch)
    _gone, live = seed_listed_and_withdrawn(table)
    store_lesson(table, "lesson-a", "something-else")
    store_lesson(table, lesson_id, **fields)
    if lesson_id == "lesson-c":
        for card_id in live:
            store_challenge(table, card_id, "lesson-c")

    items, count = asked("unit-a")

    assert items == live
    # Lesson C without an index is read through its questions, the live three.
    told = lesson_id == "lesson-c" and fields in ({"exercise_index": None}, {"exercise_index": "damaged"})
    assert count == review_service.review_summary(student_id=STUDENT, now=NOW)["dueCount"]
    assert count == (3 if told else 33)


def test_a_lesson_row_that_is_not_there_hides_no_card(monkeypatch) -> None:
    table = use_table(monkeypatch)
    _gone, live = seed_listed_and_withdrawn(table)
    store_lesson(table, "lesson-b", "something-else")

    assert asked("unit-a") == (live, 33)


def test_a_question_listed_a_moment_longer_than_it_exists_is_not_asked(monkeypatch) -> None:
    """A withdrawal takes the pointers before the lesson row, a kept snapshot later still."""
    table = use_table(monkeypatch)
    gone, live = seed_listed_and_withdrawn(table)
    store_lesson(table, "lesson-a", *gone, *live)

    assert asked("unit-a") == (live, 33)


def test_a_question_retired_in_place_is_withdrawn_too(monkeypatch) -> None:
    """The seed keeps a retired question's row and pointer, archived and out of the index."""
    table = use_table(monkeypatch)
    retired, live = put_cards("card", 2, days_ago=2)
    for card_id in (retired, live):
        store_challenge(table, card_id, "lesson-a")
    store_lesson(table, "lesson-a", live)

    assert practice_repo.get_challenge(retired) is not None
    assert asked("unit-a") == asked() == ([live], 1)


def test_a_publish_keeps_the_index_and_the_pointers_one_list(monkeypatch) -> None:
    """Dropped by a version, back with a rollback: counted exactly while it can be asked."""
    table = use_table(monkeypatch)
    cards = put_cards("q", 3, days_ago=2)
    lesson = {"title": "A", "subject_id": "math", "topic_id": "t1", "unit_id": "unit-a"}

    def publish(version_id: str, exercise_ids: list[str]) -> None:
        exercises = [{"exercise_id": found, "prompt": found} for found in exercise_ids]
        curriculum_ops_repo.put_published_projection(
            {"public_id": "lesson-a", "version_id": version_id, "lesson": dict(lesson),
             "exercises": exercises},
            {"manifest_id": f"m-{version_id}"},
        )
        curriculum_cache.touch_catalog_stamp()

    for version_id, listed in (("v1", cards), ("v2", cards[1:]), ("v1", cards)):
        publish(version_id, listed)
        pointers = {
            str(row["challenge_id"])
            for row in table.rows.values()
            if row.get("entity_type") == practice_repo.CHALLENGE_POINTER_ENTITY
        }
        assert pointers == set(listed)
        assert asked("unit-a") == (listed, len(listed))
        summary = review_service.review_summary(student_id=STUDENT, now=NOW)
        assert summary["dueCount"] == len(listed)


# ── a question with no stored type is the same kind on both pages (#124) ──


def _typeless(challenge_id: str, lesson_id: str) -> dict[str, Any]:
    """A curriculum row exactly as 60 of the 120 in production stand: no `type`.

    No `options` either, which is why a `multiple_choice` default made it
    unanswerable: a choice question with nothing to choose from.
    """
    return {
        "challenge_id": challenge_id,
        "lesson_id": lesson_id,
        "subject_id": "math",
        "topic_id": "t1",
        "unit_id": "unit-a",
        "grade_level": "Sek1",
        "prompt": f"Frage {challenge_id}",
    }


def _review_types(monkeypatch, challenges: dict[str, dict[str, Any]]) -> dict[str, str]:
    use_table(monkeypatch)
    use_challenges(monkeypatch, challenges)
    for challenge_id, raw in challenges.items():
        put_card(challenge_id, due_at=NOW - timedelta(hours=1), lesson_id=raw["lesson_id"])
    due = review_service.due_review(student_id=STUDENT, now=NOW)
    return {item["challengeId"]: item["type"] for item in due["items"]}


def _lesson_types(challenges: dict[str, dict[str, Any]]) -> dict[str, str]:
    return {
        challenge_id: practice_projection_service.build_challenge_preview(raw)["type"]
        for challenge_id, raw in challenges.items()
    }


def test_a_question_is_the_same_kind_on_the_review_page_as_in_its_lesson(monkeypatch) -> None:
    """The two paths compared with each other, not with a literal.

    Asserting either side equals `"text_input"` leaves the other free to drift,
    which is the state this found: the lesson stage said `text_input` and the
    review page said `multiple_choice` for the same row.
    """
    challenges = {
        "c-none": _typeless("c-none", "lesson-a"),
        "c-text": {**_typeless("c-text", "lesson-a"), "type": "text_input"},
        "c-choice": {
            **_typeless("c-choice", "lesson-a"),
            "type": "multiple_choice",
            "options": ["1", "2"],
        },
        "c-blank": {**_typeless("c-blank", "lesson-a"), "type": ""},
    }

    assert _review_types(monkeypatch, challenges) == _lesson_types(challenges)


def test_the_two_paths_are_not_agreeing_by_saying_nothing(monkeypatch) -> None:
    """The negative control.

    Two implementations that both returned `""` - or both dropped the field -
    would satisfy the comparison above. The kinds actually produced have to be
    the kinds the rows asked for, and a row with no type has to come out as
    the shared default rather than as a choice question.
    """
    challenges = {
        "c-none": _typeless("c-none", "lesson-a"),
        "c-choice": {
            **_typeless("c-choice", "lesson-a"),
            "type": "multiple_choice",
            "options": ["1", "2"],
        },
    }

    produced = _review_types(monkeypatch, challenges)

    assert produced == {
        "c-none": DEFAULT_CHALLENGE_TYPE,
        "c-choice": "multiple_choice",
    }
    assert DEFAULT_CHALLENGE_TYPE != "multiple_choice"


def test_a_question_with_no_type_is_never_sent_as_a_choice_with_no_choices(monkeypatch) -> None:
    """What the student actually hits: nothing to choose from and no way to answer."""
    challenges = {"c-none": _typeless("c-none", "lesson-a")}

    use_table(monkeypatch)
    use_challenges(monkeypatch, challenges)
    put_card("c-none", due_at=NOW - timedelta(hours=1), lesson_id="lesson-a")
    item = review_service.due_review(student_id=STUDENT, now=NOW)["items"][0]

    assert item["options"] == []
    assert item["type"] != "multiple_choice"

"""Which submissions count as the key, and which still do not.

The seed prompts write numbers the Swiss way (`π ≈ 3,14`, `4,5 m`, `CHF 40.–`)
while the keys use a point, so an answer in the prompt's own notation was marked
wrong. Writing a value differently is forgiven; giving a different value is not -
a fraction the exercise asked to reduce stays wrong unreduced. Equivalent forms an
author wants to count are listed per exercise as `accepted_answers`; the cases at
the bottom are the ZAP fractions batch's own lists from #106.
"""

from __future__ import annotations

import pytest

from stoa.services import answer_judging, answer_recording


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        # geometrie-l2-c1: "Verwende π ≈ 3,14", key 31.4
        ("31,4", "31.4"),
        ("31.40", "31.4"),
        # textaufgaben-l1-c1: CHF amounts
        ("10.80", "10.8"),
        ("10,80", "10.8"),
        # prozentrechnung-l2-c1: "CHF 40.–"
        ("34.–", "34"),
        ("34.-", "34"),
        ("34.00", "34"),
        ("1'200", "1200"),
        ("1’200.50", "1200.5"),
        ("−5", "-5"),
        ("  27  ", "27"),
        ("18.", "18"),
        # gleichungen-l3-c1: spacing around operators
        ("x - 8 = 17", "x-8=17"),
        ("X-8 = 17", "x-8=17"),
        ("2 / 3", "2/3"),
        ("4 11/12", "4 11/12"),
        ("4  11 / 12", "4 11/12"),
        ("2x + 7 = 21", "2x+7=21"),
        ("Dreieck", "dreieck"),
    ],
)
def test_a_different_writing_of_the_key_is_right(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        # brueche-l1-c2: "Kürze den Bruch 12/18 so weit wie möglich"
        ("4/6", "2/3"),
        ("12/18", "2/3"),
        ("0.5", "1/2"),
        ("31.5", "31.4"),
        ("3.14", "31.4"),
        ("314", "31.4"),
        ("1,200", "1200"),
        ("411/12", "4 11/12"),
        ("x-8=71", "x-8=17"),
        ("", ""),
        ("  ", "0"),
    ],
)
def test_a_different_value_is_still_wrong(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        # A list of values is written with "; " so "3,2" is never read as 3.2
        # (stoa-backend#422); French puts a space before it, others leave both out.
        ("7 ; -7", "7; -7"),
        ("7;-7", "7; -7"),
        ("x = 7 ; x = -7", "x=7; x=-7"),
        ("1 ; 2 ; 3", "1; 2; 3"),
        # A point's coordinates are written with a bar in Switzerland: P(2 | 3).
        ("P(16 | 15)", "P(16|15)"),
        ("(2|3)", "( 2 | 3 )"),
        # An iPad turns ' into ’; a key may use the prime ′ for minutes.
        ("63°12’", "63°12′"),
        ("63°12'", "63°12′"),
        ("63° 12’", "63°12′"),
        ("37 ° 42 ′", "37°42′"),
    ],
)
def test_spacing_around_list_and_point_separators_and_the_apostrophes_are_forgiven(
    submitted: str, key: str
) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("3,2", "3; 2"),
        ("3.2", "3; 2"),
        ("2; 3", "3; 2"),
        ("63°21′", "63°12′"),
        ("(3|2)", "(2|3)"),
    ],
)
def test_a_list_or_point_with_other_values_is_still_wrong(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# ── thousands separators ─────────────────────────────────────────────────────
# Swiss pupils group thousands with an apostrophe (10'000, an iPad's 10’000) or a
# space, which a keyboard may type as a no-break or narrow no-break space. Spaces
# also separate other things (the whole part of a mixed number, two numbers), so
# a space groups thousands only where every group after the first is exactly
# three digits and nothing around it could make it two numbers.

NBSP = " "
NARROW_NBSP = " "


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("10 000", "10000"),
        (f"10{NBSP}000", "10000"),
        (f"10{NARROW_NBSP}000", "10000"),
        ("10'000", "10000"),
        ("10’000", "10000"),
        ("10000", "10 000"),
        ("10'000", f"10{NARROW_NBSP}000"),
        ("1 234 567", "1234567"),
        ("999 999", "999999"),
        ("1 234,5", "1234.5"),
        ("1 234.50", "1234.5"),
        ("-10 000", "-10000"),
        ("−10 000", "-10000"),
        ("12 500.–", "12500"),
        ("10 000 m", "10000 m"),
        ("10 000m", "10000 m"),
        ("x = 10 000", "x=10000"),
        ("10 000; 20 000", "10000; 20000"),
        ("P(1 000 | 2 000)", "P(1000|2000)"),
    ],
)
def test_a_number_grouped_in_thousands_is_the_number(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        # Groups that are not three digits are not a thousands separator.
        ("1 2", "12"),
        ("10 00", "1000"),
        ("1 0000", "10000"),
        ("1000 000", "1000000"),
        ("12 3456", "123456"),
        ("1 000 00", "100000"),
        ("1 000 0000", "10000000"),
        # A number next to a grouped one stays its own number.
        ("5 1 000", "51000"),
        ("5 1 000", "5 1000"),
        # The whole part of a mixed number, and a fraction's terms, stay apart.
        ("4 125/1000", "4125/1000"),
        ("4 125 / 1000", "4125/1000"),
        ("1/2 000", "1/2000"),
        # Decimals are never grouped.
        ("3,141 592", "3.141592"),
        # A list or a point keeps its numbers apart.
        ("10 000; 20 000", "1000020000"),
        ("P(1 000 | 2 000)", "P(1000 2000)"),
    ],
)
def test_spaces_that_do_not_group_thousands_keep_the_numbers_apart(
    submitted: str, key: str
) -> None:
    assert not answer_judging.judge(submitted, key)


def test_a_mixed_number_with_a_three_digit_numerator_keeps_its_whole_part() -> None:
    assert answer_judging.normalize_answer("4 125/1000") == "4 125/1000"
    assert answer_judging.judge("4 125 / 1000", "4 125/1000")


def test_a_choices_answer_compares_grouped_thousands_item_by_item() -> None:
    assert answer_judging.judge(["10 000", "2"], ["10000", "2"])
    assert not answer_judging.judge(["10 000", "2"], ["10000", "3"])


def test_choices_and_list_answers_compare_item_by_item() -> None:
    assert answer_judging.judge(["1/2", "0,75"], ["1/2", "0.75"])
    assert not answer_judging.judge(["0,75", "1/2"], ["1/2", "0.75"])
    assert answer_judging.judge("Der Umfang verdoppelt sich", "der Umfang verdoppelt sich")


@pytest.mark.parametrize(
    ("key", "accepted", "right", "wrong"),
    [
        # EX-D0821-BUNG-2-A: "Kürze das Resultat vollständig"
        ("59/12", ["4 11/12"], ["59/12", "4 11/12", "4 11 / 12"], ["118/24", "4.916"]),
        # EX-D0821-BUNG-2-D lists the decimal too
        ("11/4", ["2 3/4", "2.75"], ["2,75", "2 3/4", "11/4"], ["22/8", "2.7"]),
        # EX-D0011-5: unit optional
        ("86.5", ["86.5 kg"], ["86,5", "86,5 kg", "86.5kg", "86,50 KG"], ["86,5 g", "865"]),
        # EX-D0005-3A: "Fr." as written in the source answer
        ("100", ["100 Fr.", "100 CHF"], ["100", "100 Fr", "100 fr.", "100 CHF"], ["10"]),
        # EX-D0070-8: unit required for full credit, so the bare number is not listed
        ("3120 km", ["3120000 m"], ["3120 km", "3'120 km", "3120000 m"], ["3120", "3120 m"]),
        # Thousands grouped by a space, in the key, in a listed alternative or in
        # the submission.
        (
            "12500 CHF",
            ["12 500 Fr."],
            ["12 500 CHF", "12 500 chf", "12500 Fr.", "12'500 fr", "12’500.– Fr."],
            ["12 50 CHF", "125 00 Fr.", "1 2500 CHF", "12 500"],
        ),
        (
            "1 000 000 m",
            ["1 000 km"],
            ["1000000 m", "1'000'000 m", "1 000 000m", "1000 km", "1 000 km"],
            ["100 000 m", "1 000 m", "1000 000 m"],
        ),
    ],
)
def test_listed_alternatives_count_and_nothing_else_does(
    key: str, accepted: list[str], right: list[str], wrong: list[str]
) -> None:
    challenge = {"correct_answer": key, "accepted_answers": accepted}
    for submitted in right:
        assert answer_judging.judge_challenge(submitted, challenge), submitted
    for submitted in wrong:
        assert not answer_judging.judge_challenge(submitted, challenge), submitted


def test_a_malformed_alternatives_field_counts_as_none() -> None:
    assert answer_judging.accepted_answers({"accepted_answers": "18"}) == []
    assert answer_judging.accepted_answers({"accepted_answers": [18, None, " ", "18"]}) == ["18"]
    assert not answer_judging.judge_challenge(
        "19", {"correct_answer": "18", "accepted_answers": "19"}
    )


def test_the_quiz_entry_point_judges_by_the_same_rules() -> None:
    assert answer_recording.judge({"correct_answer": "31.4"}, "31,4", locale="de").correct
    assert not answer_recording.judge({"correct_answer": "2/3"}, "4/6", locale="de").correct


def test_the_answer_route_records_a_listed_alternative_as_right(monkeypatch) -> None:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from actor_helpers import install_actor_overrides
    from stoa.routers import practice
    from stoa.services import curriculum_analytics_service

    challenge = {
        "challenge_id": "exercise-1",
        "lesson_id": "lesson-1",
        "subject_id": "math",
        "topic_id": "brueche",
        "prompt": "Wie schwer ist die Kiste?",
        "correct_answer": "86.5",
        "accepted_answers": ["86.5 kg"],
        "explanation": "86,5 kg.",
    }
    recorded: list[bool] = []
    repo = curriculum_analytics_service.curriculum_analytics_repo
    monkeypatch.setattr(repo, "record_student_signal", lambda item, **_kwargs: None)
    monkeypatch.setattr(repo, "increment_metric", lambda item: None)
    monkeypatch.setattr(
        practice.practice_repo, "get_challenge", lambda challenge_id: dict(challenge)
    )
    monkeypatch.setattr(
        practice.practice_repo, "get_challenges", lambda lesson_id: [dict(challenge)]
    )
    monkeypatch.setattr(
        practice.practice_repo,
        "put_attempt",
        lambda *args, **kwargs: (
            recorded.append(args[3])
            or {
                "attempt_id": f"attempt-{len(recorded)}",
                "student_id": args[0],
                "challenge_id": args[1],
                "student_answer": args[2],
                "correct": args[3],
                **kwargs,
            }
        ),
    )
    app = FastAPI()
    app.include_router(practice.router, prefix="/practice")
    install_actor_overrides(app, {"sub": "student-1", "role": "student"})
    client = TestClient(app)

    for answer in ("86,5 kg", "86,50", "865"):
        response = client.post("/practice/challenges/exercise-1/answer", json={"answer": answer})
        assert response.status_code == 200

    assert recorded == [True, True, False]


@pytest.mark.parametrize(
    ("key", "submitted"),
    [
        ("4000", "4,000"),
        ("1200", "1,200"),
        ("10000", "10,000"),
        ("1000000", "1,000,000"),
        ("12500.5", "12,500.5"),
        ("-4000", "-4,000"),
        ("4000 m", "4,000 m"),
        ("x=1200", "x = 1,200"),
    ],
)
def test_english_readers_may_group_thousands_with_commas(key: str, submitted: str) -> None:
    challenge = {"correct_answer": key}
    assert answer_judging.judge_challenge(submitted, challenge, locale="en"), submitted
    # A comma is a decimal comma in the other languages: 4,000 is 4 there.
    for locale in ("de", "fr", "it", None):
        assert not answer_judging.judge_challenge(submitted, challenge, locale=locale), (
            locale,
            submitted,
        )


@pytest.mark.parametrize(
    ("key", "submitted"),
    [
        ("3.2", "3,2"),  # the decimal reading still counts in English
        ("4", "4,000"),
        ("1.5", "1,5"),
        ("0.125", "0,125"),
    ],
)
def test_the_decimal_comma_still_counts_in_english(key: str, submitted: str) -> None:
    assert answer_judging.judge_challenge(submitted, {"correct_answer": key}, locale="en")


@pytest.mark.parametrize(
    ("key", "submitted"),
    [
        ("1200", "12,00"),  # not groups of three
        ("1200", "1,2000"),
        ("4000", "4,00,0"),
        ("1200", "1,200,5"),
        ("12000", "12,0000"),
    ],
)
def test_only_well_formed_comma_groups_count_as_thousands(key: str, submitted: str) -> None:
    assert not answer_judging.judge_challenge(submitted, {"correct_answer": key}, locale="en")


def test_the_quiz_entry_point_reads_english_comma_thousands() -> None:
    assert answer_recording.judge({"correct_answer": "4000"}, "4,000", locale="en").correct
    assert not answer_recording.judge({"correct_answer": "4000"}, "4,000", locale="de").correct


# Number words (#741): a whole-number key from 0 to 20 also takes
# the number written as a word in German, English, French or Italian, in every
# reading language. kb-d-saetze-satzglieder-proben-2-q6 (4),
# kb-d-saetze-haupt-nebensatz-3-q8 (1), kb-e-p143-q4 (2) marked these wrong.
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("vier", "4"),
        ("four", "4"),
        ("quatre", "4"),
        ("quattro", "4"),
        ("Vier", "4"),
        (" VIER. ", "4"),
        ("eins", "1"),
        ("ein", "1"),
        ("eine", "1"),
        ("einer", "1"),
        ("one", "1"),
        ("un", "1"),
        ("une", "1"),
        ("uno", "1"),
        ("una", "1"),
        ("zwei", "2"),
        ("zwo", "2"),
        ("two", "2"),
        ("null", "0"),
        ("zero", "0"),
        ("zéro", "0"),
        ("zwölf", "12"),
        ("Zwölf", "12"),
        ("douze", "12"),
        ("dodici", "12"),
        ("twelve", "12"),
        ("elf", "11"),
        ("dreizehn", "13"),
        ("sechzehn", "16"),
        ("siebzehn", "17"),
        ("dix-sept", "17"),
        ("dix sept", "17"),
        ("dix - neuf", "19"),
        ("diciassette", "17"),
        ("nineteen", "19"),
        ("zwanzig", "20"),
        ("vingt", "20"),
        ("venti", "20"),
        ("twenty", "20"),
        ("sechs", "6.0"),
        ("drei", "3.–"),
    ],
)
def test_a_whole_number_key_takes_the_number_as_a_word(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)
    for locale in ("de", "en", "fr", "it", None):
        assert answer_judging.judge_challenge(submitted, {"correct_answer": key}, locale=locale)


def test_a_listed_whole_number_alternative_takes_the_word_too() -> None:
    assert answer_judging.judge("drei", "x = 3", ["3"])


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("fünf", "4"),
        ("vier", "14"),
        ("vier", "-4"),
        ("einundzwanzig", "21"),
        ("twenty-one", "21"),
        ("vier", "x=4"),
        ("vier", "4 cm"),
        ("zwei Wochen", "2"),
        ("zwei Wochen", "2 Wochen"),
        ("vier", "1:4"),
        ("fünfzehn", "15.15"),
        ("eins", "1/2"),
        ("vier", "4.5"),
        ("vier", "4; 5"),
        # One way only: the key written as a word does not take the digit.
        ("4", "vier"),
        ("1", "one"),
        # The grader folds no umlauts, so neither do the number words.
        ("zwoelf", "12"),
        ("vierer", "4"),
        ("ein paar", "2"),
        ("", "0"),
    ],
)
def test_number_words_leave_everything_else_as_it_was(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


def test_a_list_answer_is_not_read_as_number_words() -> None:
    assert not answer_judging.judge(["zwei", "drei"], ["2", "3"])
    assert answer_judging.judge(["2", "3"], ["2", "3"])


def test_the_quiz_entry_point_takes_number_words_with_the_german_key_merged() -> None:
    challenge = {
        "correct_answer": "4",
        "translations": {"en": {"correct_answer": "4"}, "fr": {"correct_answer": "4"}},
    }
    for locale, word in (("de", "vier"), ("en", "four"), ("fr", "quatre"), ("en", "vier")):
        judgement = answer_recording.judge(challenge, word, locale=locale)
        assert judgement.correct, (locale, word)


# Degrees (#741): kb-m-057-q1 is keyed 35.5 and rejected "35.5°"; its siblings
# kb-m-063-q1 and kb-m-265-q5 listed "50°" and "50 Grad" by hand.
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("35.5°", "35.5"),
        ("35.5 °", "35.5"),
        ("35,5°", "35.5"),
        ("35.5 Grad", "35.5"),
        ("50 grad", "50"),
        ("50 degrees", "50"),
        ("1 degree", "1"),
        ("50 degrés", "50"),
        ("50 gradi", "50"),
        ("50 grado", "50"),
        ("-12°", "-12"),
        ("90°", "90.0"),
    ],
)
def test_a_bare_number_key_takes_the_number_in_degrees(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)
    for locale in ("de", "en", "fr", "it", None):
        assert answer_judging.judge_challenge(submitted, {"correct_answer": key}, locale=locale)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("35°", "35.5"),
        ("50°", "x=50"),
        ("50°", "50°c"),
        ("50°c", "50"),
        ("63°12'", "63"),
        ("50° 30", "50"),
        ("50 grad 30", "50"),
        ("°", "0"),
        ("50 gradient", "50"),
        ("1/2°", "1/2"),
        ("15.15°", "15"),
        ("vier°", "4"),
        # One way only: a key in degrees takes the degree forms it lists, not the bare number.
        ("50", "50°"),
    ],
)
def test_degrees_leave_everything_else_as_it_was(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


def test_a_degree_key_still_takes_the_same_degrees_written_differently() -> None:
    assert answer_judging.judge("50 °", "50°")
    assert answer_judging.judge("35,5°", "35.5°")


# Superscripts (#741, kb-m-p163-q2): NFKC folds them, so the keyboard form and
# the superscript are the same answer both ways.
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("27 cm3", "27 cm³"),
        ("27cm3", "27 cm³"),
        ("27 cm³", "27 cm3"),
        ("12 m2", "12 m²"),
        ("12 m²", "12 m2"),
        ("x^2", "x²"),
    ],
)
def test_a_superscript_and_the_plain_digit_are_the_same_answer(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


# Round 3 of the spot check (#741): kb-m-254-q1 lists "90°" and rejected "90 Grad".
@pytest.mark.parametrize("submitted", ["90 Grad", "90 degrees", "90 degrés", "90 gradi", "90 °"])
def test_a_key_in_degrees_takes_the_degree_words(submitted: str) -> None:
    assert answer_judging.judge(submitted, "45", ["90°"])
    assert not answer_judging.judge(submitted, "90°c")


# kb-m-276-q2 keys "tanA=3/4"; kb-m-h210-q3 lists "S_5=11", kb-m-h199-q3 both
# "a3=7" and "a_3=7" by hand.
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("tan A = 3/4", "tanA=3/4"),
        ("tanA=3/4", "tan A = 3/4"),
        ("S5=11", "S_5=11"),
        ("S_5 = 11", "S5=11"),
        ("a 3=7", "a_3=7"),
        ("sin alpha = 0.5", "sinalpha=0,5"),
    ],
)
def test_the_name_of_a_labelled_answer_is_written_either_way(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("tan A = 4/3", "tanA=3/4"),
        ("S6=11", "S_5=11"),
        ("tan B = 3/4", "tanA=3/4"),
        ("x = 4 11/12", "x=411/12"),
        ("1 2x=5", "12x=5"),
        ("2x + 3 = 7", "2x+37=7"),
        ("x1=-1/2; x2=3", "x2=3; x1=-1/2"),
        ("x=-0.5; x=3", "x=-1/2; x=3"),
        ("tanA=3/4", "tan a = 3/4 = 0.75"),
    ],
)
def test_labelled_answers_keep_their_values_and_lists_their_order(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# Round 4 of the spot check (#741): kb-m-044-q4 keys "-11" and rejected "x=-11";
# kb-m-092-q1/q4 rejected "x=20; y=30"; kb-m-p233-q1 rejected "≈ 1000" next to
# "≈1000"; kb-m-h063-q1 rejected "cos θ = √3/2" next to "cosθ=√3/2".
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("x=-11", "-11"),
        ("x = -11", "-11"),
        ("y=4", "4"),
        ("x = 2/3", "2/3"),
        ("x=20; y=30", "20; 30"),
        ("x = 20 ; y = 30", "20;30"),
        ("x1=3; x2=-1/2", "3; -1/2"),
        ("x_1 = 3; x_2 = -1/2", "3; -1/2"),
        ("≈ 1000", "≈1000"),
        ("≈1000", "≈ 1000"),
        ("x ≤ 4", "x≤4"),
        ("cos θ = √3/2", "cosθ=√3/2"),
    ],
)
def test_round_four_writings_count(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("x=-12", "-11"),
        ("x=-11", "y=-11"),
        ("xy=-11", "-11"),
        ("2x=-11", "-11"),
        ("x=30; y=20", "20; 30"),
        ("x=20", "20; 30"),
        ("x=20; 30", "20; 30"),
        ("x=-0.5; x=3", "-1/2; 3"),
        ("x=-11", "x=-11; y=2"),
        ("x=y=4", "4"),
    ],
)
def test_round_four_leaves_other_values_wrong(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# Round 5 (#741): kb-m-p133-q2 keys 0.6 and rejected ".6".
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        (".6", "0.6"),
        (",6", "0.6"),
        (".25", "0.25"),
        ("-.5", "-0.5"),
        ("−.5", "-0.5"),
        ("x = .5", "x=0.5"),
        (".50", "0.5"),
        ("0.6", ".6"),
        (".5; .25", "0.5; 0.25"),
    ],
)
def test_a_decimal_below_one_may_leave_out_its_zero(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        (".6", "6"),
        (".6", "0.06"),
        ("15.15", "15.015"),
        ("a.5", "a0.5"),
        ("2/.5", "2/5"),
    ],
)
def test_the_leading_zero_changes_no_other_number(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# Round 6 (#741): kb-m-246-q3 lists "(4, 3)" and rejected "(4,3)"; kb-m-084-q4
# rejected "-1,2,12"; kb-p-h144-q4 lists "3×10⁻²⁹" and "3·10^-29".
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("(4,3)", "(4, 3)"),
        ("(4 , 3)", "(4, 3)"),
        ("B(-3,4)", "B(-3, 4)"),
        ("-1,2,12", "-1, 2, 12"),
        ("(2,5)", "(2.5)"),
        ("2,5", "2.5"),
        ("2,5", "2, 5"),
        ("3·10⁻²⁹", "3×10⁻²⁹"),
        ("3*10⁻²⁹", "3×10⁻²⁹"),
        ("3 x 10^-29", "3×10⁻²⁹"),
        ("3*10^(-29)", "3·10^-29"),
        ("3 × 10 ^ -29", "3·10^-29"),
        ("10^2", "10²"),
        ("(a+b)^2", "(a+b)²"),
        ("2*3", "2·3"),
        ("27 cm3", "27 cm³"),
    ],
)
def test_round_six_writings_count(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


def test_a_superscript_is_a_power_not_a_plain_digit() -> None:
    # #746: kb-m-036-q1 keys "2x²+3x-1" and took "2x2+3x-1".
    assert not answer_judging.judge("2x2+3x-1", "2x²+3x-1")
    assert answer_judging.judge("2x^2+3x-1", "2x²+3x-1")
    assert answer_judging.judge("2x²+3x-1", "2x^2+3x-1")
    assert not answer_judging.judge("a3", "a³")
    assert not answer_judging.judge("(1/2)3", "(1/2)³")
    assert answer_judging.judge("(1/2)^3", "(1/2)³")
    assert not answer_judging.judge("1×10-3", "1×10⁻³")
    assert not answer_judging.judge("102", "10²")


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("27 cm3", "27 cm³"),
        ("27 cm^3", "27 cm³"),
        ("27 cm³", "27 cm^3"),
        ("27cm3", "27 cm³"),
        ("12 m2", "12 m²"),
        ("5 km2", "5 km²"),
        ("9.81 m/s2", "9.81 m/s²"),
        ("9.81 m/s^2", "9.81 m/s²"),
        ("4 mm2", "4 mm²"),
    ],
)
def test_on_a_unit_a_superscript_is_also_the_plain_digit(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("(4,3)", "(3, 4)"),
        ("(4,3)", "(4.3, 1)"),
        ("4,3", "4.3; 1"),
        ("3·10^-28", "3×10⁻²⁹"),
        ("3·10^29", "3×10⁻²⁹"),
        ("3x10^-29", "3x"),
        ("2x", "2·x"),
    ],
)
def test_round_six_leaves_other_values_wrong(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# Round 7 (#741): kb-m-026-q1 keys "3ab"; kb-d-woerter-wortbausteine-3-q5 lists
# "die Erklärung" and "Erklärung" and rejected "eine Erklärung".
@pytest.mark.parametrize(
    ("submitted", "key", "listed"),
    [
        ("3 a b", "3ab", []),
        ("3a b", "3ab", []),
        ("-2 x y", "-2xy", []),
        ("0.5 a b", "0.5ab", []),
        ("eine Erklärung", "die Erklärung", ["Erklärung"]),
        ("die Erklärung", "Erklärung", []),
        ("ein Minimalpaar", "Minimalpaar", []),
        ("the answer", "answer", []),
        ("an apple", "apple", []),
        ("l'eau", "eau", []),
        ("la maison", "maison", []),
        ("una casa", "casa", []),
        ("gli amici", "amici", []),
    ],
)
def test_round_seven_writings_count(submitted: str, key: str, listed: list[str]) -> None:
    assert answer_judging.judge(submitted, key, listed)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("3 a c", "3ab"),
        ("3 b a", "3ab"),
        ("3(a·b)", "3ab"),
        ("3 ab", "3a+b"),
        ("der Erklärung", "die Erklärung"),
        ("die", "Erklärung"),
        ("die Erklärung", "Erklärungen"),
        ("a x", "x"),
        ("ein 4", "4"),
        ("Erklärung", "die Erklärung"),
    ],
)
def test_round_seven_leaves_other_answers_wrong(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# Round 8 (#741): kb-d-rechtschreibung-s-ss-2-q2 keys "Fussball" and rejected
# "Fußball"; kb-m-219-q1 lists "1, -5, 6".
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("Fußball", "Fussball"),
        ("Fussball", "Fußball"),
        ("STRASSE", "Straße"),
        ("ß", "ss"),
        ("1,-5,6", "1, -5, 6"),
        ("1 ,-5 , 6", "1, -5, 6"),
    ],
)
def test_round_eight_writings_count(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


def test_s_is_still_not_ss() -> None:
    assert not answer_judging.judge("Fusball", "Fussball")
    assert not answer_judging.judge("Fusball", "Fußball")


# Round 20: kb-m-266-q5 keys "3√(3)" and rejected "3*sqrt(3)" and "3sqrt3".
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("3*sqrt(3)", "3√(3)"),
        ("3sqrt3", "3√(3)"),
        ("3 sqrt 3", "3√(3)"),
        ("3 √ 3", "3√(3)"),
        ("3·√3", "3√(3)"),
        ("√(27)", "√27"),
        ("sqrt(27)", "√27"),
        ("SQRT(x+1)", "√(x+1)"),
        ("cos θ = sqrt(3)/2", "cosθ=√3/2"),
    ],
)
def test_a_root_typed_without_a_root_key_counts(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("sqrt(27)", "3√(3)"),
        ("√3", "3√3"),
        ("√(x+1)", "√x+1"),
        ("3√2", "3√3"),
    ],
)
def test_a_root_of_another_form_or_value_stays_wrong(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# Round 21: kb-p-h160-q3 keys 400 and rejected "+400" ("Zunahme positiv").
@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("+400", "400"),
        ("+ 400", "400"),
        ("+400 J", "400 J"),
        ("+0.5", "0.5"),
        ("+.5", "0.5"),
        ("x = +4", "x=4"),
        ("(+2, +3)", "(2, 3)"),
        ("+2; -3", "2; -3"),
        ("+3", "+3"),
    ],
)
def test_a_plus_sign_before_a_positive_number_counts(submitted: str, key: str) -> None:
    assert answer_judging.judge(submitted, key)


@pytest.mark.parametrize(
    ("submitted", "key"),
    [
        ("3", "+3"),
        ("+400", "-400"),
        ("-400", "400"),
        ("2+3", "23"),
        ("x+4", "x4"),
        ("+x", "x"),
    ],
)
def test_the_plus_sign_changes_nothing_else(submitted: str, key: str) -> None:
    assert not answer_judging.judge(submitted, key)


# Round 25: kb-m-120-q4 keys "△EDF" and rejected "ΔEDF" (Greek capital delta).
@pytest.mark.parametrize("submitted", ["ΔEDF", "∆EDF", "△ EDF", "Δ EDF", "δEDF".upper()])
def test_the_triangle_sign_is_one_sign(submitted: str) -> None:
    assert answer_judging.judge(submitted, "△EDF")
    assert answer_judging.judge(submitted, "∆ EDF")


def test_the_triangle_sign_still_names_its_triangle() -> None:
    assert not answer_judging.judge("ΔEFD", "△EDF")
    assert not answer_judging.judge("EDF", "△EDF")


# Solutions in any order (#767): kb-m-222-q1 and kb-m-h050-q2 as they stand in
# December 2026, with lists that ran into the 20-entry cap.
QUADRATIC = {
    "correct_answer": "2; -1/2",
    "accepted_answers": ["2; -0.5"],
    "answers_unordered": True,
}
ROOTS = {"correct_answer": "-2; 2", "accepted_answers": ["±2"], "answers_unordered": True}


@pytest.mark.parametrize(
    "submitted",
    [
        "2; -1/2",
        "-1/2; 2",
        "-1/2, 2",
        "2, -1/2",
        "2,-1/2",
        "-1/2 / 2",
        "2 / -0.5",
        "2 oder -1/2",
        "-1/2 und 2",
        "2 and -0.5",
        "-0.5 or 2",
        "2 et -1/2",
        "-1/2 ou 2",
        "2 e -0.5",
        "-0.5 o 2",
        "x=-1/2; x=2",
        "x = 2 oder x = -1/2",
        "x1=-1/2; x2=2",
        "x_1 = -0,5, x_2 = 2",
        "-0,5; 2",
        "-,5 ; 2",
        "zwei; -1/2",
        "-1 / 2; 2",
        "−1/2 ; 2.",
    ],
)
def test_solutions_count_in_any_order_and_with_any_separator(submitted: str) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert answer_judging.judge_challenge(submitted, QUADRATIC, locale=locale), (
            submitted,
            locale,
        )


@pytest.mark.parametrize(
    "submitted",
    [
        "2",
        "-1/2",
        "2; 2",
        "-1/2; -1/2",
        "2; -1/2; 2",
        "2; -1/2; 3",
        "2; 1/2",
        "-2; 1/2",
        "2; -1/2 / 2",
        "2 und",
        "2 -1/2",
        "2; -1/4",
        "1/2 2",
    ],
)
def test_a_missing_extra_twice_given_or_other_solution_stays_wrong(submitted: str) -> None:
    for locale in ("de", "en", "fr", "it"):
        assert not answer_judging.judge_challenge(submitted, QUADRATIC, locale=locale), (
            submitted,
            locale,
        )


@pytest.mark.parametrize(
    "submitted", ["2; -2", "2 oder -2", "x=2, x=-2", "±2", "x=±2", "+-2", "2,-2", "-2 / 2"]
)
def test_plus_minus_is_both_solutions(submitted: str) -> None:
    assert answer_judging.judge_challenge(submitted, ROOTS, locale="de"), submitted


@pytest.mark.parametrize("submitted", ["2", "-2", "2; 2", "±2; 2", "2; -2; -2", "±3"])
def test_plus_minus_counts_each_solution_once(submitted: str) -> None:
    assert not answer_judging.judge_challenge(submitted, ROOTS, locale="de"), submitted


def test_a_decimal_comma_is_never_a_separator() -> None:
    challenge = {"correct_answer": "1.5; -3", "answers_unordered": True}
    for locale in ("de", "fr", "it"):
        assert answer_judging.judge_challenge("-3; 1,5", challenge, locale=locale)
        assert answer_judging.judge_challenge("-3 und 1,5", challenge, locale=locale)
        assert answer_judging.judge_challenge("-3, 1,5", challenge, locale=locale)
    # `1,5` is one number, so it is not the two solutions 1 and 5.
    split = {"correct_answer": "1; 5", "answers_unordered": True}
    for locale in ("de", "en", "fr", "it"):
        assert not answer_judging.judge_challenge("1,5", split, locale=locale)
        assert not answer_judging.judge_challenge("5,1", split, locale=locale)
    # -2,2 is the decimal -2.2, not the roots -2 and 2.
    assert not answer_judging.judge_challenge("-2,2", ROOTS, locale="de")


def test_english_still_reads_a_comma_both_ways() -> None:
    # stoa-backend#422: in English `5,094` is still also the decimal 5.094, and
    # comma-grouped thousands still count.
    decimal = {"correct_answer": "5.094; 2", "answers_unordered": True}
    assert answer_judging.judge_challenge("2; 5,094", decimal, locale="en")
    thousands = {"correct_answer": "5094; 2", "answers_unordered": True}
    assert answer_judging.judge_challenge("2; 5,094", thousands, locale="en")
    assert answer_judging.judge_challenge("2 and 5,094", thousands, locale="en")
    assert not answer_judging.judge_challenge("2; 5,094", thousands, locale="de")


def test_a_fraction_bar_is_still_a_fraction_bar() -> None:
    challenge = {"correct_answer": "1/2; 3", "answers_unordered": True}
    for submitted in ("3; 1/2", "1 / 2; 3", "3 und 1 / 2", "3 / 1/2"):
        assert answer_judging.judge_challenge(submitted, challenge), submitted
    for submitted in ("2/1; 3", "1; 2; 3", "1 / 2 / 3"):
        assert not answer_judging.judge_challenge(submitted, challenge), submitted


@pytest.mark.parametrize(
    "submitted",
    ["-1/2; 2", "2 oder -1/2", "x=-1/2, x=2", "-2; 2" , "2 und -2", "±2"],
)
def test_without_the_flag_the_order_still_counts(submitted: str) -> None:
    for challenge in (
        {"correct_answer": "2; -1/2"},
        {"correct_answer": "-2; 2"},
        {"correct_answer": "2; -1/2", "answers_unordered": "true"},
        {"correct_answer": "2; -2", "answers_unordered": 1},
    ):
        if submitted in (challenge["correct_answer"],):
            continue
        assert not answer_judging.judge_challenge(submitted, challenge, locale="de"), (
            submitted,
            challenge,
        )


def test_with_the_flag_everything_that_counted_still_counts() -> None:
    challenge = {"correct_answer": "-2, 2", "answers_unordered": True}
    # Against a comma key `-2,2` was the list before (#422) and still is.
    assert answer_judging.judge_challenge("-2,2", challenge, locale="de")
    assert answer_judging.judge_challenge("x=-2; x=2", {**ROOTS, "accepted_answers": []})


def test_a_key_of_one_solution_takes_nothing_new() -> None:
    challenge = {"correct_answer": "4", "answers_unordered": True}
    for submitted in ("4; 4", "4 und 4", "x=4", "vier"):
        assert answer_judging.judge_challenge(submitted, challenge) is (
            answer_judging.judge(submitted, "4")
        ), submitted


def test_the_flag_changes_no_verdict_of_a_single_answer_key() -> None:
    # Every pair of this module's other parametrized cases keeps its verdict
    # when the flag is set on a key that is no list.
    cases = [
        ("31,4", "31.4"), ("4 11/12", "4 11/12"), ("1'200", "1200"), ("2/3", "4/6"),
        ("x - 8 = 17", "x-8=17"), ("50 Grad", "50"), ("zwölf", "12"), ("3 a b", "3ab"),
    ]
    for submitted, key in cases:
        for locale in ("de", "en", "fr", "it"):
            plain = answer_judging.judge_challenge(submitted, {"correct_answer": key}, locale=locale)
            flagged = answer_judging.judge_challenge(
                submitted, {"correct_answer": key, "answers_unordered": True}, locale=locale
            )
            assert plain is flagged, (submitted, key, locale)


def test_a_long_answer_is_not_taken_apart() -> None:
    key = "; ".join(str(n) for n in range(1, 15))
    challenge = {"correct_answer": key, "answers_unordered": True}
    assert answer_judging.judge_challenge(key, challenge)
    assert not answer_judging.judge_challenge("; ".join(reversed(key.split("; "))), challenge)

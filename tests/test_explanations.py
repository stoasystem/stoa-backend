"""#814: explanations - stored as drafts, published in four languages, read by students.

A manifest of explanation documents goes through the dry run, the import
(drafts) and the publish, and can be withdrawn. Students read the published
table of contents, one explanation in their language (the video in their
language), and record that they read one - which is not evidence of learning.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from audit_helpers import MemoryAuthorizationAuditSink
from fakes import student_evidence as fake_evidence
from fakes.dynamodb import FakeTable
from stoa.db import table as db_table
from stoa.db.repositories import explanation_repo, user_repo
from stoa.deps import get_actor, get_authorization_audit_sink
from stoa.operator_calls import catalog, explanations as operator_explanations
from stoa.operator_calls.outcome import OperatorCallRefused
from stoa.routers import explanations as explanations_router
from stoa.security.authorization import CurrentAuthorizationFactRepository
from stoa.security.declared_authorization import get_authorization_fact_repository
from stoa.security.identity import AccountStatus, Actor, CanonicalRole
from stoa.services import curriculum_service, explanation_content, explanations, locale_service
from stoa.services import knowledge_map_service, student_evidence

STUDENT = "student-explanations"
FRACTIONS = "brueche-brueche-und-dezimalzahlen-verstehen"  # math-fractions-decimals
DECIMALS = "zahlen-rechnen-mit-dezimalzahlen"  # math-fractions-decimals
LINEAR = "gleichungen-lineare-gleichungen-loesen"  # math-linear-equations

PROFILE: dict[str, Any] = {
    "user_id": STUDENT,
    "role": "student",
    "account_status": "active",
    "email": f"{STUDENT}@stoa.test",
    "name": STUDENT,
    "grade": "grade_5_primary",
}


def _all(text: str) -> dict[str, str]:
    return {locale: f"{text} ({locale})" for locale in explanation_content.LOCALES}


def _video(*locales: str) -> dict[str, Any]:
    return {
        "type": "video",
        "title": _all("Video"),
        "sources": {
            locale: {
                "src": f"https://media.stoa.test/{locale}/brueche.mp4",
                "captions": f"https://media.stoa.test/{locale}/brueche.vtt",
            }
            for locale in locales
        },
    }


def _steps(unit_id: str = FRACTIONS, *, video: bool = True) -> dict[str, Any]:
    blocks: list[dict[str, Any]] = [
        {"type": "text", "text": _all("Ein Bruch hat Zähler und Nenner")},
        {"type": "formula", "latex": r"\frac{3}{4}"},
        {"type": "fraction", "parts": 4, "shaded": 3, "shape": "circle", "interactive": True,
         "prompt": _all("Male drei Viertel an")},
    ]
    if video:
        blocks.append(_video(*explanation_content.LOCALES))
    return {
        "unitId": unit_id,
        "form": "steps",
        "parts": [
            {"id": "step-1", "blocks": blocks},
            {
                "id": "step-2",
                "blocks": [
                    {
                        "type": "check",
                        "prompt": _all("Welcher Bruch ist grösser?"),
                        "options": [_all("1/2"), _all("1/3")],
                        "correctOption": 0,
                        "hints": [None, _all("Mehr Teile heisst kleinere Teile")],
                    }
                ],
            },
        ],
    }


def _page(unit_id: str = LINEAR) -> dict[str, Any]:
    return {
        "unitId": unit_id,
        "form": "page",
        "parts": [
            {
                "id": "idea",
                "heading": _all("Die Idee"),
                "blocks": [
                    {"type": "text", "text": _all("Eine Gerade")},
                    {
                        "type": "lineGraph",
                        "xRange": [-5, 5],
                        "yRange": [-5, 5],
                        "line": {"slope": 1, "intercept": 0},
                        "target": {"slope": 0.5, "intercept": 1},
                        "draggable": True,
                    },
                ],
            }
        ],
    }


def _manifest(*documents: dict[str, Any]) -> dict[str, Any]:
    return {"operatorNote": "pilot", "explanations": list(documents)}


@pytest.fixture(autouse=True)
def table(monkeypatch: pytest.MonkeyPatch) -> FakeTable:
    monkeypatch.setattr(
        user_repo, "get_user",
        lambda user_id, **_kwargs: deepcopy(PROFILE) if user_id == STUDENT else None,
    )
    monkeypatch.setattr(locale_service, "reader_locale", lambda _user_id: "fr")
    monkeypatch.setattr(
        curriculum_service,
        "list_catalog",
        lambda **_kwargs: {"units": [{"id": FRACTIONS, "title": "Comprendre les fractions"}]},
    )
    fake = FakeTable()
    fake.seed(
        {
            "PK": f"USER#{STUDENT}",
            "SK": "ACCOUNT_FENCE",
            "entity_type": "account_fence",
            "status": "active",
            "generation": 1,
        }
    )
    db_table.install(fake)
    return fake


def _client() -> TestClient:
    actor = Actor(
        STUDENT, "https://identity.test", f"{STUDENT}-subject", CanonicalRole.STUDENT,
        AccountStatus.ACTIVE, "student",
    )
    app = FastAPI()
    app.include_router(explanations_router.router, prefix="/explanations")
    app.dependency_overrides[get_actor] = lambda: actor
    app.dependency_overrides[get_authorization_fact_repository] = CurrentAuthorizationFactRepository
    app.dependency_overrides[get_authorization_audit_sink] = MemoryAuthorizationAuditSink
    return TestClient(app)


def _import(*documents: dict[str, Any]) -> str:
    manifest = _manifest(*documents)
    preview = explanations.dry_run_import(manifest)
    assert preview["importReady"], preview["rows"]
    explanations.apply_import(preview["importId"], preview["confirmationCode"], manifest)
    return preview["importId"]


def _publish(import_id: str, **selection: Any) -> dict[str, Any]:
    plan = explanations.publish_plan(import_id, **selection)
    return explanations.publish_import(
        import_id,
        **selection,
        confirmation_code=plan["confirmationCode"],
        confirm_replacements=plan["replacements"],
    )


# -- the content ----------------------------------------------------------------------


def test_a_whole_document_has_no_issues_and_lacks_nothing() -> None:
    for document in (_steps(), _page()):
        assert explanation_content.issues(document) == []
        assert explanation_content.missing_locales(document) == {}


def test_the_shape_is_checked_field_by_field() -> None:
    document = _steps()
    document["form"] = "slides"
    document["parts"][0]["blocks"].append({"type": "quiz"})
    document["parts"][0]["blocks"][2]["shaded"] = 5
    document["parts"][1]["blocks"][0]["correctOption"] = 2
    document["parts"][0]["blocks"][3]["sources"]["de"]["src"] = "http://media.stoa.test/a.mp4"

    found = {(issue["field"], issue["code"]) for issue in explanation_content.issues(document)}

    assert found == {
        ("form", "not_steps_or_page"),
        ("parts[0].blocks[4].type", "unknown_block"),
        ("parts[0].blocks[2].shaded", "out_of_range"),
        ("parts[1].blocks[0].correctOption", "out_of_range"),
        ("parts[0].blocks[3].sources.de.src", "not_an_https_address"),
    }


def test_a_figure_outside_the_allowlist_is_an_issue() -> None:
    document = _page()
    document["parts"][0]["blocks"].append(
        {"type": "figure", "svg": "<svg><script>alert(1)</script></svg>", "alt": _all("Bild")}
    )
    codes = [issue["field"] for issue in explanation_content.issues(document)]
    assert "parts[0].blocks[2].svg" in codes


def test_words_drawn_inside_a_figure_are_a_dry_run_warning(table) -> None:
    worded = _page()
    worded["parts"][0]["blocks"].append(
        {
            "type": "figure",
            "svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
            '<text x="1" y="5">Steigung</text></svg>',
            "alt": _all("Bild"),
        }
    )
    assert explanation_content.issues(worded) == []

    row = explanations.dry_run_import(_manifest(worded))["rows"][0]
    # A warning, not an error: the draft can still be imported and published.
    assert row["action"] == "create"
    assert row["warnings"] == [
        {"field": "parts[0].blocks[2].svg", "code": "figure_text_in_one_language"}
    ]
    assert explanations.dry_run_import(_manifest(_page()))["rows"][0]["warnings"] == []


def test_missing_languages_name_the_fields() -> None:
    document = _steps()
    del document["parts"][0]["blocks"][0]["text"]["it"]
    document["parts"][0]["blocks"][3] = _video("de", "en", "fr")

    assert explanation_content.missing_locales(document) == {
        "it": ["parts[0].blocks[0].text", "parts[0].blocks[3].sources"]
    }


def test_a_reader_gets_their_language_and_their_video() -> None:
    parts = explanation_content.localized(_steps(), "it")

    text, formula, fraction, video = parts[0]["blocks"]
    assert text == {"type": "text", "text": "Ein Bruch hat Zähler und Nenner (it)"}
    assert formula == {"type": "formula", "latex": r"\frac{3}{4}"}
    assert fraction["prompt"] == "Male drei Viertel an (it)"
    assert video == {
        "type": "video",
        "language": "it",
        "src": "https://media.stoa.test/it/brueche.mp4",
        "captions": "https://media.stoa.test/it/brueche.vtt",
        "title": "Video (it)",
    }
    check = parts[1]["blocks"][0]
    assert check["options"] == ["1/2 (it)", "1/3 (it)"]
    assert check["hints"] == [None, "Mehr Teile heisst kleinere Teile (it)"]


# -- dry run, import, publish -----------------------------------------------------------


def test_the_dry_run_writes_nothing_and_says_what_an_import_would_do(table) -> None:
    incomplete = _steps(DECIMALS)
    incomplete["parts"][0]["blocks"][0]["text"]["fr"] = " "
    broken = _page("no-such-star")

    preview = explanations.dry_run_import(_manifest(_steps(), incomplete, broken))

    assert [row["action"] for row in preview["rows"]] == ["create", "create", "error"]
    assert preview["rows"][1]["missingLocales"] == {"fr": ["parts[0].blocks[0].text"]}
    assert preview["rows"][2]["issues"] == [
        {"field": "unitId", "code": "not_on_a_constellation_zone"}
    ]
    assert preview["summary"] == {
        "create": 2, "update": 0, "skip": 0, "errors": 1, "incomplete": 1
    }
    assert preview["importReady"] is False
    assert explanation_repo.list_versions(FRACTIONS) == []


def test_an_import_writes_drafts_once_and_students_see_none_of_them(table) -> None:
    import_id = _import(_steps(), _page())
    again = explanations.apply_import(
        import_id, explanations.dry_run_import(_manifest(_steps(), _page()))["confirmationCode"],
        _manifest(_steps(), _page()),
    )

    assert again["idempotent"] is True
    assert len(explanation_repo.list_versions(FRACTIONS)) == 1
    client = _client()
    assert client.get("/explanations").json() == {"books": []}
    response = client.get(f"/explanations/{FRACTIONS}")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "explanation_not_found"
    assert client.post(f"/explanations/{FRACTIONS}/read").status_code == 404


def test_an_explanation_missing_a_language_is_not_published_and_says_what_is_missing(
    table,
) -> None:
    incomplete = _steps()
    incomplete["parts"][0]["blocks"][3] = _video("de", "en", "it")
    import_id = _import(incomplete, _page())

    plan = explanations.publish_plan(import_id)
    assert [entry["unitId"] for entry in plan["toPublish"]] == [LINEAR]
    assert plan["blocked"] == [
        {
            "unitId": FRACTIONS,
            "versionId": plan["blocked"][0]["versionId"],
            "liveVersionId": None,
            "missingLocales": {"fr": ["parts[0].blocks[3].sources"]},
        }
    ]
    with pytest.raises(explanations.Refused) as refused:
        explanations.publish_import(import_id, confirmation_code=plan["confirmationCode"])
    assert refused.value.code == "missing_locales"
    assert f"{FRACTIONS} lacks fr (1 field: parts[0].blocks[3].sources)" in refused.value.message
    assert explanation_repo.list_toc() == []

    # Leaving it out publishes the rest.
    outcome = _publish(import_id, exclude_unit_ids=[FRACTIONS])
    assert [entry["unitId"] for entry in outcome["published"]] == [LINEAR]


def test_a_publish_must_match_the_dry_run_and_name_its_replacements(table) -> None:
    first = _import(_page())
    _publish(first)
    changed = _page()
    changed["parts"][0]["blocks"][0]["text"] = _all("Eine bessere Gerade")
    second = _import(changed)

    plan = explanations.publish_plan(second)
    assert plan["replacements"] == [LINEAR]
    with pytest.raises(explanations.Refused) as refused:
        explanations.publish_import(second, confirmation_code=plan["confirmationCode"])
    assert refused.value.code == "replacements_not_confirmed"
    with pytest.raises(explanations.Refused) as refused:
        explanations.publish_import(
            second, confirmation_code="000000000000", confirm_replacements=[LINEAR]
        )
    assert refused.value.code == "plan_changed"

    outcome = _publish(second)
    assert outcome["stopped"] is None
    assert explanation_repo.get_published(LINEAR)["version_id"] == plan["toPublish"][0]["versionId"]


def test_a_publish_is_refused_when_another_version_went_live_since(table) -> None:
    import_id = _import(_page())
    plan = explanations.publish_plan(import_id)
    other = _page()
    other["parts"][0]["blocks"][0]["text"] = _all("Dazwischen")
    _publish(_import(other))

    with pytest.raises(explanations.Refused) as refused:
        explanations.publish_import(
            import_id, confirmation_code=plan["confirmationCode"], confirm_replacements=[]
        )
    # What is live is part of the plan, so the agreed plan no longer holds.
    assert refused.value.code == "plan_changed"


def test_a_publish_that_fails_midway_says_which_units_went_live(table, monkeypatch) -> None:
    import_id = _import(_page(), _steps(DECIMALS))
    real_publish = explanation_repo.publish
    calls: list[str] = []

    def publish_once(version: dict[str, Any], **kwargs: Any) -> None:
        calls.append(version["unit_id"])
        if len(calls) > 1:
            raise RuntimeError("the table is unavailable")
        real_publish(version, **kwargs)

    monkeypatch.setattr(explanation_repo, "publish", publish_once)
    answer = _publish(import_id)

    assert [entry["unitId"] for entry in answer["published"]] == [calls[0]]
    assert answer["stopped"]["unitId"] == calls[1]
    assert explanation_repo.get_published(calls[0]) is not None
    assert explanation_repo.get_published(calls[1]) is None


# -- what a student reads ---------------------------------------------------------------


def test_students_read_the_published_table_of_contents_in_map_order(table) -> None:
    _publish(_import(_page(), _steps(DECIMALS, video=False), _steps()))

    body = _client().get("/explanations").json()

    assert body == {
        "books": [
            {
                "subjectId": "math",
                "chapters": [
                    {
                        "zoneId": "math-fractions-decimals",
                        "name": body["books"][0]["chapters"][0]["name"],
                        "sections": [
                            {"unitId": FRACTIONS, "name": "Comprendre les fractions",
                             "form": "steps", "hasVideo": True, "read": False},
                            {"unitId": DECIMALS, "form": "steps", "hasVideo": False,
                             "read": False},
                        ],
                    },
                    {
                        "zoneId": "math-linear-equations",
                        "name": body["books"][0]["chapters"][1]["name"],
                        "sections": [
                            {"unitId": LINEAR, "form": "page", "hasVideo": False,
                             "read": False},
                        ],
                    },
                ],
            }
        ]
    }
    # The chapter's name is the zone's, in the reader's language (French here).
    assert body["books"][0]["chapters"][0]["name"].startswith("Fractions")


def test_a_student_reads_one_explanation_with_the_video_in_their_language(table) -> None:
    _publish(_import(_steps(), _steps(DECIMALS, video=False)))
    client = _client()

    body = client.get(f"/explanations/{FRACTIONS}").json()
    plain = client.get(f"/explanations/{DECIMALS}").json()

    assert body["form"] == "steps"
    assert body["name"] == "Comprendre les fractions"
    assert body["hasVideo"] is True
    video = body["parts"][0]["blocks"][3]
    assert video["language"] == "fr"
    assert video["src"] == "https://media.stoa.test/fr/brueche.mp4"
    assert video["captions"] == "https://media.stoa.test/fr/brueche.vtt"
    assert plain["hasVideo"] is False
    assert [block["type"] for block in plain["parts"][0]["blocks"]] == [
        "text", "formula", "fraction"
    ]


def test_reading_is_recorded_once_and_is_not_evidence(table) -> None:
    _publish(_import(_steps()))
    client = _client()
    before = set(table.rows)

    first = client.post(f"/explanations/{FRACTIONS}/read")
    second = client.post(f"/explanations/{FRACTIONS}/read")

    assert first.status_code == 200, first.text
    assert first.json()["read"] is True
    assert second.json()["readAt"] == first.json()["readAt"]
    written = set(table.rows) - before
    # Only the read mark (and its owner registry row): no progress, answer,
    # lighting or activity row of the student's changes.
    assert ("STUDENT#" + STUDENT, f"EXPLANATION_READ#{FRACTIONS}") in written
    assert all(
        key[1].startswith("EXPLANATION_READ#") or key[0].startswith("OWNER_REGISTRY")
        or "REGISTRY" in key[0] or "REGISTRY" in key[1]
        for key in written
    ), written
    section = client.get("/explanations").json()["books"][0]["chapters"][0]["sections"][0]
    assert section["read"] is True
    assert section["readAt"] == first.json()["readAt"]


def test_reading_changes_neither_the_star_nor_the_recommendation(table) -> None:
    # The map, its learning states and its recommendation, read from the same
    # table before and after the student reads the explanation of a star.
    before_unit = "brueche-vorher"
    catalog = {
        "subjects": [{"id": "math", "name": "Mathematik", "order": 1}],
        "topics": [{"id": "brueche", "subjectId": "math", "title": "Brüche", "order": 1}],
        "units": [
            {"id": unit, "subjectId": "math", "topicId": "brueche", "title": unit,
             "order": order, "prerequisiteUnitIds": before}
            for unit, order, before in (
                (before_unit, 1, []), (FRACTIONS, 2, [before_unit])
            )
        ],
        "lessons": [
            {"id": f"l-{unit}", "unitId": unit, "subjectId": "math", "topicId": "brueche"}
            for unit in (before_unit, FRACTIONS)
        ],
    }
    content = fake_evidence.content(
        catalog=catalog, exercises={lesson["id"]: [f"{lesson['id']}-c1"] for lesson in catalog["lessons"]}
    )

    def sky() -> dict[str, Any]:
        evidence = student_evidence.for_student(STUDENT, content=content)
        return knowledge_map_service.knowledge_map(
            evidence, student_grade="grade_5_primary", chosen_subject_ids=["math"]
        )

    _publish(_import(_steps()))
    before = sky()
    assert _client().post(f"/explanations/{FRACTIONS}/read").status_code == 200
    after = sky()

    assert after == before
    assert [star["unitId"] for star in after["stars"] if star["recommendation"]], after["stars"]
    star = next(star for star in after["stars"] if star["unitId"] == FRACTIONS)
    assert star["state"] != "lit"


def test_nothing_that_judges_learning_reads_the_read_marks() -> None:
    # Reading is not evidence (frontend ADR 0004): the recommendation, the lit
    # stars, mastery and reports never read explanation rows. Only the
    # explanations service uses the repository; the data catalogue names it.
    source = Path(explanations.__file__).parents[1]
    readers = sorted(
        path.relative_to(source).as_posix()
        for path in source.rglob("*.py")
        if "explanation_repo" in path.read_text(encoding="utf-8")
        or "EXPLANATION_READ" in path.read_text(encoding="utf-8")
    )
    assert readers == [
        "db/data_catalog.py",
        "db/repositories/explanation_repo.py",
        "services/explanations.py",
    ]


def test_a_withdrawn_explanation_leaves_the_table_of_contents(table) -> None:
    _publish(_import(_steps(), _page()))
    live = explanation_repo.get_published(LINEAR)["version_id"]

    explanations.withdraw(LINEAR, expected_version_id=live, reason="wrong graph")

    client = _client()
    units = [
        section["unitId"]
        for book in client.get("/explanations").json()["books"]
        for chapter in book["chapters"]
        for section in chapter["sections"]
    ]
    assert units == [FRACTIONS]
    assert client.get(f"/explanations/{LINEAR}").status_code == 404
    state = explanations.state(LINEAR)
    assert state["liveVersionId"] is None
    assert sorted(event["action"] for event in state["audit"]) == ["publish", "withdraw"]
    with pytest.raises(explanations.Refused) as refused:
        explanations.withdraw(LINEAR, expected_version_id=live, reason="again")
    assert refused.value.code == "not_published"


# -- the operator calls -----------------------------------------------------------------


def test_the_operator_calls_go_dry_run_import_publish_withdraw(table) -> None:
    manifest = _manifest(_page())
    preview = operator_explanations.dry_run_explanation_import(
        catalog.DryRunExplanationImportArguments(manifest=manifest)
    ).result
    rehearsal = operator_explanations.apply_explanation_import(
        catalog.ApplyExplanationImportArguments(
            importId=preview["importId"], confirmationCode=preview["confirmationCode"],
            manifest=manifest, dryRun=True,
        )
    )
    assert explanation_repo.list_versions(LINEAR) == []
    assert rehearsal.target_id == preview["importId"]

    operator_explanations.apply_explanation_import(
        catalog.ApplyExplanationImportArguments(
            importId=preview["importId"], confirmationCode=preview["confirmationCode"],
            manifest=manifest, dryRun=False,
        )
    )
    plan = operator_explanations.publish_explanation_drafts(
        catalog.PublishExplanationDraftsArguments(importId=preview["importId"], dryRun=True)
    ).result
    assert explanation_repo.list_toc() == []
    with pytest.raises(OperatorCallRefused) as refused:
        operator_explanations.publish_explanation_drafts(
            catalog.PublishExplanationDraftsArguments(importId=preview["importId"], dryRun=False)
        )
    assert refused.value.code == "confirmation_required"
    published = operator_explanations.publish_explanation_drafts(
        catalog.PublishExplanationDraftsArguments(
            importId=preview["importId"], confirmationCode=plan["confirmationCode"],
            dryRun=False,
        )
    ).result
    assert [entry["unitId"] for entry in published["published"]] == [LINEAR]

    live = operator_explanations.withdraw_explanation(
        catalog.WithdrawExplanationArguments(unitId=LINEAR, reason="check", dryRun=True)
    ).result["liveVersionId"]
    assert explanation_repo.get_published(LINEAR) is not None
    operator_explanations.withdraw_explanation(
        catalog.WithdrawExplanationArguments(
            unitId=LINEAR, reason="check", expectedPublishedVersionId=live, dryRun=False
        )
    )
    assert explanation_repo.get_published(LINEAR) is None
    state = operator_explanations.get_explanation_state(
        catalog.GetExplanationStateArguments(unitId=LINEAR)
    ).result
    assert state["versions"][0]["versionId"] == live
    reasons = {event["action"]: event["reason"] for event in state["audit"]}
    assert reasons == {"publish": "(agent)", "withdraw": "check (agent)"}


def test_a_manifest_over_the_size_limit_is_refused_before_anything_runs(
    table, monkeypatch
) -> None:
    monkeypatch.setattr(operator_explanations, "MAX_MANIFEST_BYTES", 100)
    manifest = _manifest(_page())
    for call, arguments in (
        (
            operator_explanations.dry_run_explanation_import,
            catalog.DryRunExplanationImportArguments(manifest=manifest),
        ),
        (
            operator_explanations.apply_explanation_import,
            catalog.ApplyExplanationImportArguments(
                importId="explimport_x", confirmationCode="x", manifest=manifest, dryRun=False
            ),
        ),
    ):
        with pytest.raises(OperatorCallRefused) as refused:
            call(arguments)
        assert refused.value.code == "manifest_too_large"
    assert explanation_repo.list_versions(LINEAR) == []

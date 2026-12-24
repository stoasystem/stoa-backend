#!/usr/bin/env python3
"""Seed ZAP Langgymnasium Zürich practice content into DynamoDB.

Run:  python scripts/seed_practice.py [--table TABLE] [--region REGION]

Topic structure (Mathematik, ZAP Langgymnasium, 6. Primarklasse):
  1. Brüche            — Bruchrechnung, Kürzen, Addieren, Subtrahieren, Multiplizieren
  2. Gleichungen       — Lineare Gleichungen, einfache Textgleichungen
  3. Geometrie         — Flächen, Umfang, Volumen, Pythagoras-Vorstufe
  4. Prozentrechnung   — Prozent, Zins, Verhältnisse
  5. Textaufgaben      — Kombinierte Sachaufgaben wie im ZAP-Examen

Each topic has 2 units, each unit has 2 lessons, each lesson has 3 challenges.
Total: 5 topics × 2 units × 2 lessons × 3 challenges = 60 questions.

The seed writes only the fields it owns (SEED_OWNED_FIELDS, per row kind): those
with a value are SET, those without one are REMOVEd, and every other field on
the row is left as it is - above all the star map positions that
scripts/layout_starmap.py writes onto the same rows (stoa-backend#352). When
every row is written it records the hash of what it wrote, with the commit it
was run from, in PRACTICE / CURRICULUM_SEED. `--dry-run` prints that hash and
writes nothing; `--print-hash` prints only the hash, for a deploy to compare.
"""
import argparse
import copy
import hashlib
import json
import os
import subprocess
from collections import Counter
from collections.abc import Collection, Sequence
from datetime import datetime, timezone
from decimal import Decimal
from functools import cache
from pathlib import Path

from stoa.db.repositories import practice_repo
from stoa.models.practice import DirectionalHintTemplateId
from stoa.security.aws_operator_identity import require_sso_operator_session
from stoa.services import (
    curriculum_cache,
    curriculum_names,
    knowledge_base_catalog,
    practice_projection_service,
)


DEFAULT_AWS_ACCOUNT_ID = "562923011260"

# ── Data ──────────────────────────────────────────────────────────────────

SUBJECT = {
    "subject_id": "mathematics",
    "name": "Mathematik",
    "description": (
        "Vorbereitung auf die Zentrale Aufnahmeprüfung (ZAP) ins Langgymnasium Zürich. "
        "Alle Themen basieren auf den offiziellen Prüfungsanforderungen für die 6. Primarklasse."
    ),
    "grade_levels": [
        {"id": "grade_6_primary", "label": "6. Primarklasse (ZAP)", "order": 1}
    ],
    "accent": "burgundy",
    "order": 1,
}

# ── Skill points ──────────────────────────────────────────────────────────
#
# Which skills each exercise trains (stoa-backend#58). The ids and their unit
# ownership live in stoa.services.curriculum_translations.SKILL_UNITS; this
# table only says which exercise carries which of them, read by challenge id so
# the sixty call sites below stay as they are. Every skill named here hangs
# under the unit its exercise sits in, which the suite checks rather than
# trusts.

CHALLENGE_SKILLS = {
    "brueche-l1-c1": ["brueche-kuerzen"],
    "brueche-l1-c2": ["brueche-kuerzen"],
    "brueche-l1-c3": ["brueche-vergleichen"],
    "brueche-l2-c1": ["brueche-erweitern"],
    "brueche-l2-c2": ["brueche-erweitern"],
    "brueche-l2-c3": ["brueche-erweitern"],
    "brueche-l3-c1": ["brueche-addieren"],
    "brueche-l3-c2": ["brueche-subtrahieren"],
    "brueche-l3-c3": ["brueche-addieren"],
    "brueche-l4-c1": ["brueche-multiplizieren"],
    "brueche-l4-c2": ["brueche-multiplizieren"],
    "brueche-l4-c3": ["brueche-anteil-einer-menge"],
    "gleichungen-l1-c1": ["gleichungen-einstufig"],
    "gleichungen-l1-c2": ["gleichungen-einstufig"],
    "gleichungen-l1-c3": ["gleichungen-probe"],
    "gleichungen-l2-c1": ["gleichungen-zweistufig"],
    "gleichungen-l2-c2": ["gleichungen-zweistufig"],
    "gleichungen-l2-c3": ["gleichungen-zweistufig"],
    "gleichungen-l3-c1": ["gleichungen-aufstellen"],
    "gleichungen-l3-c2": ["gleichungen-aufstellen"],
    "gleichungen-l3-c3": ["gleichungen-aufstellen"],
    "gleichungen-l4-c1": ["gleichungen-klammer"],
    "gleichungen-l4-c2": ["gleichungen-textaufgabe"],
    "gleichungen-l4-c3": ["gleichungen-textaufgabe"],
    "geometrie-l1-c1": ["geometrie-umfang-rechteck"],
    "geometrie-l1-c2": ["geometrie-flaeche-rechteck"],
    "geometrie-l1-c3": ["geometrie-flaeche-dreieck"],
    "geometrie-l2-c1": ["geometrie-kreis-umfang"],
    "geometrie-l2-c2": ["geometrie-kreis-flaeche"],
    "geometrie-l2-c3": ["geometrie-kreis-radius"],
    "geometrie-l3-c1": ["geometrie-volumen-quader"],
    "geometrie-l3-c2": ["geometrie-volumen-wuerfel"],
    "geometrie-l3-c3": ["geometrie-volumen-quader", "geometrie-volumen-einheiten"],
    "geometrie-l4-c1": ["geometrie-pythagoras-hypotenuse"],
    "geometrie-l4-c2": ["geometrie-pythagoras-kathete"],
    "geometrie-l4-c3": ["geometrie-pythagoras-kathete"],
    "prozentrechnung-l1-c1": ["prozentrechnung-prozentwert"],
    "prozentrechnung-l1-c2": ["prozentrechnung-prozentsatz"],
    "prozentrechnung-l1-c3": ["prozentrechnung-grundwert"],
    "prozentrechnung-l2-c1": ["prozentrechnung-rabatt"],
    "prozentrechnung-l2-c2": ["prozentrechnung-rabatt", "prozentrechnung-grundwert"],
    "prozentrechnung-l2-c3": ["prozentrechnung-mehrwertsteuer"],
    "prozentrechnung-l3-c1": ["prozentrechnung-verhaeltnis-teilen"],
    "prozentrechnung-l3-c2": ["prozentrechnung-indirekte-proportionalitaet"],
    "prozentrechnung-l3-c3": ["prozentrechnung-direkte-proportionalitaet"],
    "prozentrechnung-l4-c1": ["prozentrechnung-anwendung"],
    "prozentrechnung-l4-c2": ["prozentrechnung-anwendung"],
    "prozentrechnung-l4-c3": ["prozentrechnung-verhaeltnis-teilen"],
    "textaufgaben-l1-c1": ["textaufgaben-geld-rechnen"],
    "textaufgaben-l1-c2": ["textaufgaben-geld-rechnen"],
    "textaufgaben-l1-c3": ["textaufgaben-preis-pro-einheit"],
    "textaufgaben-l2-c1": ["textaufgaben-geschwindigkeit"],
    "textaufgaben-l2-c2": ["textaufgaben-fahrzeit"],
    "textaufgaben-l2-c3": ["textaufgaben-zeitspanne"],
    # The six exercises of the retired "ZAP-Prüfungsaufgaben" star, each moved to
    # the knowledge point it practises.
    "textaufgaben-l1-c4": ["textaufgaben-preis-pro-einheit"],
    "geometrie-l5-c1": ["geometrie-flaeche-rechteck"],
    "geometrie-l5-c2": ["geometrie-flaeche-rechteck"],
    "geometrie-l5-c3": ["geometrie-kreis-umfang"],
    "prozentrechnung-l4-c4": ["prozentrechnung-verhaeltnis-teilen"],
    "gleichungen-l4-c4": ["gleichungen-textaufgabe"],
}


RETIRED_CHALLENGES = frozenset(
    {f"textaufgaben-l{lesson}-c{order}" for lesson in (3, 4) for order in (1, 2, 3)}
    # π and Pythagoras are Sek I in Lehrplan 21, not 6. Primarklasse: the circle and
    # Pythagoras lessons and the one circle exercise of geometrie-l5 are retired
    # (exercise bank spot check 2026-11-20, #106). The knowledge base has both
    # topics in their own grades.
    | {f"geometrie-l{lesson}-c{order}" for lesson in (2, 4) for order in (1, 2, 3)}
    | {"geometrie-l5-c3"}
)
RETIRED_LESSONS = frozenset({"geometrie-l2", "geometrie-l4"})

#: The nineteen first stars of mathematics, each merged into the knowledge base's
#: star with the same content (#753). Their lessons hang under that star now and
#: their rows are written archived, with no prerequisite. Where a star's lessons
#: went to two stars, this is the one that took most of them; the lessons
#: themselves say where each went (here, and scripts/merge_placeholder_stars.py
#: for the ones the curriculum workflow published).
MERGED_STARS: dict[str, str] = {
    "brueche-u1": "brueche-brueche-kuerzen-addieren-und-subtrahieren",
    "brueche-u2": "brueche-brueche-multiplizieren-und-dividieren",
    "daten-u1": "daten-mittelwert-median-und-modalwert",
    "daten-u2": "daten-zaehlprinzipien-und-variationen",
    "geometrie-u1": "geometrie-umfang-und-flaeche-ebener-figuren",
    "geometrie-u2": "geometrie-volumen-und-oberflaeche-von-koerpern",
    "geometrie-u3": "geometrie-lage-richtung-und-koordinaten",
    "geometrie-u4": "geometrie-koerper-ansichten-und-netze",
    "gleichungen-u1": "gleichungen-lineare-gleichungen-loesen",
    "gleichungen-u2": "gleichungen-sachaufgaben-mit-gleichungen",
    "groessen-u1": "groessen-gewicht-hohlmasse-und-geld",
    "groessen-u2": "groessen-gewicht-hohlmasse-und-geld",
    "groessen-u3": "groessen-zeit-uhrzeit-und-zeitdauer",
    "prozentrechnung-u1": "prozentrechnung-prozente-und-prozentrechnung",
    "prozentrechnung-u2": "prozentrechnung-verhaeltnisse-und-proportionalitaet",
    "zahlen-u1": "zahlen-rechnen-mit-dezimalzahlen",
    "zahlen-u2": "zahlen-stellenwerte-und-zahlensysteme",
    "zahlen-u3": "zahlen-teilbarkeit-primzahlen-ggt-kgv",
    "zahlen-u4": "zahlen-muster-und-knobelaufgaben",
}


# Writings a pupil may type that the judge does not read as the key on its own:
# a value with its unit or currency, an equation form, a count with its noun.
# The judge already unifies case, spaces, a decimal comma and `34.–`.
ACCEPTED_ANSWERS: dict[str, list[str]] = {
    "brueche-l3-c1": ["0.75"],
    "brueche-l4-c3": ["18 Schüler:innen", "18 Schüler", "18 Kinder"],
    "gleichungen-l1-c1": ["x=27"],
    "gleichungen-l1-c2": ["x=14"],
    "gleichungen-l2-c1": ["x=7"],
    "gleichungen-l2-c2": ["x=7"],
    "gleichungen-l3-c1": ["17=x-8", "17+8=x", "8+17=x", "x=17+8", "x=8+17", "x-17=8", "8=x-17"],
    "gleichungen-l3-c2": ["x=6"],
    "gleichungen-l4-c1": ["x=8"],
    "gleichungen-l4-c2": ["12 Jahre", "12 Jahre alt"],
    "geometrie-l1-c1": ["26 cm"],
    "geometrie-l1-c2": ["84 cm²", "84 cm2", "84 cm^2"],
    "geometrie-l1-c3": ["30 cm²", "30 cm2", "30 cm^2"],
    "geometrie-l3-c1": ["72 cm³", "72 cm3", "72 cm^3"],
    "geometrie-l3-c2": ["125 cm³", "125 cm3", "125 cm^3"],
    "geometrie-l5-c1": ["14.4 m²", "14.4 m2", "14.4 m^2"],
    "geometrie-l5-c2": ["144 cm²", "144 cm2", "144 cm^2"],
    "prozentrechnung-l1-c2": ["40%", "40 Prozent"],
    "prozentrechnung-l2-c1": ["CHF 34", "34 CHF", "34 Fr.", "Fr. 34", "34 Franken"],
    "prozentrechnung-l2-c3": ["CHF 129.60", "129.60 CHF", "129.60 Fr.", "Fr. 129.60", "129.60 Franken"],
    "prozentrechnung-l3-c2": ["3 Tage"],
    "prozentrechnung-l4-c1": ["25 Schüler:innen", "25 Schüler", "25 Kinder"],
    "prozentrechnung-l4-c3": ["6 kg"],
    "prozentrechnung-l4-c4": ["12 Murmeln", "12 rote Murmeln"],
    "textaufgaben-l1-c1": ["CHF 10.80", "10.80 CHF", "10.80 Fr.", "Fr. 10.80", "10.80 Franken"],
    "textaufgaben-l1-c2": ["CHF 20", "20 CHF", "20 Fr.", "Fr. 20", "20 Franken"],
    "textaufgaben-l2-c1": ["90 km/h"],
    "textaufgaben-l2-c2": ["3 h", "3 Std.", "3 Stunden"],
}


def challenge_skills(challenge_id: str) -> list[str]:
    """The skills one exercise carries. Missing is an error, not an empty list."""
    if challenge_id in RETIRED_CHALLENGES:
        return []
    skills = CHALLENGE_SKILLS.get(challenge_id)
    if not skills:
        raise ValueError(f"no skills declared for {challenge_id}")
    return list(skills)


# ── Question bank ─────────────────────────────────────────────────────────

def _mc(lesson_id, topic_id, subject_id, grade_level, topic_title,
        unit_id, order, prompt, options, correct, _hint, explanation,
        correct_feedback=None, incorrect_feedback=None):
    cid = f"{lesson_id}-c{order}"
    return {
        "challenge_id": cid, "skills": challenge_skills(cid),
        "lesson_id": lesson_id, "unit_id": unit_id,
        "topic_id": topic_id, "subject_id": subject_id, "grade_level": grade_level,
        "topic_title": topic_title, "order": order, "type": "multiple_choice",
        "prompt": prompt, "options": options, "correct_answer": correct,
        "directional_hint_template_id": "review_problem_structure",
        "explanation": explanation,
        "correct_feedback": correct_feedback or "Richtig! Gut gemacht.",
        "incorrect_feedback": incorrect_feedback or "Leider falsch. Lies den Hinweis und versuche es nochmal.",
    }


def _input(lesson_id, topic_id, subject_id, grade_level, topic_title,
           unit_id, order, prompt, correct, _hint, explanation,
           correct_feedback=None, incorrect_feedback=None):
    cid = f"{lesson_id}-c{order}"
    return {
        "challenge_id": cid, "skills": challenge_skills(cid),
        "lesson_id": lesson_id, "unit_id": unit_id,
        "topic_id": topic_id, "subject_id": subject_id, "grade_level": grade_level,
        "topic_title": topic_title, "order": order, "type": "text_input",
        "prompt": prompt, "correct_answer": correct,
        **({"accepted_answers": list(ACCEPTED_ANSWERS[cid])} if cid in ACCEPTED_ANSWERS else {}),
        "directional_hint_template_id": "review_problem_structure",
        "explanation": explanation,
        "correct_feedback": correct_feedback or "Richtig!",
        "incorrect_feedback": incorrect_feedback or "Nicht ganz. Schau dir den Hinweis an.",
    }


# ── Topic 1: Brüche ───────────────────────────────────────────────────────

def _brueche_data():
    tid = "brueche"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Brüche"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Brüche verstehen und kürzen",
         "description": "Brüche lesen, darstellen und auf die einfachste Form bringen.",
         "order": 1, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Brüche rechnen",
         "description": "Brüche addieren, subtrahieren und multiplizieren.",
         "order": 2, "prerequisite_unit_ids": ["brueche-u1"]},
    ]

    lessons = [
        {"lesson_id": f"{tid}-l1", "unit_id": "brueche-brueche-kuerzen-addieren-und-subtrahieren", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Brüche lesen und kürzen", "difficulty": "intro",
         "estimated_minutes": 10, "order": 1, "challenge_count": 3},
        {"lesson_id": f"{tid}-l2", "unit_id": "brueche-brueche-kuerzen-addieren-und-subtrahieren", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Gleichwertige Brüche", "difficulty": "practice",
         "estimated_minutes": 12, "order": 2, "challenge_count": 3},
        {"lesson_id": f"{tid}-l3", "unit_id": "brueche-brueche-kuerzen-addieren-und-subtrahieren", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Brüche addieren und subtrahieren", "difficulty": "practice",
         "estimated_minutes": 15, "order": 3, "challenge_count": 3},
        {"lesson_id": f"{tid}-l4", "unit_id": "brueche-brueche-multiplizieren-und-dividieren", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Brüche multiplizieren", "difficulty": "review",
         "estimated_minutes": 12, "order": 4, "challenge_count": 3},
    ]

    challenges = [
        # l1 — Kürzen
        _mc(f"{tid}-l1", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 1,
            "Welcher Bruch ist der gekürzte Bruch von 6/8?",
            ["1/2", "3/4", "2/3", "4/6"], "3/4",
            "Teile Zähler und Nenner durch ihren grössten gemeinsamen Teiler (ggT). ggT(6, 8) = 2.",
            "6:2 = 3 und 8:2 = 4, also ist 6/8 = 3/4.",
            "Genau! 6/8 = 3/4, da ggT(6, 8) = 2.", "Nicht ganz. Suche den ggT von 6 und 8."),
        _input(f"{tid}-l1", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 2,
            "Kürze den Bruch 12/18 so weit wie möglich. Schreibe das Ergebnis als a/b.",
            "2/3",
            "Der ggT von 12 und 18 ist 6. Teile Zähler und Nenner durch 6.",
            "12:6 = 2 und 18:6 = 3, also 12/18 = 2/3.",
            "Richtig! 12/18 = 2/3.", "Nicht ganz. Der ggT von 12 und 18 ist 6."),
        _mc(f"{tid}-l1", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 3,
            "Welcher Bruch liegt zwischen 1/2 und 1 auf der Zahlengeraden?",
            ["1/3", "3/4", "1/4", "5/4"],
            "3/4",
            "Rechne: 1/2 = 2/4 und 1 = 4/4. Welcher Viertelbruch liegt dazwischen?",
            "3/4 liegt genau zwischen 2/4 (= 1/2) und 4/4 (= 1).",
            "Richtig! 3/4 liegt auf der Hälfte zwischen 1/2 und 1.", "Nicht ganz. Schreibe 1/2 als Viertel um."),
        # l2 — gleichwertige Brüche
        _input(f"{tid}-l2", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 1,
            "Fülle die Lücke: 3/4 = ?/12. Was ist ?",
            "9",
            "Zähler und Nenner müssen mit demselben Faktor multipliziert werden. 4 × 3 = 12.",
            "3 × 3 = 9 und 4 × 3 = 12, also 3/4 = 9/12.",
            "Super! 3/4 = 9/12.", "Denk daran: 4 × 3 = 12. Mit was musst du auch den Zähler multiplizieren?"),
        _mc(f"{tid}-l2", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 2,
            "Welche zwei Brüche sind gleichwertig?",
            ["2/5 und 4/9", "3/7 und 6/14", "1/3 und 2/5", "4/6 und 5/8"], "3/7 und 6/14",
            "Prüfe: Kannst du 3/7 durch Erweitern zu 6/14 machen? 3×2=6, 7×2=14.",
            "3/7 = 6/14, da Zähler und Nenner beide mit 2 multipliziert wurden.",
            "Genau! 3/7 und 6/14 sind gleichwertig.", "Nicht ganz. Prüfe jedes Paar: kann man vom ersten zum zweiten mit gleichem Faktor erweitern?"),
        _mc(f"{tid}-l2", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 3,
            "Anna sagt: 2/3 und 8/12 sind gleichwertig. Hat sie recht?",
            ["Ja, denn 2×4=8 und 3×4=12", "Nein, 8/12 ist grösser", "Nein, man muss erst kürzen", "Ja, denn 2+6=8"],
            "Ja, denn 2×4=8 und 3×4=12",
            "Erweitere 2/3 mit dem Faktor 4: 2×4 = 8, 3×4 = 12.",
            "2/3 = 8/12, weil Zähler und Nenner beide mit 4 multipliziert wurden.",
            "Richtig!", "Nicht ganz. Erweitern bedeutet: beide mal denselben Faktor."),
        # l3 — addieren/subtrahieren
        _input(f"{tid}-l3", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 1,
            "Berechne: 1/4 + 2/4 = ?",
            "3/4",
            "Gleiche Nenner: addiere nur die Zähler. 1 + 2 = 3.",
            "1/4 + 2/4 = 3/4. Bei gleichen Nennern werden nur die Zähler addiert.",
            "Korrekt! 1/4 + 2/4 = 3/4.", "Tipp: Addiere nur die Zähler, der Nenner bleibt gleich."),
        _input(f"{tid}-l3", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 2,
            "Berechne: 5/6 − 1/3. Schreibe das Ergebnis als gekürzten Bruch (a/b).",
            "1/2",
            "Bringe 1/3 auf Sechstel: 1/3 = 2/6. Dann: 5/6 − 2/6 = 3/6 = 1/2.",
            "5/6 − 1/3 = 5/6 − 2/6 = 3/6 = 1/2.",
            "Super! 5/6 − 1/3 = 1/2.", "Wandle zuerst 1/3 in Sechstel um: 1/3 = 2/6."),
        _mc(f"{tid}-l3", tid, sid, gl, tt, "brueche-brueche-kuerzen-addieren-und-subtrahieren", 3,
            "Eine Pizza wird in 8 gleichgrosse Stücke geteilt. Luca isst 3/8, Mia isst 2/8. Wie viel haben sie zusammen gegessen?",
            ["5/8", "5/16", "6/8", "1/2"], "5/8",
            "Gleiche Nenner (8): addiere die Zähler. 3 + 2 = 5.",
            "3/8 + 2/8 = 5/8. Zusammen haben sie 5 von 8 Stücken gegessen.",
            "Richtig! 5/8 der Pizza.", "Addiere nur die Zähler – der Nenner bleibt 8."),
        # l4 — multiplizieren
        _input(f"{tid}-l4", tid, sid, gl, tt, "brueche-brueche-multiplizieren-und-dividieren", 1,
            "Berechne: 2/3 × 3/4 = ? Kürze das Ergebnis (a/b).",
            "1/2",
            "Zähler mal Zähler, Nenner mal Nenner: (2×3)/(3×4) = 6/12 = 1/2.",
            "2/3 × 3/4 = 6/12 = 1/2.",
            "Korrekt! 2/3 × 3/4 = 1/2.", "Multipliziere Zähler mit Zähler und Nenner mit Nenner, dann kürzen."),
        _mc(f"{tid}-l4", tid, sid, gl, tt, "brueche-brueche-multiplizieren-und-dividieren", 2,
            "Welches Ergebnis ist richtig und vollständig gekürzt? 3/5 × 5/9 = ?",
            ["1/3", "15/45", "8/14", "2/3"], "1/3",
            "3/5 × 5/9 = 15/45. Kürze: ggT(15, 45) = 15 → 1/3.",
            "3/5 × 5/9 = 15/45 = 1/3. Du kannst auch vorher kürzen: (3×5)/(5×9) = 3/9 = 1/3.",
            "Sehr gut! 3/5 × 5/9 = 1/3.", "Rechne: Zähler × Zähler und Nenner × Nenner, dann kürzen."),
        _input(f"{tid}-l4", tid, sid, gl, tt, "brueche-brueche-multiplizieren-und-dividieren", 3,
            "Von 24 Schüler:innen kommen 3/4 mit dem Velo. Wie viele Schüler:innen kommen mit dem Velo?",
            "18",
            "3/4 von 24 = 3/4 × 24 = 72/4 = 18.",
            "3/4 × 24 = 18. Du kannst auch rechnen: 24 : 4 × 3 = 6 × 3 = 18.",
            "Super! 18 Schüler:innen fahren mit dem Velo.", "Rechne: 24 : 4 = 6 (ein Viertel). Dann × 3 = 18."),
    ]

    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "description": "Brüche lesen, kürzen, addieren, subtrahieren und multiplizieren – zentrale ZAP-Kompetenzen.",
        "order": 1, "status": "available",
    }
    return topic, units, lessons, challenges


# ── Topic 2: Gleichungen ──────────────────────────────────────────────────

def _gleichungen_data():
    tid = "gleichungen"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Gleichungen"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Einfache Gleichungen lösen",
         "description": "Gleichungen mit einer Unbekannten, ein- und zweistellig.",
         "order": 1, "prerequisite_unit_ids": ["brueche-u2"]},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Gleichungen aus Sachaufgaben",
         "description": "Sachsituationen als Gleichungen formulieren und lösen.",
         "order": 2, "prerequisite_unit_ids": ["gleichungen-u1"]},
    ]

    lessons = [
        {"lesson_id": f"{tid}-l1", "unit_id": "gleichungen-lineare-gleichungen-loesen", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Einstufige Gleichungen", "difficulty": "intro",
         "estimated_minutes": 10, "order": 1, "challenge_count": 3},
        {"lesson_id": f"{tid}-l2", "unit_id": "gleichungen-lineare-gleichungen-loesen", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Zweistufige Gleichungen", "difficulty": "practice",
         "estimated_minutes": 12, "order": 2, "challenge_count": 3},
        {"lesson_id": f"{tid}-l3", "unit_id": "gleichungen-sachaufgaben-mit-gleichungen", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Gleichung aufstellen", "difficulty": "practice",
         "estimated_minutes": 15, "order": 3, "challenge_count": 3},
        {"lesson_id": f"{tid}-l4", "unit_id": "gleichungen-sachaufgaben-mit-gleichungen", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "ZAP-Aufgaben: Gleichungen", "difficulty": "review",
         "estimated_minutes": 15, "order": 4, "challenge_count": 4},
    ]

    challenges = [
        # l1 — einstufig
        _input(f"{tid}-l1", tid, sid, gl, tt, "gleichungen-lineare-gleichungen-loesen", 1,
            "Löse: x + 15 = 42. Was ist x?",
            "27",
            "Subtrahiere 15 auf beiden Seiten: x = 42 − 15.",
            "x + 15 = 42 → x = 42 − 15 = 27.",
            "Korrekt! x = 27.", "Subtrahiere 15 von beiden Seiten."),
        _input(f"{tid}-l1", tid, sid, gl, tt, "gleichungen-lineare-gleichungen-loesen", 2,
            "Löse: 4 · x = 56. Was ist x?",
            "14",
            "Dividiere beide Seiten durch 4: x = 56 : 4.",
            "4 · x = 56 → x = 56 : 4 = 14.",
            "Richtig! x = 14.", "Teile beide Seiten durch 4."),
        _mc(f"{tid}-l1", tid, sid, gl, tt, "gleichungen-lineare-gleichungen-loesen", 3,
            "Welche Gleichung hat die Lösung x = 9?",
            ["x − 4 = 13", "3·x = 27", "x + 9 = 21", "x : 3 = 4"],
            "3·x = 27",
            "Prüfe: 3 · 9 = 27 ✓. Bei den anderen: 9−4 = 5 ≠ 13; 9+9 = 18 ≠ 21; 9:3 = 3 ≠ 4.",
            "3 · 9 = 27 stimmt. Die anderen Gleichungen ergeben kein 9.",
            "Genau! 3·x = 27 hat die Lösung x = 9.", "Setze x = 9 in jede Gleichung ein und prüfe."),
        # l2 — zweistufig
        _input(f"{tid}-l2", tid, sid, gl, tt, "gleichungen-lineare-gleichungen-loesen", 1,
            "Löse: 2·x + 7 = 21. Was ist x?",
            "7",
            "Erst −7 auf beiden Seiten (2·x = 14), dann :2 (x = 7).",
            "2·x + 7 = 21 → 2·x = 14 → x = 7.",
            "Super! x = 7.", "Schritt 1: −7. Schritt 2: :2."),
        _input(f"{tid}-l2", tid, sid, gl, tt, "gleichungen-lineare-gleichungen-loesen", 2,
            "Löse: 3·x − 5 = 16. Was ist x?",
            "7",
            "Erst +5 auf beiden Seiten (3·x = 21), dann :3 (x = 7).",
            "3·x − 5 = 16 → 3·x = 21 → x = 7.",
            "Korrekt! x = 7.", "Schritt 1: +5. Schritt 2: :3."),
        _mc(f"{tid}-l2", tid, sid, gl, tt, "gleichungen-lineare-gleichungen-loesen", 3,
            "Welcher erste Schritt ist beim Lösen von 5·x + 12 = 47 richtig?",
            ["Subtrahiere 12 nur auf der linken Seite", "Subtrahiere 12 auf beiden Seiten",
             "Addiere 47 auf beiden Seiten", "Multipliziere mit 12"],
            "Subtrahiere 12 auf beiden Seiten",
            "Zuerst den Term ohne x entfernen: 47 − 12 = 35, also 5·x = 35.",
            "Erster Schritt: 47 − 12 = 35, also 5·x = 35. Dann :5 → x = 7.",
            "Genau! Zuerst −12, dann :5.",
            "Entferne zuerst die Zahl ohne x (die 12), und zwar auf beiden Seiten."),
        # l3 — Gleichung aufstellen
        _input(f"{tid}-l3", tid, sid, gl, tt, "gleichungen-sachaufgaben-mit-gleichungen", 1,
            "Tim hat x Franken. Er gibt 8 Franken aus und hat noch 17 Franken. Welche Gleichung beschreibt das? Schreibe nur die Gleichung mit x, ohne sie zu lösen.",
            "x-8=17",
            "Tim gibt 8 aus → x − 8. Er hat noch 17 → = 17.",
            "x − 8 = 17 → x = 25. Tim hatte 25 Franken.",
            "Richtig! x − 8 = 17.", "Tim hatte x, gibt 8 weg und hat 17 übrig: x − 8 = 17."),
        _input(f"{tid}-l3", tid, sid, gl, tt, "gleichungen-sachaufgaben-mit-gleichungen", 2,
            "Eine Zahl wird verdreifacht und dann um 4 erhöht. Das Ergebnis ist 22. Stelle eine Gleichung auf und löse sie. Was ist die gesuchte Zahl x?",
            "6",
            "Gleichung: 3·x + 4 = 22. Lösung: 3·x = 18, also x = 6.",
            "3·x + 4 = 22 → 3·x = 18 → x = 6.",
            "Super! x = 6.", "Verdreifacht = ×3, um 4 erhöht = +4, Ergebnis 22 → 3x+4=22."),
        _mc(f"{tid}-l3", tid, sid, gl, tt, "gleichungen-sachaufgaben-mit-gleichungen", 3,
            "Welche Gleichung passt zur Aufgabe: «5 gleich grosse Pakete wiegen zusammen 35 kg»?",
            ["x + 5 = 35", "5 · x = 35", "x − 5 = 35", "35 · x = 5"],
            "5 · x = 35",
            "5 Pakete × Gewicht eines Pakets x = Gesamtgewicht 35 kg.",
            "5 · x = 35 → x = 7. Jedes Paket wiegt 7 kg.",
            "Korrekt! 5·x = 35.", "5 Pakete, jedes wiegt x: 5 × x = 35."),
        # l4 — ZAP-Niveau
        _input(f"{tid}-l4", tid, sid, gl, tt, "gleichungen-sachaufgaben-mit-gleichungen", 1,
            "Löse: 6·(x − 3) = 30. Was ist x?",
            "8",
            "Dividiere zuerst durch 6: x − 3 = 5. Dann +3: x = 8.",
            "6·(x − 3) = 30 → x − 3 = 5 → x = 8.",
            "Richtig! x = 8.", "Schritt 1: :6 → x − 3 = 5. Schritt 2: +3 → x = 8."),
        _input(f"{tid}-l4", tid, sid, gl, tt, "gleichungen-sachaufgaben-mit-gleichungen", 2,
            "Lena ist doppelt so alt wie ihr Bruder. Die Summe ihrer Alter ist 18. Wie alt ist Lena?",
            "12",
            "Sei x = Alter Bruder. Dann: x + 2x = 18 → 3x = 18 → x = 6. Lena = 2×6 = 12.",
            "Bruder = x, Lena = 2x. x + 2x = 18 → 3x = 18 → x = 6 → Lena = 12 Jahre.",
            "Super! Lena ist 12 Jahre alt.", "Bruder = x, Lena = 2x. Zusammen: x + 2x = 18."),
        _mc(f"{tid}-l4", tid, sid, gl, tt, "gleichungen-sachaufgaben-mit-gleichungen", 3,
            "Ein Rechteck hat den Umfang 36 cm. Die Länge ist 4 cm mehr als die Breite. Wie breit ist das Rechteck?",
            ["5 cm", "7 cm", "8 cm", "9 cm"], "7 cm",
            "Sei b = Breite. Länge = b + 4. Umfang: 2·(b + b + 4) = 36 → 2·(2b+4)=36 → 2b+4=18 → b=7.",
            "Breite = b, Länge = b+4. 2(b + b+4) = 36 → 4b+8 = 36 → 4b = 28 → b = 7 cm.",
            "Korrekt! Die Breite ist 7 cm.", "Gleichung: 2·(Breite + Länge) = 36. Ersetze Länge = Breite + 4."),
        _mc(f"{tid}-l4", tid, sid, gl, tt, "gleichungen-sachaufgaben-mit-gleichungen", 4,
            "Ein Tank enthält 200 Liter. Jede Minute fliessen 8 Liter hinein und 3 Liter ab. Nach wie vielen Minuten sind 235 Liter im Tank?",
            ["3 min", "5 min", "7 min", "4 min"], "7 min",
            "Netto-Zufluss: 8 − 3 = 5 L/min. Benötigt: 235 − 200 = 35 L. 35 : 5 = 7 Minuten.",
            "Nettozufluss = 5 L/min. 35 L fehlen. 35/5 = 7 Minuten.",
            "Richtig! 7 Minuten.", "Nettozufluss = 8 − 3 = 5 L/min. Dann: (235−200) : 5."),
    ]

    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "description": "Lineare Gleichungen aufstellen und lösen – wie im ZAP-Examen gefordert.",
        "order": 2, "status": "available",
    }
    return topic, units, lessons, challenges


# ── Topic 3: Geometrie ────────────────────────────────────────────────────

def _geometrie_data():
    tid = "geometrie"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Geometrie"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Fläche und Umfang",
         "description": "Fläche und Umfang von Rechteck, Quadrat und Dreieck.",
         "order": 1, "prerequisite_unit_ids": ["brueche-u2"]},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Volumen und Oberfläche",
         "description": "Quader- und Würfelvolumen, Pythagoras.",
         "order": 2, "prerequisite_unit_ids": ["geometrie-u1"]},
        {"unit_id": f"{tid}-u3", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Koordinaten und Abbildungen",
         "description": "Punkte im Koordinatensystem; Spiegeln, Drehen, Verschieben.",
         "order": 3, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u4", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Räumliches Vorstellen",
         "description": "Körper, Netze, Ansichten und zusammengesetzte Figuren.",
         "order": 4, "prerequisite_unit_ids": []},
    ]

    lessons = [
        {"lesson_id": f"{tid}-l1", "unit_id": "geometrie-umfang-und-flaeche-ebener-figuren", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Rechteck und Dreieck", "difficulty": "intro",
         "estimated_minutes": 12, "order": 1, "challenge_count": 3},
        {"lesson_id": f"{tid}-l2", "unit_id": "geometrie-umfang-und-flaeche-ebener-figuren", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Kreisfläche und -umfang", "difficulty": "practice",
         "estimated_minutes": 12, "order": 2, "challenge_count": 3},
        {"lesson_id": f"{tid}-l3", "unit_id": "geometrie-volumen-und-oberflaeche-von-koerpern", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Volumen Quader und Würfel", "difficulty": "practice",
         "estimated_minutes": 12, "order": 3, "challenge_count": 3},
        {"lesson_id": f"{tid}-l4", "unit_id": "geometrie-volumen-und-oberflaeche-von-koerpern", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Satz des Pythagoras", "difficulty": "review",
         "estimated_minutes": 15, "order": 4, "challenge_count": 3},
        {"lesson_id": f"{tid}-l5", "unit_id": "geometrie-umfang-und-flaeche-ebener-figuren", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Flächen im Alltag", "difficulty": "review",
         "estimated_minutes": 15, "order": 5, "challenge_count": 2},
    ]

    challenges = [
        # l1 — Rechteck/Dreieck
        _input(f"{tid}-l1", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 1,
            "Ein Rechteck hat die Seiten a = 8 cm und b = 5 cm. Berechne den Umfang in cm.",
            "26",
            "Umfang = 2·(a + b) = 2·(8+5) = 2·13 = 26 cm.",
            "U = 2·(8+5) = 26 cm.",
            "Richtig! U = 26 cm.", "Umfang Rechteck = 2 × (Länge + Breite)."),
        _input(f"{tid}-l1", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 2,
            "Ein Rechteck hat Länge 12 cm und Breite 7 cm. Berechne die Fläche in cm².",
            "84",
            "Fläche = Länge × Breite = 12 × 7 = 84 cm².",
            "A = 12 × 7 = 84 cm².",
            "Korrekt! A = 84 cm².", "Fläche Rechteck = Länge × Breite."),
        _input(f"{tid}-l1", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 3,
            "Ein rechtwinkliges Dreieck hat die Grundlinie g = 10 cm und die Höhe h = 6 cm. Berechne die Fläche in cm².",
            "30",
            "Dreiecksfläche = (g × h) : 2 = (10 × 6) : 2 = 60 : 2 = 30 cm².",
            "A = g·h/2 = 10·6/2 = 30 cm².",
            "Super! A = 30 cm².", "Fläche Dreieck = (Grundlinie × Höhe) : 2."),
        # l2 — Kreis
        _input(f"{tid}-l2", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 1,
            "Ein Kreis hat den Radius r = 5 cm. Berechne den Umfang. Verwende π ≈ 3.14. Runde auf 1 Dezimalstelle.",
            "31.4",
            "Umfang = 2·π·r = 2 · 3.14 · 5 = 31.4 cm.",
            "U = 2·π·r = 2 × 3.14 × 5 = 31.4 cm.",
            "Richtig! U = 31.4 cm.", "Formel: U = 2 · π · r."),
        _input(f"{tid}-l2", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 2,
            "Berechne die Fläche eines Kreises mit Radius r = 4 cm (π ≈ 3.14). Runde auf 2 Dezimalstellen.",
            "50.24",
            "Fläche = π · r² = 3.14 · 16 = 50.24 cm².",
            "A = π·r² = 3.14 × 4² = 3.14 × 16 = 50.24 cm².",
            "Genau! A = 50.24 cm².", "Formel: A = π · r². r² = r × r."),
        _mc(f"{tid}-l2", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 3,
            "Der Durchmesser eines Kreises ist 14 cm. Was ist der Radius?",
            ["14 cm", "28 cm", "7 cm", "3.5 cm"], "7 cm",
            "Radius = Durchmesser : 2 = 14 : 2 = 7 cm.",
            "r = d/2 = 14/2 = 7 cm.",
            "Korrekt! r = 7 cm.", "Radius = Durchmesser : 2."),
        # l3 — Volumen
        _input(f"{tid}-l3", tid, sid, gl, tt, "geometrie-volumen-und-oberflaeche-von-koerpern", 1,
            "Ein Quader hat l = 6 cm, b = 4 cm, h = 3 cm. Berechne das Volumen in cm³.",
            "72",
            "V = l · b · h = 6 · 4 · 3 = 72 cm³.",
            "V = 6 × 4 × 3 = 72 cm³.",
            "Korrekt! V = 72 cm³.", "Volumen Quader = Länge × Breite × Höhe."),
        _input(f"{tid}-l3", tid, sid, gl, tt, "geometrie-volumen-und-oberflaeche-von-koerpern", 2,
            "Ein Würfel hat die Seitenlänge a = 5 cm. Berechne das Volumen in cm³.",
            "125",
            "V = a³ = 5³ = 125 cm³.",
            "V = a³ = 5 × 5 × 5 = 125 cm³.",
            "Super! V = 125 cm³.", "Volumen Würfel = a³ = a × a × a."),
        _mc(f"{tid}-l3", tid, sid, gl, tt, "geometrie-volumen-und-oberflaeche-von-koerpern", 3,
            "Ein Aquarium ist 60 cm lang, 30 cm breit und 40 cm hoch. Es wird zu 3/4 mit Wasser gefüllt. Wie viele Liter Wasser sind drin? (1 dm³ = 1 Liter)",
            ["54 Liter", "72 Liter", "36 Liter", "48 Liter"], "54 Liter",
            "Volumen = 6·3·4 = 72 dm³ (Einheiten in dm). 3/4 davon: 72 · 3/4 = 54 Liter.",
            "V = 0.6·0.3·0.4 m³ oder 6·3·4 dm³ = 72 dm³. 3/4 × 72 = 54 Liter.",
            "Richtig! 54 Liter.", "Rechne das Volumen in dm³ (1 dm = 10 cm), dann 3/4 davon."),
        # l4 — Pythagoras
        _input(f"{tid}-l4", tid, sid, gl, tt, "geometrie-volumen-und-oberflaeche-von-koerpern", 1,
            "Ein rechtwinkliges Dreieck hat die Katheten a = 3 cm und b = 4 cm. Wie lang ist die Hypotenuse c in cm?",
            "5",
            "Satz des Pythagoras: c² = a² + b² = 9 + 16 = 25 → c = 5 cm.",
            "c² = 3² + 4² = 9 + 16 = 25 → c = √25 = 5 cm.",
            "Korrekt! c = 5 cm. (Pythagoräisches Zahlentripel 3-4-5!)", "c² = a² + b². c = √(a²+b²)."),
        _mc(f"{tid}-l4", tid, sid, gl, tt, "geometrie-volumen-und-oberflaeche-von-koerpern", 2,
            "In einem rechtwinkligen Dreieck: a = 5 cm, c = 13 cm (Hypotenuse). Wie lang ist b?",
            ["8 cm", "10 cm", "12 cm", "11 cm"], "12 cm",
            "b² = c² − a² = 169 − 25 = 144 → b = 12 cm.",
            "b² = 13² − 5² = 169 − 25 = 144 → b = √144 = 12 cm.",
            "Genau! b = 12 cm.", "b² = c² − a². Beachte: c ist die Hypotenuse (längste Seite)."),
        _input(f"{tid}-l4", tid, sid, gl, tt, "geometrie-volumen-und-oberflaeche-von-koerpern", 3,
            "(ZAP-Typ) Eine Leiter lehnt an einer Wand. Sie ist 5 m lang. Ihr Fuss steht 3 m von der Wand entfernt. Wie hoch reicht sie an der Wand (in m)?",
            "4",
            "h² = 5² − 3² = 25 − 9 = 16 → h = 4 m.",
            "Pythagoras: h² = Leiter² − Bodenabstand² = 25 − 9 = 16 → h = 4 m.",
            "Super! Die Leiter reicht 4 m hoch.", "Hypotenuse = 5 m, eine Kathete = 3 m → andere Kathete = ?"),
        # l5 — Flächen im Alltag (c3, the circle, is retired)
        _input(f"{tid}-l5", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 1,
            "Ein rechteckiges Zimmer ist 4.5 m lang und 3.2 m breit. Wie viele Quadratmeter Teppich braucht man für den ganzen Boden?",
            "14.4",
            "Fläche = 4.5 × 3.2 = 14.4 m².",
            "A = 4.5 × 3.2 = 14.4 m².",
            "Richtig! 14.4 m².", "Fläche Rechteck = Länge × Breite."),
        _input(f"{tid}-l5", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 2,
            "Ein Quadrat hat den Umfang 48 cm. Berechne die Fläche des Quadrats in cm².",
            "144",
            "Seite = 48 : 4 = 12 cm. Fläche = 12² = 144 cm².",
            "U = 4a → a = 48/4 = 12 cm. A = 12² = 144 cm².",
            "Korrekt! 144 cm².", "Erst Seite aus Umfang: a = U/4 = 12. Dann Fläche = a²."),
        _input(f"{tid}-l5", tid, sid, gl, tt, "geometrie-umfang-und-flaeche-ebener-figuren", 3,
            "Eine Bahn fährt auf einem kreisförmigen Gleis mit Radius 50 m. Wie weit fährt sie bei 3 vollen Runden? (π ≈ 3.14, Antwort in m, gerundet auf ganze Meter)",
            "942",
            "Umfang = 2·π·r = 2·3.14·50 = 314 m. 3 Runden = 3 × 314 = 942 m.",
            "U = 2 × 3.14 × 50 = 314 m. 3 Runden: 3 × 314 = 942 m.",
            "Super! 942 m.", "Umfang = 2·π·r. Dann × 3 Runden."),
    ]

    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "description": "Flächen, Umfang, Volumen und Satz des Pythagoras – Geometrieteil der ZAP.",
        "order": 3, "status": "available",
    }
    return topic, units, lessons, challenges


# ── Topic 4: Prozentrechnung ──────────────────────────────────────────────

def _prozent_data():
    tid = "prozentrechnung"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Prozent- und Verhältnisrechnung"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Prozentwert berechnen",
         "description": "Prozentzahl, Grundwert und Prozentwert berechnen.",
         "order": 1, "prerequisite_unit_ids": ["brueche-u2"]},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Verhältnisse und Dreisatz",
         "description": "Nach Verhältnissen aufteilen, Dreisatz mit direkter und indirekter Proportionalität.",
         "order": 2, "prerequisite_unit_ids": ["prozentrechnung-u1"]},
    ]

    lessons = [
        {"lesson_id": f"{tid}-l1", "unit_id": "prozentrechnung-prozente-und-prozentrechnung", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Prozent-Grundaufgaben", "difficulty": "intro",
         "estimated_minutes": 12, "order": 1, "challenge_count": 3},
        {"lesson_id": f"{tid}-l2", "unit_id": "prozentrechnung-prozente-und-prozentrechnung", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Rabatt, Preiserhöhung, Mehrwertsteuer", "difficulty": "practice",
         "estimated_minutes": 15, "order": 2, "challenge_count": 3},
        {"lesson_id": f"{tid}-l3", "unit_id": "prozentrechnung-verhaeltnisse-und-proportionalitaet", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Verhältnisse", "difficulty": "practice",
         "estimated_minutes": 12, "order": 3, "challenge_count": 3},
        {"lesson_id": f"{tid}-l4", "unit_id": "prozentrechnung-verhaeltnisse-und-proportionalitaet", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "ZAP-Aufgaben: Prozent & Verhältnis", "difficulty": "review",
         "estimated_minutes": 15, "order": 4, "challenge_count": 4},
    ]

    challenges = [
        # l1
        _input(f"{tid}-l1", tid, sid, gl, tt, "prozentrechnung-prozente-und-prozentrechnung", 1,
            "Berechne 25% von 80.",
            "20",
            "25% = 25/100 = 1/4. Ein Viertel von 80 = 20.",
            "25% von 80 = 0.25 × 80 = 20.",
            "Richtig! 25% von 80 = 20.", "25% = 1/4. Teile 80 durch 4."),
        _input(f"{tid}-l1", tid, sid, gl, tt, "prozentrechnung-prozente-und-prozentrechnung", 2,
            "36 von 90 Schüler:innen fahren mit dem Bus. Wie viel Prozent ist das?",
            "40",
            "Prozentzahl = (Anteil / Ganzes) × 100 = (36/90) × 100 = 40%.",
            "36/90 × 100 = 40%.",
            "Korrekt! 40%.", "(36 : 90) × 100 = Prozentzahl."),
        _input(f"{tid}-l1", tid, sid, gl, tt, "prozentrechnung-prozente-und-prozentrechnung", 3,
            "30% von einer Zahl sind 45. Was ist die ganze Zahl (Grundwert)?",
            "150",
            "Grundwert = Prozentwert / (Prozentzahl/100) = 45 / 0.30 = 150.",
            "45 / 0.3 = 150.",
            "Super! Die Zahl ist 150.", "Grundwert = Prozentwert : Prozentzahl × 100 = 45 : 30 × 100."),
        # l2
        _input(f"{tid}-l2", tid, sid, gl, tt, "prozentrechnung-prozente-und-prozentrechnung", 1,
            "Ein Buch kostet CHF 40.–. Es gibt 15% Rabatt. Was kostet das Buch nach dem Rabatt?",
            "34",
            "Rabatt = 15% von 40 = 6 CHF. Preis = 40 − 6 = 34 CHF.",
            "15% von 40 = 6. 40 − 6 = CHF 34.–.",
            "Richtig! CHF 34.–.", "Rabatt = 15% × 40 = 6. Neuer Preis = 40 − 6."),
        _mc(f"{tid}-l2", tid, sid, gl, tt, "prozentrechnung-prozente-und-prozentrechnung", 2,
            "Ein T-Shirt kostet nach 20% Rabatt noch CHF 32.–. Was war der ursprüngliche Preis?",
            ["CHF 40.–", "CHF 38.40", "CHF 42.–", "CHF 38.–"], "CHF 40.–",
            "Nach 20% Rabatt sind noch 80% übrig: 32 = 80% × x → x = 32/0.8 = 40.",
            "80% des Originalpreises = 32 → Originalpreis = 32 : 0.8 = CHF 40.–.",
            "Genau! Ursprünglicher Preis: CHF 40.–.", "80% des Originalpreises = 32. Also Originalpreis = 32 : 0.8."),
        _input(f"{tid}-l2", tid, sid, gl, tt, "prozentrechnung-prozente-und-prozentrechnung", 3,
            "Eine Jacke kostet CHF 120.–. Die Mehrwertsteuer beträgt 8%. Wie viel kostet die Jacke mit MwSt?",
            "129.6",
            "MwSt = 8% von 120 = 9.60. Preis mit MwSt = 120 + 9.60 = 129.60.",
            "8% von 120 = 9.60. 120 + 9.60 = CHF 129.60.",
            "Richtig! CHF 129.60.", "MwSt = 8% × 120 = 9.60. Addiere zur Grundlage."),
        # l3
        _mc(f"{tid}-l3", tid, sid, gl, tt, "prozentrechnung-verhaeltnisse-und-proportionalitaet", 1,
            "Mische Farben im Verhältnis Blau:Gelb = 3:2. Du verwendest 15 ml Blau. Wie viel Gelb brauchst du?",
            ["6 ml", "10 ml", "12 ml", "9 ml"], "10 ml",
            "3:2 → für 15 ml Blau: 15 : 3 × 2 = 10 ml Gelb.",
            "15/3 × 2 = 10 ml Gelb.",
            "Richtig! 10 ml Gelb.", "15 ml sind 3 Teile. Ein Teil = 15:3 = 5. Gelb = 2 Teile = 10 ml."),
        _input(f"{tid}-l3", tid, sid, gl, tt, "prozentrechnung-verhaeltnisse-und-proportionalitaet", 2,
            "4 Arbeiter brauchen 6 Tage für eine Arbeit. Wie viele Tage brauchen 8 Arbeiter? (Indirekte Proportionalität)",
            "3",
            "Mehr Arbeiter → weniger Tage. 4 × 6 = 24 Arbeitstage insgesamt. 24 : 8 = 3 Tage.",
            "4 × 6 = 24 Tage·Person. 8 Arbeiter brauchen 24 : 8 = 3 Tage.",
            "Super! 3 Tage.", "Gesamt-Arbeitstage = 4×6 = 24. 8 Arbeiter: 24:8 = 3 Tage."),
        _mc(f"{tid}-l3", tid, sid, gl, tt, "prozentrechnung-verhaeltnisse-und-proportionalitaet", 3,
            "Jonas fährt mit dem Velo 12 km in 30 Minuten. Wie weit fährt er in 45 Minuten (gleiche Geschwindigkeit)?",
            ["16 km", "18 km", "15 km", "20 km"], "18 km",
            "Direkte Proportionalität: 12/30 = x/45 → x = 12 × 45/30 = 18 km.",
            "Geschwindigkeit = 12/30 km/min. In 45 min: 12/30 × 45 = 18 km.",
            "Korrekt! 18 km.", "Direkte Proportionalität: mehr Zeit → mehr Strecke. Faktor: 45/30."),
        # l4 — ZAP
        _input(f"{tid}-l4", tid, sid, gl, tt, "prozentrechnung-verhaeltnisse-und-proportionalitaet", 1,
            "In einer Klasse sind 60% Mädchen. Es sind 15 Mädchen. Wie viele Schüler:innen hat die Klasse?",
            "25",
            "60% = 15 → Grundwert = 15/0.6 = 25.",
            "60% entsprechen 15. 100% = 15 : 60 × 100 = 25.",
            "Richtig! 25 Schüler:innen.", "Grundwert = Prozentwert : Prozentzahl × 100 = 15 : 60 × 100."),
        _mc(f"{tid}-l4", tid, sid, gl, tt, "prozentrechnung-verhaeltnisse-und-proportionalitaet", 2,
            "Ein Fahrrad kostet CHF 450.–. Der Preis wird um 10% erhöht und dann um 10% reduziert. Was kostet das Fahrrad jetzt?",
            ["CHF 445.50", "CHF 450.–", "CHF 440.–", "CHF 455.–"], "CHF 445.50",
            "+10%: 450 × 1.1 = 495. −10%: 495 × 0.9 = 445.50. Nicht wieder CHF 450!",
            "450 × 1.1 = 495. 495 × 0.9 = 445.50. Die Erhöhung und Senkung gleichen sich nicht aus.",
            "Genau! CHF 445.50.", "+10% von 450 = 495. Dann −10% von 495 (nicht von 450)!"),
        _input(f"{tid}-l4", tid, sid, gl, tt, "prozentrechnung-verhaeltnisse-und-proportionalitaet", 3,
            "Zement und Sand werden im Verhältnis 1:4 gemischt. Für eine Mischung werden insgesamt 30 kg benötigt. Wie viel kg Zement werden gebraucht?",
            "6",
            "1 + 4 = 5 Teile. Zement = 1/5 von 30 = 6 kg.",
            "Verhältnis 1:4 → 5 Teile gesamt. Zement = 30/5 × 1 = 6 kg.",
            "Richtig! 6 kg Zement.", "Gesamtteile = 1+4 = 5. Zement = 30 : 5 × 1."),
        _input(f"{tid}-l4", tid, sid, gl, tt, "prozentrechnung-verhaeltnisse-und-proportionalitaet", 4,
            "In einer Schachtel sind rote und blaue Murmeln im Verhältnis 2:3. Es sind 30 Murmeln insgesamt. Wie viele rote Murmeln gibt es?",
            "12",
            "Gesamtteile: 2+3=5. Rote = 2/5 von 30 = 12.",
            "30 : 5 × 2 = 12 rote Murmeln.",
            "Korrekt! 12 rote Murmeln.", "2 + 3 = 5 Teile. Ein Teil = 30/5 = 6. Rot = 2 × 6 = 12."),
    ]

    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "description": "Prozentwert, Grundwert, Verhältnisse und Dreisatz – ZAP-typisch.",
        "order": 4, "status": "available",
    }
    return topic, units, lessons, challenges


# ── Topic 0: Zahlen und Rechnen ───────────────────────────────────────────
#
# Stars without seeded lessons: their exercises come through the curriculum
# workflow (the ZAP1 batch of #106). A star with no active lesson is not drawn.

def _zahlen_data():
    tid = "zahlen"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Zahlen und Rechnen"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Rechnen mit natürlichen Zahlen und Dezimalzahlen",
         "description": "Grundoperationen, Rechenreihenfolge, Dezimalzahlen multiplizieren und dividieren.",
         "order": 1, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Stellenwerte und Zahlenstrahl",
         "description": "Ziffern, Stellenwerte, Zahlenrätsel und Zahlen am Zahlenstrahl.",
         "order": 2, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u3", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Teiler und Vielfache",
         "description": "Teiler, Vielfache, gemeinsame Teiler und Vielfache.",
         "order": 3, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u4", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Muster und Folgen",
         "description": "Regelmässige Zahlen- und Figurenfolgen fortsetzen und berechnen.",
         "order": 4, "prerequisite_unit_ids": []},
    ]
    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "description": "Natürliche Zahlen, Dezimalzahlen, Teilbarkeit und Folgen.",
        "order": 0, "status": "available",
    }
    return topic, units, [], []


# ── Topic 5: Grössen und Masse ────────────────────────────────────────────
#
# The money and time lessons of the retired Textaufgaben topic live here now,
# under the same lesson and exercise ids, so attempts already made still count.

def _groessen_data():
    tid = "groessen"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Grössen und Masse"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Masseinheiten umrechnen",
         "description": "Längen, Flächen, Volumen, Gewichte und Zeiteinheiten umrechnen.",
         "order": 1, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Geld und Preise",
         "description": "Mit Franken rechnen, Preis pro Einheit vergleichen.",
         "order": 2, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u3", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Zeit, Geschwindigkeit und Weg",
         "description": "Zeitspannen, Geschwindigkeit, Fahrzeit; Begegnen und Einholen.",
         "order": 3, "prerequisite_unit_ids": []},
    ]

    lessons = [
        {"lesson_id": "textaufgaben-l1", "unit_id": "groessen-gewicht-hohlmasse-und-geld", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Geld und Einkauf", "difficulty": "intro",
         "estimated_minutes": 12, "order": 1, "challenge_count": 4},
        {"lesson_id": "textaufgaben-l2", "unit_id": "groessen-zeit-uhrzeit-und-zeitdauer", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "Zeit, Geschwindigkeit, Weg", "difficulty": "practice",
         "estimated_minutes": 15, "order": 2, "challenge_count": 3,
         # Speed deepens a primary-school star about time; it must not hold it back.
         "extension": True},
    ]

    challenges = [
        # l1 — Geld
        _input("textaufgaben-l1", tid, sid, gl, tt, "groessen-gewicht-hohlmasse-und-geld", 1,
            "Nina kauft 3 Hefte à CHF 2.40 und 2 Stifte à CHF 1.80. Wie viel zahlt sie insgesamt?",
            "10.8",
            "Hefte: 3 × 2.40 = 7.20. Stifte: 2 × 1.80 = 3.60. Total: 7.20 + 3.60 = 10.80.",
            "3×2.40 + 2×1.80 = 7.20 + 3.60 = CHF 10.80.",
            "Korrekt! CHF 10.80.", "Berechne zuerst jeden Posten, dann addiere."),
        _input("textaufgaben-l1", tid, sid, gl, tt, "groessen-gewicht-hohlmasse-und-geld", 2,
            "Tobias hat CHF 50.–. Er gibt davon 3/5 aus. Wie viel Franken hat er noch?",
            "20",
            "3/5 von 50 = 30. Tobias hat 50 − 30 = 20 CHF übrig.",
            "3/5 × 50 = 30 ausgegeben. 50 − 30 = 20 CHF.",
            "Richtig! CHF 20.–.", "3/5 von 50 = 30. 50 − 30 = 20."),
        _mc("textaufgaben-l1", tid, sid, gl, tt, "groessen-gewicht-hohlmasse-und-geld", 3,
            "Für 6 Brötchen bezahlt man CHF 3.60. Was kosten 10 Brötchen?",
            ["CHF 5.40", "CHF 6.00", "CHF 6.20", "CHF 5.80"], "CHF 6.00",
            "Ein Brötchen: 3.60 : 6 = 0.60 CHF. 10 Brötchen: 10 × 0.60 = 6.00 CHF.",
            "Preis pro Brötchen = 3.60/6 = 0.60. 10 × 0.60 = CHF 6.00.",
            "Richtig! CHF 6.00.", "Zuerst den Preis pro Brötchen, dann mal 10."),
        # l2 — Zeit/Geschwindigkeit
        _input("textaufgaben-l2", tid, sid, gl, tt, "groessen-zeit-uhrzeit-und-zeitdauer", 1,
            "Ein Zug fährt 180 km in 2 Stunden. Wie viele km/h fährt er?",
            "90",
            "Geschwindigkeit = Strecke : Zeit = 180 : 2 = 90 km/h.",
            "v = s/t = 180/2 = 90 km/h.",
            "Korrekt! 90 km/h.", "Geschwindigkeit = Strecke : Zeit."),
        _input("textaufgaben-l2", tid, sid, gl, tt, "groessen-zeit-uhrzeit-und-zeitdauer", 2,
            "Ein Auto fährt 75 km/h. Wie lange fährt es, bis es 225 km zurückgelegt hat? (Antwort in Stunden)",
            "3",
            "Zeit = Strecke : Geschwindigkeit = 225 : 75 = 3 Stunden.",
            "t = s/v = 225/75 = 3 h.",
            "Richtig! 3 Stunden.", "Zeit = Strecke : Geschwindigkeit."),
        _mc("textaufgaben-l2", tid, sid, gl, tt, "groessen-zeit-uhrzeit-und-zeitdauer", 3,
            "Julia fährt um 8:30 Uhr los und kommt um 11:15 Uhr an. Wie lange war sie unterwegs?",
            ["2 h 30 min", "2 h 45 min", "3 h 15 min", "2 h 15 min"], "2 h 45 min",
            "Von 8:30 bis 11:15 = 2 h 45 min. (8:30 → 11:30 = 3 h, minus 15 min = 2:45.)",
            "11:15 − 8:30 = 2 h 45 min.",
            "Korrekt! 2 Stunden 45 Minuten.", "Zähle von 8:30 auf 11:15: 8:30→9:30→10:30→11:15 = 2h45min."),
        _mc("textaufgaben-l1", tid, sid, gl, tt, "groessen-gewicht-hohlmasse-und-geld", 4,
            "5 Orangen kosten gleich viel wie 3 Äpfel. 1 Apfel kostet CHF 0.90. Was kosten 10 Orangen?",
            ["CHF 5.40", "CHF 4.50", "CHF 6.00", "CHF 5.00"], "CHF 5.40",
            "3 Äpfel = 3 × 0.90 = CHF 2.70 = 5 Orangen. 1 Orange = 2.70/5 = 0.54. 10 Orangen = 5.40.",
            "5 Orangen = 3 × 0.90 = 2.70. 1 Orange = 0.54. 10 Orangen = 5.40 CHF.",
            "Richtig! CHF 5.40.", "3 Äpfel à 0.90 = CHF 2.70 für 5 Orangen. 1 Orange = 0.54."),
    ]

    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "description": "Masseinheiten, Geld, Zeit und Geschwindigkeit.",
        "order": 5, "status": "available",
    }
    return topic, units, lessons, challenges


# ── Topic 6: Daten und Kombinatorik ───────────────────────────────────────

def _daten_data():
    tid = "daten"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Daten und Kombinatorik"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Durchschnitt und Diagramme",
         "description": "Mit dem Durchschnitt rechnen, Tabellen und Diagramme lesen.",
         "order": 1, "prerequisite_unit_ids": []},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Kombinatorik",
         "description": "Möglichkeiten systematisch abzählen.",
         "order": 2, "prerequisite_unit_ids": []},
    ]
    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "description": "Durchschnitt, Diagramme und systematisches Abzählen.",
        "order": 6, "status": "available",
    }
    return topic, units, [], []


# ── Retired: Textaufgaben ─────────────────────────────────────────────────
#
# A topic named for a kind of task, with a star named for an exam, was not a
# knowledge point. Its money and time lessons moved to Grössen und Masse; the
# six exercises of its two ZAP lessons moved to the stars they practise
# (geometrie-l5, prozentrechnung-l4, gleichungen-l4, textaufgaben-l1). The seed
# never deletes a row, so the old rows are written archived: hidden from every
# student read, and still there for the attempts that point at them.

RETIRED = "archived"


def _retired_textaufgaben_data():
    tid = "textaufgaben"
    sid = "mathematics"
    gl  = "grade_6_primary"
    tt  = "Textaufgaben"

    units = [
        {"unit_id": f"{tid}-u1", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "Kombinierte Sachaufgaben", "order": 1, "prerequisite_unit_ids": [],
         "rollout_state": RETIRED},
        {"unit_id": f"{tid}-u2", "topic_id": tid, "subject_id": sid, "grade_level": gl,
         "title": "ZAP-Prüfungsaufgaben", "order": 2, "prerequisite_unit_ids": [],
         "rollout_state": RETIRED},
    ]
    lessons = [
        {"lesson_id": f"{tid}-l3", "unit_id": f"{tid}-u2", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "ZAP 2023–2025: Aufgaben Typ A", "difficulty": "review",
         "estimated_minutes": 20, "order": 3, "challenge_count": 3, "rollout_state": RETIRED},
        {"lesson_id": f"{tid}-l4", "unit_id": f"{tid}-u2", "topic_id": tid,
         "subject_id": sid, "grade_level": gl, "topic_title": tt,
         "title": "ZAP 2023–2025: Aufgaben Typ B", "difficulty": "review",
         "estimated_minutes": 20, "order": 4, "challenge_count": 3, "rollout_state": RETIRED},
    ]
    challenges = [
        # l3 — ZAP Typ A
        _input(f"{tid}-l3", tid, sid, gl, tt, f"{tid}-u2", 1,
            "(ZAP 2024, Typ A) Ein rechteckiges Zimmer ist 4,5 m lang und 3,6 m breit. Wie viele Quadratmeter Teppich braucht man für den ganzen Boden?",
            "16.2",
            "Fläche = 4,5 × 3,6 = 16,2 m².",
            "A = 4,5 × 3,6 = 16,2 m².",
            "Richtig! 16,2 m².", "Fläche Rechteck = Länge × Breite."),
        _input(f"{tid}-l3", tid, sid, gl, tt, f"{tid}-u2", 2,
            "(ZAP-Typ) In einer Schachtel sind rote und blaue Murmeln im Verhältnis 2:3. Es sind 30 Murmeln insgesamt. Wie viele rote Murmeln gibt es?",
            "12",
            "Gesamtteile: 2+3=5. Rote = 2/5 von 30 = 12.",
            "30 ÷ 5 × 2 = 12 rote Murmeln.",
            "Korrekt! 12 rote Murmeln.", "2 + 3 = 5 Teile. Ein Teil = 30/5 = 6. Rot = 2 × 6 = 12."),
        _mc(f"{tid}-l3", tid, sid, gl, tt, f"{tid}-u2", 3,
            "(ZAP-Typ) Ein Tank enthält 200 Liter. Jede Minute fliessen 8 Liter hinein und 3 Liter ab. Nach wie vielen Minuten sind 235 Liter im Tank?",
            ["3 min", "5 min", "7 min", "4 min"], "7 min",
            "Netto-Zufluss: 8 − 3 = 5 L/min. Benötigt: 235 − 200 = 35 L. 35 ÷ 5 = 7 Minuten.",
            "Nettozufluss = 5 L/min. 35 L fehlen. 35/5 = 7 Minuten.",
            "Richtig! 7 Minuten.", "Nettozufluss = 8 − 3 = 5 L/min. Dann: (235−200) ÷ 5."),
        # l4 — ZAP Typ B
        _input(f"{tid}-l4", tid, sid, gl, tt, f"{tid}-u2", 1,
            "(ZAP 2025, Aufgabe ähnlich) Ein Quadrat hat den Umfang 48 cm. Berechne die Fläche des Quadrats in cm².",
            "144",
            "Seite = 48 ÷ 4 = 12 cm. Fläche = 12² = 144 cm².",
            "U = 4a → a = 48/4 = 12 cm. A = 12² = 144 cm².",
            "Korrekt! 144 cm².", "Erst Seite aus Umfang: a = U/4 = 12. Dann Fläche = a²."),
        _mc(f"{tid}-l4", tid, sid, gl, tt, f"{tid}-u2", 2,
            "(ZAP-Typ) 5 Orangen kosten gleich viel wie 3 Äpfel. 1 Apfel kostet CHF 0.90. Was kosten 10 Orangen?",
            ["CHF 5.40", "CHF 4.50", "CHF 6.00", "CHF 5.00"], "CHF 5.40",
            "3 Äpfel = 3 × 0.90 = CHF 2.70 = 5 Orangen. 1 Orange = 2.70/5 = 0.54. 10 Orangen = 5.40.",
            "5 Orangen = 3 × 0.90 = 2.70. 1 Orange = 0.54. 10 Orangen = 5.40 CHF.",
            "Richtig! CHF 5.40.", "3 Äpfel à 0.90 = CHF 2.70 für 5 Orangen. 1 Orange = 0.54."),
        _input(f"{tid}-l4", tid, sid, gl, tt, f"{tid}-u2", 3,
            "(ZAP 2025, letzte Aufgabe Typ) Eine Bahn fährt auf einem kreisförmigen Gleis mit Radius 50 m. Wie weit fährt sie bei 3 vollen Runden? (π ≈ 3,14, Antwort in m, gerundet auf ganze Meter)",
            "942",
            "Umfang = 2·π·r = 2·3,14·50 = 314 m. 3 Runden = 3 × 314 = 942 m.",
            "U = 2 × 3,14 × 50 = 314 m. 3 Runden: 3 × 314 = 942 m.",
            "Super! 942 m.", "Umfang = 2·π·r. Dann × 3 Runden."),
    ]
    for challenge in challenges:
        challenge["rollout_state"] = RETIRED
    topic = {
        "topic_id": tid, "subject_id": sid, "grade_level": gl, "title": tt,
        "order": 5, "status": "available", "rollout_state": RETIRED,
    }
    return topic, units, lessons, challenges


#: The live topics, in map order, and the retired ones written archived.
TOPIC_BUILDERS = (
    _zahlen_data, _brueche_data, _gleichungen_data, _geometrie_data,
    _prozent_data, _groessen_data, _daten_data,
)
RETIRED_BUILDERS = (_retired_textaufgaben_data,)


# ── Knowledge base stars, nebulae and subjects ────────────────────────────
#
# The imported knowledge base (scripts/knowledge_base_import.py) has a star per
# knowledge point, read from knowledge_base_catalog: beside the ZAP stars in the
# mathematics nebulae, and in the English and physics nebulae. They are written
# only on request. With --knowledge-base they are written in preview - hidden
# from every student read - so that the imported practice sets can name their
# unit while they wait for review. With --knowledge-base-live, once the sets are
# published, they are written active together with the English and physics
# subjects; the subject list shows a subject whether or not it has lessons.
# A subject goes live once its own lessons are published (stoa-backend#364), so
# --knowledge-base-live can name the subjects: `--knowledge-base-live mathematics`
# writes the mathematics stars active and keeps the English and physics nebulae
# and stars in preview, without their subject rows. The seed records that as the
# mode "live:mathematics"; naming every subject is the same as naming none.
#
# The stars' prerequisites, drawn from the upstream edges between knowledge
# points, are written by both options: the unit rows are the only source the
# runtime reads (stoa-backend#317). A prerequisite no longer locks a star
# (stoa-backend#125); it only decides which unlit prerequisites a star reports
# and where the map recommends starting.

KNOWLEDGE_BASE_PREVIEW = "preview"
KNOWLEDGE_BASE_LIVE = "live"
#: The subjects the knowledge base has stars in, in map order.
KNOWLEDGE_BASE_SUBJECTS = (
    "mathematics", *(subject["subject_id"] for subject in knowledge_base_catalog.SUBJECTS)
)


def knowledge_base_live_mode(subjects: Collection[str]) -> str:
    """The mode --knowledge-base-live writes for these subjects: "live" for all of
    them (or none named), "live:<id>,<id>" in map order for some."""
    unknown = sorted(set(subjects) - set(KNOWLEDGE_BASE_SUBJECTS))
    if unknown:
        raise ValueError(f"no knowledge base subject {', '.join(unknown)}")
    named = [subject for subject in KNOWLEDGE_BASE_SUBJECTS if subject in subjects]
    if not named or len(named) == len(KNOWLEDGE_BASE_SUBJECTS):
        return KNOWLEDGE_BASE_LIVE
    return f"{KNOWLEDGE_BASE_LIVE}:{','.join(named)}"


def knowledge_base_live_subjects(knowledge_base: str | None) -> frozenset[str]:
    """The subjects a knowledge base mode writes active."""
    if knowledge_base == KNOWLEDGE_BASE_LIVE:
        return frozenset(KNOWLEDGE_BASE_SUBJECTS)
    if knowledge_base and knowledge_base.startswith(f"{KNOWLEDGE_BASE_LIVE}:"):
        subjects = knowledge_base.split(":", 1)[1].split(",")
        if knowledge_base_live_mode(subjects) != knowledge_base:
            raise ValueError(f"not a knowledge base mode the seed writes: {knowledge_base!r}")
        return frozenset(subjects)
    if knowledge_base in (None, KNOWLEDGE_BASE_PREVIEW):
        return frozenset()
    raise ValueError(f"not a knowledge base mode the seed writes: {knowledge_base!r}")


def knowledge_base_rows(*, live: bool | Collection[str]):
    """The subjects, nebulae and stars of the knowledge base, as the seed writes them:
    active for the subjects in `live` (True: every subject), preview for the rest."""
    if isinstance(live, bool):
        live_subjects = frozenset(KNOWLEDGE_BASE_SUBJECTS) if live else frozenset()
    else:
        live_subjects = frozenset(live)

    def state(subject_id: str) -> str:
        return "active" if subject_id in live_subjects else KNOWLEDGE_BASE_PREVIEW

    grade_levels = knowledge_base_catalog.SUBJECT_GRADE_LEVELS
    subjects = [
        {
            "subject_id": subject["subject_id"], "name": subject["titles"]["de"],
            "description": subject["description"],
            "grade_levels": [
                {"id": code, "label": code, "order": order}
                for order, code in enumerate(grade_levels[subject["subject_id"]], start=1)
            ],
            "accent": subject["accent"], "order": subject["order"],
        }
        for subject in knowledge_base_catalog.SUBJECTS
        if subject["subject_id"] in live_subjects
    ]
    topics = [
        {
            "topic_id": row["topic_id"], "subject_id": row["subject_id"], "grade_level": "",
            "grade_levels": list(grade_levels[row["subject_id"]]),
            "title": row["titles"]["de"], "titles": dict(row["titles"]),
            "description": "", "order": row["order"],
            "status": "available", "rollout_state": state(row["subject_id"]),
        }
        for row in knowledge_base_catalog.topics()
    ]
    units = [
        {
            "unit_id": unit["unit_id"], "topic_id": unit["topic_id"],
            "subject_id": unit["subject_id"],
            "grade_level": "grade_6_primary" if unit["subject_id"] == "mathematics" else "",
            "title": unit["titles"]["de"], "titles": dict(unit["titles"]),
            "description": unit["description"],
            "order": unit["order"],
            "prerequisite_unit_ids": list(unit.get("prerequisites") or []),
            "rollout_state": state(unit["subject_id"]),
        }
        for unit in knowledge_base_catalog.units()
    ]
    return subjects, topics, units


# ── DynamoDB writer ───────────────────────────────────────────────────────

def prepare_challenge_items(challenges: list[dict]) -> list[dict]:
    """Version challenges and create one answer-free direct pointer per opaque ID."""
    seen_ids: set[str] = set()
    prepared: list[dict] = []
    for raw in challenges:
        if any(
            field in raw
            for field in ("hint", "hint_approved", "directional_hint_parameters")
        ):
            raise ValueError("legacy or dynamic hint content is forbidden")
        challenge_id = str(raw.get("challenge_id") or "").strip()
        if not challenge_id:
            raise ValueError("challenge_id is required")
        if challenge_id in seen_ids:
            raise ValueError(f"duplicate challenge_id: {challenge_id}")
        seen_ids.add(challenge_id)
        canonical = dict(raw)
        canonical["PK"] = "PRACTICE"
        canonical["SK"] = f"CHALLENGE#{canonical['lesson_id']}#{challenge_id}"
        try:
            template_id = DirectionalHintTemplateId(
                canonical.get("directional_hint_template_id")
            )
        except (TypeError, ValueError) as error:
            raise ValueError("invalid directional hint template") from error
        canonical = practice_repo.version_challenge(canonical)
        if "hint_non_derivability_decision" not in canonical:
            canonical["hint_non_derivability_decision"] = {
                "template_id": template_id.value,
                "challenge_version": canonical["challenge_version"],
                "content_hash": canonical["challenge_content_hash"],
                "reviewer_id": "practice-seed-reviewer",
                "reviewer_role": "teacher",
                "policy_version": "practice-directional-hints-v1",
                "decision": "non_derivable",
                "approved_at": "2026-07-17T00:00:00+00:00",
            }
        if practice_projection_service.approved_directional_hint(canonical) is None:
            raise ValueError("invalid hint non-derivability decision")
        prepared.extend((canonical, practice_repo.challenge_pointer(canonical)))
    return prepared


# ── What the seed owns ────────────────────────────────────────────────────
#
# The seed shares its rows with other writers: scripts/layout_starmap.py puts
# the star map positions on the subject, topic and unit rows, and an operator
# may have left a field of their own. So the seed never replaces a row. Each
# row kind below lists the fields the seed owns; a write SETs the ones the row
# has a value for, REMOVEs the ones it has none for, and leaves every other
# field where it is. A row the seed builds with a field outside its list is
# refused, so a new field has to be added here before it is ever written.
#
# The position fields belong to layout_starmap.py alone (its module header lists
# them) and are in no list here. A field the seed stops writing stays in its
# list, so that the next run REMOVEs it instead of leaving it behind.

#: What scripts/layout_starmap.py writes; the seed never names any of them.
POSITION_FIELDS = frozenset(
    {"x", "y", "radius", "nebula_id", "layout_version", "starmap_layout"}
)

SEED_OWNED_FIELDS: dict[str, frozenset[str]] = {
    "SUBJECT": frozenset(
        {"subject_id", "name", "description", "grade_levels", "accent", "order"}
    ),
    "TOPIC": frozenset({
        "topic_id", "subject_id", "grade_level", "grade_levels", "title", "titles",
        "description", "order", "status", "rollout_state",
    }),
    "UNIT": frozenset({
        "unit_id", "topic_id", "subject_id", "grade_level", "title", "titles", "description",
        "order", "prerequisite_unit_ids", "rollout_state", *practice_repo.TOPIC_SHELF_FIELDS,
    }),
    "LESSON": frozenset({
        "lesson_id", "unit_id", "topic_id", "subject_id", "grade_level", "topic_title",
        "title", "titles", "difficulty", "estimated_minutes", "order", "challenge_count",
        "rollout_state", "extension", "exercise_index", *practice_repo.TOPIC_SHELF_FIELDS,
    }),
    # Every field of a challenge row but its key: the row's version is a hash of
    # all its content fields, so a field left behind would void it. The three
    # hint fields are no longer written (prepare_challenge_items refuses them)
    # and are listed so that a row which still has one loses it.
    "CHALLENGE": frozenset({
        "challenge_id", "lesson_id", "unit_id", "topic_id", "subject_id",
        "grade_level", "topic_title", "order", "type", "prompt", "options",
        "correct_answer", "accepted_answers", "explanation", "correct_feedback",
        "incorrect_feedback", "directional_hint_template_id", "skills", "rollout_state",
        "translations",
        "challenge_content_hash", "challenge_version", "hint_non_derivability_decision",
        "hint", "hint_approved", "directional_hint_parameters",
        *practice_repo.TOPIC_SHELF_FIELDS,
    }),
    "CHALLENGE_POINTER": frozenset({
        "entity_type", "challenge_id", "target_pk", "target_sk",
        "challenge_version", "challenge_content_hash",
    }),
}

assert not any(owned & POSITION_FIELDS for owned in SEED_OWNED_FIELDS.values()), (
    "the position fields belong to scripts/layout_starmap.py"
)

_KEY_FIELDS = ("PK", "SK")
_PRACTICE_KINDS = ("SUBJECT", "TOPIC", "UNIT", "LESSON", "CHALLENGE")

#: The row that records what the seed last wrote, read back by a deploy.
SEED_STAMP_KEY = {"PK": "PRACTICE", "SK": "CURRICULUM_SEED"}


def row_kind(row: dict) -> str:
    """Which SEED_OWNED_FIELDS list a seeded row is written under."""
    if row["PK"] == practice_repo.CHALLENGE_POINTER_PK:
        return "CHALLENGE_POINTER"
    kind = str(row["SK"]).split("#", 1)[0]
    if row["PK"] != "PRACTICE" or kind not in _PRACTICE_KINDS:
        raise ValueError(f"the seed writes no row like {row['PK']} / {row['SK']}")
    return kind


#: The English, French and Italian names of the content the seed writes; German
#: is each row's `title`. They go onto the rows with it (`titles`, #661).
TRANSLATED_TITLES: dict[str, dict[str, str]] = {
    "zahlen": {"en": "Numbers and arithmetic", "fr": "Nombres et calcul", "it": "Numeri e calcolo"},
    "zahlen-u1": {
        "en": "Calculating with whole numbers and decimals",
        "fr": "Calculer avec des nombres entiers et décimaux",
        "it": "Calcolare con numeri interi e decimali",
    },
    "zahlen-u2": {
        "en": "Place value and the number line",
        "fr": "Valeur de position et droite numérique",
        "it": "Valore posizionale e retta numerica",
    },
    "zahlen-u3": {
        "en": "Divisors and multiples",
        "fr": "Diviseurs et multiples",
        "it": "Divisori e multipli",
    },
    "zahlen-u4": {
        "en": "Patterns and sequences",
        "fr": "Motifs et suites",
        "it": "Schemi e successioni",
    },
    "brueche": {"en": "Fractions", "fr": "Fractions", "it": "Frazioni"},
    "brueche-u1": {
        "en": "Understanding and reducing fractions",
        "fr": "Comprendre et simplifier les fractions",
        "it": "Capire e semplificare le frazioni",
    },
    "brueche-u2": {
        "en": "Calculating with fractions",
        "fr": "Calculer avec des fractions",
        "it": "Calcolare con le frazioni",
    },
    "brueche-l1": {
        "en": "Reading and reducing fractions",
        "fr": "Lire et simplifier les fractions",
        "it": "Leggere e semplificare le frazioni",
    },
    "brueche-l2": {
        "en": "Equivalent fractions",
        "fr": "Fractions équivalentes",
        "it": "Frazioni equivalenti",
    },
    "brueche-l3": {
        "en": "Adding and subtracting fractions",
        "fr": "Additionner et soustraire des fractions",
        "it": "Addizionare e sottrarre frazioni",
    },
    "brueche-l4": {
        "en": "Multiplying fractions",
        "fr": "Multiplier des fractions",
        "it": "Moltiplicare le frazioni",
    },
    "gleichungen": {"en": "Equations", "fr": "Équations", "it": "Equazioni"},
    "gleichungen-u1": {
        "en": "Solving simple equations",
        "fr": "Résoudre des équations simples",
        "it": "Risolvere equazioni semplici",
    },
    "gleichungen-u2": {
        "en": "Equations from word problems",
        "fr": "Équations issues de problèmes concrets",
        "it": "Equazioni da problemi con testo",
    },
    "gleichungen-l1": {
        "en": "One-step equations",
        "fr": "Équations à une étape",
        "it": "Equazioni a un passaggio",
    },
    "gleichungen-l2": {
        "en": "Two-step equations",
        "fr": "Équations à deux étapes",
        "it": "Equazioni a due passaggi",
    },
    "gleichungen-l3": {
        "en": "Setting up an equation",
        "fr": "Mettre un problème en équation",
        "it": "Impostare un'equazione",
    },
    "gleichungen-l4": {
        "en": "ZAP tasks: equations",
        "fr": "Exercices ZAP : équations",
        "it": "Esercizi ZAP: equazioni",
    },
    "geometrie": {"en": "Geometry", "fr": "Géométrie", "it": "Geometria"},
    "geometrie-u1": {
        "en": "Area and perimeter",
        "fr": "Aire et périmètre",
        "it": "Area e perimetro",
    },
    "geometrie-u2": {
        "en": "Volume and surface area",
        "fr": "Volume et surface",
        "it": "Volume e superficie",
    },
    "geometrie-u3": {
        "en": "Coordinates and transformations",
        "fr": "Coordonnées et transformations",
        "it": "Coordinate e trasformazioni",
    },
    "geometrie-u4": {
        "en": "Spatial reasoning",
        "fr": "Représentation spatiale",
        "it": "Visione spaziale",
    },
    "geometrie-l1": {
        "en": "Rectangle and triangle",
        "fr": "Rectangle et triangle",
        "it": "Rettangolo e triangolo",
    },
    "geometrie-l2": {
        "en": "Circle area and circumference",
        "fr": "Aire et circonférence du cercle",
        "it": "Area e circonferenza del cerchio",
    },
    "geometrie-l3": {
        "en": "Volume of cuboid and cube",
        "fr": "Volume du pavé et du cube",
        "it": "Volume di parallelepipedo e cubo",
    },
    "geometrie-l4": {
        "en": "Pythagorean theorem",
        "fr": "Théorème de Pythagore",
        "it": "Teorema di Pitagora",
    },
    "geometrie-l5": {
        "en": "Areas and circles in everyday life",
        "fr": "Aires et cercles au quotidien",
        "it": "Aree e cerchi nella vita quotidiana",
    },
    "prozentrechnung": {
        "en": "Percentages and ratios",
        "fr": "Pourcentages et proportions",
        "it": "Percentuali e proporzioni",
    },
    "prozentrechnung-u1": {
        "en": "Calculating percentages",
        "fr": "Calculer des pourcentages",
        "it": "Calcolare le percentuali",
    },
    "prozentrechnung-u2": {
        "en": "Ratios and the unitary method",
        "fr": "Rapports et règle de trois",
        "it": "Rapporti e regola del tre",
    },
    "prozentrechnung-l1": {
        "en": "Basic percentage problems",
        "fr": "Exercices de base sur les pourcentages",
        "it": "Esercizi di base sulle percentuali",
    },
    "prozentrechnung-l2": {
        "en": "Discount, price increase, VAT",
        "fr": "Remise, hausse de prix, TVA",
        "it": "Sconto, aumento di prezzo, IVA",
    },
    "prozentrechnung-l3": {"en": "Ratios", "fr": "Rapports", "it": "Rapporti"},
    "prozentrechnung-l4": {
        "en": "ZAP tasks: percentages & ratios",
        "fr": "Exercices ZAP : pourcentages et proportions",
        "it": "Esercizi ZAP: percentuali e rapporti",
    },
    "groessen": {
        "en": "Quantities and measures",
        "fr": "Grandeurs et mesures",
        "it": "Grandezze e misure",
    },
    "groessen-u1": {
        "en": "Converting units",
        "fr": "Convertir des unités",
        "it": "Convertire unità di misura",
    },
    "groessen-u2": {"en": "Money and prices", "fr": "Argent et prix", "it": "Denaro e prezzi"},
    "groessen-u3": {
        "en": "Time, speed and distance",
        "fr": "Temps, vitesse et distance",
        "it": "Tempo, velocità e distanza",
    },
    "textaufgaben-l1": {
        "en": "Money and shopping",
        "fr": "Argent et achats",
        "it": "Denaro e acquisti",
    },
    "textaufgaben-l2": {
        "en": "Time, speed, distance",
        "fr": "Temps, vitesse, distance",
        "it": "Tempo, velocità, distanza",
    },
    "daten": {"en": "Data and counting", "fr": "Données et dénombrement", "it": "Dati e conteggio"},
    "daten-u1": {
        "en": "Averages and charts",
        "fr": "Moyennes et diagrammes",
        "it": "Medie e diagrammi",
    },
    "daten-u2": {"en": "Combinatorics", "fr": "Combinatoire", "it": "Combinatoria"},
    "textaufgaben": {"en": "Word problems", "fr": "Problèmes concrets", "it": "Problemi con testo"},
    "textaufgaben-u1": {
        "en": "Combined word problems",
        "fr": "Problèmes combinés",
        "it": "Problemi combinati",
    },
    "textaufgaben-u2": {
        "en": "ZAP exam-style tasks",
        "fr": "Exercices type examen ZAP",
        "it": "Esercizi in stile esame ZAP",
    },
    "textaufgaben-l3": {
        "en": "ZAP 2023-2025: task type A",
        "fr": "ZAP 2023-2025 : type d'exercice A",
        "it": "ZAP 2023-2025: tipo di esercizio A",
    },
    "textaufgaben-l4": {
        "en": "ZAP 2023-2025: task type B",
        "fr": "ZAP 2023-2025 : type d'exercice B",
        "it": "ZAP 2023-2025: tipo di esercizio B",
    },
}


#: The English, French and Italian text of each live seeded exercise (card 139).
#: Options left out are the stored ones; a choice exercise's key is the option at
#: the stored key's position, a typed one's the stored key unless given.
TRANSLATIONS_FILE = Path(__file__).resolve().parent / "seed_practice_translations.json"
TRANSLATED_LOCALES = ("en", "fr", "it")


@cache
def authored_translations() -> dict[str, dict[str, dict]]:
    return json.loads(TRANSLATIONS_FILE.read_text(encoding="utf-8"))


def challenge_translations(challenge: dict) -> dict[str, dict]:
    """The `translations` the seed writes onto one live exercise."""
    entry = authored_translations().get(challenge["challenge_id"])
    if entry is None:
        raise ValueError(f"no translations for {challenge['challenge_id']}")
    options = challenge.get("options")
    out: dict[str, dict] = {}
    for locale in TRANSLATED_LOCALES:
        text = copy.deepcopy(entry[locale])
        text["topic_title"] = TRANSLATED_TITLES[challenge["topic_id"]][locale]
        if options is not None:
            text.setdefault("options", list(options))
            text["correct_answer"] = text["options"][options.index(challenge["correct_answer"])]
        else:
            text.setdefault("correct_answer", challenge["correct_answer"])
        out[locale] = text
    return out


def _named(row: dict, content_id: str) -> dict:
    """`row` with its names in the four languages (#661): its German `title` and
    its `TRANSLATED_TITLES`. A row that brings its own (the knowledge base's)
    keeps them."""
    if "titles" in row:
        return row
    translated = TRANSLATED_TITLES.get(content_id)
    return {**row, "titles": curriculum_names.normalized_titles(translated, german=row["title"])}


def seed_rows(*, knowledge_base: str | None = None) -> list[dict]:
    """Every row the seed writes, holding only the fields it owns, in write order."""
    all_topics, all_units, all_lessons, all_challenges = [], [], [], []

    for fn in (*TOPIC_BUILDERS, *RETIRED_BUILDERS):
        topic, units, lessons, challenges = fn()
        all_topics.append(topic)
        all_units.extend(units)
        all_lessons.extend(lessons)
        all_challenges.extend(challenges)
    for unit in all_units:
        if unit["unit_id"] in MERGED_STARS:
            unit["rollout_state"] = RETIRED
            unit["prerequisite_unit_ids"] = []
    # Retired lessons and exercises stay, archived: hidden from every student read,
    # still there for the attempts that point at them.
    for lesson in all_lessons:
        if lesson["lesson_id"] in RETIRED_LESSONS:
            lesson["rollout_state"] = RETIRED
    for challenge in all_challenges:
        if challenge["challenge_id"] in RETIRED_CHALLENGES:
            challenge["rollout_state"] = RETIRED
        elif challenge.get("rollout_state") != RETIRED:
            challenge["translations"] = challenge_translations(challenge)
    # The lessons above hang under knowledge-base stars (#753), so those stars are
    # written live in every mode; without the knowledge base, they alone.
    homes = set(MERGED_STARS.values())
    kb_subjects, kb_topics, kb_units = knowledge_base_rows(
        live=knowledge_base_live_subjects(knowledge_base)
    )
    for unit in kb_units:
        if unit["unit_id"] in homes:
            unit["rollout_state"] = "active"
    if knowledge_base:
        all_topics.extend(kb_topics)
        all_units.extend(kb_units)
    else:
        kb_subjects = []
        all_units.extend(
            {**unit, "prerequisite_unit_ids": [
                star for star in unit["prerequisite_unit_ids"] if star in homes
            ]}
            for unit in kb_units if unit["unit_id"] in homes
        )

    rows = [
        {"PK": "PRACTICE", "SK": f"SUBJECT#{subject['subject_id']}", **subject}
        for subject in (SUBJECT, *kb_subjects)
    ]
    rows += [
        {"PK": "PRACTICE", "SK": f"TOPIC#{t['topic_id']}", **_named(t, t["topic_id"])}
        for t in all_topics
    ]
    rows += [
        {"PK": "PRACTICE", "SK": f"UNIT#{u['unit_id']}", **_named(u, u["unit_id"])}
        for u in all_units
    ]
    # Lessons, each with the index of its exercises the star map reads.
    for lesson in all_lessons:
        index = practice_repo.exercise_index(
            challenge for challenge in all_challenges
            if challenge["lesson_id"] == lesson["lesson_id"]
        )
        rows.append(
            {"PK": "PRACTICE", "SK": f"LESSON#{lesson['lesson_id']}",
             **_named(lesson, lesson["lesson_id"]), "exercise_index": index}
        )
    # Validate all IDs before any write, then add canonical rows and direct pointers.
    rows.extend(prepare_challenge_items(all_challenges))
    # Units, lessons and exercises are found by topic through GSI-TopicShelf (#513).
    return [{**row, **practice_repo.topic_shelf_fields(row)} for row in rows]


def _owned_values(row: dict) -> dict:
    """The fields of `row` the seed owns that hold a value, key included."""
    owned = SEED_OWNED_FIELDS[row_kind(row)]
    return {
        field: value for field, value in row.items()
        if (field in owned or field in _KEY_FIELDS) and value is not None
    }


def seed_update(row: dict) -> dict:
    """The `update_item` request that makes the stored row agree with `row` on the
    fields the seed owns, and touches no other field."""
    kind = row_kind(row)
    owned = SEED_OWNED_FIELDS[kind]
    foreign = sorted(set(row) - owned - set(_KEY_FIELDS))
    if foreign:
        raise ValueError(f"{row['SK']}: the seed does not own {', '.join(foreign)}")
    names: dict[str, str] = {}
    values: dict = {}
    assignments: list[str] = []
    removals: list[str] = []
    for index, field in enumerate(sorted(owned)):
        names[f"#f{index}"] = field
        if row.get(field) is None:
            removals.append(f"#f{index}")
        else:
            values[f":f{index}"] = row[field]
            assignments.append(f"#f{index} = :f{index}")
    clauses = []
    if assignments:
        clauses.append("SET " + ", ".join(assignments))
    if removals:
        clauses.append("REMOVE " + ", ".join(removals))
    request = {
        "Key": {"PK": row["PK"], "SK": row["SK"]},
        "UpdateExpression": " ".join(clauses),
        "ExpressionAttributeNames": names,
    }
    if values:
        request["ExpressionAttributeValues"] = values
    return request


def _json_default(value: object) -> object:
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else format(value.normalize(), "f")
    raise TypeError(f"not JSON serializable: {type(value).__name__}")


def seed_hash(rows: list[dict]) -> str:
    """sha256 of the fields the seed owns across all its rows, sorted by key.

    Needs no AWS access: a deploy recomputes it from the repository and compares
    it with the one in PRACTICE / CURRICULUM_SEED. Fields the seed does not own,
    the star map positions above all, do not count. Nor do `topic_shelf` and
    `topic_order`: they are derived from fields that do, so a table seeded before
    the seed wrote them is still in agreement; the topic shelf backfill writes them
    onto it (#513)."""
    owned = sorted(
        (
            {
                field: value
                for field, value in _owned_values(row).items()
                if field not in practice_repo.TOPIC_SHELF_FIELDS
            }
            for row in rows
        ),
        key=lambda row: (row["PK"], row["SK"]),
    )
    encoded = json.dumps(
        owned, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=_json_default
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def git_state() -> tuple[str, bool]:
    """The commit the seed runs from, and whether the working tree differs from it."""
    root = Path(__file__).resolve().parent.parent
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown", True
    return commit, bool(status)


def seed(
    table_name: str,
    region: str,
    dry_run: bool = False,
    *,
    profile_name: str = "stoa",
    account_id: str = DEFAULT_AWS_ACCOUNT_ID,
    knowledge_base: str | None = None,
):
    rows = seed_rows(knowledge_base=knowledge_base)
    # Build every request first, so a row with a field the seed does not own
    # stops the run before anything is written.
    requests = [seed_update(row) for row in rows]
    digest = seed_hash(rows)
    counts = Counter(row_kind(row) for row in rows)

    print(f"Items to seed: {len(rows)}")
    print("  " + " | ".join(f"{kind}: {counts[kind]}" for kind in SEED_OWNED_FIELDS))
    print(f"Seed hash: {digest}")

    if dry_run:
        print("[DRY RUN] Skipping DynamoDB writes.")
        return

    session = require_sso_operator_session(
        profile_name=profile_name,
        region_name=region,
        expected_account_id=account_id,
    )
    dynamodb = session.resource("dynamodb", region_name=region)
    table = dynamodb.Table(table_name)
    # One update per row: a batch write can only replace rows whole.
    for request in requests:
        table.update_item(**request)
    curriculum_cache.touch_catalog_stamp(table)

    commit, dirty = git_state()
    table.put_item(Item={
        **SEED_STAMP_KEY,
        "seed_hash": digest,
        "seeded_at": datetime.now(timezone.utc).isoformat(),
        "git_commit": commit,
        "git_dirty": dirty,
        "knowledge_base": knowledge_base or "off",
    })

    dirty_note = " (uncommitted changes)" if dirty else ""
    print(f"Done! {len(rows)} items written to {table_name}, stamped {digest} "
          f"from {commit}{dirty_note}.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """The command line; `knowledge_base` is the mode the seed runs and stamps:
    None, "preview", "live" or "live:<subject>,..."."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", default=os.environ.get("STOA_TABLE", "stoa-main"))
    parser.add_argument("--region", default=os.environ.get("AWS_DEFAULT_REGION", "eu-central-2"))
    parser.add_argument("--profile", default=os.environ.get("AWS_PROFILE", "stoa"))
    parser.add_argument(
        "--account-id",
        default=os.environ.get("AWS_ACCOUNT_ID", DEFAULT_AWS_ACCOUNT_ID),
    )
    parser.add_argument("--dry-run", action="store_true", help="print the seed hash, write nothing")
    parser.add_argument(
        "--print-hash", action="store_true",
        help="print only the hash of what the seed would write, and exit",
    )
    knowledge_base = parser.add_mutually_exclusive_group()
    knowledge_base.add_argument(
        "--knowledge-base", dest="knowledge_base", action="store_const", const="preview",
        help="also write the knowledge base stars and nebulae, hidden, for its drafts",
    )
    knowledge_base.add_argument(
        "--knowledge-base-live", dest="live_subjects", nargs="*", metavar="SUBJECT",
        choices=KNOWLEDGE_BASE_SUBJECTS,
        help="write them active once published: the named subjects only "
             f"({', '.join(KNOWLEDGE_BASE_SUBJECTS)}), the others in preview; "
             "with no subject named, every subject, with the English and physics subjects",
    )
    args = parser.parse_args(argv)
    if args.live_subjects is not None:
        args.knowledge_base = knowledge_base_live_mode(args.live_subjects)
    return args


if __name__ == "__main__":
    args = parse_args()
    if args.print_hash:
        print(seed_hash(seed_rows(knowledge_base=args.knowledge_base)))
    else:
        seed(
            args.table,
            args.region,
            dry_run=args.dry_run,
            profile_name=args.profile,
            account_id=args.account_id,
            knowledge_base=args.knowledge_base,
        )

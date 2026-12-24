"""Spec 008 delivery DE: the entry diagnostic of 10.° and 11.° (owner, 2026-12-24)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.domain.bank.mapa_10_11 import ENTRY_TOPICS, PRECALCULO, TRIGONOMETRIA, map_problem
from src.domain.bank.nuevos_10_11 import (
    PRECALCULO_COURSE,
    TRIGONOMETRIA_COURSE,
    new_id,
    new_question_problem,
    project,
)

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "items" / "source" / "mapa_10_11" / "nuevos" / "diagnostico_entrada_01.json"
COURSES = {
    10: (TRIGONOMETRIA_COURSE, "trigonometria"),
    11: (PRECALCULO_COURSE, "precalculo_calculo"),
}


def _bank(name: str) -> list[dict]:
    return json.loads((ROOT / "items" / "bank" / f"{name}.json").read_text(encoding="utf-8"))


def _source() -> list[dict]:
    return json.loads(SOURCE.read_text(encoding="utf-8"))["items"]


def test_spec008_de_entry_topics_are_for_reserved_items_only():
    """FR-139: a course's entry topics take an item reserved for templates and nothing else; a
    reserved item still needs a subtopic of the entry topic's closed list."""
    for course in (TRIGONOMETRIA, PRECALCULO):
        for topic, subtopics in ENTRY_TOPICS[course].items():
            assert topic.startswith("Entrada: ")
            assert map_problem(topic, subtopics[0], course, reserved=True) is None
            assert map_problem(topic, subtopics[0], course) is not None
            assert map_problem(topic, "otra cosa", course, reserved=True) is not None
    other = next(iter(ENTRY_TOPICS[PRECALCULO]))
    assert map_problem(other, ENTRY_TOPICS[PRECALCULO][other][0], TRIGONOMETRIA, True)
    assert map_problem("Ángulos y su medida", "grados y radianes", TRIGONOMETRIA, True) is None


def test_spec008_de_a_new_question_may_be_reserved():
    """FR-140: a new question may carry `"reserved": true`, which its bank item keeps; any other
    value is refused."""
    raw = {
        "grade": 10,
        "topic": "Entrada: ángulos y triángulos",
        "subtopic": "teorema de Pitágoras",
        "content": "¿Cuánto mide la hipotenusa?",
        "options": ["$5$", "$7$", "$25$", "$1$"],
        "correct_option": "$5$",
        "difficulty": 900,
        "demanda": "rutina",
        "reserved": True,
    }
    assert new_question_problem(TRIGONOMETRIA_COURSE, raw, set()) is None
    assert project(TRIGONOMETRIA_COURSE, raw)["reserved"] is True
    assert new_question_problem(TRIGONOMETRIA_COURSE, {**raw, "reserved": False}, set())
    unreserved = {k: v for k, v in raw.items() if k != "reserved"}
    assert new_question_problem(TRIGONOMETRIA_COURSE, unreserved, set())
    assert "reserved" not in project(
        TRIGONOMETRIA_COURSE, {**unreserved, "topic": "Triángulo rectángulo"}
    )


def test_spec008_de_the_approved_diagnostic_is_in_both_banks():
    """FR-141, US31-AS1: the 24 approved questions — 12 per course, three in each of its four
    entry topics — are in their course's bank, live, reserved and with a demand tag; no olympiad
    or Semillero bank copies them."""
    source = _source()
    assert len(source) == 24
    for grade, (course, bank_name) in COURSES.items():
        mine = [raw for raw in source if raw["grade"] == grade]
        assert len(mine) == 12
        topics = ENTRY_TOPICS[course.course]
        per_topic = {t: sum(1 for raw in mine if raw["topic"] == t) for t in topics}
        assert set(per_topic.values()) == {3}
        bank = {i["id"]: i for i in _bank(bank_name)}
        for raw in mine:
            item = bank.get(new_id(course, raw["topic"], raw["content"], raw["options"]))
            assert item is not None and item["reserved"] is True and not item.get("retired")
            assert len(item["tags"]) == 1 and item["subtopic"] == raw["subtopic"]
    diagnostic = {
        i["id"]
        for name in ("trigonometria", "precalculo_calculo")
        for i in _bank(name)
        if i.get("reserved") is True
    }
    assert len(diagnostic) == 24
    for path in (ROOT / "items" / "bank" / "semillero").glob("*.json"):
        for item in json.loads(path.read_text(encoding="utf-8")):
            assert not any(item["id"].endswith(d) for d in diagnostic), path.name
            assert not str(item.get("topic", "")).startswith("Entrada: "), path.name


def test_spec008_de_equations_are_kept_whole_and_chains_aligned():
    """FR-142 (owner, 2026-12-24: «cuidado con cortar los =», «alinear … con respecto al =»):
    in the diagnostic's text a formula with one = is kept in one piece, so it never breaks at the
    =, and a chain of several = goes one step per line, aligned on the =."""
    for raw in _source():
        texts = [raw["content"], raw["correct_option"], raw["solucion"], *raw["options"]]
        for text in texts:
            for formula in re.findall(r"\$([^$]+)\$", text):
                equals = formula.count("=")
                if equals == 1:
                    assert formula.startswith("{") and formula.endswith("}"), formula
                elif equals > 1:
                    assert formula.startswith(r"\begin{aligned}"), formula
                    assert formula.count("&=") == equals, formula

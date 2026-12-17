"""The released Icfes questions of Saber 5.º and 9.º in the Colegio courses (src/domain/bank/saber59.py)."""

from __future__ import annotations

import json
from pathlib import Path

from src.domain.bank.saber59 import COURSES, ID_PREFIX, compose, question_problem, saber59_id

ROOT = Path(__file__).resolve().parents[3]


def _raw(**over):
    raw = {
        "grade": "5",
        "content": "¿Cuánto es $2 + 3$?",
        "options": ["4", "5", "6", "7"],
        "correct_option": "5",
        "difficulty": 600,
        "demanda": "rutina",
        "fuente": "Icfes, Saber 5.º Matemáticas 2013, pregunta 1",
    }
    raw.update(over)
    return raw


def test_a_valid_question_passes():
    assert question_problem(_raw(), set()) is None


def test_problems_are_named():
    assert "grade" in question_problem(_raw(grade="11"), set())
    assert "iguales" in question_problem(
        _raw(options=["4", "4", "6", "7"], correct_option="4"), set()
    )
    assert "correct_option" in question_problem(_raw(correct_option="8"), set())
    assert "demanda" in question_problem(_raw(demanda="otra"), set())
    assert "img" in question_problem(_raw(image="a.webp"), set())
    assert "campos" in question_problem(_raw(extra=1), set())


def test_compose_keeps_own_items_first_and_tags_the_booklet():
    own = [{"id": "ab1", "content": "x", "difficulty": 500, "topic": "Aritmética Básica"}]
    items, problems = compose(
        "aritmetica_basica", own, [_raw(), _raw(grade="9", content="Otra")], set(), []
    )
    assert problems == []
    assert items[0] == own[0]
    assert [i["tags"] for i in items[1:]] == [["Rutina", "Saber 5.º"], ["Rutina", "Saber 9.º"]]
    assert all(i["topic"] == "Aritmética Básica" for i in items[1:])


def test_a_published_id_no_source_yields_stays_retired():
    old = {"id": saber59_id("geometria", "Vieja", ["1", "2", "3", "4"]), "content": "Vieja"}
    items, problems = compose("geometria", [old], [_raw()], set(), [old["id"]])
    assert problems == []
    assert items[-1] == {**old, "retired": True}


def test_a_published_id_that_vanished_is_a_problem():
    _items, problems = compose("geometria", [], [], set(), [ID_PREFIX + "0000000000"])
    assert problems and "no se borra" in problems[0]


def test_the_banks_carry_every_source_question():
    for course in COURSES:
        source = json.loads(
            (ROOT / "items" / "source" / "saber_5_9" / f"{course}.json").read_text("utf-8")
        )
        bank = json.loads((ROOT / "items" / "bank" / f"{course}.json").read_text("utf-8"))
        saber = [i for i in bank if i["id"].startswith(ID_PREFIX) and not i.get("retired")]
        assert len(saber) == len(source["items"])
        for item in saber:
            assert item["correct_option"] in item["options"]
            if "image_url" in item:
                assert (ROOT / item["image_url"]).is_file()

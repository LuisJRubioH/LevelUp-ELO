"""Spec 008 delivery S11 (FR-060 … FR-064): the bank of «Saber 11 — Matemáticas»."""

from __future__ import annotations

import json
from pathlib import Path

from scripts import build_saber11_bank as script
from src.domain.bank import saber11
from src.domain.bank.saber11 import COURSE_ID, compose, question_problem, saber11_id


def _question(**change) -> dict:
    question = {
        "grade": 11,
        "topic": "Estadística",
        "subtopic": "varianza, percentiles, mediana y correlación",
        "content": "La tabla muestra los datos. ¿Cuál es la mediana?",
        "options": ["$12$", "$13$", "$14{,}5$", "$15$"],
        "correct_option": "$13$",
        "difficulty": 1100,
        "competencia": "interpretacion",
        "contexto": "comunitario",
        "generico": False,
        "grupo": "estadistica_01_g02",
        "fuente": "propia",
    }
    question.update(change)
    return question


def test_spec008_s11_a_question_enters_the_bank_with_its_tags():
    bank, problems, waiting = compose([("estadistica_01.json", [_question()])], set(), [], {})
    assert problems == [] and waiting == []
    assert bank == [
        {
            "id": saber11_id(
                "Estadística",
                "La tabla muestra los datos. ¿Cuál es la mediana?",
                _question()["options"],
            ),
            "content": "La tabla muestra los datos. ¿Cuál es la mediana?",
            "difficulty": 1100,
            "topic": "Estadística",
            "subtopic": "varianza, percentiles, mediana y correlación",
            "options": ["$12$", "$13$", "$14{,}5$", "$15$"],
            "correct_option": "$13$",
            "tags": [
                "Interpretación y representación",
                "Contexto comunitario",
                "Contenido no genérico",
            ],
        }
    ]
    assert bank[0]["id"].startswith("S11-")


def test_spec008_s11_the_closed_lists_are_enforced():
    cases = {
        "grade": (_question(grade=10), "grade debe ser 11"),
        "topic": (_question(topic="Aritmética"), "topic="),
        "subtopic": (_question(subtopic="logaritmos"), "lista cerrada"),
        "generico": (_question(generico=True), "generico debe ser false"),
        "options": (_question(options=["$1$", "$2$", "$13$"], correct_option="$13$"), "4 opciones"),
        "repeated": (_question(options=["$13$", "$13$", "$1$", "$2$"]), "repetidas"),
        "correct": (_question(correct_option="$16$"), "correct_option"),
        "difficulty": (_question(difficulty=900.0), "FR-010"),
        "competencia": (_question(competencia="modelacion"), "competencia"),
        "contexto": (_question(contexto="escolar"), "contexto"),
        "fuente": (_question(fuente=" "), "fuente"),
        "control": (_question(content="Halla $\frac{1}{2}$"), "carácter de control"),
        "dollar": (_question(content="Vale $3 la unidad"), "sin pareja"),
        "image": (_question(image="estadistica_01_03.png"), "falta la imagen"),
    }
    for name, (question, words) in cases.items():
        problem = question_problem(question, set())
        assert problem and words in problem, (name, problem)
    assert question_problem(_question(image="g.png"), {"g.png"}) is None
    # every subtopic of the closed list is accepted with its own generic flag
    for topic, (generic, specific) in saber11.SUBTOPICS.items():
        for subtopic in generic + specific:
            question = _question(topic=topic, subtopic=subtopic, generico=subtopic in generic)
            assert question_problem(question, set()) is None, subtopic


def test_spec008_s11_the_id_follows_the_question_not_its_place():
    one, _, _ = compose(
        [("a_01.json", [_question(), _question(content="Otra pregunta")])], set(), [], {}
    )
    two, _, _ = compose(
        [
            ("a_01.json", [_question(content="Otra pregunta")]),
            ("b_02.json", [_question(difficulty=1300)]),
        ],
        set(),
        [],
        {},
    )
    assert {i["id"] for i in one} == {i["id"] for i in two}
    moved = saber11_id("Geometría", _question()["content"], _question()["options"])
    assert moved != one[0]["id"]  # another topic is another question (FR-011)
    _, problems, _ = compose(
        [("a_01.json", [_question(), _question(fuente="otra")])], set(), [], {}
    )
    assert problems == ["a_01.json #2: la misma pregunta que a_01.json #1"]


def test_spec008_s11_a_doubt_waits_outside_the_bank():
    bank, problems, waiting = compose(
        [("a_01.json", [_question(duda="¿la clave es C o D?", correct_option="$99$")])],
        set(),
        [],
        {},
    )
    assert bank == [] and problems == []
    assert waiting == ["a_01.json #1: ¿la clave es C o D?"]


def test_spec008_s11_a_published_question_never_leaves():
    first, _, _ = compose([("a_01.json", [_question()])], set(), [], {})
    old = first[0]
    corrected, problems, _ = compose(
        [("a_01.json", [_question(content="La tabla muestra los datos. ¿Cuál es la moda?")])],
        set(),
        [old["id"]],
        {old["id"]: old},
    )
    assert problems == []
    assert corrected[-1] == {**old, "retired": True}
    assert corrected[0]["id"] != old["id"] and "retired" not in corrected[0]
    _, problems, _ = compose([], set(), ["S11-0000000000"], {})
    assert problems and "FR-011" in problems[0]


def _sandbox(tmp_path: Path, questions: list, published: dict | None = None):
    source = tmp_path / "source"
    (source / "img").mkdir(parents=True)
    (source / "estadistica_01.json").write_text(
        json.dumps({"items": questions}, ensure_ascii=False), encoding="utf-8"
    )
    manifest = tmp_path / "id_manifest.json"
    manifest.write_text(json.dumps(published or {}), encoding="utf-8")
    return source, tmp_path / f"{COURSE_ID}.json", manifest


def test_spec008_s11_the_script_writes_and_checks_the_bank(tmp_path, monkeypatch, capsys):
    from PIL import Image

    source, bank, manifest = _sandbox(tmp_path, [_question(image="estadistica_01_01.png")])
    Image.new("RGB", (2400, 1200), "white").save(source / "img" / "estadistica_01_01.png")
    monkeypatch.setattr(script, "SOURCE", source)
    monkeypatch.setattr(script, "BANK", bank)
    monkeypatch.setattr(script, "MANIFEST", manifest)
    monkeypatch.setattr(script, "ROOT", tmp_path)
    monkeypatch.setattr(script.sys, "argv", ["build_saber11_bank.py", "--check"])
    assert script.main() == 1  # no bank yet
    monkeypatch.setattr(script.sys, "argv", ["build_saber11_bank.py"])
    assert script.main() == 0
    item = json.loads(bank.read_text(encoding="utf-8"))[0]
    webp = tmp_path / item["image_url"]
    assert item["image_url"].startswith("items/assets/saber11/") and webp.suffix == ".webp"
    with Image.open(webp) as picture:
        assert max(picture.size) == 1600
    monkeypatch.setattr(script.sys, "argv", ["build_saber11_bank.py", "--check"])
    assert script.main() == 0
    bank.write_text(bank.read_text(encoding="utf-8").replace("1100", "1200"), encoding="utf-8")
    assert script.main() == 1
    assert "no es la salida del generador" in capsys.readouterr().out


def test_spec008_s11_nothing_to_build_is_not_an_error(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    manifest = tmp_path / "id_manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    assert script.build(source, tmp_path / "bank.json", manifest) == (None, [], [])


def test_spec008_s11_the_committed_bank_is_the_generators_output():
    text, problems, _ = script.build()
    assert problems == []
    if text is not None:
        assert script.BANK.read_text(encoding="utf-8") == text


def test_spec008_s11_the_catalogue_names_the_course_once_it_has_a_bank():
    from src.domain.bank.catalogue import COURSES

    assert script.BANK.is_file() and json.loads(script.BANK.read_text(encoding="utf-8"))
    assert COURSES[COURSE_ID] == ("Colegio", "Saber 11 — Matemáticas")
    assert saber11.COURSE_NAME == COURSES[COURSE_ID][1]

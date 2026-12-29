"""Spec 008 delivery PC (FR-071 … FR-074): the 11.° course «Precálculo y cálculo»."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts import build_precalculo_bank as script
from src.domain.bank.mapa_10_11 import PRECALCULO_TOPICS, map_problem
from src.domain.bank.option_order import shown_order
from src.domain.bank.pensamiento import VARIACIONAL, pensamiento_of
from src.domain.bank.precalculo import (
    COURSE_ID,
    COURSE_NAME,
    DECISIONS,
    compose,
    copy_id,
    new_id,
    new_question_problem,
)

ROOT = Path(__file__).resolve().parents[3]


def _source(ident="q1", **change) -> dict:
    item = {
        "id": ident,
        "content": f"Deriva $x^2$ ({ident})",
        "difficulty": 1100,
        "topic": "Cálculo Diferencial",
        "options": ["$2x$", "$x$", "$2$", "$x^2$"],
        "correct_option": "$2x$",
    }
    item.update(change)
    return item


def _row(ident="q1", grado="11", tema="La derivada", subtema="reglas de derivación") -> dict:
    return {
        "id": ident,
        "banco": "calculo_diferencial",
        "grado": grado,
        "nivel": "N4",
        "tema": tema,
        "subtema": subtema,
        "duda": None,
    }


def _question(**change) -> dict:
    question = {
        "grade": 11,
        "nivel": "N1",
        "topic": "Números reales y desigualdades",
        "subtopic": "intervalos",
        "content": "Sean $A=[1,\\infty)$ y $B=(-\\infty,7)$. ¿Cuál es $A\\cap B$?",
        "options": ["$[7,1)$", "$[1,7)$", "$(1,7]$", "$(-\\infty,\\infty)$"],
        "correct_option": "$[1,7)$",
        "difficulty": 950,
        "demanda": "rutina",
        "distractores": {"$[7,1)$": "a", "$(1,7]$": "b", "$(-\\infty,\\infty)$": "c"},
        "solucion": "x ≥ 1 y x < 7.",
        "fuente": "propia",
    }
    question.update(change)
    return question


def _compose(sources=(), rows=(), batches=(), images=(), published=(), previous=None):
    return compose(
        list(sources), list(rows), list(batches), set(images), list(published), previous or {}
    )


def test_spec008_pc_an_assigned_item_is_copied_with_its_topic():
    """FR-072, US12-AS1: an item of `calculo_diferencial` assigned to 11.° is copied as
    `PC11-<id>` with the statement, answer and difficulty of its source and the assigned topic
    and subtopic; a university item is not; the source is not touched."""
    sources = [_source("q1"), _source("q2", retired=True), _source("q3"), _source("q4")]
    before = json.dumps(sources)
    rows = [_row("q1"), _row("q2"), _row("q3", grado="universidad", tema=None, subtema=None)]
    bank, problems, waiting = _compose(sources, rows)
    assert problems == [] and waiting == []
    assert bank == [
        {
            "id": "PC11-q1",
            "content": "Deriva $x^2$ (q1)",
            "difficulty": 1100,
            "topic": "La derivada",
            "subtopic": "reglas de derivación",
            "options": ["$2x$", "$x$", "$2$", "$x^2$"],
            "correct_option": "$2x$",
        },
        {**bank[0], "id": "PC11-q2", "content": "Deriva $x^2$ (q2)", "retired": True},
    ]
    assert json.dumps(sources) == before


def test_spec008_pc_the_planners_decisions_win_over_the_assignment():
    """FR-072: the two doubts of encargo 01 the planner changed (REVISION_ENTREGA_1)."""
    rows = [_row(i, tema="Límites y continuidad", subtema="cálculo de límites") for i in DECISIONS]
    bank, problems, _ = _compose([_source(i) for i in DECISIONS], rows)
    assert problems == []
    assert {i["id"]: (i["topic"], i["subtopic"]) for i in bank} == {
        "PC11-q29": ("La derivada", "definición y recta tangente"),
        "PC11-q86": ("Límites y continuidad", "continuidad"),
    }


def test_spec008_pc_an_assignment_off_the_map_or_without_its_item_is_a_problem():
    """FR-072, FR-073: an assigned topic off the 11.° map, or an assigned id the source does not
    have, stops the build."""
    rows = [_row("q1", subtema="logaritmos"), _row("q9")]
    _, problems, _ = _compose([_source("q1")], rows)
    assert any("q1" in p and "lista cerrada" in p for p in problems)
    assert any("q9" in p and "no está en calculo_diferencial" in p for p in problems)


def test_spec008_pc_a_new_question_enters_with_its_demand():
    """FR-072, US12-AS2: a new 11.° question enters with a content-hash id, the bank's fields and
    its demand as a tag; the solution, the distractors and the source stay in the source; a 10.°
    question is not this course's."""
    other = _question(grade=10, topic="Triángulos oblicuángulos", subtopic="ley del seno")
    bank, problems, waiting = _compose(batches=[("reales_01.json", [_question(), other])])
    assert problems == [] and waiting == []
    question = _question()
    item_id = new_id(question["topic"], question["content"], question["options"])
    assert bank == [
        {
            "id": item_id,
            "content": question["content"],
            "difficulty": 950,
            "topic": "Números reales y desigualdades",
            "subtopic": "intervalos",
            # The id hashes the source order; the bank shows a fixed shuffle of it.
            "options": shown_order(item_id, question["options"]),
            "correct_option": "$[1,7)$",
            "tags": ["Rutina"],
        }
    ]
    assert bank[0]["id"].startswith("PC11-") and len(bank[0]["id"]) == len("PC11-") + 10


def test_spec008_pc_the_id_follows_the_question_not_its_place():
    """FR-072: the same topic, statement and options give the same id in any file or position,
    spaces aside; another topic is another question."""
    question = _question()
    spaced = _question(content="  " + question["content"].replace(" ", "  ") + " ")
    assert new_id(question["topic"], question["content"], question["options"]) == new_id(
        question["topic"], spaced["content"].strip(), question["options"]
    )
    assert new_id("Funciones", question["content"], question["options"]) != new_id(
        question["topic"], question["content"], question["options"]
    )
    _, problems, _ = _compose(batches=[("a.json", [question]), ("b.json", [spaced])])
    assert problems == ["b.json #1: la misma pregunta que a.json #1"]


def test_spec008_pc_a_new_question_is_checked():
    """FR-072, FR-073: what keeps a new question out of the bank."""
    cases = {
        "field": (_question(nota="x"), "campos que no van"),
        "topic": (_question(topic="Trigonometría"), "mapa de 11.°"),
        "subtopic": (_question(subtopic="logaritmos"), "lista cerrada"),
        "options": (_question(options=["$[1,7)$", "$1$", "$2$"]), "cuatro textos"),
        "repeated": (_question(options=["$[1,7)$", "$[1,7)$", "$1$", "$2$"]), "dos opciones"),
        "correct": (_question(correct_option="$[1,8)$"), "correct_option"),
        "difficulty": (_question(difficulty=950.0), "FR-010"),
        "demanda": (_question(demanda="calculo"), "demanda"),
        "image": (_question(image="reales_01_01.png"), "nuevos/img"),
        "retired": (_question(retired=False), "retired"),
    }
    for name, (question, words) in cases.items():
        problem = new_question_problem(question, set())
        assert problem and words in problem, (name, problem)
    assert new_question_problem(_question(image="r.png"), {"r.png"}) is None
    for topic, subtopics in PRECALCULO_TOPICS.items():
        for subtopic in subtopics:
            assert new_question_problem(_question(topic=topic, subtopic=subtopic), set()) is None


def test_spec008_pc_a_doubt_waits_outside_the_bank():
    """FR-072: a question carrying `duda` is listed and left out."""
    bank, problems, waiting = _compose(batches=[("reales_02.json", [_question(duda="¿clave?")])])
    assert bank == [] and problems == []
    assert waiting == ["reales_02.json #1: ¿clave?"]


def test_spec008_pc_a_published_item_never_leaves():
    """FR-072 (FR-011): a published id no source yields any more stays, retired, as it was; one
    that is neither yielded nor in the bank is a problem."""
    old = {**_source("x"), "id": "PC11-x", "topic": "Funciones", "subtopic": "dominio y rango"}
    bank, problems, _ = _compose(published=["PC11-x"], previous={"PC11-x": old})
    assert problems == [] and bank == [{**old, "retired": True}]
    _, problems, _ = _compose(published=["PC11-y"])
    assert problems and "PC11-y" in problems[0] and "FR-011" in problems[0]


def _sandbox(tmp_path, questions, image=None):
    new = tmp_path / "nuevos"
    (new / "img").mkdir(parents=True)
    (new / "reales_01.json").write_text(json.dumps({"items": questions}), encoding="utf-8")
    if image:
        from PIL import Image

        Image.new("RGB", (2400, 1200), "white").save(new / "img" / image)
    assignment = tmp_path / "asignacion.json"
    assignment.write_text(json.dumps([_row("q1")]), encoding="utf-8")
    source_bank = tmp_path / "calculo_diferencial.json"
    source_bank.write_text(json.dumps([_source("q1")]), encoding="utf-8")
    manifest = tmp_path / "id_manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    return new, assignment, source_bank, tmp_path / f"{COURSE_ID}.json", manifest


def test_spec008_pc_the_script_writes_and_checks_the_bank(tmp_path, monkeypatch, capsys):
    """FR-072: the script writes the bank and each image as WebP; `--check` fails until the bank
    is, byte for byte, its output."""
    pytest.importorskip("PIL")
    from PIL import Image

    paths = _sandbox(tmp_path, [_question(image="reales_01_01.png")], image="reales_01_01.png")
    new, assignment, source_bank, bank, manifest = paths
    demand = tmp_path / "demanda_existentes.json"
    demand.write_text(
        json.dumps([{"id": "PC11-q1", "banco": COURSE_ID, "demanda": "rutina", "duda": None}]),
        encoding="utf-8",
    )
    for name, value in {
        "NEW": new,
        "ASSIGNMENT": assignment,
        "DEMAND": demand,
        "SOURCE_BANK": source_bank,
        "BANK": bank,
        "MANIFEST": manifest,
        "ROOT": tmp_path,
    }.items():
        monkeypatch.setattr(script, name, value)
    monkeypatch.setattr(script.sys, "argv", ["build_precalculo_bank.py", "--check"])
    assert script.main() == 1  # no bank yet
    monkeypatch.setattr(script.sys, "argv", ["build_precalculo_bank.py"])
    assert script.main() == 0
    items = json.loads(bank.read_text(encoding="utf-8"))
    assert [i["id"] for i in items][0] == "PC11-q1" and len(items) == 2
    assert items[0]["tags"] == ["Rutina"]
    webp = tmp_path / items[1]["image_url"]
    assert items[1]["image_url"].startswith("items/assets/precalculo/") and webp.suffix == ".webp"
    with Image.open(webp) as picture:
        assert max(picture.size) == 1600
    monkeypatch.setattr(script.sys, "argv", ["build_precalculo_bank.py", "--check"])
    assert script.main() == 0
    bank.write_text(bank.read_text(encoding="utf-8").replace("950", "960"), encoding="utf-8")
    assert script.main() == 1
    assert "no es la salida del generador" in capsys.readouterr().out


def test_spec008_pc_the_committed_bank_is_the_generators_output():
    """FR-072: the committed bank is the generator's output, and the manifest binds each of its
    ids to the course and its topic."""
    text, problems, _ = script.build()
    assert problems == []
    assert script.BANK.read_text(encoding="utf-8") == text
    manifest = json.loads((ROOT / "items" / "id_manifest.json").read_text(encoding="utf-8"))
    for item in json.loads(text):
        assert manifest[item["id"]][:2] == [COURSE_ID, item["topic"]], item["id"]


def test_spec008_pc_the_course_is_in_the_catalogue_and_calculo_stays():
    """FR-071, US12-AS1: «Precálculo y cálculo» is a Colegio course; `calculo_diferencial` keeps
    its 120 items, its topic and its block."""
    from src.domain.bank.catalogue import COURSES

    assert (
        COURSES[COURSE_ID] == ("Colegio", "Precálculo y cálculo")
        and COURSE_NAME == "Precálculo y cálculo"
    )
    assert COURSES["calculo_diferencial"][0] == "Universidad"
    calculo = json.loads((ROOT / "items/bank/calculo_diferencial.json").read_text(encoding="utf-8"))
    assert len(calculo) == 120 and {i["topic"] for i in calculo} == {"Cálculo Diferencial"}


def test_spec008_pc_every_item_of_the_course_is_on_the_map():
    """FR-073: every item of the course is on the 11.° map's closed lists, and every topic has
    the five items a rating needs (FR-043)."""
    bank = json.loads(script.BANK.read_text(encoding="utf-8"))
    for item in bank:
        reserved = item.get("reserved") is True  # spec 008 DE: entry topics
        problem = map_problem(item["topic"], item.get("subtopic"), COURSE_ID, reserved)
        assert problem is None, item["id"]
    for topic in PRECALCULO_TOPICS:
        assert sum(1 for i in bank if i["topic"] == topic and not i.get("retired")) >= 5, topic
    assert map_problem("Cálculo Diferencial", None, COURSE_ID)


def test_spec008_pc_the_report_reads_each_topic():
    """FR-074: the institutions' report reads each topic of the 11.° map as a thinking."""
    assert {topic: pensamiento_of(topic) for topic in PRECALCULO_TOPICS} == {
        topic: VARIACIONAL for topic in PRECALCULO_TOPICS
    }


def test_spec008_rc_rate_of_change_reaches_the_maps_goals_in_11():
    """FR-082, US16-AS1: «tasa media e instantánea» (C11.D1) and «gráfica a partir de la derivada»
    (C11.P2) reach the content map's goals: each its live items, at least two of difficulty
    ≥ 1100, and at most half of its new questions routine."""
    bank = json.loads(script.BANK.read_text(encoding="utf-8"))
    goals = {"tasa media e instantánea": 8, "gráfica a partir de la derivada": 7}
    for subtopic, goal in goals.items():
        live = [i for i in bank if i.get("subtopic") == subtopic and not i.get("retired")]
        assert len(live) >= goal, subtopic
        assert sum(1 for i in live if i["difficulty"] >= 1100) >= 2, subtopic
        new = [i for i in live if i.get("tags") and i["id"].startswith("PC11-")]
        assert new, subtopic
        assert sum(1 for i in new if i["tags"] == ["Rutina"]) * 2 <= len(new), subtopic


def test_spec008_el_exponential_and_sequences_reach_the_maps_goals():
    """FR-083, US17-AS1: «exponencial y logarítmica» (C11.F5) and «sucesiones y aproximación»
    (C11.L1), empty before, reach the content map's goals: each its live items, at least three of
    difficulty ≥ 1100, every one with a demand tag and at most half of them routine."""
    bank = json.loads(script.BANK.read_text(encoding="utf-8"))
    goals = {"exponencial y logarítmica": 6, "sucesiones y aproximación": 6}
    for subtopic, goal in goals.items():
        live = [i for i in bank if i.get("subtopic") == subtopic and not i.get("retired")]
        assert len(live) >= goal, subtopic
        assert sum(1 for i in live if i["difficulty"] >= 1100) >= 3, subtopic
        assert all(i["id"].startswith("PC11-") and len(i["tags"]) == 1 for i in live), subtopic
        assert sum(1 for i in live if i["tags"] == ["Rutina"]) * 2 <= len(live), subtopic


def test_spec008_pe_polar_and_error_reach_the_maps_goals():
    """FR-084, US18-AS1: «coordenadas polares» (C11.F6) and «error y precisión» (C11.L2), empty
    before, reach the content map's goals with at least three items of difficulty ≥ 1100, every
    one with a demand tag and at most half routine; and every inherited subtopic of «Funciones»
    and «Límites y continuidad» now holds at least one live item of difficulty ≥ 1100."""
    bank = json.loads(script.BANK.read_text(encoding="utf-8"))
    goals = {"coordenadas polares": 6, "error y precisión": 6}
    for subtopic, goal in goals.items():
        live = [i for i in bank if i.get("subtopic") == subtopic and not i.get("retired")]
        assert len(live) >= goal, subtopic
        assert sum(1 for i in live if i["difficulty"] >= 1100) >= 3, subtopic
        assert all(i["id"].startswith("PC11-") and len(i["tags"]) == 1 for i in live), subtopic
        assert sum(1 for i in live if i["tags"] == ["Rutina"]) * 2 <= len(live), subtopic
    inherited = (
        "dominio y rango", "clasificación y propiedades", "transformaciones de gráficas",
        "composición e inversa", "cálculo de límites", "límites al infinito y asíntotas",
        "continuidad",
    )  # fmt: skip
    for subtopic in inherited:
        live = [i for i in bank if i.get("subtopic") == subtopic and not i.get("retired")]
        assert any(i["difficulty"] >= 1100 for i in live), subtopic


def test_spec008_cx_calculus_extras_are_in_the_bank_and_the_cards():
    """FR-134, US30-AS1: the 26 approved extras of 11.° (one-sided and trigonometric limits,
    implicit and higher-order derivatives, spherical coordinates) are live in the bank with their
    demand tag, and the four cards they practise explain each of them."""
    bank = {i["id"]: i for i in json.loads(script.BANK.read_text(encoding="utf-8"))}
    source = ROOT / "items" / "source" / "mapa_10_11" / "nuevos" / "calculo_extras_01.json"
    extras = json.loads(source.read_text(encoding="utf-8"))["items"]
    assert len(extras) == 26
    for raw in extras:
        item = bank.get(new_id(raw["topic"], raw["content"], raw["options"]))
        assert item is not None and not item.get("retired"), raw["content"]
        assert item["subtopic"] == raw["subtopic"] and len(item["tags"]) == 1
    cards = ROOT / "Implementacion" / "fichas_10_11"
    explained = {
        "C11.L3_calculo_de_limites.md": ("Límites laterales", "Límites trigonométricos"),
        "C11.D3_reglas_de_derivacion.md": ("Derivadas de orden superior",),
        "C11.D4_regla_de_la_cadena.md": ("Derivación implícita",),
        "C11.F6_coordenadas_polares.md": (r"x=\rho\operatorname{sen}\varphi\cos\theta",),
    }
    for name, phrases in explained.items():
        text = (cards / name).read_text(encoding="utf-8")
        assert all(phrase in text for phrase in phrases), name

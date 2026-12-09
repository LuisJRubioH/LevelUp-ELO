"""Spec 008 delivery OP (FR-079 … FR-081): the olympiad's practice questions (encargo 04) enter
the olympiad course of their grade."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

from scripts import build_olympiad_bank as script
from src.domain.bank.olympiad import compose
from src.domain.bank.olympiad_practice import (
    PRACTICE_TOPICS,
    practice_file,
    practice_id,
    practice_items,
)
from src.domain.bank.pensamiento import (
    ALEATORIO,
    ESPACIAL,
    LOGICO,
    NUMERICO,
    VARIACIONAL,
    pensamiento_of,
)

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "items" / "source" / "olimpiada_semillero"


def _question(**change) -> dict:
    question = {
        "grade": 10,
        "topic": "Teoría de números",
        "subtopic": "residuos y congruencias",
        "content": "¿Cuál es la última cifra de $7^{2027}$?",
        "options": ["$1$", "$3$", "$7$", "$9$"],
        "correct_option": "$3$",
        "difficulty": 1350,
        "distractores": {"$1$": "a", "$7$": "b", "$9$": "c"},
        "solucion": "El ciclo es 7, 9, 3, 1 y 2027 deja residuo 3.",
        "fuente": "propia",
    }
    question.update(change)
    return question


def _source(ident="trig1") -> dict:
    return {
        "id": ident,
        "content": f"Pregunta {ident}",
        "difficulty": 900,
        "topic": "Triángulo rectángulo",
        "options": ["a", "b"],
        "correct_option": "a",
    }


def test_spec008_op_a_practice_question_enters_its_grades_olympiad():
    """FR-079, US15-AS1: a question of a 10.° batch enters `olimpiada_10` after the copies, with id
    `OLI10-PR-…`, its statement, answer, difficulty, topic and subtopic, not reserved, without its
    solution or named errors; an 11.° batch is left for Olimpiada 11.°."""
    batches = [
        ("olimpiada_10_teoria_numeros_01", [_question(image="olimpiada_10_teoria_numeros_01_01.png")]),
        ("olimpiada_11_logica_01", [_question(grade=11, topic="Lógica y razonamiento",
                                              subtopic="invariantes", content="Otra")]),
    ]  # fmt: skip
    practice, problems, waiting = practice_items(
        "10", batches, {"olimpiada_10_teoria_numeros_01_01.png"}
    )
    bank, found = compose("10", [[_source()]], [], [], {}, practice, {})

    assert problems == waiting == found == []
    assert [item["id"] for item in bank][0] == "OLI10-trig1"
    item = bank[1]
    assert item == {
        "id": practice_id(
            "10", "Teoría de números", _question()["content"], _question()["options"]
        ),
        "content": "¿Cuál es la última cifra de $7^{2027}$?",
        "difficulty": 1350,
        "topic": "Teoría de números",
        "subtopic": "residuos y congruencias",
        "options": ["$1$", "$3$", "$7$", "$9$"],
        "correct_option": "$3$",
        "image_url": "items/assets/olimpiada/olimpiada_10_teoria_numeros_01_01.webp",
    }
    assert item["id"].startswith("OLI10-PR-")
    assert len(bank) == 2
    eleven, _, _ = practice_items("11", batches, set())
    assert [i["id"][:9] for i in eleven] == ["OLI11-PR-"]


def test_spec008_op_the_id_follows_the_question_not_its_place():
    """FR-079: reordering or splitting batches keeps every id; another topic or grade is
    another id."""
    one = _question(content="Uno")
    two = _question(content="Dos", subtopic="MCD y MCM")
    together, _, _ = practice_items("10", [("olimpiada_10_teoria_numeros_01", [one, two])], set())
    split, _, _ = practice_items(
        "10",
        [("olimpiada_10_teoria_numeros_02", [one]), ("olimpiada_10_teoria_numeros_01", [two])],
        set(),
    )

    assert {i["id"] for i in together} == {i["id"] for i in split}
    options = one["options"]
    assert practice_id("10", "Teoría de números", "Uno", options) != practice_id(
        "10", "Geometría", "Uno", options
    )
    assert practice_id("10", "Geometría", "Uno", options) != practice_id(
        "11", "Geometría", "Uno", options
    )


@pytest.mark.parametrize(
    "change, reason",
    [
        ({"nivel": "N4"}, "campos que no van"),
        ({"grade": 11}, "en este archivo va 10"),
        ({"topic": "Geometría"}, "en este archivo va 'Teoría de números'"),
        ({"subtopic": "congruencias"}, "no es de la lista"),
        ({"options": ["$1$", "$3$", "$7$"]}, "cuatro textos"),
        ({"options": ["$1$", "$3$", "$3$", "$9$"]}, "dos opciones iguales"),
        ({"correct_option": "$5$"}, "no coincide"),
        ({"difficulty": 900.0}, "entero"),
        ({"image": "falta.png"}, "no está en olimpiada_semillero/img/"),
        ({"retired": False}, "retired solo puede ser true"),
    ],
)
def test_spec008_op_a_practice_question_is_checked(change, reason):
    """FR-079, FR-080: an unknown field, another grade or topic, a subtopic off the closed list,
    not four distinct options, an answer that is not one of them, a difficulty that breaks FR-010,
    an unknown image or a non-true `retired` is refused, naming the file and position."""
    _, problems, _ = practice_items(
        "10", [("olimpiada_10_teoria_numeros_01", [_question(), _question(content="x", **change)])],
        set(),
    )  # fmt: skip

    assert len(problems) == 1
    assert problems[0].startswith("olimpiada_10_teoria_numeros_01 #2: ")
    assert reason in problems[0]


def test_spec008_op_a_repeated_question_or_a_bad_file_name_is_a_problem():
    """FR-079: the same question twice, even across files, and a file not named like a batch."""
    _, problems, _ = practice_items(
        "10",
        [
            ("olimpiada_10_teoria_numeros_01", [_question()]),
            ("olimpiada_10_teoria_numeros_02", [_question()]),
            ("olimpiada_10_aritmetica_01", [_question(content="otra")]),
        ],
        set(),
    )

    assert any("la misma pregunta que olimpiada_10_teoria_numeros_01 #1" in p for p in problems)
    assert any(p.startswith("olimpiada_10_aritmetica_01: el nombre") for p in problems)
    assert practice_file("olimpiada_11_conteo_probabilidad_03") == ("11", "conteo_probabilidad")
    assert practice_file("olimpiada_9_logica_01") is None


def test_spec008_op_a_doubt_waits_outside_the_bank():
    """FR-079: a question with a non-empty `duda` is listed and left out, even if malformed; an
    empty one does not hold it."""
    practice, problems, waiting = practice_items(
        "10",
        [
            (
                "olimpiada_10_teoria_numeros_01",
                [_question(duda="¿la clave es 3?", options=[]), _question(content="b", duda="")],
            )
        ],
        set(),
    )

    assert problems == []
    assert waiting == ["olimpiada_10_teoria_numeros_01 #1: ¿la clave es 3?"]
    assert [i["content"] for i in practice] == ["b"]


def test_spec008_op_a_published_practice_item_never_leaves():
    """FR-081: a published practice id no batch yields stays, retired, as the bank last held it;
    one the bank does not hold either is a problem."""
    old = {"id": "OLI10-PR-0123456789", "content": "vieja", "difficulty": 1200,
           "topic": "Geometría", "subtopic": "semejanza y Tales",
           "options": ["a", "b", "c", "d"], "correct_option": "a"}  # fmt: skip

    bank, problems = compose("10", [], [], [old["id"]], {}, [], {old["id"]: old})
    assert problems == []
    assert bank == [{**old, "retired": True}]

    bank, problems = compose("10", [], [], [old["id"]], {}, [], {})
    assert bank == []
    assert len(problems) == 1 and problems[0].startswith("OLI10-PR-0123456789: ya está")


def test_spec008_op_the_script_writes_the_images_and_checks_them(tmp_path):
    """FR-079: the generator reads the batches, writes each image as WebP under
    `items/assets/olimpiada/`, and `--check` names an image it is missing."""
    pytest.importorskip("PIL")
    from PIL import Image

    practice = tmp_path / "olimpiada_semillero"
    (practice / "img").mkdir(parents=True)
    Image.new("RGB", (2400, 1200), "white").save(practice / "img" / "f_01.png")
    batch = {"items": [_question(image="f_01.png"), _question(content="b", duda="¿?")]}
    (practice / "olimpiada_10_teoria_numeros_01.json").write_text(
        json.dumps(batch), encoding="utf-8"
    )

    texts, problems, waiting = script.build(practice_dir=practice)
    assert problems == []
    assert waiting == ["[olimpiada_10] olimpiada_10_teoria_numeros_01 #2: ¿?"]
    ten = [i for i in json.loads(texts["olimpiada_10"]) if "-PR-" in i["id"]]
    assert [i["image_url"] for i in ten if not i.get("retired")] == [
        "items/assets/olimpiada/f_01.webp"
    ]
    # the committed batch is absent here: its published ids stay, retired (FR-081)
    assert sum(1 for i in ten if i.get("retired")) == len(_committed_practice("10"))
    eleven = [i for i in json.loads(texts["olimpiada_11"]) if "-PR-" in i["id"]]
    assert all(i.get("retired") for i in eleven)
    assert len(eleven) == len(_committed_practice("11"))

    assert script.missing_images(texts, root=tmp_path) == ["items/assets/olimpiada/f_01.webp"]
    assert script.write_images(texts, practice_dir=practice, root=tmp_path) == 1
    assert script.missing_images(texts, root=tmp_path) == []
    with Image.open(tmp_path / "items/assets/olimpiada/f_01.webp") as picture:
        assert picture.format == "WEBP" and max(picture.size) == 1600


def _committed_practice(grade: str) -> list[dict]:
    return [i for i in _committed(grade) if i["id"].startswith(f"OLI{grade}-PR-")]


def _committed(grade: str) -> list[dict]:
    path = ROOT / "items" / "bank" / "semillero" / f"olimpiada_{grade}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_spec008_op_the_committed_banks_hold_every_reviewed_question():
    """FR-079, FR-080, US15-AS1: the committed olympiad banks hold exactly the batches' questions
    of their grade, none reserved, each on the closed lists; each topic written so far reaches its
    quota with every subtopic covered — 25 questions and every subtopic at least three times, or for
    «Lógica y razonamiento» 15 and twice (encargo 04)."""
    batches, images = script._batches(SOURCE)
    for grade in ("10", "11"):
        practice, problems, _ = practice_items(grade, batches, images)
        assert problems == []
        held = _committed_practice(grade)
        assert [i for i in held if not i.get("retired")] == practice
        lists = dict(PRACTICE_TOPICS.values())
        assert all(i["subtopic"] in lists[i["topic"]] for i in held)
        assert not any(i.get("reserved") for i in held)

    goals = {
        ("10", "teoria_numeros"): (25, 3),
        ("10", "conteo_probabilidad"): (25, 3),
        ("10", "geometria"): (25, 3),
        ("10", "algebra_funciones"): (25, 3),
        ("10", "logica"): (15, 2),
        ("11", "teoria_numeros"): (25, 3),
        ("11", "conteo_probabilidad"): (25, 3),
        ("11", "geometria"): (25, 3),
        ("11", "algebra_funciones"): (25, 3),
    }
    for (grade, slug), (quota, least) in goals.items():
        topic, subtopics = PRACTICE_TOPICS[slug]
        held = [i for i in _committed(grade) if i.get("topic") == topic]
        counts = Counter(i["subtopic"] for i in held)
        assert len(held) >= quota, topic
        assert set(counts) == set(subtopics), topic
        assert min(counts.values()) >= least, topic


def test_spec008_op_the_report_reads_each_practice_topic():
    """FR-080: the institutions' report reads each practice topic as a thinking."""
    assert {topic: pensamiento_of(topic) for topic, _ in PRACTICE_TOPICS.values()} == {
        "Teoría de números": NUMERICO,
        "Conteo y probabilidad": ALEATORIO,
        "Geometría": ESPACIAL,
        "Álgebra y funciones": VARIACIONAL,
        "Lógica y razonamiento": LOGICO,
    }

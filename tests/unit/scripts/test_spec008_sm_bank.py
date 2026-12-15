"""Spec 008 delivery SM (FR-098 … FR-101): the new questions of the Semillero courses of 10.° and
11.°, their generator and their goals."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from scripts import build_semillero_bank as script
from src.domain.bank.semillero_10_11 import (
    BORROWED,
    MIN_PER_TOPIC,
    TOPICS,
    borrowed_id,
    borrowed_items,
    borrowed_source,
    compose,
    goal_problems,
    new_id,
    question_problem,
    source_course,
)

ROOT = Path(__file__).resolve().parents[3]
COURSE = "algebra_semillero_10"


def _hand(ident="as_10_01", **change) -> dict:
    item = {
        "id": ident,
        "content": f"Sabiendo que $x+1=3$, ¿cuánto vale $x$? ({ident})",
        "difficulty": 1250,
        "topic": "Completar cuadrados",
        "options": ["2", "3", "4", "1"],
        "correct_option": "2",
        "tags": ["[Enfoque: Hacer]"],
        "image_url": "",
    }
    item.update(change)
    return item


def _question(**change) -> dict:
    question = {
        "topic": "Ecuaciones y sistemas",
        "subtopic": "sistemas de ecuaciones",
        "content": "Si $x+y=5$ y $x-y=1$, ¿cuánto vale $x$?",
        "options": ["$3$", "$2$", "$5$", "$4$"],
        "correct_option": "$3$",
        "difficulty": 800,
        "demanda": "rutina",
        "distractores": {"$2$": "da y", "$5$": "da la suma", "$4$": "suma sin dividir"},
        "solucion": "Sumando las ecuaciones, 2x = 6 y x = 3; luego y = 2.",
        "fuente": "propia",
    }
    question.update(change)
    return question


def _norm(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[\s$]+", "", plain.lower())


def _sources() -> dict[str, list[dict]]:
    batches, problems = script.read_sources(script.SOURCE)
    assert problems == []
    return {c: [q for _n, qs in b for q in qs] for c, b in batches.items()}


def test_spec008_sm_hand_items_first_then_the_new_questions():
    """FR-099, US22-AS1: the hand-written items stay first, as written; each new question follows
    as `SEM<g>-<hash>` with its topic, subtopic and demand tag, without its solution."""
    hand = [_hand("as_10_01"), _hand("as_10_02", retired=True)]
    bank, problems, waiting = compose(
        COURSE, hand, [("algebra_semillero_10_01.json", [_question()])], []
    )
    assert problems == [] and waiting == []
    assert bank[:2] == hand
    new = bank[2]
    q = _question()
    assert new["id"] == new_id(COURSE, q["topic"], q["content"], q["options"])
    assert new["id"].startswith("SEM10-")
    assert new["topic"] == "Ecuaciones y sistemas" and new["subtopic"] == "sistemas de ecuaciones"
    assert new["tags"] == ["Rutina"]
    assert not {"solucion", "distractores", "fuente", "demanda"} & set(new)
    # the same question in another file or position keeps its id
    again, _, _ = compose(COURSE, hand, [("algebra_semillero_10_02.json", [{}, _question()])], [])
    assert again[2]["id"] == new["id"]


def test_spec008_sm_a_question_off_the_lists_or_the_template_is_refused():
    """FR-098: the closed lists, the four options, the three named errors, the solution; a
    question with a doubt waits outside the bank; a source file outside the name rule is not read.
    """
    cases = {
        "tema": _question(topic="Geometría"),
        "subtema": _question(subtopic="desigualdades y optimización"),
        "opciones": _question(options=["$3$", "$2$", "$5$"]),
        "clave": _question(correct_option="$7$"),
        "dificultad": _question(difficulty=900.0),
        "demanda": _question(demanda="memoria"),
        "distractores": _question(distractores={"$2$": "a", "$5$": "b"}),
        "errores iguales": _question(distractores={"$2$": "a", "$5$": "a", "$4$": "b"}),
        "solución": _question(solucion="x = 3"),
        "campo": _question(grade=10),
    }
    for name, raw in cases.items():
        assert question_problem(COURSE, raw), name
    assert question_problem(COURSE, _question()) is None
    _, _, waiting = compose(
        COURSE, [], [("algebra_semillero_10_01.json", [_question(duda="¿?")])], []
    )
    assert len(waiting) == 1
    assert source_course("algebra_semillero_10_01.json") == COURSE
    assert source_course("algebra_semillero_9_01.json") is None
    assert source_course("algebra_semillero_10.json") is None


def test_spec008_sm_a_published_question_never_leaves_the_bank():
    """FR-099 (FR-011): a published SEM id no source yields any more stays, retired, as it was; one
    the bank does not hold either is a problem."""
    first, _, _ = compose(COURSE, [], [("algebra_semillero_10_01.json", [_question()])], [])
    ident = first[0]["id"]
    bank, problems, _ = compose(COURSE, first, [], [ident])
    assert problems == [] and bank == [{**first[0], "retired": True}]
    _, problems, _ = compose(COURSE, [], [], [ident])
    assert problems and "FR-011" in problems[0]


def test_spec008_sm_the_committed_banks_are_the_generators_output():
    """FR-099: every Semillero bank of 10.° and 11.° is, byte for byte, what the generator writes."""
    texts, problems, waiting, _goals = script.build()
    assert problems == [] and waiting == []
    assert set(texts) == set(TOPICS)
    for course, text in texts.items():
        assert (script.BANKS / f"{course}.json").read_text(encoding="utf-8") == text, course


def test_spec008_sm_each_course_reaches_its_goals():
    """FR-100, US22-AS1: each of the twelve courses has at least 12 new questions — every
    difficulty band at least a fifth, interpretation and argumentation at least 20 %, modelling at
    least 10 %, at most half routine — and each new topic at least five live items."""
    sources = _sources()
    for course in TOPICS:
        assert goal_problems(course, sources[course]) == [], course
        bank = json.loads((script.BANKS / f"{course}.json").read_text(encoding="utf-8"))
        live = [i for i in bank if not i.get("retired")]
        assert len(live) >= 13, course
        for topic in TOPICS[course]:
            assert sum(i["topic"] == topic for i in live) >= MIN_PER_TOPIC, (course, topic)


def test_spec008_sm_no_new_question_repeats_one_already_written():
    """FR-101: no new question repeats a statement of any bank or source — the olympiad's own
    practice questions (encargo 04) included — nor another new question."""
    ours = [_norm(q["content"]) for qs in _sources().values() for q in qs]
    assert len(ours) == len(set(ours))
    others: set[str] = set()
    for path in [*(ROOT / "items" / "bank").glob("*.json"), *script.BANKS.glob("*.json")]:
        for item in json.loads(path.read_text(encoding="utf-8")):
            if not str(item["id"]).startswith(("SEM", "OLI10-SEM", "OLI11-SEM")):
                others.add(_norm(item["content"]))
    for path in (ROOT / "items" / "source").rglob("*.json"):
        if script.SOURCE in path.parents:
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        questions = data.get("items", []) if isinstance(data, dict) else data
        for q in questions if isinstance(questions, list) else []:
            if isinstance(q, dict) and isinstance(q.get("content"), str):
                others.add(_norm(q["content"]))
    assert not set(ours) & others


def test_spec008_sm_the_olympiads_copy_the_new_questions():
    """US22-AS2 (FR-038): Olimpiada 10.° and 11.° hold a copy of each new question of their grade."""
    for grade in ("10", "11"):
        olympiad = json.loads(
            (script.BANKS / f"olimpiada_{grade}.json").read_text(encoding="utf-8")
        )
        ids = {i["id"] for i in olympiad}
        for course in (c for c in TOPICS if c.endswith(f"_{grade}")):
            bank = json.loads((script.BANKS / f"{course}.json").read_text(encoding="utf-8"))
            for item in bank:
                if borrowed_source(item["id"]) is not None:
                    continue  # FR-113: the olympiad copies the source item itself
                if item["id"].startswith("SEM") and not item.get("reserved"):
                    assert f"OLI{grade}-{item['id']}" in ids


def test_spec008_so_geometry_semillero_carries_oblique_triangles_and_conics():
    """FR-113: Geometría Semillero 10.° and 11.° hold a copy `SEM<g>-<source id>` of every
    unreserved item of «Triángulos oblicuángulos» and «Geometría analítica y cónicas» of
    `trigonometria`, after their new questions, the same statement, answer, topic and image; the
    olympiads copy the source item once, not the copy."""
    colegio = json.loads((ROOT / "items" / "bank" / "trigonometria.json").read_text("utf-8"))
    for grade in ("10", "11"):
        course = f"geometria_semillero_{grade}"
        topics = {t for _c, t in BORROWED[course]}
        assert topics == {"Triángulos oblicuángulos", "Geometría analítica y cónicas"}
        wanted = [i for i in colegio if i["topic"] in topics and not i.get("reserved")]
        assert len(wanted) >= 60
        bank = json.loads((script.BANKS / f"{course}.json").read_text(encoding="utf-8"))
        by_id = {i["id"]: i for i in bank}
        for source in wanted:
            copy = by_id[borrowed_id(course, source["id"])]
            for field in (
                "content",
                "options",
                "correct_option",
                "topic",
                "subtopic",
                "difficulty",
            ):
                assert copy[field] == source[field], (course, source["id"], field)
            assert copy.get("image_url") == source.get("image_url")
        olympiad = json.loads(
            (script.BANKS / f"olimpiada_{grade}.json").read_text(encoding="utf-8")
        )
        ids = {i["id"] for i in olympiad}
        for source in wanted:
            assert f"OLI{grade}-{source['id']}" in ids
            assert f"OLI{grade}-{borrowed_id(course, source['id'])}" not in ids


def test_spec008_so_a_borrowed_copy_follows_its_source():
    """FR-113: a reserved source item is not copied, a retired one is copied retired, other topics
    are not copied, and a new question's hash id is never read as a copy."""
    course = "geometria_semillero_10"
    lender = [
        {"id": "TG10-a", "topic": "Triángulos oblicuángulos", "content": "a", "retired": True},
        {
            "id": "TG10-b",
            "topic": "Geometría analítica y cónicas",
            "content": "b",
            "reserved": True,
        },
        {"id": "TG10-c", "topic": "Triángulo rectángulo", "content": "c"},
    ]
    copies = borrowed_items(course, {"trigonometria": lender})
    assert copies == [
        {"id": "SEM10-TG10-a", "content": "a", "topic": "Triángulos oblicuángulos", "retired": True}
    ]
    assert borrowed_source("SEM10-TG10-a") == "TG10-a"
    assert borrowed_source("SEM10-0123456789") is None
    bank, problems, _ = compose(course, [], [], [], copies)
    assert problems == [] and bank == copies

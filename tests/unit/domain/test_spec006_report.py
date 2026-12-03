"""Spec 006 IF (FR-103, FR-104): the thinking of a topic and an institution's report, pure."""

import json
from pathlib import Path

from src.domain.bank.pensamiento import (
    ALEATORIO,
    ESPACIAL,
    LOGICO,
    METRICO,
    NUMERICO,
    SIN_CLASIFICAR,
    VARIACIONAL,
    pensamiento_of,
)
from src.domain.exams.report import item_meta, mean, compare_results

BANKS = Path(__file__).resolve().parents[3] / "items" / "bank" / "semillero"


def test_spec006_if_a_topic_reads_as_its_thinking():
    """FR-103: a topic naming a thinking is it; otherwise the rules, accents and case aside."""
    assert pensamiento_of("Pensamiento variacional") == VARIACIONAL
    assert pensamiento_of("Conteo y combinatoria") == ALEATORIO
    assert pensamiento_of("Áreas con círculos") == METRICO
    assert pensamiento_of("Triángulos y paralelismo") == ESPACIAL
    assert pensamiento_of("ecuaciones LINEALES") == VARIACIONAL
    assert pensamiento_of("Divisibilidad") == NUMERICO
    assert pensamiento_of("Lógica proposicional") == LOGICO
    assert pensamiento_of("Series geométricas") == VARIACIONAL
    assert pensamiento_of("Música") == SIN_CLASIFICAR
    assert pensamiento_of(None) == SIN_CLASIFICAR


def test_spec006_if_every_olympiad_topic_has_a_thinking():
    """FR-103: no topic of the olympiad banks is left unclassified."""
    topics = set()
    for grade in range(6, 12):
        bank = json.loads((BANKS / f"olimpiada_{grade}.json").read_text(encoding="utf-8"))
        items = bank if isinstance(bank, list) else bank.get("items", bank)
        topics.update(item["topic"] for item in items)
    assert topics
    assert {t for t in topics if pensamiento_of(t) == SIN_CLASIFICAR} == set()


def test_spec006_if_the_institution_beside_the_municipality():
    """FR-104: the share right per thinking and per question, the institution's and everyone's;
    questions by their place, topic, thinking and level — never a statement."""
    items = [
        {"id": "a", "topic": "Fracciones", "difficulty": 600},
        {"id": "b", "topic": "Ecuaciones", "difficulty": 900},
        {"id": "c", "topic": "Geometría", "difficulty": 1400},
    ]
    meta = item_meta(items)
    assert [(m["label"], m["level"]) for m in meta.values()] == [
        ("P1", "Bajo"),
        ("P2", "Medio"),
        ("P3", "Alto"),
    ]
    institution = [("a", True), ("b", False), ("c", True)]
    others = [("a", False), ("b", False), ("c", False), ("a", True), ("b", True), ("c", False)]

    report = compare_results(institution, institution + others, meta)

    thinking = {r["pensamiento"]: r for r in report["by_pensamiento"]}
    assert [r["pensamiento"] for r in report["by_pensamiento"]] == [NUMERICO, ESPACIAL, VARIACIONAL]
    assert thinking[NUMERICO]["institution"]["pct"] == 100
    assert thinking[NUMERICO]["municipal"] == {"right": 2, "total": 3, "pct": 66.7}
    p3 = report["by_question"][2]
    assert (p3["label"], p3["topic"], p3["level"]) == ("P3", "Geometría", "Alto")
    assert p3["institution"]["pct"] == 100 and p3["municipal"]["pct"] == 33.3
    assert "content" not in p3 and "statement" not in p3
    assert mean([80, 90.5]) == 85.2 and mean([]) is None

"""Spec 008 delivery ES (FR-103 … FR-107): the banks of «Estadística 10.°» and «Estadística 11.°».

Both banks are the generator's output; every live item names a subtopic of the statistics map's
closed lists and carries one demand tag; each subtopic has items, at least two of them at 1100 or
more, and the copies keep their source id under the course prefix.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

import pytest

from scripts.build_estadistica_bank import build
from src.domain.bank.estadistica import COURSES, copy_item, subtopic_of
from src.domain.bank.mapa_10_11 import MAPS
from src.domain.bank.nuevos_10_11 import DEMAND_TAGS

ROOT = Path(__file__).resolve().parents[3]
BANKS = ROOT / "items" / "bank"
COPIES = json.loads((ROOT / "items/source/estadistica_10_11/copias.json").read_text("utf-8"))


def _bank(course: str) -> list[dict]:
    return json.loads((BANKS / f"{course}.json").read_text(encoding="utf-8"))


def test_spec008_es_the_banks_are_the_generators_output():
    """FR-104: no bank is edited by hand; every copy and new question is accepted."""
    texts, problems, waiting = build()
    assert problems == [] and waiting == []
    for course, text in texts.items():
        assert (BANKS / f"{course}.json").read_text(encoding="utf-8") == text, course


@pytest.mark.parametrize("course", [c.course for c in COURSES])
def test_spec008_es_every_item_is_on_the_closed_lists_with_one_demand_tag(course):
    """FR-103, FR-105: topic and subtopic on the map, one demand tag, prefix of the course."""
    topics = MAPS[course][1]
    prefix = next(c.prefix for c in COURSES if c.course == course)
    demand = set(DEMAND_TAGS.values())
    for item in _bank(course):
        assert item["id"].startswith(prefix), item["id"]
        assert item["subtopic"] in topics[item["topic"]], item["id"]
        assert len([t for t in item.get("tags", []) if t in demand]) == 1, item["id"]


@pytest.mark.parametrize("course", [c.course for c in COURSES])
def test_spec008_es_every_subtopic_has_items_and_two_hard_ones(course):
    """FR-106: no empty subtopic; at least two live items at 1100 or more in each."""
    live = [i for i in _bank(course) if not i.get("retired")]
    count, hard = Counter(), defaultdict(int)
    for item in live:
        count[item["subtopic"]] += 1
        hard[item["subtopic"]] += item["difficulty"] >= 1100
    for topic, subtopics in MAPS[course][1].items():
        for subtopic in subtopics:
            assert count[subtopic] >= 3, (topic, subtopic)
            assert hard[subtopic] >= 2, (topic, subtopic)


def test_spec008_es_the_copies_keep_their_source_id_and_the_sources_keep_their_items():
    """FR-011, FR-107: a copy is `ES<g>-` + its source id; the source banks are not changed."""
    ids = {i["id"] for c in COURSES for i in _bank(c.course)}
    for source_id, row in COPIES["items"].items():
        course, _topic, _subtopic = subtopic_of(row["id_mapa"])
        assert f"{course.prefix}{source_id}" in ids
    sources = {i["id"] for c in ("saber11_matematicas", "probabilidad") for i in _bank(c)}
    assert set(COPIES["items"]) <= sources
    assert len(COPIES["items"]) == 107


def test_spec008_es_a_map_id_names_one_subtopic():
    assert subtopic_of("E10.M1")[1:] == (
        "Población, muestra y lectura de datos",
        "población, muestra y variables",
    )
    assert subtopic_of("E11.R4")[2] == "recta de regresión y causalidad"
    for wrong in ("E10.X1", "E11.R9", "E12.M1", "E10.M", "T10.A1"):
        assert subtopic_of(wrong) is None


def test_spec008_es_a_copy_takes_the_maps_place_and_keeps_the_image():
    source = {
        "id": "s11-abc",
        "content": "x",
        "difficulty": 900,
        "topic": "Estadística",
        "options": ["a", "b"],
        "correct_option": "a",
        "image_url": "items/assets/x.webp",
    }
    item = copy_item(
        source, COURSES[0], "Medidas de tendencia central", "media, mediana y moda", "rutina"
    )
    assert item["id"] == "ES10-s11-abc"
    assert item["topic"] == "Medidas de tendencia central"
    assert item["tags"] == [DEMAND_TAGS["rutina"]]
    assert item["image_url"] == "items/assets/x.webp"


def test_spec008_es_every_subtopic_has_its_ficha():
    """FR-108: one ficha per subtopic of both courses, read by the fichas parser."""
    from api.fichas import FICHAS_DIR, read_folder
    from src.domain.bank.fichas import load_fichas

    fichas = load_fichas(read_folder(FICHAS_DIR))
    covered = {(f.course_id, f.topic, f.subtopic) for f in fichas.values()}
    for course in COURSES:
        for topic, subtopics in MAPS[course.course][1].items():
            for subtopic in subtopics:
                assert (course.course, topic, subtopic) in covered, (topic, subtopic)


@pytest.mark.parametrize("course", [c.course for c in COURSES])
def test_spec008_es_no_subtopic_is_mostly_routine(course):
    """FR-110: in every subtopic at most half of the live items carry the routine tag."""
    count, routine = Counter(), Counter()
    for item in _bank(course):
        if not item.get("retired"):
            count[item["subtopic"]] += 1
            routine[item["subtopic"]] += DEMAND_TAGS["rutina"] in item["tags"]
    for subtopic, n in count.items():
        assert 2 * routine[subtopic] <= n, (subtopic, routine[subtopic], n)

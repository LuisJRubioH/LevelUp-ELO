"""Spec 008 delivery ES (FR-109): the statistics courses walk the route of their own map.

`Implementacion/MAPA_ESTADISTICA_10_11.md` § 3 has the shape of the 10.°–11.° map's § 3; the API
serves its route for «Estadística 10.°» and «Estadística 11.°».
"""

import json
from pathlib import Path

from api.fichas import FICHAS_DIR, read_folder
from api.ruta import STATISTICS_MAP_FILE, every_step, route_of, routes
from src.domain.bank.fichas import load_lessons
from src.domain.bank.mapa_10_11 import ESTADISTICA_10, ESTADISTICA_11, MAPS
from src.domain.bank.ruta_10_11 import (
    STATISTICS_SECTIONS,
    clean_objective,
    parse_route,
    route_steps,
)

BANKS = Path(__file__).resolve().parents[3] / "items" / "bank"


def test_spec008_es_the_statistics_map_holds_every_subtopic_once():
    """FR-109: each course walks every subtopic of its closed lists once, in four units."""
    route = parse_route(STATISTICS_MAP_FILE.read_text(encoding="utf-8"), STATISTICS_SECTIONS)
    assert set(route) == {ESTADISTICA_10, ESTADISTICA_11}
    for course, steps in route.items():
        closed = {sub for subs in MAPS[course][1].values() for sub in subs}
        subtopics = [s.subtopic for s in steps if s.kind == "subtopic"]
        assert sorted(subtopics) == sorted(closed)
        assert {s.unit for s in steps} == {"N1", "N2", "N3", "N4"}
        assert route_of(course) == steps == routes()[course]
    # 11.° builds on 10.°: a prerequisite may name a step of the other course.
    t1 = next(s for s in route[ESTADISTICA_11] if s.id == "E11.T1")
    assert "E10.P3" in t1.prerequisites


def test_spec008_es_a_statistics_step_carries_no_note_or_map_id():
    """FR-094: «(Estándares)» and a conditional's escaped bar are read like the other notes."""
    assert clean_objective("cuenta en cada caso (Estándares)") == "Cuenta en cada caso"
    p1 = next(s for s in route_of(ESTADISTICA_11) if s.id == "E11.P1")
    assert "P(A|B)" in p1.objective and p1.prerequisites == ("E10.P4",)


def test_spec008_es_every_statistics_step_is_shown_with_the_real_bank():
    """FR-109: with the committed banks every subtopic step has items, so the trail shows all,
    and every entry lesson of delivery EE is written, so its step is shown too."""
    lessons = {
        lid: (lesson.topic, lesson.title)
        for lid, lesson in load_lessons(read_folder(FICHAS_DIR)).items()
    }
    for course in (ESTADISTICA_10, ESTADISTICA_11):
        live = {}
        for item in json.loads((BANKS / f"{course}.json").read_text(encoding="utf-8")):
            if not item.get("retired"):
                key = (item["topic"], item["subtopic"])
                live[key] = live.get(key, 0) + 1
        steps = route_of(course)
        rows = route_steps(steps, live=live, answers={}, lessons=lessons, every_step=every_step())
        assert len(rows) == len(steps)
        assert rows[0]["state"] == "current"
        e11 = [
            r for r in rows if r["prerequisites"] and "Estadística 10.°" in r["prerequisites"][0]
        ]
        assert course == ESTADISTICA_10 or e11

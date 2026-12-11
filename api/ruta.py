"""Spec 008 delivery RM: the route of the 10.° and 11.° map, read once per process.

The route is `Implementacion/MAPA_CONTENIDO_10_11.md` § 3 (the map is the one list of subtopics);
the reading and its checks are `src/domain/bank/ruta_10_11.py`. A map that breaks them stops the
API from serving a route (it raises on first use) and fails CI first
(`tests/unit/domain/test_spec008_rm_ruta.py`).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from src.domain.bank.ruta_10_11 import STATISTICS_SECTIONS, Step, parse_route

MAP_FILE = Path(__file__).resolve().parents[1] / "Implementacion" / "MAPA_CONTENIDO_10_11.md"
# Spec 008 ES (FR-109): the statistics courses walk their own map's § 3.
STATISTICS_MAP_FILE = MAP_FILE.with_name("MAPA_ESTADISTICA_10_11.md")

# The courses that walk a route: course id → the map's course whose route it walks.
ROUTE_COURSES: dict[str, str] = {
    "trigonometria": "trigonometria",
    "precalculo_calculo": "precalculo_calculo",
    "estadistica_10": "estadistica_10",
    "estadistica_11": "estadistica_11",
}


@lru_cache(maxsize=1)
def routes() -> dict[str, list[Step]]:
    return {
        **parse_route(MAP_FILE.read_text(encoding="utf-8")),
        **parse_route(STATISTICS_MAP_FILE.read_text(encoding="utf-8"), STATISTICS_SECTIONS),
    }


def route_of(course_id: str) -> list[Step] | None:
    """The steps a course walks, or None for a course without a route (FR-094)."""
    mapped = ROUTE_COURSES.get(course_id)
    return routes()[mapped] if mapped else None


def every_step() -> list[Step]:
    return [step for steps in routes().values() for step in steps]

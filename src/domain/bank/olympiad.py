"""Spec 008 delivery O (FR-037 … FR-039): the olympiad courses, one per grade.

The 2027 municipal olympiad plays grades 6.º to 11.º. Each grade has a course «Olimpiada <g>.°»
(`olimpiada_<g>`, block Semillero, grade g, in `items/bank/semillero/`), so it is in the catalogue
of a semillero student of that grade only — the one level that carries a grade (spec 004).

Its bank mixes the Semillero bank of its grade and the Colegio courses of its grade group in the
Estándares Básicos de Competencias (MEN, 2006): sixth–seventh, eighth–ninth, tenth–eleventh (user,
2026-12-01). An item id never changes course (FR-011), so every item is a copy with its own id,
`OLI<g>-<source id>`, written by `scripts/build_olympiad_bank.py`; the course's own items — the
unseen questions of its tests, usually `"reserved": true` (FR-035) — come from
`items/source/olimpiada/olimpiada_<g>.json`, and its practice questions (spec 008 OP) from
`items/source/olimpiada_semillero/` (`src/domain/bank/olympiad_practice.py`). A Colegio course may lend only some of its topics
(`OLYMPIAD_TOPICS`, spec 008 O11). Pure: no I/O.
"""

from __future__ import annotations

import re

from src.domain.bank.semillero_10_11 import borrowed_source
from src.domain.entities import SEMILLERO_GRADES

OLYMPIAD_GRADES = ("6", "7", "8", "9", "10", "11")
assert set(OLYMPIAD_GRADES) == SEMILLERO_GRADES

# The Colegio courses each grade takes, beside the Semillero bank of the grade (MEN groups).
# Geometría (3 items) waits until it has a practice's worth.
OLYMPIAD_COLEGIO: dict[str, tuple[str, ...]] = {
    "6": ("aritmetica_basica",),
    "7": ("aritmetica_basica",),
    "8": ("algebra_basica", "evaluar_para_avanzar_8"),
    "9": ("algebra_basica",),
    "10": ("trigonometria", "algebra_basica"),
    "11": ("trigonometria", "algebra_basica", "precalculo_calculo"),
}

# A Colegio course that lends a grade only some of its topics (spec 008 O11, owner 2026-12-08):
# Olimpiada 11.° takes from «Precálculo y cálculo» its reals and its functions; limits and
# derivatives are for the school year. A course not listed lends every topic.
OLYMPIAD_TOPICS: dict[tuple[str, str], tuple[str, ...]] = {
    ("11", "precalculo_calculo"): ("Números reales y desigualdades", "Funciones"),
}

# What a copy carries, in this order: the source's statement, answer, rating keys and image.
COPIED_FIELDS = (
    "content",
    "difficulty",
    "topic",
    "subtopic",
    "options",
    "correct_option",
    "tags",
    "image_url",
)

_COURSE = re.compile(r"^olimpiada_(?P<grade>\d+)$")


def olympiad_course(grade: str) -> str:
    return f"olimpiada_{grade}"


def olympiad_grade(course_id: str) -> str | None:
    """The grade of an olympiad course id (`olimpiada_<g>`, g in 6–11), else None."""
    match = _COURSE.match(course_id or "")
    if match and match["grade"] in OLYMPIAD_GRADES:
        return match["grade"]
    return None


def olympiad_name(grade: str) -> str:
    return f"Olimpiada {grade}.°"


def copy_id(grade: str, source_id: str) -> str:
    return f"OLI{grade}-{source_id}"


def source_courses(grade: str, semillero_subjects) -> list[str]:
    """The courses a grade's bank copies from, in order: its Semillero courses (in the order of
    `semillero_subjects`), then its Colegio courses."""
    semillero = [f"{subject}_semillero_{grade}" for subject in semillero_subjects]
    return semillero + list(OLYMPIAD_COLEGIO[grade])


def copied_items(grade: str, course: str, items: list[dict]) -> list[dict]:
    """The items of `course` the grade's bank copies: all of them, or those of the topics
    `OLYMPIAD_TOPICS` lists for (grade, course)."""
    topics = OLYMPIAD_TOPICS.get((grade, course))
    if topics is None:
        return list(items)
    return [item for item in items if item.get("topic") in topics]


def _copy(grade: str, item: dict, retired: bool) -> dict:
    copy = {"id": copy_id(grade, item["id"])}
    for field in COPIED_FIELDS:
        if field in item:
            copy[field] = item[field]
    if retired:
        copy["retired"] = True
    return copy


def compose(
    grade: str,
    sources: list[list[dict]],
    own: list[dict],
    published: list[str],
    every_item: dict[str, dict],
    practice: list[dict] = (),
    previous: dict[str, dict] | None = None,
) -> tuple[list[dict], list[str]]:
    """The bank of `olimpiada_<grade>` and its problems.

    `sources` are the items of `source_courses(grade, …)`, in order; `own` the course's own items;
    `published` the ids the id manifest already binds to the course; `every_item` every bank and
    own item by id. A reserved source item is not copied (it is its own course's unseen question);
    a retired one is copied retired. A published id the composition no longer yields stays,
    retired, rebuilt from its source (FR-011: an id never leaves the bank); one that cannot be
    rebuilt is a problem. `practice` are the course's practice questions (spec 008 OP), after its
    own items; a published practice id no batch yields stays, retired, as `previous` (the bank as
    last written) holds it. A Semillero item that copies an item of another source (spec 008
    FR-113) is not copied again: the bank already holds that source item."""
    bank: list[dict] = []
    problems: list[str] = []
    prefix = copy_id(grade, "")
    source_ids = {item["id"] for items in sources for item in items}
    for items in sources:
        for item in items:
            if item.get("reserved") is True:
                continue
            if borrowed_source(str(item.get("id", ""))) in source_ids:
                continue
            bank.append(_copy(grade, item, item.get("retired") is True))
    for item in own:
        ident = str(item.get("id", ""))
        if not ident.startswith(prefix):
            problems.append(
                f"{ident or '<sin id>'}: un ítem propio de la olimpiada se llama {prefix}…"
            )
        bank.append(dict(item))
    bank += [dict(item) for item in practice]

    produced = {item["id"] for item in bank}
    for ident in published:
        if ident in produced:
            continue
        if ident.startswith(copy_id(grade, "PR-")) and ident in (previous or {}):
            bank.append({**previous[ident], "retired": True})
            continue
        source = every_item.get(ident[len(prefix) :]) if ident.startswith(prefix) else None
        if source is None:
            problems.append(
                f"{ident}: ya está en el manifiesto y ya no sale de ningún banco; un ítem no se "
                'borra: márcalo "retired": true en su fuente (spec 008 FR-011, FR-030)'
            )
            continue
        bank.append(_copy(grade, source, retired=True))

    seen: set[str] = set()
    for item in bank:
        if item["id"] in seen:
            problems.append(f"{item['id']}: id duplicado")
        seen.add(item["id"])
    return bank, problems

"""Spec 008 delivery PC (FR-071 … FR-074): the 11.° Colegio course «Precálculo y cálculo».

The course `precalculo_calculo` follows the 11.° map (`mapa_10_11.PRECALCULO_TOPICS`). Its bank
is written by `scripts/build_precalculo_bank.py` from two sources, never by hand:

- the items of `calculo_diferencial` the builder assigned to grade 11
  (`items/source/mapa_10_11/asignacion_existentes.json`, encargo 01), copied under
  `PC11-<source id>` with the assigned topic and subtopic — an id never changes course (FR-011),
  so `calculo_diferencial` stays as it is, a Universidad course with its university items;
- the new questions of grade 11 in `items/source/mapa_10_11/nuevos/` (encargo 03), with id
  `PC11-<hash of topic, statement and options>`.

A published id no source yields any more stays in the bank, retired, as it was (FR-011). Pure: no
I/O.
"""

from __future__ import annotations

from src.domain.bank import nuevos_10_11
from src.domain.bank.mapa_10_11 import PRECALCULO, map_problem
from src.domain.bank.nuevos_10_11 import (
    PRECALCULO_COURSE,
    add_new_questions,
    inherited_demand,
    keep_published,
    tag_inherited,
)

COURSE_ID = PRECALCULO
COURSE_NAME = "Precálculo y cálculo"
SOURCE_COURSE = "calculo_diferencial"
GRADE = PRECALCULO_COURSE.grade
ID_PREFIX = PRECALCULO_COURSE.prefix

# The planner's decisions on the builder's doubts (Implementacion/encargos/REVISION_ENTREGA_1.md):
# source id → (topic, subtopic), over the assignment. The builder's assignment carries them too
# since its second delivery; they stay here so a later edit of the assignment cannot undo them.
DECISIONS: dict[str, tuple[str, str]] = {
    # What is asked is the derivative; the limit is the tool.
    "q29": ("La derivada", "definición y recta tangente"),
    # It asks for the definition of continuity.
    "q86": ("Límites y continuidad", "continuidad"),
}


def copy_id(source_id: str) -> str:
    return f"{ID_PREFIX}{source_id}"


def new_id(topic: str, content: str, options: list[str]) -> str:
    """A new 11.° question's id (`nuevos_10_11.new_id`)."""
    return nuevos_10_11.new_id(PRECALCULO_COURSE, topic, content, options)


def new_question_problem(raw: object, images: set[str]) -> str | None:
    """Why a new 11.° question cannot enter the bank, or None (`nuevos_10_11`)."""
    return nuevos_10_11.new_question_problem(PRECALCULO_COURSE, raw, images)


def assignment(rows: list[dict]) -> tuple[dict[str, tuple[str, str]], list[str]]:
    """`{source id: (topic, subtopic)}` of the `calculo_diferencial` rows assigned to grade 11,
    with the planner's decisions applied, and the problems found."""
    assigned: dict[str, tuple[str, str]] = {}
    problems: list[str] = []
    for row in rows:
        if row.get("banco") != SOURCE_COURSE or str(row.get("grado")) != GRADE:
            continue
        ident = str(row.get("id"))
        topic, subtopic = DECISIONS.get(ident, (row.get("tema"), row.get("subtema")))
        problem = map_problem(topic, subtopic, COURSE_ID)
        if problem:
            problems.append(f"asignación {ident}: {problem}")
            continue
        assigned[ident] = (topic, subtopic)
    return assigned, problems


def copy_item(source: dict, topic: str, subtopic: str, retired: bool) -> dict:
    item = {
        "id": copy_id(source["id"]),
        "content": source["content"],
        "difficulty": source["difficulty"],
        "topic": topic,
        "subtopic": subtopic,
        "options": source["options"],
        "correct_option": source["correct_option"],
    }
    if "image_url" in source:
        item["image_url"] = source["image_url"]
    if retired:
        item["retired"] = True
    return item


def compose(
    source_items: list[dict],
    rows: list[dict],
    batches: list[tuple[str, list]],
    images: set[str],
    published: list[str],
    previous: dict[str, dict],
    demand_rows: list | None = None,
) -> tuple[list[dict], list[str], list[str]]:
    """The course's bank, its problems and the new questions waiting on a doubt.

    `source_items` is `calculo_diferencial`'s bank; `rows` the encargo-01 assignment; `batches`
    `(file name, questions)` of `nuevos/`, in file-name order — a question of another grade is
    not this course's and is skipped; `published` the ids the id manifest binds to the course;
    `previous` the bank as it stands, by id; `demand_rows` the encargo-07 demand of the copied
    items (by their `PC11-` id), which tags each copy — None leaves the copies untagged."""
    bank: list[dict] = []
    assigned, problems = assignment(rows)
    by_id = {item["id"]: item for item in source_items}
    for ident in sorted(set(assigned) - set(by_id)):
        problems.append(f"asignación {ident}: no está en {SOURCE_COURSE}")
    for source in source_items:
        if source["id"] not in assigned or source.get("reserved") is True:
            continue
        topic, subtopic = assigned[source["id"]]
        bank.append(copy_item(source, topic, subtopic, source.get("retired") is True))

    if demand_rows is not None:
        demand, found = inherited_demand(demand_rows, COURSE_ID)
        bank, untagged = tag_inherited(bank, demand)
        problems += found + untagged
    seen: dict[str, str] = {item["id"]: SOURCE_COURSE for item in bank}
    new, found, waiting = add_new_questions(PRECALCULO_COURSE, batches, images, seen)
    kept, lost = keep_published(published, seen, previous)
    return bank + new + kept, problems + found + lost, waiting

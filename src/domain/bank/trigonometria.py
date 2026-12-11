"""Spec 008 delivery TG (FR-076 … FR-078): the bank of the 10.° course «Trigonometría y Geometría
Analítica» (`trigonometria`).

Since TG the bank is written by `scripts/build_trigonometria_bank.py`, never by hand, from two
sources: its base — the items the course held before TG, regrouped by RG, kept verbatim with
their ids in `items/source/mapa_10_11/trigonometria_base.json`, where a correction to one of them
is now made — then the builder's new 10.° questions of `items/source/mapa_10_11/nuevos/`
(encargo 03, `nuevos_10_11`), with id `TG10-<hash of topic, statement and options>`. A published
id no source yields any more stays in the bank, retired, as it was (FR-011). Pure: no I/O.
"""

from __future__ import annotations

from src.domain.bank.mapa_10_11 import TRIGONOMETRIA
from src.domain.bank.nuevos_10_11 import (
    TRIGONOMETRIA_COURSE,
    add_new_questions,
    inherited_demand,
    keep_published,
    tag_inherited,
)

COURSE_ID = TRIGONOMETRIA
ID_PREFIX = TRIGONOMETRIA_COURSE.prefix


def compose(
    base: list[dict],
    batches: list[tuple[str, list]],
    images: set[str],
    published: list[str],
    previous: dict[str, dict],
    demand_rows: list | None = None,
) -> tuple[list[dict], list[str], list[str]]:
    """The course's bank, its problems and the new questions waiting on a doubt.

    `base` is the base file's items, kept as written; `batches` `(file name, questions)` of
    `nuevos/`, in file-name order — a question of another grade is skipped; `published` the ids
    the id manifest binds to the course; `previous` the bank as it stands, by id."""
    bank: list[dict] = []
    problems: list[str] = []
    seen: dict[str, str] = {}
    for item in base:
        ident = str(item.get("id", ""))
        if not ident or ident.startswith(ID_PREFIX):
            problems.append(
                f"base: {ident or '<sin id>'}: un ítem de la base no lleva id {ID_PREFIX}… (son "
                "las preguntas nuevas)"
            )
            continue
        if ident in seen:
            problems.append(f"base: {ident}: id duplicado")
            continue
        seen[ident] = "base"
        bank.append(dict(item))
    if demand_rows is not None:
        demand, found = inherited_demand(demand_rows, COURSE_ID)
        bank, untagged = tag_inherited(bank, demand)
        problems += found + untagged
    new, found, waiting = add_new_questions(TRIGONOMETRIA_COURSE, batches, images, seen)
    kept, lost = keep_published(published, seen, previous)
    return bank + new + kept, problems + found + lost, waiting

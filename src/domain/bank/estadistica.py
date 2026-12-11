"""Spec 008 delivery ES (FR-103 … FR-108): the two Colegio statistics courses, «Estadística 10.°»
and «Estadística 11.°».

They follow `Implementacion/MAPA_ESTADISTICA_10_11.md` (closed lists in `mapa_10_11.py`). Each bank
is written by `scripts/build_estadistica_bank.py` from two sources, never by hand:

- the copies (`items/source/estadistica_10_11/copias.json`): items of `saber11_matematicas` and
  `probabilidad` the planner assigned to a subtopic of the map, copied under `ES10-`/`ES11-` +
  their source id, with the subtopic's topic and a demand tag — an id never changes course
  (FR-011), so both source courses keep their items;
- the new questions of `items/source/estadistica_10_11/nuevos/*.json`, in the format of the
  10.°–11.° map's new questions (`nuevos_10_11`), with id `ES<g>-<hash>`.

A published id no source yields any more stays in the bank, retired, as it was (FR-011). Pure: no
I/O.
"""

from __future__ import annotations

from src.domain.bank.mapa_10_11 import (
    ESTADISTICA_10,
    ESTADISTICA_10_TOPICS,
    ESTADISTICA_11,
    ESTADISTICA_11_TOPICS,
)
from src.domain.bank.nuevos_10_11 import DEMAND_TAGS, MapCourse, add_new_questions, keep_published

ESTADISTICA_10_COURSE = MapCourse(ESTADISTICA_10, "10", "ES10-", "items/assets/estadistica")
ESTADISTICA_11_COURSE = MapCourse(ESTADISTICA_11, "11", "ES11-", "items/assets/estadistica")
COURSES = (ESTADISTICA_10_COURSE, ESTADISTICA_11_COURSE)
SOURCE_COURSES = ("saber11_matematicas", "probabilidad")

# The map's ids: one letter per topic, in the map's order; the number is the subtopic's place.
_LETTERS = {
    "E10": (ESTADISTICA_10_COURSE, ESTADISTICA_10_TOPICS, "MCDP"),
    "E11": (ESTADISTICA_11_COURSE, ESTADISTICA_11_TOPICS, "ETPR"),
}


def subtopic_of(map_id: str) -> tuple[MapCourse, str, str] | None:
    """`E11.R3` → (its course, topic, subtopic); None for an id off the map."""
    prefix, _, rest = map_id.partition(".")
    if prefix not in _LETTERS or len(rest) < 2 or not rest[1:].isdigit():
        return None
    course, topics, letters = _LETTERS[prefix]
    if rest[0] not in letters:
        return None
    topic = list(topics)[letters.index(rest[0])]
    place = int(rest[1:])
    if not 1 <= place <= len(topics[topic]):
        return None
    return course, topic, topics[topic][place - 1]


def copy_item(source: dict, course: MapCourse, topic: str, subtopic: str, demand: str) -> dict:
    item = {
        "id": f"{course.prefix}{source['id']}",
        "content": source["content"],
        "difficulty": source["difficulty"],
        "topic": topic,
        "subtopic": subtopic,
        "options": source["options"],
        "correct_option": source["correct_option"],
        "tags": [DEMAND_TAGS[demand]],
    }
    if "image_url" in source:
        item["image_url"] = source["image_url"]
    if source.get("retired") is True:
        item["retired"] = True
    return item


def copies(
    sources: dict[str, list[dict]], rows: dict[str, dict]
) -> tuple[dict[str, list[dict]], list[str]]:
    """Course id → its copies, in the source banks' order, and the problems found.

    `sources` maps each source course to its bank; `rows` is `copias.json`'s `items`: source id →
    `{"curso": source course, "id_mapa": "E10.M3", "demanda": "rutina"}`."""
    out: dict[str, list[dict]] = {c.course: [] for c in COURSES}
    problems: list[str] = []
    found: set[str] = set()
    for source_course in SOURCE_COURSES:
        for source in sources.get(source_course, []):
            row = rows.get(source["id"])
            if row is None or row.get("curso") != source_course:
                continue
            found.add(source["id"])
            if source.get("reserved") is True:
                problems.append(f"copia {source['id']}: es un ítem reservado")
                continue
            place = subtopic_of(str(row.get("id_mapa")))
            if place is None:
                problems.append(f"copia {source['id']}: id de mapa {row.get('id_mapa')!r}")
                continue
            if row.get("demanda") not in DEMAND_TAGS:
                problems.append(f"copia {source['id']}: demanda {row.get('demanda')!r}")
                continue
            course, topic, subtopic = place
            out[course.course].append(copy_item(source, course, topic, subtopic, row["demanda"]))
    for ident in sorted(set(rows) - found):
        problems.append(f"copia {ident}: no está en {rows[ident].get('curso')!r}")
    return out, problems


def compose(
    course: MapCourse,
    copied: list[dict],
    batches: list[tuple[str, list]],
    images: set[str],
    published: list[str],
    previous: dict[str, dict],
) -> tuple[list[dict], list[str], list[str]]:
    """One course's bank — copies, then new questions of its grade, then the published ids no
    source yields any more, retired — its problems and the new questions waiting on a doubt."""
    seen: dict[str, str] = {item["id"]: "copias.json" for item in copied}
    new, problems, waiting = add_new_questions(course, batches, images, seen)
    kept, lost = keep_published(published, seen, previous)
    return copied + new + kept, problems + lost, waiting

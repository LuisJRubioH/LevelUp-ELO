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

import hashlib
import unicodedata

from src.domain.bank.mapa_10_11 import PRECALCULO, map_problem
from src.domain.bank.rules import difficulty_problem

COURSE_ID = PRECALCULO
COURSE_NAME = "Precálculo y cálculo"
SOURCE_COURSE = "calculo_diferencial"
GRADE = "11"
ID_PREFIX = "PC11-"

# The planner's decisions on the builder's doubts (Implementacion/encargos/REVISION_ENTREGA_1.md):
# source id → (topic, subtopic), over the assignment.
DECISIONS: dict[str, tuple[str, str]] = {
    # What is asked is the derivative; the limit is the tool.
    "q29": ("La derivada", "definición y recta tangente"),
    # It asks for the definition of continuity.
    "q86": ("Límites y continuidad", "continuidad"),
}

# A new question's demand (MALLAS § 6), as a readable tag.
DEMAND_TAGS = {
    "rutina": "Rutina",
    "interpretacion": "Interpretación",
    "modelacion": "Modelación",
    "argumentacion": "Argumentación",
}

# The fields a new question may carry (encargo 03); the bank keeps only the first eight.
NEW_FIELDS = {
    "grade",
    "nivel",
    "topic",
    "subtopic",
    "content",
    "options",
    "correct_option",
    "difficulty",
    "image",
    "demanda",
    "distractores",
    "solucion",
    "fuente",
    "duda",
    "retired",
}


def copy_id(source_id: str) -> str:
    return f"{ID_PREFIX}{source_id}"


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def new_id(topic: str, content: str, options: list[str]) -> str:
    """The same topic, statement and options, the same id — whatever file or position holds
    them. The topic is in the key because an id never changes topic (FR-011)."""
    key = "\n".join([_norm(topic), _norm(content), *(_norm(o) for o in options)])
    return ID_PREFIX + hashlib.sha256(key.encode()).hexdigest()[:10]


def image_asset(image: str) -> str:
    """Where a source image is served from once converted to WebP (D6)."""
    stem = image.rsplit(".", 1)[0]
    return f"items/assets/precalculo/{stem}.webp"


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


def new_question_problem(raw: object, images: set[str]) -> str | None:
    """None when a grade-11 source question can enter the bank; otherwise why not."""
    if not isinstance(raw, dict):
        return "no es un objeto"
    unknown = set(raw) - NEW_FIELDS
    if unknown:
        return f"campos que no van: {sorted(unknown)}"
    for field in ("topic", "subtopic", "content", "correct_option"):
        if not isinstance(raw.get(field), str) or not raw[field].strip():
            return f"falta {field}"
    problem = map_problem(raw["topic"].strip(), raw["subtopic"].strip(), COURSE_ID)
    if problem:
        return problem
    options = raw.get("options")
    if (
        not isinstance(options, list)
        or len(options) != 4
        or not all(isinstance(o, str) and o.strip() for o in options)
    ):
        return "options debe ser una lista de cuatro textos"
    stripped = [o.strip() for o in options]
    if len(set(stripped)) != 4:
        return "dos opciones iguales"
    if raw["correct_option"].strip() not in stripped:
        return "correct_option no coincide con ninguna opción"
    problem = difficulty_problem(raw.get("difficulty"))
    if problem:
        return problem
    if raw.get("demanda") not in DEMAND_TAGS:
        return f"demanda debe ser una de {', '.join(DEMAND_TAGS)}"
    image = raw.get("image")
    if image is not None and (not isinstance(image, str) or image not in images):
        return f"la imagen {image!r} no está en nuevos/img/"
    if "retired" in raw and raw["retired"] is not True:
        return "retired solo puede ser true (o no ir)"
    return None


def project(raw: dict) -> dict:
    """A valid grade-11 source question in the bank's format."""
    topic, content = raw["topic"].strip(), raw["content"].strip()
    options = [o.strip() for o in raw["options"]]
    item = {
        "id": new_id(topic, content, options),
        "content": content,
        "difficulty": raw["difficulty"],
        "topic": topic,
        "subtopic": raw["subtopic"].strip(),
        "options": options,
        "correct_option": raw["correct_option"].strip(),
        "tags": [DEMAND_TAGS[raw["demanda"]]],
    }
    if raw.get("image"):
        item["image_url"] = image_asset(raw["image"])
    if raw.get("retired") is True:
        item["retired"] = True
    return item


def compose(
    source_items: list[dict],
    rows: list[dict],
    batches: list[tuple[str, list]],
    images: set[str],
    published: list[str],
    previous: dict[str, dict],
) -> tuple[list[dict], list[str], list[str]]:
    """The course's bank, its problems and the new questions waiting on a doubt.

    `source_items` is `calculo_diferencial`'s bank; `rows` the encargo-01 assignment; `batches`
    `(file name, questions)` of `nuevos/`, in file-name order — a question of another grade is
    not this course's and is skipped; `published` the ids the id manifest binds to the course;
    `previous` the bank as it stands, by id."""
    bank: list[dict] = []
    waiting: list[str] = []
    assigned, problems = assignment(rows)
    by_id = {item["id"]: item for item in source_items}
    for ident in sorted(set(assigned) - set(by_id)):
        problems.append(f"asignación {ident}: no está en {SOURCE_COURSE}")
    for source in source_items:
        if source["id"] not in assigned or source.get("reserved") is True:
            continue
        topic, subtopic = assigned[source["id"]]
        bank.append(copy_item(source, topic, subtopic, source.get("retired") is True))

    seen: dict[str, str] = {item["id"]: SOURCE_COURSE for item in bank}
    for name, questions in batches:
        for index, raw in enumerate(questions, start=1):
            if isinstance(raw, dict) and str(raw.get("grade")) != GRADE:
                continue  # another grade's question (10.°): not this course's
            where = f"{name} #{index}"
            if isinstance(raw, dict) and "duda" in raw:
                waiting.append(f"{where}: {raw['duda']}")
                continue
            problem = new_question_problem(raw, images)
            if problem:
                problems.append(f"{where}: {problem}")
                continue
            item = project(raw)
            if item["id"] in seen:
                problems.append(f"{where}: la misma pregunta que {seen[item['id']]}")
                continue
            seen[item["id"]] = where
            bank.append(item)

    for ident in published:
        if ident in seen:
            continue
        old = previous.get(ident)
        if old is None:
            problems.append(
                f"{ident}: ya está en el manifiesto y ya no sale de ninguna fuente ni del banco; "
                "un ítem no se borra (spec 008 FR-011)"
            )
            continue
        bank.append({**old, "retired": True})
    return bank, problems, waiting

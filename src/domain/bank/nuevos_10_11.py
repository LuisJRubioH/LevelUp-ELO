"""Spec 008 deliveries PC and TG: the builder's new questions for the 10.° and 11.° courses.

The builder writes them in `items/source/mapa_10_11/nuevos/` (encargo 03,
Implementacion/encargos/ENCARGO_03_temas_que_faltan_10_11.md), one topic per file, each question
with its grade. A question enters the bank of its grade's course with an id from its topic,
statement and options, so a file can be reordered or split without moving an id (as S11's); its
demand becomes a readable tag; its solution, named errors and source stay in the source. A question
carrying a doubt (`duda`) waits outside the bank: only the planner decides it. Pure: no I/O.
"""

from __future__ import annotations

import hashlib
import unicodedata
from dataclasses import dataclass

from src.domain.bank.mapa_10_11 import PRECALCULO, TRIGONOMETRIA, map_problem
from src.domain.bank.option_order import shown_order
from src.domain.bank.rules import difficulty_problem


@dataclass(frozen=True)
class MapCourse:
    """A course of the 10.°–11.° map that takes new questions: its id, the grade its questions
    carry, the prefix of their ids and where their images are served from."""

    course: str
    grade: str
    prefix: str
    assets: str
    # Shuffle the options by id when the source tends to write the answer first (option_order).
    shuffle_options: bool = False


TRIGONOMETRIA_COURSE = MapCourse(TRIGONOMETRIA, "10", "TG10-", "items/assets/trigonometria")
PRECALCULO_COURSE = MapCourse(
    PRECALCULO, "11", "PC11-", "items/assets/precalculo", shuffle_options=True
)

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
    "reserved",
    "retired",
}


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def new_id(course: MapCourse, topic: str, content: str, options: list[str]) -> str:
    """The same topic, statement and options, the same id — whatever file or position holds
    them. The topic is in the key because an id never changes topic (FR-011)."""
    key = "\n".join([_norm(topic), _norm(content), *(_norm(o) for o in options)])
    return course.prefix + hashlib.sha256(key.encode()).hexdigest()[:10]


def image_asset(course: MapCourse, image: str) -> str:
    """Where a source image is served from once converted to WebP (D6)."""
    stem = image.rsplit(".", 1)[0]
    return f"{course.assets}/{stem}.webp"


def new_question_problem(course: MapCourse, raw: object, images: set[str]) -> str | None:
    """None when a source question of the course's grade can enter its bank; otherwise why not."""
    if not isinstance(raw, dict):
        return "no es un objeto"
    unknown = set(raw) - NEW_FIELDS
    if unknown:
        return f"campos que no van: {sorted(unknown)}"
    for field in ("topic", "subtopic", "content", "correct_option"):
        if not isinstance(raw.get(field), str) or not raw[field].strip():
            return f"falta {field}"
    if "reserved" in raw and raw["reserved"] is not True:
        return "reserved solo puede ser true (o no ir)"
    problem = map_problem(
        raw["topic"].strip(), raw["subtopic"].strip(), course.course, raw.get("reserved") is True
    )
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


def project(course: MapCourse, raw: dict) -> dict:
    """A valid source question in the bank's format."""
    topic, content = raw["topic"].strip(), raw["content"].strip()
    options = [o.strip() for o in raw["options"]]
    item_id = new_id(course, topic, content, options)
    item = {
        "id": item_id,
        "content": content,
        "difficulty": raw["difficulty"],
        "topic": topic,
        "subtopic": raw["subtopic"].strip(),
        "options": shown_order(item_id, options) if course.shuffle_options else options,
        "correct_option": raw["correct_option"].strip(),
        "tags": [DEMAND_TAGS[raw["demanda"]]],
    }
    if raw.get("image"):
        item["image_url"] = image_asset(course, raw["image"])
    if raw.get("retired") is True:
        item["retired"] = True
    # Spec 008 DE: an entry-diagnostic question is served only through a template (FR-035).
    if raw.get("reserved") is True:
        item["reserved"] = True
    return item


def add_new_questions(
    course: MapCourse,
    batches: list[tuple[str, list]],
    images: set[str],
    seen: dict[str, str],
) -> tuple[list[dict], list[str], list[str]]:
    """The new questions of the course's grade, in file-name order, the problems found and the
    questions waiting on a doubt. A question of another grade is another course's and is skipped.
    `seen` maps each id already in the bank to where it came from; it is updated."""
    items: list[dict] = []
    problems: list[str] = []
    waiting: list[str] = []
    for name, questions in batches:
        for index, raw in enumerate(questions, start=1):
            if isinstance(raw, dict) and str(raw.get("grade")) != course.grade:
                continue  # another grade's question: not this course's
            where = f"{name} #{index}"
            if isinstance(raw, dict) and raw.get("duda"):
                waiting.append(f"{where}: {raw['duda']}")
                continue
            problem = new_question_problem(course, raw, images)
            if problem:
                problems.append(f"{where}: {problem}")
                continue
            item = project(course, raw)
            if item["id"] in seen:
                problems.append(f"{where}: la misma pregunta que {seen[item['id']]}")
                continue
            seen[item["id"]] = where
            items.append(item)
    return items, problems, waiting


def inherited_demand(rows: list, bank: str) -> tuple[dict[str, str], list[str]]:
    """`{id: demand}` of the inherited items of `bank` (encargo 07,
    `items/source/mapa_10_11/demanda_existentes.json`, with the planner's decisions of
    REVISION_ENTREGA_5) and the problems found. A row still carrying a doubt is a problem: only
    the planner decides it."""
    demand: dict[str, str] = {}
    problems: list[str] = []
    for row in rows:
        if not isinstance(row, dict) or row.get("banco") != bank:
            continue
        ident = str(row.get("id", ""))
        if row.get("duda"):
            problems.append(f"demanda {ident}: tiene duda; la decide el planeador")
        elif row.get("demanda") not in DEMAND_TAGS:
            problems.append(f"demanda {ident}: debe ser una de {', '.join(DEMAND_TAGS)}")
        elif ident in demand:
            problems.append(f"demanda {ident}: id duplicado")
        else:
            demand[ident] = row["demanda"]
    return demand, problems


def tag_inherited(items: list[dict], demand: dict[str, str]) -> tuple[list[dict], list[str]]:
    """The inherited items with their demand as their tag, as a new question carries it (before
    the image), and the problems found: an item in the bank with no demand — a retired one may
    lack it — or a demand for an id the bank does not hold."""
    tagged: list[dict] = []
    problems: list[str] = []
    for item in items:
        level = demand.get(item["id"])
        if level is None:
            if not item.get("retired"):
                problems.append(f"{item['id']}: le falta la demanda en demanda_existentes.json")
            tagged.append(item)
            continue
        out: dict = {}
        for key, value in item.items():
            if key == "tags":
                continue
            if key in ("image_url", "retired") and "tags" not in out:
                out["tags"] = [DEMAND_TAGS[level]]
            out[key] = value
        out.setdefault("tags", [DEMAND_TAGS[level]])
        tagged.append(out)
    held = {item["id"] for item in items}
    for ident in sorted(set(demand) - held):
        problems.append(f"demanda {ident}: no está en el banco")
    return tagged, problems


def keep_published(
    published: list[str], seen: dict[str, str], previous: dict[str, dict]
) -> tuple[list[dict], list[str]]:
    """Each published id no source yields any more, retired, as the bank last held it (FR-011: an
    id never leaves the bank); one the bank does not hold either is a problem."""
    items: list[dict] = []
    problems: list[str] = []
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
        items.append({**old, "retired": True})
    return items, problems

"""Released Icfes questions of Saber 5.º and Saber 9.º (Matemáticas) in the Colegio courses.

The Icfes publishes its Saber 5.º and 9.º test booklets with their keys. Their questions are gathered,
one file per course, in `items/source/saber_5_9/<course>.json` (`{"_nota": ..., "items": [...]}`), their
images in `items/source/saber_5_9/img/`, and `scripts/build_saber59_bank.py` appends them to the course's
bank after its own items, which it leaves as they are. The statistics questions go to «Estadística 10.°
y 11.°» through `items/source/estadistica_10_11/nuevos/saber_5_9_icfes.json` instead, because those
courses follow a closed map of topics. Pure: no I/O.

- Each course has one topic, so a question takes the course's topic.
- An id is derived from the course, statement and options (`S59-<hash>`), so reordering a file
  changes no id; a corrected question is a new id and the old one stays, retired (spec 008 FR-011).
- The demand of the question and its booklet travel as readable tags («Saber 5.º», «Saber 9.º»);
  the source line and whether the key was checked against the printed key stay in the source.
"""

from __future__ import annotations

import hashlib
import unicodedata

from src.domain.bank.nuevos_10_11 import DEMAND_TAGS
from src.domain.bank.rules import difficulty_problem

ID_PREFIX = "S59-"
ASSETS = "items/assets/saber_5_9"
OPTIONS = 4

# The Colegio courses that take Saber 5.º/9.º questions, and their one topic.
COURSES: dict[str, str] = {
    "aritmetica_basica": "Aritmética Básica",
    "algebra_basica": "Álgebra Básica",
    "geometria": "Geometría",
}
GRADE_TAGS = {"5": "Saber 5.º", "9": "Saber 9.º"}

FIELDS = {
    "grade",
    "content",
    "options",
    "correct_option",
    "difficulty",
    "demanda",
    "image",
    "fuente",
    "clave",
    "retired",
}


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def saber59_id(course: str, content: str, options: list[str]) -> str:
    """The same course, statement and options, the same id — whatever position holds them."""
    key = "\n".join([course, _norm(content), *(_norm(o) for o in options)])
    return ID_PREFIX + hashlib.sha256(key.encode()).hexdigest()[:10]


def image_asset(image: str) -> str:
    """Where a source image is served from, as WebP (D6)."""
    return f"{ASSETS}/{image.rsplit('.', 1)[0]}.webp"


def question_problem(raw: object, images: set[str]) -> str | None:
    """None when a source question can enter its course's bank; otherwise why not, in words."""
    if not isinstance(raw, dict):
        return "no es un objeto"
    unknown = set(raw) - FIELDS
    if unknown:
        return f"campos que no van: {sorted(unknown)}"
    if raw.get("grade") not in GRADE_TAGS:
        return f"grade debe ser uno de {', '.join(GRADE_TAGS)}"
    for field in ("content", "correct_option", "fuente"):
        if not isinstance(raw.get(field), str) or not raw[field].strip():
            return f"falta {field}"
    options = raw.get("options")
    if (
        not isinstance(options, list)
        or len(options) != OPTIONS
        or not all(isinstance(o, str) and o.strip() for o in options)
    ):
        return "options debe ser una lista de cuatro textos"
    if len({_norm(o) for o in options}) != OPTIONS:
        return "dos opciones iguales"
    if raw["correct_option"].strip() not in [o.strip() for o in options]:
        return "correct_option no coincide con ninguna opción"
    for text in [raw["content"], *options]:
        if text.count("$") % 2:
            return "un texto tiene un `$` sin pareja"
    problem = difficulty_problem(raw.get("difficulty"))
    if problem:
        return problem
    if raw.get("demanda") not in DEMAND_TAGS:
        return f"demanda debe ser una de {', '.join(DEMAND_TAGS)}"
    image = raw.get("image")
    if image is not None and (not isinstance(image, str) or image not in images):
        return f"la imagen {image!r} no está en img/"
    if "retired" in raw and raw["retired"] is not True:
        return "retired solo puede ser true (o no ir)"
    return None


def project(course: str, raw: dict) -> dict:
    """A valid source question in the bank's format."""
    content = raw["content"].strip()
    options = [o.strip() for o in raw["options"]]
    item = {
        "id": saber59_id(course, content, options),
        "content": content,
        "difficulty": raw["difficulty"],
        "topic": COURSES[course],
        "options": options,
        "correct_option": raw["correct_option"].strip(),
        "tags": [DEMAND_TAGS[raw["demanda"]], GRADE_TAGS[raw["grade"]]],
    }
    if raw.get("image"):
        item["image_url"] = image_asset(raw["image"])
    if raw.get("retired") is True:
        item["retired"] = True
    return item


def compose(
    course: str,
    bank: list[dict],
    questions: list,
    images: set[str],
    published: list[str],
) -> tuple[list[dict], list[str]]:
    """The course's bank with its Saber 5.º/9.º questions, and the problems.

    `bank` is the bank as it stands: its own items stay first, as they are; `questions` the source
    file's items; `published` the `S59-` ids the id manifest binds to the course. A published id no
    question yields any more stays, retired, as it was (FR-011: an id never leaves the bank)."""
    own = [i for i in bank if not str(i.get("id", "")).startswith(ID_PREFIX)]
    previous = {i["id"]: i for i in bank if str(i.get("id", "")).startswith(ID_PREFIX)}
    out: list[dict] = []
    problems: list[str] = []
    seen: dict[str, int] = {}
    for index, raw in enumerate(questions, start=1):
        problem = question_problem(raw, images)
        if problem:
            problems.append(f"{course} #{index}: {problem}")
            continue
        item = project(course, raw)
        if item["id"] in seen:
            problems.append(f"{course} #{index}: la misma pregunta que #{seen[item['id']]}")
            continue
        seen[item["id"]] = index
        out.append(item)
    for ident in published:
        if ident in seen:
            continue
        old = previous.get(ident)
        if old is None:
            problems.append(
                f"{ident}: ya está en el manifiesto y no sale de la fuente ni del banco; "
                "un ítem no se borra (spec 008 FR-011)"
            )
            continue
        out.append({**old, "retired": True})
    return own + out, problems

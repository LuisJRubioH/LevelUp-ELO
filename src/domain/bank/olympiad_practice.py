"""Spec 008 delivery OP (FR-079 … FR-081): the olympiad's own practice questions.

The olympiad courses of 10.° and 11.° were, but for a few questions, copies of their Colegio
courses: what belongs to an olympiad (number theory, counting, geometry, logic) had one question
per topic in the Semillero banks. The builder writes practice questions for it in
`items/source/olimpiada_semillero/` (encargo 04, Implementacion/encargos/ENCARGO_04_olimpiada_10_11.md),
one file per grade, topic and batch, `olimpiada_<g>_<tema>_<nn>.json`. They are not the committee's
unseen questions (FR-035, FR-050): a student trains with them, so they are not reserved.

A question enters `olimpiada_<g>` with id `OLI<g>-PR-` and a hash of its topic, statement and
options, so a batch can be reordered or split without moving an id (as S11's); its solution, named
errors and source stay in the source. A question carrying a doubt (`duda`) waits outside the bank:
only the planner decides it. Pure: no I/O.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata

from src.domain.bank.olympiad import copy_id
from src.domain.bank.option_order import shown_order
from src.domain.bank.rules import difficulty_problem

# The grades encargo 04 writes for.
PRACTICE_GRADES = ("10", "11")

# Each file-name topic: the topic a question carries and its closed list of subtopics (encargo 04).
PRACTICE_TOPICS: dict[str, tuple[str, tuple[str, ...]]] = {
    "teoria_numeros": (
        "Teoría de números",
        (
            "divisibilidad y criterios",
            "residuos y congruencias",
            "primos y factorización",
            "MCD y MCM",
            "cifras y sistemas de numeración",
            "ecuaciones en enteros",
        ),
    ),
    "conteo_probabilidad": (
        "Conteo y probabilidad",
        (
            "principio de la suma y del producto",
            "permutaciones y combinaciones",
            "complemento y conteo por casos",
            "principio del palomar",
            "probabilidad clásica",
        ),
    ),
    "geometria": (
        "Geometría",
        (
            "áreas y perímetros",
            "semejanza y Tales",
            "ángulos en la circunferencia",
            "trigonometría aplicada",
            "geometría analítica y cónicas",
        ),
    ),
    "algebra_funciones": (
        "Álgebra y funciones",
        (
            "ecuaciones y sistemas",
            "desigualdades",
            "funciones y gráficas",
            "sucesiones y patrones",
            "expresiones y factorización",
        ),
    ),
    "logica": (
        "Lógica y razonamiento",
        ("proposiciones y verdad", "invariantes", "casos y paridad", "orden y posición"),
    ),
}

ASSETS = "items/assets/olimpiada"

# The fields a practice question may carry (encargo 04); the bank keeps only seven of them.
PRACTICE_FIELDS = {
    "grade",
    "topic",
    "subtopic",
    "content",
    "options",
    "correct_option",
    "difficulty",
    "image",
    "distractores",
    "solucion",
    "fuente",
    "duda",
    "retired",
}

FILE_NAME = re.compile(
    r"^olimpiada_(?P<grade>10|11)_(?P<slug>" + "|".join(PRACTICE_TOPICS) + r")_(?P<batch>\d\d)$"
)


def practice_file(stem: str) -> tuple[str, str] | None:
    """The grade and the file-name topic of a batch file's stem, else None."""
    match = FILE_NAME.match(stem)
    return (match["grade"], match["slug"]) if match else None


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def practice_id(grade: str, topic: str, content: str, options: list[str]) -> str:
    """The same topic, statement and options, the same id — whatever file or position holds
    them. The topic is in the key because an id never changes topic (FR-011)."""
    key = "\n".join([_norm(topic), _norm(content), *(_norm(o) for o in options)])
    return copy_id(grade, "PR-") + hashlib.sha256(key.encode()).hexdigest()[:10]


def image_asset(image: str) -> str:
    """Where a source image is served from once converted to WebP (D6)."""
    return f"{ASSETS}/{image.rsplit('.', 1)[0]}.webp"


def practice_problem(raw: object, grade: str, slug: str, images: set[str]) -> str | None:
    """None when a question of the batch file of (`grade`, `slug`) can enter the bank; otherwise
    why not."""
    if not isinstance(raw, dict):
        return "no es un objeto"
    unknown = set(raw) - PRACTICE_FIELDS
    if unknown:
        return f"campos que no van: {sorted(unknown)}"
    if str(raw.get("grade")) != grade:
        return f"grade {raw.get('grade')!r}; en este archivo va {grade}"
    topic, subtopics = PRACTICE_TOPICS[slug]
    for field in ("topic", "subtopic", "content", "correct_option"):
        if not isinstance(raw.get(field), str) or not raw[field].strip():
            return f"falta {field}"
    if raw["topic"].strip() != topic:
        return f"topic {raw['topic']!r}; en este archivo va {topic!r}"
    if raw["subtopic"].strip() not in subtopics:
        return f"el subtema {raw['subtopic']!r} no es de la lista de {topic!r}"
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
    image = raw.get("image")
    if image is not None and (not isinstance(image, str) or image not in images):
        return f"la imagen {image!r} no está en olimpiada_semillero/img/"
    if "retired" in raw and raw["retired"] is not True:
        return "retired solo puede ser true (o no ir)"
    return None


def project(grade: str, raw: dict) -> dict:
    """A valid practice question in the bank's format."""
    topic, content = raw["topic"].strip(), raw["content"].strip()
    options = [o.strip() for o in raw["options"]]
    item_id = practice_id(grade, topic, content, options)
    item = {
        "id": item_id,
        "content": content,
        "difficulty": raw["difficulty"],
        "topic": topic,
        "subtopic": raw["subtopic"].strip(),
        # The source often writes the answer first; the id keeps the source order (option_order).
        "options": shown_order(item_id, options),
        "correct_option": raw["correct_option"].strip(),
    }
    if raw.get("image"):
        item["image_url"] = image_asset(raw["image"])
    if raw.get("retired") is True:
        item["retired"] = True
    return item


def practice_items(
    grade: str, batches: list[tuple[str, list]], images: set[str]
) -> tuple[list[dict], list[str], list[str]]:
    """The practice questions of `grade`, in file-name order, the problems found and the
    questions waiting on a doubt. `batches` are (file stem, questions); a file of another grade
    is skipped, and one whose name is not a batch's is a problem."""
    items: list[dict] = []
    problems: list[str] = []
    waiting: list[str] = []
    seen: dict[str, str] = {}
    for stem, questions in sorted(batches, key=lambda batch: batch[0]):
        parsed = practice_file(stem)
        if parsed is None:
            problems.append(
                f"{stem}: el nombre no es olimpiada_<10|11>_<tema>_<nn> "
                f"(<tema>: {', '.join(PRACTICE_TOPICS)})"
            )
            continue
        file_grade, slug = parsed
        if file_grade != grade:
            continue
        for index, raw in enumerate(questions, start=1):
            where = f"{stem} #{index}"
            if isinstance(raw, dict) and raw.get("duda"):
                waiting.append(f"{where}: {raw['duda']}")
                continue
            problem = practice_problem(raw, grade, slug, images)
            if problem:
                problems.append(f"{where}: {problem}")
                continue
            item = project(grade, raw)
            if item["id"] in seen:
                problems.append(f"{where}: la misma pregunta que {seen[item['id']]}")
                continue
            seen[item["id"]] = where
            items.append(item)
    return items, problems, waiting

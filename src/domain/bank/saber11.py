"""Spec 008 delivery S11 (FR-060 … FR-064): the course «Saber 11 — Matemáticas».

Students of 10.° and 11.° train for the Icfes test on their own and teachers build mock tests from
it. Its questions are gathered in `items/source/saber11/<categoria>_<nn>.json` (the import format
of `docs/preguntas-ineditas.md` plus five fields: `competencia`, `contexto`, `generico`, `grupo`,
`fuente`; Implementacion/encargos/ENCARGO_02_saber11_matematicas.md) and written to
`items/bank/saber11_matematicas.json` by `scripts/build_saber11_bank.py`, which CI checks byte for
byte. Pure: no I/O.

- Topics are the three categories of the Icfes framework (Marco de referencia Saber 11, table 1),
  subtopics its closed list, each generic or not (FR-060).
- An id is derived from the topic, statement and options (`S11-<hash>`), so reordering or splitting a
  batch changes no id; a corrected question is a new id and the old one stays, retired (FR-061,
  FR-011).
- Competence, context and whether the content is generic travel as readable tags, shown beside
  the question; the source, the group and the grade stay in the source (FR-062).
- A question carrying `duda` waits outside the bank until the planner resolves it (FR-063).
"""

from __future__ import annotations

import hashlib
import re
import unicodedata

from src.domain.bank.rules import difficulty_problem

COURSE_ID = "saber11_matematicas"
COURSE_NAME = "Saber 11 — Matemáticas"
ID_PREFIX = "S11-"
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")
OPTIONS = 4

# Marco de referencia Saber 11, table 1: (generic, not generic) subtopics per category.
SUBTOPICS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "Estadística": (
        (
            "representación de datos en tablas y gráficas",
            "conjuntos: unión, intersección y contenencia",
            "promedio y rango",
            "conteos con principios de suma y multiplicación",
            "población, muestra e inferencia",
            "probabilidad",
        ),
        (
            "estimación del error",
            "varianza, percentiles, mediana y correlación",
            "combinaciones y permutaciones",
        ),
    ),
    "Geometría": (
        (
            "figuras planas y sus medidas",
            "sólidos y sus medidas",
            "paralelismo y perpendicularidad",
            "desigualdad triangular",
            "coordenadas cartesianas",
        ),
        (
            "polígonos y pirámides",
            "congruencia y semejanza",
            "teoremas de Pitágoras y Tales",
            "coordenadas polares y tridimensionales",
            "transformaciones en el plano",
        ),
    ),
    "Álgebra y cálculo": (
        (
            "fracciones, razones, decimales y porcentajes",
            "propiedades de las operaciones y notación científica",
            "relaciones lineales y razones de cambio",
        ),
        (
            "expresiones algebraicas",
            "funciones y sus gráficas",
            "sucesiones y límites",
        ),
    ),
}

COMPETENCE_TAGS = {
    "interpretacion": "Interpretación y representación",
    "formulacion": "Formulación y ejecución",
    "argumentacion": "Argumentación",
}
CONTEXT_TAGS = {
    "personal": "Contexto personal",
    "laboral": "Contexto laboral",
    "comunitario": "Contexto comunitario",
    "matematico": "Contexto matemático",
}
GENERIC_TAGS = {True: "Contenido genérico", False: "Contenido no genérico"}

# What reaches the bank, in this order (the rest stays in the source).
BANK_FIELDS = ("id", "content", "difficulty", "topic", "subtopic", "options", "correct_option")

_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def saber11_id(topic: str, content: str, options: list[str]) -> str:
    """The same topic, statement and options, the same id — whatever batch or position holds
    them. The topic is in the key because an id never changes topic (FR-011): a question moved to
    another category is a new question."""
    key = "\n".join([_norm(topic), _norm(content), *(_norm(o) for o in options)])
    return ID_PREFIX + hashlib.sha256(key.encode()).hexdigest()[:10]


def image_asset(image: str) -> str:
    """Where a source image is served from once converted to WebP (D6)."""
    stem = image.rsplit(".", 1)[0]
    return f"items/assets/saber11/{stem}.webp"


def is_generic(topic: str, subtopic: str) -> bool | None:
    """Whether a subtopic is generic in its category; None when it is not in the closed list."""
    generic, specific = SUBTOPICS.get(topic, ((), ()))
    if subtopic in generic:
        return True
    if subtopic in specific:
        return False
    return None


def _text(value) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def question_problem(raw, images: set[str]) -> str | None:
    """What is wrong with a source question, in words; None when it can enter the bank.
    `images` are the file names under the source's `img/`."""
    if not isinstance(raw, dict):
        return "no es un objeto con los campos de la pregunta"
    if raw.get("grade") != 11:
        return "grade debe ser 11"
    topic, subtopic = _text(raw.get("topic")), _text(raw.get("subtopic"))
    if topic not in SUBTOPICS:
        return f"topic={topic!r}: debe ser una de {', '.join(SUBTOPICS)}"
    generic = is_generic(topic, subtopic or "")
    if generic is None:
        return f"subtopic={subtopic!r} no está en la lista cerrada de «{topic}»"
    if raw.get("generico") is not generic:
        return f"generico debe ser {str(generic).lower()} para «{subtopic}»"
    content = _text(raw.get("content"))
    if content is None:
        return "falta el enunciado (content)"
    options = raw.get("options")
    if not isinstance(options, list) or not all(_text(o) for o in options):
        return "options debe ser una lista de textos"
    if len(options) != OPTIONS:
        return f"debe haber {OPTIONS} opciones, como en la prueba"
    if len({_norm(o) for o in options}) != OPTIONS:
        return "hay opciones repetidas"
    if raw.get("correct_option") not in options:
        return "correct_option debe ser una de las opciones, igual"
    for text in [content, *options]:
        if _CONTROL.search(text):
            return "un texto lleva un carácter de control: dobla las barras invertidas (R5)"
        if text.count("$") % 2:
            return "un texto tiene un `$` sin pareja"
    problem = difficulty_problem(raw.get("difficulty"))
    if problem is not None:
        return problem
    if raw.get("competencia") not in COMPETENCE_TAGS:
        return f"competencia debe ser una de {', '.join(COMPETENCE_TAGS)}"
    if raw.get("contexto") not in CONTEXT_TAGS:
        return f"contexto debe ser uno de {', '.join(CONTEXT_TAGS)}"
    if _text(raw.get("fuente")) is None:
        return "falta la fuente (fuente): el cuadernillo con año y pregunta, o «propia»"
    image = raw.get("image")
    if image is not None:
        if _text(image) is None or not image.lower().endswith(IMAGE_EXTENSIONS):
            return "image debe ser el nombre de un archivo PNG, JPG o WebP"
        if image not in images:
            return f"falta la imagen img/{image}"
    return None


def project(raw: dict) -> dict:
    """A valid source question in the bank's format."""
    item = {
        "id": saber11_id(
            raw["topic"].strip(), raw["content"].strip(), [o.strip() for o in raw["options"]]
        ),
        "content": raw["content"].strip(),
        "difficulty": raw["difficulty"],
        "topic": raw["topic"].strip(),
        "subtopic": raw["subtopic"].strip(),
        "options": [o.strip() for o in raw["options"]],
        "correct_option": raw["correct_option"].strip(),
        "tags": [
            COMPETENCE_TAGS[raw["competencia"]],
            CONTEXT_TAGS[raw["contexto"]],
            GENERIC_TAGS[raw["generico"]],
        ],
    }
    if raw.get("image"):
        item["image_url"] = image_asset(raw["image"])
    return item


def compose(
    batches: list[tuple[str, list]],
    images: set[str],
    published: list[str],
    previous: dict[str, dict],
) -> tuple[list[dict], list[str], list[str]]:
    """The course's bank, its problems and the questions waiting on a doubt.

    `batches` are `(file name, questions)` in file-name order; `published` the ids the id manifest
    binds to the course; `previous` the bank as it stands, by id. A published id no source yields
    any more stays in the bank, retired, as it was (FR-011: an id never leaves the bank)."""
    bank: list[dict] = []
    problems: list[str] = []
    waiting: list[str] = []
    seen: dict[str, str] = {}
    for name, questions in batches:
        for index, raw in enumerate(questions, start=1):
            where = f"{name} #{index}"
            if isinstance(raw, dict) and "duda" in raw:
                waiting.append(f"{where}: {raw['duda']}")
                continue
            problem = question_problem(raw, images)
            if problem:
                problems.append(f"{where}: {problem}")
                continue
            item = project(raw)
            if item["id"] in seen:
                problems.append(f"{where}: la misma pregunta que {seen[item['id']]}")
                continue
            seen[item["id"]] = where
            if raw.get("retired") is True:
                item["retired"] = True
            bank.append(item)
    for ident in published:
        if ident in seen:
            continue
        old = previous.get(ident)
        if old is None:
            problems.append(
                f"{ident}: ya está en el manifiesto y ya no sale de ningún lote ni del banco; "
                "un ítem no se borra (spec 008 FR-011)"
            )
            continue
        bank.append({**old, "retired": True})
    return bank, problems, waiting

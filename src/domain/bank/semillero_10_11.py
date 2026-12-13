"""Spec 008 delivery SM (FR-098 … FR-101): the planner's new questions for the Semillero courses of
10.° and 11.°.

The twelve Semillero courses of 10.° and 11.° (`<subject>_semillero_<g>`, one per subject of
`SEMILLERO_SUBJECTS`) held 1–4 items each. Their new questions are written in
`items/source/semillero_10_11/<subject>_semillero_<g>_<nn>.json` — the file name gives the course —
in the 10.°–11.° map's template (encargo 03): topic and subtopic on this module's closed lists,
statement, four options, key, difficulty, demand, the error each wrong option names, solution and
source. A question enters its course's bank with an id `SEM<g>-<hash of topic, statement and
options>`, so a file can be reordered or split; its demand becomes a readable tag; its solution,
named errors and source stay in the source. A question with a doubt (`duda`) waits outside.

A Semillero bank keeps its hand-written items, first and as written: only the `SEM<g>-` items are
this generator's output. The olympiad's own practice questions are not here: they go to the
olympiad course of their grade (delivery OP), which copies these banks (FR-038). Pure: no I/O.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from collections import Counter

from src.domain.bank.nuevos_10_11 import DEMAND_TAGS
from src.domain.bank.rules import difficulty_problem

GRADES = ("10", "11")

# Each course's topics and their subtopics (closed lists). A topic carries the rating (FR-040),
# so each one is meant to hold at least five live items.
TOPICS: dict[str, dict[str, tuple[str, ...]]] = {
    "algebra_semillero_10": {
        "Ecuaciones y sistemas": ("ecuaciones lineales y cuadráticas", "sistemas de ecuaciones"),
        "Expresiones y desigualdades": (
            "productos notables y factorización",
            "desigualdades y optimización",
        ),
    },
    "algebra_semillero_11": {
        "Funciones": ("composición e inversa", "ecuaciones funcionales"),
        "Exponentes, logaritmos y sucesiones": ("exponentes y logaritmos", "sucesiones y series"),
    },
    "aritmetica_semillero_10": {
        "Divisibilidad y primos": ("criterios de divisibilidad", "MCD y MCM", "divisores y primos"),
        "Fracciones, porcentajes y proporciones": (
            "fracciones",
            "porcentajes",
            "proporcionalidad",
        ),
    },
    "aritmetica_semillero_11": {
        "Residuos y cifras": ("residuos y congruencias", "cifras y sistemas de numeración"),
        "Potencias, raíces y números reales": ("potencias y radicales", "racionales e irracionales"),
    },
    "conteo_combinatoria_semillero_10": {
        "Principios de conteo": ("principio de multiplicación", "principio de suma y casos"),
        "Permutaciones y combinaciones": ("permutaciones", "combinaciones"),
    },
    "conteo_combinatoria_semillero_11": {
        "Combinaciones y binomio": ("combinaciones", "binomio de Newton y triángulo de Pascal"),
        "Complemento y conteo por casos": ("complemento y casos", "caminos y repartos"),
    },
    "geometria_semillero_10": {
        "Triángulos y semejanza": ("teorema de Pitágoras", "semejanza y Tales", "ángulos"),
        "Áreas y circunferencia": ("áreas de polígonos", "circunferencia y círculo"),
    },
    "geometria_semillero_11": {
        "Trigonometría en figuras": ("razones trigonométricas", "ley del seno y del coseno"),
        "Geometría analítica": ("rectas", "circunferencia y distancias"),
    },
    "logica_semillero_10": {
        "Proposiciones y deducción": (
            "conectivos y tablas de verdad",
            "deducción y negación",
            "veraces y mentirosos",
        ),
        "Patrones y razonamiento": ("patrones y sucesiones", "razonamiento con condiciones"),
    },
    "logica_semillero_11": {
        "Conjuntos y cuantificadores": ("operaciones con conjuntos", "cuantificadores y negación"),
        "Estrategia e invariantes": ("invariantes y paridad", "juegos y estrategia"),
    },
    "probabilidad_semillero_10": {
        "Probabilidad clásica": ("espacio muestral y eventos", "complemento y regla de la suma"),
        "Estadística descriptiva": ("medidas de tendencia central", "gráficos y tablas"),
    },
    "probabilidad_semillero_11": {
        "Probabilidad condicional": ("probabilidad condicional", "independencia"),
        "Esperanza y distribución binomial": ("valor esperado", "distribución binomial"),
    },
}  # fmt: skip

# Whole topics a Semillero course takes from a Colegio course (spec 008 SO, FR-113; owner,
# 2026-12-13): each item of those topics enters as a copy with id `SEM<g>-<source id>`, after the
# new questions; the source keeps its own. Olimpiada 10.° and 11.° already copy the Colegio course,
# so they skip these copies (`olympiad.compose`).
BORROWED: dict[str, tuple[tuple[str, str], ...]] = {
    "geometria_semillero_10": (
        ("trigonometria", "Triángulos oblicuángulos"),
        ("trigonometria", "Geometría analítica y cónicas"),
    ),
    "geometria_semillero_11": (
        ("trigonometria", "Triángulos oblicuángulos"),
        ("trigonometria", "Geometría analítica y cónicas"),
    ),
}

# What a borrowed copy carries, in this order (the source's statement, answer, rating keys, image).
BORROWED_FIELDS = (
    "content",
    "difficulty",
    "topic",
    "subtopic",
    "options",
    "correct_option",
    "tags",
    "image_url",
)

# The goals each course's new questions reach (FR-100), the rules of check_encargo_03 --final.
MIN_NEW = 12
MIN_PER_TOPIC = 5
SHARES = {"interpretacion": 0.2, "argumentacion": 0.2, "modelacion": 0.1}

FIELDS = {
    "topic",
    "subtopic",
    "content",
    "options",
    "correct_option",
    "difficulty",
    "demanda",
    "distractores",
    "solucion",
    "fuente",
    "duda",
    "retired",
}

_FILE = re.compile(r"^(?P<course>[a-z_]+_semillero_(?P<grade>\d+))_(?P<nn>\d{2})\.json$")


def prefix(course: str) -> str:
    """The id prefix of a course's new questions: `SEM10-`, `SEM11-`."""
    return f"SEM{course.rsplit('_', 1)[1]}-"


_HASH = re.compile(r"^[0-9a-f]{10}$")


def borrowed_id(course: str, source_id: str) -> str:
    """The id of a borrowed copy (FR-113): the course's prefix and the source item's id."""
    return prefix(course) + source_id


def borrowed_source(item_id: str) -> str | None:
    """The source id a `SEM<g>-` id copies (FR-113), or None for a new question (a hash id) or an
    id outside the prefix."""
    match = re.match(r"^SEM(?:10|11)-(?P<rest>.+)$", item_id or "")
    if not match or _HASH.match(match["rest"]):
        return None
    return match["rest"]


def borrowed_items(course: str, colegio: dict[str, list[dict]]) -> list[dict]:
    """The copies a course takes from its `BORROWED` topics, in the source's order; `colegio`
    holds each lending course's bank. A reserved item is not copied; a retired one is copied
    retired."""
    copies: list[dict] = []
    for source_course_id, topic in BORROWED.get(course, ()):
        for item in colegio.get(source_course_id, []):
            if item.get("topic") != topic or item.get("reserved") is True:
                continue
            copy = {"id": borrowed_id(course, item["id"])}
            for field in BORROWED_FIELDS:
                if field in item:
                    copy[field] = item[field]
            if item.get("retired") is True:
                copy["retired"] = True
            copies.append(copy)
    return copies


def source_course(file_name: str) -> str | None:
    """The course a source file feeds, or None when its name is outside the rule."""
    match = _FILE.match(file_name)
    if not match or match["course"] not in TOPICS:
        return None
    return match["course"]


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def new_id(course: str, topic: str, content: str, options: list[str]) -> str:
    """The same topic, statement and options, the same id, whatever file or position holds them.
    The course's grade is in the prefix; the topic in the key, since an id never changes topic."""
    key = "\n".join([_norm(topic), _norm(content), *(_norm(o) for o in options)])
    return prefix(course) + hashlib.sha256(key.encode()).hexdigest()[:10]


def question_problem(course: str, raw: object) -> str | None:
    """None when a source question can enter its course's bank; otherwise why not."""
    if not isinstance(raw, dict):
        return "no es un objeto"
    unknown = set(raw) - FIELDS
    if unknown:
        return f"campos que no van: {sorted(unknown)}"
    for field in ("topic", "subtopic", "content", "correct_option", "solucion", "fuente"):
        if not isinstance(raw.get(field), str) or not raw[field].strip():
            return f"falta {field}"
    topics = TOPICS[course]
    topic, subtopic = raw["topic"].strip(), raw["subtopic"].strip()
    if topic not in topics:
        return f"el tema {topic!r} no es de {course}: {sorted(topics)}"
    if subtopic not in topics[topic]:
        return f"el subtema {subtopic!r} no es de {topic!r}: {list(topics[topic])}"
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
    key = raw["correct_option"].strip()
    if key not in stripped:
        return "correct_option no coincide con ninguna opción"
    problem = difficulty_problem(raw.get("difficulty"))
    if problem:
        return problem
    if raw.get("demanda") not in DEMAND_TAGS:
        return f"demanda debe ser una de {', '.join(DEMAND_TAGS)}"
    named = raw.get("distractores")
    wrong = sorted(o for o in stripped if o != key)
    if not isinstance(named, dict) or sorted(k.strip() for k in named) != wrong:
        return "distractores lleva como claves exactamente las tres opciones incorrectas"
    labels = [v.strip() if isinstance(v, str) else "" for v in named.values()]
    if not all(labels) or len(set(labels)) != 3:
        return "cada opción incorrecta nombra un error propio (tres textos distintos)"
    if len(raw["solucion"].strip()) < 30:
        return "solucion muy corta: escribe el cálculo que lleva a la respuesta"
    if "retired" in raw and raw["retired"] is not True:
        return "retired solo puede ser true (o no ir)"
    return None


def project(course: str, raw: dict) -> dict:
    """A valid source question in the bank's format."""
    topic, content = raw["topic"].strip(), raw["content"].strip()
    options = [o.strip() for o in raw["options"]]
    item = {
        "id": new_id(course, topic, content, options),
        "content": content,
        "difficulty": raw["difficulty"],
        "topic": topic,
        "subtopic": raw["subtopic"].strip(),
        "options": options,
        "correct_option": raw["correct_option"].strip(),
        "tags": [DEMAND_TAGS[raw["demanda"]]],
    }
    if raw.get("retired") is True:
        item["retired"] = True
    return item


def compose(
    course: str,
    bank: list[dict],
    batches: list[tuple[str, list]],
    published: list[str],
    borrowed: list[dict] = (),
) -> tuple[list[dict], list[str], list[str]]:
    """A course's bank, its problems and the questions waiting on a doubt.

    `bank` is the course's bank as it stands: its hand-written items (any id but the course's
    prefix) come first, as written; then each question of `batches` — `(file name, questions)` of
    this course, in file-name order — as `SEM<g>-…`; then the `borrowed` copies (FR-113); then each
    `published` id of the prefix no source yields any more, retired, as the bank last held it
    (FR-011)."""
    mark = prefix(course)
    hand = [dict(i) for i in bank if not str(i.get("id", "")).startswith(mark)]
    previous = {i["id"]: i for i in bank if str(i.get("id", "")).startswith(mark)}
    seen: dict[str, str] = {str(i.get("id")): "a mano" for i in hand}
    new: list[dict] = []
    problems: list[str] = []
    waiting: list[str] = []
    for name, questions in batches:
        for index, raw in enumerate(questions, start=1):
            where = f"{name} #{index}"
            if isinstance(raw, dict) and raw.get("duda"):
                waiting.append(f"{where}: {raw['duda']}")
                continue
            problem = question_problem(course, raw)
            if problem:
                problems.append(f"{where}: {problem}")
                continue
            item = project(course, raw)
            if item["id"] in seen:
                problems.append(f"{where}: la misma pregunta que {seen[item['id']]}")
                continue
            seen[item["id"]] = where
            new.append(item)
    copies: list[dict] = []
    for item in borrowed:
        if item["id"] in seen:
            problems.append(f"{item['id']}: id duplicado")
            continue
        seen[item["id"]] = "copia"
        copies.append(dict(item))
    kept: list[dict] = []
    for ident in published:
        if not ident.startswith(mark) or ident in seen:
            continue
        old = previous.get(ident)
        if old is None:
            problems.append(
                f"{ident}: ya está en el manifiesto y ya no sale de ninguna fuente ni del banco; "
                "un ítem no se borra (spec 008 FR-011)"
            )
            continue
        kept.append({**old, "retired": True})
    return hand + new + copies + kept, problems, waiting


def band(difficulty: int) -> int:
    """0 below 900, 1 from 900 to 1199, 2 from 1200 (check_encargo_03's bands)."""
    return 0 if difficulty < 900 else 1 if difficulty < 1200 else 2


def goal_problems(course: str, questions: list[dict]) -> list[str]:
    """What a course's live new questions (source form) still miss of FR-100's goals."""
    live = [q for q in questions if not q.get("retired") and not q.get("duda")]
    n = len(live)
    problems = []
    if n < MIN_NEW:
        problems.append(f"{course}: {n} preguntas nuevas; la meta es {MIN_NEW}")
    if not n:
        return problems
    per_topic = Counter(q["topic"] for q in live)
    for topic in TOPICS[course]:
        if per_topic[topic] < MIN_PER_TOPIC:
            problems.append(f"{course}: «{topic}» tiene {per_topic[topic]}; mínimo {MIN_PER_TOPIC}")
    bands = Counter(band(q["difficulty"]) for q in live)
    if min(bands[0], bands[1], bands[2]) < n / 5:
        problems.append(f"{course}: cada franja de dificultad necesita un quinto ({dict(bands)})")
    demand = Counter(q["demanda"] for q in live)
    if demand["rutina"] > n / 2:
        problems.append(f"{course}: más de la mitad son rutina ({demand['rutina']}/{n})")
    for kind, share in SHARES.items():
        if demand[kind] < share * n:
            problems.append(f"{course}: {kind} {demand[kind]}/{n}; se pide al menos {share:.0%}")
    return problems

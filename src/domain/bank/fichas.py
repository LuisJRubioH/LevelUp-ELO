"""Spec 008 delivery FC: the content cards («fichas») of the 10.° and 11.° map.

A ficha is a Markdown file in `Implementacion/fichas_10_11/` named `<id>_<slug>.md` — a short
explanation, a worked example and the typical error of one subtopic of the map
(`Implementacion/MAPA_CONTENIDO_10_11.md`, supuesto [S5]). This module reads one into the
structure the student's screen draws, and checks it against the map's closed lists
(`mapa_10_11.py`). Pure: `api/fichas.py` reads the folder.

What reaches the student never carries an internal code: neither the map's ids (`T10.F2`) nor the
error's catalogue tag, which stays in the file for the authors (FR-087).

Delivery LE: the same folder holds the map's entry lessons without a rating (one per topic since EN;
map assumption [S6]). A lesson says where it goes with «**Va en:** «Curso» → Tema» instead of
«Para practicar», and its sections are free: `parse_lesson` reads them in order (FR-090).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from src.domain.bank.mapa_10_11 import MAPS, map_problem

# The course a ficha's «Para practicar» names, by its display name.
COURSE_BY_NAME = {
    "Trigonometría y Geometría Analítica": "trigonometria",
    "Precálculo y cálculo": "precalculo_calculo",
    "Estadística 10.°": "estadistica_10",  # spec 008 ES (FR-108)
    "Estadística 11.°": "estadistica_11",
}

_ID = re.compile(r"^(?:T10|C11|E10|E11)\.[A-Z]\d+$")
_FILE = re.compile(r"^((?:T10|C11|E10|E11)\.[A-Z]\d+)_[a-z0-9_]+\.md$")
# A map id the text cites in passing, «(T10.F2)» or «(C11.F4)»: an internal code.
_CITED_ID = re.compile(r"\s*\((?:T10|C11|E10|E11)\.[A-Z]\d+\)")
_PRACTICE = re.compile(r"«(?P<course>[^»]+)»\s*→\s*(?P<topic>[^→]+?)\s*→\s*\*(?P<sub>[^*]+)\*")
_LESSON_MARK = "**Va en:**"
_PLACE = re.compile(r"^«(?P<course>[^»]+)»\s*→\s*(?P<topic>[^→]+?)\.?$")
# A catalogue tag a lesson names in passing for its authors: «(`etiqueta`)».
_INLINE_TAG = re.compile(r"\s*\(`[a-z0-9_]+`\)")
# A picture of the lesson art, alone on its line: «![KatIA mide la costa](/leccion/08-trig10/x.webp)».
_IMAGE = re.compile(r"^!\[(?P<alt>[^\]]+)\]\((?P<src>/leccion/[a-z0-9_-]+/[a-z0-9_-]+\.webp)\)$")
_ERROR_TAG = re.compile(r"^`(?P<tag>[a-z0-9_]+)`\s*[—-]\s*(?P<quote>.+)$", re.S)


@dataclass
class Ficha:
    id: str
    title: str
    course_id: str
    topic: str
    subtopic: str
    purpose: str
    prerequisites: str
    idea: list[dict]
    example: list[dict]
    error_title: str
    error_quote: str
    error_body: list[dict]
    error_tag: str = field(repr=False)

    def public(self) -> dict:
        """What the student's screen receives: every section, no catalogue tag (FR-087)."""
        return {
            "id": self.id,
            "title": self.title,
            "topic": self.topic,
            "subtopic": self.subtopic,
            "purpose": self.purpose,
            "prerequisites": self.prerequisites,
            "idea": self.idea,
            "example": self.example,
            "error": {
                "title": self.error_title,
                "quote": self.error_quote,
                "body": self.error_body,
            },
        }

    def ref(self) -> dict:
        return {"id": self.id, "title": self.title, "subtopic": self.subtopic}


class FichaError(ValueError):
    """A ficha that does not follow the format (FR-085)."""


def _clean(text: str) -> str:
    return _CITED_ID.sub("", " ".join(text.split()))


def blocks(markdown: str) -> list[dict]:
    """The paragraphs, lists and display formulas of a section, each joined onto one line.

    A block is `{"kind": "p" | "math" | "ul" | "ol", "text": …}` for a paragraph or a
    formula and `{"kind": …, "items": […]}` for a list. Inline marks (`**`, `*`, `$`) stay in
    the text: the screen draws them.

    A table (delivery LE) is `{"kind": "table", "header": […], "rows": [[…], …]}`: its first row is
    the header and the `|---|` row under it is dropped.

    A picture (delivery LI) is a line of its own, `![alt](/leccion/<folder>/<file>.webp)`, read as
    `{"kind": "image", "src": …, "alt": …}`: the art the frontend serves, by its URL path.
    """
    out: list[dict] = []
    para: list[str] = []
    items: list[str] | None = None
    table: list[list[str]] | None = None
    kind = ""

    def flush() -> None:
        nonlocal para, items, table
        if para:
            out.append({"kind": "p", "text": _clean(" ".join(para))})
            para = []
        if items is not None:
            out.append({"kind": kind, "items": [_clean(i) for i in items]})
            items = None
        if table is not None:
            out.append({"kind": "table", "header": table[0], "rows": table[1:]})
            table = None

    for raw in markdown.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("|") and line.endswith("|") and len(line) > 1:
            if table is None:
                flush()
                table = []
            # `\|` is a bar inside a cell, not a border.
            raw_cells = line.replace("\\|", "\0")[1:-1].split("|")
            cells = [_clean(c.replace("\0", "|")) for c in raw_cells]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                table.append(cells)
            continue
        if table is not None:
            flush()
        picture = _IMAGE.match(line)
        if picture:
            flush()
            out.append({"kind": "image", "src": picture["src"], "alt": _clean(picture["alt"])})
            continue
        if line.startswith("$$") and line.endswith("$$") and len(line) > 4:
            flush()
            out.append({"kind": "math", "text": line[2:-2].strip()})
            continue
        bullet = re.match(r"^(-|\d+\.)\s+(.*)$", line)
        if bullet:
            this_kind = "ul" if bullet.group(1) == "-" else "ol"
            if para or (items is not None and kind != this_kind):
                flush()
            if items is None:
                items, kind = [], this_kind
            items.append(bullet.group(2))
            continue
        if items is not None and raw.startswith((" ", "\t")):
            items[-1] += " " + line
            continue
        if items is not None:
            flush()
        para.append(line)
    flush()
    return out


def _lead(body: str, label: str) -> tuple[str, str]:
    """The text of a `**Label.**` paragraph, and the body with that paragraph removed."""
    match = re.search(rf"\*\*{re.escape(label)}[.:]?\*\*\s*(.+?)(?:\n\s*\n|\Z)", body, re.S)
    if not match:
        raise FichaError(f"falta «{label}»")
    return _clean(match.group(1)), body[: match.start()] + body[match.end() :]


def parse_ficha(text: str, file_name: str = "") -> Ficha:
    """Reads one ficha (README § «Formato de una ficha»); FichaError when it does not follow it."""
    head = re.match(r"^#\s+(\S+)\s+·\s+(.+)$", text.strip().splitlines()[0])
    if not head or not _ID.match(head.group(1)):
        raise FichaError("la primera línea debe ser «# <id> · <subtema>»")
    fid, title = head.group(1), head.group(2).strip()
    if file_name:
        named = _FILE.match(file_name)
        if not named or named.group(1) != fid:
            raise FichaError(f"el archivo {file_name} no lleva el id {fid}")

    parts = re.split(r"^##\s+", text, flags=re.M)
    intro, sections = parts[0], {}
    for part in parts[1:]:
        heading, _, body = part.partition("\n")
        sections[heading.strip()] = body
    purpose, intro = _lead(intro, "Para qué")
    prerequisites, _ = _lead(intro, "Antes de empezar")

    idea = sections.get("La idea")
    example = sections.get("Ejemplo resuelto")
    error_key = next((k for k in sections if k.startswith("Error típico")), None)
    if idea is None or example is None or error_key is None:
        raise FichaError("faltan secciones: «La idea», «Ejemplo resuelto» y «Error típico: …»")
    error_title = error_key.partition(":")[2].strip()
    if not error_title:
        raise FichaError("«Error típico» necesita su título: «## Error típico: …»")

    error_text = sections[error_key]
    practice, error_text = _lead(error_text, "Para practicar")
    target = _PRACTICE.search(practice)
    if not target:
        raise FichaError("«Para practicar» debe decir «Curso» → Tema → *subtema*")
    course_id = COURSE_BY_NAME.get(target.group("course").strip())
    if course_id is None:
        raise FichaError(f"curso desconocido en «Para practicar»: {target.group('course')!r}")
    topic, subtopic = _clean(target.group("topic")), _clean(target.group("sub"))
    problem = map_problem(topic, subtopic, course_id)
    if problem:
        raise FichaError(problem)

    error_blocks = blocks(error_text)
    first = error_blocks[0] if error_blocks else {}
    tagged = _ERROR_TAG.match(first.get("text", "")) if first.get("kind") == "p" else None
    if not tagged:
        raise FichaError("«Error típico» empieza con `etiqueta` — «ejemplo del error»")

    return Ficha(
        id=fid,
        title=title,
        course_id=course_id,
        topic=topic,
        subtopic=subtopic,
        purpose=purpose,
        prerequisites=prerequisites,
        idea=blocks(idea),
        example=blocks(example),
        error_title=error_title,
        error_quote=tagged.group("quote").strip(),
        error_body=error_blocks[1:],
        error_tag=tagged.group("tag"),
    )


@dataclass
class Lesson:
    """Delivery LE: an entry lesson without a rating, placed at the start of a topic (FR-090)."""

    id: str
    title: str
    course_id: str
    topic: str
    purpose: str
    prerequisites: str
    intro: list[dict]
    sections: list[dict]
    # Spec 008 FR-178: the three opening questions, when the lesson has them (load_warmups).
    warmup: list[dict] = field(default_factory=list)

    def public(self) -> dict:
        """What the student's screen receives: no catalogue tag, no map id (FR-092)."""
        return {
            "id": self.id,
            "title": self.title,
            "topic": self.topic,
            "purpose": self.purpose,
            "prerequisites": self.prerequisites,
            "intro": self.intro,
            "sections": self.sections,
            "warmup": self.warmup,
        }

    def ref(self) -> dict:
        return {"id": self.id, "title": self.title, "subtopic": "", "kind": "lesson"}


def is_lesson(text: str) -> bool:
    """A file of the folder is a lesson when its opening (before any `##`) says where it goes."""
    return _LESSON_MARK in re.split(r"^##\s+", text, maxsplit=1, flags=re.M)[0]


def _lesson_blocks(markdown: str) -> list[dict]:
    """A lesson's blocks with the tags it names for its authors, «(`etiqueta`)», taken out."""
    found = blocks(_INLINE_TAG.sub("", markdown))
    if any(b["kind"] == "p" and b["text"].startswith("![") for b in found):
        raise FichaError(
            "una imagen va sola en su línea: «![texto](/leccion/<carpeta>/<archivo>.webp)»"
        )
    if "`" in repr(found):
        raise FichaError("una etiqueta en una lección va entre paréntesis: «(`etiqueta`)»")
    return found


def parse_lesson(text: str, file_name: str = "") -> Lesson:
    """Reads one entry lesson (README § «Formato de una lección de entrada»); FichaError when it
    does not follow it."""
    lines = text.strip().splitlines()
    head = re.match(r"^#\s+(\S+)\s+·\s+(.+)$", lines[0])
    if not head or not _ID.match(head.group(1)):
        raise FichaError("la primera línea debe ser «# <id> · <título>»")
    lid, title = head.group(1), head.group(2).strip()
    if file_name:
        named = _FILE.match(file_name)
        if not named or named.group(1) != lid:
            raise FichaError(f"el archivo {file_name} no lleva el id {lid}")

    parts = re.split(r"^##\s+", "\n".join(lines[1:]), flags=re.M)
    intro = parts[0]
    purpose, intro = _lead(intro, "Para qué")
    prerequisites, intro = _lead(intro, "Antes de empezar")
    place_text, intro = _lead(intro, "Va en")
    place = _PLACE.match(place_text)
    if not place:
        raise FichaError("«Va en» debe decir «Curso» → Tema")
    course_id = COURSE_BY_NAME.get(place.group("course").strip())
    if course_id is None:
        raise FichaError(f"curso desconocido en «Va en»: {place.group('course')!r}")
    topic = _clean(place.group("topic"))
    if topic not in MAPS[course_id][1]:
        raise FichaError(f"tema {topic!r} no está en el mapa de {MAPS[course_id][0]}")

    sections = []
    for part in parts[1:]:
        heading, _, body = part.partition("\n")
        sections.append({"title": _clean(heading), "blocks": _lesson_blocks(body)})
    if not sections:
        raise FichaError("una lección necesita al menos una sección «## …»")

    return Lesson(
        id=lid,
        title=title,
        course_id=course_id,
        topic=topic,
        purpose=_INLINE_TAG.sub("", purpose),
        prerequisites=_INLINE_TAG.sub("", prerequisites),
        intro=_lesson_blocks(intro),
        sections=sections,
    )


def load_lessons(files: dict[str, str]) -> dict[str, Lesson]:
    """Every entry lesson of the folder (file name → text) by id; FichaError on a bad one."""
    lessons: dict[str, Lesson] = {}
    for name in sorted(files):
        if name == "README.md" or not name.endswith(".md") or not is_lesson(files[name]):
            continue
        try:
            lesson = parse_lesson(files[name], name)
        except FichaError as exc:
            raise FichaError(f"{name}: {exc}") from exc
        if lesson.id in lessons:
            raise FichaError(f"{name}: el id {lesson.id} ya es de otra lección")
        lessons[lesson.id] = lesson
    return lessons


WARMUP_SIZE = 3


def load_warmups(data: dict, lessons: dict[str, Lesson]) -> dict[str, list[dict]]:
    """Spec 008 FR-178: the opening questions of `preguntas_iniciales.json` (`{"lecciones": {id:
    [question, …]}}`), checked. A question is `{"stem", "options", "answer", "why"}`: two to four
    different options, `answer` the index of the right one. Each listed lesson exists and has
    exactly three. FichaError on anything else, so a bad file stops the API and fails CI."""
    out: dict[str, list[dict]] = {}
    for lesson_id, questions in (data.get("lecciones") or {}).items():
        where = f"preguntas iniciales de {lesson_id}"
        if lesson_id not in lessons:
            raise FichaError(f"{where}: no hay una lección con ese id")
        if not isinstance(questions, list) or len(questions) != WARMUP_SIZE:
            raise FichaError(f"{where}: deben ser {WARMUP_SIZE} preguntas")
        clean = []
        for n, q in enumerate(questions, 1):
            stem, options = str(q.get("stem", "")).strip(), q.get("options")
            answer, why = q.get("answer"), str(q.get("why", "")).strip()
            if not stem or not why:
                raise FichaError(f"{where}, pregunta {n}: le falta el enunciado o el porqué")
            if not isinstance(options, list) or not 2 <= len(options) <= 4:
                raise FichaError(f"{where}, pregunta {n}: lleva de 2 a 4 opciones")
            options = [str(o).strip() for o in options]
            if any(not o for o in options) or len(set(options)) != len(options):
                raise FichaError(f"{where}, pregunta {n}: hay una opción vacía o repetida")
            is_index = isinstance(answer, int) and not isinstance(answer, bool)
            if not is_index or not 0 <= answer < len(options):
                raise FichaError(f"{where}, pregunta {n}: la respuesta no es una de sus opciones")
            clean.append({"stem": stem, "options": options, "answer": answer, "why": why})
        out[lesson_id] = clean
    return out


def load_fichas(files: dict[str, str]) -> dict[str, Ficha]:
    """Every ficha of the folder (file name → text) by id. FichaError on a bad one, or on two
    for one subtopic. The folder's README is not a ficha."""
    fichas: dict[str, Ficha] = {}
    seen: dict[tuple[str, str, str], str] = {}
    for name in sorted(files):
        if name == "README.md" or not name.endswith(".md") or is_lesson(files[name]):
            continue  # a lesson is read by load_lessons (delivery LE)
        try:
            ficha = parse_ficha(files[name], name)
        except FichaError as exc:
            raise FichaError(f"{name}: {exc}") from exc
        key = (ficha.course_id, ficha.topic, ficha.subtopic)
        if key in seen:
            raise FichaError(f"{name}: el subtema ya tiene la ficha {seen[key]}")
        seen[key], fichas[ficha.id] = ficha.id, ficha
    return fichas


def by_subtopic(fichas: dict[str, Ficha]) -> dict[tuple[str, str], Ficha]:
    """(topic, subtopic) → its ficha. Topics are unique across the mapped courses, and an
    olympiad copy keeps its source's topic and subtopic, so the pair finds the ficha in any course
    whose items carry it (O11)."""
    return {(f.topic, f.subtopic): f for f in fichas.values()}

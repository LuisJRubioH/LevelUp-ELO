"""Spec 008 delivery FC: the content cards («fichas») of the 10.° and 11.° map.

A ficha is a Markdown file in `Implementacion/fichas_10_11/` named `<id>_<slug>.md` — a short
explanation, a worked example and the typical error of one subtopic of the map
(`Implementacion/MAPA_CONTENIDO_10_11.md`, supuesto [S5]). This module reads one into the
structure the student's screen draws, and checks it against the map's closed lists
(`mapa_10_11.py`). Pure: `api/fichas.py` reads the folder.

What reaches the student never carries an internal code: neither the map's ids (`T10.F2`) nor the
error's catalogue tag, which stays in the file for the authors (FR-086).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from src.domain.bank.mapa_10_11 import map_problem

# The course a ficha's «Para practicar» names, by its display name.
COURSE_BY_NAME = {
    "Trigonometría y Geometría Analítica": "trigonometria",
    "Precálculo y cálculo": "precalculo_calculo",
}

_ID = re.compile(r"^(?:T10|C11)\.[A-Z]\d+$")
_FILE = re.compile(r"^((?:T10|C11)\.[A-Z]\d+)_[a-z0-9_]+\.md$")
# A map id the text cites in passing, «(T10.F2)» or «(C11.F4)»: an internal code.
_CITED_ID = re.compile(r"\s*\((?:T10|C11)\.[A-Z]\d+\)")
_PRACTICE = re.compile(r"«(?P<course>[^»]+)»\s*→\s*(?P<topic>[^→]+?)\s*→\s*\*(?P<sub>[^*]+)\*")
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
        """What the student's screen receives: every section, no catalogue tag (FR-086)."""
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
    """A ficha that does not follow the format (FR-084)."""


def _clean(text: str) -> str:
    return _CITED_ID.sub("", " ".join(text.split()))


def blocks(markdown: str) -> list[dict]:
    """The paragraphs, lists and display formulas of a section, each joined onto one line.

    A block is `{"kind": "p" | "math" | "ul" | "ol", "text": …}` for a paragraph or a
    formula and `{"kind": …, "items": […]}` for a list. Inline marks (`**`, `*`, `$`) stay in
    the text: the screen draws them.
    """
    out: list[dict] = []
    para: list[str] = []
    items: list[str] | None = None
    kind = ""

    def flush() -> None:
        nonlocal para, items
        if para:
            out.append({"kind": "p", "text": _clean(" ".join(para))})
            para = []
        if items is not None:
            out.append({"kind": kind, "items": [_clean(i) for i in items]})
            items = None

    for raw in markdown.splitlines():
        line = raw.strip()
        if not line:
            flush()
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


def load_fichas(files: dict[str, str]) -> dict[str, Ficha]:
    """Every ficha of the folder (file name → text) by id. FichaError on a bad one, or on two
    for one subtopic. The folder's README is not a ficha."""
    fichas: dict[str, Ficha] = {}
    seen: dict[tuple[str, str, str], str] = {}
    for name in sorted(files):
        if name == "README.md" or not name.endswith(".md"):
            continue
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

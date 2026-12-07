"""
Spec 008 delivery IM (FR-050 … FR-055): the olympiad's unseen questions, imported by the admin.

The committee hands a JSON file — a list of questions, or `{"items": [...]}` — each with its grade
(6–11), topic, statement (LaTeX in `$…$`), options, the correct option (one of them, verbatim),
its difficulty on the platform's scale (an integer in 400–2000, FR-010) and, optionally, a
subtopic and the file name of an image sent with it. Every question goes to the olympiad course of
its grade, reserved for templates (FR-035): no practice, no diagnostic, no League ever shows it.

Its id is derived from its grade, statement and options (`OLI<g>-IN-<hash>`), so importing the same
file again changes nothing — the question "exists". A question still marked `"borrador"` (delivery
BR: a draft `scripts/draft_olympiad_items.py` wrote) is refused until the committee removes the
mark. Pure: no I/O.
"""

from __future__ import annotations

import hashlib
import unicodedata

from src.domain.bank.olympiad import OLYMPIAD_GRADES, olympiad_course
from src.domain.bank.rules import difficulty_problem

MAX_ITEMS = 1500
MAX_OPTIONS = 6
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".gif")

CREATE, EXISTS, ERROR = "create", "exists", "error"


def _norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def imported_id(grade: str, content: str, options: list[str]) -> str:
    """A question's id: the same statement and options in the same grade, the same id."""
    key = "\n".join([grade, _norm(content), *(_norm(o) for o in options)])
    return f"OLI{grade}-IN-{hashlib.sha256(key.encode()).hexdigest()[:10]}"


def _text(value) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _problem(raw, images: set[str], unreadable: set[str]) -> tuple[str | None, dict | None]:
    if not isinstance(raw, dict):
        return "No es un objeto con los campos de la pregunta.", None
    if "borrador" in raw:  # FR-059: a draft is imported only once the committee has reviewed it
        return "Es un borrador: revísalo y borra la línea «borrador».", None
    grade = str(raw.get("grade", "")).strip()
    if grade not in OLYMPIAD_GRADES:
        return "El grado debe ser 6, 7, 8, 9, 10 u 11.", None
    topic, content = _text(raw.get("topic")), _text(raw.get("content"))
    if topic is None:
        return "Falta el tema (topic).", None
    if content is None:
        return "Falta el enunciado (content).", None
    options = raw.get("options")
    if not isinstance(options, list) or not all(_text(o) for o in options):
        return "Las opciones (options) deben ser una lista de textos.", None
    options = [o.strip() for o in options]
    if not 2 <= len(options) <= MAX_OPTIONS:
        return f"Debe haber de 2 a {MAX_OPTIONS} opciones.", None
    if len({_norm(o) for o in options}) != len(options):
        return "Hay opciones repetidas.", None
    correct = _text(raw.get("correct_option"))
    if correct is None or correct not in options:
        return "La respuesta correcta (correct_option) debe ser una de las opciones, igual.", None
    problem = difficulty_problem(raw.get("difficulty"))
    if problem is not None:
        return problem, None
    image = raw.get("image")
    if image is not None:
        image = _text(image)
        if image is None or not image.lower().endswith(IMAGE_EXTENSIONS):
            return "La imagen (image) debe ser el nombre de un archivo PNG, JPG, WebP o GIF.", None
        if image in unreadable:
            return f"La imagen «{image}» no se pudo leer.", None
        if image not in images:
            return f"No se envió la imagen «{image}».", None
    subtopic = raw.get("subtopic")
    if subtopic is not None and _text(subtopic) is None:
        return "El subtema (subtopic), si va, debe ser un texto.", None
    return None, {
        "id": imported_id(grade, content, options),
        "grade": grade,
        "course_id": olympiad_course(grade),
        "topic": topic,
        "subtopic": _text(subtopic),
        "content": content,
        "options": options,
        "correct_option": correct,
        "difficulty": raw["difficulty"],
        "image": image,
    }


def file_items(data) -> list | None:
    """The questions of a parsed file: a list, or the `items` of an object; None otherwise."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        return data["items"]
    return None


def import_plan(
    raw_items: list, images: set[str], existing_ids: set[str], unreadable: set[str] = frozenset()
) -> list[dict]:
    """One row per question, in the file's order: `create`, `exists` (already in the bank, by its
    id) or `error` with the reason. A question repeated in the file is an error after the first.
    `images` are the files sent that could be read; `unreadable`, those sent that could not."""
    rows, seen = [], set()
    for index, raw in enumerate(raw_items, start=1):
        problem, item = _problem(raw, images, unreadable)
        if item is None:
            rows.append({"index": index, "result": ERROR, "message": problem})
            continue
        base = {"index": index, "id": item["id"], "grade": item["grade"], "topic": item["topic"]}
        if item["id"] in seen:
            rows.append({**base, "result": ERROR, "message": "Pregunta repetida en el archivo."})
            continue
        seen.add(item["id"])
        if item["id"] in existing_ids:
            rows.append({**base, "result": EXISTS, "message": None})
            continue
        rows.append({**base, "result": CREATE, "message": None, "item": item})
    return rows

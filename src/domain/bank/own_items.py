"""
Spec 008 delivery MB (FR-170 … FR-175): a teacher's own question bank.

A teacher writes their questions one by one, for the courses of their groups. A question is
complete — it may go in an exam — when nothing is missing; otherwise it is kept as a draft that
names what it lacks. What no draft may hold (a text too long, too many options, an unknown topic)
is refused. Pure: no I/O.
"""

from __future__ import annotations

import re
import unicodedata

from src.domain.bank.rules import DIFFICULTY_RANGE

MIN_OPTIONS = 2
MAX_OPTIONS = 6
MAX_CONTENT = 4000
MAX_OPTION = 600
MAX_ALT = 300
IMAGE_SIZES = ("small", "medium", "wide")
DEFAULT_IMAGE_SIZE = "medium"

_FORMULA = re.compile(r"(?<!\\)\$(?:\\\$|[^$])*(?<!\\)\$")


def _same(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def formula_problem(text: str) -> str | None:
    """What keeps the formulas of `text` from being drawn, as the teacher reads it: a `$` with no
    pair, or a formula whose braces do not close. The browser draws them before saving; this is
    the server's own check."""
    if len(re.findall(r"(?<!\\)\$", text)) % 2:
        return "falta cerrar una fórmula con $"
    for formula in _FORMULA.findall(text):
        depth = 0
        for brace in re.findall(r"(?<!\\)[{}]", formula):
            depth += 1 if brace == "{" else -1
            if depth < 0:
                break
        if depth:
            return "falta cerrar una llave en una fórmula"
    return None


def refusal(question: dict, topics: list[str]) -> str | None:
    """Why the question cannot be kept, not even as a draft; None when it can. `topics` are the
    course's own: a question with another topic would count in no report."""
    options = question["options"]
    if len(question["content"]) > MAX_CONTENT:
        return f"El enunciado pasa de {MAX_CONTENT} caracteres."
    if len(options) > MAX_OPTIONS:
        return f"Una pregunta lleva hasta {MAX_OPTIONS} opciones."
    if any(len(option) > MAX_OPTION for option in options):
        return f"Una opción pasa de {MAX_OPTION} caracteres."
    if len(question.get("image_alt") or "") > MAX_ALT:
        return f"La descripción de la imagen pasa de {MAX_ALT} caracteres."
    if question.get("image_size") not in IMAGE_SIZES:
        return "El tamaño de la imagen no es válido."
    if question["topic"] and question["topic"] not in topics:
        return "Ese tema no es de la materia."
    low, high = DIFFICULTY_RANGE
    if type(question["difficulty"]) is not int or not low <= question["difficulty"] <= high:
        return "La dificultad no es válida."
    correct = question.get("correct_index")
    if correct is not None and not 0 <= correct < len(options):
        return "La respuesta correcta debe ser una de las opciones."
    return None


def missing(question: dict) -> list[str]:
    """What the question lacks to go in an exam, one phrase each; empty when it is complete."""
    lacks = []
    options = question["options"]
    if not question["topic"]:
        lacks.append("falta elegir el tema")
    if not question["content"].strip():
        lacks.append("falta el enunciado")
    if len(options) < MIN_OPTIONS:
        lacks.append(f"faltan opciones: mínimo {MIN_OPTIONS}")
    if any(not option.strip() for option in options):
        lacks.append("hay una opción vacía")
    written = [_same(option) for option in options if option.strip()]
    if len(set(written)) != len(written):
        lacks.append("hay dos opciones iguales")
    if question.get("correct_index") is None:
        lacks.append("falta marcar la respuesta correcta")
    for text in (question["content"], *options):
        problem = formula_problem(text)
        if problem and problem not in lacks:
            lacks.append(problem)
    return lacks


def is_blank(question: dict) -> bool:
    """Nothing written yet: there is no draft to keep."""
    return not question["content"].strip() and not any(o.strip() for o in question["options"])

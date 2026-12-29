"""
Spec 008 deliveries MB and MC (FR-170 … FR-176): a teacher's own question bank.

A teacher writes their questions one by one, for the courses of their groups. A question is
complete — it may go in an exam — when nothing is missing; otherwise it is kept as a draft that
names what it lacks. What no draft may hold (a text too long, too many options, an unknown topic)
is refused.

An option is a text, and one that is an image is a text too (MC): `![description](address)`, with
the address of an image the API keeps; any other address is plain text, so no option ever loads a
picture from another site. Every reader of options — the exam, its grading, its results —
compares them as texts, so an image is marked, stored and graded as any other option.
Pure: no I/O.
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
_OPTION_IMAGE = re.compile(r"!\[([^\[\]\n]*)\]\((api/item-images/[0-9a-f]{32})\)")
_NEW_IMAGE = re.compile(r"!\[([^\[\]\n]*)\]\(nueva:(\d)\)")


def option_image(option: str) -> tuple[str, str] | None:
    """(description, address) of an option that is an image; None for one that is text."""
    match = _OPTION_IMAGE.fullmatch(option.strip())
    return (match[1], match[2]) if match else None


def image_option(description: str, address: str) -> str:
    """The option that shows the image at `address` (the inverse of `option_image`)."""
    words = re.sub(r"[\[\]]", " ", description).split()
    return f"![{' '.join(words)}]({address})"


def new_image(option: str) -> tuple[str, int] | None:
    """(description, number) of an option whose image travels with the request: `nueva:<n>` in
    place of the address, n being its place among the request's files."""
    match = _NEW_IMAGE.fullmatch(option.strip())
    return (match[1], int(match[2])) if match else None


def _same(option: str) -> str:
    """What makes two options the same: their text, or the image whatever its description."""
    image = option_image(option)
    return image[1] if image else " ".join(unicodedata.normalize("NFC", option).split())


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
    if any(len(option) > MAX_OPTION for option in options if not option_image(option)):
        return f"Una opción pasa de {MAX_OPTION} caracteres."
    alts = [image[0] for image in map(option_image, options) if image]
    if any(len(alt) > MAX_ALT for alt in (question.get("image_alt") or "", *alts)):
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
    for text in (question["content"], *(o for o in options if not option_image(o))):
        problem = formula_problem(text)
        if problem and problem not in lacks:
            lacks.append(problem)
    return lacks


def is_blank(question: dict) -> bool:
    """Nothing written yet: there is no draft to keep."""
    return not question["content"].strip() and not any(o.strip() for o in question["options"])

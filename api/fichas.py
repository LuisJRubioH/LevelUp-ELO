"""Spec 008 delivery FC: the content cards of the 10.° and 11.° map, read once per process.

The files live in `Implementacion/fichas_10_11/` (their authors' folder); the format and its
checks are `src/domain/bank/fichas.py`. A bad ficha stops the API from serving any (it raises on
first use) and fails CI first (`tests/unit/domain/test_spec008_fc_fichas.py`).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from src.domain.bank.fichas import (
    Ficha,
    Lesson,
    by_subtopic,
    load_fichas,
    load_lessons,
    load_warmups,
)

FICHAS_DIR = Path(__file__).resolve().parents[1] / "Implementacion" / "fichas_10_11"
# The frontend's served art (`/leccion/...`), in the same checkout as the API.
PUBLIC_DIR = Path(__file__).resolve().parents[1] / "frontend" / "public"
# Spec 008 FR-178: the three opening questions of the entry lessons that have them.
WARMUP_FILE = FICHAS_DIR / "preguntas_iniciales.json"


def read_folder(folder: Path = FICHAS_DIR) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.md")}


@lru_cache(maxsize=1)
def fichas() -> dict[str, Ficha]:
    return load_fichas(read_folder())


@lru_cache(maxsize=1)
def lessons() -> dict[str, Lesson]:
    """Delivery LE: the entry lessons without a rating of the same folder (FR-090). Delivery LI:
    a picture whose art is not drawn yet is left out, so the slot waits in the file (FR-112)."""
    found = load_lessons(read_folder())
    for lesson in found.values():
        drop_missing_pictures(lesson)
    if WARMUP_FILE.is_file():
        warmups = load_warmups(json.loads(WARMUP_FILE.read_text(encoding="utf-8")), found)
        for lesson_id, questions in warmups.items():
            found[lesson_id].warmup = questions
    return found


def drop_missing_pictures(lesson: Lesson, public: Path = PUBLIC_DIR) -> Lesson:
    """Removes, in place, the picture blocks whose file `public` does not hold."""

    def served(block: dict) -> bool:
        return block["kind"] != "image" or (public / block["src"].lstrip("/")).is_file()

    lesson.intro = [b for b in lesson.intro if served(b)]
    for section in lesson.sections:
        section["blocks"] = [b for b in section["blocks"] if served(b)]
    return lesson


def ficha_for(topic: str | None, subtopic: str | None) -> Ficha | None:
    """The ficha of an item's (topic, subtopic), or None."""
    if not topic or not subtopic:
        return None
    return _by_subtopic().get((topic, subtopic))


@lru_cache(maxsize=1)
def _by_subtopic() -> dict[tuple[str, str], Ficha]:
    return by_subtopic(fichas())

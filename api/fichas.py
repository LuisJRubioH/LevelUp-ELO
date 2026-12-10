"""Spec 008 delivery FC: the content cards of the 10.° and 11.° map, read once per process.

The files live in `Implementacion/fichas_10_11/` (their authors' folder); the format and its
checks are `src/domain/bank/fichas.py`. A bad ficha stops the API from serving any (it raises on
first use) and fails CI first (`tests/unit/domain/test_spec008_fc_fichas.py`).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from src.domain.bank.fichas import Ficha, Lesson, by_subtopic, load_fichas, load_lessons

FICHAS_DIR = Path(__file__).resolve().parents[1] / "Implementacion" / "fichas_10_11"


def read_folder(folder: Path = FICHAS_DIR) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.md")}


@lru_cache(maxsize=1)
def fichas() -> dict[str, Ficha]:
    return load_fichas(read_folder())


@lru_cache(maxsize=1)
def lessons() -> dict[str, Lesson]:
    """Delivery LE: the entry lessons without a rating of the same folder (FR-090)."""
    return load_lessons(read_folder())


def ficha_for(topic: str | None, subtopic: str | None) -> Ficha | None:
    """The ficha of an item's (topic, subtopic), or None."""
    if not topic or not subtopic:
        return None
    return _by_subtopic().get((topic, subtopic))


@lru_cache(maxsize=1)
def _by_subtopic() -> dict[tuple[str, str], Ficha]:
    return by_subtopic(fichas())

"""Spec 008 delivery HN (FR-125): the entry lessons of the pilot unit tell their scene through KatIA.

The owner approved the story of Trigonometry's unit 1 on 2026-12-19 («el guion»): its three entry lessons
keep their history, now told inside the scene by KatIA and the unit's guides, Rodrigo and Inés.
"""

import re

import pytest

from api.fichas import FICHAS_DIR

# lesson → (who speaks in its scene, the history it must keep)
PILOT = {
    "T10.A0": (("KatIA", "Inés"), ("Eratóstenes", "Casa de Contratación")),
    "T10.R0": (("KatIA", "Rodrigo"), ("Tales de Mileto",)),
    "T10.O0": (
        ("KatIA", "Rodrigo", "Inés"),
        ("Gemma Frisius", "Santa María la Antigua del Darién"),
    ),
}


def _scene(lesson_id: str) -> str:
    (path,) = FICHAS_DIR.glob(f"{lesson_id}_*.md")
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^## La escena\n(.*?)^## ", text, re.S | re.M)
    assert match, f"{path.name}: falta «La escena»"
    return " ".join(match.group(1).split())


@pytest.mark.parametrize("lesson_id", sorted(PILOT))
def test_spec008_hn_the_pilot_scenes_are_told_by_katia_and_keep_their_history(lesson_id):
    """FR-125: KatIA and the guide are in the scene, as a character who speaks, and the history stays."""
    scene = _scene(lesson_id)
    speakers, history = PILOT[lesson_id]
    for name in speakers:
        assert name in scene, f"{lesson_id}: {name} no está en la escena"
    assert "«" in scene, f"{lesson_id}: nadie habla en la escena"
    for fact in history:
        assert fact in scene, f"{lesson_id}: la escena perdió «{fact}»"

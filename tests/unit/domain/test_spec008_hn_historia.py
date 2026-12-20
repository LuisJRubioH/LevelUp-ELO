"""Spec 008 deliveries HN, HP, HE (FR-125–127): the route's entry lessons tell their scene through KatIA.

The owner approved the story of Trigonometry's unit 1 on 2026-12-19 («el guion») and asked to go on
with the rest of the course on 2026-12-20 («Seguimos»): its six entry lessons keep their history,
now told inside the scene by KatIA and the unit's guides (Rodrigo, Inés, Sofie, Jan). On 2026-12-20
she chose Precálculo y cálculo next («Seguir con Precálculo»): its five entry lessons follow the same
rule with Tobías, Hanna, Martha and Lotte (FR-126). Then «sigue» for Estadística: its eight entry
lessons, with Sam, Clara, Félix, Bruno, Agnes, Pip, Otto and Rosa (FR-127).
"""

import re

import pytest

from api.fichas import FICHAS_DIR

# lesson → (who speaks in its scene, the history it must keep)
TRIGONOMETRY = {
    "T10.A0": (("KatIA", "Inés"), ("Eratóstenes", "Casa de Contratación")),
    "T10.R0": (("KatIA", "Rodrigo"), ("Tales de Mileto",)),
    "T10.O0": (
        ("KatIA", "Rodrigo", "Inés"),
        ("Gemma Frisius", "Santa María la Antigua del Darién"),
    ),
    "T10.F0": (("KatIA", "Inés"), ("1550", "noria")),
    "T10.I0": (("KatIA", "Sofie"), ("Tycho Brahe", "Claudio Ptolomeo", "Almagesto")),
    "T10.G0": (("KatIA", "Jan"), ("Kepler", "Apolonio de Perga", "René Descartes")),
}

PRECALCULUS = {
    "C11.R0": (("KatIA", "Tobías"), ("al-Juarismi", "*al-jabr*")),
    "C11.F0": (
        ("KatIA", "Hanna", "Tobías"),
        ("1673", "*functio*", "Johann Bernoulli", "Leonhard Euler"),
    ),
    "C11.L0": (("KatIA", "Martha"), ("1665", "Cambridge", "Isaac Newton", "Woolsthorpe")),
    "C11.D0": (("KatIA", "Lotte"), ("Isaac Newton", "1684", "Leibniz", "dy}{dx")),
    "C11.P0": (
        ("KatIA", "Lotte"),
        ("*Nuevo método para los máximos y los mínimos*", "Pierre de Fermat"),
    ),
}

STATISTICS = {
    "E10.M0": (("KatIA", "Sam"), ("Literary Digest", "Alf Landon", "George Gallup")),
    "E10.C0": (("KatIA", "Clara"), ("1835", "Adolphe Quetelet", "hombre promedio")),
    "E10.D0": (("KatIA", "Félix"), ("1977", "John Tukey", "Exploratory Data Analysis")),
    "E10.P0": (("KatIA", "Bruno"), ("1654", "Blaise Pascal", "Pierre de Fermat")),
    "E11.E0": (("KatIA", "Agnes"), ("James Lind", "Salisbury", "Florence Nightingale")),
    "E11.T0": (("KatIA", "Pip"), ("1666", "Leibniz", "arte combinatorio")),
    "E11.P0": (("KatIA", "Otto"), ("1763", "Thomas Bayes", "Richard Price")),
    "E11.R0": (("KatIA", "Rosa"), ("1886", "Francis Galton", "regresión")),
}

SCENES = {**TRIGONOMETRY, **PRECALCULUS, **STATISTICS}


def _scene(lesson_id: str) -> str:
    (path,) = FICHAS_DIR.glob(f"{lesson_id}_*.md")
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^## La escena\n(.*?)^## ", text, re.S | re.M)
    assert match, f"{path.name}: falta «La escena»"
    return " ".join(match.group(1).split())


@pytest.mark.parametrize("lesson_id", sorted(SCENES))
def test_spec008_hn_the_entry_scenes_are_told_by_katia_and_keep_their_history(lesson_id):
    """FR-125–127: KatIA and the guide are in the scene, as a character who speaks, and the history stays."""
    scene = _scene(lesson_id)
    speakers, history = SCENES[lesson_id]
    for name in speakers:
        assert name in scene, f"{lesson_id}: {name} no está en la escena"
    assert "«" in scene, f"{lesson_id}: nadie habla en la escena"
    for fact in history:
        assert fact in scene, f"{lesson_id}: la escena perdió «{fact}»"

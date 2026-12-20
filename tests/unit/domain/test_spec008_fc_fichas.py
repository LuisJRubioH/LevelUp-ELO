"""Spec 008 delivery FC (FR-085): the content cards of the 10.° and 11.° map, read and checked.

Every ficha of `Implementacion/fichas_10_11/` must follow the folder README's format, name a
subtopic on the map's closed lists and a tag of the error catalogue; what the student receives
carries no internal code.
"""

import json
import re
from pathlib import Path

import pytest

from api.fichas import FICHAS_DIR, read_folder
from src.domain.bank.fichas import FichaError, blocks, load_fichas, parse_ficha

_CATALOGUE = (
    Path(__file__).resolve().parents[3] / "Implementacion/encargos/catalogo_errores_10_11.json"
)

_GOOD = """# C11.F5 · Exponencial y logarítmica

**Para qué.** Vas a modelar un crecimiento.

**Antes de empezar.** Potencias; la inversa (C11.F4).

## La idea

Si se **multiplica** por $b$:

$$y=y_0 b^t$$

- Crece: $b=1+r$, y esta línea
  sigue aquí.
- Decrece: $b=1-r$.

## Ejemplo resuelto

*¿Cuándo llega?*

1. Modelo.
2. Despeje.

## Error típico: tratar el porcentaje como fijo

`porcentaje_compuesto_como_lineal` — «suma $75$ cada hora».

**Corrección:** se multiplica.

**Para practicar:** «Precálculo y cálculo» → Funciones → *exponencial y logarítmica*.
"""


def test_spec008_fc_a_ficha_is_read_into_its_sections():
    """FR-085: title, purpose, prerequisites, idea, example, error and practice target."""
    ficha = parse_ficha(_GOOD, "C11.F5_exponencial_y_logaritmica.md")
    assert (ficha.id, ficha.title) == ("C11.F5", "Exponencial y logarítmica")
    assert (ficha.course_id, ficha.topic, ficha.subtopic) == (
        "precalculo_calculo",
        "Funciones",
        "exponencial y logarítmica",
    )
    assert ficha.purpose == "Vas a modelar un crecimiento."
    assert [b["kind"] for b in ficha.idea] == ["p", "math", "ul"]
    assert ficha.idea[2]["items"][0] == "Crece: $b=1+r$, y esta línea sigue aquí."
    assert [b["kind"] for b in ficha.example] == ["p", "ol"]
    assert ficha.error_title == "tratar el porcentaje como fijo"
    assert ficha.error_tag == "porcentaje_compuesto_como_lineal"
    assert ficha.error_quote == "«suma $75$ cada hora»."
    assert ficha.error_body == [{"kind": "p", "text": "**Corrección:** se multiplica."}]


def test_spec008_fc_the_typical_mistake_can_carry_its_picture():
    """The picture of the typical mistake goes on its own line under the tag line (encargo 20)."""
    picture = "![Un gato apila panes iguales](/leccion/09-pc11/c11-f5-trampa-masa.webp)"
    text = _GOOD.replace(
        "— «suma $75$ cada hora».\n", "— «suma $75$ cada hora».\n\n" + picture + "\n"
    )
    ficha = parse_ficha(text, "C11.F5_exponencial_y_logaritmica.md")
    assert ficha.error_tag == "porcentaje_compuesto_como_lineal"
    assert ficha.error_body[0] == {
        "kind": "image",
        "src": "/leccion/09-pc11/c11-f5-trampa-masa.webp",
        "alt": "Un gato apila panes iguales",
    }
    assert ficha.error_body[1] == {"kind": "p", "text": "**Corrección:** se multiplica."}


def test_spec008_fc_the_student_never_receives_an_internal_code():
    """FR-087: no catalogue tag and no map id in what the screen receives."""
    public = parse_ficha(_GOOD).public()
    text = json.dumps(public, ensure_ascii=False)
    assert "porcentaje_compuesto_como_lineal" not in text
    assert public["prerequisites"] == "Potencias; la inversa."
    assert not re.search(r"\((?:T10|C11)\.[A-Z]\d+\)", text)


@pytest.mark.parametrize(
    "change, problem",
    [
        (("**Para qué.** Vas a modelar un crecimiento.\n", ""), "Para qué"),
        (("## Ejemplo resuelto", "## Ejemplo"), "faltan secciones"),
        (("Error típico: tratar el porcentaje como fijo", "Error típico"), "necesita su título"),
        (("`porcentaje_compuesto_como_lineal` — ", ""), "etiqueta"),
        (("*exponencial y logarítmica*", "*logaritmos*"), "lista cerrada"),
        (("→ Funciones →", "→ Funciones reales →"), "no está en el mapa"),
        (("«Precálculo y cálculo»", "«Cálculo»"), "curso desconocido"),
        (("# C11.F5 ·", "# F5 ·"), "primera línea"),
    ],
)
def test_spec008_fc_a_ficha_off_the_format_is_refused(change, problem):
    """FR-085: a missing section, tag or practice target, or one off the map, is an error."""
    with pytest.raises(FichaError, match=problem):
        parse_ficha(_GOOD.replace(*change))


def test_spec008_fc_the_file_name_carries_the_id_and_a_subtopic_has_one_ficha():
    """FR-085: `<id>_<slug>.md`, one ficha per subtopic; the README is not a ficha."""
    with pytest.raises(FichaError, match="no lleva el id"):
        parse_ficha(_GOOD, "C11.F6_exponencial.md")
    twice = {"C11.F5_a.md": _GOOD, "C11.F7_b.md": _GOOD.replace("C11.F5", "C11.F7")}
    with pytest.raises(FichaError, match="ya tiene la ficha C11.F5"):
        load_fichas(twice)
    assert list(load_fichas({"README.md": "# no", "C11.F5_a.md": _GOOD})) == ["C11.F5"]


def test_spec008_fc_blocks_keep_paragraphs_lists_and_formulas_apart():
    assert blocks("uno\ndos\n\n- a\n- b\n1. c\n\n$$x$$\ntres") == [
        {"kind": "p", "text": "uno dos"},
        {"kind": "ul", "items": ["a", "b"]},
        {"kind": "ol", "items": ["c"]},
        {"kind": "math", "text": "x"},
        {"kind": "p", "text": "tres"},
    ]


def test_spec008_fc_every_committed_ficha_follows_the_format():
    """FR-085: the folder's fichas load, each with a tag of the error catalogue."""
    fichas = load_fichas(read_folder(FICHAS_DIR))
    assert {"T10.F3", "T10.F4", "C11.D1", "C11.P2"} <= set(fichas)
    catalogue = _CATALOGUE.read_text(encoding="utf-8")
    for ficha in fichas.values():
        assert f'"{ficha.error_tag}"' in catalogue, ficha.id
        assert ficha.idea and ficha.example and ficha.error_body

"""Spec 008 delivery LE (FR-090, FR-092): the map's entry lessons without a rating, read and checked.

The entry lessons of `Implementacion/fichas_10_11/` (one per topic of the map, FR-102) share the cards' folder and
header but say where they go with «Va en» and keep free sections; the cards' reader skips them.
"""

import json
import re
from pathlib import Path

import pytest

from api.fichas import FICHAS_DIR, drop_missing_pictures, read_folder
from api.ruta import MAP_FILE, STATISTICS_MAP_FILE
from src.domain.bank.fichas import (
    FichaError,
    blocks,
    is_lesson,
    load_fichas,
    load_lessons,
    parse_lesson,
)
from src.domain.bank.mapa_10_11 import (
    ESTADISTICA_10,
    ESTADISTICA_11,
    MAPS,
    PRECALCULO,
    TRIGONOMETRIA,
)
from src.domain.bank.ruta_10_11 import STATISTICS_SECTIONS, parse_route

_GOOD = """# C11.R0 · Repaso corto

*Lección de entrada.*

**Para qué.** Vas a repasar.

**Antes de empezar.** La distributiva (C11.R1).

**Va en:** «Precálculo y cálculo» → Números reales y desigualdades

**Cómo usar esta lección.** Dos paradas.

## 1 · Semejantes

**Error típico** (`combina_no_semejantes`): «$3x^2+4x=7x^3$».

| Paso | Queda |
|---|---|
| 1 | $\\tfrac12$ |

## Soluciones

- (1a) $6a$
"""


def test_spec008_le_a_lesson_is_read_into_its_sections():
    """FR-090: header, place on the map, intro and free sections in order."""
    lesson = parse_lesson(_GOOD, "C11.R0_repaso.md")
    assert (lesson.id, lesson.title) == ("C11.R0", "Repaso corto")
    assert (lesson.course_id, lesson.topic) == (
        "precalculo_calculo",
        "Números reales y desigualdades",
    )
    assert lesson.purpose == "Vas a repasar."
    assert [b["text"] for b in lesson.intro] == [
        "*Lección de entrada.*",
        "**Cómo usar esta lección.** Dos paradas.",
    ]
    assert [s["title"] for s in lesson.sections] == ["1 · Semejantes", "Soluciones"]
    assert lesson.sections[0]["blocks"][1] == {
        "kind": "table",
        "header": ["Paso", "Queda"],
        "rows": [["1", "$\\tfrac12$"]],
    }
    assert lesson.ref() == {
        "id": "C11.R0",
        "title": "Repaso corto",
        "subtopic": "",
        "kind": "lesson",
    }


def test_spec008_le_the_student_never_receives_an_internal_code():
    """FR-092: the tags a lesson names for its authors and the map ids it cites stay out."""
    public = parse_lesson(_GOOD).public()
    text = json.dumps(public, ensure_ascii=False)
    assert "combina_no_semejantes" not in text and "`" not in text
    assert public["prerequisites"] == "La distributiva."
    assert public["sections"][0]["blocks"][0]["text"] == "**Error típico**: «$3x^2+4x=7x^3$»."
    assert not re.search(r"\((?:T10|C11)\.[A-Z]\d+\)", text)


@pytest.mark.parametrize(
    "change, problem",
    [
        (("**Para qué.** Vas a repasar.\n", ""), "Para qué"),
        (("→ Números reales y desigualdades", "→ Números"), "no está en el mapa"),
        (("«Precálculo y cálculo»", "«Cálculo»"), "curso desconocido"),
        (("**Va en:** «Precálculo y cálculo» →", "**Va en:** «Precálculo y cálculo»,"), "Curso"),
        (("(`combina_no_semejantes`):", "`combina_no_semejantes`:"), "entre paréntesis"),
        (("# C11.R0 ·", "# R0 ·"), "primera línea"),
    ],
)
def test_spec008_le_a_lesson_off_the_format_is_refused(change, problem):
    """FR-090: a missing header, a place off the map or a bare tag is an error."""
    with pytest.raises(FichaError, match=problem):
        parse_lesson(_GOOD.replace(*change))


def test_spec008_le_lessons_and_fichas_share_the_folder_apart():
    """FR-090: «Va en» makes a file a lesson; the cards' reader skips it and the lessons' reader
    skips the cards."""
    with pytest.raises(FichaError, match="no lleva el id"):
        parse_lesson(_GOOD, "C11.L0_otro.md")
    assert is_lesson(_GOOD) and not is_lesson("# C11.F5 · x\n\n## La idea\n\n**Va en:** nada")
    files = {"C11.R0_repaso.md": _GOOD, "README.md": "# no"}
    assert list(load_lessons(files)) == ["C11.R0"] and load_fichas(files) == {}


def test_spec008_le_blocks_read_a_table():
    """FR-092: a table keeps its header and rows; a `\\|` is a bar inside a cell."""
    assert blocks("antes\n| a | b |\n|:---|---:|\n| $\\|x\\|$ | 2 |\ndespués") == [
        {"kind": "p", "text": "antes"},
        {"kind": "table", "header": ["a", "b"], "rows": [["$|x|$", "2"]]},
        {"kind": "p", "text": "después"},
    ]


def test_spec008_le_every_committed_lesson_follows_the_format():
    """FR-090: the folder's entry lessons load where the map puts them."""
    lessons = load_lessons(read_folder(FICHAS_DIR))
    assert {k: v.topic for k, v in lessons.items()} == {
        "T10.A0": "Ángulos y su medida",
        "T10.R0": "Triángulo rectángulo",
        "T10.O0": "Triángulos oblicuángulos",
        "T10.F0": "Funciones trigonométricas",
        "T10.I0": "Identidades y ecuaciones trigonométricas",
        "T10.G0": "Geometría analítica y cónicas",
        "C11.R0": "Números reales y desigualdades",
        "C11.F0": "Funciones",
        "C11.L0": "Límites y continuidad",
        "C11.D0": "La derivada",
        "C11.P0": "Aplicaciones de la derivada",
        "E10.M0": "Población, muestra y lectura de datos",
        "E10.C0": "Medidas de tendencia central",
        "E10.D0": "Posición y dispersión",
        "E10.P0": "Probabilidad y experimentos aleatorios",
        "E11.E0": "Diseño de estudios y estimación",
        "E11.T0": "Técnicas de conteo",
        "E11.P0": "Probabilidad condicional y variable aleatoria",
        "E11.R0": "Correlación y regresión",
    }
    for lesson in lessons.values():
        assert lesson.sections and all(s["blocks"] for s in lesson.sections), lesson.id


def test_spec008_le_every_topic_opens_with_its_entry_lesson():
    """FR-102: each topic of the 10.° and 11.° maps and of the statistics map has one entry lesson,
    in its own course; the route carries a step for each lesson and no step without one, right
    before the topic's first subtopic."""
    lessons = load_lessons(read_folder(FICHAS_DIR))
    route = {
        **parse_route(MAP_FILE.read_text(encoding="utf-8")),
        # Delivery EE: Estadística 10.° and 11.° walk their own map, with their own lessons.
        **parse_route(STATISTICS_MAP_FILE.read_text(encoding="utf-8"), STATISTICS_SECTIONS),
    }
    for course in (TRIGONOMETRIA, PRECALCULO, ESTADISTICA_10, ESTADISTICA_11):
        _grade, topics = MAPS[course]
        own = [lesson for lesson in lessons.values() if lesson.course_id == course]
        assert sorted(lesson.topic for lesson in own) == sorted(topics), course
        steps = route[course]
        assert {s.id for s in steps if s.kind == "lesson"} == {lesson.id for lesson in own}
        for lesson in own:
            at = [s.id for s in steps].index(lesson.id)
            first = next(s for s in steps if s.kind == "subtopic" and s.topic == lesson.topic)
            assert steps[at + 1] is first, (lesson.id, first.id)


_PROMPTS = Path(__file__).resolve().parents[3] / "Implementacion" / "image-prompts"


def test_spec008_li_a_picture_line_is_an_image_block():
    """FR-111: a picture alone on its line is an image block; a broken one in a lesson fails."""
    assert blocks("![KatIA mide](/leccion/08-trig10/t10-a0-x-katia.webp)\ntexto") == [
        {"kind": "image", "src": "/leccion/08-trig10/t10-a0-x-katia.webp", "alt": "KatIA mide"},
        {"kind": "p", "text": "texto"},
    ]
    broken = _GOOD.replace(
        "*Lección de entrada.*", "*Lección de entrada.*\n\n![KatIA](/leccion/x/y.png)"
    )
    with pytest.raises(FichaError, match="imagen"):
        parse_lesson(broken)


def test_spec008_li_every_lesson_opens_with_a_prompted_picture():
    """FR-111: each entry lesson has one picture, in its opening, and a prompt names its file;
    a diagram («-esquema-» in its name, its drawing in Implementacion/esquemas/) may go anywhere."""
    prompts = " ".join(p.read_text(encoding="utf-8") for p in _PROMPTS.glob("*.md"))
    sources = {p.stem for p in (FICHAS_DIR.parent / "esquemas").glob("*.svg")}
    for lesson in load_lessons(read_folder(FICHAS_DIR)).values():
        everything = lesson.intro + [b for s in lesson.sections for b in s["blocks"]]
        diagrams = [b for b in everything if b["kind"] == "image" and "-esquema-" in b["src"]]
        pictures = [b for b in lesson.intro if b["kind"] == "image" and b not in diagrams]
        later = [
            b
            for s in lesson.sections
            for b in s["blocks"]
            if b["kind"] == "image" and b not in diagrams
        ]
        assert len(pictures) == 1 and not later, lesson.id
        for d in diagrams:
            assert d["src"].rsplit("/", 1)[1].removesuffix(".webp") in sources, (
                lesson.id,
                d["src"],
            )
        stem = pictures[0]["src"].rsplit("/", 1)[1].removesuffix(".webp")
        assert f"`{stem}.png`" in prompts, (lesson.id, stem)


def test_spec008_li_a_picture_not_drawn_yet_is_left_out(tmp_path):
    """FR-112: the API drops a picture whose WebP is not served, and keeps one that is."""
    text = _GOOD.replace(
        "*Lección de entrada.*",
        "*Lección de entrada.*\n\n![KatIA](/leccion/09-pc11/a-katia.webp)\n\n"
        "![KatIA](/leccion/09-pc11/b-katia.webp)",
    )
    (tmp_path / "leccion" / "09-pc11").mkdir(parents=True)
    (tmp_path / "leccion" / "09-pc11" / "a-katia.webp").write_bytes(b"RIFF")
    lesson = drop_missing_pictures(parse_lesson(text), tmp_path)
    assert [b.get("src") for b in lesson.intro if b["kind"] == "image"] == [
        "/leccion/09-pc11/a-katia.webp"
    ]

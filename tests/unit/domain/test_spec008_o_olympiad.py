"""Spec 008 delivery O (FR-037, FR-038): the olympiad courses — their place in the catalogue and
how a grade's bank is composed, as pure rules."""

from src.domain.bank.catalogue import course_entry, semillero_grade
from src.domain.bank.olympiad import (
    OLYMPIAD_COLEGIO,
    OLYMPIAD_GRADES,
    OLYMPIAD_TOPICS,
    compose,
    copied_items,
    copy_id,
    olympiad_grade,
    source_courses,
)
from src.domain.entities import in_catalogue

SOURCE = {
    "id": "as_8_01",
    "content": "Si $x=2$, ¿cuánto es $x^2$?",
    "difficulty": 900,
    "topic": "Álgebra",
    "subtopic": "Potencias",
    "options": ["2", "4"],
    "correct_option": "4",
    "tags": ["[Enfoque: Hacer]"],
    "image_url": "items/assets/x.png",
}


def test_spec008_o_one_course_per_grade_in_the_semillero_block():
    """FR-037: `olimpiada_<g>` is «Olimpiada <g>.°», block Semillero, grade g, in semillero/."""
    for grade in OLYMPIAD_GRADES:
        entry = course_entry(f"olimpiada_{grade}", f"semillero/olimpiada_{grade}.json")
        assert entry == ("Semillero", f"Olimpiada {grade}.°", grade)
        assert semillero_grade(f"olimpiada_{grade}") == grade
    assert olympiad_grade("olimpiada_12") is None and olympiad_grade("olimpiada_x") is None
    # Outside semillero/ it is not a course the sync reads.
    assert course_entry("olimpiada_8", "olimpiada_8.json") is None


def test_spec008_o_only_a_semillero_student_of_the_grade_has_it():
    """FR-037: in the catalogue of a semillero student of grade g only — the level that carries a
    grade; no grade is ever inferred."""
    assert in_catalogue("semillero", "8", "olimpiada_8", "Semillero")
    assert not in_catalogue("semillero", "9", "olimpiada_8", "Semillero")
    assert not in_catalogue("semillero", None, "olimpiada_8", "Semillero")
    assert not in_catalogue("colegio", None, "olimpiada_8", "Semillero")


def test_spec008_o_each_grade_takes_its_semillero_and_its_colegio_group():
    """FR-038 (user, 2026-12-01): the MEN grade groups; FR-075: 11.° also takes the 11.° course."""
    assert OLYMPIAD_COLEGIO == {
        "6": ("aritmetica_basica",),
        "7": ("aritmetica_basica",),
        "8": ("algebra_basica", "evaluar_para_avanzar_8"),
        "9": ("algebra_basica",),
        "10": ("trigonometria", "algebra_basica"),
        "11": ("trigonometria", "algebra_basica", "precalculo_calculo"),
    }
    assert source_courses("8", ["algebra", "logica"]) == [
        "algebra_semillero_8",
        "logica_semillero_8",
        "algebra_basica",
        "evaluar_para_avanzar_8",
    ]


def test_spec008_o_a_copy_keeps_the_source_under_its_own_id():
    """FR-038: id `OLI<g>-<source id>`, and the source's statement, answer, topic and image."""
    bank, problems = compose("8", [[SOURCE]], [], [], {})

    assert problems == []
    assert bank == [{**SOURCE, "id": "OLI8-as_8_01"}]


def test_spec008_o_reserved_sources_stay_out_and_retired_ones_stay_retired():
    """FR-038: a reserved source is its own course's unseen question; a retired one is copied
    retired."""
    reserved = {**SOURCE, "id": "r1", "reserved": True}
    retired = {**SOURCE, "id": "t1", "retired": True}

    bank, _ = compose("8", [[reserved, retired]], [], [], {})

    assert [i["id"] for i in bank] == ["OLI8-t1"]
    assert bank[0]["retired"] is True


def test_spec008_o_own_items_are_added_as_written():
    """FR-038: the course's own items (its tests' unseen questions) carry its prefix."""
    own = {**SOURCE, "id": "OLI8-ined-01", "reserved": True}
    bank, problems = compose("8", [[SOURCE]], [own], [], {})
    assert bank[-1] == own and problems == []

    _, problems = compose("8", [], [{**own, "id": "ined-01"}], [], {})
    assert problems and "OLI8-" in problems[0]


def test_spec008_o_a_published_id_never_leaves_the_bank():
    """FR-039 (FR-011): an id the manifest binds to the course and the composition no longer
    yields stays, retired; one with no source left is a problem."""
    bank, problems = compose("8", [], [], [copy_id("8", "as_8_01")], {"as_8_01": SOURCE})
    assert problems == []
    assert bank == [{**SOURCE, "id": "OLI8-as_8_01", "retired": True}]

    _, problems = compose("8", [], [], ["OLI8-gone"], {})
    assert problems and "OLI8-gone" in problems[0]


def test_spec008_o11_olympiad_11_takes_only_reals_and_functions_from_the_11_course():
    """FR-075 (owner, 2026-12-08): from «Precálculo y cálculo» the 11.° olympiad copies only the
    topics «Números reales y desigualdades» and «Funciones»; every other course lends them all."""
    assert OLYMPIAD_TOPICS == {
        ("11", "precalculo_calculo"): ("Números reales y desigualdades", "Funciones"),
    }
    items = [
        {"id": "a", "topic": "Números reales y desigualdades"},
        {"id": "b", "topic": "Funciones"},
        {"id": "c", "topic": "La derivada"},
        {"id": "d", "topic": "Límites y continuidad"},
    ]
    assert [i["id"] for i in copied_items("11", "precalculo_calculo", items)] == ["a", "b"]
    assert copied_items("11", "trigonometria", items) == items
    assert copied_items("10", "precalculo_calculo", items) == items

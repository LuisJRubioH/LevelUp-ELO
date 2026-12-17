"""
Spec 001 FR-028k (task T085): the catalogue rule `in_catalogue`, over every level and, for
semillero, every grade. One domain rule decides both the courses offered and the courses that
count as current for the overall rating.
"""

import pytest

from src.domain.entities import SEMILLERO_GRADES, in_catalogue, valid_semillero_grade

GRADES = ["6", "7", "8", "9", "10", "11"]


@pytest.mark.parametrize("grade", GRADES)
def test_spec001_semillero_catalogue_is_the_courses_of_the_grade(grade):
    other = "7" if grade != "7" else "8"
    assert in_catalogue("semillero", grade, f"algebra_semillero_{grade}", "Semillero")
    assert in_catalogue("semillero", int(grade), f"geometria_semillero_{grade}", "Semillero")
    assert not in_catalogue("semillero", grade, f"algebra_semillero_{other}", "Semillero")
    assert not in_catalogue("semillero", grade, "algebra_basica", "Colegio")
    # A suffix that only ends like the grade is another grade: 1 vs 11.
    assert not in_catalogue("semillero", "1", "algebra_semillero_11", "Semillero")


@pytest.mark.parametrize("grade", [None, ""])
def test_spec001_semillero_without_a_grade_has_no_course(grade):
    """Today every semillero course matched; now none does (FR-028k)."""
    for g in GRADES:
        assert not in_catalogue("semillero", grade, f"algebra_semillero_{g}", "Semillero")


@pytest.mark.parametrize(
    "level, block, other_block",
    [
        ("universidad", "Universidad", "Colegio"),
        ("colegio", "Colegio", "Universidad"),
        ("concursos", "Concursos", "Semillero"),
    ],
)
def test_spec001_other_levels_are_their_block(level, block, other_block):
    assert in_catalogue(level, None, "any_course", block)
    assert in_catalogue(level.upper(), "9", "any_course", block)  # grade is ignored
    assert not in_catalogue(level, None, "any_course", other_block)


def test_spec001_unknown_level_falls_back_to_universidad():
    assert in_catalogue(None, None, "calculo_diferencial", "Universidad")
    assert in_catalogue("doctorado", None, "calculo_diferencial", "Universidad")
    assert not in_catalogue(None, None, "algebra_basica", "Colegio")


def test_spec001_valid_semillero_grades_are_6_to_11():
    assert SEMILLERO_GRADES == frozenset(GRADES)
    for grade in GRADES + [6, 11]:
        assert valid_semillero_grade(grade)
    for grade in [None, "", "5", "12", "6°", " 7", 5]:
        assert not valid_semillero_grade(grade)


# ── FR-028v (delivery TCH): no enrolment without a teacher ──────────────────


@pytest.mark.parametrize(
    "group, expected",
    [
        (None, None),
        ({"group_id": 7, "course_id": None, "teacher_ok": True}, 7),
        ({"group_id": 7, "course_id": "algebra_basica", "teacher_ok": True}, 7),
        ({"group_id": 7, "course_id": "geometria_basica", "teacher_ok": True}, None),
        ({"group_id": 7, "course_id": None, "teacher_ok": False}, None),
        ({"group_id": 7, "course_id": "algebra_basica", "teacher_ok": False}, None),
    ],
    ids=[
        "no group",
        "group without a course",
        "the group's own course",
        "a group with another course",
        "teacher not approved or not active",
        "own course, teacher not approved or not active",
    ],
)
def test_spec001_catalogue_enrolment_needs_the_groups_teacher(group, expected):
    """FR-028v: the group a catalogue enrolment is recorded with — the student's own, when its
    approved, active teacher reviews the course — or None, which refuses it."""
    from src.domain.entities import catalogue_enrolment_group

    assert catalogue_enrolment_group(group, "algebra_basica") == expected


@pytest.mark.parametrize("level", ["colegio", "semillero", "universidad", "concursos"])
def test_spec001_a_bank_only_course_is_in_no_catalogue(level):
    """Evaluar para Avanzar 8.° is only a question bank (user, 2026-12-14): no level lists it."""
    assert not in_catalogue(level, "8", "evaluar_para_avanzar_8", "Colegio")
    assert in_catalogue("colegio", None, "algebra_basica", "Colegio")

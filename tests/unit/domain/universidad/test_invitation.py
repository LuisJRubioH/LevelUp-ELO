"""Spec 010 FR-010, FR-013, FR-056, FR-009: invitation codes and the typed fields."""

import inspect

import pytest

from src.domain.universidad import invitation


def test_alphabet_has_no_look_alikes():
    assert not set("ILO01") & set(invitation.ALPHABET)
    assert len(set(invitation.ALPHABET)) == len(invitation.ALPHABET)


def test_code_has_eight_characters_of_the_alphabet():
    codes = {invitation.new_invite_code() for _ in range(200)}
    assert len(codes) == 200
    assert all(len(c) == 8 and set(c) <= set(invitation.ALPHABET) for c in codes)


def test_the_generator_is_cryptographic():
    source = inspect.getsource(invitation)
    assert "secrets.choice" in source and "import random" not in source


def test_typed_code_is_read_without_spaces_or_case():
    assert invitation.normalize_invite_code("  abcd 2345 ") == "ABCD2345"


@pytest.mark.parametrize("typed", ["", "   ", "\u00a0", "x" * 41, "12\n34", "12\t4", "111\n"])
def test_student_code_refused(typed):
    assert invitation.clean_student_code(typed) is None


def test_student_code_is_trimmed():
    assert invitation.clean_student_code("  1001234567 ") == "1001234567"
    assert invitation.clean_student_code("x" * 40) == "x" * 40


@pytest.mark.parametrize(
    "fields",
    [
        ("", "Curso", "2027-1"),
        ("A" * 21, "Curso", "2027-1"),
        ("AB-1", "Curso", "2027-1"),
        ("AB1", "Cu", "2027-1"),
        ("AB1", "C" * 121, "2027-1"),
        ("AB1", "Curso", "  "),
        ("AB1", "Cur\x00so", "2027-1"),
        ("AB1", "Curso", "2027\x00"),
    ],
)
def test_course_fields_refused(fields):
    assert invitation.course_fields_problem(*fields) is not None


def test_course_fields_accepted():
    assert invitation.course_fields_problem("2092610", "Electromagnetismo", "2027-1") is None

"""Spec 006 AB (FR-062, FR-064, FR-065): the short answer's equivalences, the rubric, the vision
prompt and its reading, as pure rules."""

import json

import pytest

from src.domain.exams.open_answers import (
    CRITERIA,
    MAX_SCORE,
    answer_code,
    as_number,
    blank_levels,
    normalize_text,
    parse_rubric,
    rubric_prompt,
    score,
    short_answer_is_right,
    valid_levels,
)

LEVELS = {"comprension": 3, "estrategia": 2, "ejecucion": 2, "justificacion": 1}


# ── Short answers (FR-062) ────────────────────────────────────────────────────


@pytest.mark.parametrize("answer", ["5/2", "2,5", "2.5", " 5 / 2 ", "10/4", "+2,50"])
def test_numbers_of_equal_value_are_one_answer(answer):
    """FR-062: a decimal comma or point, or a fraction — compared by value."""
    assert short_answer_is_right(answer, ["5/2"])


@pytest.mark.parametrize(
    "answer, accepted",
    [
        ("Triángulo", ["triangulo"]),
        ("  NUEVE  ", ["nueve"]),
        ("número primo.", ["numero primo"]),
        ("-3", ["-3"]),
        ("-6/2", ["-3"]),
    ],
)
def test_case_accents_and_spaces_are_ignored(answer, accepted):
    assert short_answer_is_right(answer, accepted)


@pytest.mark.parametrize(
    "answer, accepted",
    [("3", ["5/2"]), ("", ["0"]), ("   ", ["x"]), ("2,51", ["2,5"]), ("cuadrado", ["triangulo"])],
)
def test_other_answers_are_wrong(answer, accepted):
    assert not short_answer_is_right(answer, accepted)


def test_what_counts_as_a_number():
    assert as_number("2,5") == as_number("5/2")
    assert as_number("1/0") is None
    assert as_number("dos") is None
    assert normalize_text(" Á b  C. ") == "abc"


# ── Procedures: the rubric and the vision prompt (FR-064, FR-065) ────────────


def test_the_prompt_names_the_code_and_never_a_person():
    """FR-064: the statement, the reference and the code go beside the photo; nothing of the
    student."""
    prompt = rubric_prompt(answer_code(42), "¿Cuánto es 2+2?", "4")

    assert "R-000042" in prompt
    assert "¿Cuánto es 2+2?" in prompt and "4" in prompt
    assert all(c in prompt for c in CRITERIA)


def test_a_reply_is_read_into_four_levels_and_a_comment():
    reply = "Aquí va: " + json.dumps({**LEVELS, "comentario": "Bien planteado."}) + " fin"

    assert parse_rubric(reply) == (LEVELS, "Bien planteado.")


@pytest.mark.parametrize(
    "reply",
    [
        None,
        "",
        "sin json",
        json.dumps({**LEVELS, "comprension": 4}),
        json.dumps({**LEVELS, "estrategia": -1}),
        json.dumps({**LEVELS, "ejecucion": 1.5}),
        json.dumps({**LEVELS, "justificacion": True}),
        json.dumps({k: v for k, v in LEVELS.items() if k != "estrategia"}),
        "[1, 2, 3]",
    ],
)
def test_an_unreadable_reply_is_none(reply):
    """FR-064: a missing criterion, a level outside 0–3 or no object leaves it to the teacher."""
    assert parse_rubric(reply) is None


def test_scores_and_blanks():
    assert score(LEVELS) == 8
    assert score(blank_levels()) == 0
    assert MAX_SCORE == 12


def test_a_teachers_levels_must_name_the_four_criteria():
    """FR-065."""
    assert valid_levels(LEVELS)
    assert not valid_levels({**LEVELS, "comprension": 4})
    assert not valid_levels({k: v for k, v in LEVELS.items() if k != "estrategia"})
    assert not valid_levels({**LEVELS, "extra": 1})


# ── The teacher's decision (FR-065 … FR-067) ──────────────────────────────────


def test_the_grade_that_counts_now():
    """FR-065, FR-067: a teacher's grade wins; else a short answer's automatic one and a blank
    procedure's zeros; a procedure with a photo waits for the teacher."""
    from src.domain.exams.open_answers import current_grade

    assert current_grade("short", True, "auto", None) == {"correct": True}
    assert current_grade("short", True, "auto", {"correct": False}) == {"correct": False}
    assert current_grade("procedure", None, "blank", None) == blank_levels()
    assert current_grade("procedure", None, "proposed", None) is None
    assert current_grade("procedure", None, "proposed", LEVELS) == LEVELS


def test_a_teachers_grade_and_reason():
    """FR-066: a short answer is right or wrong; a procedure, four levels; a reason of 5–500."""
    from src.domain.exams.open_answers import valid_grade, valid_reason

    assert valid_grade("short", {"correct": False})
    assert not valid_grade("short", {"correct": 1})
    assert not valid_grade("short", LEVELS)
    assert valid_grade("procedure", LEVELS)
    assert not valid_grade("procedure", {"correct": True})
    assert valid_reason("Revisé la foto.") and not valid_reason("  ok  ")
    assert not valid_reason("x" * 501)


def test_a_students_open_summary():
    """FR-067: short answers right of total, decided procedure points, pending and manual."""
    from src.domain.exams.open_answers import open_summary

    summary = open_summary(
        [
            {"kind": "short", "grade": {"correct": True}, "manual": False},
            {"kind": "short", "grade": {"correct": False}, "manual": True},
            {"kind": "procedure", "grade": LEVELS, "manual": True},
            {"kind": "procedure", "grade": None, "manual": False},
        ]
    )

    assert summary == {
        "short_right": 1,
        "short_total": 2,
        "procedure_points": 8,
        "procedure_max": 12,
        "procedure_pending": 1,
        "manual": 2,
    }


def test_spec006_co_answers_sharing_a_photo_name_each_other():
    """FR-083: by fingerprint; an answer with no photo or a photo of its own is left out."""
    from src.domain.exams.open_answers import same_photo

    answers = [
        {"id": 1, "file_hash": "aa"},
        {"id": 2, "file_hash": "bb"},
        {"id": 3, "file_hash": "aa"},
        {"id": 4, "file_hash": None},
        {"id": 5, "file_hash": "aa"},
    ]

    assert same_photo(answers) == {1: [3, 5], 3: [1, 5], 5: [1, 3]}
    assert same_photo([]) == {}

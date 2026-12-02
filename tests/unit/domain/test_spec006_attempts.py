"""Spec 006 IN (FR-068 … FR-072): attempts left, an attempt's weighted grade and the attempt that
counts, as pure rules."""

from src.domain.exams.attempts import (
    attempt_grade,
    attempts_left,
    counted_attempt,
    may_start,
    rules_or_default,
    valid_rules,
)

LEVELS = {"comprension": 3, "estrategia": 2, "ejecucion": 2, "justificacion": 1}  # 8 of 12


def test_spec006_in_the_defaults_are_one_attempt_and_no_weight():
    """FR-068: a template that never set its rules is taken once, counts, weighs no open part."""
    assert rules_or_default(None) == {
        "max_attempts": 1,
        "practice": False,
        "open_weight": 0,
        "draw_count": 0,
        # Spec 006 CL: no quota, every tied student in, no previous phase.
        "quota": 0,
        "tie_rule": "all",
        "previous_template_id": None,
    }
    assert rules_or_default({"max_attempts": 2})["max_attempts"] == 2


def test_spec006_in_attempts_left_and_unlimited():
    """FR-068, FR-069, FR-071: 0 means unlimited."""
    assert attempts_left(2, 0) == 2 and attempts_left(2, 1) == 1 and attempts_left(2, 3) == 0
    assert attempts_left(0, 40) is None
    assert may_start(2, 1) and not may_start(2, 2) and may_start(0, 99)
    assert valid_rules(5, 100) and not valid_rules(6, 0) and not valid_rules(1, 101)


def test_spec006_in_an_attempt_grade_weighs_the_open_part():
    """FR-072: multiple choice × (1 − w) + the open questions' mean × w; within the open part a
    short answer is 0 or 100 % and a procedure its 0–12 as a percentage."""
    short_right = {"kind": "short", "grade": {"correct": True}}
    procedure = {"kind": "procedure", "grade": LEVELS}

    # 15 of 20 right = 75 %; open part (100 + 66.67) / 2 = 83.33; 75 × 0.4 + 83.33 × 0.6 = 80.
    assert attempt_grade(15, 20, [short_right, procedure], 60) == (80.0, False)
    # Without open questions the weight does not matter.
    assert attempt_grade(15, 20, [], 60) == (75.0, False)
    # A weight of 0 is the multiple choice alone.
    assert attempt_grade(15, 20, [short_right], 0) == (75.0, False)


def test_spec006_in_an_ungraded_procedure_makes_the_grade_pending():
    """FR-072: a procedure the teacher has not decided counts 0 until then, and says so."""
    waiting = {"kind": "procedure", "grade": None}

    assert attempt_grade(10, 10, [waiting], 50) == (50.0, True)


def test_spec006_in_the_best_attempt_counts_with_several():
    """FR-070: the best grade, the earliest on a tie; with one attempt, the first."""
    a = {"session_id": "a", "submitted_at": "2027-03-01 10:00", "grade": 60.0}
    b = {"session_id": "b", "submitted_at": "2027-03-02 10:00", "grade": 75.0}
    c = {"session_id": "c", "submitted_at": "2027-03-03 10:00", "grade": 75.0}

    assert counted_attempt([c, a, b], 2) == b
    assert counted_attempt([c, a, b], 0) == b
    assert counted_attempt([c, b, a], 1) == a
    assert counted_attempt([], 2) is None

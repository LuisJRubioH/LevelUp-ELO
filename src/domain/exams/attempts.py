"""
Spec 006 delivery IN (FR-068 … FR-073): a template's attempts, its practice tests and the grade of
an attempt.

A template allows one attempt, several, or as many as the student wants (`max_attempts`, 0 for
unlimited). An attempt is used once submitted, or once its time ran out unsubmitted (FR-026). A
practice test («simulacro») is a template marked `practice`: it is taken like any other, and never
counts for a classification or a record. An attempt's grade weighs its open questions as the
template says (`open_weight`, 0–100 %): the multiple choice is the rest; within the open part each
question weighs the same — a short answer 0 or 100 %, a procedure its 0–12 as a percentage. With
several attempts the best grade counts (the earliest on a tie); with one, the first submission, as
before (FR-033). Pure: no I/O.
"""

from __future__ import annotations

from src.domain.exams.open_answers import points

UNLIMITED = 0
MAX_ATTEMPTS = 5
DEFAULT_RULES = {
    "max_attempts": 1,
    "practice": False,
    "open_weight": 0,
    "draw_count": 0,
    # Spec 006 CL: no classification, a tie at the cut lets every tied student in, no phase before.
    "quota": 0,
    "tie_rule": "all",
    "previous_template_id": None,
}


def rules_or_default(rules: dict | None) -> dict:
    """A template's rules, the defaults (one attempt, not a practice test, no open weight, every
    item) for a template that never set them."""
    return {**DEFAULT_RULES, **(rules or {})}


def valid_rules(max_attempts: int, open_weight: int) -> bool:
    return 0 <= max_attempts <= MAX_ATTEMPTS and 0 <= open_weight <= 100


def attempts_left(max_attempts: int, used: int) -> int | None:
    """How many attempts a student still has; None when unlimited."""
    if max_attempts == UNLIMITED:
        return None
    return max(0, max_attempts - used)


def may_start(max_attempts: int, used: int) -> bool:
    left = attempts_left(max_attempts, used)
    return left is None or left > 0


def _pct(part: float, whole: float) -> float:
    return part / whole * 100 if whole else 0.0


def attempt_grade(mc_correct: int, mc_total: int, open_answers: list[dict], open_weight: int):
    """`(grade, pending)` of one attempt, the grade a percentage rounded to one decimal.

    `open_answers`: each `{"kind", "grade"}` with the grade that counts now (`current_grade`). An
    open answer still ungraded counts 0 and makes the grade `pending`. With no open question the
    grade is the multiple choice's alone, whatever the weight."""
    mc = _pct(mc_correct, mc_total)
    if not open_answers:
        return round(mc, 1), False
    part, pending = open_part(open_answers)
    weight = open_weight / 100
    return round(mc * (1 - weight) + part * weight, 1), pending


def open_part(open_answers: list[dict]) -> tuple[float, bool]:
    """`(percentage, pending)` of an attempt's open questions, each weighing the same — a short
    answer 0 or 100 %, a procedure its 0–12 as a percentage; an ungraded one counts 0 and makes it
    pending. 0 with no open question."""
    if not open_answers:
        return 0.0, False
    pending = False
    shares = []
    for answer in open_answers:
        got = points(answer["kind"], answer["grade"])
        if got is None:
            pending = True
            shares.append(0.0)
        else:
            shares.append(_pct(*got))
    return sum(shares) / len(shares), pending


def counted_attempt(attempts: list[dict], max_attempts: int) -> dict | None:
    """The attempt that counts among a student's submitted ones (`{"session_id", "submitted_at",
    "grade"}`): the first with one attempt allowed; else the best grade, the earliest on a tie."""
    if not attempts:
        return None
    by_time = sorted(attempts, key=lambda a: (str(a["submitted_at"]), str(a["session_id"])))
    if max_attempts == 1:
        return by_time[0]
    return max(by_time, key=lambda a: a["grade"])  # max keeps the first of equal grades

"""Spec 006 CL (FR-092 … FR-095): the classification of a phase, pure."""

from src.domain.exams.attempts import open_part
from src.domain.exams.classification import (
    ABSENT,
    ALL,
    BREAK,
    OUT,
    QUALIFIES,
    RANKED,
    TIED,
    admitted,
    classify,
    classify_block,
    top_level_score,
)


def _e(user_id, grade, name=None, **extra):
    return {"user_id": user_id, "name": name or f"E{user_id}", "grade": grade, **extra}


def _status(block):
    return {r["user_id"]: r["status"] for r in block["rows"]}


def test_spec006_cl_with_all_a_tie_at_the_cut_lets_every_tied_student_in():
    """FR-093: quota 3; 90, 80, 80, 80, 70 → the three 80s share rank 2 and all qualify."""
    block = classify_block([_e(1, 90), _e(2, 80), _e(3, 80), _e(4, 80), _e(5, 70)], 3, ALL)

    assert [r["rank"] for r in block["rows"]] == [1, 2, 2, 2, 5]
    assert _status(block) == {1: QUALIFIES, 2: QUALIFIES, 3: QUALIFIES, 4: QUALIFIES, 5: OUT}
    assert block["unresolved"] is False


def test_spec006_cl_with_break_the_open_questions_then_the_hardest_then_the_previous_phase():
    """FR-094: equal grades are settled by the open score, then the highest-difficulty score,
    then the previous phase's grade."""
    entries = [
        _e(1, 80, open_score=50, top_score=100, previous=70),
        _e(2, 80, open_score=75, top_score=0, previous=60),
        _e(3, 80, open_score=50, top_score=100, previous=90),
        _e(4, 80, open_score=50, top_score=50, previous=99),
    ]

    block = classify_block(entries, 1, BREAK)

    assert [r["user_id"] for r in block["rows"]] == [2, 3, 1, 4]
    assert _status(block) == {2: QUALIFIES, 3: OUT, 1: OUT, 4: OUT}


def test_spec006_cl_a_tie_left_at_the_cut_is_unresolved():
    """FR-094: equal on every criterion at the last place — neither is settled; both stay in
    for the organisers to decide."""
    same = {"open_score": 50, "top_score": 50, "previous": 70}
    block = classify_block([_e(1, 90), _e(2, 80, **same), _e(3, 80, **same)], 2, BREAK)

    assert _status(block) == {1: QUALIFIES, 2: TIED, 3: TIED}
    assert block["unresolved"] is True
    assert admitted(TIED) and admitted(QUALIFIES) and not admitted(OUT)


def test_spec006_cl_absent_pending_and_no_quota():
    """FR-092, FR-095: a student who did not take it is listed last and does not qualify; a
    pending grade leaves the block provisional; with no quota it is a ranking only."""
    block = classify_block([_e(1, None), _e(2, 60, pending=True), _e(3, 70)], 2, ALL)
    assert _status(block) == {3: QUALIFIES, 2: QUALIFIES, 1: ABSENT}
    assert block["rows"][-1]["rank"] is None
    assert block["closed"] is False

    ranking = classify_block([_e(1, 60), _e(2, 70)], 0, ALL)
    assert _status(ranking) == {1: RANKED, 2: RANKED}
    assert ranking["closed"] is True


def test_spec006_cl_blocks_are_per_institution_and_grade():
    """FR-092: each institution and grade is its own competition."""
    entries = [
        {**_e(1, 90), "institution_key": "b", "institution": "B", "level": 6},
        {**_e(2, 50), "institution_key": "a", "institution": "A", "level": 7},
        {**_e(3, 40), "institution_key": "a", "institution": "A", "level": 6},
    ]

    blocks = classify(entries, 1, ALL)

    assert [(b["institution"], b["level"]) for b in blocks] == [("A", 6), ("A", 7), ("B", 6)]
    assert all(b["rows"][0]["status"] == QUALIFIES for b in blocks)


def test_spec006_cl_the_scores_the_tie_breaks_read():
    """FR-094: the highest-difficulty score over the attempt's items in the top level; the open
    part as the grade weighs it."""
    assert top_level_score([("a", True), ("b", False), ("c", True)], {"b", "c"}) == 50
    assert top_level_score([("a", True)], {"z"}) == 0
    part, pending = open_part(
        [{"kind": "short", "grade": {"correct": True}}, {"kind": "procedure", "grade": None}]
    )
    assert part == 50 and pending is True

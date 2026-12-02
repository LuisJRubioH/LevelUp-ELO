"""Spec 009 GB (FR-025, FR-027): the plan of a batch of groups, as a pure rule."""

from src.domain.student_import import group_batch_plan


def test_spec009_gb_one_row_per_institution_and_grade():
    """FR-025: names, grades in order, the olympiad course; blank lines and repeats (by key)
    dropped, the first spelling kept."""
    rows, problems = group_batch_plan(
        ["I. E. Los Andes", "  ", "i. e. LOS ANDES", "Colegio Diocesano"], [7, 6, 7], True, []
    )

    assert problems == []
    assert [(r["name"], r["course_id"], r["action"]) for r in rows] == [
        ("I. E. Los Andes · 6.°", "olimpiada_6", "create"),
        ("I. E. Los Andes · 7.°", "olimpiada_7", "create"),
        ("Colegio Diocesano · 6.°", "olimpiada_6", "create"),
        ("Colegio Diocesano · 7.°", "olimpiada_7", "create"),
    ]


def test_spec009_gb_a_pair_with_a_group_exists_and_no_olympiad_no_course():
    """FR-027: an existing group of that institution (by key) and grade marks the row `exists`."""
    rows, _ = group_batch_plan(
        ["I. E. Los Andes"], [6, 7], False, [{"institution": "i. e. los andes", "grade": 6}]
    )

    assert [(r["grade"], r["action"], r["course_id"]) for r in rows] == [
        (6, "exists", None),
        (7, "create", None),
    ]


def test_spec009_gb_what_the_plan_refuses():
    """FR-025: no institution, no grade, a grade outside 6–11, more than 40 institutions."""
    assert group_batch_plan([], [6], True, [])[1]
    assert group_batch_plan(["A"], [], True, [])[1]
    assert group_batch_plan(["A"], [12], True, [])[1]
    assert group_batch_plan([f"I. E. {n}" for n in range(41)], [6], True, [])[1]
    assert group_batch_plan(["x" * 201], [6], True, [])[1]

"""
Spec 001 delivery UK (FR-005a, FR-006a, FR-008b): the calibration safety net before class.

A real student's valid answer moves a new item faster (k = 32 × (1 + U / 350)) and shrinks its
uncertainty; a test account's answer moves only its own rating; the recalibration script's rows
leave test accounts out. Both engines: SQLite always, PostgreSQL with POSTGRES_TEST_DATABASE_URL.
"""

import uuid

import pytest

from src.application.services.student_service import StudentService
from tests.integration.conftest import make_student, sql

# Two-engine fixtures (`repo`, `student`) live in tests/integration/conftest.py.


def _item(repo, difficulty=1000.0):
    """A course of its own with one item at `difficulty`, uncertainty 350."""
    course_id = f"spec001uk_{uuid.uuid4().hex[:10]}"
    sql(
        repo,
        "INSERT INTO courses (id, name, block, description) VALUES (?, ?, 'Colegio', '')",
        (course_id, course_id),
    )
    item_id = f"{course_id}_0"
    sql(
        repo,
        "INSERT INTO items (id, topic, content, options, correct_option, difficulty,"
        " rating_deviation, course_id, bank_difficulty)"
        " VALUES (?, 'Vida', 'Pregunta UK', '[\"A\", \"B\"]', 'A', ?, 350, ?, ?)",
        (item_id, difficulty, course_id, int(difficulty)),
    )
    return course_id, item_id


def _item_state(repo, item_id):
    difficulty, rd = sql(
        repo, "SELECT difficulty, rating_deviation FROM items WHERE id = ?", (item_id,)
    )[0]
    return float(difficulty), float(rd)


def _test_account(repo):
    user_id = make_student(repo)
    sql(repo, "UPDATE users SET is_test_user = 1 WHERE id = ?", (user_id,))
    return user_id


def _answer(repo, user_id, item_id, option):
    item = {"id": item_id, "topic": "Vida", "correct_option": "A"}
    return StudentService(repository=repo).process_answer(user_id, item, option, "", 20.0)


def test_spec001_uk_a_real_wrong_answer_moves_a_new_item_twice_as_fast(repo, student):
    """FR-005a, FR-006a: R = D = 1000, item U = 350, wrong → D + 32, U × 0.95."""
    _, item_id = _item(repo)

    _answer(repo, student, item_id, "B")

    difficulty, rd = _item_state(repo, item_id)
    assert difficulty == pytest.approx(1032.0, abs=1e-3)
    assert rd == pytest.approx(332.5, abs=1e-3)


def test_spec001_uk_a_test_account_leaves_the_item_as_it_was(repo):
    """FR-008b: the test account's own rating moves; the item does not."""
    _, item_id = _item(repo)
    tester = _test_account(repo)

    _, result = _answer(repo, tester, item_id, "B")

    assert result["elo_valid"] is True
    assert result["elo_after"] == pytest.approx(984.0, abs=1e-3)
    assert _item_state(repo, item_id) == (pytest.approx(1000.0), pytest.approx(350.0))


def test_spec001_uk_recalibration_rows_leave_test_accounts_out(repo, student):
    """FR-008b: only the real student's attempt reaches the recalibration (spec 008 FR-032)."""
    course_id, item_id = _item(repo)
    tester = _test_account(repo)
    for user_id in (student, tester):
        sql(
            repo,
            "INSERT INTO attempts (user_id, item_id, is_correct, elo_before, elo_after,"
            " elo_valid, topic) VALUES (?, ?, ?, 1000, 1000, 1, 'Vida')",
            (user_id, item_id, user_id == student),
        )

    rows = repo.get_item_calibration_rows([course_id])

    assert [(r["item_id"], r["is_correct"]) for r in rows] == [(item_id, True)]

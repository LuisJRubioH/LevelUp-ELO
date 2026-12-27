"""
Spec 001 characterization pins for StudentService (tasks T013, T015).

[AS-IS]: these hold on the code before the spec 001 refactor. The FR-015 pin records today's
swallowed badge failure only so that T036 can flip it deliberately.
"""

import pytest

from src.application.services.student_service import StudentService


class _AnswerRepo:
    """Runs `compute` on a fixed locked state, as the real unit of work does."""

    def __init__(self, item_rd=123.0, badges_fail=False, test_user=False):
        self.item_rd = item_rd
        self.badges_fail = badges_fail
        self.test_user = test_user
        self.written = None

    def save_answer_transaction(self, *, compute, **_kwargs):
        self.written = compute(
            {
                "elo": 1000.0,
                "rd": 350.0,
                "item_difficulty": 1000.0,
                "item_rd": self.item_rd,
                "is_test_user": self.test_user,
            }
        )
        return True

    def award_achievement(self, *_args):
        if self.badges_fail:
            raise RuntimeError("badge store down")
        return False

    def get_study_streak(self, _user_id):
        return 0

    def get_total_attempts_count(self, _user_id):
        return 0


_ITEM = {"id": "spec001_item", "topic": "Fracciones", "correct_option": "A"}


# ── T013: FR-005, FR-006, US1-AS1, US1-AS2 ──────────────────────────────────


_K_123 = 32.0 * (1 + 123.0 / 350.0)  # FR-005a: the item's factor at uncertainty 123


@pytest.mark.parametrize(
    "option,rating,difficulty",
    [("A", 1016.0, 1000.0 - _K_123 / 2), ("B", 984.0, 1000.0 + _K_123 / 2)],
)
def test_spec001_uk_answer_moves_the_item_by_its_uncertainty(option, rating, difficulty):
    """FR-005a, FR-006a [CHANGE] (were FR-005, FR-006): D=1000, R=1000, item U=123 — the student
    moves ±16 as before; the item moves ±k/2 with k = 32 × (1 + 123/350), and U shrinks × 0.95."""
    repo = _AnswerRepo(item_rd=123.0)

    StudentService(repository=repo).process_answer(1, _ITEM, option, "", 20.0)

    attempt, item_difficulty, item_rd = repo.written
    assert attempt["elo_after"] == pytest.approx(rating, abs=1e-9)
    assert item_difficulty == pytest.approx(difficulty, abs=1e-9)
    assert item_rd == pytest.approx(123.0 * 0.95)


@pytest.mark.parametrize("option,rating", [("A", 1016.0), ("B", 984.0)])
def test_spec001_uk_a_test_account_moves_only_its_own_rating(option, rating):
    """FR-008b: a test account's valid answer moves its rating; the item's difficulty and
    uncertainty stay as they were."""
    repo = _AnswerRepo(item_rd=123.0, test_user=True)

    StudentService(repository=repo).process_answer(1, _ITEM, option, "", 20.0)

    attempt, item_difficulty, item_rd = repo.written
    assert attempt["elo_after"] == pytest.approx(rating, abs=1e-9)
    assert (item_difficulty, item_rd) == (1000.0, 123.0)


def test_spec001_uk_a_new_student_is_served_easier_items():
    """FR-017a: with no rating yet (RD 350) the band is 0.60–0.85, so of items at 760, 1000 and
    1150 only 760 (P ≈ 0.80) qualifies; with RD 100 the usual band keeps 1000 (P = 0.5)."""
    items = [
        {"id": "easy", "difficulty": 760.0, "topic": "Fracciones"},
        {"id": "even", "difficulty": 1000.0, "topic": "Fracciones"},
        {"id": "hard", "difficulty": 1150.0, "topic": "Fracciones"},
    ]
    new = StudentService(repository=_PoolRepo(items, rd=350.0))
    settled = StudentService(repository=_PoolRepo(items, rd=100.0))

    assert {new.get_next_question(1, "C")[0]["id"] for _ in range(20)} == {"easy"}
    assert {settled.get_next_question(1, "C")[0]["id"] for _ in range(20)} == {"even"}


# ── T015: FR-016 (cooldown), FR-019, US2-AS3, US2-AS4, US2-AS5 ─────────────


class _PoolRepo:
    def __init__(self, items, answered=(), rating=1000.0, rd=100.0):
        self.items = items
        self.answered = list(answered)
        self.rating = rating
        self.rd = rd

    def get_items_from_db(self, *_args, **_kwargs):
        return list(self.items)

    def get_answered_item_ids(self, _user_id):
        return self.answered

    def get_course_topic_ratings(self, user_id, course_id=None):
        """One stored (course, topic) rating: the selection rating of these pins."""
        return [
            {
                "course_id": "C",
                "topic": "Fracciones",
                "elo": self.rating,
                "rd": self.rd,
                "origin": "practice",
                "approximate": False,
            }
        ]


def _item(item_id):
    return {"id": item_id, "difficulty": 1000.0, "topic": "Fracciones"}


@pytest.mark.parametrize("questions_so_far,expected", [(7, "historic"), (8, "failed")])
def test_spec001_failed_item_returns_after_three_questions(questions_so_far, expected):
    """US2-AS3: an item failed at question 5 is eligible only once count − 5 ≥ 3."""
    repo = _PoolRepo([_item("failed"), _item("historic")], answered=["failed", "historic"])

    item, status = StudentService(repository=repo).get_next_question(
        1,
        "C",
        session_wrong_timestamps={"failed": 5},
        session_questions_count=questions_so_far,
    )

    assert (item["id"], status) == (expected, "ok")


def test_spec001_item_correct_this_session_is_never_offered():
    """US2-AS4: while another item is eligible, a correct-this-session item never comes back."""
    repo = _PoolRepo([_item("done"), _item("other")])
    service = StudentService(repository=repo)

    picks = {
        service.get_next_question(1, "C", session_correct_ids={"done"})[0]["id"] for _ in range(30)
    }

    assert picks == {"other"}


@pytest.mark.parametrize("rating,expected", [(1800.0, (None, "mastery")), (1799.0, ("a", "ok"))])
def test_spec001_exhausted_pool_mastery_threshold(rating, expected):
    """US2-AS5: nothing eligible → mastery at ≥ 1800, the pool again below."""
    repo = _PoolRepo([_item("a")], rating=rating)

    item, status = StudentService(repository=repo).get_next_question(
        1, "C", session_correct_ids={"a"}
    )

    assert ((item or {}).get("id"), status) == expected

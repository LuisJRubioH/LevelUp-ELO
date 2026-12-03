"""Spec 006 TB (FR-107 … FR-110): the final's board, pure."""

from src.domain.exams.board import (
    PERCENTAGE,
    STANDARDIZED,
    board_code,
    main_prize,
    podium,
    right_so_far,
    unique_codes,
)


def test_spec006_tb_a_code_is_stable_and_tells_nothing():
    """FR-107: the same code on every refresh, different for another finalist or another test;
    letters and a digit only."""
    assert board_code(5, 11) == board_code(5, 11)
    assert board_code(5, 11) != board_code(5, 12) and board_code(5, 11) != board_code(6, 11)
    code = board_code(5, 11)
    assert len(code) == 4 and code[:3].isalpha() and code[3].isdigit()
    codes = unique_codes([(5, n) for n in range(300)])
    assert len(set(codes.values())) == 300


def test_spec006_tb_right_so_far_counts_only_what_was_saved():
    """FR-107: right and answered among the session's items, from the saved options."""
    chosen = {"a": "1", "b": "2", "c": None}
    correct = {"a": "1", "b": "3", "c": "1", "d": "1"}
    assert right_so_far(["a", "b", "c", "d"], chosen, correct) == (1, 2, 4)


def test_spec006_tb_the_podium_and_its_ties():
    """FR-109: the first three by grade, then open questions, then hardest items; equals share a
    place and are marked tied; who did not take it never places."""
    entries = [
        {"user_id": 1, "name": "Ana", "grade": 90, "open_score": 50, "top_score": 50},
        {"user_id": 2, "name": "Bruno", "grade": 80, "open_score": 75, "top_score": 0},
        {"user_id": 3, "name": "Carla", "grade": 80, "open_score": 50, "top_score": 100},
        {"user_id": 4, "name": "Diego", "grade": 70, "open_score": 50, "top_score": 50},
        {"user_id": 5, "name": "Eva", "grade": 70, "open_score": 50, "top_score": 50},
        {"user_id": 6, "name": "Fabio", "grade": None, "open_score": None, "top_score": None},
    ]

    places = podium(entries)

    assert [(p["name"], p["position"], p["tied"]) for p in places] == [
        ("Ana", 1, False),
        ("Bruno", 2, False),
        ("Carla", 3, False),
    ]
    tie = podium(entries[3:])
    assert [(p["name"], p["position"], p["tied"]) for p in tie] == [
        ("Diego", 1, True),
        ("Eva", 1, True),
    ]


def test_spec006_tb_the_main_prize_by_either_criterion():
    """FR-110: option A, the highest percentage; option B, the farthest above one's own grade's
    mean — so an easier grade's test does not decide it."""
    easy = [
        {"user_id": 1, "name": "Ana", "grade": 95},
        {"user_id": 2, "name": "Bruno", "grade": 93},
        {"user_id": 3, "name": "Carla", "grade": 91},
    ]
    hard = [
        {"user_id": 4, "name": "Diego", "grade": 80},
        {"user_id": 5, "name": "Eva", "grade": 40},
        {"user_id": 6, "name": "Fabio", "grade": 30},
    ]

    assert [w["name"] for w in main_prize([easy, hard], PERCENTAGE)] == ["Ana"]
    (winner,) = main_prize([easy, hard], STANDARDIZED)
    assert winner["name"] == "Diego" and winner["score"] > 1.2
    assert main_prize([[]], PERCENTAGE) == []

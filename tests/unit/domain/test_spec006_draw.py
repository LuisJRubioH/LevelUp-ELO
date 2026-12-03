"""Spec 006 SO (FR-074 … FR-076): an attempt's draw, as pure rules."""

from random import Random

from src.domain.exams.draw import bands, draw_items, draw_open_questions, valid_draw

BANK = [{"id": f"i{d}", "difficulty": d} for d in range(600, 1800, 20)]  # 60 items, 600…1780


def test_spec006_so_bands_cut_the_bank_by_difficulty():
    """FR-075: sorted by difficulty, N bands whose sizes differ by at most one."""
    cut = bands(BANK, 20)

    assert [len(b) for b in cut] == [3] * 20
    assert cut[0][0]["difficulty"] == 600 and cut[-1][-1]["difficulty"] == 1780
    assert all(a[-1]["difficulty"] <= b[0]["difficulty"] for a, b in zip(cut, cut[1:]))
    assert sorted(len(b) for b in bands(BANK[:7], 3)) == [2, 2, 3]


def test_spec006_so_an_attempt_takes_one_item_per_band():
    """FR-074, FR-075: N items, one from each band, so two attempts have comparable difficulty."""
    drawn = draw_items(BANK, 20, set(), Random(1))

    assert len(drawn) == len(set(drawn)) == 20
    for band, item_id in zip(bands(BANK, 20), drawn):
        assert item_id in {it["id"] for it in band}


def test_spec006_so_the_unseen_come_first():
    """FR-076: within a band, an item the student saw in an earlier attempt is drawn only when
    the band has nothing else."""
    first = draw_items(BANK, 20, set(), Random(2))
    second = draw_items(BANK, 20, set(first), Random(3))
    third = draw_items(BANK, 20, set(first) | set(second), Random(4))

    assert not set(first) & set(second)
    assert not (set(first) | set(second)) & set(third)
    # A fourth attempt on a bank of three per band repeats, but still one per band.
    fourth = draw_items(BANK, 20, set(first) | set(second) | set(third), Random(5))
    assert len(fourth) == 20


def test_spec006_so_no_draw_keeps_every_item():
    """FR-074: 0, or a draw as large as the bank, keeps the template's items as they are."""
    ids = [it["id"] for it in BANK]
    assert draw_items(BANK, 0, set(), Random(0)) == ids
    assert draw_items(BANK, 60, set(), Random(0)) == ids
    assert valid_draw(0, 60) and valid_draw(20, 60) and not valid_draw(61, 60)
    assert not valid_draw(-1, 60)


def test_spec006_so_one_open_question_of_each_kind():
    """FR-076 (user, 2026-12-01): one short answer and one procedure, the unseen first, in the
    template's order."""
    questions = [
        {"id": 1, "kind": "short"},
        {"id": 2, "kind": "procedure"},
        {"id": 3, "kind": "short"},
        {"id": 4, "kind": "procedure"},
    ]

    first = draw_open_questions(questions, set(), Random(7))
    second = draw_open_questions(questions, set(first), Random(8))

    assert len(first) == 2 and {q["kind"] for q in questions if q["id"] in first} == {
        "short",
        "procedure",
    }
    assert not set(first) & set(second)
    assert draw_open_questions([{"id": 9, "kind": "short"}], {9}, Random(1)) == [9]

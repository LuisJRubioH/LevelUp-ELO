"""
Spec 006 delivery C1 (FR-041): the teacher console's figures, computed once on the server.

Competition ranks with pending students last, the mean over rated display values, the
histogram, the «attention» list, and the same figures per group (a student in two of the
teacher's groups counts in both). Delivery RV (FR-041a … c): each set on its own basis, and each
place with the rating it was ranked on. Delivery EC (FR-133, FR-134): «attention» is a step the
student is stuck on, no answer in the window or low accuracy over enough answers, with its reason;
a low rating alone flags nobody. Pure domain.
"""

from src.domain.elo.console import console_summary, linked_rating

ALL = {"kind": "linked_courses"}
BASES = {1: {"kind": "course", "course_id": "X", "course_name": "X"}, 2: ALL}


def _e(user_id, rating, accuracy, attempts, groups=(1,)):
    return {
        "user_id": user_id,
        "rating": rating,
        "accuracy": accuracy,
        "total_attempts": attempts,
        "group_ratings": {g: rating for g in groups},
    }


def _summary(entries):
    return console_summary(entries, ALL, BASES)


ENTRIES = [
    _e(1, 1200.2, 0.9, 10),
    _e(2, 1199.8, 0.8, 10, groups=(1, 2)),  # same displayed rating as 1: same place
    _e(3, 1000.0, 0.9, 10),  # rated below 1100: no longer attention by itself (FR-133)
    _e(4, None, 0.0, 0),  # pending, no answer in the window: attention, inactive (FR-133)
    _e(5, 1500.0, 0.4, 5, groups=(2,)),  # accuracy below 60 % over too few answers: not yet
]


def test_ranks_are_competition_ranks_with_pending_last():
    ranking = _summary(ENTRIES)["ranking"]
    assert [(r["user_id"], r["rank"]) for r in ranking] == [
        (5, 1),
        (1, 2),
        (2, 2),
        (3, 4),
        (4, None),
    ]


def test_mean_accuracy_and_attempts():
    summary = _summary(ENTRIES)
    assert summary["n"] == 5
    assert summary["mean"] == round((1500 + 1200 + 1200 + 1000) / 4)
    # The student with no attempts is out of the mean accuracy.
    assert summary["accuracy"] == round((90 + 80 + 90 + 40) / 4)
    assert summary["attempts"] == 35


def test_attention_is_no_answer_or_low_accuracy_over_enough_answers():
    """FR-041 as changed by FR-133 (EC): the rating no longer flags anyone."""
    summary = _summary(ENTRIES)
    assert summary["attention"] == [4]
    assert summary["attention_reasons"] == {"4": {"reason": "inactive", "step": None}}


def test_histogram_counts_rated_students():
    histogram = {b["label"]: b["count"] for b in _summary(ENTRIES)["histogram"]}
    assert histogram == {"<1100": 1, "1100": 2, "1300": 0, "1500": 1, "1700": 0, "1900+": 0}


def test_each_group_has_its_own_figures():
    groups = _summary(ENTRIES)["groups"]
    assert set(groups) == {"1", "2"}
    assert [r["user_id"] for r in groups["2"]["ranking"]] == [5, 2]
    assert groups["2"]["mean"] == round((1500 + 1200) / 2)
    assert groups["1"]["n"] == 4 and groups["1"]["attention"] == [4]


def test_no_students_is_an_empty_summary():
    summary = _summary([])
    assert (summary["n"], summary["mean"], summary["accuracy"]) == (0, None, None)
    assert summary["ranking"] == [] and summary["groups"] == {}


def test_each_set_ranks_on_its_basis():
    """FR-041a, FR-041c: a group ranks on its own rating of each student, names its basis, and
    each place carries the number and label it was ranked on."""
    entries = [
        {**_e(1, 1500.0, 0.9, 10), "group_ratings": {1: 1000.0}},
        {**_e(2, 1200.4, 0.9, 10), "group_ratings": {1: 1299.6}},
    ]

    summary = _summary(entries)
    group = summary["groups"]["1"]

    assert [(r["user_id"], r["rank"], r["display_rating"]) for r in summary["ranking"]] == [
        (1, 1, 1500),
        (2, 2, 1200),
    ]
    assert [(r["user_id"], r["rank"], r["display_rating"]) for r in group["ranking"]] == [
        (2, 1, 1300),
        (1, 2, 1000),
    ]
    assert group["ranking"][0]["rank_label"] == "Platino II"
    assert group["mean"] == 1150 and group["attention"] == []
    assert (summary["basis"], group["basis"]) == (ALL, BASES[1])


def test_the_linked_rating():
    """FR-041b: the mean of the rated courses that link the student to the teacher; the overall
    rating when one link names no course; pending when none of them is rated."""
    courses = {"X": 1200.0, "Y": 1800.0, "Z": None}
    assert linked_rating(courses, {"X"}, overall=1500.0) == 1200.0
    assert linked_rating(courses, {"X", "Y"}, overall=1100.0) == 1500.0
    assert linked_rating(courses, {"X", "Z", "W"}, overall=1500.0) == 1200.0
    assert linked_rating(courses, {None, "X"}, overall=1500.0) == 1500.0
    assert linked_rating(courses, {"Z"}, overall=1500.0) is None


# ── Delivery EC (FR-133, FR-134): who needs attention, and why ───────────────


def test_spec006_ec_attention_names_stuck_inactive_and_low_accuracy():
    """FR-133, FR-134, US24-AS1: stuck on a step first, then no answer in the window, then
    accuracy below 60 % over 10 answers or more; a low rating or few answers flag nobody."""
    entries = [
        {**_e(1, 1300.0, 0.9, 30), "stuck": {"X": "Grados y radianes"}},  # stuck despite 90 %
        _e(2, None, 0.0, 0),  # never answered
        _e(3, 1050.0, 0.5, 10),  # 50 % over 10 answers
        _e(4, 1000.0, 0.5, 9),  # 50 % over 9: too few to judge
        _e(5, 950.0, 0.95, 20),  # a low rating alone
        {**_e(6, 1100.0, 0.8, 12), "stuck": {}},
    ]
    summary = _summary(entries)
    assert summary["attention"] == [1, 2, 3]
    assert summary["attention_reasons"] == {
        "1": {"reason": "stuck", "step": "Grados y radianes"},
        "2": {"reason": "inactive", "step": None},
        "3": {"reason": "low_accuracy", "step": None},
    }


def test_spec006_ec_a_group_judges_a_step_of_its_own_course():
    """FR-133, US24-AS2: stuck in course X flags the student in X's group and under «Todos», not
    in the group of another course."""
    bases = {
        1: {"kind": "course", "course_id": "X", "course_name": "X"},
        2: {"kind": "course", "course_id": "Y", "course_name": "Y"},
    }
    entries = [{**_e(1, 1200.0, 0.9, 20, groups=(1, 2)), "stuck": {"X": "Arco y sector"}}]
    summary = console_summary(entries, ALL, bases)
    assert summary["attention"] == [1]
    assert summary["groups"]["1"]["attention"] == [1]
    assert summary["groups"]["1"]["attention_reasons"]["1"]["step"] == "Arco y sector"
    assert summary["groups"]["2"]["attention"] == []

"""
Spec 003 G1 (FR-070 … FR-081, US10 … US13, SC-007): the interactive graph's domain — the answer
format, grading by property with tolerance, named errors, the families and the load check.
"""

import json
import math
from copy import deepcopy
from pathlib import Path

import pytest

from src.domain.learning import graph
from tests.graph_items import (
    CURVE_ITEM,
    EXPLORE_GRAPH,
    FEEDBACK,
    NODE,
    POINT_ITEM,
    TANGENT_ITEM,
    TWO_POINTS_ITEM,
    add_graph_items,
)

SAMPLES = Path(__file__).resolve().parents[2] / "fixtures" / "graph_family_samples.json"


def _rule(item):
    return graph.build_rule(item, FEEDBACK.keys() | {"correct", "default"}, "error_test", "test")


def _grade(item, text):
    return graph.grade(_rule(item), text)


# ── FR-070, FR-071: the answer string ───────────────────────────────────────────────────


@pytest.mark.parametrize(
    "text",
    ["", "3,-2", "3;-2;1", "3", "6;0", "0;-5.5", "abc", "3;-2;", "1.23456;0", "3 ; -2x", "1e1;0"],
)
def test_an_answer_outside_the_format_the_count_or_the_view_is_refused(text):
    assert _grade(POINT_ITEM, text) is None


def test_an_answer_outside_a_parameter_or_slope_range_is_refused():
    assert _grade(CURVE_ITEM, "5;2;0;1") is None  # A ∈ [0, 4]
    assert _grade(TANGENT_ITEM, "7") is None  # slope ∈ [−6, 6]
    assert _grade(CURVE_ITEM, ";".join(["1"] * 13)) is None  # never more than twelve values


def test_an_answer_is_stored_in_its_normal_form():
    assert _grade(POINT_ITEM, "3.0;-2.00")["selected_option"] == "3;-2"
    assert _grade(POINT_ITEM, "−0;1")["selected_option"] == "0;1"
    assert _grade(CURVE_ITEM, "2;2;3.1416;1")["selected_option"] == "2;2;3.1416;1"


# ── FR-077, FR-072: «Pon el punto» and named errors ─────────────────────────────────────


def test_a_point_within_tolerance_is_right_in_order_or_in_any_order():
    for text in ("3;-2", "3.1;-2.1", "2.85;-2"):
        assert _grade(POINT_ITEM, text)["is_expected"] is True, text
    assert _grade(POINT_ITEM, "3.3;-2")["is_expected"] is False
    assert _grade(TWO_POINTS_ITEM, "-1;0;3;0")["is_expected"] is True
    assert _grade(TWO_POINTS_ITEM, "3;0;-1;0")["is_expected"] is True  # any_order
    in_order = {**TWO_POINTS_ITEM, "graph": {**TWO_POINTS_ITEM["graph"], "any_order": False}}
    assert _grade(in_order, "3;0;-1;0")["is_expected"] is False


def test_a_right_answer_answers_correct_with_no_tag():
    graded = _grade(POINT_ITEM, "3;-2")
    assert (graded["feedback_key"], graded["misconception_tag"]) == ("correct", None)


def test_named_errors_answer_in_the_authors_order():
    swapped = _grade(POINT_ITEM, "-2;3")
    assert (swapped["misconception_tag"], swapped["feedback_key"]) == (
        "invierte_coordenadas_punto",
        "coordenadas_invertidas",
    )
    assert _grade(POINT_ITEM, "3;2")["feedback_key"] == "signo_de_la_coordenada"

    near = {
        "answer": [-2, 3.2],
        "misconception": "otro_error_punto",
        "feedback": "signo_de_la_coordenada",
    }
    first = deepcopy(POINT_ITEM)
    first["named_errors"] = [first["named_errors"][0], near]
    second = deepcopy(POINT_ITEM)
    second["named_errors"] = [near, second["named_errors"][0]]
    assert _grade(first, "-2;3.1")["misconception_tag"] == "invierte_coordenadas_punto"
    assert _grade(second, "-2;3.1")["misconception_tag"] == "otro_error_punto"


def test_a_wrong_answer_without_a_named_error_gets_the_default():
    graded = _grade(POINT_ITEM, "1;1")
    assert graded["is_expected"] is False
    assert (graded["feedback_key"], graded["misconception_tag"]) == ("default", "error_test")


# ── FR-078, FR-079, N14: «Ajusta la curva» and «Pon la tangente» ─────────────────────────


def test_a_curve_through_every_data_point_is_right_whatever_its_parameters():
    assert _grade(CURVE_ITEM, "2;2;0;1")["is_expected"] is True
    # The same wave one period (π) later: other numbers, the same curve (N14).
    assert _grade(CURVE_ITEM, "2;2;3.1416;1")["is_expected"] is True
    assert _grade(CURVE_ITEM, "2;2;-3.1416;1")["is_expected"] is True
    assert _grade(CURVE_ITEM, "2;2;0;1.5")["is_expected"] is False
    assert _grade(CURVE_ITEM, "1;2;0;1")["is_expected"] is False


def test_a_curve_matching_a_named_error_answers_it():
    graded = _grade(CURVE_ITEM, "2;0.5;0;1")
    assert graded["is_expected"] is False
    assert graded["misconception_tag"] == "confunde_periodo_con_frecuencia_seno"
    assert graded["feedback_key"] == "periodo_y_frecuencia"


def test_a_slope_within_tolerance_of_the_derivative_is_right():
    assert _grade(TANGENT_ITEM, "2")["is_expected"] is True
    assert _grade(TANGENT_ITEM, "2.2")["is_expected"] is True
    assert _grade(TANGENT_ITEM, "1.5")["is_expected"] is False


def test_the_secant_slope_answers_its_named_error():
    graded = _grade(TANGENT_ITEM, "3")
    assert (graded["misconception_tag"], graded["feedback_key"]) == (
        "usa_la_secante_como_tangente",
        "secante_no_tangente",
    )


# ── FR-076, SC-007: the families ─────────────────────────────────────────────────────────


def test_every_family_matches_the_fixture():
    samples = json.loads(SAMPLES.read_text(encoding="utf-8"))["samples"]
    assert {s["family"] for s in samples} == set(graph.FAMILIES)
    for sample in samples:
        for x, f, df in zip(sample["x"], sample["f"], sample["df"]):
            for got, want in (
                (graph.evaluate(sample["family"], sample["params"], x), f),
                (graph.derivative(sample["family"], sample["params"], x), df),
            ):
                if want is None:
                    assert got is None, (sample["family"], x)
                else:
                    assert math.isclose(got, want, rel_tol=0, abs_tol=1e-9), (sample["family"], x)


def test_pi_strings_are_numbers():
    assert graph.number("pi/6") == pytest.approx(math.pi / 6)
    assert graph.number("-2pi") == pytest.approx(-2 * math.pi)
    assert graph.number("3pi/4") == pytest.approx(3 * math.pi / 4)
    with pytest.raises(ValueError):
        graph.number("tau")


# ── FR-081: the load check ───────────────────────────────────────────────────────────────


def _broken(item, change):
    item = deepcopy(item)
    change(item)
    return item


BAD_ITEMS = {
    "unknown variant": _broken(POINT_ITEM, lambda i: i["graph"].update(variant="spiral")),
    "unknown family": _broken(CURVE_ITEM, lambda i: i["graph"].update(family="spline")),
    "no tolerance": _broken(POINT_ITEM, lambda i: i.update(tolerance=0)),
    "reference outside the view": _broken(POINT_ITEM, lambda i: i.update(reference=[6, -2])),
    "reference off the grid": _broken(POINT_ITEM, lambda i: i.update(reference=[2.5, -2])),
    "reference graded wrong": _broken(CURVE_ITEM, lambda i: i.update(reference=[2, 2, 0, 1.5])),
    "named error graded right": _broken(
        POINT_ITEM, lambda i: i["named_errors"][0].update(answer=[3, -2.1])
    ),
    "named error without text": _broken(
        POINT_ITEM, lambda i: i["named_errors"][0].update(feedback="no_existe")
    ),
    "tangent with no derivative": _broken(
        TANGENT_ITEM,
        lambda i: i["graph"].update(family="logarithmic", fixed=[1, 10, 0], at=-1),
    ),
    "tangent too steep": _broken(
        TANGENT_ITEM,
        lambda i: i["graph"].update(fixed=[20, 0, 0], at=0.25) or i.update(reference=[10]),
    ),
    "data outside the view": _broken(CURVE_ITEM, lambda i: i["graph"]["data"].append([0, 9])),
    "parameter start off its grid": _broken(
        CURVE_ITEM, lambda i: i["graph"]["params"][0].update(start=1.25)
    ),
}


@pytest.mark.parametrize("name", BAD_ITEMS)
def test_the_load_check_refuses_each_bad_item(name):
    with pytest.raises(graph.GraphItemError):
        _rule(BAD_ITEMS[name])


def test_the_load_check_accepts_the_test_items():
    for item in (POINT_ITEM, TWO_POINTS_ITEM, CURVE_ITEM, TANGENT_ITEM):
        _rule(item)
    graph.validate_explore(EXPLORE_GRAPH, "test")


# ── FR-080 and the catalogue (registration, label) ──────────────────────────────────────


def test_the_catalogue_registers_a_graph_item_and_labels_it(monkeypatch):
    from src.domain.learning import prealgebra
    from src.domain.learning.path import interaction_label

    ids = add_graph_items(monkeypatch)
    lesson = prealgebra._LESSONS[NODE]
    registered = {i["interaction_id"]: i for i in lesson["interactions"]}
    practice = len(lesson["content"]["practice"])
    for offset, interaction_id in enumerate(ids):
        assert registered[interaction_id]["type"] == "graph_input"
        assert interaction_label(lesson, interaction_id) == f"Práctica {practice - 3 + offset}"
    graded = prealgebra.evaluate_interaction(NODE, ids[0], "-2;3")
    assert graded["misconception_tag"] == "invierte_coordenadas_punto"
    assert graded["interaction_id"] == ids[0]


def test_an_explore_graph_registers_no_interaction(monkeypatch):
    from src.domain.learning import prealgebra

    before = set(prealgebra._INTERACTION_RULES)
    add_graph_items(monkeypatch, items=[])
    assert set(prealgebra._INTERACTION_RULES) == before
    assert "explore_graph" in prealgebra._LESSONS[NODE]["content"]


def test_a_bad_graph_item_stops_the_catalogue(monkeypatch):
    from src.domain.learning import prealgebra

    with pytest.raises(graph.GraphItemError):
        add_graph_items(monkeypatch, items=[BAD_ITEMS["reference graded wrong"]])
    assert prealgebra  # the catalogue module stays importable; only this registration fails

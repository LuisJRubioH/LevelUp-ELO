"""
Spec 003 G2 (FR-082 … FR-084, US14): three more variants on G1's engine — the conics, the model
fitted to measurements and the derivative sketched point by point.
"""

import json
import math
from copy import deepcopy
from pathlib import Path

import pytest

from src.domain.learning import graph
from tests.graph_items import (
    DERIVATIVE_ITEM,
    ELLIPSE_ITEM,
    FEEDBACK,
    MODEL_ITEM,
    PARABOLA_ITEM,
)

SAMPLES = Path(__file__).resolve().parents[2] / "fixtures" / "graph_family_samples.json"


def _rule(item):
    return graph.build_rule(item, FEEDBACK.keys() | {"correct", "default"}, "error_test", "test")


def _grade(item, text):
    return graph.grade(_rule(item), text)


# ── FR-082: «Atrapa la cónica» ───────────────────────────────────────────────────────────


def test_a_conic_with_centre_and_sizes_within_tolerance_is_right():
    assert _grade(ELLIPSE_ITEM, "1;-1;4;2")["is_expected"] is True
    assert _grade(ELLIPSE_ITEM, "1.2;-1;4;2.2")["is_expected"] is True
    assert _grade(ELLIPSE_ITEM, "1;-1;4;3")["is_expected"] is False
    assert _grade(PARABOLA_ITEM, "0;0;0.25")["is_expected"] is True
    assert _grade(PARABOLA_ITEM, "0;0;-0.25")["is_expected"] is False


def test_a_conic_matching_a_named_error_answers_it():
    swapped = _grade(ELLIPSE_ITEM, "1;-1;2;4")
    assert (swapped["misconception_tag"], swapped["feedback_key"]) == (
        "intercambia_semiejes_elipse",
        "semiejes_intercambiados",
    )
    assert _grade(PARABOLA_ITEM, "0;0;1")["feedback_key"] == "p_y_4p"


@pytest.mark.parametrize("text", ["1;-1;0;2", "1;-1;4", "7;-1;4;2", "1;-1;-4;2", "1;-1;4;11"])
def test_a_conic_with_no_size_a_missing_value_or_outside_the_view_is_refused(text):
    assert _grade(ELLIPSE_ITEM, text) is None


def test_a_parabola_with_p_zero_is_refused():
    assert _grade(PARABOLA_ITEM, "0;0;0") is None


def test_the_conic_residual_matches_the_fixture_and_is_zero_on_the_curve():
    samples = json.loads(SAMPLES.read_text(encoding="utf-8"))["conics"]
    assert {s["conic"] for s in samples} == set(graph.CONICS)
    for sample in samples:
        for (x, y), want in zip(sample["points"], sample["residual"]):
            got = graph.conic_residual(
                sample["conic"], sample["orientation"], sample["params"], x, y
            )
            assert math.isclose(got, want, abs_tol=1e-9), sample["conic"]
    # A point on each curve: (h + a, k) on the ellipse, (h + 2, k + 1) on y = x²/4 + …
    assert graph.conic_residual("ellipse", None, [1, -1, 4, 2], 5, -1) == pytest.approx(0)
    assert graph.conic_residual("parabola", "vertical", [0, 0, 0.25], 2, 4) == pytest.approx(0)
    assert graph.conic_residual("hyperbola", "vertical", [0, 0, 3, 2], 0, 2) == pytest.approx(0)


# ── FR-083: «Ajusta el modelo» ───────────────────────────────────────────────────────────


def test_a_model_within_the_rms_bound_is_right():
    assert _grade(MODEL_ITEM, "2;1")["is_expected"] is True
    assert _grade(MODEL_ITEM, "2;1.1")["is_expected"] is True  # RMS ≈ 0.17
    assert _grade(MODEL_ITEM, "2.1;0.5")["is_expected"] is False  # RMS ≈ 0.38
    assert _grade(MODEL_ITEM, "2.5;0")["is_expected"] is False


def test_a_model_matching_a_named_error_answers_it():
    graded = _grade(MODEL_ITEM, "1;2")
    assert (graded["misconception_tag"], graded["feedback_key"]) == (
        "intercambia_pendiente_y_corte",
        "pendiente_y_corte",
    )


# ── FR-084: «Dibuja la derivada» ─────────────────────────────────────────────────────────


def test_a_derivative_sketch_within_tolerance_and_with_its_signs_is_right():
    assert _grade(DERIVATIVE_ITEM, "-4;-2;0;2;4")["is_expected"] is True
    assert _grade(DERIVATIVE_ITEM, "-4;-2;0;2;5")["is_expected"] is False
    # Zero within the tolerance counts as zero, on either side.
    item = deepcopy(DERIVATIVE_ITEM)
    item["tolerance"] = 0.5
    assert _grade(item, "-4;-2;0;2;4")["is_expected"] is True


def test_the_sign_is_required_where_the_derivative_is_not_near_zero():
    item = deepcopy(DERIVATIVE_ITEM)
    item["graph"]["xs"] = [-1, 0.75, 1, 2, 3]  # f′(0.75) = −0.5
    item["graph"]["view"]["step"] = [1, 0.25]
    item["reference"] = [-4, -0.5, 0, 2, 4]
    item["tolerance"] = 0.3
    item["named_errors"] = []
    assert _grade(item, "-4;-0.5;0;2;4")["is_expected"] is True
    assert _grade(item, "-4;-0.25;0;2;4")["is_expected"] is True
    # The other side of zero, where f′ is clearly negative: wrong.
    assert _grade(item, "-4;0.25;0;2;4")["is_expected"] is False
    # Where f′ is within the tolerance of zero, a height on either side counts as zero.
    near = deepcopy(item)
    near["tolerance"] = 0.75
    near["reference"] = [-4, -0.5, 0, 2, 4]
    assert _grade(near, "-4;0.25;0;2;4")["is_expected"] is True


def test_drawing_f_itself_answers_its_named_error():
    graded = _grade(DERIVATIVE_ITEM, "3;0;-1;0;3")
    assert (graded["misconception_tag"], graded["feedback_key"]) == (
        "dibuja_la_funcion_no_su_derivada",
        "eso_es_f",
    )


# ── FR-081 over G2's variants ────────────────────────────────────────────────────────────


def _broken(item, change):
    item = deepcopy(item)
    change(item)
    return item


BAD_ITEMS = {
    "unknown conic": _broken(ELLIPSE_ITEM, lambda i: i["graph"].update(conic="oval")),
    "parabola without orientation": _broken(PARABOLA_ITEM, lambda i: i["graph"].pop("orientation")),
    "conic reference off the grid": _broken(
        ELLIPSE_ITEM, lambda i: i.update(reference=[1, -1, 4.5, 2])
    ),
    "conic error graded right": _broken(
        ELLIPSE_ITEM, lambda i: i["named_errors"][0].update(answer=[1, -1, 4, 2.2])
    ),
    "model reference outside its bound": _broken(
        MODEL_ITEM, lambda i: i.update(reference=[2.5, 0])
    ),
    "derivative with two abscissas": _broken(
        DERIVATIVE_ITEM, lambda i: i["graph"].update(xs=[0, 1]) or i.update(reference=[-2, 0])
    ),
    "derivative abscissas not increasing": _broken(
        DERIVATIVE_ITEM, lambda i: i["graph"].update(xs=[3, 2, 1, 0, -1])
    ),
    "derivative leaving the view": _broken(
        DERIVATIVE_ITEM, lambda i: i["graph"].update(fixed=[3, 1, -1])
    ),
}


@pytest.mark.parametrize("name", BAD_ITEMS)
def test_the_load_check_refuses_each_bad_g2_item(name):
    with pytest.raises(graph.GraphItemError):
        _rule(BAD_ITEMS[name])


def test_the_load_check_accepts_the_g2_test_items():
    for item in (ELLIPSE_ITEM, PARABOLA_ITEM, MODEL_ITEM, DERIVATIVE_ITEM):
        _rule(item)

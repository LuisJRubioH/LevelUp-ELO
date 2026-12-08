"""Spec 003 G1: the interactive graph of a lesson — families, answer format, grading, load check.

Pure functions, no I/O (AGENTS R2). The browser mirrors `FAMILIES` in
`frontend/src/components/Graph/families.ts`; `tests/fixtures/graph_family_samples.json` holds the
values both must agree on (FR-076, SC-007).

An item of kind `graph` carries a public `graph` object (what is drawn and what moves) and three
grading keys that never leave the server (FR-073): `reference` (an answer the author declares,
checked at load), `tolerance` and `named_errors`. Answers, references and named errors are flat
lists of numbers in the order the answer string gives them:

- `point`: x1, y1, x2, y2, … — one pair per handle;
- `curve`: one value per parameter of the family, in the family's order;
- `tangent`: the slope m.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Callable

# ── Numbers that may be multiples of π (views and steps of a trigonometric plane) ──────────

_PI_RE = re.compile(r"(-?)(\d+(?:\.\d+)?)?pi(?:/(\d+))?")


def number(value) -> float:
    """A JSON number, or a string `pi`, `-2pi`, `pi/6`, `3pi/4`."""
    if isinstance(value, bool):
        raise ValueError(f"not a number: {value!r}")
    if isinstance(value, (int, float)):
        return float(value)
    match = _PI_RE.fullmatch(str(value).replace(" ", ""))
    if not match:
        raise ValueError(f"not a number: {value!r}")
    sign = -1.0 if match.group(1) else 1.0
    factor = float(match.group(2)) if match.group(2) else 1.0
    divisor = float(match.group(3)) if match.group(3) else 1.0
    return sign * factor * math.pi / divisor


# ── Families (FR-076) ────────────────────────────────────────────────────────────────────


def _exp_ok(p):
    return p[1] > 0 and p[1] != 1


FAMILIES: dict[str, dict] = {
    "linear": {
        "params": ("m", "b"),
        "f": lambda x, p: p[0] * x + p[1],
        "df": lambda x, p: p[0],
    },
    "quadratic": {
        "params": ("a", "h", "k"),
        "f": lambda x, p: p[0] * (x - p[1]) ** 2 + p[2],
        "df": lambda x, p: 2 * p[0] * (x - p[1]),
    },
    "cubic": {
        "params": ("a", "b", "c", "d"),
        "f": lambda x, p: p[0] * x**3 + p[1] * x**2 + p[2] * x + p[3],
        "df": lambda x, p: 3 * p[0] * x**2 + 2 * p[1] * x + p[2],
    },
    "sine": {
        "params": ("A", "B", "C", "D"),
        "f": lambda x, p: p[0] * math.sin(p[1] * (x - p[2])) + p[3],
        "df": lambda x, p: p[0] * p[1] * math.cos(p[1] * (x - p[2])),
    },
    "cosine": {
        "params": ("A", "B", "C", "D"),
        "f": lambda x, p: p[0] * math.cos(p[1] * (x - p[2])) + p[3],
        "df": lambda x, p: -p[0] * p[1] * math.sin(p[1] * (x - p[2])),
    },
    "exponential": {
        "params": ("a", "b", "c"),
        "f": lambda x, p: p[0] * p[1] ** x + p[2],
        "df": lambda x, p: p[0] * p[1] ** x * math.log(p[1]),
        "ok": lambda x, p: _exp_ok(p),
    },
    "logarithmic": {
        "params": ("a", "b", "c"),
        "f": lambda x, p: p[0] * math.log(x) / math.log(p[1]) + p[2],
        "df": lambda x, p: p[0] / (x * math.log(p[1])),
        "ok": lambda x, p: x > 0 and _exp_ok(p),
    },
}


def _call(kind: str, family: str, params, x: float) -> float | None:
    spec = FAMILIES[family]
    ok: Callable = spec.get("ok", lambda x, p: True)
    if not ok(x, params):
        return None
    try:
        value = spec[kind](x, tuple(params))
    except (ArithmeticError, ValueError):
        return None
    return value if math.isfinite(value) else None


def evaluate(family: str, params, x: float) -> float | None:
    """f(x) for the family, or None where it is not defined."""
    return _call("f", family, params, x)


def derivative(family: str, params, x: float) -> float | None:
    """f′(x) for the family, or None where it is not defined."""
    return _call("df", family, params, x)


# ── The answer string (FR-070, FR-071) ───────────────────────────────────────────────────

ANSWER_RE = re.compile(r"-?\d{1,4}(?:\.\d{1,4})?(?:;-?\d{1,4}(?:\.\d{1,4})?){0,11}")
MAX_VALUES = 12
_EPS = 1e-9

VARIANTS = ("point", "curve", "tangent")


def format_value(value: float) -> str:
    """Four decimals at most, no trailing zeros, never `-0`."""
    text = f"{round(value, 4):.4f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def format_answer(values) -> str:
    return ";".join(format_value(v) for v in values)


def _bounds(graph: dict) -> list[tuple[float, float]]:
    """The interval each answer value must lie in, in answer order."""
    variant = graph["variant"]
    if variant == "point":
        x = tuple(number(v) for v in graph["view"]["x"])
        y = tuple(number(v) for v in graph["view"]["y"])
        return [x, y] * len(graph["handles"])
    if variant == "curve":
        return [tuple(number(v) for v in p["range"]) for p in graph["params"]]
    if variant == "tangent":
        return [tuple(number(v) for v in graph["slope_range"])]
    raise ValueError(f"unknown graph variant: {variant!r}")


def _in_bounds(values, bounds) -> bool:
    return len(values) == len(bounds) and all(
        lo - _EPS <= v <= hi + _EPS for v, (lo, hi) in zip(values, bounds)
    )


def parse_answer(graph: dict, text: str) -> tuple[float, ...] | None:
    """The handles' values, or None when the answer is malformed (FR-071): not in the format,
    a count other than the item's handles, or a value outside the view or a parameter's range."""
    raw = text.strip().replace("−", "-")
    if not ANSWER_RE.fullmatch(raw):
        return None
    values = tuple(float(part) for part in raw.split(";"))
    if not _in_bounds(values, _bounds(graph)):
        return None
    return values


# ── Grading (FR-072, FR-077 … FR-079; N14) ───────────────────────────────────────────────


def _points(values) -> list[tuple[float, float]]:
    return list(zip(values[0::2], values[1::2]))


def _same_points(graph: dict, answer, wanted, tolerance: float) -> bool:
    got, want = _points(answer), _points(wanted)
    orders = itertools.permutations(got) if graph.get("any_order") else [got]
    return any(
        all(math.dist(g, w) <= tolerance + _EPS for g, w in zip(order, want)) for order in orders
    )


def _curve_through(family: str, params, targets, tolerance: float) -> bool:
    """Every target point lies within the tolerance, measured vertically, of the curve."""
    for x, y in targets:
        value = evaluate(family, params, x)
        if value is None or abs(value - y) > tolerance + _EPS:
            return False
    return True


def _data(graph: dict) -> list[tuple[float, float]]:
    return [(number(x), number(y)) for x, y in graph["data"]]


def is_right(graph: dict, rule: dict, values) -> bool:
    """The property the variant names, with the item's tolerance."""
    variant, tolerance = graph["variant"], rule["tolerance"]
    if variant == "point":
        return _same_points(graph, values, rule["reference"], tolerance)
    if variant == "curve":
        # N14: graded by what it draws — the curve passes through every data point.
        return _curve_through(graph["family"], values, _data(graph), tolerance)
    if variant == "tangent":
        slope = derivative(graph["family"], graph["fixed"], number(graph["at"]))
        return slope is not None and abs(values[0] - slope) <= tolerance + _EPS
    raise ValueError(f"unknown graph variant: {variant!r}")


def matches_error(graph: dict, rule: dict, values, error_answer) -> bool:
    """A named error is an alternative answer under the same property and tolerance (FR-072)."""
    variant, tolerance = graph["variant"], rule["tolerance"]
    if variant == "point":
        return _same_points(graph, values, error_answer, tolerance)
    if variant == "curve":
        targets = []
        for x, _ in _data(graph):
            y = evaluate(graph["family"], error_answer, x)
            if y is None:
                return False
            targets.append((x, y))
        return _curve_through(graph["family"], values, targets, tolerance)
    if variant == "tangent":
        return abs(values[0] - error_answer[0]) <= tolerance + _EPS
    raise ValueError(f"unknown graph variant: {variant!r}")


def grade(rule: dict, text: str) -> dict | None:
    """`{selected_option, is_expected, misconception_tag, feedback_key}`, or None if malformed."""
    graph = rule["graph"]
    values = parse_answer(graph, text)
    if values is None:
        return None
    selected = format_answer(values)
    if is_right(graph, rule, values):
        return {
            "selected_option": selected,
            "is_expected": True,
            "misconception_tag": None,
            "feedback_key": "correct",
        }
    for error in rule.get("named_errors", []):
        if matches_error(graph, rule, values, error["answer"]):
            return {
                "selected_option": selected,
                "is_expected": False,
                "misconception_tag": error["misconception"],
                "feedback_key": error["feedback"],
            }
    return {
        "selected_option": selected,
        "is_expected": False,
        "misconception_tag": rule["default_misconception"],
        "feedback_key": "default",
    }


# ── The load check (FR-081) ──────────────────────────────────────────────────────────────


class GraphItemError(ValueError):
    """A graph item the catalogue refuses to load."""


def _on_grid(value: float, step: float) -> bool:
    return abs(value / step - round(value / step)) <= 1e-6


def _check(condition: bool, where: str, why: str) -> None:
    if not condition:
        raise GraphItemError(f"{where}: {why}")


def _check_view(view: dict, where: str) -> None:
    for axis in ("x", "y"):
        lo, hi = (number(v) for v in view[axis])
        _check(lo < hi, where, f"the {axis} axis needs a range from low to high")
    steps = [number(s) for s in view["step"]]
    _check(len(steps) == 2 and all(s > 0 for s in steps), where, "the view needs two steps > 0")


def _check_params(graph: dict, where: str) -> None:
    family = graph.get("family")
    _check(family in FAMILIES, where, f"unknown family {family!r}")
    names = FAMILIES[family]["params"]
    params = graph["params"]
    _check([p["name"] for p in params] == list(names), where, f"{family} takes {names}")
    for p in params:
        lo, hi = (number(v) for v in p["range"])
        step, start = number(p["step"]), number(p["start"])
        _check(lo < hi and step > 0, where, f"parameter {p['name']}: bad range or step")
        _check(lo - _EPS <= start <= hi + _EPS, where, f"parameter {p['name']}: start out of range")
        _check(_on_grid(start, step), where, f"parameter {p['name']}: start off its grid")
        _check(bool(p.get("label")), where, f"parameter {p['name']}: no label")


def validate_explore(graph: dict, where: str) -> None:
    """An exploration graph (FR-080): a known family and parameters inside their ranges."""
    _check(graph.get("variant") == "explore", where, "an exploration graph has variant explore")
    _check_view(graph["view"], where)
    _check_params(graph, where)


def validate_item(item: dict, feedback_keys, where: str) -> None:
    """Raise GraphItemError for an item the catalogue must not load (FR-081)."""
    graph = item.get("graph") or {}
    variant = graph.get("variant")
    _check(variant in VARIANTS, where, f"unknown graph variant {variant!r}")
    _check_view(graph["view"], where)
    tolerance = item.get("tolerance")
    _check(
        isinstance(tolerance, (int, float)) and not isinstance(tolerance, bool) and tolerance > 0,
        where,
        "the tolerance must be a number > 0",
    )
    step_x, step_y = (number(s) for s in graph["view"]["step"])

    if variant == "point":
        handles = graph.get("handles") or []
        _check(1 <= len(handles) <= 4, where, "a point item has one to four handles")
        _check(all(h.get("id") and h.get("label") for h in handles), where, "handle without label")
        grid = [step_x, step_y] * len(handles)
    elif variant == "curve":
        _check_params(graph, where)
        data = graph.get("data") or []
        _check(len(data) >= 2, where, "a curve item shows at least two data points")
        (x_lo, x_hi), (y_lo, y_hi) = (
            tuple(number(v) for v in graph["view"][a]) for a in ("x", "y")
        )
        for x, y in _data(graph):
            _check(x_lo <= x <= x_hi and y_lo <= y <= y_hi, where, "a data point outside the view")
        display = graph.get("display_tolerance")
        _check(isinstance(display, (int, float)) and display > 0, where, "no display_tolerance")
        grid = [number(p["step"]) for p in graph["params"]]
    else:  # tangent
        family = graph.get("family")
        _check(family in FAMILIES, where, f"unknown family {family!r}")
        fixed = graph.get("fixed") or []
        _check(len(fixed) == len(FAMILIES[family]["params"]), where, "fixed parameters count")
        x0 = number(graph["at"])
        (x_lo, x_hi), (y_lo, y_hi) = (
            tuple(number(v) for v in graph["view"][a]) for a in ("x", "y")
        )
        y0 = evaluate(family, fixed, x0)
        _check(x_lo <= x0 <= x_hi, where, "the point lies outside the view")
        _check(y0 is not None and y_lo <= y0 <= y_hi, where, "the curve misses the view there")
        slope = derivative(family, fixed, x0)
        steepest = 4 * (y_hi - y_lo) / (x_hi - x_lo)
        _check(slope is not None, where, "the curve has no derivative at the point")
        _check(abs(slope) <= steepest, where, "the tangent is steeper than the view can show")
        slope_step = number(graph.get("slope_step", 0))
        lo, hi = (number(v) for v in graph["slope_range"])
        _check(slope_step > 0 and lo < hi, where, "bad slope_step or slope_range")
        grid = [slope_step]

    rule = {"graph": graph, "tolerance": tolerance}
    reference = [number(v) for v in item.get("reference") or []]
    bounds = _bounds(graph)
    _check(_in_bounds(reference, bounds), where, "the reference answer is outside the view")
    _check(all(_on_grid(v, s) for v, s in zip(reference, grid)), where, "reference off the grid")
    _check(is_right(graph, {**rule, "reference": reference}, reference), where, "reference wrong")
    rule["reference"] = reference

    for error in item.get("named_errors", []):
        answer = [number(v) for v in error["answer"]]
        _check(_in_bounds(answer, bounds), where, "a named error outside the view")
        _check(not is_right(graph, rule, answer), where, "a named error is graded right")
        _check(
            error.get("feedback") in feedback_keys, where, f"no text for {error.get('feedback')}"
        )
        _check(bool(error.get("misconception")), where, "a named error without misconception")


def build_rule(item: dict, feedback_keys, default_misconception: str, where: str) -> dict:
    """Check the item (FR-081) and return the server's rule: the public graph and the grading
    keys, numbers resolved. The rule never reaches the browser (FR-073)."""
    validate_item(item, feedback_keys, where)
    return {
        "graph": item["graph"],
        "reference": [number(v) for v in item["reference"]],
        "tolerance": float(item["tolerance"]),
        "named_errors": [
            {**error, "answer": [number(v) for v in error["answer"]]}
            for error in item.get("named_errors", [])
        ],
        "default_misconception": default_misconception,
    }

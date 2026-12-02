"""
Spec 006 delivery IF (FR-103 … FR-106): an institution's report on a test.

For one test, what the institution's students answered on the attempt that counts, beside the
whole municipality's (every institution the test was given to, never named): the share right per
mathematical thinking (`src/domain/bank/pensamiento.py`) and per question. A question is named by
its place in the test (P1, P2, …), its topic, thinking and difficulty level — never its statement:
the olympiad's items are reserved, unseen questions. Pure: no I/O.
"""

from __future__ import annotations

from src.domain.bank.pensamiento import PENSAMIENTOS, SIN_CLASIFICAR, pensamiento_of
from src.domain.exams.draw import bands

LEVELS = ("Bajo", "Medio", "Alto")


def _share(right: int, total: int) -> dict:
    return {
        "right": right,
        "total": total,
        "pct": round(right / total * 100, 1) if total else None,
    }


def item_meta(items: list[dict]) -> dict:
    """Each item of the test (`{"id", "topic", "difficulty"}`, in the test's order) by id: its
    label P1…, topic, thinking and difficulty level (the test's items cut in thirds)."""
    meta = {}
    for position, item in enumerate(items, start=1):
        meta[item["id"]] = {
            "label": f"P{position}",
            "topic": item.get("topic") or "",
            "pensamiento": pensamiento_of(item.get("topic")),
            "level": None,
        }
    if items:
        levels = LEVELS if len(items) >= len(LEVELS) else LEVELS[-len(items) :]
        for level, band in zip(levels, bands(items, len(levels))):
            for item in band:
                meta[item["id"]]["level"] = level
    return meta


def _tally(answers, meta: dict, key) -> dict:
    counts: dict = {}
    for item_id, right in answers:
        if item_id not in meta:
            continue
        bucket = counts.setdefault(key(meta[item_id], item_id), [0, 0])
        bucket[0] += 1 if right else 0
        bucket[1] += 1
    return counts


def compare_results(
    institution_answers: list[tuple[str, bool]],
    municipal_answers: list[tuple[str, bool]],
    meta: dict,
) -> dict:
    """`*_answers`: (item_id, is_correct) of each counted attempt's items — the institution's
    students', and every student's the test was given to. Returns the share right per thinking
    (in MEN's order, then «Razonamiento lógico» and «Sin clasificar») and per question (in the
    test's order), each for the institution and the municipality."""
    by_thinking = {
        "inst": _tally(institution_answers, meta, lambda m, _: m["pensamiento"]),
        "all": _tally(municipal_answers, meta, lambda m, _: m["pensamiento"]),
    }
    thinkings = [p for p in (*PENSAMIENTOS, SIN_CLASIFICAR) if p in by_thinking["all"]]
    by_item = {
        "inst": _tally(institution_answers, meta, lambda _, item_id: item_id),
        "all": _tally(municipal_answers, meta, lambda _, item_id: item_id),
    }
    return {
        "by_pensamiento": [
            {
                "pensamiento": p,
                "institution": _share(*by_thinking["inst"].get(p, [0, 0])),
                "municipal": _share(*by_thinking["all"].get(p, [0, 0])),
            }
            for p in thinkings
        ],
        "by_question": [
            {
                **{k: m[k] for k in ("label", "topic", "pensamiento", "level")},
                "institution": _share(*by_item["inst"].get(item_id, [0, 0])),
                "municipal": _share(*by_item["all"].get(item_id, [0, 0])),
            }
            for item_id, m in meta.items()
            if item_id in by_item["all"]
        ],
    }


def mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 1) if values else None

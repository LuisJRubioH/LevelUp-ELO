"""
Spec 006 delivery SO (FR-074 … FR-077): each attempt of a template draws its own test.

A template whose teacher set `draw_count` (N > 0) is a bank: each attempt takes N of its
multiple-choice items of comparable difficulty — the bank sorted by difficulty and cut into N bands
of (nearly) equal size, one item drawn from each band — and one open question of each kind the
template has (a short answer, a procedure). Within a band, and among the open questions of a kind,
what the student has not seen in an earlier attempt comes first. `draw_count` 0 keeps every item
and every open question, as before. Pure: the caller passes the random source.
"""

from __future__ import annotations

from random import Random


def bands(items: list[dict], n: int) -> list[list[dict]]:
    """The bank sorted by difficulty (then id) and cut into `n` consecutive bands whose sizes
    differ by at most one."""
    ordered = sorted(items, key=lambda it: (float(it.get("difficulty") or 0), str(it["id"])))
    size = len(ordered)
    return [ordered[k * size // n : (k + 1) * size // n] for k in range(n)]


def _pick(candidates: list, seen: set, rng: Random, key):
    unseen = [c for c in candidates if key(c) not in seen]
    return rng.choice(unseen or candidates)


def draw_items(items: list[dict], n: int, seen: set, rng: Random) -> list[str]:
    """The ids of the `n` items an attempt takes, one per difficulty band, the unseen first; every
    item when `n` is 0 or not smaller than the bank."""
    if n <= 0 or n >= len(items):
        return [it["id"] for it in items]
    return [_pick(band, seen, rng, lambda it: it["id"])["id"] for band in bands(items, n)]


def draw_open_questions(questions: list[dict], seen: set, rng: Random) -> list[int]:
    """One open question of each kind the template has, the unseen first, in the template's
    order of kinds; the template's position order otherwise."""
    chosen = []
    for kind in dict.fromkeys(q["kind"] for q in questions):
        of_kind = [q for q in questions if q["kind"] == kind]
        chosen.append(_pick(of_kind, seen, rng, lambda q: q["id"]))
    chosen.sort(key=lambda q: questions.index(q))
    return [q["id"] for q in chosen]


def valid_draw(draw_count: int, bank_size: int) -> bool:
    """0 (every item) or from 1 to the bank's size."""
    return draw_count == 0 or 1 <= draw_count <= bank_size

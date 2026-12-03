"""
Spec 006 delivery TB (FR-107 … FR-111): the board of the olympiad's final, projected in the room.

While the finalists answer, each one appears under their institution only by a code — stable for
the board, telling neither their name nor their grade — with how many multiple-choice items they
have right so far; the open questions, which weigh more, stay hidden until the awards. At the
awards the board reveals the first three of each grade and the main prize, once every grade is
decided. The main prize follows the criterion the organisers chose: the highest percentage
(option A) or the farthest above the mean of one's own grade's finalists (option B, standardised).
Pure: no I/O.
"""

from __future__ import annotations

import hashlib
from math import sqrt

from src.domain.exams.classification import BREAK, classify_block

PERCENTAGE = "percentage"  # option A
STANDARDIZED = "standardized"  # option B
CRITERIA = (PERCENTAGE, STANDARDIZED)
PLACES = 3

_LETTERS = "ACDEFHJKLMNPRTUVWXY"  # no look-alikes (B/8, I/1, O/0, S/5, G/6, Q, Z/2)


def board_code(template_id: int, user_id: int) -> str:
    """A finalist's code on the board: three letters and a digit, the same on every refresh."""
    digest = hashlib.sha256(f"tablero:{template_id}:{user_id}".encode()).digest()
    letters = "".join(_LETTERS[b % len(_LETTERS)] for b in digest[:3])
    return f"{letters}{digest[3] % 10}"


def unique_codes(keys: list[tuple[int, int]]) -> dict[tuple[int, int], str]:
    """Codes for (template_id, user_id) pairs, a suffix added in the rare case two collide."""
    codes: dict[tuple[int, int], str] = {}
    taken: set[str] = set()
    for key in sorted(keys):
        code = board_code(*key)
        base, n = code, 2
        while code in taken:
            code, n = f"{base}-{n}", n + 1
        taken.add(code)
        codes[key] = code
    return codes


def right_so_far(item_ids: list[str], chosen: dict, correct: dict) -> tuple[int, int, int]:
    """(right, answered, total) of a session's multiple choice from the options saved so far."""
    answered = [i for i in item_ids if chosen.get(i)]
    right = sum(1 for i in answered if chosen[i] == correct.get(i))
    return right, len(answered), len(item_ids)


def podium(entries: list[dict], places: int = PLACES) -> list[dict]:
    """The first `places` of one grade's finalists (`{"user_id", "name", "grade", "open_score",
    "top_score"}`, grade None = did not take it): ranked by the grade, then the open questions,
    then the hardest items — the final's criteria 1 and 2; students still equal share the place
    and are marked `tied` (criterion 3, the written problem, is decided off the platform)."""
    entries = [{**e, "previous": None} for e in entries]
    block = classify_block(entries, places, BREAK)
    ranked = [r for r in block["rows"] if r["rank"] is not None and r["rank"] <= places]
    ranks = [r["rank"] for r in ranked]
    return [{**r, "position": r["rank"], "tied": ranks.count(r["rank"]) > 1} for r in ranked]


def _scores(groups: list[list[dict]], criterion: str) -> list[tuple[float, dict]]:
    scored = []
    for group in groups:
        taken = [e for e in group if e.get("grade") is not None]
        if not taken:
            continue
        if criterion == PERCENTAGE:
            scored.extend((float(e["grade"]), e) for e in taken)
            continue
        mean = sum(e["grade"] for e in taken) / len(taken)
        sd = sqrt(sum((e["grade"] - mean) ** 2 for e in taken) / len(taken))
        scored.extend(((e["grade"] - mean) / sd if sd else 0.0, e) for e in taken)
    return scored


def main_prize(groups: list[list[dict]], criterion: str) -> list[dict]:
    """The main prize's winners among every grade's finalists (`groups`, one list per grade):
    the best score by `criterion` — several when they tie — each with its `score` (the
    percentage, or how many standard deviations above their grade's mean)."""
    scored = _scores(groups, criterion)
    if not scored:
        return []
    best = max(round(s, 6) for s, _ in scored)
    return [{**e, "score": round(s, 2)} for s, e in scored if round(s, 6) == best]

"""
Spec 006 delivery CL (FR-092 … FR-097): a phase's classification, per institution and grade.

The olympiad's virtual phases are internal to each institution: the students of one institution
and grade compete among themselves, on the grade of the attempt that counts (FR-070), and the best
`quota` of each block go on. Two ways to settle who is in at the cut, as the template says:

- `all` (phase 1): a tie at the last place lets every tied student in — the ranking is by grade
  alone, with competition ranks (1, 2, 2, 4), and a rank within the quota qualifies;
- `break` (phase 2, the final): a tie is settled, in order, by the score on the open questions,
  then by the score on the items of the highest difficulty level, then by the grade of the previous
  phase; students still equal at the cut are an unresolved tie the organisers decide.

A block is closed only when no grade in it is pending (a procedure the teacher has not decided,
or — spec 006 PA — a sheet on paper not captured yet, whose student has no grade so far); until
then it is provisional. A practice test is never classified. Pure: no I/O.
"""

from __future__ import annotations

ALL = "all"
BREAK = "break"
TIE_RULES = (ALL, BREAK)
DIFFICULTY_LEVELS = 3  # low, medium, high: the bank cut into thirds by difficulty

QUALIFIES = "qualifies"
OUT = "out"
TIED = "tied"  # an unresolved tie at the cut: the organisers decide
ABSENT = "absent"  # did not take it
RANKED = "ranked"  # no quota: a ranking only


def top_level_score(answers: list[tuple[str, bool]], top_ids: set) -> float:
    """Percentage right among an attempt's items that are in the highest difficulty level;
    0 when the attempt drew none of them. `answers`: (item_id, is_correct)."""
    top = [right for item_id, right in answers if item_id in top_ids]
    return sum(1 for right in top if right) / len(top) * 100 if top else 0.0


def _key(entry: dict, tie_rule: str) -> tuple:
    if tie_rule == ALL:
        return (-entry["grade"],)
    previous = entry.get("previous")
    return (
        -entry["grade"],
        -round(entry.get("open_score") or 0.0, 6),
        -round(entry.get("top_score") or 0.0, 6),
        -(previous if previous is not None else -1.0),
    )


def classify_block(entries: list[dict], quota: int, tie_rule: str) -> dict:
    """One institution and grade. `entries`: each `{"user_id", "name", "grade"}` — `grade` None
    when the student did not take it — and `pending`, `open_score`, `top_score`, `previous`.
    Returns the rows in order, each with its `rank` (None when absent) and `status`, whether the
    block is `closed` and whether a tie at the cut is `unresolved`."""
    taken = [e for e in entries if e.get("grade") is not None]
    absent = [e for e in entries if e.get("grade") is None]
    taken.sort(key=lambda e: (_key(e, tie_rule), e["name"].casefold(), e["user_id"]))
    rows = []
    rank = 0
    previous_key = None
    for position, entry in enumerate(taken, start=1):
        key = _key(entry, tie_rule)
        if key != previous_key:
            rank = position
            previous_key = key
        rows.append({**entry, "rank": rank})
    unresolved, last = False, None
    if quota > 0:
        within = [r for r in rows if r["rank"] <= quota]
        if tie_rule == BREAK and len(within) > quota:
            last = max(r["rank"] for r in within)
            unresolved = True
        for r in rows:
            if r["rank"] > quota:
                r["status"] = OUT
            elif unresolved and r["rank"] == last:
                r["status"] = TIED
            else:
                r["status"] = QUALIFIES
    else:
        for r in rows:
            r["status"] = RANKED
    for entry in sorted(absent, key=lambda e: (e["name"].casefold(), e["user_id"])):
        rows.append({**entry, "rank": None, "status": ABSENT})
    return {
        "rows": rows,
        "closed": not any(e.get("pending") for e in entries),
        "unresolved": unresolved,
    }


def classify(entries: list[dict], quota: int, tie_rule: str) -> list[dict]:
    """Every block: `entries` carry `institution_key`, `institution` and `level` (the grade of
    school, 6–11, or None) besides `classify_block`'s fields. Blocks in institution then grade
    order, each with its `institution`, `level`, rows, `closed` and `unresolved`."""
    blocks: dict[tuple, dict] = {}
    for entry in entries:
        key = (entry["institution_key"] or "", entry["level"])
        block = blocks.setdefault(
            key, {"institution": entry["institution"], "level": entry["level"], "entries": []}
        )
        block["entries"].append(entry)
    out = []
    for key in sorted(blocks, key=lambda k: (k[0], k[1] is None, k[1] or 0)):
        block = blocks[key]
        out.append(
            {
                "institution": block["institution"],
                "level": block["level"],
                **classify_block(block["entries"], quota, tie_rule),
            }
        )
    return out


def admitted(status: str) -> bool:
    """Whether a status lets the student into the next phase: a qualifier, or a student in an
    unresolved tie at the cut, whom the organisers have not excluded."""
    return status in (QUALIFIES, TIED)

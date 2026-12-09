"""Splits the ratings stored on a topic the bank regrouped into several (spec 008 delivery RG;
owner, 2026-12-09).

Per student and course, the rating on the old topic («Trigonometría» in `trigonometria`,
`olimpiada_10` and `olimpiada_11`) is copied to every new topic as its starting point — the same
rating and RD, marked approximate with the old key as provenance — so the course rating does not
move the day of the change; a new-topic row the student already has is never touched. The old row
is archived in `student_course_topic_elo_archive` and removed from the live store. Attempts are
never touched. The regroups are the ones recorded with the bank (`items/topic_regroups.json`).

Run right after the deploy that carries RG: `python scripts/repairs/split_topic_ratings.py`
(counts), then with `--apply`. Running it again finds nothing.
"""

import argparse
import json
import os

from _repair import _repository

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REGROUPS = os.path.join(ROOT, "items", "topic_regroups.json")

if __name__ == "__main__":
    from src.domain.bank.rules import rating_splitting

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write the changes (default: count)")
    args = parser.parse_args()
    with open(REGROUPS, encoding="utf-8") as handle:
        splitting = rating_splitting(json.load(handle))
    rows = _repository().split_topic_ratings(splitting, apply=args.apply)
    if args.apply:
        print(f"{rows} ratings split into their new topics and archived")
    else:
        print(f"{rows} ratings would be split and archived (dry run; --apply to write)")

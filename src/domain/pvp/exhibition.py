"""
src/domain/pvp/exhibition.py
============================
Spec 007 delivery EX (FR-080 … FR-084): the League's exhibition, for the olympiad's final.

While its teacher keeps an exhibition of a subject open, the subject's enrolled students may join
a queue of its own: there students of different institutions meet (a test user still meets only
test users), no rating in the subject is needed, and no match moves a rating — each closes with
the reason `exhibition`. The ordinary queue is untouched. Pure: no I/O.
"""

from __future__ import annotations

EXHIBITION_REASON = "exhibition"
MIN_MINUTES = 10
MAX_MINUTES = 480
_SUFFIX = "#exhibicion"


def queue_key(course_id: str, exhibition: bool) -> str:
    """The lobby queue a student waits in: the subject's, or its exhibition's."""
    return f"{course_id}{_SUFFIX}" if exhibition else course_id


def valid_minutes(minutes: int) -> bool:
    return MIN_MINUTES <= minutes <= MAX_MINUTES

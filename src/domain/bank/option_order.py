"""The order in which a question's options are shown (calibration review, Dec 2026).

Some sources write the correct answer first: 89 % of the olympiad's practice questions and about a
third of Precálculo's new ones. The app shows options in the stored order, so a student could learn
that the answer is usually the first one. A question whose id hashes its options keeps that id, so
the source order stays as written and only the bank's order changes: a fixed shuffle seeded by the
question's id, the same on every build. An option that refers to the others («Ninguna de las
anteriores», «Todas», «Ambas») stays last, in its place. Pure: no I/O.
"""

from __future__ import annotations

import hashlib
import re

# An option that only makes sense after the others.
# «Ninguno: depende de la mesa» is an answer of its own and moves like the rest.
_LAST = re.compile(
    r"anteriores|^\s*(Ambas|Ambos)\b|^\s*(Ninguna|Ninguno|Todas|Todos)\s*\.?\s*$", re.IGNORECASE
)


def _stream(seed: str):
    """An endless run of bytes from sha256, the same for the same seed."""
    block = hashlib.sha256(seed.encode()).digest()
    while True:
        yield from block
        block = hashlib.sha256(block).digest()


def _below(stream, n: int) -> int:
    """A number in 0 … n-1 without bias, from two bytes at a time."""
    limit = 65536 - 65536 % n
    while True:
        value = next(stream) * 256 + next(stream)
        if value < limit:
            return value % n


def shown_order(item_id: str, options: list[str]) -> list[str]:
    """`options` in the order the bank shows them: shuffled by `item_id`, with an option that
    refers to the others kept at the end."""
    head = [o for o in options if not _LAST.search(o)]
    tail = [o for o in options if _LAST.search(o)]
    stream = _stream("oulad-" + item_id)
    for i in range(len(head) - 1, 0, -1):  # Fisher–Yates
        j = _below(stream, i + 1)
        head[i], head[j] = head[j], head[i]
    return head + tail

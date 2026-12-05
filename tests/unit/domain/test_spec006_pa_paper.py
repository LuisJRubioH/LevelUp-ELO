"""
Spec 006 delivery PA (FR-119, FR-122): what a sheet on paper changes in the pure domain — a block
stays provisional while a finalist's sheet waits for its capture (the student has no grade yet),
and the record notes a captured sheet, its typing corrections and a sheet still to capture.
"""

from src.domain.exams.classification import ABSENT, ALL, classify_block
from src.domain.exams.record import record


def _entry(user_id, name, grade, **extra):
    return {"user_id": user_id, "name": name, "grade": grade, "pending": False, **extra}


def test_spec006_pa_a_waiting_sheet_keeps_the_block_provisional():
    """FR-119: a student with no grade but a sheet waiting is pending, so the block is not closed;
    without it, the same block closes."""
    waiting = _entry(2, "Bruno", None, pending=True, paper_waiting=True)
    block = classify_block([_entry(1, "Ana", 80.0), waiting], quota=1, tie_rule=ALL)

    assert block["closed"] is False
    assert [r["status"] for r in block["rows"]] == ["qualifies", ABSENT]
    closed = classify_block([_entry(1, "Ana", 80.0), _entry(2, "Bruno", None)], 1, ALL)
    assert closed["closed"] is True


def test_spec006_pa_the_record_notes_paper_sheets():
    """FR-122: the record notes a sheet captured from paper with its typing corrections, and a
    sheet still to capture."""
    classification = {
        "title": "Final",
        "quota": 1,
        "tie_rule": "all",
        "blocks": [
            {
                "institution": "I. E. A",
                "level": 8,
                "closed": False,
                "unresolved": False,
                "rows": [
                    _entry(1, "Ana", 80.0, rank=1, status="qualifies", paper=True,
                           paper_corrections=2),  # fmt: skip
                    _entry(2, "Bruno", None, rank=None, status="absent", pending=True,
                           paper_waiting=True),  # fmt: skip
                ],
            }
        ],
    }

    rows = record(classification)["blocks"][0]["rows"]

    assert rows[0][-1] == "hoja en papel; 2 correcciones de digitación"
    assert rows[1][-1] == "nota pendiente; hoja en papel por digitar"

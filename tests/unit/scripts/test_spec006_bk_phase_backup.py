"""
Spec 006 BK: the pure parts of `scripts/backup_phase.py` — the templates asked for, the sums that
prove no file changed and the comparison of a restored copy with its record.
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from backup_phase import check_sums, compare_tables, parse_templates, write_sums  # noqa: E402


def test_spec006_bk_templates_are_ids_separated_by_commas():
    assert parse_templates("41, 42,41") == [41, 42]
    assert parse_templates("") == [] and parse_templates(None) == []
    for bad in ("41,x", "0", "-3"):
        with pytest.raises(ValueError):
            parse_templates(bad)


def test_spec006_bk_the_sums_catch_a_changed_a_missing_and_an_extra_file(tmp_path):
    (tmp_path / "public.dump").write_bytes(b"PGDMP datos")
    (tmp_path / "procedimientos" / "objects").mkdir(parents=True)
    (tmp_path / "procedimientos" / "objects" / "a.jpg").write_bytes(b"foto")
    assert write_sums(str(tmp_path)) == 2
    assert check_sums(str(tmp_path)) == ([], [])
    assert "procedimientos/objects/a.jpg" in (tmp_path / "SHA256SUMS").read_text()

    (tmp_path / "public.dump").write_bytes(b"PGDMP otros")
    (tmp_path / "procedimientos" / "objects" / "a.jpg").unlink()
    (tmp_path / "intruso.txt").write_text("?")
    bad, extra = check_sums(str(tmp_path))
    assert bad == ["procedimientos/objects/a.jpg", "public.dump"] and extra == ["intruso.txt"]

    (tmp_path / "SHA256SUMS").unlink()
    assert check_sums(str(tmp_path))[0] == ["SHA256SUMS"]


def test_spec006_bk_a_restored_copy_is_compared_table_by_table():
    record = {"users": [3, "a"], "attempts": [10, "b"], "exam_sessions": [2, "c"]}
    assert compare_tables(record, dict(record)) == []
    found = {"users": [3, "a"], "attempts": [10, "x"], "exam_sessions": [1, "c"], "nueva": [0, "d"]}
    assert compare_tables(record, found) == [
        "attempts: same rows, different content",
        "exam_sessions: 2 rows recorded, 1 restored",
        "nueva: not in the backup's record",
    ]
    assert compare_tables(record, {"users": [3, "a"]}) == [
        "attempts: missing from the restored copy",
        "exam_sessions: missing from the restored copy",
    ]

"""Spec 008 delivery O, FR-038 and FR-039: the olympiad banks are their generator's output.

`build_olympiad_bank.py --check` compares the six committed `items/bank/semillero/olimpiada_<g>.json`
byte for byte with what the generator writes, and the «Banco de preguntas» job runs it.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "build_olympiad_bank.py"
BANK = ROOT / "items" / "bank"
sys.path.insert(0, str(ROOT))

from src.domain.bank.catalogue import SEMILLERO_SUBJECTS  # noqa: E402
from src.domain.bank.olympiad import OLYMPIAD_GRADES, copy_id, source_courses  # noqa: E402


def _check(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--check", *args], capture_output=True, text=True
    )


def _items(course_id):
    semillero = "_semillero_" in course_id or course_id.startswith("olimpiada_")
    folder = BANK / "semillero" if semillero else BANK
    return json.loads((folder / f"{course_id}.json").read_text(encoding="utf-8"))


def test_spec008_o_the_committed_olympiad_banks_pass_the_check():
    """FR-039, US7-AS3: the six committed banks are the generator's output."""
    result = _check()

    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.count("salida del generador") == len(OLYMPIAD_GRADES)


def test_spec008_o_a_hand_edited_olympiad_bank_fails_the_check(tmp_path):
    """FR-039, US7-AS3: one option edited by hand makes `--check` fail, naming the file."""
    copy = tmp_path / "bank"
    shutil.copytree(BANK, copy)
    path = copy / "semillero" / "olimpiada_8.json"
    items = json.loads(path.read_text(encoding="utf-8"))
    items[0]["options"][0] += " (editado)"
    path.write_text(json.dumps(items, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")

    result = _check("--bank", str(copy))

    assert result.returncode == 1
    assert "olimpiada_8.json no es la salida del generador" in result.stdout


def test_spec008_o_each_bank_is_its_grades_sources_copied():
    """FR-038, US7-AS1: every item of a grade's Semillero and Colegio courses that is not
    reserved, each under its `OLI<g>-` id with the same statement, answer and topic."""
    for grade in OLYMPIAD_GRADES:
        expected = [
            item
            for course in source_courses(grade, SEMILLERO_SUBJECTS)
            for item in _items(course)
            if item.get("reserved") is not True
        ]
        bank = {item["id"]: item for item in _items(f"olimpiada_{grade}")}

        assert len(bank) == len(expected), grade
        for item in expected:
            copy = bank[copy_id(grade, item["id"])]
            for field in ("content", "options", "correct_option", "topic", "difficulty"):
                assert copy[field] == item[field], (grade, item["id"], field)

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
from src.domain.bank.olympiad import (  # noqa: E402
    OLYMPIAD_GRADES,
    copied_items,
    copy_id,
    source_courses,
)
from src.domain.bank.semillero_10_11 import borrowed_source  # noqa: E402  (FR-113)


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
    """FR-038, US7-AS1, FR-075: every item of a grade's Semillero and Colegio courses (of the
    topics a course lends) that is not reserved, each under its `OLI<g>-` id with the same
    statement, answer and topic — a Semillero copy of a source item the grade already copies once
    (FR-113) excepted."""
    for grade in OLYMPIAD_GRADES:
        courses = source_courses(grade, SEMILLERO_SUBJECTS)
        every = {i["id"] for course in courses for i in _items(course)}
        expected = [
            item
            for course in courses
            for item in copied_items(grade, course, _items(course))
            if item.get("reserved") is not True and borrowed_source(item["id"]) not in every
        ]
        bank = {
            item["id"]: item
            for item in _items(f"olimpiada_{grade}")
            if not item["id"].startswith(copy_id(grade, "PR-"))  # its practice (spec 008 OP)
        }

        assert len(bank) == len(expected), grade
        for item in expected:
            copy = bank[copy_id(grade, item["id"])]
            for field in ("content", "options", "correct_option", "topic", "difficulty"):
                assert copy[field] == item[field], (grade, item["id"], field)


def test_spec008_o11_the_committed_olympiad_11_holds_the_11_course_reals_and_functions():
    """FR-075, US13-AS1: the committed 11.° olympiad bank holds a copy of every item of
    «Precálculo y cálculo» on reals or functions, and none on limits or derivatives; the 10.°
    olympiad takes nothing from it."""
    course = _items("precalculo_calculo")
    lent = [i for i in course if i["topic"] in ("Números reales y desigualdades", "Funciones")]
    eleven = {item["id"]: item for item in _items("olimpiada_11")}
    assert lent and all(copy_id("11", i["id"]) in eleven for i in lent)
    copies = [i for i in eleven.values() if i["id"].startswith("OLI11-PC11-")]
    assert len(copies) == len(lent)
    assert {i["topic"] for i in copies} == {"Números reales y desigualdades", "Funciones"}
    assert not any(i["id"].startswith("OLI10-PC11-") for i in _items("olimpiada_10"))

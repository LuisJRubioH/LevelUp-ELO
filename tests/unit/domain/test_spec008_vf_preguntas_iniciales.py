"""Spec 008 delivery VF (FR-178): the three opening questions of the entry lessons, checked.

They live in `Implementacion/fichas_10_11/preguntas_iniciales.json`, written for the lessons of
«Trigonometría y Geometría Analítica» and «Precálculo y cálculo» and approved by the team's
teacher (2026-12-29, «Quedan así»). A bad file stops the API from serving lessons and fails
here first.
"""

import copy
import json

import pytest

from api.fichas import WARMUP_FILE, lessons
from src.domain.bank.fichas import WARMUP_SIZE, FichaError, load_warmups

_DATA = json.loads(WARMUP_FILE.read_text(encoding="utf-8"))


def test_spec008_vf_every_trigonometry_and_calculus_lesson_has_three_opening_questions():
    """FR-178: each entry lesson of the two courses carries three questions, each with its right
    option among two to four different ones and the reason the student reads after answering."""
    found = lessons()
    wanted = sorted(k for k in found if k.startswith(("T10.", "C11.")))
    assert wanted == sorted(_DATA["lecciones"])
    for lesson_id in wanted:
        warmup = found[lesson_id].warmup
        assert len(warmup) == WARMUP_SIZE, lesson_id
        for q in warmup:
            assert q["stem"] and q["why"]
            assert 2 <= len(q["options"]) <= 4 and len(set(q["options"])) == len(q["options"])
            assert 0 <= q["answer"] < len(q["options"])
    # The screen receives them with the lesson.
    assert found["C11.R0"].public()["warmup"] == found["C11.R0"].warmup
    # A lesson without them (statistics, for now) opens as it did.
    assert found["E10.M0"].warmup == []


def _broken(change):
    data = copy.deepcopy(_DATA)
    change(data["lecciones"])
    return data


@pytest.mark.parametrize(
    "change, problem",
    [
        (lambda d: d["C11.R0"].pop(), "deben ser 3 preguntas"),
        (lambda d: d["C11.R0"][0].update(answer=4), "la respuesta no es una de sus opciones"),
        (lambda d: d["C11.R0"][0].update(answer=True), "la respuesta no es una de sus opciones"),
        (lambda d: d["C11.R0"][1].update(options=["$1$", "$1$"]), "repetida"),
        (lambda d: d["C11.R0"][1].update(options=["$1$"]), "de 2 a 4 opciones"),
        (lambda d: d["C11.R0"][2].update(why=""), "le falta el enunciado o el porqué"),
        (lambda d: d.update({"X99.Z0": d["C11.R0"]}), "no hay una lección con ese id"),
    ],
)
def test_spec008_vf_a_bad_opening_question_is_refused(change, problem):
    """FR-178: a file off the format names the lesson and the question, and is refused."""
    with pytest.raises(FichaError, match=problem):
        load_warmups(_broken(change), lessons())

"""Spec 008 delivery MB (FR-171, FR-175): what a teacher's own question lacks, and what is refused."""

import pytest

from src.domain.bank.own_items import formula_problem, is_blank, missing, refusal

TOPICS = ["Razones trigonométricas", "Identidades"]


def _question(**over) -> dict:
    return {
        "topic": "Razones trigonométricas",
        "content": r"Si $\cos\theta = \frac{3}{5}$, ¿cuánto vale $\sin\theta$?",
        "options": [r"$\frac{4}{5}$", r"$\frac{3}{4}$", r"$\frac{5}{3}$"],
        "correct_index": 0,
        "difficulty": 1200,
        "image_alt": "",
        "image_size": "medium",
        **over,
    }


def test_spec008_mb_a_complete_question_lacks_nothing():
    """FR-171: a complete question may go in an exam."""
    assert refusal(_question(), TOPICS) is None
    assert missing(_question()) == []


@pytest.mark.parametrize(
    "change, lack",
    [
        ({"topic": ""}, "falta elegir el tema"),
        ({"content": "  "}, "falta el enunciado"),
        ({"options": ["1"]}, "faltan opciones: mínimo 2"),
        ({"options": ["1", " "]}, "hay una opción vacía"),
        ({"options": ["$2x$", "3", " $2x$"]}, "hay dos opciones iguales"),
        ({"correct_index": None}, "falta marcar la respuesta correcta"),
        ({"content": "Halla $x"}, "falta cerrar una fórmula con $"),
        ({"content": r"Halla $\frac{1}{2$"}, "falta cerrar una llave en una fórmula"),
        ({"options": ["$x^{2$", "3"]}, "falta cerrar una llave en una fórmula"),
    ],
)
def test_spec008_mb_a_draft_names_what_it_lacks(change, lack):
    """FR-171: an incomplete question may be kept, and says what it lacks."""
    question = _question(**change)
    assert refusal(question, TOPICS) is None
    assert missing(question) == [lack]


@pytest.mark.parametrize(
    "change",
    [
        {"topic": "Otro tema"},
        {"difficulty": 399},
        {"difficulty": 2001},
        {"options": list("1234567")},
        {"correct_index": 3},
        {"correct_index": -1},
        {"image_size": "enorme"},
        {"content": "x" * 4001},
        {"options": ["x" * 601, "2"]},
        {"image_alt": "x" * 301},
    ],
)
def test_spec008_mb_what_no_draft_may_hold(change):
    """FR-171: what is wrong rather than missing is refused, draft or not."""
    assert refusal(_question(**change), TOPICS)


def test_spec008_mb_formulas_and_money():
    """FR-175: an escaped `$` is money and an escaped brace is a symbol, neither opens anything."""
    assert formula_problem(r"Cuesta \$5000 y pagas $\frac{1}{2}$") is None
    assert formula_problem(r"El conjunto $\{1, 2\}$") is None
    assert formula_problem(r"$}x{$") == "falta cerrar una llave en una fórmula"


def test_spec008_mb_nothing_written_is_no_draft():
    assert is_blank(_question(content=" ", options=["", " "]))
    assert not is_blank(_question(content="", options=["3"]))

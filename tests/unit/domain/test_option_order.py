"""The order in which a question's options are shown (calibration review, Dec 2026)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from src.domain.bank.option_order import shown_order

ROOT = Path(__file__).resolve().parents[3]


def test_the_order_is_a_fixed_shuffle_of_the_same_options():
    options = ["$1$", "$3$", "$7$", "$9$"]
    shown = shown_order("OLI10-PR-0123456789", options)
    assert sorted(shown) == sorted(options)
    assert shown == shown_order("OLI10-PR-0123456789", list(options))  # same id, same order
    assert options == ["$1$", "$3$", "$7$", "$9$"]  # the source list is not touched


def test_an_option_that_refers_to_the_others_stays_last():
    options = ["$2$", "Ninguna de las anteriores", "$4$", "$6$"]
    for n in range(20):
        assert shown_order(f"PC11-{n:010d}", options)[-1] == "Ninguna de las anteriores"


def test_the_answer_is_no_longer_usually_the_first_option():
    """The olympiad's practice questions and Precálculo's new ones were written answer first."""
    for path, prefix in [
        ("items/bank/semillero/olimpiada_10.json", "OLI10-PR-"),
        ("items/bank/semillero/olimpiada_11.json", "OLI11-PR-"),
        ("items/bank/precalculo_calculo.json", "PC11-"),
        ("items/bank/trigonometria.json", "trig"),
    ]:
        items = [
            x
            for x in json.loads((ROOT / path).read_text(encoding="utf-8"))
            if x["id"].startswith(prefix) and not x.get("retired")
        ]
        first = Counter(x["options"].index(x["correct_option"]) for x in items)[0]
        assert first / len(items) < 0.4, (path, first, len(items))

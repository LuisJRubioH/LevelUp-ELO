"""Spec 008 delivery PD (FR-133): the sheet of a route step tells both ways a step is completed —
4 right in 5 answers in a row (FR-128) and 5 answers with 70 % right (FR-094) — in both languages,
so what the student reads matches what the server decides."""

import re
from pathlib import Path

from src.domain.bank.ruta_10_11 import DONE_ANSWERS, DONE_RUN, DONE_SHARE

LOCALES = Path(__file__).resolve().parents[2] / "frontend" / "src" / "i18n" / "locales"


def _done_rule(locale: str) -> str:
    text = (LOCALES / f"{locale}.ts").read_text(encoding="utf-8")
    match = re.search(r'doneRule:\s*"([^"]+)"', text)
    assert match, f"{locale}.ts has no courseMap.route.doneRule"
    return match.group(1)


def test_spec008_pd_the_step_sheet_states_both_rules():
    """FR-133, US29-AS3: the run of FR-128 and the share of FR-094, with the server's numbers."""
    share = f"{round(DONE_SHARE * 100)} %"
    es = _done_rule("es")
    assert f"{DONE_RUN} aciertos en {DONE_ANSWERS} respuestas seguidas" in es
    assert "{{n}} respuestas" in es and share in es
    en = _done_rule("en")
    assert f"{DONE_RUN} right in {DONE_ANSWERS} answers in a row" in en
    assert "{{n}} answers" in en and share in en

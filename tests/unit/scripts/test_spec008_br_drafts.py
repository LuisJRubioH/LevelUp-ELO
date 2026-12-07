"""Spec 008 delivery BR (FR-056 … FR-059): drafts of questions for the olympiad's committee.

`scripts/draft_olympiad_items.py` proposes three wrong options — each one named error — for the
extracted textbook statements that have one checkable answer, in the import format of the unseen
questions, every one marked `"borrador"`; the import refuses a question with that mark.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import draft_olympiad_items as drafts  # noqa: E402
from src.domain.bank.item_import import CREATE, ERROR, import_plan  # noqa: E402

DRAFTS = ROOT / "items" / "drafts" / "olimpiada_8"


def _source(**over):
    base = {
        "id": "HT8-U4-P74-A1a",
        "tipo": "simbolico",
        "enunciado": "Halla la potencia: $(a+b)^2$.",
        "expr": "(a+b)**2",
        "respuesta": "a**2 + 2*a*b + b**2",
        "seccion": "Actividades — Productos notables",
        "unidad": 4,
        "pagina_pdf": 74,
        "referencia": "Actividad 1a",
        "apto_para": ["practica_seleccion"],
        "dificultad": 1100,
    }
    return {**base, **over}


NUMERIC = _source(
    id="HT8-U9-P269-A2f",
    tipo="numerico",
    enunciado="Convierte 425 m² a cm².",
    expr="425*100**2",
    respuesta="4250000",
    unidad_respuesta="cm²",
    seccion="Conversión de unidades de superficie",
    unidad=9,
    dificultad=450,
)
EQUATION = _source(
    id="CS8-U7-P189-A44",
    tipo="ecuacion",
    enunciado="Resuelve 5x−7=2.",
    ecuacion="5*x-7=2",
    incognita="x",
    soluciones=["9/5"],
    respuesta="x=9/5.",
    seccion="Resolución de ecuaciones",
    unidad=7,
    dificultad=300,
)


def _reviewed(draft: dict) -> dict:
    return {k: v for k, v in draft.items() if k != "borrador"}


def test_spec008_br_a_draft_is_a_question_in_the_import_format():
    """US9-AS1, FR-056, FR-058: grade 8, the unit's topic, the section as subtopic, the statement
    in LaTeX, four options with the correct one among them, a difficulty on the platform's scale,
    the source and what to review — marked «borrador»; once reviewed, the import takes it."""
    for source in (_source(), NUMERIC, EQUATION):
        draft, reason = drafts.draft(source, "hipertexto8")

        assert reason is None, (source["id"], reason)
        assert draft["borrador"] is True and draft["grade"] == 8
        assert draft["topic"] == drafts.UNIT_TOPICS[source["unidad"]]
        assert not draft["subtopic"].startswith("Actividades")
        assert len(draft["options"]) == 4 and len(set(draft["options"])) == 4
        assert draft["correct_option"] in draft["options"]
        assert set(draft["distractores"]) == set(draft["options"]) - {draft["correct_option"]}
        assert all(draft["distractores"].values())
        assert 400 <= draft["difficulty"] <= 2000
        assert draft["fuente"]["id"] == source["id"] and draft["fuente"]["pagina"]
        assert any("inédita" in note for note in draft["revisar"])
        (row,) = import_plan([_reviewed(draft)], set(), set())
        assert row["result"] == CREATE, row


def test_spec008_br_each_distractor_is_a_named_error():
    """FR-057: each wrong option comes from one error, named, never equal or equivalent to the
    correct option nor to another; a measure never goes negative."""
    square, _ = drafts.draft(_source(), "hipertexto8")
    assert square["correct_option"] == "$a^{2} + 2 a b + b^{2}$"
    omitted = {"$a^{2} + b^{2}$", "$2 a b + b^{2}$", "$a^{2} + 2 a b$"}
    labels = square["distractores"]
    assert [o for o, label in labels.items() if label == "Omite un término"][0] in omitted
    assert len(set(labels.values())) == 3  # three errors, not one error three times
    correct, picked = drafts.symbolic_options(_source())
    assert correct == square["correct_option"] and len(picked) == 3
    assert drafts._same("a**2 + 2*a*b + b**2", "(a+b)**2")
    assert not drafts._same("a**2 + b**2", "(a+b)**2")

    area, _ = drafts.draft(NUMERIC, "hipertexto8")
    assert area["correct_option"] == "$4\\,250\\,000$ cm²"
    assert area["distractores"]["$42\\,500$ cm²"] == "Olvida el exponente"
    assert not any(option.startswith("$-") for option in area["options"])

    equation, _ = drafts.draft(EQUATION, "caminos8")
    assert equation["correct_option"] == "$x = \\dfrac{9}{5}$"
    assert "Transpone un término sin cambiarle el signo" in equation["distractores"].values()


def test_spec008_br_the_same_source_gives_the_same_draft():
    """FR-057: the options' order and the errors chosen depend only on the source item."""
    first, _ = drafts.draft(_source(), "hipertexto8")
    again, _ = drafts.draft(_source(), "hipertexto8")
    other, _ = drafts.draft(_source(id="HT8-U4-P74-A1b"), "hipertexto8")
    assert first == again
    assert other["correct_option"] == first["correct_option"]


def test_spec008_br_what_is_not_drafted():
    """FR-056, FR-057: no single checkable answer, an open doubt of the extraction, a figure or a
    context the draft lacks, boxes to fill, options already written, an open request, a price
    written with $, an equation with two solutions, fewer than three distinct distractors."""
    cases = [
        (_source(tipo="abierta"), "respuesta única"),
        (_source(verificar="La respuesta no es única."), "duda abierta"),
        (_source(figura="fig-3"), "figura"),
        (_source(enunciado="Halla el área sombreada de la figura: $(a+b)^2$."), "figura"),
        (_source(enunciado="Completa: $(a+\\square)^2$."), "casillas"),
        (_source(enunciado="Elige la opción correcta: $(a+b)^2$."), "opciones"),
        (_source(enunciado="Explica por qué $(a+b)^2$ no es $a^2+b^2$."), "eligiendo"),
        (_source(enunciado="Escribe V o F: $(a+b)^2=a^2+b^2$."), "eligiendo"),
        (
            {**NUMERIC, "enunciado": "Una entrada cuesta $8.000 y una bebida $2.000 más."},
            "pesos",
        ),
        ({**EQUATION, "ecuacion": "x**2=4", "soluciones": ["-2", "2"]}, "una sola solución"),
        (_source(respuesta="x", expr="x"), "tres distractores"),
    ]
    for source, reason in cases:
        draft, why = drafts.draft(source, "hipertexto8")
        assert draft is None and reason in why, (source["enunciado"], why)


def test_spec008_br_unicode_statements_become_latex():
    """FR-056: a statement written with Unicode symbols gets each formula as LaTeX between `$` —
    exponents, the minus sign, roots, a decimal comma, never the comma of a pair — and a review
    note; one that already has `$` is left as it is."""
    assert drafts.statement_latex("Factoriza 16x⁴+2xy³.") == "Factoriza $16x^{4}+2xy^{3}$."
    assert (
        drafts.statement_latex("Calcula x²−y² si x=−2, y=0,5.")
        == "Calcula $x^{2}-y^{2}$ si $x=-2$, $y=0{,}5$."
    )
    assert (
        drafts.statement_latex("Halla la pendiente entre (4,3) y (−1,2).")
        == "Halla la pendiente entre $(4,3)$ y $(-1,2)$."
    )
    assert drafts.statement_latex("Calcula √(9+16)·2.") == "Calcula $\\sqrt{9+16}\\cdot 2$."
    assert drafts.statement_latex("Resuelve y verifica (2*s-3*r)**4.") == (
        "Resuelve y verifica $(2s-3r)^{4}$."
    )
    written = "Halla la potencia: $(a+b)^2$."
    assert drafts.statement_latex(written) == written

    draft, _ = drafts.draft(EQUATION, "caminos8")
    assert draft["content"] == "Resuelve $5x-7=2$."
    assert any("Unicode" in note for note in draft["revisar"])


def test_spec008_br_a_difficulty_off_the_scale_is_brought_to_its_edge():
    """FR-056: the book's difficulty, brought into 400–2000 with a note saying so."""
    low, _ = drafts.draft(EQUATION, "caminos8")
    assert low["difficulty"] == 400
    assert any("300" in note and "400" in note for note in low["revisar"])
    kept, _ = drafts.draft(_source(dificultad=1100), "hipertexto8")
    assert kept["difficulty"] == 1100
    assert not any("dificultad" in note for note in kept["revisar"])


def test_spec008_br_the_import_refuses_a_draft():
    """US9-AS2, FR-059: a question still marked «borrador», whatever its value, is an error that
    names the mark, so nothing is stored; without the mark the same question is new."""
    draft, _ = drafts.draft(_source(), "hipertexto8")
    for mark in (True, False, "sí"):
        (row,) = import_plan([{**draft, "borrador": mark}], set(), set())
        assert row["result"] == ERROR and "borrador" in row["message"], row
    (row,) = import_plan([_reviewed(draft)], set(), set())
    assert row["result"] == CREATE


def test_spec008_br_the_committed_drafts_are_whole_and_wait_for_review():
    """US9-AS1, FR-058, FR-059: every committed file holds at most 1,500 questions, all marked
    «borrador» and refused by the import as they are, each one a valid question once the mark is
    removed, from a source item that exists."""
    files = sorted(DRAFTS.glob("*_u[0-9][0-9].json"))
    assert files, "no hay borradores en items/drafts/olimpiada_8"
    sources = {item["id"] for _book, _unit, item in drafts.source_items()}
    total = 0
    for path in files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        items = payload["items"]
        assert 0 < len(items) <= 1500 and "borrador" in payload["aviso"]
        assert all(item["borrador"] is True for item in items)
        assert {r["result"] for r in import_plan(items, set(), set())} == {ERROR}
        rows = import_plan([_reviewed(item) for item in items], set(), set())
        assert {r["result"] for r in rows} == {CREATE}, path.name
        assert {item["fuente"]["id"] for item in items} <= sources
        total += len(items)
    assert total > 1000


def test_spec008_br_the_script_counts_what_it_wrote(tmp_path):
    """FR-058: one file per book and unit, only into the folder it is given, a stale file of an
    earlier run removed, the drafts per book and the items left out per reason printed."""
    source, out = tmp_path / "source", tmp_path / "out"
    (source / "hipertexto8").mkdir(parents=True)
    (source / "caminos8").mkdir()
    rows = [_source(), NUMERIC, _source(id="HT8-U4-P74-A9", tipo="abierta")]
    (source / "hipertexto8" / "u4_x.json").write_text(json.dumps(rows), encoding="utf-8")
    out.mkdir()
    (out / "caminos8_u03.json").write_text("{}", encoding="utf-8")

    done = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "draft_olympiad_items.py"),
            "--source",
            str(source),
            "--out",
            str(out),
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )

    assert done.returncode == 0, done.stderr
    assert sorted(p.name for p in out.iterdir()) == ["hipertexto8_u04.json", "hipertexto8_u09.json"]
    assert "Borradores: 2 en 2 archivos" in done.stdout
    assert "1  no tiene una respuesta única comprobable" in done.stdout

"""
Spec 006 delivery AC (FR-099 … FR-102): a phase's record («acta»), from its classification.

One table per institution and grade, in the classification's order: the rank, the student, the
grade that counts, the tie-breaks' scores, the attempts, the status, and what the organisers must
see beside a grade — sent when the time ran out, grades set by hand, a grade still pending, a
sheet on paper (spec 006 PA: captured, with its typing corrections, or still to capture). A
record with a provisional block is a draft. The identification column is present only when the
caller passes the identifications (the admin's record). Pure: no I/O; the files are drawn by the
API.
"""

from __future__ import annotations

STATUS_LABELS = {
    "qualifies": "Clasifica",
    "out": "No clasifica",
    "tied": "Empate: decide la mesa",
    "absent": "No presentó",
    "ranked": "",
}

TIE_RULE_LABELS = {
    "all": "Empate en el último cupo: clasifican todos los empatados.",
    "break": (
        "Desempates: puntaje en las preguntas abiertas, luego en las preguntas de mayor "
        "dificultad, luego la nota de la fase anterior."
    ),
}


def _number(value) -> str:
    if value is None:
        return "—"
    return f"{value:g}" if isinstance(value, float) else str(value)


def _notes(row: dict) -> str:
    notes = []
    if row.get("pending"):
        notes.append("nota pendiente")
    if row.get("paper_waiting"):
        notes.append("hoja en papel por digitar")
    if row.get("paper"):
        notes.append("hoja en papel")
    corrections = row.get("paper_corrections") or 0
    if corrections:
        word = "corrección" if corrections == 1 else "correcciones"
        notes.append(f"{corrections} {word} de digitación")
    if row.get("ran_out"):
        notes.append("enviado al agotarse el tiempo")
    manual = row.get("manual") or 0
    if manual:
        notes.append(f"{manual} calificación{'es' if manual != 1 else ''} a mano")
    return "; ".join(notes)


def record(classification: dict, identifications: dict | None = None) -> dict:
    """The record of a classification (`api/classification.py`'s shape). `identifications`: user
    id → identification, for the admin's record only. Returns the title lines, the column names,
    the blocks with their rows of cells, and whether it is a draft."""
    with_ids = identifications is not None
    with_previous = bool(classification.get("previous_template_id"))
    columns = ["Puesto", "Estudiante"]
    if with_ids:
        columns.append("Identificación")
    columns += ["Nota", "Abiertas", "Más difíciles"]
    if with_previous:
        columns.append("Fase anterior")
    columns += ["Intentos", "Estado", "Observaciones"]
    blocks = []
    for block in classification.get("blocks", []):
        rows = []
        for row in block["rows"]:
            cells = [_number(row.get("rank")), row["name"]]
            if with_ids:
                cells.append(identifications.get(row["user_id"]) or "—")
            cells += [
                _number(row.get("grade")),
                _number(row.get("open_score")),
                _number(row.get("top_score")),
            ]
            if with_previous:
                cells.append(_number(row.get("previous")))
            cells += [
                str(row.get("attempts") or 0),
                STATUS_LABELS.get(row["status"], row["status"]),
                _notes(row),
            ]
            rows.append(cells)
        level = block.get("level")
        blocks.append(
            {
                "title": f"{block['institution']} · {level if level is not None else '?'}.°",
                "closed": bool(block.get("closed")),
                "unresolved": bool(block.get("unresolved")),
                "rows": rows,
            }
        )
    quota = classification.get("quota") or 0
    rules = (
        f"Clasifican {quota} por institución y grado. "
        + TIE_RULE_LABELS.get(classification.get("tie_rule"), "")
        if quota
        else "Sin cupo: orden por institución y grado."
    )
    return {
        "title": classification["title"],
        "rules": rules.strip(),
        "columns": columns,
        "blocks": blocks,
        "draft": any(not b["closed"] for b in blocks),
        "practice": bool(classification.get("practice")),
    }

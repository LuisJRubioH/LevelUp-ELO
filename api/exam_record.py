"""
api/exam_record.py
==================
Spec 006 AC (FR-099 … FR-102): a phase's record as files — an Excel sheet for the organisers and
a printable PDF with room for the responsible teachers' signatures. The content is
`src/domain/exams/record.py`'s; this module only draws it.
"""

import html
import io
import re
from datetime import datetime, timezone

from api.classification import template_classification
from src.domain.exams.record import record

FORMATS = ("pdf", "xlsx")


def build_record(repo, template: dict, with_identifications: bool) -> dict:
    """The template's record; with the students' identifications for the admin (spec 009
    FR-013: only the admin sees them)."""
    classification = template_classification(repo, template)
    identifications = None
    if with_identifications:
        identifications = {
            row["id"]: row.get("identification")
            for row in repo.get_accounts_admin()
            if row.get("identification")
        }
    out = record(classification, identifications)
    out["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return out


def filename(template: dict, fmt: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", template["title"].lower()).strip("-") or "prueba"
    return f"acta-{slug}.{fmt}"


def _status_line(data: dict) -> str:
    if data["practice"]:
        return "Simulacro: no cuenta para la clasificación."
    if data["draft"]:
        return "BORRADOR: hay clasificaciones provisionales (procedimientos por calificar)."
    return "Acta definitiva: todas las clasificaciones están cerradas."


def record_xlsx(data: dict) -> bytes:
    import openpyxl
    from openpyxl.styles import Font

    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Acta"
    sheet.append([f"Acta · {data['title']}"])
    sheet["A1"].font = Font(bold=True, size=14)
    sheet.append([data["rules"]])
    sheet.append([_status_line(data)])
    sheet.append([f"Generada: {data['generated_at']}"])
    for block in data["blocks"]:
        sheet.append([])
        state = "cerrada" if block["closed"] else "provisional"
        sheet.append([f"{block['title']} ({state})"])
        sheet.cell(row=sheet.max_row, column=1).font = Font(bold=True)
        if block["unresolved"]:
            sheet.append(["Hay un empate en el último cupo que decide la mesa."])
        sheet.append(data["columns"])
        for cell in sheet[sheet.max_row]:
            cell.font = Font(bold=True)
        for row in block["rows"]:
            sheet.append(row)
    for column, width in zip("ABCDEFGHIJK", (8, 32, 16, 9, 10, 13, 13, 9, 22, 40, 40)):
        sheet.column_dimensions[column].width = width
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


_CSS = """
body { font-family: sans-serif; font-size: 9pt; }
h1 { font-size: 15pt; margin: 0 0 4pt 0; }
h2 { font-size: 11pt; margin: 12pt 0 3pt 0; }
p { margin: 2pt 0; }
table { border-collapse: collapse; width: 100%; }
th { text-align: left; border-bottom: 1px solid #444; padding: 2pt 3pt; font-size: 8pt; }
td { border-bottom: 1px solid #bbb; padding: 2pt 3pt; }
.state { color: #555; }
.draft { color: #a00; font-weight: bold; }
.sign { margin-top: 30pt; }
"""


def _html(data: dict) -> str:
    e = html.escape
    parts = [
        f"<h1>Acta · {e(data['title'])}</h1>",
        f"<p>{e(data['rules'])}</p>",
        f"<p class='{'draft' if data['draft'] else 'state'}'>{e(_status_line(data))}</p>",
        f"<p class='state'>Generada: {e(data['generated_at'])}</p>",
    ]
    head = "".join(f"<th>{e(c)}</th>" for c in data["columns"])
    for block in data["blocks"]:
        state = "cerrada" if block["closed"] else "provisional"
        parts.append(f"<h2>{e(block['title'])} <span class='state'>({state})</span></h2>")
        if block["unresolved"]:
            parts.append("<p class='draft'>Hay un empate en el último cupo que decide la mesa.</p>")
        body = "".join(
            "<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in row) + "</tr>"
            for row in block["rows"]
        )
        parts.append(f"<table><tr>{head}</tr>{body}</table>")
    parts.append(
        "<p class='sign'>_______________________________&nbsp;&nbsp;&nbsp;&nbsp;"
        "_______________________________</p>"
        "<p>Docente responsable&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Docente responsable</p>"
    )
    return "".join(parts)


def record_pdf(data: dict) -> bytes:
    try:
        import pymupdf
    except ImportError:  # PyMuPDF before 1.24.3 names its module fitz only
        import fitz as pymupdf

    story = pymupdf.Story(html=_html(data), user_css=_CSS)
    buffer = io.BytesIO()
    writer = pymupdf.DocumentWriter(buffer)
    page = pymupdf.paper_rect("a4-l")
    where = page + (36, 36, -36, -36)
    more = True
    while more:
        device = writer.begin_page(page)
        more, _ = story.place(where)
        story.draw(device)
        writer.end_page()
    writer.close()
    return buffer.getvalue()


def record_file(data: dict, fmt: str) -> tuple[bytes, str]:
    """The file's bytes and media type."""
    if fmt == "pdf":
        return record_pdf(data), "application/pdf"
    return (
        record_xlsx(data),
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

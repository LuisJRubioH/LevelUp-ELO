"""
Spec 006 delivery AC (US17; FR-099 … FR-102): a phase's record («acta») as a PDF and an Excel
sheet. Both engines.
"""

import io
import random
import unicodedata
import uuid

import pytest

from tests.integration.conftest import headers_for, make_teacher, sql
from tests.integration.test_spec006_cl_classification import PROCEDURE, Olympiad


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _admin(repo) -> int:
    admin = make_teacher(repo)
    sql(repo, "UPDATE users SET role = 'admin', approved = 1, active = 1 WHERE id = ?", (admin,))
    return admin


def _record(client, headers, path, fmt):
    response = client.get(f"{path}?format={fmt}", headers=headers)
    assert response.status_code == 200, response.text
    return response


def _pdf_text(content: bytes) -> str:
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    with pymupdf.open(stream=content, filetype="pdf") as document:
        # NFKC: the font's «ﬁ» ligature reads as «fi».
        return unicodedata.normalize("NFKC", " ".join(page.get_text() for page in document))


def _sheet(content: bytes) -> list[list]:
    from openpyxl import load_workbook

    return [
        [c.value for c in row] for row in load_workbook(io.BytesIO(content))["Acta"].iter_rows()
    ]


def _phase(repo, client):
    o = Olympiad(repo, client)
    ana, bruno = o.student(o.andes, "Ana Torres"), o.student(o.andes, "Bruno Díaz")
    template = o.template(title="Fase 1 · 8.°", quota=1, open_questions=[PROCEDURE], open_weight=50)
    o.take(ana, template, right=2, photo=True)
    o.take(bruno, template, right=1)
    return o, template, ana, bruno


def test_spec006_ac_the_teachers_record_as_pdf_and_excel(repo, client):
    """US17-AS1, FR-099, FR-100: each institution and grade with its ranks, grades and statuses,
    the rules and the signatures; a grade set by hand is noted; never an identification."""
    o, template, ana, _ = _phase(repo, client)
    (answer,) = [
        a
        for a in client.get(
            f"/api/teacher/exam-templates/{template['id']}/open-answers",
            headers=o.teacher_headers,
        ).json()
        if a["has_photo"]
    ]
    client.put(
        f"/api/teacher/open-answers/{answer['id']}/grade",
        headers=o.teacher_headers,
        json={
            "grade": {"comprension": 3, "estrategia": 3, "ejecucion": 3, "justificacion": 3},
            "reason": "Revisado por la mesa.",
        },
    )
    identification = str(random.randint(10**9, 10**10 - 1))
    sql(
        repo,
        "INSERT INTO student_identifications (user_id, identification, origin, linked_by)"
        " VALUES (?, ?, 'admin_link', ?)",
        (ana, identification, ana),
    )
    path = f"/api/teacher/exam-templates/{template['id']}/record"

    pdf = _record(client, o.teacher_headers, path, "pdf")
    sheet = _record(client, o.teacher_headers, path, "xlsx")

    assert pdf.headers["content-type"] == "application/pdf"
    assert "acta-fase-1-8" in pdf.headers["content-disposition"]
    text = _pdf_text(pdf.content)
    assert "Fase 1 · 8.°" in text and "Ana Torres" in text and "Clasifica" in text
    assert "Docente responsable" in text and "Acta definitiva" in text
    assert identification not in text
    rows = _sheet(sheet.content)
    header = next(r for r in rows if r[0] == "Puesto")
    assert "Identificación" not in header
    ana_row = dict(zip(header, next(r for r in rows if r[1] == "Ana Torres")))
    assert ana_row["Estado"] == "Clasifica" and "1 calificación a mano" in ana_row["Observaciones"]
    assert any(r[0] and str(r[0]).startswith(o.andes) for r in rows)


def test_spec006_ac_a_provisional_block_makes_a_draft(repo, client):
    """US17-AS2, FR-101: with a procedure still undecided the record says it is a draft."""
    o, template, _, _ = _phase(repo, client)

    text = _pdf_text(
        _record(
            client, o.teacher_headers, f"/api/teacher/exam-templates/{template['id']}/record", "pdf"
        ).content
    )

    assert "BORRADOR" in text and "provisional" in text


def test_spec006_ac_the_admins_record_carries_the_identification(repo, client):
    """US17-AS3, FR-102: the admin lists the templates and gets the record with each student's
    identification; a teacher cannot ask for it (403)."""
    o, template, ana, _ = _phase(repo, client)
    identification = str(random.randint(10**9, 10**10 - 1))
    admin = _admin(repo)
    sql(
        repo,
        "INSERT INTO student_identifications (user_id, identification, origin, linked_by)"
        " VALUES (?, ?, 'admin_link', ?)",
        (ana, identification, admin),
    )
    headers = headers_for(repo, admin)

    listed = client.get("/api/admin/exam-templates", headers=headers).json()["templates"]
    sheet = _record(client, headers, f"/api/admin/exam-templates/{template['id']}/record", "xlsx")

    assert template["id"] in [t["id"] for t in listed]
    rows = _sheet(sheet.content)
    header = next(r for r in rows if r[0] == "Puesto")
    ana_row = dict(zip(header, next(r for r in rows if r[1] == "Ana Torres")))
    assert ana_row["Identificación"] == identification
    assert (
        client.get(
            f"/api/admin/exam-templates/{template['id']}/record", headers=o.teacher_headers
        ).status_code
        == 403
    )


def test_spec006_ac_what_is_refused(repo, client):
    """FR-099, FR-102: another teacher's template is not theirs; an unknown format is 400; an
    unknown template is 404 for the admin."""
    o, template, _, _ = _phase(repo, client)
    other = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (other,))
    path = f"/api/teacher/exam-templates/{template['id']}/record"

    assert client.get(path, headers=headers_for(repo, other)).status_code in (403, 404)
    assert client.get(f"{path}?format=docx", headers=o.teacher_headers).status_code == 400
    admin_headers = headers_for(repo, _admin(repo))
    assert (
        client.get(f"/api/admin/exam-templates/{10**8}/record", headers=admin_headers).status_code
        == 404
    )
    assert uuid  # the module's institutions are unique per test (Olympiad)


def test_spec006_ac_an_attempt_sent_when_the_time_ran_out_is_noted(repo, client):
    """FR-100: the record notes the attempt submitted from its saved answers (GS), after its
    session is gone."""
    from datetime import datetime, timedelta, timezone

    o = Olympiad(repo, client)
    carla = o.student(o.andes, "Carla Ruiz")
    template = o.template(title="Fase 1 · 8.°", quota=1)
    session = o.start(carla, template).json()["session_id"]
    past = (datetime.now(timezone.utc) - timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S")
    sql(repo, "UPDATE active_exam_sessions SET expires_at = ? WHERE id = ?", (past, session))
    path = f"/api/teacher/exam-templates/{template['id']}/record"
    _record(client, o.teacher_headers, path, "xlsx")  # grades it from what was saved
    sql(repo, "DELETE FROM active_exam_sessions WHERE id = ?", (session,))

    rows = _sheet(_record(client, o.teacher_headers, path, "xlsx").content)

    header = next(r for r in rows if r[0] == "Puesto")
    carla_row = dict(zip(header, next(r for r in rows if r[1] == "Carla Ruiz")))
    assert "enviado al agotarse el tiempo" in carla_row["Observaciones"]

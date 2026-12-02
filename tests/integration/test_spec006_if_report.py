"""
Spec 006 delivery IF (US18; FR-103 … FR-106): an institution's report. Both engines.
"""

import io
import unicodedata
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from tests.integration.conftest import headers_for, make_teacher, sql
from tests.integration.test_spec006_cl_classification import Olympiad


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _phase(repo, client):
    """Two of Los Andes (one right on both items, one on none) and one of Urabá (one right)."""
    o = Olympiad(repo, client)
    ana, bruno = o.student(o.andes, "Ana Torres"), o.student(o.andes, "Bruno Díaz")
    eva = o.student(o.urab, "Eva Mena")
    template = o.template(title="Fase 1 · 8.°", quota=1)
    o.take(ana, template, right=2)
    o.take(bruno, template, right=0)
    o.take(eva, template, right=1)
    return o, template


def _report(client, o, institution, fmt="json"):
    return client.get(
        "/api/teacher/institution-report",
        params={"institution": institution, "format": fmt},
        headers=o.teacher_headers,
    )


def test_spec006_if_each_test_beside_the_municipality(repo, client):
    """US18-AS1, FR-104: the institution's attendance, mean grade and share right per thinking
    and per question, each beside the whole municipality's; no other institution's name, no
    statement."""
    o, template = _phase(repo, client)

    response = _report(client, o, o.andes)

    assert response.status_code == 200, response.text
    body = response.json()
    (test,) = body["tests"]
    assert test["template_id"] == template["id"]
    assert (test["assigned"], test["presented"], test["qualified"]) == (2, 2, 1)
    assert test["mean_grade"] == 50 and test["municipal_mean_grade"] == 50
    questions = test["by_question"]
    assert [q["label"] for q in questions] == ["P1", "P2"]
    assert all(q["institution"]["total"] == 2 and q["municipal"]["total"] == 3 for q in questions)
    assert sum(r["institution"]["total"] for r in test["by_pensamiento"]) == 4
    assert o.urab not in response.text and "Eva Mena" not in response.text
    item = repo.get_item_by_id(o.items[0])
    assert item["content"] not in response.text


def test_spec006_if_each_students_use_of_the_platform(repo, client):
    """US18-AS2, FR-105: each student of the institution with their recent answers, the days
    they practised and their last activity."""
    o, _ = _phase(repo, client)
    ana = next(
        r[0]
        for r in sql(repo, "SELECT id FROM users WHERE display_name = 'Ana Torres'")
        if r[0]
        in {
            s[0] for s in sql(repo, "SELECT id FROM users WHERE group_id = ?", (o.groups[o.andes],))
        }
    )
    now = datetime.now(timezone.utc)
    for ago in (timedelta(days=4), timedelta(days=4, hours=1), timedelta(days=2)):
        day = (now - ago).strftime("%Y-%m-%d %H:%M:%S")
        sql(
            repo,
            "INSERT INTO attempts (user_id, item_id, is_correct, elo_before, elo_after, timestamp)"
            " VALUES (?, ?, ?, 1000, 1000, ?)",
            (ana, o.items[0], True, day),
        )

    usage = {u["name"]: u for u in _report(client, o, o.andes).json()["usage"]}

    assert set(usage) == {"Ana Torres", "Bruno Díaz"}
    assert usage["Ana Torres"]["answers"] >= 3 and usage["Ana Torres"]["active_days"] >= 2
    assert usage["Bruno Díaz"]["answers"] == 0 and usage["Bruno Díaz"]["last_activity"] is None


def test_spec006_if_as_pdf_and_excel(repo, client):
    """US18-AS3, FR-106: the teacher downloads the report as a PDF and an Excel sheet."""
    from openpyxl import load_workbook

    o, _ = _phase(repo, client)

    pdf = _report(client, o, o.andes, "pdf")
    sheet = _report(client, o, o.andes, "xlsx")

    assert pdf.status_code == 200 and pdf.headers["content-type"] == "application/pdf"
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    with pymupdf.open(stream=pdf.content, filetype="pdf") as document:
        text = unicodedata.normalize("NFKC", " ".join(p.get_text() for p in document))
    assert "Fase 1 · 8.°" in text and "Por pensamiento matemático" in text
    assert "Ana Torres" in text and o.urab not in text
    book = load_workbook(io.BytesIO(sheet.content))
    assert book.sheetnames == ["Resumen", "Preguntas", "Uso"]
    assert [r[1] for r in book["Preguntas"].iter_rows(min_row=2, values_only=True)] == ["P1", "P2"]


def test_spec006_if_who_gets_which_report(repo, client):
    """FR-106: the teacher picks among their groups' institutions — another is 404; the observer
    gets its own institution's report; a format outside the three is 400."""
    o, template = _phase(repo, client)

    listed = client.get("/api/teacher/institutions", headers=o.teacher_headers).json()
    assert {o.andes, o.urab} <= set(listed["institutions"])
    assert _report(client, o, f"I. E. Otra {uuid.uuid4().hex[:6]}").status_code == 404
    assert _report(client, o, o.andes, "docx").status_code == 400

    admin = make_teacher(repo)
    sql(repo, "UPDATE users SET role = 'admin', approved = 1 WHERE id = ?", (admin,))
    observer = client.post(
        "/api/admin/observers",
        headers=headers_for(repo, admin),
        json={"username": f"obs_{uuid.uuid4().hex[:8]}", "institution": o.urab},
    ).json()
    sql(repo, "UPDATE users SET must_change_password = 0 WHERE id = ?", (observer["user_id"],))
    report = client.get(
        "/api/observer/report", headers=headers_for(repo, observer["user_id"])
    ).json()
    assert report["institution"] == o.urab
    assert [t["template_id"] for t in report["tests"]] == [template["id"]]
    assert [u["name"] for u in report["usage"]] == ["Eva Mena"]

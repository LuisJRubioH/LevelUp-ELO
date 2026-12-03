"""
Spec 006 delivery AB3 (US8-AS6, US8-AS7; FR-065 … FR-067): the teacher decides, on record.

The template's teacher — only them — sees its open answers by code, never by name: a procedure with
its photo and the AI's proposal, a short answer with what was typed and its automatic grade. Every
grade the teacher sets needs a reason and is recorded with who, when, before and after; the student
sees that it was set by hand, when and why, never who. The template's results count a short answer
on submission and a procedure once decided; the export carries every grade and its record. Both
engines.
"""

import io
import json

import pytest
from PIL import Image

from tests.integration.conftest import (
    enroll,
    headers_for,
    make_course,
    make_group,
    make_student,
    make_teacher,
    sql,
)

SHORT = {"kind": "short", "statement": "¿Cuánto es 10 ÷ 4?", "accepted_answers": ["5/2"]}
PROCEDURE = {
    "kind": "procedure",
    "statement": "Demuestra que la suma de dos pares es par.",
    "reference_solution": "2a+2b=2(a+b)",
}
LEVELS = {"comprension": 3, "estrategia": 2, "ejecucion": 2, "justificacion": 1}
DECIDED = {"comprension": 3, "estrategia": 3, "ejecucion": 2, "justificacion": 2}


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), (120, 40, 40)).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


@pytest.fixture(autouse=True)
def ai(monkeypatch):
    """The vision model proposes LEVELS for every photo."""
    from api.config import settings

    monkeypatch.setattr(settings, "system_ai_api_key", "gsk_test_only")
    monkeypatch.setattr(settings, "ai_key_procedure", "")
    monkeypatch.setattr(
        "src.infrastructure.external_api.math_procedure_review.rubric_from_image",
        lambda *a, **k: json.dumps({**LEVELS, "comentario": "Propuesta."}),
    )


def _taken(repo, client, short_text="5/2", photo=True):
    """A template with a short and a procedure question, taken and submitted by one student."""
    course, items = make_course(repo, ["ab3_a"])
    item_ids = [ids[0] for ids in items.values()]
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, course)
    student = make_student(repo)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
    sql(repo, "UPDATE users SET display_name = ? WHERE id = ?", ("Ana Pérez", student))
    enroll(repo, student, course, group)
    teacher_headers = headers_for(repo, teacher)
    template = client.post(
        "/api/teacher/exam-templates",
        headers=teacher_headers,
        json={
            "course_id": course,
            "title": "AB3",
            "time_limit_min": 30,
            "item_ids": item_ids,
            "open_questions": [SHORT, PROCEDURE],
        },
    ).json()
    client.post(
        f"/api/teacher/exam-templates/{template['id']}/assignments",
        headers=teacher_headers,
        json={"group_ids": [group], "starts_at": None, "ends_at": None},
    )
    headers = headers_for(repo, student)
    exam = client.post(
        "/api/student/exam/start",
        headers=headers,
        json={"course_id": course, "template_id": template["id"]},
    ).json()
    short_q, proc_q = exam["open_questions"]
    if photo:
        client.post(
            "/api/student/exam/open-photo",
            headers=headers,
            data={"session_id": exam["session_id"], "question_id": str(proc_q["id"])},
            files={"file": ("hoja.png", _png(), "image/png")},
        )
    submitted = client.post(
        "/api/student/exam/submit",
        headers=headers,
        json={
            "session_id": exam["session_id"],
            "answers": [{"item_id": i["id"], "selected_option": "A"} for i in exam["items"]],
            "open_answers": [{"question_id": short_q["id"], "text": short_text}],
        },
    )
    assert submitted.status_code == 200, submitted.text
    username = sql(repo, "SELECT username FROM users WHERE id = ?", (student,))[0][0]
    return {
        "template": template["id"],
        "teacher": teacher,
        "teacher_headers": teacher_headers,
        "student": student,
        "username": username,
        "headers": headers,
    }


def _queue(client, c, headers=None):
    return client.get(
        f"/api/teacher/exam-templates/{c['template']}/open-answers",
        headers=headers or c["teacher_headers"],
    )


def _by_kind(queue):
    return {a["kind"]: a for a in queue}


def _grade(client, c, answer_id, grade, reason="Revisé el procedimiento completo.", headers=None):
    return client.put(
        f"/api/teacher/open-answers/{answer_id}/grade",
        headers=headers or c["teacher_headers"],
        json={"grade": grade, "reason": reason},
    )


def _other_teacher(repo):
    other = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (other,))
    return headers_for(repo, other)


# ── FR-065: the queue ────────────────────────────────────────────────────────


def test_the_queue_shows_answers_by_code_never_by_name(repo, client):
    """US8-AS6, FR-065: a procedure with its photo and the AI's proposal, a short answer with what
    was typed and its automatic grade; no name or username anywhere."""
    c = _taken(repo, client, short_text="2,5")

    response = _queue(client, c)

    assert response.status_code == 200, response.text
    text = json.dumps(response.json())
    assert "Ana Pérez" not in text and c["username"] not in text
    answers = _by_kind(response.json())
    short, proc = answers["short"], answers["procedure"]
    assert short["code"] == f"R-{short['id']:06d}"
    assert short["answer_text"] == "2,5" and short["grade"] == {"correct": True}
    assert short["accepted_answers"] == ["5/2"] and short["manual"] is False
    assert proc["has_photo"] is True and proc["ai_status"] == "proposed"
    assert proc["ai_levels"] == LEVELS and proc["grade"] is None


def test_only_the_templates_teacher_reaches_the_queue_and_the_photo(repo, client):
    """FR-065: another teacher gets 403 on the queue, as on every template route, and 404 on an
    answer that is not theirs; the student gets 403; the template's teacher gets the photo."""
    c = _taken(repo, client)
    proc = _by_kind(_queue(client, c).json())["procedure"]
    other = _other_teacher(repo)

    photo = client.get(
        f"/api/teacher/open-answers/{proc['id']}/photo", headers=c["teacher_headers"]
    )
    assert photo.status_code == 200 and photo.content == _png()
    assert photo.headers["content-type"] == "image/png"
    assert _queue(client, c, other).status_code == 403
    assert (
        client.get(f"/api/teacher/open-answers/{proc['id']}/photo", headers=other).status_code
        == 404
    )
    assert _grade(client, c, proc["id"], DECIDED, headers=other).status_code == 404
    assert _queue(client, c, c["headers"]).status_code == 403


# ── FR-066: every manual grade on record ────────────────────────────────────


def test_a_grade_needs_a_reason_and_valid_levels(repo, client):
    """FR-066: no reason, a reason under 5 characters, or levels outside 0–3 are refused."""
    c = _taken(repo, client)
    answers = _by_kind(_queue(client, c).json())
    proc, short = answers["procedure"], answers["short"]

    assert _grade(client, c, proc["id"], DECIDED, reason="").status_code == 422
    assert _grade(client, c, proc["id"], DECIDED, reason="ok").status_code == 422
    assert _grade(client, c, proc["id"], {**DECIDED, "comprension": 4}).status_code == 422
    assert _grade(client, c, short["id"], DECIDED).status_code == 422
    assert _grade(client, c, proc["id"], {"correct": True}).status_code == 422
    recorded = sql(
        repo,
        "SELECT COUNT(*) FROM exam_open_grade_changes WHERE answer_id IN (?, ?)",
        (proc["id"], short["id"]),
    )
    assert recorded[0][0] == 0
    assert _by_kind(_queue(client, c).json())["procedure"]["grade"] is None


def test_every_manual_grade_is_recorded(repo, client):
    """US8-AS7, FR-066: deciding a procedure, overriding a short answer and changing an earlier
    manual grade are each recorded with who, when, before, after and the reason."""
    c = _taken(repo, client, short_text="2,5")
    answers = _by_kind(_queue(client, c).json())
    proc, short = answers["procedure"], answers["short"]

    assert _grade(client, c, proc["id"], DECIDED).status_code == 200
    assert (
        _grade(
            client, c, short["id"], {"correct": False}, "La fracción no está simplificada."
        ).status_code
        == 200
    )
    again = {**DECIDED, "justificacion": 3}
    assert _grade(client, c, proc["id"], again, "Segunda revisión con la mesa.").status_code == 200

    rows = sql(
        repo,
        "SELECT answer_id, changed_by, grade_before, grade_after, reason, changed_at"
        " FROM exam_open_grade_changes WHERE answer_id IN (?, ?) ORDER BY id",
        (proc["id"], short["id"]),
    )
    assert [(r[0], r[1]) for r in rows] == [
        (proc["id"], c["teacher"]),
        (short["id"], c["teacher"]),
        (proc["id"], c["teacher"]),
    ]
    assert rows[0][2] is None and json.loads(rows[0][3]) == DECIDED
    assert json.loads(rows[1][2]) == {"correct": True} and json.loads(rows[1][3]) == {
        "correct": False
    }
    assert json.loads(rows[2][2]) == DECIDED and json.loads(rows[2][3]) == again
    assert rows[2][4] == "Segunda revisión con la mesa." and all(r[5] for r in rows)

    queue = _by_kind(_queue(client, c).json())
    assert queue["procedure"]["grade"] == again and queue["procedure"]["manual"] is True
    assert queue["procedure"]["ai_levels"] == LEVELS
    assert [h["reason"] for h in queue["procedure"]["changes"]] == [
        "Revisé el procedimiento completo.",
        "Segunda revisión con la mesa.",
    ]
    assert queue["short"]["grade"] == {"correct": False} and queue["short"]["manual"] is True


def test_the_student_sees_that_a_grade_was_set_by_hand_when_and_why(repo, client):
    """US8-AS7, FR-066: their open answers show the grade, pending or decided, and every manual
    change with when and why — never who."""
    c = _taken(repo, client, short_text="2,5")
    answers = _by_kind(_queue(client, c).json())
    _grade(
        client, c, answers["short"]["id"], {"correct": False}, "La fracción no está simplificada."
    )

    response = client.get("/api/student/exam/open-results", headers=c["headers"])

    assert response.status_code == 200, response.text
    template = next(t for t in response.json() if t["template_id"] == c["template"])
    got = {q["kind"]: q for q in template["questions"]}
    assert got["short"]["grade"] == {"correct": False} and got["short"]["manual"] is True
    assert got["short"]["points"] == 0 and got["short"]["max"] == 1
    assert [h["reason"] for h in got["short"]["changes"]] == ["La fracción no está simplificada."]
    assert got["short"]["changes"][0]["changed_at"]
    assert got["procedure"]["grade"] is None and got["procedure"]["status"] == "pending"
    text = json.dumps(response.json())
    assert "changed_by" not in text and "5/2" not in text and "2a+2b" not in text


# ── FR-067: results and export ───────────────────────────────────────────────


def test_results_count_short_answers_now_and_procedures_once_decided(repo, client):
    """FR-067: per student, short answers right of total, the decided procedure points, how many
    await the teacher and how many grades were set by hand."""
    c = _taken(repo, client, short_text="2,5")

    def open_of_student():
        results = client.get(
            f"/api/teacher/exam-templates/{c['template']}/results", headers=c["teacher_headers"]
        ).json()
        return next(s for s in results["students"] if s["user_id"] == c["student"])["open"]

    before = open_of_student()
    proc = _by_kind(_queue(client, c).json())["procedure"]
    _grade(client, c, proc["id"], DECIDED)
    after = open_of_student()

    assert before == {
        "short_right": 1,
        "short_total": 1,
        "procedure_points": 0,
        "procedure_max": 0,
        "procedure_pending": 1,
        "manual": 0,
    }
    assert after["procedure_points"] == 10 and after["procedure_max"] == 12
    assert after["procedure_pending"] == 0 and after["manual"] == 1


def test_a_blank_procedure_counts_as_zero_without_the_teacher(repo, client):
    """FR-063, FR-067: no photo is 0 of 12 at once; the teacher may still change it, on record."""
    c = _taken(repo, client, photo=False)
    proc = _by_kind(_queue(client, c).json())["procedure"]

    assert proc["grade"] == {k: 0 for k in LEVELS} and proc["manual"] is False


def test_the_export_carries_every_open_grade_and_its_record(repo, client):
    """FR-067: the workbook's «Abiertas» sheet: template, student, code, kind, grade, whether and
    why it was set by hand."""
    from openpyxl import load_workbook

    c = _taken(repo, client, short_text="2,5")
    proc = _by_kind(_queue(client, c).json())["procedure"]
    _grade(client, c, proc["id"], DECIDED, "Revisado con la rúbrica publicada.")

    response = client.get("/api/teacher/export/xlsx", headers=c["teacher_headers"])

    assert response.status_code == 200, response.text
    sheet = load_workbook(io.BytesIO(response.content))["Abiertas"]
    rows = [[cell.value for cell in row] for row in sheet.iter_rows()]
    header, data = rows[0], rows[1:]
    mine = [dict(zip(header, r)) for r in data if r[header.index("plantilla")] == "AB3"]
    by_kind = {r["tipo"]: r for r in mine}
    assert by_kind["procedimiento"]["calificacion"] == "10/12"
    assert by_kind["procedimiento"]["a_mano"] == "sí"
    assert by_kind["procedimiento"]["motivo"] == "Revisado con la rúbrica publicada."
    assert by_kind["respuesta corta"]["calificacion"] == "1/1"
    assert by_kind["respuesta corta"]["a_mano"] == "no"
    assert by_kind["procedimiento"]["estudiante"] == "Ana Pérez"

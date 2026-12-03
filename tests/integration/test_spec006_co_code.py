"""
Spec 006 delivery CO (US12; FR-082 … FR-084): the code on the procedure's sheet and the same photo
sent twice. Both engines.

At the start each procedure question already has its answer and its code, the one the student
writes on the sheet and the teacher sees in the queue; two answers of a template whose photos share
a fingerprint are marked with each other's code, in the queue and in the export.
"""

import io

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
    "statement": "Demuestra que 2a + 2b es par.",
    "reference_solution": "x",
}


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _png(colour) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), colour).save(buffer, format="PNG")
    return buffer.getvalue()


def _template(repo, client):
    course, items = make_course(repo, ["co_a"])
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, course)
    teacher_headers = headers_for(repo, teacher)
    template = client.post(
        "/api/teacher/exam-templates",
        headers=teacher_headers,
        json={
            "course_id": course,
            "title": "CO",
            "time_limit_min": 30,
            "item_ids": [items["co_a"][0]],
            "open_questions": [SHORT, PROCEDURE],
        },
    ).json()
    client.post(
        f"/api/teacher/exam-templates/{template['id']}/assignments",
        headers=teacher_headers,
        json={"group_ids": [group], "starts_at": None, "ends_at": None},
    )
    return {
        "course": course,
        "group": group,
        "template": template,
        "teacher_headers": teacher_headers,
    }


def _student(repo, client, t):
    student = make_student(repo)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (t["group"], student))
    enroll(repo, student, t["course"], t["group"])
    headers = headers_for(repo, student)
    exam = client.post(
        "/api/student/exam/start",
        headers=headers,
        json={"course_id": t["course"], "template_id": t["template"]["id"]},
    ).json()
    return headers, exam


def _procedure(exam):
    return next(q for q in exam["open_questions"] if q["kind"] == "procedure")


def _send(client, headers, exam, colour):
    photo = client.post(
        "/api/student/exam/open-photo",
        headers=headers,
        data={"session_id": exam["session_id"], "question_id": str(_procedure(exam)["id"])},
        files={"file": ("hoja.png", _png(colour), "image/png")},
    )
    assert photo.status_code == 200, photo.text
    submitted = client.post(
        "/api/student/exam/submit",
        headers=headers,
        json={
            "session_id": exam["session_id"],
            "answers": [{"item_id": i["id"], "selected_option": "A"} for i in exam["items"]],
        },
    )
    assert submitted.status_code == 200, submitted.text


def _queue(client, t):
    return client.get(
        f"/api/teacher/exam-templates/{t['template']['id']}/open-answers",
        headers=t["teacher_headers"],
    ).json()


def test_spec006_co_the_code_is_there_before_the_photo_and_is_the_queues(repo, client):
    """US12-AS1, FR-082: a procedure question comes with its code at the start, the same on a
    resume and in the teacher's queue; a short answer has none; nothing reaches the queue before
    the submission."""
    t = _template(repo, client)
    headers, exam = _student(repo, client, t)

    code = _procedure(exam)["code"]
    assert code and code.startswith("R-")
    assert next(q for q in exam["open_questions"] if q["kind"] == "short")["code"] is None
    resumed = client.post(
        "/api/student/exam/start",
        headers=headers,
        json={"course_id": t["course"], "template_id": t["template"]["id"]},
    ).json()
    assert _procedure(resumed)["code"] == code
    assert _queue(client, t) == []

    _send(client, headers, exam, "white")

    procedure = next(a for a in _queue(client, t) if a["kind"] == "procedure")
    assert procedure["code"] == code


def test_spec006_co_the_same_photo_twice_is_marked(repo, client):
    """US12-AS2, FR-083: two students' photos with one fingerprint each name the other's code; a
    third, different photo names none."""
    t = _template(repo, client)
    first_headers, first = _student(repo, client, t)
    second_headers, second = _student(repo, client, t)
    third_headers, third = _student(repo, client, t)
    _send(client, first_headers, first, "white")
    _send(client, second_headers, second, "white")
    _send(client, third_headers, third, "black")

    marked = {a["code"]: a["same_photo_as"] for a in _queue(client, t) if a["kind"] == "procedure"}
    one, two, three = (_procedure(e)["code"] for e in (first, second, third))
    assert marked[one] == [two]
    assert marked[two] == [one]
    assert marked[three] == []


def test_spec006_co_the_export_says_which_photo_repeats(repo, client):
    """FR-084: the «Abiertas» sheet names the other answer with the same photo."""
    from openpyxl import load_workbook

    t = _template(repo, client)
    first_headers, first = _student(repo, client, t)
    second_headers, second = _student(repo, client, t)
    _send(client, first_headers, first, "white")
    _send(client, second_headers, second, "white")

    response = client.get("/api/teacher/export/xlsx", headers=t["teacher_headers"])

    rows = [
        [c.value for c in r]
        for r in load_workbook(io.BytesIO(response.content))["Abiertas"].iter_rows()
    ]
    header, data = rows[0], rows[1:]
    mine = [dict(zip(header, r)) for r in data if r[header.index("plantilla")] == "CO"]
    by_code = {r["codigo"]: r for r in mine if r["tipo"] == "procedimiento"}
    assert by_code[_procedure(first)["code"]]["misma_foto_que"] == _procedure(second)["code"]

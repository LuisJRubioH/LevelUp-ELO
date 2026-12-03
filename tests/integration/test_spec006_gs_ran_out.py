"""
Spec 006 delivery GS (US14; FR-089 … FR-091): an attempt whose time and grace ran out unsubmitted
is graded from the answers saved as the student marked them. Both engines.

The options and short texts saved on the server are submitted as the student's answers; a
procedure with its photo goes to the queue, one without it is blank; the attempt counts as any
other, marked as sent when the time ran out; a session still within its grace is left alone.
"""

import io
from datetime import datetime, timedelta, timezone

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


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "white").save(buffer, format="PNG")
    return buffer.getvalue()


def _taking(repo, client, open_questions=(SHORT, PROCEDURE)):
    course, items = make_course(repo, ["gs_a", "gs_b"])
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, course)
    student = make_student(repo)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
    enroll(repo, student, course, group)
    teacher_headers = headers_for(repo, teacher)
    template = client.post(
        "/api/teacher/exam-templates",
        headers=teacher_headers,
        json={
            "course_id": course,
            "title": "Fase 1",
            "time_limit_min": 30,
            "item_ids": [ids[0] for ids in items.values()],
            "open_questions": list(open_questions),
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
    return {
        "course": course,
        "template": template,
        "student": student,
        "headers": headers,
        "teacher_headers": teacher_headers,
        "exam": exam,
    }


def _run_out(repo, c, seconds_ago=300):
    when = (datetime.now(timezone.utc) - timedelta(seconds=seconds_ago)).strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    sql(
        repo,
        "UPDATE active_exam_sessions SET expires_at = ? WHERE id = ?",
        (when, c["exam"]["session_id"]),
    )


def _results(client, c):
    return client.get(
        f"/api/teacher/exam-templates/{c['template']['id']}/results",
        headers=c["teacher_headers"],
    ).json()


def _correct(repo, item_id):
    return repo.get_item_by_id(item_id)["correct_option"]


def _wrong(repo, item_id):
    item = repo.get_item_by_id(item_id)
    return next(o for o in item["options"] if o != item["correct_option"])


def test_spec006_gs_a_ran_out_attempt_is_graded_from_what_was_saved(repo, client):
    """US14-AS1, FR-089: the saved options and short text are its answers — one item right, one
    wrong, the short answer right — and the attempt counts with that grade."""
    c = _taking(repo, client, open_questions=(SHORT,))
    first, second = (i["id"] for i in c["exam"]["items"])
    short = c["exam"]["open_questions"][0]["id"]
    session = c["exam"]["session_id"]
    for item_id, option in ((first, _correct(repo, first)), (second, _wrong(repo, second))):
        saved = client.put(
            "/api/student/exam/saved-answer",
            headers=c["headers"],
            json={"session_id": session, "item_id": item_id, "selected_option": option},
        )
        assert saved.status_code == 204
    client.put(
        "/api/student/exam/saved-open-answer",
        headers=c["headers"],
        json={"session_id": session, "question_id": short, "text": "2,5"},
    )
    _run_out(repo, c)

    (student,) = _results(client, c)["students"]

    assert student["user_id"] == c["student"]
    assert student["correct"] == 1 and student["total"] == 2
    assert student["attempts"] == 1
    assert student["open"]["short_right"] == 1
    stored = sql(repo, "SELECT result_json FROM active_exam_sessions WHERE id = ?", (session,))[0][
        0
    ]
    assert '"ran_out": true' in stored


def test_spec006_gs_a_procedure_with_its_photo_reaches_the_queue(repo, client):
    """US14-AS2, FR-089: the photo sent before the time ran out is an answer the teacher grades;
    with nothing saved the items count as unanswered."""
    c = _taking(repo, client)
    procedure = next(q for q in c["exam"]["open_questions"] if q["kind"] == "procedure")
    photo = client.post(
        "/api/student/exam/open-photo",
        headers=c["headers"],
        data={"session_id": c["exam"]["session_id"], "question_id": str(procedure["id"])},
        files={"file": ("hoja.png", _png(), "image/png")},
    )
    assert photo.status_code == 200, photo.text
    _run_out(repo, c)

    queue = client.get(
        f"/api/teacher/exam-templates/{c['template']['id']}/open-answers",
        headers=c["teacher_headers"],
    ).json()

    by_kind = {a["kind"]: a for a in queue}
    assert by_kind["procedure"]["code"] == procedure["code"]
    assert by_kind["procedure"]["has_photo"] is True
    assert by_kind["short"]["answer_text"] == ""
    (student,) = _results(client, c)["students"]
    assert student["correct"] == 0


def test_spec006_gs_the_student_sees_it_as_their_attempt(repo, client):
    """US14-AS3, FR-091: the student's history lists it, and a template with one attempt is no
    longer theirs to take."""
    c = _taking(repo, client, open_questions=())
    _run_out(repo, c)

    history = client.get("/api/student/exam/history", headers=c["headers"]).json()
    listed = client.get(
        f"/api/student/exam/templates?course_id={c['course']}", headers=c["headers"]
    ).json()
    again = client.post(
        "/api/student/exam/start",
        headers=c["headers"],
        json={"course_id": c["course"], "template_id": c["template"]["id"]},
    )

    assert len(history) == 1 and history[0]["course_id"] == c["course"]
    assert listed == []
    assert again.status_code == 409


def test_spec006_gs_once_and_never_within_the_grace(repo, client):
    """FR-090: a session whose stored deadline (the grace included) is not over is left alone;
    once over it is submitted once — a second pass finds nothing."""
    from api.exam_submission import finish_ran_out_sessions

    c = _taking(repo, client, open_questions=())
    _run_out(repo, c, seconds_ago=-10)  # its time is over for the student, its grace is not
    assert finish_ran_out_sessions(repo, template_id=c["template"]["id"]) == 0

    _run_out(repo, c)
    assert finish_ran_out_sessions(repo, template_id=c["template"]["id"]) == 1
    assert finish_ran_out_sessions(repo, template_id=c["template"]["id"]) == 0
    assert (
        sql(
            repo,
            "SELECT COUNT(*) FROM exam_sessions WHERE active_session_id = ?",
            (c["exam"]["session_id"],),
        )[0][0]
        == 1
    )

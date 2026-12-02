"""
Spec 006 delivery GU (US11; FR-078 … FR-081): each answer is saved on the server as the student
marks it. Both engines.

The option marked for an item and the text typed for a short open question are saved at once; a
resume — on this device or another — gets them back; only the student's own running session, its
items, their options and its short questions are accepted.
"""

from datetime import datetime, timedelta, timezone

import pytest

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


def _class(repo, client):
    course, items = make_course(repo, ["gu_a", "gu_b"])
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
            "title": "Final",
            "time_limit_min": 30,
            "item_ids": [ids[0] for ids in items.values()],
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
    return {"course": course, "template": template, "headers": headers, "exam": exam}


def _save(client, c, item_id, option, session_id=None, headers=None):
    return client.put(
        "/api/student/exam/saved-answer",
        headers=headers or c["headers"],
        json={
            "session_id": session_id or c["exam"]["session_id"],
            "item_id": item_id,
            "selected_option": option,
        },
    )


def _save_text(client, c, question_id, text):
    return client.put(
        "/api/student/exam/saved-open-answer",
        headers=c["headers"],
        json={"session_id": c["exam"]["session_id"], "question_id": question_id, "text": text},
    )


def _resume(client, c):
    return client.post(
        "/api/student/exam/start",
        headers=c["headers"],
        json={"course_id": c["course"], "template_id": c["template"]["id"]},
    ).json()


def test_spec006_gu_each_mark_is_saved_and_comes_back_on_a_resume(repo, client):
    """US11-AS1, US11-AS2, FR-078, FR-080: an option marked, changed and cleared; a resume (as on
    another device, with nothing kept locally) gets what is saved."""
    c = _class(repo, client)
    first, second = (i["id"] for i in c["exam"]["items"])

    assert _save(client, c, first, "B").status_code == 204
    assert _save(client, c, first, "A").status_code == 204
    assert _save(client, c, second, "C").status_code == 204
    assert _save(client, c, second, None).status_code == 204

    resumed = _resume(client, c)
    assert resumed["resumed"] is True
    assert resumed["saved_answers"] == {first: "A"}


def test_spec006_gu_a_short_answer_is_saved_as_typed(repo, client):
    """FR-079, FR-080: the text of a short open question; a procedure takes no text."""
    c = _class(repo, client)
    short = next(q["id"] for q in c["exam"]["open_questions"] if q["kind"] == "short")
    procedure = next(q["id"] for q in c["exam"]["open_questions"] if q["kind"] == "procedure")

    assert _save_text(client, c, short, "5/").status_code == 204
    assert _save_text(client, c, short, "5/2").status_code == 204
    assert _save_text(client, c, procedure, "texto").status_code == 400

    assert _resume(client, c)["saved_open_answers"] == {str(short): "5/2"}


def test_spec006_gu_only_the_sessions_items_and_options(repo, client):
    """FR-081: an item outside the session or an option outside the item is refused; another
    student's session does not exist for them."""
    c = _class(repo, client)
    first = c["exam"]["items"][0]["id"]

    assert _save(client, c, "otro-item", "A").status_code == 400
    assert _save(client, c, first, "Z").status_code == 400
    stranger = headers_for(repo, make_student(repo))
    assert _save(client, c, first, "A", headers=stranger).status_code == 404
    assert _save(client, c, first, "A", session_id="no-existe").status_code == 404


def test_spec006_gu_a_submitted_or_ran_out_session_takes_no_more(repo, client):
    """US11-AS3, FR-081: after the submission, or once the time and its grace are over, a mark
    is refused with 409."""
    c = _class(repo, client)
    first = c["exam"]["items"][0]["id"]
    submitted = client.post(
        "/api/student/exam/submit",
        headers=c["headers"],
        json={
            "session_id": c["exam"]["session_id"],
            "answers": [{"item_id": i["id"], "selected_option": "A"} for i in c["exam"]["items"]],
        },
    )
    assert submitted.status_code == 200
    assert _save(client, c, first, "B").status_code == 409

    d = _class(repo, client)
    past = (datetime.now(timezone.utc) - timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S")
    sql(
        repo,
        "UPDATE active_exam_sessions SET expires_at = ? WHERE id = ?",
        (past, d["exam"]["session_id"]),
    )
    assert _save(client, d, d["exam"]["items"][0]["id"], "A").status_code == 409

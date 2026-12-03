"""
Spec 006 delivery IN (US9; FR-068 … FR-073): a template's attempts, its practice tests and the
grade that counts. Both engines.

A template allows the attempts its teacher set (one by default, 0 for unlimited); an attempt is
used once submitted or once its time ran out unsubmitted. With several attempts the best grade
counts — the multiple choice and the open questions weighed as the template says. A started
template keeps its rules; a duplicate carries them.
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


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


SHORT = {"kind": "short", "statement": "¿Cuánto es 10 ÷ 4?", "accepted_answers": ["5/2"]}
TAKEN = "Ya presentaste este examen."


def _class(repo, client, **rules):
    """A template of one item (correct option «A») with the given rules, assigned to a student's
    group."""
    course, items = make_course(repo, ["in_a"])
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, course)
    student = make_student(repo)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
    enroll(repo, student, course, group)
    teacher_headers = headers_for(repo, teacher)
    created = client.post(
        "/api/teacher/exam-templates",
        headers=teacher_headers,
        json={
            "course_id": course,
            "title": "Fase 1",
            "time_limit_min": 30,
            "item_ids": [items["in_a"][0]],
            **rules,
        },
    )
    assert created.status_code == 201, created.text
    template = created.json()
    client.post(
        f"/api/teacher/exam-templates/{template['id']}/assignments",
        headers=teacher_headers,
        json={"group_ids": [group], "starts_at": None, "ends_at": None},
    )
    return {
        "course": course,
        "template": template,
        "teacher_headers": teacher_headers,
        "student": student,
        "headers": headers_for(repo, student),
    }


def _start(client, c):
    return client.post(
        "/api/student/exam/start",
        headers=c["headers"],
        json={"course_id": c["course"], "template_id": c["template"]["id"]},
    )


def _take(client, c, right=True, short=None):
    exam = _start(client, c)
    assert exam.status_code == 200, exam.text
    exam = exam.json()
    body = {
        "session_id": exam["session_id"],
        "answers": [
            {"item_id": i["id"], "selected_option": "A" if right else "B"} for i in exam["items"]
        ],
    }
    if short is not None:
        body["open_answers"] = [{"question_id": exam["open_questions"][0]["id"], "text": short}]
    submitted = client.post("/api/student/exam/submit", headers=c["headers"], json=body)
    assert submitted.status_code == 200, submitted.text
    return exam


def _listed(client, c):
    templates = client.get(
        f"/api/student/exam/templates?course_id={c['course']}", headers=c["headers"]
    ).json()
    return {t["id"]: t for t in templates}


def _run_out(repo, session_id):
    past = (datetime.now(timezone.utc) - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
    sql(repo, "UPDATE active_exam_sessions SET expires_at = ? WHERE id = ?", (past, session_id))


def test_spec006_in_a_template_allows_the_attempts_its_teacher_set(repo, client):
    """US9-AS1, FR-068: two attempts — the second starts after the first is submitted, a third
    is refused, and the list says how many are left."""
    c = _class(repo, client, max_attempts=2)
    assert c["template"]["max_attempts"] == 2

    assert _listed(client, c)[c["template"]["id"]]["attempts_left"] == 2
    _take(client, c)
    assert _listed(client, c)[c["template"]["id"]]["attempts_left"] == 1
    _take(client, c)

    third = _start(client, c)
    assert third.status_code == 409 and third.json()["detail"] == TAKEN
    assert c["template"]["id"] not in _listed(client, c)


def test_spec006_in_an_attempt_that_ran_out_is_used(repo, client):
    """FR-069 (FR-026): an attempt whose time ran out unsubmitted counts among the attempts; the
    next one starts as a new session."""
    c = _class(repo, client, max_attempts=2)
    first = _start(client, c).json()
    _run_out(repo, first["session_id"])

    second = _start(client, c)
    assert second.status_code == 200
    assert second.json()["session_id"] != first["session_id"]
    _run_out(repo, second.json()["session_id"])

    assert _start(client, c).status_code == 409


def test_spec006_in_one_attempt_stays_the_default(repo, client):
    """FR-068 (FR-021): a template whose teacher set nothing is taken once."""
    c = _class(repo, client)
    assert c["template"]["max_attempts"] == 1
    _take(client, c)

    assert _start(client, c).status_code == 409


def test_spec006_in_a_practice_test_is_taken_as_often_as_wanted(repo, client):
    """US9-AS3, FR-071: unlimited attempts (0) and the practice mark, listed as such."""
    c = _class(repo, client, max_attempts=0, practice=True)
    for _ in range(3):
        _take(client, c)

    listed = _listed(client, c)[c["template"]["id"]]
    assert listed["attempts_left"] is None
    assert listed["practice"] is True and listed["max_attempts"] == 0
    pending = client.get("/api/student/exam/pending", headers=c["headers"]).json()
    assert any(p["template_id"] == c["template"]["id"] and p["practice"] for p in pending)


def test_spec006_in_the_best_weighted_attempt_counts(repo, client):
    """US9-AS2, FR-070, FR-072: with 60 % on the open questions, an attempt with the multiple
    choice right and the short answer wrong (40) loses to one with the reverse (60); the results
    show that attempt's answers, its grade and how many attempts the student made."""
    c = _class(repo, client, max_attempts=2, open_weight=60, open_questions=[SHORT])
    _take(client, c, right=True, short="3")
    _take(client, c, right=False, short="2,5")

    results = client.get(
        f"/api/teacher/exam-templates/{c['template']['id']}/results", headers=c["teacher_headers"]
    ).json()

    (student,) = results["students"]
    assert student["grade"] == 60.0 and student["grade_pending"] is False
    assert student["attempts"] == 2
    assert student["score_pct"] == 0.0  # the counted attempt's multiple choice
    assert student["open"]["short_right"] == 1
    assert results["open_weight"] == 60 and results["max_attempts"] == 2


def test_spec006_in_one_attempt_counts_the_first_submission(repo, client):
    """FR-070 (FR-033): with one attempt the first submission counts, as before."""
    c = _class(repo, client, open_weight=50, open_questions=[SHORT])
    _take(client, c, right=True, short="5/2")

    results = client.get(
        f"/api/teacher/exam-templates/{c['template']['id']}/results", headers=c["teacher_headers"]
    ).json()

    (student,) = results["students"]
    assert student["grade"] == 100.0 and student["attempts"] == 1


def test_spec006_in_a_started_template_keeps_its_rules(repo, client):
    """FR-073: rules change while nobody started; then they are locked; a duplicate carries
    them."""
    c = _class(repo, client, max_attempts=2)
    path = f"/api/teacher/exam-templates/{c['template']['id']}"

    changed = client.patch(path, headers=c["teacher_headers"], json={"open_weight": 40})
    assert changed.status_code == 200 and changed.json()["open_weight"] == 40

    _start(client, c)
    locked = client.patch(path, headers=c["teacher_headers"], json={"max_attempts": 3})
    assert locked.status_code == 409
    assert (
        client.patch(path, headers=c["teacher_headers"], json={"title": "Fase 1 · B"}).status_code
        == 200
    )

    copy = client.post(f"{path}/duplicate", headers=c["teacher_headers"]).json()
    assert (copy["max_attempts"], copy["open_weight"], copy["practice"]) == (2, 40, False)


def test_spec006_in_rules_outside_their_range_are_refused(repo, client):
    """FR-068, FR-072: up to 5 attempts, a weight of 0–100 %."""
    c = _class(repo, client)
    path = f"/api/teacher/exam-templates/{c['template']['id']}"

    for body in ({"max_attempts": 6}, {"max_attempts": -1}, {"open_weight": 101}):
        assert client.patch(path, headers=c["teacher_headers"], json=body).status_code == 422

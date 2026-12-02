"""
Spec 006 delivery OB (US13; FR-085 … FR-088): read-only accounts for an institution's teachers.
Both engines; the shared PostgreSQL database keeps groups between tests, so each test names its
own institution.

The admin creates an observer of an institution; it signs in to its own view, sees the students
whose main group is of that institution — their participation, every test assigned to those groups
and the grades changed by hand — and nothing of another institution; it uses no teacher route.
"""

import uuid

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


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _admin(repo) -> dict:
    admin = make_teacher(repo)
    sql(repo, "UPDATE users SET role = 'admin', approved = 1, active = 1 WHERE id = ?", (admin,))
    return headers_for(repo, admin)


def _observer(repo, client, institution) -> dict:
    created = client.post(
        "/api/admin/observers",
        headers=_admin(repo),
        json={"username": f"obs_{uuid.uuid4().hex[:8]}", "institution": institution},
    )
    assert created.status_code == 201, created.text
    body = created.json()
    sql(repo, "UPDATE users SET must_change_password = 0 WHERE id = ?", (body["user_id"],))
    return {**body, "headers": headers_for(repo, body["user_id"])}


def _olympiad(repo, client, institution):
    """A teacher's group of `institution`, a template with a short question assigned to it, and
    two students: one submits a wrong short answer, the other does not start."""
    course, items = make_course(repo, ["ob_a"])
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, course)
    sql(repo, "UPDATE groups SET institution = ?, grade = 8 WHERE id = ?", (institution, group))
    teacher_headers = headers_for(repo, teacher)
    template = client.post(
        "/api/teacher/exam-templates",
        headers=teacher_headers,
        json={
            "course_id": course,
            "title": f"Fase 1 {uuid.uuid4().hex[:4]}",
            "time_limit_min": 30,
            "item_ids": [items["ob_a"][0]],
            "open_questions": [SHORT],
        },
    ).json()
    client.post(
        f"/api/teacher/exam-templates/{template['id']}/assignments",
        headers=teacher_headers,
        json={"group_ids": [group], "starts_at": None, "ends_at": None},
    )
    students = []
    for name in ("Ana Torres", "Bruno Díaz"):
        student = make_student(repo)
        sql(
            repo,
            "UPDATE users SET group_id = ?, display_name = ?, grade = '8' WHERE id = ?",
            (group, name, student),
        )
        enroll(repo, student, course, group)
        students.append(student)
    headers = headers_for(repo, students[0])
    exam = client.post(
        "/api/student/exam/start",
        headers=headers,
        json={"course_id": course, "template_id": template["id"]},
    ).json()
    short = exam["open_questions"][0]["id"]
    submitted = client.post(
        "/api/student/exam/submit",
        headers=headers,
        json={
            "session_id": exam["session_id"],
            "answers": [{"item_id": i["id"], "selected_option": "A"} for i in exam["items"]],
            "open_answers": [{"question_id": short, "text": "3"}],
        },
    )
    assert submitted.status_code == 200, submitted.text
    return {
        "course": course,
        "group": group,
        "template": template,
        "teacher": teacher,
        "teacher_headers": teacher_headers,
        "students": students,
    }


def _summary(client, observer):
    return client.get("/api/observer/summary", headers=observer["headers"])


def test_spec006_ob_the_admin_creates_an_observer_that_signs_in_to_its_view(repo, client):
    """US13-AS1, FR-085: a temporary password to change at first access, the institution on the
    account, the sign-in and the profile say it is an observer; recorded with who created it."""
    institution = f"I. E. Los Andes {uuid.uuid4().hex[:6]}"
    admin_headers = _admin(repo)
    username = f"obs_{uuid.uuid4().hex[:8]}"

    created = client.post(
        "/api/admin/observers",
        headers=admin_headers,
        json={"username": username, "institution": f"  {institution}  "},
    )

    assert created.status_code == 201, created.text
    body = created.json()
    assert body["institution"] == institution and body["temporary_password"]
    signed_in = client.post(
        "/api/auth/login", json={"username": username, "password": body["temporary_password"]}
    ).json()
    assert signed_in["role"] == "teacher"
    assert signed_in["observer_institution"] == institution
    assert signed_in["must_change_password"] is True
    audit = sql(
        repo,
        "SELECT action, detail FROM audit_account_events WHERE user_id = ?",
        (body["user_id"],),
    )
    assert audit[0][0] == "observer_created" and institution in audit[0][1]

    sql(repo, "UPDATE users SET must_change_password = 0 WHERE id = ?", (body["user_id"],))
    me = client.get("/api/auth/me", headers=headers_for(repo, body["user_id"])).json()
    assert me["observer_institution"] == institution


def test_spec006_ob_an_observer_sees_its_institutions_participation_and_results(repo, client):
    """US13-AS2, FR-086, FR-087: the institution's groups and students by display name, each
    one's answers and last activity, every test assigned to those groups with each student's
    attempts and counted grade — the student who did not start listed with none."""
    institution = f"I. E. Chigorodó {uuid.uuid4().hex[:6]}"
    o = _olympiad(repo, client, institution)
    observer = _observer(repo, client, institution.upper())

    response = _summary(client, observer)

    assert response.status_code == 200, response.text
    body = response.json()
    assert [g["id"] for g in body["groups"]] == [o["group"]]
    assert [s["name"] for s in body["students"]] == ["Ana Torres", "Bruno Díaz"]
    usernames = {
        r[0]
        for r in sql(
            repo,
            f"SELECT username FROM users WHERE id IN ({', '.join('?' * len(o['students']))})",
            tuple(o["students"]),
        )
    }
    assert not usernames & set(response.text.split('"'))
    (test,) = body["tests"]
    assert test["template_id"] == o["template"]["id"] and test["practice"] is False
    rows = {r["name"]: r for r in test["students"]}
    assert rows["Ana Torres"]["attempts"] == 1 and rows["Ana Torres"]["grade"] is not None
    assert rows["Bruno Díaz"]["attempts"] == 0 and rows["Bruno Díaz"]["grade"] is None
    assert test["taking"] == 2 and test["submitted"] == 1


def test_spec006_ob_an_observer_sees_the_manual_changes_never_who(repo, client):
    """US13-AS3, FR-088: a grade changed by hand appears with when, before, after and why — and
    never the teacher who changed it."""
    institution = f"I. E. Urabá {uuid.uuid4().hex[:6]}"
    o = _olympiad(repo, client, institution)
    queue = client.get(
        f"/api/teacher/exam-templates/{o['template']['id']}/open-answers",
        headers=o["teacher_headers"],
    ).json()
    reason = "La mesa aceptó la respuesta equivalente."
    graded = client.put(
        f"/api/teacher/open-answers/{queue[0]['id']}/grade",
        headers=o["teacher_headers"],
        json={"grade": {"correct": True}, "reason": reason},
    )
    assert graded.status_code == 200, graded.text
    observer = _observer(repo, client, institution)

    (change,) = _summary(client, observer).json()["changes"]

    assert change["student"] == "Ana Torres" and change["reason"] == reason
    assert change["grade_before"] == {"correct": False}
    assert change["grade_after"] == {"correct": True}
    assert change["template_id"] == o["template"]["id"]
    assert "changed_by" not in change and "teacher" not in change


def test_spec006_ob_an_observer_sees_nothing_of_another_institution(repo, client):
    """US13-AS4, FR-086: students, tests and changes of another institution are not there."""
    o = _olympiad(repo, client, f"I. E. Necoclí {uuid.uuid4().hex[:6]}")
    observer = _observer(repo, client, f"I. E. Turbo {uuid.uuid4().hex[:6]}")

    body = _summary(client, observer).json()

    assert body["groups"] == [] and body["students"] == []
    assert body["tests"] == [] and body["changes"] == []
    assert o["template"]["id"] not in [t["template_id"] for t in body["tests"]]


def test_spec006_ob_an_observer_changes_nothing(repo, client):
    """US13-AS5, FR-085: every teacher route is 403 for an observer — reading and writing; the view
    is 403 for a teacher and a student; an admin cannot give an observer a group."""
    institution = f"I. E. Apartadó {uuid.uuid4().hex[:6]}"
    o = _olympiad(repo, client, institution)
    observer = _observer(repo, client, institution)
    headers = observer["headers"]

    assert client.get("/api/teacher/dashboard", headers=headers).status_code == 403
    assert (
        client.get(
            f"/api/teacher/exam-templates/{o['template']['id']}/results", headers=headers
        ).status_code
        == 403
    )
    assert client.get("/api/teacher/export/xlsx", headers=headers).status_code == 403
    created = client.post(
        "/api/teacher/groups", headers=headers, json={"name": "Grupo del observador"}
    )
    assert created.status_code == 403
    assert _summary(client, {"headers": o["teacher_headers"]}).status_code == 403
    student_headers = headers_for(repo, o["students"][0])
    assert _summary(client, {"headers": student_headers}).status_code == 403

    batch = client.post(
        f"/api/admin/teachers/{observer['user_id']}/groups/batch",
        headers=_admin(repo),
        json={"institutions": [institution], "grades": [6], "dry_run": False},
    )
    assert batch.json()["rows"][0]["result"] == "error"


def test_spec006_ob_what_the_admin_is_refused(repo, client):
    """FR-085: no institution or a bad username is 400; only the admin creates one (403)."""
    admin_headers = _admin(repo)
    assert (
        client.post(
            "/api/admin/observers",
            headers=admin_headers,
            json={"username": "obs_sin_inst", "institution": "   "},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/admin/observers",
            headers=admin_headers,
            json={"username": "x", "institution": "I. E. Uno"},
        ).status_code
        == 400
    )
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    assert (
        client.post(
            "/api/admin/observers",
            headers=headers_for(repo, teacher),
            json={"username": "obs_por_docente", "institution": "I. E. Uno"},
        ).status_code
        == 403
    )

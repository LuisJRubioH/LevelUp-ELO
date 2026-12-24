"""Spec 008 delivery PD (FR-131, FR-132): the teacher reads the 10.° and 11.° route of a student
and of a group, on both engines.

Each test builds its own course walked as «Precálculo y cálculo» (`ROUTE_COURSES`, patched for
the test), as `test_spec008_rm_ruta_api.py` does: the route has five steps — the lesson C11.R0,
«sistemas numéricos» and «intervalos» in unit N1, the lesson of N3 and «continuidad».
"""

import pytest

from api import ruta
from tests.integration.conftest import (
    answer,
    enroll,
    headers_for,
    make_course,
    make_group,
    make_student,
    make_teacher,
    sql,
)

_REALES = "Números reales y desigualdades"
_LIMITES = "Límites y continuidad"


@pytest.fixture
def routed_course(repo, monkeypatch):
    """A course with 5 items of «intervalos», 2 of «sistemas numéricos», 2 of «continuidad» and 2
    of a topic off the map, walking the 11.° route."""
    course_id, items = make_course(repo, [_REALES, _LIMITES, "Otro tema"], items_per_topic=7)
    reales, limites = items[_REALES], items[_LIMITES]
    for item_id in reales[:5]:
        sql(repo, "UPDATE items SET subtopic = 'intervalos' WHERE id = ?", (item_id,))
    for item_id in reales[5:]:
        sql(repo, "UPDATE items SET subtopic = 'sistemas numéricos' WHERE id = ?", (item_id,))
    for item_id in limites[:2]:
        sql(repo, "UPDATE items SET subtopic = 'continuidad' WHERE id = ?", (item_id,))
    for item_id in limites[2:]:
        sql(repo, "UPDATE items SET retired_at = CURRENT_TIMESTAMP WHERE id = ?", (item_id,))
    monkeypatch.setitem(ruta.ROUTE_COURSES, course_id, "precalculo_calculo")
    return course_id, items


def _teacher_with_group(repo, course_id):
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    return teacher, make_group(repo, teacher, course_id)


def _student_in(repo, course_id, group):
    student = make_student(repo)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
    enroll(repo, student, course_id, group)
    return student


def _walk_two_steps(client, repo, student, course_id, items):
    """The student reads C11.R0 and completes «sistemas numéricos» with 4 of 5 right."""
    lesson = f"/api/student/lecciones/{course_id}/C11.R0/leida"
    assert client.post(lesson, headers=headers_for(repo, student)).status_code == 204
    sistemas = items[_REALES][5:]
    for n, correct in enumerate([True, True, False, True, True]):
        answer(repo, student, sistemas[n % 2], correct=correct)


def test_spec008_pd_the_teacher_reads_a_students_steps(repo, client, routed_course):
    """FR-131, US29-AS1: the teacher of the student's group reads each step's state and answers —
    the states the student's own map shows — and how many steps are done; another teacher, and a
    course without a route, are 404."""
    course_id, items = routed_course
    teacher, group = _teacher_with_group(repo, course_id)
    student = _student_in(repo, course_id, group)
    _walk_two_steps(client, repo, student, course_id, items)

    res = client.get(
        f"/api/teacher/student/{student}/route/{course_id}", headers=headers_for(repo, teacher)
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["done"] == 2 and body["total"] == 5
    states = [s["state"] for s in body["steps"]]
    assert states == ["completed", "completed", "current", "available", "blocked"]
    assert body["steps"][1]["title"] == "Sistemas numéricos"
    assert (body["steps"][1]["answers"], body["steps"][1]["correct"]) == (5, 4)
    assert "objective" not in body["steps"][0]

    own = client.get(f"/api/student/map/{course_id}", headers=headers_for(repo, student))
    assert [s["state"] for s in own.json()["route"]] == states

    other, _ = _teacher_with_group(repo, course_id)
    url = f"/api/teacher/student/{student}/route/{course_id}"
    assert client.get(url, headers=headers_for(repo, other)).status_code == 404

    plain, _ = make_course(repo, ["Otro tema"], items_per_topic=2)
    res = client.get(
        f"/api/teacher/student/{student}/route/{plain}", headers=headers_for(repo, teacher)
    )
    assert res.status_code == 404


def test_spec008_pd_the_teacher_reads_a_groups_steps(repo, client, routed_course):
    """FR-132, US29-AS2: for the teacher's group, each student's steps done and the step they are
    on, and per step how many of the group did it and are on it; another teacher's group and a
    group whose course has no route are 404."""
    course_id, items = routed_course
    teacher, group = _teacher_with_group(repo, course_id)
    ahead = _student_in(repo, course_id, group)
    starting = _student_in(repo, course_id, group)
    _walk_two_steps(client, repo, ahead, course_id, items)

    res = client.get(f"/api/teacher/groups/{group}/route", headers=headers_for(repo, teacher))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["course_id"] == course_id and body["total"] == 5
    by_student = {s["user_id"]: s for s in body["students"]}
    assert set(by_student) == {ahead, starting}
    assert by_student[ahead]["done"] == 2 and by_student[ahead]["current"] == "Intervalos"
    assert by_student[starting]["done"] == 0
    assert by_student[starting]["current"] == body["steps"][0]["title"]
    assert [(s["completed"], s["current"]) for s in body["steps"]] == [
        (1, 1),
        (1, 0),
        (0, 1),
        (0, 0),
        (0, 0),
    ]

    other, _ = _teacher_with_group(repo, course_id)
    url = f"/api/teacher/groups/{group}/route"
    assert client.get(url, headers=headers_for(repo, other)).status_code == 404

    plain, _ = make_course(repo, ["Otro tema"], items_per_topic=2)
    plain_group = make_group(repo, teacher, plain)
    res = client.get(f"/api/teacher/groups/{plain_group}/route", headers=headers_for(repo, teacher))
    assert res.status_code == 404


def test_spec008_pd_an_empty_group_still_names_its_steps(repo, client, routed_course):
    """FR-132: a group with no student yet lists the course's steps, none done."""
    course_id, _ = routed_course
    teacher, group = _teacher_with_group(repo, course_id)
    res = client.get(f"/api/teacher/groups/{group}/route", headers=headers_for(repo, teacher))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["students"] == [] and body["total"] == 5
    assert {(s["completed"], s["current"]) for s in body["steps"]} == {(0, 0)}

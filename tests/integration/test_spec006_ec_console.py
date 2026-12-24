"""Spec 006 delivery EC (FR-133 … FR-135): what the class rehearsal of 2026-12-23 asked of the
teacher console, on both engines — «attention» names the student stuck on a step of the 10.° and
11.° route and the one with no answer, each with its reason; the group's steps mark who is stuck;
each row carries the time of the last answer.

The course walks the 11.° route as in `test_spec008_pd_teacher_route.py`: the lesson C11.R0, then
«sistemas numéricos» and «intervalos» in unit N1.
"""

import re

import pytest

from api import ruta
from src.domain.elo.console import STUCK_ANSWERS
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
    course_id, items = make_course(repo, [_REALES, _LIMITES], items_per_topic=7)
    reales = items[_REALES]
    for item_id in reales[:5]:
        sql(repo, "UPDATE items SET subtopic = 'intervalos' WHERE id = ?", (item_id,))
    for item_id in reales[5:]:
        sql(repo, "UPDATE items SET subtopic = 'sistemas numéricos' WHERE id = ?", (item_id,))
    for item_id in items[_LIMITES][:2]:
        sql(repo, "UPDATE items SET subtopic = 'continuidad' WHERE id = ?", (item_id,))
    for item_id in items[_LIMITES][2:]:
        sql(repo, "UPDATE items SET retired_at = CURRENT_TIMESTAMP WHERE id = ?", (item_id,))
    monkeypatch.setitem(ruta.ROUTE_COURSES, course_id, "precalculo_calculo")
    return course_id, items


def _class(repo, course_id):
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, course_id)
    students = []
    for _ in range(3):
        student = make_student(repo)
        sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
        enroll(repo, student, course_id, group)
        students.append(student)
    return teacher, group, students


def _read_lesson(client, repo, student, course_id):
    url = f"/api/student/lecciones/{course_id}/C11.R0/leida"
    assert client.post(url, headers=headers_for(repo, student)).status_code == 204


def _get_stuck(client, repo, student, course_id, items):
    """«Sistemas numéricos» answered STUCK_ANSWERS times, one in three right: never 70 %, never 4
    right in 5 in a row — the step is still the student's."""
    _read_lesson(client, repo, student, course_id)
    sistemas = items[_REALES][5:]
    for n in range(STUCK_ANSWERS):
        answer(repo, student, sistemas[n % 2], correct=n % 3 == 2)


def _complete_a_step(client, repo, student, course_id, items):
    _read_lesson(client, repo, student, course_id)
    sistemas = items[_REALES][5:]
    for n, correct in enumerate([True, True, False, True, True]):
        answer(repo, student, sistemas[n % 2], correct=correct)


def test_spec006_ec_attention_names_the_stuck_and_the_inactive(repo, client, routed_course):
    """FR-133, FR-134, US24-AS1: on the dashboard, the student stuck on a practice step is flagged
    with the step's title, the one with no answer as inactive; the one who completed a step is not
    flagged. The same in the group's own figures."""
    course_id, items = routed_course
    teacher, group, (stuck, idle, moving) = _class(repo, course_id)
    _get_stuck(client, repo, stuck, course_id, items)
    _complete_a_step(client, repo, moving, course_id, items)

    res = client.get("/api/teacher/dashboard?days=all", headers=headers_for(repo, teacher))
    assert res.status_code == 200, res.text
    summary = res.json()["summary"]
    assert set(summary["attention"]) == {stuck, idle}
    assert summary["attention_reasons"][str(stuck)] == {
        "reason": "stuck",
        "step": "Sistemas numéricos",
    }
    assert summary["attention_reasons"][str(idle)] == {"reason": "inactive", "step": None}
    assert set(summary["groups"][str(group)]["attention"]) == {stuck, idle}


def test_spec006_ec_the_groups_steps_mark_who_is_stuck(repo, client, routed_course):
    """FR-133, US24-AS2: the group's steps mark the student stuck on the step they are on, and no
    one else."""
    course_id, items = routed_course
    teacher, group, (stuck, idle, moving) = _class(repo, course_id)
    _get_stuck(client, repo, stuck, course_id, items)
    _complete_a_step(client, repo, moving, course_id, items)

    res = client.get(f"/api/teacher/groups/{group}/route", headers=headers_for(repo, teacher))
    assert res.status_code == 200, res.text
    by_student = {s["user_id"]: s for s in res.json()["students"]}
    assert by_student[stuck]["stuck"] is True
    assert by_student[stuck]["current"] == "Sistemas numéricos"
    assert by_student[idle]["stuck"] is False and by_student[moving]["stuck"] is False


def test_spec006_ec_each_row_carries_the_time_of_the_last_answer(repo, client, routed_course):
    """FR-135, US24-AS3: a student who answered carries the time of the last answer as UTC with
    its zone; one who never answered carries none."""
    course_id, items = routed_course
    teacher, _, (answered, idle, _) = _class(repo, course_id)
    _complete_a_step(client, repo, answered, course_id, items)

    res = client.get("/api/teacher/dashboard?days=7", headers=headers_for(repo, teacher))
    rows = {row["user_id"]: row for row in res.json()["students"]}
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", rows[answered]["last_answer_at"])
    assert rows[answered]["last_answer_at"][:10] == rows[answered]["last_activity"]
    assert rows[idle]["last_answer_at"] is None

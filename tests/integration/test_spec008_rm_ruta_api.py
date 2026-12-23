"""Spec 008 delivery RM (FR-094, FR-095): the 10.° and 11.° route reaches the map, on both engines.

Each test builds its own course, walked as «Precálculo y cálculo» (`ROUTE_COURSES`, patched for
the test), whose items carry subtopics of the 11.° map: the map carries the route in the map's
order, answers complete a step, and practice of a step serves its subtopic.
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
    rating_of,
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


def _route(client, repo, user, course_id):
    res = client.get(f"/api/student/map/{course_id}", headers=headers_for(repo, user))
    assert res.status_code == 200, res.text
    return res.json()["route"]


def test_spec008_rm_the_map_carries_the_route(repo, client, routed_course):
    """FR-094, US21-AS1, US21-AS4: the steps the course has live items of, in the map's order and
    by unit, with the entry lessons of its topics and no map id shown; the first is current, the
    first of each unit open and the rest locked (FR-117); a course without a route carries none."""
    course_id, _ = routed_course
    student = make_student(repo)
    enroll(repo, student, course_id)
    route = _route(client, repo, student, course_id)

    assert [(s["kind"], s["subtopic"], s["unit"]) for s in route] == [
        ("lesson", "", "N1"),
        ("subtopic", "sistemas numéricos", "N1"),
        ("subtopic", "intervalos", "N1"),
        ("lesson", "", "N3"),
        ("subtopic", "continuidad", "N3"),
    ]
    assert [s["state"] for s in route] == ["current", "blocked", "blocked", "available", "blocked"]
    assert route[0]["lesson"]["id"] == "C11.R0" and route[0]["lesson"]["kind"] == "lesson"
    assert route[2]["title"] == "Intervalos" and route[2]["item_count"] == 5
    assert route[2]["prerequisites"] == ["Sistemas numéricos"]
    assert route[2]["unit_title"] == "Números reales y desigualdades"
    assert "C11." not in route[2]["objective"] and "DBA" not in route[2]["objective"]

    # the topic nodes stay: they are the optional practice by topic
    assert {
        n["topic"]
        for n in client.get(
            f"/api/student/map/{course_id}", headers=headers_for(repo, student)
        ).json()["nodes"]
    } == {_REALES, _LIMITES, "Otro tema"}

    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    make_group(repo, teacher, course_id)
    preview = _route(client, repo, teacher, course_id)
    assert len(preview) == 5 and {s["state"] for s in preview} == {"available"}

    plain, _ = make_course(repo, [_REALES], items_per_topic=2)
    enroll(repo, student, plain)
    assert _route(client, repo, student, plain) == []


def test_spec008_rm_answers_complete_a_step(repo, client, routed_course):
    """FR-094, US21-AS2: 5 valid answers with 70 % right complete a subtopic step; fewer leave it
    as it was; answers never complete the entry lesson before it."""
    course_id, items = routed_course
    student = make_student(repo)
    enroll(repo, student, course_id)
    sistemas = items[_REALES][5:]

    answer(repo, student, sistemas[0], correct=True)
    route = _route(client, repo, student, course_id)
    assert [s["state"] for s in route[:3]] == ["current", "blocked", "blocked"]
    assert route[1]["answers"] == 1 and route[1]["correct"] == 1

    for n, correct in enumerate([True, True, False, True]):
        answer(repo, student, sistemas[n % 2], correct=correct)
    route = _route(client, repo, student, course_id)
    assert route[1]["answers"] == 5 and route[1]["correct"] == 4
    assert [s["state"] for s in route[:3]] == ["current", "completed", "available"]


def test_spec008_rm_a_lesson_marked_read_completes_its_step(repo, client, routed_course):
    """FR-097, US21-AS5: the student marks an entry lesson read — its step is done and the next
    step is current; twice is the same; a teacher's preview and a student not enrolled store
    nothing; a lesson the course has no topic of is 404."""
    course_id, _ = routed_course
    student = make_student(repo)
    enroll(repo, student, course_id)
    url = f"/api/student/lecciones/{course_id}/C11.R0/leida"
    for _ in range(2):
        res = client.post(url, headers=headers_for(repo, student))
        assert res.status_code == 204, res.text
    route = _route(client, repo, student, course_id)
    assert [s["state"] for s in route[:2]] == ["completed", "current"]
    assert route[3]["state"] == "available"  # the other lesson is not read: first of its unit

    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    make_group(repo, teacher, course_id)
    assert client.post(url, headers=headers_for(repo, teacher)).status_code == 403
    assert client.post(url, headers=headers_for(repo, make_student(repo))).status_code == 403

    plain, _ = make_course(repo, ["Otro tema"], items_per_topic=2)
    enroll(repo, student, plain)
    other = f"/api/student/lecciones/{plain}/C11.R0/leida"
    assert client.post(other, headers=headers_for(repo, student)).status_code == 404


def test_spec008_rm_practice_narrows_to_a_subtopic(repo, client, routed_course):
    """FR-095, US21-AS3: practice of a step serves only its subtopic; the answer moves the
    topic's rating as before. The step must be open (FR-117): its unit's lesson is read first."""
    course_id, items = routed_course
    student = make_student(repo)
    enroll(repo, student, course_id)
    lesson = f"/api/student/lecciones/{course_id}/C11.R0/leida"
    assert client.post(lesson, headers=headers_for(repo, student)).status_code == 204
    sistemas = set(items[_REALES][5:])
    served = set()
    for _ in range(8):
        res = client.post(
            "/api/student/next-question",
            headers=headers_for(repo, student),
            json={"course_id": course_id, "topic": _REALES, "subtopic": "sistemas numéricos"},
        )
        assert res.status_code == 200, res.text
        served.add(res.json()["item"]["id"])
    assert served <= sistemas and served

    before = rating_of(repo, student, course_id, _REALES)
    answer(repo, student, next(iter(sistemas)), correct=True)
    assert rating_of(repo, student, course_id, _REALES) != before

    # a subtopic the topic has no live item of leaves the topic's pool
    res = client.post(
        "/api/student/next-question",
        headers=headers_for(repo, student),
        json={"course_id": course_id, "topic": _REALES, "subtopic": "inecuaciones"},
    )
    assert res.json()["item"]["id"] in set(items[_REALES])


def test_spec008_eu_a_locked_step_is_refused(repo, client, routed_course):
    """FR-118, US24-AS3: practice of a locked subtopic and a locked entry lesson are 403 for the
    student; once the step before it is done the same request is served; a teacher's preview
    opens every lesson."""
    course_id, items = routed_course
    student = make_student(repo)
    enroll(repo, student, course_id)
    practise = {"course_id": course_id, "topic": _REALES, "subtopic": "sistemas numéricos"}
    res = client.post(
        "/api/student/next-question", headers=headers_for(repo, student), json=practise
    )
    assert res.status_code == 403 and "anterior" in res.json()["detail"]

    lesson = f"/api/student/lecciones/{course_id}/C11.R0"
    assert client.get(lesson, headers=headers_for(repo, student)).status_code == 200
    assert client.post(lesson + "/leida", headers=headers_for(repo, student)).status_code == 204
    res = client.post(
        "/api/student/next-question", headers=headers_for(repo, student), json=practise
    )
    assert res.status_code == 200, res.text

    # a lesson after a subtopic of its unit: «La derivada», then «Aplicaciones»
    deriv, by_topic = make_course(
        repo, ["La derivada", "Aplicaciones de la derivada"], items_per_topic=2
    )
    for topic, subtopic in (
        ("La derivada", "tasa media e instantánea"),
        ("Aplicaciones de la derivada", "crecimiento y concavidad"),
    ):
        for item_id in by_topic[topic]:
            sql(repo, "UPDATE items SET subtopic = ? WHERE id = ?", (subtopic, item_id))
    ruta.ROUTE_COURSES[deriv] = "precalculo_calculo"
    try:
        enroll(repo, student, deriv)
        locked = f"/api/student/lecciones/{deriv}/C11.P0"
        assert client.get(locked, headers=headers_for(repo, student)).status_code == 403
        assert client.post(locked + "/leida", headers=headers_for(repo, student)).status_code == 403
        teacher = make_teacher(repo)
        sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
        make_group(repo, teacher, deriv)
        assert client.get(locked, headers=headers_for(repo, teacher)).status_code == 200
    finally:
        ruta.ROUTE_COURSES.pop(deriv, None)


def test_spec008_ve_four_right_in_a_row_complete_a_step(repo, client, routed_course):
    """FR-128, US27-AS1: five wrong answers, then three right, leave the step open; the fourth
    right in five in a row completes it and opens the next, though 4 of 9 is under 70 %."""
    course_id, items = routed_course
    student = make_student(repo)
    enroll(repo, student, course_id)
    lesson = f"/api/student/lecciones/{course_id}/C11.R0/leida"
    assert client.post(lesson, headers=headers_for(repo, student)).status_code == 204
    sistemas = items[_REALES][5:]

    for n in range(5):
        answer(repo, student, sistemas[n % 2], correct=False)
    for n in range(3):
        answer(repo, student, sistemas[n % 2], correct=True)
    route = _route(client, repo, student, course_id)
    assert route[1]["state"] == "current" and route[1]["answers"] == 8

    answer(repo, student, sistemas[1], correct=True)
    route = _route(client, repo, student, course_id)
    assert route[1]["answers"] == 9 and route[1]["correct"] == 4
    assert [s["state"] for s in route[1:3]] == ["completed", "current"]


def test_spec008_ve_a_step_does_not_serve_its_last_answers_again(repo, client, routed_course):
    """FR-129, US27-AS2: once every item of a step was answered right in the session, practice of
    the step serves none of the last three it answered, and never the same item twice in a row."""
    course_id, items = routed_course
    student = make_student(repo)
    enroll(repo, student, course_id)
    lesson = f"/api/student/lecciones/{course_id}/C11.R0/leida"
    assert client.post(lesson, headers=headers_for(repo, student)).status_code == 204
    for item_id in items[_REALES][5:] * 3:  # «sistemas numéricos» done: «intervalos» opens
        answer(repo, student, item_id, correct=True)
    intervalos = items[_REALES][:5]
    for item_id in intervalos:
        answer(repo, student, item_id, correct=True)

    answered = list(intervalos)
    for _ in range(6):
        res = client.post(
            "/api/student/next-question",
            headers=headers_for(repo, student),
            json={
                "course_id": course_id,
                "topic": _REALES,
                "subtopic": "intervalos",
                "session_correct_ids": intervalos,
            },
        )
        assert res.status_code == 200, res.text
        served = res.json()["item"]["id"]
        assert served in intervalos and served not in answered[-3:]
        answer(repo, student, served, correct=True)
        answered.append(served)

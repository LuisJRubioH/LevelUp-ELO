"""Spec 008 delivery FC (FR-086 … FR-088): the content cards reach the student, on both engines.

Each test builds its own course whose items carry a mapped (topic, subtopic), so nothing depends
on the committed bank's draw: the map lists the topic's cards, the card opens for whoever may
open the map, and a practice item of that subtopic names its card.
"""

from tests.integration.conftest import (
    enroll,
    headers_for,
    make_course,
    make_group,
    make_student,
    make_teacher,
    sql,
)

_TOPIC, _SUBTOPIC = "Funciones", "exponencial y logarítmica"


def _course_with_the_subtopic(repo):
    course_id, items = make_course(repo, [_TOPIC, "Otro tema"], items_per_topic=2)
    sql(repo, "UPDATE items SET subtopic = ? WHERE id = ?", (_SUBTOPIC, items[_TOPIC][0]))
    return course_id, items


def test_spec008_fc_the_map_lists_a_topics_fichas(repo, client):
    """FR-086, US19-AS1: the topic's node names the card of a subtopic the course has live items
    of; a topic with none names none."""
    course_id, _ = _course_with_the_subtopic(repo)
    student = make_student(repo)
    enroll(repo, student, course_id)
    res = client.get(f"/api/student/map/{course_id}", headers=headers_for(repo, student))
    assert res.status_code == 200, res.text
    fichas = {n["topic"]: n["fichas"] for n in res.json()["nodes"]}
    # the topic's entry lesson (FR-091) goes first, then its cards
    assert fichas[_TOPIC] == [
        {
            "id": "C11.F0",
            "title": "Máquinas de entrada y salida",
            "subtopic": "",
            "kind": "lesson",
        },
        {
            "id": "C11.F5",
            "title": "Exponencial y logarítmica",
            "subtopic": _SUBTOPIC,
            "kind": "ficha",
        },
    ]
    assert fichas["Otro tema"] == []


def test_spec008_fc_a_ficha_opens_for_who_may_open_the_map(repo, client):
    """FR-087, US19-AS2: an enrolled student and the course's teacher read it, with no catalogue
    tag; a student not enrolled gets 403; a card the course has no item of, 404."""
    course_id, items = _course_with_the_subtopic(repo)
    student = make_student(repo)
    enroll(repo, student, course_id)
    url = f"/api/student/fichas/{course_id}/C11.F5"

    res = client.get(url, headers=headers_for(repo, student))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["course_id"] == course_id and body["subtopic"] == _SUBTOPIC
    assert body["idea"] and body["example"] and body["error"]["quote"]
    assert "porcentaje_compuesto_como_lineal" not in res.text

    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    make_group(repo, teacher, course_id)
    assert client.get(url, headers=headers_for(repo, teacher)).status_code == 200

    outsider = make_student(repo)
    assert client.get(url, headers=headers_for(repo, outsider)).status_code == 403

    other = f"/api/student/fichas/{course_id}/C11.L1"
    assert client.get(other, headers=headers_for(repo, student)).status_code == 404
    sql(repo, "UPDATE items SET retired_at = CURRENT_TIMESTAMP WHERE id = ?", (items[_TOPIC][0],))
    assert client.get(url, headers=headers_for(repo, student)).status_code == 404


def test_spec008_fc_a_practice_item_names_its_ficha(repo, client):
    """FR-088, US19-AS3: an item of the subtopic carries its card; another item carries none."""
    course_id, items = _course_with_the_subtopic(repo)
    student = make_student(repo)
    enroll(repo, student, course_id)
    seen = {}
    for _ in range(12):
        res = client.post(
            "/api/student/next-question",
            headers=headers_for(repo, student),
            json={"course_id": course_id, "topic": _TOPIC},
        )
        assert res.status_code == 200, res.text
        item = res.json()["item"]
        seen[item["id"]] = item["ficha"]
        if len(seen) == 2:
            break
    with_card, without = items[_TOPIC]
    assert seen[with_card] == {
        "id": "C11.F5",
        "title": "Exponencial y logarítmica",
        "subtopic": _SUBTOPIC,
        "kind": "ficha",
    }
    assert seen.get(without, None) is None


# ── Spec 008 delivery LE (FR-091, FR-092): the entry lessons without a rating ─────────────

_LESSON_TOPIC = "Límites y continuidad"


def test_spec008_le_the_map_lists_a_topics_lesson_first(repo, client):
    """FR-091, US20-AS1: a topic the course has live items of names its entry lesson first; a
    topic with none names none."""
    course_id, items = make_course(repo, [_LESSON_TOPIC, _TOPIC], items_per_topic=2)
    sql(repo, "UPDATE items SET subtopic = ? WHERE id = ?", (_SUBTOPIC, items[_TOPIC][0]))
    student = make_student(repo)
    enroll(repo, student, course_id)
    res = client.get(f"/api/student/map/{course_id}", headers=headers_for(repo, student))
    assert res.status_code == 200, res.text
    fichas = {n["topic"]: n["fichas"] for n in res.json()["nodes"]}
    assert fichas[_LESSON_TOPIC] == [
        {
            "id": "C11.L0",
            "title": "Exploración de lo infinitesimal",
            "subtopic": "",
            "kind": "lesson",
        }
    ]
    assert [f["kind"] for f in fichas[_TOPIC]] == ["lesson", "ficha"]


def test_spec008_le_a_lesson_opens_for_who_may_open_the_map(repo, client):
    """FR-092, US20-AS2: an enrolled student reads its sections, with no catalogue tag; a student
    not enrolled gets 403; a lesson whose topic the course has no live item of, 404."""
    course_id, items = make_course(repo, [_LESSON_TOPIC], items_per_topic=2)
    student = make_student(repo)
    enroll(repo, student, course_id)
    url = f"/api/student/lecciones/{course_id}/C11.L0"

    res = client.get(url, headers=headers_for(repo, student))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["course_id"] == course_id and body["topic"] == _LESSON_TOPIC
    assert len(body["sections"]) >= 4 and body["intro"]
    assert any(b["kind"] == "table" for s in body["sections"] for b in s["blocks"])
    assert "sucesion_muy_pequeno_es_cero" not in res.text

    outsider = make_student(repo)
    assert client.get(url, headers=headers_for(repo, outsider)).status_code == 403
    other = f"/api/student/lecciones/{course_id}/C11.R0"
    assert client.get(other, headers=headers_for(repo, student)).status_code == 404
    assert (
        client.get(
            f"/api/student/lecciones/{course_id}/C11.F5", headers=headers_for(repo, student)
        ).status_code
        == 404
    )


def test_spec008_vf_a_lesson_carries_its_three_opening_questions(repo, client):
    """FR-178: the lesson comes with its three opening questions, each with its options, the
    position of the right one and the reason; they are not rated, so the screen checks them."""
    course_id, _items = make_course(repo, [_LESSON_TOPIC], items_per_topic=2)
    student = make_student(repo)
    enroll(repo, student, course_id)
    res = client.get(
        f"/api/student/lecciones/{course_id}/C11.L0", headers=headers_for(repo, student)
    )
    assert res.status_code == 200, res.text
    warmup = res.json()["warmup"]
    assert len(warmup) == 3
    for q in warmup:
        assert set(q) == {"stem", "options", "answer", "why"}
        assert 0 <= q["answer"] < len(q["options"])

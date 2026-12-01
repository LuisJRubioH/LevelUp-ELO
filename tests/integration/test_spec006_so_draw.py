"""
Spec 006 delivery SO (US10; FR-074 … FR-077): each attempt draws its own test. Both engines.

A template with `draw_count` N is a bank: an attempt takes N items, one per difficulty band, and
one open question of each kind, what the student has not seen first; a resume keeps the draw, and
the submission and the photos answer only what was drawn.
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

DIFFICULTIES = [600, 700, 800, 1300, 1400, 1500]  # two bands of three
OPEN = [
    {"kind": "short", "statement": "¿Cuánto es 10 ÷ 4?", "accepted_answers": ["5/2"]},
    {"kind": "procedure", "statement": "Demuestra que 2a + 2b es par.", "reference_solution": "x"},
    {"kind": "short", "statement": "¿Cuánto es 9 ÷ 3?", "accepted_answers": ["3"]},
    {
        "kind": "procedure",
        "statement": "Demuestra que 3a + 3b es múltiplo de 3.",
        "reference_solution": "y",
    },
]


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "white").save(buffer, format="PNG")
    return buffer.getvalue()


def _class(repo, client, **rules):
    course, items = make_course(repo, ["so_a"], items_per_topic=len(DIFFICULTIES))
    item_ids = items["so_a"]
    for item_id, difficulty in zip(item_ids, DIFFICULTIES):
        sql(repo, "UPDATE items SET difficulty = ? WHERE id = ?", (difficulty, item_id))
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
            "item_ids": item_ids,
            "open_questions": OPEN,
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
        "items": item_ids,
        "teacher_headers": teacher_headers,
        "headers": headers_for(repo, student),
    }


def _start(client, c):
    return client.post(
        "/api/student/exam/start",
        headers=c["headers"],
        json={"course_id": c["course"], "template_id": c["template"]["id"]},
    )


def _submit(client, c, exam, open_answers=()):
    return client.post(
        "/api/student/exam/submit",
        headers=c["headers"],
        json={
            "session_id": exam["session_id"],
            "answers": [{"item_id": i["id"], "selected_option": "A"} for i in exam["items"]],
            "open_answers": list(open_answers),
        },
    )


def test_spec006_so_an_attempt_draws_one_item_per_band_and_one_open_question_per_kind(repo, client):
    """US10-AS1, FR-074, FR-075, FR-076: two items, one easy and one hard; one short answer and
    one procedure; the list says two questions."""
    c = _class(repo, client, max_attempts=2, draw_count=2)

    listed = client.get(
        f"/api/student/exam/templates?course_id={c['course']}", headers=c["headers"]
    ).json()
    assert listed[0]["n_questions"] == 2
    exam = _start(client, c).json()

    drawn = [i["id"] for i in exam["items"]]
    assert len(drawn) == 2 and exam["n_questions"] == 2
    assert {drawn[0], drawn[1]} & set(c["items"][:3])
    assert {drawn[0], drawn[1]} & set(c["items"][3:])
    assert sorted(q["kind"] for q in exam["open_questions"]) == ["procedure", "short"]


def test_spec006_so_the_next_attempt_draws_what_was_not_seen(repo, client):
    """US10-AS2, FR-076: the second attempt's items and open questions are new to the student."""
    c = _class(repo, client, max_attempts=2, draw_count=2)
    first = _start(client, c).json()
    assert _submit(client, c, first).status_code == 200

    second = _start(client, c).json()

    assert not {i["id"] for i in first["items"]} & {i["id"] for i in second["items"]}
    assert not {q["id"] for q in first["open_questions"]} & {
        q["id"] for q in second["open_questions"]
    }


def test_spec006_so_a_resume_keeps_the_draw_and_answers_only_it(repo, client):
    """US10-AS3, FR-076: a resume gets the same items and open questions; an answer or a photo
    for an open question the attempt did not draw is refused."""
    c = _class(repo, client, draw_count=2)
    exam = _start(client, c).json()
    again = _start(client, c).json()

    assert again["session_id"] == exam["session_id"]
    assert [i["id"] for i in again["items"]] == [i["id"] for i in exam["items"]]
    assert {q["id"] for q in again["open_questions"]} == {q["id"] for q in exam["open_questions"]}

    drawn = {q["id"] for q in exam["open_questions"]}
    template_questions = {q["id"]: q["kind"] for q in c["template"]["open_questions"]}
    other_short = next(i for i, k in template_questions.items() if k == "short" and i not in drawn)
    other_proc = next(
        i for i, k in template_questions.items() if k == "procedure" and i not in drawn
    )
    photo = client.post(
        "/api/student/exam/open-photo",
        headers=c["headers"],
        data={"session_id": exam["session_id"], "question_id": str(other_proc)},
        files={"file": ("hoja.png", _png(), "image/png")},
    )
    assert photo.status_code == 400
    refused = _submit(client, c, exam, [{"question_id": other_short, "text": "3"}])
    assert refused.status_code == 400

    short = next(q["id"] for q in exam["open_questions"] if q["kind"] == "short")
    accepted = _submit(client, c, exam, [{"question_id": short, "text": "5/2"}])
    assert accepted.status_code == 200, accepted.text
    assert len(accepted.json()["open_results"]) == 1


def test_spec006_so_without_a_draw_every_item_and_open_question(repo, client):
    """FR-074: `draw_count` 0, the default, keeps the template whole."""
    c = _class(repo, client)
    exam = _start(client, c).json()

    assert len(exam["items"]) == len(DIFFICULTIES)
    assert len(exam["open_questions"]) == len(OPEN)


def test_spec006_so_the_draw_is_a_rule_of_the_template(repo, client):
    """FR-077: not larger than the bank (422), locked once started (409), carried by a
    duplicate."""
    c = _class(repo, client, draw_count=2)
    path = f"/api/teacher/exam-templates/{c['template']['id']}"
    assert c["template"]["draw_count"] == 2

    too_large = client.patch(path, headers=c["teacher_headers"], json={"draw_count": 7})
    assert too_large.status_code == 422
    assert (
        client.patch(path, headers=c["teacher_headers"], json={"draw_count": 3}).status_code == 200
    )

    _start(client, c)
    assert (
        client.patch(path, headers=c["teacher_headers"], json={"draw_count": 2}).status_code == 409
    )
    copy = client.post(f"{path}/duplicate", headers=c["teacher_headers"]).json()
    assert copy["draw_count"] == 3

    created = client.post(
        "/api/teacher/exam-templates",
        headers=c["teacher_headers"],
        json={
            "course_id": c["course"],
            "title": "Demasiado",
            "item_ids": c["items"][:2],
            "draw_count": 3,
        },
    )
    assert created.status_code == 422

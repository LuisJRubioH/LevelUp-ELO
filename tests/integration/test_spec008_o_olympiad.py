"""
Spec 008 delivery O (US7; FR-037, FR-038): the olympiad courses on both engines.

The bank sync creates «Olimpiada 6.°» … «Olimpiada 11.°» in the Semillero block; a semillero
student of grade g finds and practises «Olimpiada g.°» — its copies of the Semillero and Colegio
items — and its rating is the olympiad course's own, apart from the courses the items came from.
"""

from tests.integration.conftest import (
    enroll,
    headers_for,
    make_student,
    rating_of,
    sql,
)


def test_spec008_o_the_sync_creates_one_course_per_grade(repo):
    """FR-037: six courses, block Semillero, named «Olimpiada <g>.°», each with its copies."""
    courses = {c["id"]: c for c in repo.get_courses()}
    for grade in ("6", "7", "8", "9", "10", "11"):
        course = courses[f"olimpiada_{grade}"]
        assert course["name"] == f"Olimpiada {grade}.°"
        assert course["block"] == "Semillero"
        items = repo.get_items_from_db(course_id=f"olimpiada_{grade}")
        assert items and all(i["id"].startswith(f"OLI{grade}-") for i in items)


def test_spec008_o_a_semillero_student_of_the_grade_finds_and_practises_it(repo, client):
    """US7-AS1, FR-037: grade 8 lists «Olimpiada 8.°» and practises its copies; grade 9 does not
    list it."""
    student = make_student(repo, "semillero", "8")
    listed = client.get("/api/student/courses", headers=headers_for(repo, student)).json()
    assert "olimpiada_8" in {c["id"] for c in listed}
    other = make_student(repo, "semillero", "9")
    listed = client.get("/api/student/courses", headers=headers_for(repo, other)).json()
    assert "olimpiada_8" not in {c["id"] for c in listed}

    enroll(repo, student, "olimpiada_8")
    practice = client.post(
        "/api/student/next-question",
        headers=headers_for(repo, student),
        json={"course_id": "olimpiada_8"},
    )
    assert practice.status_code == 200, practice.text
    assert practice.json()["item"]["id"].startswith("OLI8-")


def test_spec008_o_an_olympiad_answer_moves_the_olympiad_rating_only(repo, client):
    """US7-AS2, FR-038: a copy is the olympiad course's item — answering it rates the olympiad
    course's topic and leaves the source course's rating untouched (ratings are per course and
    topic, spec 001)."""
    student = make_student(repo, "semillero", "8")
    enroll(repo, student, "olimpiada_8")
    enroll(repo, student, "algebra_semillero_8")
    copy = next(
        i
        for i in repo.get_items_from_db(course_id="olimpiada_8")
        if i["id"].startswith("OLI8-as_8_")
    )
    source_id = copy["id"][len("OLI8-") :]
    source_course = sql(repo, "SELECT course_id FROM items WHERE id = ?", (source_id,))[0][0]
    assert source_course == "algebra_semillero_8"

    answered = client.post(
        "/api/student/answer",
        headers=headers_for(repo, student),
        json={
            "item_id": copy["id"],
            "selected_option": copy["correct_option"],
            "time_taken": 20,
            "course_id": "olimpiada_8",
        },
    )
    assert answered.status_code == 200, answered.text

    assert rating_of(repo, student, "olimpiada_8", copy["topic"]) is not None
    assert rating_of(repo, student, "algebra_semillero_8", copy["topic"]) is None

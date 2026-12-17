"""
Spec 003 delivery OL (US9; FR-066): an olympiad course shows the Colegio lesson route with the
same progress as Álgebra básica — a lesson done from one is done in the other. Access is still
the opened course's: a student not enrolled in it is refused, nothing stored. Both engines.
"""

from tests.integration.conftest import (
    enroll,
    headers_for,
    make_group,
    make_student,
    make_teacher,
    sql,
)

OLYMPIAD = "olimpiada_8"
COLEGIO = "algebra_basica"
WELCOME = "PREALG-N1-B01-BIENVENIDA"
TRIGGER = "PREALG-N1-B02-PREGUNTA-DETONADORA"
NOT_ENROLLED = "No estás inscrito en esta materia."


def _complete_welcome(client, headers, course):
    return client.post(
        f"/api/student/lessons/{course}/{WELCOME}/events",
        headers=headers,
        json={"event": "node_completed"},
    )


def _path_nodes(client, headers, course):
    nodes = client.get(f"/api/student/map/{course}", headers=headers).json()["nodes"]
    return {n["node_id"]: n["state"] for n in nodes if n.get("node_id")}


def test_spec003_ol_the_olympiad_map_shows_the_colegio_route(repo, client):
    """US9-AS1, FR-066: the map of «Olimpiada 8.°» lists the route's nodes, as Álgebra básica's
    does, beside its practice topics."""
    student = make_student(repo, "semillero", "8")
    enroll(repo, student, OLYMPIAD)
    headers = headers_for(repo, student)

    olympiad_map = client.get(f"/api/student/map/{OLYMPIAD}", headers=headers)

    assert olympiad_map.status_code == 200, olympiad_map.text
    nodes = olympiad_map.json()["nodes"]
    assert WELCOME in {n.get("node_id") for n in nodes}
    assert any(n.get("topic") and not n.get("node_id") for n in nodes)  # its practice topics


def test_spec003_ol_progress_is_shared_both_ways(repo, client):
    """US9-AS2, FR-066: a lesson completed and an answer given from the olympiad course are
    Álgebra básica's progress, and what was done in Álgebra básica shows in the olympiad map."""
    student = make_student(repo, "semillero", "8")
    enroll(repo, student, OLYMPIAD)
    enroll(repo, student, COLEGIO)
    headers = headers_for(repo, student)

    done = _complete_welcome(client, headers, OLYMPIAD)
    assert done.status_code == 200 and done.json()["state"] == "completed", done.text
    assert done.json()["course_id"] == OLYMPIAD
    answered = client.post(
        f"/api/student/lessons/{OLYMPIAD}/{TRIGGER}/interactions",
        headers=headers,
        json={"interaction_id": "PREALG-N1-B02-Q01", "selected_option": "yes"},
    )
    assert answered.status_code == 200, answered.text

    stored = sql(
        repo, "SELECT DISTINCT course_id FROM lesson_progress WHERE user_id = ?", (student,)
    )
    assert [r[0] for r in stored] == [COLEGIO]
    answers = sql(
        repo, "SELECT DISTINCT course_id FROM lesson_interactions WHERE user_id = ?", (student,)
    )
    assert [r[0] for r in answers] == [COLEGIO]
    assert _path_nodes(client, headers, COLEGIO)[WELCOME] == "completed"
    assert _path_nodes(client, headers, OLYMPIAD)[WELCOME] == "completed"
    trigger = client.get(f"/api/student/lessons/{COLEGIO}/{TRIGGER}", headers=headers).json()
    assert trigger["progress"]["responses"], "the answer given from the olympiad is there"


def test_spec003_ol_only_a_student_of_the_opened_course_walks_it(repo, client):
    """FR-066 (spec 003 FR-010): access is the opened course's — a student enrolled only in
    Álgebra básica is refused in the olympiad course, nothing stored."""
    student = make_student(repo, "colegio")
    enroll(repo, student, COLEGIO)
    headers = headers_for(repo, student)

    refused = _complete_welcome(client, headers, OLYMPIAD)

    assert refused.status_code == 403
    assert refused.json()["detail"] == NOT_ENROLLED
    stored = sql(repo, "SELECT COUNT(*) FROM lesson_progress WHERE user_id = ?", (student,))
    assert stored[0][0] == 0


def test_spec003_ol_a_course_without_the_route_has_no_lessons(repo, client):
    """FR-066: only Álgebra básica and the olympiad courses have the route."""
    student = make_student(repo, "semillero", "8")
    enroll(repo, student, "algebra_semillero_8")
    headers = headers_for(repo, student)

    lesson = client.get(f"/api/student/lessons/algebra_semillero_8/{WELCOME}", headers=headers)

    assert lesson.status_code == 404


def test_spec003_ol_the_teacher_reads_the_same_path(repo, client):
    """FR-066 (spec 003 FR-042): the teacher's view of the student's path in the olympiad course
    is the shared progress."""
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, OLYMPIAD)
    student = make_student(repo, "semillero", "8")
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
    enroll(repo, student, OLYMPIAD, group)
    assert _complete_welcome(client, headers_for(repo, student), OLYMPIAD).status_code == 200

    path = client.get(
        f"/api/teacher/student/{student}/path/{OLYMPIAD}", headers=headers_for(repo, teacher)
    )

    assert path.status_code == 200, path.text
    states = {n["node_id"]: n["state"] for n in path.json()["nodes"]}
    assert states[WELCOME] == "completed"

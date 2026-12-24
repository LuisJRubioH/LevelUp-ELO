"""Spec 001 delivery GA (FR-028x): a teacher adds the students of one of their groups to another
of their groups — the same class in a second subject — without invitations, on both engines."""

from tests.integration.conftest import (
    enroll,
    headers_for,
    make_course,
    make_group,
    make_student,
    make_teacher,
    sql,
)


def _teacher(repo):
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    return teacher


def _student_in(repo, course_id, group, **level):
    student = make_student(repo, **level)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
    enroll(repo, student, course_id, group)
    return student


def test_spec001_ga_the_students_of_a_group_join_another_and_keep_the_first(repo, client):
    """FR-028x, US12-AS1: each student of the first group is enrolled in the second group's course
    with that group and stays in the first; a second time, they are already members."""
    trig, _ = make_course(repo, ["T"])
    calc, _ = make_course(repo, ["C"])
    teacher = _teacher(repo)
    first, second = make_group(repo, teacher, trig), make_group(repo, teacher, calc)
    one, two = _student_in(repo, trig, first), _student_in(repo, trig, first)
    headers = headers_for(repo, teacher)

    res = client.post(f"/api/teacher/groups/{second}/members/from/{first}", headers=headers)
    assert res.status_code == 200, res.text
    assert res.json() == {"added": 2, "already": 0, "skipped": 0}

    links = {(l["user_id"], l["group_id"]) for l in repo.get_teacher_student_links(teacher)}
    assert {(one, first), (one, second), (two, first), (two, second)} <= links
    enrolled = {e["id"] for e in repo.get_user_enrollments(one)}
    assert {trig, calc} <= enrolled

    again = client.post(f"/api/teacher/groups/{second}/members/from/{first}", headers=headers)
    assert again.json() == {"added": 0, "already": 2, "skipped": 0}


def test_spec001_ga_only_the_teachers_own_groups(repo, client):
    """FR-028x, US12-AS2: another teacher's group, as source or target, is 404 and enrols no one; a
    target without a course is 404."""
    trig, _ = make_course(repo, ["T"])
    calc, _ = make_course(repo, ["C"])
    teacher, other = _teacher(repo), _teacher(repo)
    mine, theirs = make_group(repo, teacher, trig), make_group(repo, other, calc)
    no_course = make_group(repo, teacher)
    student = _student_in(repo, trig, mine)
    headers = headers_for(repo, teacher)

    for url in (
        f"/api/teacher/groups/{theirs}/members/from/{mine}",
        f"/api/teacher/groups/{mine}/members/from/{theirs}",
        f"/api/teacher/groups/{no_course}/members/from/{mine}",
    ):
        assert client.post(url, headers=headers).status_code == 404
    assert calc not in {e["id"] for e in repo.get_user_enrollments(student)}

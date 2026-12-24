"""Spec 004 delivery TR (FR-097): a teacher gives one of their own students a temporary password,
on both engines."""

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


def test_spec004_tr_a_teacher_resets_their_students_password(repo, client):
    """FR-097, US11-AS1: the temporary password works and must be changed, every earlier session
    ends, and the reset is recorded with the teacher as actor, without the password."""
    course, _ = make_course(repo, ["T"])
    teacher = _teacher(repo)
    group = make_group(repo, teacher, course)
    student = make_student(repo)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (group, student))
    enroll(repo, student, course, group)
    before = sql(repo, "SELECT security_version FROM users WHERE id = ?", (student,))[0][0] or 0

    res = client.post(
        f"/api/teacher/student/{student}/reset-password", headers=headers_for(repo, teacher)
    )
    assert res.status_code == 200, res.text
    temporary = res.json()["temporary_password"]
    assert repo.verify_user_password(student, temporary)
    row = sql(
        repo, "SELECT must_change_password, security_version FROM users WHERE id = ?", (student,)
    )[0]
    assert row[0] == 1 and row[1] == before + 1
    audit = sql(
        repo,
        "SELECT actor_id, action FROM audit_account_events WHERE user_id = ?"
        " AND action = 'password_reset'",
        (student,),
    )
    assert audit == [(teacher, "password_reset")]


def test_spec004_tr_only_the_teachers_own_students(repo, client):
    """FR-097, US11-AS2: a student of another teacher, and a teacher's account, are 404 and keep
    their password."""
    course, _ = make_course(repo, ["T"])
    teacher, other = _teacher(repo), _teacher(repo)
    theirs = make_group(repo, other, course)
    student = make_student(repo)
    sql(repo, "UPDATE users SET group_id = ? WHERE id = ?", (theirs, student))
    enroll(repo, student, course, theirs)
    headers = headers_for(repo, teacher)

    for target in (student, other):
        res = client.post(f"/api/teacher/student/{target}/reset-password", headers=headers)
        assert res.status_code == 404
    assert repo.verify_user_password(student, "password123")
    assert repo.verify_user_password(other, "password123")

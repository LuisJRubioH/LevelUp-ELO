"""Spec 010 U1b: the course and enrolment methods behave the same on both engines (R1)."""

from tests.integration.univ_schema_helpers import _bootstrap_env, database  # noqa: F401

NOW, LATER = "2027-01-10 10:00:00", "2027-01-11 10:00:00"


def test_course_code_and_enrolment(database):
    # `build()` closes the PostgreSQL pool; the methods need it open.
    repo = database.repository_class() if database.engine == "postgres" else database.build()
    course = repo.univ_create_course(7, "A1", "Curso", "2027-1", "ABCD2345", NOW)
    assert course is not None
    assert repo.univ_create_course(7, "A1", "Curso", "2027-1", "WXYZ2345", NOW) is None
    assert repo.univ_create_course(8, "B1", "Curso", "2027-1", "ABCD2345", NOW) is None
    assert repo.univ_course_exists(7, "A1", "2027-1")
    assert not repo.univ_course_exists(8, "B1", "2027-1")
    other = repo.univ_create_course(8, "B1", "Curso", "2027-1", "MNPQ2345", NOW)
    assert not repo.univ_set_invite_code(other, 8, "ABCD2345")
    assert not repo.univ_set_invite_code(course, 8, "HJKM2345")
    assert repo.univ_get_teacher_course(course, 8) is None
    assert [c["id"] for c in repo.univ_get_teacher_courses(7)] == [course]

    assert repo.univ_redeem_code("ABCD2345", 30, "Ana", "111", NOW)["id"] == course
    assert repo.univ_redeem_code("ABCD2345", 30, "Ana", "999", LATER)["id"] == course
    assert [r["student_code"] for r in repo.univ_get_roster(course)] == ["111"]
    assert repo.univ_set_student_code(course, 30, "112")
    assert repo.univ_remove_student(course, 30, LATER)
    assert not repo.univ_remove_student(course, 30, LATER)
    assert not repo.univ_set_student_code(course, 30, "113")
    assert repo.univ_get_roster(course) == [] == repo.univ_get_student_courses(30)
    assert repo.univ_redeem_code("ABCD2345", 30, "Ana B.", "222", LATER)["id"] == course
    (entry,) = repo.univ_get_roster(course)
    assert (entry["display_name"], entry["student_code"]) == ("Ana B.", "222")
    assert str(entry["enrolled_at"])[:19] == NOW
    repo.univ_refresh_display_name(30, None)
    assert repo.univ_get_roster(course)[0]["display_name"] is None

    repo.univ_revoke_invite_code(course, 7, LATER)
    assert repo.univ_redeem_code("ABCD2345", 31, "Luis", "1", LATER) is None
    assert repo.univ_set_invite_code(course, 7, "RSTU2345")
    assert repo.univ_redeem_code("RSTU2345", 31, "Luis", "1", LATER)["id"] == course
    assert repo.univ_get_own_user(999999) is None

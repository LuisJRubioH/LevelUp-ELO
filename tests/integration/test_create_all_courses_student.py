"""
scripts/create_all_courses_student.py on both engines: it creates a test student who signs in
and is enrolled in every Colegio and Semillero course (olympiads included); run again it changes
the password and adds no duplicate enrolment; it refuses a username that is not a student.
"""

import os
import sys
import uuid
from pathlib import Path

from tests.integration.conftest import is_postgres

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import create_all_courses_student as tool  # noqa: E402

PASSWORD = "estudiante-123"


def _run(repo, monkeypatch, username, password=PASSWORD, extra=()) -> int:
    monkeypatch.setenv("STUDENT_PASSWORD", password)
    if is_postgres(repo):
        monkeypatch.setenv("MIGRATION_DATABASE_URL", os.environ["POSTGRES_TEST_DATABASE_URL"])
        monkeypatch.setenv("DATABASE_SSLMODE", "disable")
        return tool.main(["--username", username, *extra])
    return tool.main(["--sqlite", repo.db_name, "--username", username, *extra])


def _user_id(repo, username) -> int:
    return repo.login_user(username, PASSWORD)[0]


def test_creates_a_student_enrolled_in_every_school_and_semillero_course(repo, monkeypatch):
    username = f"todo_{uuid.uuid4().hex[:10]}"
    assert _run(repo, monkeypatch, username) == 0
    user = repo.login_user(username, PASSWORD)
    assert user is not None and user[2] == "student"
    expected = {c["id"] for c in repo.get_courses() if c["block"] in ("Colegio", "Semillero")}
    enrolled = {e["id"] for e in repo.get_user_enrollments(user[0])}
    assert expected and enrolled == expected


def test_running_again_changes_the_password_and_keeps_the_enrolments(repo, monkeypatch):
    username = f"todo_{uuid.uuid4().hex[:10]}"
    assert _run(repo, monkeypatch, username) == 0
    before = len(repo.get_user_enrollments(_user_id(repo, username)))
    assert _run(repo, monkeypatch, username, password="otra-clave-456") == 0
    assert repo.login_user(username, PASSWORD) is None
    user = repo.login_user(username, "otra-clave-456")
    assert len(repo.get_user_enrollments(user[0])) == before


def test_a_non_student_is_refused(repo, monkeypatch):
    teacher = f"teacher_{uuid.uuid4().hex[:10]}"
    ok, msg = repo.register_user(teacher, "clave-docente-1", role="teacher")
    assert ok, msg
    assert _run(repo, monkeypatch, teacher) == 1
    assert repo.login_user(teacher, "clave-docente-1") is not None

"""Spec 006 delivery LT (US22; FR-124 … FR-127): the exam load rehearsal, end to end on both
engines. `prepare` builds the rehearsal through the API alone — a teacher, one group per
institution with the grade's olympiad course, the invented students imported as the form will be,
a test assigned — and `run` has them take it: sign in, list, start, save each answer, resume after
a drop, upload the procedure's photo and submit. The local mode runs both on its own server."""

import asyncio
import subprocess
import sys
import uuid
from datetime import date, timedelta
from pathlib import Path

import httpx
import pytest

from tests.integration.conftest import sql

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import load_test_exam as lt  # noqa: E402


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _admin(repo) -> tuple[str, str]:
    """An admin of the rehearsal's own: CI's integration job sets no ADMIN_PASSWORD."""
    username, password = f"lt_admin_{uuid.uuid4().hex[:8]}", "lt-admin-password-1"
    ok, message = repo.register_user(username, password, "teacher")
    assert ok, message
    sql(repo, "UPDATE users SET role = 'admin', approved = 1 WHERE username = ?", (username,))
    return username, password


def _prepare(repo, client, students=6):
    admin_user, admin_password = _admin(repo)
    return lt.prepare(
        client,
        admin_user=admin_user,
        admin_password=admin_password,
        students=students,
        institutions=2,
        grade=8,
        items=8,
        draw=4,
        minutes=30,
        days=2,
        poll_seconds=0.05,
    )


def _asgi_clients():
    from api.main import app

    transport = httpx.ASGITransport(app=app)
    return lambda: httpx.AsyncClient(transport=transport, base_url="https://spec001.local")


def test_spec006_lt_prepare_builds_the_rehearsal_through_the_api(repo, client):
    """FR-124: a teacher (their temporary password already changed), one group per institution
    with grade 8 and «Olimpiada 8.°», the invented students imported into them as semillero of
    grade 8 with access ending in two days, and a test of eight items drawing four, with a short
    and a procedure question, assigned to both groups. The plan holds only invented credentials."""
    plan = _prepare(repo, client)

    assert plan["course_id"] == "olimpiada_8" and len(plan["students"]) == 6
    assert all(s["username"] == s["password"] for s in plan["students"])
    groups = sql(
        repo,
        "SELECT g.id, g.institution, g.grade, g.course_id FROM groups g JOIN users u "
        "ON u.id = g.teacher_id WHERE u.username = ?",
        (plan["teacher"]["username"],),
    )
    assert sorted(r[1] for r in groups) == plan["institutions"]
    assert {(r[2], r[3]) for r in groups} == {(8, "olimpiada_8")}
    students = sql(
        repo,
        "SELECT username, education_level, grade, group_id, access_until FROM users "
        "WHERE username IN (" + ",".join("?" * 6) + ")",
        tuple(s["username"] for s in plan["students"]),
    )
    assert len(students) == 6
    assert {(r[1], str(r[2])) for r in students} == {("semillero", "8")}
    assert {r[3] for r in students} == {r[0] for r in groups}
    assert {str(r[4])[:10] for r in students} == {(date.today() + timedelta(days=2)).isoformat()}
    template = client.get(
        "/api/teacher/exam-templates",
        headers={"Authorization": "Bearer " + _token(client, plan["teacher"])},
    ).json()
    mine = next(t for t in template if t["id"] == plan["template_id"])
    assert len(mine["item_ids"]) == 8 and mine["draw_count"] == 4 and mine["assigned"]
    assert sorted(q["kind"] for q in mine["open_questions"]) == ["procedure", "short"]


def _token(client, account):
    response = client.post("/api/auth/login", json=account)
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_spec006_lt_the_students_take_the_test_and_the_report_passes(repo, client):
    """US22-AS1, FR-125, FR-126: every invented student signs in, finds the test, starts it,
    saves each of their four answers, drops halfway and resumes the same session, saves the short
    answer, uploads the photo and submits; the report counts each step and passes, and the
    database holds one submission and one photo per student."""
    plan = _prepare(repo, client)
    settings = lt.RunSettings(ramp=0, think=(0, 0), resume_share=1.0, photo_kb=5, seed=3)

    summary = asyncio.run(lt.run(_asgi_clients(), plan, settings))

    assert summary["passed"], (summary["failures"], summary["outcomes"])
    assert summary["submitted"] == 6
    assert summary["outcomes"]["resumed_and_submitted"] == 6
    steps = summary["steps"]
    assert {k: steps[k]["ok"] for k in ("pending", "start", "resume", "save", "photo", "submit")} == {
        "pending": 6, "start": 6, "resume": 6, "save": 24, "photo": 6, "submit": 6,
    }  # fmt: skip
    assert steps["login"]["ok"] == 12  # each student signed in again after the drop
    assert (
        sql(
            repo,
            "SELECT COUNT(*) FROM exam_sessions WHERE exam_template_id = ?",
            (plan["template_id"],),
        )[0][0]
        == 6
    )
    photos = sql(
        repo,
        "SELECT COUNT(*) FROM exam_open_answers WHERE template_id = ? AND file_hash IS NOT NULL",
        (plan["template_id"],),
    )
    assert photos[0][0] == 6


def test_spec006_lt_the_local_mode_runs_on_its_own_server():
    """FR-127: `local` starts this checkout's server on a throwaway database, prepares and runs
    the rehearsal against it, prints the report and stops the server; exit 0 when it passes."""
    done = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "load_test_exam.py"),
            "local",
            "--students",
            "3",
            "--institutions",
            "1",
            "--items",
            "6",
            "--draw",
            "3",
            "--ramp",
            "0",
            "--think",
            "0",
            "--photo-kb",
            "5",
        ],  # fmt: skip
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-2000:]
    assert "Estudiantes: 3 · enviaron: 3" in done.stdout
    assert "Veredicto: APROBADO" in done.stdout

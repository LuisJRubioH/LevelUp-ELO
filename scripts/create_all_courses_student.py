"""Create (or refresh) a test student enrolled in every school and semillero course.

For the owner to walk the app as a student in every course at once: Colegio (Trigonometría,
Precálculo y cálculo, Estadística 10.° y 11.°, Saber 11, …) and Semillero (every subject and
olympiad of every grade). The account is a seeded test user (`is_test_user = 1`), so analytics and
rankings that leave test users out leave it out too.

Usage (run from the repository root, after `pip install -r requirements-api.txt`):

    # SQLite (local development; start the API once first so the courses are synced)
    python scripts/create_all_courses_student.py --sqlite data/elo_database.db

    # PostgreSQL: asks for the database URL with a hidden prompt (never typed into a command, so
    # it stays out of the shell history), then for the password twice
    python scripts/create_all_courses_student.py

Options: `--username` (default `estudiante_todo`), `--blocks Colegio Semillero Concursos
Universidad` (default Colegio Semillero), `--generate-password` (prints a random password once
instead of asking for one).

Without a terminal, the URL comes from MIGRATION_DATABASE_URL (or DATABASE_URL) and the password
from STUDENT_PASSWORD. The URL is never printed or logged. The script never builds a repository (so
it runs no migration). In one transaction it creates the student, or sets the password of the
student that already has that username, and enrols them in each course of the chosen blocks they
are not enrolled in yet; an enrolment that exists is left as it is. Run it again after new courses
reach the database to enrol in those too. It refuses a username that belongs to a non-student.
"""

from __future__ import annotations

import argparse
import getpass
import os
import secrets
import sqlite3
import string
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.infrastructure.security.hashing_service import HashingService  # noqa: E402

DEFAULT_USERNAME = "estudiante_todo"
DEFAULT_DISPLAY_NAME = "Estudiante de prueba (todos los cursos)"
DEFAULT_BLOCKS = ("Colegio", "Semillero")
ALL_BLOCKS = ("Colegio", "Semillero", "Concursos", "Universidad")
MIN_LENGTH = 8


def read_password(generate: bool, env=os.environ, prompt=getpass.getpass) -> tuple[str, bool]:
    """The password and whether it was generated (then it must be shown once)."""
    if generate:
        alphabet = string.ascii_letters + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(14)), True
    password = env.get("STUDENT_PASSWORD")
    if password is None:
        password = prompt("Password for the student: ")
        if prompt("Repeat it: ") != password:
            raise ValueError("the two entries differ")
    if len(password) < MIN_LENGTH or password.strip() != password:
        raise ValueError(f"use at least {MIN_LENGTH} characters, without surrounding spaces")
    return password, False


def database_url(env=os.environ, prompt=getpass.getpass, interactive=None) -> str | None:
    """The PostgreSQL URL from the environment or, in a terminal, from a hidden prompt."""
    url = env.get("MIGRATION_DATABASE_URL") or env.get("DATABASE_URL")
    if url:
        return url
    if interactive is None:
        interactive = sys.stdin.isatty()
    return (prompt("PostgreSQL URL (hidden): ").strip() or None) if interactive else None


def connection_error(exc: Exception, url: str | None) -> str:
    """The reason a connection failed, without the URL or its password."""
    message = str(exc).strip()
    if "invalid dsn" in message:
        return "the URL is not a valid PostgreSQL URL (postgresql://user:password@host:port/db)"
    if url:
        password = url.split("://", 1)[-1].rpartition("@")[0].partition(":")[2]
        for secret in (url, password):
            if secret:
                message = message.replace(secret, "***")
    return message


def seed_student(conn, p: str, username: str, password_hash: str, blocks) -> dict:
    """Create or refresh the student and enrol them; one transaction. `p` is the placeholder.

    Returns {"created": bool, "courses": [(id, name, block)], "new_enrolments": int}. Raises
    ValueError (nothing changed) when the username belongs to a user who is not a student.
    """
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT id, role FROM users WHERE username = {p}", (username,))
        row = cur.fetchone()
        if row and row[1] != "student":
            raise ValueError(f"the user '{username}' exists with role '{row[1]}', not student")
        if row:
            user_id, created = row[0], False
            cur.execute(
                f"UPDATE users SET password_hash = {p}, active = 1, approved = 1,"
                f" is_test_user = 1, must_change_password = 0 WHERE id = {p}",
                (password_hash, user_id),
            )
        else:
            created = True
            insert = (
                "INSERT INTO users (username, password_hash, role, approved, rating_deviation,"
                " education_level, display_name, is_test_user)"
                f" VALUES ({p}, {p}, 'student', 1, 350.0, 'colegio', {p}, 1)"
            )
            params = (username, password_hash, DEFAULT_DISPLAY_NAME)
            if p == "%s":
                cur.execute(insert + " RETURNING id", params)
                user_id = cur.fetchone()[0]
            else:
                cur.execute(insert, params)
                user_id = cur.lastrowid
        marks = ", ".join([p] * len(blocks))
        cur.execute(
            f"SELECT id, name, block FROM courses WHERE block IN ({marks})" " ORDER BY block, name",
            tuple(blocks),
        )
        courses = [tuple(r) for r in cur.fetchall()]
        cur.execute(f"SELECT course_id FROM enrollments WHERE user_id = {p}", (user_id,))
        enrolled = {r[0] for r in cur.fetchall()}
        missing = [c[0] for c in courses if c[0] not in enrolled]
        for course_id in missing:
            cur.execute(
                f"INSERT INTO enrollments (user_id, course_id) VALUES ({p}, {p})",
                (user_id, course_id),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return {"created": created, "courses": courses, "new_enrolments": len(missing)}


def _connect(args, url):
    if args.sqlite:
        if not os.path.exists(args.sqlite):
            raise FileNotFoundError(f"{args.sqlite} does not exist: start the API once first")
        return sqlite3.connect(args.sqlite), "?"
    import psycopg2

    sslmode = os.environ.get("DATABASE_SSLMODE", "require")
    return psycopg2.connect(url, sslmode=sslmode, connect_timeout=15), "%s"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--username", default=DEFAULT_USERNAME)
    ap.add_argument("--sqlite", help="path of a local SQLite database instead of PostgreSQL")
    ap.add_argument("--blocks", nargs="+", choices=ALL_BLOCKS, default=list(DEFAULT_BLOCKS))
    ap.add_argument("--generate-password", action="store_true")
    args = ap.parse_args(argv)

    url = None if args.sqlite else database_url()
    if not args.sqlite and not url:
        print(
            "ERROR: no database URL. Run it in a terminal, set MIGRATION_DATABASE_URL, "
            "or pass --sqlite PATH. Nothing changed.",
            file=sys.stderr,
        )
        return 2
    try:
        password, generated = read_password(args.generate_password)
    except ValueError as exc:
        print(f"ERROR: {exc}. Nothing changed.", file=sys.stderr)
        return 2
    password_hash = HashingService().hash_password(password)

    try:
        conn, placeholder = _connect(args, url)
    except Exception as exc:
        print(f"ERROR: cannot connect: {connection_error(exc, url)}. Nothing changed.")
        return 1
    try:
        result = seed_student(conn, placeholder, args.username, password_hash, args.blocks)
    except ValueError as exc:
        print(f"ERROR: {exc}. Nothing changed.", file=sys.stderr)
        return 1
    finally:
        conn.close()

    print(("Created" if result["created"] else "Updated") + f" student '{args.username}'.")
    if generated:
        print(f"Password (shown only now): {password}")
    print(
        f"Enrolled in {len(result['courses'])} courses"
        f" ({result['new_enrolments']} new) of {', '.join(args.blocks)}:"
    )
    for _course_id, name, block in result["courses"]:
        print(f"  [{block}] {name}")
    if not result["courses"]:
        print("  none: the database has no course of those blocks yet (start the API once).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

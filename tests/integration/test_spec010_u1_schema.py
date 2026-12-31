"""
Spec 010 FR-001, SC-004, SC-009 (task T008) and decision D16 (task T068): migration 22 creates the
twelve `univ_` tables, complete, on both engines, and nothing else.
"""

import json
import pathlib
import sqlite3
import subprocess
import sys

import psycopg2
import pytest

from src.infrastructure.persistence.schema_version import SCHEMA_VERSION
from tests.integration.statement_recorder import record_statements
from tests.integration.univ_schema_helpers import (  # noqa: F401 (fixtures)
    UNIV_STEP,
    _bootstrap_env,
    database,
    snapshot,
)

_ROOT = pathlib.Path(__file__).resolve().parents[2]
_REFUSED = (sqlite3.IntegrityError, psycopg2.IntegrityError)
_CATALOGUES = """
import json, sys
sys.path.insert(0, "scripts")
import db_sync_check as check
found = {}
for path, name in ((check.SQLITE_PATH, "SQLiteRepository"), (check.POSTGRES_PATH, "PostgresRepository")):
    catalogue = check.static_catalogue(path.read_text(encoding="utf-8"), name)
    found[name] = sorted(t for t in catalogue.tables if t.startswith("univ_"))
print(json.dumps(found))
"""

# Plan § Data Model: every column of the twelve tables.
COLUMNS = {
    "univ_courses": "id teacher_id code name term invite_code invite_revoked_at created_at",
    "univ_enrollments": "course_id user_id display_name student_code enrolled_at removed_at",
    "univ_units": "id course_id position title published created_at",
    "univ_topics": "id unit_id position title published created_at",
    "univ_resources": "id unit_id topic_id position kind title youtube_id url created_at",
    "univ_resource_views": "resource_id user_id seen_at",
    "univ_items": (
        "id course_id unit_id topic_id item_key position kind answer_type statement options"
        " fixed_order explanation source figure points retired_at created_at"
    ),
    "univ_item_keys": (
        "item_id correct_index expected_value tolerance_kind tolerance expected_unit unit_aliases"
    ),
    "univ_quizzes": (
        "id course_id unit_id title instructions time_limit_min max_attempts opens_at closes_at"
        " release_mode shuffle_items shuffle_options status closed_at created_at"
    ),
    "univ_quiz_items": "quiz_id item_id position points",
    "univ_submissions": (
        "id quiz_id user_id attempt_no status started_at deadline_at submitted_at item_order"
        " score_points max_points grade_tenths released_at released_by"
    ),
    "univ_responses": (
        "id user_id item_id context submission_id request_id selected_index numeric_text"
        " numeric_value unit_text is_correct points_awarded answered_at"
    ),
}
# (table, columns, unique): the indexes of the plan, primary keys apart.
INDEXES = {
    ("univ_courses", ("teacher_id", "code", "term"), True),
    ("univ_courses", ("invite_code",), True),
    ("univ_enrollments", ("user_id",), False),
    ("univ_enrollments", ("course_id", "student_code"), False),
    ("univ_units", ("course_id", "position"), False),
    ("univ_topics", ("unit_id", "position"), False),
    ("univ_resources", ("unit_id", "topic_id", "position"), False),
    ("univ_items", ("course_id", "item_key"), True),
    ("univ_items", ("unit_id", "topic_id", "kind", "position"), False),
    ("univ_quizzes", ("course_id", "status"), False),
    ("univ_submissions", ("quiz_id", "user_id", "attempt_no"), True),
    ("univ_responses", ("submission_id", "item_id"), True),
    ("univ_responses", ("user_id", "request_id"), True),
    ("univ_responses", ("user_id", "item_id", "answered_at"), False),
}


def _versions(database):
    return [r[0] for r in database.sql("SELECT version FROM schema_versions ORDER BY version")]


def _objects(database) -> set:
    """Every named object of the database: tables, indexes, views, sequences, triggers."""
    if database.engine == "sqlite":
        return {
            r[0]
            for r in database.sql("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'")
        }
    return {
        r[0]
        for r in database.sql(
            "SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace"
            " WHERE n.nspname = 'public'"
        )
    }


def _columns(database, table):
    if database.engine == "sqlite":
        return {r[1] for r in database.sql(f'PRAGMA table_info("{table}")')}
    return {
        r[0]
        for r in database.sql(
            "SELECT column_name FROM information_schema.columns"
            " WHERE table_schema = 'public' AND table_name = ?",
            (table,),
        )
    }


def _indexes(database) -> set:
    found = set()
    for table in COLUMNS:
        if database.engine == "sqlite":
            for _, name, unique, origin, *_ in database.sql(f'PRAGMA index_list("{table}")'):
                if origin == "c":  # made by CREATE INDEX
                    columns = tuple(r[2] for r in database.sql(f'PRAGMA index_info("{name}")'))
                    found.add((table, columns, bool(unique)))
            continue
        rows = database.sql(
            "SELECT i.indexrelid::regclass::text, i.indisunique, a.attname, k.n"
            " FROM pg_index i"
            " JOIN LATERAL unnest(i.indkey) WITH ORDINALITY AS k(attnum, n) ON TRUE"
            " JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = k.attnum"
            " WHERE i.indrelid = ?::regclass AND NOT i.indisprimary ORDER BY 1, 4",
            (table,),
        )
        by_name = {}
        for name, unique, column, _ in rows:
            by_name.setdefault((name, unique), []).append(column)
        found |= {(table, tuple(columns), unique) for (_, unique), columns in by_name.items()}
    return found


def test_spec010_every_table_has_the_columns_and_indexes_of_the_plan(database):
    database.build()

    assert {t for t in _objects(database) if t.startswith("univ_")} >= set(COLUMNS)
    for table, columns in COLUMNS.items():
        assert _columns(database, table) == set(columns.split()), table
    assert _indexes(database) == INDEXES


def test_spec010_a_start_at_version_21_creates_the_univ_tables_and_nothing_else(
    database, monkeypatch
):
    """SC-009, FR-001. Version 21 is Colegio's: its row stays as it was."""
    module = database.repository_class.__module__
    with monkeypatch.context() as patch:
        patch.setattr(f"{module}.SCHEMA_VERSION", 21)
        patch.setattr(database.repository_class, UNIV_STEP, lambda self, cursor: None)
        database.build()
    before_objects, before_tables = _objects(database), snapshot(database)
    row_21 = database.sql("SELECT version, applied_at FROM schema_versions")

    database.build()

    created = _objects(database) - before_objects
    assert created and all(n.startswith(("univ_", "idx_univ_")) for n in created), created
    after = snapshot(database)
    assert set(after) - set(before_tables) == set(COLUMNS)
    assert {t: v for t, v in after.items() if t in before_tables} == before_tables
    assert SCHEMA_VERSION == 22
    assert _versions(database) == [21, 22]
    assert database.sql("SELECT version, applied_at FROM schema_versions WHERE version = 21") == (
        row_21
    )


def test_spec010_a_second_start_at_version_22_issues_no_ddl(database, monkeypatch):
    database.build()
    recorded = record_statements(monkeypatch, database.repository_class)

    database.build()

    assert recorded.ddl() == []


def test_spec010_running_the_step_again_changes_nothing(database):
    """Idempotent: the whole migration runs again on a database without the version rows."""
    database.build()
    before = snapshot(database)
    database.sql("DELETE FROM schema_versions")

    database.build()

    assert snapshot(database) == before


def test_spec010_the_parity_check_sees_the_twelve_tables():
    """R-2: without reading `univ_schema.py` the check would pass having compared nothing. In
    another process: importing the script replaces `sys.stdout` on Windows."""
    proc = subprocess.run(
        [sys.executable, "-c", _CATALOGUES],
        cwd=_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stderr
    catalogues = json.loads(proc.stdout.strip().splitlines()[-1])

    assert set(catalogues) == {"SQLiteRepository", "PostgresRepository"}
    for name, tables in catalogues.items():
        assert set(tables) == set(COLUMNS), name


# ── D16 (T068): what the tables refuse ──────────────────────────────────────


def _insert(database, table, **values):
    database.sql(
        f"INSERT INTO {table} ({', '.join(values)}) VALUES ({', '.join('?' * len(values))})",
        tuple(values.values()),
    )


def _response(**changes):
    row = {
        "user_id": 1,
        "item_id": 1,
        "context": "practice",
        "selected_index": 0,
        "answered_at": "2027-01-06 12:00:00",
    }
    row.update(changes)
    return row


@pytest.fixture
def filled(database):
    """One course, unit, two items, a quiz and one attempt, for the CHECKs that need them."""
    database.build()
    _insert(
        database,
        "univ_courses",
        teacher_id=1,
        code="2092610",
        name="Electromagnetismo",
        term="2027-1",
        invite_code="ABCD2345",
    )
    _insert(database, "univ_units", course_id=1, position=1, title="Unidad 1")
    for key in ("a", "b"):
        _insert(
            database,
            "univ_items",
            course_id=1,
            unit_id=1,
            item_key=key,
            position=1,
            kind="exam",
            answer_type="choice",
            statement="s",
        )
    _insert(
        database,
        "univ_quizzes",
        course_id=1,
        title="Quiz",
        time_limit_min=30,
        max_attempts=1,
        opens_at="2027-01-06 00:00:00",
        closes_at="2027-01-07 00:00:00",
        release_mode="manual",
    )
    _insert(
        database,
        "univ_submissions",
        quiz_id=1,
        user_id=1,
        attempt_no=1,
        started_at="2027-01-06 12:00:00",
        deadline_at="2027-01-06 12:30:00",
        item_order="[]",
        max_points=1,
    )
    return database


def test_spec010_text_lengths(filled):
    _insert(filled, "univ_responses", **_response(numeric_text="1" * 200, unit_text="m" * 40))
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_responses", **_response(numeric_text="1" * 201))
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_responses", **_response(numeric_text="1", unit_text="m" * 41))


@pytest.mark.parametrize(
    "changes",
    [
        {"context": "quiz"},
        {"context": "practice", "submission_id": 1},
        {"selected_index": None},
        {"context": "other"},
    ],
    ids=["quiz-without-submission", "practice-with-one", "nothing-answered", "unknown-context"],
)
def test_spec010_a_response_that_makes_no_sense_is_refused(filled, changes):
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_responses", **_response(**changes))


def test_spec010_null_keys_never_collide_and_repeated_ones_do(filled):
    for _ in range(2):
        _insert(filled, "univ_responses", **_response())
    _insert(filled, "univ_responses", **_response(request_id="r1"))
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_responses", **_response(request_id="r1"))
    quiz = _response(context="quiz", submission_id=1)
    _insert(filled, "univ_responses", **quiz)
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_responses", **quiz)


def test_spec010_an_item_key_holds_exactly_one_answer(filled):
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_item_keys", item_id=1)
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_item_keys", item_id=1, correct_index=0, expected_value=1.5)
    _insert(filled, "univ_item_keys", item_id=1, correct_index=0)
    _insert(filled, "univ_item_keys", item_id=2, expected_value=1.5, tolerance_kind="abs")


def test_spec010_a_resource_needs_no_title_and_an_item_key_is_unique_in_its_course(filled):
    _insert(
        filled, "univ_resources", unit_id=1, position=1, kind="youtube", youtube_id="dQw4w9WgXcQ"
    )
    with pytest.raises(_REFUSED):
        _insert(
            filled,
            "univ_items",
            course_id=1,
            unit_id=1,
            item_key="a",
            position=2,
            kind="exam",
            answer_type="choice",
            statement="s",
        )


@pytest.mark.parametrize("kind", ["pdf", "link"])
def test_spec010_a_pdf_or_a_page_link_holds_its_https_address(filled, kind):
    url = "https://example.org/" + "a" * (2000 - len("https://example.org/"))
    _insert(filled, "univ_resources", unit_id=1, position=1, kind=kind, title="Notas", url=url)


@pytest.mark.parametrize(
    "columns",
    [
        {"kind": "youtube"},
        {"kind": "youtube", "youtube_id": "dQw4w9WgXcQ", "url": "https://example.org/a"},
        {"kind": "pdf"},
        {"kind": "link", "url": "https://example.org/a", "youtube_id": "dQw4w9WgXcQ"},
        {"kind": "link", "url": "http://example.org/a"},
        {"kind": "link", "url": "javascript:alert(1)"},
        {"kind": "pdf", "url": "https://example.org/" + "a" * 2000},
        {"kind": "file", "url": "https://example.org/a"},
    ],
    ids=[
        "video-without-id",
        "video-with-url",
        "pdf-without-url",
        "link-with-video-id",
        "not-https",
        "script-address",
        "too-long",
        "unknown-kind",
    ],
)
def test_spec010_a_resource_that_makes_no_sense_is_refused(filled, columns):
    with pytest.raises(_REFUSED):
        _insert(filled, "univ_resources", unit_id=1, position=1, **columns)

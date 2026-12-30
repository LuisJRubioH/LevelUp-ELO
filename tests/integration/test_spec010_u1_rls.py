"""
Spec 010 FR-002, SC-006 (task T009), PostgreSQL only: every `univ_` table has row-level security,
no policy and no privilege for the Data API's roles, and the same goes for its sequence. Also the
written rollback of migration 22 (task T066, `specs/010-universidad/rollback-22.sql`).
"""

import pathlib

import psycopg2
import pytest

from tests.integration.test_spec002_d1_startup import _throwaway_postgres
from tests.integration.univ_schema_helpers import _bootstrap_env, snapshot  # noqa: F401

_ROOT = pathlib.Path(__file__).resolve().parents[2]
_ROLLBACK = _ROOT / "specs/010-universidad/rollback-22.sql"
_ROLES = ("anon", "authenticated", "service_role")
_WITH_ID = "courses units topics resources items quizzes submissions responses".split()


@pytest.fixture
def postgres(monkeypatch, _bootstrap_env):
    """A new database where, as on Supabase, new objects are granted to the Data API's roles that
    exist — so a missing REVOKE shows."""
    for database in _throwaway_postgres(monkeypatch):
        for (role,) in database.sql(
            "SELECT rolname FROM pg_roles WHERE rolname IN ('anon','authenticated','service_role')"
        ):
            for kind in ("TABLES", "SEQUENCES"):
                database.sql(
                    f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON {kind} TO {role}"
                )
        yield database


def _univ_relations(database, kind):
    return database.sql(
        "SELECT c.relname, c.relrowsecurity FROM pg_class c"
        " JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE n.nspname = 'public' AND c.relkind = ? AND left(c.relname, 5) = 'univ_'",
        (kind,),
    )


def test_spec010_rls_is_on_and_there_is_no_policy(postgres):
    postgres.build()

    tables = _univ_relations(postgres, "r")

    assert len(tables) == 12
    assert all(rls for _, rls in tables)
    assert postgres.sql("SELECT 1 FROM pg_policies WHERE left(tablename, 5) = 'univ_'") == []


def test_spec010_the_data_api_roles_hold_nothing(postgres):
    postgres.build()

    granted = postgres.sql(
        "SELECT c.relname, r.rolname FROM pg_class c"
        " JOIN pg_namespace n ON n.oid = c.relnamespace"
        " CROSS JOIN LATERAL aclexplode(c.relacl) a"
        " JOIN pg_roles r ON r.oid = a.grantee"
        " WHERE n.nspname = 'public' AND left(c.relname, 5) = 'univ_'"
        " AND r.rolname IN ('anon','authenticated','service_role')"
    )

    assert granted == []
    assert {n for n, _ in _univ_relations(postgres, "S")} == {
        f"univ_{name}_id_seq" for name in _WITH_ID
    }


def _rollback(database):
    conn = psycopg2.connect(database.url, sslmode="disable")
    conn.autocommit = True
    try:
        with conn.cursor() as cursor:
            cursor.execute(_ROLLBACK.read_text(encoding="utf-8"))
    finally:
        conn.close()


def _versions(database):
    return [r[0] for r in database.sql("SELECT version FROM schema_versions ORDER BY version")]


def test_spec010_the_rollback_leaves_version_21_and_every_other_table(postgres):
    postgres.build()
    postgres.sql("INSERT INTO schema_versions (version) VALUES (21)")
    others = {t: v for t, v in snapshot(postgres).items() if not t.startswith("univ_")}
    row_21 = postgres.sql("SELECT version, applied_at FROM schema_versions WHERE version = 21")

    _rollback(postgres)

    assert snapshot(postgres) == others
    assert _versions(postgres) == [21]
    assert postgres.sql("SELECT version, applied_at FROM schema_versions") == row_21

    postgres.build()  # the corrected build migrates again
    assert _versions(postgres) == [21, 22]


@pytest.mark.parametrize(
    "spoil, reason",
    [
        ("INSERT INTO schema_versions (version) VALUES (23)", "no es la version mas alta"),
        ("DELETE FROM schema_versions", "no es la version mas alta"),
        (
            "INSERT INTO univ_courses (teacher_id, code, name, term, invite_code)"
            " VALUES (1, 'c', 'nombre', '2027-1', 'ABCD2345')",
            "tiene filas",
        ),
    ],
    ids=["a-later-version", "no-version", "rows-written"],
)
def test_spec010_the_rollback_refuses_and_changes_nothing(postgres, spoil, reason):
    postgres.build()
    postgres.sql(spoil)
    before, versions = snapshot(postgres), _versions(postgres)

    with pytest.raises(psycopg2.Error, match=reason):
        _rollback(postgres)

    assert snapshot(postgres) == before
    assert _versions(postgres) == versions

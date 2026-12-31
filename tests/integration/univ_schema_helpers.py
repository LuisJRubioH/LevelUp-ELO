"""Shared by the spec 010 schema tests: throwaway databases of each engine and what they hold."""

import os

import pytest

from tests.integration.test_spec002_d1_startup import _SQLite, _throwaway_postgres

UNIV_STEP = "_create_univ_tables"


@pytest.fixture
def _bootstrap_env(monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", os.environ.get("ADMIN_PASSWORD") or "u1-admin")
    monkeypatch.setenv("RUN_MIGRATIONS", "1")
    monkeypatch.setenv("ENVIRONMENT", "development")


@pytest.fixture(params=["sqlite", "postgres"])
def database(request, tmp_path, monkeypatch, _bootstrap_env):
    if request.param == "sqlite":
        yield _SQLite(str(tmp_path / "u1.db"))
    else:
        yield from _throwaway_postgres(monkeypatch)


@pytest.fixture(params=["sqlite", "postgres"])
def database_pair(request, tmp_path, monkeypatch, _bootstrap_env):
    """Two empty databases of one engine. On PostgreSQL `DATABASE_URL` follows the one built."""
    if request.param == "sqlite":
        yield _SQLite(str(tmp_path / "a.db")), _SQLite(str(tmp_path / "b.db"))
        return
    first, second = _throwaway_postgres(monkeypatch), _throwaway_postgres(monkeypatch)
    a, b = next(first), next(second)

    class _Pinned:
        def __init__(self, database):
            self._database = database

        def __getattr__(self, name):
            return getattr(self._database, name)

        def build(self):
            monkeypatch.setenv("DATABASE_URL", self._database.url)
            return self._database.build()

    try:
        yield _Pinned(a), _Pinned(b)
    finally:
        second.close()
        first.close()


def snapshot(database) -> dict:
    """{table: (columns, indexes[, rls, grants])} of everything the database holds."""
    if database.engine == "sqlite":
        tables = database.sql(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )
        result = {}
        for (table,) in tables:
            columns = sorted(tuple(r[1:]) for r in database.sql(f'PRAGMA table_info("{table}")'))
            indexes = sorted(
                (
                    name,
                    unique,
                    tuple(r[2] for r in database.sql(f'PRAGMA index_info("{name}")')),
                )
                for _, name, unique, *_ in database.sql(f'PRAGMA index_list("{table}")')
            )
            result[table] = (columns, indexes)
        return result

    result = {}
    for table, rls in database.sql(
        "SELECT c.relname, c.relrowsecurity FROM pg_class c"
        " JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE n.nspname = 'public' AND c.relkind = 'r'"
    ):
        columns = database.sql(
            "SELECT column_name, data_type, is_nullable, column_default"
            " FROM information_schema.columns"
            " WHERE table_schema = 'public' AND table_name = ? ORDER BY column_name",
            (table,),
        )
        indexes = database.sql(
            "SELECT indexname, indexdef FROM pg_indexes"
            " WHERE schemaname = 'public' AND tablename = ? ORDER BY indexname",
            (table,),
        )
        grants = database.sql(
            "SELECT grantee, privilege_type FROM information_schema.role_table_grants"
            " WHERE table_schema = 'public' AND table_name = ? ORDER BY 1, 2",
            (table,),
        )
        result[table] = (columns, indexes, rls, grants)
    return result

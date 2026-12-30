# Research — spec 010 (University quizzes)

Written 2026-12-24 from the code on `main` @ `535468ce`. R-1, R-1b and R-2 are answered here because
they gate U1a; R-3 … R-6 are still open (T002). Hosting facts are kept outside the repository.

## R-1 — How a migration is selected and counted

- `SCHEMA_VERSION` (`schema_version.py`) is the only number. `_migrate_db()` of both repositories reads
  `MAX(version)` of `schema_versions` and, if it is **≥ `SCHEMA_VERSION`, issues no DDL**; otherwise it runs
  `_run_migration()` and `INSERT INTO schema_versions (version)` **in one transaction** (PostgreSQL DDL and
  SQLite DDL are both transactional), so a failure commits nothing and raises `MigrationFailed`.
- `_run_migration()` is cumulative and idempotent: it re-runs every step (`CREATE TABLE IF NOT EXISTS`,
  `_add_column_if_not_exists`) from the start, so the University tables are one more step inside it.
- `MIGRATION_SOURCES_DIGEST` is the SHA-256 of the source of every method named in `_MIGRATION_METHODS`,
  taken with `inspect.getsource(getattr(cls, name))` on both classes. `test_spec002_schema_version.py`
  recomputes it and fails if the code changed without a new `SCHEMA_VERSION` + digest.
  **Consequence:** the new DDL method(s) must be added to `_MIGRATION_METHODS`, or the digest will not
  cover them. `getattr` works for a method defined in a mixin, so the digest does see a mixin.

## R-1b — What the previous build does when the highest row is 22

The previous build has `SCHEMA_VERSION = 21` (renumbered 2026-12-29: 21 is Colegio's, `c05150fb`). Its `_migrate_db()` computes `_schema_version() = 22 ≥ 21` and
**returns `True` without running `_run_migration()` and without writing any row.** So:

1. Redeploying the previous build after migration 22 is **safe**: it starts, runs no DDL, and ignores the
   twelve `univ_` tables (nothing else in the code reads them).
2. The version row 22 stays. Re-deploying a *fixed* migration still numbered 22 would **also issue no DDL**
   (22 ≥ 22): a defect in 22 cannot be repaired by editing 22. The fix is a later number (the next free one, D13) — or,
   **only while the `univ_` tables are still empty**, the manual undo below.
3. Manual undo (owner, after a backup, only if 22 was wrong, nothing has been written to the tables and 22 is still the highest row):
   `DROP TABLE` the twelve `univ_` tables (a single transaction; no other table references them) and
   `DELETE FROM schema_versions WHERE version = 22`, then deploy the corrected build. Without the `DELETE`
   the corrected build would skip the migration. This is what T066 must rehearse. **Never delete or edit the row of version 21: it is Colegio's** (its columns on `items` stay).
4. A failing migration commits nothing, so the database stays at 21.

## R-2 — How `db_sync_check.py` sees a migration

`static_catalogue()` reads the **source file of each repository**, finds the class body, and only visits
methods whose name is in `_MIGRATION_METHODS` **and that are defined in that file**. Consequences for U1a:

- **A DDL method defined in a mixin file (`univ_schema.py`) is invisible to `db_sync_check`**: the tables
  would be compared by nobody and the check would still pass. Two ways out; **the owner approved (b) on 2026-12-24**:
  (a) write the twelve literal `CREATE TABLE` strings inside each repository file (largest merge surface in two
  shared files); (b) keep the DDL in `univ_schema.py` and extend `static_catalogue` to also parse that file
  (one small change to a shared script), with a test (T008) that fails unless the catalogue of **both** engines
  contains exactly the twelve `univ_` tables and their columns.
- Only **literal** strings are read (AST constants). A `CREATE TABLE` assembled with an f-string or a loop is
  not seen. One `CREATE TABLE` per literal.
- The regexes: `CREATE TABLE [IF NOT EXISTS] name ( … )`; columns = first word of each top-level part not
  starting with `PRIMARY`, `UNIQUE`, `FOREIGN`, `CHECK`, `CONSTRAINT`.
- **Indexes are compared by columns and uniqueness only** (`CREATE [UNIQUE] INDEX [IF NOT EXISTS] n ON t (cols)`);
  the `WHERE` of a partial index is not compared (confirms T062: the plain UNIQUE keys of D16). A table-level
  `UNIQUE (…)` inside `CREATE TABLE` is **not** an index in the catalogue, so its uniqueness is not compared:
  **declare every unique key as `CREATE UNIQUE INDEX IF NOT EXISTS`**, keeping only the primary keys inside
  the table. `CHECK`, `REFERENCES` and `ON DELETE` clauses are not compared either, so T008 must test them by
  behaviour on both engines.
- Statements that are PostgreSQL-only (`ENABLE ROW LEVEL SECURITY`, `REVOKE`, `DO $$ … $$`) create no table or
  index and are ignored by the catalogue; they belong in a PostgreSQL-only step and are tested by T009.

## Rollback of migration 22 (T066, written 2026-12-29)

1. **A defect in the application, not in the tables**: deploy the previous build. It sees version
   22 ≥ 21 and issues no DDL (R-1b). The `univ_` tables stay, unused.
2. **A defect in the tables, with rows already written**: fix it with a later migration (next free
   number, 23, agreed with the Colegio maintainer). Nothing is dropped.
3. **Only while the twelve tables are empty**, after a backup, the owner runs
   [`rollback-22.sql`](rollback-22.sql) and then deploys the previous build (the current one would
   create the tables again). It drops the twelve tables and deletes the row of version 22 only; it
   refuses, changing nothing, if any table has a row or if 22 is not the highest version. The row
   of version 21 is never touched.

Tested on local PostgreSQL 17 (`tests/integration/test_spec010_u1_rls.py`). **Still to do before the
merge** (T063, owner): the backup and `scripts/rehearse_migration.py` on a copy of production,
which also records how long 22 takes.

## Still open (T002)

R-3 (CSP / `frame-src`), R-4 (rate limiter and autosave), R-5 (`MathContent` in buttons), R-6 (how a figure is
served). None of them changes migration 22.

# Plan — spec 006, delivery BK: a phase's backups

**Spec**: [spec.md](spec.md) § Deliveries, BK (US23; FR-128 … FR-132) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-05 · **Status**: for the owner's approval
(Clarifications, session 2026-12-05, delivery BK).

## Summary

- **One script, no change to the product.** `scripts/backup_phase.py`, two commands: `backup`
  (FR-128, FR-129) and `verify` (FR-130). No schema, route or screen changes. It reuses
  `rehearse_migration.py`'s connection, table list and restore-error helpers.
- **One moment** (FR-128): the script opens a `REPEATABLE READ READ ONLY` transaction, exports its
  snapshot (`pg_export_snapshot()`) and passes it to `pg_dump --snapshot`; while that transaction
  stays open it records every table's rows and fingerprint, the schema version and the phase's
  counts. The fingerprint is the `md5` of every row's `md5`, sorted — order-independent, and a
  table of photos is never held whole in memory. Both connections fix the session settings that
  change a row's text (time zone UTC, `DateStyle`, `IntervalStyle`, `extra_float_digits`,
  `bytea_output`), so the record compares on another machine.
- **The phase's counts** (`SUMMARY_SQL`): per test, its submissions, students, attempts sent when
  time ran out, sheets captured from paper, running sessions and sheets waiting, open answers,
  photos (bucket or database), grade changes and paper captures — counts only.
- **Files**: `public.dump`, `meta.json` (label, time, source host and database without
  credentials, server and `pg_dump` versions, the record), `procedimientos/` (with `--bucket`,
  `backup_storage_bucket.py` as a subprocess), `SHA256SUMS` in `sha256sum`'s format.
- **Encryption** (FR-129): `tar.gz`, then `gpg --symmetric --cipher-algo AES256` with the passphrase
  on a pipe (never on the command line); decrypted again and compared before the plain copy and
  the archive are removed.
- **verify** (FR-130, FR-131): decrypts into a temporary folder (members checked, `filter="data"`),
  checks the sums, `pg_restore --list`, refuses a scratch database with tables, remote or equal to
  the source, restores, recomputes the record with the same code and compares; checks each bucket
  object's SHA-256 and that every `storage_url` the restored copy cites is in the bucket's copy.
- **The bucket's check** (FR-131): `backup_storage_bucket._expected` reads `exam_open_answers`
  besides `procedure_submissions` (each only if the table exists).
- **Tests**: the pure parts as unit tests; the commands against throwaway PostgreSQL databases
  (`POSTGRES_TEST_DATABASE_URL`, as `test_rehearse_migration.py`), one of them with a writer adding
  rows during the copy.
- **Runbook**: `docs/respaldos-fases.md` — the four copies of a phase, where to keep them, what
  to do when a verification fails.

## Out of scope

- Restoring production from a copy (the owner's procedure, `docs/transfer.md` § 4.1), copies on a
  schedule, Supabase's own backups.

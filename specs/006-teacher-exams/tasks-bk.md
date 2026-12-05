# Tasks — spec 006, delivery BK (a phase's backups)

**Plan**: [plan-bk.md](plan-bk.md). FR-128 … FR-132 are `[CHANGE]`; the product does not change,
so every earlier delivery's pins stay green untouched.

## Phase 1 — Tests first (each fails before the script exists)

- [x] T001 [US23-AS2, FR-128, FR-130] `tests/unit/scripts/test_spec006_bk_phase_backup.py`: the
  templates asked for, the sums, the table-by-table comparison.
- [x] T002 [US23-AS1 … AS3, FR-128 … FR-132] `tests/integration/test_spec006_bk_phase_backup.py`
  (PostgreSQL): a phase copied and restored with the same record; a copy taken while rows arrive;
  the encrypted copy, a wrong and a short passphrase; a damaged copy, a broken record, a scratch
  database with tables, remote or the source; a cited photo missing from the bucket's copy and a
  copy without the bucket; the bucket's check reading the exam photos.

## Phase 2 — Implementation

- [x] T003 `scripts/backup_phase.py`: `backup`, `verify`, the record, the encryption.
- [x] T004 `scripts/backup_storage_bucket.py`: `exam_open_answers.storage_url` among the cited
  files.

## Phase 3 — Close BK

- [x] T005 Traceability: US23-AS1 … AS3 and FR-128 … FR-132 filled; BK `closed`; `AGENTS.md`;
  `docs/respaldos-fases.md`; `docs/transfer.md` § 4. Checks: the suite on both engines,
  `check_traceability.py`, black (CI's version), flake8.

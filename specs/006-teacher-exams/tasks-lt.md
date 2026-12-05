# Tasks — spec 006, delivery LT (the exam load rehearsal)

**Plan**: [plan-lt.md](plan-lt.md). FR-123 … FR-127 are `[CHANGE]`; the product does not change, so
every earlier delivery's pins stay green untouched.

## Phase 1 — Tests first (each fails before the script exists)

- [x] T001 [US22-AS2, FR-123, FR-124, FR-125, FR-126]
  `tests/unit/scripts/test_spec006_lt_load_rehearsal.py`: the production guard, the report and its
  verdict, the invented documents and think ranges.
- [x] T002 [US22-AS1, FR-124 … FR-127] `tests/integration/test_spec006_lt_load_rehearsal.py` (both
  engines): `prepare` through the API, `run` with every student resuming, `local` as a subprocess.

## Phase 2 — Implementation

- [x] T003 `scripts/load_test_exam.py`: `refuse_target`, `prepare`, `run`, `summarize`,
  `format_report`, `local`.

## Phase 3 — Close LT

- [x] T004 Traceability: US22-AS1, AS2 and FR-123 … FR-127 filled; LT `closed`; `AGENTS.md`;
  `docs/arquitectura.md`. Checks: the suite on both engines, `check_traceability.py`, black (CI's
  version), flake8; a local rehearsal of 300 students on PostgreSQL.

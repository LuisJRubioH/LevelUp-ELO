# Tasks — spec 006, delivery AC (the records)

**Plan**: [plan-ac.md](plan-ac.md). FR-099 … FR-102 are `[CHANGE]`; the CL, GS and IN pins stay
green.

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [US17-AS1 … US17-AS3, FR-099 … FR-102] `tests/integration/test_spec006_ac_record.py`
  (both engines).
- [x] T002 [US17-AS1, US17-AS3, FR-099, FR-102] `frontend/e2e/spec006-ac-record.spec.ts`.

## Phase 2 — Implementation

- [x] T003 Both repositories: schema 16 (`exam_sessions.ran_out`); `schema_version.py`;
  `db_sync_check.py`.
- [x] T004 `src/domain/exams/record.py`; `api/exam_record.py`, `api/exam_attempts.py`,
  `api/classification.py`, `api/routers/teacher.py`, `api/routers/admin.py`.
- [x] T005 `frontend/src/pages/Teacher/ClassificationDrawer.tsx`, `frontend/src/pages/Admin/Records.tsx`,
  `App.tsx`, `Layout.tsx`, `frontend/src/api/teacher.ts`, the `es`/`en` messages.

## Phase 3 — Close AC

- [x] T006 Traceability filled; AC `closed`; `AGENTS.md`; the guides. Checks: the suite on both
  engines, `db_sync_check.py`, `check_traceability.py`, `pnpm run build`, black and flake8.

# Tasks — spec 006, delivery IF (the institutions' report)

**Plan**: [plan-if.md](plan-if.md). FR-103 … FR-106 are `[CHANGE]`; the OB, CL, AC pins stay green.

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-103, FR-104] `tests/unit/domain/test_spec006_report.py`.
- [x] T002 [US18-AS1 … US18-AS3, FR-104 … FR-106] `tests/integration/test_spec006_if_report.py`
  (both engines).
- [x] T003 [US18-AS3, FR-104, FR-106] `frontend/e2e/spec006-if-report.spec.ts`.

## Phase 2 — Implementation

- [x] T004 Both repositories: `active_days` in `list_group_students_activity`; `db_sync_check.py`.
- [x] T005 `src/domain/bank/pensamiento.py`, `src/domain/exams/report.py`.
- [x] T006 `api/institution_report.py`, `api/pdf_render.py`, `api/exam_record.py`,
  `api/routers/teacher.py`, `api/routers/observer.py`.
- [x] T007 `frontend/src/pages/Teacher/Export.tsx`, `TeacherConsole.css`,
  `frontend/src/pages/Observer/Observer.tsx`, `frontend/src/api/teacher.ts`,
  `frontend/src/api/observer.ts`; `frontend/e2e/mobile-menu.spec.ts` mocks the new call.

## Phase 3 — Close IF

- [x] T008 Traceability filled; IF `closed`; `AGENTS.md`; the guides. Checks: the suite on both
  engines, `db_sync_check.py`, `check_traceability.py`, `pnpm run build`, black and flake8.

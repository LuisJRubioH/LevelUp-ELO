# Tasks — spec 006, delivery TB (the final's board)

**Plan**: [plan-tb.md](plan-tb.md). FR-107 … FR-111 are `[CHANGE]`; the CL, GU and IN pins stay
green.

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-107, FR-109, FR-110] `tests/unit/domain/test_spec006_board.py`.
- [x] T002 [US19-AS1 … US19-AS3, FR-107 … FR-111] `tests/integration/test_spec006_tb_board.py`
  (both engines).
- [x] T003 [US19-AS1 … US19-AS3, FR-108, FR-111] `frontend/e2e/spec006-tb-board.spec.ts`.

## Phase 2 — Implementation

- [x] T004 Both repositories: `list_template_live_sessions`; `db_sync_check.py`.
- [x] T005 `src/domain/exams/board.py`.
- [x] T006 `api/final_board.py`, `api/routers/teacher.py`.
- [x] T007 `frontend/src/pages/Teacher/FinalBoard.tsx`, `Exams.tsx`, `TeacherConsole.css`,
  `App.tsx`, `frontend/src/api/teacher.ts`.

## Phase 3 — Close TB

- [x] T008 Traceability filled; TB `closed`; `AGENTS.md`; the guides. Checks: the suite on both
  engines, `db_sync_check.py`, `check_traceability.py`, `pnpm run build`, black and flake8.

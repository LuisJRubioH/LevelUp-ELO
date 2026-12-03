# Tasks — spec 006, delivery CL (the classification and the next phase)

**Plan**: [plan-cl.md](plan-cl.md). FR-092 … FR-098 are `[CHANGE]`; the IN, SO, GS, OB and X2 pins
stay green (`attempt_grade` keeps its arithmetic through `open_part`).

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-092 … FR-095] `tests/unit/domain/test_spec006_classification.py`.
- [x] T002 [US15-AS1 … US16-AS2, FR-092 … FR-098] `tests/integration/test_spec006_cl_classification.py`
  (both engines).
- [x] T003 [US15-AS1, FR-096, FR-097] `frontend/e2e/spec006-cl-classification.spec.ts`.

## Phase 2 — Implementation

- [x] T004 Both repositories: schema 15, the three rules; `schema_version.py`; `db_sync_check.py`.
- [x] T005 `src/domain/exams/classification.py`, `src/domain/exams/attempts.py`.
- [x] T006 `api/classification.py`; `api/routers/teacher.py`, `api/schemas/teacher.py`,
  `api/routers/student.py`, `api/routers/observer.py`.
- [x] T007 `frontend/src/pages/Teacher/Exams.tsx`, `ClassificationDrawer.tsx`, `TeacherConsole.css`,
  `frontend/src/lib/classification.ts`, `frontend/src/api/teacher.ts`, `frontend/src/api/observer.ts`,
  `frontend/src/pages/Observer/Observer.tsx`.

## Phase 3 — Close CL

- [x] T008 Traceability filled; CL `closed`; `AGENTS.md`; the guides. Checks: the suite on both
  engines, `db_sync_check.py`, `check_traceability.py`, `pnpm run build`, black and flake8.

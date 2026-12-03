# Tasks — spec 007, delivery EX (the League's exhibition)

**Plan**: [plan-ex.md](plan-ex.md). FR-080 … FR-084 are `[CHANGE]`; the G1, G2, M, F, H pins stay
green (the ordinary queue is untouched).

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-080, FR-081, FR-084] `tests/unit/domain/test_spec007_exhibition.py`.
- [x] T002 [US8-AS1 … US8-AS3, FR-080 … FR-084] `tests/integration/test_spec007_ex_exhibition.py`
  (both engines; matches through the real socket).
- [x] T003 [US8-AS1, US8-AS2, FR-080, FR-082, FR-083] `frontend/e2e/spec007-ex-exhibition.spec.ts`.

## Phase 2 — Implementation

- [x] T004 Both repositories: schema 17 (`pvp_exhibitions`) and its four methods;
  `schema_version.py`; `db_sync_check.py`.
- [x] T005 `src/domain/pvp/exhibition.py`, `src/domain/pvp/admission.py`.
- [x] T006 `api/websocket/pvp.py`, `api/routers/teacher.py`, `api/routers/student.py`.
- [x] T007 `frontend/src/hooks/usePvpMatch.ts`, `frontend/src/pages/Student/League.tsx`,
  `League.css`, `frontend/src/pages/Teacher/LeagueExhibition.tsx`, `Groups.tsx`,
  `TeacherConsole.css`, `frontend/src/api/student.ts`, `frontend/src/api/teacher.ts`, the `es`/`en`
  messages; `frontend/e2e/helpers/auth.ts` mocks the exhibition's status (closed by default).

## Phase 3 — Close EX

- [x] T008 Traceability filled; EX `closed`; `AGENTS.md`; the guides. Checks: the suite on both
  engines, `db_sync_check.py`, `check_traceability.py`, `pnpm run build`, black and flake8.

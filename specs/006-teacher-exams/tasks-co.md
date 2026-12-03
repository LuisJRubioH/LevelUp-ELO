# Tasks — spec 006, delivery CO (the code on the sheet and the same photo twice)

**Plan**: [plan-co.md](plan-co.md). FR-082 … FR-084 are `[CHANGE]`; the AB, GU, SO, IN, RS, AL,
X1 and X2 pins stay green (AB1's refused-typed-answer check narrowed, plan § Amended pin).

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-083] `tests/unit/domain/test_spec006_open_answers.py::test_spec006_co_answers_sharing_a_photo_name_each_other`.
- [x] T002 [US12-AS1, US12-AS2, FR-082 … FR-084] `tests/integration/test_spec006_co_code.py` (both
  engines): the code at the start, on a resume and in the queue; the same photo marked; the export.
- [x] T003 [US12-AS1, US12-AS2, FR-082, FR-083] `frontend/e2e/spec006-co-code.spec.ts`.

## Phase 2 — Implementation

- [x] T004 Both repositories: `ensure_open_answer_codes`; `file_hash` in the open-answer rows;
  `db_sync_check.py`.
- [x] T005 `src/domain/exams/open_answers.py`: `same_photo`.
- [x] T006 `api/routers/student.py`, `api/schemas/student.py`; `api/routers/teacher.py`.
- [x] T007 `frontend/src/pages/Student/Exam.tsx`, `frontend/src/pages/Teacher/OpenAnswersDrawer.tsx`,
  `TeacherConsole.css`, `frontend/src/api/teacher.ts`, the `es`/`en` messages.

## Phase 3 — Close CO

- [x] T008 Traceability: US12-AS1, US12-AS2 and FR-082 … FR-084 filled; CO `closed`; `AGENTS.md`;
  the guides. Checks: the suite on both engines, `db_sync_check.py`, `check_traceability.py`,
  `pnpm run build`, black (CI's version) and flake8.

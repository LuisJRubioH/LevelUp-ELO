# Tasks — spec 006, delivery GU (each answer saved as it is marked)

**Plan**: [plan-gu.md](plan-gu.md). FR-078 … FR-081 are `[CHANGE]`; the RS, SO, IN, AB, AL, X1
and X2 pins stay green.

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [US11-AS1 … AS3, FR-078 … FR-081] `tests/integration/test_spec006_gu_saved.py` (both
  engines): marks saved, changed, cleared and returned on a resume; the short answer; what is
  refused (400, 404, 409).
- [x] T002 [US11-AS1, US11-AS2, FR-078, FR-080] `frontend/e2e/spec006-gu-saved.spec.ts`: the mark
  sent and said, the saved answers back on another device, the offline notice.

## Phase 2 — Implementation

- [x] T003 Both repositories: schema 13 (`_add_exam_saved_answers`), the three methods;
  `SCHEMA_VERSION` 13 and its digest; `db_sync_check.py`.
- [x] T004 `api/routers/student.py`, `api/schemas/student.py`: the two endpoints and the resume.
- [x] T005 `frontend/src/pages/Student/Exam.tsx`, `frontend/src/api/student.ts`, the `es`/`en`
  messages; the e2e helper mocks the two saves by default.

## Phase 3 — Close GU

- [x] T006 Traceability: US11-AS1 … AS3 and FR-078 … FR-081 filled; GU `closed`; `AGENTS.md`; the
  student's guide. Checks: the suite on both engines, `db_sync_check.py`, `check_traceability.py`,
  `pnpm run build`, black (CI's version) and flake8.

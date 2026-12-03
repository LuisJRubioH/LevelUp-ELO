# Tasks — spec 006, delivery IN (attempts and practice tests)

**Plan**: [plan-in.md](plan-in.md). FR-068 … FR-073 are `[CHANGE]`; FR-021 and FR-033 are amended
(one attempt and the first submission stay the defaults). The RS, AL, X1, X2 and AB pins stay green.

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-068 … FR-072] `tests/unit/domain/test_spec006_attempts.py`: defaults, attempts
  left, the weighted grade, a pending procedure, the attempt that counts.
- [x] T002 [US9-AS1 … AS3, FR-068 … FR-073] `tests/integration/test_spec006_in_attempts.py` (both
  engines): two attempts and a third refused, a run-out attempt used, one attempt by default, a
  practice test without limit, the best weighted attempt in the results, the first with one
  attempt, rules locked once started and carried by a duplicate, ranges refused.
- [x] T003 [US9-AS1, US9-AS3, FR-068, FR-071, FR-072] `frontend/e2e/spec006-in-attempts.spec.ts`:
  the teacher's form sends the rules; the student's list says the attempts left and the practice
  test.

## Phase 2 — Implementation

- [x] T004 Both repositories: schema 12 (`_add_exam_attempts`), the rules, the attempt count, the
  latest unsubmitted session, the listings, the submission's session, the open-answer session;
  `SCHEMA_VERSION` 12 and its digest; `db_sync_check.py`.
- [x] T005 `src/domain/exams/attempts.py`; `src/domain/exams/results.py` (`counted`).
- [x] T006 `api/routers/student.py`, `api/schemas/student.py`; `api/routers/teacher.py`,
  `api/schemas/teacher.py`.
- [x] T007 `frontend/src/pages/Teacher/Exams.tsx`, `TeacherConsole.css`, `frontend/src/api/teacher.ts`;
  `frontend/src/pages/Student/Exam.tsx`, `frontend/src/api/student.ts`, the `es`/`en` messages.

## Phase 3 — Close IN

- [x] T008 Traceability: US9-AS1 … AS3 and FR-068 … FR-073 filled; IN `closed`; `AGENTS.md`; the
  guides. Checks: the suite on both engines, `db_sync_check.py`, `check_traceability.py`,
  `pnpm run build`, black (CI's version) and flake8.

# Tasks — spec 006, delivery GS (an attempt that ran out keeps what was answered)

**Plan**: [plan-gs.md](plan-gs.md). FR-089 … FR-091 are `[CHANGE]`; the RS, IN, SO, GU, CO, AB and
X1 pins stay green (the submission's grading moved, unchanged, to `api/exam_submission.py`).

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [US14-AS1 … US14-AS3, FR-089 … FR-091] `tests/integration/test_spec006_gs_ran_out.py`
  (both engines): graded from what was saved; the photo in the queue; the student's history and
  no new start; once, and never within the grace.

## Phase 2 — Implementation

- [x] T002 Both repositories: `list_ran_out_template_sessions`, `allow_expired`; `db_sync_check.py`.
- [x] T003 `api/exam_submission.py`; `api/routers/student.py`, `api/routers/teacher.py`,
  `api/exam_attempts.py`, `api/main.py`.

## Phase 3 — Close GS

- [x] T004 Traceability filled; GS `closed`; `AGENTS.md`; the guides. Checks: the suite on both
  engines, `db_sync_check.py`, `check_traceability.py`, black and flake8.

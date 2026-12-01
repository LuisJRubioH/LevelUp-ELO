# Tasks — spec 006, delivery SO (a different test per attempt)

**Plan**: [plan-so.md](plan-so.md). FR-074 … FR-077 are `[CHANGE]`; the IN, AB, AL, RS, X1 and X2
pins stay green.

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-074 … FR-076] `tests/unit/domain/test_spec006_draw.py`: bands, one item per band,
  the unseen first, no draw keeps every item, one open question per kind.
- [x] T002 [US10-AS1 … AS3, FR-074 … FR-077] `tests/integration/test_spec006_so_draw.py` (both
  engines): the draw, the next attempt's new questions, the resume and the refused answers, no
  draw, the rule's limits, lock and duplicate.
- [x] T003 [FR-074, FR-077] `frontend/e2e/spec006-so-draw.spec.ts`: the form sends the draw, the
  card says it, the advice shows.

## Phase 2 — Implementation

- [x] T004 `src/domain/exams/draw.py`.
- [x] T005 Both repositories: `active_exam_sessions.open_question_ids` (schema 12, its digest), the
  session reads, `list_template_seen`; `db_sync_check.py`.
- [x] T006 `api/routers/student.py`; `api/routers/teacher.py`, `api/schemas/teacher.py`.
- [x] T007 `frontend/src/pages/Teacher/Exams.tsx`, `frontend/src/api/teacher.ts`.

## Phase 3 — Close SO

- [x] T008 Traceability: US10-AS1 … AS3 and FR-074 … FR-077 filled; SO `closed`; `AGENTS.md`; the
  teacher's guide. Checks: the suite on both engines, `db_sync_check.py`, `check_traceability.py`,
  `pnpm run build`, black (CI's version) and flake8.

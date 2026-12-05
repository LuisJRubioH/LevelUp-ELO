# Tasks — spec 006, delivery PA (the final's sheets on paper)

**Plan**: [plan-pa.md](plan-pa.md). FR-117 … FR-122 are `[CHANGE]`; every earlier delivery's pins
stay green.

## Phase 1 — Tests first (each fails on the code before it)

- [x] T001 [US21-AS1 … AS3, FR-117 … FR-122] `tests/integration/test_spec006_pa_paper.py` (both
  engines): one sheet per finalist, continued or new or refused, the test blocked online; a
  captured sheet graded as a submission marked on paper; a blank procedure and a correction with
  its reason; a waiting sheet never swept nor counted.
- [x] T002 [FR-119, FR-122] `tests/unit/domain/test_spec006_pa_paper.py`: a waiting sheet keeps
  the block provisional; the record's notes.
- [x] T003 [US21-AS1 … AS3, FR-117, FR-118, FR-120, FR-121]
  `frontend/e2e/spec006-pa-paper.spec.ts`: preparing and printing; capturing and correcting.

## Phase 2 — Implementation

- [x] T004 Schema 20 in both repositories (`_add_paper_sheets`), `SCHEMA_VERSION` and the digest;
  the sheet's repository methods; `db_sync_check.py`.
- [x] T005 `api/routers/student.py` (`draw_template_attempt`, 409 on paper),
  `api/routers/paper_sheets.py`, `api/exam_attempts.py`, `api/classification.py`,
  `api/final_board.py`, `src/domain/exams/classification.py`, `src/domain/exams/record.py`.
- [x] T006 `PaperDrawer.tsx`, `PaperPrint.tsx`, the card in `Exams.tsx`, the classification and the
  board's marks, `teacherApi`.

## Phase 3 — Close PA

- [x] T007 Traceability: US21-AS1 … AS3 and FR-117 … FR-122 filled; PA `closed`; `AGENTS.md`;
  `docs/guia-docente.md`. Checks: the suite on both engines, `check_traceability.py`, black (CI's
  version), flake8, the frontend build and e2e.

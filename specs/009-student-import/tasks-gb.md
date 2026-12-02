# Tasks — spec 009, delivery GB (groups in a batch)

**Plan**: [plan-gb.md](plan-gb.md). FR-025 … FR-027 are `[CHANGE]`; the I1 and GI pins stay green.

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [FR-025, FR-027] `tests/unit/domain/test_spec009_gb_plan.py`: one row per pair, repeats
  by key dropped, an existing pair marked, what the plan refuses.
- [x] T002 [US5-AS1 … AS3, FR-025 … FR-027] `tests/integration/test_spec009_gb_groups.py` (both
  engines): the preview creates nothing; the confirmation creates the teacher's groups with
  institution, grade and course; a second run skips; refusals (400, row error, 403).
- [x] T003 [US5-AS1, US5-AS2, FR-025, FR-026] `frontend/e2e/spec009-gb-groups.spec.ts`.

## Phase 2 — Implementation

- [x] T004 `src/domain/student_import.py`: `group_batch_plan`, `group_batch_name`.
- [x] T005 `api/routers/admin_import.py`: `POST /admin/teachers/{id}/groups/batch`.
- [x] T006 `frontend/src/pages/Admin/Groups.tsx`, `frontend/src/api/teacher.ts`, the `es`/`en`
  messages.

## Phase 3 — Close GB

- [x] T007 Traceability: US5-AS1 … AS3 and FR-025 … FR-027 filled; GB `closed`; `AGENTS.md`; the
  guide. Checks: the suite on both engines, `check_traceability.py`, `pnpm run build`, black (CI's
  version) and flake8.

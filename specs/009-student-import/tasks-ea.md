# Tasks — spec 009, delivery EA (the end of access of whole institutions)

**Plan**: [plan-ea.md](plan-ea.md). FR-028 … FR-031 are `[CHANGE]`; the I1, GI and GB pins stay
green.

## Phase 1 — Tests (each fails before the code exists)

- [x] T001 [FR-028, FR-029] `tests/unit/domain/test_spec009_ea_access_plan.py`: who takes the day
  and who keeps an earlier one, read-only accounts by observed institution, the digest, what the
  plan refuses.
- [x] T002 [US6-AS1 … AS3, FR-028 … FR-031] `tests/integration/test_spec009_ea_access_batch.py`
  (both engines): the preview changes nothing; the confirmation changes the chosen accounts and
  records each; without read-only accounts; refusals (409, 400, 403) and an earlier day set
  meanwhile kept.
- [x] T003 [US6-AS1, US6-AS2, FR-029, FR-030] `frontend/e2e/spec009-ea-access.spec.ts`.

## Phase 2 — Implementation

- [x] T004 `src/domain/student_import.py`: `access_batch_plan`.
- [x] T005 Both repositories and the interface: `get_access_batch_accounts`,
  `set_access_until_batch`; `db_sync_check.py`.
- [x] T006 `api/routers/admin.py`: `POST /admin/access-until/batch`.
- [x] T007 `frontend/src/pages/Admin/Groups.tsx`, `frontend/src/api/teacher.ts`, the `es`/`en`
  messages.

## Phase 3 — Close EA

- [x] T008 Traceability: US6-AS1 … AS3 and FR-028 … FR-031 filled; EA `closed`; `AGENTS.md`; the
  guide. Checks: the suite on both engines, `check_traceability.py`, `pnpm run build`, black (CI's
  version) and flake8.

# Tasks — spec 006, delivery OB (read-only accounts)

**Plan**: [plan-ob.md](plan-ob.md). FR-085 … FR-088 are `[CHANGE]`; the IN, AB3, C1 and X2 pins
stay green (the results computation moved, unchanged, to `api/exam_attempts.py`).

## Phase 1 — Tests (each failed on the code before it)

- [x] T001 [US13-AS1 … US13-AS5, FR-085 … FR-088] `tests/integration/test_spec006_ob_observer.py`
  (both engines): the creation and sign-in; participation and results; the manual changes without
  who; nothing of another institution; 403 on teacher routes and no group; the admin's refusals.
- [x] T002 [US13-AS1 … US13-AS3, FR-085, FR-087, FR-088] `frontend/e2e/spec006-ob-observer.spec.ts`.

## Phase 2 — Implementation

- [x] T003 Both repositories: schema 14 (`users.observer_institution`), the account's creation and
  mark, the two reads, the refused group owner; `schema_version.py`; `db_sync_check.py`.
- [x] T004 `api/dependencies.py`, `api/routers/auth.py`, `api/schemas/auth.py`, `api/routers/admin.py`,
  `api/routers/teacher.py`, `api/exam_attempts.py`, `api/routers/observer.py`, `api/main.py`.
- [x] T005 `frontend/src/pages/Observer/Observer.tsx`, `frontend/src/api/observer.ts`,
  `frontend/src/lib/openGrade.ts`, `App.tsx`, `Layout.tsx`, `Login.tsx`, `ChangePassword.tsx`,
  `stores/authStore.ts`, `pages/Admin/Users.tsx`, `pages/Admin/Groups.tsx`, the `es`/`en` messages.

## Phase 3 — Close OB

- [x] T006 Traceability: US13-AS1 … US13-AS5 and FR-085 … FR-088 filled; OB `closed`; `AGENTS.md`;
  the guides. Checks: the suite on both engines, `db_sync_check.py`, `check_traceability.py`,
  `pnpm run build`, black (CI's version) and flake8.

# Tasks — spec 008, delivery IM (the committee's unseen questions)

**Plan**: [plan-im.md](plan-im.md). FR-050 … FR-055 are `[CHANGE]`; the A, C, L, R and O pins stay
green.

## Phase 1 — Tests first (each fails on the code before it)

- [x] T001 [FR-050, FR-051, FR-052] `tests/unit/domain/test_spec008_im_import.py`: a valid question,
  what a question needs, a repeated or known one, the file's shape.
- [x] T002 [US8-AS1 … AS3, FR-050 … FR-055] `tests/integration/test_spec008_im_import.py` (both
  engines): review then import, reserved and served only to a template, the image as WebP by its
  token, the same file twice; errors stop the import; list, retire, serve again, the orphan repair.
- [x] T003 [US8-AS2, FR-055] `frontend/e2e/spec008-im-items.spec.ts`: review with an error, review
  clean, import, retire.

## Phase 2 — Implementation

- [x] T004 `src/domain/bank/item_import.py`.
- [x] T005 Schema 18 in both repositories (`_add_imported_items`), `SCHEMA_VERSION` and the digest;
  `existing_item_ids`, `import_reserved_items`, `get_imported_item_image`, `list_imported_items`,
  `set_imported_item_retired`; `retire_orphan_items` skips imported questions;
  `db_sync_check.py`.
- [x] T006 `api/routers/item_import.py`, wired in `api/main.py`.
- [x] T007 `frontend/src/pages/Admin/Items.tsx`, `adminApi`, the route and the menu entry.

## Phase 3 — Close IM

- [x] T008 Traceability: US8-AS1 … AS3 and FR-050 … FR-055 filled; IM `closed`; `AGENTS.md`;
  `docs/preguntas-ineditas.md` (the committee's format). Checks: the suite on both engines,
  `check_traceability.py`, black (CI's version), flake8, the frontend build and e2e.

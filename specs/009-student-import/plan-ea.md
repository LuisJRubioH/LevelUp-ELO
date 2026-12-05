# Plan — spec 009, delivery EA: the end of access of whole institutions

**Spec**: [spec.md](spec.md) § Deliveries, EA (US6; FR-028 … FR-031) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-05 · **Status**: for the owner's approval
(Clarifications, session 2026-12-05, delivery EA).

## Summary

- **No schema change.** `users.access_until` (spec 004 E3) and `audit_account_events` already hold
  everything; `SCHEMA_VERSION` stays 20.
- **The rule** (`src/domain/student_import.py::access_batch_plan`, no I/O): the chosen institutions
  by key (blank lines and repeats dropped, the first spelling kept, at most 40, 200 characters
  each), the day (`parse_last_day`, not before today in Colombia); each account counted in its
  institution — a student by main group, a read-only account by observed institution when asked,
  a test user apart; `change` when it has no last day or a later one, else `kept`; the sorted ids
  to change and a 16-hex digest of the day and those ids.
- **The reads and the write** (both repositories, R1): `get_access_batch_accounts()` — raw rows of
  every student and teacher with the main group's institution — and
  `set_access_until_batch(admin_id, user_ids, access_until)`: one transaction (PostgreSQL `FOR
  UPDATE` in id order; SQLite `BEGIN IMMEDIATE`), an active admin, each account changed only while
  it still has no last day or a later one, each change recorded `access_until_changed` with the
  day and «(en bloque)». Both listed in `application/interfaces/repositories.py`.
- **The route** (`api/routers/admin.py`): `POST /api/admin/access-until/batch` — `dry_run` returns
  the plan without the ids; the confirmation recomputes it and refuses (409) a digest that is
  missing or differs; then the write, returning the number changed. Admin only (the router's
  role).
- **The screen** (`frontend/src/pages/Admin/Groups.tsx`, `AccessBatch`): the recorded institutions
  as checkboxes (none ticked), the day, the read-only accounts on by default, «Revisar», a table
  per institution with the accounts that take the day in the warning token, and the confirmation
  button with its count. `es`/`en` messages.
- **Expiry**: nothing new — an account past its last day expires as spec 004 FR-047 … FR-052 say
  (sign-in, renewal, open sockets by the expiry sweep, a League match abandoned).

## Out of scope

- Extending or removing a day in a batch, other teachers' accounts, a named list in the preview,
  recording which institution is the organiser's.

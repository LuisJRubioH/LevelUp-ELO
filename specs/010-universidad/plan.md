# Implementation Plan: University Level — Courses, Videos, Practice and Graded Quizzes

**Branch**: `univ/010-universidad-quizzes` | **Date**: 2026-12-24 | **Spec**: [spec.md](spec.md)

**Input**: the spec of the same folder. Status: draft for the owner's review; F0 closed on
2026-12-24 with the owner's answers folded in (FR-010, FR-012, FR-032, FR-048, D9 … D11).

## Summary

A self-contained University slice beside Colegio: twelve new `univ_` tables on both engines with
row-level security, one FastAPI router at `/api/universidad`, a domain package for grading, and a
React area at `/universidad`. It reads only the authenticated user's own row of `users` and nothing else of the existing schema, writes no
rating table, and touches a short, listed set of shared files. Grading is deterministic (choice and
numeric); the grade is whole-point arithmetic stored in tenths; it becomes visible only when
`released_at` is set, and an item's explanation only once the quiz is closed. Items enter in one
format, `univ-items-v1`, produced directly by the local `univ-bank-*` skills (D9); they never go
through `items/bank/`, `catalogue.py` or the id manifest.

## Technical Context

**Language/Version**: Python 3.11 (API), TypeScript 5 / React 19 (frontend)

**Primary Dependencies**: FastAPI, psycopg2 / sqlite3, pydantic, Zustand, TanStack Query,
react-katex (`MathContent`), Framer Motion — nothing new

**Storage**: PostgreSQL on Supabase (production) and SQLite (local, tests); JSON in `TEXT` as in
`exam_templates.item_ids`; flags as `INTEGER 0/1` on both engines; numbers as `INTEGER` and
`DOUBLE PRECISION` / `REAL` as the rating table does

**Testing**: pytest (unit, integration over both engines, API), Playwright for the screens

**Target Platform**: Render (API, one process) and Vercel (frontend), unchanged

**Project Type**: web service + SPA, inside the existing monorepo

**Performance Goals**: SC-002 — 100 simultaneous students, no 5xx, submit p95 < 1.5 s

**Constraints**: Supabase free tier — pool of 5 connections (R4); no blocking I/O or migration in
the HTTP process (R17); one repository instance per process (R12)

**Scale/Scope**: three courses in 2027-1, tens of students each; hundreds of items, tens of
thousands of responses per term

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec is the contract | Spec, plan and tasks first; docs PR before any code. Every FR and scenario has a traceability row. |
| II. One source of truth | Grading and grade arithmetic live only in `src/domain/universidad/`; the frontend never grades or estimates. Course catalogue (`catalogue.py`) is not touched: University tables are not bank courses. |
| III. Layers | Domain (no I/O) → `application/services/univ_*` → persistence in `univ_*` modules; wired only in `api/`. Covered by `test_architecture_layers.py`. |
| IV. Dual-database parity | Same tables on both engines, no PostgreSQL-only schema (D1). The RLS statements are PostgreSQL-only by nature; the parity check is read first (research item R-2) and any needed entry in `engine_differences.py` carries its reason. |
| V. Integrity of measurement | No University path reads or writes a rating table (FR-008); a guard test fails if one does. |
| VI. Security | Key never leaves the server (FR-028, SC-003); RLS and no grants (FR-002); ownership and enrolment as 404 (FR-004, FR-005); no keys, answers or names in logs (FR-053); YouTube only as an id (FR-017); other links only `https`, never embedded or fetched (FR-021, FR-059). |
| VII. Simplicity | One table for both kinds of response; grade in tenths of whole points; no new dependency; no background worker (lazy closing and release at read). |
| VIII. Pedagogy | Video before exercises; immediate feedback in practice; the grade appears only when the teacher decides. |

No deviation is requested. **Gate**: passes; re-check after U1a's design is built (T062).

## Project Structure

### Documentation

```text
specs/010-universidad/
├── spec.md
├── plan.md      # this file
└── tasks.md
```

### Source code — new files (all University-owned)

```text
src/domain/universidad/
├── grading.py          # choice, numeric parse + tolerance + unit, grade in tenths (no I/O)
├── youtube.py          # link → 11-character id
├── links.py            # address of a PDF or page resource (FR-059)
├── items_import.py     # univ-items-v1 validation → items or a list of errors
└── invitation.py       # code alphabet and generation rules
src/application/services/univ_service.py          # use cases (courses, content, practice, quizzes)
src/infrastructure/persistence/univ_schema.py     # the DDL of both engines, one place
src/infrastructure/persistence/univ_sqlite.py     # methods mixed into SQLiteRepository
src/infrastructure/persistence/univ_postgres.py   # the same, mirrored, mixed into PostgresRepository
api/routers/universidad.py                        # /api/universidad/... (student + teacher)
api/schemas/universidad.py
frontend/src/pages/Universidad/{student,teacher}/…
frontend/src/api/universidad.ts
frontend/src/i18n/universidad.es.ts (+ en)        # separate namespace, merged by one line
tests/unit/domain/universidad/ · tests/integration/test_spec010_*.py
tests/api/test_spec010_*.py · frontend/e2e/spec010-*.spec.ts
```

### Shared files touched (the contact list the owner takes to the Colegio maintainer)

Six files are always touched (`schema_version.py`, `sqlite_repository.py`, `postgres_repository.py`,
`repositories.py`, `api/main.py`, `frontend/src/App.tsx`); **`scripts/db_sync_check.py` is a seventh, added by R-2** (see its row); up to three more only under the
condition written in their row (`Login.tsx` or `Home.tsx`, `engine_differences.py`, `vercel.json`).

| File | Change | Conflict risk |
|---|---|---|
| `src/infrastructure/persistence/schema_version.py` | `SCHEMA_VERSION` to **22**, plus the new digest (confirmed by the owner and the Colegio maintainer, 2026-12-24; renumbered by the owner on 2026-12-29: Colegio took 21 in `c05150fb`, PR #379) | **High**, now settled by the agreed order: the branch is brought up to `main`, which has 21, before 22 is written |
| `src/infrastructure/persistence/sqlite_repository.py`, `postgres_repository.py` | the mixin in the class bases; one call inside `_migrate_db` | Medium (files of 10k lines, but the edit is 2 lines each) |
| `scripts/db_sync_check.py` | **R-2, approved by the owner 2026-12-24**: `static_catalogue` only reads methods defined in the two repository files, so a DDL mixin would be invisible to the check. It is extended to also parse `univ_schema.py` (a few lines), with a test that both engines' catalogues hold the twelve `univ_` tables. Also: the new DDL method names go in `_MIGRATION_METHODS` (`schema_version.py`, already listed) | Low–Medium (a script no one else edits often; tell the Colegio maintainer) |
| `src/application/interfaces/repositories.py` | one new interface `IUnivRepository` added to `IRepository` | Low |
| `api/main.py` | one `include_router` | Low |
| `frontend/src/App.tsx` | one block of `/universidad/*` routes | Low |
| `frontend/src/pages/Login.tsx` or `Home.tsx` | a redirect or link to `/universidad` for a **student of the University level** only (FR-057) — **only if the owner approves** | Low |
| `src/infrastructure/persistence/engine_differences.py` | only if R-2 shows the parity check needs it | Low |
| `frontend/vercel.json` | only if R-3 shows a CSP that blocks the embed | Low |
| `frontend/src/i18n/index.ts` | one line merging the `universidad` namespace | Low |
| the three shared test files named below | extended, no assertion edited (SC-007) | Low |

Besides these, three shared test files are extended (`tests/unit/test_architecture_layers.py`, `tests/unit/infrastructure/test_spec002_schema_version.py`, `tests/unit/application/test_repository_contracts.py`) and the `universidad` i18n namespace is merged by one line in `frontend/src/i18n/index.ts` (R-5 confirms where). Nothing else outside the University files is edited. `.claude/plans/separacion-colegio-universidad.md`
and `.claude/tools/bank/check_isolation.py` are local and unversioned; the plan's C4 now names
the `univ_` tables.

## Data Model

Twelve tables. Ids are `SERIAL` / `INTEGER PRIMARY KEY AUTOINCREMENT` as `exam_templates` does, **except in the four tables whose key is composite or natural** (`univ_enrollments`, `univ_resource_views`, `univ_quiz_items`, `univ_item_keys`), which have no `id`. `ref` = foreign key to a `univ_` table. A column that holds a user id (`teacher_id`, `user_id`, `released_by`) is a plain integer with **no foreign key to `users`** (D12): no University row constrains the Colegio table, and the Colegio path that deletes a teacher is unaffected.

**Times.** Every timestamp is written by the code, in UTC without zone (`YYYY-MM-DD HH:MM:SS`), as a bound parameter, and every comparison is against a parameter too — never the engine's `now()` or `CURRENT_TIMESTAMP`, which the two engines store and compare differently. The 15-second grace is added in Python. `DEFAULT CURRENT_TIMESTAMP` stays on `created_at` only as a fallback of the same shape.

| Table | Columns (beyond the id) | Keys and indexes |
|---|---|---|
| `univ_courses` | `teacher_id` (D12), `code`, `name`, `term`, `invite_code`, `invite_revoked_at`, `created_at` | UNIQUE (`teacher_id`, `code`, `term`); UNIQUE (`invite_code`). No format CHECK on a code: its alphabet and length are checked in the service (a `GLOB` and a `~` behave differently) |
| `univ_enrollments` | `course_id`, `user_id`, `display_name` null (copy of the student's own, D12; no length CHECK — the code trims it to 120), `student_code` NOT NULL (CHECK length 1–40, typed by the student, correctable by the teacher, FR-056), `enrolled_at`, `removed_at` | PK (`course_id`, `user_id`); index (`user_id`); index (`course_id`, `student_code`) — not unique, so a duplicate is flagged to the teacher and never blocks a student (a unique key could not be loosened without a migration) |
| `univ_units` | `course_id`, `position`, `title`, `published`, `created_at` | index (`course_id`, `position`). **Never deleted**: unpublished instead (FR-015) |
| `univ_topics` | `unit_id`, `position`, `title`, `published` (default 1), `created_at` | index (`unit_id`, `position`). **Never deleted**: unpublished instead |
| `univ_resources` | `unit_id`, `topic_id` null, `position`, `kind` (`youtube`/`pdf`/`link`), `title` null (a video needs none; FR-059 asks for one in the service), `youtube_id` (11) null, `url` null (≤ 2000, `https://`), `created_at`; CHECK a video has `youtube_id` and no `url`, the other kinds the reverse | index (`unit_id`, `topic_id`, `position`) |
| `univ_resource_views` | `resource_id` (**ON DELETE CASCADE**), `user_id`, `seen_at` | PK (`resource_id`, `user_id`) |
| `univ_items` | `course_id`, `unit_id` (RESTRICT), `topic_id` null (RESTRICT), `item_key` (≤ 64; the JSON field is still `key`, FR-022), `position` (order in the file, FR-034), `kind`, `answer_type`, `statement`, `options` JSON null, `fixed_order`, `explanation`, `source` null (≤ 120), `figure` null (relative path of a WebP, ≤ 200, FR-054), `points`, `retired_at`, `created_at` | UNIQUE (`course_id`, `item_key`); index (`unit_id`, `topic_id`, `kind`, `position`); CHECK `kind`, `answer_type`, `points` 1–10. **No key material**: the answer lives in `univ_item_keys` |
| `univ_item_keys` | `item_id` (ref `univ_items`, RESTRICT), `correct_index` null, `expected_value` null, `tolerance_kind` null, `tolerance` null, `expected_unit` null, `unit_aliases` JSON null (≤ 10 spellings) | PK (`item_id`) — one row per item, 1:1; CHECK exactly one of `correct_index`, `expected_value` is not null. **Read only by the grading code** (FR-058); no UPDATE path |
| `univ_quizzes` | `course_id`, `unit_id` null (RESTRICT), `title`, `instructions`, `time_limit_min`, `max_attempts`, `opens_at`, `closes_at`, `release_mode`, `shuffle_items`, `shuffle_options`, `status` (`draft`/`published`/`closed`), `closed_at`, `created_at` | index (`course_id`, `status`). **No `teacher_id`**: the owner of a quiz is its course's `teacher_id` |
| `univ_quiz_items` | `quiz_id`, `item_id` (RESTRICT), `position`, `points` | PK (`quiz_id`, `item_id`) |
| `univ_submissions` | `quiz_id`, `user_id`, `attempt_no`, `status` (`in_progress`/`submitted`/`expired`), `started_at`, `deadline_at`, `submitted_at` null (stays null when the attempt expired), `item_order` JSON (`[{"item_id": 7, "opts": [2, 0, 1]}, …]`: the item order **and** each choice item's option permutation, FR-040), `score_points` null, `max_points`, `grade_tenths` null (0–50), `released_at`, `released_by` | UNIQUE (`quiz_id`, `user_id`, `attempt_no`) |
| `univ_responses` | `user_id`, `item_id`, `context` (`practice`/`quiz`), `submission_id` null, `request_id` null, `selected_index` null, `numeric_text` null (CHECK length ≤ 200; the API cuts longer text, FR-030), `numeric_value` null, `unit_text` null (CHECK length ≤ 40), `is_correct` null until graded, `points_awarded` null until graded, `answered_at` | UNIQUE (`submission_id`, `item_id`) and UNIQUE (`user_id`, `request_id`) — plain, not partial: a NULL is distinct in both engines, so a practice row (no submission) and a row without request id never collide; CHECK `(context = 'quiz' AND submission_id IS NOT NULL) OR (context = 'practice' AND submission_id IS NULL)`; CHECK `selected_index IS NOT NULL OR numeric_text IS NOT NULL` (SC-005); index (`user_id`, `item_id`, `answered_at`) |

**Why no partial unique indexes.** `db_sync_check.py` compares an index's columns and uniqueness but not its `WHERE`, and `ON CONFLICT` would have to repeat the predicate on each engine. Plain UNIQUE keys plus CHECKs say the same thing and are compared.

**Deleting (SQLite does not enforce foreign keys here).** There is no `PRAGMA foreign_keys` in the project and turning it on would change Colegio, so the declared actions are the PostgreSQL behaviour and **the service performs the same check on both engines**: units and topics have no delete path; an item is never deleted; a quiz that references an item, unit or topic blocks its removal; deleting a resource deletes its views in the same transaction. A resource's `topic_id` must belong to its `unit_id`, and an item's `topic_id` to its `unit_id` — checked in the service, since no composite key says it.

**Key separation (FR-058).** The student path reads `univ_items` only; the correct option, expected value, expected unit, accepted unit spellings and tolerance are in `univ_item_keys`, which one repository method reads for grading. A `SELECT` written for a student screen cannot return a key by construction; T011 fails if any other module names the table.

Invitation code (FR-010 … FR-013): a course holds one reusable `invite_code`. *Deactivate* sets
`invite_revoked_at`; *generate a new one* replaces `invite_code` and clears `invite_revoked_at`. A
redemption needs `invite_revoked_at IS NULL` and a match; every other case is the same 404, so a
replaced code is as unknown as a mistyped one. The code is never written to a log (FR-053).

Rules the schema carries: CHECKs for the enumerations and ranges; `grade_tenths` and `points`
are integers, so grading has no floating-point step; an item and its key have no UPDATE path (a wrong
item is retired and a corrected one imported under a new `key`, e.g. `…-v2`, FR-026); a submission's
`released_at` is set once (`WHERE released_at IS NULL`); a cleared answer in an open attempt deletes its row.

**RLS** (PostgreSQL only), in the same migration, for each of the twelve tables: `ALTER TABLE … ENABLE ROW LEVEL
SECURITY` and `REVOKE ALL … FROM anon, authenticated, service_role` on **that table and on its own sequence** (`univ_<table>_id_seq`, eight of them — the four tables without an `id` have none). Written table by table and sequence by sequence, **never** `ON ALL TABLES/SEQUENCES IN SCHEMA`, which would reach Colegio; each `REVOKE` sits in a `DO` block that first checks `pg_roles` for the role. No policy: the API
uses its own database connection and the Data API must reach nothing. The three roles are revoked
explicitly (R-7).

The `univ_` tables keep both protections, RLS and the `REVOKE`, so neither depends on default
privileges. Tables of other levels are outside this spec (D11).

A test reads the catalogue for every `univ_%` table (FR-002, SC-006). It asserts nothing about
other tables.

## API Contracts (summary; the router docstrings and pydantic models are the detail)

Student (`require_role("student")`, enrolment checked in the service):

| Method and path | Purpose | FR |
|---|---|---|
| `POST /api/universidad/enroll` `{code}` | redeem an invitation code | 012, 013 |
| `GET /api/universidad/courses` | my courses | 005 |
| `GET /api/universidad/courses/{id}/units` | published units with topics and resources | 015–019 |
| `POST /api/universidad/resources/{id}/seen` | mark a video seen | 020 |
| `GET /api/universidad/units/{id}/practice` | practice items, no keys | 034 |
| `POST /api/universidad/practice/answer` `{item_id, choice \| text, unit, request_id}` | answer and feedback | 035, 036, 037 |
| `GET /api/universidad/courses/{id}/quizzes` | open and past quizzes with my status | 039, 048 |
| `POST /api/universidad/quizzes/{id}/start` | start or resume an attempt | 040 |
| `PUT /api/universidad/submissions/{id}/answers/{item}` | autosave | 041 |
| `POST /api/universidad/submissions/{id}/submit` | submit | 042 |
| `GET /api/universidad/submissions/{id}` | status; once released, grade and points; per-item right/wrong and explanations only when the quiz is closed or the student has no attempts left | 043, 048 |

Teacher (`require_role("teacher")` + not observer + ownership in the service):

| Method and path | Purpose | FR |
|---|---|---|
| `POST/GET /api/universidad/teacher/courses`, `POST …/{id}/invite/regenerate` (new code), `DELETE …/{id}/invite` (deactivate) | courses and code | 009–011 |
| `GET …/courses/{id}/roster`, `DELETE …/roster/{user}` | roster | 014 |
| `…/units`, `…/topics` (create, patch, reorder, publish/unpublish — **no delete**), `…/resources` (create, patch, reorder, delete) | structure and resources | 015–018, 059 |
| `POST …/courses/{id}/items/preview` and `/items/import` | two-step import | 022–025 |
| `POST …/items/{id}/retire` | retire | 026 |
| `…/quizzes` (create, patch while draft), `POST …/{id}/publish`, `POST …/{id}/close` | quizzes | 038, 039 |
| `GET …/quizzes/{id}/results` | results | 045 |
| `POST …/quizzes/{id}/release` | release grades | 046 |

Student responses never carry `correct_index`, `expected_value`, `expected_unit`, `unit_aliases` or `tolerance*`; a schema test
walks every student response model for those names (SC-003).

## Algorithms (the parts that need a decision)

- **Numeric parse (FR-030)**: the text is cut at 200 characters before it is stored (`unit_text` at 40); grading: trim; reject empty or longer than 40 (so a stored 41–200-character text is marked wrong, never refused); one optional sign; digits with
  at most one decimal separator (`.` or `,`); optional exponent `e|E` sign digits. A string that
  contains both `.` and `,`, or more than one separator, is unreadable — this is how `1.000,5` is
  refused instead of guessed. `float()` of the normalised text; `nan`/`inf` rejected.
- **Tolerance (FR-031)**: `abs`: `|v−e| ≤ t`; `rel`: `|v−e| ≤ t·|e|`; explicit arithmetic with a documented epsilon of
  `1e-12·max(1,|e|)`, so a value typed exactly at the bound is right.
- **Unit (FR-032)**: normalise with NFKC, casefold and drop spaces; nothing else is merged, so the author lists
  the aliases (`m/s`, `m·s⁻¹`). No conversion.
- **Grade (FR-033)**: `grade_tenths = (100·score + max) // (2·max)`; shown as `g/10` with a decimal
  comma in Spanish.
- **Attempt start (FR-040)**: one transaction; select the in-progress attempt, else insert with
  `attempt_no = count+1` and rely on UNIQUE for a race (retry once).
- **Lazy closing and release (FR-043, FR-047)**: `finalize_due_attempts(quiz_ids)` and
  `release_due_quizzes(course_id)` run before the reads that show attempts, each as one guarded
  `UPDATE … WHERE status='in_progress' AND deadline_at < :cutoff` (`cutoff` = now − 15 s, computed in Python, so an attempt in its grace seconds is never expired) / `WHERE released_at IS NULL` —
  idempotent, no background task (R17). `finalize_due_attempts` always runs **before** `release_due_quizzes`, and no per-quiz «already released» mark exists, so attempts that close late are released at the next read. A manual close (FR-055) sets `status = 'closed'`, refuses
  `start` and runs `finalize_due_attempts` for that quiz at once, as `expired`. `release_due_quizzes`
  uses the same closed predicate as FR-048, never its own.
- **Quiz closed (FR-048)**: a quiz is closed when the teacher closed it (`status = 'closed'`) or
  `closes_at` plus the 15-second grace of FR-041 has passed, whichever is first; the check is
  `status = 'closed' OR now >= closes_at + 15 s` on the server's clock (`now` from Python).
- **Detail visible (FR-048, owner decision 2026-12-24, option a)**: per-item right/wrong **and** the explanations are
  shown only when `quiz closed OR attempts remaining = 0`, where *attempts remaining* is `max_attempts` minus the
  student's attempts (an attempt in progress counts as used) and is 0 only when none is in progress. A released grade with
  attempts left shows the grade and points only, so a student cannot retry with the item results of the last attempt. **Residual
  risk, accepted by the owner:** a student who has used every attempt may pass explanations to a classmate who has not. The result model
  carries `items[].is_correct` and `explanation` only when the predicate is true; the schema test of SC-003 walks the open,
  open-with-no-attempts-left and closed shapes and finds the key in none.
- **Unit match (FR-032)**: the same normalisation is applied to the expected unit, to each alias and
  to the typed unit; the author's list is the only equivalence (`N/C` and `V/m` are two entries).
- **Shuffle (FR-034, FR-040)**: server-side; the quiz's item order **and each choice item's option permutation** are stored in `item_order`, so a reload or a second tab shows the same order; options are sent as
  opaque positions so the client returns the original index.
- **Publishing (FR-039)**: refused while any item of the draft is retired; the teacher removes it first.
- **Re-enrolment (FR-014)**: a removed student who redeems again keeps their original `enrolled_at`; `removed_at` is cleared and the new student code is stored.

## Content production (delivery UC, beside U1–U5)

The first three courses get their items from the owner's workshops and notes (D10), handed over one
course at a time. Nothing is invented. The work lives in `.claude/work/universidad/<course>/`
(local, unversioned) and its output is a file of the single format, `univ-items-v1`:

```text
owner's material → intake (what each workshop point is, kept as `source`) → drafts/*.univ-items.json
   → check_items.py (format, LaTeX, duplicates, key position, tolerance rules)
   → numeric key by code (sympy / numpy, script kept in drafts/checks/)
   → strip_key.py → blind verifier (opus) → compare_blind.py → ready/*.univ-items.json
   → import preview in the teacher screen (U2) → the owner confirms
```

Models (skill `modelo-por-tarea`): Opus for the data design, the RLS and the blind verification of
every key; Sonnet for intake, drafting and the standard implementation. An item the verifier cannot
solve with high confidence waits in `duda` and does not reach `ready/`.

The skills `univ-bank-create`, `-audit`, `-revise`, `-calibrate`, `-sources`, `-figures` and
`-conventions` and the agents `univ-item-author`, `univ-blind-verifier` and `univ-calibration-analyst`
were adjusted on 2026-12-24 to this flow (local files). `calibrate` keeps only a stub: ELO is out of
scope for February.

## Research items (R-1, R-1b and R-2 by 27 Dec because they gate U1a; the rest during U1a/U1b; recorded in `research.md`)

- **R-1** (answered in `research.md`) How the migration is selected and counted: `MIGRATION_SOURCES_DIGEST` and the version row;
  `SCHEMA_VERSION` is 22 (D13).
- **R-1b** (answered: it runs no DDL and writes no row; a defect in 22 cannot be fixed by editing 22 — `research.md`) What the previous build does when the highest row of `schema_versions` is 22 (does it run
  its migration again, and does it write a row 21?): it decides how migration 22 is rolled back.
- **R-2** (answered: a mixin is invisible unless the script is extended; uniqueness must be `CREATE UNIQUE INDEX`; `WHERE`, CHECK and REFERENCES are not compared — `research.md`) How `scripts/db_sync_check.py` discovers tables, columns and indexes of a migration
  written in a mixin, and whether partial unique indexes are compared.
- **R-3** Whether any Content-Security-Policy applies to the frontend (none found in
  `frontend/vercel.json` on 2026-12-24); if one is added, `frame-src https://www.youtube-nocookie.com`.
- **R-4** The rate limiter's API (`api/rate_limit.py`) and the limits that suit autosave (about one
  write per second per student) given the five-connection pool.
- **R-5** How `MathContent` handles options and explanations inside buttons and feedback.
- **R-6** How a bank figure (`image_url`, WebP under `items/assets/`) reaches the browser today and
  whether the same route can serve an `univ_` figure without touching the Colegio one; the answer
  decides how a `univ_` figure is served and whether access is limited to enrolled students (the `figure` column exists in migration 22 either way).
- **R-7** Default privileges and owner role of the migration connection: checked by the owner before
  the merge; the result is kept outside the repository.

## Migration 22 and the schema freeze (agreed 2026-12-24, renumbered 2026-12-29)

Render deploys `main` by itself and the migration runs as part of the start (R17: not inside a request).
So the migration is the riskiest merge of the feature and it goes first, alone and complete:

- **Content of 22**: the twelve `univ_` tables of § Data Model with every column, CHECK and index,
  RLS enabled, and `REVOKE ALL` for `anon` and `authenticated` on each table and each SERIAL sequence,
  on both engines. Nothing else: no course methods, no router, no screen. Additive and idempotent;
  no existing table, column or index changes (FR-001, SC-004).
- **Before it is written** (T062, Opus): every FR, scenario and API row of U2–U5 is matched to the
  column or index that serves it; whatever would force another migration is found and fixed in the
  plan now. The decisions that touch the schema were closed by the owner on 2026-12-24: D12 (no foreign
  key to `users`; the name copied to the enrolment), `student_code` on the enrolment, and the optional `figure` of an item.
- **Gates**: pull request ready **3 Jan**; the owner takes the backup (`docs/respaldos-fases.md`) and
  runs `scripts/rehearse_migration.py` on a copy (T063), merges **4 or 5 Jan**; after the deploy the
  owner (or the agent, read-only, if asked) checks production (T064). It must be on `main` before
  **6 Jan**.
- **Freeze, 6 – 25 Jan**: no schema change by anyone. A column that U2 or U3 discovers it needs waits
  for a migration **after 25 Jan** (window 26 – 28 Jan, with its own backup and rehearsal); after
  28 Jan no migration before 8 Feb. U3 therefore writes its data access first (21 – 25 Jan) so a gap
  shows inside the freeze. Colegio took 21 (`c05150fb`, 2026-12-29), so this one is 22; a later migration takes the next free number (**23**), agreed with the Colegio maintainer first
  (owner, 2026-12-29).
- **Rehearsal on a copy of production (T066), before 4 Jan**: restore the backup of T063 into an
  empty scratch PostgreSQL with `scripts/rehearse_migration.py --dump … --scratch-url …` (it restores,
  migrates twice, checks that the second run changes nothing, and smokes the API with
  `RUN_MIGRATIONS=0`), or — if the owner approves its cost — a Supabase branch of the production
  project. It records how long 22 takes and runs the T064 queries on the copy.
- **Rollback, written down in `research.md` before the merge (T066)**: the migration is additive.
  (1) Redeploy the previous build; **R-1b is mandatory before the merge**: what that build does when
  the highest `schema_versions` row is 22. (2) The twelve tables stay, empty and with RLS, and
  harm nothing. (3) Only if the owner decides to remove them: `DROP TABLE` of the twelve `univ_`
  tables in reverse dependency order and removal of the row of version 22 **only**, run by the owner after a
  backup, never by an agent; rows written meanwhile are lost, so (3) is for the first hours only. **The row of version 21 is Colegio's: no rollback deletes or edits it, and no `DELETE` on `schema_versions` uses a range (`>=`).**

## Architecture guard (FR-008, T011)

A test reads the source of every University module (`src/domain/universidad/`,
`src/application/services/univ_*`, `src/infrastructure/persistence/univ_*`, `api/routers/universidad.py`)
and extracts the table names of every SQL string. **Allowed**: `univ_*`, and `users` only inside the
one repository method that reads the authenticated user's own row by id. **Anything else fails**, so
the guard is an allowlist, stricter than the owner's list; the owner's list is also asserted name by
name (`sessions`, `courses`, `groups`, `group_invitations`, `enrollments`, `items`, `attempts`,
`student_topic_elo`, `student_course_topic_elo`, `diagnostics`, `lesson_*`, `exam_*`,
`student_imports`, `student_import_rows`, `student_identifications`, `weekly_rankings`, `achievements`,
`pvp_*`, `procedure_*`) so the intent is on record. It also fails on a `JOIN users` and on a
foreign key from a `univ_` table to a table that is not a `univ_` table. **Key table (FR-058)**: it also fails if any module other than the grading read method of `univ_postgres.py`/`univ_sqlite.py` and the item-import writer names `univ_item_keys`, and if a student-route module (`api/routers/universidad.py` student routes, the student use cases of `univ_service.py`) calls a repository method that reads it other than through grading.

## Merge coordination (agreed 2026-12-24)

1. The owner merges University work when it is ready; the Colegio maintainer rebases on top of it.
2. If both are going to touch the same shared file, each tells the other before starting.
3. Migration numbers: 21 is Colegio's, 22 is the University's; the next one is agreed before it is taken. Nobody changes the
   schema from 6 to 25 Jan.
4. Every merge to `main` deploys at once: University code merged before 8 Feb is live, though no
   course exists until a teacher creates one.

## Timeline (targets; 46 days, holidays included)

| Delivery | Dates (2026-27) | Exit criterion |
|---|---|---|
| F0 spec, plan, tasks | 24 – 28 Dec | docs pull request opened 25 – 26 Dec and merged by 28 Dec; every decision that fixes the schema is closed (2026-12-24); T062 reviewed by the owner; R-1, R-1b, R-2 answered (T001) |
| **U1a** migration 22 | 28 Dec – 3 Jan | pull request ready **Sun 3 Jan**: `db_sync_check.py` green; T009 RLS test green on PostgreSQL; T005 snapshot of every existing table unchanged (SC-004); T011 guard green; SC-009 |
| **Merge of 22** | 4 – 5 Jan, **before Wed 6 Jan** | the owner: backup (`docs/respaldos-fases.md`) done (T063); rehearsal of 22 on a copy of production and the written rollback (T066); R-1b answered; merge; read-only check of production (T064) |
| **Schema freeze** | 6 – 25 Jan | no migration by anyone |
| **U1b** courses and enrolment | 6 – 10 Jan | ownership and enrolment tests green; no migration |
| **U2** content | 11 – 20 Jan | ownership tests green; import of the owner's real file of items previews without errors |
| **U3** answering | 21 – 31 Jan | data access first (21 – 25 Jan); grading unit tests (boundaries) and both-engine tests green; SC-003 scan 0 occurrences |
| Migration window | 26 – 28 Jan, only if needed | one migration, number **23**, with its own backup and rehearsal |
| **U4** screens | 1 – 4 Feb | `pnpm run build`; Playwright for the student path and the teacher path; 375 px and 1280 px checked |
| **UC** content (beside U1–U5) | 4 Jan – 5 Feb | per course: a first quiz's worth of exam items and at least 5 practice items per topic, each with source, code check and blind verification (SC-008); the import preview shows no error |
| **U5** hardening | 5 – 6 Feb | rate-limit and log tests; load rehearsal (SC-002); final backup by the owner |
| Last merge and deploy | by Mon 8 Feb | the owner merges; practice is open to students |

**If time runs short, cut in this order**: topics (keep units), autosave's rate-limit polish,
per-item statistics in the results. Never cut: grading tests, RLS, the key never reaching the
browser, release control.

## Risks

1. **Shared-file conflicts** — mitigated by the contact list, the agreed merge order (22 first within the University work, the
   Colegio maintainer rebases on it) and a rebase on `origin/main` before every delivery.
2. **Time**: six deliveries in 46 days with the gates of the process — mitigated by independent
   deliveries and the cut order above.
3. **Pool of 5 connections under a quiz peak** — autosave rate limit, short transactions, load
   rehearsal before the merge.
4. **Immutable items**: a wrong key means retiring and re-importing; a regrade is out of scope. The
   import preview and the LaTeX render in the preview are the defence.
5. **Content arrives late or thin**: the owner hands the workshops over per course; Electromagnetismo
   and Física de ondas probably need figures (FR-054). Mitigation: intake per course as soon as the
   material arrives; the cut order puts a smaller first quiz before a later date.
6. **A failed migration blocks the deploy**: mitigated by an additive, idempotent migration, T008/T009 on
   both engines, the rehearsal on a copy, the backup before the merge, and a known rollback (R-1b).
7. **A column forgotten before the freeze**: 6 – 25 Jan allows no migration. Mitigated by T062 (Opus
   review of every FR against the tables), by writing U3's data access first, and by the 26 – 28 Jan
   window; after it, a gap means a workaround in code, not a column.
8. **University code is live as soon as it is merged** — accepted by the owner (2026-12-24), with no
   switch. The condition is FR-057: no screen that exists today links to `/universidad` (except the one
   entry the owner picks, for University-level students), and every University route requires the
   University level or an approved non-observer teacher. Two tests keep it (T067, T010).
9. **Data semantics for the later analysis** — responses keep the original option index and the raw
   typed text, so a later model can re-grade; nothing is derived-only.

---

description: "Task list for spec 010 — University level (draft for the owner's review)"
---

# Tasks: University Level — Courses, Videos, Practice and Graded Quizzes

**Input**: [spec.md](spec.md), [plan.md](plan.md)

**Tests are MANDATORY** (constitution Principle I). Every FR and scenario has a test task that names
its IDs. Almost every requirement is `[CHANGE]`: its test is written first and **fails** before its
implementation task. The one `[AS-IS]` requirement (FR-007) is pinned in Phase 2 and must **pass
on the unchanged code**.

**Format**: `[ID] [P?] [Delivery] Description` — `[P]` = parallel (different files). Test files
are named for the delivery: `test_spec010_u1_*.py` …

**Gates the owner holds** (not tasks): approval of this docs PR; the backup and rehearsal before the merge of migration 22 (T063); the merges of 4 – 5 Jan and every later one; the redirect-or-link choice (T037); the handing over of
each course's workshops and notes (D10); every merge and deploy.

## Phase 1: Setup

- [x] T001 (done 2026-12-24, `research.md`: R-1, R-1b, R-2) Read `scripts/db_sync_check.py` and `schema_version.py`; write `research.md` (by 27 Dec: it gates U1a) answering R-1, R-1b (what the previous build does when the highest `schema_versions` row is 22: it decides the rollback) and R-2 (how a migration written in a mixin is discovered and counted; partial unique indexes).
- [ ] T002 [P] (R-7's read-only part is done; the hosting facts are kept outside the repository) Answer R-3 (CSP/frame-src for the embed), R-4 (rate limiter API and limits), R-5 (`MathContent` in buttons), R-6 (how a figure is served) and R-7 (default privileges of the production migration role, by a read-only query) in `research.md`.
- [x] T003 Confirm with the owner the four `[NEEDS CLARIFICATION]` (FR-010, FR-012, FR-032, FR-048) and fold the answers into the spec — **done 2026-12-24** (FR-010 reusable code, FR-012 University level only, FR-032 normalised text with a list of accepted units, FR-048 explanations only after the quiz closes). The new paths of U1 are added to § Code Scope by the U1 pull request.
- [x] T003b Resolve FR-014 and FR-054 with the owner — **done 2026-12-24**: a removed student may redeem again; `figure` is optional and is in migration 22 (D15).

## Phase 2: Pin Current Behaviour (Blocking)

- [x] T004 [P] Characterization test for FR-007 in `tests/integration/test_spec010_pin_catalogue.py` — reuse the existing spec 001 FR-028k test if its assertions prove it (record it), else write one: a Colegio student's `/student/courses` has no University-block course. **Passes on unchanged code.**
- [x] T005 [P] Snapshot test for FR-001 / SC-004 in `tests/integration/test_spec010_pin_schema.py`: records the columns, types and indexes of every table that exists today, on both engines; run it green before U1 and again after.
- [x] T006 Run T004 and T005 on the unchanged code; record the green run here. **Green on `af24e10f`,
  2026-12-29: 4 passed, SQLite and local PostgreSQL 17.**

**Checkpoint**: today's behaviour pinned.

## Phase 3: U1a — Migration 22 (28 Dec – 3 Jan)

**Goal**: one migration, number 22, that creates all twelve `univ_` tables complete — every column and index of plan § Data Model, RLS enabled, `REVOKE` for `anon` and `authenticated` on tables and sequences — on both engines, and nothing else. **Pull request ready on Sun 3 Jan**; the owner takes the backup and rehearsal (T063), merges on 4 or 5 Jan; it is on `main` before **6 Jan**. From 6 to 25 Jan nobody changes the schema (D13).

### Tests (write first; they fail)

- [x] T008 [P] [U1a] `tests/integration/test_spec010_u1_schema.py` — FR-001, SC-004, SC-009: on both engines every `univ_` table exists with every column, CHECK and index of the plan; the T005 snapshot of every other table is unchanged; a start at version 21 creates the twelve tables and no other object; a second start at version 22 issues no DDL; `db_sync_check.py` passes.
- [x] T009 [P] [U1a] `tests/integration/test_spec010_u1_rls.py` — FR-002, SC-006: on PostgreSQL every `univ_%` table has `relrowsecurity`, no policy, no grant to `anon`/`authenticated`, and the same for each of their sequences (skips without `POSTGRES_TEST_DATABASE_URL`, as the suite does). It asserts nothing about tables of other levels (D11).
- [x] T011 [P] [U1a] `tests/unit/test_architecture_layers.py` (extend) — FR-008, **FR-058 (no student route reads `univ_item_keys`: only the grading read method and the import writer may name it)**, the guard of plan § Architecture guard: an allowlist of table names (`univ_*`, and `users` only in the one method that reads the authenticated user's own row by id); the owner's list asserted name by name; no `JOIN users`; no foreign key from a `univ_` table to a non-`univ_` table.

- [x] T068 [P] [U1a] `tests/integration/test_spec010_u1_schema.py` (part of T008) — D16: on both engines `numeric_text` accepts 200 characters and refuses 201, `unit_text` 41; `univ_responses` refuses a quiz row without submission, a practice row with one, and a row with neither choice nor text; two practice rows with a NULL submission or request id do not collide; `univ_item_keys` refuses a row with both or neither of `correct_index` and `expected_value`; `univ_resources.title` accepts NULL; a video holds `youtube_id` only and a `pdf` or `link` an `https://` `url` only (D17).

### Implementation

- [x] T062 [U1a] **Schema completeness review (Opus), before T013 — done 2026-12-24; the owner accepted its findings (D16).** For each FR, scenario and API row of U2–U5, name the column or index that serves it; list whatever would force a later migration and fix the plan, not the migration. The owner confirmed D12, `student_code` and `figure` on 2026-12-24; the result of this review goes to the owner before T012.
- [x] T012 [U1a] Raise `SCHEMA_VERSION` to **22** and record the digest (`schema_version.py`, `tests/unit/infrastructure/test_spec002_schema_version.py`).
- [x] T013 [U1a] `univ_schema.py`: the twelve tables **complete** exactly as plan § Data Model after D16 — including `univ_item_keys`, `univ_items.item_key` and `position`, `created_at` on units, topics, resources and quizzes, `univ_topics.published`, `univ_enrollments.display_name` and `student_code`, `univ_items.figure`, no `univ_quizzes.teacher_id`, plain UNIQUE keys plus the CHECKs, `ON DELETE CASCADE` only on `univ_resource_views.resource_id` — idempotent and additive; no foreign key to `users`; RLS and a `REVOKE` for `anon`, `authenticated` and `service_role` written table by table and sequence by sequence (never `ON ALL … IN SCHEMA`), each inside a `DO` block that checks `pg_roles` (PostgreSQL).
- [x] T014 [U1a] One call in `_migrate_db` of both repositories and the schema mixin that holds the DDL only (no course methods, no router). Per R-2: one literal `CREATE TABLE` string per table; **every unique key as `CREATE UNIQUE INDEX IF NOT EXISTS`** (a table-level `UNIQUE` is not compared); the new method names added to `_MIGRATION_METHODS`; and `scripts/db_sync_check.py` extended to parse `univ_schema.py` (approved by the owner, 2026-12-24), with a test (in T008) that both catalogues contain exactly the twelve `univ_` tables — otherwise the check passes without seeing them. CHECK, `REFERENCES` and `ON DELETE` are not compared by the script: T008/T068 test them by behaviour.
- [ ] T017 [U1a] Run `db_sync_check.py`, the two-engine tests, T005 again and T009; record the output. Open the pull request by 3 Jan.
- [ ] T063 [Owner] Before the merge: the backup of `docs/respaldos-fases.md` (`scripts/backup_phase.py backup`, then `verify`, label «antes de la migración 22») and `scripts/rehearse_migration.py` on a copy; record both. Merge 4 or 5 Jan, **only after T066 and R-1b**.
- [ ] T066 [Owner, with the agent] **Rehearse 22 on a copy of production before 4 Jan and write down the rollback.** Rollback per `research.md` R-1b: redeploying the previous build is safe (version row 22 ≥ 21 → no DDL); a defect in 22 is fixed by a later number, or — only while the `univ_` tables are empty — by `DROP` of the twelve tables plus `DELETE FROM schema_versions WHERE version = 22` after a backup; rehearse both. Never delete or edit the row of version 21 (Colegio's). Restore the backup of T063 into an empty scratch PostgreSQL with `scripts/rehearse_migration.py` (or a Supabase branch, if the owner approves its cost); record the time 22 takes, that run 2 changes nothing, and the T064 queries on the copy. Write the rollback of plan § Migration 22 in `research.md`, with R-1b answered.
- [x] T064 (done 2026-12-31) [Owner or agent, read-only] After the deploy: production has the twelve `univ_` tables, RLS on, no privilege for `anon`/`authenticated`, `schema_versions` at 22, and every other table unchanged (the T008/T009 queries, run once on production).

**Checkpoint**: U1a closed — migration 22 on `main`, backup and rehearsal recorded, production checked.

## Phase 3b: U1b — Courses and enrolment (6–10 Jan, no migration)

**Goal**: a teacher can create a course; a student can join by code. Everything runs on the tables of migration 22.

### Tests (write first; they fail)

- [ ] T007 [P] [U1b] `tests/unit/domain/universidad/test_invitation.py` — FR-010, FR-013: alphabet without look-alikes, 8 characters, the generator is `secrets`-based.
- [ ] T010 [P] [U1b] `tests/api/test_spec010_u1_courses.py` — FR-003 … FR-006, FR-009 … FR-014, FR-056, FR-057, US1-AS1 … US1-AS5: roles, 404 on a foreign course, names from the enrolment copy only (never username; «Estudiante sin nombre» when none); **one reusable code per course** (two students redeem the same code), deactivate stops it at once, a new code replaces the old one, and no code works between deactivating and generating; enrol once; identical refusal for unknown, deactivated and replaced codes; a student of Colegio, Concursos or Semillero gets 403 before the code is looked up; roster and removal keep responses; **the student code** is required at redemption (refused when missing), shown to the teacher of the course only, correctable by the teacher, and a duplicate in a course is flagged, not refused; a removed student who redeems again is enrolled again (US1-AS5); every student route answers 403 to a student who is not of the University level.
- [ ] T067 [P] [U1b] `tests/unit/test_spec010_no_colegio_links.py` — FR-057: no file of `frontend/src` outside `pages/Universidad/`, `api/universidad.ts`, the i18n namespace and `App.tsx` contains a link to `/universidad`, except the one entry the owner chooses (T037), which renders only for a student of the University level.

### Implementation

- [ ] T014b [U1b] `univ_sqlite.py` and `univ_postgres.py` mixins with the course, enrolment and roster methods and the one method that reads the authenticated user's own row, identical signatures (R1, R3, R4).
- [ ] T015 [U1b] `domain/universidad/invitation.py`; `univ_service.py` (courses, redeem, roster); `IUnivRepository` in `repositories.py` (contract test `tests/unit/application/test_repository_contracts.py`).
- [ ] T016 [U1b] `api/routers/universidad.py` (courses, redeem, roster), `api/schemas/universidad.py`, `include_router` in `api/main.py`.
- [ ] T017b [U1b] Run the two-engine tests and T005 again; record the output.

**Checkpoint**: U1b closed — fill the traceability rows of U1a and U1b, mark both `closed`.

## Phase 4: U2 — Content (11–20 Jan)

**Goal**: a teacher structures a course, attaches videos and imports items.

### Tests

- [ ] T018 [P] [U2] `tests/unit/domain/universidad/test_youtube.py` — FR-017: each accepted form, and every refusal (playlist only, 10 or 12 characters, other hosts, `javascript:`).
- [ ] T076 [P] [U2] `tests/unit/domain/universidad/test_links.py` — FR-059: accepted `https` addresses; refused `http`, `javascript:`, `data:`, no host, user name or password, over 2000 characters, missing title.
- [ ] T019 [P] [U2] `tests/unit/domain/universidad/test_items_import.py` — FR-022, FR-024, FR-025: every field rule, each error with position and reason, all-or-nothing, relative tolerance on zero refused, duplicate options refused, `correct_option` not among options refused, `source` over 120 characters refused, more than 10 `unit_aliases` refused.
- [ ] T020 [P] [U2] `tests/integration/test_spec010_u2_content.py` — FR-015, FR-016, FR-018, FR-024 … FR-026, US2-AS1 … US2-AS3, US3-AS1 … US3-AS3, FR-059: units/topics/resources (video, PDF, link) in order, unpublished hidden from students, preview stores nothing, confirm is one transaction, re-import skips identical and refuses changed, retire keeps old quizzes.

### Implementation

- [ ] T021 [P] [U2] `domain/universidad/youtube.py`, `links.py`, `items_import.py`.
- [ ] T022 [U2] Repository methods (both engines) and service for units, topics, resources, item import and retire; endpoints in the router.
- [ ] T023 [U2] Teacher screens: courses, invitation code (create, deactivate, new code) and roster; units and topics, video, PDF or page by pasted link, import (upload → preview with rendered LaTeX → confirm), item list and retire — `frontend/src/pages/Universidad/teacher/`.
- [ ] T061 [P] [U2] `tests/api/test_spec010_u2_figure.py` — FR-054, FR-022: the import accepts only a `figure` of the form `univ_<course>/<name>.webp` and refuses any other path (a URL, `..`, another extension); an item's figure is shown with its statement and does not reveal the key.
- [ ] T024 [P] [U2] `frontend/e2e/spec010-teacher-content.spec.ts` — FR-050, US2-AS1, US3-AS1.

**Checkpoint**: U2 closed. Gate: the owner's real items file previews without errors.

## Phase 5: U3 — Answering (21–31 Jan)

**Goal**: practice with feedback; quizzes from assignment to a released grade.

### Tests

- [ ] T025 [P] [U3] `tests/unit/domain/universidad/test_grading.py` — FR-029 … FR-033: choice; numeric forms (`2,5`, `2.5`, `1,5e-3`, `1.000,5` unreadable, 41 characters, `nan`, `inf`, empty); `abs` and `rel` at, just inside and just outside the bound; unit required, alias, case, spaces, missing; accepted units listed by the author (`N/C` with `V/m`; `m/s²` with `N/kg`) are right and an unlisted equivalent (`kN/C`, `J/(C·m)`) is wrong, with no conversion; the grade for max 1, 3, 7, 10 and every score, and the half-up cases (0 → 0, max → 50).
- [ ] T026 [P] [U3] `tests/api/test_spec010_u3_practice.py` — FR-027, FR-028, FR-034 … FR-037, US4-AS2, US4-AS3: no key, expected value, expected unit, `unit_aliases` or tolerance in any response (SC-003 scan), options shuffled unless `fixed_order`, feedback and explanation, unlimited tries, same `request_id` stores once, exam items refused, the stored row has choice/text, result and date (SC-005).
- [ ] T027 [P] [U3] `tests/integration/test_spec010_u3_quizzes.py` (both engines) — FR-038 … FR-048, FR-055, US5-AS1 … US5-AS4, US6-AS1 … US6-AS4: draft → publish freezes items; window; deadline = earlier of limit and close; second start returns the same attempt; autosave replaces and stamps; refused past deadline + 15 s; submit idempotent and returns status only; expiry closes lazily and grades saved answers; best attempt counts; before release only a status; after release grade + per-item right/wrong, no key, and **no explanation while the quiz is open** (US6-AS4: it appears once the teacher closes it or `closes_at` + 15 s passes); a manual close refuses new starts and expires the attempts in progress (FR-055); autosave stores no result and grading at submit or expiry fills `is_correct` and `points_awarded` (SC-005), in a response walked by the SC-003 scan in both states; manual release once, earlier times untouched, later attempts unreleased; `on_close` releases once.
- [ ] T028 [P] [U3] `tests/integration/test_spec010_u3_concurrency.py` — FR-040, FR-042: two simultaneous starts give one attempt; two simultaneous submits give one result.

### Implementation

- [ ] T029 [P] [U3] `domain/universidad/grading.py` (pure) — makes T025 pass.
- [ ] T030 [U3] Repository methods (both engines) for practice, quizzes, attempts, responses, lazy finalize and release, in short transactions; service; endpoints.
- [ ] T031 [U3] Teacher screens: quiz builder (items, points, window, limit, attempts, release mode), results table, release button — and a Playwright test `spec010-teacher-quiz.spec.ts` (FR-050, US6-AS1).
- [ ] T069 [U3] Lazy close and release: `finalize_due_attempts` uses `deadline_at + 15 s` (cutoff computed in Python) and runs before `release_due_quizzes`; no per-quiz «released» mark. Test: an attempt inside its grace seconds is not expired; an attempt that closes late is released at the next read (FR-041, FR-043, FR-047).
- [ ] T070 [U3] `item_order` stores each choice item's option permutation; a reload and a second tab show the same order (FR-040, US5-AS2).
- [ ] T071 [U3] Service checks that stand in for the foreign keys SQLite does not enforce, on both engines: no delete path for units and topics; deleting a resource deletes its views in one transaction; a resource's or item's topic belongs to its unit; publishing a quiz with a retired item is refused; a re-enrolment keeps `enrolled_at` (FR-014, FR-015, FR-020, FR-039).
- [ ] T072 [P] [U3] Test: the result of a submission carries per-item `is_correct` and `explanation` only when the quiz is closed or no attempts remain, never while attempts remain; the three shapes of SC-003 contain no key (FR-048, US6-AS1, US6-AS4, US6-AS5).
- [ ] T073 [U3] Importer and API: an item `key` already used in the course is refused with the `…-v2` hint; `numeric_text` is cut at 200 and `unit_text` at 40 before storing (FR-026, FR-030).
- [ ] T032 [U3] Run `db_sync_check.py`, all U3 tests on both engines; record the output.

**Checkpoint**: U3 closed.

## Phase 6: U4 — Student screens (1–4 Feb)

**Goal**: the path a student walks on 8 February.

### Tests

- [ ] T033 [P] [U4] `tests/api/test_spec010_u4_unit_view.py` — FR-019, FR-020, US4-AS1: each topic lists its resources before its practice items; «seen» stored once and not required for practice.
- [ ] T034 [P] [U4] `frontend/e2e/spec010-student-path.spec.ts` — FR-021, FR-023, FR-049, FR-051, US4-AS1: join by code → unit → video embed from `youtube-nocookie.com` only → practice item with LaTeX → feedback → quiz → pending status → released grade; at 375 px.
- [ ] T035 [P] [U4] `tests/unit/test_spec010_i18n.py` — FR-051: the `universidad` namespace has the same keys in `es` and `en`.

### Implementation

- [ ] T036 [U4] Student screens in `frontend/src/pages/Universidad/student/` (courses, units, unit with videos then practice, quiz attempt with autosave and countdown, grades), layout, `frontend/src/api/universidad.ts`, i18n namespace, `App.tsx` routes (D7).
- [ ] T037 [U4] Redirect or link from the existing home for University users — **ask the owner** whether it is a redirect or a link (plan § Shared files); shown only to a student of the University level (FR-057).
- [ ] T038 [U4] `pnpm run build`; check 375 px and 1280 px by hand and record it.

**Checkpoint**: U4 closed.

## Phase 7: U5 — Hardening (5–6 Feb)

- [ ] T039 [P] [U5] `tests/api/test_spec010_u5_rate_limits.py` — FR-052: redeem, practice answer, autosave and import are limited per account.
- [ ] T040 [P] [U5] `tests/integration/test_spec010_u5_logs.py` — FR-053: with log capture, no typed answer, student name or invitation code appears after a full flow.
- [ ] T041 [U5] Apply the limits (R-4) and log hygiene.
- [ ] T042 [U5] Load rehearsal of a quiz with 100 simulated students on a rehearsal deployment (pattern of `scripts/load_test_exam.py`; never production) — SC-002; record the numbers.
- [ ] T043 [U5] Security review of the diff (`/security-review`) and `/code-review`; fix what is real.
- [ ] T044 [U5] **Owner**: phase backup and `scripts/rehearse_migration.py` (`docs/respaldos-fases.md`, `docs/transfer.md`).

## Phase 8: Traceability and verification (before every code PR)

- [ ] T045 Fill `spec.md` § Traceability for the delivery's rows (test node ids and Playwright titles); no `PENDING` in a closed delivery; set its State to `closed`.
- [ ] T046 Review that each mapped test's assertions prove its requirement, not part of it.
- [ ] T047 Verify (AGENTS § Verify before saying «done»): `ADMIN_PASSWORD=testadmin123 python -m pytest tests/ --ignore=tests/e2e -q`; `python scripts/db_sync_check.py`; `python scripts/check_traceability.py --run`; `pnpm run build`; `black --check --line-length=100`; flake8; `python .claude/tools/bank/check_isolation.py` (local); `git diff --name-only origin/main` lists nothing under `items/bank/`, `items/source/` nor `items/id_manifest.json` nor `src/domain/bank/catalogue.py` (FR-001).
- [ ] T048 V1 smoke check (constitution § Stack): its modules import and its services construct, since a shared layer changed.
- [ ] T049 Rebase on `origin/main`; if `schema_version.py` moved, re-confirm the number with the owner before pushing.

## Phase 9: UC — Content (4 Jan – 5 Feb, beside U1–U5)

**Goal**: the three first courses have verified items, from the owner's workshops and notes, ready to import in `univ-items-v1` the day U2 closes.

**Rule**: nothing is invented (D10). Every item names its `source`; a numeric key is checked by code and by a blind verifier before it reaches `ready/`.

- [x] T050 [UC] Adjust the local skills `univ-bank-*` and the agents `univ-item-author`, `univ-blind-verifier`, `univ-calibration-analyst` to `univ-items-v1` and to the work folder flow (D9) — **done 2026-12-24** (local, unversioned).
- [x] T051 [UC] Adjust the local tools to the new format: `check_items.py` and `strip_key.py` for `univ-items-v1`; add `compare_blind.py`; add the University code paths to the `OWN` list of `check_isolation.py` — **done 2026-12-24**; each is replaced by the repository's own validator (`items_import.py`, `grading.py`) once T021 and T029 exist.
- [ ] T052 [UC] **Owner**: hand over the Electromagnetismo (2092610) workshops and notes. Then: intake (one row per workshop point, with its `source`) → `map.md` (units, topics) → drafts → checks → blind verification → `ready/`.
- [ ] T053 [UC] **Owner**: hand over the Ecuaciones diferenciales (2092620) material; same flow. The legacy `ecuaciones_diferenciales` bank is not reused.
- [ ] T054 [UC] **Owner**: hand over the Física de ondas (2090304) material; same flow.
- [ ] T055 [UC] For each course: numeric keys by code (`drafts/checks/` keeps each script), blind verification by `univ-blind-verifier` (opus), comparison with `compare_blind.py`; items it cannot settle wait in `duda`. A report per course in its work folder.
- [ ] T056 [UC] After U2: preview each course's `ready/` file in the teacher screen with the LaTeX rendered; the owner confirms the import. Record SC-008 (source, code check, blind agreement: 100 %).
- [ ] T065 [UC] Figure files: the WebP files of a course go to `items/assets/univ_<course>/` in their own pull request (own paths only, no Colegio file; `check_isolation.py` clean), after R-6 says how they are served.

**Checkpoint**: UC closed per course when T056 is done for it.

## Phase 10: Owner actions (not agent tasks)

- [x] T057 [Owner] Give the Colegio maintainer the notice — **done 2026-12-24**; confirmed (D13, D14).
- [x] T058 [Owner] `SCHEMA_VERSION` **22** is the University's — **done 2026-12-24** (D13), renumbered from 21 on 2026-12-29; T012 is unblocked.
- [x] T059 [Owner] FR-054 decided 2026-12-24: `figure`, optional, in migration 22 (unblocks T003b).
- [ ] T060 [Owner] Follow-up of D11, tracked outside this spec.
- [ ] T074 [Owner] Hosting configuration check, tracked outside the repository.
- [ ] T075 [Owner] Credential maintenance, tracked outside the repository.

## Dependencies and order

- T001–T003 → T004–T006 → T062 → U1a (T008, T009, T011 → T012–T014 → T017) → T063 (owner) → merge 4 – 5 Jan → T064 → U1b → U2 → U3 → U4 → U5; T045–T049 close every delivery.
- 6 – 25 Jan: no task changes the schema. A column found missing waits for the 26 – 28 Jan window or later, with its own backup and rehearsal.
- Inside a delivery: tests first (they fail), then the pure domain code, then repositories, then the router, then the screens.
- T044, T059, T060, T063, every merge and every deploy are the owner's. T062's result goes to the owner before T012; T066 is done with the owner before the merge of 22.
- UC runs beside U1–U5: T052 … T054 wait only for the owner's material; T056 waits for U2 (T022, T023).
- U4's student screens can start against U3's contracts once T030 is merged to the branch; U3's teacher screens (T031) can run beside T030.
- Parallel: all `[P]` test tasks of one delivery; the domain modules `grading.py`, `youtube.py`, `items_import.py`, `invitation.py` are independent files.

# AGENTS.md — Oulad

Operational rules for AI agents (Claude Code, Codex) and humans working in this repository.

**Read first:** [`.specify/memory/constitution.md`](.specify/memory/constitution.md). It holds the
principles, the non-negotiables, the agent rules and the governance. This file holds the
**how-to**: commands, patterns, file locations. Rationale and history live in
[`docs/arquitectura.md`](docs/arquitectura.md); the behaviour of a specced area lives in its
`specs/NNN-*/spec.md`. Where this file summarises a rule owned elsewhere, the owner wins.

Rule IDs (R1…, V2-R1…, D1…) are stable: code comments cite them. Never renumber; retire a rule
by marking it *Superseded*.

---

## Quickstart

### V2 — FastAPI + React (active)

```bash
# Backend
pip install -r requirements-api.txt
uvicorn api.main:app --reload --port 8000

# Frontend (pnpm, Node >= 22.13)
cd frontend && pnpm install --frozen-lockfile && pnpm run dev   # → http://localhost:5173
```

### V1 — Streamlit (frozen)

```bash
pip install -r requirements.txt
streamlit run src/interface/streamlit/app.py
```

Run from the **repo root**: `app.py` injects the root into `sys.path` before any `src.*` import.
V1 is frozen — see the constitution § Stack for what that allows.

### Deploy

**`main` is production.** A push or merge to `main` deploys: Vercel builds `frontend/` (project
`luislevelupelo`) and Render redeploys the API (`levelup-elo.onrender.com`), whose start runs
`scripts/migrate.py` against the production database. Agents never merge to `main`, never run a
migration against production and never claim one happened; they prepare the change and verify it
locally. Work reaches `main` through pull requests the owner merges. The redesign arrived from
the development copy `Ori-G-A/Oulad_redesing` through the checklist in
[`docs/transfer.md`](docs/transfer.md) — backup, rehearsal (`scripts/rehearse_migration.py`) and
host settings come before the merge. `render.yaml` and `frontend/vercel.json` describe the hosting;
the Render dashboard holds the settings the running service actually uses.

**Load rehearsal** (spec 006 LT): `python scripts/load_test_exam.py local --students 300` runs it
on a server and database of its own; `prepare` / `run` take a rehearsal deployment's URL and its
name in `--confirm`. It talks only HTTP, invents every account and refuses production
(`levelup-elo.onrender.com`, any `*.vercel.app`). Details: `docs/arquitectura.md` § Capacidad.

**Phase backups** (spec 006 BK): `python scripts/backup_phase.py backup --database-url … --out …
--label … --templates … --bucket --encrypt` copies the `public` schema and the bucket, recording in
the dump's own snapshot each table's rows and fingerprint and the phase's counts; `verify --backup …
--scratch-url …` restores it into an empty local database and compares. Only reads the source;
counts on screen, never student data. The day's runbook: [`docs/respaldos-fases.md`](docs/respaldos-fases.md).

### Verify before saying "done"

Bash / Git Bash / CI:

```bash
ADMIN_PASSWORD=testadmin123 python -m pytest tests/ --ignore=tests/e2e -q   # always
python scripts/db_sync_check.py          # if a repository changed (mandatory)
python scripts/validate_bank.py          # if items/ changed
python scripts/build_epa8_bank.py --check   # if items/ changed (spec 008 FR-012)
python scripts/build_olympiad_bank.py --check   # if items/ changed (spec 008 FR-039)
python scripts/build_saber11_bank.py --check    # if items/ changed (spec 008 FR-064)
python scripts/build_precalculo_bank.py --check  # if items/ changed (spec 008 FR-072)
python scripts/build_trigonometria_bank.py --check  # if items/ changed (spec 008 FR-076)
python scripts/build_semillero_bank.py --check   # if items/ changed (spec 008 FR-099)
python scripts/build_estadistica_bank.py --check  # if items/ changed (spec 008 FR-104)
cd frontend && pnpm run build            # if frontend/ changed
python scripts/check_traceability.py     # if specs/ or a test it cites changed (--run: also runs them)
black --check --line-length=100 src/ tests/ scripts/
flake8 src/ api/ tests/ scripts/ --max-line-length=100 --select=E9,F63,F7,F82
```

Windows PowerShell (the maintainer's local shell):

```powershell
$env:ADMIN_PASSWORD = "testadmin123"; python -m pytest tests/ --ignore=tests/e2e -q
python scripts/db_sync_check.py
python scripts/validate_bank.py
python scripts/build_epa8_bank.py --check
python scripts/build_olympiad_bank.py --check
python scripts/build_saber11_bank.py --check
python scripts/build_precalculo_bank.py --check
python scripts/build_trigonometria_bank.py --check
python scripts/build_semillero_bank.py --check
python scripts/build_estadistica_bank.py --check
Push-Location frontend; pnpm run build; Pop-Location
```

`$env:` sets the variable for the rest of the session; open a new shell (or
`Remove-Item Env:ADMIN_PASSWORD`) to clear it.

---

## Spec-driven development (Spec Kit)

### Installation in a clean clone

Supported version: **Spec Kit (`specify-cli`) 1.0.13**, recorded in `.specify/init-options.json`.

| Path | Versioned? | Contents |
|---|---|---|
| `.specify/` | yes | scripts (PowerShell), core templates, **project template overrides**, constitution, workflow |
| `.claude/skills/speckit-*` | **no** (`.claude/` is gitignored) | the Claude Code command skills |
| `.agents/` or Codex equivalents | no | only if the Codex integration is installed |

A clean clone has `.specify/` but **not** the commands. To get them:

```bash
uv tool install specify-cli==1.0.13                # PyPI; how the maintainer's copy was installed
specify integration install claude --script ps     # Claude Code: creates .claude/skills/speckit-*
specify integration install codex --script ps --force   # optional, Codex CLI (second integration)
```

Verify:

```bash
specify version                  # → 1.0.13
specify integration status       # → claude installed (and codex, if added)
specify check                    # → required tools found
```

Then in Claude Code the `/speckit-*` commands are available. Command availability per agent:

| Agent | How commands are invoked | Requires |
|---|---|---|
| Claude Code | `/speckit-specify`, `/speckit-clarify`, … (skills) | `specify integration install claude` |
| Codex CLI | the Codex integration's command files | `specify integration install codex` |
| Anything else | not supported here; follow the manual sequence below by reading `.specify/templates/` | — |

**Customized templates are preserved by living in `.specify/templates/overrides/`** — the first
layer of Spec Kit's template resolution, which `specify integration upgrade` and re-init do not
overwrite. Never edit the core files in `.specify/templates/` directly: an upgrade replaces them.
Current overrides:
- `overrides/spec-template.md` — EARS requirements tagged `[AS-IS]` / `[CHANGE]`, mandatory Out
  of Scope and Traceability sections.
- `overrides/tasks-template.md` — tests mandatory; `[AS-IS]` characterization tests pass on
  unchanged code, `[CHANGE]` tests fail first; traceability closing phase.

Check which file a template resolves to (PowerShell):
`. .\.specify\scripts\powershell\common.ps1; Resolve-Template -TemplateName tasks-template -RepoRoot (Get-Location).Path`

### Required sequence (manual — not enforced by tooling)

The bundled workflow `.specify/workflows/speckit/workflow.yml` runs only
specify → gate → plan → gate → tasks → implement. **It does not enforce this project's full
process.** Until that is automated, follow this sequence by hand, one commit per approved step:

| # | Step | Command | Gate before moving on |
|---|---|---|---|
| 0 | Survey (read-only) | — | `docs/sdd/<area>-survey.md` read by the owner |
| 1 | Specify | `/speckit-specify` | owner approves spec.md |
| 2 | Clarify | `/speckit-clarify` | every `[NEEDS CLARIFICATION]` resolved or deferred by the owner |
| 3 | Checklist | `/speckit-checklist` | all requirement-quality items pass |
| 4 | Plan | `/speckit-plan` | Constitution Check passes; owner approves |
| 5 | Tasks | `/speckit-tasks` | every Traceability row has a test task; on spec 001, the first-run review below |
| 6 | Analyze | `/speckit-analyze` | no CRITICAL findings |
| — | **Docs PR** | — | spec + plan + tasks, no code; owner merges |
| 7 | Implement | `/speckit-implement` | Phase 2 pins green on unchanged code before any refactor |
| 8 | Converge | `/speckit-converge` | no new gaps (loop 7 ↔ 8 until empty) |
| — | **Code PR** | — | no `PENDING` traceability rows; verification green; owner merges |

The traceability gates are checked in CI by `scripts/check_traceability.py` (job "Trazabilidad
spec → tests"): one row per FR and scenario, every cited test collected, passing and not skipped.
A requirement or scenario is recognised **whatever its Markdown formatting**: any line opening with
its ID followed by `[`, `:` or a dash defines it, and an ID mentioned anywhere else in the spec
(outside § Traceability and the appendix) must be defined — another spec's ID is written
"spec 001 FR-028m". Every spec declares a non-empty Code Scope whose entries each name a tracked
file. Then one of two rules applies (constitution 1.1.0, § Governance):

- **A spec delivered in steps** declares a `## Deliveries` table with a `Delivery` and a `State`
  column (`planned`, `in progress`, `closed`), and its § Traceability table has a middle
  `Delivery` column naming a declared delivery on every row. `PENDING` is accepted in rows of an
  open delivery on any PR, and rejected in a closed delivery on every PR. The PR that completes a
  delivery marks it `closed` and fills all its rows; the checker cannot tell which delivery a PR
  implements, so review checks that step and any change of state.
- **A spec without deliveries**: `PENDING` is accepted on a docs PR and rejected on any PR that
  is a **code change for the spec**, whatever its branch: one that changes a non-document file
  (not under `specs/` or `docs/`, not `.md`) matching the spec's `## Code Scope`, or a test file
  its § Traceability cites, or any non-document file together with the spec's own directory. The
  check is per spec, not per row: while such a spec has `PENDING` rows on the base branch, every
  PR that changes its code fails until the PR that closes them lands — so it carries one
  amendment in flight at a time.

**First-run review of `/speckit-tasks` (required checkpoint before committing spec 001's
tasks.md).** The upstream skill still says tests are optional unless requested; the overrides make
them requested, but generation compliance is unverified until this review passes. Check, and fix
tasks.md by hand where it fails:

1. Every FR and every acceptance scenario in spec.md maps to a concrete test task (reused or new)
   that names its IDs — a matching label is not enough.
2. Every `[AS-IS]` requirement the refactor touches has a characterization task in the blocking
   phase, required to pass against the unchanged code.
3. Every `[CHANGE]` requirement has a test task required to fail before its implementation task.
4. Task dependencies enforce that order: pins before any refactor; each `[CHANGE]` test before
   its implementation task.
5. Each kind is required only where the spec has requirements of that tag — no empty phases.

If the review finds systematic failures, record them in the PR and fix the override before the
next spec; do not patch the upstream skill.

Branch, commit and PR rules: constitution § AI Agent Behaviour, rule 7. Adoption plan and
calendar: [`docs/sdd/roadmap.md`](docs/sdd/roadmap.md).

---

## Operational rules

### R1 — Dual DB: both repositories or neither
Any change to `sqlite_repository.py` is mirrored in `postgres_repository.py` and vice versa, with
an identical public API. Checklist:
- Touched one repository? → edit the other too.
- Added a table or column? → idempotent additive migration in both (R8).
- A course's block or name? → the course catalogue `src/domain/bank/catalogue.py`, the one place
  both repositories read (spec 008 C); neither repository holds a course map
  (`db_sync_check.py` section 2 fails if one does).
- Run `python scripts/db_sync_check.py`. It compares public signatures (`inspect`) and the
  tables, columns and indexes every migration method creates (`ast`), and fails on any difference
  not listed in `src/infrastructure/persistence/engine_differences.py` — or on a listed one that no
  longer exists. `tests/integration/test_spec002_d3_parity.py` compares what both databases report
  after a bootstrap (types and seed too). An accepted difference is a decision: add it there, with
  its reason. Behavioural equivalence is proven by tests parametrised over both engines.

### R2 — Layers
```
src/domain/          no I/O, no third-party libraries, no upper layers
src/application/     imports domain/; NEVER infrastructure/
src/infrastructure/  implements interfaces from domain/application
src/interface/, api/ composition: the only places that wire infrastructure into services
```
New business logic → `domain/`. Use cases → `application/services/`. No SQL in `domain/`, no
rating arithmetic in `infrastructure/`. Enforced by `tests/unit/test_architecture_layers.py`.
Composition points: `api/routers/student.py::_make_service` and `src/interface/streamlit/app.py`.

### R3 — PostgreSQL: `row["column"]`, never `row[0]`
`RealDictCursor`. Dates come back as `datetime` — format with `str(row["created_at"])[:10]`.

### R4 — Connection pool: never `conn.close()`
Always `self.put_connection(conn)`. Closing destroys the pooled connection and exhausts the pool.
`ThreadedConnectionPool(DB_POOL_MIN_IDLE, 5)` (default 2 idle; spec 002 D2); do not raise `maxconn`
on the Supabase free tier. A connection idle past `DB_POOL_PROBE_AFTER_S` (default 30) is probed
with `SELECT 1` on checkout. A method that only reads carries `@_read_only` (both repositories):
on PostgreSQL it runs in autocommit — one round trip, no `BEGIN`/`ROLLBACK` — and retries once on
a closed connection. **Never put it on a method that writes, locks (`FOR UPDATE`) or commits**:
`test_spec002_d2_read_only_methods_write_nothing` lists the decorated methods.

### R5 — LaTeX in JSON: double the backslashes
`\\frac`, `\\sin`, `\\alpha`. An unescaped `\f` is a form feed and breaks parsing.
`correct_option` must equal one of the strings in `options` exactly.

### R6 — `is_test_user`: never remove
Students with `is_test_user=1` are protected.

### R7 — API keys: never in the database
V2: `SYSTEM_AI_API_KEY` (and per-function keys, below) in backend env vars only. A user's own key
lives in Zustand/localStorage. Never in logs. V1: only in `st.session_state`.

### R8 — Migrations: additive and idempotent
New columns, tables, indexes only — never `DROP`, never a type change.
- PostgreSQL: `ALTER TABLE … ADD COLUMN IF NOT EXISTS`.
- SQLite: `self._add_column_if_not_exists(cursor, table, column, definition)` (checks
  `PRAGMA table_info` first; SQLite has no `IF NOT EXISTS` for columns).

### R9 — Supabase Storage: relative paths, never URLs
`upload_file()` returns only the relative path (`38/alb31/hash.jpg`). Bucket `procedimientos` is
PRIVATE. To display: `get_file()` → bytes. If upload fails, fall back to `image_data` (BYTEA);
never leave both NULL.

### R10 — V1 `st.markdown` HTML: no deep indentation
Streamlit ≥ 1.55 treats 4+ leading spaces as a code block. Build HTML by concatenation with the
opening tag at column 0; never an indented `f"""` block.

### R11 — V1 Streamlit Cloud: `use_container_width=True`
`st.image`, `st.button`, `st.plotly_chart`, `st.dataframe` do not accept `width="stretch"` there.

### R12 — One repository instance per process
V1 creates it once in `app.py` (`_REPO_SINGLETON` + `threading.Lock`); V2 through the dependency
in `api/dependencies.py`. Every instance opens its own pool and exhausts the Supabase free tier.

### R13 — The CognitiveAnalyzer no longer exists
`StudentService` has no `cognitive_analyzer` and no `enable_cognitive_modifier`. Any reference
you find is residue: delete it (V1 once failed to start because `app.py` still passed the kwarg).
`impact_modifier` is always `1.0`; it is a dead parameter scheduled for removal in spec 001.

### R14 — Backfill imports are local to the function
```python
def repair_prob_failure(self, apply=False):
    from src.domain.elo.model import expected_score  # here, not at module level
```

### R15 — `student_course_topic_elo` is the only rating state (spec 001)
One row per student × course × topic (`DOUBLE PRECISION` on PostgreSQL, research R20). Course and
overall ratings are **derived** by `RatingReadService` and never stored. `student_topic_elo` and
`users.current_elo` are **legacy**: nothing writes them; only reconciliation reads the legacy rows.
`attempts` is a log; a League answer lives in `pvp_answers`, never in `attempts` (spec 007 S).
Writers, each applying its effect exactly once:

| Path | Method | Effect |
|---|---|---|
| Diagnostic | `set_topic_rating_baseline` → `_set_course_topic_rating` | sets the value; skipped for a topic already practised in that course |
| Answer with `elo_valid` | `save_answer_transaction` → `_set_course_topic_rating` | sets the item's (course, topic) value |
| Teacher-validated procedure | `grade_procedure_transaction` → `_apply_procedure_grading` | applies only the correction `(grade − 50) × 0.2 − contribution` (floor 0) and records the amount applied as the procedure's new contribution, once per review round (spec 001 block 7) |
| Copied procedure (system) | `submit_procedure` → `_apply_procedure_grading` | another student's file: graded 0 in the upload's transaction, the same correction (FR-024i) |
| Finished PvP match | `finish_pvp_match` | locks both students (id order), then adds the delta to every rated topic of the course (R19) |
| Legacy reconciliation | `_reconcile_legacy_ratings` (bootstrap, idempotent) | inserts approximate baselines with provenance |

Never rebuild a rating from `attempts`. Repositories return raw rows and ranking participants —
never an average, a rounding or an order by rating (guard:
`tests/unit/test_architecture_layers.py::test_spec001_no_rating_aggregation_in_repositories_or_routers`).
Every current rating, rank and ranking is read through `RatingReadService`; screens render the
backend's `display_rating` (half-up whole number) and `rank_label` as given and show "pending
diagnostic" — never the internal 1000 — when there is no rating. Tests: those named `spec001`
(spec 001 § Traceability).

### R16 — Answering: read, compute and write in one transaction
`save_answer_transaction(user_id, item_id, compute, request_id=None, request_fingerprint=None)`
locks (PostgreSQL `FOR UPDATE` on `users` then `items`, always that order; SQLite `BEGIN
IMMEDIATE`), reads the item's `(course_id, topic)` row, calls `compute(state)` — the domain
arithmetic supplied by `StudentService` — and persists. `compute` does no I/O and decides validity
(`is_valid_response_time`: 3–600 s inclusive; an absent time is 30 s; an explicit 0 is invalid).
An invalid attempt is recorded with before = after and moves nothing. With an `Idempotency-Key`,
`/answer` returns the persisted attempt values on the first response and on retries (FR-012a).

### R17 — No migrations or blocking I/O inside the HTTP process
- In a deployed environment (the final repository): schema bootstrap runs in
  `scripts/migrate.py` against `MIGRATION_DATABASE_URL` (port 5432: on Supabase the **session
  pooler**, because the direct host has only IPv6, which Render and GitHub-hosted runners do not
  reach; never the transaction pooler, 6543); the web process runs with `RUN_MIGRATIONS=0`. Local dev and tests keep
  the in-process bootstrap (default `RUN_MIGRATIONS=1`). A deployed V1 is a web process too: its
  Streamlit secrets carry root-level `RUN_MIGRATIONS = "0"` (docs/transfer.md § 3.1; pinned by
  `tests/integration/test_v1_run_migrations.py`).
- In-process, a bootstrap step whose advisory lock another session holds is skipped (another
  instance is doing it). `scripts/migrate.py` instead exits 1 naming the skipped steps
  (`bootstrap_skipped_steps()`, both repositories), so `migrate.py && uvicorn` never starts the
  web process on a schema that was not migrated. Tests: `tests/integration/test_migrate_lock.py`.
- WebSockets: repositories are synchronous. From `async def`, call them through
  `await asyncio.to_thread(...)`, and **never** while holding the PvP lobby `_lock`. From a `def`
  endpoint, notify with `notify_sync`, which uses the loop bound at startup.

### R18 — The backend is a single process, and checked
PvP `_lobby` / `_matches` (`api/websocket/pvp.py`), notification `_rooms` and each account's open
sockets (`api/websocket/connections.py`, closed on revocation and by the expiry sweep of
`api/websocket/expiry.py`, spec 004 E3) live in process memory. `settings.validate_runtime()`
refuses to start in production with `WEB_CONCURRENCY > 1`;
`render.yaml` sets `"1"`. In production every process also takes an exclusive host file lock
(`PVP_SINGLE_PROCESS_LOCK`, `api/single_process.py`, spec 007 FR-052), so a second worker started
by `--workers` or gunicorn refuses to start; a second machine is not detected — `render.yaml` runs
one instance. One live League socket per student (4409); 4 KB frames, 5 per second, ten drops in
10 s close with 4429 (`api/websocket/limits.py`, FR-050/051); uvicorn runs with
`--ws-max-size 65536 --ws-ping-interval 10 --ws-ping-timeout 10`. The reconnect grace
(`PVP_RECONNECT_GRACE_S`, 20 s) and each player's `resume` token are process memory too, lost on a
restart (spec 007 FR-042): a socket presenting its token takes its place back and the old one is
closed with 4411; a token for a match already over gets 4410; without a token, 4409 as before.
Spec 007 G1 (FR-023, FR-024): a new entry (no `resume`) of a student whose queue place or match
is still in memory — away in the grace, or gone after answering every item — is closed with 4412,
checked with 4409 and the claim in one synchronous step (`players_in_play()`); every refusal at
entry has its own code: 4001 session, 4002 not a student, 4004 not enrolled, 4403 access ended
(spec 004), 4412 busy, 4413 no rating in the subject, 4414 no institution (G2), 4500 a read
that failed. Scaling needs shared matchmaking, pub/sub event fan-out and
cross-process wake-up — all three before raising the number. Details:
[`docs/arquitectura.md` § Límites conocidos](docs/arquitectura.md).

### R19 — A PvP result moves every rated topic of the match's course
`finish_pvp_match` adds each player's delta to all of that player's rated topics in the course
(atomic, floor 0; both students locked first, in id order, so an answer in flight cannot
overwrite it), so the course rating moves by exactly the delta. A player with no rated topic
gets 0 with `elo_reason = 'no_rated_topics'`; it returns the applied deltas, and `game_end` reports
them (`"not_applied"` with 0 if persisting fails). The close is idempotent through
`AND status='active'`. The winner (spec 007 F) is `src/domain/pvp/outcome.py::match_outcome`: the
score, then the lower total answer time in whole seconds (`tiebreak`). A player whose socket drops
has 20 s to resume; otherwise the match closes as their full loss with reason `forfeit` for both
(`finish_pvp_match(…, reason=)`; `no_rated_topics` keeps precedence), or as `abandoned` /
`both_left` with no rating change if both are away; a player who answered every item never forfeits;
the end time (`ends_at`) never moves. The lobby reads the course rating outside `_lock`. Spec 007
G1 (FR-020, FR-021): a student with no rating in the subject does not enter the League (4413, the
screen offers its diagnostic), so 1000 drives no League expectation at entry — only, at the
match's formation, that of a player whose rated topics vanished meanwhile, the one case left for
`no_rated_topics` (spec 001 FR-029a, FR-029c as amended); a failed rating read is 4500, never "no
rating"; a test user meets only test users (`src/domain/pvp/admission.py::may_meet`, applied in
`_pick_partner`, on entry and on every window step). Spec 007 G2 (FR-022): a real student meets
only students of the same institution — their main group's `groups.institution`, compared by
spec 009's `comparable_key` (`admission.institution_key`) — and one whose main group records none
is refused with 4414 before the queue; a test user needs none. The institution stays in the lobby
slot and never reaches the browser. Spec 007 M: the lobby is a queue per course; two students
meet within the larger of their windows (±150 at entry, +50 every 20 s, at most ±450), nearest
rating first (`src/domain/pvp/matchmaking.py`). `_form_match` reads both course ratings **again**
for the expectation, and the pair's matches of the Colombian day (from 05:00 UTC) and the items
either saw in 7 days — in threads, never under `_lock`. A pair's fourth and later match of the day
is played unrated: `game_start` says `rated: false`, the close is `finished` with both deltas 0 and
reason `daily_cap` (`finish_pvp_match(…, rated=False)`, no rating row touched). Items come from
`src/domain/pvp/match_items.py` (near the mean, unseen) with `image_url` and never `difficulty`. A close that fails to persist is retried 3 times (0.5, 1,
2 s), then closed as `abandoned` with reason `not_saved` (`abandon_pvp_match`, spec 007 FR-061).
Orphaned matches are closed as `abandoned` with reason `orphaned`
(no rating change) by `expire_stale_pvp_matches()`: at bootstrap and, while the API runs, every
5 minutes (`sweep_orphaned_matches`, survey 007 V22). Shutdown only stops the sweep; it never
closes a match. A match whose player's account expires is closed by `pvp.abandon_matches_of` →
`abandon_pvp_match` — no rating change, both players told why, under the same `match.finished`
guard as the normal close, so it ends once (spec 004 FR-051, FR-052). Spec 007 EX: while a teacher
keeps a subject's exhibition open (`pvp_exhibitions`), a first frame with `"exhibition": true`
joins its own queue (`queue_key`; 4415 with none open) — no rating nor institution needed, real
students of any institutions meet (`may_meet(…, exhibition=True)`), test users still apart — and
every match is unrated with reason `exhibition`, closed like `daily_cap`.

---

## V2 rules

- **V2-R1** — Changes in `src/`, `items/`, `scripts/` affect V1 and V2. V2-only changes go in
  `api/` or `frontend/`. V1 is frozen (constitution § Stack).
- **V2-R2** — Dual DB still applies: `db_sync_check.py` before every commit that touches a
  repository.
- **V2-R3** — The answer preview comes from `/next-question`'s `preview`, computed by the same
  domain formula as the update (spec 001, FR-030). The frontend never estimates rating changes.
- **V2-R7** — pnpm (version in `packageManager`), Node ≥ 22.13 (CI: Node 24).
  `pnpm install --frozen-lockfile`; never generate an npm lockfile. Overrides go in
  `frontend/pnpm-workspace.yaml`.
- **V2-R8** — `sessionStartTime` lives in `authStore`, persists in localStorage, resets on logout.
- **V2-R9** — The correct answer never reaches the frontend: no `correct_option` in any `/answer`
  or `/exam/submit` response. On answer, colour only the chosen option.
- **V2-R10** — Any direct `fetch()` outside `api/client.ts` prefixes
  `import.meta.env.VITE_API_URL ?? ""`. The SPA is served apart from the API with no reverse
  proxy (`SocraticChat.tsx` is the reference).

### Learning-path rules (owned by spec 003 once it exists)

- **V2-R11 — 11-block node architecture.** A rebuilt node declares
  `content["kind"] == "eleven_block_node"` and is rendered by the **generic**
  `frontend/src/pages/Student/lessons/blocks/ElevenBlockLesson.tsx`, which knows no `node_id`.
  **Migrating a node = writing a module in `src/domain/learning/nodes/` and listing it in
  `nodes/__init__.py::NODE_MODULES`.** No change to the renderer, `Lesson.tsx`,
  `api/routers/student.py` or the tests. One window, five colour zones: `explorar` (header +
  ladder + mini-diagnostic + KatIA + genuine attempt) · `construir` (discovery + definition + two
  worked examples) · `trampa` (reserved colour, three steps with submission) · `tu turno`
  (bridge + method comparison + practice) · `cerrar` (closing ladder + abstraction + Pólya +
  post-diagnostic). Node-specific keys in `content`: `kicker`, `scene {image, step, aria}` (omit
  when the node is not a ladder rung, e.g. B09), `finish_label`,
  `post_diagnostic.outcome_gain/_flat`. Invariants: **exactly one** focal `self_explanation` per
  node; the last `worked_examples` card is the trap (`trap: True` + `confidence_prompt` +
  `correct_version` + `explain_prompt`); every practice item has hints `n1/n2/n3`; only practice
  and closure block `node_completed` (diagnostic, bridge and post-diagnostic use
  `required=False`); the mini-diagnostic **does not grade** (it acknowledges with
  «Anotado. Seguimos.») because it is the baseline for the post-diagnostic. A node's
  `feedback.default` is its own way of checking an answer — never a generic message — and no two
  nodes share one; no visible text cites a node code (B05, N4-C04): it names the node as the map
  does («los enteros», «Factorización prima»). Both guarded by
  `tests/unit/domain/test_lesson_visible_text.py`. Reference node:
  `nodes/b06_racionales.py`. `Implementacion/FORMATO_nodo_conjuntos_numericos.md` describes the
  OLD format and no longer applies to B04–B09.
- **V2-R12 — Pre-algebra N2, the city of operations (E01–E06).** Six buildings, one per node, and
  every example comes from that building's trade: E01 **El Granero Público** · E02 **La Casa de
  Cuentas** (a wall where zero is an engraved line) · E03 **El Taller de Mosaicos** · E04 **El
  Comedor Comunal** · E05 **El Invernadero** · E06 **La Cantera**. Names live in
  `_N2_BUILDINGS[*]["building"]`/`["trade"]` (hub) and in each node's `CONTENT["building"]`; a test
  requires them to match. All six use V2-R11. Invariants: (a) **KatIA is a GREEK cat** and the
  scene is the building's INTERIOR, never a market stall; (b) every `closure` ladder carries
  **all 6 sets** ℕ ℤ ℚ 𝕀 ℝ ℂ, and `closed` accepts `yes`/`no`/**`partial`** (amber `~`) when
  closure fails only in one concrete case; (c) **𝕀 is not closed under + − × ÷** (√2·√2=2,
  √2÷√2=1) but **is closed under roots of positive radicands**, so the 𝕀 row in E06 is
  `partial`; (d) **one distinct focal misconception per building** (`sumar_siempre_agranda`,
  `resta_es_conmutativa`, `multiplicar_siempre_agranda`, `dividir_siempre_achica`,
  `potencia_es_multiplicar_por_el_exponente`, `raiz_de_suma_es_suma_de_raices`); (e) no concrete
  case repeats across opening, examples and practice; (f) practice answers are finite and
  typeable (regex `-?\d{1,6}(,\d{1,4})?`, es-CO decimal comma `2{,}5`). Reference node: E05.
  Image prompts: `Implementacion/image-prompts/02-prealg-n2-ciudad.md` — the current art in
  `generated/n2-mercado/` still shows market stalls and must be regenerated.
- **V2-R13 — Pre-algebra N3, the factory of properties (M01–M05).** Each property lives in a named
  **station** (`_N3_MACHINES[*]["station"]` ↔ `CONTENT["station"]`, tested) with its own
  material: M01 **La Prensa de Intercambio**, bronze plates
  (`todas_las_operaciones_son_conmutativas`) · M02 **El Horno de Fundición**, ingots
  (`parentesis_son_decorativos`) · M03 **La Cinta Repartidora**, gears
  (`distribuye_sobre_el_producto`) · M04 **El Calibre Cero**, rods and gauges
  (`neutro_es_el_mismo_para_toda_operacion`) · M05 **La Prensa de Contrapesos**, beam balance
  (`inverso_es_solo_cambiar_el_signo`). All five use V2-R11. Mixed ladder: by **operation** for
  M01–M04 (the six of N2, `partial` when the identity holds on one side only) and by **set** for
  M05. The inverses ladder carries **all 6 sets**: ℕ✗ → ℤ partial (opposite appears, motivates
  B05) → ℚ✓ (reciprocal appears, motivates B06) → **𝕀 partial** → ℝ✓ → ℂ✓. 𝕀 **is included**:
  every irrational has an opposite and a reciprocal, **and they are irrational** — the reciprocal
  of √2 is `\dfrac{1}{\sqrt{2}}=\dfrac{\sqrt{2}}{2}`, i.e. rationalising (explicit hook to the
  future topic). Honest nuance in the 𝕀 row: the inverse exists but the identity 1 ∉ 𝕀, so the
  full home of inverses is ℝ. Each machine is an eleven-block module (`nodes/m01_*.py` …
  `m05_*.py`, V2-R11); `LevelThreeLesson.tsx` renders only the M00 hub.
- **V2-R14 — Pre-algebra N4, the Port of the Polis (C01–C06).** Hub `C00` + six named
  destinations, **strictly sequential** unlock after N3. Each node's `CONTENT["destination"]`
  must match `_N4_CARDS[*]["destination"]` (tested): C01 **Corinto**
  (`invierte_la_direccion_de_la_divisibilidad`) · C02 **Rodas** (`los_multiplos_se_acaban`) ·
  C03 **Delos** (`uno_es_primo`) · C04 **Mileto** (`deja_factores_compuestos`) · C05 **Atenas**
  (`mcd_es_el_mayor_de_los_numeros`) · C06 **Esparta** (`mcm_es_el_producto_de_los_numeros`).
  All six use V2-R11 (`src/domain/learning/nodes/cNN_*.py`). Invariants: (a) **varied context
  bank** — no concrete object appears more than twice in the level; (b) `valid_options`,
  `expected`, `trap_options` of `multi_select` are **lists**, never Python `set()` (they are
  serialised to JSON — tested); (c) **no set ladder**: each `closure` uses its own axis
  (divisibility criteria, does the list end?, exactly two divisors?, is it finished?, is the GCD
  one of the two?, is the LCM the product?); (d) **mixed practice is mandatory**: each node mixes
  `numeric` + `single_select` + `multi_select` (tested). The engine receives a `multi_select` as
  a comma-separated string (`"a,b"`). Reference node: C06.
- **V2-R15 — Algebra N1, El Papiro de las Cuatro Casas (hub + 16 rooms).** First Algebra module.
  New setting — pre-algebra happens in Greece, algebra in **Kemet (Ancient Egypt)** — but a
  **technical** continuation: same course `algebra_basica`, same 11-block renderer, same
  interaction log. Position in the path comes from `unlock_after` (the hub chains after
  `PREALG-N4-C06-MCM`), not from the ID prefix. **One landing hub + 4 houses × 4 rooms = 17
  nodes.** Hub `ALG-A00-PAPIRO-CUATRO-CASAS` uses `kind: level_hub_cards`, rendered by
  `LevelFourLesson` (parametrised by `content.image` / `cards_hint` / `card_closed_hint`); its 4
  cards point to each house's first room. Each room declares `CONTENT["house"]` (the ROOM name,
  unique among the 16 — tested) and `CONTENT["guide"]` (same per house).
  - **La Casa de la Vida · Meritka** — L01 la sala de los cálamos (`variable_como_etiqueta`) ·
    L02 el estante sellado (`toda_letra_es_variable`) · L03 la mesa de dictado
    (`traduce_en_el_orden_de_las_palabras`) · L04 la cámara del recuento
    (`yuxtapone_en_vez_de_multiplicar`).
  - **La obra de la pirámide · Bakenra** — O01 la rampa (`combina_no_semejantes`) · O02 el patio
    de aparejos (`el_menos_solo_afecta_al_primero`) · O03 el taller de cinceles
    (`multiplica_los_exponentes_al_multiplicar`) · O04 la caseta del capataz
    (`cancelar_completo_da_cero`).
  - **Los campos tras la crecida · Tabiry** — F01 la parcela partida (`cancelacion_en_suma`) ·
    F02 el canal madre (`suma_numeradores_y_denominadores`) · F03 la era de trilla
    (`busca_comun_denominador_para_multiplicar`) · F04 el silo de simiente
    (`invierte_la_primera_fraccion`). **No polynomial factoring**: monomial or numeric
    denominators only.
  - **El taller del canon · Iuty** — R01 la cuadrícula del canon (`escalado_aditivo`) · R02 el
    tinte de lino (`invierte_la_razon_en_la_regla_de_tres`) · R03 el pan de oro
    (`descuento_y_recargo_se_cancelan`) · R04 la sala de las lámparas
    (`toda_relacion_es_directa`).

  Invariants: (a) **no vocabulary crossing**, not even within a house — each room has its own
  lane (cálamo · estante/vara · mesa de dictado · cámara del recuento; rampa/trineo · polea/vale ·
  cincel/sillar · cántaro/aguador; parcela/lindero · canal/caudal · era/parva · silo/simiente;
  cuadrícula/boceto · tina/brazada · pan de oro/lámina · lámpara/aceite); (b) `method_comparison`
  is **mandatory** in every 11-block node (tested), so a node whose sheet says
  `dos_metodos: no` compares two ways of **checking**; (c) `closure` **does not copy the set
  ladder**: each room has its own axis, with `partial` for the honest intermediate case — where
  the nuance that keeps the node from being a memorised rule goes (the parameter in L02, right by
  accident in L03, the surviving coefficient in O04, the zero check in R02, side-vs-area in R04);
  (d) the **16 focal misconceptions are distinct** from each other and from pre-algebra's 27
  (tested over all `NODE_MODULES`); (e) **historical facts are setting only**: no claim of an
  exact Per-Ankh function or a specific Egyptian canon ratio. Guide: `docs/ruta-de-aprendizaje.md`.
  Reference node: O04.
- **V2-R16 — Algebra N2, La sala de los troqueles (Baghdad).** KatIA leaves Kemet for the **House
  of Wisdom (Baghdad, 9th c.)**, per `Implementacion/MAPA_NODOS_ALGEBRA8.md`. Same course `algebra_basica`, same
  renderer; chained after `ALG-N1-R04-VARIACION`. Wiring: module in `nodes/pNN_*.py`, list it in
  `NODE_MODULES`, add the row to `_ALG_N2_SEQUENCE` and `_MAP_PRESENTATION`. **Nothing else** —
  `Lesson.tsx` sends every eleven-block node to the generic renderer by `content.kind` (it still
  lists the pre-algebra hub ids for the older renderers), and the map test derives its list from
  `ALG_N1_NODE_IDS + ALG_N2_NODE_IDS + ALG_N3_NODE_IDS`.
  - **Shared hub `ALG-S00-CASA-DE-LA-SABIDURIA`** (`nodes/s00_hub_bagdad.py`,
    `kind: level_hub_cards`): ALG-N2 and ALG-N3 share one antechamber — the workshop stamps, the
    warehouse opens what was stamped — with **two** cards, one per wing, each with its guide
    (Rayhana / Salim). Hubs are dispatched by `node_type == "level_hub_cards"`, not by node ID,
    so a new hub needs no frontend change. Port-specific strings in `LevelFourLesson` are
    parametrised (`card_cta`, `finish_label`, `gating_label`, `cards_aria`) with the port text
    as fallback.
  - The map's original sub-space «patio de los mosaicos» **collides with E03** and was replaced by
    **la sala de los troqueles** (a notable product is a die: stamp the pattern instead of
    multiplying term by term). `test_no_two_nodes_share_a_room_name` forbids shared room names
    across all `NODE_MODULES`.
  - Four rooms, guide **Rayhana**, own vocabulary lane and focal misconception each:
    **P01 la matriz cuadrada** (`binomio_cuadrado_falta_2ab`; matriz, lámina de cobre, orla,
    esquina) · **P02 el cuño de la cenefa** (`conjugado_da_suma_de_cuadrados`; cuño, greca,
    franja, espejo) · **P03 el molde de tres capas** (`binomio_cubo_falta_terminos`; molde, capa,
    vaciado, arcilla) · **P04 la bandeja de parejas** (`termino_comun_falta_suma`; bandeja,
    casilla, pareja, ficha).
  - **P04 closes the level by collecting it**: its `closure` shows P01 and P02 as special cases —
    equal non-common terms give the binomial square (`partial`), opposite ones cancel and give
    the difference of squares (`partial`). One die with different settings, not four dies.
  - **One `closure` axis per room**: P01 «can the exponent be distributed?» (yes over product and
    quotient, no over sum; `partial` for the zero addend — right *by accident* — and for the root
    of a product, which needs non-negative radicands) · P02 «does the middle term cancel?»
    (`partial` for reversed conjugates) · P03 «how many layers does the mould leave?» (n + 1 terms;
    `partial` for `(ab)³`) · P04 «what drives the middle term?».
  - Practice comes from the textbook (Hipertexto U4 p74/p75); item→node map in
    `Implementacion/MAPA_ITEMS_A_NODOS_N6_N10.md` (772 items over 13 nodes).
- **V2-R17 — Algebra N3, El almacén de la caravana (Baghdad).** Factoring, the way back from the
  dies. Guide **Salim**. Chained after `ALG-N2-P04-TERMINO-COMUN`. Five rooms, each with its lane
  and focal misconception: **G01 el pesaje de entrada** (`factor_comun_incompleto`; fardo, saco,
  báscula, tara) · **G02 el cotejo de huellas** (`suma_de_cuadrados_es_factorizable`; huella,
  calco, catálogo) · **G03 la mesa de despiece** (`pares_sin_verificar`; despiece, listón, encaje,
  muesca) · **G04 la bodega de los toneles** (`suma_de_cubos_es_cubo_de_binomio`; tonel, duela,
  aro, arqueo) · **G05 la sala de expedición** (`se_queda_en_el_primer_caso`; guía de carga,
  precinto, remesa, ruta).
  - **G05 fills a measured gap**: among the **5,725 statements** in `items/source/` there are
    **ZERO method-choice items and ZERO check-without-computing items** (measured on 4,656 in
    2026-08, re-checked on 5,725 in 2026-10) — structurally, because
    the textbook index already tells the student which method applies. Its practice is entirely
    of the missing types, based on the 46 items of `u5_factorizacion_completa_p127`.
  - **The level's thread is "correct ≠ finished"**: G01 installs it (multiplying back does NOT
    detect an incomplete common factor; look inside), G02 re-engages it (`x⁴−16` opens and one
    piece opens again), G05 closes it over the whole chain.
  - **Deliberate contrast G02 ↔ G04**: a sum of SQUARES does not factor, a sum of CUBES does.
    G04's axis: «with two terms, the exponent decides».
  - `closure` axes, one per room: «is anything common left inside?» · «is the print in the
    catalogue?» · «does it meet BOTH conditions?» · «sum or difference of cubes?» · «where do you
    start?».
- **V2-R18 — Misconception tags say WHERE, not only WHAT.** A generic tag emitted by many nodes
  routes review to "the first node that can emit it", which is right by accident. Format:
  **`<symptom>_<operation>`** (e.g. `sobregeneraliza_la_correccion`, once emitted by 16 nodes, is
  now `sobregeneraliza_producto_de_monomios`, `sobregeneraliza_mcm`,
  `sobregeneraliza_regla_de_tres`…).
  - **Content error** → the node that teaches the concept is its review screen; many nodes may
    emit it (`magnitud_sin_signo` lives in B05 and fires in three more).
  - **Process habit** (`habito_*`: not checking, not deciding, not simplifying) → has no owner and
    must not have one.
  - `test_a_content_error_seen_in_many_nodes_has_a_node_that_teaches_it` fails if a new content
    tag is emitted by 3+ nodes with no node declaring it focal. Nine inherited tags (eight from
    pre-algebra, `confunde_la_operacion_dictada` from algebra) are listed as known debt and must not
    grow.
  - `test_every_focal_misconception_is_distinct` only catches LITERAL collisions; two nodes
    teaching the same error under different tags must be caught in review.
- **V2-R19 — Graph items (spec 003 G1, G2).** A practice, diagnostic or post-diagnostic item may be
  `kind: "graph"`: a public `graph` object (`variant` `point` | `curve` | `tangent`, `view` with
  `x`, `y`, `step` — numbers or `"pi/6"`-style strings — and per variant `handles`, `family` +
  `params` + `data` + `display_tolerance`, or `family` + `fixed` + `at` + `slope_step` +
  `slope_range`) and three server-only keys: `reference` (a flat list of numbers that must be on
  the grid and graded right), `tolerance`, `named_errors` (`answer`, `misconception`, `feedback`
  — a key of the node's `feedback`). Families: `linear`, `quadratic`, `cubic`, `sine`, `cosine`,
  `exponential`, `logarithmic` (`src/domain/learning/graph.py`, mirrored in
  `frontend/src/components/Graph/families.ts`; a new family goes in both and in
  `tests/fixtures/graph_family_samples.json`). A curve is graded by the data points it passes
  through, never by equal parameters (N14). A bad item stops the catalogue from loading (FR-081).
  `content["explore_graph"]` (variant `explore`) draws a graph with no question in «explorar»:
  nothing is sent. G2 adds three variants on the same engine: `conic` (`conic` circle | ellipse |
  parabola | hyperbola, `orientation` for the last two, optional `p_step`; answer `h;k;sizes`, `a`
  the horizontal semi-axis, `b` the vertical; graded value by value; residual
  `graph.conic_residual` ↔ `families.ts::conicResidual`, fixture key `conics`), `model` (as
  `curve` without `display_tolerance`; graded by the RMS vertical distance ≤ `tolerance`; the
  browser's meter shows that distance and sends nothing) and `derivative` (`family` + `fixed` +
  `xs`, 3–9 abscissas; one height per abscissa, within `tolerance` of f′ and with its sign).
  Examples: `tests/graph_items.py`.

---

## Architecture map

Four layers in `src/` (R2). Rationale: [`docs/arquitectura.md`](docs/arquitectura.md).

**`domain/`**
- `elo/model.py` — the rating formulas: `expected_score`, `rating_delta`, `next_rd`,
  `item_difficulty_delta`, `is_valid_response_time`, `pvp_deltas`, `diagnostic_tier`,
  `diagnostic_baseline`, `procedure_elo_delta`.
- `elo/aggregation.py` — `course_rating`, `overall_rating` (full precision).
- `elo/ranks.py` — the single 16-level scale `RANKS`, `rank_for`, `round_for_display` (half up),
  `rating_display`, `rank_competition` (1, 2, 2, 4).
- `elo/reconciliation.py` — `plan_reconciliation` (legacy rows → approximate baselines).
- `elo/uncertainty.py` — `RatingModel`: `ΔR = 32 × (RD/350) × (result − P)`; RD starts at 350,
  ×0.95 per answer, floor 30.
- `elo/vector_elo.py` — `VectorRating` (rating + RD per key; V1 display container).
- `pvp/outcome.py` — `match_outcome`: the League's winner rule (score, then time; spec 007 FR-041).
- `pvp/matchmaking.py` — `window`, `eligible`, `pick_opponent`, `pair_day_start`,
  `pair_match_is_rated` (spec 007 FR-030, FR-031); `pvp/match_items.py` — `choose_match_items`
  (FR-032).
- `pvp/answer_stats.py` — `league_summary`, `league_export_rows`: the League's answers counted per
  topic and item for study (spec 007 FR-070), never a rating.
- `pvp/admission.py` — `entry_refusal`, `may_meet`, `institution_key`: who may enter the League (a
  rating in the subject; a real student, an institution) and who may meet whom (test users only
  with test users, real students only of one institution) (spec 007 FR-020 … FR-022).
- `pvp/exhibition.py` — `EXHIBITION_REASON`, `queue_key`, `valid_minutes`: the exhibition's own
  queue (spec 007 EX).
- `selector/item_selector.py` — `AdaptiveItemSelector`: pre-filter `D ∈ [R−250, R+250]`, target
  `P ∈ [0.40, 0.75]` widened ±0.05 per step (max 10), random pick among candidates within 95 % of
  the best `P(1−P)`.
- `learning/` — nodes, map, lessons (V2-R11 … V2-R18); `prealgebra.lesson_course` — the course
  whose route progress a course reads and writes (Álgebra básica, and every olympiad course: spec
  003 OL).
- `bank/` — `rules.py` (V), `catalogue.py` (C), `recalibration.py` (L), `olympiad.py` (O),
  `pensamiento.py` (spec 006 IF: a topic read as MEN's mathematical thinking, for the institutions'
  report; the committee reviews the table).
- `exams/` — `order.py` (AL), `open_answers.py` (AB), `attempts.py` (IN), `draw.py` (SO),
  `results.py` (X2), `classification.py` (CL), `record.py` (AC), `report.py` (IF), `board.py` (TB:
  the final's board — codes, live progress, podium, main prize by option A or B).
- `katia/katia_messages.py` — predefined KatIA messages by score band and streak.

**`application/services/`** — `student_service.py` (`process_answer`, `get_next_question`,
badges), `teacher_service.py`, `rating_read_service.py` (`RatingReadService`: every current
rating, rank, ranking, selection rating and answer preview). Interfaces: `application/interfaces/repositories.py`, checked
both ways by `tests/unit/application/test_repository_contracts.py`.

**`infrastructure/`** — `persistence/sqlite_repository.py`, `persistence/postgres_repository.py`
(`RealDictCursor`, `ThreadedConnectionPool(1–5)`), `storage/supabase_storage.py`,
`external_api/ai_client.py`, `external_api/math_procedure_review.py`,
`security/hashing_service.py`, `ml/calibration.py` (isotonic calibrator, display only).

**`api/`** — `main.py`, `config.py` (settings + `validate_runtime()`), `dependencies.py`,
`routers/{student,teacher,observer,ai,auth,…}.py`, `exam_attempts.py` (a template's graded
attempts and the one that counts, shared by the teacher's results and the observer, spec 006 OB),
`exam_submission.py` (GS), `classification.py` (CL), `exam_record.py` (AC),
`institution_report.py` and `pdf_render.py` (IF), `final_board.py` (TB: `/api/teacher/board/live`
and `/awards`, projected at `/teacher/board?templates=…` — codes only until every grade is
decided),
`routers/paper_sheets.py` (spec 006 PA: the final's sheets on paper — prepared, printed at
`/teacher/paper-print`, captured and corrected by the author or a co-organiser),
`websocket/{pvp,notifications}.py`.

**`frontend/src/`** — `api/client.ts` (HTTP client), `stores/` (Zustand), `pages/Student/`,
`pages/Teacher/`, `components/KatIA/SocraticChat.tsx`, `i18n/` (es is the source of truth, en
satisfies `DeepString<typeof es>`).

---

## Database

`DATABASE_URL` set → PostgreSQL (Supabase); absent → SQLite (`data/elo_database.db`).

Bootstrap (spec 002 D1): `_migrate_db()` → `_seed_admin()` → `_seed_demo_data()` →
`_sync_bank_if_changed()` → `_seed_test_students()` → `_reconcile_legacy_ratings()` →
`expire_stale_pvp_matches()`.

- **Schema version.** `_migrate_db()` reads `MAX(version)` of `schema_versions` under lock 12345
  (SQLite: `BEGIN IMMEDIATE`). At `SCHEMA_VERSION` (`src/infrastructure/persistence/schema_version.py`)
  it issues no DDL; below it, `init_db` and the whole cumulative migration run in **one
  transaction** with the new version row, so a failure commits nothing (`MigrationFailed`
  names the step). **Any change to the migration code raises `SCHEMA_VERSION` and records the
  new `MIGRATION_SOURCES_DIGEST`** — `tests/unit/infrastructure/test_spec002_schema_version.py`
  fails otherwise. If another session holds the lock and the schema is behind, no later step runs
  (all are reported as skipped).
- **Item bank.** Synced only when its fingerprint (the bank files and the course catalogue's block
  and name of the bank's courses, spec 008 C, and `BANK_SYNC_FORMAT`, spec 008 L) differs from
  the last row of `bank_syncs`. A bank file whose course the catalogue does not know is skipped
  with an error log. Raising `BANK_SYNC_FORMAT` makes every database resync once: L raised it to
  2, so the first start after L's deploy resyncs and fills `items.bank_difficulty`.
- **No data repair at start** (spec 002 FR-018). `scripts/repairs/` —
  `deactivate_users_without_password.py`, `rename_duplicate_groups.py`,
  `backfill_prob_failure.py`, `merge_fine_topic_ratings.py`, `split_topic_ratings.py` (spec 008
  RG), `retire_orphan_items.py` (spec 008 FR-034: retires the items no bank file carries) — count by default, write with `--apply`, print counts only. A
  migration that needs one stops with `MigrationNeedsRepair` naming it.
- The one R8 exception: `procedure_submissions.image_data DROP NOT NULL`, issued only while the
  column is still `NOT NULL` (PostgreSQL).

PostgreSQL: `pg_try_advisory_lock` (non-blocking), IDs 12345–12349, always released in `finally`.
Reconciliation uses `pg_try_advisory_xact_lock(12345)` — also non-blocking, released at commit.
Never `pg_advisory_lock` or `pg_advisory_xact_lock` — `statement_timeout=60s` cancels them.

| Table | Key fields |
|---|---|
| `users` | `role`, `approved`, `active`, `group_id`, `education_level`, `grade`, `is_test_user`, `rating_deviation`, `current_elo` (legacy, not written), `email` (partial UNIQUE, NULL ok), `security_version`, `must_change_password`, `display_name` (spec 004: what classmates and teachers see; NULL → the username), `access_until` (spec 004 E3: last day of access, inclusive, Colombian time; NULL never expires), `recovery_email` (spec 009 FR-018: not unique, never read by sign-in; `email` stays the sign-in e-mail), `observer_institution` (spec 006 OB: set on a read-only teacher account — the institution it observes; NULL for every other account) |
| `student_course_topic_elo` | PK `(user_id, course_id, topic)`, `current_elo`, `rd`, `origin`, `approximate`, `legacy_source_key`, `reconciled_at` — the rating (R15) |
| `student_topic_elo` | PK `(user_id, topic)` — legacy rows, read only by reconciliation |
| `student_course_topic_elo_archive` | spec 008 T: fine-topic ratings merged into their coarse topic by `scripts/repairs/merge_fine_topic_ratings.py` (rule A), with `merged_into` |
| `groups` | unique `(teacher_id, name_normalized)`, `invite_code`, `institution` and `grade` (spec 009 N26 (a): what the import pairs a file's institution and grade with; NULL when not set) |
| `group_invitations` | single-use invitations (spec 001 delivery INV): `token` UNIQUE (10 chars, stored without the hyphen), `group_id`, `created_by`, `expires_at`, `used_by`/`used_at`, `revoked_at`. V2 no longer reads `groups.invite_code` (only frozen V1 does) |
| `items` | `difficulty`, `rating_deviation`, `image_url`, `tags` (JSON array), `subtopic`, `retired_at` (spec 008 L: NULL = in circulation; never deleted), `bank_difficulty` (the bank value last synced; NULL until the first sync after L), `reserved_at` (spec 008 R: NOT NULL = served only through a teacher's template), `imported_at` and `imported_by` (spec 008 IM: NOT NULL = an unseen question the admin imported, in no bank file), `owner_id` (spec 008 MB: NOT NULL = a teacher's own question, read by no one else; always reserved), `own_draft` (1 = incomplete, in no exam), `own_correct_index`, `image_alt`, `image_size` |
| `imported_item_images` | spec 008 IM, MB: the image of an imported or a teacher's own question — `token` (32 hex of the WebP's SHA-256), `item_id`, `content_type`, `data` (WebP, ≤ 1600 px); served at `/api/item-images/<token>` |
| `item_difficulty_changes` | spec 008 L: every difficulty change that is not an answer — `item_id`, `previous_difficulty`, `new_difficulty`, `source` (`sync`/`bank`/`dstar`), `detail`, `changed_at` |
| `attempts` | `elo_before`, `elo_after`, `elo_valid`, `prob_failure`, `expected_score`, `time_taken`, `request_id` |
| `procedure_submissions` | `storage_url` (relative), `image_data` (BYTEA fallback), `ai_proposed_score` (never moves rating), `teacher_score`, `elo_delta` (computed), `elo_applied`, `file_hash`, `contribution` (net amount applied; NULL = unknown, B7-P1), `contribution_origin`, `review_round`, `is_copy`; unique `(student_id, item_id)` when no duplicate exists |
| `procedure_gradings`, `procedure_files`, `procedure_uploads` | block 7: every grading (unique per review round); each file's first sender; each student's uploads (unique `(student_id, file_hash)`) |
| `pvp_matches` | `status` (active/finished/abandoned), `course_id`, applied deltas, `elo_reason_p1/p2` |
| `pvp_exhibitions` | spec 007 EX: a subject's exhibition (`course_id`, `teacher_id`, `title`, `starts_at`, `ends_at`); open while `ends_at` is ahead |
| `pvp_answers` | every judged League answer (`match_id`, `user_id`, `item_id`, `is_correct`, `answered_at`); read only by the statistics, the teacher's panel and the «Liga» sheet (spec 007 S), never by a rating |
| `exam_open_questions`, `exam_open_answers`, `exam_open_grade_changes` | spec 006 AB: a template's open questions, `kind` `short` (`accepted_answers`, graded on submission with no AI, `auto_correct`) or `procedure` (`reference_solution`; a photo kept as procedures are, R9: `storage_url` or `image_data`, `file_hash`) — neither answer nor reference sent to a student; `ai_status` (`auto`/`pending`/`blank`/`proposed`/`failed`/`no_key`), `ai_levels`, `ai_feedback` the vision model's proposal; `teacher_levels` (the teacher's grade: `{"correct"}` or four levels), `verified_by`, `verified_at` and every manual grade in `exam_open_grade_changes` (who, when, before, after, reason) — AB3. Spec 006 CO: a procedure's row is created at the session's start (`ensure_open_answer_codes`; no text, `submitted_at` NULL) so its code `R-000123` exists before the photo — the code the student writes on the sheet; every read that means "an answer" filters `submitted_at IS NOT NULL`. The queue and the «Abiertas» sheet mark answers of a template sharing a `file_hash` |
| `exam_sessions` | `global_elo_after` + `global_elo_status` (`rated`/`pending`; NULL = before spec 001, unknown) — the overall rating at submission; `active_session_id` (spec 006 IN: the session it came from, which keys its open answers; NULL before IN); `ran_out` (spec 006 AC: sent when the time ran out, GS — the records note it); `paper` (spec 006 PA: captured from a sheet on paper) |
| `exam_template_rules` | spec 006 IN: PK `template_id`, `max_attempts` (default 1, 0 = unlimited), `practice` (a «simulacro», never counted by a classification), `open_weight` (0–100 % of an attempt's grade), `draw_count` (spec 006 SO: N > 0 makes the template a bank — each attempt takes N items, one per difficulty band, and one open question of each kind, the unseen first, `src/domain/exams/draw.py`; the session keeps its draw in `active_exam_sessions.open_question_ids`, NULL = all); `quota`, `tie_rule` (`all`/`break`), `previous_template_id` (spec 006 CL: the classification per institution and grade, `src/domain/exams/classification.py` + `api/classification.py`, `GET /api/teacher/exam-templates/{id}/classification`; a template naming a previous phase is listed and started only by its qualifiers in a closed block — `admitted_to`). No row = the defaults. An attempt = a submission or a session run out unsubmitted — since spec 006 GS graded from its saved answers and recorded as a submission marked `ran_out` (`api/exam_submission.py::finish_ran_out_sessions`: a sweep every minute and before every read that shows attempts); with several, the best grade counts (`src/domain/exams/attempts.py`) |
| `exam_template_organizers` | spec 006 OR: PK `(template_id, teacher_id)`, `added_by`, `added_at` — a template's co-organisers, chosen by its author among approved, active, non-observer teachers. They grade its open answers and read its results, classification, record and board (`_ensure_sees_template` in `api/routers/teacher.py`); editing, assigning, duplicating, archiving and choosing co-organisers stay the author's (`_ensure_owns_template`) |
| `exam_paper_captures` | spec 006 PA: every capture and correction of a sheet on paper — `session_id`, `template_id`, `user_id`, `captured_by`, `kind` (`capture`/`correction`), `reason` (a correction's, 5–500), `before_json`, `after_json`, `created_at`. A sheet is the attempt's `active_exam_sessions` row with `paper_by`/`paper_at` set and `expires_at` a year ahead: while it waits it blocks the test online (409), is never swept by GS nor counted as an attempt, and keeps the classification provisional; its capture is graded as a submission (`complete_active_exam_session(…, paper_capture=)`) |
| `exam_saved_answers`, `exam_saved_open_texts` | spec 006 GU: each answer as the student marks it — PK `(session_id, item_id)` with `selected_option`; PK `(session_id, question_id)` with `answer_text` (short questions); `saved_at`. Written by `PUT /api/student/exam/saved-answer` and `/saved-open-answer` (own running session only), returned on a resume; the submission still grades from what it carries |
| `lesson_interactions` | the current answer per (student, course, node, interaction): the completion rule reads it (spec 003 L3) |
| `lesson_answers` | every answer in order, append-only (spec 003 L4, FR-040): `is_expected`, `misconception_tag`; the teacher reads it without `selected_option` (N11) |
| `lesson_outcomes` | PK `(user_id, course_id, node_id)`: the post-diagnostic outcome `gain`/`flat` the server stores (FR-041) |
| `katia_conversations` | spec 005 K3: one per student × item while `open`; on close `outcome` (`superado`/`no_superado`/`abandonado`), `turns`, `difficulty` (N2 list or `sin_clasificar`) — the summary the teacher reads, no text |
| `katia_messages` | a conversation's text, only while it is open: deleted in the transaction that closes it, at most 24 h after the last message |
| `katia_interactions` | legacy (written only by frozen V1); deleted by `scripts/repairs/delete_katia_texts.py` after the switch |
| `student_identifications` | spec 009 I1: PK `user_id`, `identification` UNIQUE (digits as given), `origin` (`import`/`admin_link`), `linked_by`, `linked_at` — apart from `users`; read only by `/me` (its own) and the admin (FR-013) |
| `student_imports`, `student_import_rows` | spec 009 I1: each confirmed import (`import_id`, admin, digest, `state` running/finished/interrupted, times; one `running` per admin by a partial unique index) and each row's `result` with the internal `user_id` and a reason code — never an identification, name, password or file (FR-009). A `created` row marks an imported account, whose name only the admin changes (FR-014) |
| `audit_account_events` | spec 004: the admin's operations on accounts (`actor_id`, `user_id`, `action`, `detail`), never a password; spec 009 GI writes `group_institution_changed` with `user_id` = the group's teacher and `detail` = JSON `{group_id, before, after}` (institution and grade; O-GI1 (a)) |
| `problem_reports`, `audit_group_changes`, `diagnostics` | see repositories |

---

## Item bank

Items live in `items/bank/*.json` and `items/bank/semillero/*.json`; `course_id` = file name
without extension. Required fields: `id` (globally unique) · `content` (LaTeX in `$…$`, R5) ·
`difficulty` (int, 400–2000) · `topic` · `options` (list) · `correct_option`.
Optional `subtopic` (text, spec 008 T): the fine label, for the study report only — `topic`
alone keys a rating. A topic with fewer than 5 items in its course warns (FR-043). The rules live
in `src/domain/bank/rules.py` (spec 008 V), read by the validator and the EPA8 generator:

- **Difficulty** (FR-010): a JSON integer in 400–2000 — `900.0`, `"900"` and `true` fail.
- **An id never changes course or topic** (FR-011, D4). `items/id_manifest.json` records each id's
  course and topic, sorted, one line per id. A new item → `python scripts/update_id_manifest.py`
  (appends; never by hand) and commit the manifest with the item; the validator names the command
  when an id is missing. A moved item gets a **new id**; the old one stays in the bank and the
  manifest, marked `"retired": true`. A topic rename is a spec amendment, not
  an edit: the amendment records a **regroup** in `items/topic_regroups.json` (spec 008 RG — the
  one exception, used once for the 10.° map), `update_id_manifest.py` applies it, CI's `--against`
  accepts exactly it, and `scripts/repairs/split_topic_ratings.py` (counts; `--apply` writes)
  copies the old topic's ratings to each new topic right after the deploy. CI fails if a pull request changes or removes a manifest entry
  (`update_id_manifest.py --against` the base's manifest). The manifest is outside `items/bank/`,
  so it does not enter the bank fingerprint.
- **EPA8** (FR-012): `items/bank/evaluar_para_avanzar_8.json` is `scripts/build_epa8_bank.py`'s
  output — edit `items/source/epa8/` and regenerate; `--check` fails on any byte of difference.

New course: create `items/bank/my_course.json` → add `"my_course": ("<Block>", "<Name>")` to
`COURSES` in `src/domain/bank/catalogue.py` (one place; every course is named explicitly — never by
its first item's topic) → `python scripts/update_id_manifest.py` →
`python scripts/validate_bank.py` → restart. A semillero course needs no entry: the file
`items/bank/semillero/<subject>_semillero_<g>.json` (a subject of `SEMILLERO_SUBJECTS`, g in 6–11)
gives block «Semillero», grade g and the name «<label> Semillero <g>°». The validator fails on a
course with no entry or no name, a semillero file outside that pattern, and a catalogue entry with
no bank file (spec 008 FR-020, FR-021).
**Semillero 10.° and 11.°** (spec 008 SM): each `<subject>_semillero_<10|11>.json` keeps its
hand-written items first — **correct those in the bank** — and then the new questions of
`items/source/semillero_10_11/<subject>_semillero_<g>_<nn>.json` (the map's template: closed topics
and subtopics in `src/domain/bank/semillero_10_11.py`, demand, three named errors, solution,
source), id `SEM<g>-<hash of topic, statement, options>`, which are `scripts/build_semillero_bank.py`'s
output — never edit a `SEM` item in the bank. A question carrying `duda` waits outside. After
regenerating: `python scripts/build_olympiad_bank.py` (the olympiads copy these courses), then
`python scripts/update_id_manifest.py`. The olympiad's own practice questions never go here (OP).
**Estadística 10.° and 11.°** (spec 008 ES): `estadistica_10.json` and `estadistica_11.json`
(block Colegio) follow `Implementacion/MAPA_ESTADISTICA_10_11.md` (closed lists in
`src/domain/bank/mapa_10_11.py`). They are `scripts/build_estadistica_bank.py`'s output — never edit
them by hand: the copies listed in `items/source/estadistica_10_11/copias.json` (items of
`saber11_matematicas` and `probabilidad`, id `ES<g>-<source id>`; the source courses keep theirs)
and the new questions of `items/source/estadistica_10_11/nuevos/*.json` (id `ES<g>-<hash>`). Every
item carries one demand tag, at most half routine per subtopic. Their fichas are `E10.xx`/`E11.xx`
in `Implementacion/fichas_10_11/`; their trail reads the statistics map's § 3 (`api/ruta.py`).
Blocks: `Universidad` · `Colegio` · `Concursos` · `Semillero`.

**Olympiad courses** (spec 008 O, 2027 municipal olympiad): «Olimpiada 6.°» … «Olimpiada 11.°»,
`items/bank/semillero/olimpiada_<g>.json`, block Semillero, grade g — in the catalogue of a semillero
student of grade g only (the catalogue's `semillero_grade` reads `olimpiada_<g>`; its participants
are imported as semillero with the form's grade). **Never edit these banks by hand**: they are
`scripts/build_olympiad_bank.py`'s output — every non-reserved item of the grade's Semillero courses
and of its Colegio courses (`OLYMPIAD_COLEGIO` in `src/domain/bank/olympiad.py`: 6–7 Aritmética
básica; 8 Álgebra básica + EPA8; 9 Álgebra básica; 10–11 Trigonometría y Geometría Analítica +
Álgebra básica; 11 also Precálculo y cálculo, only its topics «Números reales y desigualdades» and
«Funciones» — `OLYMPIAD_TOPICS`, spec 008 O11), copied
under `OLI<g>-<source id>`, then the course's own items (its tests' unseen questions, usually
`"reserved": true`) from `items/source/olimpiada/olimpiada_<g>.json`, ids prefixed `OLI<g>-`, then
the practice questions of 10.° and 11.° (spec 008 OP) from the builder's batches in
`items/source/olimpiada_semillero/` (format: `Implementacion/encargos/ENCARGO_04_olimpiada_10_11.md`),
not reserved, id `OLI<g>-PR-<hash of topic, statement, options>`, images as WebP under
`items/assets/olimpiada/`; a question carrying `duda` waits outside the bank. After
editing a source bank, the table, an own item or a batch: run the generator, then
`python scripts/update_id_manifest.py`; CI runs `--check`. An id that stops being produced is
written back retired (FR-011). Their lessons are Álgebra básica's route with its progress (spec 003
OL, `lesson_course`).

**Saber 11** (spec 008 S11): «Saber 11 — Matemáticas», `items/bank/saber11_matematicas.json`, is
`scripts/build_saber11_bank.py`'s output from the batches in `items/source/saber11/` (format:
`Implementacion/encargos/ENCARGO_02_saber11_matematicas.md`) — never edit it by hand. Topics are
the Icfes categories and subtopics their closed list (`src/domain/bank/saber11.py`); competence,
context and generic content become readable tags; an id is `S11-<hash of topic, statement,
options>`; a question carrying `duda` waits outside the bank; images become WebP under
`items/assets/saber11/`. After regenerating, `python scripts/update_id_manifest.py`. The catalogue
entry arrives with the first batch (FR-065).

**The 10.° and 11.° map** (spec 008 RG, PC): `trigonometria` («Trigonometría y Geometría
Analítica», 10.°) and `precalculo_calculo` («Precálculo y cálculo», 11.°) follow the closed topic
and subtopic lists of `src/domain/bank/mapa_10_11.py`; the validator fails on an item off them.
«Precálculo y cálculo» is `scripts/build_precalculo_bank.py`'s output — never edit it by hand: copies
`PC11-<id>` of the `calculo_diferencial` items the builder assigned to 11.°
(`items/source/mapa_10_11/asignacion_existentes.json`, with the planner's decisions in
`src/domain/bank/precalculo.py`), then the grade-11 questions of `items/source/mapa_10_11/nuevos/`
(format: `Implementacion/encargos/ENCARGO_03_temas_que_faltan_10_11.md`), id `PC11-<hash of topic,
statement, options>`, demand as a tag, images as WebP under `items/assets/precalculo/`; a question
carrying `duda` waits outside the bank. `calculo_diferencial` stays a Universidad course.
«Trigonometría y Geometría Analítica» is likewise `scripts/build_trigonometria_bank.py`'s output
(spec 008 TG): its older items, verbatim, from `items/source/mapa_10_11/trigonometria_base.json` —
**correct an old item there, not in the bank** — then the grade-10 questions of `nuevos/`, id
`TG10-<hash>`, images under `items/assets/trigonometria/`. After regenerating either course: for
the 10.° one `python scripts/build_olympiad_bank.py` (Olimpiada 10.° and 11.° copy it), then
`python scripts/update_id_manifest.py`.

**An item's life** (spec 008 L):

- **Retiring** (FR-030, FR-033): `"retired": true` (a JSON boolean) takes an item out of practice,
  new exams, the diagnostic, templates and PvP; the sync stamps `items.retired_at`, and its row,
  attempts and ratings stay. **Never delete an item from the JSON**: the validator fails on a
  manifest id missing from the bank. Remove the mark (or `false`) to serve it again. Only
  `get_items_from_db` and `get_course_blocks` filter `retired_at IS NULL` — history reads never do
  (guard: `test_spec008_l_only_serving_reads_filter_retired_items`). A retired item does not count
  for the small-topic warning. Items a database holds but no bank file carries:
  `scripts/repairs/retire_orphan_items.py` (counts; `--apply` retires).
- **Reserving** (spec 008 R, FR-035): `"reserved": true` (a JSON boolean) keeps an item out of
  practice, the diagnostic, standard exams, PvP, the map and the block counts; only a teacher's
  template serves it — unseen test questions, e.g. the 2027 municipal olympiad's. The sync stamps
  `items.reserved_at`; `get_items_from_db(..., include_reserved=True)` is asked only by the
  template paths (`api/routers/teacher.py`, `_items_from_template`). Remove the mark to serve it
  everywhere. A reserved item does not count for the small-topic warning.
- **Importing** (spec 008 IM, FR-050 … FR-055): the olympiad committee's unseen questions reach
  the database without a commit — the admin's «Preguntas inéditas» (`/admin/items`,
  `api/routers/item_import.py`) takes a JSON file and its images (format:
  [`docs/preguntas-ineditas.md`](docs/preguntas-ineditas.md)), reviews it, and imports only a file
  with no error, in one transaction. Each question goes to `olimpiada_<g>` reserved, with id
  `OLI<g>-IN-<hash of grade, statement, options>` (the same file twice stores nothing) and
  `items.imported_at`; its image is WebP in `imported_item_images`. Imported questions are in no
  bank file and no manifest: the sync never touches them and `retire_orphan_items` skips them. A
  wrong one is retired from the screen and imported corrected — never edited in place. The import
  inserts a difficulty; it never changes one.
- **A teacher's own questions** (spec 008 MB, MC and MD, FR-170 … FR-177): written one by one in «Mis
  preguntas» (`/teacher/my-items`, `api/routers/own_items.py`), in the database only, with
  `items.owner_id`, id `DOC-<random>`, always reserved. `get_items_from_db` leaves them out unless
  it is asked with `owner_id` = their author: the catalogue and the templates of that teacher ask
  so, nothing else may. A draft (`own_draft = 1`) is in no read but its owner's list. One a
  student has met is never edited: the teacher copies it, or deletes it from the bank and the
  exams already started keep it (`_items_from_template`). Its images are cut in the browser; an
  option that is an image is the text `![description](api/item-images/<token>)`, drawn by
  `MathText`, so nothing that reads options as text changes.
- **Drafts for the committee** (spec 008 BR, FR-056 … FR-059): `python scripts/draft_olympiad_items.py`
  turns the extracted grade-8 textbook statements with one checkable answer (`items/source/caminos8`,
  `hipertexto8`) into questions in the import format, each with three wrong options from named
  errors, into `items/drafts/olimpiada_8/` (outside `items/bank/`: nothing reads it as a course).
  Every question carries `"borrador": true` and the import refuses it until the committee removes
  the mark (format: `docs/preguntas-ineditas.md` § Borradores).
- **Difficulty** (FR-031): a bank value edited since the last sync (`bank_difficulty`) wins over
  the calibrated one and is recorded in `item_difficulty_changes` (source `sync`); an untouched
  value keeps the calibration; the item's RD is never touched. Item-difficulty writers: the answer
  transaction, the bank sync and `recalibrate_items.py` — nothing else.
- **Recalibration** (FR-032): `python scripts/recalibrate_items.py [--method dstar|bank]
  [--course <id>]…` prints counts; `--apply` writes and records each change (source `dstar` or
  `bank`). `dstar` (items with ≥ 10 valid attempts, change ≥ 25) solves
  `Σ expected_score(R_i, D) = successes` — for one rating `D*(R, P*) = R + 400 × log10((1 − P*) / P*)`
  (P*=0.25 → R+191; P*=0.10 → R+382); `bank` applies the bank value where it differs. Items at 0 %
  success with ≥ 10 attempts: recalibrate with the script, or mark them retired.

---

## AI integration

Owned by spec 005 (`specs/005-ai/spec.md`); this is the how-to.

**The key's prefix picks the provider** (`api/ai_target.py::ai_target(function, key)`):
`gsk_` Groq · `sk-ant-` Anthropic · `sk-proj-`/`sk-` OpenAI · `AIzaSy` Gemini · `hf_` HuggingFace.
Any other key is refused with 422, naming the accepted prefixes: V2 has no local model and no
provider setting, and the browser sends neither provider nor model (FR-010, FR-011). Every AI
feature degrades gracefully without a key.

| Env var | Use | Fallback |
|---|---|---|
| `SYSTEM_AI_API_KEY` | all AI | — |
| `AI_KEY_KATIA` | KatIA, and classifying her closed conversations | `SYSTEM_AI_API_KEY` |
| `AI_KEY_PROCEDURE` | procedure review | `SYSTEM_AI_API_KEY` |
| `AI_KEY_TEACHER_ANALYSIS` | teacher analysis | `SYSTEM_AI_API_KEY` |
| `AI_MODEL_KATIA` / `AI_MODEL_VISION` / `AI_MODEL_ANALYSIS` | one model per function (Groq defaults: `llama-3.1-8b-instant`, `meta-llama/llama-4-scout-17b-16e-instruct`, `llama-3.3-70b-versatile`) | — |

Per request: user key > function key > general key, via `settings.get_ai_key("procedure",
user_key)` (FR-006). Timeouts: 30 s for KatIA, 90 s for a review or an analysis; a provider that
fails or does not answer in time is a 502/503 with a fixed message — never exception text, never a
200 (FR-013, FR-016).

- **KatIA** (`POST /api/ai/socratic`, SSE; enrolled students only, 403 otherwise — FR-021): the
  prompt holds the item's stored statement and options, the option the student marked and their
  message, **never the correct answer** (FR-020); 120 tokens. Every reply goes through
  `src/domain/katia/guardrail.py::check_reply` (≤ 3 sentences, no revealing phrase, not the
  correct option's text); a refused one becomes the fixed guiding question and is not stored
  (FR-022). Repository reads and the provider call run off the event loop (FR-023).
- **KatIA's record** (spec 005 K3): one conversation per student × item
  (`katia_conversations`); its last 6 turns go to the provider. The next answer to the item
  closes it as `superado`/`no_superado` inside `save_answer_transaction`; `/next-question`,
  logout or 24 h without a message close it as `abandonado`. Closing deletes its text
  (`katia_messages`) in the same transaction; a background call (`api/katia_record.py`, function
  or general key only — R7) records the difficulty from N2's list or `sin_clasificar`. The
  teacher reads summaries; the export counts per course, topic and outcome. Never store or
  export message text.
- **Procedure review** (`POST /api/student/procedure/analyze`; enrolled students only): **Groq
  only** — another key gets 422 «La revisión con IA usa Groq», and the interface says so before
  the upload (FR-014). The 0–100 score is advisory; only `teacher_score` moves the rating
  (`(score − 50) × 0.2`, FR-001).
- **Teacher analysis** (`POST /api/teacher/student/{id}/ai-analysis`): receives the student's
  procedure statistics (FR-015).
- **Open answers** (spec 006 AB): a **short answer** is graded on submission against the
  accepted answers, equivalents counted (`short_answer_is_right`: case, accents, spaces; 2,5 = 2.5 =
  5/2) — no AI. A **procedure** is a photo (`POST /api/student/exam/open-photo`); after the
  submission `api/open_answer_review.py` sends each photo to Groq's vision model
  (`rubric_from_image`, procedure function's key or the general key) for a level 0–3 on four
  criteria (`src/domain/exams/open_answers.py`); the prompt names the answer by its code
  (`R-000123`), never the student. The AI proposes; the teacher decides (AB3): the queue
  `GET /api/teacher/exam-templates/{id}/open-answers` by code, `PUT /api/teacher/open-answers/{id}/grade`
  with a required reason (5–500), each manual grade recorded in `exam_open_grade_changes` in the
  grade's transaction (`grade_open_answer`, both engines). The grade that counts is
  `current_grade`: the teacher's, else a short answer's automatic one or a blank procedure's 0 —
  never the AI's proposal. The student sees when and why (`GET /api/student/exam/open-results`),
  never who; the XLSX sheet «Abiertas» carries the record.
- **KatIA assets**: V1 reads `KatIA/` — always the compressed GIFs (`correcto_compressed.gif`,
  `errores_compressed.gif`); the originals are 69 MB. V2 serves their animated-WebP conversions
  and an 800 px portrait from `frontend/public/katia/` (D6). Predefined messages:
  `get_procedure_comment(score)` ALTA ≥ 91 / MEDIA 60–90 / TUTORIA < 60;
  `get_streak_message(streak)` at 5/10/20.
- V1 (frozen) keeps its own AI path (streaming, local providers, `katia_interactions`) until
  roadmap F-10 removes it.

---

## Security (how-to; principles in constitution VI)

- JWT: access token in Zustand/localStorage (15 min) + refresh token in HttpOnly cookie (7 days).
  `credentials: "include"` on every fetch. Never log tokens.
- Uploads: `apiClient.postForm()`; never set `Content-Type` manually on multipart.
- Admin only through `ADMIN_USER` / `ADMIN_PASSWORD` env vars.
- Anti-plagiarism: SHA-256 of the file before accepting a procedure.
- Spec 009 I1 import: an imported student's username and initial password are their
  identification, so every response to a classmate or a teacher names students by their display
  name, never their username (guard: `tests/integration/test_spec009_identification_visibility.py`).
  A username created one by one that is a linked identification is refused (FR-015). The uploaded
  file is never stored and no identification or display name is logged (FR-011): the worker logs
  an error's type, never its text.
- WebSockets: `authenticate_access_token` is shared with REST; rooms are authorised against the
  user; PvP requires the student role and enrolment in the course.

## Roles

- **student** — group required · adaptive practice · stats · procedures · KatIA · per-course streak
  · problem reports.
- **teacher** — approval required · own question bank for their exams (spec 008 MB) · ELO dashboard · procedure review · AI analysis · CSV/XLSX export
  · cross-level invite codes · makes colleagues co-organisers of their templates, and grades and reads
  the templates they co-organise (spec 006 OR).
- **observer** (spec 006 OB) — a teacher account with `users.observer_institution` set, created by
  the admin (`POST /api/admin/observers`): reads `GET /api/observer/summary` — its institution's
  students (by main group, `comparable_key`), their participation, the results of the tests
  assigned to their groups and the manual grade changes, never who — and nothing else: every
  teacher route refuses it (`refuse_observer`), it owns no group, it exports nothing.
- **admin** — approves teachers · reassigns students (audited) · activates/deactivates users ·
  problem-report notifications · imports students from the form's export, links and unlinks
  identifications, creates groups for a teacher (spec 009 I1) — one by one, or in a batch of one
  per institution × grade with the grade's olympiad course, previewed first and skipping pairs that
  already have a group (spec 009 GB, `POST /api/admin/teachers/{id}/groups/batch`) · at the
  olympiad's close gives the accounts of the institutions it ticks one last day of access in one
  step — students by main group, read-only accounts by observed institution, never a test user nor
  an earlier day — after a preview whose digest the confirmation carries (spec 009 EA,
  `POST /api/admin/access-until/batch`) · downloads
  each test's record with the students' identifications (spec 006 AC, «Actas»; the teacher's
  record, from the classification, carries display names only) · imports the olympiad committee's unseen
  questions from a JSON file and its images, and retires a wrong one (spec 008 IM, «Preguntas
  inéditas»).

## Test users (local seed data)

| User | Password | Role / level |
|---|---|---|
| `profesor1` | `demo1234` | teacher (pre-approved) |
| `estudiante1` | `demo1234` | Universidad |
| `estudiante2` | `demo1234` | Colegio |
| `concursante1` | `demo1234` | Concursos — DIAN (thematic blocks) |
| `estudiante_colegio_1..3` | `test1234` | Colegio (`is_test_user=1`) |
| `estudiante_universidad_1..2` | `test1234` | Universidad (`is_test_user=1`) |
| `estudiante_semillero_1` | `test1234` | Semillero grade 9 (`is_test_user=1`) |
| `estudiante_semillero_2` | `test1234` | Semillero grade 11 (`is_test_user=1`) |
| `estudiante_todo` | chosen when created | Colegio, enrolled in every Colegio and Semillero course, olympiads included (`is_test_user=1`); not seeded: `python scripts/create_all_courses_student.py` (`--sqlite data/elo_database.db` locally) |

---

## Frontend design rules

- **D1** — Every new component has at least one non-generic design decision (type, spacing,
  accent or entrance motion).
- **D2** — Motion carries meaning: achievements `scale` + `opacity`; ELO delta as an animated
  number; low timer pulses (< 30 % left). Use Framer Motion, not raw CSS `transition`.
- **D3** — Teacher dashboard: data first. ELO and radar charts before actions; no big decorative
  icon cards.
- **D4** — Student views mobile-first (375 px); teacher views desktop-first (1280 px).
- **D5** — Math always through `MathContent` / `MathText` (`frontend/src/components/Math/`,
  KaTeX), never plain text (owner, 2026-10-18; spec 003).
- **D6** — Served pictures are WebP. A PNG, JPEG or GIF over 150 KB in `frontend/public/` is
  converted by `python scripts/optimize_images.py --apply`: quality 90 (luma SSIM ≥ 0.975,
  PSNR ≥ 41 dB on the art it converted), animations kept, references in `src/domain/learning/`
  and `frontend/src/` rewritten, the original deleted (git keeps it). No served file exceeds
  1 MB. New art: put the PNG in `frontend/public/`, reference it, run the script. Guard:
  `tests/unit/test_served_images.py`, which also fails on a picture the code names that does not
  exist.

Forbidden: purple gradients · nested cards · Inter without hierarchy · low contrast on dark
backgrounds. Colours are CSS tokens in `frontend/src/index.css`; never hard-code them.

```
Background #0A0A0F   Surface #12121A   Accent  #6C63FF
Success    #22C55E   Error   #EF4444   Warning #F59E0B
Text       #F1F5F9   Text2   #94A3B8
```

Optional local UI skills (not in the repo; never base a mandatory rule on them):
`pnpm dlx skills add pbakaus/impeccable`, `Leonxlnx/taste-skill`, `emilkowalski/skill`
(`npx` is not on PATH on the maintainer's machine).

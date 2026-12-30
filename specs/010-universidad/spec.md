# Feature Specification: University Level — Courses, Videos, Practice and Graded Quizzes

**Feature Branch**: `univ/010-universidad-quizzes`

**Created**: 2026-12-24

**Status**: Draft — F0 closed on 2026-12-24 for the owner's review before the docs PR; nothing is
merged. The owner approved the approach and eight decisions (D1 … D8) and, on the same day,
answered the four open points (FR-010, FR-012, FR-032, FR-048) and added D9 … D11 (§ Assumptions).
No point is open. In a second round the same day the owner approved the display name and the student code on the enrolment, no foreign key to `users`, the optional `figure` of an item in migration 22, and that a removed student may redeem the code again (D12, D15, FR-014, FR-054, FR-056). Plan and tasks:
[plan.md](plan.md), [tasks.md](tasks.md).

**Input**: The owner's brief of 2026-12-24: add a University level apart from Colegio, which
another person works on and which must not be touched; courses, units, videos per unit or topic,
practice and exam items, quizzes the teacher assigns, the student's submission, automatic grading
and a grade the student sees once the teacher releases it; own tables with row-level security,
routes under `/universidad`, no change to existing tables; first courses Electromagnetismo
(2092610), Ecuaciones diferenciales (2092620) and Física de ondas (2090304); practice open to
students on 2027-02-08.

**Outcome served** (constitution VIII): a university teacher can organise a course by units, show
a video before each topic's exercises, assign a graded quiz and publish grades when they decide;
a university student can watch, practise with immediate feedback and see their grade. Every answer
is stored with what was chosen or typed, whether it was right (once graded) and when, so the teacher's later
statistical analysis needs no new collection.

## Code Scope *(mandatory)*

The code whose behaviour this spec defines, limited to the files that exist today and that this
work must touch (the checker requires every entry to name a tracked file). Each delivery adds its
new paths to this list in the pull request that creates them: `src/domain/universidad/`,
`src/application/services/univ_*`, `src/infrastructure/persistence/univ_*`,
`api/routers/universidad.py`, `frontend/src/pages/Universidad/`, `frontend/src/api/universidad.ts`.

- `src/domain/universidad/invitation.py` — invitation code and typed fields (U1b)
- `src/application/services/univ_service.py` — courses, enrolment, roster (U1b)
- `src/infrastructure/persistence/univ_sqlite.py` — their data access (U1b)
- `src/infrastructure/persistence/univ_postgres.py` — the same, mirrored (U1b)
- `api/routers/universidad.py` — the University routes (U1b)
- `api/schemas/universidad.py` — their bodies and answers (U1b)
- `src/infrastructure/persistence/univ_schema.py` — the twelve `univ_` tables on both engines (U1a)
- `scripts/db_sync_check.py` — also reads that file (U1a)
- `api/main.py` — registers the University router
- `src/application/interfaces/repositories.py` — the University repository interface
- `src/infrastructure/persistence/sqlite_repository.py` — one call to the University migration
- `src/infrastructure/persistence/postgres_repository.py` — the same, mirrored (R1)
- `src/infrastructure/persistence/schema_version.py` — the schema version the migration needs
- `src/infrastructure/persistence/engine_differences.py` — only if the parity check requires an entry
- `frontend/src/App.tsx` — the `/universidad/*` routes

## Deliveries

Delivered in steps so that each one can be reviewed, rehearsed and merged on its own. The dates are
the plan's targets (plan.md § Timeline); the owner merges.

| Delivery | Content | State |
|---|---|---|
| U1a | Migration 22: the twelve `univ_` tables, complete (every column and index), on both engines, with row-level security and the `REVOKE` for `anon` and `authenticated`; nothing else. Pull request ready 3 Jan; on `main` before 6 Jan | in progress |
| U1b | Courses, invitation code, enrolment with student code, and roster (no migration; 6 – 10 Jan) | in progress |
| U2 | Content: units, topics, resources (YouTube videos, PDF and page links), item import, with the teacher's screens for the course, its code, the units, the videos and the import | planned |
| U3 | Answering: grading, practice, quizzes, autosave, submission, release of grades, with the teacher's quiz, results and release screens | planned |
| U4 | Screens: the student's course → unit → video → practice → quiz → grade path (the student's screens only) | planned |
| U5 | Hardening: rate limits, log hygiene, security review, load and migration rehearsal | planned |
| UC | Content (runs beside U1–U4): the items of the three first courses, taken from the owner's workshops and notes, in `univ-items-v1`, each numeric key checked by code and by a blind verifier before import | planned |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A teacher opens a course and students join it by code (Priority: P1)

A university teacher creates a course (for example «Electromagnetismo», code 2092610, term
2027-1) and gets an invitation code to give the class. A student of the University level types the
code and is enrolled.

**Why this priority**: nothing else exists without a course and its students.

**Independent Test**: create a course with a teacher account, redeem its code with a University
student account, list the roster.

**Acceptance Scenarios**:

1. **US1-AS1** — **Given** an approved teacher, **When** they create a course with a code, name and term, **Then** the course exists, belongs to them and has an invitation code.
2. **US1-AS2** — **Given** a valid code, **When** a University-level student redeems it with their student code, **Then** they are enrolled once, with that student code and their display name, and a second redemption changes nothing.
3. **US1-AS3** — **Given** a revoked, regenerated or unknown code, **When** a student redeems it, **Then** the answer is the same «code not valid» refusal and nobody is enrolled.
4. **US1-AS4** — **Given** a course of another teacher, **When** a teacher asks for it, **Then** it answers as if it did not exist.
5. **US1-AS5** — **Given** a student the teacher removed, **When** they redeem a valid code again, **Then** they are enrolled again with the student code they type; to keep someone out for good the teacher removes them, deactivates the code and generates a new one.

---

### User Story 2 - A teacher organises a course in units with videos (Priority: P1)

The teacher adds units and, inside them, optional topics; to a unit or topic they attach YouTube
videos, PDF documents and pages by pasting a link, and orders them.

**Why this priority**: the video before the exercises is the pedagogical core of the level.

**Independent Test**: build a unit with two topics and three videos through the API; read it back
in order as an enrolled student.

**Acceptance Scenarios**:

1. **US2-AS1** — **Given** a course, **When** the teacher adds a unit and a topic, **Then** both appear in the order given and a student sees them only once the unit is published.
2. **US2-AS2** — **Given** a pasted YouTube link in any accepted form, **When** the teacher attaches it, **Then** only the 11-character video id is stored.
3. **US2-AS3** — **Given** a link that is not a single YouTube video, **When** the teacher attaches it, **Then** it is refused with a reason and nothing is stored.

---

### User Story 3 - A teacher imports items from a JSON file (Priority: P1)

The teacher uploads a JSON file of items — multiple choice or numeric, practice or exam, with
LaTeX — sees a preview with every error, and confirms.

**Why this priority**: there is no content without items, and the form to author them one by one
is deferred (D6).

**Independent Test**: import a file of 6 items (3 choice, 3 numeric) and read them back through
the teacher's list; import it again.

**Acceptance Scenarios**:

1. **US3-AS1** — **Given** a valid file, **When** the teacher previews it, **Then** the counts and no errors are shown and nothing is stored; confirming stores every item in one transaction.
2. **US3-AS2** — **Given** a file with an invalid item, **When** the teacher previews or confirms, **Then** every error is listed with the item's position and reason and nothing is stored.
3. **US3-AS3** — **Given** the same file imported twice, **When** confirmed again, **Then** no item is duplicated and the repeated ones are reported as already present.

---

### User Story 4 - A student watches, then practises with immediate feedback (Priority: P1)

An enrolled student opens a unit, sees the videos first, then practice items; each answer says at
once whether it was right and shows the teacher's explanation.

**Why this priority**: practice opens to students on 2027-02-08 (D2).

**Independent Test**: as a student, read a unit, answer one choice and one numeric practice item,
and read the stored responses.

**Acceptance Scenarios**:

1. **US4-AS1** — **Given** a unit with videos and practice items, **When** the student opens it, **Then** each topic lists its videos before its exercises and no item carries its key.
2. **US4-AS2** — **Given** a practice item, **When** the student answers, **Then** the response says right or wrong and the explanation, and a row stores what they chose or typed, the result and the date.
3. **US4-AS3** — **Given** a numeric item with a unit, **When** the student answers with the value in range but another unit, **Then** it is wrong; with the right value, in tolerance and the right unit, it is right.

---

### User Story 5 - A teacher assigns a quiz and the student takes it (Priority: P1)

The teacher builds a quiz from exam items, sets its window, time limit and attempts, and
publishes it. The student starts it, answers (each answer saved as they go), and submits; the
system grades automatically.

**Why this priority**: it is the graded activity the brief asks for.

**Independent Test**: publish a 4-item quiz, take it as a student with one choice and one numeric
miss, submit, and read the teacher's results.

**Acceptance Scenarios**:

1. **US5-AS1** — **Given** a published quiz inside its window, **When** an enrolled student starts it, **Then** they get its items without keys and a deadline fixed by the server.
2. **US5-AS2** — **Given** an attempt in progress, **When** the student saves answers and submits, **Then** each answer is stored with its date and the attempt is graded from them; submitting again returns the same result.
3. **US5-AS3** — **Given** an attempt whose deadline passed unsubmitted, **When** anyone next reads it, **Then** it is closed and graded from the answers saved so far.
4. **US5-AS4** — **Given** the student's submission, **When** they read it before release, **Then** they see only that it was submitted — no score and no per-item result.

---

### User Story 6 - The teacher releases grades and the student sees them (Priority: P1)

Grades stay hidden until the teacher releases them — by a manual action, or automatically when the
quiz closes if the teacher chose that.

**Why this priority**: the owner decides when students see a grade (D4).

**Independent Test**: release a quiz manually and read the grade as the student; repeat with an
`on_close` quiz after its closing time.

**Acceptance Scenarios**:

1. **US6-AS1** — **Given** graded submissions, **When** the teacher releases the quiz, **Then** each student sees a grade from 0,0 to 5,0 with one decimal and their points, never the key; which items were right and the explanations appear only if the quiz is closed or the student has no attempts left.
2. **US6-AS2** — **Given** a quiz set to release on close, **When** it closes, **Then** its graded submissions become visible without a teacher action.
3. **US6-AS3** — **Given** a release already made, **When** it is requested again, **Then** nothing changes and no earlier release time is overwritten.
4. **US6-AS4** — **Given** a released grade of a quiz that is still open and a student with attempts left, **When** the quiz closes (or the student uses the last attempt), **Then** the student's next read shows which items were right and each item's explanation, and never the key.
5. **US6-AS5** — **Given** a released grade of an open quiz and a student with attempts left, **When** the student reads it, **Then** it shows the grade and points only: no per-item result and no explanation.

---

### Edge Cases

- A student of Colegio, Concursos or Semillero redeems a University code: refused (FR-012).
- Two taps on «answer» send the same practice answer twice: one row (FR-036).
- A student opens a quiz in two tabs: one attempt; the second tab sees the same attempt (FR-040).
- The attempt is submitted after the deadline plus the grace: refused, graded from the saved answers (FR-043).
- A numeric answer typed as `1,5e-3`, `2,5`, `2.5`, `1.000,5` or `abc`: the first three are read, the last two are not (FR-030).
- An item is retired while a published quiz includes it: the quiz keeps it; no new quiz can pick it (FR-026).
- The teacher unpublishes a unit with an open quiz: the quiz is unaffected; its unit is hidden only from the course page.
- A student is removed from a course: their responses stay; they lose access (FR-014).
- The teacher releases grades while the quiz is still open: a student with attempts left sees the grade and points, nothing per item, until the quiz closes; a student with none left sees the per-item result and explanations (FR-048).
- The teacher deactivates the invitation code and nobody has a new one: nobody can join until the teacher generates another (FR-011).

## Requirements *(mandatory)*

### Functional Requirements

**Isolation and access**

- **FR-001** [CHANGE]: The system shall name every table it adds for the University level with the prefix `univ_`, and no migration of this feature shall alter, drop or retype an existing table, column or index; no change of this feature shall touch `items/bank/`, `items/source/`, `items/id_manifest.json` or `src/domain/bank/catalogue.py`.
- **FR-002** [CHANGE]: The system shall enable row-level security on every `univ_` table in PostgreSQL, with no policy and no privilege granted to the roles `anon` and `authenticated`.
- **FR-003** [CHANGE]: The system shall serve the University API under `/api/universidad` and its screens under `/universidad`; student routes require the student role and the University level, teacher routes require an approved teacher account that is not an observer.
- **FR-004** [CHANGE]: If a teacher asks for a course, unit, item, quiz or submission of another teacher, then the system shall answer as if it did not exist (404).
- **FR-005** [CHANGE]: If a student asks for the content of a course they are not enrolled in, then the system shall answer as if it did not exist (404).
- **FR-006** [CHANGE]: The system shall name students in every teacher-facing University response by their display name, never by username (an imported student's username is their identification); the name is the copy kept on the enrolment when the student redeems the code, refreshed whenever the student lists their courses (D12), so that no University path reads another user's row; a student with no display name appears as «Estudiante sin nombre»; the student code (FR-056) is shown to the teacher of the course and to nobody else.
- **FR-007** [AS-IS]: While a student's level is not University, the system shall keep the courses of the University block out of their catalogue (spec 001 FR-028k).
- **FR-008** [CHANGE]: The system shall read and write, from any University path, no table other than the `univ_` tables, with one exception: the single row of `users` that belongs to the authenticated user (role, approval, observer flag, education level, display name), read through one repository method. In particular it shall not touch `sessions`, `courses`, `groups`, `group_invitations`, `enrollments`, `items`, `attempts`, `student_topic_elo`, `student_course_topic_elo`, `diagnostics`, `lesson_*`, `exam_*`, `student_imports`, `student_import_rows`, `student_identifications`, `weekly_rankings`, `achievements`, `pvp_*` or `procedure_*`, nor any other table that is not listed as allowed. An architecture test enforces the list (T011).

**Courses and enrolment**

- **FR-009** [CHANGE]: When an approved teacher creates a course with a code (1–20 letters or digits), a name (3–120 characters) and a term, the system shall store it as theirs; the triple (teacher, code, term) is unique.
- **FR-010** [CHANGE]: When a course is created, the system shall give it one invitation code, reusable by any number of students and belonging to that course alone, of 8 characters drawn from an alphabet without look-alike characters, generated with a cryptographic source and unique.
- **FR-011** [CHANGE]: When the teacher deactivates the invitation code, or generates a new one, the system shall stop honouring the previous code at once; a course has no code that works until the teacher generates one after deactivating.
- **FR-012** [CHANGE]: When a student of the University level redeems a valid code, the system shall enrol them in the course once, with the student code they type (FR-056); if the student's level is not University, then the system shall refuse with a reason (403). The system shall decide the level before it looks the code up, so that the 403 reveals nothing about which codes exist; the level is the one the catalogue reads (a missing level counts as University, spec 001 FR-028k).
- **FR-013** [CHANGE]: If a code is unknown, revoked or regenerated, then the system shall answer with one identical refusal (404) that does not tell which case it is.
- **FR-014** [CHANGE]: The system shall let the teacher list a course's roster (display name, student code, enrolment date), correct a student's student code, and remove a student, keeping that student's stored responses. When a removed student redeems a valid code again, the system shall enrol them again (the enrolment is reactivated, keeping the original enrolment date, with the student code they type); a teacher who wants someone out for good removes them, deactivates the code and generates a new one (FR-011).

**Content: units, topics, resources, items**

- **FR-015** [CHANGE]: The system shall let the teacher create, rename, reorder, publish and unpublish the units and topics of their course; a student sees only published units and, within them, published topics. Units and topics are never deleted.
- **FR-016** [CHANGE]: The system shall let a unit have ordered topics, each with a title.
- **FR-017** [CHANGE]: When the teacher attaches a link to a unit or a topic, the system shall accept `youtube.com/watch?v=`, `youtu.be/`, `youtube.com/embed/` and `youtube.com/shorts/` links, store only the 11-character video id, and refuse with a reason (422) any other link, a playlist without a video, or an id that is not 11 characters of `A–Z a–z 0–9 _ -`.
- **FR-018** [CHANGE]: The system shall keep each unit's or topic's resources in an explicit position order that the teacher can change.
- **FR-019** [CHANGE]: The system shall present each unit's and each topic's resources before its practice items.
- **FR-020** [CHANGE]: When a student marks a resource as seen, the system shall store it once per student and resource; it shall not require it to open the exercises. When the teacher deletes a resource, its «seen» marks go with it.
- **FR-021** [CHANGE]: The system shall embed a video only from `https://www.youtube-nocookie.com/embed/<id>` and from no other origin. A PDF or page link is never embedded: it opens in a new tab with `rel="noopener noreferrer"`.
- **FR-022** [CHANGE]: The system shall accept items as one JSON document `{"format": "univ-items-v1", "items": [ … ]}`, shall refuse a document of another format and any field it does not know (so a draft's `duda` or a stray note never reaches the database), and shall read each item with: `key` (unique in the course, up to 64 characters), `kind` (`practice` or `exam`), `unit` and optional `topic` (matched to existing ones), `answer_type` (`choice` or `numeric`), `statement`, optional `explanation`, optional `source` (up to 120 characters: the workshop or note the item comes from), optional `figure` (the relative path of a WebP file, of the form `univ_<course>/<name>.webp`; any other path, a URL or `..` is refused), `points` (integer 1–10, default 1); a choice item also `options` (2–8 distinct, non-empty), `correct_option` (exactly one of them) and optional `fixed_order`; a numeric item also `expected_value` (finite), `tolerance_kind` (`abs` or `rel`), `tolerance` (0 or more), optional `expected_unit` and `unit_aliases` (the list of other spellings of the unit that the author accepts, for example `V/m` beside `N/C`, or `N/kg` beside `m/s²`; at most 10, each up to 20 characters). The system holds one format for items, `univ-items-v1`, and no other path leads an item into the University level.
- **FR-023** [CHANGE]: The system shall render LaTeX written between `$…$` in statements, options and explanations through the project's KaTeX component, with backslashes escaped in the JSON.
- **FR-024** [CHANGE]: The system shall import in two steps — a preview that lists every error with the item's position and reason and stores nothing, then a confirmation that stores all items in one transaction or none — and shall refuse a file over 1 MB or over 500 items.
- **FR-025** [CHANGE]: If an imported `key` already exists in the course with identical content, then the system shall skip it and report it; if its content differs, then the system shall refuse the file naming that item. The system shall offer no way to edit a stored item.
- **FR-026** [CHANGE]: When the teacher retires an item, the system shall stop serving it in practice and offering it to new quizzes, and keep it in the quizzes already published and in every stored response. A `key` is never reused in a course: to correct a wrong item the teacher retires it and imports the corrected one under a new `key` (for example `…-v2`).
- **FR-027** [CHANGE]: The system shall serve `practice` items only in practice and accept only `exam` items in a quiz.
- **FR-028** [CHANGE]: The system shall never send a student the correct option, the expected value, the expected unit or the list of accepted unit spellings (`unit_aliases`) of an item, nor the tolerance; it sends whether a unit is required.

**Grading**

- **FR-029** [CHANGE]: When a choice item is graded, the system shall mark it right if and only if the chosen option is the item's correct option.
- **FR-030** [CHANGE]: When a numeric answer is graded, the system shall read a value written with a decimal point or a decimal comma, an optional sign and an optional exponent, and shall mark as wrong, never as right, any text that is not a single finite number of up to 40 characters, including thousands separators. A longer text is not refused: it is stored cut at 200 characters (its unit at 40) and marked wrong.
- **FR-031** [CHANGE]: When a numeric item has an absolute tolerance, the system shall mark right a value whose difference from the expected value is at most the tolerance; with a relative tolerance, at most the tolerance times the absolute expected value; the import refuses a relative tolerance on an expected value of zero.
- **FR-032** [CHANGE]: While a numeric item has an expected unit, the system shall mark an answer right only if its unit, compared as normalised text (Unicode NFKC, case-folded, spaces removed), equals the expected unit or one of the item's `unit_aliases`; the system shall convert nothing between units, so a unit is accepted only if the author listed it; an answer with no unit is wrong.
- **FR-033** [CHANGE]: The system shall compute a submission's score as the sum of the whole points of its right items and its grade, in tenths, as `(100 × score + max) // (2 × max)` — 0,0 to 5,0, one decimal, half up — in domain code with no I/O.

**Practice**

- **FR-034** [CHANGE]: When an enrolled student asks for a unit's or topic's practice, the system shall return the non-retired `practice` items of a published unit (and published topic) in position order — position being the order of the imported file — shuffling the options of a choice item unless it is `fixed_order`.
- **FR-035** [CHANGE]: When a student answers a practice item, the system shall respond at once with whether it was right and the item's explanation, and with nothing that reveals the key.
- **FR-036** [CHANGE]: The system shall let a student answer a practice item any number of times, and shall store a repeated request carrying the same request id once.
- **FR-037** [CHANGE]: The system shall store every response — practice or quiz — with the user, the item, the context, the chosen option (by its original position) or the typed text, its parsed value and unit and the server's date and time, and — once graded — whether it was right and the points awarded (a practice answer is graded at once; a quiz answer when its attempt is submitted or expires).

**Quizzes**

- **FR-038** [CHANGE]: The system shall let the teacher create a quiz in draft with a title, instructions, an ordered list of `exam` items with points, a time limit of 1–240 minutes, 1–5 attempts, an opening and a closing time, a release mode (`manual` or `on_close`) and the choice to shuffle the order of items and options.
- **FR-039** [CHANGE]: When the teacher publishes a quiz, the system shall make it visible to the course's students from its opening to its closing time and shall freeze its list of items; it shall refuse to publish a quiz that holds a retired item.
- **FR-040** [CHANGE]: When an enrolled student starts a quiz inside its window with attempts left, the system shall create one attempt whose deadline is the earlier of the start plus the time limit and the closing time, return its items in the stored order, with each choice item's options in the stored order too, without keys, and return the same attempt to a second start while it is in progress.
- **FR-041** [CHANGE]: While an attempt is in progress, when the student saves an answer, the system shall store it with the time of saving, replacing an earlier answer to the same item, without grading it, and shall refuse it after the deadline plus 15 seconds.
- **FR-042** [CHANGE]: When the student submits, the system shall close the attempt, grade it from its stored answers and return only its status; submitting again shall return the same status.
- **FR-043** [CHANGE]: If an attempt is past its deadline unsubmitted, then the system shall close it on the next read, as `expired`, graded from the answers saved so far, by the same rule as a submission.
- **FR-044** [CHANGE]: The system shall count, as the student's grade in a quiz, the highest grade among their attempts.
- **FR-045** [CHANGE]: The system shall give the teacher, at any time, each student's attempts with status, points, grade and submission time, and each item's share of right answers.
- **FR-046** [CHANGE]: When the teacher releases a quiz's grades, the system shall set the release time and the teacher on every graded, unreleased attempt in one operation, leave earlier release times untouched, and leave attempts submitted later unreleased until another release.
- **FR-047** [CHANGE]: Where a quiz's release mode is `on_close`, when the quiz has closed, the system shall first close the attempts past their deadline and then release its graded attempts at the next read, once.
- **FR-048** [CHANGE]: While an attempt is unreleased, the system shall show its student only that it was submitted; once released, it shall show the grade and the points over the maximum; it shall show, for each item, whether it was right, and the item's explanation, only when the quiz is closed (the teacher closed it, or its closing time plus the 15-second grace of FR-041 has passed) or the student has no attempts left; it shall never send the key, the expected value or the expected unit.

**Screens**

- **FR-049** [CHANGE]: The system shall give the student screens, designed first for 375 px, for their courses, a course's units, a unit (videos, then practice), a quiz attempt and their grades.
- **FR-050** [CHANGE]: The system shall give the teacher screens, designed first for 1280 px, for courses and their invitation code, the units, topics and videos, the item import, quizzes and their results and release.
- **FR-051** [CHANGE]: The system shall write every learner-facing text in Spanish through an i18n namespace of its own, and render mathematics only through `MathContent`.

**Hardening**

- **FR-052** [CHANGE]: The system shall rate-limit code redemption, practice answers, autosaves and imports per account.
- **FR-053** [CHANGE]: The system shall write no typed answer, student name, student code or invitation code to any log.

**Closing a quiz**

- **FR-055** [CHANGE]: When the teacher closes a published quiz before its closing time, the system shall refuse new attempts from then on and shall close the attempts still in progress as `expired`, graded from the answers saved so far, by the same rule as FR-043.

**Figures**

- **FR-054** [CHANGE]: Where an item carries a `figure`, the system shall show it with the statement, and a figure shall not reveal the key; research item R-6 decides how the file is served and whether access is limited to students enrolled in the course.

**Enrolment data and access**

- **FR-056** [CHANGE]: When a student redeems a code, the system shall require the student code (UdeA) they type — trimmed text of 1–40 characters without control characters — and store it on the enrolment together with the display name copied from their own row; it shall refuse a redemption without it; the teacher of the course shall be able to correct it; and it shall flag to the teacher two enrolments of the same course with the same student code, without refusing either. The format is not narrower than that; tightening it later is a code change, not a migration.
- **FR-057** [CHANGE]: The system shall show no link to `/universidad` on any screen that exists before this feature, except the one entry the owner chooses (T037), shown only to a student of the University level; and every University route shall require the University level (a student) or an approved teacher who is not an observer.
- **FR-058** [CHANGE]: The system shall keep each item's key — correct option, expected value, tolerance, expected unit and accepted unit spellings — in a table of its own that only the grading code reads, so that no student-facing query can return it; an architecture test fails if any other module names that table (T011).
- **FR-059** [CHANGE]: When the teacher attaches a PDF or a page link to a unit or a topic, the system shall require a title of 1–120 characters and an `https://` address of at most 2000 characters with a host and without user name or password, store the address with the scheme in lower case, and refuse anything else with a reason (422). The server never downloads or checks the page behind the address.

### Key Entities

- **Course** (`univ_courses`): owned by one teacher; code, name, term, invitation code.
- **Enrolment** (`univ_enrollments`): a student in a course, with the student's display name and student code, set when they enrol.
- **Unit / Topic** (`univ_units`, `univ_topics`): ordered parts of a course; each is published or not, and neither is ever deleted.
- **Resource** (`univ_resources`, `univ_resource_views`): a YouTube video id, or the address of a PDF or a page, on a unit or a topic, with position; the student's «seen».
- **Item** (`univ_items`): practice or exam; choice or numeric; immutable once stored; retired, never deleted; carries its `source` (workshop or note) when the owner gave one.
- **Item key** (`univ_item_keys`): the correct option or expected value, tolerance, expected unit and accepted spellings of one item; read only by grading (FR-058).
- **Quiz** (`univ_quizzes`, `univ_quiz_items`): the teacher's assignment of exam items with points and a window.
- **Submission** (`univ_submissions`): one student's attempt at a quiz; status, score, grade in tenths, release time.
- **Response** (`univ_responses`): one answer, practice or quiz, with what was chosen or typed, right or not, and when.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A teacher creates a course, a unit with a video, imports 50 items and publishes a quiz in under 30 minutes, measured once with the owner on a rehearsal copy.
- **SC-002**: 100 simulated students starting, saving 20 answers and submitting one quiz at once produce no 5xx and a submit p95 under 1.5 s on the rehearsal deployment.
- **SC-003**: A scan of every student-facing University response finds no correct option, expected value, expected unit, unit alias or tolerance: 0 occurrences, in a quiz that is open and in one that is closed.
- **SC-004**: After the migration, the columns, types and indexes of every non-`univ_` table are identical to before: a diff of 0 lines.
- **SC-005**: 100 % of stored responses have a non-null chosen value or typed text and a date, and 100 % of the graded ones also a result and points.
- **SC-006**: Every PostgreSQL table whose name starts with `univ_` has row-level security enabled and no privilege for `anon` or `authenticated`: 100 %.
- **SC-007**: The Colegio test suites that passed before still pass, unchanged: 0 new failures, 0 edited assertions.
- **SC-008**: Of the items imported for the three first courses, 100 % carry a `source` naming the owner's workshop or note, 100 % of the numeric ones have a key checked by code (sympy or numpy) whose script is kept, and 100 % have been solved by a blind verifier that agrees with the key; the work folder of each course holds the reports.
- **SC-009**: A start on a database at schema version 21 creates the twelve `univ_` tables and no other object, a start on a database already at version 22 issues no DDL (spec 002 FR-015), and a rehearsal on a copy of the production schema finishes without error.

## Assumptions

- **D1** (owner, 2026-12-24): tables are prefixed `univ_` in `public`; a separate PostgreSQL schema is not used because SQLite has none (constitution IV). The same single prefix `univ_` names the University's bank course ids from now on; the earlier `u_` convention is retired.
- **D2**: ELO is out of scope for February; practice is in, and every response is stored for later statistical analysis.
- **D3**: numeric items carry value, tolerance (absolute or relative), expected unit and a list of accepted equivalent units; automatic grading covers choice and numeric. Units are compared as normalised text, with no conversion (owner, 2026-12-24).
- **D4**: grades are 0,0–5,0 with one decimal; a grade is visible when its `released_at` is set, by the teacher's decision or, if chosen, when the quiz closes.
- **D5**: enrolment is by an invitation code per course.
- **D6**: items are authored by JSON import with LaTeX; the authoring form comes later. Units, topics and videos are authored through screens.
- **D7**: `/universidad` and `/api/universidad` serve student and teacher.
- **D8** (owner, 2026-12-24): the Colegio maintainer was told the shared files and confirmed; `SCHEMA_VERSION` **22** is the University's (see D13; renumbered by the owner on 2026-12-29, after Colegio took 21 in `c05150fb`, PR #379). No agent changes it to any other number.
- **D9** (owner, 2026-12-24): items enter the University level only through `univ-items-v1` into `univ_items`; they do not pass through `items/bank/`, `catalogue.py` or the id manifest. The local skills `univ-bank-*` and their agents produce `univ-items-v1` directly: one format.
- **D10** (owner, 2026-12-24): the items of the three first courses come from the owner's workshops and notes, handed over course by course; nobody invents exercises. Each numeric key is checked by code (sympy or numpy) and by a blind verification before import.
- **D11** (owner, 2026-12-24): the access configuration of tables that are not `univ_` is outside this spec. This feature neither changes nor reads them.
- **D12** (owner rule, 2026-12-24: the University code reads no Colegio table, and of `users` only the authenticated user and their level). Two consequences, **confirmed by the owner on 2026-12-24**: (a) the user-id columns of `univ_` tables (`teacher_id`, `user_id`, `released_by`) are plain integers with **no foreign key to `users`**, because a key would make `users` depend on University rows and the Colegio path that deletes a teacher (`reject_teacher`) would meet them; integrity is the service's; (b) a student's name in teacher-facing responses is a **copy on the enrolment** (`univ_enrollments.display_name`), taken from the student's own row when they redeem the code and refreshed whenever they list their courses.
- **D13** (owner, agreed with the Colegio maintainer, 2026-12-24): Render deploys `main` by itself and runs the migration as part of the start. Migration **22** creates all twelve tables complete, with RLS and the `REVOKE`; it is on `main` before 6 Jan, after the backup of `docs/respaldos-fases.md`. From 6 to 25 Jan nobody changes the schema. A column needed later waits for a migration after 25 Jan, which takes the next free number (**23**), agreed with the Colegio maintainer first.
- **D14** (owner, 2026-12-24): the owner merges University work when it is ready and the Colegio maintainer rebases on top; before either side touches a shared file, the other is told.
- **D15** (owner, 2026-12-24): migration 22 also carries `univ_enrollments.student_code` (required, typed by the student, correctable by the teacher) and `univ_items.figure` (optional). A removed student may redeem the code again. A University migration after 25 Jan is the next free one (23). No environment-variable switch: the owner accepts that University code is live once merged, on the condition of FR-057. Before the merge of 22 the owner requires R-1b answered, the rehearsal of 22 on a copy of production, and a written rollback (T066).
- **D16** (owner, 2026-12-24, after the schema review T062): migration 22 has **twelve** tables: the keys move to `univ_item_keys` (FR-058, with a test that no student route reads it); `univ_items.item_key` and `position` (FR-034); `univ_responses.numeric_text` ≤ 200 (cut by the API) and `unit_text` ≤ 40, plain UNIQUE keys with CHECKs instead of partial indexes; `univ_resources.title` nullable; no `univ_quizzes.teacher_id`; `created_at` on units, topics, resources and quizzes; `univ_topics.published`; no delete of units and topics, `univ_resource_views` ON DELETE CASCADE and the service enforces on both engines what RESTRICT does; `REVOKE` table by table and sequence by sequence, including `service_role`. FR-048 follows option (a): per-item results and explanations only when the quiz is closed or the student has no attempts left. The corrections that need no column (grace in the lazy close, option permutation in `item_order`, finalize before release, `…-v2` keys, re-enrolment keeps `enrolled_at`, no publish with a retired item) go to U3.
- **D17** (owner, 2026-12-30): a resource is a YouTube video, a PDF or a link to another page (`univ_resources.kind` is `youtube`, `pdf` or `link`; `url` holds the address of the last two), so that adding them needs no later migration. A PDF is linked, never uploaded (FR-059).
- The first courses are Electromagnetismo (2092610), Ecuaciones diferenciales (2092620) and Física de ondas (2090304), created by the teacher through the course screen, term 2027-1; the system seeds none.
- One teacher per course; co-teachers, an admin view and observers are not part of this spec.
- Points are whole numbers, so the grade has no floating-point step.
- Item order in a quiz and the options' order are shuffled by the server; a response stores the option's original position, so analysis is not blurred by display order.
- Time is stored in UTC and shown in Colombian time (UTC−5).

## Out of Scope *(mandatory)*

- The rating (ELO), adaptive selection and calibration; the question banks under `items/bank/` (the six legacy University banks and any `univ_*` bank file), `catalogue.py`, `items/source/` and the id manifest — D9 leaves them out for this feature, and a later spec may connect practice to a rating.
- Any change to tables that are not `univ_` (D11).
- Statistical analysis itself: this spec only guarantees the data (FR-037).
- An item authoring form, editing a stored item, and regrading after a key error (the remedy is to retire the item and publish a new quiz).
- Manual grade changes, partial credit, open or procedure answers, photos, and unit conversion in numeric answers.
- Exporting grades to CSV or XLSX, and withdrawing a release.
- Co-teachers, an admin or observer view, groups, institution reports and notifications.
- Anything of Colegio, Semillero or Concursos: their courses, banks, maps, KatIA, League and exams are neither read nor changed.
- Hard-blocking exercises until a video has been watched (a video cannot prove it was watched).
- Uploading or storing files: a PDF resource is a link to a file hosted elsewhere (FR-059).
- Deploying, running a migration against production, or merging: only the owner does them.

## Traceability *(mandatory)*

**Automated tests are explicitly required for every functional requirement and acceptance
scenario.** Every row is `PENDING` while its delivery is open; the pull request that closes a
delivery fills its rows. Planned test files: [tasks.md](tasks.md).

| Requirement / Scenario | Delivery | Test |
|---|---|---|
| FR-001 | U1a | `tests/integration/test_spec010_u1_schema.py::test_spec010_a_start_at_version_21_creates_the_univ_tables_and_nothing_else`<br>`tests/integration/test_spec010_pin_schema.py::test_spec010_the_university_step_changes_no_existing_table` |
| FR-002 | U1a | `tests/integration/test_spec010_u1_rls.py::test_spec010_rls_is_on_and_there_is_no_policy`<br>`tests/integration/test_spec010_u1_rls.py::test_spec010_the_data_api_roles_hold_nothing` |
| FR-003 | U1b | `tests/api/test_spec010_u1_courses.py::test_each_route_asks_for_its_role`<br>`tests/api/test_spec010_u1_courses.py::test_other_levels_are_refused_before_the_code_is_looked_up` |
| FR-004 | U1b | `tests/api/test_spec010_u1_courses.py::test_another_teachers_course_does_not_exist` |
| FR-005 | U1b | `PENDING` |
| FR-006 | U1b | `tests/api/test_spec010_u1_courses.py::test_names_come_from_the_enrolment_copy`<br>`tests/api/test_spec010_u1_courses.py::test_one_code_enrols_many_students_once_each` |
| FR-007 | U1b | `tests/integration/test_spec010_pin_catalogue.py::test_spec010_a_colegio_student_is_offered_no_university_course` |
| FR-008 | U1a | `tests/unit/test_architecture_layers.py::test_spec010_university_modules_name_only_their_own_tables` |
| FR-009 | U1b | `tests/api/test_spec010_u1_courses.py::test_a_teacher_creates_a_course_with_an_invitation_code`<br>`tests/unit/domain/universidad/test_invitation.py::test_course_fields_refused` |
| FR-010 | U1b | `tests/api/test_spec010_u1_courses.py::test_one_code_enrols_many_students_once_each`<br>`tests/unit/domain/universidad/test_invitation.py::test_code_has_eight_characters_of_the_alphabet`<br>`tests/unit/domain/universidad/test_invitation.py::test_the_generator_is_cryptographic` |
| FR-011 | U1b | `tests/api/test_spec010_u1_courses.py::test_unknown_deactivated_and_replaced_codes_are_one_refusal` |
| FR-012 | U1b | `tests/api/test_spec010_u1_courses.py::test_other_levels_are_refused_before_the_code_is_looked_up`<br>`tests/api/test_spec010_u1_courses.py::test_a_missing_level_counts_as_university`<br>`tests/api/test_spec010_u1_courses.py::test_one_code_enrols_many_students_once_each` |
| FR-013 | U1b | `tests/api/test_spec010_u1_courses.py::test_unknown_deactivated_and_replaced_codes_are_one_refusal`<br>`tests/api/test_spec010_u1_courses.py::test_a_malformed_code_is_the_same_refusal` |
| FR-014 | U1b | `tests/api/test_spec010_u1_courses.py::test_roster_correction_removal_and_return` |
| FR-015 | U2 | `PENDING` |
| FR-016 | U2 | `PENDING` |
| FR-017 | U2 | `PENDING` |
| FR-018 | U2 | `PENDING` |
| FR-019 | U4 | `PENDING` |
| FR-020 | U4 | `PENDING` |
| FR-021 | U4 | `PENDING` |
| FR-022 | U2 | `PENDING` |
| FR-023 | U4 | `PENDING` |
| FR-024 | U2 | `PENDING` |
| FR-025 | U2 | `PENDING` |
| FR-026 | U2 | `PENDING` |
| FR-027 | U3 | `PENDING` |
| FR-028 | U3 | `PENDING` |
| FR-029 | U3 | `PENDING` |
| FR-030 | U3 | `PENDING` |
| FR-031 | U3 | `PENDING` |
| FR-032 | U3 | `PENDING` |
| FR-033 | U3 | `PENDING` |
| FR-034 | U3 | `PENDING` |
| FR-035 | U3 | `PENDING` |
| FR-036 | U3 | `PENDING` |
| FR-037 | U3 | `PENDING` |
| FR-038 | U3 | `PENDING` |
| FR-039 | U3 | `PENDING` |
| FR-040 | U3 | `PENDING` |
| FR-041 | U3 | `PENDING` |
| FR-042 | U3 | `PENDING` |
| FR-043 | U3 | `PENDING` |
| FR-044 | U3 | `PENDING` |
| FR-045 | U3 | `PENDING` |
| FR-046 | U3 | `PENDING` |
| FR-047 | U3 | `PENDING` |
| FR-048 | U3 | `PENDING` |
| FR-049 | U4 | `PENDING` |
| FR-050 | U3 | `PENDING` |
| FR-051 | U4 | `PENDING` |
| FR-052 | U5 | `PENDING` |
| FR-053 | U5 | `PENDING` |
| FR-054 | U2 | `PENDING` |
| FR-055 | U3 | `PENDING` |
| FR-056 | U1b | `tests/api/test_spec010_u1_courses.py::test_the_student_code_is_required`<br>`tests/api/test_spec010_u1_courses.py::test_roster_correction_removal_and_return` |
| FR-057 | U4 | `PENDING` |
| FR-058 | U3 | `PENDING` |
| FR-059 | U2 | `PENDING` |
| US1-AS1 | U1b | `tests/api/test_spec010_u1_courses.py::test_a_teacher_creates_a_course_with_an_invitation_code` |
| US1-AS2 | U1b | `tests/api/test_spec010_u1_courses.py::test_one_code_enrols_many_students_once_each` |
| US1-AS3 | U1b | `tests/api/test_spec010_u1_courses.py::test_unknown_deactivated_and_replaced_codes_are_one_refusal` |
| US1-AS4 | U1b | `tests/api/test_spec010_u1_courses.py::test_another_teachers_course_does_not_exist` |
| US1-AS5 | U1b | `tests/api/test_spec010_u1_courses.py::test_roster_correction_removal_and_return` |
| US2-AS1 | U2 | `PENDING` |
| US2-AS2 | U2 | `PENDING` |
| US2-AS3 | U2 | `PENDING` |
| US3-AS1 | U2 | `PENDING` |
| US3-AS2 | U2 | `PENDING` |
| US3-AS3 | U2 | `PENDING` |
| US4-AS1 | U4 | `PENDING` |
| US4-AS2 | U3 | `PENDING` |
| US4-AS3 | U3 | `PENDING` |
| US5-AS1 | U3 | `PENDING` |
| US5-AS2 | U3 | `PENDING` |
| US5-AS3 | U3 | `PENDING` |
| US5-AS4 | U3 | `PENDING` |
| US6-AS1 | U3 | `PENDING` |
| US6-AS2 | U3 | `PENDING` |
| US6-AS3 | U3 | `PENDING` |
| US6-AS4 | U3 | `PENDING` |
| US6-AS5 | U3 | `PENDING` |

# Feature Specification: Teacher Console & Exams

**Feature Branch**: `006-teacher-exams` (one branch per delivery once implementation starts)

**Created**: 2026-10-19

**Status**: Approved by the owner (2026-10-19), with N1 … N11 as recommended except N10's range
buttons, which get a use (FR-043). Written from the as-is survey
(`docs/sdd/teacher-exams-survey.md`, LuisJRubioH/LevelUp-ELO#43), re-verified on 2026-10-19 (its
§ 7). Delivery A pins what already holds; X1, X2, C1, P1, RV, RS, AL, AB1, AB2, AB3, IN, SO, GU, CO, OB, GS, CL, AC, IF and TB are implemented. RV
(2026-10-21) fixed three findings of the 2026-10-20 review before the switch. RS (2026-11-25)
resumes a started template instead of restarting it, ahead of the 2027 municipal olympiad, whose
virtual phases are templates taken once. AL (2026-11-25) shows each template session its items
and options in an order of its own, as the olympiad's rules promise. AB1 … AB3 (from 2026-11-26)
add the olympiad's open question: a short answer graded on its own, or a procedure photographed,
proposed by the AI on a rubric and decided by a teacher, every manual change on record.

**Input**: Roadmap M6 (`docs/sdd/roadmap.md`): dashboard metrics, exports, exam mode, procedure
grading flow.

**Outcome served** (constitution VIII): a teacher sees, for their own students and courses, figures
the server computed once — the same numbers and ranks a student sees — and exams that measure what
the student knows on a first try, without changing any rating.

## Code Scope *(mandatory)*

- `api/routers/teacher.py` — dashboard, metrics, reports, exports, exam templates and assignments,
  procedure queue and grading (the grading's rating effect belongs to spec 001)
- `api/routers/student.py` — the exam endpoints (shared with specs 001, 003, 005)
- `api/schemas/teacher.py`, `api/schemas/student.py` — the exam and teacher bodies (shared)
- `src/application/services/teacher_service.py` (shared with spec 005)
- `src/domain/exams/order.py` — the order of a template's items and options (AL)
- `src/domain/exams/open_answers.py` — the open-question rubric, the AI prompt and its parsing (AB)
- `src/domain/exams/attempts.py` — attempts, practice tests, an attempt's weighted grade and the
  attempt that counts (IN)
- `src/domain/exams/results.py` — a template's results per student and per item (X2, IN)
- `src/domain/exams/draw.py` — each attempt's draw: one item per difficulty band, one open question
  of each kind, the unseen first (SO)
- `src/domain/exams/classification.py`, `api/classification.py` — a phase's classification per
  institution and grade, its tie-breaks, and who takes the next phase (CL)
- `frontend/src/pages/Teacher/ClassificationDrawer.tsx`, `frontend/src/lib/classification.ts` —
  the classification as the teacher and the observer read it (CL)
- `src/domain/exams/record.py`, `api/exam_record.py`, `frontend/src/pages/Admin/Records.tsx` — a
  phase's record as a PDF to sign and an Excel sheet (AC)
- `src/domain/bank/pensamiento.py`, `src/domain/exams/report.py`, `api/institution_report.py`,
  `api/pdf_render.py` — an institution's report by thinking and by question, and its students'
  use of the platform (IF)
- `src/domain/exams/board.py`, `api/final_board.py`, `frontend/src/pages/Teacher/FinalBoard.tsx` —
  the final's board: live progress by code, then the podium and the main prize (TB)
- `frontend/src/pages/Teacher/OrganizersDialog.tsx` — the author chooses a template's
  co-organisers (OR)
- `api/routers/paper_sheets.py`, `frontend/src/pages/Teacher/PaperDrawer.tsx`,
  `frontend/src/pages/Teacher/PaperPrint.tsx`, `frontend/src/pages/Teacher/PaperPrint.css` — the
  final's sheets on paper: prepared, printed, captured and corrected (PA)
- `scripts/load_test_exam.py` — the exam load rehearsal: hundreds of invented students take one
  test at once through the HTTP API, never against production (LT)
- `scripts/backup_phase.py`, `scripts/backup_storage_bucket.py` — a phase's copy of the database
  and the bucket, with its record, and its proof by restoring it into an empty database (BK)
- `api/exam_submission.py` — a session's grading and recording, shared by the submission and the
  attempts that ran out (GS)
- `api/exam_attempts.py` — every submitted attempt graded and the one that counts, read by the
  teacher's results and the observer's view (IN, OB)
- `api/routers/observer.py` — the read-only view of an institution's teacher (OB)
- `frontend/src/pages/Observer/Observer.tsx`, `frontend/src/api/observer.ts`,
  `frontend/src/lib/openGrade.ts` — the observer's screen and how an open grade reads (OB)
- `api/open_answer_review.py` — the AI's proposal, after the response is sent (AB2)
- `src/infrastructure/external_api/math_procedure_review.py` — the vision call for a procedure
  photo (AB2; shared with spec 005)
- `src/domain/elo/console.py`; `src/application/services/rating_read_service.py` — the console's
  figures (the service is spec 001's; C1 and RV add `console_summary`)
- `src/infrastructure/persistence/sqlite_repository.py`,
  `src/infrastructure/persistence/postgres_repository.py` — exam storage, teacher queries,
  exports, the procedure queue (shared)
- `frontend/src/pages/Student/Exam.tsx`
- `frontend/src/pages/Teacher/TeacherConsole.css` — the template form's open questions (AB1)
- `frontend/src/pages/Teacher/Dashboard.tsx`, `frontend/src/pages/Teacher/Groups.tsx`,
  `frontend/src/pages/Teacher/Exams.tsx`, `frontend/src/pages/Teacher/Export.tsx`,
  `frontend/src/pages/Teacher/Procedures.tsx`
- `frontend/src/api/teacher.ts`
- `frontend/src/i18n/locales/es.ts`, `frontend/src/i18n/locales/en.ts` — the exam screen's
  messages (shared)

## Deliveries *(this spec is delivered in steps)*

Constitution 1.1.0, § Governance: `PENDING` is allowed only in rows of an open delivery; the pull
request that completes a delivery marks it closed and fills all its rows.

| Delivery | Content | State |
|---|---|---|
| **UW** | The console with the design rules (the team's teacher, 2026-12-27: «si», to review the teacher app with the same list as the student app after her course's frontend-design skill): one accent (the brand's violet), the small grey text at 4.5:1, one type scale, line icons in the menu, button text without emojis and 44 px targets | closed |
| **UC** | The console before class (the team's teacher, 2026-12-23: «Todos», approving the screens review before Oulad is used in class from 2027-01-18): the student list opens with the students flagged for «attention» first | closed |
| **UF** | A fix from the screens inventory before class (the team's teacher, 2026-12-26: «Arreglarlos ya»): the exam form's tab goes back to the exam being created or edited as it was, instead of emptying it, and an unsaved change is dropped only once the teacher says so | closed |
| **UD** | The console's working parts (the team's teacher, 2026-12-26: «ataquemos el funcionamiento», the working part of the screens inventory before class, its look left for the redesign): assigning with no start asks first and says what it did, and the exam list opens on a course of the teacher's groups; the dashboard's figures follow the chosen group, the weakest topics come first and a row opens its profile; the procedures queue hides the AI's score until the work is opened and a photo opens at full size | closed |
| **UE** | The student's saved exam (the team's teacher, 2026-12-26: «ataquemos el funcionamiento», the working part of the screens inventory before class, its look left for the redesign): «Descartar» asks first | closed |
| **A** | As-is pins: what exams and the console already guarantee, each requirement tied to a test that exists today | closed |
| **X1** | Exam access and attempts: enrolled students only, one graded attempt per template, pending exams shown and dropped once submitted, server-side course name, a rate limit, stale sessions cleaned, a removed item no longer blocks a submission | closed |
| **X2** | Templates and results: private until assigned, locked once taken, assignment checks the course and commits all groups or none, results of the teacher's own students on their first attempt, per student, with the chosen option kept | closed |
| **C1** | The console from the server: one student set everywhere (screens, exports, counts), the group summary, ranking and «attention» list computed by the server with competition ranks, the dashboard's 7-day, 30-day and full-history views, teacher routes for teachers only, dead code removed | closed |
| **P1** | The procedures queue: follows the item's course, active non-test students only, no submission left without a teacher, the grade slider starts empty, the AI feedback shown, a stale AI score cleared on resubmission | closed |
| **RV** | Review fixes before the switch (owner, 2026-10-21): a student sees the exams of every group that links them to the course; the console ranks a group on its course and «Todos» on the courses that link each student to the teacher, and shows the rating it ranked on | closed |
| **RS** | Resuming a started template: a student who starts a template they started and have not submitted gets the same session — its items in the same order and the time left — on any device; once its time ran out unsubmitted, the attempt is used: no new start, not listed, and kept past the 24-hour sweep | closed |
| **AL** | A template in an order of its own: each session draws the order of the items and of each item's options; a resumed session keeps both; an option that refers to the others stays last; standard exams unchanged | closed |
| **AB1** | The open question in a template: a short answer (a word or a number) graded on submission against the teacher's accepted answers, equivalent forms counted; a procedure question answered with a photo of the student's sheet, stored under a code; never in a rating | closed |
| **AB2** | The AI's proposal for a procedure photo: a vision model gives a level 0–3 on each of the rubric's four criteria, asked after the submission with the answer's code and never a name; no photo is 0 without a call | closed |
| **AB3** | The teacher decides and every manual change is on record: a queue by code with the photo and the proposal, and the short answers with their automatic grade; each manual grade recorded with who, when, before, after and why; the student and the institutions see that a grade was changed by hand; results count open answers | closed |
| **IN** | Attempts and practice tests (olympiad, December version of the project): a template allows the attempts its teacher sets (one by default, up to five, or unlimited), an attempt run out unsubmitted is used, the best grade counts with several; a practice test («simulacro») is marked as never counting; an attempt's grade weighs the open questions as the template says; a started template keeps these rules | closed |
| **SO** | A different test per attempt (olympiad, December version): a template whose teacher sets how many items each attempt draws is a bank — an attempt takes that many items of comparable difficulty (one per difficulty band) and one open question of each kind, what the student has not seen first; a resume keeps the draw; the submission and the photos answer only what was drawn | closed |
| **GU** | Each answer saved as it is marked (olympiad, December version: the final on the finalists' phones, its live board): the option marked for an item and the text typed for a short open question reach the server at once; a resume on any device gets them back; only the student's own running session, its items, their options and its short questions are accepted | closed |
| **OB** | Read-only accounts (olympiad, adjustment 7): the admin creates, for a teacher of an institution, an account that sees the participation, the test results and the grades changed by hand of the students whose group is of that institution — never who changed a grade, never another institution — and changes nothing: no teacher route, no group, no export | closed |
| **GS** | An attempt that ran out unsubmitted is graded from its saved answers (owner, 2026-12-02): the options and short texts saved as the student marked them are submitted as their answers — a procedure with its photo goes to the queue, without it is blank — marked as sent when the time ran out; the attempt counts as any other | closed |
| **CL** | The classification (olympiad, adjustments 9 and 10): each template says how many of each institution and grade go on, how a tie at the cut is settled (every tied student in, or the tie-breaks: open questions, the hardest items, the previous phase) and which template is the previous phase; the classification is computed per institution and grade on the attempt that counts, provisional while a procedure is undecided, never for a practice test; the teacher and the observer read it, and a phase that names a previous one is taken only by its classified students | closed |
| **AC** | The records (olympiad, adjustment 11): each test's record from its classification, one table per institution and grade with the ranks, grades, tie-break scores, attempts and statuses, noting a submission sent when the time ran out and the grades set by hand, as a PDF with the responsible teachers' signatures and as an Excel sheet; a draft while a block is provisional; the teacher's with display names only, the admin's with each student's identification | closed |
| **IF** | The institutions' report (olympiad, adjustment 12): for one institution, each test given to its groups — attendance, mean grade and classified students, and the share right per mathematical thinking and per question beside the whole municipality's, never naming another institution nor showing a statement — and each student's use of the platform (answers, days with practice, last activity); the teacher downloads it as a PDF or an Excel sheet, the observer reads its own on screen | closed |
| **TB** | The final's board (olympiad, adjustment 14): projected from the teacher's panel for the final's tests — while the finalists answer, each institution with its finalists by a code, never a name nor a grade, and their multiple-choice items right so far, with each test's weights; at the awards, once every grade is decided, the first three of each grade and the main prize by the criterion chosen (highest percentage, or standardised within one's grade) | closed |
| **CO** | The code on the procedure's sheet and the same photo twice (olympiad, December version): each procedure question has its answer code from the start, which the student writes on the sheet — the code the teacher sees in the queue; two answers of a template whose photos share a fingerprint are marked with each other's code, in the queue and in the export | closed |
| **OR** | A template's co-organisers (olympiad: the organising teachers share the tests): the author makes approved colleagues co-organisers of one or several of their templates; a co-organiser grades the open answers and reads the results, the classification, the record and the board, and never edits, assigns, duplicates or archives the template; additive `exam_template_organizers` (both engines, `SCHEMA_VERSION` 19) | closed |
| **PA** | The final's sheets on paper (olympiad, adjustment 13: an extraordinary plan if the room cannot take the test in Oulad): the author or a co-organiser prepares one sheet per finalist — a new attempt drawn as online, or the running one continued on paper — and prints it with the finalist's code, the options lettered in the session's order and each procedure on a page carrying only its code; while it waits the finalist cannot take the test online, no sweep grades it and the classification stays provisional; it is captured after the test and graded as any submission, marked «en papel»; a typing mistake is corrected with a reason, logged with who, when, before and after; additive `active_exam_sessions.paper_by`, `paper_at`, `exam_sessions.paper`, `exam_paper_captures` (both engines, `SCHEMA_VERSION` 20) | closed |
| **LT** | The exam load rehearsal (olympiad, the plan's operation: «un ensayo de carga con varios cientos de estudiantes simultáneos antes de la fase 1»): `scripts/load_test_exam.py` prepares, through the target's own API, a teacher, one group per institution with the grade's olympiad course, invented students imported as the form will be (access ending in a few days) and an assigned test; then has them take it at once — sign in, list, start, save each answer, a share resuming after a drop, the procedure's photo, submit — and reports each step's percentiles, its errors and a verdict; `local` runs it on a server of its own over a throwaway database; it never runs against production | closed |
| **BK** | A phase's backups (olympiad, the plan's operation: «respaldo antes y después de cada fase»): `scripts/backup_phase.py backup` copies the database — the application's schema, dumped in the snapshot where it also records each table's rows and fingerprint, the schema version and the phase's counts for the tests named, so a copy taken while students answer agrees with its record — and, if asked, the bucket's photos; it writes the file sums and, if asked, encrypts it all into one file proved by decrypting it; `verify` restores it into an empty local database and finds the same tables, version, counts and photos; the bucket's check counts the exam photos too; a runbook for each phase's day | closed |
| **EC** | The class rehearsal (the team's teacher, 2026-12-23: Oulad in class from 2027-01-18): «attention» names the student stuck on a step of the 10.° and 11.° route, the one with no answer in the window and the one whose accuracy is low over enough answers, each with its reason — a low rating alone flags no one; the group's steps mark who is stuck; each dashboard row carries the time of the last answer; the dashboard and the group's steps are asked again every minute | closed |

## Clarifications

### Session 2026-10-15

- Q: Exam grace period (survey decision 11)? → A: keep 30 seconds (owner).

### Answered elsewhere

- Resubmitted procedures (survey decision 6): spec 001 block 7 — a regrade applies only the
  difference to the last contribution (spec 001 FR-024d), once per review round.

### Session 2026-10-19 (owner decisions on the spec)

- Q: N1 … N11? → A: approved as recommended, except the dashboard's range buttons (7d / 30d /
  Todo): they stay and work — the dashboard's activity figures over the last 7 days, the last 30
  days, or the whole history since the student registered (FR-043).

### Session 2026-10-21 (findings of the 2026-10-20 review; delivery RV)

- Q: Fix the three findings before or after the switch? → A: before the switch (owner).
- Q: What does the console rank by under «Todos los grupos», where the students' groups have
  different courses? → A: the mean of the ratings of the courses that link each student to the
  teacher; the overall rating when one of those links names no course, because that teacher
  reviews every course (owner: «Media de sus cursos contigo»; FR-041b).
- Q: Templates with no assignment were shown to every enrolled student on `main` and become drafts
  at the switch (FR-030). Turn them into assignments, or document and count them? → A: document
  them and count them before the switch (owner: «Documentar y contar»). Production holds only demo
  accounts (owner, 2026-10-21).
- The first finding needs no decision: the exam screens read the student's main group only, so a
  student who joined a second teacher's group lost the exams of their first group's course,
  against FR-040's links (FR-022a).

### Session 2026-11-25 (delivery RS)

- Q: A student starts a template, does not submit it and starts it again — today a new session
  begins, with the whole time again: they can read the items, leave and come back with a fresh
  clock. What should happen? → A: the same session resumes, with the time it has left (user,
  2026-11-25: «empieza con el ajuste de reanudar el examen»).
- Q: And when its time ran out without a submission? → A: the attempt is used: a new start is
  refused and the template leaves the student's lists. Restarting it would reopen the same gap.
  The server keeps no answers before the submission, so there is nothing to grade; the screen's
  draft and the 30-second grace (FR-003) still deliver a submission sent at the limit.
- Standard exams (no template) keep starting fresh sessions: they are practice (N3).

### Session 2026-11-25 (delivery AL)

- Q: Shuffle every template, or only those a teacher marks? → A: every template: the olympiad's
  rules promise «las preguntas y opciones aparecen en orden aleatorio» (project, 2026-10-15) and
  its phases are the console's templates; a per-template switch would need a schema change for a
  choice no one has asked for. Recommended in this session, for the owner's review.
- Q: What of an option such as «Ninguna de las anteriores»? → A: it stays last; it only makes
  sense after the others. Measured on the bank (2026-11-25): one such option in 2,031 items.
- Standard exams keep the bank's order: their 30/40/30 curve goes from easy to hard on purpose.

### Session 2026-11-26 (deliveries AB1 … AB3)

- Q: Where do open questions live? → A: in the template, written by its teacher: a bank item is
  multiple choice by contract (spec 008), and an olympiad's open problems are written for its
  tests. Recommended in this session, for the owner's review.
- Q: The rubric's scale? → A: the project names four criteria — comprensión, estrategia,
  ejecución, justificación — and four levels; each criterion gets a level 0–3, so a procedure
  question is worth 0–12. Recommended in this session; a different scale changes `open_answers.py`
  only.
- Q: What identifies an answer to the AI and the teacher? → A: a code («R-» and the answer's
  number); never the student's name, username or identification (project, Ley 1581 of 2012).
- An open answer moves no rating, as no exam does (FR-004).

### Session 2026-11-27 (two kinds of open question; the record of manual changes)

- Q: Is every open question graded by the AI? → A: no. There are two kinds (user, 2026-11-27): a
  **short answer** — a word or a number — that the platform grades on its own, with no AI; and a
  **procedure question**, the only one the AI intervenes in. This replaces the 2026-11-25 answer
  «typed on the platform» for procedure questions.
- Q: How does a student hand in a procedure? → A: a photo of their sheet, uploaded during the test;
  a vision model proposes the rubric's levels (user, 2026-11-27).
- Q: Which short answers count as right? → A: the teacher's accepted answers and their equivalents:
  case, accents and spaces ignored, and numbers compared by value — «2,5», «2.5» and «5/2» are one
  answer (user, 2026-11-27).
- Q: May a teacher change an automatic grade? → A: every manual change must be on record — who,
  when, the grade before and after — for transparency towards the students and the participating
  institutions (user, 2026-11-27). The reason is required, and the student and the institution see
  that the grade was changed by hand.
- How the record reaches each: the student sees it with their open answers (when and why, never the
  teacher's name); the institution's report is the olympiad's adjustment 12, still to build, and
  will read the export's record. The queue stays blind — answers by code — as the project promises
  («Las respuestas se califican identificadas con un código»); the template's results name the
  students, as they do for multiple choice. Points: a right short answer is 1 of 1, a procedure
  0–12 of 12; the olympiad's weighting (40 % / 60 %) is adjustments 10 and 13. (2026-12-01)

### Session 2026-12-01 (delivery IN)

- The December version of the olympiad project gives each virtual phase two attempts, the higher
  grade counting, and a practice test («simulacro») before each phase that may be taken as often
  as wanted and never counts (user, 2026-12-01). The final is taken once.
- Q: How is an attempt graded, to know which counts? → A: the template sets the weight of its
  open questions (user, 2026-12-01: «Peso por plantilla»); the multiple choice weighs the rest;
  within the open part each question weighs the same — a short answer 0 or 100 %, a procedure its
  0–12 as a percentage. The final's 40 % / 60 % is a template with weight 60.
- Q: Are the open questions drawn per attempt too? → A: yes (user, 2026-12-01): delivery SO draws
  each attempt's questions; IN stores how many (`draw_count`, 0 = all) and draws nothing yet.
- An attempt is a session: used once submitted, or once its time ran out unsubmitted (FR-026). A
  procedure the teacher has not decided counts 0 and marks the grade pending.
- «Never counts» is read by the classification and the records (adjustments 9 and 11, still to
  build); IN stores the mark, shows it and leaves the attempts to the teacher (a practice test is
  usually unlimited).

### Session 2026-12-01 (delivery SO)

- The December version says each attempt is a different test of comparable difficulty, drawn from
  a bank at least three times the test (user, 2026-12-01); the open questions are drawn too.
- Comparable difficulty: the bank sorted by difficulty and cut into as many bands as items to draw,
  one item from each band, so every attempt covers the same difficulty range; within a band and
  among the open questions of a kind, what the student has not been given yet comes first.
- One open question of each kind the template has (a short answer and a procedure, as the project's
  tests have one of each). The «three times» is advice the form shows, not a refusal.

### Session 2026-12-02 (delivery GU)

- The December version takes the final in Oulad on each finalist's phone and shows a live board of
  the multiple choice's right answers per finalist (adjustment 14); both need the answers on the
  server while the test runs, not only at its submission (user, 2026-12-02: «guardar cada respuesta
  al marcarla»). Today they stay in the browser until then, so a resume on another device starts
  with nothing marked.
- What is saved: the option per item (changed or cleared as the student does) and the text per
  short open question, sent once typing pauses. A procedure is its photo, already saved (AB1).
- The submission still carries every answer and grades as before; the saved answers serve the
  resume and, later, the board. A session whose time ran out unsubmitted is graded from its saved
  answers since delivery GS (FR-089).

### Session 2026-12-02 (delivery CO)

- The December version: «el estudiante resuelve en papel, escribe solo su código en la hoja y sube
  una foto de su procedimiento», and «la huella digital de cada archivo permite detectar una misma
  foto enviada por dos estudiantes» (user, 2026-12-02: «sigue con el código en la hoja»).
- Which code: the answer's own (`R-000123`, AB2), so the sheet, the queue and the AI's prompt name
  the answer alike, and a photo whose sheet carries another code is visibly not this answer's. It
  must exist before the photo, so the start creates the answer row of each procedure question of
  the session (no text, not submitted: no queue, report or grade reads it until the submission).
- The same photo is flagged, not refused: the teacher decides, as with every grade (AB3). The
  comparison stays within the template — the olympiad's tests are one template per grade and phase.

### Session 2026-12-02 (delivery OB)

- The olympiad's adjustment 7: «cuentas de solo lectura para los docentes de las otras
  instituciones», kept by the owner (2026-12-02: «Mantenerlo»; «sigue con las cuentas de solo
  lectura»). What they see, the owner chose: participation, the results of the tests and the
  record of manual changes — and no export.
- Whose students: those whose main group belongs to the observer's institution, compared by
  spec 009's key (spec 009 FR-024) — the groups the batch of spec 009 GB creates per institution
  and grade.
  The tests are those assigned to those groups, archived ones left out; a practice test is shown
  and marked as never counting.
- The account is a teacher account marked with the institution (`users.observer_institution`):
  a new role would change the CHECK on `users.role`, which is not an additive migration (R8). The
  mark is what every teacher route refuses, and what keeps the account out of group ownership.
- Names: the display name, never the username (spec 009); a manual change says when, from what,
  to what and why, never who — the institutions see that a grade was changed by hand (AB3), the
  grader stays the committee's. The answer's code is not shown: the procedure is graded blind.

### Session 2026-12-02 (delivery GS)

- The question left open by GU (FR-026 kept a session run out unsubmitted as a used attempt with
  no grade): the owner chose to grade it from what was saved (2026-12-02: «Sí, con lo guardado»).
  A dropped connection or a phone that died must not throw away what the student answered, and the
  classification reads the attempt that counts.
- What is graded is what reached the server: an option still only on the device is not an answer.
  A procedure with its photo is an answer the teacher grades as any other; one without it is blank.
- When: a session whose stored deadline (the submission grace included) is over is submitted by a
  sweep every minute, and before any read that shows attempts — the student's lists, the teacher's
  results, queue and export, the observer's view — so no screen shows it ungraded.

### Session 2026-12-02 (delivery CL)

- The olympiad's adjustments 9 and 10 (user, 2026-12-02: «go»). The December version of the
  project: the virtual phases are «una competencia interna en cada institución»; phase 1 proposes
  «clasificar los 3 mejores puntajes de cada grado en cada institución», phase 2 «el mejor puntaje
  de cada grado en cada institución», and «si en la fase 1 hay empate en el último cupo de una
  institución, clasifican todos los empatados». Tie-breaks: «1. Mayor puntaje en las preguntas
  abiertas. 2. Mayor puntaje en las preguntas del nivel de dificultad más alto, según la
  clasificación de OULAD», and in phase 2 «si persiste el empate, la mayor nota en la fase 1».
- The quotas are «propuesta»s, so each template sets its quota (0 = a ranking only) and its tie
  rule; both change at any time, unlike the attempt's rules (FR-073).
- Owner's answers (2026-12-02): a block with a procedure still undecided is shown provisional and
  is not closed until every grade in it is decided («Pendiente, sin cerrar»); a later phase is
  taken only by the previous phase's classified students («Sí, solo clasificados»), once their
  block is closed.
- «The highest difficulty level» is the top third of the template's items by difficulty (low,
  medium, high — the bank's own scale, the bands of SO with three levels); the score is the share
  right of the attempt's items in it. The open questions' score is the open part of the grade.
- A tie left after every tie-break at the cut is marked for the organisers (the final's written
  problem, criterion 3, happens off the platform); the tied students are let into the next phase
  rather than shut out by a rule the project does not state.
- Who is classified: the students whose main group is assigned the template, in their group's
  institution (by spec 009's key) and grade.

### Session 2026-12-02 (delivery AC)

- The olympiad's adjustment 11: «OULAD ordena a los estudiantes por institución y grado, aplica los
  cupos y los criterios de desempate del reglamento y genera las actas de cada fase» (December
  version). Owner's answers (2026-12-02): a PDF and an Excel sheet («PDF y Excel»); the
  identification only in the admin's record («Solo el administrador»), as spec 009 FR-013 keeps it
  from teachers and observers.
- The record is the classification on paper: it adds no rule. A test with a provisional block
  gives a record marked as a draft rather than none, so the organisers can review it before
  grading ends.
- A submission sent when the time ran out (GS) is noted. The session that knew it is swept after a
  day, so the submission keeps the mark (`exam_sessions.ran_out`, schema 16).

### Session 2026-12-02 (delivery IF)

- The olympiad's adjustment 12 (user, 2026-12-02: «continua»). The December version: «al cierre,
  cada institución recibe un informe del desempeño de sus estudiantes por pensamiento matemático y
  por pregunta, junto con las estadísticas de uso de la plataforma, que muestran si cada estudiante
  practicó en ella y con qué frecuencia».
- The bank records a topic per item, not a thinking: a table reads the topic as one of MEN's five
  thinkings (numérico, espacial, métrico, aleatorio, variacional), with logic, sets and invariants
  — frequent in the olympiad — apart as «Razonamiento lógico». Every topic of the olympiad banks is
  classified (a test pins it); the committee reviews the table.
- A question is named by its place in the test (P1, P2, …), its topic, thinking and difficulty
  level (the test's items in thirds), never by its statement: the olympiad's questions are reserved.
  Each result goes beside the whole municipality's — every institution the test was given to —
  without naming any («sin nombres de otras instituciones»).
- Use of the platform: answers in the last 90 days, the days with practice in them and the last
  activity. The observer, who exports nothing (OB), reads the report on screen; the teacher
  downloads it for the institutions of their own groups, with their own tests and groups.

### Session 2026-12-03 (delivery TB)

- The olympiad's adjustment 14 (user, 2026-12-03: «sigue con el tablero de la final»). The
  December version: «mientras los finalistas responden, un tablero proyectado en video beam desde el
  panel docente muestra a los asistentes la evolución de los aciertos de opción múltiple. El
  tablero organiza a los finalistas por institución, cada una con la lista de sus hasta seis
  finalistas identificados solo con un código […]. El tablero muestra también el peso de cada tipo
  de pregunta. Las preguntas abiertas pesan más y su resultado se revela en la premiación», and «en
  la premiación, el tablero revela los tres primeros puestos de cada grado y el ganador del premio
  mayor, con los resultados ya verificados por las docentes».
- The code must not tell who the finalist is: an institution has one finalist per grade, so the
  code shows neither the name nor the grade (three letters and a digit, stable for the board).
- Live progress reads the options saved as they are marked (GU) and, once submitted, the attempt
  that counts; the board refreshes every few seconds.
- «Verificados»: the awards reveal nothing — not a name — until every grade of the chosen tests is
  decided; then each grade's podium ranks by the grade, the open questions and the hardest items
  (the final's criteria 1 and 2); equals left share the place for criterion 3, the written problem,
  decided off the platform.
- The main prize's criterion is still the rectory's choice (A, the highest percentage; B, the
  farthest above one's own grade's mean): the board offers both, the organiser picks one.

### Session 2026-12-05 (delivery OR)

- Only a template's author could manage it, so one teacher had to grade every procedure of a phase
  and project the board alone (gap reported to the user on 2026-12-03). The user asked for
  co-organisers (2026-12-05: «hagamos lo de los coorganizadores»).
- Q: What may a co-organiser do? → A: grade and see (user, 2026-12-05: «Calificar y ver»): grade
  the open answers, read the results, the classification and the record, project the board. Editing
  the items, the rules and the assignments, duplicating and archiving stay with the author.
- Q: Who adds them? → A: the template's author (user, 2026-12-05: «La autora de la prueba»), from
  «Exámenes», choosing approved colleagues by name, for one or several of their tests at once.
- A co-organiser reads what the author reads: the author's students, by display name — spec 009 FR-013
  still keeps identifications to the admin; a grade they give is recorded with them (AB3). A
  read-only account (OB) is never a co-organiser.

### Session 2026-12-05 (delivery PA)

- The December version of the project takes the final in Oulad on each finalist's phone, the
  institution's tablets as a backup and paper as the last alternative; on paper, Oulad had no way
  to record the answers, so the grade, the classification, the record and the board's awards would
  be computed by hand. The user asked for the capture of the paper sheets (2026-12-05: «hagamos la
  captura en papel»), as an extraordinary plan kept available in case something out of the
  ordinary happens.
- Q: One printed version per grade or one sheet per finalist? → A: one sheet per finalist (user,
  2026-12-05: «con hoja por finalista»): each sheet is an attempt drawn as an online start draws it
  (SO, AL), so the paper keeps the draw and the order of options of the phone.
- A finalist whose phone attempt is running gets that attempt continued on paper — the same items
  in the same order — and the options it saved come pre-marked in the capture, to compare with the
  sheet.
- A procedure is captured as the photo of its page — it goes to the AI and the queue by its code
  (AB2, AB3), so the teacher may still grade it by hand — or marked blank (0); the sheet's
  procedure pages carry only the answer code, never the name.
- A typing mistake is corrected with a reason, logged with who, when, before and after, as a
  manual grade is (AB3); a procedure's grade is the queue's, never the correction's. Double entry
  (a second teacher typing the same sheet) is not done: the capture shows a review of every letter
  before it saves, and the correction covers a mistake found later.
- The author and the co-organisers (OR) prepare, capture and correct sheets.

### Session 2026-12-05 (delivery LT)

- With every adjustment of the plan done, the user chose the load rehearsal as the next part
  (2026-12-05: «Ensayo de carga»). The plan asks for it before phase 1, against the risk «caída del
  servidor durante la fase».
- The rehearsal talks only HTTP with its target — it never reads `DATABASE_URL` — so the same
  steps run on this machine and on a rehearsal deployment. It refuses production: the API's host
  and every `*.vercel.app` (the frontend's rewrite sends `/api` to production's API, previews
  included); any other host but this machine must be named in `--confirm`.
- Its data are invented: documents of ten digits starting with 9, institutions «Colegio Ensayo
  <tag>», imported with access ending in a few days, so a rehearsal deployment cleans itself up.
- A virtual student does what the test's screen does, compressing the thinking time; a sign-in
  refused by the limit (429) is tried again as a person would, and the report counts each refusal.
- The verdict: each step's 95th percentile under its bound (saving an answer 1 s, starting 3 s,
  submitting 5 s, signing in 5 s), no server error, no request without an answer, and every
  student's test submitted; exit 1 otherwise, so it can gate a deploy.

### Session 2026-12-05 (delivery BK)

- With the load rehearsal done, the user chose the backups as the next part (2026-12-05: «Copias
  de seguridad»). The plan asks for a copy before and after each phase; the only written procedure
  was the transfer's (`docs/transfer.md` § 4), meant for one migration.
- The copy is logical — `pg_dump` of the `public` schema, as the transfer's rehearsal — plus the
  bucket's photos; Supabase's own daily backups stay as they are. This one is the organiser's: kept
  out of Supabase and proved.
- A copy counts once it has been restored: the verification restores it into an empty local
  database and compares it with the record the copy carries ("an untested backup is not a backup",
  `docs/transfer.md` § 4).
- A copy may be taken while students answer: the dump and its record share one snapshot, so they
  agree. Without that snapshot (`--no-shared-snapshot`), only before or after a phase.
- Encrypted with `BACKUP_PASSPHRASE`, AES-256, the `.tar.gz.gpg` of `docs/transfer.md` § 4.1, so one
  restore procedure serves both; the plain copy is removed once the encrypted file is proved.
- The bucket's check (`backup_storage_bucket.py`) read only `procedure_submissions` and missed the
  exam photos stored since spec 006 AB; it reads `exam_open_answers` too.

### Session 2026-12-23 (delivery EC)

- The team's teacher will use Oulad in class from 2027-01-18 (Trigonometría and Precálculo y
  cálculo, groups of 30–40). A rehearsal on a local copy — 35 invented students of one group, some
  advancing, seven stuck on the first step, five who never signed in — found that the console did
  not say who was stuck: 24 of the 35 were flagged «Necesita atención», those with 91 % right among
  them, because every student starts near 1000 and the flag asked for 1100; the five who never
  signed in were not flagged; the step a student is on showed only on each student's panel. She
  approved the list of fixes (2026-12-23: «Aprobar la lista»).
- «Attention» now has three reasons, in this order: stuck on the step of the route the student is
  on — a practice step with 15 answers or more and still not completed (FR-094, FR-128 complete it
  with 5 answers at 70 % or 4 right in 5 in a row); no answer in the window; accuracy below 60 %
  over at least 10 answers in the window. The rating no longer flags anyone. 15 and 10 are
  defaults, one constant each in `src/domain/elo/console.py`.
- A group judges a step of its own course: a student stuck in Trigonometría is flagged in the
  Trigonometría group and under «Todos», not in the group of another course. The dashboard's list
  of flags follows the set chosen (it followed «Todos» always).
- The time of the last answer goes with each row, as UTC with its zone; the screen shows «hace N
  min» within the hour, «hoy HH:MM» the same day, else the day. The dashboard and the group's steps
  are asked again every minute while open: a teacher in class sees who stopped answering.
- The group's steps are spec 008 delivery PD (FR-132); EC adds to each of its students whether
  they are stuck, by the same rule.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - What already holds keeps holding (Priority: P1) — A

**Why this priority**: the exam deadline, the windows, the exports and the teacher's access were
fixed in the last weeks; they stay fixed while the rest changes.

**Independent Test**: the existing API, integration and browser tests named in § Traceability.

**Acceptance Scenarios**:

1. **US1-AS1** — **Given** an exam started with a time limit, **When** the submission arrives up to
   30 seconds after it, **Then** it is graded; later, it is refused with 409 and the screen says
   why without retrying.
2. **US1-AS2** — **Given** an exam started or submitted, **When** the response arrives, **Then** it
   carries no correct option and no rating has moved.
3. **US1-AS3** — **Given** a teacher who is not the teacher of a student's groups, **When** they
   open that student's report, history or analysis, **Then** the answer is 404.
4. **US1-AS4** — **Given** typed text that looks like a formula or holds a control character,
   **When** the teacher exports, **Then** the workbook and the CSV keep it as text.

### User Story 2 - Exams only for my students, once (Priority: P1) — X1

**Why this priority**: today anyone with a token takes any course's exams any number of times and
sees which items were right after each try, so a result says little about what was learned.

**Independent Test**: students enrolled and not enrolled, a teacher and an admin call the exam
endpoints through the API.

**Acceptance Scenarios**:

1. **US2-AS1** — **Given** a student not enrolled in the course, or a user who is not a student,
   **When** they list, start or submit an exam of that course, **Then** the answer is 403 and no
   session is created.
2. **US2-AS2** — **Given** a template the student already submitted, **When** they start it again,
   **Then** the answer is 409 and the exam no longer appears among their pending exams.
3. **US2-AS3** — **Given** an item removed from the bank after the exam started, **When** the
   student submits, **Then** the remaining items are graded and the removed one is reported as not
   graded.
4. **US2-AS4** — **Given** a student enrolled in course X through their first group who then
   joined a second teacher's group for another course, so that the second group became their main
   group, **When** they list the exams of course X, their pending exams or start one, **Then** the
   exams assigned to their first group are there; once they join another group for course X, the
   first group's exams are no longer listed (N7; RV).

### User Story 3 - Results of my students, as they first answered (Priority: P2) — X2

**Acceptance Scenarios**:

1. **US3-AS1** — **Given** a template taken by the teacher's students, by other teachers' students
   and retaken by some, **When** the teacher opens its results, **Then** they count only the
   teacher's students and each one's first submission, per student and per item, with the option
   each chose.
2. **US3-AS2** — **Given** a template that a student has started, **When** the teacher edits its
   items, **Then** the edit is refused with 409 naming the way out (duplicate the template).
3. **US3-AS3** — **Given** a template with no assignment, **When** a student of the course lists
   exams, **Then** it is not there.

### User Story 4 - The console shows the server's figures (Priority: P2) — C1

**Acceptance Scenarios**:

1. **US4-AS1** — **Given** two students of a group with the same displayed rating and one pending,
   **When** the teacher opens the group ranking, **Then** the two share a place (1, 1, 3 …) and the
   pending student is listed last without a place, as on the student side.
2. **US4-AS2** — **Given** students in main groups, enrolment groups, inactive or test accounts,
   **When** the teacher opens the dashboard, the metrics, the group counts and each export sheet,
   **Then** every one of them lists the same students.
3. **US4-AS3** — **Given** an admin, **When** they call a teacher route, **Then** the answer is 403.
4. **US4-AS4** — **Given** students with attempts 3, 20 and 90 days ago, **When** the teacher
   picks 7 days, 30 days or «Todo» on the dashboard, **Then** the attempts, accuracy and activity
   shown count only that window (all of them for «Todo»), and the ratings and ranks stay the
   current ones.
5. **US4-AS5** — **Given** a group of course X whose students also have ratings in other
   courses, **When** the teacher opens that group's ranking, figures and «attention» list, **Then**
   they are computed on each student's course X rating, shown beside each place with the basis
   named; under «Todos», on the mean of the courses that link each student to the teacher (RV).

### User Story 5 - Every procedure reaches a teacher, graded with care (Priority: P2) — P1

**Acceptance Scenarios**:

1. **US5-AS1** — **Given** a procedure for an item of a course, **When** a teacher with a group in
   that course opens the queue, **Then** it is there; an inactive or test student's procedure is
   not, and none is left without a teacher.
2. **US5-AS2** — **Given** a pending procedure with an AI score, **When** the teacher opens it,
   **Then** the grade slider starts empty and the AI score and feedback are shown beside it; after
   a resubmission the old AI score is gone.

### User Story 6 - One attempt, even if the connection drops (Priority: P1) — RS

**Why this priority**: a template is taken once (FR-021), but today a student who starts it and
does not submit can start it again with the whole time: they see the items, leave and return with
a fresh clock. The olympiad's virtual phases are templates taken from home.

**Independent Test**: a student starts a template, starts it again before and after its time ran
out, and lists their exams, through the API on both engines.

**Acceptance Scenarios**:

1. **US6-AS1** — **Given** a template the student started and has not submitted, with time left,
   **When** they start it again, from the same device or another, **Then** they get the same
   session, its items in the same order and the seconds left, no new session is created, and the
   submission is graded as usual.
2. **US6-AS2** — **Given** that started template, **When** its assignment window closes before its
   time runs out, **Then** the student can still resume it until its time runs out.
3. **US6-AS3** — **Given** a template whose time ran out without a submission, **When** the student
   starts it again or lists their exams, **Then** the start is refused with 409 and a reason, and
   the template is not among their exams or pending exams, also after the 24-hour sweep.
4. **US6-AS4** — **Given** a standard exam (no template), **When** the student starts it twice,
   **Then** each start is a new session, as before.

### User Story 7 - Each student their own order (Priority: P1) — AL

**Why this priority**: two students side by side, or sharing answers by message, should not find
the same question in the same place with the right answer under the same letter.

**Independent Test**: several students start one template through the API on both engines, and
the order rule is checked as a pure function.

**Acceptance Scenarios**:

1. **US7-AS1** — **Given** a template with several items, **When** each of several students starts
   it, **Then** each gets every item once, in an order drawn for their session, with each item's
   options shuffled, and an option that refers to the others («Ninguna de las anteriores») last.
2. **US7-AS2** — **Given** a started template, **When** the student resumes it (FR-025), **Then**
   the items and their options come in the same order as before.
3. **US7-AS3** — **Given** a shuffled session, **When** the student submits the right options,
   **Then** every one is graded right: grading compares the chosen text, not its place.
4. **US7-AS4** — **Given** a standard exam, **When** the student starts it, **Then** its options
   come as the bank has them.

### User Story 8 - An open question: a short answer or a procedure (Priority: P1) — AB1 … AB3

**Why this priority**: the olympiad's three tests each carry open questions (1, 2 and 4). A short
answer is graded on the spot; a procedure is proposed by the AI and decided by the teachers, with
every manual change on record.

**Independent Test**: a teacher writes a template with both kinds; a student starts it, types a
short answer, uploads a photo and submits; the AI's proposal is recorded with a provider stub;
through the API on both engines.

**Acceptance Scenarios**:

1. **US8-AS1** — **Given** a template with open questions, **When** a student starts or resumes
   it, **Then** they get each statement and kind in the teacher's order and never an accepted answer
   or a reference solution; a resumed session says which procedure questions already have a photo.
2. **US8-AS2** — **Given** a short-answer question whose accepted answer is «5/2», **When** the
   student submits «2,5», «2.5» or « 5/2 », **Then** it is graded right on submission, with no AI;
   «3» is graded wrong; no rating moves.
3. **US8-AS3** — **Given** a procedure question, **When** the student uploads a photo while the
   session is open, **Then** it is kept under the answer's code, a second photo replaces the first,
   and an upload after the submission, after the deadline, to another student's session or of a
   file that is not a picture is refused; a procedure question with no photo is blank, 0.
4. **US8-AS4** — **Given** a template a student has started, **When** its teacher changes its open
   questions, **Then** the change is refused (FR-031); a duplicate carries them.
5. **US8-AS5** — **Given** a submitted procedure photo, **When** the AI is asked, **Then** the
   vision model receives the photo, the statement, the reference solution and the code — no name —
   and its four levels are recorded as a proposal; with no key or an unreadable reply the answer
   waits for the teacher with that state.
6. **US8-AS6** — **Given** a template's open answers, **When** its teacher opens the queue, **Then**
   each appears by its code — a procedure with its photo and the AI's proposal, a short answer with
   its automatic grade — and the teacher's decision is recorded.
7. **US8-AS7** — **Given** a grade a teacher changes by hand, **When** it is saved, **Then** the
   change is recorded with who, when, the grade before and after and the reason, the student sees
   that it was changed by hand, when and why, and the export carries the same record.

### User Story 9 - Two attempts, the best counts; practice tests before each phase (Priority: P1) — IN

**Why this priority**: the olympiad's virtual phases give two attempts and count the higher grade,
and a practice test before each phase checks that everyone can get in; today a template is taken
once and counts the first submission.

**Independent Test**: on both engines, a template with two attempts is taken twice and refused a
third time; its results count the best weighted attempt; a practice test is taken as often as
wanted.

**Acceptance Scenarios**:

1. **US9-AS1** — **Given** a template with two attempts, **When** a student submits it, **Then**
   they may start it again, the list says one attempt is left, and after the second a third start
   is refused.
2. **US9-AS2** — **Given** two submitted attempts and an open weight of 60 %, **When** the teacher
   opens the results, **Then** the attempt with the higher weighted grade counts, with its answers,
   its grade and the number of attempts.
3. **US9-AS3** — **Given** a practice test with unlimited attempts, **When** a student takes it
   again and again, **Then** every start is allowed and the lists mark it as a practice test.

### User Story 10 - Each attempt is a different test (Priority: P1) — SO

**Why this priority**: with two attempts, the same questions twice would measure memory; the
project draws each attempt from a bank three times the test.

**Independent Test**: on both engines, a template of six items with a draw of two gives each
attempt one easy and one hard item and one open question of each kind, the second attempt new ones.

**Acceptance Scenarios**:

1. **US10-AS1** — **Given** a template whose teacher set a draw, **When** a student starts it,
   **Then** they get that many items, one from each difficulty band, and one open question of each
   kind, and the list says how many questions the attempt has.
2. **US10-AS2** — **Given** a submitted attempt, **When** the student starts the next, **Then** its
   items and open questions are ones they were not given before, while the bank has them.
3. **US10-AS3** — **Given** a running attempt, **When** the student resumes it, **Then** they get
   the same draw, and an answer or a photo for an open question it did not draw is refused.

### User Story 11 - What I mark is saved as I go (Priority: P1) — GU

**Why this priority**: at the final a phone can die or lose its connection; the board shows the
answers as they come; neither works if answers live only in the browser until the end.

**Independent Test**: on both engines, a student marks, changes and clears options and types a
short answer; a resume with nothing kept locally gets them back; marks outside the session, after
the submission or past the time are refused.

**Acceptance Scenarios**:

1. **US11-AS1** — **Given** a running exam, **When** the student marks an option, **Then** it is
   saved on the server at once, and the screen says so — or that it stayed on the device when the
   server cannot be reached.
2. **US11-AS2** — **Given** answers saved on the server, **When** the student resumes the exam on
   another device, **Then** those answers come back marked.
3. **US11-AS3** — **Given** a submitted exam, or one whose time and grace are over, **When** a mark
   arrives, **Then** it is refused with 409.

### User Story 12 - The sheet carries the answer's code; a copied photo shows (Priority: P1) — CO

**Why this priority**: the procedure is graded blind, by code; the student needs the code before
taking the photo, and the teacher needs to see a photo two students sent.

**Independent Test**: on both engines, a procedure question comes with its code at the start, the
same in the teacher's queue; two students sending one photo are marked with each other's code.

**Acceptance Scenarios**:

1. **US12-AS1** — **Given** a template with a procedure question, **When** a student starts it,
   **Then** the question shows the code to write on the sheet, the same on a resume and in the
   teacher's queue once submitted.
2. **US12-AS2** — **Given** two answers of a template whose photos share a fingerprint, **When** the
   teacher opens the queue, **Then** each is marked with the other's code, and a different photo
   is not marked.

### User Story 13 - An institution's teacher follows their students, read only (Priority: P2) — OB

**Why this priority**: the olympiad's institutions ask to see how their students take part and
how they were graded, without access to anyone else's students and without changing anything.

**Independent Test**: on both engines, an observer of an institution sees its students'
participation, results and manual changes, nothing of another institution, and is refused on
every teacher route.

**Acceptance Scenarios**:

1. **US13-AS1** — **Given** the admin, **When** they create an observer with a username and an
   institution, **Then** the account gets a temporary password to change at first access, signs
   in to its own view, and the creation is recorded with the institution.
2. **US13-AS2** — **Given** an observer, **When** it opens its view, **Then** it sees its
   institution's groups and students by display name, each one's recent answers and last
   activity, and every test assigned to those groups with each student's submitted attempts and
   the grade that counts — a student who did not take it shown as such.
3. **US13-AS3** — **Given** a grade of one of those students changed by hand, **When** the
   observer opens its view, **Then** it sees when, before, after and the reason, never who.
4. **US13-AS4** — **Given** students of another institution, **When** the observer opens its
   view, **Then** none of them, their tests or their changes appear.
5. **US13-AS5** — **Given** an observer, **When** it calls any teacher route, **Then** it gets
   403; the admin cannot give it a group; the view is 403 for any other account.

### User Story 14 - An attempt that ran out keeps what was answered (Priority: P1) — GS

**Why this priority**: in the olympiad's virtual phases a dropped connection at the end of the
time would otherwise cost a student a whole attempt.

**Independent Test**: on both engines, a session run out unsubmitted with saved answers counts with
the grade of those answers, once.

**Acceptance Scenarios**:

1. **US14-AS1** — **Given** a session with saved options and a saved short answer whose time and
   grace ran out unsubmitted, **When** the teacher opens the results, **Then** the attempt counts
   with the grade of those answers.
2. **US14-AS2** — **Given** such a session with a procedure photo, **When** the teacher opens the
   queue, **Then** the photo is there under its code, to grade as any other.
3. **US14-AS3** — **Given** such a session, **When** the student opens their exams, **Then** it is
   in their history and a template with no attempt left is no longer theirs to take.

### User Story 15 - Each institution's best go on (Priority: P1) — CL

**Why this priority**: the olympiad's virtual phases exist to say, per institution and grade, who
goes on.

**Independent Test**: on both engines, a template with a quota classifies each institution's grade
on the attempt that counts, as its tie rule says.

**Acceptance Scenarios**:

1. **US15-AS1** — **Given** a template with quota 1 assigned to two institutions' grade 8, **When**
   the teacher opens its classification, **Then** each institution's best qualifies, a student who
   did not take it is listed as absent, and with quota 2 a tie at the last place lets both in.
2. **US15-AS2** — **Given** the tie-breaks rule and two equal grades, **When** the teacher opens the
   classification, **Then** the higher score on the open questions goes first and qualifies.
3. **US15-AS3** — **Given** a procedure still undecided, **When** the teacher opens the
   classification, **Then** the block is provisional, and closed once the teacher decides it.

### User Story 16 - The next phase is for the classified (Priority: P1) — CL

**Why this priority**: phase 2 and the final are for those who qualified; moving students between
groups by hand invites mistakes.

**Independent Test**: on both engines, a template naming a previous phase is listed and started by
that phase's classified students only.

**Acceptance Scenarios**:

1. **US16-AS1** — **Given** phase 2 naming phase 1 and phase 1's block closed, **When** its
   qualifier opens their exams, **Then** phase 2 is listed and starts; the others neither see nor
   start it (403).
2. **US16-AS2** — **Given** phase 1's block still provisional, **When** its qualifier opens their
   exams, **Then** phase 2 is not yet theirs.

### User Story 17 - Each phase has its record (Priority: P2) — AC

**Why this priority**: the project hands each phase's record to the institutions and the
Secretaría as evidence.

**Independent Test**: on both engines, a test's record lists each institution and grade as the
classification does, as a PDF and an Excel sheet.

**Acceptance Scenarios**:

1. **US17-AS1** — **Given** a classified test, **When** its teacher downloads the record, **Then**
   the PDF and the Excel sheet carry each institution and grade with ranks, grades and statuses,
   the rules and room for the signatures, and note a grade set by hand — never an identification.
2. **US17-AS2** — **Given** a block still provisional, **When** the record is downloaded, **Then** it
   is marked as a draft.
3. **US17-AS3** — **Given** the admin, **When** they pick a test and download its record, **Then**
   each student's identification is beside the name; a teacher cannot ask for that record.

### User Story 18 - Each institution gets its report (Priority: P2) — IF

**Why this priority**: the project's fourth specific objective returns to each institution what
its students showed, and whether they used the platform.

**Independent Test**: on both engines, an institution's report gives each test's results by
thinking and by question beside the municipality's, and each student's use.

**Acceptance Scenarios**:

1. **US18-AS1** — **Given** a test taken by two institutions, **When** the teacher asks for one's
   report, **Then** it gives its attendance, mean grade and share right per thinking and per
   question, each beside the municipality's, naming no other institution and showing no statement.
2. **US18-AS2** — **Given** students who practised on some days, **When** the report is read,
   **Then** each student of the institution has their recent answers, days with practice and last
   activity.
3. **US18-AS3** — **Given** the teacher, **When** they download the report, **Then** it comes as a
   PDF and as an Excel sheet; the observer reads its institution's on screen.

### User Story 19 - The final's board in the room (Priority: P2) — TB

**Why this priority**: the final is the olympiad's public moment; the room follows the finalists
without knowing who is who, and the awards are read from verified results.

**Independent Test**: on both engines, the board shows each finalist's progress by code while they
answer, and the podium and the main prize only once every grade is decided.

**Acceptance Scenarios**:

1. **US19-AS1** — **Given** the final's tests, **When** the teacher projects the board while the
   finalists answer, **Then** each institution lists its finalists by code with their multiple
   choice right so far and each test's weights, naming no one.
2. **US19-AS2** — **Given** a grade still pending, **When** the awards are asked for, **Then** they
   say how many grades are pending and name no one.
3. **US19-AS3** — **Given** every grade decided, **When** the awards are shown, **Then** each grade's
   first three and the main prize by the chosen criterion appear with their names and institutions.

### User Story 20 - The organisers share the tests (Priority: P2) — OR

**Why this priority**: an olympiad phase has hundreds of procedures to verify; one teacher cannot
grade them alone before the classification closes.

**Independent Test**: on both engines, the author adds a colleague to two templates; the colleague
grades a procedure and reads the results, classification, record and board, and is refused every
edit.

**Acceptance Scenarios**:

1. **US20-AS1** — **Given** two of an author's templates, **When** the author adds an approved
   colleague to both, **Then** the colleague lists them as co-organised, with the author's name.
2. **US20-AS2** — **Given** a co-organiser, **When** they grade a procedure of the template,
   **Then** the grade counts and its record names them, and they read the results, the
   classification, the record and the board.
3. **US20-AS3** — **Given** a co-organiser, **When** they try to edit, assign, duplicate or archive
   the template, **Then** it is refused and the template is unchanged.

### User Story 23 - Each phase is copied before and after, and the copy is proved (Priority: P2) — BK

**Why this priority**: a phase's submissions, photos and hand-made grades cannot be asked of the
students again; the plan asks for a copy before and after each phase.

**Independent Test**: on PostgreSQL, copy a database holding a phase — while rows keep arriving —
restore it into an empty database and find the same; damage a copy, break its record, drop a photo
from its bucket and see each one fail.

**Acceptance Scenarios**:

1. **US23-AS1** — **Given** a phase about to start, under way or just over, **When** the organiser
   copies it, **Then** the copy holds the database, its record — every table's rows and
   fingerprint and the phase's counts, taken at the same moment — and the bucket's photos, and its
   verification restores it into an empty database and finds the same.
2. **US23-AS2** — **Given** a copy with a file changed or a content that does not match its
   record, **When** the organiser verifies it, **Then** the verification fails naming what
   differs; and it restores into no database that holds tables, is remote or is the copy's source.
3. **US23-AS3** — **Given** a copy whose bucket lacks a photo the database cites, **When** the
   organiser verifies it, **Then** it fails.

### User Story 22 - Before phase 1, the platform is rehearsed with hundreds at once (Priority: P2) — LT

**Why this priority**: a server that falls in the middle of a phase costs students their attempt;
the plan asks for a rehearsal with several hundred students at once before phase 1.

**Independent Test**: on both engines, prepare a rehearsal through the API, have its students take
the test at once and read the report; ask for production and be refused.

**Acceptance Scenarios**:

1. **US22-AS1** — **Given** a rehearsal target, **When** the organiser prepares it and runs it,
   **Then** every invented student signs in, takes the test — resuming after a drop where it was
   drawn — and submits it, and the report gives each step's times and errors and a verdict.
2. **US22-AS2** — **Given** production's address, **When** the organiser asks for a rehearsal
   against it, **Then** it is refused whatever the confirmation says, and nothing is sent.

### User Story 21 - If the final falls back to paper, its sheets enter Oulad (Priority: P3) — PA

**Why this priority**: an extraordinary plan — the final runs in Oulad on the finalists' phones —
but if the room cannot take it there, the podium, the main prize and the record must not be
computed by hand.

**Independent Test**: on both engines, the organiser prepares sheets for three finalists (one
new, one continued from a phone, one refused), prints them, captures one with a photo and one with
a blank procedure, and corrects a typing mistake; the classification, the board and the record
follow.

**Acceptance Scenarios**:

1. **US21-AS1** — **Given** the final's finalists, **When** the organiser prepares their sheets,
   **Then** each gets one sheet — a new attempt, or their running attempt continued on paper — with
   their code, the options lettered in the session's order and each procedure's code, and while
   it waits the finalist cannot take the test online and their block stays provisional.
2. **US21-AS2** — **Given** a printed sheet answered on paper, **When** the organiser captures the
   letters, the short answers and each procedure's photo, **Then** it is graded and recorded as a
   submission marked «en papel», with who captured it, and the procedure goes to the queue.
3. **US21-AS3** — **Given** a captured sheet with a letter typed wrong, **When** the organiser
   corrects it with a reason, **Then** the grade follows and the correction is logged with who,
   when, before and after, and the record counts it.

### User Story 24 - In class, the console says who is stuck and who stopped (Priority: P1) — EC

**Why this priority**: in a class of 30–40, the teacher walks to the student who needs her; a flag
on almost everyone, or no flag on the one who never signed in, sends her to the wrong desk.

**Independent Test**: on both engines, a group with a student stuck on a step, one with no answer
and one who completed a step; read the dashboard, the group's steps and the rows' times.

**Acceptance Scenarios**:

1. **US24-AS1** — **Given** a student stuck on a practice step of the route, one with no answer in
   the window, one with low accuracy over enough answers, and others with a low rating only or few
   answers, **When** the teacher opens the dashboard, **Then** the first three are flagged with
   their reason — the step's title for the stuck one — and no one else.
2. **US24-AS2** — **Given** a student stuck on a step of course X, in a group of X and in a group
   of another course, **When** the teacher opens each group, **Then** the student is flagged in X's
   group and marked stuck in its steps, and not in the other group.
3. **US24-AS3** — **Given** a student who answered minutes ago and one who never answered, **When**
   the teacher keeps the dashboard open, **Then** the first row shows how long ago, the second no
   time, and the dashboard is asked again every minute.

### Edge Cases

- **A student moved to another group** keeps their first submissions; the former teacher keeps
  seeing them only for the course they shared (N7).
- **A template assigned to several groups, one of them of another course**: the whole assignment
  is refused; nothing is assigned (N5).
- **The grace period** applies to the server's deadline; the screen still counts down from the
  start's limit (US1-AS1).
- **Standard exams** (no template) stay unlimited in attempts: they are practice without rating
  (N3).
- **A template with no assignment**, shown to every enrolled student on `main`, is a draft from the
  switch on (FR-030): students see it again once the teacher assigns it. The precheck counts such
  templates before the switch (`docs/transfer.md` § 6; owner, 2026-10-21).
- **A sheet on paper and the phone** (PA): a finalist whose sheet waits for its capture is told, on
  the phone, that they take the test on paper; once captured, the sheet is an attempt like any
  other, so a test of one attempt is then over for them.
- **A group without a course** ranks a student linked to it by their main group on their overall
  rating (the teacher reviews every course, spec 001 FR-028d) and a student linked to it only by an
  enrolment in course X on X (FR-041a, N7).

## Requirements *(mandatory)*

### Functional Requirements

Delivery UW — the console with the design rules:

- **FR-142** [CHANGE]: The teacher console shall use one accent, the brand's violet #6C63FF with its
  strong tone #5B52E6 behind white text; no turquoise shall remain as an accent (a student's or a
  group's own colour stays); its small grey text shall read at 4.5:1 or more.
- **FR-143** [CHANGE]: The console's text shall use one type scale: 12, 14, 16, 20, 24 and 30 px,
  40 px only for big figures, and 8 or 10 px for the pixel font.
- **FR-144** [CHANGE]: The console's menu shall carry one set of line icons, not emojis; its tabs'
  and buttons' text shall carry no emoji or symbol in front; no pictographic emoji shall remain in
  the console (figures, podium, drawers, empty states, switches): each takes an icon of that set,
  and a warning sign is drawn as text in the text's colour; its tag shall read «Consola docente».
- **FR-145** [CHANGE]: The console's menu links and switches, tabs, period filters, group chips,
  sort list and row buttons shall be at least 44 px.

Delivery UC — the console before class:

- **FR-136** [CHANGE]: The console's student list shall open ordered with the students flagged for
  «attention» (FR-133) first, then by rating, with «Ordenar: Necesita atención» chosen; the other
  orders stay available.

Delivery UE — the student's saved exam:

- **FR-141** [CHANGE]: «Descartar» on a saved exam shall ask first («¿Descartar el examen
  guardado? …») and delete the draft only on yes.

Delivery UD — the console's working parts before class:

- **FR-138** [CHANGE]: The exam list shall open on a course of the teacher's own groups when she has
  one; saving an assignment with no start shall ask first («Sin fecha de inicio, el examen queda
  abierto ya para …»), assign nothing on no, and say after saving which groups it was assigned to;
  a refusal of the exam form shall also show beside its buttons.
- **FR-139** [CHANGE]: With a group chosen, the dashboard's students, mean rating and accuracy shall
  be that group's; «Dominio por tópico» shall list the topics with the lowest accuracy first; a
  click anywhere on a student's row shall open their profile.
- **FR-140** [CHANGE]: The procedures queue shall not show the AI's score, which the teacher sees
  inside the work once she opens it; a photo shall carry a link that opens it at full size.

Delivery UF — the exam form before class:

- **FR-137** [CHANGE]: The exam form shall keep what the teacher typed until it is saved or
  discarded: its tab shall go back to the exam being created or edited as it was, and start an empty
  one only when no form is open; «Cancelar», «Crear examen» and «Editar» on another exam shall ask
  first («Tienes cambios sin guardar en el examen. ¿Descartarlos?») when the form has unsaved
  changes, and keep them on «Cancelar» of that question.

**What already holds (A)**

- **FR-001** [AS-IS]: When a student starts an exam, the system shall return its items and time
  limit without any correct option.
- **FR-002** [AS-IS]: If a submission does not name exactly the items started, then the system
  shall refuse it with 400.
- **FR-003** [AS-IS]: When a submission arrives up to 30 seconds after the session's deadline, the
  system shall grade it; if it arrives later, then the system shall refuse it with 409, and the
  screen shall show the reason without retrying.
- **FR-004** [AS-IS]: The system shall change no rating when an exam is submitted.
- **FR-005** [AS-IS]: If an exam is asked for with no course, then the system shall answer 422; for
  a course with no items, 404.
- **FR-006** [AS-IS]: When a teacher assigns a template, the system shall refuse an unreadable or
  reversed window, store it in UTC and return it with its zone, and refuse a template that is not
  the teacher's.
- **FR-007** [AS-IS]: The system shall let a teacher open the report, history and analysis only of
  students of their groups — main group or enrolment group — and answer 404 for anyone else.
- **FR-008** [AS-IS]: When a teacher exports, the system shall keep typed text as text in the
  workbook and the CSV, drop characters a workbook cannot hold, and mark the CSV as UTF-8.
- **FR-009** [AS-IS]: If a teacher screen cannot load its data, then the screen shall say so,
  never show the empty state.
- **FR-010** [AS-IS]: When the stored file of a procedure cannot be read from Storage, the system
  shall serve the copy kept in the row; a PDF shall be shown as a document.
- **FR-011** [AS-IS]: The system shall accept a rating-history limit from 1 to 200 only.
- **FR-012** [AS-IS]: The system shall let a teacher grade only pending procedures of their own
  students and answer 404 otherwise.

**Exam access and attempts (X1)**

- **FR-020** [CHANGE]: The system shall let only a student enrolled in the course list, start and
  submit its exams, and refuse anyone else with 403 before creating a session (N1).
- **FR-021** [CHANGE]: If a student starts a template they already submitted, then the system
  shall refuse it with 409 — once its attempts are used, as amended by IN (FR-068); standard exams
  stay unlimited (N3).
- **FR-022** [CHANGE]: The system shall list to a student their pending exams — assigned, open and
  not yet submitted — on the exam screen (N3).
- **FR-022a** [CHANGE]: The system shall list to a student, and let them start, the exams of a
  course assigned to their main group or to the group of their enrolment in that course; an exam
  assigned to a group that no longer links them to the course is not listed (FR-040, N7; RV).
- **FR-023** [CHANGE]: The system shall store the course name from the course, not from the
  request; limit exam starts per account; and delete active sessions 24 hours after their
  deadline (N11).
- **FR-024** [CHANGE]: If an item of a started exam no longer exists, then the system shall grade
  the remaining items and report the removed one as not graded (N11).

**Resuming a started template (RS)**

- **FR-025** [CHANGE]: When a student starts a template of a course that they started in that
  course and have not submitted, while its time has not run out, the system shall return that
  same session — its items in the stored order and the whole seconds left before the deadline,
  the 30-second grace not counted — create no new session, and say that it resumed; the
  assignment window is not checked again.
- **FR-026** [CHANGE]: If a student starts a template whose time ran out without a submission,
  then the system shall refuse it with 409 and a reason the screen shows, and shall not list the
  template among the student's exams of the course or their pending exams.
- **FR-027** [CHANGE]: The system shall keep, past the 24-hour sweep of FR-023, the session of a
  template never submitted, which records that the attempt was used; it deletes the rest as
  FR-023 says.

- **FR-028** [CHANGE]: When a student starts a template, the system shall show its items in an
  order drawn for that session and each item's options in an order drawn for that session and
  item, keeping an option that refers to the others («Ninguna de las anteriores», «Todas las
  anteriores») last; a resumed session (FR-025) shall show the same orders; grading shall compare
  the chosen option's text, so no order changes a result. A standard exam keeps its order.

**The open question (AB1 … AB3)**

- **FR-060** [CHANGE]: The system shall let a template's teacher give it up to 6 open questions, in
  an order, each of one kind: a **short answer** — a statement and 1 to 10 accepted answers of up
  to 200 characters — or a **procedure** — a statement and a reference solution of up to 4,000
  characters; a template a student has started shall refuse a change to them (FR-031), and a
  duplicate shall carry them.
- **FR-061** [CHANGE]: When a student starts or resumes a template, the system shall return each
  open question's statement and kind in the teacher's order — never an accepted answer or a
  reference solution — and, on a resume, which procedure questions already have a photo.
- **FR-062** [CHANGE]: When a student submits a template, the system shall grade each short answer
  (up to 200 characters) right when it equals an accepted answer once case, accents and spaces are
  ignored, or when both are numbers of equal value — a decimal comma or point, or a fraction — with
  no call to the AI; it shall keep every open answer with the session, in the transaction that
  records it, under a code, refuse an answer to a question the template does not hold or a typed
  answer to a procedure question, change no rating, show the student which short answers were
  right, and say how many procedure answers await review.
- **FR-063** [CHANGE]: While a student's template session is open and unsubmitted, the system
  shall take one photo per procedure question — JPEG, PNG or WebP, up to 10 MB — keeping its
  fingerprint and storing it as procedures are (R9), a new one replacing the last; it shall refuse
  an upload to another student's session, after the submission or the deadline, or to a question
  that is not a procedure; a procedure question with no photo at submission is blank, 0 on every
  criterion.
- **FR-064** [CHANGE]: After a submission is answered, the system shall ask a vision model, with the
  procedure function's or the general key, for a level 0–3 on each of the rubric's four criteria for
  every procedure answer with a photo, sending the photo, the statement, the reference solution and
  the answer's code and never the student's name, username or identification; it shall record the
  levels and a short comment as the AI's proposal; with no key, a failure or an unreadable reply the
  answer waits for the teacher, its state saying why.
- **FR-065** [CHANGE]: The system shall show a template's teacher — only them — its open answers by
  code, never by the student's name or username: a procedure with its photo and the AI's proposal,
  a short answer with what was typed and its automatic grade; and shall record the grade the
  teacher sets.
- **FR-066** [CHANGE]: The system shall record every manual grade — a teacher's grade for a
  procedure, and any change of an automatic short-answer grade or of an earlier manual grade — with
  who set it, when, the grade before and after and a reason of 5 to 500 characters, which it shall
  require; the student's view of their open answers shall show that the grade was set or changed by
  hand, when and why, never who; the export shall carry the same record, which the institution's
  report (the olympiad's adjustment 12, not yet built) reads.
- **FR-067** [CHANGE]: The system shall count a short answer in the template's results on
  submission and a procedure answer once a teacher decided it — per student, the short answers right
  of total, the procedure points of the decided ones, how many await the teacher and how many grades
  were set by hand — and the teacher's export shall carry each open answer's grade and whether and
  why it was changed by hand.

**Attempts and practice tests (IN)**

- **FR-068** [CHANGE]: The system shall let a teacher set how many attempts a template allows — 1
  (the default) to 5, or 0 for unlimited — and shall let a student start it while attempts are left,
  listing how many remain; past them, a start is refused with 409.
- **FR-069** [CHANGE]: The system shall count as an attempt each submission and each session never
  submitted whose time ran out (FR-026); a session still running resumes (FR-025) and is not a new
  attempt.
- **FR-070** [CHANGE]: The system shall count, per student, the first submission of a template that
  allows one attempt, and otherwise the attempt with the highest grade, the earliest on a tie; the
  results show that attempt's answers, its grade and how many attempts the student made.
- **FR-071** [CHANGE]: The system shall let a teacher mark a template as a practice test, show the
  mark to the teacher and to the student, and keep it for the classification and the records,
  which never count it.
- **FR-072** [CHANGE]: The system shall grade an attempt as its multiple choice's percentage times
  (100 − w) % plus its open questions' mean times w %, w the template's open weight (0–100, 0 by
  default), each open question 0 or 100 % (short) or its 0–12 as a percentage (procedure); a
  procedure not yet decided counts 0 and marks the grade pending.
- **FR-073** [CHANGE]: Once a student has started a template, the system shall refuse to change
  its attempts, practice mark or open weight (409), as it refuses to change its items (FR-031); a
  duplicate carries them.

**A different test per attempt (SO)**

- **FR-074** [CHANGE]: The system shall let a teacher set how many items each attempt of a template
  draws — 0 (every item, the default) up to the template's items — and shall refuse a larger
  number with 422.
- **FR-075** [CHANGE]: When a template draws N items, the system shall give each attempt N items,
  one from each of N bands of the template's items sorted by difficulty, whose sizes differ by at
  most one.
- **FR-076** [CHANGE]: When a template draws, the system shall give each attempt one open question of
  each kind the template has, prefer — for items and open questions alike — those the student was
  not given in an earlier attempt, keep an attempt's draw on a resume, and accept answers and
  photos only for the open questions the attempt drew.
- **FR-077** [CHANGE]: The system shall keep the draw among a template's rules: shown to the teacher
  and, as the attempt's number of questions, to the student; locked once a student started (409,
  FR-073); carried by a duplicate.

**Each answer saved as it is marked (GU)**

- **FR-078** [CHANGE]: When a student marks, changes or clears the option of an item in their
  running exam, the system shall save it on the server at once, keeping one option per item.
- **FR-079** [CHANGE]: When a student types the answer to a short open question of their running
  exam, the system shall save the text (up to 200 characters) on the server once typing pauses.
- **FR-080** [CHANGE]: When a student resumes an exam (FR-025), the system shall return the saved
  options and short answers, and the screen shall show them marked, what the device still holds
  for the same session taking precedence.
- **FR-081** [CHANGE]: The system shall accept a saved answer only for the student's own session,
  not submitted and within its time and grace (else 409), and only for one of its items and that
  item's options, or one of its short open questions (else 400); another student's session is
  404.

**The code on the sheet and the same photo twice (CO)**

- **FR-082** [CHANGE]: When a student starts or resumes an exam with procedure questions, the
  system shall give each its answer code (the code of AB2), create the answer for it if needed —
  holding no text and not submitted, so nothing reads it as an answer before the submission — and
  show the code with the question as the one thing to write on the sheet.
- **FR-083** [CHANGE]: The system shall mark, in the teacher's queue, every answer of a template
  whose photo's fingerprint another answer of the template shares, naming the other answers' codes;
  it shall not refuse or grade the photo for it.
- **FR-084** [CHANGE]: The export's «Abiertas» sheet shall name, for each answer, the codes of the
  other answers of its template sent with the same photo.

**Read-only accounts (OB)**

- **FR-085** [CHANGE]: When the admin creates an observer with a username and an institution,
  the system shall create an approved teacher account marked with that institution, with a
  temporary password to change at first access (spec 004 FR-031), record the creation with the
  institution, and tell the sign-in and the profile the mark; the system shall answer 403 to the
  observer on every teacher route and refuse it as a group's owner; a missing institution or a bad
  username is 400.
- **FR-086** [CHANGE]: The system shall give an observer, and only an observer (else 403), the
  groups whose institution matches its own by spec 009's key and the active, non-test students
  whose main group is one of them — named by their display name, never their username — with their
  practice answers in the last 30 days and their last activity.
- **FR-087** [CHANGE]: For every non-archived test assigned to one of those groups, the system
  shall give the observer, per student of the institution, the submitted attempts and the grade of
  the attempt that counts (FR-070, FR-072), computed as for the template's teacher, and whether
  the test is a practice test.
- **FR-088** [CHANGE]: The system shall give the observer every manual grade (FR-066) of those
  students' open answers in those tests — the student, the test, the question's position, when,
  before, after and the reason — and never who set it or the answer's code; the observer's view
  shall offer no export and no control that changes anything.

**An attempt that ran out (GS)**

- **FR-089** [CHANGE]: When a template session's time and grace run out without a submission, the
  system shall submit it with its saved answers (FR-078, FR-079) — an item with no saved option
  unanswered, a procedure with its photo pending the teacher (FR-063), one without it blank — and
  record it as any submission, marked as sent when the time ran out (amends FR-026: the attempt
  is used and graded).
- **FR-090** [CHANGE]: The system shall do so once per session — never while its stored deadline,
  the grace included, is not over, and never over the student's own submission — by a sweep every
  minute and before the student's exam lists, the teacher's results, queue and export, and the
  observer's view.
- **FR-091** [CHANGE]: The student shall find such an attempt in their history, and it shall count
  toward the template's attempts like a submission (FR-069, FR-070).

**The classification (CL)**

- **FR-092** [CHANGE]: The system shall classify a template's students — those whose main group is
  assigned it — per institution (by spec 009's key) and grade, on the grade of the attempt that
  counts (FR-070, FR-072), each with their rank (competition ranks) and status: qualifies, does not
  qualify, unresolved tie, or absent (did not take it, listed last); with quota 0, a ranking only.
- **FR-093** [CHANGE]: With the tie rule `all`, the system shall rank by grade alone and let every
  student whose rank is within the quota qualify, so a tie at the last place lets every tied
  student in.
- **FR-094** [CHANGE]: With the tie rule `break`, the system shall settle equal grades by, in order,
  the open part of the attempt that counts, the share right of its items in the template's highest
  difficulty level (the top third by difficulty), and the grade that counts in the previous phase's
  template; students still equal at the cut shall be marked as an unresolved tie for the organisers.
- **FR-095** [CHANGE]: While a grade in a block is pending (FR-072), the system shall show the block
  as provisional; it is closed once every grade in it is decided.
- **FR-096** [CHANGE]: A template shall carry its quota per institution and grade (0–50), its tie
  rule (`all` or `break`) and its previous phase — another of the teacher's templates, never
  forming a cycle (else 422) — which change at any time and are carried by a duplicate.
- **FR-097** [CHANGE]: The system shall give the classification to the template's teacher and, for
  its institution's blocks only, to an observer (OB); a practice test has none.
- **FR-098** [CHANGE]: A template naming a previous phase shall be listed to and started by only the
  students who qualify — or are in an unresolved tie — in a closed block of the previous phase's
  classification (else not listed, and 403 on a start).

**The records (AC)**

- **FR-099** [CHANGE]: The system shall give a test's teacher its record as a PDF (with room for
  the responsible teachers' signatures) or an Excel sheet (else 400): the test, its quota and tie
  rule, and one table per institution and grade in the classification's order (FR-092) with the
  rank, the display name, the grade that counts, the tie-breaks' scores, the attempts and the status.
- **FR-100** [CHANGE]: Each row shall note what the organisers must see beside a grade: a grade
  still pending, a submission sent when the time ran out (FR-089) — kept with the submission —
  and how many open grades were set by hand (FR-066).
- **FR-101** [CHANGE]: While a block of the classification is provisional (FR-095) the record shall
  say it is a draft; with every block closed, that it is final.
- **FR-102** [CHANGE]: The admin shall list every test not archived with its teacher and download
  any test's record, which carries each student's identification beside the name, as
  spec 009 FR-013 allows the admin alone; a teacher's record never does, and the admin's routes
  refuse a teacher (403).

**The institutions' report (IF)**

- **FR-103** [CHANGE]: The system shall read each item's topic as a mathematical thinking — MEN's
  five, «Razonamiento lógico», or «Sin clasificar» — by a table the committee reviews, under which
  every topic of the olympiad banks is classified.
- **FR-104** [CHANGE]: For each test given to an institution's groups (not archived, not practice),
  the report shall give the institution's assigned and presenting students, their mean grade and
  classified students, and the share right on the attempt that counts per thinking and per
  question — the question by its place, topic, thinking and difficulty level — each beside every
  assigned student's of every institution; it shall name no other institution and show no
  statement.
- **FR-105** [CHANGE]: The report shall give each active, non-test student of the institution their
  practice answers and days with practice in the last 90 days and their last activity.
- **FR-106** [CHANGE]: The teacher shall pick among their groups' institutions (another is 404) and
  get the report of their own tests and groups as data, a PDF or an Excel sheet (another format is
  400); the observer shall read its institution's report — every test given to its groups — on
  screen.

**The final's board (TB)**

- **FR-107** [CHANGE]: For the final's tests the teacher picks, the board shall list each
  institution's finalists — the active, non-test students whose main group is assigned a test — by
  a code that tells neither their name nor their grade, stable for the board, with their state (not
  started, answering, submitted) and their multiple-choice items right, answered and in total: from
  the options saved so far while answering, from the attempt that counts once submitted.
- **FR-108** [CHANGE]: The board shall show each test's weights — multiple choice and open
  questions, and which kinds of open question it has — and never an open question's result, a name
  or a username while the finalists answer; the screen refreshes on its own.
- **FR-109** [CHANGE]: Once every grade of the chosen tests is decided, the awards shall give each
  test's first three by the grade, then the open questions, then the hardest items, equals sharing
  a place marked as tied, with their display names and institutions.
- **FR-110** [CHANGE]: The awards shall give the main prize's winner — several when tied — by the
  criterion asked for: the highest percentage (option A) or the most standard deviations above
  the mean of one's own test's finalists (option B).
- **FR-111** [CHANGE]: While a grade of the chosen tests is pending the awards shall give only how
  many are and no name; the board takes 1 to 12 of the teacher's own tests (else 400, another's
  403) and a known criterion (else 400).

**A template's co-organisers (OR)**

- **FR-112** [CHANGE]: The author of a template shall make co-organisers of one or several of
  their templates at once, among the approved, active teacher accounts other than themselves and
  never a read-only account (OB), and shall remove one; a co-organiser may leave on their own; a
  duplicate keeps its source's co-organisers.
- **FR-113** [CHANGE]: The author and the co-organisers shall read a template's co-organisers, by
  the name colleagues see.
- **FR-114** [CHANGE]: A teacher's list of templates shall give, after their own, the ones they
  co-organise, each marked as such with its author's name.
- **FR-115** [CHANGE]: A co-organiser shall grade the template's open answers — the grade recorded
  with them (FR-066) — and read its results, classification, record and board as its author does;
  editing it, its rules, its open questions and its assignments, duplicating, archiving it and
  choosing its co-organisers shall stay the author's (403 to anyone else).
- **FR-116** [CHANGE]: A teacher who neither wrote nor co-organises a template shall read nothing
  of it: 403 for the template's routes, 404 for one of its open answers (FR-065).

**The final's sheets on paper (PA)**

- **FR-117** [CHANGE]: When the author or a co-organiser of a template prepares sheets on paper
  for some of its students — those of its groups (by main group) who may take it, for a later
  phase its previous phase's qualifiers (FR-098) — the system shall give each one sheet: the sheet
  already waiting, else their running attempt continued on paper, else a new attempt drawn as an
  online start draws it (FR-028, FR-074 … FR-076); a student with no attempt left, or not among
  the template's students, gets none, and the response says why.
- **FR-118** [CHANGE]: A sheet shall print the template's title and time, the student's display
  name, institution and board code (FR-107), each item in the session's order with its options in
  the session's order lettered A, B, …, a box per short question, and each procedure on a page of
  its own carrying only its answer code (FR-082); never the correct option.
- **FR-119** [CHANGE]: While a student's sheet waits for its capture, the system shall refuse to
  start, resume, save or submit that template online for them (409, saying the test is on paper),
  leave it out of their lists, never grade it as an attempt that ran out (FR-089) nor count it as an
  attempt used, show them on the board as on paper, and keep their classification block
  provisional (FR-094).
- **FR-120** [CHANGE]: When the author or a co-organiser captures a sheet — the option marked per
  item or none, the text of each short answer, and for each procedure the photo of its page or the
  mark «en blanco» (422 without one or the other) — the system shall grade and record it as a
  submission (FR-062, FR-063), marked as captured from paper, with who captured it and what was
  typed logged in the same transaction; a sheet is captured once (409 after).
- **FR-121** [CHANGE]: When the author or a co-organiser corrects a captured sheet's options or
  short answers with a reason (5–500 characters), the system shall regrade it in one transaction
  and log the correction with who, when, the reason, before and after; a correction that changes
  nothing, or one before the capture, is refused; a procedure's grade stays the queue's (FR-066).
- **FR-122** [CHANGE]: The classification, the record and the institutions' report shall read a
  captured sheet as the attempt it is; the record shall note a sheet captured from paper and its
  typing corrections, and a sheet still to capture (FR-100).

**The exam load rehearsal (LT)**

- **FR-123** [CHANGE]: The load rehearsal shall refuse a target that is production — the API's host
  `levelup-elo.onrender.com` or any `*.vercel.app` — whatever its confirmation, and any other host
  but this machine unless `--confirm` names it exactly; it shall reach its target only through the
  HTTP API, never through a database URL.
- **FR-124** [CHANGE]: When the organiser prepares a rehearsal, the system shall create, through the
  target's admin and teacher API, a teacher (their temporary password changed), one group per
  institution with the grade and its olympiad course, the invented students imported into them as
  semillero of that grade with access ending in the given days, and a test of the grade's olympiad
  course — the given items, each attempt drawing the given number, a short and a procedure
  question — assigned to every group; and write a plan holding only invented credentials.
- **FR-125** [CHANGE]: When the organiser runs a plan, each invented student shall, starting spread
  over the ramp, sign in (a sign-in refused with 429 tried again after a pause, up to six times),
  find the test among their pending ones, start it, save each answer as they mark it after a
  thinking time, save the short answer, upload the procedure's photo and submit; the given share
  shall drop halfway, sign in again and resume the same session. `/api/health` is timed every
  5 s meanwhile.
- **FR-126** [CHANGE]: The rehearsal shall report, per step, the requests, the answered with 2xx,
  the others by status (0 = no answer) and the 50th, 95th and 99th percentile and the maximum of
  the answered; how each student ended; and a verdict that fails on a step's 95th percentile over
  its bound, a 5xx, a request without an answer or a student who did not submit — exit 1 then —
  and saves it as JSON when asked.
- **FR-127** [CHANGE]: The local mode shall start this checkout's server on a throwaway database —
  a new SQLite file, or a new database beside the local PostgreSQL of
  `POSTGRES_TEST_DATABASE_URL`, dropped at the end — with no AI key, prepare and run the rehearsal
  against it, and stop it.

**A phase's backups (BK)**

- **FR-128** [CHANGE]: When the organiser backs up a phase, the system shall refuse a folder that
  is not empty, only read the source, and in one read-only repeatable-read transaction whose
  snapshot `pg_dump` takes (`--snapshot`) dump the `public` schema and record every table's rows
  and order-independent fingerprint, the schema version and, for each test named, its title,
  course and counts — submissions, students, ran out, on paper, running, sheets waiting, open
  answers, photos, grade changes and paper captures — so the dump and the record see the same data
  while students answer; and write `meta.json` and `SHA256SUMS` of every file.
- **FR-129** [CHANGE]: With `--encrypt`, the system shall require `BACKUP_PASSPHRASE` of 12
  characters or more, encrypt the whole copy into one `<folder>.tar.gz.gpg` (gpg, AES-256), decrypt
  it again and compare it with the archive, and then remove the plain copy unless `--keep-plain`
  says otherwise; no plain archive is left.
- **FR-130** [CHANGE]: When the organiser verifies a copy (a folder or its `.gpg`, decrypted with
  `BACKUP_PASSPHRASE`), the system shall check every file against `SHA256SUMS` with none missing or
  added, list the dump, restore it only into a database without tables — refusing a remote host
  unless `--allow-remote-scratch` and the copy's source always — and compare every table's rows and
  fingerprint, the schema version and each test's counts with the record; any difference fails
  with exit 1.
- **FR-131** [CHANGE]: The bucket's copy shall count as cited every `storage_url` of
  `procedure_submissions` and of `exam_open_answers`; the verification shall check each object's
  SHA-256 and that every photo the restored copy cites is in the copy's bucket, and fail a copy
  without the bucket that cites photos unless `--database-only` says the photos were copied apart.
- **FR-132** [CHANGE]: The backup and the verification shall print counts and checks only — never a
  student's name, an answer, a reason or a stored path; the copy itself holds student data and is
  never committed.

**The class rehearsal (EC)**

- **FR-133** [CHANGE]: The system shall flag a student of the teacher's set for «attention», in
  this order of reasons: stuck — on the step of the 10.° and 11.° route they are on, a practice step
  with `STUCK_ANSWERS` (15) answers or more and not completed; inactive — no answer in the window;
  low accuracy — below 60 % over `ATTENTION_MIN_ANSWERS` (10) answers or more in the window. A
  group judges the step of its own course, «Todos» any course that links the student to the
  teacher; the rating alone flags no one (this changes FR-041's list). The group's steps (spec 008
  FR-132) shall mark each student stuck by the same rule.
- **FR-134** [CHANGE]: Each set's figures shall carry, for each flagged student, the reason and,
  when stuck, the step's title; the screen shall show them in words («Trabado en «…»», «Sin
  actividad», «Acierto bajo») and take its flags from the set chosen.
- **FR-135** [CHANGE]: Each dashboard row shall carry the time of the student's last answer in the
  window as UTC with its zone (none without an answer); the screen shall show it in the teacher's
  time — «hace N min» within the hour, «hoy HH:MM» the same day, else the day — and ask the server
  again for the dashboard and for the group's steps every minute while they are open.

**Templates and results (X2)**

- **FR-030** [CHANGE]: While a template has no assignment, the system shall show it to no student
  (N2).
- **FR-031** [CHANGE]: If a teacher edits the items of a template that a student has started, then
  the system shall refuse it with 409 and offer to duplicate the template (N5).
- **FR-032** [CHANGE]: When a teacher assigns a template to groups, the system shall refuse a group
  of another course and commit all groups or none (N5).
- **FR-033** [CHANGE]: The system shall compute a template's results over the teacher's own
  students and each one's first submission — or, with several attempts, the attempt that counts
  (FR-070) — per student and per item, and store the option chosen for each item (N4).

**The console from the server (C1)**

- **FR-040** [CHANGE]: The system shall build one student set for a teacher — active, non-test
  students of the teacher's groups, by main group or enrolment group — and use it for the
  dashboard, the metrics, the group counts and every export sheet, showing each student's data
  only for the courses of those groups (N6, N7).
- **FR-041** [CHANGE]: The system shall compute the group summary, the ranking with competition
  ranks and the «attention» list from `RatingReadService` (AGENTS.md R15), and the screens shall
  render them as given (N8).
- **FR-041a** [CHANGE]: The system shall compute a group's summary, ranking and «attention» list on
  the rating spec 001 FR-028d gives that group: its course's rating when the group has a course;
  for a group without a course, the FR-041b rating over the links through that group (N7; RV).
- **FR-041b** [CHANGE]: The system shall compute the summary, ranking and «attention» list of the
  whole set («Todos») on each student's mean of the ratings of the courses that link them to the
  teacher, or on their overall rating when one of those links names no course (owner, 2026-10-21;
  RV).
- **FR-041c** [CHANGE]: Each ranking entry shall carry the rating and rank label it was ranked on,
  and each student row of the dashboard those of «Todos»; the screens shall show them and name the
  basis, and the dashboard shall send no other rating of the student — not the overall rating,
  which counts courses of other teachers (FR-040, N7; RV).
- **FR-042** [CHANGE]: The system shall answer 403 to a user who is not a teacher on every teacher
  route, and the screens shall offer no control that does nothing (N10).
- **FR-043** [CHANGE]: When the teacher picks 7 days, 30 days or the whole history on the
  dashboard, the system shall compute each student's attempts and accuracy and the activity
  metrics over that window on the server; ratings and ranks stay the current ones (N10, owner
  2026-10-19).

**The procedures queue (P1)**

- **FR-050** [CHANGE]: The system shall show a pending procedure to the teachers of the groups
  enrolled in the item's course, only for active non-test students, so that no procedure is left
  without a teacher (N9).
- **FR-051** [CHANGE]: The grade slider shall start empty, with the AI score and the AI feedback
  shown beside it; a resubmission shall clear the AI score of the earlier round (N9).

### Key Entities

- **Exam template**: a teacher's set of items of one course, with a time limit; private until
  assigned; locked once started.
- **Assignment**: a template given to one of the teacher's groups, with an optional UTC window.
- **Exam session**: one student's start and submission; graded on the server; never moves a
  rating.
- **Teacher's student set**: the students the console, metrics and exports describe.
- **Sheet on paper** (PA): an attempt a teacher printed for a student, waiting for its capture or
  captured — then a submission marked so, with every capture and correction logged.
- **Basis**: the rating a set of the console is ranked on — a course's rating, or the mean of the
  courses that link each student to the teacher (FR-041a, FR-041b).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 exam sessions created by users who are not enrolled students of the course.
- **SC-002**: The same students in the dashboard, the metrics, the group counts and the four
  export sheets, for every teacher of the test data.
- **SC-003**: 0 ranks, means, thresholds or windowed counts computed in the browser (checked by reading the
  screens' code in review and by a test of the server's ranking).
- **SC-004**: 0 pending procedures without a teacher who can grade them.

## Assumptions

- Exams never move a rating (spec 001 FR-032, out of this spec).
- Group membership, roles and invitations belong to spec 004; this spec only uses its rule.
- A course enrolled from the catalogue has its group's teacher (spec 001 FR-028v, delivery TCH), so
  FR-050 finds a teacher for its procedures; enrolments without a group made before it are kept.
- The grade's rating effect belongs to spec 001 block 7.
- V1 is disconnected at the switch and retired (roadmap F-10); survey finding T12 is V1's only.
- At the switch production holds only demo accounts (owner, 2026-10-21), so the templates that
  become drafts (FR-030) are counted, not converted.

## New Decisions and Contradictions

| # | Point (survey) | Recommendation |
|---|---|---|
| N1 | Exams and enrolment (T3) | Only enrolled students, as practice (spec 001 FR-037); 403 for anyone else, teachers and admins included. |
| N2 | Publishing a template (T4) | Private until assigned: a template with no assignment is a draft. |
| N3 | Attempts (T5) | One graded attempt per template; standard exams unlimited. After submitting, the score and which items were right, as today. Pending exams listed on the exam screen and dropped once submitted. |
| N4 | Results (T6) | The teacher's own students, first submission only; per student and per item; the chosen option stored. |
| N5 | Editing a template already taken (T7) | Lock its items once any student has started it; the teacher duplicates it to change it. Assignment checks the course and commits all groups or none. |
| N6 | The teacher's student set (T13, T14) | One set everywhere: active, non-test students of the teacher's groups, by main or enrolment group. |
| N7 | After a student moves (T13) | The former teacher keeps the student only while an enrolment through one of their groups remains, and sees only that course's data. |
| N8 | Ratings in the console (T17) | From the server: group summary, competition ranking and «attention» list (R15); the browser renders them. Test students excluded from rankings. |
| N9 | The procedures queue and the slider (T15, T16) | Follow the item's course; active non-test students only; the slider starts empty; show the AI feedback; clear the AI score on resubmission. |
| N10 | Admins on teacher routes and dead controls (T20) | Teacher routes for teachers only (admins use the admin console); remove the discarded query and the unused client calls. **Owner (2026-10-19): the range buttons stay and work** — 7 days, 30 days, whole history (FR-043). |
| N11 | Exam smells (T8) | Course name from the server; a per-account limit on exam starts; delete active sessions 24 h after their deadline; a removed item is reported, not a 409 forever. |
| N12 | Review of 2026-10-20 (delivery RV) | **Owner (2026-10-21): fixed before the switch.** A student's exams follow every group that links them to the course (FR-022a). A group ranks on its course; «Todos» on the mean of each student's courses with the teacher (FR-041a … c). Templates without an assignment: documented and counted, not converted. |

**For spec 001 (not decided here):** survey T10 — grading a procedure whose item no longer exists
records 0 applied (spec 001 FR-024f) but marks the submission `elo_applied = 1` with the computed
delta. Decided by the owner (2026-10-19), after free exercise ids were found to look the same as
removed items: keep grading every procedure and record what was applied, 0 — done as
spec 001 FR-024m (delivery PM). The earlier approval of a 409 was withdrawn.

## Out of Scope *(mandatory)*

- The rating effect of a grade, of exams and of PvP — spec 001 (block 7 for procedures).
- Group membership, roles, invitations and the student-route role boundary in general — spec 004.
- AI providers, keys, KatIA and the teacher's AI analysis — spec 005.
- Storage, stored images and the database mechanics — spec 002.
- V1 beyond keeping it working until it is retired (roadmap F-10).
- The final's written tie-break problem and its main prize; a draw by topic or by thinking (pensamiento) inside the difficulty bands.
- Reading the code written on a photographed sheet automatically, and comparing photos across
  templates or by likeness rather than by fingerprint.
- An observer of several institutions, an observer's export, and a per-student view beyond the
  figures of FR-086 … FR-088 (OB).
- A co-organiser who edits or assigns a template, co-organisers added by the admin, and the
  co-organised templates in the teacher's XLSX export or the institutions' report (OR).
- Reading the marks of a sheet automatically, double entry of a sheet, sheets for a practice test
  and a server-side PDF of the sheets: the browser prints them (PA).
- In the load rehearsal: the browser and its assets, the League's sockets, the teacher's screens
  while students answer, and a rehearsal deployment itself — the owner provides it (LT).
- In the phase backups: restoring production from a copy (the owner's, `docs/transfer.md` § 4.1),
  copies on a schedule, and Supabase's own backups (BK).
- In the class rehearsal: a live board of practice, notifications to the teacher, and a stuck
  rule for courses without the 10.° and 11.° route (EC).

## Traceability *(mandatory)*

Rows of delivery A cite tests that exist today; the rest are filled by the pull request that
closes their delivery.

| Requirement / Scenario | Delivery | Test |
|---|---|---|
| FR-141 | UE | `frontend/e2e/student-functions.spec.ts › «Descartar» pregunta antes de borrar el examen guardado (FR-141)` |
| FR-142 | UW | `frontend/e2e/teacher-app-design.spec.ts › un solo acento: el violeta de la marca, sin turquesa (FR-142)` |
| FR-143 | UW | `frontend/e2e/teacher-app-design.spec.ts › una sola escala de tamaños de letra (FR-143)` |
| FR-144 | UW | `frontend/e2e/teacher-app-design.spec.ts › el menú lleva íconos de línea y los botones, texto sin emojis (FR-144)` |
| FR-145 | UW | `frontend/e2e/teacher-app-design.spec.ts › menú, pestañas, filtros y botones miden al menos 44 px (FR-145)` |
| FR-138 | UD | `frontend/e2e/teacher-functions.spec.ts › la lista abre en el curso de sus grupos; sin inicio, asignar pregunta antes y dice lo que hizo (FR-138)` |
| FR-139 | UD | `frontend/e2e/teacher-functions.spec.ts › con un grupo elegido, las cifras son las de ese grupo (FR-139)`<br>`frontend/e2e/teacher-functions.spec.ts › los temas más flojos van primero y la fila abre el perfil (FR-139)` |
| FR-140 | UD | `frontend/e2e/teacher-functions.spec.ts › la cola no muestra el puntaje de la IA y la foto se abre en tamaño completo (FR-140)` |
| FR-137 | UF | `frontend/e2e/screens-fixes.spec.ts › la pestaña del formulario vuelve al examen que estabas editando, tal como iba (FR-137)`<br>`frontend/e2e/screens-fixes.spec.ts › «Cancelar» con cambios sin guardar pregunta antes de descartarlos (FR-137)`<br>`frontend/e2e/screens-fixes.spec.ts › sin cambios, «Cancelar» cierra sin preguntar (FR-137)` |
| FR-136 | UC | `frontend/e2e/class-screens.spec.ts › la lista abre con quien necesita atención primero (FR-136)` |
| US1-AS1 | A | `tests/integration/test_exam_submit_deadline.py::test_a_submission_just_after_the_limit_is_graded`<br>`tests/integration/test_exam_submit_deadline.py::test_a_submission_long_after_the_limit_is_refused`<br>`frontend/e2e/exam-deadline.spec.ts › un rechazo del servidor no se reintenta y muestra su motivo` |
| US1-AS2 | A | `tests/api/test_spec001_answer_pins.py::test_spec001_exam_responses_never_carry_the_correct_option`<br>`tests/api/test_spec001_answer_pins.py::test_spec001_exam_submission_changes_no_rating` |
| US1-AS3 | A | `tests/api/test_teacher_resource_access.py::test_student_routes_require_current_teacher_relationship` |
| US1-AS4 | A | `tests/integration/test_teacher_export_cells.py::test_the_workbook_keeps_typed_text_as_text`<br>`tests/integration/test_teacher_export_cells.py::test_the_csv_neutralises_formulas_and_declares_utf8` |
| US2-AS1 | X1 | `tests/integration/test_spec006_x1_exams.py::test_only_enrolled_students_reach_exams` |
| US2-AS2 | X1 | `tests/integration/test_spec006_x1_exams.py::test_a_template_is_graded_once`<br>`tests/integration/test_spec006_x1_exams.py::test_pending_drops_a_submitted_template` |
| US2-AS3 | X1 | `tests/integration/test_spec006_x1_exams.py::test_a_removed_item_is_reported_not_blocking`<br>`frontend/e2e/spec006-x1-pending.spec.ts › una pregunta retirada del banco se muestra como no calificada` |
| US2-AS4 | RV | `tests/integration/test_spec006_x1_exams.py::test_a_second_group_keeps_the_first_groups_exams` |
| US3-AS1 | X2 | `tests/integration/test_spec006_x2_templates.py::test_results_count_my_students_first_submission`<br>`frontend/e2e/spec006-x2-templates.spec.ts › los resultados muestran a cada estudiante con la opción que eligió` |
| US3-AS2 | X2 | `tests/integration/test_spec006_x2_templates.py::test_a_started_template_cannot_change_its_items` |
| US3-AS3 | X2 | `tests/integration/test_spec006_x2_templates.py::test_an_unassigned_template_is_a_draft` |
| US4-AS1 | C1 | `tests/integration/test_spec006_c1_console.py::test_the_summary_comes_from_the_server`<br>`tests/integration/test_spec006_c1_console.py::test_the_group_ranking_leaves_out_test_students`<br>`frontend/e2e/spec006-c1-console.spec.ts › el ranking, el promedio y «atención» son los del servidor (US4-AS1, FR-041)` |
| US4-AS2 | C1 | `tests/integration/test_spec006_c1_console.py::test_every_place_lists_the_same_students` |
| US4-AS3 | C1 | `tests/integration/test_spec006_c1_console.py::test_an_admin_gets_403_on_teacher_routes` |
| US4-AS4 | C1 | `tests/integration/test_spec006_c1_console.py::test_the_dashboard_counts_the_chosen_window`<br>`frontend/e2e/spec006-c1-console.spec.ts › 7d, 30d y Todo piden esa ventana al servidor (US4-AS4, FR-043)` |
| US4-AS5 | RV | `tests/integration/test_spec006_c1_console.py::test_a_group_ranks_on_its_course`<br>`tests/integration/test_spec006_c1_console.py::test_all_groups_rank_on_the_courses_linked_to_the_teacher`<br>`frontend/e2e/spec006-c1-console.spec.ts › cada grupo se ordena por su curso y «Todos» por la media de sus cursos contigo (US4-AS5, FR-041c)` |
| US5-AS1 | P1 | `tests/integration/test_spec006_p1_queue.py::test_the_queue_follows_the_items_course`<br>`tests/integration/test_spec006_p1_queue.py::test_inactive_and_test_students_are_not_queued` |
| US5-AS2 | P1 | `tests/integration/test_spec006_p1_queue.py::test_a_resubmission_clears_the_ai_score`<br>`frontend/e2e/spec006-p1-grade.spec.ts › la nota empieza vacía y la de la IA se muestra al lado, con su retroalimentación (US5-AS2, FR-051)` |
| US6-AS1 | RS | `tests/integration/test_spec006_rs_resume.py::test_a_started_template_resumes_with_the_time_left`<br>`frontend/e2e/spec006-rs-resume.spec.ts › en otro dispositivo retoma con el tiempo que queda y lo dice`<br>`frontend/e2e/spec006-rs-resume.spec.ts › en el mismo dispositivo recupera las respuestas guardadas de esa sesión` |
| US6-AS2 | RS | `tests/integration/test_spec006_rs_resume.py::test_resuming_does_not_need_the_window_open` |
| US6-AS3 | RS | `tests/integration/test_spec006_rs_resume.py::test_an_attempt_whose_time_ran_out_is_used`<br>`tests/integration/test_spec006_rs_resume.py::test_the_sweep_keeps_an_unsubmitted_template_attempt`<br>`frontend/e2e/spec006-rs-resume.spec.ts › un examen cuyo tiempo terminó muestra el motivo del servidor` |
| US6-AS4 | RS | `tests/integration/test_spec006_rs_resume.py::test_standard_exams_start_fresh` |
| US7-AS1 | AL | `tests/integration/test_spec006_al_order.py::test_each_session_draws_its_own_order`<br>`tests/integration/test_spec006_al_order.py::test_an_option_that_refers_to_the_others_stays_last` |
| US7-AS2 | AL | `tests/integration/test_spec006_al_order.py::test_a_resumed_session_keeps_its_order` |
| US7-AS3 | AL | `tests/integration/test_spec006_al_order.py::test_the_order_changes_no_result` |
| US7-AS4 | AL | `tests/integration/test_spec006_al_order.py::test_standard_exams_keep_their_order` |
| US8-AS1 | AB1 | `tests/integration/test_spec006_ab_open.py::test_a_student_gets_statements_and_kinds_never_the_answers`<br>`frontend/e2e/spec006-ab-open.spec.ts › la respuesta corta se escribe y el procedimiento se sube como foto` |
| US8-AS2 | AB1 | `tests/integration/test_spec006_ab_open.py::test_short_answers_are_graded_with_equivalents`<br>`frontend/e2e/spec006-ab-open.spec.ts › la respuesta corta se escribe y el procedimiento se sube como foto` |
| US8-AS3 | AB1 | `tests/integration/test_spec006_ab_open.py::test_a_procedure_photo_is_kept_and_replaced`<br>`tests/integration/test_spec006_ab_open.py::test_a_photo_upload_is_refused_when_it_should_be`<br>`tests/integration/test_spec006_ab_open.py::test_a_procedure_without_a_photo_is_blank`<br>`frontend/e2e/spec006-ab-open.spec.ts › la respuesta corta se escribe y el procedimiento se sube como foto` |
| US8-AS4 | AB1 | `tests/integration/test_spec006_ab_open.py::test_a_started_templates_open_questions_are_locked` |
| US8-AS5 | AB2 | `tests/integration/test_spec006_ab_open.py::test_the_ai_proposes_levels_for_a_photo_with_the_code_and_no_name`<br>`tests/integration/test_spec006_ab_open.py::test_an_unreadable_reply_leaves_the_photo_to_the_teacher`<br>`tests/integration/test_spec006_ab_open.py::test_without_a_key_the_photo_waits_for_the_teacher` |
| US8-AS6 | AB3 | `tests/integration/test_spec006_ab3_review.py::test_the_queue_shows_answers_by_code_never_by_name`<br>`tests/integration/test_spec006_ab3_review.py::test_every_manual_grade_is_recorded`<br>`frontend/e2e/spec006-ab3-review.spec.ts › cada respuesta aparece por su código y la calificación pide un motivo` |
| US8-AS7 | AB3 | `tests/integration/test_spec006_ab3_review.py::test_every_manual_grade_is_recorded`<br>`tests/integration/test_spec006_ab3_review.py::test_the_student_sees_that_a_grade_was_set_by_hand_when_and_why`<br>`tests/integration/test_spec006_ab3_review.py::test_the_export_carries_every_open_grade_and_its_record`<br>`frontend/e2e/spec006-ab3-review.spec.ts › ve su calificación y cuándo y por qué se cambió a mano` |
| US9-AS1 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_a_template_allows_the_attempts_its_teacher_set`<br>`frontend/e2e/spec006-in-attempts.spec.ts › el estudiante ve los intentos que le quedan y los simulacros` |
| US9-AS2 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_the_best_weighted_attempt_counts` |
| US9-AS3 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_a_practice_test_is_taken_as_often_as_wanted`<br>`frontend/e2e/spec006-in-attempts.spec.ts › el estudiante ve los intentos que le quedan y los simulacros` |
| US10-AS1 | SO | `tests/integration/test_spec006_so_draw.py::test_spec006_so_an_attempt_draws_one_item_per_band_and_one_open_question_per_kind` |
| US10-AS2 | SO | `tests/integration/test_spec006_so_draw.py::test_spec006_so_the_next_attempt_draws_what_was_not_seen` |
| US10-AS3 | SO | `tests/integration/test_spec006_so_draw.py::test_spec006_so_a_resume_keeps_the_draw_and_answers_only_it` |
| US11-AS1 | GU | `tests/integration/test_spec006_gu_saved.py::test_spec006_gu_each_mark_is_saved_and_comes_back_on_a_resume`<br>`frontend/e2e/spec006-gu-saved.spec.ts › marcar una opción la envía al servidor y lo dice`<br>`frontend/e2e/spec006-gu-saved.spec.ts › sin conexión, la respuesta sigue en este dispositivo y lo dice` |
| US11-AS2 | GU | `tests/integration/test_spec006_gu_saved.py::test_spec006_gu_each_mark_is_saved_and_comes_back_on_a_resume`<br>`frontend/e2e/spec006-gu-saved.spec.ts › en otro dispositivo vuelven las respuestas que guardó el servidor` |
| US11-AS3 | GU | `tests/integration/test_spec006_gu_saved.py::test_spec006_gu_a_submitted_or_ran_out_session_takes_no_more` |
| US12-AS1 | CO | `tests/integration/test_spec006_co_code.py::test_spec006_co_the_code_is_there_before_the_photo_and_is_the_queues`<br>`frontend/e2e/spec006-co-code.spec.ts › el estudiante ve el código que escribe en su hoja` |
| US12-AS2 | CO | `tests/integration/test_spec006_co_code.py::test_spec006_co_the_same_photo_twice_is_marked`<br>`frontend/e2e/spec006-co-code.spec.ts › el docente ve cuando dos respuestas traen la misma foto` |
| US13-AS1 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_the_admin_creates_an_observer_that_signs_in_to_its_view`<br>`frontend/e2e/spec006-ob-observer.spec.ts › el admin crea un observador de una institución y ve su contraseña temporal` |
| US13-AS2 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_sees_its_institutions_participation_and_results`<br>`frontend/e2e/spec006-ob-observer.spec.ts › el observador entra a su vista: participación, resultados y cambios manuales` |
| US13-AS3 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_sees_the_manual_changes_never_who`<br>`frontend/e2e/spec006-ob-observer.spec.ts › el observador entra a su vista: participación, resultados y cambios manuales` |
| US13-AS4 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_sees_nothing_of_another_institution` |
| US13-AS5 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_changes_nothing` |
| US14-AS1 | GS | `tests/integration/test_spec006_gs_ran_out.py::test_spec006_gs_a_ran_out_attempt_is_graded_from_what_was_saved` |
| US14-AS2 | GS | `tests/integration/test_spec006_gs_ran_out.py::test_spec006_gs_a_procedure_with_its_photo_reaches_the_queue` |
| US14-AS3 | GS | `tests/integration/test_spec006_gs_ran_out.py::test_spec006_gs_the_student_sees_it_as_their_attempt` |
| US15-AS1 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_each_institution_and_grade_classifies_its_best`<br>`frontend/e2e/spec006-cl-classification.spec.ts › el docente fija el cupo y la fase anterior y lee la clasificación` |
| US15-AS2 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_break_settles_a_tie_by_the_open_questions` |
| US15-AS3 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_a_pending_procedure_keeps_the_block_provisional` |
| US16-AS1 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_the_next_phase_is_for_the_classified` |
| US16-AS2 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_the_next_phase_is_for_the_classified` |
| US17-AS1 | AC | `tests/integration/test_spec006_ac_record.py::test_spec006_ac_the_teachers_record_as_pdf_and_excel`<br>`frontend/e2e/spec006-ac-record.spec.ts › la docente descarga el acta en PDF y en Excel desde la clasificación` |
| US17-AS2 | AC | `tests/integration/test_spec006_ac_record.py::test_spec006_ac_a_provisional_block_makes_a_draft` |
| US17-AS3 | AC | `tests/integration/test_spec006_ac_record.py::test_spec006_ac_the_admins_record_carries_the_identification`<br>`frontend/e2e/spec006-ac-record.spec.ts › el administrador elige una prueba y descarga su acta` |
| US18-AS1 | IF | `tests/integration/test_spec006_if_report.py::test_spec006_if_each_test_beside_the_municipality` |
| US18-AS2 | IF | `tests/integration/test_spec006_if_report.py::test_spec006_if_each_students_use_of_the_platform` |
| US18-AS3 | IF | `tests/integration/test_spec006_if_report.py::test_spec006_if_as_pdf_and_excel`<br>`frontend/e2e/spec006-if-report.spec.ts › la docente elige una institución y descarga su informe`<br>`frontend/e2e/spec006-if-report.spec.ts › el observador lee el informe de su institución junto al del municipio` |
| US19-AS1 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_live_board_by_code`<br>`frontend/e2e/spec006-tb-board.spec.ts › el tablero en vivo muestra a cada finalista por código y se actualiza solo` |
| US19-AS2 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_awards_wait_for_every_grade_then_reveal`<br>`frontend/e2e/spec006-tb-board.spec.ts › la premiación espera las notas y luego revela el podio y el premio mayor` |
| US19-AS3 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_awards_wait_for_every_grade_then_reveal`<br>`frontend/e2e/spec006-tb-board.spec.ts › la premiación espera las notas y luego revela el podio y el premio mayor` |
| US20-AS1 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_the_author_adds_colleagues_to_several_templates`<br>`frontend/e2e/spec006-or-organizers.spec.ts › una coorganizadora ve de quién es la prueba, la revisa sin editarla y puede dejarla` |
| US20-AS2 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_a_coorganiser_grades_and_sees_but_never_edits` |
| US20-AS3 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_a_coorganiser_grades_and_sees_but_never_edits`<br>`frontend/e2e/spec006-or-organizers.spec.ts › una coorganizadora ve de quién es la prueba, la revisa sin editarla y puede dejarla` |
| FR-001 | A | `tests/api/test_student.py::TestExamMode::test_exam_start`<br>`tests/api/test_spec001_answer_pins.py::test_spec001_exam_responses_never_carry_the_correct_option` |
| FR-002 | A | `tests/api/test_student.py::TestExamMode::test_exam_submit_empty` |
| FR-003 | A | `tests/integration/test_exam_submit_deadline.py::test_a_submission_just_after_the_limit_is_graded`<br>`tests/integration/test_exam_submit_deadline.py::test_a_submission_long_after_the_limit_is_refused`<br>`frontend/e2e/exam-deadline.spec.ts › se envía al vencer el tiempo aunque el navegador haya frenado el temporizador`<br>`frontend/e2e/exam-deadline.spec.ts › un rechazo del servidor no se reintenta y muestra su motivo` |
| FR-004 | A | `tests/api/test_spec001_answer_pins.py::test_spec001_exam_submission_changes_no_rating` |
| FR-005 | A | `tests/integration/test_request_bounds.py::test_an_exam_needs_a_course`<br>`tests/integration/test_spec006_x1_exams.py::test_a_course_without_items_is_404` |
| FR-006 | A | `tests/integration/test_exam_assignment_window.py::test_an_invalid_window_is_refused`<br>`tests/integration/test_exam_assignment_window.py::test_a_window_is_read_back_in_utc`<br>`tests/integration/test_exam_assignment_window.py::test_a_window_open_now_shows_the_exam_to_the_group`<br>`tests/api/test_teacher_resource_access.py::test_assignment_must_belong_to_authorized_template` |
| FR-007 | A | `tests/api/test_teacher_resource_access.py::test_student_routes_require_current_teacher_relationship`<br>`tests/integration/test_teacher_student_scope.py::test_a_student_who_joined_a_second_group_stays_open_to_the_first_teacher` |
| FR-008 | A | `tests/integration/test_teacher_export_cells.py::test_the_workbook_keeps_typed_text_as_text`<br>`tests/integration/test_teacher_export_cells.py::test_the_csv_neutralises_formulas_and_declares_utf8` |
| FR-009 | A | `frontend/e2e/teacher-load-errors.spec.ts › procedimientos: un error no se muestra como «¡Al día!»`<br>`frontend/e2e/teacher-load-errors.spec.ts › grupos: un error no se muestra como «0 grupos»`<br>`frontend/e2e/teacher-load-errors.spec.ts › panel: si las métricas no cargan, la pestaña lo dice` |
| FR-010 | A | `tests/integration/test_teacher_image_fallback.py::test_image_falls_back_to_the_row_when_storage_fails`<br>`frontend/e2e/teacher-procedure-view.spec.ts › un PDF se muestra como documento, no como imagen rota` |
| FR-011 | A | `tests/integration/test_request_bounds.py::test_the_rating_history_limit_is_bounded` |
| FR-012 | A | `tests/api/test_procedure_grading.py::test_teacher_can_grade_own_pending_submission`<br>`tests/api/test_procedure_grading.py::test_other_teacher_cannot_grade_or_view_submission` |
| FR-020 | X1 | `tests/integration/test_spec006_x1_exams.py::test_only_enrolled_students_reach_exams`<br>`tests/integration/test_spec006_x1_exams.py::test_a_student_no_longer_enrolled_cannot_submit`<br>`tests/integration/test_spec006_x1_exams.py::test_an_empty_course_is_refused_when_listing`<br>`tests/api/test_student.py::TestExamMode::test_exam_start_nonexistent_course` |
| FR-021 | X1 | `tests/integration/test_spec006_x1_exams.py::test_a_template_is_graded_once` |
| FR-022 | X1 | `tests/integration/test_spec006_x1_exams.py::test_pending_drops_a_submitted_template`<br>`frontend/e2e/spec006-x1-pending.spec.ts › lista los exámenes asignados pendientes y prepara el elegido` |
| FR-022a | RV | `tests/integration/test_spec006_x1_exams.py::test_a_second_group_keeps_the_first_groups_exams` |
| FR-023 | X1 | `tests/integration/test_spec006_x1_exams.py::test_the_course_name_comes_from_the_course`<br>`tests/integration/test_spec006_x1_exams.py::test_exam_starts_are_limited`<br>`tests/integration/test_spec006_x1_exams.py::test_stale_sessions_are_deleted` |
| FR-024 | X1 | `tests/integration/test_spec006_x1_exams.py::test_a_removed_item_is_reported_not_blocking`<br>`frontend/e2e/spec006-x1-pending.spec.ts › una pregunta retirada del banco se muestra como no calificada` |
| FR-025 | RS | `tests/integration/test_spec006_rs_resume.py::test_a_started_template_resumes_with_the_time_left`<br>`tests/integration/test_spec006_rs_resume.py::test_resuming_does_not_need_the_window_open`<br>`frontend/e2e/spec006-rs-resume.spec.ts › en otro dispositivo retoma con el tiempo que queda y lo dice`<br>`frontend/e2e/spec006-rs-resume.spec.ts › en el mismo dispositivo recupera las respuestas guardadas de esa sesión` |
| FR-026 | RS | `tests/integration/test_spec006_rs_resume.py::test_an_attempt_whose_time_ran_out_is_used`<br>`frontend/e2e/spec006-rs-resume.spec.ts › un examen cuyo tiempo terminó muestra el motivo del servidor` |
| FR-027 | RS | `tests/integration/test_spec006_rs_resume.py::test_the_sweep_keeps_an_unsubmitted_template_attempt` |
| FR-028 | AL | `tests/integration/test_spec006_al_order.py::test_each_session_draws_its_own_order`<br>`tests/integration/test_spec006_al_order.py::test_a_resumed_session_keeps_its_order`<br>`tests/integration/test_spec006_al_order.py::test_the_order_changes_no_result`<br>`tests/integration/test_spec006_al_order.py::test_an_option_that_refers_to_the_others_stays_last`<br>`tests/unit/domain/test_spec006_exam_order.py::test_options_are_a_permutation_fixed_by_session_and_item`<br>`tests/unit/domain/test_spec006_exam_order.py::test_options_differ_between_sessions`<br>`tests/unit/domain/test_spec006_exam_order.py::test_an_option_that_refers_to_the_others_stays_last`<br>`tests/unit/domain/test_spec006_exam_order.py::test_what_refers_to_the_others`<br>`tests/unit/domain/test_spec006_exam_order.py::test_item_order_is_a_new_permutation` |
| FR-030 | X2 | `tests/integration/test_spec006_x2_templates.py::test_an_unassigned_template_is_a_draft`<br>`frontend/e2e/spec006-x2-templates.spec.ts › un examen sin asignar es borrador y uno ya presentado se duplica para cambiarlo` |
| FR-031 | X2 | `tests/integration/test_spec006_x2_templates.py::test_a_started_template_cannot_change_its_items`<br>`frontend/e2e/spec006-x2-templates.spec.ts › un examen sin asignar es borrador y uno ya presentado se duplica para cambiarlo` |
| FR-032 | X2 | `tests/integration/test_spec006_x2_templates.py::test_an_assignment_is_one_course_and_all_or_nothing` |
| FR-033 | X2 | `tests/integration/test_spec006_x2_templates.py::test_results_count_my_students_first_submission`<br>`tests/unit/domain/test_spec006_exam_results.py::test_only_my_students_first_submission_count`<br>`tests/unit/domain/test_spec006_exam_results.py::test_each_student_keeps_the_option_chosen`<br>`tests/unit/domain/test_spec006_exam_results.py::test_per_item_counts_the_wrong_options`<br>`tests/unit/domain/test_spec006_exam_results.py::test_per_topic_and_the_topic_to_reinforce`<br>`tests/unit/domain/test_spec006_exam_results.py::test_no_submission_is_an_empty_result` |
| FR-040 | C1 | `tests/integration/test_spec006_c1_console.py::test_every_place_lists_the_same_students`<br>`tests/integration/test_spec006_c1_console.py::test_a_moved_student_shows_only_the_shared_course` |
| FR-041 | C1 | `tests/integration/test_spec006_c1_console.py::test_the_summary_comes_from_the_server`<br>`tests/integration/test_spec006_c1_console.py::test_the_group_ranking_leaves_out_test_students`<br>`tests/unit/domain/test_spec006_console.py::test_ranks_are_competition_ranks_with_pending_last`<br>`tests/unit/domain/test_spec006_console.py::test_mean_accuracy_and_attempts`<br>`tests/unit/domain/test_spec006_console.py::test_attention_is_no_answer_or_low_accuracy_over_enough_answers`<br>`tests/unit/domain/test_spec006_console.py::test_histogram_counts_rated_students`<br>`tests/unit/domain/test_spec006_console.py::test_each_group_has_its_own_figures`<br>`tests/unit/domain/test_spec006_console.py::test_no_students_is_an_empty_summary`<br>`frontend/e2e/spec006-c1-console.spec.ts › el ranking, el promedio y «atención» son los del servidor (US4-AS1, FR-041)` |
| FR-041a | RV | `tests/integration/test_spec006_c1_console.py::test_a_group_ranks_on_its_course`<br>`tests/integration/test_spec006_c1_console.py::test_all_groups_rank_on_the_courses_linked_to_the_teacher`<br>`tests/unit/domain/test_spec006_console.py::test_each_set_ranks_on_its_basis` |
| FR-041b | RV | `tests/integration/test_spec006_c1_console.py::test_all_groups_rank_on_the_courses_linked_to_the_teacher`<br>`tests/unit/domain/test_spec006_console.py::test_the_linked_rating` |
| FR-041c | RV | `tests/integration/test_spec006_c1_console.py::test_all_groups_rank_on_the_courses_linked_to_the_teacher`<br>`tests/unit/domain/test_spec006_console.py::test_each_set_ranks_on_its_basis`<br>`frontend/e2e/spec006-c1-console.spec.ts › cada grupo se ordena por su curso y «Todos» por la media de sus cursos contigo (US4-AS5, FR-041c)` |
| FR-042 | C1 | `tests/integration/test_spec006_c1_console.py::test_an_admin_gets_403_on_teacher_routes` |
| FR-043 | C1 | `tests/integration/test_spec006_c1_console.py::test_the_dashboard_counts_the_chosen_window`<br>`frontend/e2e/spec006-c1-console.spec.ts › 7d, 30d y Todo piden esa ventana al servidor (US4-AS4, FR-043)` |
| FR-050 | P1 | `tests/integration/test_spec006_p1_queue.py::test_the_queue_follows_the_items_course`<br>`tests/integration/test_spec006_p1_queue.py::test_inactive_and_test_students_are_not_queued` |
| FR-051 | P1 | `tests/integration/test_spec006_p1_queue.py::test_a_resubmission_clears_the_ai_score`<br>`frontend/e2e/spec006-p1-grade.spec.ts › la nota empieza vacía y la de la IA se muestra al lado, con su retroalimentación (US5-AS2, FR-051)` |
| FR-060 | AB1 | `tests/integration/test_spec006_ab_open.py::test_the_teacher_writes_both_kinds`<br>`tests/integration/test_spec006_ab_open.py::test_a_short_question_needs_an_accepted_answer`<br>`tests/integration/test_spec006_ab_open.py::test_an_unstarted_templates_open_questions_can_change`<br>`tests/integration/test_spec006_ab_open.py::test_a_started_templates_open_questions_are_locked`<br>`frontend/e2e/spec006-ab-teacher.spec.ts › se escriben en el formulario y se guardan con la plantilla` |
| FR-061 | AB1 | `tests/integration/test_spec006_ab_open.py::test_a_student_gets_statements_and_kinds_never_the_answers`<br>`frontend/e2e/spec006-ab-open.spec.ts › la respuesta corta se escribe y el procedimiento se sube como foto` |
| FR-062 | AB1 | `tests/integration/test_spec006_ab_open.py::test_short_answers_are_graded_with_equivalents`<br>`tests/integration/test_spec006_ab_open.py::test_a_typed_answer_to_a_procedure_is_refused`<br>`tests/unit/domain/test_spec006_open_answers.py::test_numbers_of_equal_value_are_one_answer`<br>`tests/unit/domain/test_spec006_open_answers.py::test_case_accents_and_spaces_are_ignored`<br>`tests/unit/domain/test_spec006_open_answers.py::test_other_answers_are_wrong`<br>`tests/unit/domain/test_spec006_open_answers.py::test_what_counts_as_a_number`<br>`frontend/e2e/spec006-ab-open.spec.ts › la respuesta corta se escribe y el procedimiento se sube como foto` |
| FR-063 | AB1 | `tests/integration/test_spec006_ab_open.py::test_a_procedure_photo_is_kept_and_replaced`<br>`tests/integration/test_spec006_ab_open.py::test_a_photo_upload_is_refused_when_it_should_be`<br>`tests/integration/test_spec006_ab_open.py::test_a_procedure_without_a_photo_is_blank`<br>`frontend/e2e/spec006-ab-open.spec.ts › la respuesta corta se escribe y el procedimiento se sube como foto` |
| FR-064 | AB2 | `tests/integration/test_spec006_ab_open.py::test_the_ai_proposes_levels_for_a_photo_with_the_code_and_no_name`<br>`tests/integration/test_spec006_ab_open.py::test_an_unreadable_reply_leaves_the_photo_to_the_teacher`<br>`tests/integration/test_spec006_ab_open.py::test_without_a_key_the_photo_waits_for_the_teacher`<br>`tests/unit/domain/test_spec006_open_answers.py::test_the_prompt_names_the_code_and_never_a_person`<br>`tests/unit/domain/test_spec006_open_answers.py::test_a_reply_is_read_into_four_levels_and_a_comment`<br>`tests/unit/domain/test_spec006_open_answers.py::test_an_unreadable_reply_is_none`<br>`tests/unit/domain/test_spec006_open_answers.py::test_scores_and_blanks` |
| FR-065 | AB3 | `tests/integration/test_spec006_ab3_review.py::test_the_queue_shows_answers_by_code_never_by_name`<br>`tests/integration/test_spec006_ab3_review.py::test_only_the_templates_teacher_reaches_the_queue_and_the_photo`<br>`tests/unit/domain/test_spec006_open_answers.py::test_the_grade_that_counts_now`<br>`frontend/e2e/spec006-ab3-review.spec.ts › cada respuesta aparece por su código y la calificación pide un motivo` |
| FR-066 | AB3 | `tests/integration/test_spec006_ab3_review.py::test_a_grade_needs_a_reason_and_valid_levels`<br>`tests/integration/test_spec006_ab3_review.py::test_every_manual_grade_is_recorded`<br>`tests/integration/test_spec006_ab3_review.py::test_the_student_sees_that_a_grade_was_set_by_hand_when_and_why`<br>`tests/integration/test_spec006_ab3_review.py::test_the_export_carries_every_open_grade_and_its_record`<br>`tests/unit/domain/test_spec006_open_answers.py::test_a_teachers_grade_and_reason`<br>`frontend/e2e/spec006-ab3-review.spec.ts › cada respuesta aparece por su código y la calificación pide un motivo`<br>`frontend/e2e/spec006-ab3-review.spec.ts › ve su calificación y cuándo y por qué se cambió a mano` |
| FR-067 | AB3 | `tests/integration/test_spec006_ab3_review.py::test_results_count_short_answers_now_and_procedures_once_decided`<br>`tests/integration/test_spec006_ab3_review.py::test_a_blank_procedure_counts_as_zero_without_the_teacher`<br>`tests/integration/test_spec006_ab3_review.py::test_the_export_carries_every_open_grade_and_its_record`<br>`tests/unit/domain/test_spec006_open_answers.py::test_a_students_open_summary` |
| FR-068 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_a_template_allows_the_attempts_its_teacher_set`<br>`tests/integration/test_spec006_in_attempts.py::test_spec006_in_one_attempt_stays_the_default`<br>`tests/integration/test_spec006_in_attempts.py::test_spec006_in_rules_outside_their_range_are_refused`<br>`tests/unit/domain/test_spec006_attempts.py::test_spec006_in_the_defaults_are_one_attempt_and_no_weight`<br>`tests/unit/domain/test_spec006_attempts.py::test_spec006_in_attempts_left_and_unlimited`<br>`frontend/e2e/spec006-in-attempts.spec.ts › el docente fija los intentos y el peso de las abiertas` |
| FR-069 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_an_attempt_that_ran_out_is_used`<br>`tests/unit/domain/test_spec006_attempts.py::test_spec006_in_attempts_left_and_unlimited` |
| FR-070 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_the_best_weighted_attempt_counts`<br>`tests/integration/test_spec006_in_attempts.py::test_spec006_in_one_attempt_counts_the_first_submission`<br>`tests/unit/domain/test_spec006_attempts.py::test_spec006_in_the_best_attempt_counts_with_several` |
| FR-071 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_a_practice_test_is_taken_as_often_as_wanted`<br>`frontend/e2e/spec006-in-attempts.spec.ts › el estudiante ve los intentos que le quedan y los simulacros` |
| FR-072 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_the_best_weighted_attempt_counts`<br>`tests/integration/test_spec006_in_attempts.py::test_spec006_in_rules_outside_their_range_are_refused`<br>`tests/unit/domain/test_spec006_attempts.py::test_spec006_in_an_attempt_grade_weighs_the_open_part`<br>`tests/unit/domain/test_spec006_attempts.py::test_spec006_in_an_ungraded_procedure_makes_the_grade_pending`<br>`frontend/e2e/spec006-in-attempts.spec.ts › el docente fija los intentos y el peso de las abiertas` |
| FR-073 | IN | `tests/integration/test_spec006_in_attempts.py::test_spec006_in_a_started_template_keeps_its_rules` |
| FR-074 | SO | `tests/integration/test_spec006_so_draw.py::test_spec006_so_without_a_draw_every_item_and_open_question`<br>`tests/integration/test_spec006_so_draw.py::test_spec006_so_the_draw_is_a_rule_of_the_template`<br>`tests/unit/domain/test_spec006_draw.py::test_spec006_so_no_draw_keeps_every_item`<br>`frontend/e2e/spec006-so-draw.spec.ts › el docente fija cuántas preguntas sortea cada intento` |
| FR-075 | SO | `tests/integration/test_spec006_so_draw.py::test_spec006_so_an_attempt_draws_one_item_per_band_and_one_open_question_per_kind`<br>`tests/unit/domain/test_spec006_draw.py::test_spec006_so_bands_cut_the_bank_by_difficulty`<br>`tests/unit/domain/test_spec006_draw.py::test_spec006_so_an_attempt_takes_one_item_per_band` |
| FR-076 | SO | `tests/integration/test_spec006_so_draw.py::test_spec006_so_the_next_attempt_draws_what_was_not_seen`<br>`tests/integration/test_spec006_so_draw.py::test_spec006_so_a_resume_keeps_the_draw_and_answers_only_it`<br>`tests/unit/domain/test_spec006_draw.py::test_spec006_so_the_unseen_come_first`<br>`tests/unit/domain/test_spec006_draw.py::test_spec006_so_one_open_question_of_each_kind` |
| FR-077 | SO | `tests/integration/test_spec006_so_draw.py::test_spec006_so_the_draw_is_a_rule_of_the_template`<br>`frontend/e2e/spec006-so-draw.spec.ts › el docente fija cuántas preguntas sortea cada intento` |
| FR-078 | GU | `tests/integration/test_spec006_gu_saved.py::test_spec006_gu_each_mark_is_saved_and_comes_back_on_a_resume`<br>`frontend/e2e/spec006-gu-saved.spec.ts › marcar una opción la envía al servidor y lo dice` |
| FR-079 | GU | `tests/integration/test_spec006_gu_saved.py::test_spec006_gu_a_short_answer_is_saved_as_typed` |
| FR-080 | GU | `tests/integration/test_spec006_gu_saved.py::test_spec006_gu_each_mark_is_saved_and_comes_back_on_a_resume`<br>`tests/integration/test_spec006_gu_saved.py::test_spec006_gu_a_short_answer_is_saved_as_typed`<br>`frontend/e2e/spec006-gu-saved.spec.ts › en otro dispositivo vuelven las respuestas que guardó el servidor` |
| FR-081 | GU | `tests/integration/test_spec006_gu_saved.py::test_spec006_gu_only_the_sessions_items_and_options`<br>`tests/integration/test_spec006_gu_saved.py::test_spec006_gu_a_submitted_or_ran_out_session_takes_no_more`<br>`tests/integration/test_spec006_gu_saved.py::test_spec006_gu_a_short_answer_is_saved_as_typed` |
| FR-082 | CO | `tests/integration/test_spec006_co_code.py::test_spec006_co_the_code_is_there_before_the_photo_and_is_the_queues`<br>`frontend/e2e/spec006-co-code.spec.ts › el estudiante ve el código que escribe en su hoja` |
| FR-083 | CO | `tests/integration/test_spec006_co_code.py::test_spec006_co_the_same_photo_twice_is_marked`<br>`tests/unit/domain/test_spec006_open_answers.py::test_spec006_co_answers_sharing_a_photo_name_each_other`<br>`frontend/e2e/spec006-co-code.spec.ts › el docente ve cuando dos respuestas traen la misma foto` |
| FR-084 | CO | `tests/integration/test_spec006_co_code.py::test_spec006_co_the_export_says_which_photo_repeats` |
| FR-085 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_the_admin_creates_an_observer_that_signs_in_to_its_view`<br>`tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_changes_nothing`<br>`tests/integration/test_spec006_ob_observer.py::test_spec006_ob_what_the_admin_is_refused`<br>`frontend/e2e/spec006-ob-observer.spec.ts › el admin crea un observador de una institución y ve su contraseña temporal` |
| FR-086 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_sees_its_institutions_participation_and_results`<br>`tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_sees_nothing_of_another_institution`<br>`tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_changes_nothing` |
| FR-087 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_sees_its_institutions_participation_and_results`<br>`frontend/e2e/spec006-ob-observer.spec.ts › el observador entra a su vista: participación, resultados y cambios manuales` |
| FR-088 | OB | `tests/integration/test_spec006_ob_observer.py::test_spec006_ob_an_observer_sees_the_manual_changes_never_who`<br>`frontend/e2e/spec006-ob-observer.spec.ts › el observador entra a su vista: participación, resultados y cambios manuales` |
| FR-089 | GS | `tests/integration/test_spec006_gs_ran_out.py::test_spec006_gs_a_ran_out_attempt_is_graded_from_what_was_saved`<br>`tests/integration/test_spec006_gs_ran_out.py::test_spec006_gs_a_procedure_with_its_photo_reaches_the_queue` |
| FR-090 | GS | `tests/integration/test_spec006_gs_ran_out.py::test_spec006_gs_once_and_never_within_the_grace` |
| FR-091 | GS | `tests/integration/test_spec006_gs_ran_out.py::test_spec006_gs_the_student_sees_it_as_their_attempt` |
| FR-092 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_each_institution_and_grade_classifies_its_best`<br>`tests/unit/domain/test_spec006_classification.py::test_spec006_cl_blocks_are_per_institution_and_grade`<br>`tests/unit/domain/test_spec006_classification.py::test_spec006_cl_absent_pending_and_no_quota` |
| FR-093 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_each_institution_and_grade_classifies_its_best`<br>`tests/unit/domain/test_spec006_classification.py::test_spec006_cl_with_all_a_tie_at_the_cut_lets_every_tied_student_in` |
| FR-094 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_break_settles_a_tie_by_the_open_questions`<br>`tests/unit/domain/test_spec006_classification.py::test_spec006_cl_with_break_the_open_questions_then_the_hardest_then_the_previous_phase`<br>`tests/unit/domain/test_spec006_classification.py::test_spec006_cl_a_tie_left_at_the_cut_is_unresolved`<br>`tests/unit/domain/test_spec006_classification.py::test_spec006_cl_the_scores_the_tie_breaks_read` |
| FR-095 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_a_pending_procedure_keeps_the_block_provisional`<br>`tests/unit/domain/test_spec006_classification.py::test_spec006_cl_absent_pending_and_no_quota` |
| FR-096 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_the_rules_of_the_classification`<br>`frontend/e2e/spec006-cl-classification.spec.ts › el docente fija el cupo y la fase anterior y lee la clasificación` |
| FR-097 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_practice_tests_and_the_observer`<br>`frontend/e2e/spec006-cl-classification.spec.ts › el observador ve dónde queda cada estudiante en la clasificación` |
| FR-098 | CL | `tests/integration/test_spec006_cl_classification.py::test_spec006_cl_the_next_phase_is_for_the_classified` |
| FR-099 | AC | `tests/integration/test_spec006_ac_record.py::test_spec006_ac_the_teachers_record_as_pdf_and_excel`<br>`tests/integration/test_spec006_ac_record.py::test_spec006_ac_what_is_refused`<br>`frontend/e2e/spec006-ac-record.spec.ts › la docente descarga el acta en PDF y en Excel desde la clasificación` |
| FR-100 | AC | `tests/integration/test_spec006_ac_record.py::test_spec006_ac_the_teachers_record_as_pdf_and_excel`<br>`tests/integration/test_spec006_ac_record.py::test_spec006_ac_an_attempt_sent_when_the_time_ran_out_is_noted` |
| FR-101 | AC | `tests/integration/test_spec006_ac_record.py::test_spec006_ac_a_provisional_block_makes_a_draft`<br>`tests/integration/test_spec006_ac_record.py::test_spec006_ac_the_teachers_record_as_pdf_and_excel` |
| FR-102 | AC | `tests/integration/test_spec006_ac_record.py::test_spec006_ac_the_admins_record_carries_the_identification`<br>`tests/integration/test_spec006_ac_record.py::test_spec006_ac_what_is_refused`<br>`frontend/e2e/spec006-ac-record.spec.ts › el administrador elige una prueba y descarga su acta` |
| FR-103 | IF | `tests/unit/domain/test_spec006_report.py::test_spec006_if_a_topic_reads_as_its_thinking`<br>`tests/unit/domain/test_spec006_report.py::test_spec006_if_every_olympiad_topic_has_a_thinking` |
| FR-104 | IF | `tests/integration/test_spec006_if_report.py::test_spec006_if_each_test_beside_the_municipality`<br>`tests/unit/domain/test_spec006_report.py::test_spec006_if_the_institution_beside_the_municipality`<br>`frontend/e2e/spec006-if-report.spec.ts › el observador lee el informe de su institución junto al del municipio` |
| FR-105 | IF | `tests/integration/test_spec006_if_report.py::test_spec006_if_each_students_use_of_the_platform` |
| FR-106 | IF | `tests/integration/test_spec006_if_report.py::test_spec006_if_who_gets_which_report`<br>`tests/integration/test_spec006_if_report.py::test_spec006_if_as_pdf_and_excel`<br>`frontend/e2e/spec006-if-report.spec.ts › la docente elige una institución y descarga su informe` |
| FR-107 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_live_board_by_code`<br>`tests/unit/domain/test_spec006_board.py::test_spec006_tb_a_code_is_stable_and_tells_nothing`<br>`tests/unit/domain/test_spec006_board.py::test_spec006_tb_right_so_far_counts_only_what_was_saved` |
| FR-108 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_live_board_by_code`<br>`frontend/e2e/spec006-tb-board.spec.ts › el tablero en vivo muestra a cada finalista por código y se actualiza solo` |
| FR-109 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_awards_wait_for_every_grade_then_reveal`<br>`tests/unit/domain/test_spec006_board.py::test_spec006_tb_the_podium_and_its_ties` |
| FR-110 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_main_prize_by_the_standardized_criterion`<br>`tests/unit/domain/test_spec006_board.py::test_spec006_tb_the_main_prize_by_either_criterion` |
| FR-111 | TB | `tests/integration/test_spec006_tb_board.py::test_spec006_tb_the_awards_wait_for_every_grade_then_reveal`<br>`tests/integration/test_spec006_tb_board.py::test_spec006_tb_what_is_refused`<br>`frontend/e2e/spec006-tb-board.spec.ts › la premiación espera las notas y luego revela el podio y el premio mayor` |
| FR-112 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_the_author_adds_colleagues_to_several_templates`<br>`tests/integration/test_spec006_or_organizers.py::test_spec006_or_removing_a_coorganiser_and_leaving`<br>`frontend/e2e/spec006-or-organizers.spec.ts › la autora agrega una coorganizadora a dos pruebas y la quita` |
| FR-113 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_the_author_adds_colleagues_to_several_templates` |
| FR-114 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_the_author_adds_colleagues_to_several_templates`<br>`frontend/e2e/spec006-or-organizers.spec.ts › una coorganizadora ve de quién es la prueba, la revisa sin editarla y puede dejarla` |
| FR-115 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_a_coorganiser_grades_and_sees_but_never_edits` |
| FR-116 | OR | `tests/integration/test_spec006_or_organizers.py::test_spec006_or_a_coorganiser_grades_and_sees_but_never_edits`<br>`tests/integration/test_spec006_or_organizers.py::test_spec006_or_removing_a_coorganiser_and_leaving` |
| US21-AS1 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_one_sheet_per_finalist_blocks_the_test_online`<br>`frontend/e2e/spec006-pa-paper.spec.ts › prepara la hoja de una finalista y la imprime con su código y sus opciones con letra` |
| US21-AS2 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_captured_sheet_is_an_attempt_marked_on_paper`<br>`frontend/e2e/spec006-pa-paper.spec.ts › digita la hoja con un procedimiento en blanco y luego corrige una letra con su motivo` |
| US21-AS3 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_blank_procedure_and_a_correction_with_its_reason`<br>`frontend/e2e/spec006-pa-paper.spec.ts › digita la hoja con un procedimiento en blanco y luego corrige una letra con su motivo` |
| FR-117 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_one_sheet_per_finalist_blocks_the_test_online`<br>`frontend/e2e/spec006-pa-paper.spec.ts › prepara la hoja de una finalista y la imprime con su código y sus opciones con letra` |
| FR-118 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_one_sheet_per_finalist_blocks_the_test_online`<br>`frontend/e2e/spec006-pa-paper.spec.ts › prepara la hoja de una finalista y la imprime con su código y sus opciones con letra` |
| FR-119 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_one_sheet_per_finalist_blocks_the_test_online`<br>`tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_waiting_sheet_is_never_swept_nor_counted`<br>`tests/unit/domain/test_spec006_pa_paper.py::test_spec006_pa_a_waiting_sheet_keeps_the_block_provisional` |
| FR-120 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_captured_sheet_is_an_attempt_marked_on_paper`<br>`tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_blank_procedure_and_a_correction_with_its_reason`<br>`frontend/e2e/spec006-pa-paper.spec.ts › digita la hoja con un procedimiento en blanco y luego corrige una letra con su motivo` |
| FR-121 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_blank_procedure_and_a_correction_with_its_reason`<br>`frontend/e2e/spec006-pa-paper.spec.ts › digita la hoja con un procedimiento en blanco y luego corrige una letra con su motivo` |
| FR-122 | PA | `tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_captured_sheet_is_an_attempt_marked_on_paper`<br>`tests/integration/test_spec006_pa_paper.py::test_spec006_pa_a_blank_procedure_and_a_correction_with_its_reason`<br>`tests/unit/domain/test_spec006_pa_paper.py::test_spec006_pa_the_record_notes_paper_sheets` |
| US22-AS1 | LT | `tests/integration/test_spec006_lt_load_rehearsal.py::test_spec006_lt_the_students_take_the_test_and_the_report_passes`<br>`tests/integration/test_spec006_lt_load_rehearsal.py::test_spec006_lt_the_local_mode_runs_on_its_own_server` |
| US22-AS2 | LT | `tests/unit/scripts/test_spec006_lt_load_rehearsal.py::test_spec006_lt_never_runs_against_production_nor_an_unconfirmed_host` |
| FR-123 | LT | `tests/unit/scripts/test_spec006_lt_load_rehearsal.py::test_spec006_lt_never_runs_against_production_nor_an_unconfirmed_host` |
| FR-124 | LT | `tests/integration/test_spec006_lt_load_rehearsal.py::test_spec006_lt_prepare_builds_the_rehearsal_through_the_api`<br>`tests/unit/scripts/test_spec006_lt_load_rehearsal.py::test_spec006_lt_invented_documents_and_think_ranges` |
| FR-125 | LT | `tests/integration/test_spec006_lt_load_rehearsal.py::test_spec006_lt_the_students_take_the_test_and_the_report_passes`<br>`tests/unit/scripts/test_spec006_lt_load_rehearsal.py::test_spec006_lt_invented_documents_and_think_ranges` |
| FR-126 | LT | `tests/unit/scripts/test_spec006_lt_load_rehearsal.py::test_spec006_lt_the_report_counts_each_step_and_gives_a_verdict`<br>`tests/integration/test_spec006_lt_load_rehearsal.py::test_spec006_lt_the_students_take_the_test_and_the_report_passes` |
| FR-127 | LT | `tests/integration/test_spec006_lt_load_rehearsal.py::test_spec006_lt_the_local_mode_runs_on_its_own_server` |
| US23-AS1 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_a_phase_backup_restores_with_the_same_content`<br>`tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_the_copy_and_its_record_see_the_same_moment` |
| US23-AS2 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_a_damaged_backup_fails_its_verification`<br>`tests/unit/scripts/test_spec006_bk_phase_backup.py::test_spec006_bk_the_sums_catch_a_changed_a_missing_and_an_extra_file` |
| US23-AS3 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_every_cited_photo_is_in_the_bucket_copy` |
| US24-AS1 | EC | `tests/integration/test_spec006_ec_console.py::test_spec006_ec_attention_names_the_stuck_and_the_inactive`<br>`tests/unit/domain/test_spec006_console.py::test_spec006_ec_attention_names_stuck_inactive_and_low_accuracy`<br>`frontend/e2e/spec006-ec-console.spec.ts › cada marca dice por qué y cada fila la hora de la última respuesta (US24-AS1, US24-AS3, FR-134, FR-135)` |
| US24-AS2 | EC | `tests/integration/test_spec006_ec_console.py::test_spec006_ec_the_groups_steps_mark_who_is_stuck`<br>`tests/unit/domain/test_spec006_console.py::test_spec006_ec_a_group_judges_a_step_of_its_own_course`<br>`frontend/e2e/spec006-ec-console.spec.ts › los pasos del grupo marcan a quien está trabado (US24-AS2, FR-133)` |
| US24-AS3 | EC | `tests/integration/test_spec006_ec_console.py::test_spec006_ec_each_row_carries_the_time_of_the_last_answer`<br>`frontend/e2e/spec006-ec-console.spec.ts › el panel se vuelve a pedir cada minuto (US24-AS3, FR-135)` |
| FR-128 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_a_phase_backup_restores_with_the_same_content`<br>`tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_the_copy_and_its_record_see_the_same_moment`<br>`tests/unit/scripts/test_spec006_bk_phase_backup.py::test_spec006_bk_templates_are_ids_separated_by_commas` |
| FR-129 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_an_encrypted_backup_decrypts_and_restores` |
| FR-130 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_a_damaged_backup_fails_its_verification`<br>`tests/unit/scripts/test_spec006_bk_phase_backup.py::test_spec006_bk_a_restored_copy_is_compared_table_by_table` |
| FR-131 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_every_cited_photo_is_in_the_bucket_copy` |
| FR-132 | BK | `tests/integration/test_spec006_bk_phase_backup.py::test_spec006_bk_a_phase_backup_restores_with_the_same_content` |
| FR-133 | EC | `tests/unit/domain/test_spec006_console.py::test_spec006_ec_attention_names_stuck_inactive_and_low_accuracy`<br>`tests/unit/domain/test_spec006_console.py::test_spec006_ec_a_group_judges_a_step_of_its_own_course`<br>`tests/integration/test_spec006_ec_console.py::test_spec006_ec_attention_names_the_stuck_and_the_inactive`<br>`tests/integration/test_spec006_ec_console.py::test_spec006_ec_the_groups_steps_mark_who_is_stuck` |
| FR-134 | EC | `tests/integration/test_spec006_ec_console.py::test_spec006_ec_attention_names_the_stuck_and_the_inactive`<br>`frontend/e2e/spec006-ec-console.spec.ts › cada marca dice por qué y cada fila la hora de la última respuesta (US24-AS1, US24-AS3, FR-134, FR-135)` |
| FR-135 | EC | `tests/integration/test_spec006_ec_console.py::test_spec006_ec_each_row_carries_the_time_of_the_last_answer`<br>`frontend/e2e/spec006-ec-console.spec.ts › cada marca dice por qué y cada fila la hora de la última respuesta (US24-AS1, US24-AS3, FR-134, FR-135)`<br>`frontend/e2e/spec006-ec-console.spec.ts › el panel se vuelve a pedir cada minuto (US24-AS3, FR-135)` |

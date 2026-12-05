# Feature Specification: Initial Student Import from Google Forms

**Feature Branch**: `009-student-import`

**Created**: 2026-10-14

**Status**: Approved by the owner, spec and plan (2026-10-18). The owner's approved decisions on the
initial import, moved from spec 004 on 2026-10-14, night, so that spec 004 holds only rules for
every account. Plan and tasks: [plan-i1.md](plan-i1.md), [tasks-i1.md](tasks-i1.md) (2026-10-15).
The form's columns arrived on 2026-10-18 (N1, session below) and the owner answered N18 … N25 the
same day; FR-001, FR-002 and FR-016 … FR-018 carry the answers. The plan and tasks were amended for
them on 2026-10-23; that amendment raised N26 and N27, which the owner approved as recommended the
same day. **I1 implemented** (branch `009-student-import-i1`, 2026-10-23), with schema version 8;
the 500-student measurement (SC-002, P12) goes to the owner with its pull request.
**Amended 2026-10-27 for delivery GI** (US4, FR-019 … FR-024, N28): the admin edits the
institution and grade of an existing group — approved by the owner (2026-10-27), decisions
O-GI1 … O-GI6 as recommended in [plan-gi.md](plan-gi.md) and its tasks in [tasks-gi.md](tasks-gi.md). Its
code starts after I1 is merged.

**Input**: The owner's orders of 2026-10-13 on block 4 (enrolment through Google Forms) and the
answers of 2026-10-14 (N4, N12, N14, N16 and the night session), first recorded in spec 004
(LuisJRubioH/LevelUp-ELO#58). Background: the as-is survey `docs/sdd/identity-survey.md`
(LuisJRubioH/LevelUp-ELO#37).

**Outcome served** (constitution VIII): the students of the owner's first load from Google Forms
get a working account without signing up or inventing a password, and keep it until the last day
set for their batch. Their identification never reaches classmates or teachers. The import creates
accounts through spec 004's validations and changes none of its rules; it adds two that reach other
paths — the student of an imported account does not rename themselves (FR-014), and a username that
is an identification linked to another account is refused (FR-015).

**Depends on**: spec 004 — display names and the name filter (spec 004 FR-020 to spec 004 FR-025),
the creation of a student by the admin (spec 004 FR-040 and spec 004 FR-043 to spec 004 FR-045) and
the last day of access (spec 004 FR-046 to spec 004 FR-052). Not delivered before spec 004's E3.

## Code Scope *(mandatory)*

The code whose behaviour this spec defines. A path shared with another spec belongs to both.

- `api/routers/admin.py` — upload, preview, confirmation, linking, the import's audit
- `api/routers/auth.py` — the student's own identification in `/me`
- `src/application/interfaces/repositories.py`
- `src/infrastructure/persistence/sqlite_repository.py` — the identification link and the import's
  records
- `src/infrastructure/persistence/postgres_repository.py` — the same, mirrored (R1)
- `src/infrastructure/persistence/schema_version.py` — schema version 8, the import's tables and
  columns
- `frontend/src/pages/Admin/Users.tsx`
- `src/domain/student_import.py` — the import's rules without I/O: identification, grade, name,
  digest
- `src/infrastructure/importing/spreadsheet_reader.py` — reading the Forms export
- `api/routers/admin_import.py` — columns, preview, confirmation and its worker, state, linking,
  unlinking, the groups the admin creates for a teacher, one by one or in a batch (GB)
- `api/schemas/auth.py` — the account's own identification and locked name in `/me`
- `frontend/src/pages/Admin/Import.tsx` — «Importar estudiantes»
- `frontend/src/pages/DisplayName.tsx` — the student's own identification and locked name
- `scripts/measure_import.py` — the 500-student measurement (SC-002)
- `frontend/src/pages/Admin/Groups.tsx` — GI and EA: the groups' institution and grade, the end
  of access of whole institutions; GI: the filter of
  groups without one, the edit
- `frontend/src/pages/Admin/Audit.tsx` — GI: the edit's audit entry
- `frontend/src/api/teacher.ts` — GI: `adminApi`, the edit's call and the group's fields; EA: the
  end of access's call
- `src/domain/identity.py` — GI: `comparable_key`, spec 004's comparison of names for two
  institutions (FR-024; shared with spec 007 G2)

## Deliveries *(mandatory for this spec)*

| Delivery | Content | Order rule | State |
|---|---|---|---|
| **I1** | The whole import: mapping, preview, confirmation, credentials, re-import, linking, who sees the identification, the name of an imported account, audit and limits | After spec 004's E3, whose creation and expiry rules it reuses; once the owner sends the form's columns (N1). | closed |
| **GI** | A group's institution and grade: the admin edits them on an existing group, audited, and finds the groups without one (US4, FR-019 … FR-024) | Code after I1 is merged (its `groups.institution` and `groups.grade`, schema 8); before spec 007's G2, which refuses a student whose main group has no institution (spec 007 O-G5). | closed |
| **GB** | Groups in a batch (2027 municipal olympiad): the admin creates, for one teacher, one group per institution × grade — named, labelled with the institution and grade the import pairs rows with, and with the grade's olympiad course — after a preview that names what exists already (US5, FR-025 … FR-027) | After GI and spec 008 O (the olympiad courses). | closed |
| **EA** | The end of access of whole institutions (2027 municipal olympiad, at its close): the admin ticks institutions and writes one last day; a preview counts, per institution, its students (by their main group) and read-only accounts, its test users apart, how many take the day and how many keep an earlier one; confirmed with the preview's digest, every chosen account without a last day or with a later one takes it in one transaction, each change recorded as spec 004's (US6, FR-028 … FR-031) | After GB; spec 004's last day of access (E3) and spec 006 OB's read-only accounts. | closed |

## Clarifications

### Recorded in spec 004, 2026-10-13 (owner orders, approved)

Moved here as given on 2026-10-14; the scope notes of 2026-10-14 are kept.

- Q: How do students enrol? → A: through a Google Form; the admin downloads the responses and
  imports the `.xlsx` or `.csv` from the admin panel, mapping the file's columns to the
  application's fields and choosing the group and the expiration. Every account of this flow is a
  student.
- Q: What are a temporary student's credentials? → A: by the product owner's decision, the
  identification number is both the username and the initial password, with no change required at
  first access; the student may change it later. The password is stored only with the existing
  secure hash, never readable in the database, logs or import reports. *(Scope, 2026-10-14: the
  initial import only; students created one by one get their own credentials, spec 004 N13.)*
- Q: How is the identification read? → A: as text of digits, keeping leading zeros; only outer
  spaces are removed; other formats are flagged for correction; ambiguous values or values altered
  by Excel are rejected, never rebuilt. It never appears in rankings or classmates' views.
  *(2026-10-14: leading zeros withdrawn — the identifications have none; the format is the initial
  import's, never a rule for usernames.)*
- Q: What happens before saving an import? → A: a preview of new accounts, existing accounts,
  duplicates and errors per row; nothing is saved until the admin confirms. Existing students are
  detected by an identification already linked; re-importing never duplicates accounts, resets
  passwords, changes groups, extends expirations or overwrites progress — updates of existing
  accounts need an explicit administrative action. The result is shown and recorded: who, when,
  how many accounts were created or skipped.

**P4 — origin of the display name** (the import's part): taken from a form column and reviewable
by the admin; never the identification, not even as a fallback.

**P5 / N14 — changing the display name** (the import's part): only the admin changes the display
name of an account of the initial import, and the change is recorded.

**P8 — group** (the import's part): an existing group is chosen for the batch; no group is created
automatically from errors or variations in a file.

**P9 — level and grade** (the import's part): from mapped columns or from values chosen explicitly
for the batch; shown in the preview; combinations validated as in spec 004.

**P10 — identification format**: text of digits, leading zeros kept; only outer spaces removed;
other formats flagged for correction; ambiguous or Excel-altered values rejected without rebuilding
them. *(2026-10-14: leading zeros withdrawn; the initial import's format, not a general validation;
no rule about documents not requested — N4 withdrawn.)*

**P11 — students with an existing account**: existing accounts and their progress are kept; matches
by an identification already linked; explicit administrative linking where it is missing; never
merged by name; credentials never reset by an import; changing the group or the expiration of an
existing account needs a specific confirmation.

**P12 — administrative limits** (the import's part): files up to 500 students and 5 MB; one import
running per admin. A full load is verified and retries never duplicate accounts. Configurable. If
the server cannot process 500 students reliably, the result is reported before lowering the limit
or changing the processing.

**P14 — who sees the identification**: each student their own; the admin for management; teachers
use the display name and the group; never other students, nor any response meant for public or
shared views.

### Recorded in spec 004, 2026-10-14 (owner answers, approved)

- N12: an imported account without a name yet appears by a neutral alias. *(Withdrawn the same
  night: see below.)*
- N16: numeric `.xlsx` cells are accepted — a whole number of up to 15 digits is read as its
  digits.

### Session 2026-10-14, night (owner answers, approved)

- The initial import is specified apart, in this spec, so that spec 004 holds only rules for every
  account; the decisions approved for it keep their content.
- A row without a display name is an error the admin corrects before confirming: every imported
  account has a name, and no alias exists.
- The group is required when the admin creates a student, the import included (spec 004 N15).

### Session 2026-10-18 (owner: approval and the form's columns)

- The spec and plan-i1 are approved.
- N1 is answered by the form's script (`crearFormulario`, «Inscripción – Olimpiadas Municipales de
  Matemáticas de Chigorodó 2027»). Its questions, in order: «Nombres», «Apellidos», «Tipo de
  documento» (Tarjeta de identidad, Cédula de ciudadanía, Registro civil, PPT, Otro), «Número de
  documento» (the form accepts `^[0-9]{5,12}$`), «Institución educativa» (a list plus «Otro»),
  «Sede» (optional), «Grado que cursas en 2027» (Sexto, Séptimo, Octavo, Noveno, Décimo, Undécimo),
  «Correo electrónico de contacto», «Nombre completo del acudiente», «Celular del acudiente» and the
  data-treatment authorization.
- Read against this spec: the identification is «Número de documento» (P10 holds: the form already
  takes digits only); the grade is «Grado que cursas en 2027», whose six values are grades 6.º to
  11.º; there is no level column and no single display-name column. N19 … N23 record what follows.
- The owner noticed the form lacks the legal representative's authorization for the treatment of
  the participants' personal data and for the use of their image. That is the school's form, not
  this system (§ Assumptions); a revised script was handed to the owner on 2026-10-18.

### Session 2026-10-18, later (owner answers)

- N18, N19, N20, N22 and N23 are approved as recommended; N21 is approved with the owner's
  classification: by institution and grade. A first phase is played among classmates of one
  institution and grade, and only finalists meet the best of other institutions (an olympiad
  feature after the refactor, roadmap § 6). Everything stays closed: each teacher reviews the
  results of their own students.
- Accounts need an e-mail for account and password recovery (N24, open).
- The teacher who accompanies each student is collected by a separate form — name, institution,
  grades accompanied, contact data — so that the teacher sees their students' progress (N25, open).
- Later the same day the owner approved the recommendations of N24 and N25: a recovery e-mail per
  account, read by the import (FR-016, FR-018), with self-service recovery as a later spec 004
  delivery; and teachers and their groups created by the admin before the import.

### Session 2026-12-02 (delivery GB)

- The olympiad's registration form lists the municipality's institutions and the grades 6.º to
  11.º; the import places each registrant in the group of their institution and grade (N26 (a)),
  so those groups must exist first — 72 for 12 institutions (user, 2026-12-02: «los 72 grupos en
  un paso»). Today the admin creates them one at a time.
- Each group is named «<institution> · <grade>.°», carries the institution as stored and the grade,
  and — for the olympiad — the grade's olympiad course (spec 008 FR-037), so a student imported
  into it is enrolled there. All belong to the teacher the admin chooses.
- A pair whose institution (by the key of FR-024) and grade already has a group is skipped, so the
  batch can be run again after a correction. Each group is created through the one-by-one path,
  with its checks (approved teacher, existing course, unique name per teacher).

### Session 2026-12-05 (delivery EA)

- The olympiad's students of the municipality's institutions are imported with a last day of
  access (spec 004 FR-046), but the day can change — the final moves, an import was run without
  one — and today the admin sets it account by account. The user chose this part on 2026-12-05
  («Fin de acceso masivo»): one step from the admin, with a preview first.
- An account belongs to an institution as spec 007 G2 reads it: a student by their main group's
  institution, compared by the key of FR-024; a read-only account (spec 006 OB) by the institution
  it observes, unless the admin leaves those out. The organiser's own institution is simply not
  ticked; the system does not guess which one it is.
- The batch only brings a last day forward or gives one: an account that already ends that day or
  earlier keeps its day, and extending or removing a day stays one account at a time
  (spec 004 FR-050). A test user is never touched (R6). A day before today is refused, so a typing slip does
  not end every account at once; today itself is allowed and ends access at midnight.
- The preview carries a digest of the accounts and the day; a confirmation whose accounts changed
  meanwhile is refused (409), as the import's confirmation is (FR-003). The preview counts and never
  names an account.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The admin imports a class from a Forms export (Priority: P1) — I1

**Acceptance Scenarios**:

1. **US1-AS1** — **Given** a `.xlsx` or `.csv` up to 5 MB and 500 students, **When** the admin
   uploads it, maps its columns (the display name from one or two columns, and each institution
   and grade to an existing group), chooses the last day of access and, unless mapped, level and
   grade, **Then** a preview lists each row as new, existing, duplicate or error, with its level,
   grade and group, and nothing is saved.
2. **US1-AS2** — **Given** a preview, **When** the admin confirms, **Then** exactly the new rows
   become temporary students with the identification as username and initial password, and the
   result shows how many were created and skipped.
3. **US1-AS3** — **Given** the same file imported again, **When** it is confirmed, **Then** no
   account is duplicated and no password, group, last day or progress changes.
4. **US1-AS4** — **Given** identifications in a CSV or in an `.xlsx`, **When** they are imported,
   **Then** each is read as written, with no conversion by the spreadsheet, and a value the
   spreadsheet already altered (for example, in scientific notation) is flagged for correction and
   never rebuilt (numeric cells: N16).
5. **US1-AS5** — **Given** a student with an account but no linked identification, **When** the
   admin links it explicitly, **Then** later imports find it; nothing is ever merged by name.
6. **US1-AS6** — **Given** an existing account whose group or last day differs in the file, **When**
   the admin confirms that change specifically, **Then** only that change is applied.
7. **US1-AS7** — **Given** a confirmed import, **When** the audit is read, **Then** it names the
   admin, the time, the operation and each row's result with internal account IDs, and holds no
   password and not the file.
8. **US1-AS8** — **Given** an import running, **When** the same admin starts another or retries the
   confirmation, **Then** it is refused or returns the first result, and nothing is duplicated.
9. **US1-AS9** — **Given** a student or a teacher, **When** they reach the import, **Then** they are
   refused.
10. **US1-AS10** — **Given** a row without a display name, or with one spec 004's name filter
    refuses, **When** the preview is shown, **Then** the row is an error and confirming creates no
    account for it.

### User Story 2 - Nobody else sees my identification (Priority: P1) — I1

**Acceptance Scenarios**:

1. **US2-AS1** — **Given** a student with a linked identification, **When** they open their profile,
   **Then** they see it; the admin sees it for management.
2. **US2-AS2** — **Given** imported students in a group, **When** a classmate opens a ranking or a
   PvP match, or their teacher opens any view of the group, **Then** no response or message holds
   another student's identification.

### User Story 3 - Only the admin renames an imported account (Priority: P2) — I1

**Acceptance Scenarios**:

1. **US3-AS1** — **Given** an account of the initial import, **When** the admin changes its display
   name, **Then** it changes and the change is recorded.
2. **US3-AS2** — **Given** an account of the initial import, **When** its student tries to change
   their own display name, **Then** it is refused and nothing changes.

### User Story 4 - The admin records the institution and grade of an existing group (Priority: P1) — GI

Groups created before I1, by a teacher or by the admin without the fields, have no institution.
Spec 007's G2 refuses a student whose main group has none (spec 007 O-G5), so the admin must be
able to set it on every group that holds League players (owner, 2026-10-27).

**Acceptance Scenarios**:

1. **US4-AS1** — **Given** a group without institution, **When** the admin enters an institution
   and a grade for it and saves, **Then** the group shows them, the list no longer counts it among
   the groups without institution, and the audit names the admin, the group, the time and the
   values before and after.
2. **US4-AS2** — **Given** a group with students, **When** the admin changes its institution or
   grade, **Then** no student's group, level, grade, enrolment, last day, credentials or rating
   changes.
3. **US4-AS3** — **Given** a group, **When** the admin saves an empty institution or a grade outside
   6.º … 11.º, **Then** it is refused with its reason and the group and the audit do not change.
4. **US4-AS4** — **Given** a teacher or a student, **When** they try to edit a group's institution
   or grade, **Then** they are refused and nothing changes.
5. **US4-AS5** — **Given** groups with and without institution, **When** the admin shows only the
   groups without one, **Then** the list holds exactly those, with their count, teacher and number
   of students.
6. **US4-AS6** — **Given** another group whose institution is the same text up to case, accents and
   spaces, with the same grade, **When** the admin saves, **Then** the screen says so before saving
   (N28; O-GI5), and the institution is stored as typed.

### User Story 5 - The admin creates an olympiad's groups in one step (Priority: P1) — GB

**Why this priority**: the import needs a group per institution and grade before it runs; 72 groups
one by one is slow and error-prone.

**Independent Test**: on both engines, the admin previews and then creates the groups of two
institutions and two grades for a teacher; a second run skips them.

**Acceptance Scenarios**:

1. **US5-AS1** — **Given** a list of institutions and grades, **When** the admin reviews them,
   **Then** the preview lists one group per institution × grade, with its name, institution, grade
   and course, and nothing is created.
2. **US5-AS2** — **Given** that preview, **When** the admin confirms it, **Then** each group exists,
   owned by the chosen teacher, with its institution, grade and olympiad course.
3. **US5-AS3** — **Given** groups already created, **When** the admin runs the batch again — even
   with an institution written in another case — **Then** those pairs are skipped and only the
   missing ones are created.

### User Story 6 - At the olympiad's close, the other institutions' accounts end together (Priority: P2) — EA

**Why this priority**: hundreds of imported accounts of other institutions must stop on one day;
setting it account by account is slow and leaves some open.

**Independent Test**: on both engines, the admin previews the end of access of two institutions —
with a test user, an account ending earlier, a read-only account and a third institution left
open — confirms it, and finds each account as expected and each change recorded.

**Acceptance Scenarios**:

1. **US6-AS1** — **Given** institutions the admin ticks and a last day, **When** the admin reviews
   them, **Then** each institution shows its students, its read-only accounts, its test users apart,
   how many take the day and how many keep an earlier one, and nothing changes.
2. **US6-AS2** — **Given** that preview, **When** the admin confirms it, **Then** each chosen account
   without a last day or with a later one ends on that day, each change is recorded as a
   one-by-one change, and test users, earlier days and the institutions not ticked stay as they
   were.
3. **US6-AS3** — **Given** accounts that changed since the preview, a day before today or someone
   other than the admin, **When** the batch is confirmed, **Then** it is refused and nothing
   changes.

### Edge Cases

- **An identification that is already another account's username** (an account not linked to it):
  the row is an error; nothing is merged and no username changes (FR-007).
- **A group's institution edited between an import's preview and its confirmation** (GI): the
  suggested pairing may change, so the confirmation's digest differs and the admin is asked for a
  new preview (FR-003); nothing is imported under a pairing the admin did not see.
- **A group whose own grade differs from its students' grades after an edit** (GI): the students
  keep theirs (FR-021); the response and the screen say how many differ (O-GI2).
- **A username the admin types for a student created one by one that is an identification linked
  to another account**: refused (FR-015), so that one person's identification never signs in to
  another's account.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** [CHANGE]: When the admin uploads a `.xlsx` or `.csv` of at most 5 MB and 500 students,
  the system shall list its columns and let the admin map the identification; the display name
  from one or two columns, joined with one space in the order the admin chooses (N19);
  optionally, level and grade; and the institution and grade of each row to an existing group,
  one group per institution and grade (N21). It shall let the admin choose the last day of access
  and the batch's level and grade where not mapped (N20).
- **FR-002** [CHANGE]: Before saving, the system shall show each row as new, existing, duplicate (in
  the file) or error with its reason, with the level, grade and group it would get. A row without a
  display name, with one spec 004's name filter refuses (spec 004 FR-020), or whose institution and
  grade map to no group, is an error.
- **FR-003** [CHANGE]: The system shall save nothing until the admin confirms the preview, and then
  create exactly the rows shown as new through the validations of spec 004 FR-040, spec 004 FR-043
  and spec 004 FR-044, with the credentials of FR-005 instead of a temporary password.
- **FR-004** [CHANGE]: The system shall read an identification as text of digits, remove only outer
  spaces, and refuse for correction any other format, ambiguous value or value altered by a
  spreadsheet, without rebuilding it. A whole number in a numeric cell of up to 15 digits is read
  as its digits (N16). This format is no condition on usernames or on accounts without an
  identification.
- **FR-005** [CHANGE]: When the import creates a student, the system shall set the identification as
  username and as initial password, link it to the account, and not require a change at first
  access. A student created one by one never gets these credentials (spec 004, N13).
- **FR-006** [CHANGE]: When a file is imported again, the system shall create no duplicate and change
  no password, group, last day of access or progress of an existing account.
- **FR-007** [CHANGE]: The system shall match existing students only by an identification already
  linked; let the admin link one explicitly; and never merge accounts by name. A row whose
  identification is the username of an account not linked to it is an error.
- **FR-008** [CHANGE]: If the file gives an existing account another group or last day, then the
  system shall apply it only after the admin confirms that change specifically.
- **FR-009** [CHANGE]: When an import is confirmed, the system shall record the admin, the date and
  time, an operation identifier, and each row's result with the internal ID of the account
  affected — never passwords and never the file.
- **FR-010** [CHANGE]: The system shall run at most one import per admin at a time, return the first
  result to a retried confirmation, and keep the import's controls separate from the login and
  registration limits.
- **FR-011** [CHANGE]: The system shall keep no uploaded file after its import is confirmed or
  abandoned, and write no identification or display name to the application logs.
- **FR-012** [CHANGE]: If anyone other than the admin uses the import, then the system shall refuse.
- **FR-013** [CHANGE]: The system shall show a linked identification only to its own student and to
  the admin; no response or message addressed to another student or to a teacher shall carry it.
- **FR-014** [CHANGE]: While an account was created by the import, the system shall let only the admin
  change its display name, record the change, and refuse the student's own change (N14).
- **FR-015** [CHANGE]: If the admin creates a student one by one with a username that is an
  identification linked to another account, then the system shall refuse the creation and change
  nothing.
- **FR-016** [CHANGE]: The system shall read from the file only the identification, the
  display-name columns, level and grade, the institution and the recovery e-mail, and shall store
  nothing else of it (N23, N24).
- **FR-017** [CHANGE]: When the admin removes the link between an identification and an account
  made by mistake, the system shall record who removed it and when, and shall change neither the
  account's username nor its credentials (N18).
- **FR-018** [CHANGE]: When the admin maps an e-mail column, the system shall store each row's
  address as the account's recovery e-mail — one per account, which may repeat across accounts
  (siblings, a shared family address) and never serves to sign in — and shall leave the account's
  sign-in e-mail unchanged. A value that is not an e-mail address is an error for that row (N24).

**GI — a group's institution and grade (US4)**

- **FR-019** [CHANGE]: When the admin saves the institution and grade of an existing group, the
  system shall store the institution as typed — outer spaces removed and inner spaces collapsed,
  case and accents kept, as I1's creation of a group stores it — and the grade from 6.º to 11.º or
  none, the same range as I1's creation; it shall refuse an empty institution, one longer than 200
  characters or a grade outside that range, with its reason, and change nothing.
- **FR-020** [CHANGE]: When a group's institution or grade changes, the system shall record the
  admin, the group, the date and time and the values before and after, in the same transaction as
  the change; a save that changes nothing records nothing.
- **FR-021** [CHANGE]: When a group's institution or grade changes, the system shall change no
  account: every student keeps their group, level, grade, enrolments, last day of access,
  credentials and ratings, and the group keeps its name, teacher and course.
- **FR-022** [CHANGE]: The system shall show the admin each group's institution and grade and let
  the admin show only the groups without institution, with their count.
- **FR-023** [CHANGE]: If anyone other than an active admin edits a group's institution or grade,
  then the system shall refuse and change nothing; a group that does not exist is reported as such.
- **FR-024** [CHANGE]: The system shall compare two institutions by spec 004's comparison of names —
  inner spaces collapsed, case and accents folded, the ñ kept — the key spec 007 uses to decide
  that two students share an institution (spec 007 O-G6); before saving, it shall offer the
  institutions already recorded, one per key, and say when another group with the same key has the
  same grade (N28).

**Groups in a batch (GB)**

- **FR-025** [CHANGE]: The system shall let the admin give a list of institutions (at most 40,
  blank lines ignored, one per key of FR-024, each at most 200 characters) and grades (6 … 11),
  and shall return, without creating anything, one row per institution × grade: the name
  «<institution> · <grade>.°», the institution as stored, the grade, and the grade's olympiad
  course when asked; an empty list of either, or a grade outside 6 … 11, is refused with 400.
- **FR-026** [CHANGE]: When the admin confirms, the system shall create each row's group for the
  chosen teacher through the one-by-one creation (N25, N26 (a)) and report each row's result —
  created, already there, or the refusal's reason (e.g. a teacher not approved).
- **FR-027** [CHANGE]: The system shall mark, and skip on confirmation, every row whose institution
  (by the key of FR-024) and grade already belong to a group.

**The end of access of whole institutions (EA)**

- **FR-028** [CHANGE]: The system shall choose, for the institutions the admin gives (by the key of
  FR-024), every student whose main group has that institution and — unless the admin leaves them
  out — every read-only account (spec 006 OB) observing it; a test user is counted apart and never
  chosen; an account whose last day is already the given day or earlier keeps it, and every other
  chosen account takes it.
- **FR-029** [CHANGE]: When the admin reviews the batch, the system shall return, changing nothing,
  per institution its students, read-only accounts, test users, the accounts that take the day and
  those that keep an earlier one, the totals and a digest of the accounts and the day — never an
  account's name or username; no institution, more than 40, one over 200 characters, no day, a day
  not written `YYYY-MM-DD` or a day before today in Colombia is refused with 400.
- **FR-030** [CHANGE]: When the admin confirms with the preview's digest, the system shall give the
  day to the chosen accounts in one transaction, each locked and changed only while it still has
  no last day or a later one; a confirmation whose digest is missing or no longer matches the
  accounts is refused with 409 and changes nothing; only an active admin may confirm.
- **FR-031** [CHANGE]: Each change shall be recorded as spec 004's change of a last day
  (`access_until_changed`, the admin, the account, the day), marked «en bloque», and the account
  then expires as any account with that last day (spec 004 FR-047 … spec 004 FR-052).

### Key Entities

- **Identification link**: an account's identification, text of digits as given, unique among
  linked accounts; only the import's accounts and accounts the admin links explicitly have one. It
  lives apart from the account's general fields, so that no rule for every account depends on it.
- **Import**: one confirmed file's operation; the file itself is not kept.
- **Import audit record**: who, when, operation identifier, affected accounts by internal ID,
  result per row; never passwords or files.
- **Group institution edit** (GI): who, which group, when, institution and grade before and after;
  where it is stored is O-GI1 (plan-gi).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Re-importing a confirmed file creates 0 accounts and changes 0 credentials, groups,
  last days or progress records.
- **SC-002**: A file of 500 students is imported completely and reliably, or the measured result is
  reported before the limit or the processing changes (P12).
- **SC-003**: 0 responses addressed to a student or a teacher contain another student's linked
  identification.
- **SC-004**: Every scenario is reproduced by automated checks; those that depend on stored data run
  on SQLite and PostgreSQL with identical results.

## Assumptions

- Test data uses invented identifications only; the repository is public.
- Linking an identification only lets the import recognise an account (P11) and is never required.
  No account outside the import gets the import's group, last day or credentials unless the admin
  confirms that change specifically (FR-008).
- Collecting minors' identifications requires the guardians' authorisation and a privacy notice
  (Colombian Law 1581 of 2012) — the school's process; deleting the form's responses file after the
  import is the school's step.

## New Decisions and Contradictions (not assumed approved)

| # | Point | Recommendation |
|---|---|---|
| N1 | The columns of the Google Form: which hold the identification, the display name, level and grade. | Waiting on the owner, who sends them when available. |
| N4 | (Spec 004, 2026-10-13.) P10 admits digits only, so identifications with letters (passport, PPT, some foreign documents) cannot be imported. | **Withdrawn** (owner, 2026-10-14): no condition about documents nobody asked for; the import keeps P10. |
| N14 | (Spec 004, question D.) Changing the display name of an imported account. | **Decided** (owner, 2026-10-14): only the admin. |
| N16 | (Spec 004.) Without leading zeros, an `.xlsx` cell typed as a number that holds a whole number loses nothing when read as its digits. The 2026-10-13 text flagged every numeric cell. | **Decided** (owner, 2026-10-14): accepted — a whole number of up to 15 digits is read as its digits; only values the spreadsheet already altered (scientific notation, decimals, more digits than it keeps) are flagged. |
| N18 | (Plan, 2026-10-15.) The admin links an identification to an existing account (FR-007), but the spec gives no way to remove or correct a link made by mistake. | **Approved** (owner, 2026-10-18): the admin removes a link, recorded; the account's username and credentials never change (FR-017). |
| N19 | (Form, 2026-10-18.) The display name is split into «Nombres» and «Apellidos»; FR-001 maps one column. | **Approved** (owner, 2026-10-18): Let the admin map one or two columns for the display name, joined with one space in the order chosen («Nombres Apellidos»); spec 004's filter and limits apply to the result. |
| N20 | (Form.) There is no level column; every participant is in grades 6.º to 11.º. | **Approved** (owner, 2026-10-18): The batch's level is chosen once by the admin; for this olympiad, semillero, so the grade column decides each student's six courses (spec 001 FR-028k). |
| N21 | (Form.) Each row names an institution («Institución educativa», or «Otro» with free text); FR-001 took one existing group per batch. | **Approved, amended** (owner, 2026-10-18): students are classified by institution **and grade**: one group per institution and grade, whose teacher is the one who accompanies those grades at that institution (N25). In a first phase each student competes with classmates of the same institution and grade; only finalists meet the best of other institutions (roadmap § 6, olympiad). A row whose institution and grade map to no group («Otro» included) is an error to correct before confirming; «Sede» is not read (FR-001, FR-002). |
| N22 | (Form.) Its texts promise what the system does not do: «Te enviaremos al correo las instrucciones» (the system sends no email; FR-005 makes the identification the username and initial password) and «Las respuestas de las pruebas se califican identificadas con un código, sin el nombre del estudiante» (teachers and classmates see the display name, spec 004 FR-020). | **Approved** (owner, 2026-10-18): Change the form's texts to what the platform does (done in the revised script); sending the access instructions is the school's step. |
| N23 | (Form.) It also collects the document type, e-mail, the guardian's name and mobile number and «Sede». | **Approved** (owner, 2026-10-18): The import reads only the identification, the names, the grade and the institution; nothing else is stored (data minimisation, Law 1581 of 2012). The responses sheet stays the school's, as § Assumptions says. |
| N24 | (Owner, 2026-10-18.) Accounts need an e-mail for account and password recovery. The form's «Correo electrónico de contacto» can be the student's or the guardian's. Two facts block using it as the account's `users.email`: that column is unique and is also a sign-in identifier (spec 004 FR-006), so siblings or a family sharing one address could not both have it; and the system sends no e-mail today, so self-service recovery does not exist (spec 004 § Out of Scope). | **Approved** (owner, 2026-10-18): A separate recovery e-mail per account, not unique and never a sign-in identifier, filled by the import from that column (additive column, AGENTS R8); FR-016 would then also read that column. Self-service recovery by e-mail as a new spec 004 delivery, which needs an e-mail-sending service (owner's choice of provider and its cost); until then the admin resets passwords (spec 004 E2). |
| N25 | (Owner, 2026-10-18.) Each student's teacher comes from a separate form: name, institution, grades accompanied and contact data, so that the teacher sees the progress of their students. | **Approved** (owner, 2026-10-18): The admin creates each teacher (spec 004 E2) and one group per institution and grade owned by that teacher, before importing students; the teacher sees only their groups (spec 004, the teacher's scope). The teachers' form is the school's, like the students'. |
| N26 | (Plan amendment, 2026-10-23.) Spec 007 FR-022 matches League players of the same institution «as recorded by spec 009», but this spec reads the institution only to choose a group (FR-001, FR-016) and says nowhere where it is recorded. | **Approved** (owner, 2026-10-23), as recommended: on the group — `groups.institution` and `groups.grade`, set when the admin creates the group per institution and grade (N25); the import pairs each row with the group that has those values, and a student's institution is their main group's. Alternatives: a per-student institution written by the import (accounts not imported have none), or none at all (spec 007 FR-022 then needs its own decision). |
| N28 | (Spec 007 O-G5, owner, 2026-10-27.) I1 sets `groups.institution` only on the groups it creates; every existing group keeps none, and spec 007's G2 refuses (4414) a real student whose main group has none, so G2 would lock out every current student. | **Ordered** (owner, 2026-10-27): the admin edits a group's institution and grade from the admin panel — data kept over time, not a one-off repair script (delivery GI, FR-019 … FR-024). Approved (owner, 2026-10-27): O-GI1 … O-GI6 as recommended in [plan-gi.md](plan-gi.md) (where the audit lives, a grade edited on a group with students, a bulk file, notifying the teacher, a repeated institution and grade, clearing an institution). |
| N27 | (Plan amendment, 2026-10-23.) FR-018 fills the recovery e-mail of the accounts the import creates; FR-006 changes nothing of an existing account and FR-008 asks a specific confirmation only for its group and last day. | **Approved** (owner, 2026-10-23), as recommended: a different recovery e-mail of an existing account is shown as a difference and applied only when the admin confirms it for that account, like FR-008. Alternatives: fill it only when the account has none, or never touch an existing account's. |

## Out of Scope *(mandatory)*

- Every rule for all accounts — display names and their filter, passwords, sessions, creation one
  by one, the last day of access, Safari, the limits' store: spec 004.
- Forcing students created with their identification to change it at first access (decision).
- Identity documents other than the import's identifications, such as passports or PPT: not
  requested, so no rule is written for them (owner, 2026-10-14; N4 withdrawn).
- Imports from sources other than the Google Form's export.
- GI: a group's name, teacher or course; an institution per student; moving students between
  groups when a group's institution or grade changes; a catalogue of institutions with its own
  table. A group's institution edited by its teacher.
- GB: one teacher per institution or per grade in a batch, editing or deleting groups in a batch,
  reading the institutions from the form itself.
- EA: extending or removing a last day in a batch, ending teachers' accounts other than read-only
  ones, a list of the accounts by name in the preview, and marking which institution is the
  organiser's.

## Traceability *(mandatory)*

**Automated tests are explicitly required for every functional requirement and acceptance
scenario.** I1's rows (closed) are filled: the tests that store data run on SQLite and
PostgreSQL (SC-004). GI's rows (closed) are filled the same way: the repository and API tests run on both engines.

| Requirement / Scenario | Delivery | Test |
|---|---|---|
| US1-AS1 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows`<br>`frontend/e2e/spec009-import.spec.ts › subir, mapear, ver la vista previa, confirmar y ver el resultado (US1-AS1, US1-AS2, US1-AS10)` |
| US1-AS2 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows`<br>`tests/integration/test_spec009_import_store.py::test_spec009_an_import_creates_students_with_the_identification_as_credentials`<br>`frontend/e2e/spec009-import.spec.ts › subir, mapear, ver la vista previa, confirmar y ver el resultado (US1-AS1, US1-AS2, US1-AS10)` |
| US1-AS3 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_the_same_file_again_creates_and_changes_nothing`<br>`tests/integration/test_spec009_import_store.py::test_spec009_a_row_linked_or_taken_meanwhile_is_skipped_never_duplicated` |
| US1-AS4 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_an_identification_is_read_as_its_digits`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_any_other_identification_is_refused_and_never_rebuilt`<br>`tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_a_csv_is_read_with_its_header_and_rows_as_typed`<br>`tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_an_xlsx_keeps_text_and_numeric_cells_as_typed` |
| US1-AS5 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_the_admin_links_an_identification_explicitly`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_admin_links_and_unlinks_an_identification`<br>`frontend/e2e/spec009-import.spec.ts › vincular y quitar una identificación desde la lista de usuarios (US1-AS5, FR-017)` |
| US1-AS6 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_changes_to_existing_accounts_apply_only_when_confirmed`<br>`frontend/e2e/spec009-import.spec.ts › una vista previa que cambió pide generarla de nuevo, y sin marcar no se confirma ningún cambio (FR-003, US1-AS6)`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_same_preview_confirmed_with_other_changes_applies_them` |
| US1-AS7 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_the_audit_holds_ids_and_codes_never_the_data`<br>`tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows` |
| US1-AS8 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_one_running_import_per_admin_and_a_retry_returns_it`<br>`tests/integration/test_spec009_import_api.py::test_spec009_a_retried_confirmation_returns_the_first_import`<br>`tests/integration/test_spec009_import_api.py::test_spec009_a_retry_after_the_import_ran_still_returns_it`<br>`tests/integration/test_spec009_import_store.py::test_spec009_a_confirmation_already_started_is_found_by_its_key` |
| US1-AS9 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_a_student_or_a_teacher_is_refused_on_every_import_endpoint` |
| US1-AS10 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_a_row_with_a_problem_is_an_error_with_its_reason`<br>`tests/integration/test_spec009_import_store.py::test_spec009_a_chunk_applies_spec004_creation_rules`<br>`tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows`<br>`frontend/e2e/spec009-import.spec.ts › subir, mapear, ver la vista previa, confirmar y ver el resultado (US1-AS1, US1-AS2, US1-AS10)` |
| US2-AS1 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_an_imported_student_sees_the_identification_and_cannot_rename`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_admin_links_and_unlinks_an_identification`<br>`frontend/e2e/spec009-import.spec.ts › el estudiante importado ve su identificación y su nombre solo de lectura (US2-AS1, US3-AS2)` |
| US2-AS2 | I1 | `tests/integration/test_spec009_identification_visibility.py::test_spec009_no_classmate_or_teacher_response_holds_an_identification` |
| US3-AS1 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_only_the_admin_renames_an_imported_account`<br>`tests/integration/test_spec009_import_api.py::test_spec009_an_imported_student_sees_the_identification_and_cannot_rename` |
| US3-AS2 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_only_the_admin_renames_an_imported_account`<br>`tests/integration/test_spec009_import_api.py::test_spec009_an_imported_student_sees_the_identification_and_cannot_rename`<br>`frontend/e2e/spec009-import.spec.ts › el estudiante importado ve su identificación y su nombre solo de lectura (US2-AS1, US3-AS2)` |
| FR-001 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_two_name_columns_join_with_one_space_in_the_order_chosen`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_the_forms_grade_words_read_as_six_to_eleven`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_the_group_comes_from_the_rows_institution_and_grade`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_a_pair_is_suggested_the_group_with_that_institution_and_grade`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_the_forms_headers_suggest_the_mapping`<br>`tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_a_file_over_the_size_limit_is_refused_before_it_is_parsed`<br>`tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_a_file_over_the_row_limit_is_refused`<br>`tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows`<br>`tests/integration/test_spec009_import_api.py::test_spec009_an_unusable_file_or_choice_is_refused_with_its_reason`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_admin_creates_a_group_for_a_teacher_and_it_pairs`<br>`tests/integration/test_spec009_import_store.py::test_spec009_the_admin_creates_a_group_for_a_teacher`<br>`frontend/e2e/spec009-import.spec.ts › el admin cambia una columna sugerida (T024)`<br>`frontend/e2e/spec009-import.spec.ts › el admin crea un grupo para un docente con su institución y grado (N25, N26)`<br>`tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_a_file_that_breaks_while_it_is_read_is_refused`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_admin_can_unpair_a_suggested_pair`<br>`frontend/e2e/spec009-import.spec.ts › cada cambio de emparejamiento envía la última elección, «sin grupo» incluido, y actualizar la vista previa la conserva (N21, N26)` |
| FR-002 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_a_valid_unknown_row_is_new_with_its_level_grade_and_group`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_a_linked_identification_is_existing_with_the_differences_to_confirm`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_the_second_occurrence_of_an_identification_is_a_duplicate`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_a_row_with_a_problem_is_an_error_with_its_reason`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_the_group_comes_from_the_rows_institution_and_grade`<br>`tests/integration/test_spec009_import_store.py::test_spec009_the_lookups_give_what_the_preview_compares`<br>`tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_admin_can_unpair_a_suggested_pair` |
| FR-003 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_the_digest_changes_with_the_file_mapping_batch_or_any_status`<br>`tests/integration/test_spec009_import_store.py::test_spec009_an_import_creates_students_with_the_identification_as_credentials`<br>`tests/integration/test_spec009_import_store.py::test_spec009_a_chunk_applies_spec004_creation_rules`<br>`tests/integration/test_spec009_import_api.py::test_spec009_a_confirmation_whose_preview_changed_is_refused`<br>`frontend/e2e/spec009-import.spec.ts › una vista previa que cambió pide generarla de nuevo, y sin marcar no se confirma ningún cambio (FR-003, US1-AS6)` |
| FR-004 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_an_identification_is_read_as_its_digits`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_any_other_identification_is_refused_and_never_rebuilt`<br>`tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_an_xlsx_keeps_text_and_numeric_cells_as_typed` |
| FR-005 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_an_import_creates_students_with_the_identification_as_credentials`<br>`tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows` |
| FR-006 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_a_row_linked_or_taken_meanwhile_is_skipped_never_duplicated`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_same_file_again_creates_and_changes_nothing` |
| FR-007 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_an_identification_that_is_another_accounts_username_is_an_error`<br>`tests/integration/test_spec009_import_store.py::test_spec009_the_admin_links_an_identification_explicitly`<br>`tests/integration/test_spec009_import_store.py::test_spec009_the_lookups_give_what_the_preview_compares`<br>`tests/integration/test_spec009_import_store.py::test_spec009_removing_a_link_keeps_the_account_as_it_is` |
| FR-008 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_a_linked_identification_is_existing_with_the_differences_to_confirm`<br>`tests/integration/test_spec009_import_api.py::test_spec009_changes_to_existing_accounts_apply_only_when_confirmed`<br>`tests/integration/test_spec009_import_api.py::test_spec009_a_confirmed_change_the_preview_did_not_show_is_refused`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_same_preview_confirmed_with_other_changes_applies_them` |
| FR-009 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_the_audit_holds_ids_and_codes_never_the_data` |
| FR-010 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_one_running_import_per_admin_and_a_retry_returns_it`<br>`tests/integration/test_spec009_import_store.py::test_spec009_an_idle_import_becomes_interrupted`<br>`tests/integration/test_spec009_import_api.py::test_spec009_a_retried_confirmation_returns_the_first_import`<br>`tests/integration/test_spec009_import_store.py::test_spec009_a_confirmation_already_started_is_found_by_its_key`<br>`tests/integration/test_spec009_import_store.py::test_spec009_a_failed_import_is_interrupted_at_once`<br>`tests/integration/test_spec009_import_api.py::test_spec009_a_retry_after_the_import_ran_still_returns_it`<br>`tests/integration/test_spec009_import_api.py::test_spec009_a_worker_that_fails_marks_its_import_interrupted` |
| FR-011 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_the_import_writes_no_identification_or_name_to_the_logs`<br>`tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows` |
| FR-012 | I1 | `tests/integration/test_spec009_import_api.py::test_spec009_a_student_or_a_teacher_is_refused_on_every_import_endpoint` |
| FR-013 | I1 | `tests/integration/test_spec009_identification_visibility.py::test_spec009_no_classmate_or_teacher_response_holds_an_identification`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_admin_links_and_unlinks_an_identification`<br>`tests/integration/test_spec009_import_api.py::test_spec009_an_imported_student_sees_the_identification_and_cannot_rename` |
| FR-014 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_only_the_admin_renames_an_imported_account`<br>`tests/integration/test_spec009_import_api.py::test_spec009_an_imported_student_sees_the_identification_and_cannot_rename` |
| FR-015 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_a_one_by_one_username_that_is_a_linked_identification_is_refused` |
| FR-016 | I1 | `tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_only_the_mapped_columns_leave_the_reader`<br>`tests/unit/infrastructure/test_spec009_spreadsheet_reader.py::test_spec009_a_mapped_column_missing_from_the_file_is_refused`<br>`tests/integration/test_spec009_import_api.py::test_spec009_columns_then_preview_then_confirm_creates_the_new_rows` |
| FR-017 | I1 | `tests/integration/test_spec009_import_store.py::test_spec009_removing_a_link_keeps_the_account_as_it_is`<br>`tests/integration/test_spec009_import_api.py::test_spec009_the_admin_links_and_unlinks_an_identification`<br>`frontend/e2e/spec009-import.spec.ts › vincular y quitar una identificación desde la lista de usuarios (US1-AS5, FR-017)` |
| FR-018 | I1 | `tests/unit/domain/test_spec009_import_rules.py::test_spec009_the_same_recovery_email_on_several_rows_is_allowed`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_an_unmapped_recovery_email_leaves_it_empty`<br>`tests/unit/domain/test_spec009_import_rules.py::test_spec009_an_existing_accounts_different_recovery_email_is_a_change_to_confirm`<br>`tests/integration/test_spec009_import_store.py::test_spec009_the_migration_adds_the_import_tables_and_columns`<br>`tests/integration/test_spec009_import_store.py::test_spec009_an_import_creates_students_with_the_identification_as_credentials`<br>`tests/integration/test_spec009_import_store.py::test_spec009_a_recovery_email_change_is_applied_only_by_the_admin`<br>`tests/integration/test_spec009_import_api.py::test_spec009_changes_to_existing_accounts_apply_only_when_confirmed` |
| US4-AS1 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_the_admin_sets_a_groups_institution_and_grade`<br>`frontend/e2e/spec009-gi-groups.spec.ts › editar la institución y el grado de un grupo sin institución (US4-AS1, US4-AS5)` |
| US4-AS2 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_an_edit_changes_no_account` |
| US4-AS3 | GI | `tests/unit/domain/test_spec009_gi_group_institution.py::test_spec009_gi_a_group_institution_is_stored_as_typed_and_checked`<br>`tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_an_invalid_edit_changes_nothing` |
| US4-AS4 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_only_an_active_admin_edits` |
| US4-AS5 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_the_groups_without_institution_are_listed_with_their_count`<br>`frontend/e2e/spec009-gi-groups.spec.ts › editar la institución y el grado de un grupo sin institución (US4-AS1, US4-AS5)` |
| US4-AS6 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_the_same_institution_and_grade_asks_for_confirmation`<br>`frontend/e2e/spec009-gi-groups.spec.ts › la misma institución y grado pide confirmación (US4-AS6)` |
| US5-AS1 | GB | `tests/integration/test_spec009_gb_groups.py::test_spec009_gb_the_preview_lists_every_institution_and_grade`<br>`frontend/e2e/spec009-gb-groups.spec.ts › el admin revisa y crea los grupos de la olimpiada en un paso` |
| US5-AS2 | GB | `tests/integration/test_spec009_gb_groups.py::test_spec009_gb_confirming_creates_them_for_the_teacher`<br>`frontend/e2e/spec009-gb-groups.spec.ts › el admin revisa y crea los grupos de la olimpiada en un paso` |
| US5-AS3 | GB | `tests/integration/test_spec009_gb_groups.py::test_spec009_gb_a_pair_that_has_a_group_is_skipped` |
| FR-019 | GI | `tests/unit/domain/test_spec009_gi_group_institution.py::test_spec009_gi_a_group_institution_is_stored_as_typed_and_checked`<br>`tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_the_admin_sets_a_groups_institution_and_grade`<br>`tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_an_invalid_edit_changes_nothing` |
| FR-020 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_the_admin_sets_a_groups_institution_and_grade`<br>`tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_an_unchanged_save_records_nothing` |
| FR-021 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_an_edit_changes_no_account` |
| FR-022 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_the_groups_without_institution_are_listed_with_their_count`<br>`frontend/e2e/spec009-gi-groups.spec.ts › editar la institución y el grado de un grupo sin institución (US4-AS1, US4-AS5)` |
| FR-023 | GI | `tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_an_invalid_edit_changes_nothing`<br>`tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_only_an_active_admin_edits` |
| FR-024 | GI | `tests/unit/domain/test_spec009_gi_group_institution.py::test_spec009_gi_institutions_compare_by_spec004_key`<br>`tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_the_same_institution_and_grade_asks_for_confirmation`<br>`tests/integration/test_spec009_gi_group_institution.py::test_spec009_gi_recorded_institutions_one_per_key`<br>`frontend/e2e/spec009-gi-groups.spec.ts › la misma institución y grado pide confirmación (US4-AS6)` |
| FR-025 | GB | `tests/integration/test_spec009_gb_groups.py::test_spec009_gb_the_preview_lists_every_institution_and_grade`<br>`tests/integration/test_spec009_gb_groups.py::test_spec009_gb_what_is_refused`<br>`tests/unit/domain/test_spec009_gb_plan.py::test_spec009_gb_one_row_per_institution_and_grade`<br>`tests/unit/domain/test_spec009_gb_plan.py::test_spec009_gb_what_the_plan_refuses`<br>`frontend/e2e/spec009-gb-groups.spec.ts › el admin revisa y crea los grupos de la olimpiada en un paso` |
| FR-026 | GB | `tests/integration/test_spec009_gb_groups.py::test_spec009_gb_confirming_creates_them_for_the_teacher`<br>`tests/integration/test_spec009_gb_groups.py::test_spec009_gb_what_is_refused`<br>`frontend/e2e/spec009-gb-groups.spec.ts › el admin revisa y crea los grupos de la olimpiada en un paso` |
| FR-027 | GB | `tests/integration/test_spec009_gb_groups.py::test_spec009_gb_a_pair_that_has_a_group_is_skipped`<br>`tests/unit/domain/test_spec009_gb_plan.py::test_spec009_gb_a_pair_with_a_group_exists_and_no_olympiad_no_course` |
| US6-AS1 | EA | `tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_the_preview_counts_each_institution_and_changes_nothing`<br>`frontend/e2e/spec009-ea-access.spec.ts › el admin pone el último día a las cuentas de otras instituciones en un paso` |
| US6-AS2 | EA | `tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_confirming_gives_the_day_and_records_each_change`<br>`frontend/e2e/spec009-ea-access.spec.ts › el admin pone el último día a las cuentas de otras instituciones en un paso` |
| US6-AS3 | EA | `tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_what_is_refused` |
| FR-028 | EA | `tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_confirming_gives_the_day_and_records_each_change`<br>`tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_without_observers_only_students`<br>`tests/unit/domain/test_spec009_ea_access_plan.py::test_spec009_ea_who_takes_the_day_and_who_keeps_an_earlier_one`<br>`tests/unit/domain/test_spec009_ea_access_plan.py::test_spec009_ea_read_only_accounts_go_by_the_institution_they_observe` |
| FR-029 | EA | `tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_the_preview_counts_each_institution_and_changes_nothing`<br>`tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_what_is_refused`<br>`tests/unit/domain/test_spec009_ea_access_plan.py::test_spec009_ea_the_digest_names_the_accounts_and_the_day`<br>`tests/unit/domain/test_spec009_ea_access_plan.py::test_spec009_ea_what_the_plan_refuses`<br>`frontend/e2e/spec009-ea-access.spec.ts › el admin pone el último día a las cuentas de otras instituciones en un paso` |
| FR-030 | EA | `tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_confirming_gives_the_day_and_records_each_change`<br>`tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_what_is_refused`<br>`frontend/e2e/spec009-ea-access.spec.ts › el admin pone el último día a las cuentas de otras instituciones en un paso` |
| FR-031 | EA | `tests/integration/test_spec009_ea_access_batch.py::test_spec009_ea_confirming_gives_the_day_and_records_each_change` |

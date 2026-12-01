# Feature Specification: Learning Path

**Feature Branch**: `003-learning-path` (one branch per delivery once implementation starts)

**Created**: 2026-10-18

**Status**: Approved by the owner, with the recommendations of N1 … N6 (2026-10-18). Written from the as-is survey
(`docs/sdd/learning-path-survey.md`, LuisJRubioH/LevelUp-ELO#13) and the owner's decisions of
2026-10-18 (its § 7). Nothing in deliveries L1 … L5 is implemented.
**Amended 2026-11-12**: delivery L6, from the first QA round with a tester
(`docs/qa/2026-11-ronda-1.md`, its decisions D1 and D2, approved by the owner on 2026-11-12).

**Input**: Roadmap M3 (`docs/sdd/roadmap.md`): the course map, the eleven-block nodes, the unlock
chain, misconception tags and diagnostic gating. AGENTS V2-R11 … V2-R18 stay the authoring rules
for content (decision 7); this spec owns the engine.

**Outcome served** (constitution VIII): a student walks the path only in the courses they are
enrolled in, finishes a node by understanding it — right answers, not any answer — and their
teacher sees what they learned, while the answers stay on the server and nothing a minor writes
freely is stored.

## Code Scope *(mandatory)*

- `src/domain/learning/prealgebra.py` — catalogue, unlock data, map rows, interaction grading
- `src/domain/learning/selection_feedback.py` — the two shared messages of a multiple-answer
  question (L6)
- `api/routers/student.py` — the lesson, event, interaction, summary and map endpoints (shared
  with spec 001)
- `api/routers/teacher.py` — the teacher's view of a student's path (L4; OL: an olympiad course's
  shared progress)
- `api/schemas/student.py` — what the lesson endpoints send (shared with spec 001)
- `frontend/src/pages/Student/Lesson.tsx`
- `frontend/src/pages/Student/CourseMap.tsx` (shared with spec 001)
- `frontend/src/pages/Student/lessons/blocks/ElevenBlockLesson.tsx`
- `frontend/src/pages/Student/lessons/blocks/LessonBlocks.tsx`

## Deliveries *(this spec is delivered in steps)*

Constitution 1.1.0, § Governance: `PENDING` is allowed only in rows of an open delivery; the pull
request that completes a delivery marks it closed and fills all its rows.

| Delivery | Content | State |
|---|---|---|
| **A** | As-is pins: what the path already guarantees, each requirement tied to a test | closed |
| **L1** | Access: lessons and the map only for enrolled students; a teacher previews the courses of their groups, read only | closed |
| **L2** | Answer keys stay on the server | closed |
| **L3** | A node completes on right answers | closed |
| **L4** | What the teacher sees: the post-diagnostic outcome and an answer history, no free text | closed |
| **L5** | Unlock rules from data only; the map and the API share them | closed |
| **L6** | Feedback that tells a partial answer from a wrong one, and worked-example steps the student thinks through before seeing them (QA round 1) | closed |
| **OL** | The olympiad courses (spec 008 O) show the Colegio route with the same progress as Álgebra básica: a lesson done from one is done in the other; access stays the opened course's | closed |

## Clarifications

### Session 2026-10-18 (owner decisions on the survey, § 7)

- Q: Who may open lessons and the map (L1)? → A: only students enrolled in the course, as
  spec 001 FR-037 does for practice. A teacher may preview the courses of their groups, read only,
  saving no progress.
- Q: Answer keys (L2)? → A: the grading keys leave what is sent to the browser; the server grades.
- Q: What completes a node (L3)? → A: right answers, not answers present; B01, B13 and the hubs get
  explicit rules (N1 … N3 below).
- Q: What learning data is kept (L4, L8)? → A: no free text — the students are minors. The
  post-diagnostic outcome and an answer history, right or wrong with its misconception tag, are kept
  for the teacher.
- Q: Unlock rules (L5, L6)? → A: `unlock_after` (data) is the only source; the rule "all six N2
  nodes" before N3 and the B09 rule move into data, and the map and the API read the same data.
- Q: D5 (L11)? → A: the rule names `MathContent` (KaTeX) as the way to render math; amended in
  AGENTS.md with this spec.
- Q: Scope? → A: the engine — access, map, unlock, progress, completion, and what the server sends
  and stores. Content authoring stays in AGENTS V2-R11 … V2-R18 with their existing tests.

### Session 2026-11-12 (owner decisions on the first QA round, L6)

- Q: A student marks only some of the right options of a multiple-answer question and no wrong
  one. What does the lesson answer? → A: the truth — what they marked is right and at least one is
  missing. An answer that holds a wrong option is told so, without naming it. Three messages,
  shared by every node; what is graded and stored does not change (D1).
- Q: What is a withheld worked-example step («Complétalo tú»)? → A: think, then reveal — the step
  waits behind a control, with no field to fill; nothing is sent or stored. A graded field was
  refused: the steps are prose and a minor's free text is not kept (D2).
- Q: Does this delivery cover the node's default message, the internal node codes in the texts, or
  the grade at registration? → A: no. The first two are content (decisions D3 and D5, AGENTS
  V2-R11); the third is spec 004 FR-040 as it stands (D4).

### Session 2026-12-01 (delivery OL)

- Q: The route exists only in Álgebra básica and progress is kept per student × course. How do its
  lessons reach an olympiad course (spec 008 FR-037)? → A: shared progress (user, 2026-12-01): the
  olympiad course's map shows the Colegio route and its progress is Álgebra básica's — a student
  never repeats a lesson.
- Who may walk it stays FR-010's rule over the course opened: a student of «Olimpiada 8.°» walks
  the route from there without being enrolled in Álgebra básica. The presentation band comes from
  the opened course's diagnostic, as before.

### State of the survey's findings on 2026-10-18

The survey read `redesign @ 1d6fcf6` (2026-10-09). Since then the map never offers a node the API
refuses (LuisJRubioH/LevelUp-ELO#53, part of L5: the API's special case stays in code), progress
is read in one query (LuisJRubioH/LevelUp-ELO#22), and a multiple-answer item sends the whole
selection. Verified still present on 2026-10-18: L1 (no enrolment check on the lesson endpoints or
the map), L2 (the whole `CONTENT` is sent), L3 (completion checks presence), L4/L8 (last answer
wins, nothing else kept), L6 (hard-coded node ids, the 409 text «Responde las dos preguntas
primero» for every node), L10 (the summary endpoint has no response model).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - I walk only the paths of my courses (Priority: P1) — L1

**Why this priority**: today any signed-in user, of any role, reads and writes the progress of any
course with a path (survey L1, reproduced).

**Independent Test**: one student enrolled in the path's course and one not; each opens a lesson,
records an event and opens the map.

**Acceptance Scenarios**:

1. **US1-AS1** — **Given** a student not enrolled in the course, **When** they open a lesson,
   record an event or an answer, read the summary or open the map, **Then** each is refused with
   403 «No estás inscrito en este curso.» and nothing is stored.
2. **US1-AS2** — **Given** a student enrolled in the course, **When** they do the same, **Then** it
   works as today.
3. **US1-AS3** — **Given** a teacher with a group in the course, **When** they open its lessons or
   map, **Then** they read them with every node available and no progress, and any event or answer
   they send is refused without storing anything.
4. **US1-AS4** — **Given** a teacher with no group in the course, **When** they open a lesson,
   **Then** it is refused.

### User Story 2 - The answers stay on the server (Priority: P1) — L2

**Acceptance Scenarios**:

1. **US2-AS1** — **Given** any node, **When** a student opens it, **Then** the response holds no
   answer key: no `answer`, `expected`, `accepted`, `trap_options`,
   `misconception_by_option`, closing answer or bridge blank (`valid_options`, the list of choices,
   stays: N7).
2. **US2-AS2** — **Given** an answer sent, **When** the server grades it, **Then** the student
   still gets the same feedback as today.

### User Story 3 - A node completes when I get it right (Priority: P1) — L3

**Acceptance Scenarios**:

1. **US3-AS1** — **Given** a node whose required items are all answered and one is wrong, **When**
   the student marks it completed, **Then** it is refused with a message naming what is missing,
   and the node stays open.
2. **US3-AS2** — **Given** every required item's latest answer right, **When** the student marks it
   completed, **Then** it completes and the next node opens.
3. **US3-AS3** — **Given** a wrong answer, **When** the student answers again right, **Then** the
   node can be completed.

### User Story 4 - My teacher sees what I learned (Priority: P2) — L4

**Acceptance Scenarios**:

1. **US4-AS1** — **Given** a student who answered an item wrong and then right, **When** their
   teacher reads the summary, **Then** both answers appear in order, each right or wrong with its
   misconception tag.
2. **US4-AS2** — **Given** a node's post-diagnostic, **When** the student finishes it, **Then** its
   outcome is stored and the teacher sees it.
3. **US4-AS3** — **Given** any answer, **When** it is stored, **Then** it holds no free text written
   by the student.

### User Story 5 - The map and the lesson agree because they read the same rules (Priority: P2) — L5

**Acceptance Scenarios**:

1. **US5-AS1** — **Given** the catalogue, **When** it is loaded, **Then** it has one root, no
   unlock reference to a missing node and no cycle.
2. **US5-AS2** — **Given** any progress, **When** the map shows a node available, **Then** the API
   opens it; and every node the API refuses is shown blocked.
3. **US5-AS3** — **Given** the N3 hub and the B09 rule, **When** they are evaluated, **Then** they
   come from the catalogue's data, not from node ids in code.

### User Story 6 - What already holds keeps holding (Priority: P1) — A

**Acceptance Scenarios**:

1. **US6-AS1** — **Given** a lesson event or answer, **When** it is stored, **Then** no rating
   changes.
2. **US6-AS2** — **Given** a node whose predecessor is not completed, **When** it is opened,
   **Then** the API refuses it.
3. **US6-AS3** — **Given** every node the map offers, **When** the student opens it, **Then** it
   opens.

### User Story 7 - The lesson tells me the truth about my answer (Priority: P2) — L6

**Why this priority**: a student who marked one of the two right options of an abstraction
question read «Todavía no… vuelve a intentarlo» and concluded the right option was wrong (QA
round 1, Q2). The question has several right options in 43 of the 52 nodes.

**Independent Test**: one multiple-answer question with two right options and no message of its
own; send one right option, then one right and one wrong, then both right.

**Acceptance Scenarios**:

1. **US7-AS1** — **Given** a multiple-answer question with two right options and no feedback of
   its own, **When** the student sends one of them and no other option, **Then** the feedback says
   that what they marked is right and that at least one more is missing, and names no option.
2. **US7-AS2** — **Given** the same question, **When** the student sends a selection that holds an
   option that is not right, **Then** the feedback says that at least one marked option is not
   right, and names no option.
3. **US7-AS3** — **Given** either answer, **When** it is graded and stored, **Then** it is not
   right and carries the misconception tag it carries today.
4. **US7-AS4** — **Given** a multiple-answer question that defines its own feedback for a case,
   **When** the student's answer falls in that case, **Then** they get that feedback, as today.

### User Story 8 - I think a step through before I see it (Priority: P2) — L6

**Why this priority**: in the «intermedio» and «avanzado» presentations a worked example replaces
its last steps with «Complétalo tú» and offers nothing to complete; in 38 examples it also asks
the student to explain a step they cannot read (QA round 1, Q4).

**Independent Test**: one worked example of five steps whose self-explanation hangs from the
fourth, opened in each of the three presentations.

**Acceptance Scenarios**:

1. **US8-AS1** — **Given** a student whose presentation withholds steps, **When** they reach a
   withheld step of a worked example, **Then** they see an invitation to think it through and a
   control that reveals it.
2. **US8-AS2** — **Given** a withheld step, **When** the student reveals it, **Then** the step is
   shown, with its self-explanation prompt if it carries one — and not before.
3. **US8-AS3** — **Given** a withheld step not yet revealed, **When** the example is on screen,
   **Then** its solution is not shown.
4. **US8-AS4** — **Given** any step of a worked example, **When** the student reveals it, **Then**
   nothing is sent to the server.
5. **US8-AS5** — **Given** a student in the «básico» presentation, **When** they open a worked
   example, **Then** no step is withheld.

### User Story 9 - The olympiad course has the Colegio lessons, without repeating them (Priority: P2) — OL

**Why this priority**: the olympiad's students prepare in their grade's course; the lessons are
Colegio's, and one who already walked them in Álgebra básica must not walk them again.

**Independent Test**: a student enrolled in «Olimpiada 8.°» completes a lesson there; Álgebra
básica's progress shows it, and the olympiad map shows what was done in Álgebra básica.

**Acceptance Scenarios**:

1. **US9-AS1** — **Given** a student enrolled in an olympiad course, **When** they open its map,
   **Then** it lists the route's nodes beside the course's practice topics.
2. **US9-AS2** — **Given** a lesson completed or answered from the olympiad course, **When** the
   student opens Álgebra básica's route (or the olympiad's again), **Then** the same progress
   shows: it is stored once, as Álgebra básica's.

### Edge Cases

- **A multiple-answer question with one right option** (9 of the 52 abstraction questions): it
  cannot be answered incompletely; a wrong selection is told so (US7-AS2).
- **A multiple-answer question with messages of its own**: it keeps them (US7-AS4).
- **A revealed step after a reload**: like every step of a worked example today, it is not
  remembered; the example starts again from its first step.
- **A node completed before L3** (on answers present): it stays completed; L3 applies to nodes not
  yet completed.
- **A student enrolled through an invitation** in a course outside their level (spec 001 FR-028l):
  enrolled is enrolled; the path opens.
- **A student who leaves the course**: like practice (spec 001 FR-037a), the path closes; their
  progress is kept.

## Requirements *(mandatory)*

### Functional Requirements

**As-is (A)**

- **FR-001** [AS-IS]: The system shall change no rating because of any lesson event or answer.
- **FR-002** [AS-IS]: If a node's predecessor in the unlock data is not completed, then the system
  shall refuse to open it or store anything for it.
- **FR-003** [AS-IS]: The system shall grade every interaction on the server.
- **FR-004** [AS-IS]: The system shall store a node's progress as viewed or completed and never move
  it back.
- **FR-005** [AS-IS]: The system shall show on the map, as available, only nodes the API opens.
- **FR-006** [AS-IS]: The system shall store no free-text field of an answer.

**Access (L1)**

- **FR-010** [CHANGE]: If a student who is not enrolled in the course opens a lesson, records an
  event or an answer, reads the summary or opens the map, then the system shall refuse with 403
  and store nothing.
- **FR-011** [CHANGE]: Where a teacher has a group in the course, the system shall let them read its
  lessons and map with every node available, store nothing they send, and refuse any other
  teacher.

**Answer keys (L2)**

- **FR-020** [CHANGE]: When the system sends a node's content, it shall leave out every grading key
  of its interactions.

**Completion (L3)**

- **FR-030** [CHANGE]: When a student marks an eleven-block node completed, the system shall accept
  it only if the latest answer of every required interaction is right, and otherwise refuse naming
  the items still missing. *(Today any answer present is enough, and the refusal always reads
  «Responde las dos preguntas primero».)*

**Learning record (L4)**

- **FR-040** [CHANGE]: The system shall keep every answer to an interaction, in order, with whether
  it was right and its misconception tag, instead of keeping only the last.
- **FR-041** [CHANGE]: When a student finishes a node's post-diagnostic, the system shall store its
  outcome.
- **FR-042** [CHANGE]: When a teacher reads a student's path summary for a course of their group,
  the system shall show the answer history and the post-diagnostic outcomes.

**Unlock rules (L5)**

- **FR-050** [CHANGE]: The system shall decide whether a node is open only from the catalogue's
  unlock data, and the map and the API shall use the same function.
- **FR-051** [CHANGE]: The system shall reject at load a catalogue with more than one root, an
  unlock reference to a missing node, or a cycle.

**Honest feedback and withheld steps (L6)**

- **FR-060** [CHANGE]: When a student sends a multiple-answer interaction a selection of right
  options only, but not all of them, and the interaction defines no feedback of its own for that
  case, the system shall answer that the marked options are right and at least one is missing.
  *(Today it answers with the node's default message, the one a wrong answer gets.)*
- **FR-061** [CHANGE]: When the selection holds an option that is not right, and the interaction
  defines no feedback of its own for that case, the system shall answer that at least one marked
  option is not right. Neither answer shall name an option.
- **FR-062** [AS-IS]: The system shall grade a multiple-answer selection as right only when it is
  the whole right set, and shall give every selection the misconception tag it gets today.
- **FR-063** [AS-IS]: The system shall withhold no step of a worked example in the «básico»
  presentation, its last two in «intermedio» and its last three in «avanzado».
- **FR-064** [CHANGE]: Where a step of a worked example is withheld, the system shall show it only
  after the student asks for it, shall show a self-explanation prompt only with the step it
  belongs to, and shall show the example's solution only once every step is shown. *(Today a
  withheld step reads «Complétalo tú» and can never be seen; the prompt and the solution show
  regardless.)*
- **FR-065** [AS-IS]: The system shall send nothing to the server when a step of a worked example
  is shown.

**The olympiad courses (OL)**

- **FR-066** [CHANGE]: The system shall give each olympiad course (spec 008 FR-037) Álgebra
  básica's route with its progress: the map, the lesson, its events and answers, the summary and
  the teacher's view of a student's path, asked for the olympiad course, shall read and write
  Álgebra básica's progress, while access remains FR-010's over the olympiad course; a course with
  no route keeps answering 404.

### Key Entities

- **Node**: one lesson of the path — its unlock data, its interactions and which of them are
  required to complete it.
- **Progress**: per student, course and node — viewed or completed; never moves back.
- **Answer**: per interaction, kept in order — right or wrong and its misconception tag; never free
  text.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 lesson or map responses reach a user not enrolled in the course (or not the
  teacher of a group in it), checked for every endpoint.
- **SC-002**: 0 grading keys in any lesson response, checked over every node of the catalogue.
- **SC-003**: 100 % of the nodes the map offers open, and 100 % of those it shows blocked are
  refused, over every node and a set of progress states.

- **SC-004**: 0 selections of right options only answered with the message of a wrong answer,
  checked over every multiple-answer interaction of the catalogue and every selection it admits.
- **SC-005**: 0 withheld steps without a control that reveals them, checked in the two
  presentations that withhold steps.

## Assumptions

- One course has a path today (`algebra_basica`); the rules are written for any course that gets
  one.
- Lessons never move a rating (FR-001); ratings belong to spec 001.
- The cut-offs that give a student a presentation (`presentation_band`) are provisional and stay
  outside L6: it specifies what a presentation does to a worked example, not who gets which.

## New Decisions and Contradictions

| # | Point | Recommendation |
|---|---|---|
| N1 | B01 (welcome) completes on view today. | **Approved** (owner, 2026-10-18): Keep it: it has no question. |
| N2 | B13 (closing diagnostic) has no completion check today. | **Approved** (owner, 2026-10-18): It completes when every item has an answer, right or not: a diagnostic measures, it does not gate. |
| N3 | The hubs (N2, N3, N4, A00, S00) complete when their cards are opened, some on the client only. | **Approved** (owner, 2026-10-18): One rule on the server: a hub completes when the student has opened every card. |
| N4 | L9: the map shows practice-topic nodes blocked until B08, but practice ignores the path. | **Approved** (owner, 2026-10-18): Keep practice independent of the path (spec 001) and drop the block from the map. |
| N5 | L7: three renderers are unreachable (`LevelTwoOperation`, `LevelThreeMachine`, `LevelFourConcept`), the only place showing «Resultado esperado: {answer}». | **Approved** (owner, 2026-10-18): Remove them with L2. |
| N6 | L10: the summary endpoint has no response model and does not check the course. | **Approved** (owner, 2026-10-18): Give it one and validate the course with L1. |
| N7 | `valid_options` is the list of choices a multiple-answer item shows, not a key (plan-l2). | **Approved** (owner, 2026-10-19): Keep it; US2-AS1 amended. |
| N8 | Worked-example `solution` and `correct_version` are teaching content the student is meant to see. | **Approved** (owner, 2026-10-19): Keep them in the content; FR-020 covers grading keys. |
| N9 | The abstraction question is graded in the browser (`options[].correct`, 52 nodes). | **Approved** (owner, 2026-10-19): A server-graded interaction with `required=False`; its key leaves the content. |
| N10 | Admins and the path (L1). | **Approved** (owner, 2026-10-19): An admin previews every course like a teacher, read only. |
| N11 | What the teacher sees of an answer (L4). | **Approved** (owner, 2026-10-19): Right or wrong and the misconception tag, never the chosen value. |
| N12 | A multiple-answer selection that is right but incomplete gets the feedback of a wrong one (QA round 1, Q2). | **Approved** (owner, 2026-11-12): FR-060, FR-061 — messages shared by every node; what is graded and stored does not change (FR-062). |
| N13 | A withheld worked-example step offers nothing to complete, and nothing specified what a presentation does to a worked example (QA round 1, Q4). | **Approved** (owner, 2026-11-12): think, then reveal (FR-064); no field, nothing stored (FR-065). FR-063 writes down today's counts. |

## Out of Scope *(mandatory)*

- Content authoring — AGENTS V2-R11 … V2-R18 and their tests (owner, decision 7).
- A route of the olympiad's own, or lessons written for a grade: the olympiad courses show
  Colegio's route as it is (OL).
- Ratings and practice item selection — spec 001; persistence mechanics — spec 002; the item
  bank — spec 008.
- Visual design beyond AGENTS D1 … D5.
- The node's default feedback text and the node codes cited in lesson texts (QA round 1, D3 and
  D5): content, under AGENTS V2-R11.

## Traceability *(mandatory)*

Rows of delivery A cite the tests that already pin the behaviour; the rest are filled by the pull
request that closes their delivery.

| Requirement / Scenario | Delivery | Test |
|---|---|---|
| US1-AS1 | L1 | `tests/integration/test_spec003_l1_access.py::test_a_student_not_enrolled_is_refused_everywhere` |
| US1-AS2 | L1 | `tests/integration/test_spec003_l1_access.py::test_an_enrolled_student_walks_the_path_as_today` |
| US1-AS3 | L1 | `tests/integration/test_spec003_l1_access.py::test_a_teacher_of_the_course_previews_without_storing` |
| US1-AS4 | L1 | `tests/integration/test_spec003_l1_access.py::test_a_teacher_without_a_group_in_the_course_is_refused` |
| US2-AS1 | L2 | `tests/integration/test_spec003_l2_keys.py::test_no_lesson_response_holds_a_grading_key`<br>`tests/unit/domain/test_spec003_l2_public_content.py::test_projection_keeps_what_the_renderer_reads` |
| US2-AS2 | L2 | `tests/integration/test_spec003_l2_keys.py::test_feedback_is_unchanged_after_the_keys_leave`<br>`tests/integration/test_spec003_l2_keys.py::test_the_abstraction_question_is_graded_on_the_server_and_never_gates`<br>`frontend/e2e/spec003-l2-lesson.spec.ts › la pregunta de abstracción la califica el servidor, se reintenta y no bloquea el cierre` |
| US3-AS1 | L3 | `tests/integration/test_spec003_l3_completion.py::test_one_wrong_required_answer_refuses_naming_it`<br>`tests/integration/test_spec003_l3_completion.py::test_the_refusal_lists_every_missing_item_in_order` |
| US3-AS2 | L3 | `tests/integration/test_spec003_l3_completion.py::test_all_latest_answers_right_completes_and_opens_the_next` |
| US3-AS3 | L3 | `tests/integration/test_spec003_l3_completion.py::test_a_wrong_answer_corrected_lets_the_node_complete` |
| US4-AS1 | L4 | `tests/integration/test_spec003_l4_record.py::test_wrong_then_right_are_both_kept_in_order`<br>`frontend/e2e/spec003-l4-teacher-path.spec.ts › el panel del estudiante muestra la ruta: historial en orden y resultado del post-diagnóstico` |
| US4-AS2 | L4 | `tests/integration/test_spec003_l4_record.py::test_post_diagnostic_outcome_is_stored_and_shown_to_the_teacher` |
| US4-AS3 | L4 | `tests/integration/test_spec003_l4_record.py::test_no_answer_row_holds_free_text` |
| US5-AS1 | L5 | `tests/unit/domain/test_spec003_l5_path.py::test_catalogue_has_one_root_no_dangling_reference_no_cycle` |
| US5-AS2 | L5 | `tests/integration/test_spec003_l5_map_api.py::test_map_and_api_agree_over_every_node_and_progress_set` |
| US5-AS3 | L5 | `tests/unit/domain/test_spec003_l5_path.py::test_gates_and_bands_come_from_node_data`<br>`tests/unit/domain/test_spec003_l5_path.py::test_the_catalogue_declares_the_old_special_cases_as_data`<br>`tests/unit/test_architecture_layers.py::test_spec003_router_names_no_path_node` |
| US6-AS1 | A | `tests/integration/test_sqlite_repository.py::TestLessonProgress::test_lesson_events_are_idempotent_and_do_not_change_elo` |
| US6-AS2 | A | `tests/api/test_student.py::test_level_two_map_and_hub_are_locked_until_level_one_is_completed` |
| US6-AS3 | A | `tests/integration/test_map_matches_lesson_access.py::test_every_lesson_the_map_offers_opens` |
| FR-001 | A | `tests/integration/test_sqlite_repository.py::TestLessonProgress::test_lesson_events_are_idempotent_and_do_not_change_elo` |
| FR-002 | A | `tests/api/test_student.py::test_level_two_map_and_hub_are_locked_until_level_one_is_completed` |
| FR-003 | A | `tests/unit/domain/test_prealgebra_lessons.py::test_trigger_question_feedback_is_evaluated_in_domain`<br>`tests/unit/domain/test_prealgebra_lessons.py::test_typed_answers_are_validated_before_being_compared` |
| FR-004 | A | `tests/api/test_student.py::test_welcome_lesson_progress_flow` |
| FR-005 | A | `tests/integration/test_map_matches_lesson_access.py::test_every_lesson_the_map_offers_opens`<br>`tests/unit/domain/test_prealgebra_lessons.py::test_map_states_come_from_unlock_after` |
| FR-006 | A | `tests/integration/test_sqlite_repository.py::TestLessonProgress::test_structured_lesson_response_roundtrip_has_no_free_text_field` |
| FR-010 | L1 | `tests/integration/test_spec003_l1_access.py::test_a_student_not_enrolled_is_refused_everywhere` |
| FR-011 | L1 | `tests/integration/test_spec003_l1_access.py::test_a_teacher_of_the_course_previews_without_storing`<br>`tests/integration/test_spec003_l1_access.py::test_a_teacher_without_a_group_in_the_course_is_refused` |
| FR-020 | L2 | `tests/integration/test_spec003_l2_keys.py::test_no_lesson_response_holds_a_grading_key`<br>`tests/unit/domain/test_spec003_l2_public_content.py::test_every_content_field_is_classified`<br>`tests/unit/domain/test_spec003_l2_public_content.py::test_projection_keeps_what_the_renderer_reads`<br>`tests/unit/domain/test_spec003_l2_public_content.py::test_the_renderer_fields_are_public`<br>`tests/unit/domain/test_spec003_l2_public_content.py::test_the_projection_does_not_touch_the_catalogue` |
| FR-030 | L3 | `tests/integration/test_spec003_l3_completion.py::test_one_wrong_required_answer_refuses_naming_it`<br>`tests/unit/domain/test_spec003_l3_completion.py::test_the_default_rule_needs_every_latest_answer_right`<br>`tests/unit/domain/test_spec003_l3_completion.py::test_view_answered_and_cards_rules`<br>`tests/unit/domain/test_spec003_l3_completion.py::test_every_eleven_block_node_completes_on_right_answers`<br>`tests/unit/domain/test_spec003_l3_completion.py::test_diagnostic_items_never_gate`<br>`tests/integration/test_spec003_l3_completion.py::test_welcome_completes_on_view_and_closing_on_answers_right_or_wrong`<br>`tests/integration/test_spec003_l3_completion.py::test_a_node_completed_before_l3_stays_completed` |
| FR-040 | L4 | `tests/integration/test_spec003_l4_record.py::test_wrong_then_right_are_both_kept_in_order`<br>`tests/integration/test_spec003_l4_record.py::test_the_migration_copies_each_last_answer_once` |
| FR-041 | L4 | `tests/integration/test_spec003_l4_record.py::test_post_diagnostic_outcome_is_stored_and_shown_to_the_teacher`<br>`tests/integration/test_spec003_l4_record.py::test_an_outcome_never_reads_worse`<br>`tests/unit/domain/test_spec003_l4_record.py::test_the_outcome_waits_for_every_post_item_and_is_gain_or_flat` |
| FR-042 | L4 | `tests/integration/test_spec003_l4_record.py::test_only_the_students_teacher_reads_the_path`<br>`tests/unit/domain/test_spec003_l4_record.py::test_every_interaction_of_the_catalogue_has_a_label`<br>`frontend/e2e/spec003-l4-teacher-path.spec.ts › el panel del estudiante muestra la ruta: historial en orden y resultado del post-diagnóstico` |
| FR-050 | L5 | `tests/integration/test_spec003_l5_map_api.py::test_map_and_api_agree_over_every_node_and_progress_set`<br>`tests/unit/test_architecture_layers.py::test_spec003_router_names_no_path_node` |
| FR-051 | L5 | `tests/unit/domain/test_spec003_l5_path.py::test_catalogue_has_one_root_no_dangling_reference_no_cycle` |
| US7-AS1 | L6 | `tests/unit/domain/test_spec003_l6_feedback.py::test_right_options_only_but_not_all_is_told_so`<br>`tests/integration/test_spec003_l6_feedback.py::test_the_lesson_response_carries_the_text_of_the_key_the_server_answers` |
| US7-AS2 | L6 | `tests/unit/domain/test_spec003_l6_feedback.py::test_a_selection_with_a_wrong_option_is_told_so`<br>`tests/integration/test_spec003_l6_feedback.py::test_the_lesson_response_carries_the_text_of_the_key_the_server_answers` |
| US7-AS3 | L6 | `tests/unit/domain/test_spec003_l6_feedback.py::test_grade_and_tag_of_every_multiple_answer_selection_are_unchanged` |
| US7-AS4 | L6 | `tests/unit/domain/test_spec003_l6_feedback.py::test_an_interaction_with_its_own_message_keeps_it` |
| US8-AS1 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › un paso retenido invita a pensarlo y se revela con su control` |
| US8-AS2 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › la autoexplicación aparece con su paso, no antes` |
| US8-AS3 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › la solución espera a que todos los pasos estén a la vista` |
| US8-AS4 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › mostrar un paso no envía nada al servidor`<br>`frontend/e2e/spec003-l6-worked-example.spec.ts › un paso retenido invita a pensarlo y se revela con su control` |
| US8-AS5 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › básico no retiene ningún paso` |
| US9-AS1 | OL | `tests/integration/test_spec003_ol_shared_route.py::test_spec003_ol_the_olympiad_map_shows_the_colegio_route` |
| US9-AS2 | OL | `tests/integration/test_spec003_ol_shared_route.py::test_spec003_ol_progress_is_shared_both_ways` |
| FR-060 | L6 | `tests/unit/domain/test_spec003_l6_feedback.py::test_right_options_only_but_not_all_is_told_so`<br>`tests/unit/domain/test_spec003_l6_feedback.py::test_no_right_only_selection_gets_the_message_of_a_wrong_answer`<br>`tests/unit/domain/test_spec003_l6_feedback.py::test_every_key_a_multiple_answer_interaction_answers_has_a_text_in_its_node`<br>`tests/unit/domain/test_spec003_l6_feedback.py::test_the_shared_texts_name_no_option`<br>`tests/integration/test_spec003_l6_feedback.py::test_the_lesson_response_carries_the_text_of_the_key_the_server_answers` |
| FR-061 | L6 | `tests/unit/domain/test_spec003_l6_feedback.py::test_a_selection_with_a_wrong_option_is_told_so`<br>`tests/unit/domain/test_spec003_l6_feedback.py::test_every_key_a_multiple_answer_interaction_answers_has_a_text_in_its_node`<br>`tests/unit/domain/test_spec003_l6_feedback.py::test_the_shared_texts_name_no_option`<br>`tests/integration/test_spec003_l6_feedback.py::test_the_lesson_response_carries_the_text_of_the_key_the_server_answers` |
| FR-062 | L6 | `tests/unit/domain/test_spec003_l6_feedback.py::test_grade_and_tag_of_every_multiple_answer_selection_are_unchanged` |
| FR-063 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › básico no retiene ningún paso`<br>`frontend/e2e/spec003-l6-worked-example.spec.ts › intermedio retiene los dos últimos pasos y avanzado los tres últimos` |
| FR-064 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › un paso retenido invita a pensarlo y se revela con su control`<br>`frontend/e2e/spec003-l6-worked-example.spec.ts › la autoexplicación aparece con su paso, no antes`<br>`frontend/e2e/spec003-l6-worked-example.spec.ts › la solución espera a que todos los pasos estén a la vista` |
| FR-065 | L6 | `frontend/e2e/spec003-l6-worked-example.spec.ts › mostrar un paso no envía nada al servidor`<br>`frontend/e2e/spec003-l6-worked-example.spec.ts › un paso retenido invita a pensarlo y se revela con su control` |
| FR-066 | OL | `tests/integration/test_spec003_ol_shared_route.py::test_spec003_ol_the_olympiad_map_shows_the_colegio_route`<br>`tests/integration/test_spec003_ol_shared_route.py::test_spec003_ol_progress_is_shared_both_ways`<br>`tests/integration/test_spec003_ol_shared_route.py::test_spec003_ol_only_a_student_of_the_opened_course_walks_it`<br>`tests/integration/test_spec003_ol_shared_route.py::test_spec003_ol_a_course_without_the_route_has_no_lessons`<br>`tests/integration/test_spec003_ol_shared_route.py::test_spec003_ol_the_teacher_reads_the_same_path` |

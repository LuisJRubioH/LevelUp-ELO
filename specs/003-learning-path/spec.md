# Feature Specification: Learning Path

**Feature Branch**: `003-learning-path` (one branch per delivery once implementation starts)

**Created**: 2026-10-18

**Status**: Approved by the owner, with the recommendations of N1 … N6 (2026-10-18). Written from the as-is survey
(`docs/sdd/learning-path-survey.md`, LuisJRubioH/LevelUp-ELO#13) and the owner's decisions of
2026-10-18 (its § 7). Nothing in deliveries L1 … L5 is implemented.
**Amended 2026-11-12**: delivery L6, from the first QA round with a tester
(`docs/qa/2026-11-ronda-1.md`, its decisions D1 and D2, approved by the owner on 2026-11-12).
**Amended 2026-12-08**: deliveries G1 and G2, the interactive graph — activity A15 «Construye en
la gráfica» and A01 «Manipula y observa» of `Implementacion/CATALOGO_ACTIVIDADES.md`, the piece the
10.° and 11.° routes need (`Implementacion/CATALOGO_ACTIVIDADES_10_11.md` § 3) — from the owner's
decisions of 2026-12-08.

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
- `src/domain/learning/public_content.py` — what a lesson sends to the browser (L2; G1: the
  graph's public fields)
- `src/domain/learning/graph.py` — the interactive graph: families, answer format, grading, load
  check (G1)
- `frontend/src/components/Graph/` — the plane the student moves (G1)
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
| **G1** | The interactive graph in a lesson: the plane, its handles, grading on the server with tolerance and named errors; «Pon el punto», «Ajusta la curva», «Pon la tangente» and the exploration graph | closed |
| **G2** | Three more variants on G1's engine: «Atrapa la cónica», «Ajusta el modelo», «Dibuja la derivada» | closed |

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

### Session 2026-12-08 (owner decisions on the interactive graph, G1 and G2)

- Q: A graph library or a component of our own? → A: a component of our own, drawn in SVG, with
  no new runtime dependency (owner, 2026-12-08). Evaluated and set aside: `mafs` 0.21 (MIT; no
  release since 2025-03; pins KaTeX 0.16 while the app uses 0.18) and `jsxgraph` 1.14 (MIT or
  LGPL-3.0; 75 MB unpacked, far more than six variants need).
- Q: Python? → A: what runs in the browser is TypeScript, because a phone must answer a finger at
  once and Pyodide is too heavy to load on one; Python keeps what it does today — the node module
  holds the item, and the server grades it, now with tolerance.
- Q: Feedback while the student moves the graph? → A: mixed (owner, 2026-12-08): live only when
  the target is already on screen — the data points of «Ajusta la curva» and «Ajusta el modelo»;
  otherwise the student presses «Comprobar» and the server grades.
- Q: How many variants? → A: all six by the end of the work (owner, 2026-12-08), built in order:
  «Pon el punto», «Ajusta la curva», «Pon la tangente» first (G1), then «Atrapa la cónica»,
  «Ajusta el modelo», «Dibuja la derivada» (G2).
- Q: Where may a graph appear? → A: only in the lessons, the eleven-block nodes (owner,
  2026-12-08) — not in the item bank, the League nor the exams, which keep their options.
- N14 … N17 approved by the owner on 2026-12-08, with plan-g1.md; G1 starts.
- G2 carried out the same day on the owner's instruction («empieza a ejecutar por tu cuenta»),
  with plan-g2.md and tasks-g2.md; the owner reviews both with the code in the pull request.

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

### User Story 10 - I answer with the graph, and the lesson names my mistake (Priority: P1) — G1

**Why this priority**: in 10.° and 11.° many answers are a place on the plane or a shape; asked as
text or options, the question gives the answer away or measures something else (catalogue A15).

**Independent Test**: a «Pon el punto» practice item asks for the point (3, −2); the student puts
it at (−2, 3) and the lesson answers the item's named error for swapped coordinates; they move it
to (3, −2), the item is right and counts toward completing the node.

**Acceptance Scenarios**:

1. **US10-AS1** — **Given** a «Pon el punto» item, **When** the student places its points and
   presses «Comprobar», **Then** the server grades them with the item's tolerance and the item
   shows right, or the feedback the server answers.
2. **US10-AS2** — **Given** an item with a named error, **When** the answer matches it, **Then**
   the feedback and the misconception tag stored are that error's.
3. **US10-AS3** — **Given** a node with graph items, **When** its lesson is loaded, **Then** no
   reference answer, grading tolerance or named error is in the response.
4. **US10-AS4** — **Given** a graph item answered, **When** the student reloads the lesson,
   **Then** its handles stand where the stored answer put them, and a right one stays locked as
   right.
5. **US10-AS5** — **Given** a node whose practice holds graph items, **When** every required
   answer is right, **Then** the node completes (FR-030) and no rating moves (FR-001).
6. **US10-AS6** — **Given** a screen 375 px wide, **When** the student answers with touch only, or
   with the keyboard only, **Then** every handle can be reached and moved, and the page does not
   scroll sideways.

### User Story 11 - I fit a curve to points I can see, and the graph tells me while I move it (Priority: P1) — G1

**Why this priority**: modelling a periodic phenomenon is DBA 4 of 10.°, and seeing the fit grow is
the feedback (owner, mixed feedback).

**Independent Test**: an item shows six measurements of a tide and a cosine; while the student
drags the amplitude and period handles, a counter tells how many measurements the curve passes
through; with all six, «Comprobar» confirms it on the server.

**Acceptance Scenarios**:

1. **US11-AS1** — **Given** an «Ajusta la curva» item, **When** the student moves a handle,
   **Then** the curve and the count of the points it passes through change at once, and nothing is
   sent to the server.
2. **US11-AS2** — **Given** a curve that passes through every point, **When** the student presses
   «Comprobar», **Then** the server grades it right, also when its parameters differ from the
   author's but draw the same curve over the view (a wave shifted by one period).
3. **US11-AS3** — **Given** a curve that matches a named error (the period read as the
   frequency), **When** it is sent, **Then** the item answers that error.

### User Story 12 - I draw the tangent and check it (Priority: P1) — G1

**Why this priority**: the slope of the tangent is DBA 5 of 11.° and the meaning of the derivative
the 11.° route builds on.

**Independent Test**: the item shows y = x² and the point (1, 1); the student turns a line through
the point; at slope 2 «Comprobar» says right; at the slope of the secant to (2, 4), the named error
says so.

**Acceptance Scenarios**:

1. **US12-AS1** — **Given** a «Pon la tangente» item, **When** the student turns the line,
   **Then** it stays through the point and nothing says whether it is right until they press
   «Comprobar».
2. **US12-AS2** — **Given** a line whose slope is within the tolerance of the derivative at the
   point, **When** it is sent, **Then** the server grades it right.

### User Story 13 - I play with the graph before I am asked (Priority: P2) — G1

**Why this priority**: «Manipula y observa» (A01) opens the «explorar» zone of many 10.° and 11.°
nodes, and it is the same piece without a question (N15).

**Independent Test**: in the «explorar» zone a wave with a period handle and no question; the
student moves it and watches the wave stretch; nothing reaches the server.

**Acceptance Scenarios**:

1. **US13-AS1** — **Given** an exploration graph, **When** the student moves its handles,
   **Then** the curve responds, and nothing is sent, stored or graded, nor needed to complete the
   node.

### User Story 14 - Conics, models and the derivative (Priority: P2) — G2

**Why this priority**: the conics are DBA 5 of 10.°, models from measurements DBA 7 of 11.°, and
reading f′ from f DBA 5 and 8 of 11.° (`Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md` § 1).

**Independent Test**: one item of each variant, answered right and with its named error.

**Acceptance Scenarios**:

1. **US14-AS1** — **Given** an «Atrapa la cónica» item that names an ellipse by its equation,
   **When** the student moves its centre and semi-axes to match and sends it, **Then** it is
   right; with the two semi-axes swapped, the named error answers.
2. **US14-AS2** — **Given** an «Ajusta el modelo» item with measured data, **When** the student
   moves the model, **Then** a closeness meter computed from the visible points changes at once;
   sent, it is right when the distance the item bounds is not exceeded.
3. **US14-AS3** — **Given** a «Dibuja la derivada» item, **When** the student drags the heights
   of its points to sketch f′ and sends them, **Then** it is right when each height has the sign
   of f′ there and lies within the tolerance; drawing f itself answers the named error.

### Edge Cases

- **A multiple-answer question with one right option** (9 of the 52 abstraction questions): it
  cannot be answered incompletely; a wrong selection is told so (US7-AS2).
- **A multiple-answer question with messages of its own**: it keeps them (US7-AS4).
- **A revealed step after a reload**: like every step of a worked example today, it is not
  remembered; the example starts again from its first step.
- **A graph answer with a handle outside the view, a value too many or text** (a request made by
  hand): refused with 422 like any malformed answer; nothing stored (FR-071).
- **A periodic curve fitted one period off**, or a parabola drawn by other parameters: right if it
  draws the same curve over the view — the server grades the curve, not the numbers (FR-078).
- **A tangent at a point with no derivative, or steeper than the view can show**: the item is
  refused when the catalogue loads (FR-081); no student meets it.
- **A graph item seen from a screen narrower than 375 px or turned sideways**: the plane keeps its
  proportions and shrinks; handles keep their 44 px of touch area (FR-074).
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

**The interactive graph (G1)**

- **FR-070** [CHANGE]: Where a lesson item declares the kind `graph`, the system shall draw a
  coordinate plane with the item's view — the range of each axis, its grid step and its labels,
  multiples of π allowed on the horizontal one — and the item's handles, and shall send as the
  answer only the handles' values: numbers with a point as decimal separator and at most four
  decimals, at most twelve, separated by `;`.
- **FR-071** [CHANGE]: When the server receives a graph answer, the system shall refuse it as
  malformed (FR-003) if it is not in that format, holds a number of values other than the item's
  handles or puts a handle outside the view; otherwise it shall grade it by the property its
  variant names (FR-077 … FR-079, FR-082 … FR-084) with the item's tolerance, store it in that
  format, and count it toward completion like any other answer (FR-030).
- **FR-072** [CHANGE]: Where a graph item declares named errors — each an alternative answer with
  its own feedback key and misconception tag — the system shall answer a wrong answer with the
  first named error it matches, under the same property and tolerance, and any other wrong answer
  with the node's default feedback and the item's default tag.
- **FR-073** [CHANGE]: The system shall keep a graph item's reference answer, grading tolerance and
  named errors on the server: no lesson response shall hold them (FR-020).
- **FR-074** [CHANGE]: The system shall let a handle be moved by touch, mouse and keyboard — an
  arrow key moves the focused handle one grid step — snapped to the item's grid; shall give each
  handle a touch area of at least 44 px and a label that reads its values; and shall fit the plane
  in a screen 375 px wide without horizontal scroll.
- **FR-075** [CHANGE]: When a lesson holding a graph item already answered is loaded, the system
  shall place its handles where the last stored answer put them.
- **FR-076** [CHANGE]: The system shall draw a curve only from a closed list of families —
  linear, quadratic, cubic, sine, cosine, exponential and logarithmic — and the server and the
  browser shall evaluate each family the same way.
- **FR-077** [CHANGE] «Pon el punto»: The system shall grade the item right when each point lies
  within the tolerance of the reference answer's point, in the item's order, or in any order where
  the item says the order does not matter.
- **FR-078** [CHANGE] «Ajusta la curva»: While the student moves a handle, the system shall
  redraw the curve and show how many of the item's data points it passes through, computed in the
  browser from the visible points and the item's display tolerance, sending nothing; it shall
  grade the item right when every data point lies within the grading tolerance of the curve,
  whatever parameters draw it.
- **FR-079** [CHANGE] «Pon la tangente»: The system shall keep the line through the item's point
  while it turns, show no sign of right or wrong before the answer is sent, and grade it right
  when its slope lies within the tolerance of the curve's derivative at the point.
- **FR-080** [CHANGE]: Where a graph declares no question (exploration, N15), the system shall let
  the student move its handles and see the curve respond, and shall send, store and grade nothing.
- **FR-081** [CHANGE]: The system shall reject at catalogue load a graph item whose variant or
  family is not on the list; whose reference answer — one the author declares for every item,
  kept on the server — lies outside its view, off its grid or is not graded right; whose named
  error is graded right or answers a feedback key its node does not define; or, a tangent, whose
  point has no derivative or one steeper than the view can show.

**Three more variants (G2)**

- **FR-082** [CHANGE] «Atrapa la cónica»: The system shall add to the families the circle, the
  parabola, the ellipse and the hyperbola with axes parallel to the coordinate axes; the student
  moves the conic's centre or vertex and its size handles, and the item is right when the centre
  and every size lie within the tolerance of the item's.
- **FR-083** [CHANGE] «Ajusta el modelo»: While the student moves a handle, the system shall show
  the mean distance from the visible data points to the curve, computed in the browser and sending
  nothing; it shall grade the item right when the root-mean-square distance does not exceed the
  item's bound.
- **FR-084** [CHANGE] «Dibuja la derivada»: The system shall show the item's curve and three to
  nine handles at fixed abscissas that move only up and down; the item is right when each height
  has the sign of the derivative at its abscissa — within the tolerance of zero counts as zero —
  and lies within the tolerance of it.

### Key Entities

- **Node**: one lesson of the path — its unlock data, its interactions and which of them are
  required to complete it.
- **Progress**: per student, course and node — viewed or completed; never moves back.
- **Answer**: per interaction, kept in order — right or wrong and its misconception tag; never free
  text.
- **Graph item** (G1): a lesson item of kind `graph` — its variant, view, family and handles are
  public; its reference answer, grading tolerance and named errors stay on the server. Its answer is the
  handles' numbers, never free text.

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
- **SC-006**: 0 graph reference answers, grading tolerances or named errors in any lesson response, checked
  over every graph item of the catalogue.
- **SC-007**: every family evaluated by the server and by the browser agrees to within 10⁻⁹ over a
  fixed set of samples.
- **SC-008**: each variant is answered, right and with a named error, on a screen 375 px wide with
  touch only and with the keyboard only.

## Assumptions

- One course has a path today (`algebra_basica`); the rules are written for any course that gets
  one.
- Lessons never move a rating (FR-001); ratings belong to spec 001.
- The cut-offs that give a student a presentation (`presentation_band`) are provisional and stay
  outside L6: it specifies what a presentation does to a worked example, not who gets which.
- The graph's items are written by the nodes of the 10.° and 11.° routes (content, V2-R11); G1 and
  G2 build and prove the engine with items written for the tests.
- An interaction answer is at most 160 characters (`LessonInteractionRequest`); twelve values of
  FR-070's format fit in it.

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
| N14 | A graph answer is graded by what it draws, not by equal numbers: a wave one period off, or a parabola written another way, is the same curve. | **Approved** (owner, 2026-12-08): grade the property each variant names (FR-077 … FR-079, FR-082 … FR-084); named errors are alternative answers under the same property (FR-072). |
| N15 | «Manipula y observa» (A01) is the same piece with no question, and the 10.° and 11.° plans open many nodes with it. | **Approved** (owner, 2026-12-08): an exploration graph in G1 (FR-080): nothing sent, stored or graded. |
| N16 | AGENTS D5 asks for math through KaTeX, but KaTeX inside an SVG needs `foreignObject`, which Safari on iOS lays out badly. | **Approved** (owner, 2026-12-08): the axis tick labels (−π, π/2, 3) are SVG text; every statement, prompt and feedback stays in `MathText`. |
| N17 | The live count of «Ajusta la curva» needs a tolerance in the browser. | **Approved** (owner, 2026-12-08): a display tolerance, public, apart from the grading tolerance, which stays on the server (FR-073); the server decides (FR-078). |

## Out of Scope *(mandatory)*

- Content authoring — AGENTS V2-R11 … V2-R18 and their tests (owner, decision 7).
- A route of the olympiad's own, or lessons written for a grade: the olympiad courses show
  Colegio's route as it is (OL).
- Ratings and practice item selection — spec 001; persistence mechanics — spec 002; the item
  bank — spec 008.
- Visual design beyond AGENTS D1 … D5.
- The node's default feedback text and the node codes cited in lesson texts (QA round 1, D3 and
  D5): content, under AGENTS V2-R11.
- The graph in the item bank, practice, the League or the exams (owner, 2026-12-08): lessons only.
- Free drawing, rotated conics, three-dimensional and polar planes, and the phone's sensors
  (catalogue A23): not in G1 nor G2.
- The 10.° and 11.° nodes that will use the graph: content (V2-R11).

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
| US10-AS1 | G1 | `tests/integration/test_spec003_g1_graph.py::test_a_graph_answer_is_graded_stored_and_counted`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_a_point_within_tolerance_is_right_in_order_or_in_any_order`<br>`frontend/e2e/spec003-g1-graph.spec.ts › pon el punto: con el dedo, en 375 px, sin desplazar la página` |
| US10-AS2 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_named_errors_answer_in_the_authors_order`<br>`tests/integration/test_spec003_g1_graph.py::test_a_graph_answer_is_graded_stored_and_counted`<br>`frontend/e2e/spec003-g1-graph.spec.ts › el error con nombre llega del servidor` |
| US10-AS3 | G1 | `tests/integration/test_spec003_g1_graph.py::test_no_lesson_response_holds_a_graph_key`<br>`tests/unit/domain/test_spec003_l2_public_content.py::test_a_graph_item_is_projected_without_its_keys` |
| US10-AS4 | G1 | `tests/integration/test_spec003_g1_graph.py::test_a_graph_answer_is_graded_stored_and_counted`<br>`frontend/e2e/spec003-g1-graph.spec.ts › al recargar, los puntos quedan donde estaban` |
| US10-AS5 | G1 | `tests/integration/test_spec003_g1_graph.py::test_a_graph_answer_is_graded_stored_and_counted`<br>`tests/integration/test_spec003_g1_graph.py::test_a_graph_answer_moves_no_rating` |
| US10-AS6 | G1 | `frontend/e2e/spec003-g1-graph.spec.ts › pon el punto: con el dedo, en 375 px, sin desplazar la página`<br>`frontend/e2e/spec003-g1-graph.spec.ts › pon el punto: solo con el teclado` |
| US11-AS1 | G1 | `frontend/e2e/spec003-g1-graph.spec.ts › ajusta la curva: el contador cambia al mover y no envía nada` |
| US11-AS2 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_a_curve_through_every_data_point_is_right_whatever_its_parameters`<br>`frontend/e2e/spec003-g1-graph.spec.ts › ajusta la curva: comprobar con todos los puntos` |
| US11-AS3 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_a_curve_matching_a_named_error_answers_it` |
| US12-AS1 | G1 | `frontend/e2e/spec003-g1-graph.spec.ts › pon la tangente: la recta gira por el punto y nada dice si está bien antes de comprobar` |
| US12-AS2 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_a_slope_within_tolerance_of_the_derivative_is_right`<br>`frontend/e2e/spec003-g1-graph.spec.ts › pon la tangente: la recta gira por el punto y nada dice si está bien antes de comprobar` |
| US13-AS1 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_an_explore_graph_registers_no_interaction`<br>`frontend/e2e/spec003-g1-graph.spec.ts › explorar: mover no envía nada ni cuenta para completar` |
| FR-070 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_an_answer_outside_the_format_the_count_or_the_view_is_refused`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_an_answer_is_stored_in_its_normal_form`<br>`frontend/e2e/spec003-g1-graph.spec.ts › pon el punto: con el dedo, en 375 px, sin desplazar la página` |
| FR-071 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_an_answer_outside_the_format_the_count_or_the_view_is_refused`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_an_answer_outside_a_parameter_or_slope_range_is_refused`<br>`tests/integration/test_spec003_g1_graph.py::test_a_malformed_graph_answer_is_refused_and_stores_nothing`<br>`tests/integration/test_spec003_g1_graph.py::test_a_graph_answer_is_graded_stored_and_counted` |
| FR-072 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_named_errors_answer_in_the_authors_order`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_a_wrong_answer_without_a_named_error_gets_the_default`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_a_curve_matching_a_named_error_answers_it`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_the_secant_slope_answers_its_named_error` |
| FR-073 | G1 | `tests/unit/domain/test_spec003_l2_public_content.py::test_a_graph_item_is_projected_without_its_keys`<br>`tests/integration/test_spec003_g1_graph.py::test_no_lesson_response_holds_a_graph_key` |
| FR-074 | G1 | `frontend/e2e/spec003-g1-graph.spec.ts › pon el punto: con el dedo, en 375 px, sin desplazar la página`<br>`frontend/e2e/spec003-g1-graph.spec.ts › pon el punto: solo con el teclado`<br>`frontend/e2e/spec003-g1-graph.spec.ts › pon la tangente: la recta gira por el punto y nada dice si está bien antes de comprobar` |
| FR-075 | G1 | `frontend/e2e/spec003-g1-graph.spec.ts › al recargar, los puntos quedan donde estaban`<br>`tests/integration/test_spec003_g1_graph.py::test_a_graph_answer_is_graded_stored_and_counted` |
| FR-076 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_every_family_matches_the_fixture`<br>`frontend/e2e/spec003-g1-graph.spec.ts › las familias dibujan lo mismo que calcula el servidor` |
| FR-077 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_a_point_within_tolerance_is_right_in_order_or_in_any_order`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_a_right_answer_answers_correct_with_no_tag` |
| FR-078 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_a_curve_through_every_data_point_is_right_whatever_its_parameters`<br>`frontend/e2e/spec003-g1-graph.spec.ts › ajusta la curva: el contador cambia al mover y no envía nada`<br>`frontend/e2e/spec003-g1-graph.spec.ts › ajusta la curva: comprobar con todos los puntos` |
| FR-079 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_a_slope_within_tolerance_of_the_derivative_is_right`<br>`frontend/e2e/spec003-g1-graph.spec.ts › pon la tangente: la recta gira por el punto y nada dice si está bien antes de comprobar` |
| FR-080 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_an_explore_graph_registers_no_interaction`<br>`frontend/e2e/spec003-g1-graph.spec.ts › explorar: mover no envía nada ni cuenta para completar` |
| FR-081 | G1 | `tests/unit/domain/test_spec003_g1_graph.py::test_the_load_check_refuses_each_bad_item`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_the_load_check_accepts_the_test_items`<br>`tests/unit/domain/test_spec003_g1_graph.py::test_a_bad_graph_item_stops_the_catalogue` |
| US14-AS1 | G2 | `tests/integration/test_spec003_g2_graph.py::test_each_g2_variant_is_graded_on_the_server`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_a_conic_with_centre_and_sizes_within_tolerance_is_right`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_a_conic_matching_a_named_error_answers_it`<br>`frontend/e2e/spec003-g2-graph.spec.ts › atrapa la cónica: con el dedo, el centro y los semiejes; lo dibujado cumple la ecuación`<br>`frontend/e2e/spec003-g2-graph.spec.ts › atrapa la cónica: solo con el teclado, y los semiejes cambiados dan el error con nombre` |
| US14-AS2 | G2 | `tests/integration/test_spec003_g2_graph.py::test_each_g2_variant_is_graded_on_the_server`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_a_model_within_the_rms_bound_is_right`<br>`frontend/e2e/spec003-g2-graph.spec.ts › ajusta el modelo: la distancia media cambia al mover y no envía nada` |
| US14-AS3 | G2 | `tests/integration/test_spec003_g2_graph.py::test_each_g2_variant_is_graded_on_the_server`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_a_derivative_sketch_within_tolerance_and_with_its_signs_is_right`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_drawing_f_itself_answers_its_named_error`<br>`frontend/e2e/spec003-g2-graph.spec.ts › dibuja la derivada: dibujar f da el error con nombre; las alturas de f′, bien` |
| FR-082 | G2 | `tests/unit/domain/test_spec003_g2_graph.py::test_a_conic_with_centre_and_sizes_within_tolerance_is_right`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_a_conic_with_no_size_a_missing_value_or_outside_the_view_is_refused`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_a_parabola_with_p_zero_is_refused`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_the_conic_residual_matches_the_fixture_and_is_zero_on_the_curve`<br>`tests/integration/test_spec003_g2_graph.py::test_a_conic_without_size_is_refused`<br>`frontend/e2e/spec003-g2-graph.spec.ts › la parábola: el vértice y el foco, que nunca cae en el vértice`<br>`frontend/e2e/spec003-g2-graph.spec.ts › las cónicas del navegador dan los mismos valores que el servidor` |
| FR-083 | G2 | `tests/unit/domain/test_spec003_g2_graph.py::test_a_model_within_the_rms_bound_is_right`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_a_model_matching_a_named_error_answers_it`<br>`frontend/e2e/spec003-g2-graph.spec.ts › ajusta el modelo: la distancia media cambia al mover y no envía nada` |
| FR-084 | G2 | `tests/unit/domain/test_spec003_g2_graph.py::test_a_derivative_sketch_within_tolerance_and_with_its_signs_is_right`<br>`tests/unit/domain/test_spec003_g2_graph.py::test_the_sign_is_required_where_the_derivative_is_not_near_zero`<br>`frontend/e2e/spec003-g2-graph.spec.ts › dibuja la derivada: dibujar f da el error con nombre; las alturas de f′, bien` |

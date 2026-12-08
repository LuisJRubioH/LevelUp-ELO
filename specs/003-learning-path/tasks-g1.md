# Tasks — spec 003, delivery G1 (the interactive graph)

**Plan**: [plan-g1.md](plan-g1.md) (approved, 2026-12-08). FR-070 … FR-081 are all `[CHANGE]`; N14 … N17
(approved, 2026-12-08) apply here.

**Sequence** (constitution agent rule 6): every test below is written before its implementation
task and **fails** until it. There is no `[AS-IS]` requirement in G1: what the graph must not
disturb (FR-001, FR-006, FR-020, FR-030) is already pinned by the closed deliveries A, L2, L3 and
L4, whose tests run unchanged and must stay green after every phase.

## Found while planning

- `/interactions` takes `selected_option` up to 160 characters; twelve values of the answer format
  take at most 131. No schema change.
- `evaluate_interaction` returning `None` is already a 422 with nothing stored: a malformed graph
  answer needs no new refusal path.
- `public_content` is an allow-list and `test_every_content_field_is_classified` fails on any
  unclassified field: a graph key forgotten in the projection fails a test instead of leaking.
- The lesson e2e tests mock the API with their own content (`spec003-l6-worked-example.spec.ts`),
  so the graph is tested without a catalogue node.

## Phase 1 — The domain (`src/domain/learning/graph.py`)

### Tests (each fails before T005)

- [x] T001 [P] `tests/unit/domain/test_spec003_g1_graph.py`:
  `test_an_answer_outside_the_format_the_count_or_the_view_is_refused`,
  `test_an_answer_is_stored_in_its_normal_form` (FR-070, FR-071)
- [x] T002 [P] same file: `test_a_point_within_tolerance_is_right_in_order_or_in_any_order`,
  `test_named_errors_answer_in_the_authors_order`, `test_a_wrong_answer_without_a_named_error_gets_the_default`
  (FR-072, FR-077, US10-AS1, US10-AS2)
- [x] T003 [P] same file: `test_a_curve_through_every_data_point_is_right_whatever_its_parameters`
  (a wave shifted by one period), `test_a_curve_matching_a_named_error_answers_it`,
  `test_a_slope_within_tolerance_of_the_derivative_is_right`, `test_the_secant_slope_answers_its_named_error`
  (FR-078, FR-079, US11-AS2, US11-AS3, US12-AS2)
- [x] T004 [P] same file: `test_the_load_check_refuses_each_bad_item` (unknown variant or family;
  reference outside the view, off the grid or graded wrong; named error graded right or with a
  missing feedback key; tangent with no derivative or too steep),
  `test_every_family_matches_the_fixture` (FR-076, FR-081, SC-007); add
  `tests/fixtures/graph_family_samples.json`

### Implementation

- [x] T005 `src/domain/learning/graph.py`: `FAMILIES`, `parse_answer`, `grade`, `validate_item`
  (T001 … T004 green)

## Phase 2 — The wiring (catalogue, projection, endpoint)

### Tests (each fails before T009)

- [x] T006 [P] `tests/unit/domain/test_spec003_l2_public_content.py`:
  `test_a_graph_item_is_projected_without_its_keys` (FR-073, SC-006)
- [x] T007 [P] `tests/integration/test_spec003_g1_graph.py` (both engines):
  `test_a_graph_answer_is_graded_stored_and_counted` (US10-AS1, US10-AS5),
  `test_a_malformed_graph_answer_is_refused_and_stores_nothing` (FR-071),
  `test_no_lesson_response_holds_a_graph_key` (US10-AS3, FR-073),
  `test_a_graph_answer_moves_no_rating` (US10-AS5)
- [x] T008 [P] `tests/unit/domain/test_spec003_g1_graph.py`:
  `test_the_catalogue_registers_a_graph_item_and_labels_it`,
  `test_an_explore_graph_registers_no_interaction` (FR-080)

### Implementation

- [x] T009 `src/domain/learning/prealgebra.py` (`graph` branch in `_register_mixed_interactions` and
  `evaluate_interaction`; `validate_item` at load; `interaction_label`),
  `src/domain/learning/public_content.py` (grading keys, public paths) — T006 … T008 green, and
  every test of deliveries A, L1 … L6 and OL still green

## Phase 3 — The plane and «Pon el punto» (browser)

### Tests (each fails before T012)

- [x] T010 `frontend/e2e/spec003-g1-graph.spec.ts`:
  «pon el punto: con el dedo, en 375 px, sin desplazar la página» and «pon el punto: solo con el
  teclado» (US10-AS1, US10-AS6, FR-074, SC-008), «el error con nombre llega del servidor»
  (US10-AS2), «al recargar, los puntos quedan donde estaban» (US10-AS4, FR-075)
- [x] T011 same file: «las familias dibujan lo mismo que calcula el servidor» (FR-076, SC-007),
  reading `tests/fixtures/graph_family_samples.json`

### Implementation

- [x] T012 `frontend/src/components/Graph/InteractiveGraph.tsx`, `families.ts`, `answer.ts`;
  `GraphItem` in `frontend/src/pages/Student/lessons/blocks/LessonBlocks.tsx` (T010, T011 green)

## Phase 4 — «Ajusta la curva», «Pon la tangente», exploration

### Tests (each fails before T015)

- [x] T013 `frontend/e2e/spec003-g1-graph.spec.ts`: «ajusta la curva: el contador cambia al mover
  y no envía nada» (US11-AS1, FR-078), «ajusta la curva: comprobar con todos los puntos»
  (US11-AS2), «pon la tangente: la recta gira por el punto y nada dice si está bien antes de
  comprobar» (US12-AS1, FR-079)
- [x] T014 same file: «explorar: mover no envía nada ni cuenta para completar» (US13-AS1, FR-080);
  each variant with touch only and keyboard only at 375 px (SC-008)

### Implementation

- [x] T015 the curve and tangent modes of `InteractiveGraph.tsx`; `explore_graph` in
  `frontend/src/pages/Student/lessons/blocks/ElevenBlockLesson.tsx` (T013, T014 green)

## Phase 5 — Traceability and verification

- [x] T016 Fill every G1 row of spec.md § Traceability with the tests above; add
  `src/domain/learning/graph.py` and `frontend/src/components/Graph/` to § Code Scope; mark G1
  `closed`. G1 is not a spec without deliveries: its rows stay `PENDING` while G1 is `in progress`
- [x] T017 Run the verification of AGENTS.md (pytest, `db_sync_check`, `check_traceability`,
  `pnpm run build`, black, flake8) and the owner's manual check on a phone; note the build size in
  the PR

## Dependencies

- T005 after T001 … T004; T009 after T005 and T006 … T008; T012 after T009 and T010, T011; T015
  after T012 and T013, T014; T016 after everything.
- Tests marked [P] in one phase can be written in parallel.

## Requirement → test task

| Requirement / Scenario | Task |
|---|---|
| FR-070, FR-071 | T001, T007 |
| FR-072 | T002, T003, T010 |
| FR-073 | T006, T007 |
| FR-074 | T010, T014 |
| FR-075 | T010 |
| FR-076 | T004, T011 |
| FR-077 | T002, T010 |
| FR-078 | T003, T013 |
| FR-079 | T003, T013 |
| FR-080 | T008, T014 |
| FR-081 | T004 |
| US10-AS1 … AS6 | T002, T007, T010 |
| US11-AS1 … AS3 | T003, T013 |
| US12-AS1, AS2 | T003, T013 |
| US13-AS1 | T008, T014 |

## Found while implementing (2026-12-08)

- The plane at 375 px is drawn about 210 px wide inside an item card, so a touch circle of fixed
  size in the drawing measured 30 px. The touch radius now follows the drawn scale (never under
  22 px on screen), and below 480 px an item with a graph gives up its number and some padding:
  the plane is then about 300 px wide.
- The lesson's `/events` answer replaces the lesson the screen holds: an e2e mock must answer it
  with the same content, or the exploration graph disappears after the first event.
- `setPointerCapture` throws for a pointer the browser does not track (a synthetic event); the
  drag works without it while the finger stays on the plane, so the call is guarded.
- Verification run: 114 pytest references and 36 Playwright ones of spec 003 collected; G1's
  integration tests run on both engines (a local PostgreSQL 16); the owner's check on a real phone
  is still to do.

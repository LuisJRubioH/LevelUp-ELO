# Tasks — spec 003, delivery G2 (conics, models and the derivative)

**Plan**: [plan-g2.md](plan-g2.md) (written and carried out on the owner's instruction of
2026-12-08, «empieza a ejecutar por tu cuenta»; reviewed with the code in the pull request).
FR-082 … FR-084 are all `[CHANGE]`; N14 … N17 (approved, 2026-12-08) apply as in G1.

**Sequence**: G2 changes none of G1's rules — the same item kind, answer string, endpoint,
projection, load check and record — so G1's tests run unchanged and must stay green after every
phase. There is no `[AS-IS]` requirement in G2.

**Deviation from the order (recorded, constitution agent rule 6):** the domain half of Phase 1
(`graph.py`, T005) was written in the same sitting as its tests T001 … T004, before running them,
not after watching them fail; two expectations in those tests were wrong and were corrected
against hand computation (the model's RMS for `2.1;0.5` is 0,38, not under the bound; a
derivative height within the tolerance of zero needs no sign). The browser half (Phases 3–4)
kept the order: its e2e tests were written against a component that did not draw the three
variants and failed until T012.

## Phase 1 — The domain (`src/domain/learning/graph.py`)

### Tests

- [x] T001 [P] `tests/unit/domain/test_spec003_g2_graph.py`:
  `test_a_conic_with_centre_and_sizes_within_tolerance_is_right`,
  `test_a_conic_matching_a_named_error_answers_it`,
  `test_a_conic_with_no_size_a_missing_value_or_outside_the_view_is_refused`,
  `test_a_parabola_with_p_zero_is_refused` (FR-082, US14-AS1)
- [x] T002 [P] same file: `test_a_model_within_the_rms_bound_is_right`,
  `test_a_model_matching_a_named_error_answers_it` (FR-083, US14-AS2)
- [x] T003 [P] same file: `test_a_derivative_sketch_within_tolerance_and_with_its_signs_is_right`,
  `test_the_sign_is_required_where_the_derivative_is_not_near_zero`,
  `test_drawing_f_itself_answers_its_named_error` (FR-084, US14-AS3)
- [x] T004 [P] same file: `test_the_load_check_refuses_each_bad_g2_item`,
  `test_the_load_check_accepts_the_g2_test_items` (FR-081 for the new variants),
  `test_the_conic_residual_matches_the_fixture_and_is_zero_on_the_curve` (SC-007); the
  fixture's `conics` key

### Implementation

- [x] T005 `graph.py`: `CONICS`, `conic_residual`, the three variants in `VARIANTS`, `_bounds`,
  `parse_answer`, `is_right`, `matches_error`, `validate_item` (T001 … T004 green)

## Phase 2 — The wiring

### Tests

- [x] T006 `tests/integration/test_spec003_g2_graph.py` (both engines):
  `test_each_g2_variant_is_graded_on_the_server` (US14-AS1 … AS3),
  `test_a_conic_without_size_is_refused` (FR-082), `test_no_lesson_response_holds_a_g2_key`
  (FR-073 for the new keys); G2 items in `tests/graph_items.py`

### Implementation

- [x] T007 `public_content.py`: `.graph.conic`, `.graph.orientation`, `.graph.p_step`,
  `.graph.xs` (T006 green). No change to `prealgebra.py`: G1's `graph` branch serves the three.

## Phase 3 — The browser

### Tests (each failed before T012)

- [x] T008 `frontend/e2e/spec003-g2-graph.spec.ts`: «atrapa la cónica: con el dedo, el centro y
  los semiejes; lo dibujado cumple la ecuación» (US14-AS1, FR-082, SC-007), «atrapa la cónica:
  solo con el teclado, y los semiejes cambiados dan el error con nombre» (US14-AS1),
  «la parábola: el vértice y el foco, que nunca cae en el vértice» (FR-082)
- [x] T009 same file: «ajusta el modelo: la distancia media cambia al mover y no envía nada»
  (US14-AS2, FR-083)
- [x] T010 same file: «dibuja la derivada: dibujar f da el error con nombre; las alturas de f′,
  bien» (US14-AS3, FR-084)
- [x] T011 same file: «las cónicas del navegador dan los mismos valores que el servidor»
  (SC-007), reading the fixture's `conics`

### Implementation

- [x] T012 `families.ts` (`conicResidual`, `conicPoints`), `plane.ts` (`initialValues`),
  `InteractiveGraph.tsx` (conic outline, hyperbola guide, centre and size handles; model meter;
  derivative sketch), `graph.css`; `GraphField` in `LessonBlocks.tsx` (T008 … T011 green)

## Phase 4 — Traceability and verification

- [x] T013 Fill the G2 rows of spec.md § Traceability; mark G2 `closed`; V2-R19 in AGENTS.md
- [x] T014 Verification of AGENTS.md (pytest on SQLite and PostgreSQL, `db_sync_check`,
  `check_traceability`, `pnpm run build`, eslint, black, flake8); the owner's phone check of the
  three variants is pending, as G1's

## Requirement → test task

| Requirement / Scenario | Task |
|---|---|
| FR-082 | T001, T004, T006, T008, T011 |
| FR-083 | T002, T006, T009 |
| FR-084 | T003, T006, T010 |
| US14-AS1 | T001, T006, T008 |
| US14-AS2 | T002, T006, T009 |
| US14-AS3 | T003, T006, T010 |

## Found while implementing (2026-12-08)

- **A drag fires moves faster than React re-renders.** Each move computed its answer from the
  render's values, so a later move could undo an earlier one. The graph now computes each move from
  the values it last emitted (`latest` in `InteractiveGraph.tsx`); G1's variants gain it too.
- **The e2e drags measured a plane still scrolling.** Feedback appearing scrolls the page
  smoothly; a drag measured mid-scroll landed short. `touchDrag` (`frontend/e2e/helpers/graph.ts`,
  now shared by G1 and G2) waits until the plane holds still.
- **Where a conic starts.** At the origin it would give away every answer centred there; like the
  points, the centre starts one step in from the lower-left corner, each size one grid step, a
  parabola's p one grid step of its axis rounded to `p_step`.
- **What unlocks «Comprobar».** Points: every point moved (G1). A conic or a sketch of f′: any
  handle moved, since a derivative's answer may keep a height at zero where the sketch starts.
- **A parabola's focus never sits on the vertex.** p = 0 is refused by the server; the handle
  jumps over it, by keyboard and by finger.

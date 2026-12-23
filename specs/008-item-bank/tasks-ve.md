# Tasks — spec 008, delivery VE (a short step does not hold a student back)

## Phase 1 — Tests first

- [x] T001 [FR-128, US27-AS1] `tests/unit/domain/test_spec008_rm_ruta.py`:
  `test_spec008_ve_best_run_counts_consecutive_answers`,
  `test_spec008_ve_a_run_completes_a_step_the_share_has_not`.
- [x] T002 [FR-128, US27-AS1] `tests/integration/test_spec008_rm_ruta_api.py`:
  `test_spec008_ve_four_right_in_a_row_complete_a_step` (fails on the unchanged code).
- [x] T003 [FR-129, US27-AS2] `tests/integration/test_spec008_rm_ruta_api.py`:
  `test_spec008_ve_a_step_does_not_serve_its_last_answers_again` (fails on the unchanged code).

## Phase 2 — Implementation

- [x] T004 `best_run`, `DONE_RUN` and `runs` in `route_steps` (`src/domain/bank/ruta_10_11.py`).
- [x] T005 `get_subtopic_answer_sequence` on both repositories and the interface, `@_read_only`,
  listed in `tests/integration/test_spec002_d2_connections.py`.
- [x] T006 `_course_route` passes the runs (`api/routers/student.py`).
- [x] T007 `_rotate_step_items` on the fallback of `get_next_question`
  (`src/application/services/student_service.py`).

## Phase 3 — Close

- [x] T008 Traceability rows; delivery VE closed; decision VE1; `docs/ruta-de-aprendizaje.md`.

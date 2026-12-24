# Tasks — spec 008, delivery PD (the teacher sees the steps of the route)

## Phase 1 — Tests first

- [x] T001 [FR-131, US29-AS1] `tests/integration/test_spec008_pd_teacher_route.py`:
  `test_spec008_pd_the_teacher_reads_a_students_steps` (404 on the unchanged code).
- [x] T002 [FR-132, US29-AS2] `tests/integration/test_spec008_pd_teacher_route.py`:
  `test_spec008_pd_the_teacher_reads_a_groups_steps`,
  `test_spec008_pd_an_empty_group_still_names_its_steps` (404 on the unchanged code).
- [x] T003 [FR-133, US29-AS3] `tests/unit/test_spec008_pd_rule_text.py`:
  `test_spec008_pd_the_step_sheet_states_both_rules` (fails on the unchanged text).
- [x] T004 [FR-131, US29-AS1] `frontend/e2e/spec008-pd-teacher-route.spec.ts`.

## Phase 2 — Implementation

- [x] T005 `student_route` and `group_route` in `api/routers/teacher.py`; their responses in
  `api/schemas/teacher.py`.
- [x] T006 `studentRoute`, `groupRoute` and their types in `frontend/src/api/teacher.ts`.
- [x] T007 `StudentRouteSection` (`Dashboard.tsx`), `GroupRouteSection` (`Groups.tsx`), styles in
  `TeacherConsole.css`.
- [x] T008 `courseMap.route.doneRule` in `es.ts` and `en.ts`.

## Phase 3 — Close

- [x] T009 Traceability rows; delivery PD closed; decision PD1; `docs/ruta-de-aprendizaje.md`.

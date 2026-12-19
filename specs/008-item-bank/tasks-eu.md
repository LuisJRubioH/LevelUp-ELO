# Tasks — spec 008, delivery EU (a scene per unit that opens as the student walks)

## Phase 1 — Tests first

- [x] T001 [FR-117, US24-AS2] `tests/unit/domain/test_spec008_rm_ruta.py`: RM's states now lock;
  `test_spec008_eu_each_unit_opens_on_its_own_and_done_steps_stay_done`.
- [x] T002 [FR-117, FR-118, US24-AS3] `tests/integration/test_spec008_rm_ruta_api.py`: the map
  carries the lock; `test_spec008_eu_a_locked_step_is_refused`.
- [x] T003 [FR-119, FR-120, US24-AS1] `frontend/e2e/route-map.spec.ts`: the banner opens the scene.

## Phase 2 — Implementation

- [x] T004 `route_steps` locks within each unit (`src/domain/bank/ruta_10_11.py`).
- [x] T005 `_refuse_locked_step` in next-question and both lesson endpoints (`api/routers/student.py`).
- [x] T006 `UnitScene.tsx`, `sceneImages.ts`, the banner and the locked node in `RouteMap.tsx`.
- [x] T007 The 11 pilot drawings of encargo 15 as WebP in `frontend/public/leccion/escenas-10-11/`.

## Phase 3 — Close

- [x] T008 Traceability rows; delivery EU closed; `docs/ruta-de-aprendizaje.md`.

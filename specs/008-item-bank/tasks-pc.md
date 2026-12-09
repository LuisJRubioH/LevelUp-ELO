# Tasks — spec 008, delivery PC (the 11.° course «Precálculo y cálculo»)

## Phase 1 — Tests first

- [x] T001 [FR-071] The course-count (57) and course-row pins of delivery C name the new course;
  they fail on the unchanged catalogue.
- [x] T002 [FR-072, US12-AS1, US12-AS2] `tests/unit/scripts/test_spec008_pc_bank.py`: copies with
  the assigned topic, the planner's decisions, new questions and their ids, what is refused, a
  doubt waiting, a published id staying, the script writing and checking.
- [x] T003 [FR-073] Every item on the 11.° map; the validator's check
  (`tests/unit/scripts/test_validate_bank.py::test_spec008_pc_the_validator_checks_the_11_map`).
- [x] T004 [FR-074] The report reads the five topics.

## Phase 2 — Implementation

- [x] T005 `PRECALCULO_TOPICS` and `map_problem(…, course)` in `src/domain/bank/mapa_10_11.py`;
  `validate_maps_10_11` in the validator.
- [x] T006 `src/domain/bank/precalculo.py`; `scripts/build_precalculo_bank.py`.
- [x] T007 The 30 new keys reviewed; the bank generated; manifest updated by
  `update_id_manifest.py`.
- [x] T008 Catalogue entry; `pensamiento.py`; CI runs `--check` and the test file.

## Phase 3 — Close

- [x] T009 Traceability rows filled; delivery PC closed; AGENTS.md § Item bank; MALLAS § 6.
- [x] T010 Full verification: pytest, `validate_bank.py`, the four generators' `--check`,
  `update_id_manifest.py --against` the base, `db_sync_check.py`, `check_traceability.py`.

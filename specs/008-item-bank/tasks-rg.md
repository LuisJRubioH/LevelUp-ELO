# Tasks — spec 008, delivery RG (the 10.° course regrouped)

## Phase 1 — Tests first

- [x] T001 [FR-070] The validator checks `trigonometria` against the 10.° map: 104 errors on the
  unchanged bank (`scripts/validate_bank.py::validate_map_10`).
- [x] T002 [FR-066, FR-067, FR-068] `tests/unit/domain/test_spec008_rg_regroup.py`: the record's
  checks, the manifest applying it once, only a recorded change passing `--against`.
- [x] T003 [FR-069, US11-AS2] `tests/integration/test_spec008_rg_split.py` (both engines) and the
  planner's unit test.
- [x] T004 [US11-AS1, FR-070] The committed bank, record and manifest agree; the course's name; the
  report's reading of the new topics.

## Phase 2 — Implementation

- [x] T005 `src/domain/bank/mapa_10_11.py`; rules in `src/domain/bank/rules.py`;
  `update_id_manifest.py` reads the record.
- [x] T006 The bank: topics and subtopics from the reviewed assignment; olympiad banks regenerated;
  `items/topic_regroups.json` written; manifest updated by the script.
- [x] T007 `plan_topic_split`, `split_topic_ratings` on both engines, the repair script.
- [x] T008 Catalogue name; `pensamiento.py`; the course-row pin of delivery C.

## Phase 3 — Close

- [x] T009 Traceability rows filled; delivery RG closed; AGENTS.md § Item bank.
- [x] T010 Full verification: pytest (both engines for the touched integration tests),
  `validate_bank.py`, the three generators' `--check`, `update_id_manifest.py --against` the base,
  `db_sync_check.py`, `check_traceability.py`.

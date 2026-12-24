# Tasks — spec 008, delivery DE (the entry diagnostic of 10.° and 11.°)

## Phase 1 — Tests first

- [x] T001 [FR-139 … FR-142, US31-AS1] `tests/unit/scripts/test_spec008_de_diagnostico.py`
  (fails before the change).
- [x] T002 The map tests of Trigonometría and Precálculo pass the item's reserved mark; the
  olympiads' copy test counts the unreserved new questions.

## Phase 2 — Code and data

- [x] T003 `ENTRY_TOPICS` and `map_problem(..., reserved)` in `src/domain/bank/mapa_10_11.py`;
  `reserved` in `src/domain/bank/nuevos_10_11.py`; the validator passes it.
- [x] T004 `items/source/mapa_10_11/nuevos/diagnostico_entrada_01.json`, as the owner approved it.
- [x] T005 Regenerate the Trigonometría, Precálculo, Semillero and olympiad banks; update the id
  manifest.

## Phase 3 — Close

- [x] T006 Traceability rows; delivery DE closed; decision DE1.

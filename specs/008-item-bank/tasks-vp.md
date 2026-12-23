# Tasks — spec 008, delivery VP (every step has enough questions to practise)

## Phase 1 — Tests first

- [x] T001 [FR-130, US28-AS1] `tests/unit/domain/test_spec008_rm_ruta.py`:
  `test_spec008_vp_every_subtopic_step_holds_eight_live_questions` (fails on the banks before the
  batch).

## Phase 2 — Data

- [x] T002 `items/source/mapa_10_11/nuevos/pasos_cortos_trig_01.json` and
  `pasos_cortos_pc_01.json`, as the owner approved them (one statement reworded, VP1).
- [x] T003 Regenerate the Trigonometría, Precálculo, Semillero and olympiad banks; update the id
  manifest.
- [x] T004 Counts of `tests/unit/scripts/test_spec008_tg_bank.py` (oblique triangles 31, conics
  80, new 10.° questions 252).

## Phase 3 — Close

- [x] T005 Traceability rows; delivery VP closed; decision VP1.

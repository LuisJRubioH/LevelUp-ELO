# Tasks — spec 008, delivery O11 (Olimpiada 11.° takes reals and functions)

## Phase 1 — Tests first

- [x] T001 [FR-075] The table pin names `precalculo_calculo` for 11.° and `OLYMPIAD_TOPICS`;
  `copied_items` keeps only the lent topics (`tests/unit/domain/test_spec008_o_olympiad.py`).
- [x] T002 [FR-075, US13-AS1] The committed `olimpiada_11` holds the 55 copies and nothing of
  limits or derivatives; the bank-composition test applies the lent topics
  (`tests/unit/scripts/test_build_olympiad_bank.py`).

## Phase 2 — Implementation

- [x] T003 `OLYMPIAD_COLEGIO`, `OLYMPIAD_TOPICS`, `copied_items` in `src/domain/bank/olympiad.py`;
  the generator applies them.
- [x] T004 Olympiad banks regenerated; manifest updated by `update_id_manifest.py`.

## Phase 3 — Close

- [x] T005 Traceability rows; delivery O11 closed; AGENTS.md § Item bank; MALLAS § 6.
- [x] T006 Verification: pytest, `validate_bank.py`, the generators' `--check`,
  `update_id_manifest.py --against` the base, `check_traceability.py`.

# Tasks — spec 008, delivery O (the olympiad courses)

**Plan**: [plan-o.md](plan-o.md). FR-037 … FR-039 are `[CHANGE]`; the A, C, L and R pins stay green.

## Phase 1 — Tests first (each fails on the code before it)

- [x] T001 [FR-037, FR-038, FR-039] `tests/unit/domain/test_spec008_o_olympiad.py`: the catalogue
  entry, the catalogue by grade, the MEN groups, a copy, reserved and retired sources, own items, a
  published id kept.
- [x] T002 [US7-AS1, US7-AS3, FR-038, FR-039] `tests/unit/scripts/test_build_olympiad_bank.py`:
  `--check` on the committed banks and on one edited by hand; each bank is its sources copied.
- [x] T003 [US7-AS1, US7-AS2, FR-037] `tests/integration/test_spec008_o_olympiad.py` (both engines):
  the sync creates the six courses; grade 8 lists and practises «Olimpiada 8.°», grade 9 does not
  list it; an answer moves the olympiad rating only.
- [x] T004 Spec 001 FR-028k's catalogue tests accept `olimpiada_g` beside `*_semillero_g` (its text
  amended).

## Phase 2 — Implementation

- [x] T005 `src/domain/bank/olympiad.py`.
- [x] T006 `src/domain/bank/catalogue.py`: `semillero_grade` and the semillero entry read
  `olimpiada_<g>`; the validator's message names it.
- [x] T007 `scripts/build_olympiad_bank.py`; the six banks generated; `update_id_manifest.py`.
- [x] T008 `.github/workflows/ci.yml`: the `--check` step and the new tests in the bank job.

## Phase 3 — Close O

- [x] T009 Traceability: US7-AS1 … AS3 and FR-037 … FR-039 filled; O `closed`; `AGENTS.md`.
  Checks: the suite on both engines, `validate_bank.py`, both generators' `--check`,
  `check_traceability.py`, black (CI's version) and flake8.

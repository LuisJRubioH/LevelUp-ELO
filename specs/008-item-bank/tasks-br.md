# Tasks — spec 008, delivery BR (drafts for the committee)

**Plan**: [plan-br.md](plan-br.md). FR-056 … FR-059 are `[CHANGE]`; the IM pins stay green.

## Phase 1 — Tests first (each fails on the code before it)

- [x] T001 [US9-AS1, FR-056 … FR-058] `tests/unit/scripts/test_spec008_br_drafts.py`: a draft in
  the import format; each distractor a named error; the same source, the same draft; what is not
  drafted; Unicode statements to LaTeX; a difficulty off the scale; the script's files and counts;
  the committed drafts whole and waiting for review.
- [x] T002 [US9-AS2, FR-059] same file: the import refuses a draft, whatever the mark's value.

## Phase 2 — Implementation

- [x] T003 `scripts/draft_olympiad_items.py`.
- [x] T004 `src/domain/bank/item_import.py`: the refusal of `borrador`.
- [x] T005 `items/drafts/olimpiada_8/`: the drafts, written by the script.

## Phase 3 — Close BR

- [x] T006 spec.md: Code Scope, Deliveries (BR closed), Clarifications, User Story 9, edge cases,
  FR-056 … FR-059, Key Entities, Out of Scope, Traceability rows.
- [x] T007 `docs/preguntas-ineditas.md` § Borradores; `AGENTS.md` § Item bank.
- [x] T008 Verification: the full suite, `check_traceability.py`, `validate_bank.py`, both bank
  generators' `--check`, black, flake8.

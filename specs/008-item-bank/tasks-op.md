# Tasks — spec 008, delivery OP (the olympiad's own practice questions)

## Phase 1 — Tests first

- [x] T001 [FR-079, FR-080, FR-081, US15-AS1, US15-AS2] `tests/unit/scripts/test_spec008_op_bank.py`:
  a question entering its grade's olympiad, the id following the question, the checks, a repeated
  question and a bad file name, a doubt waiting, a published id staying, the script's images and
  `--check`, the committed banks, the report's thinking per topic.
- [x] T002 The O pin of copies (`test_spec008_o_each_bank_is_its_grades_sources_copied`) leaves
  the practice ids aside.

## Phase 2 — Implementation

- [x] T003 Review: the 25 keys of `olimpiada_10_teoria_numeros_01.json`, by hand and by exhaustive
  search; none wrong.
- [x] T004 `src/domain/bank/olympiad_practice.py`; `olympiad.compose` takes `practice` and
  `previous`.
- [x] T005 `scripts/build_olympiad_bank.py`: batches, waiting list, images, `--check` of images;
  banks regenerated; manifest updated by the script.
- [x] T006 CI runs the test file in the bank job.

## Phase 3 — Close

- [x] T007 Traceability rows; delivery OP closed; AGENTS.md § Item bank; MALLAS § 5 and § 6;
  `Implementacion/encargos/REVISION_ENTREGA_3.md`.
- [x] T008 Verification: pytest, `validate_bank.py`, the generators' `--check`,
  `update_id_manifest.py --against` the base, `check_traceability.py`.

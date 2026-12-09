# Tasks — spec 008, delivery TG (the 10.° course's bank, with encargo 03's questions)

## Phase 1 — Tests first

- [x] T001 [FR-076, FR-077, FR-078, US14-AS1, US14-AS2] `tests/unit/scripts/test_spec008_tg_bank.py`:
  the base first and verbatim, a new question's id, tag and image, its checks, a doubt waiting, a
  published id staying, the script writing and checking, the committed bank, the two topics
  filled, the olympiads' copies.
- [x] T002 The RG pin (104 items, 208 copies) restricted to the base.

## Phase 2 — Implementation

- [x] T003 Review: the 60 keys and 12 figures; the encargo's example corrected; the one doubt
  resolved (`REVISION_ENTREGA_2.md`).
- [x] T004 `src/domain/bank/nuevos_10_11.py`, moved out of `precalculo.py` (PC bank unchanged).
- [x] T005 `src/domain/bank/trigonometria.py`; `scripts/build_trigonometria_bank.py`; the base
  file; the bank, images and olympiad banks generated; manifest updated by the script.
- [x] T006 CI runs `--check` and the test file.

## Phase 3 — Close

- [x] T007 Traceability rows; delivery TG closed; AGENTS.md § Item bank; MALLAS § 6.
- [x] T008 Verification: pytest, `validate_bank.py`, the five generators' `--check`,
  `update_id_manifest.py --against` the base, `check_traceability.py`.

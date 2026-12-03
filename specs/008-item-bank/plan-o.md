# Plan — spec 008, delivery O: the olympiad courses

**Spec**: [spec.md](spec.md) § Deliveries, O (US7; FR-037 … FR-039) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-01 · **Status**: for the owner's approval
(Clarifications, session 2026-12-01). The lessons are spec 003 delivery OL.

## Summary

- **Where the courses live (FR-037).** Only a semillero student carries a grade (spec 004), so
  «Olimpiada <g>.°» is `items/bank/semillero/olimpiada_<g>.json`: block Semillero, grade g. The
  catalogue's `semillero_grade` — the one owner of the rule (O-C8), read by `in_catalogue`, the
  catalogue listing and the test students' enrolment — also reads `olimpiada_<g>`, so a semillero
  student of grade g lists and enrols in it and no other grade does. No migration: the `courses`
  table and its block CHECK are unchanged.
- **What each bank holds (FR-038).** `src/domain/bank/olympiad.py` (pure): the grades, the Colegio
  courses of each MEN group (`OLYMPIAD_COLEGIO`), `copy_id` (`OLI<g>-<source id>`), and `compose`:
  the Semillero courses of the grade in `SEMILLERO_SUBJECTS` order, then its Colegio courses, each
  item copied with its statement, options, answer, difficulty, topic, subtopic, tags and image; a
  reserved source skipped, a retired one copied retired; then the course's own items from
  `items/source/olimpiada/olimpiada_<g>.json` (prefix checked).
- **The generator (FR-039).** `scripts/build_olympiad_bank.py` writes the six banks (indent 4, the
  semillero files' format); `--check` fails on any byte of difference and runs in the «Banco de
  preguntas» CI job. After a regeneration, `update_id_manifest.py` appends the new ids (1,409 on
  2026-12-01). A manifest id the composition no longer yields is written back, retired, from its
  source — the validator fails on a manifest id missing from the bank (FR-011).
- **First banks.** 6.° 186 · 7.° 218 · 8.° 393 · 9.° 167 · 10.° 223 · 11.° 222 questions.
- **What changes for a database.** The bank fingerprint changes, so the first start resyncs and
  creates the six courses and their items. Ratings, attempts and calibration are each course's own:
  a copy starts at the bank's difficulty.

## Out of scope

- The unseen questions themselves and which items enter each test: the olympiad's question
  committee (adjustment 8).
- Geometría de Colegio (3 items) until it has a practice's worth.
- Enrolling the participants: the import of spec 009 (as semillero with the form's grade) and the
  catalogue enrolment as today.

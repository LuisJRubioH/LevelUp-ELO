# Plan — spec 008, delivery DE: the entry diagnostic of 10.° and 11.°

## Summary

The owner starts Trigonometría (10.°) and Cálculo (11.°) with Oulad on 2027-01-18 and wants a short
test on the first day of what each group brings from the grade before. Oulad already has what
runs it: a teacher's template in «Exámenes», marked as a practice test, assigned to a group with its
window, whose results read each question, topic and student (spec 006). What it lacked: the
course's map is closed (FR-070, FR-073), and the grade before (fractions, proportion, the
trigonometry of 10.° for 11.°) is not on it. The planner wrote 24 questions in encargo 03's
template, every key checked by computation; the owner reviewed them in a sheet and answered
«Apruebo todas», asking that no formula break at its = and that chains of = be aligned on the =.

## Constitution Check (1.2.0)

| Principle | DE |
|---|---|
| Tests first (I) | FR-139 … FR-142 and US31 have tests, written to fail before the change |
| Ratings (I, R15) | none moves: reserved items are never practised, and a template's answers rate nothing |
| Layers (II, R2) | the closed lists and the new-question rules (domain), the validator (script) |
| Dual database (IV, R1) | no schema change: `reserved` exists since delivery R |
| Production (VI) | nothing to run by hand: the banks sync on deploy as every batch does |

## Design

- `mapa_10_11.py`: `ENTRY_TOPICS`, four «Entrada: …» topics per course with closed subtopic lists;
  `map_problem(..., reserved=False)` accepts them only for a reserved item.
- `nuevos_10_11.py`: a new question may carry `"reserved": true` (anything else is refused); its
  bank item keeps it. `validate_bank.py` passes the mark to `map_problem`.
- One file in `items/source/mapa_10_11/nuevos/`: `diagnostico_entrada_01.json` (12 of grade 10, 12
  of grade 11, all reserved). Trigonometría goes from 356 to 368 and Precálculo y cálculo from 272
  to 284; the olympiads and Geometría Semillero skip reserved items, so they do not change;
  `update_id_manifest.py` adds the 24 ids.
- Formulas: one = → the formula is one group (`${…}$`), so KaTeX does not break the line at the =;
  two or more = → `\begin{aligned}`, one step per line, aligned on the =.
- Use (no code): the teacher filters the catalogue by the «Entrada» topics of her course, builds a
  15-minute practice test, duplicates it once per group (a template's results gather every student
  of its author who took it) and assigns each copy to its group.

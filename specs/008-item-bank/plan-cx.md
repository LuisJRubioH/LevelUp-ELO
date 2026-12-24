# Plan — spec 008, delivery CX: calculus extras of 11.°

## Summary

The owner asked whether Oulad covers the Cálculo she teaches in 11.° from 2027-01-18. The map of
«Precálculo y cálculo» follows the school's malla «CALCULO 11°» and the MEN DBA of 11.°
(`Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md`), so it covers her four periods; what other
schools' 11.° teach and the bank held thinly were one-sided and trigonometric limits, implicit and
higher-order derivatives and spherical coordinates. The planner wrote 26 questions in encargo 03's
template, every key checked by computation, and four card paragraphs; the owner reviewed them in a
sheet and answered «Todo aprobado».

## Constitution Check (1.2.0)

| Principle | CX |
|---|---|
| Tests first (I) | FR-134 and US30 have a test, written to fail before the batch |
| Ratings (I, R15) | none moves: new items enter at their written difficulty |
| Layers (II, R2) | data and card text only; no code change |
| Dual database (IV, R1) | no schema change; the sync reads the banks as before |
| Production (VI) | nothing to run by hand: the banks sync on deploy as every batch does |

## Design

- One file in `items/source/mapa_10_11/nuevos/`: `calculo_extras_01.json` (26, grade 11). The
  questions pass `new_question_problem` and enter through FR-072 with no change to the generator.
- They go into existing subtopics (CX1), so the closed lists of `mapa_10_11.py` do not change.
- `precalculo_calculo` goes from 246 to 272; Olimpiada 11.° copies the six of «Funciones»
  (FR-078, O11); `update_id_manifest.py` adds the 32 new ids.
- Cards: C11.L3 gains one-sided and trigonometric limits and a worked step; C11.D3 higher-order
  derivatives; C11.D4 implicit differentiation; C11.F6 the spherical-to-Cartesian formulas. Each
  worked example differs from the new questions, so a card does not give a question away.

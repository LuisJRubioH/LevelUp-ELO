# Plan — spec 008, delivery VP: every step has enough questions to practise

## Summary

Delivery VE made a short step stop holding a student back. The second half of the owner's «Las
dos» (2026-12-23) is more questions for the 24 steps that held 7 or fewer (16 of Trigonometría, 8
of Precálculo y cálculo). The planner wrote 4 questions per step, 96 in all, in encargo 03's
template, with every numeric key checked by computation; the owner reviewed them in a sheet and
answered «aprobadas las preguntas». After them every subtopic step of both courses holds at least
8 live questions.

## Constitution Check (1.2.0)

| Principle | VP |
|---|---|
| Tests first (I) | FR-130 and US28 have a test, written to fail on the banks before the batch (6 < 8) |
| Ratings (I, R15) | none moves: new items enter at their written difficulty |
| Layers (II, R2) | data only; no code change |
| Dual database (IV, R1) | no schema change; the sync reads the banks as before |
| Production (VI) | nothing to run by hand: the banks sync on deploy as every batch does |

## Design

- Two files in `items/source/mapa_10_11/nuevos/`: `pasos_cortos_trig_01.json` (64, grade 10)
  and `pasos_cortos_pc_01.json` (32, grade 11). They pass `new_question_problem` and enter through
  FR-077 and FR-072 with no change to either generator.
- The generators regenerate `trigonometria` (356), `precalculo_calculo` (246), the two
  Geometría Semillero banks (they copy the conics and oblique triangles, SO) and Olimpiada 10.°
  and 11.° (FR-078); `update_id_manifest.py` adds the 316 new ids.
- One statement repeated a Semillero question word for word (FR-101) and was reworded with the
  same options and key (decision VP1).

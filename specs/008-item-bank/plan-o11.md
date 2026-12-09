# Plan — spec 008, delivery O11: Olimpiada 11.° takes reals and functions from the 11.° course

## Summary

The owner decided on 2026-12-08 (Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 5) that
Olimpiada 11.° adds, from the new 11.° course «Precálculo y cálculo» (delivery PC), only its topics
«Números reales y desigualdades» and «Funciones»; limits and derivatives stay for the school year.
O11 adds that course to `OLYMPIAD_COLEGIO["11"]` and a table of the topics a course lends a grade.

## Constitution Check (1.2.0)

| Principle | O11 |
|---|---|
| Tests first (I) | the table pin and the committed-bank test fail before the change |
| Ratings (I, R15) | new copies only: no stored rating moves |
| Layers (II, R2) | `copied_items` is domain (pure); the script applies it to each source course |
| Dual database (IV, R1) | no repository or schema change |
| Item bank (FR-011) | copies under `OLI11-<id>`; no id changes course or topic; nothing leaves |
| Production (VI) | nothing to run: the first start after the deploy resyncs |

## Design

- `OLYMPIAD_COLEGIO["11"]` = (`trigonometria`, `algebra_basica`, `precalculo_calculo`): the new
  course last, so the existing copies keep their place in the file.
- `OLYMPIAD_TOPICS = {("11", "precalculo_calculo"): ("Números reales y desigualdades",
  "Funciones")}`; `copied_items(grade, course, items)` returns every item of a course not listed,
  else only those of its topics. `compose` is unchanged.
- The report (spec 006 IF) already reads both topics as variational thinking.

## Measured

`olimpiada_11`: 223 → 278 items (30 reals, 25 functions, ids `OLI11-PC11-…`); every other olympiad
bank byte for byte the same.

## Risks and rollout

- One resync at the first start after the deploy.
- The 30 reals items are open for practice in the olympiad course too (not reserved), as every
  Colegio copy is.
- Stacked on the PC pull request: its base is that branch until it merges.

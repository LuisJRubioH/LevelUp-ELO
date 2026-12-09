# Plan — spec 008, delivery TG: the 10.° course's bank, with encargo 03's questions

## Summary

The builder's second delivery completes encargo 03 for 10.°: 20 oblique-triangle questions and 40
of analytic geometry and conics, with 12 figures. Before TG the 10.° map's fourth term had no
item and oblique triangles had five. `trigonometria` was edited by hand; TG makes it a generator's
output, as Saber 11 and «Precálculo y cálculo» are, so this batch and the next need no hand edit.

## Constitution Check (1.2.0)

| Principle | TG |
|---|---|
| Tests first (I) | every FR and US14 scenario has a test; the RG pin of 104 items is kept on the base |
| Ratings (I, R15) | new items only: no stored rating moves; the 104 keep their ids, topics and history |
| Layers (II, R2) | composition is domain (`trigonometria.py`, `nuevos_10_11.py`, pure); scripts read and write files |
| Dual database (IV, R1) | no repository or schema change |
| Item bank (FR-011) | no id changes course or topic; published ids never leave |
| Production (VI) | nothing to run: the first start after the deploy resyncs |

## Design

- **Shared new-question logic** (`src/domain/bank/nuevos_10_11.py`): `MapCourse` (course, grade,
  id prefix, assets), the checks, ids, tags, images, `add_new_questions` and `keep_published`,
  moved from `precalculo.py` without changing its output (the PC bank is byte for byte the same).
  A null `duda` is no doubt.
- **The base** (`items/source/mapa_10_11/trigonometria_base.json`): the bank as RG left it, moved
  verbatim (104 items). A correction to an old item is made there.
- **The composition** (`src/domain/bank/trigonometria.py`): base first, as written; then the
  grade-10 questions, `TG10-<hash>`; then published ids no source yields, retired.
- **The script** (`scripts/build_trigonometria_bank.py`): writes the bank and the WebP images under
  `items/assets/trigonometria/` (served by `/items/assets`); `--check` in CI.
- **The olympiads**: 10.° and 11.° copy the course (FR-038), so each gains the 60.

## Review

All 60 keys solved by hand by the planner, the four figure-dependent oblique items and the eight
conic figures checked against their statements: none wrong. The one doubt was about the encargo's
example, now corrected (Implementacion/encargos/REVISION_ENTREGA_2.md).

## Measured

`trigonometria`: 104 → 164 (oblique triangles 5 → 25; analytic geometry and conics 0 → 40, every
subtopic covered). `olimpiada_10`: 224 → 284; `olimpiada_11`: 278 → 338.

## Risks and rollout

- One resync at the first start after the deploy.
- Old items are now corrected in the base file: AGENTS.md says so; the CI fails if the bank is
  edited instead.
- Stacked on the O11 pull request: its base is that branch until it merges.

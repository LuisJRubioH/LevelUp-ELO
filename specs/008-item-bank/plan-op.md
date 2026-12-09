# Plan — spec 008, delivery OP: the olympiad's own practice questions (encargo 04)

## Summary

Olimpiada 10.° and 11.° were, but for one question per topic, copies of their Colegio courses. The
builder writes practice questions for what an olympiad asks — number theory, counting and
probability, geometry, algebra and functions, logic — in encargo 04, batch by batch. OP gives them
a path into the olympiad banks, through the olympiad generator, and brings the first batch: 25
number-theory questions for 10.°. Later batches need only the review and a regeneration.

## Constitution Check (1.2.0)

| Principle | OP |
|---|---|
| Tests first (I) | every FR and US15 scenario has a test |
| Ratings (I, R15) | new items only: no stored rating moves; the topics are new rating keys of the olympiad courses |
| Layers (II, R2) | the checks, ids and composition are domain (`olympiad_practice.py`, `olympiad.py`, pure); the script reads and writes files |
| Dual database (IV, R1) | no repository or schema change |
| Item bank (FR-011) | no id changes course or topic; published ids never leave |
| Production (VI) | nothing to run: the first start after the deploy resyncs |

## Design

- **Where they go**: the olympiad course of their grade, not the Semillero banks (§ Clarifications,
  MALLAS § 5 corrected). Not reserved.
- **The batches** (`src/domain/bank/olympiad_practice.py`): the encargo's five topics and closed
  subtopic lists, the file name `olimpiada_<10|11>_<tema>_<nn>`, the checks, the id
  `OLI<g>-PR-<hash of topic, statement, options>` and the image path. A non-empty `duda` waits.
- **The composition** (`olympiad.compose`): practice after the own items; a published practice id
  no batch yields comes back retired from the bank as last written (`previous`), because, unlike a
  copy, it has no source in the bank to be rebuilt from.
- **The script** (`scripts/build_olympiad_bank.py`): reads the batches, prints those waiting,
  writes the images as WebP under `items/assets/olimpiada/`; `--check` also names a missing image.

## Review

The planner solved the 25 keys by hand and checked each by exhaustive search (`n` up to the
bounds of each statement): none wrong, no doubt. Solutions read for gaps; each wrong option
carries its named error.

## Measured

`olimpiada_10`: 284 → 309 («Teoría de números»: 25, every subtopic 3–5). `olimpiada_11`
unchanged. Second batch (planner, at the owner's request): «Conteo y probabilidad» 25, five per
subtopic, ten at 1400 or more; `olimpiada_10`: 309 → 334. Third batch (planner, at the owner's
request): «Geometría» 25, five per subtopic, eleven at 1400 or more, each key checked with
coordinates; `olimpiada_10`: 334 → 359. Fourth batch (planner, at the owner's request): «Álgebra y
funciones» 25, five per subtopic, nine at 1400 or more; `olimpiada_10`: 359 → 384. Fifth batch
(planner, at the owner's request): «Lógica y razonamiento» 15 (4, 4, 3, 4 per subtopic), five at
1400 or more, each key checked by exhaustive search; `olimpiada_10`: 384 → 399. 10.° is complete.
Sixth batch, the first for 11.° (planner, at the owner's request): «Teoría de números» 25 (5, 4, 4,
4, 4, 4 per subtopic), thirteen at 1400 or more; `olimpiada_11`: 338 → 363. Seventh batch (planner,
at the owner's request): «Conteo y probabilidad» 25 for 11.°, five per subtopic, thirteen at 1400
or more; `olimpiada_11`: 363 → 388. Eighth batch (planner, at the owner's request): «Geometría» 25
for 11.°, five per subtopic, fourteen at 1400 or more; `olimpiada_11`: 388 → 413. Ninth batch
(planner, at the owner's request): «Álgebra y funciones» 25 for 11.°, five per subtopic, fourteen
at 1400 or more; `olimpiada_11`: 413 → 438. Tenth batch (planner, at the owner's request): «Lógica y
razonamiento» 15 for 11.° (4, 4, 4, 3 per subtopic), seven at 1400 or more; `olimpiada_11`: 438 →
453. Encargo 04 is complete: 230 questions, 115 per grade; `check_encargo_04.py --final` passes.

## Risks and rollout

- One resync at the first start after the deploy.
- Stacked on the TG pull request: its base is that branch until it merges.

# Plan — spec 008, delivery SM: the Semillero courses of 10.° and 11.°

## Summary

The twelve Semillero courses of 10.° and 11.° — Álgebra, Aritmética, Conteo y Combinatoria,
Geometría, Lógica and Probabilidad, one per grade — held 1–4 items each, every item its own fine
topic, so no rating could settle (MALLAS § 4). SM writes 12 new questions per course (144), on two
coarse topics per course, in the 10.°–11.° map's template, and makes the new part of each bank a
generator's output, as TG and PC did, so a later batch needs no hand edit.

## Constitution Check (1.2.0)

| Principle | SM |
|---|---|
| Tests first (I) | every FR and US22 scenario has a test (`tests/unit/scripts/test_spec008_sm_bank.py`) |
| Ratings (I, R15) | new items and new topics only: no stored rating moves; the 33 old items keep ids, topics and history |
| Layers (II, R2) | composition and goals are domain (`semillero_10_11.py`, pure); the script reads and writes files |
| Dual database (IV, R1) | no repository or schema change |
| Item bank (FR-011) | no id changes course or topic; published `SEM` ids never leave |
| Production (VI) | nothing to run: the first start after the deploy resyncs |

## Design

- **Closed lists** (`src/domain/bank/semillero_10_11.py`): per course two topics and their
  subtopics. Two topics of six questions each, so each new topic reaches FR-043's five items.
- **The sources** (`items/source/semillero_10_11/<course>_<nn>.json`): the map's template without
  `grade` and `nivel` (the file name gives the course); `distractores` names each wrong option's
  error in free text, since the error catalogue covers the Colegio map only.
- **No base file**: unlike TG, the hand-written items stay in the bank, first, and are corrected
  there; the generator rewrites only the `SEM<g>-` part. Twelve base files would add a second place
  to correct an item for no gain.
- **The script** (`scripts/build_semillero_bank.py`): writes the twelve banks, prints the goals of
  FR-100 still missed; `--check` in CI. Then the olympiad generator copies the new items to
  Olimpiada 10.° and 11.° (FR-038) and `update_id_manifest.py` records the ids.

## Content

Written by the planner. Every numeric key checked by a computation (and the counting and logic
ones by brute force: the 36-divisibility pairs, the subsets without consecutive numbers, the queue
puzzle, the lift); every statement option checked by hand. Each wrong option comes from a named
error. Statements compared, without accents and spaces, with every bank and source: none repeats.

## Measured

Per course 12 new questions: difficulty bands 3–5 each, demand 3 «rutina», 3 «interpretacion», 3
«modelacion», 3 «argumentacion». Semillero 10.° and 11.°: 33 → 177 items. `olimpiada_10`: 414 →
486; `olimpiada_11`: 486 → 558; id manifest + 288.

## Risks and rollout

- One resync at the first start after the deploy.
- The difficulties are the planner's estimate; calibration moves them with answers (spec 001).
- The number of questions per course (12) is an assumption for the owner to review in the PR.

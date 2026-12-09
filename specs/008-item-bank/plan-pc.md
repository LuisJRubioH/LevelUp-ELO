# Plan — spec 008, delivery PC: the 11.° course «Precálculo y cálculo»

## Summary

11.° had no Colegio course: `calculo_diferencial` is a university course with one topic,
«Cálculo Diferencial», for 120 items, and the year's first two terms — reals and functions — are
not calculus. The 11.° map (Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 5, owner 2026-12-08)
has four levels and five topics with closed lists of subtopics. PC adds the Colegio course
`precalculo_calculo`, «Precálculo y cálculo» (owner, 2026-12-09, D3), whose bank a generator
writes from two sources: the `calculo_diferencial` items the builder assigned to 11.° (encargo 01)
and the new 11.° questions (encargo 03).

## Constitution Check (1.2.0)

| Principle | PC |
|---|---|
| Tests first (I) | every FR and US12 scenario has a test; the catalogue and course-row pins failed before the course was added |
| Ratings (I, R15) | a new course: no stored rating moves; ratings keyed by (course, topic) as always |
| Layers (II, R2) | composition is domain (`src/domain/bank/precalculo.py`, pure); the script reads and writes files |
| Dual database (IV, R1) | no repository change, no schema change, no `SCHEMA_VERSION` bump; the sync stores the new course through the catalogue on both engines (delivery C) |
| Item bank (FR-011) | `calculo_diferencial` keeps every id, topic and item; the 11.° course holds copies under their own ids; published ids never leave |
| Production (VI) | nothing to run by hand: the first start after the deploy resyncs (bank fingerprint) |

## Why copies, not a move

FR-011 forbids moving an id to another course, and the 19 items the assignment leaves at
university level (Taylor, hyperbolic functions, `x^x`, Rolle and the mean value, elasticity) keep
`calculo_diferencial` alive as a university course. A copy under `PC11-<id>` is the olympiad's
pattern (delivery O): its statement, options, answer and difficulty follow the source at every
generation; its topic and subtopic are the assignment's, which the manifest then pins.

## Design

- **The map** (`src/domain/bank/mapa_10_11.py`): `PRECALCULO_TOPICS` beside the 10.° lists;
  `map_problem(topic, subtopic, course)` reads either map; the validator checks both courses
  (`validate_maps_10_11`, FR-070, FR-073).
- **The composition** (`src/domain/bank/precalculo.py`):
  - `assignment(rows)`: the `calculo_diferencial` rows of grade 11 with the planner's decisions
    (`DECISIONS`: q29 → La derivada · definición y recta tangente; q86 → Límites y continuidad ·
    continuidad; REVISION_ENTREGA_1), each checked against the map;
  - copies in the source's order, retired when the source is, never a reserved one;
  - new questions in file-name order: grade 11 only (the 10.° questions of encargo 03 are
    `trigonometria`'s), `duda` waits, `new_question_problem` refuses the rest; id `PC11-` +
    sha256 of topic, statement and options (10 hex), as S11's; demand → tag («Rutina»,
    «Interpretación», «Modelación», «Argumentación»); image → `items/assets/precalculo/*.webp`;
  - a published id no source yields stays, retired, from the bank as it stands.
- **The script** (`scripts/build_precalculo_bank.py`): writes the bank and the WebP images;
  `--check` byte for byte, in the «Banco de preguntas» job.
- **The catalogue**: `"precalculo_calculo": ("Colegio", "Precálculo y cálculo")`; the course-count
  and course-row pins of delivery C.
- **The institutions' report** (`pensamiento.py`, spec 006 IF): «limite» and «derivada» read as
  variational thinking; «Números reales y desigualdades» and «Funciones» already were (by
  «desigualdad» and «funcion»). The committee reviews the table.

## Measured

- 101 copies (La derivada 28 with q29, Aplicaciones de la derivada 25, Funciones 25, Límites y
  continuidad 23) and 30 new questions (Números reales y desigualdades) = 131 items; every topic
  has more than the five a rating needs (FR-043).
- The 30 keys of `reales_01.json` and `reales_02.json` reviewed by the planner: none wrong.

## Risks and rollout

- **One resync** at the first start after the deploy (bank fingerprint and a new catalogue entry).
- **Coordinate systems and error and precision** have no item yet (encargo 03 does not cover them):
  their subtopics are empty, which the map allows; the topics are not.
- **Olympiad 11.°** still copies only `trigonometria` and `algebra_basica`; adding this course's
  two first topics is the next pull request.
- **Stacked on #199**: this pull request's base is that branch until it merges.

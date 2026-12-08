# Plan — spec 003, delivery G1: the interactive graph

**Spec**: [spec.md](spec.md) § Deliveries, G1 (US10 … US13; FR-070 … FR-081; SC-006 … SC-008;
N14 … N17) · **Branch**: `003-learning-path-g1`, from `main` · **Date**: 2026-12-08 · **Status**:
proposed — the owner's five decisions are recorded (§ Clarifications, session 2026-12-08); N14 …
N17 and this plan await approval in the docs PR

## Summary

The 10.° and 11.° routes ask for answers that are a place on the plane or a shape
(`Implementacion/CATALOGO_ACTIVIDADES_10_11.md` § 3). Today a lesson item is a number, a typed
expression or options. G1 adds one more kind, `graph`, with the same path as the others:

| | Today (numeric, text, options) | G1 (graph) |
|---|---|---|
| Where the item lives | a node module's `CONTENT` (V2-R11) | the same |
| What the browser gets | the item minus its keys (`public_content`) | the same, with the graph's public fields |
| What the student sends | a string ≤ 160 chars to `/interactions` | the handles' numbers, `2;-1.5`, same endpoint |
| Who grades | `evaluate_interaction`, exact match | the same function, by property and tolerance (`graph.py`) |
| What is stored | `lesson_answers`, `lesson_interactions` | the same rows; no table, no migration |
| Completion, rating | FR-030, FR-001 | unchanged |

Python is the author and the judge; TypeScript draws and moves. No library (owner).

## Constitution Check (1.2.0)

| Principle | G1 |
|---|---|
| The spec is the contract (I) | Every behaviour arrives as a `[CHANGE]` requirement before code; N14 … N17 go to the owner in the docs PR |
| Layers (III, R2) | Families, parsing, grading and the load check are pure functions in `src/domain/learning/graph.py`; the router is not touched |
| Dual DB (R1) | No repository, table or migration: the answer is a string in the columns that exist |
| Brownfield safety (rule 6) | L2's `test_every_content_field_is_classified` and L3's completion tests already pin what G1 must not disturb; they run unchanged |
| Simplicity (VII) | One item kind, one endpoint, one component; three variants and an exploration mode are four small branches over one plane |
| V2-R9, L2 | The reference answer, the grading tolerance and the named errors never leave the server (FR-073) |
| Design (D1 … D6) | D4 mobile first (375 px); D2 motion with meaning (the fit counter, the snap); D5 with N16's exception for tick labels; colours from `index.css` tokens |

## Design

### The item, as an author writes it (node module, Python)

```python
{
    "id": "Q04",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Ubica el faro: 3 km al este y 2 km al sur del puerto.",
    "hints": {"n1": "…", "n2": "…", "n3": "…"},
    "graph": {                                   # public: what is drawn and what moves
        "variant": "point",                      # point | curve | tangent | explore
        "view": {"x": [-5, 5], "y": [-5, 5], "step": [1, 1]},
        "handles": [{"id": "A", "label": "Faro"}],
    },
    # server only (GRADING_KEYS):
    "reference": [3, -2],
    "tolerance": 0.25,
    "named_errors": [
        {"answer": [-2, 3], "misconception": "invierte_coordenadas_punto",
         "feedback": "coordenadas_invertidas"},
        {"answer": [3, 2], "misconception": "ignora_signo_coordenada_punto",
         "feedback": "signo_de_la_coordenada"},
    ],
}
```

Per variant, the public `graph` object adds:

| Variant | Public | Handles → answer | Graded by (server) |
|---|---|---|---|
| `point` | `handles` (1–4 points), `any_order` | `x1;y1;x2;y2…` | each point within `tolerance` of the reference's (FR-077) |
| `curve` | `family`, `params` (each: name, label, `range`, `step`, `start`), `data` (visible points), `display_tolerance` (N17) | one value per parameter | every data point within `tolerance` of the curve drawn by the answer (FR-078; N14) |
| `tangent` | `family`, `fixed` (the curve's parameters), `at` (the point), `slope_step` | `m` | `|m − f′(x₀)| ≤ tolerance` (FR-079) |
| `explore` | `family`, `params` | — (nothing sent) | — (FR-080) |

A named error is an alternative answer graded with the same property: a point within tolerance
of the error's point; a curve passing within tolerance of every data point *of the error's curve*;
a slope within tolerance of the error's slope (the secant's, for instance). First match wins, in
the order the author writes them (FR-072).

### The answer string (FR-070, FR-071)

- `^-?\d{1,4}(\.\d{1,4})?(;-?\d{1,4}(\.\d{1,4})?){0,11}$`: at most twelve values, point as decimal
  separator, at most four decimals. 12 × 10 chars + 11 separators = 131 < 160, the request's limit.
- The browser rounds each value to four decimals after snapping; the server refuses (422, through
  `evaluate_interaction` returning `None`, as today) a string that does not match, a count other
  than the item's handles, or a value outside the view (points) or the parameter's `range`.
- Stored as received after normalising `-0` to `0`. Numbers only: FR-006 holds.

### The families (FR-076)

`graph.py` holds one table; `frontend/src/components/Graph/families.ts` mirrors it:

| Family | Parameters | f(x) | f′(x) |
|---|---|---|---|
| `linear` | m, b | m·x + b | m |
| `quadratic` | a, h, k | a(x − h)² + k | 2a(x − h) |
| `cubic` | a, b, c, d | a·x³ + b·x² + c·x + d | 3a·x² + 2b·x + c |
| `sine` | A, B, C, D | A·sin(B(x − C)) + D | A·B·cos(B(x − C)) |
| `cosine` | A, B, C, D | A·cos(B(x − C)) + D | −A·B·sin(B(x − C)) |
| `exponential` | a, b, c | a·bˣ + c (b > 0, b ≠ 1) | a·bˣ·ln b |
| `logarithmic` | a, b, c | a·log_b(x) + c (x > 0) | a / (x·ln b) |

Vertex and phase forms are chosen so that each handle moves one feature the student can name
(amplitude, period, shift). The parity check (SC-007): `tests/fixtures/graph_family_samples.json`
holds, per family, fixed parameters, abscissas and the values Python computes; a pytest test
recomputes them, a Playwright test imports `families.ts` and compares, both to 10⁻⁹.

### The load check (FR-081)

At catalogue load, for every item of kind `graph` in practice, diagnostic, post-diagnostic and
closing, `graph.validate_item` raises (the catalogue does not load, as with FR-051) when: the
variant or family is unknown; the reference answer is outside the view or a parameter's range, off
the grid (more than 10⁻⁹ from a grid position), or not graded right; a named error is graded right
or its `feedback` key is missing from the node's `content["feedback"]`; a `tangent`'s `at` is
outside the family's domain or `|f′(x₀)|` exceeds the view's height over its width × 4 (a line
the student could not tell from vertical). An `explore` graph needs only a known family and
parameters inside their ranges.

### Server wiring

- `src/domain/learning/graph.py` (new, pure): `FAMILIES`, `parse_answer`, `grade`,
  `validate_item`. No import from outside `src/domain/`.
- `prealgebra.py`, `_register_mixed_interactions`: a `graph` branch registers the interaction
  (type `graph_input`, `required` as any item) and a rule with `input_kind: "graph"` holding the
  public graph object plus `reference`, `tolerance`, `named_errors`, `default_misconception`
  (`error_<concept_slug>`, as the other kinds). An `explore` graph is not an item: it lives in a
  content block of its own, `explore_graph`, in the «explorar» zone, and registers nothing.
- `evaluate_interaction`: an `input_kind == "graph"` branch delegates to `graph.grade` and returns
  the usual `{interaction_id, selected_option, is_expected, misconception_tag, feedback_key}`.
- `public_content.py`: `reference`, `tolerance` and `named_errors` join `GRADING_KEYS`; the
  `graph` object's fields and `explore_graph` join `PUBLIC_PATHS` for practice, diagnostic,
  post-diagnostic and the closing item. `test_every_content_field_is_classified` then holds.
- `interaction_label` covers the new type, so the teacher's record (L4) names the item.
- The router and `api/schemas/student.py` are not touched.

### Browser

- `frontend/src/components/Graph/InteractiveGraph.tsx` — the plane: a square SVG `viewBox` that
  scales to its container (`width: 100%`, max 28 rem); axes, grid, tick labels (SVG text, N16);
  handles as `<g role="slider" tabIndex={0} aria-label aria-valuetext>` with a 44 px transparent
  hit circle; pointer events with `setPointerCapture` and `touch-action: none` on the plane only
  (the page still scrolls outside it); arrow keys move one step, Shift + arrow five; snap to grid.
- `families.ts`, `answer.ts` (format and parse the answer string, the browser half of FR-070).
- `GraphItem` in `LessonBlocks.tsx`: renders the plane for an item of kind `graph`, the
  «Comprobar» button (disabled while a request is pending or the item is locked right), the hints
  and the feedback, through `useLessonItems` as every item does. Restoring (FR-075): the stored
  `selected_option` is parsed back into handle positions.
- «Ajusta la curva»: a live counter «La curva pasa por 4 de 6 puntos», each point turning to the
  success token when within `display_tolerance`; framer-motion on the count (D2). Nothing is sent
  until «Comprobar».
- «Pon la tangente»: one handle on the line, at a fixed distance from `at`, so dragging turns the
  line; the slope is snapped to `slope_step`; no colour change before the answer (FR-079).
- `ElevenBlockLesson.tsx`: renders `explore_graph` in the «explorar» zone when present.
- No new dependency in `frontend/package.json`.

### What G2 adds later (not in this plan)

The conics (four families with two axes), the RMS meter, and the derivative's vertical-only
handles reuse the plane, the answer string, the load check and `grade`'s dispatch. Its plan is
written once G1 is merged, against the code as it is then.

## Tests

| Test file | Engine | What |
|---|---|---|
| `tests/unit/domain/test_spec003_g1_graph.py` | — | parsing and refusals; grading per variant; named errors in order; the period-shifted wave; the load check; family values against the fixture |
| `tests/unit/domain/test_spec003_l2_public_content.py` (extended) | — | a graph item projected holds none of `reference`, `tolerance`, `named_errors` |
| `tests/integration/test_spec003_g1_graph.py` | both | an answer through `/interactions` is graded, stored and counted for completion, moves no rating; a malformed one is 422 and stores nothing; the lesson response holds no graph key (SC-006) |
| `frontend/e2e/spec003-g1-graph.spec.ts` | mocked API | each variant at 375 px with touch only and with keyboard only; the live counter sends nothing; restore after reload; tangent shows nothing before «Comprobar»; exploration sends nothing; family parity |

Items for the tests are written in the tests (a fixture node module registered through the same
function), not in the catalogue: the routes' nodes are content (Out of Scope).

## Risks and what was checked

- **Touch on iOS Safari**: `touch-action: none` must be on the SVG, not the page, or the lesson
  cannot scroll; pointer capture keeps a drag that leaves the plane. Checked in the e2e with
  `hasTouch` and a mobile viewport; the owner's phone check stays a manual step of the code PR.
- **A wave graded by its numbers would be unfair**: `sin(x)` and `sin(x − 2π)` are the same curve.
  Grading by data points (N14) removes it; the test writes one of each.
- **Tolerances**: a tolerance below half a grid step makes the reference unreachable by snapping;
  the load check refuses it (the reference must be on the grid and graded right).
- **The live counter leaks nothing**: it uses only the visible points and the public display
  tolerance (N17); the grading tolerance may be tighter and the server decides.
- **Bundle**: one component and two small modules, no dependency; `pnpm run build` size is noted
  in the PR.

## Order

1. Phase 1 — the domain: `graph.py` and its unit tests (fail first), the families fixture.
2. Phase 2 — the wiring: `prealgebra.py`, `public_content.py`, integration tests (fail first).
3. Phase 3 — the plane and «Pon el punto» in the browser; e2e (fail first).
4. Phase 4 — «Ajusta la curva», «Pon la tangente», the exploration graph; e2e.
5. Phase 5 — traceability: every G1 row filled, G1 marked `closed`.

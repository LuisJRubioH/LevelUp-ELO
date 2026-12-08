# Plan — spec 003, delivery G2: conics, models and the derivative

**Spec**: [spec.md](spec.md) § Deliveries, G2 (US14; FR-082 … FR-084) · **Branch**:
`claude/quirky-cerf-4zdhsb` · **Date**: 2026-12-08 · **Status**: written and carried out on the
owner's instruction of 2026-12-08 («empieza a ejecutar por tu cuenta»), right after G1; the owner
reviews it with the code in the pull request

## Summary

G2 adds three variants to G1's engine and changes none of its rules: the same item kind
(`graph`), answer string, endpoint, projection, load check and record.

| Variant | Public | Handles → answer | Graded by (server) |
|---|---|---|---|
| `conic` | `conic` (`circle`, `ellipse`, `parabola`, `hyperbola`), `orientation` (parabola and hyperbola: `vertical` or `horizontal`), optional `p_step` | centre or vertex (h, k), then the sizes: r · a, b · p · a, b | every value within `tolerance` of the reference's (FR-082) |
| `model` | as `curve`, without `display_tolerance` | one value per parameter | root-mean-square vertical distance to the data ≤ `tolerance` (FR-083) |
| `derivative` | `family`, `fixed` (f), `xs` (3–9 abscissas) | one height per abscissa | each height within `tolerance` of f′(xᵢ) and with its sign — within `tolerance` of zero counts as zero (FR-084) |

## Design

### Conics (FR-082)

- One convention for the box of every conic: `a` is the horizontal semi-axis, `b` the vertical one.
  - circle: (x − h)² + (y − k)² = r² — answer `h;k;r`;
  - ellipse: (x − h)²/a² + (y − k)²/b² = 1 — `h;k;a;b`;
  - hyperbola, horizontal: (x − h)²/a² − (y − k)²/b² = 1; vertical: (y − k)²/b² − (x − h)²/a² = 1
    — `h;k;a;b`;
  - parabola, vertical: (x − h)² = 4p(y − k); horizontal: (y − k)² = 4p(x − h) — `h;k;p`, p ≠ 0.
- Handles: the centre (or vertex) moves freely; a size handle moves along its own axis only and
  travels with the centre: `a` and `r` at (h + a, k), `b` at (h, k + b), `p` at the focus
  (h, k + p) or (h + p, k). The hyperbola's box and asymptotes are drawn dashed.
- Grid: the centre on the view's grid; `a`, `r` on the x step; `b` on the y step; `p` on
  `p_step` (default: the step of its axis), so y = x² (p = 1/4) needs no dense grid.
- Malformed (422): a size ≤ 0, p = 0, a centre outside the view, a size larger than the view.
- A named error is an alternative conic under the same rule — the ellipse with its semi-axes
  swapped, the circle with the diameter for a radius.
- `graph.conic_residual(conic, orientation, params, x, y)` — the implicit equation's left side
  minus its right side — is the family's value for SC-007: the fixture holds it at sample points,
  and the browser's drawn points must make it ≈ 0.

### Models (FR-083)

- Same sliders and families as `curve`. The live meter shows the mean vertical distance from the
  curve to the visible points («Distancia media a los puntos: 0,32»), recomputed on every move and
  sending nothing; no tolerance reaches the browser (the item's grading bound stays on the server).
- Named error: the student's curve is within the bound of the error's curve, measured the same way
  (RMS over the data abscissas).
- Load check: the reference's RMS ≤ the bound, the data inside the view.

### The derivative (FR-084)

- The plane shows f (fixed, muted) and one handle per abscissa that moves only up and down, on the
  view's y grid; the handles are joined by a polyline — the student's sketch of f′.
- Load check: 3–9 increasing abscissas inside the view; f and f′ defined at each; every f′(xᵢ)
  inside the view's y range; the reference on the grid and right.
- Named error typical of the level: drawing f itself (`answer` = f(xᵢ)).

### Code

- `src/domain/learning/graph.py`: `VARIANTS` gains the three; `_bounds`, `is_right`,
  `matches_error` and `validate_item` gain a branch each; `CONICS` and `conic_residual`.
- `frontend/src/components/Graph/`: `families.ts` gains `conicResidual` and `conicPoints`;
  `plane.ts`'s `initialValues` covers the three; `InteractiveGraph.tsx` draws them;
  `GraphField` requires a move of any handle before «Comprobar» for `conic` and `derivative` (a
  derivative's answer may keep a height at zero, where the sketch starts). The conic starts one
  step in from the lower-left corner, as the points do, so an answer centred at the origin is not
  given away.
- `public_content.py`: `.graph.conic`, `.graph.orientation`, `.graph.p_step`, `.graph.xs`.

## Tests

| Test file | What |
|---|---|
| `tests/unit/domain/test_spec003_g2_graph.py` | each variant right, wrong and with its named error; refusals; the load check; `conic_residual` against the fixture |
| `tests/integration/test_spec003_g2_graph.py` (both engines) | each variant through `/interactions`; the lesson response holds none of its keys |
| `frontend/e2e/spec003-g2-graph.spec.ts` | each variant at 375 px with touch and keyboard; the model's meter sends nothing; the drawn conic satisfies the server's equation |

## Risks

- **A conic handle hidden by another**: a circle of radius one step puts its size handle next to
  the centre. Size handles are drawn smaller and sit on top; the keyboard reaches each one.
- **The model's meter could be read as a grade**: it says how far, not whether it passes; the
  server decides (FR-083).

# Image prompts — Course map backgrounds (one per world, plus one general)

The course map (`frontend/src/pages/Student/CourseMap.css`, `.lm-stage::before`) draws a
background strip behind the route of steps. Today every course uses the same purple tile of
grass and stones (`frontend/public/map-path-dark.webp` / `map-path-light.webp`). The owner asked
on 2026-12-12 (thread «Ajustar el diseño de la app a tu gusto») to replace it, with one
background per world in its approved era.

**8 images:** 4 backgrounds × 2 versions (dark interface and light interface).
Destination after review: `frontend/public/mapa/` (the planner converts and wires them; the
constructor never writes there).

## How the app uses the image (read before generating)

- It is shown as a **vertical strip about 400 px wide**, repeated downward as the route grows, and
  faded out at the left and right edges. The planner makes it repeat without a seam by stacking the
  image with its own vertical mirror, so the scene is seen **from directly above (top-down)**:
  nothing may look wrong upside down (no horizon, no sky, no standing figures, no buildings in
  perspective).
- On top of it the app draws its own route (a dotted line), round step buttons and their labels in
  white text. So **the middle 60 % of the width must be calm**: low contrast, little detail, no
  path, no road and no line that could be taken for the route. Detail goes near the left and right
  edges.
- **No KatIA, no people, no animals, no readable text, letters or numbers.**

## Base style (copy verbatim into every prompt)

`refined educational pixel art, high-quality 16/32-bit style, visible pixel clusters, clean
pixelated edges, block shading and subtle dithering; NO hyperrealistic painting or smooth
illustration. Seamless-feeling top-down texture seen from directly above, portrait 2:3 frame.
Calm, low-contrast centre (the middle 60 % of the width nearly empty, like a quiet surface), small
decorative details only near the left and right edges. No path, no road, no line running down the
middle. No characters, no people, no animals, no readable text, letters or numbers, no logos, no
frame or border.`

**Dark version, add:** `for a dark interface: deep night-blue and charcoal base, details in muted
tones, a few small teal (#2dd4bf) and soft violet (#a78bfa) glints, overall brightness low so white
labels stay readable on top.`

**Light version, add:** `for a light interface: pale parchment and soft ivory base, details in
gentle sepia, slate blue and a little teal, overall light and low contrast so dark labels stay
readable on top.`

## The four backgrounds

### M-T10 · 10th grade, Trigonometry · From the pilots to Kepler (1500–1610)

> A sea chart of the age of the sea pilots seen from above: a calm ocean surface with tiny pixel
> wave marks, faint rhumb lines radiating from a compass rose that is only partly visible at one
> edge, a small brass astrolabe and a ship's cross-staff lying at the edges as if on the chart,
> a few tiny islands and coastline fragments near the sides. Centre: open, quiet sea.

Files: `m-t10-fondo-oscuro.png`, `m-t10-fondo-claro.png`.

### M-C11 · 11th grade, Precalculus and calculus · Newton and Leibniz (1665–1700)

> The top of a scholar's writing desk of the 1680s seen from above: dark walnut wood grain, at the
> edges a quill and inkwell, a brass pocket watch, a small prism casting a thin rainbow, loose
> sheets with faint curves and tangent lines drawn on them (no letters or numbers). Centre: plain
> wood with soft grain.

Files: `m-c11-fondo-oscuro.png`, `m-c11-fondo-claro.png`.

### M-E · Statistics, 10th and 11th grade · From the mortality tables to Galton (1654–1890)

> A ledger-and-instrument table seen from above: at the edges ruled ledger pages with empty
> columns (no text), small wooden tally sticks, a few dice, and the pegs and little balls of a
> Galton board forming a soft bell shape near the bottom edge. Centre: a quiet surface of pale
> ruled paper (light) or dark green baize (dark).

Files: `m-e-fondo-oscuro.png`, `m-e-fondo-claro.png`.

### M-G · General (every other course: Semillero, Olimpiada, Saber 11 and the rest)

> A mathematician's drafting board seen from above: a faint square grid, at the edges a brass
> compass, a set square, a protractor and a few light construction circles and triangles drawn in
> thin lines. Centre: plain grid.

Files: `m-g-fondo-oscuro.png`, `m-g-fondo-claro.png`.

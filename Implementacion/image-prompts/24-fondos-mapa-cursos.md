# Image prompts — Course map backgrounds for the courses that still use the general one

Encargo 24 adds one map background (dark and light) to each course that today shows the general
drafting-board background `m-g` of encargo 12. Unlike encargo 12 there is **one background per
course**, not per unit. **13 backgrounds × 2 versions = 26 images, in two batches.** Destination
after review: `frontend/public/mapa/` (the planner converts and wires them; the constructor never
writes there).

## How the app uses the image (read before generating)

Exactly as in encargo 12 (`12-fondos-mapa.md`): a vertical strip about 400 px wide, repeated
downward and mirrored, seen **from directly above**; the app draws its route, round buttons and
white or dark labels over **the middle 60 % of the width, which must stay calm**. No KatIA, no
people, no animals, no readable text, letters or numbers.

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

## The backgrounds

Each scene is a place that fits the course, seen from directly above with nobody in it. Keep the objects at the left and right edges; the
centre is the plain surface named last in each paragraph.

### Batch 1 — School courses (6 backgrounds)

#### M-ARIT · Aritmética básica (`aritmetica_basica`)

> A market table seen from directly above: at the left and right edges woven baskets of oranges
> and beans, a wooden abacus, small stacks of copper coins and a set of brass weights. Centre:
> plain woven cloth in one soft colour.

Files: `m-arit-oscuro.png`, `m-arit-claro.png`.

#### M-GEO · Geometría (`geometria`)

> An ancient geometer's sand tray seen from directly above: at the edges wooden pegs joined by
> taut rope in a triangle corner, a stone straightedge and a bronze compass, a few smooth pebbles.
> Centre: plain raked sand.

Files: `m-geo-oscuro.png`, `m-geo-claro.png`.

#### M-SEM · Semillero y olimpiadas (`semillero`)

> A puzzle club table seen from directly above: at the edges tangram pieces, a wooden burr puzzle,
> a few dice and coloured pencils in a cup. Centre: plain green felt.

Files: `m-sem-oscuro.png`, `m-sem-claro.png`.

#### M-S11 · Saber 11 (`saber11_matematicas`)

> An exam desk seen from directly above: at the edges an answer sheet with rows of empty bubbles,
> two sharpened pencils, an eraser, a simple calculator with a blank screen and a ruler. Centre:
> plain light wood.

Files: `m-s11-oscuro.png`, `m-s11-claro.png`.

#### M-EPA8 · Evaluar para avanzar 8.° (`evaluar_para_avanzar_8`)

> A school garden seen from directly above: at the edges flower beds, a small vegetable patch with
> marker sticks, a watering can and a school backpack left on a bench. Centre: plain short grass.

Files: `m-epa8-oscuro.png`, `m-epa8-claro.png`.

#### M-PROB · Probabilidad (`probabilidad`)

> A game table seen from directly above: at the edges a pair of dice, a fan of playing cards face
> down, a coloured spinner and a bowl of red and blue marbles. Centre: plain green baize.

Files: `m-prob-oscuro.png`, `m-prob-claro.png`.

### Batch 2 — University and public-exam courses (7 backgrounds)

#### M-ALIN · Álgebra lineal (`algebra_lineal`)

> A slate floor seen from directly above: a very faint chalk square grid, at the edges three
> wooden arrows joined at one corner, sheets of graph paper and a brass lamp's warm circle of
> light. Centre: plain dark slate with the faint grid.

Files: `m-alin-oscuro.png`, `m-alin-claro.png`.

#### M-CDIF · Cálculo diferencial (`calculo_diferencial`)

> A hillside meadow seen from directly above: at the edges the soft contour rings of a rounded
> hill, a brass telescope on a small tripod and a short wooden plank laid against the slope.
> Centre: plain smooth meadow.

Files: `m-cdif-oscuro.png`, `m-cdif-claro.png`.

#### M-CINT · Cálculo integral (`calculo_integral`)

> Farmland seen from directly above: at the left and right edges narrow parallel strips of
> different crops and the paddles of a wooden water wheel by a stream, sacks of grain. Centre:
> plain bare soil.

Files: `m-cint-oscuro.png`, `m-cint-claro.png`.

#### M-CVV · Cálculo en varias variables (`calculo_varias_variables`)

> A large relief map seen from directly above: at the edges carved wooden mountains with painted
> contour rings and a winding blue river, a brass compass. Centre: plain flat parchment.

Files: `m-cvv-oscuro.png`, `m-cvv-claro.png`.

#### M-EDO · Ecuaciones diferenciales (`ecuaciones_diferenciales`)

> An old physics workbench seen from directly above: at the edges a pendulum frame, a coiled
> spring with a brass weight, a copper teapot with a thin wisp of steam and a glass jar with a
> growing plant. Centre: plain dark wood.

Files: `m-edo-oscuro.png`, `m-edo-claro.png`.

#### M-DIAN · DIAN (`DIAN`)

> An office desk seen from directly above: at the edges bound ledgers, manila folders tied with
> string, a calculator with a blank screen and a rubber stamp on an ink pad. Centre: plain green
> desk blotter.

Files: `m-dian-oscuro.png`, `m-dian-claro.png`.

#### M-SENA · SENA (`SENA`)

> A technical workbench seen from directly above: at the edges spanners, calipers, a coiled
> measuring tape, a yellow safety helmet and a small toolbox. Centre: plain brushed steel.

Files: `m-sena-oscuro.png`, `m-sena-claro.png`.

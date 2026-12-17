# Image prompts — Course map backgrounds (one per unit, plus one general)

The course map (`frontend/src/pages/Student/CourseMap.css`, `.lm-stage::before`) draws a
background strip behind the route of steps. Today every course uses the same purple tile of
grass and stones (`frontend/public/map-path-dark.webp` / `map-path-light.webp`). The owner asked
on 2026-12-12 (thread «Ajustar el diseño de la app a tu gusto») to replace it, with one
background per world in its approved era. On 2026-12-14 she asked for more: **the background
changes with every unit**, following where KatIA is in each subject and topic. On 2026-12-16 she
approved the Algebra route after Baghdad: Mexico, Peru, the Southeast Asian islands and ancient
China.

**28 backgrounds × 2 versions (dark interface and light interface) = 56 images, in three
batches** (see the encargo). Each background is one unit's own place, seen from above.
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

## The backgrounds

Each scene below is the unit's place, the same one its KatIA opening image shows, but seen from
directly above with nobody in it. Keep the objects at the left and right edges; the centre is the
plain surface named last in each paragraph.

### Batch 1 — 10th and 11th grade (16 backgrounds)

These maps already show a sign for every unit (N1 … N4), so they come first.

#### M-T10-N1 · Angles and triangles · The Darién coast, around 1510

> Tropical coastal water seen from directly above: clear turquoise shallows, a pale sandbar, a
> river mouth and dark green jungle canopy only at the left and right edges, and the bow of a
> small wooden caravel cut off by one edge, with no figures on deck. A wooden cross-staff and a
> coiled rope float near the other edge. Centre: calm open water with tiny pixel wave marks.

Files: `m-t10-n1-oscuro.png`, `m-t10-n1-claro.png`.

#### M-T10-N2 · Trigonometric functions · The pilot's logbooks

> The pilot's cabin table on a caravel at night, seen from above: dark wood, at the edges an
> open logbook with rows of unreadable ink marks, a short strip of paper with a gentle wave line,
> a brass astrolabe and the warm circle of a hanging lantern's light. Centre: plain dark wood
> with soft grain.

Files: `m-t10-n2-oscuro.png`, `m-t10-n2-claro.png`.

#### M-T10-N3 · Identities and equations · The island observatory, late 1500s

> The stone floor of an observatory room seen from above: large grey flagstones, at the edges
> the brass arc of a great wall quadrant, two thick bound books of tables with unreadable
> columns, a candle and a sliver of starlight from a narrow window. Centre: quiet flagstones.

Files: `m-t10-n3-oscuro.png`, `m-t10-n3-claro.png`.

#### M-T10-N4 · Conics · The orbit of Mars, Prague, early 1600s

> A study table seen from above: at the edges stacks of observation papers tied with ribbon,
> two pins with a loop of string, a small drawn sun with only a short arc of an oval orbit next
> to it, a candle and a faint reddish glow. Centre: plain paper-covered table.

Files: `m-t10-n4-oscuro.png`, `m-t10-n4-claro.png`.

#### M-C11-N1 · Real numbers and inequalities · The calculating machine, London, 1673

> A table covered with green cloth seen from above: at the edges a brass calculating machine
> with a row of dials (no digits) and a side crank, a ruler with fine ticks and a tiny
> screwdriver. Centre: plain cloth.

Files: `m-c11-n1-oscuro.png`, `m-c11-n1-claro.png`.

#### M-C11-N2 · Functions and models · One curve, two grids

> Cream parchment seen from above: near the left edge a corner of a fine square grid, near the
> right edge a corner of concentric circles and rays, a pair of compasses, a pin with a string, an
> ink pot and a sand shaker. Centre: blank parchment.

Files: `m-c11-n2-oscuro.png`, `m-c11-n2-claro.png`.

#### M-C11-N3 · Sequences, limits and continuity · The farm during the plague, 1665

> A rough farmhouse table seen from above: at the edges a row of wooden rod pieces, each half as
> long as the last, a sheet with polygons drawn inside a circle, a candle, a small knife, sawdust
> and a few apple leaves. Centre: plain weathered wood.

Files: `m-c11-n3-oscuro.png`, `m-c11-n3-claro.png`.

#### M-C11-N4 · The derivative · The tangent and the ellipse

> A study table at first light seen from above: at the edges a wooden ramp with a small brass
> ball, the shadow of a pendulum, a half-run sand-glass and a ruler touching a drawn ellipse at a
> single point. Centre: plain wood in pale morning light.

Files: `m-c11-n4-oscuro.png`, `m-c11-n4-claro.png`.

#### M-E10-N1 · Population, sample and reading data · The weekly bills

> A records-office table seen from above: at the edges a basket full of small printed bills
> (unreadable), a few bills scattered loose, a ledger page ruled into empty columns and a corner
> of a wooden pigeon-hole cabinet. Centre: plain pale wood.

Files: `m-e10-n1-oscuro.png`, `m-e10-n1-claro.png`.

#### M-E10-N2 · Measures of central tendency · A regiment's coats

> A tailor's cutting table seen from above: at the edges a rolled cloth measuring tape, folded
> coats of slightly different sizes, chalk and small paper slips sorted into piles of different
> heights. Centre: plain cutting cloth.

Files: `m-e10-n2-oscuro.png`, `m-e10-n2-claro.png`.

#### M-E10-N3 · Position and spread · Ten measurements of one star

> A rooftop observatory floor at night seen from above: at the edges the brass tube of a
> telescope, a board with ten pins clustered along a short line and a red thread, and a few stars
> reflected in a puddle. Centre: quiet dark roof tiles.

Files: `m-e10-n3-oscuro.png`, `m-e10-n3-claro.png`.

#### M-E10-N4 · Probability and random experiments · The interrupted game

> A study table by candlelight seen from above: at the edges two open letters sealed with wax,
> with unreadable handwriting, a game board left mid-game, a pair of dice and two unequal piles
> of coins. Centre: plain dark wood.

Files: `m-e10-n4-oscuro.png`, `m-e10-n4-claro.png`.

#### M-E11-N1 · Designing studies and estimating · The hospital registers

> A bright hospital office desk seen from above: at the edges stacks of registers, a lamp and a
> large sheet with a circular chart of unlabelled coloured wedges. Centre: plain clean desk.

Files: `m-e11-n1-oscuro.png`, `m-e11-n1-claro.png`.

#### M-E11-N2 · Counting techniques · The printing house

> A printer's table seen from above: at the edges a type case with rows of blank metal type
> pieces, a composing stick with a few pieces in a row, an ink roller and spare pieces waiting
> aside. Centre: plain ink-stained wood.

Files: `m-e11-n2-oscuro.png`, `m-e11-n2-claro.png`.

#### M-E11-N3 · Conditional probability and random variables · The pin board

> A workshop table seen from above: at the edges the pegs and small balls of a pin board forming
> a soft bell shape near the bottom, and a two-way wooden tray with balls split between its two
> compartments. Centre: plain workbench.

Files: `m-e11-n3-oscuro.png`, `m-e11-n3-claro.png`.

#### M-E11-N4 · Correlation and regression · Heights of parents and children

> A garden shed floor seen from above: at the edges a board with a rising cloud of pins and a
> taut string through it, a wooden measuring rod, garden tools and a few leaves. Centre: plain
> packed earth.

Files: `m-e11-n4-oscuro.png`, `m-e11-n4-claro.png`.

### Batch 2 — Álgebra básica, the levels already built (7 backgrounds)

The Algebra map has no unit signs yet; the planner groups its steps by level (the node id prefix)
and gives each level its background.

#### M-PREALG-N1 · Number sets · The agora

> The marble floor of an agora seen from above: warm beige slabs, at the edges the bases of
> columns, the top steps of a stone stairway, wax tablets, scrolls and a small wicker basket.
> Centre: plain marble.

Files: `m-prealg-n1-oscuro.png`, `m-prealg-n1-claro.png`.

#### M-PREALG-N2 · Operations · The city of the six operations

> The paved streets of a Greek city seen from above: at the edges roofs of terracotta tiles, a
> granary roof, a mosaic floor corner, a greenhouse of small panes and a quarry edge. Centre: a
> plain stone plaza.

Files: `m-prealg-n2-oscuro.png`, `m-prealg-n2-claro.png`.

#### M-PREALG-N3 · Properties · The factory of properties

> A retro-futurist factory floor seen from above: at the edges brass presses, a casting furnace
> mouth glowing, a conveyor belt corner, gauges and counterweights. Centre: plain riveted metal
> plates.

Files: `m-prealg-n3-oscuro.png`, `m-prealg-n3-claro.png`.

#### M-PREALG-N4 · Divisibility · The port of the polis

> A Greek harbour seen from above: at the edges stone quays, moored wooden ships without crew,
> coiled ropes, amphorae and a few small islands. Centre: calm harbour water.

Files: `m-prealg-n4-oscuro.png`, `m-prealg-n4-claro.png`.

#### M-ALG-N1 · Foundations of algebra · Kemet, the Papyrus of the Four Houses

> A scribe's floor in ancient Egypt seen from above: at the edges rolled papyri, reed pens and an
> ink palette, a corner of a pyramid ramp with stone blocks, a field edge with knotted
> surveyor's cord and an irrigation channel, and a corner of a sculptor's proportion grid. Centre:
> plain sand-coloured papyrus.

Files: `m-alg-n1-oscuro.png`, `m-alg-n1-claro.png`.

#### M-ALG-N2 · Special products · Baghdad, the hall of the dies

> A workbench in the House of Wisdom, 9th century, seen from above: at the edges brass dies and
> moulds, a stamped copper sheet with a geometric border, a tray of punches and an oil lamp.
> Centre: plain dark wood.

Files: `m-alg-n2-oscuro.png`, `m-alg-n2-claro.png`.

#### M-ALG-N3 · Factoring · Baghdad, the caravan warehouse

> A warehouse floor seen from above: at the edges bales and sacks tied with rope, wooden boxes
> nested inside one another, a cargo scale and an inventory board. Centre: plain packed floor.

Files: `m-alg-n3-oscuro.png`, `m-alg-n3-claro.png`.

### Batch 3 — the next Algebra stops and the general background (5 backgrounds)

The owner's route after Baghdad (2026-12-16). The lessons for these stops do not exist yet; the
background waits for them.

#### M-ALG-MEXICO · Algebraic fractions · The Maya calendar

> A carved stone plaza of a Maya city seen from above: at the edges the rim of two interlocking
> stone calendar wheels of different sizes (no readable glyphs), jungle canopy and the top of a
> stepped temple platform. Centre: plain smooth limestone.

Files: `m-alg-mexico-oscuro.png`, `m-alg-mexico-claro.png`.

#### M-ALG-PERU · Equations · The Inca quipu

> A woven Andean cloth seen from above: at the edges a quipu with a main cord and hanging cords
> of different colours with knots, terraced hillside fields and stone walls. Centre: plain woven
> cloth in soft earth tones.

Files: `m-alg-peru-oscuro.png`, `m-alg-peru-claro.png`.

#### M-ALG-ISLAS · Inequalities · The trading canoes of the islands

> Tropical sea between Southeast Asian islands seen from above: at the edges an outrigger canoe
> loaded with baskets and sacks, with no one aboard, palm-covered island shores and coral shallows. Centre: calm
> deep-blue water.

Files: `m-alg-islas-oscuro.png`, `m-alg-islas-claro.png`.

#### M-ALG-CHINA · Linear functions and systems · The Nine Chapters

> A scholar's table in ancient China seen from above: at the edges bundles of bamboo counting
> rods laid out in small groups, bound bamboo-slip books, an ink stone and a brush. Centre: plain
> lacquered wood.

Files: `m-alg-china-oscuro.png`, `m-alg-china-claro.png`.

#### M-G · General (every other course: Semillero, Olimpiada, Saber 11 and the rest)

> A mathematician's drafting board seen from above: a faint square grid, at the edges a brass
> compass, a set square, a protractor and a few light construction circles and triangles drawn in
> thin lines. Centre: plain grid.

Files: `m-g-oscuro.png`, `m-g-claro.png`.

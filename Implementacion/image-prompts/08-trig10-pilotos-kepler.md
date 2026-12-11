# Image prompts — Trigonometry and Analytic Geometry (10th grade) · From the pilots to Kepler (1500–1610)

The first KatIA art for the 10th-grade course `trigonometria`. Until now the course map, its
"Unidad N" cards and its review sheets show no KatIA image at all.

**5 required images:** 1 course cover + 4 unit images, one per level of the content map
(`Implementacion/MAPA_CONTENIDO_10_11.md` § 3). Owner's approval: 2026-12-11 (thread
«Planear las imágenes de KatIA»). The era and the four scenes are the ones the owner approved on
2026-12-08 in [`CATALOGO_ACTIVIDADES_10_11.md`](../CATALOGO_ACTIVIDADES_10_11.md) § 1.

Destination: `frontend/public/leccion/08-trig10/` (PNG here, converted to WebP by
`scripts/optimize_images.py`, AGENTS.md D6). Wiring comes in a later pull request.

---

## Continuity

Greece → Kemet → Baghdad (9th century) → **the age of the sea pilots, 1500–1610**. KatIA has
kept travelling west and forward in time. The 10th grade ends where the 11th grade begins:
*Kepler described the orbits; Newton explained why* (11th grade: [09-pc11-newton-leibniz.md](09-pc11-newton-leibniz.md)).
The visual line does NOT change: architecture, light, materials and wardrobe change.

**Attach before generating:** `referencias/katia-primer-plano-enteros.png` as the IDENTITY
reference, every time, even when another image is attached for continuity
([IDENTIDAD-KATIA.md](IDENTIDAD-KATIA.md)). Never chain only generated images as references.

**Base style (copy verbatim into every prompt):**

`refined educational pixel art, high-quality narrative 16/32-bit style, with visible pixel
clusters, clean pixelated edges, block shading and subtle dithering; NO hyperrealistic digital
painting or smooth illustration. Keep the visual language of the existing assets: KatIA readable
in the foreground/mid-ground, contained scene, few secondary characters, clear teaching objects
on a table, deck or bench, night-blue shadows, warm lamp or sun light, small teal accents on
KatIA's ocular and on brass instruments. Horizontal 16:9 composition for a dark interface, with
KatIA on one third of the frame so the image can be cropped into a wide strip without losing
her.`

**KatIA canonical block (required whenever she appears):** an adult cyborg cat, serene and
Socratic, not a childlike mascot: white face with a rounded adult muzzle, calm and observant
expression, visible green almond-shaped eye on the viewer's RIGHT, teal mechanical ocular with
grey plates on the viewer's LEFT, asymmetric orange/black marking on the forehead and ear,
ear piercings. Her anatomical LEFT arm (viewer's right in a frontal view) is mechanical all the
way through the wrist, hand and articulated fingers; her anatomical RIGHT arm is white fur.
Never end a mechanical forearm in a fur hand; never mirror the face to fix the arms.

**Wardrobe (this world):** a 16th-century sea pilot's outfit — a plain dark-blue wool doublet,
an ivory linen shirt, a short travelling cape with a muted plum lining (the continuity accent),
a leather belt with a small pouch. The doublet's left sleeve is cut open or rolled so the
mechanical arm stays fully visible. Ears uncovered. No armour, no helmet, no sword.

**Secondary characters:** anthropomorphic animals only, never humans: pilot apprentices,
sailors, an astronomer's assistant — bipedal cats with varied coats in period work clothes.
**No historical person is portrayed** (no Tycho, no Kepler, no Galileo as a character): their
presence is told through objects (a mural quadrant, a sheaf of observation tables, an orbit
drawing). No crowds.

**Darién, not conquest (owner, 2026-12-11).** The first unit is about exploring and measuring
a coast, the Darién coast where Santa María la Antigua del Darién was founded in 1510. Show sea,
coast, jungle on the horizon and measurement; never soldiers, weapons, flags planted on land,
chains, captives or a battle. No local people are drawn: the catalogue allows them only with
sources a teacher has checked.

**Period objects are allowed only because there is an image** (catalogue § 2, rule 2): the
astrolabe, the cross-staff (*ballestilla*), the quadrant. Draw each clearly enough to be named
in the lesson.

**Text:** no legible text, number or letter in any language, anywhere in the image. Charts and
tables show unreadable ink marks only.

**Hard rule:** describe the SITUATION, never the SOLUTION. No image shows a computed result or
objects arranged so that the exercise can be solved by counting in the picture.

**Style negatives:** no pirate-movie look, no treasure chests, no galleon battle, no tourist
sunset panorama, no saturated neon, no hard sci-fi, no anime/chibi, no realistic humans, no
smooth digital painting, no turning KatIA into a fully metal cat.

**Palette per unit** (dominant + accent; KatIA's plum accent stays everywhere):

| Unit | Dominant | Accent |
|---|---|---|
| N1 · Angles and triangles | sea blue and sun-bleached wood | brass |
| N2 · Periodic phenomena | night deck indigo | lantern amber |
| N3 · Identities and equations | cold stone grey | candle gold |
| N4 · Conics | deep night blue | Mars red |

---

## T10-00 — Course cover: the pilots' chart room
`t10-00-portada-katia.png` · **16:9 or 3:2** (1536×1024 is fine: the app crops) · **test image of the world (encargo 11)**

> Interior of the chart room of a pilots' school in Seville in the early 1500s, late
> afternoon. A long oak table fills the lower half of the frame. On it lies a large hand-drawn
> sea chart of a tropical coast with a deep gulf, criss-crossed by compass lines and with no
> legible names; a brass astrolabe, a wooden cross-staff, a pair of dividers and a small hourglass
> rest on the chart. KatIA stands on the left third, behind the table, in a dark-blue wool
> doublet, ivory linen shirt and a short cape lined in muted plum, the left sleeve rolled so
> her mechanical arm shows; with the articulated metal fingers of her mechanical hand she holds
> the astrolabe up against the window light, looking through its sight, her teal ocular lit. A
> tabby apprentice cat in a linen shirt leans on the table, watching. Through a tall arched
> window on the right, a river port with two caravels at anchor and a warm, low sun. On a shelf
> in the shadowy background, a celestial globe and rolled charts hint at the astronomers to come.
> Warm sun from the right, night-blue shadow on the left. No legible text, number or letter
> anywhere; the chart's coastline has no labels.

## T10-N1 — Angles and triangles: measuring the Darién coast
`t10-n1-darien-katia.png` · **16:9**

> The deck of a small caravel close to a tropical coast at noon, around 1510. In the distance,
> a green coastline with a river mouth and low jungle hills, and a headland with a single tall
> tree. KatIA stands at the rail in the left third, in her pilot's doublet and plum-lined cape,
> holding a wooden cross-staff to her eye with her mechanical hand, aiming between the horizon
> and the sun. A young grey sailor cat beside her holds a slate ready to note the reading, still
> blank. Short shadows on the deck, a coiled rope, a bucket. The sea is calm and clear blue. No
> soldiers, weapons or flags; no people on the shore. No legible text or numbers.

## T10-N2 — Trigonometric functions and periodic phenomena: the logbooks
`t10-n2-diarios-katia.png` · **16:9**

> The pilot's cabin of a caravel at night, lit by a hanging lantern. On a small table, an open
> logbook whose pages are filled with rows of unreadable ink marks; next to it, a strip of paper
> pinned down by an astrolabe, on which a wavy line rises and falls several times (the height of
> the noon sun across the year), with no axes or numbers. KatIA sits in the left third, tracing
> the wave with the tip of a quill held in her fur hand, her teal ocular lit. Through a small
> round porthole on the right, the moonlit sea and a wooden pier post marked with tide notches,
> the water halfway up. The lantern sways slightly. No legible text or numbers.

## T10-N3 — Identities and equations: the island observatory
`t10-n3-observatorio-katia.png` · **16:9**

> A stone observatory room on a small Danish island in the late 1500s, at night. The right half
> of the frame is dominated by a huge brass quadrant fixed to the wall, its arc catching
> candlelight. On a sturdy table in the foreground lie two thick bound books of tables (pages of
> unreadable columns) and a sheet where two very long rows of ink marks wait to be multiplied —
> still unsolved. KatIA, in the left third, holds one table book open with her mechanical hand
> and points with her fur hand at a column in the other, comparing them. A black-and-white
> assistant cat in a scholar's gown adjusts the quadrant's sight. A narrow window shows stars. No
> historical person, no legible text or numbers.

## T10-N4 — Conics: the orbit of Mars
`t10-n4-orbita-katia.png` · **16:9**

> A study in Prague in the early 1600s, at night, lit by a single candle and a reddish point of
> light (Mars) visible through a window. On a large table, a sheet with a hand-drawn oval orbit
> around a small sun, slightly off-centre, with many small dots along it; beside the sheet, a
> wooden stick standing upright in a dish of sand, and a small cannonball resting on a ruler.
> KatIA, in the left third, holds a loop of string around two pins on the sheet and stretches it
> with her mechanical fingers as if about to trace the oval, her teal ocular glowing. Stacks of
> observation papers tied with ribbon in the background. No historical person, no legible text
> or numbers, no finished labelled diagram.

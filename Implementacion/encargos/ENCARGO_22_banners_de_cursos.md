# Encargo 22 — Banners ilustrados de los cursos (13 imágenes)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma de
los encargos 11 a 21). Planeador: Claude, para la dueña. Entrega: como dice
`Implementacion/encargos/README.md`: rama propia `codex/encargo22-banners`, **un commit por lote**,
push, nunca a `main`, sin pull request.

## Para qué

En la página de cursos, cada tarjeta abre con un banner (`frontend/public/banners/`). Los de los
cursos de colegio y de concurso son hoy un fondo plano con el nombre del curso y una fórmula,
hechos por un script, mientras que todo lo demás de la app ya es pixel art con escenas. Este
encargo los cambia por escenas: **el mundo de cada curso, sin texto**. El nombre del curso ya va
escrito debajo del banner, así que el banner no lleva letras. Pedido por la dueña el 2026-12-22.

Son 13 banners, en dos lotes:

| Lote | Banners |
|---|---|
| 1 | `aritmetica`, `algebra`, `geometria`, `trigonometria`, `precalculo`, `estadistica_10`, `estadistica_11` |
| 2 | `saber11`, `evaluar_para_avanzar_8`, `olimpiada`, `logica`, `conteo_combinatoria`, `probabilidad` |

## Cómo se arma cada prompt

En un solo texto y en este orden:

1. El bloque **Rules for every course banner** de abajo, letra por letra.
2. La escena de su fila en la tabla, letra por letra.

Adjunta como **referencia de estilo** (no de contenido) la imagen de la columna «Referencia» de su
fila, y agrega al final del prompt: `The attached image is a style and palette reference only: do not copy its composition or its characters.`

### Rules for every course banner (copy verbatim)

`refined educational pixel art, high-quality 16/32-bit style, visible pixel clusters, clean
pixelated edges, block shading and subtle dithering; NO hyperrealistic painting or smooth
illustration. This is a WIDE landscape banner for a course card, about 16:7. A calm, wide scene
of a place, with the main objects in the middle band and quiet sky, wall or floor at the top and
the bottom edge, because the card fades the bottom edge and crops the sides on small screens. No
people and no animals: KatIA does not appear, no cat, no figure of any kind. No legible text,
number, numeral, letter, formula or sign anywhere: written marks are unreadable strokes. Warm,
inviting light. No collage, no border, no frame around the picture, no UI, no logo, no watermark.`

### Las escenas

| Archivo | Referencia | Escena (copy verbatim) |
|---|---|---|
| `aritmetica` | `frontend/public/leccion/01-prealg-n1-agora/b01-bienvenida-v4.webp` | `An ancient Greek agora at golden morning: market stalls with baskets of olives and figs, a stone counting table with pebbles in rows, amphorae, columns and a bright blue sky.` |
| `algebra` | `frontend/public/leccion/05-alg-n1-kemet/a00-hub-papiro-katia.webp` | `The bank of the Nile in ancient Egypt at sunset: a scribe's low table with papyrus rolls and balance scales, sacks of grain stacked in equal piles, palm trees, a distant pyramid and the river.` |
| `geometria` | `frontend/public/leccion/hub-destinos/c05-atenas.webp` | `A Greek geometry courtyard at noon: a sand board with compass arcs and straight lines, a wooden compass and straightedge, stone blocks cut into cubes and pyramids, columns and a cypress tree.` |
| `trigonometria` | `frontend/public/leccion/08-trig10/t10-00-portada-katia.webp` | `The Darién coast around 1510 at dusk: a caravel at anchor, a beach with knotted measuring ropes stretched into a triangle, a brass astrolabe and a cross-staff on a chest, a lighthouse on a cliff and the first stars.` |
| `precalculo` | `frontend/public/leccion/09-pc11/c11-00-portada-katia.webp` | `An instrument maker's study in 1670s England by candlelight: a walnut bench with brass dials, a pendulum, rulers with fine ticks, a small telescope by an open window with a curving moonlit road outside.` |
| `estadistica_10` | `frontend/public/leccion/10-estadistica/e-00-portada-katia.webp` | `A records office in the late 19th century: tall shelves of ledgers, a desk with stacked report cards, a bar chart made of wooden blocks of different heights, an oil lamp, ledger brown and paper cream with teal accents.` |
| `estadistica_11` | `frontend/public/leccion/10-estadistica/e-00-portada-katia.webp` | `A print shop in the late 19th century at evening: a hand press, trays of type, sheets with pie and bar charts drying on a line, a board with pins and string forming a cloud of points, amber lamp light.` |
| `saber11` | `frontend/public/leccion/10-estadistica/e-00-portada-katia.webp` | `A quiet Colombian school classroom at dawn before an important exam: wooden desks in rows, a sharpened pencil and an answer sheet with bubbles on the nearest desk, a chalkboard with unreadable chalk strokes, green mountains through the window.` |
| `evaluar_para_avanzar_8` | `frontend/public/leccion/05-alg-n1-kemet/a00-hub-papiro-katia.webp` | `A bright eighth-grade classroom in Colombia at mid-morning: desks with open notebooks, a stack of workbooks, a globe, a window to a school yard with a tree, cheerful pink and magenta accents.` |
| `olimpiada` | `frontend/public/leccion/hub-destinos/c05-atenas.webp` | `A competition hall prepared for a math olympiad: long tables with folded papers and pencils, a podium with three steps holding gold, silver and bronze medals, laurel garlands and warm golden light.` |
| `logica` | `frontend/public/leccion/08-trig10/t10-00-portada-katia.webp` | `A stone labyrinth seen from a low wall at twilight: paths that branch and rejoin, three closed doors with different keyholes, a ring of keys on a hook, lanterns marking the true path, deep red accents.` |
| `conteo_combinatoria` | `frontend/public/leccion/01-prealg-n1-agora/b01-bienvenida-v4.webp` | `A merchant's workshop for counting: a large wooden abacus, bowls of colored beads, strings of beads arranged in different orders, a shelf of boxes in a neat grid, warm afternoon light.` |
| `probabilidad` | `frontend/public/leccion/10-estadistica/e-00-portada-katia.webp` | `A game room by lamplight: a green felt table with dice, coins showing heads and tails, a spinner wheel divided into colored sectors, a bag of colored marbles, a deck of cards fanned out, brown and cream tones.` |

## Antes de guardar, revísala tú

Si falla alguno de estos puntos, se genera otra vez (hasta 3 intentos por banner). Si en 3 intentos
ninguno pasa, guarda el mejor y explica en `duda` qué falla.

- No hay ninguna persona, animal ni gato.
- No hay letras, números, fórmulas ni signos legibles.
- Lo principal de la escena está en la franja del medio: arriba y abajo queda cielo, pared o piso.
- Se lee bien aunque el banner se vea pequeño, a unos 360 px de ancho.

## Salida

En la carpeta `Implementacion/image-prompts/2026-12-22-banners-cursos/`:

- un PNG por banner, con el nombre de la tabla (por ejemplo `aritmetica.png`), de **exactamente
  1536 × 672 px**. Si la herramienta da otra proporción, genera en horizontal y recorta tú al
  centro (por ejemplo con Pillow) hasta 1536 × 672, sin deformar;
- junto a cada PNG, un `.txt` con el mismo nombre que contiene **el prompt exacto**. Su primera
  línea es `Referencia: <ruta de la imagen que adjuntaste>`. Si hubo reintentos, al final van una
  línea `Intentos: N` y, si aplica, `duda: <qué falla>`.

Como máximo 8 MB por PNG. **No** toques `frontend/public/`, `src/` ni el componente del banner: el
planeador pone los banners en la app.

## Verificador

Su verificador está en esta carpeta: `Implementacion/encargos/check_encargo_22.py`. **No lo edites
ni lo copies a la carpeta de salida.** Córrelo desde la raíz del repositorio después de cada lote, y
al final con `--final`:

```bash
python -I Implementacion/encargos/check_encargo_22.py --lote 1
python -I Implementacion/encargos/check_encargo_22.py --final
```

Pon su última línea (la del `OK`) en el mensaje de cada commit.

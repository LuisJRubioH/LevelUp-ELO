# Encargo 21 — Correcciones del encargo 20 (15 imágenes)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma de
los encargos 11 a 20). Planeador: Claude, para la dueña. Entrega: como dice
`Implementacion/encargos/README.md`: rama propia `codex/encargo21-correcciones`, **un commit por
parte**, push, nunca a `main`, sin pull request.

## Para qué

La dueña pidió las correcciones de las imágenes del encargo 20 (2026-12-21). Son dos partes:

| Parte | Qué | Imágenes |
|---|---|---|
| A | Quitar la cruz roja de las imágenes del hospital. Es el emblema protegido de la Cruz Roja y no debe aparecer. Se **edita** cada imagen y no se cambia nada más | 7 |
| B | Rehacer las 8 imágenes del encargo 20 que quedaron flojas, con la escena más precisa | 8 |

## Parte A — Editar: quitar la cruz roja (7)

Para cada imagen, adjunta **la imagen publicada** (la ruta de la tabla) como la imagen que se edita
y pega esta instrucción, letra por letra:

`Edit this exact image locally and keep everything else identical: composition, characters, pose, objects, colours, light and pixel-art style. Remove every red cross symbol (on armbands, caps, aprons, banners, signs, frames and distant buildings) and replace each one with plain cloth or plain wall of the same colour around it; where a sign or banner would be left empty, put a small teal oil lamp drawn as a simple shape instead. No red cross, no plus sign, no medical cross of any colour anywhere. Add nothing else and change nothing else.`

En `e11-n1-hospital-katia` adjunta también, antes que nada, la referencia de identidad de KatIA
(`Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png`) y agrega al final de la
instrucción: `Image 1 is KatIA's identity reference only; image 2 is the edit target. Keep KatIA's face, ocular, shawl and arms exactly as in image 2.`

Las tres trampas del encargo 20 todavía no están en `main`: si no las ves en tu rama, tómalas de
tu propia rama `codex/encargo20-trampas-fichas`.

| Archivo de salida | Imagen que se edita | Formato | Dónde está la cruz |
|---|---|---|---|
| `e11-n1-hospital-katia.png` | `frontend/public/leccion/10-estadistica/e11-n1-hospital-katia.webp` | 16:9, al menos 1400 px de ancho | imagen de la unidad 1 de Estadística 11.° (KatIA en la oficina del hospital): la cruz del estandarte y la de la cofia de la enfermera |
| `e11-e1-macetas.png` | `frontend/public/leccion/escenas-10-11/e11-e1-macetas.webp` | 3:2, al menos 960 px de ancho | dibujo de la parada E11.E1: el cuadro con la cruz roja de la pared |
| `e11-e2-cucharon.png` | `frontend/public/leccion/escenas-10-11/e11-e2-cucharon.webp` | 3:2, al menos 960 px de ancho | dibujo de la parada E11.E2: la cruz del edificio que se ve por la ventana |
| `e11-e3-manzana.png` | `frontend/public/leccion/escenas-10-11/e11-e3-manzana.webp` | 3:2, al menos 960 px de ancho | dibujo de la parada E11.E3: la cruz del edificio que se ve por la ventana |
| `e11-e1-trampa-camas.png` | `Implementacion/image-prompts/2026-12-20-trampas-fichas/e11-e1-trampa-camas.png` | 1:1, al menos 1024 px | error típico de E11.E1: la cruz del estandarte de la puerta |
| `e11-e2-trampa-alfiler.png` | `Implementacion/image-prompts/2026-12-20-trampas-fichas/e11-e2-trampa-alfiler.png` | 1:1, al menos 1024 px | error típico de E11.E2: el brazalete y el estandarte |
| `e11-e3-trampa-cintas.png` | `Implementacion/image-prompts/2026-12-20-trampas-fichas/e11-e3-trampa-cintas.png` | 1:1, al menos 1024 px | error típico de E11.E3: el brazalete y el estandarte |

## Parte B — Rehacer las flojas (8)

Cada prompt se arma como en el encargo 20, en un solo texto y en este orden:

1. El bloque **Rules for every trap picture** de abajo, letra por letra.
2. La línea **The place** de su unidad (tabla de lugares de abajo), letra por letra.
3. La escena nueva de la tabla, letra por letra.

**No se adjunta ninguna referencia.**

### Rules for every trap picture (copy verbatim)

`refined educational pixel art, high-quality 16/32-bit style, visible pixel clusters, clean
pixelated edges, block shading and subtle dithering; NO hyperrealistic painting or smooth
illustration. This is a small SQUARE 1:1 picture for the "typical mistake" card of a study sheet.
KatIA does not appear: draw no white cat with a teal ocular or a mechanical arm. Tight framing on
the object or the moment, contained scene, at most one figure; any figure is an anthropomorphic
animal (a bipedal cat in plain period work clothes of the place below), never a human and never a
historical person. The picture shows the moment just before the mistake is noticed, or its quiet
consequence: never the correction and never the right result. No legible text, number, numeral or
letter anywhere: written marks are unreadable strokes. Nothing in the picture can be counted to
solve the exercise. Keep the background simple and the light low so the main object reads clearly
when the picture is shown small, about 240 px wide. No collage, no border, no UI, no watermark, no
anime or chibi.`

### The place

| Archivo | The place (copy verbatim) |
|---|---|
| `t10-o2-trampa-escuadra` | `The place: the Darién coast around 1510, aboard a caravel and on the shore: sea, beach, a lighthouse, sun-bleached wood, knotted cords and brass instruments (astrolabe, cross-staff). Palette: sea blue and sun-bleached wood, brass accents, night-blue shadows, warm sun or lamp light.` |
| `t10-i3-trampa-reparto` | `The place: a stone observatory on a northern island around 1580: a great brass quadrant on the wall, sheaves of observation tables, candles, a stove. Palette: cold stone grey, candle gold, small teal accents.` |
| `t10-g7-trampa-cono` | `The place: a study and its garden in Prague in the early 17th century: soil beds, wooden stakes and cords, orbit drawings, a small telescope. Palette: deep night blue, Mars red, small teal accents.` |
| `c11-r2-trampa-cintas` | `The place: an instrument maker's workshop in London, 1673: polished walnut benches, brass dials, rulers with fine ticks, ribbons, small balances. Palette: polished walnut, brass, night-blue shadows.` |
| `c11-l3-trampa-puerta` | `The place: the upstairs room and yard of an English stone farmhouse in 1665: rough wooden tables, sawn wood, a lane and a fence, candles. Palette: farmhouse stone and straw, candle gold, night-blue shadows.` |
| `e10-d3-trampa-reglas` | `The place: a small rooftop observatory at night: a brass telescope, a board with pins and a red thread, rulers. Palette: ledger brown and paper cream, deep night blue, teal accents.` |
| `e10-p2-trampa-racha` | `The place: a study by candlelight with an interrupted game: a game board, dice, coins, two letters sealed with wax, a coat rail by the door. Palette: ledger brown and paper cream, teal accents.` |
| `e11-r3-trampa-nube` | `The place: a garden shed turned into a measuring room: a wall board with a cloud of pins and a string, a measuring rod, jugs, a pond and an ice-cream cart outside. Palette: ledger brown and paper cream, amber accents.` |

### Las escenas nuevas

| Archivo | Qué fallaba | Escena nueva (copy verbatim) |
|---|---|---|
| `t10-o2-trampa-escuadra.png` | la escuadra quedó de pie, no apoyada en la arena | `Ropes on the sand form a triangle with one clearly wide, open corner. A cat lays a carpenter's right-angle square FLAT on the sand inside that wide corner; the two arms of the square clearly do not reach along the two ropes, and the cat looks sure that it fits.` |
| `t10-i3-trampa-reparto.png` | no se ven las dos reglas siguiendo el arco | `On a table lies a large brass quadrant seen from above. Two short straight brass rulers are laid end to end along its curved edge; their straight line leaves the curve, and the tip of the second ruler sticks out clearly past the arc. A cat nods at them.` |
| `t10-g7-trampa-cono.png` | las dos ramas de la pieza se tocan en el centro | `A wooden cutout made of two SEPARATE open curves facing away from each other, with clear empty space between them (they never touch). A cat tries to fit this cutout into a closed oval frame on the wall, where it plainly does not belong.` |
| `c11-r2-trampa-cintas.png` | no se ve el corte de extremo a extremo | `Two ribbons, one red and one blue, are pinned along a long ruled line; they overlap only in a short middle stretch, where one lies over the other. A cat holds up a single long paper strip it has just cut, covering both ribbons from the start of the red one to the end of the blue one.` |
| `c11-l3-trampa-puerta.png` | el hueco parece una puerta entreabierta | `A closed wooden farmhouse gate with exactly one vertical plank missing in its middle, leaving a narrow gap; the gate itself is shut. A cat turns back from it, while through that narrow gap the lane clearly goes on beyond.` |
| `e10-d3-trampa-reglas.png` | solo se ve una regla | `TWO rulers lie side by side on the table: one with widely spaced marks, one with tightly packed marks. A cat ties a string from a mark on one ruler to the mark right next to it on the other, as if they meant the same length.` |
| `e10-p2-trampa-racha.png` | no se ve la racha de resultados iguales | `A long row of identical coins lies along the edge of the game board, every coin showing the same face: a long run. A cat pushes its whole pile of coins to the opposite side of the board, sure the next toss must come out the other way.` |
| `e11-r3-trampa-nube.png` | los alfileres parecen caer en vez de estar clavados | `On a wall board, pins are firmly pushed in and stay still, forming a tight, steep line that falls from top left to bottom right. A cat waves the board off dismissively, a loose string hanging from its paw.` |

## Antes de guardar, revísala tú

Si falla alguno de estos puntos, se genera otra vez (hasta 3 intentos por imagen). Si en 3
intentos ninguna pasa, guarda la mejor y explica en `duda` qué falla.

- **Parte A:** no queda ninguna cruz (ni roja, ni de otro color, ni un signo más) y todo lo demás es
  igual a la imagen original: mismos personajes, misma pose, mismos objetos, mismo encuadre.
- **Parte B:** lo que la escena nueva pide se ve con claridad aunque la imagen se muestre pequeña.
- En todas: sin texto, números ni letras legibles; en la Parte B, KatIA no aparece.

## Salida

En la carpeta `Implementacion/image-prompts/2026-12-21-correcciones/`:

- los PNG con los nombres de las tablas;
- junto a cada PNG, un `.txt` con el mismo nombre que contiene **el prompt exacto**. En la Parte A,
  su primera línea es `Imagen editada: <ruta de la imagen que se editó>`. En la Parte B, su primera
  línea es `Sin referencia adjunta`. Si hubo reintentos, al final van una línea `Intentos: N` y, si
  aplica, `duda: <qué falla>`.

Formato: el de la tabla de cada imagen, como máximo 8 MB. **No** toques `frontend/public/`, `src/`
ni las fichas: el planeador reemplaza las imágenes en la app.

## Verificador

Su verificador está en esta carpeta: `Implementacion/encargos/check_encargo_21.py`. **No lo edites
ni lo copies a la carpeta de salida.** Córrelo desde la raíz del repositorio después de cada parte,
y al final con `--final`:

```bash
python -I Implementacion/encargos/check_encargo_21.py --final
```

Pon su última línea (la del `OK`) en el mensaje de cada commit.

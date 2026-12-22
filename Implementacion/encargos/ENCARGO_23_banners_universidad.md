# Encargo 23 — Banners ilustrados de los cursos de universidad y de concurso público (7 imágenes)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma de
los encargos 11 a 22). Planeador: Claude, para la dueña. Entrega: como dice
`Implementacion/encargos/README.md`: rama propia `codex/encargo23-banners`, **un solo commit**,
push, nunca a `main`, sin pull request.

## Para qué

El encargo 22 cambió los banners de los cursos de colegio y de concurso por escenas sin texto. Quedan
7 tarjetas con el banner viejo hecho por script (nombre del curso en letras de píxel y una fórmula):
los cursos de universidad y los de preparación para concursos públicos. Este encargo las cambia por
escenas del mismo estilo que las del encargo 22, para que la página de cursos se vea pareja. Pedido
por la dueña el 2026-12-22.

## Cómo se arma cada prompt

Igual que en el encargo 22, en un solo texto y en este orden:

1. El bloque **Rules for every course banner** de abajo, letra por letra.
2. La escena de su fila en la tabla, letra por letra.

Adjunta como **referencia de estilo** (no de contenido) la imagen de la columna «Referencia» de su
fila: es el banner del encargo 22 que está en tu propia rama `codex/encargo22-banners`, en
`Implementacion/image-prompts/2026-12-22-banners-cursos/`. Agrega al final del prompt:
`The attached image is a style and palette reference only: do not copy its composition or its characters.`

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

Ninguna escena lleva el nombre, el escudo ni el logo de una institución real.

| Archivo | Referencia | Escena (copy verbatim) |
|---|---|---|
| `algebra_lineal` | `precalculo.png` | `A university study room at night: a large slate board covered with grids of unreadable chalk marks in neat rows and columns, wooden models of arrows pointing out from one corner in three directions, a desk with graph paper, a brass lamp.` |
| `calculo_diferencial` | `precalculo.png` | `A hillside observatory terrace at dawn: a winding road climbs a smooth curved hill, a brass telescope points at the slope, a small wooden ramp touches the curve at one point like a tangent, mist in the valley below.` |
| `calculo_integral` | `precalculo.png` | `A riverside mill at sunset: a field divided into many thin vertical strips of different crops under a gently curving hill line, a water wheel, sacks of grain lined up by height, warm golden light.` |
| `calculo_varias_variables` | `trigonometria.png` | `A mountain landscape seen from a high balcony at noon: rolling peaks and valleys like a surface, a relief model of the same mountains carved in wood on a table, contour lines painted on it, a compass and a map with unreadable marks.` |
| `ecuaciones_diferenciales` | `estadistica_11.png` | `An old physics workshop by lamplight: a swinging pendulum, a cooling teapot with a thin wisp of steam, a spring with a weight bouncing, a jar of growing plants by the window, brass and wood instruments.` |
| `DIAN` | `saber11.png` | `A quiet public office prepared for a civil service exam at morning: rows of wooden desks with answer sheets and pencils, tall shelves of folders and ledgers, a calculator and a stack of forms on the nearest desk, green mountains through the window.` |
| `SENA` | `evaluar_para_avanzar_8.png` | `A bright technical training workshop: workbenches with tools, a lathe, measuring tapes and calipers, a laptop with a blank screen, safety helmets on hooks, a window to a green campus, warm daylight.` |

## Antes de guardar, revísala tú

Si falla alguno de estos puntos, se genera otra vez (hasta 3 intentos por banner). Si en 3 intentos
ninguno pasa, guarda el mejor y explica en `duda` qué falla.

- No hay ninguna persona, animal ni gato.
- No hay letras, números, fórmulas, signos, escudos ni logos legibles.
- Lo principal de la escena está en la franja del medio: arriba y abajo queda cielo, pared o piso.
- Se lee bien aunque el banner se vea pequeño, a unos 360 px de ancho.

## Salida

En la carpeta `Implementacion/image-prompts/2026-12-22-banners-universidad/`:

- un PNG por banner, con el nombre de la tabla (por ejemplo `algebra_lineal.png`), de **exactamente
  1536 × 672 px**. Si la herramienta da otra proporción, genera en horizontal y recorta tú al
  centro (por ejemplo con Pillow) hasta 1536 × 672, sin deformar;
- junto a cada PNG, un `.txt` con el mismo nombre que contiene **el prompt exacto**. Su primera
  línea es `Referencia: <ruta de la imagen que adjuntaste>`. Si hubo reintentos, al final van una
  línea `Intentos: N` y, si aplica, `duda: <qué falla>`.

Como máximo 8 MB por PNG. **No** toques `frontend/public/`, `src/` ni el componente del banner: el
planeador pone los banners en la app.

## Verificador

Su verificador está en esta carpeta: `Implementacion/encargos/check_encargo_23.py`. **No lo edites
ni lo copies a la carpeta de salida.** Córrelo desde la raíz del repositorio al final:

```bash
python -I Implementacion/encargos/check_encargo_23.py --final
```

Pon su última línea (la del `OK`) en el mensaje del commit.

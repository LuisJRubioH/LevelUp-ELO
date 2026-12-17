# Encargo 12 — Fondos nuevos para el mapa del curso (uno por unidad y uno general)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada.
Planeador: el hilo «Ajustar el diseño de la app a tu gusto». Entrega: ver
[`README.md`](README.md) de esta carpeta.

## Para qué

El mapa del curso tiene detrás del camino de pasos una franja de pasto y piedras moradas, la
misma en todos los cursos. La dueña pidió el 2026-12-12 cambiarla por un fondo propio de cada
mundo, y el 2026-12-14 fue más allá: **el fondo cambia en cada unidad**, según dónde está KatIA en
cada materia y tema. El 2026-12-16 aprobó la ruta de Álgebra después de Bagdad: México, Perú, las
islas del sudeste asiático y China.

Son **28 fondos**, cada uno en versión oscura y clara: **56 imágenes**, en tres lotes. Se entrega
un lote completo antes de empezar el siguiente.

Este encargo va **después del 11** si el 11 no está terminado: las portadas de KatIA siguen
primero.

## Qué hacer

Los prompts están en [`12-fondos-mapa.md`](../image-prompts/12-fondos-mapa.md). Lee primero
«How the app uses the image». Cada prompt se pega en este orden, en un solo texto:

1. El bloque **Base style**, letra por letra.
2. El bloque **Dark version** o **Light version**, según el archivo.
3. La escena del fondo (el párrafo citado con `>`).

No se adjunta la referencia de KatIA: en estos fondos **no aparece KatIA**.

| Lote | Qué cubre | Fondos | Archivos |
|---|---|---|---|
| 1 | 10.° y 11.°: Trigonometría, Precálculo y cálculo, Estadística 10.° y 11.°, unidades N1 a N4 | 16 | `m-t10-n1-oscuro.png` … `m-e11-n4-claro.png` |
| 2 | Álgebra básica, los niveles ya construidos: Grecia (ágora, ciudad, fábrica, puerto), Kemet y Bagdad (troqueles, caravana) | 7 | `m-prealg-n1-…` a `m-prealg-n4-…`, `m-alg-n1-…` a `m-alg-n3-…` |
| 3 | Las paradas de Álgebra que vienen (México, Perú, islas, China) y el fondo general | 5 | `m-alg-mexico-…`, `m-alg-peru-…`, `m-alg-islas-…`, `m-alg-china-…`, `m-g-…` |

Cada fondo lleva dos archivos, `-oscuro.png` y `-claro.png`; los nombres exactos están bajo cada
escena del archivo de prompts.

## Antes de guardar, revísala tú

Si falla alguno de estos puntos, se genera otra vez (hasta 3 intentos por imagen). Si en 3
intentos ninguna pasa, guarda la mejor y explica en `duda` qué falla.

- Vista **desde arriba**: no hay cielo, horizonte, edificios ni figuras de pie.
- El **centro** (el 60 % del ancho) está tranquilo: poco contraste y casi sin detalle. No hay un
  camino ni una línea que baje por el medio.
- No hay personas, animales, KatIA, letras, números ni texto legible.
- La versión oscura es oscura de verdad (un texto blanco encima se leería) y la clara es clara.
- Las dos versiones de un mismo fondo muestran la misma escena.

## Salida

En la carpeta `Implementacion/image-prompts/2026-12-16-fondos-por-unidad/`:

- los PNG del lote, con los nombres del archivo de prompts;
- junto a cada PNG, un `.txt` con el mismo nombre que contiene **el prompt exacto** que dio esa
  imagen. Si hubo reintentos, al final van una línea `Intentos: N` y, si aplica,
  `duda: <qué falla>`.

Formato del PNG: **vertical**, proporción 2:3 (1024×1536 está bien): mínimo 1000 px de ancho,
alto entre 1,3 y 1,7 veces el ancho, y como máximo 8 MB. **No** se ponen en `frontend/public/`:
el planeador las revisa, las vuelve repetibles y las conecta cuando la dueña las apruebe.

## Lo que no se toca

Lo de siempre (README). Además, los archivos de `image-prompts/` que no sean tu carpeta de
salida. Si un prompt te parece mal, dilo en el `.txt` con `duda:`.

## Verificador

```bash
python -I Implementacion/encargos/check_encargo_12.py
```

Sin `--final` revisa lo que haya. Con `--final --lote N` exige las imágenes de ese lote; con
`--final` solo, las 56.

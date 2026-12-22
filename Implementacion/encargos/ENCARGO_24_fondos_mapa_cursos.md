# Encargo 24 — Fondos del mapa para los cursos que usan el fondo general (26 imágenes)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma de
los encargos 11 a 23). Planeador: Claude, para la dueña. Entrega: como dice
`Implementacion/encargos/README.md`: rama propia `codex/encargo24-fondos`, **un commit por lote**,
push, nunca a `main`, sin pull request.

## Para qué

El encargo 12 le dio a cada unidad de 10.° y 11.° y a cada nivel de Álgebra básica su propio fondo
en el mapa del curso. Los demás cursos (Aritmética, Geometría, Semillero, Saber 11, Evaluar para
avanzar, Probabilidad, los de universidad, DIAN y SENA) siguen todos sobre el mismo fondo general
`m-g`, el tablero de dibujo. Este encargo le da a cada uno su fondo propio, uno por curso, para que
el mapa se vea tan distinto como ya se ven sus banners.

Son **13 fondos**, cada uno en versión oscura y clara: **26 imágenes**, en dos lotes. Se entrega un
lote completo antes de empezar el siguiente.

## Qué hacer

Los prompts están en [`24-fondos-mapa-cursos.md`](../image-prompts/24-fondos-mapa-cursos.md). Lee
primero «How the app uses the image». Cada prompt se pega en este orden, en un solo texto:

1. El bloque **Base style**, letra por letra.
2. El bloque **Dark version** o **Light version**, según el archivo.
3. La escena del fondo (el párrafo citado con `>`).

No se adjunta ninguna referencia de KatIA: en estos fondos **no aparece KatIA**. Para el estilo
puedes mirar los fondos ya hechos del encargo 12 en `frontend/public/mapa/` (solo mirar, no copiar
su composición).

| Lote | Qué cubre | Fondos | Archivos |
|---|---|---|---|
| 1 | Cursos de colegio: Aritmética, Geometría, Semillero, Saber 11, Evaluar para avanzar 8.°, Probabilidad | 6 | `m-arit-…` a `m-prob-…` |
| 2 | Universidad y concurso: Álgebra lineal, Cálculo diferencial, Cálculo integral, Varias variables, Ecuaciones diferenciales, DIAN, SENA | 7 | `m-alin-…` a `m-sena-…` |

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

En la carpeta `Implementacion/image-prompts/2026-12-22-fondos-por-curso/`:

- los PNG del lote, con los nombres del archivo de prompts;
- junto a cada PNG, un `.txt` con el mismo nombre que contiene **el prompt exacto** que dio esa
  imagen. Si hubo reintentos, al final van una línea `Intentos: N` y, si aplica,
  `duda: <qué falla>`.

Formato del PNG: **vertical**, proporción 2:3 (1024×1536 está bien): mínimo 1000 px de ancho,
alto entre 1,3 y 1,7 veces el ancho, y como máximo 8 MB. **No** toques `frontend/public/`, `src/`
ni el código del mapa: el planeador pone los fondos en la app.

## Verificador

Su verificador está en esta carpeta: `Implementacion/encargos/check_encargo_24.py`. **No lo edites
ni lo copies a la carpeta de salida.** Córrelo desde la raíz del repositorio al terminar cada lote:

```bash
python -I Implementacion/encargos/check_encargo_24.py --final --lote 1
python -I Implementacion/encargos/check_encargo_24.py --final
```

Pon su última línea (la del `OK`) en el mensaje del commit de cada lote.

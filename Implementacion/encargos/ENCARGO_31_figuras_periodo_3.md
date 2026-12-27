# Encargo 31 — Figuras del tercer periodo para Trigonometría 10.° y Precálculo y cálculo 11.° (por lotes)

Para: el agente constructor, **en Codex**. Es un encargo de **figuras**: dibujar con
`scripts/figuras_saber11.py` (el mismo de los encargos 27, 29 y 30), conectar cada figura a su pregunta
y regenerar los bancos. Planeador: Claude, para la dueña. Entrega: rama propia
`codex/encargo31-figuras`, **un commit por lote**, push después de cada commit, nunca a `main`, sin
pull request: el planeador revisa y abre el PR para Luis.

**Después de cada commit, haz `git push -u origin codex/encargo31-figuras` y comprueba que la rama
aparezca en GitHub** (`git ls-remote origin codex/encargo31-figuras` debe mostrar el commit nuevo).
Si no puedes hacer push, dilo en tu respuesta y entrega un zip por lote con los archivos que
cambiaron, como en el encargo 29.

## Para qué

El tercer periodo de la dueña trae «Identidades y ecuaciones trigonométricas» en Trigonometría 10.°
y «Límites y continuidad» en Precálculo y cálculo 11.°. De sus 132 preguntas, solo 7 tienen figura.
Casi todo el tema es algebraico, así que el planeador escogió solo las 14 en las que un dibujo
ayuda de verdad (triángulos de referencia, el círculo unitario, rieles, una rampa, una marea, una
pelota que rebota, polígonos inscritos, un rectángulo con error de medida y la bisección) y dejó
aquí la **especificación exacta** de cada figura. Pedido por la dueña el 2026-12-26 («Figuras del
periodo 3»).

**El texto de las preguntas no cambia.** El id de una pregunta nueva sale de su tema, su enunciado y
sus opciones; si cambias una letra, la pregunta cambia de id y la vieja queda retirada. Solo se
agrega la figura. Ninguna figura trae la respuesta: lo que se pide va con letra.

## Los lotes

Cada lote es un archivo `Implementacion/encargos/encargo31/loteN.json` con:

- `carpeta_img`: dónde van los PNG, `items/source/mapa_10_11/nuevos/img` (de ahí los convierten a
  WebP los scripts de los bancos);
- `figures`: una figura por archivo, todas del tipo `plano`. **No hay ningún tipo ni primitiva
  nueva**;
- `asignacion`: qué pregunta recibe cada figura. Cada fila trae `id`, `fuente` (el archivo donde
  vive la pregunta), `image` (el PNG) y `inicio` (los primeros 60 caracteres del enunciado, para
  que confirmes que es ella). Las filas de `trigonometria_base.json` traen además `image_url`.

Hay dos lotes, en este orden:

| Lote | Curso | Preguntas | De qué |
|---|---|---|---|
| 1 | Trigonometría 10.° | 10 | triángulos de referencia, círculo unitario, rieles, tirante, rampa, proyectil y marea |
| 2 | Precálculo y cálculo 11.° | 4 | pelota que rebota, polígonos inscritos, error de medida y bisección |

El script del planeador que escribió cada lote está al lado (`loteN_planeador.py`, con
`comun_planeador.py`): es para revisar, no lo corras ni lo cambies.

## En cada lote

Trabaja **en tu copia completa del repositorio**, en la rama `codex/encargo31-figuras`, nunca en
una copia parcial: los bancos de Olimpiada se arman con todas las fichas, y en una copia a la que le
falten archivos marcan preguntas como retiradas.

1. Dibuja las figuras del lote:

   ```bash
   python scripts/figuras_saber11.py Implementacion/encargos/encargo31/loteN.json
   ```

   Mira cada figura antes del commit: los textos no deben montarse unos sobre otros ni salirse del
   dibujo. Si pasa, **no cambies el script ni el lote**: sigue y dilo en el mensaje del commit
   (archivo y texto), y el planeador lo ajusta en el lote.

2. Conecta cada figura a su pregunta, según la `asignacion`:
   - si `fuente` es `items/source/mapa_10_11/trigonometria_base.json`, agrega a la pregunta con ese
     `id` la clave `"image_url"` con el valor de la fila, **al final** de la pregunta;
   - si `fuente` está en `items/source/mapa_10_11/nuevos/`, esas preguntas no tienen `id` escrito:
     encuéntrala con `src.domain.bank.nuevos_10_11.new_id(curso, tema, enunciado, opciones)` (curso
     `TRIGONOMETRIA_COURSE` si su `grade` es 10, `PRECALCULO_COURSE` si es 11), comprueba que su
     enunciado empieza con `inicio` y agrega `"image": <image>` **al final** de la pregunta.

   Reescribe cada archivo con el mismo formato que tenía (la misma sangría, `ensure_ascii=False`,
   finales de línea LF y el mismo final de archivo, con o sin salto de línea). El diff de cada fuente
   debe ser solo esa línea nueva y la coma de la anterior.

3. Regenera y comprueba, desde la raíz:

   ```bash
   python scripts/build_trigonometria_bank.py
   python scripts/build_precalculo_bank.py
   python scripts/build_olympiad_bank.py
   python scripts/update_id_manifest.py
   python scripts/build_trigonometria_bank.py --check
   python scripts/build_precalculo_bank.py --check
   python scripts/build_olympiad_bank.py --check
   ADMIN_PASSWORD=testadmin123 python -m pytest tests/unit tests/api -q -p no:cacheprovider
   python scripts/check_traceability.py
   ```

   Los dos primeros escriben los WebP en `items/assets/trigonometria/` y `items/assets/precalculo/`;
   los de Olimpiada 10.° y 11.° copian esas preguntas con su figura. `update_id_manifest.py` no debe
   agregar ningún id nuevo: si agrega alguno, cambiaste el texto de una pregunta. Las pruebas ocupan
   espacio en disco: si se cortan por falta de espacio, dilo en el commit en vez de un resumen.
   Cualquier otro fallo: no lo tapes, explícalo en el commit.

**No** cambies el texto, las opciones ni la respuesta de ninguna pregunta, ni otras preguntas, ni
`scripts/`, ni `frontend/`, ni `src/`.

## Verificador

`Implementacion/encargos/check_encargo_31.py`. **No lo edites.** Córrelo desde la raíz al terminar
cada lote:

```bash
python -I Implementacion/encargos/check_encargo_31.py --lote N   # N es el número del lote
```

Pon su última línea (la del `OK`) y el resumen de las pruebas (`N passed`) en el mensaje del commit.
Mensaje de cada commit: «Encargo 31 lote N: <de qué> (M figuras)».

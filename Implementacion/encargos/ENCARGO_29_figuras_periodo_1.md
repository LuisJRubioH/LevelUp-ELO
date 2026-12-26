# Encargo 29 — Figuras del primer periodo para Trigonometría 10.° y Precálculo y cálculo 11.° (por lotes)

Para: el agente constructor, **en Codex**. Es un encargo de **código y figuras**: dibujar con el
script que escribiste en el encargo 27, conectar cada figura a su pregunta y regenerar los bancos.
Planeador: Claude, para la dueña. Entrega: rama propia `codex/encargo29-figuras`, **un commit por
lote**, push después de cada commit, nunca a `main`, sin pull request: el planeador revisa y abre el
PR para Luis.

**Después de cada commit, haz `git push -u origin codex/encargo29-figuras` y comprueba que la rama
aparezca en GitHub** (`git ls-remote origin codex/encargo29-figuras` debe mostrar una línea). Si no
puedes hacer push, deja la rama lista y entrega el bundle como en el encargo 27.

## Para qué

Las clases de la dueña empiezan el 18 de enero con la unidad 1 de cada curso: «Ángulos y resolución
de triángulos» en Trigonometría 10.° y «Números reales y desigualdades» en Precálculo y cálculo 11.°.
De sus 139 preguntas, solo 10 tienen figura. El planeador escogió 38 en las que un dibujo ayuda de
verdad (sombras, escaleras, ángulos de elevación, sectores, poleas, intervalos en la recta real) y
dejó aquí la **especificación exacta** de cada figura. Pedido por la dueña el 2026-12-26 («Figuras
del periodo 1»).

**El texto de las preguntas no cambia.** El id de una pregunta nueva sale de su tema, su enunciado y
sus opciones; si cambias una letra, la pregunta cambia de id y la vieja queda retirada. Solo se
agrega la figura.

## Los lotes

Cada lote es un archivo `Implementacion/encargos/encargo29/loteN.json` con:

- `carpeta_img`: dónde van los PNG, `items/source/mapa_10_11/nuevos/img` (de ahí los convierten a
  WebP los scripts de los bancos);
- `figures`: una figura por archivo, todas del tipo `plano` del encargo 27 (Partes A2 a A6). **No
  hay ningún tipo ni primitiva nueva**;
- `asignacion`: qué pregunta recibe cada figura. Cada fila trae `id`, `fuente` (el archivo donde
  vive la pregunta), `image` (el PNG) y `inicio` (los primeros 60 caracteres del enunciado, para
  que confirmes que es ella). Las filas de `trigonometria_base.json` traen además `image_url`.

Hay cuatro lotes, en este orden:

| Lote | Curso | Preguntas | De qué |
|---|---|---|---|
| 1 | Trigonometría 10.° | 9 | ángulos de elevación y depresión |
| 2 | Trigonometría 10.° | 10 | triángulos rectángulos en situaciones y Pitágoras |
| 3 | Trigonometría 10.° | 10 | triángulos especiales, sectores, poleas, engranajes y carrusel |
| 4 | Precálculo y cálculo 11.° | 9 | recta real, intervalos, valor absoluto y conjuntos numéricos |

El script del planeador que escribió cada lote está al lado (`loteN_planeador.py`, con
`comun_planeador.py`): es para revisar, no lo corras ni lo cambies.

## Parte A · El dibujante sabe a qué carpeta va (solo en el lote 1)

En `scripts/figuras_saber11.py`, si el lote trae `carpeta_img`, las figuras se dibujan (y `--check`
compara) en esa carpeta, relativa a la raíz del repositorio; si no la trae, sigue siendo
`items/source/saber11/img`. Una `carpeta_img` absoluta o que salga del repositorio (con `..`)
termina con error. Agrega a `tests/unit/scripts/test_figuras_saber11.py` una prueba de cada caso.
No cambies nada más del script.

## Parte B · En cada lote

1. Dibuja las figuras del lote:

   ```bash
   python scripts/figuras_saber11.py Implementacion/encargos/encargo29/loteN.json
   ```

   Mira cada figura antes del commit: los textos no deben montarse unos sobre otros ni salirse del
   dibujo. Si pasa, no cambies las coordenadas del lote: ajusta el margen o el tamaño del texto en
   el script y dilo en el commit.

2. Conecta cada figura a su pregunta, según la `asignacion`:
   - si `fuente` es `items/source/mapa_10_11/trigonometria_base.json`, agrega a la pregunta con ese
     `id` la clave `"image_url"` con el valor de la fila, **al final** de la pregunta;
   - si `fuente` está en `items/source/mapa_10_11/nuevos/`, esas preguntas no tienen `id` escrito:
     encuéntrala con `src.domain.bank.nuevos_10_11.new_id(curso, tema, enunciado, opciones)` (curso
     `TRIGONOMETRIA_COURSE` si su `grade` es 10, `PRECALCULO_COURSE` si es 11), comprueba que su
     enunciado empieza con `inicio` y agrega `"image": <image>` **al final** de la pregunta.

   Reescribe cada archivo con el mismo formato que tenía (la misma sangría, `ensure_ascii=False` y
   el mismo final de archivo, con o sin salto de línea). El diff de cada fuente debe ser solo esa
   línea nueva y la coma de la anterior.

3. Regenera y comprueba, desde la raíz:

   ```bash
   python scripts/build_trigonometria_bank.py
   python scripts/build_precalculo_bank.py
   python scripts/build_olympiad_bank.py
   python scripts/update_id_manifest.py
   python scripts/build_trigonometria_bank.py --check
   python scripts/build_precalculo_bank.py --check
   python scripts/build_olympiad_bank.py --check
   ADMIN_PASSWORD=testadmin123 python -m pytest tests -q -p no:cacheprovider
   python scripts/check_traceability.py
   ```

   Los dos primeros escriben los WebP en `items/assets/trigonometria/` y `items/assets/precalculo/`;
   los de Olimpiada 10.° y 11.° copian esas preguntas con su figura. `update_id_manifest.py` no debe
   agregar ningún id nuevo: si agrega alguno, cambiaste el texto de una pregunta. Deben pasar todas.
   Cualquier fallo: no lo tapes, explícalo en el commit.

**No** cambies el texto, las opciones ni la respuesta de ninguna pregunta, ni otras preguntas, ni
`frontend/`, ni `src/`. Si una figura no se puede dibujar como dice su especificación, dibújala lo
más cerca posible y explícalo en el commit.

## Verificador

`Implementacion/encargos/check_encargo_29.py`. **No lo edites.** Córrelo desde la raíz al terminar
cada lote:

```bash
python -I Implementacion/encargos/check_encargo_29.py --lote N   # N es el número del lote
```

Pon su última línea (la del `OK`) y el resumen de las pruebas (`N passed`) en el mensaje del commit.
Mensaje de cada commit: «Encargo 29 lote N: <de qué> (M figuras)».

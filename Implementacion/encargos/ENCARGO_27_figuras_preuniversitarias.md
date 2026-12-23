# Encargo 27 — Figuras y código de las preguntas preuniversitarias de Saber 11 (por lotes)

Para: el agente constructor, **en Codex**. Este encargo es sobre todo **código**: dibujar figuras
matemáticas exactas con un script, cargar las preguntas al banco de Saber 11 y probarlo. Planeador:
Claude, para la dueña. Entrega: rama propia `codex/encargo27-figuras`, **un commit por lote**, push
después de cada commit, nunca a `main`, sin pull request: el planeador revisa y abre el PR para Luis.

**Después de cada commit, haz `git push -u origin codex/encargo27-figuras` y comprueba que la rama
aparezca en GitHub** (`git ls-remote origin codex/encargo27-figuras` debe mostrar una línea).

## Para qué

El PR #316 llevó al banco de Saber 11 las preguntas preuniversitarias que se podían escribir solo con
texto. Quedaron fuera unas cien porque necesitan una tabla, un diagrama o una gráfica. El planeador
las adapta (datos y redacción cambiados, cada respuesta comprobada) y deja aquí, por lotes, el texto
de cada pregunta y la **especificación exacta** de su figura. Tú escribes el código que dibuja esas
figuras, las cargas al banco y lo pruebas. Pedido por la dueña el 2026-12-22 («dale una tarea más
larga, con código si hace falta»).

## Los lotes

Cada lote es un archivo `Implementacion/encargos/encargo27/loteN.json` con:

- `archivo_banco`: el archivo de `items/source/saber11/` donde van sus preguntas;
- `items`: las preguntas, **ya escritas y validadas**: cópialas tal cual, sin cambiar ni una letra;
- `figures`: una figura por archivo, con su tipo (`kind`) y sus datos.

Hoy existen el **lote 1** (14 preguntas de estadística, 7 figuras), el **lote 2** (11 preguntas de
geometría, 9 figuras de un tipo nuevo, `plano`: ver la Parte A2) y el **lote 3** (9 preguntas de
álgebra y cálculo, 4 figuras, con los agregados de la Parte A3) y el **lote 4** (12 preguntas de
estadística, 11 figuras, con los agregados de la Parte A4) y el **lote 5** (9 preguntas de álgebra y
cálculo, 7 figuras, con los agregados de la Parte A5) y el **lote 6** (7 preguntas de álgebra y
cálculo, 6 figuras, con los agregados de la Parte A6) y el **lote 7** (8 preguntas de geometría,
5 figuras, sin nada nuevo que programar). El planeador agregará los siguientes
en esta misma carpeta y te pasará la frase. Haz solo los lotes que existan, en orden. El script del planeador que
escribió y comprobó cada lote está al lado (`loteN_planeador.py`): es para revisar, no lo corras ni
lo cambies.

## Parte A · El dibujante (solo en el lote 1)

Escribe `scripts/figuras_saber11.py`:

```bash
python scripts/figuras_saber11.py Implementacion/encargos/encargo27/lote1.json          # dibuja
python scripts/figuras_saber11.py Implementacion/encargos/encargo27/lote1.json --check  # comprueba
```

- Dibuja cada figura del lote en `items/source/saber11/img/<file>` con **matplotlib** (ya está en
  `requirements.txt`; backend `Agg`). No agregues dependencias.
- `--check` dibuja en una carpeta temporal y termina con error si algún PNG no es idéntico byte a
  byte al que está en `img/`. Para eso el dibujo debe ser determinista: guarda con
  `metadata={"Software": None}` y sin fechas.
- Tipos que debe saber dibujar (los datos de cada uno están en el JSON):
  - `table`: tabla con encabezado en negrita y bordes finos; `bold_first_column` pone en negrita la
    primera columna; `title` va debajo, a la derecha, en negrita (como «Tabla» en los cuadernillos).
  - `bar_panels`: varias gráficas de barras pequeñas en una cuadrícula de 2 columnas, cada una con su
    `label` encima en negrita, los mismos ejes (`x_label`, `y_label`, de 0 a `y_max` con marcas
    enteras) y las `categories` en el eje x. Un valor 0 no dibuja barra.
  - `boxplot`: un solo diagrama de caja vertical con los cinco valores dados (`low`, `q1`, `q2`,
    `q3`, `high`) **tal como vienen** (en el lote 1 uno es un error a propósito: no lo corrijas), eje
    y de 0 a `y_max` con marcas enteras y rejilla suave, y cada etiqueta de `labels` a la derecha de
    su línea, en cursiva.
  - `venn3`: tres círculos que se cortan, dentro de un rectángulo, con el nombre de cada conjunto
    (`sets`) fuera de su círculo y el número de cada región (`regions`: `a`, `b`, `c` solo en uno;
    `ab`, `ac`, `bc` en dos; `abc` en los tres) dentro de su región.
  - `venn3_and_bar_panels`: el `venn3` arriba y los `bar_panels` debajo, en una sola imagen.
- Estilo para todas: fondo blanco, líneas negras, barras gris oscuro (`#4d4d4d`), texto en la fuente
  DejaVu Sans de matplotlib, nada de colores. Ancho entre 1000 y 1600 px, legible a 360 px de ancho
  (texto de al menos 12 pt a 100 dpi). Sin el enunciado ni las opciones dentro de la figura.
- Un tipo desconocido termina con error y dice cuál.

Pruebas en `tests/unit/scripts/test_figuras_saber11.py`: que cada tipo dibuja un PNG con un ejemplo
pequeño, que dibujar dos veces da los mismos bytes, que un tipo desconocido falla y que `--check`
detecta un PNG cambiado.

## Parte A2 · El plano (en el lote 2)

Agrega al mismo `scripts/figuras_saber11.py` dos tipos más. Son para figuras de geometría: el
planeador ya calculó todas las coordenadas, así que el script solo dibuja lo que dice la lista, sin
hacer geometría por su cuenta.

- `plano`: una figura con `xlim` y `ylim` (los límites del dibujo, en unidades de la figura),
  `primitives` (lo que se dibuja, **en el orden de la lista**: lo que va después queda encima) y,
  opcionales, `caption` y `axes`.
  - La misma escala en x y en y (un círculo se ve redondo). Ancho de **1200 px**; el alto sale de la
    proporción entre `ylim` y `xlim`, más el espacio del `caption` si lo hay. Sin ejes ni marco,
    salvo que venga `axes`.
  - `caption`: texto en negrita, centrado debajo del dibujo (como «Figura» en los cuadernillos).
  - `axes` (`step`, `grid`, `x_label`, `y_label`): plano cartesiano. Con `grid`, una rejilla gris
    clara cada `step`, **debajo** de todo. Los ejes x e y con flecha en el extremo positivo, los
    números de cada `step` (sin el 0, con el signo menos tipográfico «−») y las etiquetas
    `x_label` al final del eje x y `y_label` al final del eje y, **encima** de las primitivas.
- `plano_panels`: varias `plano` en una cuadrícula de `columns` columnas, cada una con su `label`
  encima en negrita (por ejemplo «Gráfica 1»), sus propios `xlim`, `ylim` y `primitives`, y la
  misma escala en todas. Ancho total de 1200 px.

Primitivas (las coordenadas son pares `[x, y]`; los ángulos, en grados, contra el reloj desde el eje
x positivo; los rellenos son `none`, `gris` = `#a6a6a6`, `claro` = `#d9d9d9` o `blanco` = `#ffffff`,
todos con borde negro; `dashed: true` hace el trazo de rayas):

| `type` | Datos | Qué dibuja |
|---|---|---|
| `polygon` | `points`, `fill`, `dashed` | un polígono cerrado |
| `circle` | `center`, `r`, `fill`, `dashed` | un círculo |
| `sector` | `center`, `r`, `from`, `to`, `fill` | un sector circular (con sus dos radios) |
| `arc` | `center`, `r`, `from`, `to` | un arco suelto, para marcar un ángulo (trazo un poco más fino) |
| `ellipse` | `center`, `width`, `height`, `from` y `to` opcionales (0 y 360 si faltan), `dashed` | una elipse o un arco de elipse, sin relleno (la boca de un cilindro) |
| `segment` | `from`, `to`, `dashed` | un segmento |
| `point` | `at` | un punto negro relleno, siempre encima de las líneas |
| `text` | `at`, `text`, `ha`, `va` (como en matplotlib; `center` si faltan), `bold`, `italic`, `size` (14 si falta), `box` | un texto; lo que va entre `$…$` es *mathtext* de matplotlib; `\n` parte líneas; con `box`, un recuadro blanco de borde negro |
| `dimension` | `from`, `to`, `offset`, `text` | una cota: la línea de `from` a `to` corrida en `offset`, con una rayita perpendicular en cada extremo y `text` en el medio, sobre un fondo blanco que corta la línea |

Líneas negras de unos 1,6 pt (las cotas y los arcos, más finas), texto en DejaVu Sans como en el
lote 1. Una primitiva desconocida termina con error y dice cuál. Agrega a
`tests/unit/scripts/test_figuras_saber11.py` un ejemplo pequeño de `plano`, uno con `axes`, uno de
`plano_panels` y la prueba de que una primitiva desconocida falla.

Mira cada figura antes del commit: los textos no deben montarse unos sobre otros ni salirse del
dibujo. Si pasa, no cambies las coordenadas del lote: ajusta el tamaño del texto o el margen en el
script y dilo en el commit.

## Parte A3 · Curvas y gráficas pequeñas (en el lote 3)

Tres agregados al dibujante, con su prueba cada uno:

- Primitiva `polyline` (`points`, `dashed`): una línea abierta que une los puntos en orden, del mismo
  grosor que los segmentos. Sirve para las gráficas de funciones: el planeador ya calculó los
  puntos y los dejó dentro de los límites del dibujo.
- `axes` acepta `label_every`: escribe el número solo en una de cada `label_every` marcas (1 si
  falta; con 2, los pares). `x_label` y `y_label` pueden traer *mathtext* (`$x$`).
- Cada panel de `plano_panels` puede traer su propio `axes`, igual que un `plano`.
- En `table`, una celda con texto vacío (`""`) se dibuja vacía, con sus bordes.

## Parte A4 · Tablas en grupo y barras con números (en el lote 4)

- Tipo nuevo `table_panels`: varias tablas pequeñas en una cuadrícula de `columns` columnas, cada
  una con su `label` encima en negrita (por ejemplo «Tabla 1»). Todas usan el mismo `header`
  (en negrita) y cada panel trae sus `rows`. Mismo estilo que `table`, sin `title` debajo.
- `bar_panels` (y la parte de barras de `venn3_and_bar_panels`) acepta dos datos opcionales:
  `y_step`, la distancia entre marcas del eje y (1 si falta; en el lote 4 hay una con `y_max` 800 y
  `y_step` 100), y `show_values`, que escribe el valor de cada barra encima de ella.
- Un `label` de panel puede ser largo («Gráfica 1: escenario 1»): que no se salga del panel.

## Parte A5 · Ejes sin números y relleno negro (en el lote 5)

- Relleno nuevo `negro` (`#000000`), para las escalas gráficas de los mapas.
- `axes` acepta `numbers`: con `false` no escribe ningún número en los ejes, solo las flechas y
  las etiquetas (`true` si falta). Si además `grid` es `false`, no hay rejilla.
- Las marcas y los números de los ejes van en los **múltiplos** de `step` (…, −2, −1, 1, 2, …),
  aunque `xlim` o `ylim` empiecen en un número que no lo sea (por ejemplo −3,5).

## Parte A6 · Puntos vacíos, regiones y ejes con otros números (en el lote 6)

- `point` acepta `open`: con `true` el punto es un círculo vacío (relleno blanco, borde negro, del
  mismo tamaño que el relleno). Así se marca un extremo que no pertenece a la gráfica. Un punto
  vacío también va encima de las líneas.
- `polygon` acepta `edge`: con `false` el polígono no tiene borde, solo el relleno (para sombrear
  una región sin tapar la línea de rayas que la limita).
- `axes` acepta `x_ticks` y `y_ticks`: listas de pares `[posición, "texto"]`. Si vienen, el eje
  escribe esos textos en esas posiciones en vez de sus números (sirve cuando el planeador escaló un
  eje: en la figura una unidad vale 25 inscritos y la marca dice «25»). La rejilla sigue en los
  múltiplos de `step`.

## Parte B · Las preguntas, en cada lote

1. Dibuja las figuras del lote con el script.
2. Agrega las `items` del lote al final de su `archivo_banco` (si no existe, créalo como
   `{"items": [...]}`), copiadas tal cual.
3. Regenera y comprueba, desde la raíz:

   ```bash
   python scripts/build_saber11_bank.py
   python scripts/update_id_manifest.py
   python scripts/build_saber11_bank.py --check
   python scripts/figuras_saber11.py Implementacion/encargos/encargo27/loteN.json --check
   ADMIN_PASSWORD=testadmin123 python -m pytest tests -q -p no:cacheprovider
   python scripts/check_traceability.py
   ```

   Deben pasar todas. Si una prueba cuenta las preguntas del banco de Saber 11 o de un tema, cámbiale
   solo ese número y dilo en el commit. Si `check_traceability.py` pide algo por el script nuevo, haz
   lo que pide sin tocar las especificaciones de otros. Cualquier otro fallo: no lo tapes, explícalo
   en el commit.

**No** cambies el texto de ninguna pregunta, ni otras preguntas del banco, ni `frontend/`. Si una
figura no se puede dibujar como dice su especificación, dibújala lo más cerca posible y explícalo en
el commit.

## Verificador

`Implementacion/encargos/check_encargo_27.py`. **No lo edites.** Córrelo desde la raíz al terminar
cada lote:

```bash
python -I Implementacion/encargos/check_encargo_27.py --lote N   # N es el número del lote
```

Pon su última línea (la del `OK`) y el resumen de las pruebas (`N passed`) en el mensaje del commit.

# Encargo 07 — Etiquetar la demanda de los ítems heredados de 10.° y 11.°

Para: el agente constructor. Planeador: la sesión que mantiene
[`MAPA_CONTENIDO_10_11.md`](../MAPA_CONTENIDO_10_11.md) (§ 4, prioridad 3: «etiquetar con
demanda los heredados; tarea del constructor, reglas fijas; el planeador decide las dudas»).
Entrega: ver [`README.md`](README.md) de esta carpeta. Puedes hacerlo antes, después o entre
lotes del encargo 06: no se tocan.

## Para qué

Las preguntas nuevas (encargo 03 y siguientes) traen su **demanda**: rutina, interpretación,
modelación o argumentación. Las **204 heredadas** de los dos cursos del mapa no la tienen, así que
hoy no se puede medir el equilibrio de Saber 11 (unas 34 % de interpretación, 43 % de formulación
y ejecución, 23 % de argumentación) en ningún tema heredado, ni decidir dónde faltan preguntas que
no sean rutina. Este encargo es como el 01: leer y clasificar con reglas fijas, **sin tocar
ningún banco**.

| Banco | Ítems sin demanda | Grado |
|---|---|---|
| `items/bank/trigonometria.json` | 103 (`trig1` … `trig104`, sin el retirado `trig92`) | 10 |
| `items/bank/precalculo_calculo.json` | 101 (`PC11-q21` …, `PC11-cd_q41` …) | 11 |

La lista exacta la calcula el verificador: son los ítems no retirados cuyo `tags` no trae ninguna
de `Rutina`, `Interpretación`, `Modelación`, `Argumentación`.

## Salida

Archivo `items/source/mapa_10_11/demanda_existentes.json`: una lista JSON, un objeto por ítem, en
el orden en que aparecen en su banco (primero Trigonometría, luego Precálculo y cálculo):

```json
{"id": "trig1", "banco": "trigonometria", "tema": "Triángulo rectángulo",
 "demanda": "rutina", "duda": null}
```

- `id`, `banco`, `tema`: copiados del banco, letra por letra (`tema` es el `topic` del ítem; va
  para que el planeador lea la lista por tema sin abrir el banco).
- `demanda`: `rutina`, `interpretacion`, `modelacion` o `argumentacion` (sin tilde), por las
  reglas de abajo.
- `duda`: `null` si la regla decide; si ninguna decide o dos chocan, pon tu mejor opción en
  `demanda` **y** una frase en `duda` diciendo cuál es el choque. Si ves un error en el ítem (la
  clave mal, un enunciado que no se entiende), anótalo en `duda` con el prefijo `ERROR:`.
- UTF-8, `ensure_ascii=False`, `indent=1`.

Puedes entregar por partes (por ejemplo, primero Trigonometría): el verificador sin `--final`
acepta que falten los del final, pero no huecos en el medio.

## Reglas (en este orden; la primera que encaja decide)

Lo que se clasifica es **lo que el estudiante tiene que hacer para responder**, no el tema ni lo
difícil que sea.

1. **Argumentación** — hay que juzgar algo dicho, no producir un resultado: «¿es cierto que…?»,
   «¿cuál de las afirmaciones es verdadera (o falsa)?», «¿en qué paso está el error?», «¿cuál
   razón justifica…?», «¿siempre se cumple…?», o elegir entre opciones que son afirmaciones o
   razones y no valores.
2. **Modelación** — hay un contexto (un objeto, una persona, una medida con unidades) y para
   responder hay que **plantear** el modelo que el enunciado no da escrito: la ecuación, la
   función o el triángulo. Ej.: «Una escalera de 5 m se apoya…», «un globo sube a 2 m/s…» (tasas
   relacionadas), «se quiere cercar un terreno con el mayor área…».
3. **Interpretación** — hay que **leer** una representación o pasar de una a otra, sin plantear un
   modelo nuevo: una gráfica, una tabla o una figura (o su descripción), una notación que se
   traduce (desigualdad ↔ intervalo, grados ↔ posición en el plano), el significado de un valor
   en su contexto («¿qué representa f′(3) = 5?»), o un contexto que ya trae la fórmula escrita y
   pide leerla.
4. **Rutina** — todo lo demás: aplicar un procedimiento a datos dados en símbolos (calcula,
   deriva, convierte, simplifica, resuelve, halla el límite), y recordar una definición o un
   enunciado («el criterio de la segunda derivada establece que…»).

Casos que se repiten en estos bancos:

| Enunciado | Demanda | Por qué |
|---|---|---|
| «Un triángulo rectángulo tiene catetos 3 y 4. ¿Cuánto mide su hipotenusa?» | rutina | el triángulo ya está dado; solo se aplica Pitágoras |
| «¿Cuál es el valor de sen 270°?», «Convierte 11π/6 a grados» | rutina | procedimiento sobre un dato simbólico |
| «¿Cuál es el rango de y = cos x?» | rutina | recordar una propiedad; no hay gráfica que leer |
| «Desde lo alto de un faro de 40 m se ve un barco con un ángulo de depresión de 30°…» | modelación | hay que plantear el triángulo |
| «La tasa de cambio promedio de f(x) = x³ en [1, 3] es:» | rutina | la fórmula está dada; se aplica |
| «La función (x² − 4)/(x − 2) tiene en x = 2 una discontinuidad de tipo:» | rutina | se clasifica con el procedimiento de siempre |
| «Según la gráfica de f, ¿en qué intervalo f′ < 0?» | interpretación | hay que leer la gráfica |

## Verificar

```bash
python -I Implementacion/encargos/check_encargo_07.py            # cada parte
python -I Implementacion/encargos/check_encargo_07.py --final    # al terminar: los 204
```

Imprime el reparto por tema. **No hay metas de reparto**: el resultado es el que es, y para eso
se mide. Si un tema sale 100 % rutina, está bien que salga así.

## Qué no hacer

- No editar `items/bank/`, `items/id_manifest.json`, `src/`, `scripts/`, `tests/` ni los archivos
  de esta carpeta. El planeador lleva la demanda al banco con su generador.
- No corregir enunciados ni claves: anótalo en `duda` con `ERROR:`.
- No inventar otra demanda ni dejar el campo vacío: si dudas, tu mejor opción y `duda`.

# Revisión de la primera entrega del constructor

Planeador, 2026-12-09. Rama revisada: `codex/008-source-10-11-saber11` (7 commits, 2026-12-08),
**fusionada** en `claude/quirky-cerf-4zdhsb`. Desde aquí, trabaja sobre esa rama (o una nueva
creada desde ella): ahí están los encargos, los verificadores y el generador de Saber 11.

## Resultado

| Encargo | Verificación | Contenido | Estado |
|---|---|---|---|
| 01 — asignar temas (223 filas) | `check_encargo_01.py` original (SHA-256 `8042928b…`): **OK**, 12 dudas | 4 dudas eran errores reales del banco; las otras 8, decididas abajo | aceptado |
| 02 — Saber 11, lote 1 (60) | el generador: 60 preguntas, 0 errores | las 60 claves resueltas a mano, todas correctas; las 6 imágenes coinciden con su enunciado; proporción 33/43/23 % como el Icfes | aceptado: **ya está en el banco** (`items/bank/saber11_matematicas.json`, curso en el catálogo) |
| 03 — reales (30) | `check_encargo_03.py`: 30/30 | las 30 claves resueltas a mano, todas correctas | aceptado |

Buen trabajo. Encontraste cuatro preguntas del banco que hoy están en producción y estaban mal.

## Los 4 errores del banco (ya corregidos por el planeador)

- **trig3** (8 y √64) y **trig65** (1/√3 y √3/3) tenían dos opciones correctas. La equivalente pasa a
  ser un error nombrado: √136 (sumar los cuadrados) y √3/2 (confundir cot con sen).
- **trig98**: la clave pasa de 18,66 a 18,67.
- **trig92**: la altura es 75,8 m y ninguna opción la tenía. Queda **retirada** y la reemplaza
  **trig104**. En tu próxima entrega de la asignación, agrega su fila: `N1 · Triángulo rectángulo ·
  ángulos de elevación y depresión`. trig92 conserva su fila.

## Las otras 8 dudas

| id | Decisión |
|---|---|
| trig12, trig21 | como propusiste: Triángulo rectángulo · razones trigonométricas |
| trig99 | como propusiste: suma y diferencia de ángulos (el ángulo triple sale de sen(2x + x)) |
| q29 | **cambia**: N4 · La derivada · definición y recta tangente. Lo que se pregunta es la derivada; el límite es la herramienta |
| q39, q91 | como propusiste |
| cd_q55 | como propusiste: Funciones · clasificación y propiedades |
| q86 | **cambia de subtema**: Límites y continuidad · continuidad (pregunta la definición de continuidad) |

Aplica los dos cambios en tu archivo `asignacion_existentes.json` y borra el campo `duda` de las 12
filas. Si lo vuelves a pasar por `check_encargo_01.py`, la respuesta debe ser `OK: 224 filas, 0 con
duda`.

## Para los próximos lotes

1. **Encargo 03**: faltan **oblicuángulos (20)** y **cónicas (40)**. Las cónicas son el tema que
   más falta (0 en el banco).
2. **Saber 11, lote 2**: el lote 1 no tiene **ninguna pregunta de 1600 o más**, y el encargo pide
   algunas difíciles. En el lote 2:
   - al menos 8 preguntas de 1400–1700;
   - los subtemas que quedaron con 1 o 2 preguntas llegan a 3 cada uno;
   - más preguntas de argumentación con un procedimiento ajeno que hay que revisar.

   Los cinco subtemas con una sola pregunta son: representación de datos, conjuntos, conteos,
   coordenadas cartesianas, paralelismo y perpendicularidad.
3. **Contextos menos forzados.** En reales 02 #1 y 02 #9 el contexto está puesto para que encaje la
   desigualdad: una distancia «−4» y un «exceso positivo respecto a 4 horas». Una modelación debe
   salir de una situación donde la desigualdad aparece sola, como la tolerancia de un disco en
   02 #3. Por ahora se aceptan.
4. **Encargos 04 y 05**, como dice el README.

Las preguntas de Saber 11 ya publicadas no se editan: una corrección es una pregunta nueva (id
nuevo) y la vieja queda retirada (spec 008 FR-061). Si ves un error en una, dilo con `"duda"` en
una copia nueva y el planeador decide.

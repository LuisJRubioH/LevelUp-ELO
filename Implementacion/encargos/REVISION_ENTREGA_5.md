# Revisión de la quinta entrega del constructor (encargo 07: demanda de los heredados)

Planeador, 2026-12-11. Revisado: el commit `94d8cd2` de `codex/008-constructor-demand`, traído con
su autoría sobre `main`. Ese commit dejaba 14 dudas de clasificación para el planeador; aquí están
decididas.

## Resultado

| Lote | Verificación | Estado |
|---|---|---|
| `items/source/mapa_10_11/demanda_existentes.json` | `check_encargo_07.py --final`: **OK (completo): 204 de 204 ítems, 0 con duda** | **aceptado**; la demanda todavía no está en el banco (ver «Lo que falta») |

**Formato.** La entrega venía envuelta en un objeto con hashes, `rationale` y la fila de `trig92`
(retirado). El encargo pide una lista con exactamente `id`, `banco`, `tema`, `demanda`, `duda`, y
el verificador no la aceptaba. La convertí sin cambiar ninguna demanda salvo las 8 de abajo; quité
la fila de `trig92` (retirado, no se etiqueta). La propuesta original con sus razones queda en
`docs/sdd/constructor-delivery-07.json`.

**Reparto final** (204 activos): rutina 183, modelación 20, argumentación 1, interpretación 0.

## Las 14 dudas

La regla que decidió casi todas: **recordar una definición o un teorema es rutina** (regla 4: «el
criterio de la segunda derivada establece que…»), y **la interpretación necesita algo que leer**:
una gráfica, una tabla, una figura, una notación que se traduce o un valor en su contexto. Leer un
coeficiente de una fórmula dada es aplicar la regla de siempre, como el rango de cos x de la tabla
del encargo.

| id | Pregunta (resumen) | Propuesta | Decisión | Por qué |
|---|---|---|---|---|
| trig35 | período de y = sen 2x | rutina | **rutina** | como propusiste: T = 2π/\|b\| sobre una fórmula dada |
| trig42 | amplitud de y = 3 cos x | rutina | **rutina** | como propusiste: leer el coeficiente es la regla |
| trig64 | rango de y = cos x | rutina | **rutina** | es el ejemplo de la tabla del encargo |
| trig84 | faro, elevación 10°, 500 m | modelación | **modelación** | como propusiste; además corregí el enunciado (abajo) |
| PC11-q39 | ¿es \|x\| diferenciable en 0? | rutina | **rutina** | como propusiste: la propiedad de una función dada, con la prueba de siempre; no hay afirmación ajena que juzgar (a diferencia de q91, «¿es cierto que **toda** función continua…?», que sí es argumentación) |
| PC11-q89 | ¿es continua la función a trozos en 1? | rutina | **rutina** | como propusiste: igual que q39 |
| PC11-cd_q53 | vértice de (x−3)² + 1 | interpretación | **rutina** (cambia) | leer h y k de la forma canónica es la misma clase de lectura que el período o la amplitud (trig35, trig42); si una es rutina, las tres |
| PC11-q120 | cono r = h/2, dV/dt = 5 | modelación | **rutina** (cambia) | el enunciado ya da escritas las dos relaciones (V y r = h/2); la regla 2 pide plantear un modelo que **no** está escrito. Es el mismo caso que q114 (globo con V dada), que propusiste como rutina |
| PC11-q122 | la derivada representa geométricamente… | interpretación | **rutina** (cambia) | recordar la definición; no hay un valor en contexto que leer (no es «¿qué representa f′(3) = 5?») |
| PC11-q126 | dos números con suma 20 y producto máximo | modelación | **rutina** (cambia) | la regla 2 exige un contexto (objeto, persona, medida con unidades); aquí el enunciado ya es matemático y la función objetivo es el producto que nombra |
| PC11-q128 | punto de y = √x más cercano a (3, 0) | modelación | **rutina** (cambia) | igual que q126: sin contexto; la distancia es la fórmula de siempre |
| PC11-q132 | un punto de inflexión es donde… | interpretación | **rutina** (cambia) | recordar la definición |
| PC11-q135 | si f′ > 0, f es… | interpretación | **rutina** (cambia) | recordar un teorema |
| PC11-q136 | si f″ < 0, la gráfica es… | interpretación | **rutina** (cambia) | recordar un teorema; es casi el ejemplo de la regla 4 |

Se mantiene como modelación q127 (rectángulo de perímetro 40 con área máxima): hay una figura con
una medida y el área en función de un lado no está escrita. Ese es el borde entre q126/q128 y q127.

## Corrección de enunciado: trig84

Viste bien la ambigüedad. Con «desde una distancia de 500 m», 500 m puede leerse como la línea de
visión; entonces la altura sería 500 · sen 10° ≈ 86,8 m, y la opción `86.6 m` queda a 0,2 m de esa
lectura. La clave `88.16 m` es 500 · tan 10° ≈ 88,163: supone distancia horizontal. El enunciado
pasa a decirlo:

> Desde un barco que está a $500$ m de la base de un faro, se ve la parte más alta del faro con un
> ángulo de elevación de $10°$. ¿Cuál es la altura del faro?

Mismo id, misma clave y opciones (como trig98 en la revisión 1). Cambia en
`trigonometria_base.json`, `items/bank/trigonometria.json` y las dos copias de olimpiada;
`build_trigonometria_bank.py --check`, `build_olympiad_bank.py --check` y `validate_bank.py` dan OK.
El `content_sha256` de trig84 en `constructor-delivery-07.json` ya no coincide: es esperado.

## Lo que muestra el resultado

Ningún heredado es de interpretación, y uno solo es de argumentación. Los heredados son casi todo
rutina (90 %); la modelación está en Triángulo rectángulo (14) y Aplicaciones de la derivada (6).
Las preguntas de interpretación y argumentación tienen que salir de las nuevas (encargos 05, 06 y
siguientes), no de reetiquetar.

## Lo que falta (planeador)

- Llevar la demanda al banco como etiqueta (`Rutina`, `Modelación`, `Argumentación`) en los 204
  ítems y sus copias, con el generador de cada banco.

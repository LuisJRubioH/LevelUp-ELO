# Mapa de contenido de Estadística 10.° y 11.° — v0 (spec, borrador)

Fecha: 2026-12-11 · Estado: **borrador para revisión de la dueña**, con los supuestos de § 6; [E1]
confirmado (dos cursos) y § 4 entregado el mismo día (spec 008 ES, revisión en
[`encargos/REVISION_ESTADISTICA_1.md`](encargos/REVISION_ESTADISTICA_1.md)) ·
Lo abre el supuesto [S4] de [`MAPA_CONTENIDO_10_11.md`](MAPA_CONTENIDO_10_11.md), que dejó
Estadística fuera «hasta que el dueño lo pida» (pedido el 2026-12-11). Parte de
[`MALLAS_10_11_BRECHAS_Y_MAPA.md`](MALLAS_10_11_BRECHAS_Y_MAPA.md): § 1 (DBA literales), § 2 (brechas
A9, A10, B1, B2, C6) y § 3 (periodos propuestos para Estadística 10.° y 11.°).

Sigue la forma del mapa de trigonometría y cálculo: un **id estable por subtema**, su **objetivo**
con el DBA que lo pide, sus **prerrequisitos**, la **meta** y la **brecha**. Es un documento aparte
para no tocar las tablas de `MAPA_CONTENIDO_10_11.md` § 3, que la ruta del mapa lee y que CI
compara con las listas cerradas **[E2]**.

---

## 0. Por qué ahora

- **Saber 11 le da a Estadística el 35–40 % de la prueba**, tanto como a Álgebra y cálculo
  juntos (MALLAS § 1.3). Nombra: estimación del error; varianza, percentiles, mediana y
  correlación; combinaciones y permutaciones.
- **La app no tiene un curso Colegio de estadística.** Hoy solo hay `probabilidad`
  (universitario, 100 ítems, casi todos «recuerda la fórmula») y el tema «Estadística» del curso
  Saber 11 (42 ítems).
- **El DBA 9 de 11.° (correlación) no tiene ninguna pregunta** en ningún curso de la app salvo
  dos de Saber 11; el DBA 8 de 10.° (muestreo y lectura crítica), cuatro.

---

## 1. Estado verificado (2026-12-11)

Medido en `main` sobre `items/bank/saber11_matematicas.json` y `items/bank/probabilidad.json`.
La asignación ítem → subtema, hecha a mano por el planeador, está en
[`items/source/estadistica_10_11/copias.json`](../items/source/estadistica_10_11/copias.json).

- **107 ítems caben en algún subtema**: los 42 de «Estadística» de Saber 11 y 65 de los 100 de
  `probabilidad`. Los otros 35 de `probabilidad` son de universidad (distribuciones continuas,
  Poisson, geométrica, función generadora, Chebyshev, teorema central del límite) y no entran.
- **Los de Saber 11 son buenos**: contexto, competencia ya etiquetada, 30 de 42 con dificultad
  ≥ 1100 y 11 de argumentación.
- **Los de `probabilidad` son casi todos rutina** («$P(A|B) =$», «$\binom{10}{3} =$»): sirven de
  calentamiento, no para llegar a la meta **[E3]**.
- **Sin nada en el banco**: E10.M1, E10.D3, E11.E1. Con una sola pregunta: E10.C3, E11.R1, E11.R2,
  E11.R4, E11.E3.
- `items/bank/semillero/probabilidad_semillero_10|11.json` (14 + 14) y el tema «Conteo y
  probabilidad» de Olimpiada 11.° (25) no se cuentan: son bancos de otro propósito **[E5]**.

---

## 2. Convenciones

- **Cursos** **[E1]**: dos cursos Colegio nuevos, `estadistica_10` («Estadística 10.°») y
  `estadistica_11` («Estadística 11.°»), uno por hoja de la malla. Un nivel (`N1`–`N4`) por
  periodo y un tema por nivel, con el nombre del nivel.
- **Id de subtema**: `E10` o `E11`, una letra por tema y un número (`E11.R3` = 11.°, correlación,
  covarianza y correlación). Como [S1] del otro mapa, el id vive aquí, no en los ítems **[E2]**.
- **Objetivo**: «el estudiante…» + verbo observable, con el DBA (V.2) o la fuente que lo pide.
- **Prerrequisitos**: ids de este mapa; `ALG` = la ruta de Álgebra básica.
- **Copiable** = ítems del banco que caben en el subtema: «Saber 11 + `probabilidad`».
- **Meta**: 6 por subtema, 7 donde Saber 11 insiste **[E4]**. Además, por subtema y como en el otro
  mapa: **al menos 2 ítems ≥ 1100** y **como máximo la mitad de rutina**.
- **Dif.** = copiables con dificultad ≥ 1100.
- **Falta** = meta − lo que se puede copiar, contando de `probabilidad` como máximo la mitad de la
  meta (son rutina) **[E3]**.

---

## 3. El mapa

### 10.° — Estadística 10.°

**N1 · Población, muestra y lectura de datos** (periodo 1; DBA 8 de 10.°)

*Apartado de entrada — preguntarle a unos pocos* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E10.M0_preguntarle_a_unos_pocos.md`](fichas_10_11/E10.M0_preguntarle_a_unos_pocos.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E10.M0 | preguntarle a unos pocos | ve por qué una muestra bien escogida sirve más que una enorme y sesgada (Literary Digest, 1936), distingue población y muestra, clasifica variables y lee una tabla de frecuencias y un gráfico sin dejarse engañar | ALG porcentajes | E10.M1, E10.M2, E10.M3, E10.M4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E10.M1 | población, muestra y variables | distingue población y muestra, parámetro y estadístico, y clasifica una variable (cualitativa, cuantitativa discreta o continua) (DBA 8) | ALG | 0 | 6 | 0 | 6 |
| E10.M2 | métodos de muestreo | reconoce muestreo aleatorio simple, sistemático, estratificado y por conglomerados, y detecta una muestra sesgada (DBA 8) | E10.M1 | 2 | 6 | 0 | 4 |
| E10.M3 | tablas de frecuencia y gráficos | construye y lee tablas de frecuencia (absoluta, relativa, acumulada; datos agrupados), histogramas, barras y circulares, y elige el gráfico según la variable (DBA 8) | E10.M1 | 3 | 6 | 1 | 3 |
| E10.M4 | lectura crítica de estudios y gráficos | juzga si una conclusión publicada se sigue de los datos: eje truncado, muestra sesgada, generalización indebida (DBA 8) | E10.M2, E10.M3 | 2 | 6 | 2 | 4 |

**N2 · Medidas de tendencia central** (periodo 2; DBA 9 de 10.°)

*Apartado de entrada — el hombre promedio* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E10.C0_el_hombre_promedio.md`](fichas_10_11/E10.C0_el_hombre_promedio.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E10.C0 | el hombre promedio | ve qué quiere decir el centro de unos datos (Quetelet, 1835), halla media, mediana y moda, saca una media ponderada y escoge la medida que resume mejor cuando hay un dato atípico | E10.M3 | E10.C1, E10.C2, E10.C3 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E10.C1 | media, mediana y moda | calcula media, mediana y moda en datos sueltos y en tablas de frecuencia (DBA 9) | E10.M3 | 2 | 6 | 0 | 4 |
| E10.C2 | media ponderada y datos agrupados | calcula la media de grupos unidos y de datos agrupados por intervalos, y la mediana por intervalo (DBA 9) | E10.C1 | 2 | 6 | 2 | 4 |
| E10.C3 | carácter relativo de las medidas | explica el efecto de un dato atípico o de sumar y multiplicar por una constante, y elige la medida que mejor resume los datos (DBA 9) | E10.C1 | 1 | 6 | 1 | 5 |

**N3 · Posición y dispersión** (periodo 3; DBA 9 de 10.°)

*Apartado de entrada — el mismo promedio, otra historia* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E10.D0_el_mismo_promedio_otra_historia.md`](fichas_10_11/E10.D0_el_mismo_promedio_otra_historia.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E10.D0 | el mismo promedio, otra historia | ve que dos grupos con la misma media pueden ser muy distintos, halla cuartiles y lee un diagrama de caja (Tukey), calcula una desviación estándar y compara con centro y dispersión | E10.C1 | E10.D1, E10.D2, E10.D3 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E10.D1 | cuartiles, percentiles y diagrama de caja | halla cuartiles y percentiles, lee un diagrama de caja e interpreta «estar en el percentil 75» (DBA 9; Saber 11) | E10.C1 | 2 | 6 | 2 | 4 |
| E10.D2 | rango, varianza y desviación estándar | calcula rango, varianza y desviación estándar y explica qué mide cada una (DBA 9; Saber 11) | E10.C1 | 2 | 7 | 1 | 5 |
| E10.D3 | comparar distribuciones | compara dos grupos complementando una medida de centro con una de dispersión, y decide cuál es más homogéneo (DBA 9) | E10.D1, E10.D2 | 0 | 6 | 0 | 6 |

**N4 · Probabilidad y experimentos aleatorios** (periodo 4; DBA 10 de 10.°)

*Apartado de entrada — la apuesta del caballero* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E10.P0_la_apuesta_del_caballero.md`](fichas_10_11/E10.P0_la_apuesta_del_caballero.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E10.P0 | la apuesta del caballero | usa la regla de Laplace, estima una probabilidad con la frecuencia de un experimento, cuenta con el principio multiplicativo y resuelve con el complemento la apuesta de De Méré (Pascal y Fermat, 1654) | E10.M1 | E10.P1, E10.P2, E10.P3, E10.P4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E10.P1 | espacio muestral y probabilidad clásica | escribe el espacio muestral y calcula probabilidades con la regla de Laplace (DBA 10) | E10.M1 | 0 + 9 | 6 | 0 | 3 |
| E10.P2 | probabilidad frecuencial y simulación | estima una probabilidad con la frecuencia relativa de un experimento o simulación y explica por qué se estabiliza (DBA 10) | E10.P1, E10.M3 | 1 + 2 | 6 | 1 | 3 |
| E10.P3 | conteo básico | cuenta resultados con el principio multiplicativo y diagramas de árbol (DBA 11 de 9.° como base; Saber 11) | E10.P1 | 4 + 2 | 6 | 2 | 0 |
| E10.P4 | unión, complemento y diagramas de Venn | usa P(A∪B) = P(A) + P(B) − P(A∩B), el complemento («al menos uno») y diagramas de Venn (DBA 10; Saber 11) | E10.P1 | 4 + 6 | 6 | 3 | 0 |

### 11.° — Estadística 11.°

**N1 · Diseño de estudios y estimación** (periodo 1; DBA 9 de 11.°, Saber 11)

*Apartado de entrada — el barco de los limones* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E11.E0_el_barco_de_los_limones.md`](fichas_10_11/E11.E0_el_barco_de_los_limones.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E11.E0 | el barco de los limones | distingue observar de experimentar (Lind, 1747), estima un total desde una muestra, interpreta un margen de error y decide si una diferencia cabe en él | E10.M2, E10.D2 | E11.E1, E11.E2, E11.E3 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E11.E1 | diseño de un estudio | plantea la pregunta, las variables y el plan de recolección, y distingue estudio observacional de experimento (DBA 9) | E10.M2 | 0 | 6 | 0 | 6 |
| E11.E2 | estimación y margen de error | interpreta un margen de error y un intervalo de estimación, y estima una cantidad de la población desde una muestra (Saber 11) | E10.M2, E10.D2 | 5 | 7 | 4 | 2 |
| E11.E3 | validez de las conclusiones | decide si una conclusión de un estudio o sondeo es válida: diferencia dentro del margen, muestra no representativa (Saber 11) | E11.E1, E11.E2 | 1 | 6 | 1 | 5 |

**N2 · Técnicas de conteo** (periodo 2; Estándares, Saber 11)

*Apartado de entrada — contar sin hacer la lista* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E11.T0_contar_sin_hacer_la_lista.md`](fichas_10_11/E11.T0_contar_sin_hacer_la_lista.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E11.T0 | contar sin hacer la lista | ve de dónde salen las permutaciones y las combinaciones (Leibniz, 1666), distingue con y sin reemplazo y cuenta casos para hallar una probabilidad | E10.P3, E10.P1 | E11.T1, E11.T2, E11.T3, E11.T4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E11.T1 | permutaciones | cuenta ordenaciones con y sin repetición, con elementos repetidos y en círculo (Saber 11) | E10.P3 | 1 + 7 | 6 | 1 | 2 |
| E11.T2 | combinaciones | cuenta selecciones sin orden, con condiciones («al menos dos»), y decide entre permutación y combinación (Saber 11) | E11.T1 | 3 + 7 | 7 | 3 | 1 |
| E11.T3 | con y sin reemplazo | distingue extracciones con y sin reemplazo y cuenta o calcula en cada caso (Estándares) | E11.T2 | 0 + 2 | 6 | 0 | 4 |
| E11.T4 | probabilidad con conteo | calcula probabilidades de eventos compuestos contando casos favorables y posibles (Saber 11) | E11.T2, E10.P1 | 1 + 1 | 6 | 1 | 4 |

**N3 · Probabilidad condicional y variable aleatoria** (periodo 3; DBA 10 de 11.°)

*Apartado de entrada — lo que cambia al saber algo* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E11.P0_lo_que_cambia_al_saber_algo.md`](fichas_10_11/E11.P0_lo_que_cambia_al_saber_algo.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E11.P0 | lo que cambia al saber algo | lee una probabilidad condicional en una tabla (Bayes, 1763), decide si dos eventos son independientes, calcula un valor esperado y usa la binomial y la regla 68–95–99,7 | E10.P4, E11.T2 | E11.P1, E11.P2, E11.P3, E11.P4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E11.P1 | probabilidad condicional | calcula P(A\|B) desde tablas de doble entrada y árboles, incluida la probabilidad total (DBA 10) | E10.P4 | 2 + 7 | 6 | 4 | 1 |
| E11.P2 | independencia | decide si dos eventos son independientes comprobando P(A\|B) = P(A) y no la confunde con «excluyentes» (DBA 10) | E11.P1 | 1 + 4 | 6 | 1 | 2 |
| E11.P3 | variable aleatoria y valor esperado | arma la distribución de una variable discreta y calcula e interpreta su valor esperado (Estándares) | E11.P1 | 0 + 6 | 6 | 0 | 3 |
| E11.P4 | binomial y noción de normal | usa la distribución binomial y la regla 68–95–99,7 de la normal para estimar probabilidades (Estándares: normalidad) | E11.P3, E11.T2 | 0 + 9 | 6 | 0 | 3 |

**N4 · Correlación y regresión** (periodo 4; DBA 9 de 11.°)

*Apartado de entrada — los hijos de padres altos* (lecciones de entrada de Estadística, 2026-12-11). Lección corta sin rating, como las de 10.° y 11.°. Lección: [`fichas_10_11/E11.R0_los_hijos_de_padres_altos.md`](fichas_10_11/E11.R0_los_hijos_de_padres_altos.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| E11.R0 | los hijos de padres altos | describe un diagrama de dispersión (Galton, 1886), compara dispersiones con el coeficiente de variación, interpreta el signo y el tamaño de r y predice con una recta sin extrapolar ni confundir correlación con causa | E10.M3, E10.D2 | E11.R1, E11.R2, E11.R3, E11.R4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Copiable | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| E11.R1 | diagramas de dispersión | lee un diagrama de dispersión y describe la asociación: positiva, negativa, nula, lineal o no (DBA 9) | E10.M3 | 1 | 6 | 0 | 5 |
| E11.R2 | coeficiente de variación | calcula el coeficiente de variación y lo usa para comparar la dispersión de grupos con medias distintas (DBA 9) | E10.D2 | 1 | 6 | 1 | 5 |
| E11.R3 | covarianza y correlación | interpreta el signo y el tamaño del coeficiente de correlación r (DBA 9; Saber 11) | E11.R1, E11.R2 | 0 + 3 | 7 | 0 | 4 |
| E11.R4 | recta de regresión y causalidad | usa una recta de ajuste para predecir, juzga si extrapolar es razonable y distingue correlación de causalidad (DBA 9) | E11.R3 | 1 | 6 | 1 | 5 |

**Total**: 10.°, 14 subtemas, meta 85, faltan 51; 11.°, 15 subtemas, meta 93, faltan 52.
**Por escribir: 103 preguntas**, más copiar 107.

---

## 4. Brechas, en orden de prioridad

> **Entregado 2026-12-11** (spec 008 ES): paso 0 y prioridades 1–3 — 107 copiados y 103
> preguntas nuevas, más 29 sin rutina para que ningún subtema pase de la mitad de rutina; una
> ficha por subtema; el sendero de los dos cursos lee la tabla de § 3. Supuestos en
> [`REVISION_ESTADISTICA_1.md`](encargos/REVISION_ESTADISTICA_1.md).

**Paso 0 — los cursos** (antes de la primera pregunta): entrega nueva de la spec 008 que crea
`estadistica_10` y `estadistica_11` en el catálogo (bloque Colegio), con un generador que copia los
107 ítems del inventario con id nuevo (como hizo PC con `calculo_diferencial`; Saber 11 y
`probabilidad` no pierden nada) y lee los lotes nuevos de `items/source/estadistica_10_11/`.

**Prioridad 1 — dispersión y correlación** (Saber 11 las nombra; el DBA 9 de 11.° está vacío):

| Subtemas | Faltan |
|---|---|
| E10.D1 cuartiles y percentiles · E10.D2 varianza · E10.D3 comparar distribuciones | 4 + 5 + 6 |
| E11.R1 dispersión · E11.R2 coeficiente de variación · E11.R3 correlación · E11.R4 regresión y causalidad | 5 + 5 + 4 + 5 |

34 preguntas. Con figuras (diagramas de caja y de dispersión), como el encargo 08.

**Prioridad 2 — muestreo, estimación y lectura crítica** (DBA 8 de 10.°; Saber 11 «estimación del
error»; es donde más argumentación cabe):

| Subtemas | Faltan |
|---|---|
| E10.M1 población y variables · E10.M2 muestreo · E10.M3 tablas y gráficos · E10.M4 lectura crítica | 6 + 4 + 3 + 4 |
| E11.E1 diseño · E11.E2 margen de error · E11.E3 validez de las conclusiones | 6 + 2 + 5 |

30 preguntas.

**Prioridad 3 — centro, conteo y probabilidad** (hay copiables, pero casi todos rutina):

| Subtemas | Faltan |
|---|---|
| E10.C1–C3 tendencia central | 4 + 4 + 5 |
| E10.P1–P2 probabilidad clásica y frecuencial (E10.P3–P4 ya llegan con copias) | 3 + 3 |
| E11.T1–T4 conteo | 2 + 1 + 4 + 4 |
| E11.P1–P4 condicional, independencia, variable aleatoria, binomial | 1 + 2 + 3 + 3 |

39 preguntas.

Cada lote sale con su ficha por subtema (mismo formato que `Implementacion/fichas_10_11/`) **[E8]** y
amplía el catálogo de errores con los de estadística (p. ej. «promedia los promedios sin
ponderar», «lee correlación como causalidad», «confunde excluyentes con independientes», «toma la
diferencia dentro del margen de error como ventaja»).

---

## 5. Demanda

La misma etiqueta y el mismo equilibrio que el otro mapa (MALLAS § 6): por tema, unas 34 %
interpretación, 43 % formulación y ejecución (rutina y modelación) y 23 % argumentación. Los
copiados de Saber 11 traen su competencia: Interpretación → `interpretacion`, Argumentación →
`argumentacion`; Formulación y ejecución se decide ítem por ítem entre `rutina` y `modelacion`. Los
de `probabilidad` son `rutina`.

---

## 6. Supuestos (para la dueña)

- **[E1]** *(confirmado por la dueña, 2026-12-11)* Dos cursos, uno por grado, como las hojas de la malla, y no uno solo «Estadística y
  probabilidad». Así un docente asigna el de su grado, igual que Trigonometría (10.°) y Precálculo
  y cálculo (11.°).
- **[E2]** Ids `E10.xx`/`E11.xx` en un documento aparte. El sendero de los dos cursos lee las
  tablas de § 3 (spec 008 FR-109): cambiar su forma, o escribir una `|` sin escapar dentro de una
  celda (`P(A\|B)`), rompe CI.
- **[E3]** *(aplicado sin confirmar; ver REVISION_ESTADISTICA_1 § Supuestos 1–2)* Se copian al
  curso nuevo los 107 del inventario. Los de `probabilidad` (rutina) cuentan
  como máximo la mitad de la meta del subtema; los de Saber 11 cuentan enteros.
- **[E4]** Meta 6 por subtema, 7 en E10.D2, E11.E2, E11.T2 y E11.R3 (los que Saber 11 nombra).
- **[E5]** Olimpiada y Semillero no prestan ni reciben estadística: ya tienen su propio tema de
  conteo y probabilidad.
- **[E6]** «Conjuntos: unión, intersección y contenencia» de Saber 11 va en E10.P4 (diagramas de
  Venn), y el conteo básico (DBA 11 de 9.°) en E10.P3, como base de E11.T.
- **[E7]** La malla se corrige como dice MALLAS § 2 (B1: Estadística 10.° P4 cita el DBA 10 de
  10.°; B2; C6: las preguntas problematizadoras de P1 y P2 intercambiadas). El mapa ya las sigue.
- **[E8]** Una ficha por subtema con preguntas, como en trigonometría y cálculo.

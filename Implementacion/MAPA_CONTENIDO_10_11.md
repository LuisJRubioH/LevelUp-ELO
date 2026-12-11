# Mapa de contenido 10.° y 11.° — v1 (spec)

Fecha: 2026-12-09 · Estado: **aprobado por el dueño (2026-12-09)**, con los supuestos de § 6 y dos apartados agregados el mismo día (C11.R0, C11.L0) · Parte de
[`MALLAS_10_11_BRECHAS_Y_MAPA.md`](MALLAS_10_11_BRECHAS_Y_MAPA.md) § 5 (el mapa v0: niveles, temas y
subtemas cerrados), que sigue siendo la fuente de las decisiones ya tomadas. Este documento le
agrega lo que el v0 no tenía y que hace falta para trabajar por orden:

1. un **id estable por subtema**, para que preguntas, lecciones, pruebas y revisiones hablen de lo
   mismo;
2. el **objetivo** de cada subtema (qué hace el estudiante, con el DBA que lo pide);
3. sus **prerrequisitos** (qué subtema va antes);
4. la **cobertura medida hoy** en el banco y la **meta por subtema**, de donde sale la lista de
   brechas que alimenta los hilos de preguntas.

Los supuestos, aprobados con el mapa, van marcados **[S1]**, **[S2]**… y reunidos en § 6.

---

## 0. Cómo se usa este mapa

- **Es la única lista de subtemas.** Un hilo de preguntas, de lecciones o de contenido toma un
  subtema por su id (`T10.F3`), no por el índice de un libro.
- **Una pregunta nueva nace de una brecha** (§ 4): subtema, cuántas faltan, qué demanda y qué
  dificultad. Lo que no esté en la columna «Falta» no se escribe todavía.
- **Un libro entra como materia prima** (MALLAS § 6): cada capítulo se asigna a uno o más ids de
  este mapa; lo que el libro no trae se escribe con plantilla y con el catálogo de errores
  (`Implementacion/encargos/catalogo_errores_10_11.json`).
- **Cambiar el mapa** (agregar, partir o renombrar un subtema) es una decisión del dueño y una
  enmienda a este documento y a la spec 008 (FR-011: un id de ítem no cambia de tema).

---

## 1. Estado verificado (2026-12-09)

Medido sobre `items/bank/trigonometria.json` (164 ítems) y `items/bank/precalculo_calculo.json`
(131), iguales en `main` y en la rama de la última entrega OP.

- **Todos los ítems de los dos cursos están en un tema y un subtema del mapa.** La reagrupación
  (RG, PC, TG) terminó.
- **Demanda**: solo las preguntas nuevas del encargo 03 la traen (60 de 164 en 10.°, 30 de 131 en
  11.°). Los **205 ítems heredados no tienen etiqueta de demanda**, así que hoy no se puede medir
  el equilibrio 34 / 43 / 23 % (MALLAS § 6) en ningún tema heredado.
- **Techo de dificultad**: los subtemas heredados casi no pasan de 860. «Funciones» y «Límites y
  continuidad» de 11.° no tienen **ningún** ítem ≥ 1100; «Funciones trigonométricas» tampoco. Un
  estudiante con rating alto se queda sin preguntas en esos temas (el selector busca en ± 250).
- **11 subtemas en cero** y 6 con uno a tres ítems (§ 4).
- **Olimpiada 11.°**: Teoría de números y Conteo y probabilidad entregados; Geometría en el PR #211
  (abierto); faltan Álgebra y funciones y Lógica y razonamiento. *(Actualizado el 2026-12-11: los
  cinco temas están en `main` con su meta, 115 preguntas; ver § 4, Prioridad 4.)*
- **Lecciones**: la ruta guiada (`src/domain/learning/`) solo tiene Álgebra básica. 10.° y 11.° no
  tienen ninguna lección todavía; el catálogo de actividades y la narrativa ya están
  ([`CATALOGO_ACTIVIDADES_10_11.md`](CATALOGO_ACTIVIDADES_10_11.md)).
- **Ojo con las ramas**: los PR #207 a #210 se fusionaron cada uno en la rama del anterior (PR
  apilados), no en `main`. `main` llega hasta #206; las preguntas de olimpiada de #207–#210 están
  en `claude/quirky-cerf-4zdhsb-conteo11` y todavía **no están en `main`**.

---

## 2. Convenciones

- **Id de subtema**: `T10` (10.°, «Trigonometría y Geometría Analítica») o `C11` (11.°,
  «Precálculo y cálculo»), una letra por tema y un número: `T10.A2` = 10.°, Ángulos, arco y
  sector. El id es del mapa, no del banco: no se guarda en los ítems **[S1]**.
- **Objetivo**: «el estudiante…» + verbo observable, con el DBA (V.2) que lo pide. Sirve de
  criterio para decidir si una pregunta es de ese subtema.
- **Prerrequisitos**: ids de este mapa; `ALG` = la ruta de Álgebra básica (ya en la app).
- **Meta**: el reparto de la meta del tema (MALLAS § 5) entre sus subtemas, con más peso donde
  el DBA insiste **[S2]**. Además, por subtema: **al menos 2 ítems ≥ 1100** y **como máximo la
  mitad de rutina** (MALLAS § 6).
- **Dif.** = ítems con dificultad ≥ 1100. **Falta** = meta − hay (0 si ya se cumple).

---

## 3. El mapa

### 10.° — Trigonometría y Geometría Analítica

**N1 · Ángulos y resolución de triángulos** (periodo 1; DBA 1, 2, 4)

*Apartado de entrada — medir la Tierra con un ángulo* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/T10.A0_medir_la_tierra_con_un_angulo.md`](fichas_10_11/T10.A0_medir_la_tierra_con_un_angulo.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| T10.A0 | la vuelta y el radián | mide un ángulo como fracción de vuelta, en grados y en radianes, y lo usa para un arco (Eratóstenes) y una rueda | ALG proporciones | T10.A1, T10.A2, T10.A3, T10.A4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| T10.A1 | grados y radianes | convierte entre grados y radianes y ubica un ángulo en posición normal (DBA 4) | ALG proporciones | 11 | 7 | 0 | 0 |
| T10.A2 | arco y sector | calcula longitud de arco y área de sector desde el radio y el ángulo en radianes (DBA 4) | T10.A1 | 6 | 6 | 3 | 0 ⁴ |
| T10.A3 | ángulo de referencia y coterminales | halla el ángulo de referencia y ángulos coterminales de cualquier ángulo (DBA 4) | T10.A1 | 6 | 6 | 3 | 0 ⁴ |
| T10.A4 | velocidad angular | relaciona velocidad angular y lineal (v = ωr) con sus unidades en ruedas y engranajes (DBA 3, 4) | T10.A2 | 6 | 6 | 3 | 0 ⁴ |

*Apartado de entrada — medir lo que no se alcanza* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/T10.R0_medir_lo_que_no_se_alcanza.md`](fichas_10_11/T10.R0_medir_lo_que_no_se_alcanza.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| T10.R0 | medir lo que no se alcanza | usa triángulos semejantes para ver que el cociente entre lados depende solo del ángulo, comprueba un ángulo recto con Pitágoras y mide una altura con un ángulo de elevación | T10.A1 | T10.R1, T10.R2, T10.R3, T10.R4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| T10.R1 | teorema de Pitágoras | halla un lado de un triángulo rectángulo y decide si tres medidas lo forman | ALG radicales | 7 | 7 | 0 | 0 |
| T10.R2 | razones trigonométricas | define y calcula las seis razones, con valores exactos de 30°, 45° y 60° (DBA 4) | T10.R1 | 16 | 8 | 0 | 0 |
| T10.R3 | ángulos de elevación y depresión | plantea y resuelve una situación de medición indirecta con un triángulo rectángulo (DBA 4) | T10.R2 | 8 | 8 | 2 | 0 |
| T10.R4 | resolución de triángulos rectángulos | halla todos los lados y ángulos con dos datos y juzga si la solución es razonable | T10.R2 | 6 | 7 | 0 | 1 |

*Apartado de entrada — cuando no hay ángulo recto* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/T10.O0_cuando_no_hay_angulo_recto.md`](fichas_10_11/T10.O0_cuando_no_hay_angulo_recto.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| T10.O0 | cuando no hay ángulo recto | parte un triángulo oblicuángulo con una altura, ve de dónde salen la ley del seno, la del coseno y el área ½ab·sen C, y elige cuál usar según los datos | T10.R2 | T10.O1, T10.O2, T10.O3 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| T10.O1 | ley del seno | resuelve triángulos con ley del seno y reconoce el caso ambiguo (LLA) | T10.R4 | 8 | 9 | 5 | 1 |
| T10.O2 | ley del coseno | resuelve triángulos con ley del coseno y elige entre seno y coseno según los datos | T10.R4 | 11 | 9 | 3 | 0 |
| T10.O3 | área de un triángulo | calcula el área con ½ab·sen C o Herón | T10.O1 | 6 | 7 | 3 | 1 |

**N2 · Funciones trigonométricas y fenómenos periódicos** (periodo 2; DBA 2, 3, 4, 6, 7)

*Apartado de entrada — la rueda que se vuelve onda* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/T10.F0_la_rueda_que_se_vuelve_onda.md`](fichas_10_11/T10.F0_la_rueda_que_se_vuelve_onda.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| T10.F0 | la rueda que se vuelve onda | pasa de una noria al círculo unitario y a la gráfica del seno, lee línea media, amplitud y periodo, ve que la altura no cambia a ritmo constante y que «¿cuándo está a tal altura?» tiene muchas respuestas | T10.R2, T10.A1 | T10.F1, T10.F2, T10.F3, T10.F4, T10.F5 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| T10.F1 | círculo unitario y signos | da el valor exacto y el signo de una razón de cualquier ángulo desde el círculo unitario (DBA 4) | T10.A3, T10.R2 | 23 | 8 | 0 | 0 |
| T10.F2 | gráficas y transformaciones | lee y escribe amplitud, periodo, desfase y desplazamiento vertical de y = a·sen(bx + c) + d; dominio y rango como intervalos (DBA 4, 2) | T10.F1 | 10 | 10 | 4 | 0 ⁴ |
| T10.F3 | modelación de fenómenos periódicos | plantea una función sinusoidal para una rueda, un péndulo o una marea y la usa para predecir (DBA 4) | T10.F2 | 8 | 8 | 3 | 0 ¹ |
| T10.F4 | razón de cambio | estima la tasa de cambio promedio y alrededor de un punto en una tabla o gráfica periódica, con unidades; sin derivadas (DBA 3, 6, 7) | T10.F2 | 7 | 7 | 3 | 0 ¹ |
| T10.F5 | funciones inversas | calcula arcsen, arccos y arctan y explica por qué se restringe el dominio | T10.F2 | 7 | 7 | 4 | 0 ⁴ |

**N3 · Identidades y ecuaciones trigonométricas** (periodo 3; DBA 4)

*Apartado de entrada — igualdades que valen siempre* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/T10.I0_igualdades_que_valen_siempre.md`](fichas_10_11/T10.I0_igualdades_que_valen_siempre.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| T10.I0 | identidad o ecuación | distingue una identidad de una ecuación, saca sen² x + cos² x = 1 del círculo, reduce un ángulo por simetría y encuentra todas las soluciones de sen x = ½ | T10.F1 | T10.I1, T10.I2, T10.I3, T10.I6 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| T10.I1 | identidades fundamentales | usa las identidades pitagóricas, recíprocas y de cociente para simplificar | T10.F1 | 10 | 6 | 0 | 0 |
| T10.I2 | reducción al primer cuadrante | reduce una razón de cualquier ángulo a una del primer cuadrante con su signo | T10.F1 | 7 | 5 | 0 | 0 |
| T10.I3 | suma y diferencia de ángulos | aplica sen(A ± B), cos(A ± B), tan(A ± B) para valores exactos y simplificaciones | T10.I1 | 6 | 6 | 3 | 0 ⁴ |
| T10.I4 | ángulo doble y medio | aplica las fórmulas de ángulo doble y medio, eligiendo el signo por el cuadrante | T10.I3 | 6 | 6 | 2 | 0 ⁴ |
| T10.I5 | verificación de identidades | demuestra una identidad y encuentra el paso falso de una demostración ajena | T10.I1 | 6 | 6 | 3 | 0 ⁴ |
| T10.I6 | ecuaciones trigonométricas | resuelve ecuaciones en un intervalo y en general, sin perder ni ganar soluciones | T10.I1, T10.F5 | 4 | 6 | 0 | 2 |

**N4 · Geometría analítica y cónicas** (periodo 4; DBA 5)

*Apartado de entrada — curvas que son ecuaciones* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/T10.G0_curvas_que_son_ecuaciones.md`](fichas_10_11/T10.G0_curvas_que_son_ecuaciones.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| T10.G0 | curvas que son ecuaciones | ve una curva como los puntos que cumplen una condición: distancia con Pitágoras, circunferencia, parábola (foco y directriz) y elipse e hipérbola (suma y diferencia de distancias) | T10.R1 | T10.G1, T10.G3, T10.G4, T10.G5, T10.G6 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| T10.G1 | distancia y punto medio | calcula distancias y puntos medios y los usa para clasificar figuras | T10.R1 | 4 | 5 | 1 | 1 |
| T10.G2 | la recta | escribe la ecuación de una recta y decide paralelismo y perpendicularidad | ALG lineales | 6 | 5 | 3 | 0 |
| T10.G3 | circunferencia | pasa de la definición como lugar geométrico a la ecuación, y de la ecuación general a centro y radio | T10.G1 | 6 | 5 | 3 | 0 |
| T10.G4 | parábola | obtiene vértice, foco y directriz desde la ecuación y al revés | T10.G3 | 6 | 5 | 4 | 0 |
| T10.G5 | elipse | obtiene centro, ejes, focos y excentricidad | T10.G3 | 6 | 5 | 4 | 0 |
| T10.G6 | hipérbola | obtiene centro, vértices, focos y asíntotas | T10.G5 | 4 | 5 | 4 | 1 |
| T10.G7 | reconocer la cónica | identifica la cónica desde su ecuación general completando cuadrados | T10.G4–G6 | 4 | 5 | 3 | 1 |
| T10.G8 | transformaciones en el plano | traslada, refleja, rota y dilata figuras y cónicas, y relaciona el cambio con su ecuación | T10.G3 | 4 | 5 | 4 | 1 |

### 11.° — Precálculo y cálculo

**N1 · Números reales y desigualdades** (periodo 1; DBA 1, 2)

*Apartado de entrada — repaso de expresiones algebraicas* (pedido del dueño, 2026-12-09). Corto y
muy básico, antes de inecuaciones: lo justo para despejar y factorizar sin tropezar. Es un
**apartado de lección**, no un subtema del banco: no tiene rating propio ni meta de ítems. Su
práctica sale del curso «Álgebra básica», que ya tiene estos temas, y sus errores son los que esa
ruta ya nombra. Lección: [`fichas_10_11/C11.R0_repaso_expresiones_algebraicas.md`](fichas_10_11/C11.R0_repaso_expresiones_algebraicas.md).

| Id | Apartado | Objetivo: el estudiante… | Viene de (Álgebra básica) | Lo usa |
|---|---|---|---|---|
| C11.R0 | repaso de expresiones algebraicas | reduce términos semejantes, quita signos de agrupación, multiplica monomios y binomios (productos notables) y factoriza por factor común, diferencia de cuadrados y trinomio | ALG-N1 «La obra de la pirámide» (O01–O04), ALG-N2 (P01–P04), ALG-N3 (G01–G05) | C11.R3, C11.R4, C11.L3 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| C11.R1 | sistemas numéricos | clasifica números, justifica que hay irracionales y usa la densidad (DBA 1) | ALG conjuntos numéricos | 6 | 7 | 2 | 1 |
| C11.R2 | intervalos | escribe y opera conjuntos como intervalos, desigualdades y en la recta (DBA 2) | C11.R1 | 7 | 7 | 1 | 0 |
| C11.R3 | valor absoluto | interpreta \|x − a\| como distancia y resuelve ecuaciones e inecuaciones con él (DBA 2) | C11.R2 | 8 | 8 | 5 | 0 |
| C11.R4 | inecuaciones | resuelve inecuaciones lineales, cuadráticas y racionales y valida la solución de otro (DBA 2) | C11.R2, C11.R0 | 9 | 8 | 7 | 0 |

**N2 · Funciones y modelos** (periodo 2; DBA 6, 7)

*Apartado de entrada — máquinas de entrada y salida* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/C11.F0_maquinas_de_entrada_y_salida.md`](fichas_10_11/C11.F0_maquinas_de_entrada_y_salida.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| C11.F0 | máquinas de entrada y salida | decide si una relación es función, qué entradas tienen sentido, si una tabla crece sumando o multiplicando, y mueve, compone y deshace una función | C11.R2, C11.R4 | C11.F1, C11.F2, C11.F3, C11.F4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| C11.F1 | dominio y rango | halla dominio y rango desde la expresión y desde la gráfica, como intervalos (DBA 7) | C11.R4 | 13 | 7 | 1 | 0 ³ |
| C11.F2 | clasificación y propiedades | reconoce familias de funciones, paridad, crecimiento e intersecciones (DBA 7) | C11.F1 | 8 | 7 | 1 | 0 ³ |
| C11.F3 | transformaciones de gráficas | relaciona y = a·f(b(x − h)) + k con la gráfica de f (DBA 7) | C11.F2, T10.F2 | 7 | 7 | 4 | 0 ³ ⁴ |
| C11.F4 | composición e inversa | compone funciones, halla la inversa y su dominio | C11.F1 | 6 | 7 | 1 | 1 ³ |
| C11.F5 | exponencial y logarítmica | modela crecimiento y decaimiento y resuelve ecuaciones exponenciales y logarítmicas (DBA 7) | C11.F4 | 7 | 6 | 4 | 0 ² |
| C11.F6 | coordenadas polares | pasa puntos y curvas sencillas entre coordenadas cartesianas y polares; noción de esféricas (DBA 6) | T10.F1, T10.G3 | 7 | 6 | 4 | 0 ³ |

**N3 · Sucesiones, límites y continuidad** (periodo 3; DBA 4, Estándares)

*Apartado de entrada — exploración de lo infinitesimal* (pedido del dueño, 2026-12-09). Antes de
calcular límites: qué significa «acercarse sin llegar» y «tan pequeño como se quiera». Es un
**apartado de lección**, exploratorio y sin rating propio; las preguntas que salgan de él se
guardan en el subtema C11.L1 (sucesiones y aproximación), que es donde el banco ya lo admite.
Encaja con la escena del nivel (Newton en Woolsthorpe y las «últimas razones»,
`CATALOGO_ACTIVIDADES_10_11.md`). Lección: [`fichas_10_11/C11.L0_exploracion_de_lo_infinitesimal.md`](fichas_10_11/C11.L0_exploracion_de_lo_infinitesimal.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| C11.L0 | lo infinitesimal | explora cantidades cada vez más pequeñas (partir a la mitad sin fin, 0,999…, el área de un círculo con polígonos, la pendiente entre dos puntos que se juntan) y distingue «muy pequeño» de «cero» | C11.R1 (densidad) | C11.L1, C11.L3, C11.D1 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| C11.L1 | sucesiones y aproximación | describe el término general de una sucesión y decide hacia dónde tiende (Saber 11) | C11.F2, C11.L0 | 6 | 6 | 3 | 0 ² |
| C11.L2 | error y precisión | distingue precisión y exactitud y acota el error de una aproximación o medición (DBA 4) | C11.L1 | 7 | 6 | 4 | 0 ³ |
| C11.L3 | cálculo de límites | calcula límites con tablas, gráficas y álgebra (factorizar, racionalizar) | C11.L1 | 11 | 6 | 1 | 0 ³ |
| C11.L4 | límites al infinito y asíntotas | calcula límites al infinito y halla asíntotas | C11.L3 | 7 | 6 | 1 | 0 ³ |
| C11.L5 | continuidad | decide si una función es continua en un punto y clasifica la discontinuidad | C11.L3 | 8 | 6 | 1 | 0 ³ |

**N4 · La derivada** (periodo 4; DBA 3, 5, 7, 8)

*Apartado de entrada — la velocidad de un instante* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/C11.D0_la_velocidad_de_un_instante.md`](fichas_10_11/C11.D0_la_velocidad_de_un_instante.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| C11.D0 | la velocidad de un instante | pasa de la velocidad media a la instantánea de una piedra que cae, ve que la velocidad es una función nueva (la derivada), que una curva con lupa parece su tangente y que aparece la regla de la potencia | C11.L0, C11.L3, T10.F4 | C11.D1, C11.D2, C11.D3 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| C11.D1 | tasa media e instantánea | pasa de la tasa media a la instantánea en tablas y gráficas, con unidades (DBA 3, 5) | T10.F4, C11.L3 | 8 | 8 | 3 | 0 ¹ |
| C11.D2 | definición y recta tangente | calcula la derivada por definición y la ecuación de la recta tangente (DBA 5) | C11.D1 | 5 | 8 | 1 | 3 |
| C11.D3 | reglas de derivación | aplica las reglas de potencia, suma, producto y cociente (DBA 8) | C11.D2 | 7 | 8 | 1 | 1 |
| C11.D4 | regla de la cadena | deriva composiciones (DBA 8) | C11.D3, C11.F4 | 6 | 8 | 0 | 2 |
| C11.D5 | derivadas de funciones trascendentes | deriva funciones trigonométricas, exponenciales y logarítmicas (DBA 8) | C11.D4, C11.F5 | 9 | 8 | 0 | 0 |

*Apartado de entrada — lo que la pendiente dice de la forma* (lecciones de entrada, 2026-12-11). Lección corta sin rating, como C11.R0 y C11.L0. Lección: [`fichas_10_11/C11.P0_lo_que_la_pendiente_dice_de_la_forma.md`](fichas_10_11/C11.P0_lo_que_la_pendiente_dice_de_la_forma.md).

| Id | Apartado | Objetivo: el estudiante… | Prerreq. | Lo usa |
|---|---|---|---|---|
| C11.P0 | lo que la pendiente dice de la forma | lee en el signo de f′ dónde una función sube, baja y tiene su máximo (la caja más grande), en f″ cómo se curva, y ve que f′ = 0 es solo un candidato | C11.D3 | C11.P1, C11.P2, C11.P3 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay | Meta | Dif. | Falta |
|---|---|---|---|---|---|---|---|
| C11.P1 | crecimiento y concavidad | usa el signo de f′ y f″ para describir la forma de f (DBA 7) | C11.D3 | 5 | 8 | 1 | 3 |
| C11.P2 | gráfica a partir de la derivada | reconoce la gráfica de f desde la de f′ y al revés (DBA 5, 7) | C11.P1 | 7 | 7 | 4 | 0 ¹ |
| C11.P3 | extremos y optimización | plantea y resuelve un problema de máximos y mínimos y juzga la solución (DBA 3) | C11.P1 | 11 | 8 | 8 | 0 |
| C11.P4 | movimiento y razón de cambio | interpreta velocidad y aceleración como derivadas, con unidades (DBA 3) | C11.D3 | 9 | 7 | 5 | 0 |

### Olimpiada 10.° y 11.°

Sin cambios frente a MALLAS § 5: cinco temas propios por grado (meta 25, 25, 25, 25 y 15) más los
temas que prestan los cursos (10.°: Trigonometría y Álgebra básica; 11.°: además Reales y
Funciones). En 11.° los cinco temas propios ya tienen su meta (25, 25, 25, 25 y 15; encargo 04
completo, 2026-12-11).

¹ Primer ciclo (razón de cambio) entregado el 2026-12-09: 29 preguntas nuevas y una ficha por
subtema ([`fichas_10_11/`](fichas_10_11/README.md)); espera revisión del dueño en su PR.

² Segundo ciclo (exponencial y logarítmica, sucesiones) entregado el 2026-12-10: 13 preguntas
nuevas y una ficha por subtema; espera revisión del dueño en su PR.

³ Tercer ciclo (coordenadas polares, error y precisión) entregado el 2026-12-10: 14 preguntas
nuevas y una ficha por subtema, más una pregunta de dificultad ≥ 1100 en cada subtema heredado de
N2 y N3 que no tenía ninguna (7); espera revisión del dueño en su PR.

⁴ Encargo 06 del constructor (prioridad 2) revisado y llevado al banco el 2026-12-11: 51 preguntas
nuevas en estos nueve subtemas ([revisión](encargos/REVISION_ENTREGA_6.md)).

---

## 4. Brechas, en orden de prioridad

Total por escribir para llegar a la meta: **70 en 10.°** y **56 en 11.°**, más la etiqueta de
demanda de los 205 heredados y los ítems difíciles que faltan.

**Prioridad 1 — subtemas vacíos que pide un DBA** (sin ellos el tema no se puede enseñar
completo):

| Subtema | Falta | Por qué primero |
|---|---|---|
| T10.F3 modelación · T10.F4 razón de cambio | 8 + 7 | DBA 3, 6, 7 de 10.°; antesala de C11.D1 |
| C11.F5 exponencial y logarítmica · C11.F6 polares | 6 + 6 | Saber 11 los evalúa; DBA 6 de 11.° |
| C11.L1 sucesiones · C11.L2 error y precisión | 6 + 6 | Saber 11 y DBA 4 de 11.° |
| C11.D1 tasa media e instantánea · C11.P2 gráfica desde f′ | 7 + 7 | DBA 5 de 11.°, el punto débil de la malla (C1) |

**Prioridad 2 — subtemas vacíos o casi vacíos de procedimiento**: T10.A2, T10.A3, T10.A4,
T10.F2, T10.F5, T10.I3, T10.I4, T10.I5, C11.F3 (55 en total); **cubierta** con el encargo 06 (51 preguntas, en el banco el 2026-12-11).

**Prioridad 3 — calidad de lo que ya hay**: la parte de preguntas, **cubierta** con los encargos 08 y 09 (58 preguntas sin rutina, de 900 o más, con al menos una de interpretación y una de argumentación por subtema y 2 de 1100 o más en cada subtema heredado; en el banco el 2026-12-11, [revisión](encargos/REVISION_ENTREGA_7.md)).

- Etiquetar con demanda los 104 heredados de 10.° y los 101 de 11.° (tarea del constructor, reglas
  fijas; el planeador decide las dudas).
- Ítems ≥ 1100 donde no hay ninguno: todo N1–N3 de 10.° salvo oblicuángulos, y C11.D4–D5 (C11.F y C11.L ya tienen al menos uno por subtema desde el tercer ciclo ³).
- Subtemas con exceso de rutina: T10.A1 (11, todas conversiones), T10.F1 (23, casi todas «calcula
  sen 210°»), T10.R2 (16). No se borran; no se les agrega más.

**Prioridad 4 — completar la olimpiada de 11.°** (sigue el plan OP); **cubierta**: el encargo 04
terminó con los cinco temas de 11.° en el banco (Teoría de números 25, Conteo y probabilidad 25,
Geometría 25, Álgebra y funciones 25, Lógica y razonamiento 15; `check_encargo_04.py --final`
pasa; verificado el 2026-12-11). Esas 115 preguntas, como las 115 de 10.°, no llevan etiqueta de
demanda.

---

## 5. Cómo se trabaja desde aquí (propuesta)

Tres frentes en paralelo, cada uno en su hilo, todos leyendo de este mapa:

| Frente | Qué produce | Toma del mapa | Quién |
|---|---|---|---|
| **Preguntas** | lotes por subtema, un PR por lote (como TG y OP) | la fila de § 4: subtema, cuántas, demanda, dificultad | constructor (con verificador) o planeador; el planeador revisa cada clave |
| **Contenido complementario** | una ficha por subtema: explicación corta, ejemplo resuelto, error típico con su corrección; después, las lecciones | objetivo, prerrequisitos y errores del catálogo | planeador redacta, dueño aprueba |
| **Libros** | capítulo → id de subtema, y los ejercicios transcritos y limpios | la lista cerrada de ids | constructor transcribe; el planeador asigna capítulos a ids **[S3]** |

Aparte, y sin depender del mapa: **pruebas de funcionalidad** y **arreglos de diseño**, cada uno en
su hilo.

Orden del primer ciclo: (1) ~~el dueño aprueba este mapa~~ (2026-12-09); (2) se fusiona la pila de
olimpiada en `main`; (3) un lote de Prioridad 1 por semana, empezando por T10.F3–F4 y
C11.D1/C11.P2 (son la misma idea, razón de cambio, en dos grados); (4) las fichas de esos mismos
subtemas, para que pregunta y contenido salgan juntos.

---

## 6. Supuestos (aprobados por el dueño, 2026-12-09)

- **[S1]** El id de subtema vive en este documento, no en los ítems: el banco sigue guardando el
  nombre del subtema. Si más adelante el reporte de estudio necesita el id, se agrega por
  generador.
- **[S2]** Las metas por subtema son un reparto propuesto de la meta del tema (MALLAS § 5); un
  subtema con más ítems que su meta no se recorta.
- **[S3]** Los libros: recomiendo subirlos al proyecto. El planeador asigna cada capítulo a ids del
  mapa (trabajo corto, de decisión) y el constructor transcribe (trabajo largo, repetible). Hasta
  que lleguen, las brechas de Prioridad 1 se escriben con plantillas, como el encargo 03.
- **[S4]** Estadística de 10.° y 11.° queda fuera de este mapa, como en MALLAS § 6 («después»),
  aunque Saber 11 le da 35–40 %; su mapa se abre aparte cuando el dueño lo pida. Pedido el 2026-12-11:
  [`MAPA_ESTADISTICA_10_11.md`](MAPA_ESTADISTICA_10_11.md) (borrador).
- **[S6]** Los dos apartados que el dueño agregó (C11.R0, repaso de álgebra; C11.L0, lo
  infinitesimal) son de lección, no subtemas del banco: no cambian la lista cerrada de
  `src/domain/bank/mapa_10_11.py` ni piden enmienda a la spec 008. Si más adelante se quiere que
  tengan rating propio, ahí sí hace falta la enmienda.
- **[S5]** Las «fichas» de contenido complementario son texto para el estudiante dentro de la app
  (no PDF para el docente).

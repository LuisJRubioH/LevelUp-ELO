# Fichas de contenido complementario — 10.° y 11.°

Una ficha por subtema del mapa ([`MAPA_CONTENIDO_10_11.md`](../MAPA_CONTENIDO_10_11.md) § 5,
frente «Contenido complementario»): **explicación corta, ejemplo resuelto y error típico con su
corrección**. Son texto para el estudiante dentro de la app (supuesto **[S5]** del mapa), escrito
aquí para que el dueño lo apruebe antes de llevarlo a la app.

| Id | Subtema | Ficha | Estado |
|---|---|---|---|
| T10.F3 | modelación de fenómenos periódicos | [T10.F3_modelacion_fenomenos_periodicos.md](T10.F3_modelacion_fenomenos_periodicos.md) | en la app (FC); el dueño revisa el texto |
| T10.F4 | razón de cambio | [T10.F4_razon_de_cambio.md](T10.F4_razon_de_cambio.md) | en la app (FC); el dueño revisa el texto |
| C11.D1 | tasa media e instantánea | [C11.D1_tasa_media_e_instantanea.md](C11.D1_tasa_media_e_instantanea.md) | en la app (FC); el dueño revisa el texto |
| C11.P2 | gráfica a partir de la derivada | [C11.P2_grafica_a_partir_de_la_derivada.md](C11.P2_grafica_a_partir_de_la_derivada.md) | en la app (FC); el dueño revisa el texto |
| C11.F5 | exponencial y logarítmica | [C11.F5_exponencial_y_logaritmica.md](C11.F5_exponencial_y_logaritmica.md) | en la app (FC); el dueño revisa el texto |
| C11.L1 | sucesiones y aproximación | [C11.L1_sucesiones_y_aproximacion.md](C11.L1_sucesiones_y_aproximacion.md) | en la app (FC); el dueño revisa el texto |

### Lecciones de entrada (apartados sin calificación)

Dos apartados del mapa no son subtemas del banco sino lecciones cortas de entrada, sin rating propio
(supuesto **[S6]** del mapa). Se escriben aquí, con el mismo encabezado que una ficha, para que se
muestren por el mismo camino que las fichas.

| Id | Apartado | Lección | Va antes de | Estado |
|---|---|---|---|---|
| C11.R0 | repaso de expresiones algebraicas | [C11.R0_repaso_expresiones_algebraicas.md](C11.R0_repaso_expresiones_algebraicas.md) | inecuaciones (C11.R4) | borrador, espera al dueño |
| C11.L0 | exploración de lo infinitesimal | [C11.L0_exploracion_de_lo_infinitesimal.md](C11.L0_exploracion_de_lo_infinitesimal.md) | sucesiones y límites (C11.L1, C11.L3) | borrador, espera al dueño |

## Formato de una ficha

- **Para qué**: el objetivo del mapa, dicho al estudiante.
- **Antes de empezar**: los prerrequisitos del mapa, en una línea.
- **La idea**: la explicación corta (unas 150 palabras), con la notación de la app (`$…$`, coma
  decimal `2{,}5`).
- **Ejemplo resuelto**: un problema con sus pasos. Los números no son los de ninguna pregunta del
  banco, para que la ficha no regale una respuesta.
- **Error típico**: el error más frecuente del subtema, con su etiqueta del catálogo
  (`Implementacion/encargos/catalogo_errores_10_11.json`), un ejemplo del error y su corrección.
- **Para practicar**: el subtema del banco donde están sus preguntas.

## Cómo llegan a la app (spec 008 FC)

La API lee esta carpeta al arrancar (`api/fichas.py`, formato en `src/domain/bank/fichas.py`): una
ficha nueva o corregida se ve al desplegar, sin migración. El estudiante la encuentra en el mapa del
curso, bajo el sendero, agrupada por tema, y en la práctica, tras fallar una pregunta de su subtema
(«Repasa la ficha»). Un curso la muestra si tiene preguntas vivas de ese tema y subtema (Olimpiada
11.° también, por las de «Funciones»).

CI (`tests/unit/domain/test_spec008_fc_fichas.py`) falla si una ficha no sigue el formato de arriba:
el id del título debe ser el del archivo, «Para practicar» debe nombrar curso → tema → *subtema* de
las listas cerradas del mapa, la etiqueta del error debe estar en el catálogo y no puede haber dos
fichas del mismo subtema. Al estudiante no le llegan la etiqueta del error ni los ids del mapa
citados entre paréntesis.

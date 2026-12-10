# Fichas de contenido complementario — 10.° y 11.°

Una ficha por subtema del mapa ([`MAPA_CONTENIDO_10_11.md`](../MAPA_CONTENIDO_10_11.md) § 5,
frente «Contenido complementario»): **explicación corta, ejemplo resuelto y error típico con su
corrección**. Son texto para el estudiante dentro de la app (supuesto **[S5]** del mapa), escrito
aquí para que el dueño lo apruebe antes de llevarlo a la app.

| Id | Subtema | Ficha | Estado |
|---|---|---|---|
| T10.F3 | modelación de fenómenos periódicos | [T10.F3_modelacion_fenomenos_periodicos.md](T10.F3_modelacion_fenomenos_periodicos.md) | borrador, espera al dueño |
| T10.F4 | razón de cambio | [T10.F4_razon_de_cambio.md](T10.F4_razon_de_cambio.md) | borrador, espera al dueño |
| C11.D1 | tasa media e instantánea | [C11.D1_tasa_media_e_instantanea.md](C11.D1_tasa_media_e_instantanea.md) | borrador, espera al dueño |
| C11.P2 | gráfica a partir de la derivada | [C11.P2_grafica_a_partir_de_la_derivada.md](C11.P2_grafica_a_partir_de_la_derivada.md) | borrador, espera al dueño |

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

Las fichas no se guardan todavía en la app: falta decidir cómo se muestran (una pantalla antes de la
práctica del subtema, o un bloque de la lección cuando existan las de 10.° y 11.°). Esa decisión es
del dueño y es una entrega aparte.

## Formato de una lección de entrada

Mismo encabezado que una ficha (**Para qué**, **Antes de empezar**) y el mismo cierre (**Para
practicar**), pero en lugar de una sola idea tiene **cuatro paradas** cortas. En C11.R0 cada parada
trae regla, ejemplo resuelto, error típico (con la etiqueta de la ruta de «Álgebra básica») y un
*Comprueba*; en C11.L0, algo que calcular antes de leer la conclusión. Las soluciones van al final.
No hay preguntas calificadas: la práctica de C11.R0 es la ruta de «Álgebra básica» y las preguntas
que salen de C11.L0 viven en el subtema *sucesiones y aproximación* (C11.L1).

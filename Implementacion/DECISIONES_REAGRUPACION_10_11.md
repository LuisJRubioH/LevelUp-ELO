# Decisiones para reagrupar el banco de 10.° y 11.° y crear Saber 11

> **Decidido (dueño, 2026-12-09):** las cuatro recomendaciones, con dos ajustes: el curso de 11.° se
> llama **«Precálculo y cálculo»**, y la ejecución va en **un PR por tarea**. Reagrupación: spec 008
> entrega RG.

Planeador, 2026-12-08. Para el dueño. Es el paso 2 del plan del planeador en
`MALLAS_10_11_BRECHAS_Y_MAPA.md` § 6: una entrega nueva de la spec 008 (banco de preguntas). Cada
decisión trae las opciones, lo que implica cada una y la recomendación. Lo medido en el repositorio
lleva su número; lo de producción no se puede medir desde aquí y se dice.

## Lo que ya está decidido (no se pregunta)

- 10.° y 11.° en **4 niveles, uno por periodo**; los temas y subtemas de MALLAS § 5 (2026-12-08).
- **Olimpiada 11.°** suma, del curso nuevo de 11.°, solo *Números reales y desigualdades* y
  *Funciones*; conserva Trigonometría y Álgebra básica.
- Curso **«Saber 11 — Matemáticas»** en el bloque Colegio, temas = las tres categorías del Icfes,
  abierto a la práctica y a los simulacros del docente.

## Medido hoy

- `trigonometria`: **103** ítems, **un solo tema** («Trigonometría»), dificultad 600–1200.
- `olimpiada_10` y `olimpiada_11` llevan **cada uno 103 copias** de esos ítems (`OLI10-trig…`,
  `OLI11-trig…`), también con el tema «Trigonometría».
- Una prueba armada por un docente lee sus preguntas con el mismo filtro que excluye las
  retiradas (`api/routers/student.py:943`, `_items_from_template` → `get_items_from_db`): **una
  pregunta retirada desaparece de las pruebas que la usan, sin aviso.**
- Cuántos estudiantes tienen rating en «Trigonometría» y cuántas pruebas usan esas preguntas solo
  se sabe en producción (una consulta de solo lectura que el dueño puede correr; el planeador la
  escribe si se pide).

## D1 — Cómo pasan los 103 ítems de Trigonometría a sus temas nuevos

Hoy la regla FR-011 dice que **un id nunca cambia de tema**: para cambiarlo, id nuevo y el viejo
retirado.

| Opción | Qué pasa |
|---|---|
| **A. Cambiar el tema en su sitio, una sola vez, con registro** *(recomendada)* | Los ids se quedan. Una lista revisada (`id → tema nuevo`, la del encargo 01) se aplica al banco y al manifiesto; el CI acepta ese cambio solo si está en la lista, como hizo la entrega T con DIAN y EPA8 antes de que existiera el manifiesto. Las pruebas armadas, las copias de olimpiada, la calibración de cada ítem y su historial de intentos siguen intactos. Es una excepción escrita a FR-011, no un hueco: la regla sigue para todo lo demás. |
| B. Ids nuevos, los viejos retirados (la regla de hoy) | 103 ítems retirados y 103 nuevos (y lo mismo en las dos olimpiadas: 412 movimientos). **Las pruebas que usen esas preguntas las pierden sin aviso.** La dificultad calibrada se copia, pero la incertidumbre (RD) de cada ítem vuelve a empezar. |

## D2 — Qué pasa con el rating que los estudiantes ya tienen en «Trigonometría»

El tema viejo desaparece; los nuevos son seis. Un rating nunca se reconstruye desde los intentos
(AGENTS.md R15).

| Opción | Qué pasa |
|---|---|
| **A. Se copia a cada tema nuevo como punto de partida aproximado** *(recomendada)* | Cada estudiante con rating en «Trigonometría» queda con ese mismo valor en los seis temas, marcado *aproximado* y con procedencia; la fila vieja se archiva (como la reparación de la entrega T, al revés). El rating del curso no cambia el día del cambio; cada tema se separa con las respuestas siguientes. |
| B. Se archiva y los temas nuevos empiezan sin rating | El estudiante ve «pendiente de diagnóstico» en un curso que ya practicaba; en la Liga no puede entrar a Trigonometría hasta hacer el diagnóstico (spec 007 G1). |

## D3 — El curso de 11.°

| Opción | Qué pasa |
|---|---|
| **A. Curso Colegio nuevo con copias** *(recomendada)* | Las preguntas de Cálculo Diferencial que el encargo 01 asigna a 11.° (unas 100) se **copian** con ids propios, como las de olimpiada, por un generador que el CI revisa byte a byte; Cálculo Diferencial (Universidad) queda igual. Se suman las preguntas nuevas del encargo 03 (Números reales y desigualdades). |
| B. Mover las preguntas | Se retiran de Cálculo Diferencial: el curso universitario pierde la mitad de su banco y sus pruebas, las preguntas. |

**Nombre** (el curso lo ve cualquier estudiante de Colegio, que no lleva grado):
«Matemáticas 11.° — Precálculo y cálculo» (recomendado: dice el grado y el contenido) o
«Precálculo y Cálculo».

**Y el de 10.°**: con cónicas dentro, «Trigonometría» se queda corto. Recomendado: renombrar el
curso a «Trigonometría y Geometría Analítica» (mismo id `trigonometria`; solo cambia el nombre en
el catálogo; los estudiantes no pierden nada).

## D4 — Saber 11 (solo para que lo sepas; no hace falta decidir)

- Curso `saber11_matematicas`, «Saber 11 — Matemáticas», bloque Colegio.
- Un generador lleva `items/source/saber11/` (el encargo 02) al banco: id por el contenido de la
  pregunta (`S11-<huella>`), así reordenar un lote no cambia ningún id; una pregunta corregida
  recibe id nuevo y la vieja queda retirada (FR-011); `competencia`, `contexto` y `generico` van
  a las etiquetas del ítem; las imágenes a WebP (D6).

## D5 — Cómo se ejecuta

| Opción | Qué pasa |
|---|---|
| **A. Como G2: el planeador escribe enmienda, plan, tareas y código seguidos; tú revisas todo en un pull request** *(recomendada por tiempo)* | Más rápido; el riesgo es que una decisión de detalle se revise ya escrita en código. |
| B. Proceso completo: primero un pull request de documentos (enmienda + plan + tareas), lo apruebas, luego el código | Lo que pide la constitución para una entrega nueva; un día más. |

En los dos casos **nada llega a producción** sin que tú fusiones, y la reagrupación necesita la
entrega del encargo 01 (la lista `id → tema`), que el constructor sube con su próximo push.

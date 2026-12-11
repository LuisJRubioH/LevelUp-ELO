# Revisión — Estadística 10.° y 11.°, primera entrega (spec 008 ES)

Fecha: 2026-12-11 · Planeador · Mapa: [`MAPA_ESTADISTICA_10_11.md`](../MAPA_ESTADISTICA_10_11.md)

La dueña confirmó **dos cursos** (2026-12-11, «son dos cursos») y pidió seguir sin ella. Esta entrega
abre `estadistica_10` («Estadística 10.°») y `estadistica_11` («Estadística 11.°») y los llena.

## Qué quedó

| | 10.° | 11.° |
|---|---|---|
| Copiados (Saber 11 y `probabilidad`, id `ES<g>-<id de origen>`) | 44 | 63 |
| Preguntas nuevas (las 103 que el mapa pedía, prioridades 1–3) | 51 | 52 |
| Preguntas nuevas sin rutina (segunda tanda, `demanda_01.json`) | 8 | 21 |
| Banco | 103 | 136 |
| Fichas (una por subtema) | 14 | 15 |

- Fuente: [`items/source/estadistica_10_11/`](../../items/source/estadistica_10_11/) — `copias.json`
  (qué ítem va a qué subtema, con su demanda) y `nuevos/*.json` (con solución y error nombrado por
  distractor). Generador `scripts/build_estadistica_bank.py`; CI exige su `--check`.
- Claves: las respuestas numéricas de las preguntas nuevas se recalcularon por programa (42/42 en
  la primera tanda y las 24 de la segunda); todas coinciden. Las conceptuales se leyeron una por una.
- Todo subtema tiene ≥ 3 ítems vivos, ≥ 2 de dificultad ≥ 1100 y como máximo la mitad de rutina;
  todo ítem lleva una etiqueta de demanda.
- **Sendero**: los dos cursos recorren la ruta de § 3 del mapa de Estadística, como 10.° y 11.°
  (#236). CI exige que esa tabla y las listas cerradas coincidan.

## Supuestos para la dueña

1. **Copiar los 107 existentes** ([E3]). No lo confirmaste: Saber 11 y `probabilidad` conservan sus
   ítems; los cursos nuevos reciben una copia con id propio. Si prefieres solo preguntas nuevas, se
   vacía `copias.json` y se regenera (las copias publicadas quedarían retiradas, FR-011).
2. **Rutina**: las copias de `probabilidad` (todas rutina) dejaban 7 subtemas con más de la mitad
   de rutina (E10.P1, E10.P4, E11.T1, E11.T2, E11.P2, E11.P3, E11.P4). Se resolvió escribiendo 29
   preguntas más de interpretación, modelación y argumentación en esos subtemas (no quitando
   copias). Ahora ninguno pasa de la mitad, y CI lo exige.
3. **Demanda de las copias**: Saber 11 trae su competencia (Formulación → `modelacion`, salvo 4
   de cálculo directo → `rutina`); `probabilidad` → `rutina`, salvo los 2 de Bayes → `modelacion`.
4. **Sendero con los mismos supuestos que 10.° y 11.°**: recorrido libre, un paso queda hecho con
   5 respuestas y ≥ 70 %, sin lecciones de entrada (el mapa de Estadística no tiene filas
   «Apartado»). Un prerrequisito de 11.° puede ser un subtema de 10.° (se muestra con el nombre
   del curso).
5. **Catálogo de errores**: las 29 etiquetas de las fichas llevan descripción escrita a mano; las
   otras (de los distractores de las preguntas nuevas) llevan una descripción armada a partir de la
   etiqueta y, como ejemplo, la opción que la usa. Conviene pulirlas si se van a mostrar.
6. **Olimpiada y Semillero** no copian estos cursos ([E5]).
7. **Fichas**: texto nuevo, sin revisar por la dueña (mismo estado que las de trigonometría).

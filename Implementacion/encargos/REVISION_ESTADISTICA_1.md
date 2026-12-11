# Revisión — Estadística 10.° y 11.°, primera entrega (spec 008 ES)

Fecha: 2026-12-11 · Planeador · Mapa: [`MAPA_ESTADISTICA_10_11.md`](../MAPA_ESTADISTICA_10_11.md)

La dueña confirmó **dos cursos** (2026-12-11, «son dos cursos») y pidió seguir sin ella. Esta entrega
abre `estadistica_10` («Estadística 10.°») y `estadistica_11` («Estadística 11.°») y los llena.

## Qué quedó

| | 10.° | 11.° |
|---|---|---|
| Copiados (Saber 11 y `probabilidad`, id `ES<g>-<id de origen>`) | 44 | 63 |
| Preguntas nuevas (las 103 que el mapa pedía, prioridades 1–3) | 51 | 52 |
| Banco | 95 | 115 |
| Fichas (una por subtema) | 14 | 15 |

- Fuente: [`items/source/estadistica_10_11/`](../../items/source/estadistica_10_11/) — `copias.json`
  (qué ítem va a qué subtema, con su demanda) y `nuevos/*.json` (con solución y error nombrado por
  distractor). Generador `scripts/build_estadistica_bank.py`; CI exige su `--check`.
- Claves: las 42 respuestas numéricas de las preguntas nuevas se recalcularon por programa; 42/42
  coinciden. Las conceptuales se leyeron una por una.
- Todo subtema tiene ≥ 3 ítems vivos y ≥ 2 de dificultad ≥ 1100; todo ítem lleva una etiqueta de
  demanda.

## Supuestos para la dueña

1. **Copiar los 107 existentes** ([E3]). No lo confirmaste: Saber 11 y `probabilidad` conservan sus
   ítems; los cursos nuevos reciben una copia con id propio. Si prefieres solo preguntas nuevas, se
   vacía `copias.json` y se regenera (las copias publicadas quedarían retiradas, FR-011).
2. **Rutina por encima de la mitad en 7 subtemas** — E10.P1 (9 de 12), E10.P4 (6 de 10), E11.T1
   (8 de 10), E11.T2 (8 de 11), E11.P2 (4 de 7), E11.P3 (6 de 9), E11.P4 (9 de 12). Son los que
   reciben muchas copias de `probabilidad` (todas rutina). Las preguntas nuevas de esos subtemas ya
   son todas no rutina; para bajar de la mitad habría que no copiar parte de `probabilidad` o
   escribir más.
3. **Demanda de las copias**: Saber 11 trae su competencia (Formulación → `modelacion`, salvo 4
   de cálculo directo → `rutina`); `probabilidad` → `rutina`, salvo los 2 de Bayes → `modelacion`.
4. **Sin sendero todavía**: la ruta del mapa solo lee `MAPA_CONTENIDO_10_11.md`. Los dos cursos se
   ven con el mapa genérico del curso (temas y fichas). Agregar su ruta es una entrega aparte.
5. **Catálogo de errores**: las 29 etiquetas de las fichas llevan descripción escrita a mano; las
   otras (de los distractores de las preguntas nuevas) llevan una descripción armada a partir de la
   etiqueta y, como ejemplo, la opción que la usa. Conviene pulirlas si se van a mostrar.
6. **Olimpiada y Semillero** no copian estos cursos ([E5]).
7. **Fichas**: texto nuevo, sin revisar por la dueña (mismo estado que las de trigonometría).

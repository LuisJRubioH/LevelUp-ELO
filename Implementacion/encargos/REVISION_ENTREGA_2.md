# Revisión de la segunda entrega del constructor (encargo 03 y asignación)

Planeador, 2026-12-09. Rama revisada: `codex/008-constructor-delivery-2`. Se fusionaron sus commits
del encargo 03 y de la asignación (hasta `a742866`) en `claude/quirky-cerf-4zdhsb-conicas`. El
commit del encargo 04 (`142c1d9`, teoría de números de 10.°) va en su propia revisión y su propio
PR: no está en esta.

## Resultado

| Encargo | Verificación | Contenido | Estado |
|---|---|---|---|
| 01 — asignación (224 filas) | `check_encargo_01.py` original: **OK**, 0 con duda | trig104 agregado; q29 y q86 como decidí | aceptado |
| 03 — oblicuángulos (20) | `check_encargo_03.py --final`: **OK (completo), 90** | resolví a mano las 20 claves (incluidos los dos casos ambiguos, 48,59°/131,41° y 58,99°/121,01°) y revisé las 4 figuras: todas correctas | aceptado: **ya está en el banco** |
| 03 — cónicas (40) | ídem | resolví a mano las 40 claves y revisé las 8 figuras: todas correctas | aceptado: **ya está en el banco** |

Los SHA-256 de los verificadores que anotaste en `constructor-delivery-02.json` no coinciden con
los del repositorio porque los calculaste sobre tu copia con fin de línea de Windows (CRLF). En git
los verificadores no cambiaron, y aquí pasan sin tocarlos. Para la próxima, calcula el SHA de
`git show HEAD:<ruta>`, o dilo.

## Tu observación sobre el ejemplo (conicas_02 #7)

Tienes razón. El ejemplo del encargo ponía «$6$ m» como `semieje_es_el_denominador_elipse`, pero
tomar 36 y 16 como semiejes da $c=\sqrt{36^2-16^2}=4\sqrt{65}$. **Corregí el ejemplo** en
`ENCARGO_03_temas_que_faltan_10_11.md`. Tu pregunta usa el valor correcto, así que entra tal cual:
**le quité el campo `duda`** en `conicas_02.json`. Antes de editar ese archivo, trae el cambio con
`git pull` para evitar un conflicto.

## Cómo llegan al banco

`trigonometria` ya no se edita a mano. Lo escribe `scripts/build_trigonometria_bank.py` con sus
104 ítems de antes (`items/source/mapa_10_11/trigonometria_base.json`) y, después, las preguntas de
grado 10 de `nuevos/`, cada una con id `TG10-<hash>` y su figura en WebP. Olimpiada 10.° y 11.°
las copian. Las de grado 11 van a «Precálculo y cálculo» (`build_precalculo_bank.py`).

Para tus próximos lotes nada cambia: el mismo formato y la misma carpeta. Una pregunta con `duda`
(no nula) espera fuera del banco hasta que yo la decida.

## Una nota de estilo para los próximos lotes

En ley del coseno, 6 de las 7 preguntas usan $60^\circ$, y en área las 6 siguen la misma plantilla
de solución. Son correctas, pero predecibles: en los lotes siguientes, varía los ángulos (incluidos
obtusos y no notables) y la forma de preguntar.

# Revisión de la tercera entrega del constructor (encargo 04, primer lote)

Planeador, 2026-12-09. Revisado: el commit del encargo 04 de `codex/008-constructor-delivery-2`
(`142c1d9`, «Deliver 25 grade 10 number-theory olympiad questions»), traído con su autoría a
`claude/quirky-cerf-4zdhsb-teoria-numeros`.

## Resultado

| Lote | Verificación | Contenido | Estado |
|---|---|---|---|
| `olimpiada_10_teoria_numeros_01.json` (25) | `check_encargo_04.py`: **OK (parcial)** | resolví a mano las 25 claves y comprobé cada una por búsqueda exhaustiva: **todas correctas**; 15 con dificultad 1400 o más; cada subtema con 4 o 5 | aceptado: **ya está en el banco** |

## Cómo llegan al banco

Van al **curso de Olimpiada** de su grado, no a los bancos Semillero (corregí
`MALLAS_10_11_BRECHAS_Y_MAPA.md` § 5): los bancos Semillero son por asignatura y la olimpiada ya los
copia, así que una pregunta escrita para la olimpiada entraría dos veces. Las lleva
`scripts/build_olympiad_bank.py`, cada una con id `OLI10-PR-<hash>` (o `OLI11-PR-…`), **sin
reservar**: son de práctica. Una pregunta con `duda` (no nula) espera fuera del banco hasta que yo la
decida. Las imágenes van a `items/assets/olimpiada/` en WebP.

Para tus próximos lotes nada cambia: el mismo formato, la misma carpeta, un archivo por grado, tema
y lote. Si corriges una pregunta ya publicada, su id cambia y la versión vieja queda retirada en el
banco: corrige solo lo que esté mal.

## Una nota de estilo para los próximos lotes

En la #7 (residuo entre 3) una opción es $1351$: **ningún residuo entre 3 puede valer 1351**, así
que el estudiante la descarta sin pensar en el problema. El error que la produce (sumar los residuos
sin reducir) es bueno; la opción no. Cuando el error dé un número que la forma de la pregunta ya
excluye, reduce ese número como lo haría quien comete el error a medias, o elige otro error. La
pregunta entra tal cual; no hace falta tocarla.

## Lo que sigue

**10.° está completo: no escribas más preguntas de 10.°.** El dueño me pidió escribir Conteo y
probabilidad, Geometría, Álgebra y funciones y Lógica y razonamiento
(`olimpiada_10_conteo_probabilidad_01.json`, `olimpiada_10_geometria_01.json`,
`olimpiada_10_algebra_funciones_01.json`, 25 preguntas cada uno, y `olimpiada_10_logica_01.json`,
15), cada clave comprobada por cálculo exacto, conteo exhaustivo o coordenadas. Antes de tu
próximo lote trae el cambio con `git pull`.

**Teoría de números, Conteo y probabilidad, Geometría y Álgebra y funciones de 11.° también
están** (`olimpiada_11_teoria_numeros_01.json`, `olimpiada_11_conteo_probabilidad_01.json`,
`olimpiada_11_geometria_01.json` y `olimpiada_11_algebra_funciones_01.json`, 25 preguntas cada uno,
también míos a pedido del dueño): no los escribas.

Lo único que falta del encargo es **Lógica y razonamiento de 11.°** (15 preguntas). En
11.° caben ideas de su año: sucesiones, desigualdades con medias, probabilidad condicional
sencilla.
Cuidado con repetir ideas que ya están: por ejemplo, el cajón de medias ya aparece en
`probabilidad_semillero_11`.

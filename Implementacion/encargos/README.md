# Encargos del constructor

El planeador decide y revisa; el constructor hace el trabajo largo y repetible con reglas fijas.

**Desde el 2026-12-12 al constructor le quedan solo las imágenes (encargos 11 y 12, al final de
esta página).** Lo decidió la dueña: las preguntas que faltan las escribe el planeador. Los
encargos de preguntas de abajo quedan como registro.

Cada encargo trae su verificador: una entrega se acepta solo si el verificador **original** (el de
esta carpeta, sin editar) dice `OK`.

## En qué orden

| # | Encargo | Estado | Verificador |
|---|---|---|---|
| 01 | [Asignar nivel, tema y subtema a los 223 ítems de 10.° y 11.°](ENCARGO_01_asignar_temas_10_11.md) | **aceptado** 2026-12-09 ([revisión](REVISION_ENTREGA_1.md)) | `check_encargo_01.py` |
| 02 | [Preguntas de preparación Saber 11](ENCARGO_02_saber11_matematicas.md) | lotes 1 y 2 **aceptados** (120 preguntas, ya en el banco; revisiones [1](REVISION_ENTREGA_1.md) y [4](REVISION_ENTREGA_4.md)); siguen lotes | `python scripts/build_saber11_bank.py` |
| 03 | [Preguntas nuevas para los tres temas que le faltan al banco de 10.° y 11.°](ENCARGO_03_temas_que_faltan_10_11.md) | **aceptado** (reales, oblicuángulos y cónicas, ya en el banco; [revisión](REVISION_ENTREGA_2.md)) | `check_encargo_03.py` |
| 04 | [Olimpiada 10.° y 11.°: lo propio de la olimpiada](ENCARGO_04_olimpiada_10_11.md) | **terminado** ([revisión](REVISION_ENTREGA_3.md)) | `check_encargo_04.py` |
| 05 | [Preguntas de gráfica para las lecciones de 10.° y 11.°](ENCARGO_05_graficas_10_11.md) | **aceptado** 2026-12-10 (44/44, [revisión](REVISION_ENTREGA_4.md)); esperan en su carpeta a las lecciones | `check_encargo_05.py` |
| 06 | [Preguntas para los subtemas casi vacíos de 10.° y 11.° (prioridad 2 del mapa)](ENCARGO_06_prioridad_2_del_mapa_10_11.md) | **aceptado** 2026-12-11 (51/51, ya en el banco; [revisión](REVISION_ENTREGA_6.md)) | `check_encargo_06.py` |
| 07 | [Etiquetar la demanda de los ítems heredados de 10.° y 11.°](ENCARGO_07_demanda_de_los_heredados_10_11.md) | **aceptado** 2026-12-11 (204/204, las 14 dudas decididas; [revisión](REVISION_ENTREGA_5.md)); en el banco como etiqueta desde el 2026-12-11 (los generadores de `trigonometria` y `precalculo_calculo` la leen de `demanda_existentes.json`) | `check_encargo_07.py` |

El 06 fue primero (**aceptado** 2026-12-11, 51/51 ya en el banco; [revisión](REVISION_ENTREGA_6.md)): son los subtemas que el mapa marca como prioridad 2 (procedimientos con cero o
casi cero preguntas: arco y sector, coterminales, velocidad angular, gráficas e inversas
trigonométricas, suma y diferencia, ángulo doble, verificación de identidades y, en 11.°,
transformaciones de gráficas). El 07 es corto y de reglas fijas, como el 01: sirve para cambiar
de tipo de trabajo entre lotes.

El 08 y el 09 son la prioridad 3 del mapa («calidad de lo que ya hay»): el 07 mostró que los
heredados son casi todos rutina, sin preguntas de interpretación ni de argumentación, y que en
10.° ninguno pasa de 880. Piden solo preguntas que no son rutina, de 900 o más, y hasta dos de
1100 o más por subtema.

| # | Encargo | Estado | Verificador |
|---|---|---|---|
| 08 | [Preguntas difíciles y que no son rutina en los subtemas heredados de 10.° (prioridad 3)](ENCARGO_08_dificiles_y_no_rutina_10.md) | **hecho** 2026-12-11 por el planeador (el constructor se quedó sin tokens): 28 preguntas, en el banco ([revisión](REVISION_ENTREGA_7.md)) | `check_encargo_08.py` |
| 09 | [Preguntas que no son rutina en los subtemas heredados de 11.° (prioridad 3)](ENCARGO_09_dificiles_y_no_rutina_11.md) | **hecho** 2026-12-11 por el planeador: 30 preguntas, en el banco ([revisión](REVISION_ENTREGA_7.md)) | `check_encargo_09.py` |

El 10 es de Estadística, los dos cursos abiertos el 2026-12-11: 21 de sus 29 subtemas tenían 6 o 7
preguntas y 15 casi ninguna por debajo de 900. Pide 3 más en cada uno, con preguntas de entrada
donde faltan. Lo escribió el planeador el 2026-12-12 (el constructor no lo había empezado: no hay
rama `codex/` con archivos `profundidad_`).

| # | Encargo | Estado | Verificador |
|---|---|---|---|
| 10 | [Más preguntas, y de entrada, en los subtemas cortos de Estadística 10.° y 11.°](ENCARGO_10_profundidad_estadistica_10_11.md) | **hecho** 2026-12-12 por el planeador: 63 preguntas, en el banco ([revisión](REVISION_ENTREGA_8.md)) | `check_encargo_10.py` |

## Cómo entregar

1. Trabaja en tu rama, nunca en `main`, en el repositorio `LuisJRubioH/LevelUp-ELO`.
2. **Un commit por lote**, con el resultado del verificador en el mensaje (la última línea, la del
   `OK`).
3. Sube la rama (`git push -u origin <tu-rama>`) y dile al dueño el nombre de la rama y el commit.
   Puedes trabajar en local y subir varios lotes juntos; el planeador revisa lo que está en GitHub,
   así que cada push es lo que entra a revisión. Las entregas de 01 y 02 van en el primero.
4. No abras pull request salvo que el dueño lo pida.

## Lo que no se toca

- Los archivos de esta carpeta: encargos, verificadores, `_comun.py` y `catalogo_errores_10_11.json`.
  Si una regla o el catálogo te parece mal, dilo en el campo `duda` de la pregunta o en el mensaje
  del commit; el planeador lo corrige aquí.
- `items/bank/`, `items/id_manifest.json`, `src/`, `scripts/`, `tests/`, `frontend/`.

## Cómo se corre un verificador

Desde la raíz del repositorio, con Python 3.10 o más, sin instalar nada:

```bash
python -I Implementacion/encargos/check_encargo_03.py
```

Sin `--final` revisa la forma de lo que haya, aunque sea un lote; con `--final` exige además las
metas del encargo. Imprime `OK` o un error por línea, con el archivo y el número de la pregunta.

## Encargos de imágenes (en Codex): lo que le queda al constructor

Estos no son preguntas: se hacen con la herramienta de imágenes de Codex, adjuntando siempre la
referencia de identidad de KatIA. Los prompts viven en `Implementacion/image-prompts/`.

| # | Encargo | Estado | Verificador |
|---|---|---|---|
| 11 | [Una imagen de prueba de KatIA por mundo nuevo (10.°, 11.° y Estadística)](ENCARGO_11_imagen_de_prueba_katia_10_11.md) | **siguiente**: 3 portadas. Con ellas la dueña aprueba el vestuario y el parecido antes de las 23 de la fase 1 | `check_encargo_11.py` |
| 12 | [Fondos nuevos para el mapa del curso (uno por unidad y uno general)](ENCARGO_12_fondos_del_mapa.md) | **entregado**: los 56 fondos están en la app, en `frontend/public/mapa/` | `check_encargo_12.py` |

**Desde el 2026-12-22 los encargos viven aquí** (lo pidió la dueña: no los pega más en Codex). Para
empezar uno, ella le escribe al constructor solo la ruta, por ejemplo: «Haz el encargo
`Implementacion/encargos/ENCARGO_21_correcciones.md` de la rama `claude/encargo-21`». El encargo dice
en qué rama entregar y cómo correr su verificador, que está en esta misma carpeta. Los encargos 13
a 20 se pegaron en Codex y ya están entregados y en la app.

| # | Encargo | Estado | Verificador |
|---|---|---|---|
| 21 | [Correcciones del encargo 20: quitar la cruz roja y rehacer 8 imágenes flojas](ENCARGO_21_correcciones.md) | **entregado** el 2026-12-22: 15 imágenes (7 editadas, 8 rehechas), puestas en la app en el PR #305. Pedido por la dueña el 2026-12-21 | `check_encargo_21.py` |
| 22 | [Banners ilustrados de los cursos de colegio y de concurso](ENCARGO_22_banners_de_cursos.md) | **entregado** el 2026-12-22: 13 banners, puestos en la app en el PR #309. Pedido por la dueña el 2026-12-22 | `check_encargo_22.py` |
| 23 | [Banners ilustrados de los cursos de universidad y de concurso público](ENCARGO_23_banners_universidad.md) | **entregado** 2026-12-22: 7 de 7, revisados y en la app como WebP | `check_encargo_23.py` |
| 24 | [Fondos del mapa para los cursos que usan el fondo general](ENCARGO_24_fondos_mapa_cursos.md) | **entregado** el 2026-12-22: 26 de 26, revisados y en la app como tiras WebP en `frontend/public/mapa/` | `check_encargo_24.py` |
| 25 | [Dos reacciones nuevas de KatIA: pensando y «Repasa la ficha»](ENCARGO_25_reacciones_katia.md) | **entregado** el 2026-12-22: 2 de 2, revisadas y en la app como WebP en `frontend/public/katia/` | `check_encargo_25.py` |
| 26 | [Dibujos y código de los niveles de Álgebra México, Perú, Islas y China](ENCARGO_26_dibujos_algebra_mexico_china.md) | **siguiente**: 44 imágenes en 4 lotes, uno por nivel, y el código que las pone en las lecciones. Pedido por la dueña el 2026-12-22. Rama de entrega `codex/encargo26-algebra` | `check_encargo_26.py` |

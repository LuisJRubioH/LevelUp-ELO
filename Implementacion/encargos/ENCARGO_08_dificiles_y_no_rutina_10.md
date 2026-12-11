# Encargo 08 — Preguntas difíciles y que no son rutina en los subtemas heredados de 10.° (prioridad 3 del mapa)

Para: el agente constructor. Planeador: la sesión que mantiene
[`MAPA_CONTENIDO_10_11.md`](../MAPA_CONTENIDO_10_11.md) (§ 4, prioridad 3: «calidad de lo que
ya hay»). Entrega: ver [`README.md`](README.md) de esta carpeta. Va **después del 06**; el 09 es
el mismo trabajo para 11.° y puede ir en paralelo.

## Para qué

Los 103 ítems heredados de Trigonometría (10.°) tienen dos huecos que el encargo 07 dejó a la
vista al etiquetar su demanda:

- **Casi todos son rutina.** De los nueve subtemas de abajo, siete tienen solo preguntas de
  rutina («calcula sen 210°», «pasa 135° a radianes»), y en los nueve juntos no hay **ni una**
  de interpretación ni de argumentación. Saber 11 pide unas 34 % de interpretación y 23 % de
  argumentación.
- **Ninguno es difícil.** Ninguno pasa de 880, salvo una pregunta de elevación. Un estudiante
  bueno se queda sin preguntas y su rating no sube.

Este encargo **no agrega más rutina**: el mapa dice que esos subtemas ya tienen de sobra
(T10.A1, T10.F1, T10.R2). Son **28 preguntas**, todas de interpretación, argumentación o
modelación, y casi todas de 1100 o más.

| Id del mapa | Tema (grado · nivel) | Subtema | Hay (rutina) | Escribes | De ellas, ≥ 1100 |
|---|---|---|---|---|---|
| T10.A1 | Ángulos y su medida (10 · N1) | grados y radianes | 11 (11) | **3** | 2 |
| T10.R1 | Triángulo rectángulo (10 · N1) | teorema de Pitágoras | 7 (5) | **3** | 2 |
| T10.R2 | Triángulo rectángulo (10 · N1) | razones trigonométricas | 16 (16) | **3** | 2 |
| T10.R3 | Triángulo rectángulo (10 · N1) | ángulos de elevación y depresión | 7 (0, todas modelación) | **3** | 1 |
| T10.R4 | Triángulo rectángulo (10 · N1) | resolución de triángulos rectángulos | 6 (1) | **3** | 2 |
| T10.F1 | Funciones trigonométricas (10 · N2) | círculo unitario y signos | 23 (23) | **3** | 2 |
| T10.I1 | Identidades y ecuaciones trigonométricas (10 · N3) | identidades fundamentales | 10 (10) | **3** | 2 |
| T10.I2 | Identidades y ecuaciones trigonométricas (10 · N3) | reducción al primer cuadrante | 7 (7) | **3** | 2 |
| T10.I6 | Identidades y ecuaciones trigonométricas (10 · N3) | ecuaciones trigonométricas | 4 (4) | **4** | 2 |

Qué debe poder hacer el estudiante en cada uno (el objetivo del mapa; decide si una pregunta es
de ese subtema):

- **grados y radianes**: convierte entre grados y radianes y ubica un ángulo en posición normal.
- **teorema de Pitágoras**: halla un lado de un triángulo rectángulo y decide si tres medidas lo
  forman.
- **razones trigonométricas**: define y calcula las seis razones, con valores exactos de 30°, 45°
  y 60°.
- **ángulos de elevación y depresión**: plantea y resuelve una situación de medición indirecta
  con un triángulo rectángulo.
- **resolución de triángulos rectángulos**: halla todos los lados y ángulos con dos datos y
  **juzga si la solución es razonable**.
- **círculo unitario y signos**: da el valor exacto y el signo de una razón de cualquier ángulo
  desde el círculo unitario.
- **identidades fundamentales**: usa las identidades pitagóricas, recíprocas y de cociente para
  simplificar.
- **reducción al primer cuadrante**: reduce una razón de cualquier ángulo a una del primer
  cuadrante con su signo.
- **ecuaciones trigonométricas**: resuelve ecuaciones en un intervalo y en general, **sin perder
  ni ganar soluciones**.

Escribes preguntas **propias**, como en el encargo 03: puedes tomar una situación de un libro,
cambiando números y contexto, y diciéndolo en `fuente`.

## Qué es una pregunta difícil aquí

Difícil no es «más cuentas»: es pedir **una idea más**. Una pregunta de 1100 o más hace al menos
una de estas cosas:

- junta dos pasos que el estudiante conoce por separado (reducir **y** usar una identidad; un
  ángulo de elevación **y** uno de depresión en la misma figura);
- da los datos en otra forma que la habitual (el ángulo en radianes sin π, como 2 rad; una razón
  en vez del ángulo; un punto del círculo en vez del ángulo);
- pide juzgar el razonamiento de otro, con un error que no salta a la vista;
- pide **contar** soluciones o decidir si existe alguna, en vez de dar una.

Pon la dificultad como en los encargos anteriores: 900–1099 si es interpretación o argumentación
directa sobre una idea; 1100–1299 si junta dos ideas o el error ajeno es fino; 1300 o más solo si
además pide contar casos o un razonamiento de varios pasos. **Ninguna por debajo de 900.**

## Dónde y en qué formato

**Lo mismo que el encargo 03**: carpeta `items/source/mapa_10_11/nuevos/`, la plantilla de
[`ENCARGO_03`](ENCARGO_03_temas_que_faltan_10_11.md) § Dónde y en qué formato (cuatro opciones,
`demanda`, `distractores` con las tres incorrectas y su error, `solucion`, `fuente`, `image` y
`duda` opcionales) y la misma regla para armar una opción incorrecta: **haz la cuenta con el
error**. Cuando las opciones son afirmaciones o razones (argumentación), cada afirmación falsa
nombra el error que la haría parecer cierta.

Los archivos son nuevos, uno por tema, con el prefijo `calidad_` (no uses los del 06):

| Archivo | `topic` (letra por letra) | `grade` | `nivel` |
|---|---|---|---|
| `calidad_rectangulo_01.json` | Triángulo rectángulo | 10 | N1 |
| `calidad_angulos_01.json` | Ángulos y su medida | 10 | N1 |
| `calidad_trigonometricas_01.json` | Funciones trigonométricas | 10 | N2 |
| `calidad_identidades_01.json` | Identidades y ecuaciones trigonométricas | 10 | N3 |

Puedes entregar los 28 en un solo lote o en dos (Triángulo rectángulo y ángulos primero). Una
figura, si hace falta: `nuevos/img/<archivo>_<nn>.png`.

Un ejemplo de argumentación en círculo unitario y signos:

```json
{
  "grade": 10,
  "nivel": "N2",
  "topic": "Funciones trigonométricas",
  "subtopic": "círculo unitario y signos",
  "content": "Sara dice: «Como $\\cos\\theta = -\\dfrac{3}{5}$ y $\\theta$ está entre $90°$ y $270°$, entonces $\\operatorname{sen}\\theta = \\dfrac{4}{5}$». ¿Qué se puede afirmar?",
  "options": [
    "No se puede saber: $\\operatorname{sen}\\theta$ puede ser $\\dfrac{4}{5}$ o $-\\dfrac{4}{5}$, porque $\\theta$ puede estar en el II o en el III cuadrante",
    "Tiene razón: entre $90°$ y $270°$ el seno es positivo",
    "Se equivoca: $\\operatorname{sen}\\theta = -\\dfrac{4}{5}$, porque entre $90°$ y $270°$ están el III y el IV cuadrante",
    "Se equivoca: $\\operatorname{sen}\\theta = -\\dfrac{3}{5}$, porque el seno es la primera coordenada del punto del círculo"
  ],
  "correct_option": "No se puede saber: $\\operatorname{sen}\\theta$ puede ser $\\dfrac{4}{5}$ o $-\\dfrac{4}{5}$, porque $\\theta$ puede estar en el II o en el III cuadrante",
  "difficulty": 1150,
  "demanda": "argumentacion",
  "distractores": {
    "Tiene razón: entre $90°$ y $270°$ el seno es positivo": "signo_de_otro_cuadrante",
    "Se equivoca: $\\operatorname{sen}\\theta = -\\dfrac{4}{5}$, porque entre $90°$ y $270°$ están el III y el IV cuadrante": "cuadrante_contado_desde_el_eje_y",
    "Se equivoca: $\\operatorname{sen}\\theta = -\\dfrac{3}{5}$, porque el seno es la primera coordenada del punto del círculo": "seno_y_coseno_intercambiados_circulo"
  },
  "solucion": "sen²θ = 1 − 9/25 = 16/25, así que |sen θ| = 4/5. El coseno es negativo en el II y en el III cuadrante; en el II el seno es positivo y en el III negativo. Con lo que se sabe, sen θ puede ser 4/5 o −4/5: el dato no alcanza.",
  "fuente": "propia"
}
```

## Cuántas, y cómo repartidas

Las de la tabla de arriba, por subtema. Y **en cada subtema** (contando solo las de este encargo):

- **Demanda**: **ninguna de rutina**; al menos **una de interpretación** y **una de
  argumentación**. La tercera (y la cuarta en ecuaciones) es la que prefieras; modelación vale.
- **Dificultad**: ninguna por debajo de 900, y al menos las de 1100 o más que dice la tabla.
- **Contextos variados**: un mismo objeto (escalera, rampa, faro, reloj…) no más de dos veces en
  el encargo.
- Ningún enunciado repetido, ni con las preguntas que ya están en la carpeta, y **ninguno que sea
  un heredado con otros números**: lee los del subtema en `items/bank/trigonometria.json` antes de
  escribir.

Qué cuenta como interpretación y qué como argumentación: las reglas del encargo 07
([`ENCARGO_07`](ENCARGO_07_demanda_de_los_heredados_10_11.md) § Reglas), tal como se decidieron
en su revisión: recordar una definición o leer un coeficiente es rutina; interpretar es leer o
traducir una representación (una figura, una tabla, un punto del círculo, una gráfica) para
responder; argumentar es juzgar algo dicho.

Ideas por subtema (no son obligatorias):

- *grados y radianes* (interpretación): «¿en qué cuadrante cae un ángulo de 2 rad? ¿y de 5 rad?»,
  sin π; ubicar en el círculo un ángulo dado como fracción de vuelta. (Argumentación) «Pedro dice
  que 1 rad es casi 0°; ¿tiene razón?».
- *teorema de Pitágoras* (argumentación): ¿cuál de estas ternas **no** forma un triángulo
  rectángulo, y por qué?; «Ana usa a² + b² = c² en un triángulo con un ángulo de 100°…».
  (Interpretación) una figura con dos triángulos rectángulos que comparten un lado.
- *razones trigonométricas* (argumentación): «¿puede el seno de un ángulo agudo valer 1,2?»; «si
  se duplican los lados del triángulo, ¿qué pasa con la tangente?». (Interpretación) leer la razón
  en una figura donde el ángulo no está en la posición de siempre.
- *ángulos de elevación y depresión*: elevación y depresión en la **misma** figura (dos edificios,
  un faro y dos barcos); ¿por qué el ángulo de depresión desde la torre es igual al de elevación
  desde el suelo?
- *resolución de triángulos rectángulos* (argumentación): una solución ajena con un cateto mayor
  que la hipotenusa, o redondeada antes de tiempo; ¿cuál de estos resultados no puede ser?
- *círculo unitario y signos* (interpretación): dado un punto del círculo (−0,6; 0,8), ¿cuánto
  vale tan θ? ¿y sen(θ + 360°)?; (argumentación) como el ejemplo de arriba.
- *identidades fundamentales* (argumentación): ¿cuál de estas igualdades **no** es identidad
  (se decide probando un valor)?; ¿qué falta para saber el signo de sen x desde cos x?
- *reducción al primer cuadrante*: ordenar sen 100°, sen 200°, sen 300° sin calculadora; «Luis
  dice que cos(−60°) = −1/2…».
- *ecuaciones trigonométricas*: **¿cuántas** soluciones tiene sen 2x = 1/2 en [0, 2π)?; una
  solución ajena que divide entre cos x y pierde soluciones, o eleva al cuadrado y gana una; ¿para
  qué valores de k tiene solución 2 sen x = k?

## Verificar

```bash
python -I Implementacion/encargos/check_encargo_08.py            # cada lote: la forma
python -I Implementacion/encargos/check_encargo_08.py --final    # al terminar: además las metas
python -I Implementacion/encargos/check_encargo_03.py --final    # sigue diciendo OK
```

El 08 corre la revisión de forma del 03 sobre toda la carpeta y suma sus metas. Los archivos
`calidad_` no cuentan en las metas del 03, así que el 03 con `--final` sigue en `OK` si la forma
está bien. Entrega cada lote cuando el primero diga `OK`, y la entrega final cuando los tres digan
`OK`. El verificador revisa la forma, no las matemáticas: el planeador revisa cada clave, cada
error y la dificultad que pusiste.

## Catálogo de errores (cerrado)

Está en `catalogo_errores_10_11.json`, que lee el verificador. Para estos subtemas valen las
etiquetas que ya estaban (las de las fichas de repaso) **y dos nuevas por subtema**, pensadas para
las preguntas que juzgan una afirmación. Valen también los dos genéricos del encargo 03 (como
mucho uno por pregunta). Si ves que una etiqueta o un ejemplo está mal, dilo en `duda`; no edites
el catálogo.

| subtema | etiqueta nueva | el error |
|---|---|---|
| grados y radianes | `radianes_un_radian_como_un_grado` | Cree que un radián es un ángulo pequeño, parecido a un grado. |
|  | `radianes_cuadrante_leyendo_el_numero_como_grados` | Ubica un ángulo en radianes leyendo su número como grados (3 rad en el I cuadrante). |
| teorema de Pitágoras | `pitagoras_reciproco_sin_comparar_el_mayor` | Decide si tres medidas forman un triángulo rectángulo sin poner el lado mayor como hipotenusa. |
|  | `pitagoras_en_triangulo_no_rectangulo` | Aplica a² + b² = c² a un triángulo que no es rectángulo. |
| razones trigonométricas | `razon_depende_del_tamano` | Cree que la razón cambia si el triángulo se agranda. |
|  | `razon_seno_mayor_que_uno` | Acepta un seno o un coseno mayor que 1 en un triángulo rectángulo. |
| ángulos de elevación y depresión | `elevacion_y_depresion_complementarias` | Cree que depresión desde A y elevación desde B suman 90°; son iguales. |
|  | `elevacion_linea_de_vision_como_horizontal` | Usa la línea de visión como distancia horizontal. |
| resolución de triángulos rectángulos | `resolucion_acepta_un_resultado_imposible` | Acepta un cateto mayor que la hipotenusa o un ángulo agudo de 90° o más. |
|  | `resolucion_redondea_antes_de_tiempo` | Redondea un resultado intermedio y arrastra el error. |
| círculo unitario y signos | `circulo_razon_fuera_de_menos_uno_y_uno` | Acepta un seno o coseno fuera de [−1, 1]. |
|  | `circulo_no_reduce_las_vueltas` | Cree que la razón de un ángulo y la de su coterminal son distintas. |
| identidades fundamentales | `identidad_confundida_con_ecuacion` | Toma una igualdad que vale para algunos valores como identidad, o al revés. |
|  | `pitagorica_raiz_sin_mirar_el_signo` | Despeja sen x = √(1 − cos²x) con + sin mirar el cuadrante. |
| reducción al primer cuadrante | `reduccion_angulo_negativo_cambia_todo_signo` | Con un ángulo negativo cambia el signo también del coseno. |
|  | `reduccion_resta_90_sin_cofuncion` | Reduce restando 90° y conserva la misma razón: sen 150° = sen 60°. |
| ecuaciones trigonométricas | `ecuacion_trig_al_cuadrado_sin_comprobar` | Eleva al cuadrado y no descarta las soluciones extrañas. |
|  | `ecuacion_trig_razon_fuera_de_rango` | Da solución a sen x = 2. |

Los ejemplos de cada etiqueta están en el catálogo.

## Qué no hacer

- No editar `items/bank/`, `items/id_manifest.json`, `src/`, `scripts/`, `tests/` ni nada de esta
  carpeta (encargos, verificadores, catálogo).
- No escribir preguntas de rutina, ni de otros subtemas: el verificador las rechaza. Lo que no
  cabe va con `duda`.
- No reescribir un heredado con otros números ni copiar un ejercicio de un libro con sus mismos
  números.

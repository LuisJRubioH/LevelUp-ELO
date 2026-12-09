# Encargo 03 — Preguntas nuevas para los tres temas que le faltan al banco de 10.° y 11.°

Para: el agente constructor. Planeador: la sesión que escribió
`Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md` (§ 4 y § 5: lo que hay y la meta de cada tema).
Entrega: ver [`README.md`](README.md) de esta carpeta.

## Para qué

El mapa de 10.° y 11.° tiene tres temas con el banco casi vacío. Cada tema es la llave de un
rating y la app avisa con menos de 5 ítems; la meta es 25 o más, repartidos en dificultad.

| Tema | Grado · nivel | Hay hoy | Escribes |
|---|---|---|---|
| Triángulos oblicuángulos | 10.° · N1 | ~5 | 20 |
| Geometría analítica y cónicas | 10.° · N4 | 0 | 40 |
| Números reales y desigualdades | 11.° · N1 | 0 | 30 |

Escribes preguntas **propias**: es la lección de 8.° (MALLAS § 6), el libro no es el banco. Puedes
tomar una situación de un libro o de una guía, pero cambiando números y contexto, y diciéndolo en
`fuente`. **No toques `items/bank/`, `items/id_manifest.json`, `src/` ni `scripts/`**: el planeador
lleva las preguntas al banco con su generador (ids, validación, manifiesto).

## Dónde y en qué formato

- Carpeta `items/source/mapa_10_11/nuevos/`, un archivo por lote: `oblicuangulos_01.json`,
  `conicas_01.json`, `conicas_02.json`, `reales_01.json`… (un tema por archivo, lotes de 10 a 20).
- Imágenes, si una pregunta la necesita: `items/source/mapa_10_11/nuevos/img/<archivo>_<nn>.png`.
- La plantilla de siempre (`docs/preguntas-ineditas.md`: `$…$`, barras invertidas dobles,
  `correct_option` idéntica a una opción, dificultad entera) con **cuatro opciones** y estos campos:

```json
{
  "items": [
    {
      "grade": 10,
      "nivel": "N4",
      "topic": "Geometría analítica y cónicas",
      "subtopic": "elipse",
      "content": "Una pista de patinaje tiene forma de elipse: $\\dfrac{x^2}{36}+\\dfrac{y^2}{16}=1$ (en metros). ¿A qué distancia del centro están sus focos?",
      "options": ["$2\\sqrt{5}$ m", "$2\\sqrt{13}$ m", "$20$ m", "$4\\sqrt{65}$ m"],
      "correct_option": "$2\\sqrt{5}$ m",
      "difficulty": 1150,
      "demanda": "modelacion",
      "distractores": {
        "$2\\sqrt{13}$ m": "focos_con_suma_elipse",
        "$20$ m": "habito_se_detiene_en_un_paso_intermedio",
        "$4\\sqrt{65}$ m": "semieje_es_el_denominador_elipse"
      },
      "solucion": "a² = 36 y b² = 16; en la elipse c² = a² − b² = 20, luego c = √20 = 2√5.",
      "fuente": "propia"
    }
  ]
}
```

| Campo | Qué lleva |
|---|---|
| `grade`, `nivel`, `topic` | los de la tabla de arriba, **letra por letra** (número entero en `grade`) |
| `subtopic` | uno de los subtemas del catálogo de abajo, letra por letra |
| `difficulty` | entero de 600 a 1700: 700 fácil, 1000 media, 1400 difícil para el grado |
| `demanda` | `rutina` (aplicar un procedimiento) · `interpretacion` (leer una gráfica, tabla o situación) · `modelacion` (plantear desde un contexto) · `argumentacion` (validar, hallar el error, decidir si algo es cierto) |
| `distractores` | **las tres opciones incorrectas**, cada una con la etiqueta del error que la produce, del catálogo de su subtema; como mucho una etiqueta genérica por pregunta, y sin repetir etiqueta |
| `solucion` | el cálculo o el razonamiento que lleva a la respuesta, en una o dos frases |
| `fuente` | `propia`, o de dónde tomaste la situación (libro y página, guía) si la adaptaste |
| `image` | opcional, el nombre del archivo en `img/` |
| `duda` | opcional: una frase si dudas de la clave, del subtema o de un error del catálogo |

**Cómo se arma una opción incorrecta:** elige el error del catálogo y **haz la cuenta con ese
error**. La opción es lo que da esa cuenta, no un número cercano. Si ningún error del catálogo
produce tres opciones distintas y creíbles para tu pregunta, cambia la pregunta; si crees que al
catálogo le falta un error, escríbelo en `duda` («falta: …») y usa los que hay.

## Cuántas, y cómo repartidas

| Tema | Por subtema |
|---|---|
| Triángulos oblicuángulos | ley del seno 7 · ley del coseno 7 · área de un triángulo 6 |
| Geometría analítica y cónicas | distancia y punto medio 4 · la recta 6 · circunferencia 6 · parábola 6 · elipse 6 · hipérbola 4 · reconocer la cónica 4 · transformaciones en el plano 4 |
| Números reales y desigualdades | sistemas numéricos 6 · intervalos 7 · valor absoluto 8 · inecuaciones 9 |

En cada tema:

- **Demanda** (la proporción de Saber 11): como mucho la mitad `rutina`; al menos 20 %
  `interpretacion`, 20 % `argumentacion` y 10 % `modelacion`. Las de argumentación son las que
  más faltan: «Ana afirma que… ¿tiene razón?», «¿en qué paso está el error?», «¿cuál de estas
  razones justifica…?». En una de «¿en qué paso está el error?» las opciones son pasos y
  `distractores` nombra el error que haría elegir cada paso equivocado.
- **Dificultad**: al menos un quinto en cada franja: menos de 900, 900–1199 y 1200 o más.
- **Contextos variados**: que un mismo objeto (escalera, faro, antena…) no aparezca más de dos
  veces en el tema.
- Ningún enunciado repetido, ni entre lotes.

## Verificar

```bash
python -I Implementacion/encargos/check_encargo_03.py            # cada lote: la forma
python -I Implementacion/encargos/check_encargo_03.py --final    # al terminar: además las metas
```

Entrega cada lote cuando el primero diga `OK`, y la entrega final cuando `--final` diga `OK`. El
verificador revisa la forma, no las matemáticas: el planeador revisa cada clave y cada error.

## Catálogo de errores (cerrado)

Es también `Implementacion/encargos/catalogo_errores_10_11.json`, que lee el verificador. Si ves
que una etiqueta o un ejemplo está mal, dilo en `duda`; no edites el catálogo.

### Triángulos oblicuángulos (10.°, N1)

| subtema | etiqueta | el error | ejemplo |
|---|---|---|---|
| ley del seno | `ley_seno_empareja_lado_con_angulo_no_opuesto` | Pone en la proporción un lado con un ángulo que no es su opuesto. | a/sen B = b/sen A |
|  | `ley_seno_invierte_la_proporcion` | Despeja al revés: multiplica por el seno que debía dividir. | a = b·sen B / sen A en vez de b·sen A / sen B |
|  | `ley_seno_ignora_el_caso_ambiguo` | En el caso lado-lado-ángulo da un solo triángulo cuando hay dos (o uno cuando no hay ninguno). | solo B = 40°, olvida B = 140° |
|  | `angulos_del_triangulo_no_suman_180` | Halla el tercer ángulo restando de 360° o sin restar los dos dados. | C = 360° − 50° − 70° |
| ley del coseno | `ley_coseno_signo_del_termino_2ab` | Suma el término 2ab·cos C en vez de restarlo. | c² = a² + b² + 2ab·cos C |
|  | `ley_coseno_como_pitagoras` | Omite el término 2ab·cos C, como si el triángulo fuera rectángulo. | c² = a² + b² |
|  | `ley_coseno_angulo_no_comprendido` | Usa un ángulo que no está entre los dos lados conocidos. | con a, b y el ángulo A |
|  | `ley_coseno_olvida_la_raiz` | Da c² como si fuera c. | c = 49 en vez de c = 7 |
| área de un triángulo | `area_triangulo_olvida_el_medio` | Calcula a·b·sen C sin el factor 1/2. | A = a·b·sen C |
|  | `area_triangulo_angulo_no_comprendido` | Usa un ángulo que no está entre los dos lados. | ½·a·b·sen A |
|  | `area_triangulo_usa_el_coseno` | Pone coseno donde va seno. | ½·a·b·cos C |
|  | `area_triangulo_como_rectangulo` | Toma dos lados como base y altura aunque el ángulo entre ellos no sea recto. | ½·a·b |

### Geometría analítica y cónicas (10.°, N4)

| subtema | etiqueta | el error | ejemplo |
|---|---|---|---|
| distancia y punto medio | `distancia_suma_las_diferencias` | Suma las diferencias de coordenadas en vez de usar Pitágoras. | d = |Δx| + |Δy| |
|  | `distancia_olvida_la_raiz` | Da Δx² + Δy² como la distancia. | d = 25 en vez de 5 |
|  | `punto_medio_resta_las_coordenadas` | Resta las coordenadas en vez de sumarlas. | ((x₂ − x₁)/2, (y₂ − y₁)/2) |
|  | `punto_medio_olvida_dividir` | Suma las coordenadas sin dividir entre 2. | (x₁ + x₂, y₁ + y₂) |
| la recta | `pendiente_invertida` | Divide el cambio en x entre el cambio en y. | m = Δx/Δy |
|  | `pendiente_resta_cruzada` | Resta las y en un orden y las x en el otro. | (y₂ − y₁)/(x₁ − x₂) |
|  | `perpendicular_solo_cambia_el_signo` | Toma −m como pendiente perpendicular. | m = 2 → m⊥ = −2 |
|  | `perpendicular_solo_invierte` | Toma 1/m como pendiente perpendicular. | m = 2 → m⊥ = 1/2 |
|  | `corte_con_y_leido_como_corte_con_x` | Lee el término independiente de y = mx + b como el corte con el eje x. | y = 2x + 6 corta el eje x en 6 |
| circunferencia | `centro_con_el_signo_de_la_ecuacion` | Lee el centro con el signo que aparece en (x − h)². | (x − 3)² + (y + 2)² = 9 → centro (−3, 2) |
|  | `radio_es_el_lado_derecho` | Toma el lado derecho de la ecuación como radio. | r = 9 en vez de 3 |
|  | `completar_cuadrado_no_suma_al_otro_lado` | Completa el cuadrado sin sumar lo mismo al otro lado. | x² + 6x = 7 → (x + 3)² = 7 |
|  | `completar_cuadrado_no_toma_la_mitad` | Suma el cuadrado del coeficiente y no el de su mitad. | x² + 6x + 36 |
| parábola | `confunde_p_con_4p_parabola` | Toma como p el número que acompaña a la variable lineal (que es 4p). | x² = 8y → p = 8 |
|  | `foco_del_lado_contrario_parabola` | Ubica el foco del lado hacia donde la parábola no abre. | x² = 8y → foco (0, −2) |
|  | `orientacion_por_la_variable_cuadrada_invertida` | Cree que la parábola abre hacia el eje de la variable que está al cuadrado. | x² = 8y abre hacia la derecha |
|  | `vertice_con_el_signo_de_la_ecuacion` | Lee el vértice con el signo que aparece en la ecuación. | (y − 1)² = 4(x + 2) → vértice (2, −1) |
| elipse | `intercambia_semiejes_elipse` | Pone el semieje horizontal bajo la y y el vertical bajo la x. | x²/16 + y²/4 = 1 → a vertical = 4 |
|  | `semieje_es_el_denominador_elipse` | Toma el denominador como semieje, sin sacar raíz. | x²/16 → semieje 16 |
|  | `focos_con_suma_elipse` | Calcula c² = a² + b² en una elipse. | c² = 16 + 4 |
|  | `eje_mayor_por_el_primer_termino_elipse` | Decide el eje mayor por el término que va primero y no por el denominador mayor. | y²/25 + x²/9 → eje mayor horizontal |
| hipérbola | `focos_con_resta_hiperbola` | Calcula c² = a² − b² en una hipérbola. | c² = 16 − 9 |
|  | `asintotas_invertidas_hiperbola` | Usa a/b en vez de b/a (o al revés) como pendiente de las asíntotas. | x²/16 − y²/9 = 1 → y = ±(4/3)x |
|  | `eje_transverso_por_el_mayor_denominador` | Elige el eje transverso por el mayor denominador, como en la elipse, y no por el término positivo. | y²/4 − x²/9 = 1 → eje horizontal |
|  | `semieje_es_el_denominador_hiperbola` | Toma el denominador como semieje, sin sacar raíz. | x²/16 → a = 16 |
| reconocer la cónica | `coeficientes_distintos_mismo_signo_es_circunferencia` | Llama circunferencia a Ax² + Cy² = F con A ≠ C del mismo signo. | 4x² + 9y² = 36 es una circunferencia |
|  | `signos_opuestos_es_elipse` | Llama elipse a una ecuación con x² e y² de signos opuestos. | x² − y² = 4 es una elipse |
|  | `una_sola_cuadratica_es_circunferencia` | Llama circunferencia o elipse a una ecuación con una sola variable al cuadrado. | y = x² + 2x es una circunferencia |
|  | `ignora_el_caso_degenerado` | Llama cónica a una ecuación sin puntos o con un solo punto. | x² + y² = −4 es una circunferencia |
| transformaciones en el plano | `traslacion_con_el_signo_contrario` | Mueve la figura en el sentido opuesto al de la traslación. | (x − 2)² traslada a la izquierda |
|  | `reflexion_sobre_el_eje_equivocado` | Refleja sobre el eje x cambiando el signo de la x. | (3, 2) → (−3, 2) al reflejar sobre el eje x |
|  | `rotacion_90_sin_cambiar_signo` | Rota 90° intercambiando las coordenadas sin cambiar ningún signo. | (3, 2) → (2, 3) |
|  | `homotecia_suma_la_razon` | Suma la razón de la homotecia en vez de multiplicar por ella. | (3, 2) con razón 2 → (5, 4) |

### Números reales y desigualdades (11.°, N1)

| subtema | etiqueta | el error | ejemplo |
|---|---|---|---|
| sistemas numéricos | `raiz_siempre_es_irracional` | Cree que toda raíz es irracional. | √49 es irracional |
|  | `decimal_periodico_es_irracional` | Cree que un decimal infinito periódico es irracional. | 0,333… es irracional |
|  | `pi_es_racional_por_su_aproximacion` | Toma π por 3,14 o 22/7 y lo llama racional. | π = 22/7, luego π ∈ ℚ |
|  | `inclusion_de_conjuntos_invertida` | Invierte la contenencia entre los conjuntos numéricos. | ℝ ⊂ ℚ |
| intervalos | `corchete_y_parentesis_invertidos` | Usa corchete para un extremo que no se incluye, o paréntesis para uno que sí. | x < 3 → (−∞, 3] |
|  | `infinito_con_corchete` | Cierra el intervalo en ±∞. | [2, ∞] |
|  | `interseccion_como_union` | Da la unión cuando se pide la intersección, o al revés. | [1, 5] ∩ [3, 8] = [1, 8] |
|  | `extremos_en_orden_inverso` | Escribe el extremo mayor primero. | −2 < x ≤ 4 → (4, −2] |
| valor absoluto | `valor_absoluto_quita_signos_de_adentro` | Quita los signos de lo que está dentro del valor absoluto. | |x − 3| = x + 3 |
|  | `ecuacion_valor_absoluto_una_solucion` | Da una sola solución a |x − a| = b con b > 0. | |x − 1| = 4 → x = 5 |
|  | `valor_absoluto_igual_a_negativo_tiene_solucion` | Da soluciones a |expresión| = número negativo. | |x| = −2 → x = ±2 |
|  | `menor_que_como_union` | Resuelve |x| < a como x < −a o x > a. | |x| < 3 → x < −3 o x > 3 |
|  | `mayor_que_como_intervalo` | Resuelve |x| > a como −a < x < a. | |x| > 3 → −3 < x < 3 |
| inecuaciones | `no_invierte_con_negativo` | No invierte la desigualdad al multiplicar o dividir por un negativo. | −2x < 6 → x < −3 |
|  | `invierte_al_sumar_negativo` | Invierte la desigualdad al sumar o restar un negativo. | x − 5 > 2 → x < 7 |
|  | `cuadratica_como_lineal` | Saca raíz a los dos lados como en una ecuación y pierde la mitad de la solución. | x² < 9 → x < 3 |
|  | `multiplica_por_expresion_de_signo_desconocido` | Multiplica por una expresión con la variable sin saber su signo. | 1/x > 2 → 1 > 2x |
|  | `incluye_el_cero_del_denominador` | Incluye en la solución el valor que anula el denominador. | (x + 1)/(x − 2) ≥ 0 incluye x = 2 |

### Genéricos (en cualquier subtema, como mucho uno por pregunta)

| etiqueta | el error | ejemplo |
|---|---|---|
| `habito_se_detiene_en_un_paso_intermedio` | Da como respuesta un resultado intermedio correcto del procedimiento. | da el valor de c² o de sen B en vez de lo pedido |
| `habito_cambia_de_unidad_sin_convertir` | Mezcla grados con radianes, o unidades de longitud distintas, sin convertir. | sen 30 con la calculadora en radianes |

## Qué no hacer

- No editar `items/bank/`, `items/id_manifest.json`, `src/`, `scripts/` ni el catálogo.
- No copiar un ejercicio de un libro con sus mismos números.
- No inventar subtemas ni etiquetas: lo que no cabe va con `duda`.

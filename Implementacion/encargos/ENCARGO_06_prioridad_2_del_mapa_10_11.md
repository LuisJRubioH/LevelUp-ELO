# Encargo 06 — Preguntas para los subtemas casi vacíos de 10.° y 11.° (prioridad 2 del mapa)

Para: el agente constructor. Planeador: la sesión que mantiene
[`MAPA_CONTENIDO_10_11.md`](../MAPA_CONTENIDO_10_11.md) (§ 4, prioridad 2). Entrega: ver
[`README.md`](README.md) de esta carpeta.

## Para qué

La prioridad 1 del mapa está cerrada (razón de cambio, exponencial, polares, sucesiones, error y
precisión, la derivada desde su gráfica). Siguen los subtemas **de procedimiento** que tienen cero
o casi cero preguntas: sin ellas el estudiante entra al tema y el selector no le encuentra qué
practicar. Son **51 preguntas** en nueve subtemas.

| Id del mapa | Tema (grado · nivel) | Subtema | Hay | Escribes |
|---|---|---|---|---|
| T10.A2 | Ángulos y su medida (10 · N1) | arco y sector | 1 | **5** |
| T10.A3 | Ángulos y su medida (10 · N1) | ángulo de referencia y coterminales | 0 | **6** |
| T10.A4 | Ángulos y su medida (10 · N1) | velocidad angular | 0 | **6** |
| T10.F2 | Funciones trigonométricas (10 · N2) | gráficas y transformaciones | 3 | **7** |
| T10.F5 | Funciones trigonométricas (10 · N2) | funciones inversas | 0 | **7** |
| T10.I3 | Identidades y ecuaciones trigonométricas (10 · N3) | suma y diferencia de ángulos | 1 | **5** |
| T10.I4 | Identidades y ecuaciones trigonométricas (10 · N3) | ángulo doble y medio | 2 | **4** |
| T10.I5 | Identidades y ecuaciones trigonométricas (10 · N3) | verificación de identidades | 0 | **6** |
| C11.F3 | Funciones (11 · N2) | transformaciones de gráficas | 2 | **5** |

Qué debe poder hacer el estudiante en cada uno (el objetivo del mapa; decide si una pregunta es
de ese subtema):

- **arco y sector**: calcula longitud de arco y área de sector desde el radio y el ángulo en
  radianes.
- **ángulo de referencia y coterminales**: halla el ángulo de referencia y ángulos coterminales de
  cualquier ángulo, en grados y en radianes.
- **velocidad angular**: relaciona velocidad angular y lineal (v = ωr) con sus unidades, en
  ruedas, poleas y engranajes.
- **gráficas y transformaciones**: lee y escribe amplitud, periodo, desfase y desplazamiento
  vertical de y = a·sen(bx + c) + d; dominio y rango como intervalos.
- **funciones inversas**: calcula arcsen, arccos y arctan y explica por qué se restringe el
  dominio.
- **suma y diferencia de ángulos**: aplica sen(A ± B), cos(A ± B), tan(A ± B) para valores
  exactos y simplificaciones.
- **ángulo doble y medio**: aplica las fórmulas de ángulo doble y medio, eligiendo el signo por el
  cuadrante.
- **verificación de identidades**: demuestra una identidad y encuentra el paso falso de una
  demostración ajena.
- **transformaciones de gráficas** (11.°): relaciona y = a·f(b(x − h)) + k con la gráfica de f.

Escribes preguntas **propias**, como en el encargo 03: puedes tomar una situación de un libro,
cambiando números y contexto, y diciéndolo en `fuente`.

## Dónde y en qué formato

**Lo mismo que el encargo 03**: carpeta `items/source/mapa_10_11/nuevos/`, la plantilla de
[`ENCARGO_03`](ENCARGO_03_temas_que_faltan_10_11.md) § Dónde y en qué formato (cuatro opciones,
`demanda`, `distractores` con las tres incorrectas y su error, `solucion`, `fuente`, `image` y
`duda` opcionales) y la misma regla para armar una opción incorrecta: **haz la cuenta con el
error**. Lo único nuevo son los nombres de archivo, uno por tema:

| Archivo | `topic` (letra por letra) | `grade` | `nivel` |
|---|---|---|---|
| `angulos_01.json`, `angulos_02.json`… | Ángulos y su medida | 10 | N1 |
| `trigonometricas_01.json`… | Funciones trigonométricas | 10 | N2 |
| `identidades_01.json`… | Identidades y ecuaciones trigonométricas | 10 | N3 |
| `transformaciones_01.json` | Funciones | 11 | N2 |

Lotes de hasta 20 preguntas; el de 11.° es uno solo, de 5. Una figura, si hace falta (una gráfica
de seno para leer su amplitud, una polea): `nuevos/img/<archivo>_<nn>.png`.

Un ejemplo de velocidad angular:

```json
{
  "grade": 10,
  "nivel": "N1",
  "topic": "Ángulos y su medida",
  "subtopic": "velocidad angular",
  "content": "La rueda de una carretilla tiene $50$ cm de radio y gira a $4$ rad/s. ¿A qué velocidad, en m/s, avanza la carretilla?",
  "options": ["$2$ m/s", "$4$ m/s", "$8$ m/s", "$200$ m/s"],
  "correct_option": "$2$ m/s",
  "difficulty": 850,
  "demanda": "modelacion",
  "distractores": {
    "$4$ m/s": "velocidad_lineal_sin_el_radio",
    "$8$ m/s": "velocidad_lineal_divide_por_el_radio",
    "$200$ m/s": "habito_cambia_de_unidad_sin_convertir"
  },
  "solucion": "La carretilla avanza lo que avanza el borde de la rueda: v = ω·r = 4 rad/s · 0,5 m = 2 m/s.",
  "fuente": "propia"
}
```

## Cuántas, y cómo repartidas

Las de la tabla de arriba, por subtema. Y en **cada tema** (contando solo las de este encargo):

- **Demanda**: como mucho la mitad `rutina`; al menos 20 % `interpretacion`, 20 %
  `argumentacion` y 10 % `modelacion`. **En cada subtema**, además, como mucho la mitad rutina.
- **Dificultad**: al menos un quinto en cada franja (menos de 900, 900–1199, 1200 o más) y, en
  **cada subtema, al menos 2 preguntas de 1100 o más**: el banco heredado de 10.° casi no pasa de
  860 y un estudiante bueno se queda sin preguntas.
- **Contextos variados**: un mismo objeto (rueda, noria, polea…) no más de dos veces en el tema.
- Ningún enunciado repetido, ni con las preguntas que ya están en la carpeta.

Ideas para la demanda que más falta, por subtema (no son obligatorias):

- *velocidad angular* (modelación): poleas unidas por una banda, la bicicleta (plato y piñón), el
  minutero y el horario de un reloj.
- *gráficas y transformaciones* (interpretación): leer amplitud, periodo o desplazamiento de una
  gráfica dibujada o de una tabla de valores; (argumentación) «Luis dice que y = sen 2x tiene
  periodo 2. ¿Tiene razón?».
- *funciones inversas* (argumentación): «¿por qué arcsen(sen 5π/6) no es 5π/6?», «¿cuál de estas
  razones justifica que se restrinja el dominio del seno?».
- *verificación de identidades* (argumentación): las seis lo piden. Una demostración de 3 a 5
  pasos con un paso falso, y las opciones son los pasos («el paso 2»); o «¿cuál de estas cuatro
  igualdades **no** es una identidad?», que se decide probando un valor.
- *arco y sector* (modelación): un abanico, el limpiaparabrisas, una porción de pizza, una pista.
- *transformaciones de gráficas* (11.°): partir de una f sin fórmula (una gráfica o una tabla de
  f) y preguntar por un punto de y = 2f(x − 3) + 1.

## Verificar

```bash
python -I Implementacion/encargos/check_encargo_06.py            # cada lote: la forma
python -I Implementacion/encargos/check_encargo_06.py --final    # al terminar: además las metas
python -I Implementacion/encargos/check_encargo_03.py --final    # sigue diciendo OK
```

El 06 corre la revisión de forma del 03 sobre toda la carpeta y suma sus metas. El 03 con
`--final` también tiene que seguir en `OK`: tus preguntas de *Funciones trigonométricas* y de
*Funciones* cuentan en el reparto de esos temas. Entrega cada lote cuando el primero diga `OK`, y la
entrega final cuando los tres digan `OK`. El verificador revisa la forma, no las matemáticas: el
planeador revisa cada clave y cada error.

## Catálogo de errores (cerrado)

Está en `catalogo_errores_10_11.json`, que lee el verificador; estas son las etiquetas nuevas. Valen
también los dos genéricos del encargo 03 (como mucho uno por pregunta). Si ves que una etiqueta o
un ejemplo está mal, dilo en `duda`; no edites el catálogo.

### Ángulos y su medida (10.°, N1)

| subtema | etiqueta | el error | ejemplo |
|---|---|---|---|
| arco y sector | `arco_con_angulo_en_grados` | Usa el ángulo en grados en s = rθ o en A = ½r²θ, sin pasarlo a radianes. | r = 2, θ = 60° → s = 120 |
|  | `sector_olvida_el_medio` | Calcula el área del sector como r²θ, sin el factor ½. | r = 3, θ = π/3 → A = 3π |
|  | `sector_con_radio_sin_cuadrado` | Usa r en vez de r² en el área del sector. | r = 3, θ = π/3 → A = π/2 |
|  | `arco_confundido_con_area_sector` | Da la longitud del arco cuando se pide el área del sector, o al revés. | se pide el área y da rθ |
| ángulo de referencia y coterminales | `referencia_medida_desde_el_eje_y` | Mide el ángulo de referencia hasta el eje y y no hasta el eje x. | 120° → 30° |
|  | `referencia_con_la_regla_de_otro_cuadrante` | Aplica la resta de otro cuadrante (180° − θ, θ − 180° o 360° − θ) sin mirar dónde cae el ángulo. | 300° → 300° − 180° = 120° |
|  | `coterminal_suma_media_vuelta` | Suma o resta media vuelta (180° o π) en vez de una vuelta entera. | 50° → 230°; π/3 → 4π/3 |
|  | `coterminal_no_reduce_todas_las_vueltas` | Quita una sola vuelta a un ángulo de varias vueltas y no llega al intervalo pedido. | 800° → 440° como coterminal en [0°, 360°) |
| velocidad angular | `velocidad_lineal_sin_el_radio` | Toma la velocidad angular como si fuera la lineal, sin multiplicar por el radio. | ω = 4 rad/s, r = 0,5 m → v = 4 m/s |
|  | `velocidad_lineal_divide_por_el_radio` | Divide entre el radio donde va multiplicar (v = ω/r, o ω = v·r). | ω = 4 rad/s, r = 0,5 m → v = 8 m/s |
|  | `rpm_sin_pasar_a_radianes` | Usa las revoluciones como si fueran radianes: olvida el factor 2π. | 30 rpm → ω = 30 rad/min |
|  | `poleas_con_la_misma_velocidad_angular` | Cree que dos poleas unidas por una banda (o dos engranajes en contacto) giran con la misma velocidad angular; lo que comparten es la velocidad lineal del borde. | poleas de radio 10 y 5 cm: si una va a 20 rpm, la otra también |

### Funciones trigonométricas (10.°, N2) — subtemas nuevos

| subtema | etiqueta | el error | ejemplo |
|---|---|---|---|
| gráficas y transformaciones | `confunde_periodo_con_frecuencia_seno` | Toma el coeficiente b de y = a·sen(bx + c) + d como el periodo (el periodo es 2π/\|b\|). | y = sen 4x → periodo 4 |
|  | `periodo_con_pi_en_vez_de_2pi_sinusoide` | Calcula el periodo de un seno o un coseno como π/\|b\|, la regla de la tangente. | y = cos 4x → periodo π/4 |
|  | `intercambia_amplitud_y_nivel_sinusoide` | Toma d como la amplitud y a como el desplazamiento vertical. | y = 3 sen x + 2 → amplitud 2 |
|  | `desfase_sin_dividir_entre_b` | Toma c como el desfase de sen(bx + c) sin dividir entre b. | y = sen(2x − π) → desfase π (es π/2) |
|  | `traslada_al_lado_contrario_sinusoide` | Lee sen(x − c) con c > 0 como un corrimiento a la izquierda. | y = sen(x − π/3) → π/3 a la izquierda |
|  | `rango_sin_sumar_el_nivel_sinusoide` | Da el rango [−\|a\|, \|a\|] y olvida sumar d. | y = 2 sen x + 3 → [−2, 2] |
|  | `amplitud_con_signo_sinusoide` | Da una amplitud negativa cuando a < 0. | y = −3 cos x → amplitud −3 |
| funciones inversas | `inversa_leida_como_reciproco` | Lee sen⁻¹ x como 1/sen x. | sen⁻¹(1/2) → 2 |
|  | `inversa_fuera_del_rango_principal` | Da un ángulo fuera del rango principal: [−π/2, π/2] para arcsen, (−π/2, π/2) para arctan y [0, π] para arccos. | arcsen(−1/2) = 7π/6 |
|  | `arccos_de_negativo_como_negativo` | Cree que arccos(−x) = −arccos x, como en el arcoseno. | arccos(−1/2) = −π/3 (es 2π/3) |
|  | `inversa_de_la_compuesta_siempre_cancela` | Cree que arcsen(sen x) = x para todo x, aunque x esté fuera del rango principal. | arcsen(sen 5π/6) = 5π/6 (es π/6) |
|  | `arcsen_y_arccos_intercambiados` | Da el ángulo del seno cuando se pide el del coseno, o al revés. | arccos(1/2) = π/6 |

### Identidades y ecuaciones trigonométricas (10.°, N3)

| subtema | etiqueta | el error | ejemplo |
|---|---|---|---|
| suma y diferencia de ángulos | `razon_de_suma_se_distribuye` | Reparte la razón sobre la suma: sen(A + B) = sen A + sen B. | sen 75° = sen 45° + sen 30° |
|  | `coseno_de_suma_con_signo_mas` | Pone + en cos(A + B) = cos A·cos B − sen A·sen B (o − en la diferencia). | cos(A + B) = cos A·cos B + sen A·sen B |
|  | `seno_de_suma_con_productos_de_coseno` | Escribe el seno de la suma con la forma del coseno. | sen(A + B) = cos A·cos B − sen A·sen B |
|  | `tangente_de_suma_signo_del_denominador` | Pone 1 + tan A·tan B en el denominador de tan(A + B). | tan(A + B) = (tan A + tan B)/(1 + tan A·tan B) |
| ángulo doble y medio | `angulo_doble_es_el_doble_de_la_razon` | Cree que la razón del ángulo doble es el doble de la razón. | sen 60° = 2·sen 30° = 1 |
|  | `coseno_doble_con_suma_de_cuadrados` | Escribe cos 2x = cos²x + sen²x. | cos 2x = 1 |
|  | `angulo_medio_es_la_mitad_de_la_razon` | Cree que la razón del ángulo medio es la mitad de la razón. | sen 15° = ½·sen 30° |
|  | `angulo_medio_signo_sin_mirar_el_cuadrante` | Toma el signo + de la raíz sin mirar en qué cuadrante cae x/2. | x/2 en el II cuadrante y cos(x/2) = +√((1 + cos x)/2) |
|  | `angulo_medio_formulas_intercambiadas` | Usa (1 + cos x)/2 para el seno del ángulo medio y (1 − cos x)/2 para el coseno. | sen²(x/2) = (1 + cos x)/2 |
| verificación de identidades | `cuadrado_de_suma_sin_doble_producto` | Eleva al cuadrado una suma sin el doble producto. | (sen x + cos x)² = sen²x + cos²x = 1 |
|  | `simplifica_un_termino_de_una_suma` | Cancela un término de una suma como si fuera un factor. | (sen x + cos x)/sen x = cos x |
|  | `pitagorica_con_la_reciproca_equivocada` | Usa la identidad pitagórica con la recíproca que no va. | 1 + tan²x = csc²x |
|  | `opera_los_dos_lados_como_ecuacion` | Da por demostrada una identidad tras operar los dos lados como en una ecuación (elevar al cuadrado, multiplicar en cruz) y llegar a algo cierto. | de sen x = √(1 − cos²x), al cuadrado: sen²x = 1 − cos²x; «queda demostrada para todo x» |
|  | `un_valor_que_cumple_prueba_la_identidad` | Toma un valor de x en que la igualdad se cumple como prueba de que es identidad. | vale en x = 0, luego es identidad |

### Funciones (11.°, N2) — transformaciones de gráficas

Las tres que ya estaban (`transf_horizontal_al_reves`, `transf_suma_antes_de_estirar`,
`transf_reflexion_conserva_extremo`) y tres nuevas:

| etiqueta | el error | ejemplo |
|---|---|---|
| `transf_estiramiento_horizontal_al_reves` | Lee f(bx) con b > 1 como un estiramiento horizontal por b (es una compresión por 1/b). | f(2x): el doble de ancha |
| `transf_reflexion_sobre_el_eje_equivocado` | Lee −f(x) como reflexión sobre el eje y, o f(−x) sobre el eje x. | −f(x): se refleja sobre el eje y |
| `transf_corrimiento_sin_factorizar_b` | En f(bx − c) toma c, y no c/b, como corrimiento horizontal. | f(2x − 6): 6 a la derecha (son 3) |

## Qué no hacer

- No editar `items/bank/`, `items/id_manifest.json`, `src/`, `scripts/`, `tests/` ni nada de esta
  carpeta (encargos, verificadores, catálogo).
- No escribir preguntas de otros subtemas: el verificador las rechaza. Lo que no cabe va con
  `duda`.
- No copiar un ejercicio de un libro con sus mismos números.

# Catálogo de actividades — Trigonometría 10.° y Cálculo 11.°

Capa específica del catálogo general ([`CATALOGO_ACTIVIDADES.md`](CATALOGO_ACTIVIDADES.md)): los
códigos significan lo mismo que allí. Los niveles son los del mapa de contenido
([`MALLAS_10_11_BRECHAS_Y_MAPA.md`](MALLAS_10_11_BRECHAS_Y_MAPA.md) § 5): cuatro por grado, uno
por periodo del año escolar.

---

## 1. Marco narrativo

Reglas de lenguaje y lore: las del general, § 2 (ninguna consigna depende del lore; palabras de
todos los días; escena de 3 frases como máximo; hechos solo como ambientación).

### 10.° — De los pilotos a Kepler (1500–1610) · aprobado por el dueño, 2026-12-08

Termina donde empieza 11.°: *Kepler describió las órbitas; Newton explicó por qué*.

| Nivel | Escena | La matemática que se usaba |
|---|---|---|
| N1 · Ángulos y triángulos | La escuela de pilotos (Sevilla, la Casa de Contratación, fundada en 1503) y la exploración de la costa del Darién, donde en 1510 se funda Santa María la Antigua del Darién | medir la altura del sol para saber la latitud; la distancia a la costa con dos observaciones |
| N2 · Funciones trigonométricas | Los diarios de navegación | la altura del sol al mediodía a lo largo del año y las mareas: fenómenos que se repiten |
| N3 · Identidades y ecuaciones | El observatorio de Tycho Brahe en la isla de Hven (1576–1597) | **multiplicar números enormes con una identidad** (prostaféresis: cos A · cos B = ½[cos(A − B) + cos(A + B)]), antes de que existieran los logaritmos |
| N4 · Cónicas | Kepler con los datos de Tycho (Praga, publicado en 1609) | la órbita de Marte es una **elipse**; la punta de la sombra de un palo dibuja una **hipérbola** en un día; la bala de cañón traza una **parábola** (Galileo, 1638) |

Cuidados: 1510 es también la llegada de la conquista; el foco es **la exploración, la medición y el
mar**, no la conquista, y sin insistir en el nombre de Urabá (dueña, 2026-12-11: se cuenta como la
exploración de la costa del Darién). Si se incluye a los pueblos de la región (gunadule, emberá, zenú), que sea con fuentes
que revise un docente; no se inventan saberes. Las palabras del oficio (astrolabio, ballestilla,
cuadrante) solo con imagen y explicadas en la misma frase.

### 11.° — Newton y Leibniz (1665–1700) · época y escenas aprobadas por el dueño, 2026-12-08

| Nivel | Escena | La matemática |
|---|---|---|
| N1 · Números reales | La máquina de calcular de Leibniz, presentada en Londres (1673) | qué números puede escribir una máquina y cuáles no; aproximar; ordenar |
| N2 · Funciones y modelos | Leibniz pone nombre a la «función»; Newton y Jakob Bernoulli describen curvas con coordenadas polares | relaciones entre magnitudes que cambian; una misma curva en dos sistemas de coordenadas |
| N3 · Sucesiones y límites | La granja de Woolsthorpe, donde Newton se refugió de la peste (1665–1666), y las «últimas razones» de sus *Principia* (1687) | acercarse sin llegar; sumas infinitas; medir cada vez con más precisión |
| N4 · La derivada | Leibniz publica su método y la notación dy/dx (1684); Newton explica las elipses de Kepler (1687) | la velocidad en un instante; la pendiente de la tangente; optimizar |

Gancho que atraviesa el año: **dos personas inventaron lo mismo casi al tiempo, con notaciones
distintas, y discutieron por décadas quién fue primero** (hecho documentado). Sirve para A05 (dos
caminos) y para hablar de por qué importa una buena notación.

---

## 2. Ejemplos por tipo

| Código | Trigonometría 10.° | Cálculo 11.° |
|---|---|---|
| A01 Manipula y observa | Girar el radio en el círculo unitario y ver el seno como la altura del punto | Acercar el segundo punto al primero (h → 0) y ver la secante volverse tangente |
| A02 Predice y comprueba | «Si duplico el ángulo, ¿se duplica el seno?» | «La velocidad media entre 0 y 2 s, ¿es el promedio de las velocidades en 0 y en 2?» · «¿0,999… es menor que 1?» |
| A03 Ejemplo resuelto | Resolver un triángulo con la ley del seno | Derivar un producto |
| A04 La trampa | sen(a + b) = sen a + sen b · la calculadora en radianes cuando el ángulo está en grados | La derivada de (x² + 1)³ escrita como 3(x² + 1)² · «0/0 = 0» |
| A05 Dos caminos | La altura de una torre con la ley del seno, o con dos triángulos rectángulos | Derivar (x + 1)(x − 1) con la regla del producto, o multiplicando primero · ẋ de Newton y dy/dx de Leibniz |
| A06 Escena corta | «Un piloto ve la costa con un ángulo de 12° y, un kilómetro más adelante, de 20°. ¿Qué tan lejos está?» | «Encerrado por la peste, Newton se pregunta qué es la velocidad de algo en un instante, si en un instante no recorre nada.» |
| A07 Selección con errores | cos 120° → ½ (olvidó el signo), −½, −√3/2 (confundió seno y coseno), √3/2 | (x³)′ → 3x² , 3x (no restó uno al exponente), x² (no bajó el exponente), 3x³ |
| A08 Escribe el número | La altura de un poste | La pendiente de la tangente a y = x² en x = 3 |
| A09 ¿En qué paso? | Una verificación de identidad que divide por sen x sin advertir que puede ser 0 | La inecuación de Ana, que multiplica por un negativo sin cambiar el sentido (DBA 2 de 11.°) |
| A10 Ordena los pasos | Verificar tan x · cos x = sen x | Plantear y resolver una optimización |
| A11 Empareja | y = 2 sen x, y = sen 2x, y = sen x + 2 ↔ tres gráficas | Tres funciones ↔ las gráficas de sus derivadas |
| A12 Clasifica | Ecuaciones → circunferencia, parábola, elipse, hipérbola | Funciones → continua en x = 2, hueco, salto, asíntota |
| A13 Verdadero o falso, y por qué | «sen² x + cos² x = 1 para todo x» → cierto: es Pitágoras en el círculo unitario | «Si f es continua en a, es derivable en a» → falso: \|x\| en 0 |
| A14 Estima | «¿sen 50° es mayor o menor que 0,7?» · «¿cuánto mide más o menos este ángulo?» | Estimar un límite con una tabla · estimar la pendiente en un punto de una gráfica |
| A15 Construye en la gráfica | Ajusta la curva · Pon el punto · Atrapa la cónica (§ 3) | Pon la tangente · Dibuja la derivada (§ 3) |
| A16 Situación con información | La tabla de la marea hora a hora: ¿cada cuánto se repite? | La tabla de posición de un carro: ¿cuándo fue más rápido? |
| A17 Contra reloj | Valores del círculo unitario | Derivadas inmediatas |
| A18 Paramétrica | «Un poste de *h* m da una sombra de *s* m…» | (a·xⁿ)′ con *a* y *n* sorteados · \|x − a\| < b |
| A19 Examen por secciones | Una sección por subtema del nivel | Una sección por subtema del nivel |
| A20 Liga | Repaso del nivel | Repaso del nivel |
| A21 Reto del cierre | La distancia a la costa con dos observaciones (resuelve la A06) | La caja de volumen máximo |
| A22 Explícalo | ¿Por qué sen² x + cos² x = 1? | ¿Por qué la derivada de una constante es 0? |
| A23 Laboratorio con el celular | El celular como clinómetro: altura del asta de la bandera (§ 3) | Tiempo de caída de una pelota medido 10 veces; rapidez de una caminata (§ 3) |
| A24 ¿Qué herramienta uso? | ¿Razones del triángulo rectángulo, ley del seno o ley del coseno? | ¿Regla del producto, del cociente o de la cadena? · ¿factorizar, racionalizar o comparar grados? |
| A25 Construye un ejemplo | «Escribe una función con periodo π y amplitud 3» · «una ecuación con soluciones 30° y 150°» | «Escribe una función continua en 2 que no sea derivable en 2» · «un número entre √2 y 1,42» |
| A26 ¿Qué tan seguro estás? | En toda la práctica | En toda la práctica |
| A27 Misión encadenada | El piloto: latitud → distancia a la costa → rumbo · Tycho: multiplicar con la tabla de cosenos, paso a paso | Newton: posición → velocidad → instante de la altura máxima |
| A28 Información partida | Uno tiene el ángulo de elevación, el otro la distancia · uno los focos, el otro un punto de la órbita | Uno tiene la función de posición, el otro el instante · uno la tabla, el otro la gráfica |

---

## 3. Las actividades diferenciadoras de estas materias

### A15 · Construye en la gráfica

El estudiante **mueve la matemática con el dedo y la situación responde**. Cumple los DBA donde más
falta hacía (DBA 4 y 7 de 10.°, DBA 5 de 11.°), dura menos de 90 segundos y se siente como un
juego, sin ser un adorno.

| Variante | Qué mueve el estudiante | Qué se comprueba | Nivel |
|---|---|---|---|
| **Pon el punto** | un punto en el círculo unitario o en una gráfica | el ángulo o el valor pedido | 10.° N1–N2 |
| **Ajusta la curva** | deslizadores de amplitud, periodo, desfase y altura de y = a·sen(b(x − c)) + d | que la curva pase por puntos de datos reales, con tolerancia | 10.° N2: altura del sol al mediodía en el año, marea en un puerto, una rueda que gira |
| **Atrapa la cónica** | focos, vértices o semiejes | que la cónica pase por los puntos (una órbita, una trayectoria) | 10.° N4 |
| **Ajusta el modelo** | los parámetros de una exponencial o una logarítmica | que pase por los datos (enfriamiento, crecimiento) | 11.° N2 |
| **Pon la tangente** | una recta que gira alrededor de un punto de la curva | que su pendiente coincida con la derivada, con tolerancia | 11.° N4 |
| **Dibuja la derivada** | puntos de la gráfica de f′ a partir de la de f | signo y ceros de f′ en el lugar correcto | 11.° N4 |

Respuesta inmediata: la curva cambia de color al acercarse; al fallar se dice qué parámetro está
lejos («el periodo está bien, la altura no»).

### A23 · Laboratorio con el celular

| Variante | Sensor | Qué se mide | Nivel y DBA |
|---|---|---|---|
| **Clinómetro** | inclinación | el ángulo de elevación a la punta del asta, la cancha, un árbol; la distancia a pasos; se calcula la altura | 10.° N1 (DBA 4) |
| **Tres maneras de medir lo mismo** | inclinación, cronómetro, cinta | la altura del asta por clinómetro, por la sombra y con cinta; ¿cuál es más precisa y por qué? | 11.° N3 (DBA 4 de 11.°: precisión y exactitud) |
| **Caída y rapidez** | cronómetro | el tiempo de caída de una pelota desde la misma altura, 10 veces; la rapidez media de una caminata por tramos | 10.° N2 (DBA 3: velocidad media), 11.° N3–N4 |
| **Movimiento** | acelerómetro | el celular sobre un carrito o en la mano en un columpio (nunca lanzado) | 11.° N4 (DBA 3 de 11.°: velocidad y aceleración) |

Seguridad: el celular **nunca se lanza ni se deja caer**; lo que cae es una pelota.

---

## 4. Plan por nivel

Cada fila respeta las reglas del general: un momento de manipulación por nodo (A01, A15 o A23),
no más de 3 actividades seguidas del mismo tipo, A26 en la práctica y M01 siempre activo. Los
nodos de cada nivel eligen de aquí; no tienen que usar todos.

### 10.° — Trigonometría y geometría analítica

| Nivel | `explorar` | `construir` / `trampa` | `tu turno` | `cerrar` | Evaluar |
|---|---|---|---|---|---|
| N1 · Ángulos y triángulos | A06 (la costa) · A01 (grados y radianes como arco ÷ radio) | A03 · A04 (opuesto y adyacente; grados y radianes) · A05 (ley del seno o dos rectángulos) | A07 · A08 · A24 (¿qué ley uso?) · A18 | **A23 clinómetro** · A21 (la costa) | A18 · A19 |
| N2 · Funciones trigonométricas | A02 (¿se duplica el seno?) · A01 (del círculo a la gráfica) | A11 (parámetros ↔ gráficas) · A04 (el periodo de sen 2x) | **A15 Ajusta la curva** · A16 (marea) · A14 (tasa media) · A25 | A17 (círculo unitario) · A22 | A16 · A11 |
| N3 · Identidades y ecuaciones | A06 (multiplicar sin multiplicar) · A02 (¿sen(a + b) = sen a + sen b?) | A03 · A04 · A13 | A10 (ordenar una verificación) · A09 · A24 (¿qué identidad aplico?) · A25 | **A27 Tycho** · A22 | A13 · A09 · A18 |
| N4 · Cónicas | A06 (Marte no cierra el círculo) · A01 (mover el foco: de circunferencia a elipse) | A03 (completar cuadrados) · A04 (el signo del centro) · A12 (clasificar ecuaciones) | **A15 Atrapa la cónica** · A11 · A25 | A28 (focos y punto) o A27 (Kepler) | A12 · A16 |

### 11.° — Precálculo y cálculo

| Nivel | `explorar` | `construir` / `trampa` | `tu turno` | `cerrar` | Evaluar |
|---|---|---|---|---|---|
| N1 · Números reales | A02 (¿multiplicar por un negativo cambia el sentido?) · A01 (intervalos en la recta) | A03 · A04 (no invertir la desigualdad) · A13 | **A09 (el error de Ana)** · A14 · A25 · A18 | A24 (¿qué tipo de inecuación?) · A22 | A09 · A18 · A19 |
| N2 · Funciones y modelos | A06 (la palabra «función») · A01 (transformaciones) | A11 · A04 (creer que f(x + 2) se mueve a la derecha) · A05 (cartesianas o polares) | **A15 Ajusta el modelo** · A12 · A16 | A21 · A22 | A11 · A16 |
| N3 · Sucesiones y límites | A02 (¿0,999… < 1?) · A14 (un límite con tabla) | A01 (h → 0) · A03 · A04 (0/0 = 0) | A08 · A12 (tipos de discontinuidad) · A24 (¿factorizar, racionalizar o comparar grados?) | **A23 tres maneras de medir** · A22 | A16 · A18 |
| N4 · La derivada | A06 (la velocidad en un instante) · A01 (secante → tangente) | A03 · A04 (olvidar la cadena) · A05 (producto o multiplicar primero) | **A15 Pon la tangente · Dibuja la derivada** · A24 (producto, cociente o cadena) · A18 | A17 (derivadas inmediatas) · **A27 Newton** · A21 (la caja) | A18 · A19 · A13 |

Mientras una pieza no exista (🔧 en el general), el nodo usa su versión con lo que hay: A15 → A11
con imágenes de gráficas; A23 → los datos ya medidos en una A16; A18 → tres o cuatro versiones
fijas de la misma pregunta; A27 → A21 en partes.

---

## 5. Qué desarrollo necesitan estas materias primero

1. **Gráfica interactiva** (A01, A15): aparece en los ocho niveles; sin ella no hay actividad
   diferenciadora.
2. **Pregunta paramétrica** (A18): práctica de todos los niveles y exámenes de las dos materias.
3. **Repaso espaciado** (M01): los niveles se apoyan uno en otro (el círculo unitario de N2 vuelve
   en N3; los límites de N3 vuelven en N4).
4. **Sensores** (A23): el clinómetro de 10.° N1 es el primer periodo del año; es pequeño una vez
   exista la gráfica.
5. **Arrastrar** (A10, A12): verificar identidades (10.° N3) y clasificar cónicas y
   discontinuidades.

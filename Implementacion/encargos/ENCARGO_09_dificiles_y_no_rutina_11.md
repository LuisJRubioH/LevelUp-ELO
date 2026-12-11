# Encargo 09 — Preguntas que no son rutina en los subtemas heredados de 11.° (prioridad 3 del mapa)

Para: el agente constructor. Planeador: la sesión que mantiene
[`MAPA_CONTENIDO_10_11.md`](../MAPA_CONTENIDO_10_11.md) (§ 4, prioridad 3: «calidad de lo que
ya hay»). Entrega: ver [`README.md`](README.md) de esta carpeta. Es el mismo trabajo que el
[encargo 08](ENCARGO_08_dificiles_y_no_rutina_10.md), para 11.°: **lee el 08 primero**; aquí
solo va lo que cambia.

## Para qué

Los 101 ítems heredados de Precálculo y cálculo (11.°) son, según el encargo 07, **83 % rutina**:
de los trece subtemas de abajo, siete tienen solo preguntas de rutina, y en los trece juntos hay
**una** de interpretación y **cinco** de argumentación. Optimización y movimiento sí tienen
problemas difíciles, pero todos son de plantear y calcular; ninguno pide leer una gráfica o
juzgar una conclusión. Y la regla de la cadena y las derivadas trascendentes no tienen **ninguna**
pregunta de 1100 o más.

Son **30 preguntas**, ninguna de rutina, en estos subtemas:

| Id del mapa | Tema (nivel) | Subtema | Hay (rutina) | ≥ 1100 hoy | Escribes | De ellas, ≥ 1100 |
|---|---|---|---|---|---|---|
| C11.F1 | Funciones (N2) | dominio y rango | 13 (12) | 1 | **2** | 1 |
| C11.F2 | Funciones (N2) | clasificación y propiedades | 8 (7) | 1 | **2** | 1 |
| C11.F4 | Funciones (N2) | composición e inversa | 6 (5) | 1 | **2** | 1 |
| C11.L3 | Límites y continuidad (N3) | cálculo de límites | 11 (11) | 1 | **2** | 1 |
| C11.L4 | Límites y continuidad (N3) | límites al infinito y asíntotas | 7 (6) | 1 | **2** | 1 |
| C11.L5 | Límites y continuidad (N3) | continuidad | 8 (6) | 1 | **2** | 1 |
| C11.D2 | La derivada (N4) | definición y recta tangente | 5 (5) | 1 | **3** | 1 |
| C11.D3 | La derivada (N4) | reglas de derivación | 7 (7) | 1 | **2** | 1 |
| C11.D4 | La derivada (N4) | regla de la cadena | 6 (6) | 0 | **3** | 2 |
| C11.D5 | La derivada (N4) | derivadas de funciones trascendentes | 9 (9) | 0 | **3** | 2 |
| C11.P1 | Aplicaciones de la derivada (N4) | crecimiento y concavidad | 5 (5) | 1 | **3** | 1 |
| C11.P3 | Aplicaciones de la derivada (N4) | extremos y optimización | 11 (8) | 8 | **2** | 0 |
| C11.P4 | Aplicaciones de la derivada (N4) | movimiento y razón de cambio | 9 (6) | 5 | **2** | 0 |

Con lo de este encargo cada subtema llega a **2 de 1100 o más**, la regla del mapa (§ 2). Donde
la tabla pide 3 (D2, D4, D5, P1), el mapa además marca que les faltan preguntas para su meta.

Qué debe poder hacer el estudiante en cada uno (el objetivo del mapa):

- **dominio y rango**: halla dominio y rango desde la expresión **y desde la gráfica**, como
  intervalos.
- **clasificación y propiedades**: reconoce familias de funciones, paridad, crecimiento e
  intersecciones.
- **composición e inversa**: compone funciones, halla la inversa y su dominio.
- **cálculo de límites**: calcula límites **con tablas, gráficas** y álgebra.
- **límites al infinito y asíntotas**: calcula límites al infinito y halla asíntotas.
- **continuidad**: decide si una función es continua en un punto y clasifica la discontinuidad.
- **definición y recta tangente**: calcula la derivada por definición y la ecuación de la recta
  tangente.
- **reglas de derivación**: aplica las reglas de potencia, suma, producto y cociente.
- **regla de la cadena**: deriva composiciones.
- **derivadas de funciones trascendentes**: deriva funciones trigonométricas, exponenciales y
  logarítmicas.
- **crecimiento y concavidad**: usa el signo de f′ y f″ para describir la forma de f.
- **extremos y optimización**: plantea y resuelve un problema de máximos y mínimos **y juzga la
  solución**.
- **movimiento y razón de cambio**: interpreta velocidad y aceleración como derivadas, con
  unidades.

## Dónde y en qué formato

Lo mismo que el 08 (la plantilla del encargo 03, carpeta `items/source/mapa_10_11/nuevos/`, la
regla de **hacer la cuenta con el error**), con estos archivos:

| Archivo | `topic` (letra por letra) | `grade` | `nivel` |
|---|---|---|---|
| `calidad_funciones_01.json` | Funciones | 11 | N2 |
| `calidad_limites_01.json` | Límites y continuidad | 11 | N3 |
| `calidad_derivada_01.json` | La derivada | 11 | N4 |
| `calidad_aplicaciones_01.json` | Aplicaciones de la derivada | 11 | N4 |

Puedes entregar en dos lotes (Funciones y Límites; luego Derivada y Aplicaciones).

## Cuántas, y cómo repartidas

Las de la tabla, con las reglas del 08 **en cada subtema**: ninguna de rutina; al menos una de
interpretación y una de argumentación; ninguna por debajo de 900; las de 1100 o más que dice la
tabla. Lo que es difícil aquí, igual que en el 08: una idea más, no más cuentas. Lee los
heredados del subtema en `items/bank/precalculo_calculo.json` antes de escribir, para no
repetirlos con otros números.

Ideas por subtema (no son obligatorias):

- *dominio y rango* (interpretación): el rango **leído de una gráfica** con un hueco o un punto
  aislado; (argumentación) «Camila dice que el rango de x² + 1 es ℝ porque se puede calcular para
  todo x».
- *clasificación y propiedades*: decidir paridad con una tabla de valores que solo muestra x > 0
  y una pista; «Juan prueba f(1) = f(−1) y concluye que f es par».
- *composición e inversa*: f y g dadas por **tablas**: ¿cuánto vale f(g(2))? ¿y g⁻¹(5)?;
  ¿por qué x² necesita restringirse para tener inversa, y a qué intervalo?
- *cálculo de límites*: una gráfica con hueco y un punto lleno en otro lugar: ¿lím f y f(a)?;
  una tabla engañosa que solo mira un lado.
- *límites al infinito y asíntotas*: ¿puede la gráfica cortar su asíntota horizontal? (sí);
  √(x² + x) − x, donde «∞ − ∞ = 0» lleva a error.
- *continuidad*: una gráfica con tres puntos raros: ¿en cuál es continua?; «existe el límite,
  luego es continua».
- *definición y recta tangente*: leer f′(a) como la pendiente de una tangente dibujada; «la
  tangente no puede cortar otra vez la curva»; |x| en 0.
- *reglas de derivación*: con una tabla de f, g, f′, g′ en x = 2, ¿cuánto vale (fg)′(2) o
  (f/g)′(2)?; ¿en qué paso está el error de una derivación ajena?
- *regla de la cadena*: con tabla de valores, (f∘g)′(1) (el error de evaluar f′ en 1); tres capas
  como sen²(3x); ¿qué derivada se pide en una tasa con unidades (°C por km, con km por hora)?
- *derivadas de funciones trascendentes*: la pendiente de eˣ es su altura (interpretación sobre
  la gráfica); ¿en qué puntos la tangente a sen x es horizontal?; ln(x² + 1) y el u′ que falta.
- *crecimiento y concavidad*: **la gráfica de f′** dada y preguntas por f (dónde crece, dónde
  tiene máximo); «f′(0) = 0, luego hay un extremo en 0».
- *extremos y optimización* (argumentación): una solución ajena que toma el máximo local como
  absoluto, o acepta un corte negativo; ¿cuál condición garantiza que el crítico es un máximo?
- *movimiento y razón de cambio* (interpretación): la **gráfica de v(t)**: ¿cuándo cambia de
  sentido?, ¿cuándo frena?; distancia recorrida contra desplazamiento.

## Verificar

```bash
python -I Implementacion/encargos/check_encargo_09.py            # cada lote: la forma
python -I Implementacion/encargos/check_encargo_09.py --final    # al terminar: además las metas
python -I Implementacion/encargos/check_encargo_03.py --final    # sigue diciendo OK
```

Igual que en el 08: entrega cada lote cuando el primero diga `OK`, y la final cuando los tres
digan `OK`.

## Catálogo de errores (cerrado)

En `catalogo_errores_10_11.json`. Para estos subtemas valen las etiquetas que ya estaban **y dos
nuevas por subtema**, pensadas para las preguntas que juzgan una afirmación; más los dos genéricos
(como mucho uno por pregunta). Si una etiqueta está mal, dilo en `duda`.

| subtema | etiqueta nueva | el error |
|---|---|---|
| dominio y rango | `rango_copiado_del_dominio` | Da el dominio como rango, o lee la gráfica sobre el eje equivocado. |
|  | `rango_todos_los_reales_sin_mirar` | Da ℝ como rango porque la expresión está definida para todo x. |
| clasificación y propiedades | `prop_paridad_con_un_solo_valor` | Decide la paridad con un solo valor de a. |
|  | `prop_funcion_confundida_con_inyectiva` | Confunde ser función con ser inyectiva. |
| composición e inversa | `comp_orden_invertido` | Calcula g(f(x)) cuando se pide f(g(x)). |
|  | `inv_existe_sin_restringir` | Cree que toda función tiene inversa sin restringir el dominio. |
| cálculo de límites | `lim_es_el_valor_en_el_punto` | Cree que el límite es siempre f(a), o que no existe si f(a) no está definida. |
|  | `lim_mira_un_solo_lado` | Decide el límite con valores de un solo lado. |
| límites al infinito y asíntotas | `asint_la_grafica_no_cruza_la_horizontal` | Cree que la gráfica nunca corta su asíntota horizontal. |
|  | `asint_opera_infinito_como_numero` | Opera ∞ como un número: ∞ − ∞ = 0. |
| continuidad | `cont_definida_es_continua` | Cree que si f(a) existe, f es continua en a. |
|  | `cont_basta_que_exista_el_limite` | Cree que si existe el límite, f es continua, sin compararlo con f(a). |
| definición y recta tangente | `tangente_corta_la_curva_una_sola_vez` | Cree que la tangente no puede volver a cortar la curva. |
|  | `derivable_si_es_continua` | Cree que continua en a implica derivable en a. |
| reglas de derivación | `cociente_deriva_arriba_y_abajo` | (f/g)′ = f′/g′. |
|  | `potencia_sin_reescribir_raiz_o_fraccion` | Deriva √x o 1/xⁿ sin pasarlos a potencia. |
| regla de la cadena | `cadena_olvida_una_capa` | Con tres capas multiplica solo por una derivada interna. |
|  | `cadena_evalua_en_el_punto_equivocado` | Con una tabla evalúa f′ en x y no en g(x). |
| derivadas de funciones trascendentes | `derivada_ln_de_compuesta_sin_u_prima` | Deriva ln u como 1/u, sin u′. |
|  | `derivada_tangente_como_secante` | Da sec x como derivada de tan x. |
| crecimiento y concavidad | `crece_confundido_con_positiva` | Lee «f crece» donde f es positiva. |
|  | `critico_siempre_es_extremo` | Cree que todo f′ = 0 es máximo o mínimo. |
| extremos y optimización | `optimo_local_tomado_como_absoluto` | Toma un extremo local como el absoluto. |
|  | `optimo_fuera_del_dominio_fisico` | Acepta una medida negativa o imposible. |
| movimiento y razón de cambio | `velocidad_negativa_es_frenar` | Lee velocidad negativa como frenado. |
|  | `distancia_igual_a_desplazamiento` | Da el desplazamiento como distancia cuando el móvil cambia de sentido. |

## Qué no hacer

Lo mismo que en el 08: no editar bancos, código ni esta carpeta; nada de rutina ni de otros
subtemas; no reescribir un heredado con otros números.

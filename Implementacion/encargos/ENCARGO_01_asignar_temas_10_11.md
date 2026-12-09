# Encargo 01 — Asignar nivel, tema y subtema a los ítems existentes de 10.° y 11.°

Para: el agente constructor. Planeador: la sesión que escribió
`Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md`. Rama: la que te indique el dueño.

## Qué hay que hacer

Leer los 223 ítems de dos bancos y escribir, para cada uno, en qué nivel, tema y subtema del mapa
de 10.°/11.° cae. **No se toca ningún banco, ni el manifiesto, ni la base de datos.** El resultado
es un solo archivo nuevo que el planeador revisa y que después alimenta la reagrupación (spec 008).

| Banco | Ítems | Grado |
|---|---|---|
| `items/bank/trigonometria.json` | 103 (`trig1` … `trig103`) | 10 |
| `items/bank/calculo_diferencial.json` | 120 (`q21` … `q140`, `cd_q41` … `cd_q80`) | 11 |

## Salida

Archivo `items/source/mapa_10_11/asignacion_existentes.json`: una lista JSON, un objeto por ítem,
en el orden en que aparecen en su banco (primero Trigonometría, luego Cálculo):

```json
{"id": "trig9", "banco": "trigonometria", "grado": "10", "nivel": "N1",
 "tema": "Ángulos y su medida", "subtema": "grados y radianes", "duda": null}
```

- `grado`: `"10"`, `"11"` o `"universidad"` (solo para los ids de la lista de § Universidad; en
  ese caso `nivel`, `tema` y `subtema` van en `null`).
- `nivel`, `tema`, `subtema`: copiados **letra por letra** de las tablas de abajo. Nada inventado.
- `duda`: `null` si la regla decide; si ninguna regla decide o dos reglas chocan, pon tu mejor
  opción en los otros campos **y** una frase en `duda` diciendo cuál es el choque. No discutas
  la regla: márcala.
- UTF-8, `ensure_ascii=False`, `indent=1`.

Al terminar corre el verificador y entrega solo si dice `OK`:

```bash
python -I Implementacion/encargos/check_encargo_01.py
```

## Tablas cerradas

### 10.° (banco `trigonometria`)

| nivel | tema | subtemas |
|---|---|---|
| N1 | Ángulos y su medida | grados y radianes · arco y sector · ángulo de referencia y coterminales · velocidad angular |
| N1 | Triángulo rectángulo | razones trigonométricas · teorema de Pitágoras · ángulos de elevación y depresión · resolución de triángulos rectángulos |
| N1 | Triángulos oblicuángulos | ley del seno · ley del coseno · área de un triángulo |
| N2 | Funciones trigonométricas | círculo unitario y signos · gráficas y transformaciones · modelación de fenómenos periódicos · razón de cambio · funciones inversas |
| N3 | Identidades y ecuaciones trigonométricas | identidades fundamentales · reducción al primer cuadrante · suma y diferencia de ángulos · ángulo doble y medio · verificación de identidades · ecuaciones trigonométricas |
| N4 | Geometría analítica y cónicas | distancia y punto medio · la recta · circunferencia · parábola · elipse · hipérbola · reconocer la cónica · transformaciones en el plano |

### 11.° (banco `calculo_diferencial`)

| nivel | tema | subtemas |
|---|---|---|
| N1 | Números reales y desigualdades | sistemas numéricos · intervalos · valor absoluto · inecuaciones |
| N2 | Funciones | dominio y rango · clasificación y propiedades · transformaciones de gráficas · composición e inversa · exponencial y logarítmica · coordenadas polares |
| N3 | Límites y continuidad | sucesiones y aproximación · error y precisión · cálculo de límites · límites al infinito y asíntotas · continuidad |
| N4 | La derivada | tasa media e instantánea · definición y recta tangente · reglas de derivación · regla de la cadena · derivadas de funciones trascendentes |
| N4 | Aplicaciones de la derivada | crecimiento y concavidad · gráfica a partir de la derivada · extremos y optimización · movimiento y razón de cambio |

## Reglas (se aplican en este orden; la primera que encaja decide)

### Trigonometría

1. Convertir grados ↔ radianes (incluye ángulos mayores de 360°) → *grados y radianes*.
2. Longitud de arco o área de sector → *arco y sector*.
3. Ley del seno o del coseno nombrada, o un triángulo dado por tres lados o dos lados y el ángulo
   entre ellos → *Triángulos oblicuángulos*, subtema según la ley que se usa (tres lados o dos
   lados y el ángulo comprendido → *ley del coseno*).
4. Hallar un lado de un triángulo rectángulo **sin ningún ángulo ni razón** en el enunciado
   (incluye «camina 4 km al norte y 3 al oeste») → *teorema de Pitágoras*.
5. Sombra, sol, «ángulo de elevación» o «depresión» → *ángulos de elevación y depresión*.
6. Otro contexto con un triángulo rectángulo y un ángulo (escalera, cable, rampa, avión) →
   *resolución de triángulos rectángulos*.
7. Una razón de un ángulo **agudo** (de 0° a 90°, o de 0 a π/2), incluidas sec, csc y cot, o una
   razón a partir de otra para θ agudo, o hallar el ángulo agudo con una razón dada → *razones
   trigonométricas*.
8. Una razón de un ángulo mayor de 90° o con cuadrante indicado, o el signo de una razón →
   *círculo unitario y signos*. (Los ángulos 90°, 180°, 270° caen aquí.)
9. Periodo, amplitud, rango o gráfica de una función → *gráficas y transformaciones*.
10. «Resuelve para x», o hallar x en un intervalo como [0, 2π] → *ecuaciones trigonométricas*.
11. Expresar sen(π − x), cos(π + x), sen(π/2 − x) y parecidas → *reducción al primer cuadrante*.
12. sen(2x), cos²x − sen²x, ángulo medio → *ángulo doble y medio*.
13. Simplificar con sen²+cos²=1, tan = sen/cos o recíprocas → *identidades fundamentales*.
14. Nada de lo anterior (por ejemplo, ángulo triple, o un problema con dos observaciones) →
    tu mejor opción y `duda`.

### Cálculo

1. Si el id está en § Universidad → `grado: "universidad"`.
2. «Dominio» o «rango» → *dominio y rango*.
3. Par, impar, inyectiva, «es de tipo», parte entera → *clasificación y propiedades*.
4. Vértice de una parábola o desplazamientos → *transformaciones de gráficas*.
5. Composición `f∘g`, `f(g(a))`, función inversa → *composición e inversa*.
6. Asíntota (vertical u horizontal) o límite con x → ∞ → *límites al infinito y asíntotas*.
7. Otro `\lim` → *cálculo de límites*.
8. Continuidad, discontinuidad, Teorema del Valor Intermedio → *continuidad*.
9. Relación entre derivable y continua, definición de derivada como límite, recta tangente,
   significado geométrico de f′ → *definición y recta tangente*.
10. Tasa de cambio **promedio** en un intervalo → *tasa media e instantánea*.
11. Velocidad, aceleración, costo marginal, tasas relacionadas (globo, escalera, autos, cono) →
    *movimiento y razón de cambio*.
12. f′ > 0, f″ < 0, concavidad, inflexión → *crecimiento y concavidad*.
13. Puntos críticos, máximo, mínimo, criterio de la segunda derivada, optimizar → *extremos y
    optimización*.
14. Derivar una función compuesta (algo dentro de sen, e, ln, raíz o potencia: `sin(3x^2)`,
    `(2x+1)^5`, `e^{5x}`, `e^{x^2}`) → *regla de la cadena*.
15. Derivar sen, cos, tan, sec, csc, cot, eˣ, ln x, log x **sin composición** →
    *derivadas de funciones trascendentes*.
16. Otra derivada (potencias, producto, cociente, órdenes superiores de polinomios) →
    *reglas de derivación*.
17. Nada de lo anterior → tu mejor opción y `duda`.

### § Universidad (lista cerrada; solo estos ids)

`q27`, `q28`, `q31`, `q33`, `q34`, `q36`, `q38`, `q40`, `q82`, `q85`, `q103`, `q106`, `q108`,
`q109`, `q113`, `q124`, `q139`, `cd_q79`, `cd_q80`.

## Qué no hacer

- No editar `items/bank/`, `items/id_manifest.json`, `src/`, `scripts/`.
- No cambiar los nombres de las tablas ni agregar subtemas.
- No corregir enunciados aunque veas un error: anótalo en `duda` con el prefijo `ERROR:`.

# Encargo 05 — Preguntas de gráfica para las lecciones de 10.° y 11.°

Para: el agente constructor. Planeador: la sesión que construyó la gráfica interactiva (spec 003,
entregas G1 y G2). Entrega: ver [`README.md`](README.md) de esta carpeta.

## Para qué

Las lecciones ya tienen una gráfica que el estudiante mueve con el dedo: pone puntos, ajusta una
curva con deslizadores, gira una tangente, atrapa una cónica, ajusta un modelo a datos, dibuja la
derivada. El servidor califica y nombra el error. Las lecciones de 10.° y 11.° todavía no existen
(las diseña el planeador desde el mapa); estas preguntas quedan listas para su práctica.

**No toques `src/`, `tests/`, `frontend/` ni `items/bank/`.** Las preguntas viven en su carpeta
hasta que una lección las use.

## Antes de empezar: lee estos dos

1. `AGENTS.md`, regla **V2-R19**: qué lleva una pregunta de gráfica y qué es solo del servidor.
2. `tests/graph_items.py`: una pregunta de cada variante, escrita y probada. **Copia su forma.**
   Las ocho (G01–G08) cubren las seis variantes.

## Dónde y en qué formato

Carpeta `items/source/graficas_10_11/`, **un archivo por subtema**, con el nombre de la tabla:

| Archivo | Grado | `subtema` (letra por letra) | Variantes que valen | Familias o cónicas |
|---|---|---|---|---|
| `graficas_trigonometricas.json` | 10 | gráficas y transformaciones | `curve` | `sine`, `cosine` |
| `modelacion_periodica.json` | 10 | modelación de fenómenos periódicos | `model` | `sine`, `cosine` |
| `la_recta.json` | 10 | la recta | `point`, `curve` | `linear` |
| `circunferencia.json` | 10 | circunferencia | `conic`, `point` | `circle` |
| `parabola.json` | 10 | parábola | `conic` | `parabola` |
| `elipse.json` | 10 | elipse | `conic` | `ellipse` |
| `hiperbola.json` | 10 | hipérbola | `conic` | `hyperbola` |
| `transformaciones_de_graficas.json` | 11 | transformaciones de gráficas | `curve` | `quadratic`, `cubic` |
| `exponencial_logaritmica.json` | 11 | exponencial y logarítmica | `curve`, `model` | `exponential`, `logarithmic` |
| `recta_tangente.json` | 11 | definición y recta tangente | `tangent` | cualquiera |
| `grafica_de_la_derivada.json` | 11 | gráfica a partir de la derivada | `derivative` | cualquiera |

Cada archivo:

```json
{
  "grado": 10,
  "subtema": "elipse",
  "feedback": {
    "default": "Compara cada semieje con la raíz de su denominador: el de x es horizontal.",
    "semiejes_intercambiados": "El semieje horizontal va bajo la x: es a = 4."
  },
  "items": [
    { "id": "G01", "kind": "graph", "tipo": "estandar", "prompt": "…", "hints": {"n1": "…", "n2": "…", "n3": "…"},
      "graph": { "variant": "conic", "view": {"x": [-6, 6], "y": [-5, 5], "step": [1, 1]}, "conic": "ellipse" },
      "reference": [1, -1, 4, 2], "tolerance": 0.25,
      "named_errors": [ {"answer": [1, -1, 2, 4], "misconception": "intercambia_semiejes_elipse", "feedback": "semiejes_intercambiados"} ] }
  ],
  "explore": []
}
```

- `feedback`: las frases que el estudiante lee. `default` es obligatoria: la manera **propia de
  este subtema** de revisar una respuesta (nunca «Inténtalo de nuevo»). Cada error con nombre
  apunta a una clave de aquí.
- `items`: `id` G01, G02… en el archivo; `prompt` con las fórmulas entre `$…$`; las tres pistas
  `n1` (orienta), `n2` (acerca), `n3` (casi la da).
- `reference`: la respuesta bien, como lista de números en el orden de la variante (V2-R19) y
  **sobre la cuadrícula** de la vista o del paso de cada deslizador.
- `named_errors`: al menos uno por pregunta, y es lo que más vale de este encargo: la respuesta
  que da un error típico, con su etiqueta (`misconception`) y su clave de `feedback`. Para las
  cónicas y la recta, usa las etiquetas de `catalogo_errores_10_11.json` cuando el error esté
  ahí; para lo demás, una etiqueta nueva en el formato de V2-R18 (`síntoma_operación`, por ejemplo
  `confunde_periodo_con_frecuencia_seno`).
- `explore` (opcional): gráficas para explorar sin pregunta (`variant: "explore"`, como
  `EXPLORE_GRAPH` en `tests/graph_items.py`), para abrir la lección.

## Cuántas

**Cuatro preguntas por archivo** (44 en total), y en cada archivo:

- al menos dos con dos errores con nombre;
- vistas pensadas para un teléfono: como mucho 12 divisiones por eje;
- tolerancias que perdonen el dedo y no el error: la mitad de un paso de la cuadrícula suele
  servir. Un error con nombre debe quedar **fuera** de la tolerancia de la respuesta bien (el
  verificador lo comprueba).

## Verificar

```bash
python -I Implementacion/encargos/check_encargo_05.py            # cada archivo
python -I Implementacion/encargos/check_encargo_05.py --final    # al terminar: 4 por archivo
```

Corre cada pregunta por la misma comprobación con la que el servidor se niega a cargar una
pregunta mala: si dice «el servidor no la cargaría: reference off the grid», la respuesta de
referencia no cae en la cuadrícula; «a named error is graded right», tu error con nombre queda
dentro de la tolerancia; «reference wrong», la referencia no cumple lo que la variante califica.

## Qué no hacer

- No editar `src/`, `tests/`, `frontend/`, `items/bank/`.
- No escribir una pregunta cuya respuesta sea una sola posición evidente en la vista inicial
  («mueve el punto al origen»): el estudiante debe pensar algo.

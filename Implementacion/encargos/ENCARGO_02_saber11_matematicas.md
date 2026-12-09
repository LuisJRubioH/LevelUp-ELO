# Encargo 02 — Preguntas de preparación Saber 11, Matemáticas

Para: el agente constructor. Planeador: la sesión que escribió
`Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md` (ver § 1.3, Saber 11).

## Para qué

Un curso nuevo, **«Saber 11 — Matemáticas»**, en el bloque **Colegio**: los estudiantes de 10.° y
11.° entrenan con él por su cuenta en la práctica adaptativa, y el docente arma simulacros con él.
Tú solo recopilas y escribes las preguntas; el planeador escribe el generador que las pasa al banco
(ids, validación, manifiesto). **No toques `items/bank/`, `items/id_manifest.json`, `src/` ni
`scripts/`.**

## Dónde y en qué formato

- Carpeta: `items/source/saber11/`. Un archivo JSON por lote, nombrado
  `<categoria>_<nn>.json` (`estadistica_01.json`, `geometria_01.json`, `algebra_calculo_01.json`).
- Imágenes: `items/source/saber11/img/`, nombre `<archivo-del-lote>_<nn>.png` (por ejemplo
  `geometria_01_07.png`). PNG o JPG; el planeador las convierte a WebP.
- **La plantilla es la de siempre**, la de `docs/preguntas-ineditas.md` (mismos campos, mismas
  reglas: `$…$`, barras invertidas dobles, `correct_option` idéntica a una opción, dificultad
  entera 400–2000), con **cinco campos más** al final:

```json
{
  "items": [
    {
      "grade": 11,
      "topic": "Estadística",
      "subtopic": "varianza, percentiles, mediana y correlación",
      "content": "La tabla muestra … ¿Cuál es la mediana de los datos?",
      "options": ["$12$", "$13$", "$14{,}5$", "$15$"],
      "correct_option": "$13$",
      "difficulty": 1100,
      "image": "estadistica_01_03.png",
      "competencia": "interpretacion",
      "contexto": "comunitario",
      "generico": false,
      "grupo": "estadistica_01_g02",
      "fuente": "Icfes, cuadernillo Matemáticas Saber 11 2019-2, pregunta 14"
    }
  ]
}
```

| Campo | Obligatorio | Valores |
|---|---|---|
| `grade` | sí | `11` siempre |
| `topic` | sí | una de las tres categorías del Icfes, **letra por letra**: `Estadística` · `Geometría` · `Álgebra y cálculo` |
| `subtopic` | sí | uno de la lista cerrada de abajo, letra por letra |
| `content`, `options`, `correct_option`, `difficulty`, `image` | como en la plantilla | Opciones: 4, como en la prueba (A–D), sin escribir la letra |
| `competencia` | sí | `interpretacion` · `formulacion` · `argumentacion` |
| `contexto` | sí | `personal` · `laboral` · `comunitario` · `matematico` |
| `generico` | sí | `true` si el subtema es de la columna «genéricos» de la lista, `false` si no |
| `grupo` | no | si varias preguntas comparten una misma información («responda las preguntas 3 a 5…»): el mismo texto de grupo en todas, `<archivo>_g<nn>`. **La información común se copia completa en el `content` de cada una**: en la app cada pregunta se ve sola |
| `fuente` | sí | de dónde sale: cuadernillo o guía del Icfes con año y número de pregunta, o `propia` si la escribiste tú |

## Lista cerrada de subtemas (Marco de referencia Saber 11, tabla 1)

| `topic` | Genéricos (`generico: true`) | No genéricos (`generico: false`) |
|---|---|---|
| Estadística | representación de datos en tablas y gráficas · conjuntos: unión, intersección y contenencia · promedio y rango · conteos con principios de suma y multiplicación · población, muestra e inferencia · probabilidad | estimación del error · varianza, percentiles, mediana y correlación · combinaciones y permutaciones |
| Geometría | figuras planas y sus medidas · sólidos y sus medidas · paralelismo y perpendicularidad · desigualdad triangular · coordenadas cartesianas | polígonos y pirámides · congruencia y semejanza · teoremas de Pitágoras y Tales · coordenadas polares y tridimensionales · transformaciones en el plano |
| Álgebra y cálculo | fracciones, razones, decimales y porcentajes · propiedades de las operaciones y notación científica · relaciones lineales y razones de cambio | expresiones algebraicas · funciones y sus gráficas · sucesiones y límites |

(«probabilidad» no está nombrada en la tabla del Icfes pero las pruebas la preguntan; va como
genérico de Estadística.)

## Criterios

- **Dificultad**: 800 fácil, 1200 media, 1600 difícil para un estudiante de 11.°. Si la fuente da
  el porcentaje de acierto, úsalo: más de 70 % → 800–950; 40–70 % → 1000–1300; menos de 40 % →
  1350–1700.
- **Proporción por lote** (la del Icfes): unas 34 % `interpretacion`, 43 % `formulacion`, 23 %
  `argumentacion`. Por categoría, en el total: Estadística y Álgebra y cálculo 35–40 % cada una,
  Geometría 20–35 %.
- **Las de argumentación** son las que más faltan en los bancos: «¿es correcta la afirmación…?»,
  «¿en qué paso está el error?», «¿cuál razón justifica…?».
- Una pregunta que no encaje en un subtema, o cuya clave dudes: escríbela igual y agrega
  `"duda": "…"` con una frase. No decidas por el planeador.
- No inventes una `fuente`: si la escribiste tú, es `propia`.

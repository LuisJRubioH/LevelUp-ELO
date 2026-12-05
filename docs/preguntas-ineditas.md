# Preguntas inéditas de la olimpiada — formato para el comité

El comité entrega sus preguntas en **un archivo JSON** (UTF-8) y, si alguna lleva figura, **los
archivos de imagen** que el JSON nombra. El administrador los carga en Oulad desde
**Administración → Preguntas inéditas**: primero **Revisar** (no guarda nada y dice, pregunta por
pregunta, si es nueva, si ya estaba o qué error tiene), luego **Importar** (solo se habilita si no
hay ningún error).

Cada pregunta va al curso **«Olimpiada N.°» de su grado**, **reservada**: ningún estudiante la ve en
la práctica, el diagnóstico ni la Liga; solo aparece en una prueba que un docente arme con ella.

## El archivo

Una lista de preguntas, o un objeto con la lista en `items`:

```json
{
  "items": [
    {
      "grade": 8,
      "topic": "Ecuaciones lineales",
      "subtopic": "Despeje",
      "content": "Si $2x + 3 = 11$, ¿cuánto vale $x$?",
      "options": ["3", "4", "5", "7"],
      "correct_option": "4",
      "difficulty": 1250,
      "image": "figura-8-01.png"
    },
    {
      "grade": 10,
      "topic": "Trigonometría",
      "content": "En un triángulo rectángulo, si $\\sin\\theta = \\dfrac{3}{5}$, ¿cuánto vale $\\cos\\theta$?",
      "options": ["$\\dfrac{4}{5}$", "$\\dfrac{3}{4}$", "$\\dfrac{5}{3}$", "$\\dfrac{2}{5}$"],
      "correct_option": "$\\dfrac{4}{5}$",
      "difficulty": 1400
    }
  ]
}
```

| Campo | Obligatorio | Qué lleva |
|---|---|---|
| `grade` | sí | El grado: 6, 7, 8, 9, 10 u 11. |
| `topic` | sí | El tema. Con él se lleva la calificación del estudiante: conviene usar los temas que ya tiene el curso. |
| `subtopic` | no | Un rótulo más fino, solo para los informes. |
| `content` | sí | El enunciado. Las fórmulas van entre `$…$`. |
| `options` | sí | De 2 a 6 opciones, sin repetir. |
| `correct_option` | sí | La respuesta correcta, **escrita exactamente igual** que una de las opciones. |
| `difficulty` | sí | Un **número entero de 400 a 2000** en la escala de la plataforma. Como referencia: 800 es fácil, 1200 media y 1600 difícil para el grado. |
| `image` | no | El nombre del archivo de la figura (PNG, JPG, WebP o GIF), que se envía junto al JSON. |

## Cuidados

- **Barras invertidas dobles** en el JSON: `\\dfrac`, `\\sin`, `\\sqrt`. Una sola barra (`\f`,
  `\s`) rompe el archivo o la fórmula.
- **La respuesta correcta**, idéntica a su opción: mismos espacios, mismas fórmulas.
- **Las imágenes**: el nombre en `image` debe coincidir con el del archivo enviado. Se convierten
  a WebP y se reducen a 1600 px por el lado mayor.
- **Volver a importar el mismo archivo no duplica nada**: cada pregunta se reconoce por su grado,
  su enunciado y sus opciones, y aparece como «Ya importada».
- **Corregir una pregunta ya importada**: el administrador la **retira** en la lista de importadas
  y se importa la versión corregida (que cuenta como pregunta nueva). La retirada no se borra: los
  intentos que ya la usaron la conservan tal como se vio.
- **Un error detiene todo**: si una sola pregunta tiene un error, no se importa ninguna. Se corrige
  el archivo y se vuelve a revisar.
- **Límites**: un archivo de hasta 5 MB y 1.500 preguntas; hasta 400 imágenes de 5 MB cada una.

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

## Borradores: preguntas propuestas a partir de los libros

Para no escribir desde cero, `items/drafts/olimpiada_8/` trae **borradores** en este mismo formato:
unos 2.200 enunciados de 8.° tomados de los libros extraídos (Caminos del Saber e Hipertexto), con
su respuesta, su dificultad y **tres opciones incorrectas propuestas**. Hay un archivo por libro y
unidad (`hipertexto8_u04.json` es la unidad 4, productos notables).

Cada opción incorrecta es el resultado de **un error concreto**, y el borrador lo nombra en
`distractores`:

```json
"content": "Halla la potencia: $(6x+1)^2$.",
"options": ["$36 x^{2} + 6 x + 1$", "$36 x^{2} + 12 x - 1$", "$36 x^{2} + 12 x$", "$36 x^{2} + 12 x + 1$"],
"correct_option": "$36 x^{2} + 12 x + 1$",
"distractores": {
  "$36 x^{2} + 12 x - 1$": "Cambia el signo de un término",
  "$36 x^{2} + 12 x$": "Omite un término",
  "$36 x^{2} + 6 x + 1$": "Se equivoca en un coeficiente"
},
"fuente": {"libro": "Hipertexto Matemáticas 8 (Santillana)", "id": "HT8-U4-P74-A2a", "pagina": 74},
"revisar": ["Viene de un libro de texto: cambia los datos si debe ser inédita."]
```

Al revisar cada borrador:

1. **¿El enunciado se lee bien?** En los de Caminos las fórmulas se pasaron de símbolos a LaTeX de
   forma automática: el borrador lo avisa en `revisar`.
2. **¿La respuesta es correcta y las tres incorrectas son errores que un estudiante comete?** Se
   puede cambiar cualquier opción; la correcta debe seguir escrita igual que en `correct_option`.
3. **¿El tema y la dificultad sirven?** La dificultad es la del libro, llevada a la escala 400–2000.
4. **¿Debe ser inédita?** Un enunciado de un libro de texto **no lo es**: los estudiantes pueden
   tener el libro. Cambia los números o el contexto.
5. **Borra la línea `"borrador": true`.** Mientras esté, la importación rechaza la pregunta
   («Es un borrador: revísalo y borra la línea «borrador».») y no se importa nada del archivo. Los
   campos `distractores`, `fuente` y `revisar` pueden quedarse: la importación no los lee.

Lo más práctico es copiar a un archivo nuevo solo las preguntas revisadas, ya sin la marca, e
importar ese archivo. Los borradores se generan con `python scripts/draft_olympiad_items.py`, que
solo lee `items/source/` y escribe esa carpeta; volver a correrlo reemplaza sus archivos.

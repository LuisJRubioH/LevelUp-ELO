# Encargo 04 — Olimpiada 10.° y 11.°: lo propio de la olimpiada

Para: el agente constructor. Planeador: la sesión que escribió
`Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md` (§ 4 y § 5, «Olimpiada 10.° y 11.°»).
Entrega: ver [`README.md`](README.md) de esta carpeta.

## Para qué

Los cursos «Olimpiada 10.°» y «Olimpiada 11.°» son, salvo unas 17 preguntas, copias de
Trigonometría y Álgebra básica. Los bancos Semillero de esos grados tienen **una pregunta por
tema**: lo propio de una olimpiada (teoría de números, conteo, geometría, lógica) casi no existe.
Estas preguntas son de **práctica**: el estudiante entrena con ellas en la práctica adaptativa.
No son las preguntas inéditas de las pruebas, que escribe el comité.

**No toques `items/bank/`, `items/id_manifest.json`, `src/` ni `scripts/`**: el planeador las lleva
al banco con su generador.

## Dónde y en qué formato

- Carpeta `items/source/olimpiada_semillero/`. Un archivo por grado, tema y lote:
  `olimpiada_<10|11>_<tema>_<nn>.json`, con `<tema>` uno de `teoria_numeros`,
  `conteo_probabilidad`, `geometria`, `algebra_funciones`, `logica` (por ejemplo
  `olimpiada_10_teoria_numeros_01.json`).
- Imágenes: `items/source/olimpiada_semillero/img/<archivo>_<nn>.png`.
- La plantilla de siempre (`docs/preguntas-ineditas.md`) con **cuatro opciones** y tres campos más.
  Es la misma forma que los borradores de 8.° (`items/drafts/olimpiada_8/`), con `distractores`
  como frases:

```json
{
  "items": [
    {
      "grade": 10,
      "topic": "Teoría de números",
      "subtopic": "residuos y congruencias",
      "content": "¿Cuál es la última cifra de $7^{2027}$?",
      "options": ["$1$", "$3$", "$7$", "$9$"],
      "correct_option": "$3$",
      "difficulty": 1350,
      "distractores": {
        "$1$": "Usa el ciclo de período 4 pero toma el residuo 3 como si fuera 0",
        "$7$": "Cree que la última cifra de una potencia es la de la base",
        "$9$": "Cuenta mal la posición dentro del ciclo 7, 9, 3, 1"
      },
      "solucion": "Las últimas cifras de 7^n se repiten cada 4: 7, 9, 3, 1. Como 2027 = 4·506 + 3, la cifra es la tercera del ciclo: 3.",
      "fuente": "propia"
    }
  ]
}
```

| Campo | Qué lleva |
|---|---|
| `grade` | 10 u 11, el del nombre del archivo |
| `topic` | el tema de la tabla, letra por letra |
| `subtopic` | uno de los subtemas de su tema, letra por letra |
| `difficulty` | entero de 1000 a 1900: 1100 accesible, 1400 media, 1700 difícil **para un estudiante de olimpiada de ese grado** |
| `distractores` | las tres opciones incorrectas, cada una con **la frase del error concreto** que la produce (cuatro palabras o más, distintas entre sí) |
| `solucion` | el razonamiento completo, no solo el resultado: es lo que el planeador revisa y lo que un docente le muestra al estudiante |
| `fuente` | `propia`, o `adaptada de <prueba, año y problema>` si partiste de un problema publicado; en ese caso **cambia los datos** |
| `image`, `duda` | opcionales, como en el encargo 03 |

## Temas, subtemas y metas (por grado)

| `topic` | Subtemas (`subtopic`, lista cerrada) | Meta por grado |
|---|---|---|
| Teoría de números | divisibilidad y criterios · residuos y congruencias · primos y factorización · MCD y MCM · cifras y sistemas de numeración · ecuaciones en enteros | 25 |
| Conteo y probabilidad | principio de la suma y del producto · permutaciones y combinaciones · complemento y conteo por casos · principio del palomar · probabilidad clásica | 25 |
| Geometría | áreas y perímetros · semejanza y Tales · ángulos en la circunferencia · trigonometría aplicada · geometría analítica y cónicas | 25 |
| Álgebra y funciones | ecuaciones y sistemas · desigualdades · funciones y gráficas · sucesiones y patrones · expresiones y factorización | 25 |
| Lógica y razonamiento | proposiciones y verdad · invariantes · casos y paridad · orden y posición | 15 |

Total: 115 por grado, 230 en todo el encargo. **Orden sugerido**: 10.° completo (Teoría de números
y Conteo primero, que son los temas que menos hay), luego 11.°.

## Criterios

- **Una pregunta de olimpiada no es un ejercicio largo**: pide una idea (un ciclo, un invariante,
  contar por el complemento, una simetría), no una cuenta larga. Si se resuelve aplicando una
  fórmula de clase, es de práctica de clase, no de este encargo.
- **Dificultad**: en cada grado y tema, al menos un tercio con 1400 o más.
- **Diferencia de grado**: 11.° no es 10.° con números más grandes. En 11.° caben funciones,
  sucesiones, desigualdades con medias, probabilidad condicional sencilla; en 10.° la
  trigonometría y las cónicas del año.
- **Cada subtema con al menos 3 preguntas** por grado y tema (lógica: 2), y ningún subtema con
  más de 8.
- Respuestas que se puedan dar como opción: un número, una expresión corta, una figura (con
  imagen). Nada de «ninguna de las anteriores».
- Ningún enunciado repetido, ni entre grados.
- Si dudas de la clave, escríbela igual y pon `duda`. **No pongas una pregunta cuya respuesta no
  hayas comprobado dos veces**: una clave equivocada en olimpiada hace más daño que una pregunta
  de menos.

## Verificar

```bash
python -I Implementacion/encargos/check_encargo_04.py            # cada lote: la forma
python -I Implementacion/encargos/check_encargo_04.py --final    # al terminar: además las metas
```

Entrega cada lote cuando diga `OK`. El verificador revisa la forma; el planeador resuelve cada
pregunta y revisa cada clave antes de llevarla al banco.

## Qué no hacer

- No editar `items/bank/`, `items/id_manifest.json`, `src/`, `scripts/`.
- No copiar problemas publicados con sus mismos datos, ni preguntas de los cuadernillos del Icfes
  (esas van en el encargo 02).
- No inventar subtemas: lo que no cabe va con `duda`.

# Encargos 08 y 09: escritos por el planeador (prioridad 3 del mapa)

Planeador, 2026-12-11. El constructor se quedó sin tokens antes de empezar el 08 y el 09, así que
el planeador escribió las 58 preguntas con la misma plantilla, el mismo catálogo cerrado y los
mismos verificadores, y las llevó al banco. **Nadie más revisó las claves**: esta nota hace de
revisión propia, y el dueño puede pedir una segunda lectura.

## Resultado

| Archivo | Preguntas | Figuras | Encargo |
|---|---|---|---|
| `calidad_angulos_01.json` | 3 | 0 | 08 |
| `calidad_rectangulo_01.json` | 12 | 4 | 08 |
| `calidad_trigonometricas_01.json` | 3 | 0 | 08 |
| `calidad_identidades_01.json` | 10 | 1 | 08 |
| `calidad_funciones_01.json` | 6 | 2 | 09 |
| `calidad_limites_01.json` | 6 | 3 | 09 |
| `calidad_derivada_01.json` | 11 | 2 | 09 |
| `calidad_aplicaciones_01.json` | 7 | 3 | 09 |

```bash
python -I Implementacion/encargos/check_encargo_08.py --final   # OK (completo): 28/28
python -I Implementacion/encargos/check_encargo_09.py --final   # OK (completo): 30/30
python -I Implementacion/encargos/check_encargo_03.py --final   # OK (completo): 204
```

**Reparto.** Ninguna de rutina ni por debajo de 900. 10.°: 11 de interpretación, 2 de modelación,
15 de argumentación; 19 de 1100 o más (piden 17). 11.°: 14 de interpretación, 1 de modelación, 15
de argumentación; 13 de 1100 o más (piden exactamente 13). Cada subtema tiene al menos una de
interpretación y una de argumentación. Ningún enunciado repite un heredado con otros números: se
leyeron los del subtema en los dos bancos (por eso, por ejemplo, la de ln compuesta usa
ln(x² + 3) y no ln(x² + 1), que ya está en regla de la cadena).

**Claves.** Cada opción incorrecta sale de hacer la cuenta con el error de su etiqueta; en las de
argumentación cada afirmación falsa nombra el error que la haría parecer cierta. Las cuentas con
decimales (elevación con dos edificios, cometa, techo, Tomás y el redondeo, sec²(45 rad)) se
comprobaron con Python. Las 15 figuras se hicieron con matplotlib y se miraron contra su
enunciado.

## Supuestos (para que el dueño los revise)

1. **Dos opciones con la conclusión correcta y la razón falsa.** En `calidad_identidades_01` #7
   (Paula eleva al cuadrado) y `calidad_limites_01` #2 (la tabla de Ana), una opción incorrecta
   llega a lo mismo que la clave («le sobran π y 3π/2», «el límite no existe») pero con una razón
   falsa (no ampliar el intervalo; «da 0/0»). Es la forma «error ajeno fino» que el encargo pide
   para 1100 o más; si se prefiere evitarla, basta cambiar esas dos opciones.
2. **Etiquetas algo forzadas** (la cuenta sale, pero la etiqueta describe el error de lejos):
   `cuadrado_de_la_razon_por_dentro` en identidades #1 (leer sen²(3x) como sen(9x²) hace parecer
   falsa la pitagórica con 3x); `crece_confundido_con_positiva` en aplicaciones #1 (leer la
   gráfica de f′ como si fuera la de f); `asint_oblicua_sin_diferencia_de_grado` en límites #4
   (y = 2x + 1 dividiendo entre x). Al catálogo le faltan errores de lectura de gráficas
   («lee la gráfica de f′ como la de f»); quedan como sugerencia, no se editó el catálogo.
3. **Genéricos**: 19 de las 58 preguntas usan un genérico (siempre uno como mucho). Casi todos
   son `habito_se_detiene_en_un_paso_intermedio` con una cuenta concreta (la altura del poste, sen²θ
   sin raíz, la subida sin dividir entre el avance).
4. **Notación**: `\sin` como el resto de los archivos de `nuevos/` (el ejemplo del encargo usa
   `\operatorname{sen}`).
5. **Contextos**: noria ya estaba en `periodicas_01`, así que la ecuación con modelo va con la
   marea de un puerto.

## Segunda lectura (otro hilo, 2026-12-11)

Las 58 preguntas se resolvieron de nuevo **sin mirar la clave** (las figuras, leídas en la imagen)
y se compararon después: **58 de 58 coinciden con la clave**. Se releyeron además todas las
opciones de las 30 de argumentación: en cada una hay una sola afirmación verdadera.

**Supuesto 1 (conclusión correcta, razón falsa): se mantienen las dos opciones.** En identidades
#7 la opción D afirma «no por elevar al cuadrado» y que 2x solo se busca en [0, 2π): las dos cosas
son falsas, y la clave B dice la razón verdadera. En límites #2 la D concluye «no existe» porque
«queda 0/0», que no basta (x²/x también da 0/0 y su límite existe). Las dos son incorrectas sin
discusión; lo que piden es leer la razón, que es justo lo que mide una de argumentación. Límites
#2 está en 1050, por debajo de los 1100 que nombra el encargo para esta forma; se deja así.

**Supuesto 2 (etiquetas):**
- Identidades #1, opción «sen²(3x) + cos²(3x) = 1»: **cambiada** a
  `identidad_confundida_con_ecuacion`. Quien la marca como «no identidad» lo más probable es que
  crea que la pitagórica solo vale con ángulo x, es decir, que la toma por una igualdad que se
  cumple para algunos valores. La solución se ajustó a esa lectura.
- Límites #4, `asint_oblicua_sin_diferencia_de_grado`: **se queda**. El catálogo la define como
  «busca una oblicua aunque los grados sean iguales», que es exactamente lo que dice la opción.
- Aplicaciones #1, `crece_confundido_con_positiva`: **se queda, con la reserva**. Es la más
  cercana del subtema, pero el error de la opción (tomar el punto más bajo de f′ como mínimo de f)
  es «lee la gráfica de f′ como la de f», que el catálogo no tiene. Agregarla es decisión del
  dueño, porque el catálogo es cerrado.
  **Resuelto (2026-12-11):** la dueña aprobó el error; `lee_f_prima_como_f` (que ya existía en
  *gráfica a partir de la derivada*) se agregó también a *crecimiento y concavidad* y la opción
  «En x = 2, un mínimo, donde la gráfica tiene su punto más bajo» quedó con esa etiqueta.

**Otras correcciones (solo texto de la solución, ninguna clave ni opción cambió):**
- Rectángulo #10: decía «solo la primera cumple», pero la correcta no es la primera de la lista
  (y la app puede barajar). Ahora nombra la opción por sus valores.
- Identidades #3: la explicación de la opción «1» estaba cortada; ahora dice el error completo
  (1 − sen²x = cos x, sin el cuadrado del coseno, da cos x/cos x = 1).

**Para mirar (sin cambio):** en aplicaciones #5 la gráfica llega hasta x = 15, donde V = 1500 es el
punto más alto; la trampa es a propósito (`optimo_fuera_del_dominio_fisico`) y el enunciado no dice
que x < 10: hay que deducirlo de la lámina. Es exigente para 950.

Los bancos no cambian (las soluciones y las etiquetas no van al banco): los generadores con
`--check`, `validate_bank.py` y `check_encargo_08/03 --final` siguen en OK.

## Cómo entró al banco

```bash
python scripts/build_trigonometria_bank.py    # 253 preguntas (28 nuevas), 31 imágenes
python scripts/build_precalculo_bank.py       # 214 preguntas (30 nuevas), 14 imágenes
python scripts/build_olympiad_bank.py         # Olimpiada 10.° y 11.° copian las nuevas
python scripts/update_id_manifest.py          # 120 ids nuevos
```

Los generadores con `--check`, `validate_bank.py` y `update_id_manifest.py --against` el
manifiesto de `main` dan OK. Suite completa: 2871 pasan, 0 fallan, con un conteo al día en
`tests/unit/scripts/test_spec008_tg_bank.py` (las TG10 nuevas que copian las olimpiadas pasan de
121 a 149).

## Lo que falta (planeador)

- ~~Las fichas de T10.A3, T10.A4, T10.F5 y T10.I5~~: en este mismo PR.
- La demanda del 07 como etiqueta en el banco.

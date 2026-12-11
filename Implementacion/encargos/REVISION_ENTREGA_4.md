# Revisión de la cuarta entrega del constructor (encargo 05 y lote 2 del encargo 02)

Planeador, 2026-12-10. Revisado: los commits del encargo 05 (`a3212fc` … `a3fe50f`) y del lote 2 de
Saber 11 (`8672ab6`, `9ebfaaf`, `2435fbe`) de `codex/008-constructor-delivery-2`, traídos con su
autoría sobre `main`. Los commits de olimpiada de esa rama ya llegaron a `main` por otra vía y no se
tocan aquí.

## Resultado

| Lote | Verificación | Contenido | Estado |
|---|---|---|---|
| Encargo 05, `items/source/graficas_10_11/` (11 archivos, 44 preguntas) | `check_encargo_05.py --final`: **OK (completo)** | resolví a mano las 44 referencias y los 88 errores con nombre: **todos correctos** y cada error da la respuesta que su etiqueta dice | **aceptado**; queda en su carpeta hasta que una lección lo use |
| Encargo 02, lote 2: `estadistica_02` (21), `algebra_calculo_02` (21), `geometria_02` (18) | `build_saber11_bank.py --check`: OK; `validate_bank.py`: OK | resolví a mano las 60 claves y revisé las 10 imágenes contra su enunciado: **todas correctas**. Competencias 20 / 25 / 15 (≈ 33 %, 42 %, 25 %), como pide el encargo | **aceptado: ya está en el banco** (120 preguntas en Saber 11) |

## Lo que corregí

**Gráficas** (solo texto que lee el estudiante; ninguna referencia ni tolerancia cambió):

- Las pistas y retroalimentaciones escribían coordenadas en palabras, sin paréntesis: «el centro es
  menos 2,1», «son menos 4,menos 2,0,2,4». Con la coma decimal del español, «menos 2,1» se lee
  como $-2{,}1$. Ahora van en matemática: $(-2,1)$, «$-4$, $-2$, $0$, $2$ y $4$» (circunferencia,
  elipse, hipérbola, parábola, exponencial, derivada, transformaciones).
- `$f\prime$` → `$f'$` en la gráfica de la derivada.
- Elipse G04: «La región $4(x-1)^2+64(y-2)^2=64$» → «La curva …»: la ecuación describe la curva, no
  una región.
- La recta G01: el error `[-2, 0, 0, -4]` (despejar $2x-4=0$ con el signo cambiado) llevaba la
  etiqueta `pendiente_resta_cruzada`, que es otro error. Ahora es
  `despeja_corte_con_signo_errado_recta`, con una retroalimentación que nombra ese despeje.

**Saber 11:**

- Álgebra y cálculo #19: el error del estudiante («cancelando la x del denominador» da
  $(x+3)/3$) no salía de ninguna cancelación concreta. Ahora tacha la $x$ de $x^2$ con la del
  denominador y escribe $\frac{x+3x}{3}=\frac{4x}{3}$; la opción errada correspondiente es
  $\frac{4x}{3}$. La clave no cambia.
- Álgebra y cálculo #3 y #18 usan la misma gráfica: les puse el mismo `grupo`
  (`algebra_calculo_02_g01`), como hiciste con #1 y #8 de estadística.

## Para tus próximos lotes

- Coordenadas y listas de números, siempre en `$…$`: $(1,-1)$, no «1,menos 1».
- La etiqueta de un error con nombre describe el error que produce esa respuesta, aunque exista
  una etiqueta del catálogo para un error vecino.
- Todas las preguntas del lote 2 son `propia`: está bien, pero el banco aún no tiene ninguna de
  cuadernillo del Icfes con su porcentaje de acierto, que es lo que mejor calibra la dificultad.

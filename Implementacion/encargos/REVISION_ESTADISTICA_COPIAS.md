# Revisión de las 107 copias — Estadística 10.° y 11.°

Fecha: 2026-12-11 · Revisión de los ítems que el PR #250 copió de `saber11_matematicas` y
`probabilidad` a los dos cursos de Estadística (supuesto 1 de
[`REVISION_ESTADISTICA_1.md`](REVISION_ESTADISTICA_1.md)).

Se leyó cada copia: que corresponda a su subtema del mapa, que sea de 10.° u 11.°, la clave
(recalculada a mano, gráficas incluidas), la dificultad, la demanda y el formato. Los cursos de
origen **no cambian** (FR-107): los cambios van en `copias.json` como `"ajustes"` de la copia, con
su `"motivo"`, y el generador los aplica. Quedan **102 copias** (45 en 10.°, 57 en 11.°); las 5
quitadas y la que cambió de curso quedan retiradas en 11.° con su id (FR-011).

## Errores de contenido corregidos

| Copia | Problema | Corrección |
|---|---|---|
| qpb29 (E11.T1) | **Clave equivocada**: si importa el orden en cada estante son 2520 formas, no $3^5 = 243$ | El enunciado pide solo a qué estante va cada libro (entonces 243 es correcto) |
| qpb11 (E10.P4) | **Dos opciones correctas**: con eventos excluyentes $P(A)+P(B)-P(A\cap B)$ también vale | Ese distractor pasa a $1-P(A)-P(B)$ |
| qpb42 (E11.T3) | **Dos opciones correctas**: $\frac{10}{28} = \frac{5}{14}$ | Distractor $\frac{5}{16}$ (segunda extracción con reemplazo) |
| qpb43 (E11.T3) | Dos distractores iguales ($\frac58 = \frac{10}{16}$) | Distractor $\frac{15}{64}$ |
| qpb32 (E11.P1) | Con $P(A) = 0{,}6 = P(A\|B)$, quien confunde las dos acertaba | $P(A) = 0{,}7$ |
| qpb41 (E11.P1) | La clave era la única opción con la cuenta escrita | Todas las opciones en porcentaje |
| qpb27 (E11.T1) | La clave era la única opción en número | Todas en fórmula |
| qpb37 (E11.P2) | «¿Son la misma cosa?» con distractores sin sentido | Pregunta si dos eventos excluyentes pueden ser independientes, con la razón (demanda → argumentación, 1000) |
| qpb58 (E11.P4) | Un distractor usaba $q$ sin definir | Distractor $\binom nk p^{n-k}(1-p)^k$ |

## Nivel de grado y formato

- **Orden de opciones**: todos los ítems de `probabilidad` traen la clave en la opción A y la práctica
  muestra las opciones como están guardadas. Sus copias toman ahora un orden sacado del id de la copia
  (estable); el test lo exige.
- **Coma decimal** (como el resto del banco): qpb3, qpb13, qpb14, qpb35, qpb40, qpb41, qpb83–85.
- qpb8 (E10.P2): 10.° no ha visto límites; la frecuencia relativa se dice con palabras.
- qpb40 (E11.P1): «sensibilidad» y «especificidad» se dicen en palabras; dificultad 1200 → 1450 (el
  Bayes de Saber 11 está en 1600). qpb41: 1150 → 1350.
- qpb79 (E11.P4): «función de densidad» → «la gráfica de una distribución normal».
- S11-2839f03559 (rango, E10.D2): demanda interpretación → rutina (es una resta).

## Cambios de subtema

| Copia | Antes | Ahora | Por qué |
|---|---|---|---|
| S11-dc9ec61605 «¿cuál es la muestra?» | E10.M2 métodos de muestreo | E10.M1 población, muestra y variables | Es el objetivo de M1, que no tenía ninguna copia |
| S11-9a194d7398 varianza de dos grupos unidos | E11.R2 coeficiente de variación | E10.D2 varianza | No usa el coeficiente de variación; es varianza (pasa a 10.°, id `ES10-`) |

## Quitadas (siguen en su curso de origen)

| Copia | Subtema | Por qué |
|---|---|---|
| S11-aa4f188e20 (balanza ± 2 g) | E11.E2 | Error de medición, no margen de error de una muestra; encaja en C11.L2 «error y precisión» de Precálculo |
| S11-e679a49dc1 (redondeo a una cifra) | E11.E2 | Igual |
| qpb51 $\mathrm{Var}(X) = E[(X-\mu)^2]$ | E11.P3 | Fuera del objetivo (valor esperado) y $\mu$ sin definir |
| qpb53 desviación estándar de $X$ | E11.P3 | Fuera del objetivo |
| qpb89 $\mathrm{Cov}(X,Y) = E[XY]-E[X]E[Y]$ | E11.R3 | Esperanza de dos variables: nivel universitario |

Todo subtema sigue con ≥ 3 ítems, ≥ 2 de 1100 o más y como máximo la mitad de rutina (los tests lo
exigen).

## Curso «Probabilidad» (corregido después)

Los errores de qpb29, qpb11, qpb42 y qpb43 se corrigieron también en `items/bank/probabilidad.json`,
y sus 100 preguntas tienen ahora las opciones en un orden sacado de su id (antes la clave era
siempre la A). Las copias de esos cuatro ya no necesitan `ajustes`.

## Revisadas sin cambios

Las otras 80 copias tienen la clave correcta (las seis con gráfica se revisaron sobre la imagen),
corresponden a su subtema y a su grado. Muchas de `probabilidad` son de recordar una fórmula (600–950,
rutina); se dejaron porque cada subtema queda con a lo sumo la mitad de rutina.

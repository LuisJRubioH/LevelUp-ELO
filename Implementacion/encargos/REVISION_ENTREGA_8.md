# Revisión de la entrega 8 — Encargo 10 (profundidad de Estadística 10.° y 11.°)

**Autor:** el planeador, 2026-12-12. La dueña decidió que al constructor le queden solo las imágenes
de KatIA (encargo 11) y que el planeador hiciera el 10 si el constructor no lo había entregado.
Antes de empezar se revisaron las ramas `codex/*` del repositorio: ninguna trae archivos
`profundidad_` (la más reciente, `codex/011-katia-pilots`, es del encargo 11).

## Resultado

- 63 preguntas, 3 en cada uno de los 21 subtemas, en `items/source/estadistica_10_11/nuevos/profundidad_*_01.json`.
- `python -I Implementacion/encargos/check_encargo_10.py --final` → `OK (completo): 63/63`.
- En el banco: `scripts/build_estadistica_bank.py` deja 140 preguntas en `estadistica_10` (eran 104)
  y 163 en `estadistica_11` (eran 136); `update_id_manifest.py` agrega 63 ids.
- Por subtema: como mucho 1 de rutina, al menos 1 de interpretación o argumentación, al menos 1 de
  1100 o más, y las de entrada (< 900) que pide la tabla del encargo (25 en total).
- Claves: cada respuesta tiene su cuenta en `solucion`, y cada opción incorrecta sale de hacer la
  cuenta con el error que nombra (la del error, no un número al azar). Segunda lectura de las 63
  claves y de las tablas de datos: sin cambios.
- La clave cae en A, B, C y D por turnos (16, 16, 16 y 15).

## Supuestos

1. **Sin figuras.** Las nubes de puntos y los diagramas de caja van como tablas de pares o como los
   cinco números en el enunciado (el encargo prefiere la tabla cuando basta). No hay imágenes nuevas.
2. **Contextos.** Ninguno se repite más de dos veces en el encargo (gimnasio, café, atletismo, maíz,
   dados y bus salen dos veces) y ninguno repite el de una pregunta del mismo subtema en el banco.
   Donde el banco ya cubría la idea central del subtema (urnas sin reemplazo, percentil, eje
   truncado), la pregunta nueva toma otra cara de la idea o un nivel de entrada distinto.
3. **Demanda.** Decidir el tipo de muestreo o de estudio a partir de una descripción se tomó como
   rutina (recordar una definición), como en la revisión del 07.
4. **Etiquetas aproximadas.** Tres distractores usan la etiqueta más cercana del catálogo, que no
   describe el error al pie de la letra: `margen_olvida_elevar_al_cuadrado` para «1/400 en vez de
   1/√400» (el catálogo la tiene para el camino inverso), `percentil_cuenta_los_de_abajo` para
   «tres cuartas partes por encima de Q3» y `mediana_calcula_la_media` para «el dato que falta es 5
   porque media y mediana valen 5». El catálogo no lo lee la app; si la dueña quiere, se agregan
   etiquetas propias.

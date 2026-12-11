# Revisión de la sexta entrega del constructor (encargo 06: prioridad 2 del mapa)

Planeador, 2026-12-11. Revisado: la rama `codex/008-constructor-priority2` hasta `31baeb8`
(cuatro lotes del encargo 06 y una segunda entrega del encargo 07). Las preguntas se trajeron a
`main` con sus archivos tal cual, más los dos arreglos de abajo.

## Resultado

| Lote | Verificación | Estado |
|---|---|---|
| `angulos_01.json` (17) | `check_encargo_06.py --final`: **OK (completo): 51 preguntas** | **aceptado**, en el banco |
| `trigonometricas_01.json` (14) | `check_encargo_03.py --final`: **OK (completo): 204 preguntas** | **aceptado**, en el banco |
| `identidades_01.json` (15) | | **aceptado**, en el banco |
| `transformaciones_01.json` (5) | | **aceptado**, en el banco |
| `demanda_existentes.json` (encargo 07, segunda versión) | `check_encargo_07.py --final` OK, 8 con duda | **no se trae**: el PR #244 ya decidió el 07 (ver abajo) |

**Claves.** Revisé a mano las 51: cada clave, cada uno de los 153 distractores rehaciendo la
cuenta con su error, y las 17 figuras contra su enunciado (sector, tablas, lado terminal de 230°,
gráficas de posición angular, de periodo 4 s, de sen 2(x − π/6), del coseno restringido, de los
dos rayos de 30° y 45°, y las tres de f por tramos). **Todas las claves están bien**; ningún
distractor sale de una cuenta distinta a la de su etiqueta.

**Reparto.** Demanda: 8 rutina, 16 interpretación, 8 modelación, 19 argumentación; en cada subtema,
como mucho una de rutina y al menos 2 de 1100 o más (ángulo doble y medio, justo 2). Las seis de
verificación de identidades son de argumentación, como pedía el encargo.

## Arreglos

| Dónde | Qué | Por qué |
|---|---|---|
| `identidades_01.json` #10, solución | «x = −π/6 refuta **la primera** igualdad» → «refuta **esa** igualdad» | la igualdad falsa es la segunda opción; «la primera» confundía |
| `trigonometricas_01.json` #14 | se quita la `duda` | tenías razón: el rango principal de arctan es el intervalo **abierto** (−π/2, π/2). Corregí la descripción de `inversa_fuera_del_rango_principal` en el catálogo y en el encargo 06. La pregunta ya estaba bien y entra al banco |

Observaciones que no cambian nada: en `angulos_01.json` #8 el distractor 310° (olvidar la
orientación inicial de 25°) lleva `habito_se_detiene_en_un_paso_intermedio`, que le queda un poco
forzado; y las parejas #10/#13 y #11/#15 de identidades tienen la misma forma. Para el 08 y el 09,
mejor variar más la forma de las preguntas de un mismo subtema.

## Encargo 07: la segunda entrega

Esta rama trae otra versión de `demanda_existentes.json`, ya en el formato del encargo. El PR #244
había decidido el 07 sobre la primera versión, con las 14 dudas resueltas, y es el que vale: se
queda su archivo. Las dos versiones difieren en 11 ítems (q39, cd_q53, q89, q114, q120, q122,
q126, q128, q135, q136, q137): aquí van como argumentación, interpretación o modelación, y en #244
como rutina, por las reglas que se fijaron en su revisión (recordar una definición o un teorema es
rutina; modelación exige un contexto con el modelo sin escribir). Las dudas nuevas de q90 y q93
coinciden con #244 (rutina).

**Lo que sí se trae** es el error que encontraste en **PC11-q117** (escalera de 10 m): las opciones
−3/4 m/s y −6/8 m/s eran la misma, así que había dos correctas. La cuarta opción pasa a ser
**−3/5 m/s** (dividir entre la escalera, 6/10, en vez de entre la altura, 6/8). Mismo id, misma
clave. Cambia en `items/bank/calculo_diferencial.json` (origen) y, regenerado, en
`items/bank/precalculo_calculo.json`.

## Cómo entró al banco

```bash
python scripts/build_trigonometria_bank.py    # 225 preguntas (46 nuevas), 26 imágenes
python scripts/build_precalculo_bank.py       # 184 preguntas (5 nuevas)
python scripts/build_olympiad_bank.py         # Olimpiada 10.° y 11.° copian las nuevas
python scripts/update_id_manifest.py          # 148 ids nuevos
```

Los tres generadores con `--check` y `validate_bank.py` dan OK. La suite completa: 2871 pasan,
0 fallan. Cambia un conteo en `tests/unit/scripts/test_spec008_tg_bank.py` (las preguntas TG10
nuevas que copian las olimpiadas pasan de 75 a 121).

## Lo que falta (planeador)

- Fichas de repaso para T10.A3, T10.A4, T10.F5 y T10.I5: ya tienen preguntas (el PR #243 las dejó
  fuera por no tenerlas).
- La demanda del 07 como etiqueta en el banco, cuando se fusione #244.

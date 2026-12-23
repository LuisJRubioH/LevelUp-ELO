# Encargo 26 — Dibujos y código de los niveles de Álgebra México, Perú, Islas y China (44 imágenes)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma de
los encargos 11 a 25) y, esta vez, **también con código**. Planeador: Claude, para la dueña.
Entrega: rama propia `codex/encargo26-algebra`, **un commit por lote** (4 lotes), push después de
cada commit, nunca a `main`, sin pull request: el planeador revisa y abre el PR para Luis.

**Después de cada commit, haz `git push -u origin codex/encargo26-algebra` y comprueba que la rama
aparezca en GitHub** (`git ls-remote origin codex/encargo26-algebra` debe mostrar una línea).

## Para qué

Los cuatro niveles de Álgebra que siguen a Bagdad entraron a la app el 2026-12-22 (PR #318):
México (fracciones algebraicas), Perú (ecuaciones), Islas (inecuaciones) y China (función lineal y
sistemas). Tienen el texto completo pero **ningún dibujo**: el centro de cada nivel no tiene portada
ni imágenes en los rompehielos, y las 16 salas no tienen la escena de KatIA ni la de la trampa.
Este encargo los completa como están Kemet y Bagdad. La dueña pidió un encargo largo que incluya
código, el 2026-12-22.

## Qué hay que hacer, por lote

Un lote por nivel, en este orden: **1 México, 2 Perú, 3 Islas, 4 China**. Cada lote tiene dos
partes y va en un solo commit.

### Parte A · Los 11 dibujos

Todo lo que se dibuja está en `Implementacion/image-prompts/13-alg-n4-n7-mexico-china.md`: los
bloques que se copian letra por letra, el vestuario de KatIA y el guía de cada lugar, y la escena
de cada archivo. Por lote: 3 rompehielos (1:1, solo objetos), 4 aperturas de KatIA (4:3) y 4
trampas (1:1, sin KatIA).

Cómo se arma cada prompt, en un solo texto y en este orden:

1. **Base style**, letra por letra.
2. **KatIA canonical block** y **KatIA's wardrobe here**, letra por letra, solo si KatIA aparece
   (aperturas de KatIA).
3. **World rules**, letra por letra.
4. El **guía** del lugar, letra por letra, si la escena lo nombra.
5. La escena de su archivo, letra por letra.
6. La **línea de formato** (4:3 o 1:1), letra por letra.

Adjunta **siempre** `Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png` como
referencia de IDENTIDAD, y la portada de prueba del nivel
(`Implementacion/image-prompts/2026-12-18-prueba-paradas-algebra/alg-<lugar>-00-portada-katia.png`)
como referencia de lugar y estilo.

Antes de guardar, revisa cada imagen con la lista **Checklist before accepting an image** del
final del archivo de prompts. Si falla, se genera otra vez (hasta 3 intentos por imagen). Si en 3
intentos ninguna pasa, guarda la mejor y explica en `duda` qué falla.

Salida en `Implementacion/image-prompts/2026-12-22-algebra-mexico-china/`:

- un PNG por imagen, con el nombre exacto del archivo de prompts (por ejemplo
  `d01-glifos-katia.png`): las aperturas en **4:3** y los rompehielos y trampas en **1:1**, con el
  lado corto de **al menos 1024 px** y como máximo 8 MB;
- junto a cada PNG, un `.txt` con el mismo nombre que contiene **el prompt exacto**. Su primera
  línea es `Referencia: Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png`
  seguida, separada por coma, de la ruta de la portada de prueba que adjuntaste. Si hubo
  reintentos, al final van una línea `Intentos: N` y, si aplica, `duda: <qué falla>`.

### Parte B · El código que pone los dibujos en las lecciones

La portada del centro de cada nivel **no se dibuja**: es la portada de prueba de 2026-12-18, que se
usa tal cual. El archivo de prompts dice qué nombre lleva en cada lote (por ejemplo
`x00-hub-plaza-katia`).

1. Copia los 11 PNG del lote, y la portada de prueba con su nombre nuevo, a
   `frontend/public/leccion/<carpeta del lote>/`:

   | Lote | Carpeta | Centro | Salas |
   |---|---|---|---|
   | 1 | `11-alg-n4-mexico` | `x00_hub_mexico.py` | `d01` a `d04` |
   | 2 | `12-alg-n5-peru` | `q00_hub_peru.py` | `q01` a `q04` |
   | 3 | `13-alg-n6-islas` | `w00_hub_islas.py` | `i01` a `i04` |
   | 4 | `14-alg-n7-china` | `z00_hub_china.py` | `v01` a `v04` |

2. En `src/domain/learning/nodes/`, edita solo estas claves, con la ruta `.png` del archivo
   (`/leccion/<carpeta>/<nombre>.png`). El modelo es Bagdad: `s00_hub_bagdad.py` y
   `g01_factor_comun.py`.
   - **Centro** (`x00`, `q00`, `w00`, `z00`): `"image"` del nivel (hoy `None`) → la portada; en
     `"icebreaker"` → `"items"`, el rompehielos 1, 2 y 3 en orden: `"image_slot": True` y, debajo,
     `"image": ...` con `ice1`, `ice2` e `ice3`.
   - **Cada sala**: en el bloque `"katia"`, una clave nueva `"image": ...` como primera clave, con
     la apertura; en `"worked_examples"`, el ejemplo que tiene `"trap": True`:
     `"image_slot": True` y, debajo, `"image": ...` con la trampa.
   - No toques ningún texto, ni otra clave, ni el formato del resto del archivo (no corras
     `ruff format` sobre estos archivos: ya hoy no siguen ese formato y el diff se volvería
     ilegible).
3. Convierte a WebP con el script del repositorio, desde la raíz:

   ```bash
   python scripts/optimize_images.py --apply
   python scripts/optimize_images.py --check
   ```

   El primero convierte cada PNG de `frontend/public/` a `.webp`, borra el PNG y cambia las rutas
   en el código; el segundo debe terminar sin errores. Los PNG de la carpeta de salida (Parte A)
   se quedan como están.
4. Corre las pruebas:

   ```bash
   ADMIN_PASSWORD=testadmin123 python -m pytest tests/unit tests/api -q -p no:cacheprovider
   ```

   Deben pasar todas. Si falla `test_no_served_picture_is_over_budget`, una imagen pesa más de
   1 MB como WebP: no subas la compresión ni toques la prueba; anótalo en el commit y sigue. Si
   falla una prueba que afirma que estos niveles no tienen imágenes, cámbiale solo esa
   expectativa y dilo en el commit. Cualquier otro fallo: no lo tapes, explícalo en el commit.

**No** toques `frontend/src/`, otros niveles, el mapa ni los fondos. No agregues dependencias.

## Lote 5 · Correcciones (pedidas por la dueña el 2026-12-22)

Después del lote 4. Tres rompehielos de los lotes 1 y 2 salieron con objetos que no existían en ese
lugar (un globo terráqueo, una esfera armilar y un libro europeo con broche). Rehaz
`x00-ice1-ruedas`, `x00-ice2-codice` y `q00-ice2-colgante-deshilachada` con la escena corregida y
la línea extra de la sección **Lote 5 · Corrections** al final del archivo de prompts.

1. Reemplaza en la carpeta de salida el PNG y el `.txt` de cada una, con el mismo nombre. Al final
   del `.txt` agrega la línea `Corrección: lote 5`.
2. Cópialas a `frontend/public/leccion/<carpeta>/` con el mismo nombre en `.png` y corre
   `python scripts/optimize_images.py --apply`: reemplaza el `.webp` que ya existe. No toques el
   código de los nodos: ya nombra el `.webp`.
3. Corre `python scripts/optimize_images.py --check`, el verificador con `--final` y las pruebas
   como en los demás lotes. Un commit `Encargo 26 lote 5: correcciones` y push.

## Verificador

Su verificador está en esta carpeta: `Implementacion/encargos/check_encargo_26.py`. **No lo edites
ni lo copies a la carpeta de salida.** Revisa los dibujos y el código. Córrelo desde la raíz del
repositorio al terminar cada lote, y al final:

```bash
python -I Implementacion/encargos/check_encargo_26.py --lote 1
python -I Implementacion/encargos/check_encargo_26.py --final
```

Pon su última línea (la del `OK`) en el mensaje de cada commit, junto con el resumen de las pruebas
(`N passed`).

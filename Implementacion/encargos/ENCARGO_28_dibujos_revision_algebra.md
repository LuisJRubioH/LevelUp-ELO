# Encargo 28 — Siete dibujos que quedaron viejos con la revisión de Preálgebra y Álgebra

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma de
los encargos 11 a 26). Planeador: Claude, para la dueña. Entrega: rama propia
`codex/encargo28-correcciones`, **un solo commit**, push, nunca a `main`, sin pull request: el
planeador revisa y abre el PR para Luis.

**Después del commit, haz `git push -u origin codex/encargo28-correcciones` y comprueba que la
rama aparezca en GitHub** (`git ls-remote origin codex/encargo28-correcciones` debe mostrar una
línea).

## Para qué

La dueña aprobó el 2026-12-23 la revisión de las 80 lecciones de Preálgebra y Álgebra (PR #325).
Algunos textos cambiaron y siete dibujos muestran ahora algo que el texto ya no dice: naranjas
donde hay ánforas de aceite, postes donde hay pilas de ánforas, un mosaico donde hay una cenefa,
un techo de vidrio donde hay piedra translúcida, un hueco en la mesa donde sobran láminas, un
bloque hueco donde hay un bloque con tres caras mordidas y vino donde hay aceite. Este encargo los
corrige. El texto nuevo está en la PR #325; no hace falta que la leas: cada prompt cita la frase
que importa.

## Qué hay que hacer

Todo está en `Implementacion/image-prompts/14-correcciones-revision-algebra.md`: las reglas
comunes que se copian letra por letra, la lista para revisar cada imagen y los siete prompts.
Cada uno es una **edición localizada** de la imagen que la app muestra hoy.

1. Para cada una de las siete, adjunta como imagen 1 el `.webp` que sirve hoy la app (la ruta
   está en el prompt) y, si KatIA aparece, como imagen 2
   `Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png`. Arma el prompt con
   las **Common rules** y el prompt de la imagen, letra por letra, en un solo texto.
2. Revisa cada resultado con el **Checklist before accepting an image**. Si falla, se genera otra
   vez (hasta 3 intentos por imagen). Si en 3 intentos ninguna pasa, guarda la mejor y explica en
   `duda` qué falla.
3. Salida en `Implementacion/image-prompts/2026-12-23-correcciones-revision/`: un PNG por imagen
   con el nombre del prompt (por ejemplo `c00-ice1-naranjas-reparto-v4.png`), **del mismo tamaño
   y la misma proporción que la imagen que reemplaza**, y junto a cada PNG un `.txt` con el mismo
   nombre y **el prompt exacto**. Su primera línea es `Imagen 1: <ruta del .webp>` y, si adjuntaste
   la referencia de KatIA, `, Imagen 2: Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png`.
   Si hubo reintentos, al final van `Intentos: N` y, si aplica, `duda: <qué falla>`.
4. Copia cada PNG a la carpeta de su imagen en `frontend/public/leccion/`, con el mismo nombre en
   `.png`, y conviértelos desde la raíz:

   ```bash
   python scripts/optimize_images.py --apply
   python scripts/optimize_images.py --check
   ```

   El primero reemplaza el `.webp` que ya existe y borra el PNG de `frontend/public/`; el segundo
   debe terminar sin errores. **No toques el código de los nodos**: ya nombra el `.webp`. Si `--apply` avisa
   `nothing in the code names …` para alguna de estas siete, es normal: sigue. Los PNG
   de la carpeta de salida se quedan como están.
5. Corre las pruebas:

   ```bash
   ADMIN_PASSWORD=testadmin123 python -m pytest tests/unit tests/api -q -p no:cacheprovider
   ```

   Deben pasar todas. Si falla `test_no_served_picture_is_over_budget`, una imagen pesa más de
   1 MB como WebP: no subas la compresión ni toques la prueba; anótalo en el commit. Cualquier
   otro fallo: no lo tapes, explícalo en el commit.

**No** toques otros dibujos, `src/`, `frontend/src/` ni el texto de las lecciones. No agregues
dependencias.

## Verificador

`Implementacion/encargos/check_encargo_28.py`. **No lo edites ni lo copies a la carpeta de
salida.** Córrelo desde la raíz al terminar:

```bash
python -I Implementacion/encargos/check_encargo_28.py
```

Pon su última línea (la del `OK`) y el resumen de las pruebas (`N passed`) en el mensaje del
commit: `Encargo 28: dibujos corregidos tras la revisión de Álgebra`.

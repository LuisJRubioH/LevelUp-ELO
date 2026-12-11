# Encargo 11 — Una imagen de prueba de KatIA por mundo nuevo (10.°, 11.° y Estadística)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma con
la que se hicieron Kemet y Bagdad). Planeador: el hilo «Planear las imágenes de KatIA».
Entrega: ver [`README.md`](README.md) de esta carpeta.

## Para qué

Los cursos de Trigonometría (10.°), Precálculo y cálculo (11.°) y Estadística (10.° y 11.°)
no tienen ninguna imagen propia de KatIA. La dueña aprobó el 2026-12-11 una primera fase de 23
imágenes, cada mundo con su época. Antes de hacer las 23 hace falta **una imagen de prueba
por mundo**. Con ellas la dueña aprueba el vestuario y el parecido de KatIA, igual que se hizo
con el borrador de Kemet (`image-prompts/2026-09-16-kemet-identidad/README.md`). Este encargo
son solo esas **tres portadas**: nada más.

| Mundo | Prompt (la sección marcada «test image») | Archivo de salida |
|---|---|---|
| 10.°: de los pilotos a Kepler (1500–1610) | [`08-trig10-pilotos-kepler.md`](../image-prompts/08-trig10-pilotos-kepler.md) § T10-00 | `t10-00-portada-katia.png` |
| 11.°: Newton y Leibniz (1665–1700) | [`09-pc11-newton-leibniz.md`](../image-prompts/09-pc11-newton-leibniz.md) § C11-00 | `c11-00-portada-katia.png` |
| Estadística: de las tablas de mortalidad a Galton | [`10-estadistica.md`](../image-prompts/10-estadistica.md) § E-00 | `e-00-portada-katia.png` |

## Cómo se arma cada prompt

Cada prompt se pega en este orden, en un solo texto:

1. El bloque **Base style** de `08` (copiado letra por letra; `09` y `10` dicen que es el mismo).
2. El bloque **KatIA canonical block** de `08`.
3. El párrafo **Wardrobe** del archivo de ese mundo.
4. Las reglas de ese mundo: personajes secundarios, texto y negativos.
5. La escena (el párrafo citado con `>` de la portada).

**Siempre se adjunta** `Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png`
como referencia de identidad, también en los reintentos. Nunca se usa como única referencia una
imagen generada antes. Las reglas están en [`IDENTIDAD-KATIA.md`](../image-prompts/IDENTIDAD-KATIA.md).

## Antes de guardar, revísala tú

Si falla alguno de estos puntos, se genera otra vez (hasta 3 intentos por mundo). Si en 3
intentos ninguna pasa, guarda la mejor y explica en `duda` qué falla.

- El ocular turquesa queda a la **izquierda del espectador** y el ojo verde a la derecha.
- El brazo mecánico es el de la **derecha del espectador** en vista frontal, y es mecánico hasta
  los dedos. No hay antebrazo metálico que termine en mano de pelo.
- KatIA es adulta y es gata: no es una niña, no es un robot completo y no es un humano.
- No aparece ningún humano ni ninguna persona histórica.
- No hay texto legible, números ni letras.
- El vestuario es el del mundo, el morado sigue como acento y el brazo mecánico se ve.
- KatIA queda en un tercio del cuadro: si la imagen se recorta como franja ancha, ella no se pierde.

## Salida

En la carpeta `Implementacion/image-prompts/2026-12-11-prueba-mundos/`:

- los tres PNG, con los nombres de la tabla;
- junto a cada PNG, un `.txt` con el mismo nombre (`t10-00-portada-katia.txt`, …) que contiene
  **el prompt exacto** que dio esa imagen. Su primera línea dice
  `Referencia adjunta: referencias/katia-primer-plano-enteros.png`. Si hubo reintentos, al
  final van una línea `Intentos: N` y, si aplica, `duda: <qué falla>`.

Formato del PNG: apaisado. Vale el tamaño que da la herramienta (1536×1024 está bien): mínimo
1400 px de ancho, una proporción entre 1,3 y 1,8, y como máximo 8 MB. **No** se ponen en
`frontend/public/`: son material de revisión, no arte servido. Las conecta el planeador cuando
la dueña las apruebe.

## Lo que no se toca

Lo de siempre (README). Además, los archivos de `image-prompts/` que no sean tu carpeta de
salida. Si un prompt te parece mal, dilo en el `.txt` con `duda:`.

## Verificador

```bash
python -I Implementacion/encargos/check_encargo_11.py
```

Sin `--final` revisa lo que haya. Con `--final` exige las tres imágenes.

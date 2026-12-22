# Encargo 25 — Dos reacciones nuevas de KatIA: pensando y «Repasa la ficha» (2 imágenes)

Para: el agente constructor, **en Codex**, con su herramienta de imágenes integrada (la misma de
los encargos 11 a 24). Planeador: Claude, para la dueña. Entrega: como dice
`Implementacion/encargos/README.md`: rama propia `codex/encargo25-katia`, **un solo commit**,
push, nunca a `main`, sin pull request.

**Después del commit, haz `git push -u origin codex/encargo25-katia` y comprueba que la rama
aparezca en GitHub** (`git ls-remote origin codex/encargo25-katia` debe mostrar una línea). Sin
push el planeador no ve la entrega.

## Para qué

KatIA tiene hoy tres imágenes en la app (`frontend/public/katia/`): el retrato y dos animaciones,
acierto y error. El estado «pensando» reusa la animación de acierto, y el aviso «Repasa la ficha»
que sale después de una respuesta fallada en la práctica no tiene imagen. La dueña pidió estas dos
reacciones el 2026-12-11 (`Implementacion/image-prompts/11-reacciones.md`) y nunca se hicieron.
Se usan en todos los cursos.

## Cómo se arma cada prompt

En un solo texto y en este orden:

1. El bloque **Style for every reaction** de abajo, letra por letra.
2. El bloque **KatIA canonical block** de abajo, letra por letra.
3. La escena de su fila en la tabla, letra por letra.

**Adjunta siempre** `Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png` como
referencia de IDENTIDAD (ver `Implementacion/image-prompts/IDENTIDAD-KATIA.md`). No encadenes solo
imágenes generadas como referencia: la segunda imagen también lleva esta referencia, no la primera.

### Style for every reaction (copy verbatim)

`refined educational pixel art, high-quality 16/32-bit style, with visible pixel clusters, clean
pixelated edges, block shading and subtle dithering; NO hyperrealistic digital painting or smooth
illustration. SQUARE 1:1 portrait of KatIA from the chest up, centred, on a plain very dark
background (near-black, #0A0A0F to #12121A) with no scene, no floor, no props behind her, no
vignette and no frame, so the picture sits on a dark app surface. Small teal accent on her
ocular. Neutral wardrobe for every course: a simple white tunic with a muted plum mantle over the
shoulders; the left sleeve leaves the mechanical arm fully visible. No text, letter, number or
sign anywhere. No other character, no cat other than KatIA. No UI, no logo, no watermark.`

### KatIA canonical block (copy verbatim)

`KatIA is an adult cyborg cat, serene and Socratic, not a childlike mascot: white face with a
rounded adult muzzle, calm and observant expression, visible green almond-shaped eye on the
viewer's RIGHT, teal mechanical ocular with grey plates on the viewer's LEFT, asymmetric
orange/black marking on the forehead and ear, ear piercings. Her anatomical LEFT arm (viewer's
right in a frontal view) is mechanical all the way through the wrist, hand and articulated
fingers; her anatomical RIGHT arm is white fur. Never end a mechanical forearm in a fur hand;
never mirror the face to fix the arms.`

### Las escenas

| Archivo | Escena (copy verbatim) |
|---|---|
| `katia-pensando` | `KatIA from the chest up, three-quarter view, on a plain near-black background. She rests the chin on the knuckles of her fur hand, eyes half turned up and to the side; her teal ocular glows a little brighter, with a thin ring of light as if processing. Her mechanical hand is raised slightly, fingers apart. Calm, not puzzled or worried. No props, no thought bubble, no text.` |
| `katia-repasa-ficha` | `KatIA from the chest up, facing the viewer, on a plain near-black background. With her mechanical hand she holds up a small paper study card toward the viewer, its face covered with unreadable marks and one small sketch of a curve; she points at the card with a fur finger and gives a gentle, encouraging look, an invitation, not a scolding. No text.` |

## Antes de guardar, revísala tú

Si falla alguno de estos puntos, se genera otra vez (hasta 3 intentos por imagen). Si en 3 intentos
ninguna pasa, guarda la mejor y explica en `duda` qué falla.

- Se parece a la referencia de identidad: ojo verde a la DERECHA de quien mira, ocular teal a la
  IZQUIERDA, mancha naranja y negra en la frente y la oreja.
- El brazo mecánico es mecánico hasta los dedos y el otro es de pelo blanco; ninguna mano mezcla los dos.
- El fondo es liso y muy oscuro, sin escena.
- No hay letras, números ni signos legibles (la ficha de `katia-repasa-ficha` solo trae trazos
  ilegibles y un dibujito de una curva).
- Se reconoce el gesto aunque la imagen se vea pequeña, a unos 96 px de lado.

## Salida

En la carpeta `Implementacion/image-prompts/2026-12-22-katia-reacciones/`:

- un PNG por imagen, con el nombre de la tabla (`katia-pensando.png`, `katia-repasa-ficha.png`),
  de **exactamente 800 × 800 px**. Si la herramienta da otro tamaño cuadrado, reduce tú (por
  ejemplo con Pillow, remuestreo NEAREST para no emborronar los píxeles) hasta 800 × 800; si da
  otra proporción, recorta al centro sin cortar la cabeza;
- junto a cada PNG, un `.txt` con el mismo nombre que contiene **el prompt exacto**. Su primera
  línea es `Referencia: Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png`.
  Si hubo reintentos, al final van una línea `Intentos: N` y, si aplica, `duda: <qué falla>`.

Como máximo 4 MB por PNG. **No** toques `frontend/public/`, `src/` ni los componentes de KatIA: el
planeador pone las imágenes en la app.

## Verificador

Su verificador está en esta carpeta: `Implementacion/encargos/check_encargo_25.py`. **No lo edites
ni lo copies a la carpeta de salida.** Córrelo desde la raíz del repositorio al final:

```bash
python -I Implementacion/encargos/check_encargo_25.py --final
```

Pon su última línea (la del `OK`) en el mensaje del commit.

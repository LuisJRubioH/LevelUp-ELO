"""Verificador del encargo 21: correcciones del encargo 20 (15 imágenes).

Se corre desde la raíz del repositorio. Revisa en `Implementacion/image-prompts/2026-12-21-correcciones/`
que cada PNG tenga el formato pedido (1:1 de al menos 1024 px, 16:9 de al menos 1400 px de ancho o
3:2 de al menos 960 px de ancho, como máximo 8 MB) y su `.txt` con el prompt exacto. Solo forma: lo
que se ve lo revisa el planeador. Sin opciones acepta que falten; con `--final` exige las 15.
"""

import struct
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "Implementacion" / "image-prompts" / "2026-12-21-correcciones"
# nombre: (parte, proporción, ancho mínimo)
NAMES = {
    "e11-n1-hospital-katia": ("edit", 1.7778, 1400),
    "e11-e1-macetas": ("edit", 1.5000, 960),
    "e11-e2-cucharon": ("edit", 1.5000, 960),
    "e11-e3-manzana": ("edit", 1.5000, 960),
    "e11-e1-trampa-camas": ("edit", 1.0000, 1024),
    "e11-e2-trampa-alfiler": ("edit", 1.0000, 1024),
    "e11-e3-trampa-cintas": ("edit", 1.0000, 1024),
    "t10-o2-trampa-escuadra": ("trap", 1.0000, 1024),
    "t10-i3-trampa-reparto": ("trap", 1.0000, 1024),
    "t10-g7-trampa-cono": ("trap", 1.0000, 1024),
    "c11-r2-trampa-cintas": ("trap", 1.0000, 1024),
    "c11-l3-trampa-puerta": ("trap", 1.0000, 1024),
    "e10-d3-trampa-reglas": ("trap", 1.0000, 1024),
    "e10-p2-trampa-racha": ("trap", 1.0000, 1024),
    "e11-r3-trampa-nube": ("trap", 1.0000, 1024),
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 8 * 1024 * 1024
TRAP_NEEDED = ("pixel art", "katia does not appear", "no legible text", "square 1:1", "the place:")
EDIT_NEEDED = ("edit this exact image", "no red cross")


def png_size(path):
    with path.open("rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def check_one(name, spec, errors):
    part, ratio, min_width = spec
    png, txt = OUT / f"{name}.png", OUT / f"{name}.txt"
    if not png.exists():
        if txt.exists():
            errors.append(f"{txt.name}: hay prompt pero falta {png.name}")
        return False
    size = png_size(png)
    if size is None:
        errors.append(f"{png.name}: no es un PNG")
    else:
        width, height = size
        if width < min_width:
            errors.append(f"{png.name}: {width} px de ancho; el mínimo es {min_width}")
        if height and abs(width / height - ratio) > 0.05 * ratio:
            errors.append(f"{png.name}: proporción {width / height:.2f}; debe ser {ratio:.2f}")
    if png.stat().st_size > MAX_BYTES:
        errors.append(f"{png.name}: pesa más de 8 MB")
    if not txt.exists():
        errors.append(f"{png.name}: falta {txt.name} con el prompt exacto")
        return True
    lines = txt.read_text("utf-8").strip().splitlines()
    first = lines[0].strip() if lines else ""
    if part == "edit" and not first.startswith("Imagen editada: "):
        errors.append(f"{txt.name}: la primera línea debe ser «Imagen editada: <ruta>»")
    if part == "trap" and first != "Sin referencia adjunta":
        errors.append(f"{txt.name}: la primera línea debe ser «Sin referencia adjunta»")
    body = " ".join(lines[1:]).lower()
    for needed in (EDIT_NEEDED if part == "edit" else TRAP_NEEDED):
        if needed not in body:
            errors.append(f"{txt.name}: el prompt no trae «{needed}»: ¿se pegó el bloque?")
    return True


def main(argv):
    errors, done = [], []
    if not (ROOT / "Implementacion" / "encargos").is_dir():
        print("Córrelo desde la raíz del repositorio LevelUp-ELO.")
        return 1
    if not OUT.is_dir():
        errors.append(f"falta la carpeta {OUT.relative_to(ROOT)}")
    else:
        known = {f"{n}.{ext}" for n in NAMES for ext in ("png", "txt")}
        for extra in sorted(p.name for p in OUT.iterdir() if p.name not in known):
            errors.append(f"{extra}: archivo que el encargo no pide")
        done = [n for n, spec in NAMES.items() if check_one(n, spec, errors)]
        if "--final" in argv:
            errors += [f"falta {n}.png" for n in NAMES if n not in done]
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK: {len(done)} de {len(NAMES)} imágenes del encargo 21")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

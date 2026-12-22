"""Verificador del encargo 25: dos reacciones nuevas de KatIA (2 imágenes).

Se corre desde la raíz del repositorio. Revisa en `Implementacion/image-prompts/2026-12-22-katia-reacciones/`
que cada PNG mida exactamente 800 × 800 px, pese como máximo 4 MB y tenga su `.txt` con el prompt
exacto. Solo forma: lo que se ve lo revisa el planeador. Sin opciones acepta que falten; con
`--final` exige las 2.
"""

import struct
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "Implementacion" / "image-prompts" / "2026-12-22-katia-reacciones"
LOTES = {
    1: ("katia-pensando", "katia-repasa-ficha"),
}
NAMES = [n for lote in LOTES.values() for n in lote]
SIZE = (800, 800)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 4 * 1024 * 1024
NEEDED = ("pixel art", "square 1:1", "plain very dark background", "cyborg cat", "never mirror the face")
IDENTITY = "katia-primer-plano-enteros.png"


def png_size(path):
    with path.open("rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def check_one(name, errors):
    png, txt = OUT / f"{name}.png", OUT / f"{name}.txt"
    if not png.exists():
        if txt.exists():
            errors.append(f"{txt.name}: hay prompt pero falta {png.name}")
        return False
    size = png_size(png)
    if size is None:
        errors.append(f"{png.name}: no es un PNG")
    elif size != SIZE:
        errors.append(f"{png.name}: mide {size[0]} × {size[1]} px; debe medir 800 × 800")
    if png.stat().st_size > MAX_BYTES:
        errors.append(f"{png.name}: pesa más de 4 MB")
    if not txt.exists():
        errors.append(f"{png.name}: falta {txt.name} con el prompt exacto")
        return True
    lines = txt.read_text("utf-8").strip().splitlines()
    first = lines[0].strip() if lines else ""
    if not first.startswith("Referencia: ") or IDENTITY not in first:
        errors.append(f"{txt.name}: la primera línea debe ser «Referencia: <ruta de {IDENTITY}>»")
    body = " ".join(lines[1:]).lower()
    for needed in NEEDED:
        if needed not in body:
            errors.append(f"{txt.name}: el prompt no trae «{needed}»: ¿se pegó el bloque?")
    return True


def main(argv):
    errors, done = [], []
    if not (ROOT / "Implementacion" / "encargos").is_dir():
        print("Córrelo desde la raíz del repositorio LevelUp-ELO.")
        return 1
    required = []
    if "--final" in argv:
        required = NAMES
    elif "--lote" in argv:
        i = argv.index("--lote")
        try:
            required = list(LOTES[int(argv[i + 1])])
        except (IndexError, ValueError, KeyError):
            print("Uso: --final")
            return 1
    if not OUT.is_dir():
        errors.append(f"falta la carpeta {OUT.relative_to(ROOT)}")
    else:
        known = {f"{n}.{ext}" for n in NAMES for ext in ("png", "txt")}
        for extra in sorted(p.name for p in OUT.iterdir() if p.name not in known):
            errors.append(f"{extra}: archivo que el encargo no pide")
        done = [n for n in NAMES if check_one(n, errors)]
        errors += [f"falta {n}.png" for n in required if n not in done]
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK: {len(done)} de {len(NAMES)} imágenes del encargo 25")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Verificador del encargo 22: banners ilustrados de los cursos (13 imágenes, dos lotes).

Se corre desde la raíz del repositorio. Revisa en `Implementacion/image-prompts/2026-12-22-banners-cursos/`
que cada PNG mida exactamente 1536 × 672 px, pese como máximo 8 MB y tenga su `.txt` con el prompt
exacto. Solo forma: lo que se ve lo revisa el planeador. Sin opciones acepta que falten; con
`--lote N` exige las de ese lote; con `--final` exige las 13.
"""

import struct
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "Implementacion" / "image-prompts" / "2026-12-22-banners-cursos"
LOTES = {
    1: ("aritmetica", "algebra", "geometria", "trigonometria", "precalculo", "estadistica_10",
        "estadistica_11"),
    2: ("saber11", "evaluar_para_avanzar_8", "olimpiada", "logica", "conteo_combinatoria",
        "probabilidad"),
}
NAMES = [n for lote in LOTES.values() for n in lote]
SIZE = (1536, 672)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 8 * 1024 * 1024
NEEDED = ("pixel art", "katia does not appear", "no legible text", "16:7", "style and palette reference only")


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
        errors.append(f"{png.name}: mide {size[0]} × {size[1]} px; debe medir 1536 × 672")
    if png.stat().st_size > MAX_BYTES:
        errors.append(f"{png.name}: pesa más de 8 MB")
    if not txt.exists():
        errors.append(f"{png.name}: falta {txt.name} con el prompt exacto")
        return True
    lines = txt.read_text("utf-8").strip().splitlines()
    first = lines[0].strip() if lines else ""
    if not first.startswith("Referencia: "):
        errors.append(f"{txt.name}: la primera línea debe ser «Referencia: <ruta>»")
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
            print("Uso: --lote 1 o --lote 2")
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
    print(f"OK: {len(done)} de {len(NAMES)} banners del encargo 22")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

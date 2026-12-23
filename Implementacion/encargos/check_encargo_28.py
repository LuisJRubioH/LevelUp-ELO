"""Verificador del encargo 28: siete dibujos corregidos tras la revisión de Preálgebra y Álgebra.

Se corre desde la raíz del repositorio. Revisa que:

1. cada dibujo esté en `Implementacion/image-prompts/2026-12-23-correcciones-revision/` como PNG
   del mismo tamaño que la imagen que reemplaza (como máximo 8 MB), con su `.txt` (primera línea
   `Imagen 1: <ruta del .webp>` y, donde aparece KatIA, `Imagen 2: ...katia-primer-plano-enteros.png`);
2. la app sirva un `.webp` nuevo con el mismo nombre (distinto del de antes del encargo) y no
   quede ningún `.png` de estos dibujos en `frontend/public/`;
3. `scripts/optimize_images.py --check` pase.

Solo forma: lo que se ve lo revisa el planeador.
"""

import hashlib
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "Implementacion" / "image-prompts" / "2026-12-23-correcciones-revision"
PUBLIC = ROOT / "frontend" / "public" / "leccion"
KATIA = "Implementacion/image-prompts/referencias/katia-primer-plano-enteros.png"
MAX_BYTES = 8 * 1024 * 1024
# nombre: (carpeta, ancho, alto, KatIA aparece, sha256 del .webp de antes del encargo)
DIBUJOS = {
    "c00-ice1-naranjas-reparto-v4": ("04-prealg-n4-puerto", 1254, 1254, False,
                                     "5f01eafc37bae62aea586e109236e275c45b6957d906f468b8bf9cad1cddf7d0"),
    "c00-ice2-postes-primos-v4": ("04-prealg-n4-puerto", 1254, 1254, False,
                                  "4b6c6932847bb268239383dd0b1fcceb6a6b6b1070c5cd8310d1997f58384cf5"),
    "e03-trampa-teselas": ("02-prealg-n2-mercado", 1254, 1254, False,
                           "9805bdb9ca89f10bf884dcc5a754a7808cf62b1900dde043e62435ec62009f15"),
    "e05-potenciacion-katia-v4": ("02-prealg-n2-mercado", 1672, 940, True,
                                  "4fdb7aaa86f8ba80e4be2d7ae82c8c055c431ce7e221834a0e2a538d63caeef4"),
    "r03-porcentajes-katia": ("05-alg-n1-kemet", 1448, 1086, True,
                              "37e15d3c4b71ed1b2d44fda8ee2f4cfc97d9fdb0b4426e972afee0f03f5ab932"),
    "p03-cubo-katia": ("06-alg-n2-troqueles", 1448, 1086, True,
                       "e50d23ea0098432815c8dc4d1e50586f87a43f0060864e03a7b2083eecfa23b7"),
    "g04-cubos-katia": ("07-alg-n3-caravana", 1448, 1086, True,
                        "75d488028ee916bf38c4c850b4fbe45d60481dccf0fabe83d94149da73c6fcfb"),
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_size(path):
    with path.open("rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def check(name, folder, width, height, katia, old_hash, errors):
    png = OUT / f"{name}.png"
    if not png.exists():
        errors.append(f"falta {png.relative_to(ROOT)}")
    else:
        size = png_size(png)
        if size is None:
            errors.append(f"{png.name}: no es un PNG")
        elif size != (width, height):
            errors.append(f"{png.name}: mide {size[0]} × {size[1]}; debe medir {width} × {height}, como la que reemplaza")
        if png.stat().st_size > MAX_BYTES:
            errors.append(f"{png.name}: pesa más de 8 MB")
    txt = OUT / f"{name}.txt"
    webp_rel = f"frontend/public/leccion/{folder}/{name}.webp"
    if not txt.exists():
        errors.append(f"falta {txt.relative_to(ROOT)} con el prompt exacto")
    else:
        lines = txt.read_text("utf-8").splitlines()
        first = lines[0] if lines else ""
        if not first.startswith(f"Imagen 1: {webp_rel}"):
            errors.append(f"{txt.name}: la primera línea debe empezar con «Imagen 1: {webp_rel}»")
        if katia and f"Imagen 2: {KATIA}" not in first:
            errors.append(f"{txt.name}: KatIA aparece; la primera línea debe nombrar «Imagen 2: {KATIA}»")
        if len(lines) < 3:
            errors.append(f"{txt.name}: no trae el prompt")
    webp = PUBLIC / folder / f"{name}.webp"
    if not webp.exists():
        errors.append(f"falta {webp_rel}")
    else:
        data = webp.read_bytes()
        if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
            errors.append(f"{webp_rel}: no es un WebP")
        elif hashlib.sha256(data).hexdigest() == old_hash:
            errors.append(f"{webp_rel}: sigue siendo la imagen de antes; cópiala y corre optimize_images.py --apply")
    if (PUBLIC / folder / f"{name}.png").exists():
        errors.append(f"frontend/public/leccion/{folder}/{name}.png sigue ahí: corre optimize_images.py --apply")


def main():
    if not (ROOT / "Implementacion" / "encargos").is_dir():
        print("Córrelo desde la raíz del repositorio LevelUp-ELO.")
        return 1
    errors = []
    for name, data in DIBUJOS.items():
        check(name, *data, errors)
    done = subprocess.run([sys.executable, "scripts/optimize_images.py", "--check"], cwd=ROOT,
                          capture_output=True, text=True)
    if done.returncode:
        last = (done.stdout + done.stderr).strip().splitlines()[-1:] or [""]
        errors.append(f"optimize_images.py --check falla: {last[0]}")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK: los {len(DIBUJOS)} dibujos del encargo 28, corregidos y servidos como WebP")
    return 0


if __name__ == "__main__":
    sys.exit(main())

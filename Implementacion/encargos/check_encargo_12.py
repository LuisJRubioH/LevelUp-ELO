"""Verificador del encargo 12: fondos nuevos para el mapa del curso.

Revisa en `Implementacion/image-prompts/2026-12-12-fondos-mapa/` que cada PNG sea un PNG
vertical (ancho >= 1000, alto entre 1,3 y 1,7 veces el ancho, <= 8 MB) y tenga al lado su `.txt`
con el prompt exacto. Solo forma: que el centro esté tranquilo y la vista sea desde arriba lo
revisa el planeador. Sin `--final` acepta que falten imágenes; con `--final` exige las ocho.
Imprime OK o los errores. Sin dependencias: lee la cabecera del PNG.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, report  # noqa: E402

OUT = ROOT / "Implementacion" / "image-prompts" / "2026-12-12-fondos-mapa"
NAMES = tuple(
    f"m-{world}-fondo-{mode}" for world in ("t10", "c11", "e", "g") for mode in ("oscuro", "claro")
)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 8 * 1024 * 1024


def png_size(path: Path) -> tuple[int, int] | None:
    """(ancho, alto) leídos del bloque IHDR, o None si no es un PNG."""
    head = path.read_bytes()[:24]
    if len(head) < 24 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def check_one(name: str, errors: list[str]) -> bool:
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
        ratio = height / width if width else 0
        if width < 1000:
            errors.append(f"{png.name}: {width} px de ancho; el mínimo es 1000")
        if not 1.3 <= ratio <= 1.7:
            errors.append(f"{png.name}: el alto es {ratio:.2f} veces el ancho; debe ser vertical, entre 1,3 y 1,7")
    if png.stat().st_size > MAX_BYTES:
        errors.append(f"{png.name}: pesa más de 8 MB")
    if not txt.exists():
        errors.append(f"{png.name}: falta {txt.name} con el prompt exacto")
        return True
    body = txt.read_text("utf-8").lower()
    for needed in ("pixel art", "top-down", "interface"):
        if needed not in body:
            errors.append(f"{txt.name}: el prompt no trae «{needed}»: ¿se pegaron los bloques?")
    return True


def main(argv: list[str]) -> int:
    final = "--final" in argv
    errors: list[str] = []
    if not OUT.is_dir():
        errors.append(f"falta la carpeta {OUT.relative_to(ROOT)}")
        return report(errors, "")
    known = {f"{n}.{ext}" for n in NAMES for ext in ("png", "txt")}
    for extra in sorted(p.name for p in OUT.iterdir() if p.name not in known):
        errors.append(f"{extra}: archivo que el encargo no pide")
    done = [n for n in NAMES if check_one(n, errors)]
    if final:
        for name in NAMES:
            if name not in done:
                errors.append(f"--final: falta {name}.png")
    return report(errors, f"OK: {len(done)} de {len(NAMES)} fondos")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

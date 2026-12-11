"""Verificador del encargo 11: una imagen de prueba de KatIA por mundo nuevo.

Revisa en `Implementacion/image-prompts/2026-12-11-prueba-mundos/` que cada PNG sea un PNG
apaisado (ancho >= 1400, proporción entre 1,3 y 1,8, <= 8 MB) y tenga al lado su `.txt` con el
prompt exacto, cuya primera línea nombra la referencia de identidad adjunta. Solo forma: el
parecido y el vestuario los revisa el planeador. Sin `--final` acepta que falten imágenes; con
`--final` exige las tres. Imprime OK o los errores. Sin dependencias: lee la cabecera del PNG.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, report  # noqa: E402

OUT = ROOT / "Implementacion" / "image-prompts" / "2026-12-11-prueba-mundos"
NAMES = ("t10-00-portada-katia", "c11-00-portada-katia", "e-00-portada-katia")
REFERENCE_LINE = "Referencia adjunta: referencias/katia-primer-plano-enteros.png"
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
        ratio = width / height if height else 0
        if width < 1400:
            errors.append(f"{png.name}: {width} px de ancho; el mínimo es 1400")
        if not 1.3 <= ratio <= 1.8:
            errors.append(f"{png.name}: proporción {ratio:.2f}; debe ser apaisada, entre 1,3 y 1,8")
    if png.stat().st_size > MAX_BYTES:
        errors.append(f"{png.name}: pesa más de 8 MB")
    if not txt.exists():
        errors.append(f"{png.name}: falta {txt.name} con el prompt exacto")
        return True
    lines = txt.read_text("utf-8").strip().splitlines()
    if not lines or lines[0].strip() != REFERENCE_LINE:
        errors.append(f"{txt.name}: la primera línea debe ser «{REFERENCE_LINE}»")
    body = " ".join(lines[1:]).lower()
    for needed in ("pixel art", "mechanical", "katia"):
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
    return report(errors, f"OK: {len(done)} de {len(NAMES)} imágenes de prueba")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

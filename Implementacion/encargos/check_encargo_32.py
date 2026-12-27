"""Verificador del encargo 32: figuras del periodo 4 para Trigonometría 10.° y Precálculo y
cálculo 11.°.

Se corre desde la raíz del repositorio. Por cada lote pedido (`Implementacion/encargos/encargo32/
loteN.json`) revisa que:

1. `scripts/figuras_saber11.py` dibuje en la `carpeta_img` del lote y que `--check` pase (las
   figuras son las que el script dibuja, byte a byte). Con `--sin-bytes` se salta solo la
   comparación byte a byte, que depende de la versión de matplotlib y de las fuentes del equipo;
2. cada figura sea un PNG de 1000 a 1600 px de ancho y como máximo 1,5 MB;
3. cada pregunta de la `asignacion` lleve su figura en su fuente: `image_url` en
   `trigonometria_base.json` o `image` en su archivo de `nuevos/`, y que su texto no haya cambiado
   (su id sigue en el banco de su curso con el mismo comienzo);
4. en el banco, esa pregunta tenga `image_url` con la ruta de su WebP, y que el WebP exista;
5. los bancos de Trigonometría, Precálculo y cálculo, Olimpiada y el semillero estén al día (`--check`) y
   ninguna pregunta fuera de la asignación tenga una figura `p4_`.

Solo forma y coherencia: el contenido lo revisa el planeador. `--lote N` revisa ese lote; `--final`
todos los que existan.
"""

import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
SPEC_DIR = ROOT / "Implementacion" / "encargos" / "encargo32"
SCRIPT = ROOT / "scripts" / "figuras_saber11.py"
BASE = "items/source/mapa_10_11/trigonometria_base.json"
BANKS = {
    "trigonometria": ("items/bank/trigonometria.json", "items/assets/trigonometria", "scripts/build_trigonometria_bank.py"),
    "precalculo": ("items/bank/precalculo_calculo.json", "items/assets/precalculo", "scripts/build_precalculo_bank.py"),
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_500_000


def png_size(path):
    with path.open("rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def lotes():
    return sorted(int(p.stem[4:]) for p in SPEC_DIR.glob("lote*.json") if p.stem[4:].isdigit())


def run(cmd):
    done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return done.returncode, ((done.stdout + done.stderr).strip().splitlines() or [""])[-1]


def read(rel):
    data = json.loads((ROOT / rel).read_text("utf-8"))
    return data if isinstance(data, list) else data["items"]


def course(ident):
    return "precalculo" if ident.startswith("PC11-") else "trigonometria"


def check_lote(n, errors, bytes_too):
    path = SPEC_DIR / f"lote{n}.json"
    spec = json.loads(path.read_text("utf-8"))
    img = ROOT / spec["carpeta_img"]
    if bytes_too:
        code, last = run([sys.executable, str(SCRIPT), str(path.relative_to(ROOT)), "--check"])
        if code:
            errors.append(f"lote {n}: figuras_saber11.py --check falla: {last}")
    for figure in spec["figures"]:
        png = img / figure["file"]
        if not png.exists():
            errors.append(f"lote {n}: falta {spec['carpeta_img']}/{figure['file']}")
            continue
        size = png_size(png)
        if size is None:
            errors.append(f"{figure['file']}: no es un PNG")
        elif not 1000 <= size[0] <= 1600:
            errors.append(f"{figure['file']}: mide {size[0]} px de ancho; debe medir de 1000 a 1600")
        if png.stat().st_size > MAX_BYTES:
            errors.append(f"{figure['file']}: pesa más de 1,5 MB")
    banks = {c: {i["id"]: i for i in read(b[0])} for c, b in BANKS.items()}
    for row in spec["asignacion"]:
        ident, image = row["id"], row["image"]
        bank_rel, assets, _ = BANKS[course(ident)]
        item = banks[course(ident)].get(ident)
        if item is None:
            errors.append(f"{ident}: no está en {bank_rel} (¿cambió el texto de la pregunta?)")
            continue
        if not item["content"].startswith(row["inicio"]):
            errors.append(f"{ident}: el enunciado ya no empieza como en el lote")
        want = f"{assets}/{image.rsplit('.', 1)[0]}.webp"
        if item.get("image_url") != want:
            errors.append(f"{ident}: en el banco su image_url es {item.get('image_url')!r}; debe ser {want!r}")
        elif not (ROOT / want).is_file() or (ROOT / want).read_bytes()[8:12] != b"WEBP":
            errors.append(f"{ident}: falta el WebP {want}")
        if row["fuente"] == BASE:
            src = next((i for i in read(BASE) if i["id"] == ident), None)
            if src is None or src.get("image_url") != row["image_url"]:
                errors.append(f"{ident}: en {BASE} debe tener image_url {row['image_url']!r}")
        else:
            hits = [i for i in read(row["fuente"]) if i.get("image") == image]
            if len(hits) != 1 or not hits[0]["content"].startswith(row["inicio"]):
                errors.append(f"{ident}: en {row['fuente']} una sola pregunta, la suya, debe tener image {image!r}")
    return len(spec["asignacion"])


def check_banks(errors, assigned):
    for c, (bank_rel, _, script) in BANKS.items():
        code, last = run([sys.executable, script, "--check"])
        if code:
            errors.append(f"{script} --check falla: {last}")
        for item in read(bank_rel):
            url = item.get("image_url") or ""
            if "/p4_" in url and item["id"] not in assigned:
                errors.append(f"{item['id']}: tiene una figura del periodo 4 sin estar en la asignación")
    # Olimpiada y el semillero de geometría copian las preguntas de cónicas con su figura.
    for script in ("scripts/build_olympiad_bank.py", "scripts/build_semillero_bank.py"):
        code, last = run([sys.executable, script, "--check"])
        if code:
            errors.append(f"{script} --check falla: {last}")


def main():
    args = sys.argv[1:]
    bytes_too = "--sin-bytes" not in args
    args = [a for a in args if a != "--sin-bytes"]
    if args == ["--final"]:
        wanted = lotes()
    elif len(args) == 2 and args[0] == "--lote" and args[1].isdigit():
        wanted = [int(args[1])]
    else:
        print("uso: check_encargo_32.py --lote N | --final   [--sin-bytes]")
        return 2
    errors, total, assigned = [], 0, set()
    for n in wanted:
        if not (SPEC_DIR / f"lote{n}.json").exists():
            errors.append(f"no existe el lote {n}")
            continue
        total += check_lote(n, errors, bytes_too)
    for n in lotes():
        if wanted and n <= max(wanted):
            spec = json.loads((SPEC_DIR / f"lote{n}.json").read_text("utf-8"))
            assigned |= {r["id"] for r in spec["asignacion"]}
    check_banks(errors, assigned)
    for e in errors:
        print(f"ERROR  {e}")
    if errors:
        return 1
    print(f"OK: encargo 32, lote(s) {', '.join(map(str, wanted))}: {total} preguntas con figura")
    return 0


if __name__ == "__main__":
    sys.exit(main())

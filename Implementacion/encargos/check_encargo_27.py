"""Verificador del encargo 27: figuras y código de las preguntas preuniversitarias de Saber 11.

Se corre desde la raíz del repositorio. Por cada lote pedido (`Implementacion/encargos/encargo27/
loteN.json`) revisa que:

1. el dibujante `scripts/figuras_saber11.py` y su prueba existan, y que `--check` del lote pase
   (las figuras de `items/source/saber11/img/` son las que el script dibuja, byte a byte);
2. cada figura sea un PNG de 1000 a 1600 px de ancho y como máximo 1,5 MB;
3. cada pregunta esté en su `archivo_banco` igual que en el lote (mismo texto, opciones, respuesta,
   tema, subtema y figura), una sola vez;
4. el banco de Saber 11 esté al día (`build_saber11_bank.py --check`) y nombre cada pregunta.

Solo forma y coherencia: el contenido lo revisa el planeador. `--lote N` revisa ese lote; `--final`
todos los que existan.
"""

import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
SPEC_DIR = ROOT / "Implementacion" / "encargos" / "encargo27"
IMG = ROOT / "items" / "source" / "saber11" / "img"
SCRIPT = ROOT / "scripts" / "figuras_saber11.py"
TEST = ROOT / "tests" / "unit" / "scripts" / "test_figuras_saber11.py"
BANK = ROOT / "items" / "bank" / "saber11_matematicas.json"
FIELDS = ("topic", "subtopic", "content", "options", "correct_option", "image")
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
    return done.returncode, (done.stdout + done.stderr).strip().splitlines()[-1:] or [""]


def check_lote(n, errors):
    spec = json.loads((SPEC_DIR / f"lote{n}.json").read_text("utf-8"))
    rel = (SPEC_DIR / f"lote{n}.json").relative_to(ROOT)
    code, last = run([sys.executable, str(SCRIPT), str(rel), "--check"])
    if code:
        errors.append(f"lote {n}: figuras_saber11.py --check falla: {last[0]}")
    for figure in spec["figures"]:
        png = IMG / figure["file"]
        if not png.exists():
            errors.append(f"lote {n}: falta la figura img/{figure['file']}")
            continue
        size = png_size(png)
        if size is None:
            errors.append(f"img/{figure['file']}: no es un PNG")
        elif not 1000 <= size[0] <= 1600:
            errors.append(f"img/{figure['file']}: mide {size[0]} px de ancho; debe medir de 1000 a 1600")
        if png.stat().st_size > MAX_BYTES:
            errors.append(f"img/{figure['file']}: pesa más de 1,5 MB")
    target = ROOT / spec["archivo_banco"]
    if not target.exists():
        errors.append(f"lote {n}: falta {spec['archivo_banco']}")
        return 0
    loaded = json.loads(target.read_text("utf-8"))["items"]
    found = 0
    for k, item in enumerate(spec["items"], 1):
        hits = [it for it in loaded if it.get("content") == item["content"]]
        if len(hits) != 1:
            errors.append(f"lote {n}, pregunta {k}: está {len(hits)} veces en {spec['archivo_banco']}")
            continue
        for field in FIELDS:
            if hits[0].get(field) != item.get(field):
                errors.append(f"lote {n}, pregunta {k}: «{field}» no es igual al del lote")
        found += 1
    return found


def main(argv):
    if not SPEC_DIR.is_dir():
        print("Córrelo desde la raíz del repositorio LevelUp-ELO.")
        return 1
    if "--final" in argv:
        required = lotes()
    elif "--lote" in argv:
        i = argv.index("--lote")
        try:
            required = [int(argv[i + 1])]
        except (IndexError, ValueError):
            required = []
        if not required or required[0] not in lotes():
            print(f"Uso: --lote N (existen: {', '.join(map(str, lotes()))})  o  --final")
            return 1
    else:
        print(f"Uso: --lote N (existen: {', '.join(map(str, lotes()))})  o  --final")
        return 1
    errors = []
    for path in (SCRIPT, TEST):
        if not path.exists():
            errors.append(f"falta {path.relative_to(ROOT)}")
    if errors:
        print("\n".join(errors))
        return 1
    total = sum(check_lote(n, errors) for n in required)
    code, last = run([sys.executable, "scripts/build_saber11_bank.py", "--check"])
    if code:
        errors.append(f"el banco de Saber 11 no está al día: {last[0]}")
    elif BANK.exists():
        bank = json.loads(BANK.read_text("utf-8"))
        bank_items = bank["items"] if isinstance(bank, dict) else bank
        contents = {it.get("content") for it in bank_items}
        for n in required:
            spec = json.loads((SPEC_DIR / f"lote{n}.json").read_text("utf-8"))
            missing = sum(1 for it in spec["items"] if it["content"] not in contents)
            if missing:
                errors.append(f"lote {n}: {missing} preguntas no están en el banco construido")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK: {total} preguntas de los lotes {', '.join(map(str, required))} del encargo 27, con sus figuras")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

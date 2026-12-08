"""Arma el banco del curso «Saber 11 — Matemáticas» (spec 008 entrega S11, FR-060 … FR-064).

Las preguntas se recopilan en `items/source/saber11/<categoria>_<nn>.json` (formato del encargo 02:
`Implementacion/encargos/ENCARGO_02_saber11_matematicas.md`) y sus imágenes en
`items/source/saber11/img/`. Este script las valida, les da su id (`S11-<huella>` del tema, el
enunciado y las opciones), convierte las imágenes a WebP en `items/assets/saber11/` y escribe
`items/bank/saber11_matematicas.json`.

    python scripts/build_saber11_bank.py           # escribe el banco y las imágenes
    python scripts/build_saber11_bank.py --check   # no escribe: falla si el banco no es, byte a
                                                   # byte, lo que este script escribe

El banco no se edita a mano: se edita el lote y se regenera. Después,
`python scripts/update_id_manifest.py`. Una pregunta con `"duda"` no entra al banco hasta que el
planeador la resuelva; el script la lista. Sin lotes ni banco, no hay nada que revisar.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.domain.bank.saber11 import COURSE_ID, compose  # noqa: E402

SOURCE = ROOT / "items" / "source" / "saber11"
BANK = ROOT / "items" / "bank" / f"{COURSE_ID}.json"
MANIFEST = ROOT / "items" / "id_manifest.json"
MAX_SIDE = 1600


def _batches(source: Path) -> list[tuple[str, list]]:
    batches = []
    for path in sorted(source.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        questions = data.get("items") if isinstance(data, dict) else data
        batches.append((path.name, questions if isinstance(questions, list) else [data]))
    return batches


def build(source: Path | None = None, bank: Path | None = None, manifest: Path | None = None):
    """The bank's text (None when there is nothing to write), its problems and the questions
    waiting on a doubt."""
    source, bank, manifest = source or SOURCE, bank or BANK, manifest or MANIFEST
    batches = _batches(source)
    images = {p.name for p in (source / "img").glob("*")} if (source / "img").is_dir() else set()
    published = [
        ident
        for ident, (course, _topic) in json.loads(manifest.read_text(encoding="utf-8")).items()
        if course == COURSE_ID
    ]
    previous = {}
    if bank.is_file():
        previous = {i["id"]: i for i in json.loads(bank.read_text(encoding="utf-8"))}
    if not batches and not published and not previous:
        return None, [], []
    items, problems, waiting = compose(batches, images, published, previous)
    return json.dumps(items, ensure_ascii=False, indent=4) + "\n", problems, waiting


def write_images(items: list[dict]) -> int:
    """Each question's image as WebP, quality 90, at most 1600 px a side (AGENTS D6)."""
    from PIL import Image  # local: --check needs no Pillow

    source, root = SOURCE, ROOT

    written = 0
    for item in items:
        target = item.get("image_url")
        if not target or item.get("retired"):
            continue
        stem = Path(target).stem
        origin = next(p for p in (source / "img").glob(f"{stem}.*"))
        out = root / target
        out.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(origin) as picture:
            picture.thumbnail((MAX_SIDE, MAX_SIDE))
            picture.save(out, "WEBP", quality=90)
        written += 1
    return written


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="solo comparar, no escribir")
    args = parser.parse_args()

    text, problems, waiting = build()
    for line in waiting:
        print(f"EN ESPERA  {line}")
    for problem in problems:
        print(f"ERROR  {problem}")
    if problems:
        return 1
    if text is None:
        print(f"Sin lotes en {SOURCE.relative_to(ROOT)}: nada que armar")
        return 0

    items = json.loads(text)
    if args.check:
        missing = [
            i["image_url"]
            for i in items
            if i.get("image_url") and not i.get("retired") and not (ROOT / i["image_url"]).is_file()
        ]
        for path in missing:
            print(f"ERROR  falta {path}: regenera con `python scripts/build_saber11_bank.py`")
        if BANK.is_file() and BANK.read_text(encoding="utf-8") == text and not missing:
            print(f"{BANK.name}: {len(items)} preguntas, salida del generador")
            return 0
        if not missing:
            print(
                f"ERROR  {BANK.name} no es la salida del generador: regenera con "
                "`python scripts/build_saber11_bank.py`; no edites el banco a mano (spec 008 FR-064)"
            )
        return 1

    BANK.write_text(text, encoding="utf-8")
    images = write_images(items)
    print(f"Escrito {BANK.relative_to(ROOT)}: {len(items)} preguntas, {images} imágenes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

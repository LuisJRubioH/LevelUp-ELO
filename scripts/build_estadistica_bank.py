"""Arma los bancos de «Estadística 10.°» y «Estadística 11.°» (spec 008 entrega ES, FR-103 …).

`items/bank/estadistica_10.json` y `items/bank/estadistica_11.json` salen de dos fuentes, y no se
editan a mano:

- las copias de `items/source/estadistica_10_11/copias.json`: ítems de `saber11_matematicas` y de
  `probabilidad` que el planeador asignó a un subtema del mapa de Estadística, copiados como
  `ES10-`/`ES11-` + id de origen, con el tema del subtema y su demanda como etiqueta;
- las preguntas nuevas de `items/source/estadistica_10_11/nuevos/*.json` (el formato de las
  preguntas nuevas del mapa 10/11), id `ES<g>-<hash de tema, enunciado y opciones>`. Una pregunta
  con `duda` espera fuera del banco.

    python scripts/build_estadistica_bank.py           # escribe los dos bancos y sus imágenes
    python scripts/build_estadistica_bank.py --check   # no escribe: falla si un banco no es, byte a
                                                       # byte, lo que este script escribe

Después de regenerar, `python scripts/update_id_manifest.py` agrega los ids nuevos al manifiesto.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.domain.bank.estadistica import COURSES, SOURCE_COURSES, compose, copies  # noqa: E402

SOURCE = ROOT / "items" / "source" / "estadistica_10_11"
NEW = SOURCE / "nuevos"
COPIES = SOURCE / "copias.json"
BANKS = ROOT / "items" / "bank"
MANIFEST = ROOT / "items" / "id_manifest.json"
MAX_SIDE = 1600


def _batches(new: Path) -> list[tuple[str, list]]:
    batches = []
    for path in sorted(new.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        questions = data.get("items") if isinstance(data, dict) else data
        batches.append((path.name, questions if isinstance(questions, list) else [data]))
    return batches


def _read(path: Path) -> list:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


def build(
    new: Path | None = None,
    copies_file: Path | None = None,
    banks: Path | None = None,
    manifest: Path | None = None,
) -> tuple[dict[str, str], list[str], list[str]]:
    """Each course's bank text, the problems and the new questions waiting on a doubt."""
    new = new or NEW
    copies_file = copies_file or COPIES
    banks = banks or BANKS
    manifest = manifest or MANIFEST
    images = {p.name for p in (new / "img").glob("*")} if (new / "img").is_dir() else set()
    bound = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    rows = json.loads(copies_file.read_text(encoding="utf-8"))["items"]
    sources = {course: _read(banks / f"{course}.json") for course in SOURCE_COURSES}
    copied, problems = copies(sources, rows)
    batches = _batches(new)
    texts: dict[str, str] = {}
    waiting: list[str] = []
    for course in COURSES:
        published = [i for i, (c, _t) in bound.items() if c == course.course]
        previous = {i["id"]: i for i in _read(banks / f"{course.course}.json")}
        items, found, held = compose(
            course, copied[course.course], batches, images, published, previous
        )
        problems += found
        waiting += held
        texts[course.course] = json.dumps(items, ensure_ascii=False, indent=4) + "\n"
    return texts, problems, waiting


def write_images(items: list[dict], new: Path | None = None, root: Path | None = None) -> int:
    """Each new question's image as WebP, quality 90, at most 1600 px a side (AGENTS D6)."""
    from PIL import Image  # local: --check needs no Pillow

    new, root = new or NEW, root or ROOT
    written = 0
    for item in items:
        target = item.get("image_url")
        if not target or item.get("retired") or not target.startswith(COURSES[0].assets + "/"):
            continue
        origin = next(p for p in (new / "img").glob(f"{Path(target).stem}.*"))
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

    texts, problems, waiting = build()
    for line in waiting:
        print(f"EN ESPERA  {line}")
    for problem in problems:
        print(f"ERROR  {problem}")
    if problems:
        return 1

    failed = False
    for course, text in texts.items():
        bank = BANKS / f"{course}.json"
        items = json.loads(text)
        if args.check:
            missing = [
                i["image_url"]
                for i in items
                if i.get("image_url")
                and not i.get("retired")
                and not (ROOT / i["image_url"]).is_file()
            ]
            for path in missing:
                print(
                    f"ERROR  falta {path}: regenera con `python scripts/build_estadistica_bank.py`"
                )
            if bank.is_file() and bank.read_text(encoding="utf-8") == text and not missing:
                print(f"{bank.name}: {len(items)} preguntas, salida del generador")
                continue
            if not missing:
                print(
                    f"ERROR  {bank.name} no es la salida del generador: regenera con "
                    "`python scripts/build_estadistica_bank.py`; no edites el banco a mano "
                    "(spec 008 FR-104)"
                )
            failed = True
            continue
        bank.write_text(text, encoding="utf-8")
        images = write_images(items)
        print(f"Escrito {bank.relative_to(ROOT)}: {len(items)} preguntas, {images} imágenes")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

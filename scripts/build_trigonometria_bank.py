"""Arma el banco del curso de 10.° «Trigonometría y Geometría Analítica» (spec 008 entrega TG,
FR-076 … FR-078).

`items/bank/trigonometria.json` sale de dos fuentes, y no se edita a mano:

- su base, `items/source/mapa_10_11/trigonometria_base.json`: los ítems que el curso tenía antes
  de TG, con sus ids, tal cual, más su demanda (encargo 07,
  `items/source/mapa_10_11/demanda_existentes.json`) como etiqueta. Una corrección a uno de ellos
  se hace ahí;
- las preguntas nuevas de 10.° de `items/source/mapa_10_11/nuevos/*.json` (encargo 03), con id
  `TG10-<hash de tema, enunciado y opciones>`. Una pregunta con `duda` espera fuera del banco; las
  de 11.° son de «Precálculo y cálculo».

    python scripts/build_trigonometria_bank.py           # escribe el banco y sus imágenes
    python scripts/build_trigonometria_bank.py --check   # no escribe: falla si el banco no es,
                                                         # byte a byte, lo que este script escribe

Después de regenerar: `python scripts/build_olympiad_bank.py` (Olimpiada 10.° y 11.° copian este
curso) y `python scripts/update_id_manifest.py`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_precalculo_bank import _batches, _read, write_images  # noqa: E402
from src.domain.bank.nuevos_10_11 import TRIGONOMETRIA_COURSE  # noqa: E402
from src.domain.bank.trigonometria import COURSE_ID, compose  # noqa: E402

NEW = ROOT / "items" / "source" / "mapa_10_11" / "nuevos"
BASE = ROOT / "items" / "source" / "mapa_10_11" / "trigonometria_base.json"
DEMAND = ROOT / "items" / "source" / "mapa_10_11" / "demanda_existentes.json"
BANK = ROOT / "items" / "bank" / f"{COURSE_ID}.json"
MANIFEST = ROOT / "items" / "id_manifest.json"


def build(
    new: Path | None = None,
    base: Path | None = None,
    bank: Path | None = None,
    manifest: Path | None = None,
    demand: Path | None = None,
):
    """The bank's text, its problems and the new questions waiting on a doubt."""
    new, base, bank, manifest = new or NEW, base or BASE, bank or BANK, manifest or MANIFEST
    images = {p.name for p in (new / "img").glob("*")} if (new / "img").is_dir() else set()
    published = [
        ident
        for ident, (course, _topic) in json.loads(manifest.read_text(encoding="utf-8")).items()
        if course == COURSE_ID
    ]
    previous = {i["id"]: i for i in _read(bank)}
    items, problems, waiting = compose(
        _read(base), _batches(new), images, published, previous, _read(demand or DEMAND)
    )
    return json.dumps(items, ensure_ascii=False, indent=4) + "\n", problems, waiting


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

    items = json.loads(text)
    if args.check:
        missing = [
            i["image_url"]
            for i in items
            if i.get("image_url")
            and i["image_url"].startswith(TRIGONOMETRIA_COURSE.assets + "/")
            and not i.get("retired")
            and not (ROOT / i["image_url"]).is_file()
        ]
        for path in missing:
            print(f"ERROR  falta {path}: regenera con `python scripts/build_trigonometria_bank.py`")
        if BANK.is_file() and BANK.read_text(encoding="utf-8") == text and not missing:
            print(f"{BANK.name}: {len(items)} preguntas, salida del generador")
            return 0
        if not missing:
            print(
                f"ERROR  {BANK.name} no es la salida del generador: regenera con "
                "`python scripts/build_trigonometria_bank.py`; no edites el banco a mano "
                "(spec 008 FR-077)"
            )
        return 1

    BANK.write_text(text, encoding="utf-8")
    images = write_images(items, NEW, ROOT, TRIGONOMETRIA_COURSE.assets)
    print(f"Escrito {BANK.relative_to(ROOT)}: {len(items)} preguntas, {images} imágenes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

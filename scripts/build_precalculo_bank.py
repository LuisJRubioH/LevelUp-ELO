"""Arma el banco del curso de 11.° «Precálculo y cálculo» (spec 008 entrega PC, FR-071 … FR-074).

`items/bank/precalculo_calculo.json` sale de dos fuentes, y no se edita a mano:

- los ítems de `calculo_diferencial` que el encargo 01 asignó a 11.°
  (`items/source/mapa_10_11/asignacion_existentes.json`), copiados como `PC11-<id de origen>` con
  el tema y el subtema asignados (y las decisiones del planeador, `src/domain/bank/precalculo.py`),
  con su demanda (encargo 07, `items/source/mapa_10_11/demanda_existentes.json`) como etiqueta;
- las preguntas nuevas de 11.° de `items/source/mapa_10_11/nuevos/*.json` (encargo 03), con id
  `PC11-<hash de tema, enunciado y opciones>`. Una pregunta con `duda` espera fuera del banco; las
  de 10.° no son de este curso.

    python scripts/build_precalculo_bank.py           # escribe el banco y sus imágenes
    python scripts/build_precalculo_bank.py --check   # no escribe: falla si el banco no es, byte a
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

from src.domain.bank.nuevos_10_11 import PRECALCULO_COURSE  # noqa: E402
from src.domain.bank.precalculo import COURSE_ID, SOURCE_COURSE, compose  # noqa: E402

MAP_SOURCE = ROOT / "items" / "source" / "mapa_10_11"
NEW = MAP_SOURCE / "nuevos"
ASSIGNMENT = MAP_SOURCE / "asignacion_existentes.json"
DEMAND = MAP_SOURCE / "demanda_existentes.json"
SOURCE_BANK = ROOT / "items" / "bank" / f"{SOURCE_COURSE}.json"
BANK = ROOT / "items" / "bank" / f"{COURSE_ID}.json"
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
    assignment: Path | None = None,
    source_bank: Path | None = None,
    bank: Path | None = None,
    manifest: Path | None = None,
    demand: Path | None = None,
):
    """The bank's text, its problems and the new questions waiting on a doubt."""
    new = new or NEW
    assignment = assignment or ASSIGNMENT
    source_bank = source_bank or SOURCE_BANK
    bank = bank or BANK
    manifest = manifest or MANIFEST
    images = {p.name for p in (new / "img").glob("*")} if (new / "img").is_dir() else set()
    published = [
        ident
        for ident, (course, _topic) in json.loads(manifest.read_text(encoding="utf-8")).items()
        if course == COURSE_ID
    ]
    previous = {i["id"]: i for i in _read(bank)}
    items, problems, waiting = compose(
        _read(source_bank),
        _read(assignment),
        _batches(new),
        images,
        published,
        previous,
        _read(demand or DEMAND),
    )
    return json.dumps(items, ensure_ascii=False, indent=4) + "\n", problems, waiting


def write_images(
    items: list[dict],
    new: Path | None = None,
    root: Path | None = None,
    assets: str = PRECALCULO_COURSE.assets,
) -> int:
    """Each new question's image under `assets` as WebP, quality 90, at most 1600 px a side
    (AGENTS D6)."""
    from PIL import Image  # local: --check needs no Pillow

    new, root = new or NEW, root or ROOT
    written = 0
    for item in items:
        target = item.get("image_url")
        if not target or item.get("retired") or not target.startswith(assets + "/"):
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
            if i.get("image_url") and not i.get("retired") and not (ROOT / i["image_url"]).is_file()
        ]
        for path in missing:
            print(f"ERROR  falta {path}: regenera con `python scripts/build_precalculo_bank.py`")
        if BANK.is_file() and BANK.read_text(encoding="utf-8") == text and not missing:
            print(f"{BANK.name}: {len(items)} preguntas, salida del generador")
            return 0
        if not missing:
            print(
                f"ERROR  {BANK.name} no es la salida del generador: regenera con "
                "`python scripts/build_precalculo_bank.py`; no edites el banco a mano "
                "(spec 008 FR-072)"
            )
        return 1

    BANK.write_text(text, encoding="utf-8")
    images = write_images(items)
    print(f"Escrito {BANK.relative_to(ROOT)}: {len(items)} preguntas, {images} imágenes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

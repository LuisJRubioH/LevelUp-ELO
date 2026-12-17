"""Agrega las preguntas liberadas de Saber 5.º y 9.º (Icfes) a los cursos Colegio de aritmética, álgebra
y geometría (`src/domain/bank/saber59.py`).

Las preguntas están en `items/source/saber_5_9/<curso>.json` y sus imágenes en
`items/source/saber_5_9/img/`. El script deja intactos los ítems propios de cada banco y escribe, después
de ellos, las preguntas `S59-`; copia las imágenes a `items/assets/saber_5_9/` (WebP, máximo 1600 px).
Las de estadística van por `scripts/build_estadistica_bank.py`.

    python scripts/build_saber59_bank.py           # escribe los bancos y las imágenes
    python scripts/build_saber59_bank.py --check   # no escribe: falla si un banco no es, byte a
                                                   # byte, lo que este script escribe

Después, `python scripts/update_id_manifest.py` y `python scripts/build_olympiad_bank.py` (las
olimpiadas copian de aritmética y álgebra).
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.domain.bank.saber59 import COURSES, ID_PREFIX, compose  # noqa: E402

SOURCE = ROOT / "items" / "source" / "saber_5_9"
BANKS = ROOT / "items" / "bank"
MANIFEST = ROOT / "items" / "id_manifest.json"
MAX_SIDE = 1600


def _questions(course: str) -> list:
    path = SOURCE / f"{course}.json"
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("items", []) if isinstance(data, dict) else data


def build() -> tuple[dict[str, str], list[str]]:
    """Each course's bank text, and the problems."""
    images = {p.name for p in (SOURCE / "img").glob("*")} if (SOURCE / "img").is_dir() else set()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    texts: dict[str, str] = {}
    problems: list[str] = []
    for course in COURSES:
        bank = json.loads((BANKS / f"{course}.json").read_text(encoding="utf-8"))
        published = [
            ident
            for ident, (owner, _topic) in manifest.items()
            if owner == course and ident.startswith(ID_PREFIX)
        ]
        items, found = compose(course, bank, _questions(course), images, published)
        problems += found
        texts[course] = json.dumps(items, ensure_ascii=False, indent=4) + "\n"
    return texts, problems


def write_images(items: list[dict]) -> int:
    """Each question's image as WebP, at most 1600 px a side (AGENTS D6); a WebP source within the
    limit is copied as it is."""
    from PIL import Image  # local: --check needs no Pillow

    written = 0
    for item in items:
        target = item.get("image_url")
        if not target or item.get("retired") or not item["id"].startswith(ID_PREFIX):
            continue
        stem = Path(target).stem
        origin = next((SOURCE / "img").glob(f"{stem}.*"))
        out = ROOT / target
        out.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(origin) as picture:
            if origin.suffix == ".webp" and max(picture.size) <= MAX_SIDE:
                shutil.copyfile(origin, out)
            else:
                picture.thumbnail((MAX_SIDE, MAX_SIDE))
                picture.convert("RGB").save(out, "WEBP", quality=90)
        written += 1
    return written


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="solo comparar, no escribir")
    args = parser.parse_args()

    texts, problems = build()
    for problem in problems:
        print(f"ERROR  {problem}")
    if problems:
        return 1
    failed = False
    for course, text in texts.items():
        bank = BANKS / f"{course}.json"
        items = json.loads(text)
        saber = [i for i in items if i["id"].startswith(ID_PREFIX)]
        if args.check:
            missing = [
                i["image_url"]
                for i in saber
                if i.get("image_url")
                and not i.get("retired")
                and not (ROOT / i["image_url"]).is_file()
            ]
            for path in missing:
                print(f"ERROR  falta {path}: regenera con `python scripts/build_saber59_bank.py`")
            if bank.read_text(encoding="utf-8") != text:
                print(
                    f"ERROR  {bank.name} no es la salida del generador: regenera con "
                    "`python scripts/build_saber59_bank.py`; no edites el banco a mano"
                )
                failed = True
            elif not missing:
                print(f"{bank.name}: {len(items)} preguntas ({len(saber)} de Saber 5.º/9.º)")
            failed = failed or bool(missing)
            continue
        bank.write_text(text, encoding="utf-8")
        print(
            f"Escrito {bank.relative_to(ROOT)}: {len(saber)} de Saber 5.º/9.º, {write_images(items)} imágenes"
        )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

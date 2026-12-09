"""Arma los bancos de los cursos de Olimpiada (spec 008 entrega O, FR-037 … FR-039).

Cada grado de 6.º a 11.º tiene su curso «Olimpiada <g>.°» (`items/bank/semillero/olimpiada_<g>.json`).
Su banco mezcla el Semillero de su grado y los cursos de Colegio de su grupo de grados de los
Estándares (MEN, 2006) — la tabla vive en `src/domain/bank/olympiad.py`. Un id nunca cambia de curso
(FR-011), así que cada pregunta es una copia con id propio, `OLI<g>-<id de origen>`; las preguntas
propias de la olimpiada (las inéditas de sus pruebas, con `"reserved": true`) se escriben en
`items/source/olimpiada/olimpiada_<g>.json` y se agregan tal cual. Las preguntas de práctica de 10.° y
11.° (spec 008 OP, encargo 04) llegan de `items/source/olimpiada_semillero/`, con id
`OLI<g>-PR-<hash>` y sus imágenes en WebP bajo `items/assets/olimpiada/`; una con `duda` espera fuera.

    python scripts/build_olympiad_bank.py           # escribe los seis bancos
    python scripts/build_olympiad_bank.py --check   # no escribe: falla si un banco no es, byte a
                                                    # byte, lo que este script escribe

Los bancos de Olimpiada no se editan a mano: se edita el origen (o la tabla) y se regenera. Después
de regenerar, `python scripts/update_id_manifest.py` agrega los ids nuevos al manifiesto.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.domain.bank.catalogue import SEMILLERO_DIR, SEMILLERO_SUBJECTS  # noqa: E402
from src.domain.bank.olympiad import (  # noqa: E402
    OLYMPIAD_GRADES,
    compose,
    copied_items,
    olympiad_course,
    source_courses,
)
from src.domain.bank.olympiad_practice import ASSETS, practice_items  # noqa: E402  (spec 008 OP)
from src.domain.bank.rules import difficulty_problem  # noqa: E402  (spec 008 FR-010)

BANK = ROOT / "items" / "bank"
OWN = ROOT / "items" / "source" / "olimpiada"
PRACTICE = ROOT / "items" / "source" / "olimpiada_semillero"
MANIFEST = ROOT / "items" / "id_manifest.json"
MAX_SIDE = 1600


def _bank_file(bank: Path, course_id: str) -> Path:
    if course_id.startswith("olimpiada_") or "_semillero_" in course_id:
        return bank / SEMILLERO_DIR / f"{course_id}.json"
    return bank / f"{course_id}.json"


def _read(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


def _own_problems(items: list[dict]) -> list[str]:
    problems = []
    for item in items:
        ident = item.get("id", "<sin id>")
        if item.get("correct_option") not in (item.get("options") or []):
            problems.append(f"{ident}: correct_option no coincide con ninguna opción")
        problem = difficulty_problem(item.get("difficulty"))
        if problem:
            problems.append(f"{ident}: {problem}")
    return problems


def _batches(practice_dir: Path) -> tuple[list[tuple[str, list]], set[str]]:
    """Each practice batch as (file stem, questions), and the image files of `img/`."""
    batches = []
    for path in sorted(practice_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        batches.append((path.stem, data.get("items", []) if isinstance(data, dict) else data))
    images_dir = practice_dir / "img"
    images = {p.name for p in images_dir.iterdir()} if images_dir.is_dir() else set()
    return batches, images


def build(
    bank: Path = BANK,
    own_dir: Path = OWN,
    manifest: Path = MANIFEST,
    practice_dir: Path = PRACTICE,
):
    """`{course_id: text}` of the six banks, the problems found and the practice questions
    waiting on a doubt."""
    published: dict[str, list[str]] = {}
    for ident, (course, _topic) in json.loads(manifest.read_text(encoding="utf-8")).items():
        published.setdefault(course, []).append(ident)
    every_item: dict[str, dict] = {}
    for path in sorted(bank.rglob("*.json")):
        if not path.stem.startswith("olimpiada_"):
            for item in _read(path):
                every_item.setdefault(item["id"], item)
    batches, images = _batches(practice_dir)
    texts: dict[str, str] = {}
    problems: list[str] = []
    waiting: list[str] = []
    for grade in OLYMPIAD_GRADES:
        course = olympiad_course(grade)
        own = _read(own_dir / f"{course}.json")
        for item in own:
            every_item.setdefault(item.get("id"), item)
        sources = [
            copied_items(grade, c, _read(_bank_file(bank, c)))
            for c in source_courses(grade, SEMILLERO_SUBJECTS)
        ]
        practice, bad, held = practice_items(grade, batches, images)
        previous = {item["id"]: item for item in _read(_bank_file(bank, course))}
        items, found = compose(
            grade, sources, own, published.get(course, []), every_item, practice, previous
        )
        problems += [f"[{course}] {p}" for p in bad + found + _own_problems(own)]
        waiting += [f"[{course}] {line}" for line in held]
        texts[course] = json.dumps(items, ensure_ascii=False, indent=4) + "\n"
    return texts, problems, waiting


def write_images(texts: dict[str, str], practice_dir: Path = PRACTICE, root: Path = ROOT) -> int:
    """Each practice question's image under `items/assets/olimpiada/` as WebP, quality 90, at
    most 1600 px a side (AGENTS D6)."""
    from PIL import Image  # local: --check needs no Pillow

    written = 0
    for text in texts.values():
        for item in json.loads(text):
            target = item.get("image_url", "")
            if item.get("retired") or not target.startswith(ASSETS + "/"):
                continue
            origin = next((practice_dir / "img").glob(f"{Path(target).stem}.*"))
            out = root / target
            out.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(origin) as picture:
                picture.thumbnail((MAX_SIDE, MAX_SIDE))
                picture.save(out, "WEBP", quality=90)
            written += 1
    return written


def missing_images(texts: dict[str, str], root: Path = ROOT) -> list[str]:
    """The practice images the banks name that are not written."""
    names = {
        item["image_url"]
        for text in texts.values()
        for item in json.loads(text)
        if item.get("image_url", "").startswith(ASSETS + "/")
    }
    return sorted(name for name in names if not (root / name).is_file())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="solo comparar, no escribir")
    parser.add_argument("--bank", type=Path, default=BANK, help="carpeta del banco")
    args = parser.parse_args()

    texts, problems, waiting = build(args.bank)
    for line in waiting:
        print(f"EN ESPERA  {line}")
    for problem in problems:
        print(f"ERROR  {problem}")
    if problems:
        return 1

    status = 0
    if args.check:
        for name in missing_images(texts):
            print(
                f"ERROR  falta la imagen {name}: regenera con `python scripts/build_olympiad_bank.py`"
            )
            status = 1
    elif args.bank == BANK:
        written = write_images(texts)
        if written:
            print(f"Escritas {written} imágenes en {ASSETS}/")
    for course, text in texts.items():
        path = _bank_file(args.bank, course)
        count = len(json.loads(text))
        if args.check:
            if path.is_file() and path.read_text(encoding="utf-8") == text:
                print(f"{path.name}: {count} preguntas, salida del generador")
            else:
                print(
                    f"ERROR  {path.name} no es la salida del generador: regenera con "
                    "`python scripts/build_olympiad_bank.py`; no edites el banco a mano "
                    "(spec 008 FR-038)"
                )
                status = 1
        else:
            path.write_text(text, encoding="utf-8")
            print(f"Escrito {path.relative_to(ROOT)}: {count} preguntas")
    return status


if __name__ == "__main__":
    raise SystemExit(main())

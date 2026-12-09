"""Arma los bancos de los cursos de Olimpiada (spec 008 entrega O, FR-037 … FR-039).

Cada grado de 6.º a 11.º tiene su curso «Olimpiada <g>.°» (`items/bank/semillero/olimpiada_<g>.json`).
Su banco mezcla el Semillero de su grado y los cursos de Colegio de su grupo de grados de los
Estándares (MEN, 2006) — la tabla vive en `src/domain/bank/olympiad.py`. Un id nunca cambia de curso
(FR-011), así que cada pregunta es una copia con id propio, `OLI<g>-<id de origen>`; las preguntas
propias de la olimpiada (las inéditas de sus pruebas, con `"reserved": true`) se escriben en
`items/source/olimpiada/olimpiada_<g>.json` y se agregan tal cual.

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
from src.domain.bank.rules import difficulty_problem  # noqa: E402  (spec 008 FR-010)

BANK = ROOT / "items" / "bank"
OWN = ROOT / "items" / "source" / "olimpiada"
MANIFEST = ROOT / "items" / "id_manifest.json"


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


def build(bank: Path = BANK, own_dir: Path = OWN, manifest: Path = MANIFEST):
    """`{course_id: text}` of the six banks, and the problems found."""
    published: dict[str, list[str]] = {}
    for ident, (course, _topic) in json.loads(manifest.read_text(encoding="utf-8")).items():
        published.setdefault(course, []).append(ident)
    every_item: dict[str, dict] = {}
    for path in sorted(bank.rglob("*.json")):
        if not path.stem.startswith("olimpiada_"):
            for item in _read(path):
                every_item.setdefault(item["id"], item)
    texts: dict[str, str] = {}
    problems: list[str] = []
    for grade in OLYMPIAD_GRADES:
        course = olympiad_course(grade)
        own = _read(own_dir / f"{course}.json")
        for item in own:
            every_item.setdefault(item.get("id"), item)
        sources = [
            copied_items(grade, c, _read(_bank_file(bank, c)))
            for c in source_courses(grade, SEMILLERO_SUBJECTS)
        ]
        items, found = compose(grade, sources, own, published.get(course, []), every_item)
        problems += [f"[{course}] {p}" for p in found + _own_problems(own)]
        texts[course] = json.dumps(items, ensure_ascii=False, indent=4) + "\n"
    return texts, problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="solo comparar, no escribir")
    parser.add_argument("--bank", type=Path, default=BANK, help="carpeta del banco")
    args = parser.parse_args()

    texts, problems = build(args.bank)
    for problem in problems:
        print(f"ERROR  {problem}")
    if problems:
        return 1

    status = 0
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

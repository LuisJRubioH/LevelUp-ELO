"""Arma las preguntas nuevas de los cursos Semillero de 10.° y 11.° (spec 008 entrega SM,
FR-098 … FR-101).

Cada curso `items/bank/semillero/<materia>_semillero_<g>.json` (g = 10, 11) guarda primero sus
ítems escritos a mano, tal cual (se corrigen ahí), y después las preguntas nuevas de
`items/source/semillero_10_11/<materia>_semillero_<g>_<nn>.json`, con id `SEM<g>-<hash de tema,
enunciado y opciones>`. Los ítems `SEM<g>-` no se editan en el banco: se edita la fuente y se
regenera. Una pregunta con `duda` espera fuera. Al final van las copias de los temas que el curso
toma de un curso de Colegio (`BORROWED`, spec 008 FR-113: oblicuángulos y cónicas de
`trigonometria` en Geometría Semillero 10.° y 11.°), con id `SEM<g>-<id de origen>`; se corrigen en
su curso de origen.

    python scripts/build_semillero_bank.py           # escribe los doce bancos
    python scripts/build_semillero_bank.py --check   # no escribe: falla si un banco no es, byte a
                                                     # byte, lo que este script escribe

Corre después de `build_trigonometria_bank.py`, que escribe lo que se copia. Después de regenerar:
`python scripts/build_olympiad_bank.py` (Olimpiada 10.° y 11.° copian estos
cursos) y `python scripts/update_id_manifest.py`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.domain.bank.semillero_10_11 import (  # noqa: E402
    BORROWED,
    TOPICS,
    borrowed_items,
    compose,
    goal_problems,
    prefix,
    source_course,
)

SOURCE = ROOT / "items" / "source" / "semillero_10_11"
COLEGIO = ROOT / "items" / "bank"
BANKS = ROOT / "items" / "bank" / "semillero"
MANIFEST = ROOT / "items" / "id_manifest.json"


def read_sources(source: Path) -> tuple[dict[str, list[tuple[str, list]]], list[str]]:
    """Each course's batches `(file name, questions)`, in file-name order, and the files whose
    name is outside the rule."""
    batches: dict[str, list[tuple[str, list]]] = {course: [] for course in TOPICS}
    problems = []
    for path in sorted(source.glob("*.json")):
        course = source_course(path.name)
        if course is None:
            problems.append(f"{path.name}: el nombre va como <materia>_semillero_<10|11>_<nn>.json")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        questions = data.get("items") if isinstance(data, dict) else data
        batches[course].append((path.name, questions if isinstance(questions, list) else [data]))
    return batches, problems


def build(source: Path | None = None, banks: Path | None = None, manifest: Path | None = None):
    """Each course's bank text, the problems, the questions waiting and the goals still missed."""
    source, banks, manifest = source or SOURCE, banks or BANKS, manifest or MANIFEST
    batches, problems = read_sources(source)
    ids = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    texts: dict[str, str] = {}
    waiting: list[str] = []
    goals: list[str] = []
    lenders = {c for pairs in BORROWED.values() for c, _t in pairs}
    colegio = {c: json.loads((COLEGIO / f"{c}.json").read_text(encoding="utf-8")) for c in lenders}
    for course in TOPICS:
        path = banks / f"{course}.json"
        bank = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
        published = [
            i for i, (c, _t) in ids.items() if c == course and i.startswith(prefix(course))
        ]
        copies = borrowed_items(course, colegio)
        items, found, wait = compose(course, bank, batches[course], published, copies)
        texts[course] = json.dumps(items, ensure_ascii=False, indent=4) + "\n"
        problems += found
        waiting += wait
        goals += goal_problems(course, [q for _n, qs in batches[course] for q in qs])
    return texts, problems, waiting, goals


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="solo comparar, no escribir")
    args = parser.parse_args()

    texts, problems, waiting, goals = build()
    for line in waiting:
        print(f"EN ESPERA  {line}")
    for line in goals:
        print(f"META  {line}")
    for problem in problems:
        print(f"ERROR  {problem}")
    if problems:
        return 1
    stale = [c for c, t in texts.items() if (BANKS / f"{c}.json").read_text("utf-8") != t]
    if args.check:
        for course in stale:
            print(
                f"ERROR  {course}.json no es la salida del generador: regenera con "
                "`python scripts/build_semillero_bank.py`; los ítems SEM no se editan a mano "
                "(spec 008 FR-099)"
            )
        if not stale:
            total = sum(len(json.loads(t)) for t in texts.values())
            print(f"Semillero 10.° y 11.°: {total} preguntas, salida del generador")
        return 1 if stale else 0
    for course in stale:
        (BANKS / f"{course}.json").write_text(texts[course], encoding="utf-8")
    print(f"Escritos {len(stale)} bancos de {len(texts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

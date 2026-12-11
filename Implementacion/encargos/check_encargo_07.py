"""Verificador del encargo 07: la demanda de los ítems heredados de 10.° y 11.°.

Lee los dos bancos del mapa y toma sus ítems heredados: en Trigonometría, los de
`trigonometria_base.json`; en Precálculo y cálculo, las copias `PC11-<id>` de los ítems que el
encargo 01 (`asignacion_existentes.json`) dio a 11.°. No los reconoce por no tener etiqueta de
demanda: desde el PR #249 la llevan (aviso del constructor, 2026-12-11). Comprueba que `items/source/mapa_10_11/demanda_existentes.json` dé
una demanda a cada uno, una sola vez, en el orden de su banco, y que la etiqueta publicada en el banco,
si la hay, sea esa demanda. Sin `--final` acepta que falten los
del final (una entrega por partes); con `--final` los exige todos. Imprime OK o los errores.
"""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, report  # noqa: E402

BANKS = ("trigonometria", "precalculo_calculo")
OUT = ROOT / "items" / "source" / "mapa_10_11" / "demanda_existentes.json"
DEMANDS = ("rutina", "interpretacion", "modelacion", "argumentacion")
TAGS = {"Rutina", "Interpretación", "Modelación", "Argumentación"}
TAG_OF = dict(zip(DEMANDS, ("Rutina", "Interpretación", "Modelación", "Argumentación")))
KEYS = {"id", "banco", "tema", "demanda", "duda"}


def roster() -> dict[str, set[str]]:
    """Los ids heredados de cada banco, de las fuentes originales (no de las etiquetas)."""
    source = ROOT / "items" / "source" / "mapa_10_11"
    base = json.loads((source / "trigonometria_base.json").read_text("utf-8"))
    assigned = json.loads((source / "asignacion_existentes.json").read_text("utf-8"))
    copies = {
        f"PC11-{row['id']}"
        for row in assigned
        if row.get("banco") == "calculo_diferencial" and str(row.get("grado")) == "11"
    }
    return {"trigonometria": {item["id"] for item in base}, "precalculo_calculo": copies}


def inherited() -> list[tuple[str, str, str, str | None]]:
    """(banco, id, tema, etiqueta de demanda publicada) de cada ítem heredado vivo, en el orden de
    los bancos."""
    ids = roster()
    rows = []
    for bank in BANKS:
        items = json.loads((ROOT / "items" / "bank" / f"{bank}.json").read_text("utf-8"))
        for item in items:
            if item.get("retired") is True or item["id"] not in ids[bank]:
                continue
            tags = sorted(set(item.get("tags") or ()) & TAGS)
            rows.append((bank, item["id"], item.get("topic"), tags[0] if len(tags) == 1 else None))
    return rows


def main(argv: list[str]) -> int:
    final = "--final" in argv
    errors: list[str] = []
    expected = inherited()
    if not OUT.exists():
        print(f"Falta {OUT.relative_to(ROOT)}; van {len(expected)} ítems")
        return 1
    try:
        rows = json.loads(OUT.read_text("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"{OUT.name}: no es JSON UTF-8 válido ({exc.__class__.__name__})")
        return 1
    if not isinstance(rows, list):
        print(f"{OUT.name}: se espera una lista, un objeto por ítem")
        return 1
    order = {(bank, item_id): k for k, (bank, item_id, _, _) in enumerate(expected)}
    topics = {(bank, item_id): topic for bank, item_id, topic, _ in expected}
    published = {(bank, item_id): tag for bank, item_id, _, tag in expected}
    seen: set[tuple[str, str]] = set()
    last = -1
    counts: dict[str, Counter] = {}
    for n, row in enumerate(rows, 1):
        where = f"{OUT.name} #{n}"
        if not isinstance(row, dict):
            errors.append(f"{where}: no es un objeto")
            continue
        if set(row) != KEYS:
            errors.append(f"{where}: lleva exactamente los campos {sorted(KEYS)}")
            continue
        key = (row["banco"], row["id"])
        if key not in order:
            errors.append(f"{where}: {row['id']!r} de {row['banco']!r} no es un ítem heredado")
            continue
        if key in seen:
            errors.append(f"{where}: {row['id']} está dos veces")
            continue
        seen.add(key)
        if order[key] < last:
            errors.append(f"{where}: {row['id']} fuera del orden del banco")
        last = max(last, order[key])
        if row["tema"] != topics[key]:
            errors.append(f"{where}: tema {row['tema']!r}; en el banco es {topics[key]!r}")
        if row["demanda"] not in DEMANDS:
            errors.append(f"{where}: demanda debe ser una de {', '.join(DEMANDS)}")
        elif published[key] and published[key] != TAG_OF[row["demanda"]]:
            errors.append(f"{where}: el banco publica {published[key]!r}, no {row['demanda']!r}")
        doubt = row["duda"]
        if doubt is not None and not (isinstance(doubt, str) and doubt.strip()):
            errors.append(f"{where}: duda va en null o es una frase")
        counts.setdefault(topics[key], Counter())[row["demanda"]] += 1
    missing = [item_id for bank, item_id, _, _ in expected if (bank, item_id) not in seen]
    if final and missing:
        errors.append(f"faltan {len(missing)} ítems, desde {missing[0]}")
    elif missing and len(missing) != len(expected) - (last + 1):
        errors.append(f"se saltó ítems antes del último entregado: el primero es {missing[0]}")
    lines = [
        f"{topic}: " + ", ".join(f"{d} {c[d]}" for d in DEMANDS) for topic, c in counts.items()
    ]
    doubts = sum(1 for r in rows if isinstance(r, dict) and r.get("duda"))
    state = "completo" if final else "parcial: con --final se exigen todos"
    summary = f"OK ({state}): {len(seen)} de {len(expected)} ítems, {doubts} con duda"
    return report(errors, "\n".join(lines + [summary]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

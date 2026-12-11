"""Verificador del encargo 08: preguntas difíciles y que no son rutina en los subtemas heredados de 10.°.

Las preguntas van en la carpeta y la plantilla del encargo 03, así que la forma la revisa el
verificador del 03 (se corre aquí mismo, sobre toda la carpeta: un enunciado no se repite ni entre
encargos). Este agrega las metas del 08, contadas solo en sus archivos (`calidad_rectangulo_nn`,
`calidad_angulos_nn`, `calidad_trigonometricas_nn`, `calidad_identidades_nn`). El verificador del
09 usa las mismas reglas con sus subtemas. Imprime OK o la lista de errores.
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, report  # noqa: E402
from check_encargo_03 import DEMANDS, OUT, read_all  # noqa: E402

FLOOR = 900  # ninguna pregunta por debajo: el banco heredado ya está lleno de 700–880
HARD = 1100  # el mapa (§ 2) pide al menos 2 ítems de 1100 o más por subtema
# MAPA_CONTENIDO_10_11.md § 4, prioridad 3, contado en los bancos el 2026-12-11 (con la demanda
# del encargo 07). Por subtema: (preguntas que escribes, cuántas de ellas con 1100 o más).
QUOTAS = {
    "Triángulo rectángulo": {
        "teorema de Pitágoras": (3, 2), "razones trigonométricas": (3, 2),
        "ángulos de elevación y depresión": (3, 1), "resolución de triángulos rectángulos": (3, 2),
    },
    "Ángulos y su medida": {"grados y radianes": (3, 2)},
    "Funciones trigonométricas": {"círculo unitario y signos": (3, 2)},
    "Identidades y ecuaciones trigonométricas": {
        "identidades fundamentales": (3, 2), "reducción al primer cuadrante": (3, 2),
        "ecuaciones trigonométricas": (4, 2),
    },
}  # fmt: skip
SLUGS = ("calidad_rectangulo", "calidad_angulos", "calidad_trigonometricas", "calidad_identidades")


def coverage(quotas: dict, items_by_topic: dict, final: bool, errors: list[str]) -> list[str]:
    """Las metas de los encargos 08 y 09: en cada subtema, su cuota, ninguna rutina, al menos una
    de interpretación y una de argumentación, ninguna por debajo de 900 y las difíciles pedidas."""
    lines = []
    for topic, subtopics in quotas.items():
        items = items_by_topic.get(topic, [])
        outside = sorted({i.get("subtopic") for i in items} - set(subtopics), key=str)
        if outside:
            errors.append(f"{topic}: este encargo no pide preguntas de {outside}")
        for subtopic, (quota, hard_needed) in subtopics.items():
            mine = [i for i in items if i.get("subtopic") == subtopic]
            demand = Counter(i.get("demanda") for i in mine)
            rated = [i["difficulty"] for i in mine if isinstance(i.get("difficulty"), int)]
            hard = sum(d >= HARD for d in rated)
            lines.append(
                f"{topic} · {subtopic}: {len(mine)}/{quota}; "
                + ", ".join(f"{d} {demand[d]}" for d in DEMANDS)
                + f"; {HARD} o más: {hard}/{hard_needed}"
            )
            if demand["rutina"]:
                errors.append(f"{topic} · {subtopic}: {demand['rutina']} de rutina; no van")
            low = sum(d < FLOOR for d in rated)
            if low:
                errors.append(f"{topic} · {subtopic}: {low} por debajo de {FLOOR}; no van")
            if not final:
                continue
            if len(mine) < quota:
                errors.append(f"{topic} · {subtopic}: faltan preguntas ({len(mine)}/{quota})")
            for d in ("interpretacion", "argumentacion"):
                if not demand[d]:
                    errors.append(f"{topic} · {subtopic}: falta al menos una de {d}")
            if hard < hard_needed:
                errors.append(f"{topic} · {subtopic}: {hard} de {HARD} o más; se piden {hard_needed}")
    return lines


def run(argv: list[str], number: str, slugs: tuple[str, ...], quotas: dict) -> int:
    final = "--final" in argv
    errors: list[str] = []
    if not OUT.is_dir():
        print(f"Falta la carpeta {OUT.relative_to(ROOT)}")
        return 1
    by_topic: dict[str, list[dict]] = {}
    for name, topic, item in read_all(errors):
        if name.rsplit("_", 1)[0] in slugs:
            by_topic.setdefault(topic, []).append(item)
    lines = coverage(quotas, by_topic, final, errors)
    total = sum(len(v) for v in by_topic.values())
    expected = sum(q for subtopics in quotas.values() for q, _ in subtopics.values())
    state = "completo" if final else "parcial: con --final se exigen las metas"
    summary = "\n".join(lines) + f"\nOK ({state}): {total}/{expected} preguntas del encargo {number}"
    return report(errors, summary)


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], "08", SLUGS, QUOTAS))

"""Verificador del encargo 06: preguntas de la prioridad 2 del mapa de 10.° y 11.°.

Las preguntas van en la carpeta y la plantilla del encargo 03, así que la forma la revisa el
verificador del 03 (que se corre aquí mismo, sobre toda la carpeta: un enunciado no se repite ni
entre encargos). Este agrega las metas del 06, contadas solo en sus archivos (`angulos_nn`,
`trigonometricas_nn`, `identidades_nn`, `transformaciones_nn`). Imprime OK o la lista de errores.
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, report  # noqa: E402
from check_encargo_03 import DEMANDS, OUT, read_all  # noqa: E402

SLUGS = ("angulos", "trigonometricas", "identidades", "transformaciones")
# MAPA_CONTENIDO_10_11.md § 4, prioridad 2: lo que le falta a cada subtema para llegar a su meta.
QUOTAS = {
    "Ángulos y su medida": {
        "arco y sector": 5, "ángulo de referencia y coterminales": 6, "velocidad angular": 6,
    },
    "Funciones trigonométricas": {"gráficas y transformaciones": 7, "funciones inversas": 7},
    "Identidades y ecuaciones trigonométricas": {
        "suma y diferencia de ángulos": 5, "ángulo doble y medio": 4,
        "verificación de identidades": 6,
    },
    "Funciones": {"transformaciones de gráficas": 5},
}  # fmt: skip
HARD = 1100  # el mapa (§ 2) pide al menos 2 ítems de 1100 o más por subtema


def band(difficulty: int) -> int:
    return 0 if difficulty < 900 else 1 if difficulty < 1200 else 2


def coverage(items_by_topic: dict, final: bool, errors: list[str]) -> list[str]:
    lines = []
    for topic, quotas in QUOTAS.items():
        items = items_by_topic.get(topic, [])
        counts = Counter(i.get("subtopic") for i in items)
        outside = sorted({s for s in counts if s not in quotas}, key=str)
        demand = Counter(i.get("demanda") for i in items)
        rated = [i for i in items if isinstance(i.get("difficulty"), int)]
        bands = Counter(band(i["difficulty"]) for i in rated)
        n = len(items) or 1
        lines.append(
            f"{topic}: {len(items)}/{sum(quotas.values())}; demanda "
            + ", ".join(f"{d} {demand[d]}" for d in DEMANDS)
            + f"; dificultad <900 {bands[0]}, 900–1199 {bands[1]}, ≥1200 {bands[2]}"
        )
        if outside:
            errors.append(f"{topic}: este encargo no pide preguntas de {outside}")
        if not final:
            continue
        short = {s: f"{counts[s]}/{q}" for s, q in quotas.items() if counts[s] < q}
        if short:
            errors.append(f"{topic}: faltan preguntas en {short}")
        if demand["rutina"] > n / 2:
            errors.append(f"{topic}: más de la mitad son rutina ({demand['rutina']}/{len(items)})")
        for d, share in (("interpretacion", 0.2), ("argumentacion", 0.2), ("modelacion", 0.1)):
            if demand[d] < share * n:
                errors.append(f"{topic}: {d} {demand[d]}; se piden al menos {share:.0%}")
        if min(bands[0], bands[1], bands[2]) < n / 5:
            errors.append(f"{topic}: cada franja de dificultad necesita al menos un quinto")
        for subtopic in quotas:
            mine = [i for i in rated if i.get("subtopic") == subtopic]
            hard = sum(i["difficulty"] >= HARD for i in mine)
            if hard < 2:
                errors.append(f"{topic} · {subtopic}: {hard} de {HARD} o más; se piden 2")
            routine = sum(i.get("demanda") == "rutina" for i in mine)
            if routine > len(mine) / 2:
                errors.append(f"{topic} · {subtopic}: más de la mitad son rutina")
    return lines


def main(argv: list[str]) -> int:
    final = "--final" in argv
    errors: list[str] = []
    if not OUT.is_dir():
        print(f"Falta la carpeta {OUT.relative_to(ROOT)}")
        return 1
    by_topic: dict[str, list[dict]] = {}
    for name, topic, item in read_all(errors):
        if name.rsplit("_", 1)[0] in SLUGS:
            by_topic.setdefault(topic, []).append(item)
    lines = coverage(by_topic, final, errors)
    total = sum(len(v) for v in by_topic.values())
    state = "completo" if final else "parcial: con --final se exigen las metas"
    return report(errors, "\n".join(lines) + f"\nOK ({state}): {total} preguntas del encargo 06")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Verificador del encargo 10: más preguntas, y de entrada, en los subtemas cortos de Estadística.

Las preguntas van en `items/source/estadistica_10_11/nuevos/`, en archivos `profundidad_<tema>_nn`,
con la plantilla del encargo 03: la forma de cada pregunta la revisa `check_item` del 03 (tema,
subtema y errores del catálogo, demanda, solución, fuente). Este agrega las metas del 10, contadas
solo en sus archivos, y que ningún enunciado repita uno de los bancos de Estadística ni de las otras
preguntas nuevas de la carpeta. Imprime OK o la lista de errores.
"""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_encargo_03 as c03  # noqa: E402
from _comun import ROOT, load_items, normal, report  # noqa: E402

OUT = ROOT / "items" / "source" / "estadistica_10_11" / "nuevos"
BANKS = [ROOT / "items" / "bank" / f"estadistica_{g}.json" for g in (10, 11)]
PREFIX = "profundidad_"
FILES = {
    "profundidad_muestra": "Población, muestra y lectura de datos",
    "profundidad_centro": "Medidas de tendencia central",
    "profundidad_dispersion": "Posición y dispersión",
    "profundidad_probabilidad": "Probabilidad y experimentos aleatorios",
    "profundidad_estudios": "Diseño de estudios y estimación",
    "profundidad_conteo": "Técnicas de conteo",
    "profundidad_correlacion": "Correlación y regresión",
}
EASY = 900  # «de entrada»: por debajo de esto
HARD = 1100
PER_SUBTOPIC = 3
# Bancos de Estadística contados el 2026-12-11 (main tras el PR #250): los subtemas con 7 o menos
# ítems. Por subtema, cuántas de las 3 deben ser de entrada (< 900) para que tenga al menos 2.
QUOTAS = {
    "Población, muestra y lectura de datos": {
        "población, muestra y variables": 0, "métodos de muestreo": 1,
        "tablas de frecuencia y gráficos": 0, "lectura crítica de estudios y gráficos": 2,
    },
    "Medidas de tendencia central": {
        "media, mediana y moda": 1, "media ponderada y datos agrupados": 2,
        "carácter relativo de las medidas": 2,
    },
    "Posición y dispersión": {
        "cuartiles, percentiles y diagrama de caja": 1,
        "rango, varianza y desviación estándar": 1, "comparar distribuciones": 2,
    },
    "Probabilidad y experimentos aleatorios": {
        "probabilidad frecuencial y simulación": 0, "conteo básico": 0,
    },
    "Diseño de estudios y estimación": {
        "diseño de un estudio": 1, "estimación y margen de error": 2,
        "validez de las conclusiones": 2,
    },
    "Técnicas de conteo": {"con y sin reemplazo": 0, "probabilidad con conteo": 2},
    "Correlación y regresión": {
        "diagramas de dispersión": 1, "coeficiente de variación": 2,
        "covarianza y correlación": 1, "recta de regresión y causalidad": 2,
    },
}  # fmt: skip


def existing_contents(errors: list[str]) -> dict[str, str]:
    """Enunciado normalizado → dónde está, de los dos bancos y de las otras preguntas nuevas."""
    seen: dict[str, str] = {}
    for bank in BANKS:
        for item in json.loads(bank.read_text("utf-8")):
            if isinstance(item.get("content"), str):
                seen.setdefault(normal(item["content"]), f"{bank.name} {item['id']}")
    for path in sorted(OUT.glob("*.json")):
        if path.name.startswith(PREFIX):
            continue
        for n, item in enumerate(load_items(path, errors), 1):
            if isinstance(item, dict) and isinstance(item.get("content"), str):
                seen.setdefault(normal(item["content"]), f"{path.name} #{n}")
    return seen


def read_mine(errors: list[str]) -> dict[str, list[dict]]:
    c03.IMAGES = OUT / "img"  # check_item busca las imágenes aquí
    seen = existing_contents(errors)
    by_topic: dict[str, list[dict]] = {}
    for path in sorted(OUT.glob(f"{PREFIX}*.json")):
        slug, _, number = path.stem.rpartition("_")
        if slug not in FILES or not number.isdigit() or len(number) != 2:
            errors.append(f"{path.name}: el nombre va como <archivo>_<nn>.json, uno de {sorted(FILES)}")
            continue
        topic = FILES[slug]
        for n, item in enumerate(load_items(path, errors), 1):
            where = f"{path.name} #{n}"
            c03.check_item(item, topic, where, errors)
            if not isinstance(item, dict):
                continue
            if isinstance(item.get("content"), str):
                key = normal(item["content"])
                if key in seen:
                    errors.append(f"{where}: mismo enunciado que {seen[key]}")
                seen.setdefault(key, where)
            by_topic.setdefault(topic, []).append(item)
    return by_topic


def coverage(by_topic: dict, final: bool, errors: list[str]) -> list[str]:
    lines = []
    for topic, subtopics in QUOTAS.items():
        items = by_topic.get(topic, [])
        outside = sorted({i.get("subtopic") for i in items} - set(subtopics), key=str)
        if outside:
            errors.append(f"{topic}: este encargo no pide preguntas de {outside}")
        for subtopic, easy_needed in subtopics.items():
            mine = [i for i in items if i.get("subtopic") == subtopic]
            demand = Counter(i.get("demanda") for i in mine)
            rated = [i["difficulty"] for i in mine if isinstance(i.get("difficulty"), int)]
            easy, hard = sum(d < EASY for d in rated), sum(d >= HARD for d in rated)
            lines.append(
                f"{topic} · {subtopic}: {len(mine)}/{PER_SUBTOPIC}; "
                + ", ".join(f"{d} {demand[d]}" for d in c03.DEMANDS)
                + f"; < {EASY}: {easy}/{easy_needed}; {HARD} o más: {hard}/1"
            )
            if demand["rutina"] > 1:
                errors.append(f"{topic} · {subtopic}: {demand['rutina']} de rutina; como mucho 1")
            if len(mine) > PER_SUBTOPIC:
                errors.append(f"{topic} · {subtopic}: sobran preguntas ({len(mine)}/{PER_SUBTOPIC})")
            if not final:
                continue
            if len(mine) < PER_SUBTOPIC:
                errors.append(f"{topic} · {subtopic}: faltan preguntas ({len(mine)}/{PER_SUBTOPIC})")
            if not (demand["interpretacion"] or demand["argumentacion"]):
                errors.append(f"{topic} · {subtopic}: falta una de interpretación o de argumentación")
            if easy < easy_needed:
                errors.append(f"{topic} · {subtopic}: {easy} por debajo de {EASY}; se piden {easy_needed}")
            if not hard:
                errors.append(f"{topic} · {subtopic}: falta una de {HARD} o más")
    return lines


def main(argv: list[str]) -> int:
    final = "--final" in argv
    errors: list[str] = []
    if not OUT.is_dir():
        print(f"Falta la carpeta {OUT.relative_to(ROOT)}")
        return 1
    by_topic = read_mine(errors)
    lines = coverage(by_topic, final, errors)
    total = sum(len(v) for v in by_topic.values())
    expected = PER_SUBTOPIC * sum(len(s) for s in QUOTAS.values())
    state = "completo" if final else "parcial: con --final se exigen las metas"
    return report(errors, "\n".join(lines) + f"\nOK ({state}): {total}/{expected} preguntas del encargo 10")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

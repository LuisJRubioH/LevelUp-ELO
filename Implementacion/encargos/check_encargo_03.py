"""Verificador del encargo 03: preguntas nuevas para los temas que le faltan al banco de 10.° y 11.°.

Comprueba la forma: la plantilla, el tema y el subtema de la tabla cerrada, la demanda, que cada
opción incorrecta nombre un error del catálogo de su subtema y que haya solución y fuente. Con
`--final`, además, las metas de § Cuántas. Imprime OK o la lista de errores.
"""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, check_choice, load_items, normal, report, text_ok  # noqa: E402

OUT = ROOT / "items" / "source" / "mapa_10_11" / "nuevos"
IMAGES = OUT / "img"
CATALOG = json.loads((Path(__file__).parent / "catalogo_errores_10_11.json").read_text("utf-8"))
FILES = {
    "oblicuangulos": "Triángulos oblicuángulos",
    "conicas": "Geometría analítica y cónicas",
    "reales": "Números reales y desigualdades",
    "periodicas": "Funciones trigonométricas",
    "derivada": "La derivada",
    "derivada_graficas": "Aplicaciones de la derivada",
    "funciones": "Funciones",
    "limites": "Límites y continuidad",
    # Encargo 06 (prioridad 2 del mapa): sus propios archivos; las metas están en check_encargo_06.
    "angulos": "Ángulos y su medida",
    "trigonometricas": "Funciones trigonométricas",
    "identidades": "Identidades y ecuaciones trigonométricas",
    "transformaciones": "Funciones",
    # Encargos 08 y 09 (prioridad 3 del mapa): preguntas difíciles y que no son rutina en los
    # subtemas heredados; sus metas están en check_encargo_08 y check_encargo_09, no aquí.
    "calidad_rectangulo": "Triángulo rectángulo",
    "calidad_angulos": "Ángulos y su medida",
    "calidad_trigonometricas": "Funciones trigonométricas",
    "calidad_identidades": "Identidades y ecuaciones trigonométricas",
    "calidad_funciones": "Funciones",
    "calidad_limites": "Límites y continuidad",
    "calidad_derivada": "La derivada",
    "calidad_aplicaciones": "Aplicaciones de la derivada",
    # Pasos de cónicas que no llegaban a las 5 preguntas de un paso (prueba del 11 dic 2026).
    "calidad_conicas": "Geometría analítica y cónicas",
}
QUOTAS = {
    "Triángulos oblicuángulos": {"ley del seno": 7, "ley del coseno": 7, "área de un triángulo": 6},
    "Geometría analítica y cónicas": {
        "distancia y punto medio": 4, "la recta": 6, "circunferencia": 6, "parábola": 6,
        "elipse": 6, "hipérbola": 4, "reconocer la cónica": 4, "transformaciones en el plano": 4,
    },
    "Números reales y desigualdades": {
        "sistemas numéricos": 6, "intervalos": 7, "valor absoluto": 8, "inecuaciones": 9,
    },
    # Primer ciclo del mapa (MAPA_CONTENIDO_10_11.md § 4): razón de cambio en 10.° y 11.°.
    "Funciones trigonométricas": {"modelación de fenómenos periódicos": 8, "razón de cambio": 7},
    "La derivada": {"tasa media e instantánea": 7},
    "Aplicaciones de la derivada": {"gráfica a partir de la derivada": 7},
    # Segundo ciclo del mapa: subtemas en cero de 11.° (exponencial y logarítmica, sucesiones).
    # Tercer ciclo: polares y error y precisión, más un ítem difícil (≥ 1100) en cada subtema
    # heredado de Funciones y de Límites que no tenía ninguno.
    "Funciones": {
        "exponencial y logarítmica": 7, "coordenadas polares": 7, "dominio y rango": 1,
        "clasificación y propiedades": 1, "transformaciones de gráficas": 1,
        "composición e inversa": 1,
    },
    "Límites y continuidad": {
        "sucesiones y aproximación": 6, "error y precisión": 7, "cálculo de límites": 1,
        "límites al infinito y asíntotas": 1, "continuidad": 1,
    },
}  # fmt: skip
QUALITY = "calidad_"  # prefijo de los archivos de los encargos 08 y 09
DEMANDS = ("rutina", "interpretacion", "modelacion", "argumentacion")
GENERIC = {g["etiqueta"] for g in CATALOG["genericos"]}
KEYS = {
    "grade", "nivel", "topic", "subtopic", "content", "options", "correct_option", "difficulty",
    "image", "demanda", "distractores", "solucion", "fuente", "duda",
}  # fmt: skip


def check_item(item: dict, topic: str, where: str, errors: list[str]) -> None:
    if not isinstance(item, dict):
        errors.append(f"{where}: no es un objeto")
        return
    unknown = set(item) - KEYS
    if unknown:
        errors.append(f"{where}: campos que no van: {sorted(unknown)}")
    spec = CATALOG["temas"][topic]
    if item.get("topic") != topic:
        errors.append(f"{where}: topic {item.get('topic')!r}; en este archivo va {topic!r}")
    if item.get("grade") != int(spec["grado"]) or item.get("nivel") != spec["nivel"]:
        errors.append(f"{where}: grade y nivel son {int(spec['grado'])} y {spec['nivel']!r}")
    subtopic = item.get("subtopic")
    if subtopic not in spec["subtemas"]:
        errors.append(f"{where}: subtopic {subtopic!r} no es de la lista de {topic!r}")
        return
    check_choice(item, where, errors, low=600, high=1700, image_dir=IMAGES)
    if item.get("demanda") not in DEMANDS:
        errors.append(f"{where}: demanda debe ser una de {', '.join(DEMANDS)}")
    text_ok(item.get("fuente"), where, "fuente", errors)
    if text_ok(item.get("solucion"), where, "solucion", errors) and len(item["solucion"]) < 30:
        errors.append(f"{where}: solucion muy corta: escribe el cálculo que lleva a la respuesta")
    options = item.get("options") if isinstance(item.get("options"), list) else []
    wrong = [o for o in options if o != item.get("correct_option")]
    distractors = item.get("distractores")
    if not isinstance(distractors, dict) or sorted(distractors) != sorted(wrong):
        errors.append(
            f"{where}: distractores lleva exactamente las 3 opciones incorrectas como claves"
        )
        return
    allowed = {e["etiqueta"] for e in spec["subtemas"][subtopic]} | GENERIC
    tags = list(distractors.values())
    for tag in tags:
        if tag not in allowed:
            errors.append(
                f"{where}: el error {tag!r} no es del catálogo de {subtopic!r} ni genérico"
            )
    if len(set(tags)) != len(tags):
        errors.append(f"{where}: dos opciones incorrectas con el mismo error")
    if sum(tag in GENERIC for tag in tags) > 1:
        errors.append(f"{where}: como mucho un error genérico por pregunta")


def coverage(items_by_topic: dict, final: bool, errors: list[str]) -> list[str]:
    lines = []
    for topic, quotas in QUOTAS.items():
        items = items_by_topic.get(topic, [])
        counts = Counter(i.get("subtopic") for i in items)
        short = {s: f"{counts[s]}/{q}" for s, q in quotas.items() if counts[s] < q}
        demand = Counter(i.get("demanda") for i in items)
        n = len(items) or 1
        bands = Counter(
            0 if i["difficulty"] < 900 else 1 if i["difficulty"] < 1200 else 2
            for i in items
            if isinstance(i.get("difficulty"), int)
        )
        lines.append(
            f"{topic}: {len(items)}/{sum(quotas.values())}; demanda "
            + ", ".join(f"{d} {demand[d]}" for d in DEMANDS)
            + f"; dificultad <900 {bands[0]}, 900–1199 {bands[1]}, ≥1200 {bands[2]}"
        )
        if not final:
            continue
        if short:
            errors.append(f"{topic}: faltan preguntas en {short}")
        if demand["rutina"] > n / 2:
            errors.append(f"{topic}: más de la mitad son rutina ({demand['rutina']}/{len(items)})")
        for d, share in (("interpretacion", 0.2), ("argumentacion", 0.2), ("modelacion", 0.1)):
            if demand[d] < share * n:
                errors.append(f"{topic}: {d} {demand[d]}; se piden al menos {share:.0%}")
        if min(bands[0], bands[1], bands[2]) < n / 5:
            errors.append(f"{topic}: cada franja de dificultad necesita al menos un quinto")
    return lines


def read_all(errors: list[str]) -> list[tuple[str, str, dict]]:
    """Revisa la forma de cada pregunta de la carpeta y devuelve (archivo, tema, pregunta) de las
    que se pudieron leer, en orden. Anota en `errors` lo que falle, con un enunciado repetido."""
    read: list[tuple[str, str, dict]] = []
    seen: dict[str, str] = {}
    for path in sorted(OUT.glob("*.json")):
        slug, _, number = path.stem.rpartition("_")
        if slug not in FILES or not number.isdigit() or len(number) != 2:
            errors.append(
                f"{path.name}: el nombre va como <tema>_<nn>.json, tema uno de {sorted(FILES)}"
            )
            continue
        topic = FILES[slug]
        for n, item in enumerate(load_items(path, errors), 1):
            where = f"{path.name} #{n}"
            check_item(item, topic, where, errors)
            if isinstance(item, dict) and isinstance(item.get("content"), str):
                key = normal(item["content"])
                if key in seen:
                    errors.append(f"{where}: mismo enunciado que {seen[key]}")
                seen.setdefault(key, where)
                read.append((path.name, topic, item))
    return read


def main(argv: list[str]) -> int:
    final = "--final" in argv
    errors: list[str] = []
    if not OUT.is_dir():
        print(f"Falta la carpeta {OUT.relative_to(ROOT)}")
        return 1
    by_topic: dict[str, list[dict]] = {}
    for name, topic, item in read_all(errors):
        if not name.startswith(QUALITY):  # las metas de los encargos 08 y 09 van aparte
            by_topic.setdefault(topic, []).append(item)
    lines = coverage(by_topic, final, errors)
    total = sum(len(v) for v in by_topic.values())
    state = "completo" if final else "parcial: con --final se exigen las metas"
    return report(errors, "\n".join(lines) + f"\nOK ({state}): {total} preguntas")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

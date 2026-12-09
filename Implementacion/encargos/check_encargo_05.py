"""Verificador del encargo 05: preguntas de gráfica para las lecciones de 10.° y 11.°.

Cada pregunta pasa por la misma comprobación con la que el servidor se niega a cargar una
pregunta de gráfica mala (`src/domain/learning/graph.py::validate_item`, spec 003 FR-081): la
respuesta de referencia está en la cuadrícula y se califica bien, cada error con nombre se
califica mal y nombra una retroalimentación del archivo. Además, la forma de una práctica de
lección (AGENTS.md V2-R11): enunciado y tres pistas. Con `--final`, las metas por subtema.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, report, text_ok  # noqa: E402

sys.path.insert(0, str(ROOT))
from src.domain.learning import graph  # noqa: E402

OUT = ROOT / "items" / "source" / "graficas_10_11"
# archivo → (grado, subtema del mapa, variantes que valen)
FILES = {
    "graficas_trigonometricas": (10, "gráficas y transformaciones", {"curve"}),
    "modelacion_periodica": (10, "modelación de fenómenos periódicos", {"model"}),
    "la_recta": (10, "la recta", {"point", "curve"}),
    "circunferencia": (10, "circunferencia", {"conic", "point"}),
    "parabola": (10, "parábola", {"conic"}),
    "elipse": (10, "elipse", {"conic"}),
    "hiperbola": (10, "hipérbola", {"conic"}),
    "transformaciones_de_graficas": (11, "transformaciones de gráficas", {"curve"}),
    "exponencial_logaritmica": (11, "exponencial y logarítmica", {"curve", "model"}),
    "recta_tangente": (11, "definición y recta tangente", {"tangent"}),
    "grafica_de_la_derivada": (11, "gráfica a partir de la derivada", {"derivative"}),
}
QUOTA = 4
TAG = re.compile(r"[a-z0-9_]+")
ITEM_KEYS = {
    "id",
    "kind",
    "tipo",
    "prompt",
    "hints",
    "graph",
    "reference",
    "tolerance",
    "named_errors",
}


def divisions(view: dict) -> int:
    """The most grid divisions on either axis of a view."""
    try:
        return max(
            round((graph.number(view[a][1]) - graph.number(view[a][0])) / graph.number(s))
            for a, s in zip(("x", "y"), view["step"])
        )
    except (KeyError, TypeError, ValueError, ZeroDivisionError, IndexError):
        return 0  # validate_item names what is wrong with the view


def check_file(path: Path, errors: list[str], final: bool) -> int:
    grade, subtopic, variants = FILES[path.stem]
    try:
        data = json.loads(path.read_text("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(f"{path.name}: no es JSON UTF-8 válido ({exc.__class__.__name__})")
        return 0
    if not isinstance(data, dict) or set(data) - {
        "grado",
        "subtema",
        "feedback",
        "items",
        "explore",
    }:
        errors.append(f"{path.name}: claves grado, subtema, feedback, items y, si va, explore")
        return 0
    if (data.get("grado"), data.get("subtema")) != (grade, subtopic):
        errors.append(f"{path.name}: grado y subtema son {grade} y {subtopic!r}")
    feedback = data.get("feedback")
    if not isinstance(feedback, dict) or "default" not in feedback:
        errors.append(f"{path.name}: feedback es un objeto con al menos la clave default")
        return 0
    for key, text in feedback.items():
        if not TAG.fullmatch(key):
            errors.append(f"{path.name}: la clave de feedback {key!r} va en minúsculas_con_guiones")
        text_ok(text, path.name, f"feedback {key!r}", errors)
    keys = set(feedback) | {"correct", "default"}
    items = data.get("items")
    if not isinstance(items, list) or not items:
        errors.append(f"{path.name}: items es una lista con al menos una pregunta")
        return 0
    ids = set()
    two_errors = 0
    for n, item in enumerate(items, 1):
        where = f"{path.name} #{n}"
        if not isinstance(item, dict):
            errors.append(f"{where}: no es un objeto")
            continue
        if set(item) - ITEM_KEYS:
            errors.append(f"{where}: campos que no van: {sorted(set(item) - ITEM_KEYS)}")
        if not re.fullmatch(r"G\d\d", str(item.get("id"))) or item["id"] in ids:
            errors.append(f"{where}: id G01, G02… sin repetir en el archivo")
        ids.add(item.get("id"))
        if item.get("kind") != "graph" or item.get("tipo") != "estandar":
            errors.append(f'{where}: kind "graph" y tipo "estandar"')
        text_ok(item.get("prompt"), where, "prompt", errors)
        hints = item.get("hints")
        if not isinstance(hints, dict) or sorted(hints) != ["n1", "n2", "n3"]:
            errors.append(f"{where}: hints lleva n1, n2 y n3")
        else:
            for level, hint in hints.items():
                text_ok(hint, where, f"la pista {level}", errors)
        variant = (item.get("graph") or {}).get("variant")
        if variant not in variants:
            errors.append(f"{where}: en {subtopic!r} la variante es una de {sorted(variants)}")
        view = (item.get("graph") or {}).get("view") or {}
        if divisions(view) > 12:
            errors.append(f"{where}: más de 12 divisiones en un eje: en el teléfono no se ve")
        named = item.get("named_errors") or []
        if not named:
            errors.append(f"{where}: al menos un error con nombre")
        two_errors += len(named) >= 2
        for error in named:
            if not TAG.fullmatch(str(error.get("misconception"))):
                errors.append(
                    f"{where}: misconception {error.get('misconception')!r} va en minúsculas_con_guiones"
                )
        try:
            graph.validate_item(item, keys, where)
        except graph.GraphItemError as exc:
            errors.append(f"el servidor no la cargaría: {exc}")
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"{where}: el servidor no la cargaría: falta o sobra {exc!r}")
    if final and two_errors < 2:
        errors.append(
            f"{path.name}: al menos dos preguntas con dos errores con nombre ({two_errors})"
        )
    for n, explore in enumerate(data.get("explore") or [], 1):
        try:
            graph.validate_explore(explore, f"{path.name} explore #{n}")
        except (graph.GraphItemError, KeyError, TypeError, ValueError) as exc:
            errors.append(f"{path.name} explore #{n}: {exc}")
    return len(items)


def main(argv: list[str]) -> int:
    final = "--final" in argv
    errors: list[str] = []
    if not OUT.is_dir():
        print(f"Falta la carpeta {OUT.relative_to(ROOT)}")
        return 1
    counts = {}
    for path in sorted(OUT.glob("*.json")):
        if path.stem not in FILES:
            errors.append(
                f"{path.name}: el archivo se llama como una fila de la tabla: {sorted(FILES)}"
            )
            continue
        counts[path.stem] = check_file(path, errors, final)
    if final:
        for stem in FILES:
            if counts.get(stem, 0) < QUOTA:
                errors.append(f"{stem}.json: {counts.get(stem, 0)} de {QUOTA} preguntas")
    lines = [f"{stem}: {counts.get(stem, 0)}/{QUOTA}" for stem in FILES]
    state = "completo" if final else "parcial: con --final se exigen las metas"
    return report(errors, "\n".join(lines) + f"\nOK ({state}): {sum(counts.values())} preguntas")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

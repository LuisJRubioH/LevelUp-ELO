"""Verificador del encargo 04: lo propio de la olimpiada en 10.° y 11.°.

Comprueba la forma: la plantilla, el tema y el subtema de las listas cerradas, la dificultad de
olimpiada, una frase de error por opción incorrecta, la solución y la fuente. Con `--final`,
además, las metas por grado y tema. Imprime OK o la lista de errores.
"""

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comun import ROOT, check_choice, load_items, normal, report, text_ok  # noqa: E402

OUT = ROOT / "items" / "source" / "olimpiada_semillero"
IMAGES = OUT / "img"
TOPICS = {
    "teoria_numeros": ("Teoría de números", 25, [
        "divisibilidad y criterios", "residuos y congruencias", "primos y factorización",
        "MCD y MCM", "cifras y sistemas de numeración", "ecuaciones en enteros",
    ]),
    "conteo_probabilidad": ("Conteo y probabilidad", 25, [
        "principio de la suma y del producto", "permutaciones y combinaciones",
        "complemento y conteo por casos", "principio del palomar", "probabilidad clásica",
    ]),
    "geometria": ("Geometría", 25, [
        "áreas y perímetros", "semejanza y Tales", "ángulos en la circunferencia",
        "trigonometría aplicada", "geometría analítica y cónicas",
    ]),
    "algebra_funciones": ("Álgebra y funciones", 25, [
        "ecuaciones y sistemas", "desigualdades", "funciones y gráficas",
        "sucesiones y patrones", "expresiones y factorización",
    ]),
    "logica": ("Lógica y razonamiento", 15, [
        "proposiciones y verdad", "invariantes", "casos y paridad", "orden y posición",
    ]),
}  # fmt: skip
GRADES = (10, 11)
KEYS = {
    "grade", "topic", "subtopic", "content", "options", "correct_option", "difficulty", "image",
    "distractores", "solucion", "fuente", "duda",
}  # fmt: skip
SOURCE = re.compile(r"propia|adaptada de .{10,}")


def check_item(item, grade: int, slug: str, where: str, errors: list[str]) -> None:
    if not isinstance(item, dict):
        errors.append(f"{where}: no es un objeto")
        return
    unknown = set(item) - KEYS
    if unknown:
        errors.append(f"{where}: campos que no van: {sorted(unknown)}")
    topic, _, subtopics = TOPICS[slug]
    if item.get("grade") != grade:
        errors.append(f"{where}: grade {item.get('grade')!r}; en este archivo va {grade}")
    if item.get("topic") != topic:
        errors.append(f"{where}: topic {item.get('topic')!r}; en este archivo va {topic!r}")
    if item.get("subtopic") not in subtopics:
        errors.append(f"{where}: subtopic {item.get('subtopic')!r} no es de la lista de {topic!r}")
    check_choice(item, where, errors, low=1000, high=1900, image_dir=IMAGES)
    if text_ok(item.get("fuente"), where, "fuente", errors) and not SOURCE.fullmatch(
        item["fuente"]
    ):
        errors.append(f'{where}: fuente es "propia" o "adaptada de <prueba, año y problema>"')
    if text_ok(item.get("solucion"), where, "solucion", errors) and len(item["solucion"]) < 60:
        errors.append(
            f"{where}: solucion muy corta: el razonamiento completo, no solo el resultado"
        )
    options = item.get("options") if isinstance(item.get("options"), list) else []
    wrong = [o for o in options if o != item.get("correct_option")]
    distractors = item.get("distractores")
    if not isinstance(distractors, dict) or sorted(distractors) != sorted(wrong):
        errors.append(
            f"{where}: distractores lleva exactamente las 3 opciones incorrectas como claves"
        )
        return
    for option, why in distractors.items():
        if not isinstance(why, str) or len(why.split()) < 4:
            errors.append(
                f"{where}: el error de la opción {option!r} va en una frase (4 palabras o más)"
            )
    if len({normal(w) for w in distractors.values() if isinstance(w, str)}) != 3:
        errors.append(f"{where}: dos opciones incorrectas con la misma frase de error")


def main(argv: list[str]) -> int:
    final = "--final" in argv
    errors: list[str] = []
    if not OUT.is_dir():
        print(f"Falta la carpeta {OUT.relative_to(ROOT)}")
        return 1
    counts: Counter = Counter()
    hard: Counter = Counter()
    per_subtopic: Counter = Counter()
    seen: dict[str, str] = {}
    pattern = re.compile(r"olimpiada_(10|11)_(" + "|".join(TOPICS) + r")_(\d\d)")
    for path in sorted(OUT.glob("*.json")):
        match = pattern.fullmatch(path.stem)
        if not match:
            errors.append(f"{path.name}: el nombre va como olimpiada_<10|11>_<tema>_<nn>.json")
            continue
        grade, slug = int(match[1]), match[2]
        for n, item in enumerate(load_items(path, errors), 1):
            where = f"{path.name} #{n}"
            check_item(item, grade, slug, where, errors)
            if isinstance(item, dict) and isinstance(item.get("content"), str):
                key = normal(item["content"])
                if key in seen:
                    errors.append(f"{where}: mismo enunciado que {seen[key]}")
                seen.setdefault(key, where)
                counts[grade, slug] += 1
                per_subtopic[grade, slug, item.get("subtopic")] += 1
                hard[grade, slug] += (
                    isinstance(item.get("difficulty"), int) and item["difficulty"] >= 1400
                )
    lines = []
    for grade in GRADES:
        row = []
        for slug, (topic, quota, subtopics) in TOPICS.items():
            row.append(f"{topic} {counts[grade, slug]}/{quota}")
            if final and counts[grade, slug] < quota:
                errors.append(f"{grade}.° {topic}: {counts[grade, slug]} de {quota}")
            if final and hard[grade, slug] * 3 < counts[grade, slug]:
                errors.append(f"{grade}.° {topic}: menos de un tercio con dificultad ≥ 1400")
            least = 2 if slug == "logica" else 3
            for subtopic in subtopics if final else ():
                k = per_subtopic[grade, slug, subtopic]
                if not least <= k <= 8:
                    errors.append(f"{grade}.° {topic}, {subtopic}: {k}; van de {least} a 8")
        lines.append(f"{grade}.°: " + " · ".join(row))
    state = "completo" if final else "parcial: con --final se exigen las metas"
    return report(errors, "\n".join(lines) + f"\nOK ({state}): {sum(counts.values())} preguntas")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

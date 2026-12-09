"""Verificador del encargo 01: la asignación de tema y subtema a los ítems de 10.° y 11.°.

Comprueba la forma, no el criterio: cada ítem de los dos bancos aparece una vez y en orden, y cada
nivel, tema y subtema está en las tablas cerradas del encargo. Imprime OK o la lista de errores.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "items" / "source" / "mapa_10_11" / "asignacion_existentes.json"
BANKS = (("trigonometria", "10"), ("calculo_diferencial", "11"))

MAP = {
    "10": {
        ("N1", "Ángulos y su medida"): [
            "grados y radianes",
            "arco y sector",
            "ángulo de referencia y coterminales",
            "velocidad angular",
        ],
        ("N1", "Triángulo rectángulo"): [
            "razones trigonométricas",
            "teorema de Pitágoras",
            "ángulos de elevación y depresión",
            "resolución de triángulos rectángulos",
        ],
        ("N1", "Triángulos oblicuángulos"): ["ley del seno", "ley del coseno", "área de un triángulo"],
        ("N2", "Funciones trigonométricas"): [
            "círculo unitario y signos",
            "gráficas y transformaciones",
            "modelación de fenómenos periódicos",
            "razón de cambio",
            "funciones inversas",
        ],
        ("N3", "Identidades y ecuaciones trigonométricas"): [
            "identidades fundamentales",
            "reducción al primer cuadrante",
            "suma y diferencia de ángulos",
            "ángulo doble y medio",
            "verificación de identidades",
            "ecuaciones trigonométricas",
        ],
        ("N4", "Geometría analítica y cónicas"): [
            "distancia y punto medio",
            "la recta",
            "circunferencia",
            "parábola",
            "elipse",
            "hipérbola",
            "reconocer la cónica",
            "transformaciones en el plano",
        ],
    },
    "11": {
        ("N1", "Números reales y desigualdades"): [
            "sistemas numéricos",
            "intervalos",
            "valor absoluto",
            "inecuaciones",
        ],
        ("N2", "Funciones"): [
            "dominio y rango",
            "clasificación y propiedades",
            "transformaciones de gráficas",
            "composición e inversa",
            "exponencial y logarítmica",
            "coordenadas polares",
        ],
        ("N3", "Límites y continuidad"): [
            "sucesiones y aproximación",
            "error y precisión",
            "cálculo de límites",
            "límites al infinito y asíntotas",
            "continuidad",
        ],
        ("N4", "La derivada"): [
            "tasa media e instantánea",
            "definición y recta tangente",
            "reglas de derivación",
            "regla de la cadena",
            "derivadas de funciones trascendentes",
        ],
        ("N4", "Aplicaciones de la derivada"): [
            "crecimiento y concavidad",
            "gráfica a partir de la derivada",
            "extremos y optimización",
            "movimiento y razón de cambio",
        ],
    },
}
UNIVERSITY = {
    "q27", "q28", "q31", "q33", "q34", "q36", "q38", "q40", "q82", "q85", "q103", "q106",
    "q108", "q109", "q113", "q124", "q139", "cd_q79", "cd_q80",
}  # fmt: skip
KEYS = ["id", "banco", "grado", "nivel", "tema", "subtema", "duda"]


def expected_rows():
    for bank, grade in BANKS:
        for item in json.loads((ROOT / "items" / "bank" / f"{bank}.json").read_text("utf-8")):
            yield item["id"], bank, grade


def check(rows) -> list[str]:
    errors = []
    expected = list(expected_rows())
    if len(rows) != len(expected):
        errors.append(f"{len(rows)} filas; se esperan {len(expected)}")
    for n, (row, (item_id, bank, grade)) in enumerate(zip(rows, expected), 1):
        where = f"fila {n} ({row.get('id')})"
        if list(row) != KEYS:
            errors.append(f"{where}: claves {list(row)}; se esperan {KEYS} en ese orden")
            continue
        if (row["id"], row["banco"]) != (item_id, bank):
            errors.append(f"{where}: se espera {item_id} de {bank} en esta posición")
        if row["duda"] is not None and not (isinstance(row["duda"], str) and row["duda"].strip()):
            errors.append(f"{where}: duda debe ser null o una frase")
        if item_id in UNIVERSITY:
            if row["grado"] != "universidad" or any(row[k] is not None for k in KEYS[3:6]):
                errors.append(f"{where}: está en § Universidad: grado universidad y nivel/tema/subtema null")
            continue
        if row["grado"] != grade:
            errors.append(f"{where}: grado {row['grado']!r}; se espera {grade!r}")
            continue
        subtopics = MAP[grade].get((row["nivel"], row["tema"]))
        if subtopics is None:
            errors.append(f"{where}: nivel y tema {row['nivel']!r}, {row['tema']!r} no están en la tabla")
        elif row["subtema"] not in subtopics:
            errors.append(f"{where}: subtema {row['subtema']!r} no es de {row['tema']!r}")
    return errors


def main() -> int:
    if not OUT.exists():
        print(f"Falta {OUT.relative_to(ROOT)}")
        return 1
    errors = check(json.loads(OUT.read_text("utf-8")))
    for error in errors:
        print(error)
    if errors:
        return 1
    rows = json.loads(OUT.read_text("utf-8"))
    doubts = sum(1 for row in rows if row["duda"])
    print(f"OK: {len(rows)} filas, {doubts} con duda")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Verificador del encargo 09: preguntas difíciles y que no son rutina en los subtemas heredados de 11.°.

Mismas reglas que el encargo 08 (las aplica `check_encargo_08.coverage`), con los subtemas de 11.°
y sus archivos (`calidad_funciones_nn`, `calidad_limites_nn`, `calidad_derivada_nn`,
`calidad_aplicaciones_nn`). La forma la revisa el verificador del 03. Imprime OK o la lista de
errores.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_encargo_08 import run  # noqa: E402

# MAPA_CONTENIDO_10_11.md § 4, prioridad 3, contado en los bancos el 2026-12-11 (con la demanda
# del encargo 07). Por subtema: (preguntas que escribes, cuántas de ellas con 1100 o más).
QUOTAS = {
    "Funciones": {
        "dominio y rango": (2, 1), "clasificación y propiedades": (2, 1),
        "composición e inversa": (2, 1),
    },
    "Límites y continuidad": {
        "cálculo de límites": (2, 1), "límites al infinito y asíntotas": (2, 1),
        "continuidad": (2, 1),
    },
    "La derivada": {
        "definición y recta tangente": (3, 1), "reglas de derivación": (2, 1),
        "regla de la cadena": (3, 2), "derivadas de funciones trascendentes": (3, 2),
    },
    "Aplicaciones de la derivada": {
        "crecimiento y concavidad": (3, 1), "extremos y optimización": (2, 0),
        "movimiento y razón de cambio": (2, 0),
    },
}  # fmt: skip
SLUGS = ("calidad_funciones", "calidad_limites", "calidad_derivada", "calidad_aplicaciones")


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], "09", SLUGS, QUOTAS))

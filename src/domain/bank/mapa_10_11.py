"""Spec 008 delivery RG: the closed lists of the 10.° content map (owner, 2026-12-08;
Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 5).

The course `trigonometria` («Trigonometría y Geometría Analítica») has four levels, one per school
term, and six topics; a topic carries the rating (spec 008 T), a subtopic is only for the study
report. The lists are closed: an item that fits none is a doubt for the planner, never a new
subtopic. Pure: no I/O.
"""

from __future__ import annotations

TRIGONOMETRIA = "trigonometria"

# topic → its subtopics, in the map's order (level N1 … N4).
TRIGONOMETRIA_TOPICS: dict[str, tuple[str, ...]] = {
    "Ángulos y su medida": (
        "grados y radianes",
        "arco y sector",
        "ángulo de referencia y coterminales",
        "velocidad angular",
    ),
    "Triángulo rectángulo": (
        "razones trigonométricas",
        "teorema de Pitágoras",
        "ángulos de elevación y depresión",
        "resolución de triángulos rectángulos",
    ),
    "Triángulos oblicuángulos": ("ley del seno", "ley del coseno", "área de un triángulo"),
    "Funciones trigonométricas": (
        "círculo unitario y signos",
        "gráficas y transformaciones",
        "modelación de fenómenos periódicos",
        "razón de cambio",
        "funciones inversas",
    ),
    "Identidades y ecuaciones trigonométricas": (
        "identidades fundamentales",
        "reducción al primer cuadrante",
        "suma y diferencia de ángulos",
        "ángulo doble y medio",
        "verificación de identidades",
        "ecuaciones trigonométricas",
    ),
    "Geometría analítica y cónicas": (
        "distancia y punto medio",
        "la recta",
        "circunferencia",
        "parábola",
        "elipse",
        "hipérbola",
        "reconocer la cónica",
        "transformaciones en el plano",
    ),
}


def map_problem(topic: object, subtopic: object) -> str | None:
    """None when (topic, subtopic) is on the 10.° map; otherwise what is wrong."""
    if topic not in TRIGONOMETRIA_TOPICS:
        return f"tema {topic!r} no está en el mapa de 10.°"
    if subtopic not in TRIGONOMETRIA_TOPICS[topic]:
        return f"subtema {subtopic!r} no está en la lista cerrada de «{topic}»"
    return None

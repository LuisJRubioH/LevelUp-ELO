"""Spec 008 deliveries RG and PC: the closed lists of the 10.° and 11.° content map (owner,
2026-12-08; Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 5).

The course `trigonometria` («Trigonometría y Geometría Analítica», 10.°) has four levels, one per
school term, and six topics; `precalculo_calculo` («Precálculo y cálculo», 11.°) four levels and
five topics. A topic carries the rating (spec 008 T), a subtopic is only for the study report. The
lists are closed: an item that fits none is a doubt for the planner, never a new subtopic. Pure:
no I/O.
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


PRECALCULO = "precalculo_calculo"

# The 11.° course (spec 008 PC): topic → its subtopics, in the map's order (level N1 … N4).
PRECALCULO_TOPICS: dict[str, tuple[str, ...]] = {
    "Números reales y desigualdades": (
        "sistemas numéricos",
        "intervalos",
        "valor absoluto",
        "inecuaciones",
    ),
    "Funciones": (
        "dominio y rango",
        "clasificación y propiedades",
        "transformaciones de gráficas",
        "composición e inversa",
        "exponencial y logarítmica",
        "coordenadas polares",
    ),
    "Límites y continuidad": (
        "sucesiones y aproximación",
        "error y precisión",
        "cálculo de límites",
        "límites al infinito y asíntotas",
        "continuidad",
    ),
    "La derivada": (
        "tasa media e instantánea",
        "definición y recta tangente",
        "reglas de derivación",
        "regla de la cadena",
        "derivadas de funciones trascendentes",
    ),
    "Aplicaciones de la derivada": (
        "crecimiento y concavidad",
        "gráfica a partir de la derivada",
        "extremos y optimización",
        "movimiento y razón de cambio",
    ),
}

ESTADISTICA_10 = "estadistica_10"
ESTADISTICA_11 = "estadistica_11"

# The two Colegio statistics courses (spec 008 ES; Implementacion/MAPA_ESTADISTICA_10_11.md § 3):
# one topic per level, N1 … N4, as the school's statistics sheets have one term each.
ESTADISTICA_10_TOPICS: dict[str, tuple[str, ...]] = {
    "Población, muestra y lectura de datos": (
        "población, muestra y variables",
        "métodos de muestreo",
        "tablas de frecuencia y gráficos",
        "lectura crítica de estudios y gráficos",
    ),
    "Medidas de tendencia central": (
        "media, mediana y moda",
        "media ponderada y datos agrupados",
        "carácter relativo de las medidas",
    ),
    "Posición y dispersión": (
        "cuartiles, percentiles y diagrama de caja",
        "rango, varianza y desviación estándar",
        "comparar distribuciones",
    ),
    "Probabilidad y experimentos aleatorios": (
        "espacio muestral y probabilidad clásica",
        "probabilidad frecuencial y simulación",
        "conteo básico",
        "unión, complemento y diagramas de Venn",
    ),
}

ESTADISTICA_11_TOPICS: dict[str, tuple[str, ...]] = {
    "Diseño de estudios y estimación": (
        "diseño de un estudio",
        "estimación y margen de error",
        "validez de las conclusiones",
    ),
    "Técnicas de conteo": (
        "permutaciones",
        "combinaciones",
        "con y sin reemplazo",
        "probabilidad con conteo",
    ),
    "Probabilidad condicional y variable aleatoria": (
        "probabilidad condicional",
        "independencia",
        "variable aleatoria y valor esperado",
        "binomial y noción de normal",
    ),
    "Correlación y regresión": (
        "diagramas de dispersión",
        "coeficiente de variación",
        "covarianza y correlación",
        "recta de regresión y causalidad",
    ),
}

# Each mapped course: its grade and its closed lists.
MAPS: dict[str, tuple[str, dict[str, tuple[str, ...]]]] = {
    TRIGONOMETRIA: ("10.°", TRIGONOMETRIA_TOPICS),
    PRECALCULO: ("11.°", PRECALCULO_TOPICS),
    ESTADISTICA_10: ("Estadística 10.°", ESTADISTICA_10_TOPICS),
    ESTADISTICA_11: ("Estadística 11.°", ESTADISTICA_11_TOPICS),
}


# Spec 008 DE: the entry diagnostic of 10.° and 11.° (owner, 2026-12-24). What a student brings
# from the grade before is not on the course's map, so these topics hold only items reserved for a
# teacher's template (FR-035): never practised, rated or on the route; a template's results read
# them as areas. Topic → its subtopics.
ENTRY_PREFIX = "Entrada: "

ENTRY_TOPICS: dict[str, dict[str, tuple[str, ...]]] = {
    TRIGONOMETRIA: {
        "Entrada: álgebra y fracciones": (
            "ecuación lineal",
            "despejar en una fórmula",
            "suma de fracciones",
        ),
        "Entrada: proporcionalidad y semejanza": (
            "regla de tres",
            "razón entre lados",
            "triángulos semejantes",
        ),
        "Entrada: ángulos y triángulos": (
            "suma de ángulos de un triángulo",
            "teorema de Pitágoras",
            "longitud de la circunferencia",
        ),
        "Entrada: plano cartesiano y funciones": (
            "cuadrantes",
            "pendiente de una recta",
            "evaluar una función",
        ),
    },
    PRECALCULO: {
        "Entrada: álgebra": (
            "factorización",
            "simplificar una fracción algebraica",
            "ecuación cuadrática",
        ),
        "Entrada: potencias y raíces": (
            "leyes de los exponentes",
            "exponente negativo",
            "exponente fraccionario",
        ),
        "Entrada: funciones y rectas": (
            "ecuación de la recta",
            "evaluar con una expresión",
            "rectas perpendiculares",
        ),
        "Entrada: trigonometría": (
            "razones trigonométricas",
            "valores notables",
            "grados y radianes",
        ),
    },
}


def map_problem(
    topic: object, subtopic: object, course: str = TRIGONOMETRIA, reserved: bool = False
) -> str | None:
    """None when (topic, subtopic) is on the map of `course` — or, for an item reserved for
    templates, on the course's entry topics (spec 008 DE); otherwise what is wrong."""
    grade, topics = MAPS[course]
    entry = ENTRY_TOPICS.get(course, {})
    if topic in entry:
        if not reserved:
            return f"el tema {topic!r} es del diagnóstico de entrada: solo para ítems reservados"
        if subtopic not in entry[topic]:
            return f"subtema {subtopic!r} no está en la lista cerrada de «{topic}»"
        return None
    if topic not in topics:
        return f"tema {topic!r} no está en el mapa de {grade}"
    if subtopic not in topics[topic]:
        return f"subtema {subtopic!r} no está en la lista cerrada de «{topic}»"
    return None

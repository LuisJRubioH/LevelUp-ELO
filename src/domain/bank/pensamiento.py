"""
Spec 006 delivery IF (FR-103): the mathematical thinking («pensamiento», MEN's Estándares Básicos
de Competencias) an item's topic belongs to, for the institutions' report.

The bank records a topic per item, not a thinking. This table reads the topic: a topic that already
names a thinking (EPA8's «Pensamiento numérico») is that thinking; otherwise the first rule whose
words appear in the topic decides, in the order below. Logic, sets and invariants — frequent in the
olympiad, absent from MEN's five — are reported apart as «Razonamiento lógico». A topic no rule
reads is «Sin clasificar». The committee reviews this table; a test pins that every topic of the
olympiad banks is classified. Pure: no I/O.
"""

from __future__ import annotations

import unicodedata

NUMERICO = "Pensamiento numérico"
ESPACIAL = "Pensamiento espacial"
METRICO = "Pensamiento métrico"
ALEATORIO = "Pensamiento aleatorio"
VARIACIONAL = "Pensamiento variacional"
LOGICO = "Razonamiento lógico"
SIN_CLASIFICAR = "Sin clasificar"

PENSAMIENTOS = (NUMERICO, ESPACIAL, METRICO, ALEATORIO, VARIACIONAL, LOGICO)


def _plain(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")


# In order: the first rule with a word in the topic decides.
_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    # A few topics whose words would read wrong further down.
    (VARIACIONAL, ("serie", "progresion", "telescop")),
    # The 10.° map's trigonometric functions and identities (spec 008 RG) are functions and
    # equations, though their names say «trigonométric».
    (VARIACIONAL, ("funciones trigonometricas", "identidades y ecuaciones trigonometricas")),
    # The 11.° map's limits and derivatives (spec 008 PC) are processes of variation.
    (VARIACIONAL, ("limite", "derivada")),
    (
        NUMERICO,
        ("modular", "valor posicional", "conteo posicional", "con fracciones", "cuantitativ"),
    ),
    (LOGICO, ("logica", "logico", "conjunto", "invariante", "deduccion", "principio del palomar")),
    (
        ALEATORIO,
        (
            "conteo",
            "combina",
            "permuta",
            "probabil",
            "estadistic",
            "media",
            "mediana",
            "moda",
            "binomial",
            "azar",
            "datos",
            "frecuencia",
            "factorial",
            "promedio",
            "inclusion",
            "multiplicativo",
        ),
    ),
    (
        METRICO,
        (
            "area",
            "volumen",
            "perimetro",
            "medida",
            "medicion",
            "longitud",
            "distancia",
            "unidades",
            "calendario",
            "tiempo",
            "velocidad",
        ),
    ),
    (
        ESPACIAL,
        (
            "geometr",
            "angulo",
            "triangul",
            "poligon",
            "circul",
            "circunferencia",
            "colineal",
            "recta",
            "plano",
            "coordenad",
            "vector",
            "simetr",
            "transformacion",
            "cuadrilater",
            "solido",
            "trigonometr",
            "seno",
            "coseno",
            "pitagor",
        ),
    ),
    (
        VARIACIONAL,
        (
            "ecuacion",
            "inecuacion",
            "desigualdad",
            "funcion",
            "polinom",
            "factoriz",
            "algebr",
            "expresion",
            "identidad",
            "sucesion",
            "patron",
            "logaritm",
            "exponen",
            "radical",
            "proporcion",
            "variacion",
            "cuadrado",
            "cuadratic",
            "regla de tres",
            "razones",
            "tasa",
            "inverso",
            "sumas",
            "productos notables",
            "binomio",
            "monomio",
            "optimizacion",
            "sistemas",
        ),
    ),
    (
        NUMERICO,
        (
            "aritmetic",
            "fraccion",
            "divisib",
            "divisor",
            "primo",
            "mcd",
            "mcm",
            "numero",
            "digito",
            "paridad",
            "potencia",
            "raiz",
            "decimal",
            "operacion",
            "modular",
            "porcentaje",
            "multiplo",
            "entero",
            "racional",
            "irracional",
            "real",
            "complejo",
            "orden",
            "cifra",
            "residuo",
        ),
    ),
)


def pensamiento_of(topic: str | None) -> str:
    """The thinking of an item's topic, `SIN_CLASIFICAR` when no rule reads it."""
    if not topic:
        return SIN_CLASIFICAR
    plain = _plain(topic)
    for name in PENSAMIENTOS[:5]:
        if _plain(name) in plain:
            return name
    for name, words in _RULES:
        if any(word in plain for word in words):
            return name
    return SIN_CLASIFICAR

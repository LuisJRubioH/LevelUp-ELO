"""Spec 003 G1: graph items written for the tests (the routes' nodes are content, Out of Scope),
and a helper that adds them to a real node of the catalogue for the length of one test."""

from copy import deepcopy

POINT_ITEM = {
    "id": "G01",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Ubica el faro: 3 km al este y 2 km al sur del puerto.",
    "hints": {
        "n1": "Primero el este.",
        "n2": "Luego el sur.",
        "n3": "Este es x; sur es y negativa.",
    },
    "graph": {
        "variant": "point",
        "view": {"x": [-5, 5], "y": [-5, 5], "step": [1, 1]},
        "handles": [{"id": "A", "label": "Faro"}],
    },
    "reference": [3, -2],
    "tolerance": 0.25,
    "named_errors": [
        {
            "answer": [-2, 3],
            "misconception": "invierte_coordenadas_punto",
            "feedback": "coordenadas_invertidas",
        },
        {
            "answer": [3, 2],
            "misconception": "ignora_signo_coordenada_punto",
            "feedback": "signo_de_la_coordenada",
        },
    ],
}

TWO_POINTS_ITEM = {
    "id": "G02",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Marca los dos cortes de la parábola con el eje x.",
    "hints": {"n1": "y vale cero.", "n2": "Resuelve.", "n3": "Son x = −1 y x = 3."},
    "graph": {
        "variant": "point",
        "view": {"x": [-5, 5], "y": [-5, 5], "step": [1, 1]},
        "handles": [{"id": "A", "label": "Corte 1"}, {"id": "B", "label": "Corte 2"}],
        "any_order": True,
    },
    "reference": [-1, 0, 3, 0],
    "tolerance": 0.25,
}

# y = 2·sin(2x) + 1 through six visible measurements; the period is π.
CURVE_ITEM = {
    "id": "G03",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Ajusta la onda para que pase por las seis mediciones.",
    "hints": {"n1": "Mira la altura.", "n2": "Mira cada cuánto se repite.", "n3": "A = 2, B = 2."},
    "graph": {
        "variant": "curve",
        "view": {"x": ["-pi/2", "2pi"], "y": [-3, 5], "step": ["pi/4", 1]},
        "family": "sine",
        "params": [
            {"name": "A", "label": "Altura", "range": [0, 4], "step": 0.5, "start": 1},
            {"name": "B", "label": "Frecuencia", "range": [0.5, 3], "step": 0.5, "start": 1},
            {
                "name": "C",
                "label": "Corrimiento",
                "range": ["-2pi", "2pi"],
                "step": "pi/6",
                "start": 0,
            },
            {"name": "D", "label": "Nivel medio", "range": [-3, 3], "step": 0.5, "start": 0},
        ],
        "data": [[0, 1], ["pi/4", 3], ["pi/2", 1], ["3pi/4", -1], ["pi", 1], ["5pi/4", 3]],
        "display_tolerance": 0.2,
    },
    "reference": [2, 2, 0, 1],
    "tolerance": 0.15,
    "named_errors": [
        {
            "answer": [2, 0.5, 0, 1],
            "misconception": "confunde_periodo_con_frecuencia_seno",
            "feedback": "periodo_y_frecuencia",
        }
    ],
}

# y = x² at (1, 1): the tangent's slope is 2; the secant to (2, 4) has slope 3.
TANGENT_ITEM = {
    "id": "G04",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Gira la recta hasta que toque la curva solo en el punto marcado.",
    "hints": {"n1": "Acércate al punto.", "n2": "Mira la pendiente.", "n3": "Es 2."},
    "graph": {
        "variant": "tangent",
        "view": {"x": [-3, 3], "y": [-2, 6], "step": [1, 1]},
        "family": "quadratic",
        "fixed": [1, 0, 0],
        "at": 1,
        "slope_step": 0.5,
        "slope_range": [-6, 6],
    },
    "reference": [2],
    "tolerance": 0.25,
    "named_errors": [
        {
            "answer": [3],
            "misconception": "usa_la_secante_como_tangente",
            "feedback": "secante_no_tangente",
        }
    ],
}

EXPLORE_GRAPH = {
    "variant": "explore",
    "prompt": "Mueve la frecuencia y mira qué le pasa a la onda.",
    "view": {"x": ["-pi", "2pi"], "y": [-3, 3], "step": ["pi/2", 1]},
    "family": "sine",
    "params": [
        {"name": "A", "label": "Altura", "range": [0, 3], "step": 0.5, "start": 1},
        {"name": "B", "label": "Frecuencia", "range": [0.5, 4], "step": 0.5, "start": 1},
        {"name": "C", "label": "Corrimiento", "range": ["-pi", "pi"], "step": "pi/6", "start": 0},
        {"name": "D", "label": "Nivel medio", "range": [-2, 2], "step": 0.5, "start": 0},
    ],
}

FEEDBACK = {
    "coordenadas_invertidas": "Pusiste primero el sur: la primera coordenada es el este (x).",
    "signo_de_la_coordenada": "Hacia el sur la y es negativa.",
    "periodo_y_frecuencia": "La onda se repite cada π: B es cuántas veces cabe en 2π.",
    "secante_no_tangente": "Esa recta corta la curva en otro punto: es una secante.",
}

ITEMS = [POINT_ITEM, TWO_POINTS_ITEM, CURVE_ITEM, TANGENT_ITEM]
NODE = "PREALG-N1-B04-NATURALES-CONTAR"


def add_graph_items(monkeypatch, node_id=NODE, items=ITEMS, explore=EXPLORE_GRAPH):
    """Add the items to the node's practice, and the exploration graph, until the test ends."""
    from src.domain.learning import prealgebra

    lesson = prealgebra._LESSONS[node_id]
    content = deepcopy(lesson["content"])
    content["practice"] = [*content["practice"], *deepcopy(items)]
    content["feedback"] = {**content["feedback"], **FEEDBACK}
    if explore is not None:
        content["explore_graph"] = deepcopy(explore)
    monkeypatch.setitem(lesson, "content", content)
    monkeypatch.setitem(lesson, "interactions", list(lesson["interactions"]))
    monkeypatch.setattr(prealgebra, "_INTERACTION_RULES", dict(prealgebra._INTERACTION_RULES))
    prealgebra._register_mixed_interactions(node_id, "naturales", deepcopy(items))
    return [f"{node_id}-{item['id']}" for item in items]

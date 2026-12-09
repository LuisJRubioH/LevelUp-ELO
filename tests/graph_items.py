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

# ── G2 ──────────────────────────────────────────────────────────────────────────────────

# (x − 1)²/16 + (y + 1)²/4 = 1: centre (1, −1), a = 4, b = 2.
ELLIPSE_ITEM = {
    "id": "G05",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Atrapa la elipse $\\dfrac{(x-1)^2}{16}+\\dfrac{(y+1)^2}{4}=1$.",
    "hints": {"n1": "Empieza por el centro.", "n2": "a va con x.", "n3": "a = 4, b = 2."},
    "graph": {
        "variant": "conic",
        "view": {"x": [-6, 6], "y": [-5, 5], "step": [1, 1]},
        "conic": "ellipse",
    },
    "reference": [1, -1, 4, 2],
    "tolerance": 0.25,
    "named_errors": [
        {
            "answer": [1, -1, 2, 4],
            "misconception": "intercambia_semiejes_elipse",
            "feedback": "semiejes_intercambiados",
        }
    ],
}

# y = x²: vertex (0, 0), p = 1/4.
PARABOLA_ITEM = {
    "id": "G06",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Ubica el vértice y el foco de $y = x^2$.",
    "hints": {"n1": "El vértice es el punto más bajo.", "n2": "$x^2 = 4py$.", "n3": "$p = 1/4$."},
    "graph": {
        "variant": "conic",
        "view": {"x": [-4, 4], "y": [-2, 6], "step": [1, 1]},
        "conic": "parabola",
        "orientation": "vertical",
        "p_step": 0.25,
    },
    "reference": [0, 0, 0.25],
    "tolerance": 0.1,
    "named_errors": [
        {"answer": [0, 0, 1], "misconception": "confunde_p_con_4p_parabola", "feedback": "p_y_4p"}
    ],
}

# Five measurements around y = 2x + 1.
MODEL_ITEM = {
    "id": "G07",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Ajusta la recta a las mediciones: que la distancia media sea la menor posible.",
    "hints": {"n1": "Mira la tendencia.", "n2": "¿Cuánto sube por cada paso?", "n3": "m ≈ 2."},
    "graph": {
        "variant": "model",
        "view": {"x": [-1, 5], "y": [-1, 10], "step": [1, 1]},
        "family": "linear",
        "params": [
            {"name": "m", "label": "Pendiente", "range": [-3, 3], "step": 0.1, "start": 0},
            {"name": "b", "label": "Corte", "range": [-5, 5], "step": 0.5, "start": 0},
        ],
        "data": [[0, 1.1], [1, 2.9], [2, 5.2], [3, 6.8], [4, 9.1]],
    },
    "reference": [2, 1],
    "tolerance": 0.3,
    "named_errors": [
        {
            "answer": [1, 2],
            "misconception": "intercambia_pendiente_y_corte",
            "feedback": "pendiente_y_corte",
        }
    ],
}

# f(x) = (x − 1)² − 1; f′(x) = 2(x − 1) at x = −1 … 3.
DERIVATIVE_ITEM = {
    "id": "G08",
    "kind": "graph",
    "tipo": "estandar",
    "prompt": "Dibuja la derivada: sube o baja cada punto hasta la pendiente de la curva.",
    "hints": {
        "n1": "¿Dónde sube la curva?",
        "n2": "En el vértice la pendiente es 0.",
        "n3": "Es una recta.",
    },
    "graph": {
        "variant": "derivative",
        "view": {"x": [-2, 4], "y": [-5, 5], "step": [1, 1]},
        "family": "quadratic",
        "fixed": [1, 1, -1],
        "xs": [-1, 0, 1, 2, 3],
    },
    "reference": [-4, -2, 0, 2, 4],
    "tolerance": 0.5,
    "named_errors": [
        {
            "answer": [3, 0, -1, 0, 3],
            "misconception": "dibuja_la_funcion_no_su_derivada",
            "feedback": "eso_es_f",
        }
    ],
}

G2_ITEMS = [ELLIPSE_ITEM, PARABOLA_ITEM, MODEL_ITEM, DERIVATIVE_ITEM]

FEEDBACK = {
    "coordenadas_invertidas": "Pusiste primero el sur: la primera coordenada es el este (x).",
    "signo_de_la_coordenada": "Hacia el sur la y es negativa.",
    "periodo_y_frecuencia": "La onda se repite cada π: B es cuántas veces cabe en 2π.",
    "secante_no_tangente": "Esa recta corta la curva en otro punto: es una secante.",
    "semiejes_intercambiados": "El semieje horizontal va bajo la x: es a = 4.",
    "p_y_4p": "En $x^2 = 4py$, el número junto a y es 4p, no p.",
    "pendiente_y_corte": "La pendiente es lo que sube por cada paso; el corte, dónde empieza.",
    "eso_es_f": "Esa es la curva misma: la derivada dice qué tan inclinada está.",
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

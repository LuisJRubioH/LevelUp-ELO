"""Q00 · La casa de los quipus — hub de aterrizaje del nivel de ecuaciones (Perú).

No es una lección: es la antesala del nivel de ecuaciones. KatIA llega a los Andes
desde la ciudad de los dos calendarios, donde aprendió a reescribir fracciones
algebraicas sin cambiar su valor. Aquí la pregunta da la vuelta: ya no se trata de
reescribir una expresión, sino de averiguar qué valor hace que dos lados valgan lo
mismo.

El vínculo con el lugar es el quipu: en algunos quipus una cuerda registra el total
de un grupo de colgantes, y lo que marca esa cuerda tiene que ser igual a lo que
suman las de abajo. Dos lados que valen lo mismo. Es ambientación: el Tawantinsuyu
es del siglo XV y comienzos del XVI, y nada de lo que aquí se calcula pretende ser
una cuenta inca documentada.

Guía: Kusi. Cuatro salas, una por nodo; cada tarjeta lleva el nombre exacto de la
sala. Se pinta con el renderer de hub por tarjetas, el mismo del Papiro y de la
Casa de la Sabiduría.
"""

NODE_ID = "ALG-Q00-CASA-DE-LOS-QUIPUS"

# Una sala por nodo. `node_id` apunta al nodo; `destination` es su sala, idéntica.
CARDS = [
    {
        "id": "Q1",
        "concept": "ecuacion_e_identidad",
        "symbol": r"x+7=19",
        "node_id": "ALG-N5-Q01-ECUACION-E-IDENTIDAD",
        "destination": "La cuerda madre",
        "teaser": "Saber cuándo una igualdad esconde un número y cuándo no esconde ninguno.",
    },
    {
        "id": "Q2",
        "concept": "ecuaciones_lineales",
        "symbol": r"3x+5=20",
        "node_id": "ALG-N5-Q02-ECUACIONES-LINEALES",
        "destination": "El depósito de maíz",
        "teaser": "Deshacer lo que se le hizo a la incógnita, al revés y en los dos lados.",
    },
    {
        "id": "Q3",
        "concept": "incognita_a_ambos_lados",
        "symbol": r"5x-3=2x+9",
        "node_id": "ALG-N5-Q03-INCOGNITA-A-AMBOS-LADOS",
        "destination": "El puente colgante",
        "teaser": "Reunir la incógnita de las dos orillas sin perder un signo al cruzar.",
    },
    {
        "id": "Q4",
        "concept": "ecuaciones_con_fracciones",
        "symbol": r"\dfrac{x}{2}+\dfrac{x}{3}=5",
        "node_id": "ALG-N5-Q04-ECUACIONES-CON-FRACCIONES",
        "destination": "Las terrazas de cultivo",
        "teaser": "Quitar denominadores y desconfiar del número que anula uno.",
    },
]

CONTENT = {
    "kind": "level_hub_cards",
    "level": "Módulo de Álgebra · Perú",
    "title": "La casa de los quipus",
    "welcome_text": (
        "La ciudad de los dos calendarios quedó atrás. Allí reescribiste fracciones "
        "algebraicas de mil formas sin cambiar lo que valían. KatIA siguió hacia el sur, "
        "hasta los Andes, y aquí la pregunta da la vuelta: ya no se trata de reescribir una "
        "expresión, sino de averiguar qué número hace que dos lados valgan lo mismo."
    ),
    "scene_text": (
        "En el Tawantinsuyu, el estado inca, las cuentas se guardaban en quipus: cuerdas de "
        "algodón o de lana de las que cuelgan otras cuerdas con nudos, y cada nudo vale "
        "según la altura a la que está. En esta casa Kusi guarda los registros del valle. "
        "En algunos quipus hay una cuerda que lleva el total de un grupo de colgantes: lo "
        "que marca tiene que ser igual a lo que suman las de abajo. Cuando una colgante se "
        "deshilacha, hay que averiguar cuánto marcaba. Eso es una ecuación."
    ),
    "image": "/leccion/12-alg-n5-peru/q00-hub-quipus-katia.webp",
    "cards_hint": "Abre las cuatro salas de la casa",
    "cards_aria": "Salas de la casa de los quipus",
    "card_cta": "Entrar",
    "gating_label": "Para salir de la casa",
    "finish_label": "Ir a la cuerda madre",
    "card_closed_hint": "Toca la sala para ver qué se aprende dentro.",
    "icebreaker": {
        "title": "Antes de abrir las salas",
        "intro": (
            "Tres preguntas para calentar. No se califican y no bloquean nada: solo quiero "
            "ver desde dónde partimos."
        ),
        "items": [
            {
                "id": "ICE1",
                "kind": "numeric",
                "image_slot": True,
                "image": "/leccion/12-alg-n5-peru/q00-ice1-cuerda-total.webp",
                "prompt": (
                    "Una cuerda del total tiene que marcar lo que suman sus tres colgantes: 23, "
                    "15 y 12. ¿Cuánto marca?"
                ),
                "expr": r"23+15+12",
                "answer": "50",
            },
            {
                "id": "ICE2",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/12-alg-n5-peru/q00-ice2-colgante-deshilachada.webp",
                "prompt": (
                    "Otra cuerda del total marca 40. Dos de sus colgantes marcan 25 y 9, y la "
                    "tercera se deshilachó. ¿Cuánto marcaba la tercera?"
                ),
                "options": [
                    {"id": "back", "text": "6, lo que les falta a 25 y 9 para llegar a 40"},
                    {"id": "sum", "text": "74, sumando todo lo que se ve"},
                    {"id": "unknown", "text": "No se puede saber: la cuerda se perdió"},
                ],
                "expected": "back",
            },
            {
                "id": "ICE3",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/12-alg-n5-peru/q00-ice3-dos-cuerdas.webp",
                "prompt": (
                    "Un quipu cuadra. Si a la cuerda del total y a una de sus colgantes se les "
                    "añade el mismo valor, 10, ¿sigue cuadrando?"
                ),
                "options": [
                    {"id": "yes", "text": "Sí: los dos lados crecieron lo mismo"},
                    {"id": "no", "text": "No: el total ya no coincide"},
                    {"id": "depends", "text": "Depende de a qué colgante se le añada"},
                ],
                "expected": "yes",
            },
        ],
    },
    "advance_text": (
        "Empieza por la cuerda madre. Antes de buscar el número que falta conviene saber si "
        "de verdad falta alguno."
    ),
    "gating": {"rule": "all_cards_opened", "cards_required": 4},
    "cards": CARDS,
    "feedback": {
        "correct": "¡Correcto!",
        "default": "Mira los dos lados por separado antes de responder.",
        "card_opened": "Sala abierta.",
        "fb_hub_ice2_sum": (
            "74 es todo lo que se ve junto, pero la cuerda del total marca 40. → ¿Cuánto les "
            "falta a 25 y 9 para llegar a 40?"
        ),
        "fb_hub_ice2_unknown": (
            "La colgante se perdió, pero el total la recuerda: 25 + 9 + lo que falta = 40. → "
            "¿Qué número completa la suma?"
        ),
        "fb_hub_ice3_no": (
            "El total creció 10 y la suma de las colgantes también creció 10. → Si los dos "
            "lados valían lo mismo y crecen lo mismo, ¿qué pasa?"
        ),
        "fb_hub_ice3_depends": (
            "Da igual cuál: cualquier colgante que crezca 10 hace crecer 10 la suma. → Lo que "
            "importa es que los dos lados crezcan igual."
        ),
    },
    "validation_status": "F5_Q00_hub",
}

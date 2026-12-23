"""W00 · El puerto de las canoas — hub de aterrizaje del nivel de inecuaciones.

No es una lección: es la antesala de ALG-N6, en las islas del sudeste asiático. Viene
después de Perú, donde una ecuación era un quipu en equilibrio: dos lados que valen lo
mismo y un solo valor que los iguala. Aquí la pregunta cambia de «¿cuánto vale?» a
«¿cabe?», y la respuesta deja de ser un número para ser un tramo de la recta.

El vínculo con el lugar es la carga máxima pintada en el costado de cada canoa: «no más
de» es ≤. Las canoas con balancín y el comercio del clavo y la nuez moscada entre las
islas son ambientación; no se dan fechas ni cifras históricas.

Cada tarjeta abre una sala del puerto. Guía: Malaya.
Se pinta con el renderer de hub por tarjetas, el mismo del Papiro y de la Casa de la
Sabiduría.
"""

NODE_ID = "ALG-W00-PUERTO-DE-LAS-CANOAS"

# Una sala por nodo. `node_id` apunta al nodo; `destination` repite su sala.
CARDS = [
    {
        "id": "W1",
        "concept": "desigualdades_e_intervalos",
        "symbol": r"(2,\,+\infty)",
        "node_id": "ALG-N6-I01-DESIGUALDADES-E-INTERVALOS",
        "destination": "El muelle de las mareas",
        "teaser": "Leer en un poste marcado qué niveles del agua cuentan, y si la marca misma cuenta.",
    },
    {
        "id": "W2",
        "concept": "inecuaciones_lineales",
        "symbol": r"-2x>10",
        "node_id": "ALG-N6-I02-INECUACIONES-LINEALES",
        "destination": "El astillero",
        "teaser": "Despejar como en una ecuación, con una regla nueva que le da la vuelta al sentido.",
    },
    {
        "id": "W3",
        "concept": "inecuaciones_dobles",
        "symbol": r"2<p-1\le 8",
        "node_id": "ALG-N6-I03-INECUACIONES-DOBLES",
        "destination": "El paso entre arrecifes",
        "teaser": "Cruzar un canal con un límite a cada lado, sin soltar ninguno de los dos.",
    },
    {
        "id": "W4",
        "concept": "problemas_con_inecuaciones",
        "symbol": r"180+25x\le 500",
        "node_id": "ALG-N6-I04-PROBLEMAS-DE-CARGA",
        "destination": "La bodega de la canoa",
        "teaser": "Convertir «como máximo» en una cuenta y decidir cuántos sacos suben de verdad.",
    },
]

CONTENT = {
    "kind": "level_hub_cards",
    "level": "Módulo de Álgebra · Islas del sudeste asiático",
    "title": "El puerto de las canoas",
    "welcome_text": (
        "En la casa de los quipus aprendiste a buscar el valor que deja dos lados iguales: "
        "una ecuación, una sola respuesta. KatIA dejó Perú y cruzó el océano hasta las islas "
        "del sudeste asiático. Aquí casi nada tiene que ser exacto. Lo que se pregunta en el "
        "puerto es si algo cabe, y eso casi nunca tiene una sola respuesta."
    ),
    "scene_text": (
        "En el puerto atracan canoas con balancín que van de isla en isla con clavo y nuez "
        "moscada. Malaya lleva el registro del puerto, y cada canoa lleva pintada en el "
        "costado su carga máxima. Nadie pregunta cuánto pesa exactamente lo que se sube: "
        "pregunta si pasa de la marca. Para eso hay que saber leer una marca, despejar una "
        "cuenta sin que el sentido quede al revés, cruzar entre dos límites y contar sacos "
        "enteros."
    ),
    "image": "/leccion/13-alg-n6-islas/w00-hub-puerto-katia.webp",
    "cards_hint": "Abre las cuatro salas del puerto",
    "cards_aria": "Salas del puerto de las canoas",
    "card_cta": "Entrar",
    "gating_label": "Para recorrer el puerto",
    "finish_label": "Bajar al muelle de las mareas",
    "card_closed_hint": "Toca la sala para ver qué se aprende en ella.",
    "icebreaker": {
        "title": "Antes de recorrer el puerto",
        "intro": (
            "Tres preguntas para calentar. No se califican y no bloquean nada: solo quiero "
            "ver desde dónde partimos."
        ),
        "items": [
            {
                "id": "ICE1",
                "kind": "numeric",
                "image_slot": True,
                "image": "/leccion/13-alg-n6-islas/w00-ice1-marca-casco.webp",
                "prompt": (
                    "Una canoa puede llevar 200 kg y ya lleva 130 kg. ¿Cuántos kilos más le "
                    "caben, como mucho?"
                ),
                "expr": r"200-130",
                "answer": "70",
            },
            {
                "id": "ICE2",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/13-alg-n6-islas/w00-ice2-balanza.webp",
                "prompt": "¿Cuál de estos avisos del puerto tiene UNA sola respuesta?",
                "options": [
                    {"id": "exact", "text": "«La canoa lleva exactamente 70 kg más»"},
                    {"id": "max", "text": "«A la canoa le caben como mucho 70 kg más»"},
                    {"id": "both", "text": "Los dos tienen una sola respuesta: 70"},
                ],
                "expected": "exact",
                "feedback_by_option": {
                    "exact": "correct",
                    "max": "fb_hub_ice2_max",
                    "both": "fb_hub_ice2_both",
                },
            },
            {
                "id": "ICE3",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/13-alg-n6-islas/w00-ice3-sacos.webp",
                "prompt": (
                    "Si el aviso dice «no más de 70 kg», ¿se pueden subir exactamente 70 kg?"
                ),
                "options": [
                    {"id": "yes", "text": "Sí: 70 no es más de 70"},
                    {"id": "no", "text": "No: hay que quedarse por debajo de 70"},
                    {"id": "depends", "text": "Depende de lo que se suba"},
                ],
                "expected": "yes",
                "feedback_by_option": {
                    "yes": "correct",
                    "no": "fb_hub_ice3_no",
                    "depends": "fb_hub_ice3_depends",
                },
            },
        ],
    },
    "advance_text": (
        "Empieza por el muelle de las mareas. Antes de despejar nada hay que saber leer una "
        "marca, y sobre todo saber si la marca misma cuenta."
    ),
    "gating": {"rule": "all_cards_opened", "cards_required": 4},
    "cards": CARDS,
    "feedback": {
        "correct": "¡Correcto!",
        "default": "Revisa la respuesta con calma antes de continuar.",
        "card_opened": "Sala abierta.",
        "fb_hub_ice2_max": (
            "«Como mucho 70» lo cumplen 70; 50; 12,5 y muchos más. → ¿Cuántos valores caben "
            "en ese aviso?"
        ),
        "fb_hub_ice2_both": (
            "El 70 aparece en los dos, pero solo en el primero es la única respuesta. → En el "
            "segundo, ¿sirve también subir 40 kg?"
        ),
        "fb_hub_ice3_no": (
            "«No más de 70» deja fuera 71; 72… pero no el 70: subir 70 no es pasarse. → ¿Qué "
            "sería «más de 70»?"
        ),
        "fb_hub_ice3_depends": (
            "El aviso habla solo del peso, y 70 kg pesan lo mismo sea lo que sea. → ¿70 es "
            "más de 70?"
        ),
    },
    "validation_status": "F6_W00_hub",
}

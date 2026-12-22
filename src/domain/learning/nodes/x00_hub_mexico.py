"""X00 · La ciudad de los dos calendarios — hub de aterrizaje del nivel de México.

No es una lección: es la antesala de las fracciones algebraicas con factorización. KatIA
llega desde Bagdad con la caravana de Salim a sus espaldas: allí aprendió a abrir un
polinomio en factores. Aquí ese oficio se pone a trabajar dentro de fracciones.

La guía es Itzel. El vínculo del lugar es un dato firme y es el corazón de la segunda sala:
la cuenta maya de 260 días y la de 365 vuelven a coincidir cada 18 980 días, 52 vueltas de
365 y 73 de 260. Es un mínimo común múltiplo. La cuenta de 260 combina 13 números con 20
nombres de día. No se afirma nada más del calendario, ni se nombra una ciudad concreta.

Se pinta con el renderer de hub por tarjetas, el mismo del Papiro, de Bagdad y del Puerto.
"""

NODE_ID = "ALG-X00-CIUDAD-DE-LOS-CALENDARIOS"

# Una sala por tarjeta. `destination` es el `house` exacto del nodo.
CARDS = [
    {
        "id": "X1",
        "concept": "simplificacion_por_factorizacion",
        "symbol": r"\dfrac{x^{2}-9}{x+3}",
        "node_id": "ALG-N4-D01-SIMPLIFICAR-FACTORIZANDO",
        "destination": "El taller de los glifos",
        "teaser": "Copiar una cuenta más corta sin que diga nada que la original callaba.",
    },
    {
        "id": "X2",
        "concept": "mcd_y_mcm_de_polinomios",
        "symbol": r"(x+1)^{2}(x-1)",
        "node_id": "ALG-N4-D02-MCM-POLINOMIOS",
        "destination": "La plaza de los dos calendarios",
        "teaser": "Saber cuándo vuelven a coincidir dos cuentas que avanzan a distinto ritmo.",
    },
    {
        "id": "X3",
        "concept": "suma_y_resta_con_denominador_polinomial",
        "symbol": r"\dfrac{A}{P}-\dfrac{B}{Q}",
        "node_id": "ALG-N4-D03-SUMA-RESTA",
        "destination": "El mercado del cacao",
        "teaser": "Juntar cuentas partidas en trozos distintos y devolver entero lo que se devuelve.",
    },
    {
        "id": "X4",
        "concept": "producto_cociente_y_fracciones_complejas",
        "symbol": r"\dfrac{a/b}{c/d}",
        "node_id": "ALG-N4-D04-FRACCIONES-COMPLEJAS",
        "destination": "La escalinata del templo",
        "teaser": "Bajar a un solo tramo una fracción apilada sobre otra.",
    },
]

CONTENT = {
    "kind": "level_hub_cards",
    "level": "Módulo de Álgebra · México",
    "title": "La ciudad de los dos calendarios",
    "welcome_text": (
        "El almacén de la caravana quedó precintado. En Bagdad aprendiste a abrir un "
        "polinomio en los factores de los que estaba hecho, y KatIA se llevó ese oficio "
        "al otro lado del océano, a una ciudad maya de piedra en el sureste de México. Aquí "
        "los polinomios llegan dentro de fracciones, y abrirlos es lo que permite "
        "simplificarlas, juntarlas y repartirlas."
    ),
    "scene_text": (
        "Itzel lleva las cuentas de la ciudad, y la ciudad lleva dos cuentas de días a la "
        "vez: una de 260 días y otra de 365. Avanzan juntas, día a día, y la misma pareja "
        "de fechas no se repite hasta pasados 52 años. Las cuatro salas que ella te va a "
        "abrir giran alrededor de lo mismo: fracciones cuyos numeradores y denominadores "
        "son polinomios, y que solo se dejan trabajar cuando se abren."
    ),
    "image": "/leccion/11-alg-n4-mexico/x00-hub-plaza-katia.webp",
    "cards_hint": "Abre las cuatro salas de la ciudad",
    "cards_aria": "Salas de la ciudad de los dos calendarios",
    "card_cta": "Entrar",
    "gating_label": "Para recorrer la ciudad",
    "finish_label": "Entrar en el taller de los glifos",
    "card_closed_hint": "Toca la sala para ver qué se aprende dentro.",
    "icebreaker": {
        "title": "Antes de entrar en la ciudad",
        "intro": (
            "Tres preguntas para calentar. No se califican y no bloquean nada: solo "
            "quiero ver desde dónde partimos."
        ),
        "items": [
            {
                "id": "ICE1",
                "kind": "numeric",
                "image_slot": True,
                "image": "/leccion/11-alg-n4-mexico/x00-ice1-ruedas.webp",
                "prompt": (
                    "La cuenta corta combina 13 números con 20 nombres de día, y cada pareja "
                    "sale una sola vez. ¿Cuántos días dura la cuenta?"
                ),
                "expr": r"13\times 20",
                "answer": "260",
            },
            {
                "id": "ICE2",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/11-alg-n4-mexico/x00-ice2-codice.webp",
                "prompt": (
                    r"¿Qué fracción es igual a $\dfrac{12}{18}$ y ya no se puede simplificar "
                    "más?"
                ),
                "options": [
                    {"id": "ok", "text": r"$\dfrac{2}{3}$"},
                    {"id": "half", "text": r"$\dfrac{6}{9}$"},
                    {"id": "sub", "text": r"$\dfrac{1}{7}$"},
                ],
                "expected": "ok",
                "feedback_by_option": {
                    "ok": "correct",
                    "half": "fb_hub_ice2_half",
                    "sub": "fb_hub_ice2_sub",
                },
            },
            {
                "id": "ICE3",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/11-alg-n4-mexico/x00-ice3-dos-cestos.webp",
                "prompt": (
                    "Dos cuentas empiezan el mismo día: una vuelve a empezar cada 4 días y la "
                    "otra cada 6. ¿Cuándo vuelven a empezar juntas por primera vez?"
                ),
                "options": [
                    {"id": "ok", "text": "A los 12 días"},
                    {"id": "prod", "text": "A los 24 días"},
                    {"id": "sum", "text": "A los 10 días"},
                ],
                "expected": "ok",
                "feedback_by_option": {
                    "ok": "correct",
                    "prod": "fb_hub_ice3_prod",
                    "sum": "fb_hub_ice3_sum",
                },
            },
        ],
    },
    "advance_text": (
        "Empieza por el taller de los glifos. Antes de juntar o repartir fracciones hay que "
        "saber simplificarlas sin perder lo que prohíben."
    ),
    "gating": {"rule": "all_cards_opened", "cards_required": 4},
    "cards": CARDS,
    "feedback": {
        "correct": "¡Correcto!",
        "default": "Revisa la respuesta con calma antes de continuar.",
        "card_opened": "Sala abierta.",
        "fb_hub_ice2_half": (
            "6/9 es igual a 12/18, pero 6 y 9 todavía comparten un 3. → ¿Qué queda si lo "
            "sacas también?"
        ),
        "fb_hub_ice2_sub": (
            "Restar 11 arriba y abajo cambia la fracción: 1/7 es mucho menos que 12/18. → "
            "Simplificar es dividir los dos entre lo mismo."
        ),
        "fb_hub_ice3_prod": (
            "A los 24 coinciden, pero no por primera vez: 4 y 6 comparten un 2. → ¿Hay un "
            "múltiplo de los dos más pequeño?"
        ),
        "fb_hub_ice3_sum": (
            "10 no es múltiplo de 4 ni de 6: ese día ninguna de las dos vuelve a empezar. → "
            "Busca un número que esté en las dos listas de múltiplos."
        ),
    },
    "validation_status": "F5_X00_hub",
}

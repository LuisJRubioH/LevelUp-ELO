"""Z00 · El pabellón de las varillas — hub de aterrizaje del nivel de China.

No es una lección: es la antesala de ALG-N7 (función lineal y sistemas), última parada
del viaje de Álgebra de KatIA (Grecia → Kemet → Bagdad → México → Perú → islas → China).
Guía: Lin, calculista del pabellón.

Ambientación: los Nueve capítulos sobre el arte del cálculo, un libro chino de problemas
reunido y comentado a lo largo de siglos. Su capítulo 7 trata el «exceso y defecto» y su
capítulo 8, el *fangcheng*: problemas de varias cantidades desconocidas que se resolvían
colocando varillas de cálculo en columnas sobre un tablero y combinando columnas. No se
dan fechas ni autores: es ambientación.

Las cuatro salas van de la regla (función) a su inclinación (pendiente), a su ecuación
(recta) y al cruce de dos rectas (sistema). El sistema cierra el viaje: dos condiciones
que se cumplen a la vez, que es lo que KatIA ha ido juntando en cada lugar.

Se pinta con el renderer de hub por tarjetas, el mismo del Papiro y de Bagdad.
"""

NODE_ID = "ALG-Z00-PABELLON-DE-LAS-VARILLAS"

# Una sala por nodo. `destination` es la sala del nodo, idéntica a su `house`.
CARDS = [
    {
        "id": "Z1",
        "concept": "funcion",
        "symbol": r"y=f(x)",
        "node_id": "ALG-N7-V01-FUNCION",
        "destination": "El patio del reloj de agua",
        "teaser": "A cada hora del día, una sola altura del agua. Nunca dos.",
    },
    {
        "id": "Z2",
        "concept": "pendiente",
        "symbol": r"m=\dfrac{\Delta y}{\Delta x}",
        "node_id": "ALG-N7-V02-PENDIENTE",
        "destination": "La muralla en la ladera",
        "teaser": "Cuánto sube el muro por cada paso que avanza, y no al revés.",
    },
    {
        "id": "Z3",
        "concept": "ecuacion_de_la_recta",
        "symbol": r"y=mx+b",
        "node_id": "ALG-N7-V03-ECUACION-DE-LA-RECTA",
        "destination": "La oficina de los catastros",
        "teaser": "Un tributo con cuota fija y tasa por campo cabe en una sola línea.",
    },
    {
        "id": "Z4",
        "concept": "sistemas_de_ecuaciones",
        "symbol": r"\begin{cases}x+y=7\\ x-y=1\end{cases}",
        "node_id": "ALG-N7-V04-SISTEMAS",
        "destination": "La mesa de las varillas",
        "teaser": "Dos condiciones a la vez, y una sola pareja de números que cumple las dos.",
    },
]

CONTENT = {
    "kind": "level_hub_cards",
    "level": "Módulo de Álgebra · China",
    "title": "El pabellón de las varillas",
    "welcome_text": (
        "El puerto de las canoas quedó atrás. Con la carga bien medida —«no más de», «al "
        "menos»—, la canoa de Malaya siguió la costa hacia el norte y dejó a KatIA en China. "
        "Es la última parada del viaje. Hasta ahora resolviste preguntas de una sola "
        "condición: una ecuación, una desigualdad. Aquí las cantidades empiezan a depender "
        "unas de otras, y al final vas a tener que hacer cumplir dos condiciones a la vez."
    ),
    "scene_text": (
        "Lin, la calculista del pabellón, trabaja sobre un tablero lleno de varillas cortas "
        "puestas en columnas. A su lado hay un libro muy gastado: los Nueve capítulos sobre "
        "el arte del cálculo, un libro de problemas que generaciones de calculistas copiaron "
        "y comentaron. Lin lo abre por el capítulo de las tablas de varillas y te enseña la "
        "puerta de cada sala: en el patio se aprende qué es una regla, en la muralla cuánto "
        "se inclina, en la oficina cómo se escribe, y en la mesa del fondo qué pasa cuando "
        "dos reglas tienen que cumplirse juntas."
    ),
    "image": "/leccion/14-alg-n7-china/z00-hub-pabellon-katia.webp",
    "cards_hint": "Abre las cuatro salas del pabellón",
    "cards_aria": "Salas del pabellón",
    "card_cta": "Entrar",
    "gating_label": "Para recorrer el pabellón",
    "finish_label": "Entrar en el patio del reloj de agua",
    "card_closed_hint": "Toca la sala para ver qué se aprende dentro.",
    "icebreaker": {
        "title": "Antes de abrir el libro",
        "intro": (
            "Tres preguntas para calentar. No se califican y no bloquean nada: solo "
            "quiero ver desde dónde partimos."
        ),
        "items": [
            {
                "id": "ICE1",
                "kind": "numeric",
                "image_slot": True,
                "image": "/leccion/14-alg-n7-china/z00-ice1-varillas.webp",
                "prompt": (
                    "En el patio, el agua de una vasija sube 3 marcas cada hora. Si al salir "
                    "el sol estaba en la marca 0, ¿en qué marca está a las 4 horas?"
                ),
                "expr": r"3\times 4",
                "answer": "12",
            },
            {
                "id": "ICE2",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/14-alg-n7-china/z00-ice2-libro.webp",
                "prompt": (
                    "Dos tramos de muralla suben 4 palmos cada uno. El primero lo hace en "
                    "10 pasos y el segundo en 8 pasos. ¿Cuál es más empinado?"
                ),
                "options": [
                    {"id": "second", "text": "El segundo: sube lo mismo en menos pasos"},
                    {"id": "first", "text": "El primero: tiene más pasos"},
                    {"id": "same", "text": "Son iguales: los dos suben 4 palmos"},
                ],
                "expected": "second",
                "feedback_by_option": {
                    "second": "correct",
                    "first": "fb_hub_ice2_first",
                    "same": "fb_hub_ice2_same",
                },
            },
            {
                "id": "ICE3",
                "kind": "single_select",
                "image_slot": True,
                "image": "/leccion/14-alg-n7-china/z00-ice3-cuatro-puertas.webp",
                "prompt": (
                    "Un grupo compra algo entre todos. Si cada uno pone 7 monedas, faltan 4; "
                    "si cada uno pone 8, sobran 3. ¿Cuántas personas hay en el grupo?"
                ),
                "options": [
                    {"id": "seven", "text": "7: una moneda más por cabeza movió 7 el total"},
                    {"id": "one", "text": "1: la diferencia entre 8 y 7"},
                    {"id": "sum", "text": "15: el 7 y el 8 juntos"},
                ],
                "expected": "seven",
                "feedback_by_option": {
                    "seven": "correct",
                    "one": "fb_hub_ice3_one",
                    "sum": "fb_hub_ice3_sum",
                },
            },
        ],
    },
    "advance_text": (
        "Ya sabes qué se aprende en cada sala. Empieza por el patio del reloj de agua: antes "
        "de hablar de rectas hay que saber qué es una regla que nunca duda."
    ),
    "gating": {"rule": "all_cards_opened", "cards_required": 4},
    "cards": CARDS,
    "feedback": {
        "correct": "¡Correcto!",
        "default": "Mira la pregunta otra vez desde el principio, sin prisa.",
        "card_opened": "Sala abierta.",
        "fb_hub_ice2_first": (
            "Más pasos para subir lo mismo es un tramo más tendido, no más empinado. → Si "
            "tuvieras que subir 4 palmos, ¿preferirías hacerlo en 8 pasos o en 10?"
        ),
        "fb_hub_ice2_same": (
            "Suben lo mismo, pero no en el mismo trecho. → ¿Qué tramo te obliga a subir más "
            "en cada paso?"
        ),
        "fb_hub_ice3_one": (
            "El 1 es lo que cambia cada persona, no el número de personas. → Si cada uno "
            "pone una moneda más, ¿cuánto crece lo que junta el grupo entero?"
        ),
        "fb_hub_ice3_sum": (
            "Sumar los dos aportes no cuenta personas. → De faltar 4 a sobrar 3 hay un salto "
            "de 7 monedas: ¿cuántas personas hacen falta para que una moneda por cabeza dé "
            "ese salto?"
        ),
    },
    "validation_status": "F5_Z00_hub",
}

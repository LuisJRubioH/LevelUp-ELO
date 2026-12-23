"""I03 · El paso entre arrecifes — lo que se hace al medio se hace a los dos bordes.

Tercera sala del puerto de las canoas (islas del sudeste asiático).
Guía: Malaya. Vocabulario propio: arrecife, coral, canal, plomada, profundidad,
calado, quilla, piloto. Nada de poste ni marea (I01), tablas ni clavijas (I02),
sacos ni bodega (I04).

Error focal: operar solo un lado de la doble desigualdad — restar o dividir en el
medio y en un borde, y dejar el otro borde como estaba. El resultado admite valores
que la desigualdad original rechaza. Junto a él: tomar la unión donde va la
intersección, y la doble desigualdad imposible (5 < x < 2) leída como si tuviera
solución.

Ítems de práctica derivados de Hipertexto U7 p199 (A2e, A5c, A5h) y U7 p201
(A3c, la lectura estricta de «entre»). Las dobles desigualdades con el negativo en
el medio están escritas a mano: el libro no las trae.
"""

NODE_ID = "ALG-N6-I03-INECUACIONES-DOBLES"
CONCEPT_SLUG = "inecuaciones_dobles"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "inecuaciones_dobles",
    "misconception": "opera_solo_un_lado_de_la_doble_desigualdad",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El paso entre arrecifes · Inecuaciones dobles",
    "house": "El paso entre arrecifes",
    "guide": "Malaya",
    "finish_label": "Pasar a la bodega de la canoa",
    "title": "Un arrecife a cada lado, y los dos cuentan",
    "intro": (
        "Hasta ahora cada aviso tenía un solo borde. Para salir a mar abierto hay que cruzar "
        "un canal con coral a los dos lados, y la incógnita queda encerrada entre dos "
        "límites. Despejarla es fácil. Lo difícil es no soltar uno de los dos bordes por el "
        "camino."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de tomar el canal. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"Resuelve $2x-3<7$. La solución es $x<k$. ¿Cuánto vale $k$?",
                "answer": "5",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Cuál de estos números cumple A LA VEZ $x>1$ y $x\le 4$?",
                "options": [
                    {"id": "both", "text": r"$4$", "latex": r"4"},
                    {"id": "edge", "text": r"$1$", "latex": r"1"},
                    {"id": "one", "text": r"$5$", "latex": r"5"},
                ],
                "expected": "both",
                "misconception_by_option": {
                    "edge": "lee_intervalo_abierto_como_cerrado",
                    "one": "se_queda_con_una_sola_condicion",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    r"En $4<x+2<9$ el aprendiz resta 2 solo en el medio y escribe $4<x<9$. "
                    "¿Está bien?"
                ),
                "options": [
                    {"id": "three", "text": r"No: se resta en las tres partes, $2<x<7$"},
                    {"id": "fixed", "text": "Sí: los bordes son números fijos y no se tocan"},
                    {"id": "left", "text": "No: había que restar 2 solo al borde izquierdo"},
                ],
                "expected": "three",
                "misconception_by_option": {
                    "fixed": "opera_solo_un_lado_de_la_doble_desigualdad",
                    "left": "opera_solo_un_lado_de_la_doble_desigualdad",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/13-alg-n6-islas/i03-arrecifes-katia.webp",
        "eyebrow": "KatIA · En el paso entre arrecifes",
        "title": "La embarcación que rozó el coral",
        "body": (
            "La salida del puerto es un canal estrecho con arrecifes de coral a los dos lados. "
            "El piloto echa la plomada, lee la profundidad y decide por dónde cruzar.\n\n"
            "Malaya le cuenta a KatIA la regla del piloto:\n\n"
            "«Bajo la quilla tienen que quedar más de 2 m de agua y no más de 8 m: menos, y se "
            "roza el coral; más, y la corriente del canal arrastra. La embarcación cargada se "
            "hunde 1 m, así que si la plomada marca p metros, bajo la quilla quedan p − 1.»\n\n"
            "«El aprendiz escribió 2 < p − 1 ≤ 8, sumó 1 en el medio y a la derecha, y le "
            "quedó 2 < p ≤ 9. Cruzó por un sitio donde la plomada marcaba 2,5 m. Bajo la "
            "quilla quedó metro y medio, y se oyó el coral.»"
        ),
        "question": (
            "Si sumas 1 en el medio de una doble desigualdad, ¿a qué más le tienes que sumar 1?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "ambos", "text": "A los dos bordes, el de la izquierda y el de la derecha"},
                {"id": "derecha", "text": "Solo al de la derecha, que es el límite de arriba"},
                {"id": "ninguno", "text": "A ninguno: los bordes son números fijos"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una prueba con los propios bordes "
                "para saber si una doble desigualdad quedó bien despejada."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Dos despejes de la regla del piloto",
        "body": (
            "Los dos despejes de abajo parten de 2 < p − 1 ≤ 8. Para saber cuál está bien, "
            "pruébalos con el sitio donde el aprendiz rozó el coral: p = 2,5."
        ),
        "cases": [
            {
                "label": "Sumar 1 en el medio y a la derecha",
                "context": r"$2<p-1\le 8$",
                "fraction": r"2<p\le 9",
                "division": r"p=2{,}5\qquad 2<2{,}5\le 9\ \checkmark",
                "note": (
                    "El despeje acepta el 2,5. Pero en la regla original, 2,5 − 1 = 1,5 y "
                    "2 < 1,5 es falso. El despeje dejó pasar un sitio que la regla prohibía."
                ),
            },
            {
                "label": "Sumar 1 en las tres partes",
                "context": r"$2<p-1\le 8$",
                "fraction": r"3<p\le 9",
                "division": r"p=2{,}5\qquad 3<2{,}5\ \text{falso}",
                "note": (
                    "Rechaza el 2,5, igual que la regla original. Y el 9 sigue dentro: "
                    "9 − 1 = 8 y 8 ≤ 8. Los dos bordes se movieron juntos."
                ),
            },
        ],
        "resolution": (
            "Una doble desigualdad son DOS desigualdades pegadas por el medio: 2 < p − 1 y "
            "p − 1 ≤ 8. Lo que se le hace al medio se les hace a los dos bordes, porque cada "
            "borde es la otra mitad de una de las dos. Si un borde se queda quieto, esa mitad "
            "se resolvió con un número equivocado. Y si se multiplica o divide por un negativo, "
            "se invierten LOS DOS sentidos."
        ),
    },
    "definition_title": "Inecuaciones dobles",
    "definition_katex": (
        r"a<x+c\le b \iff a-c<x\le b-c \qquad x>a\ \text{y}\ x\le b \iff x\in(a,\,b]"
    ),
    "definition": (
        "Una INECUACIÓN DOBLE encierra una expresión entre dos bordes, como 1 < 2x + 3 ≤ 9. Se "
        "resuelve operando LAS TRES partes a la vez hasta dejar la x sola en el medio, y si "
        "se multiplica o divide por un negativo se invierten los dos sentidos. Su solución "
        "son los números que cumplen las dos condiciones a la vez: la INTERSECCIÓN de las "
        "dos. Si ningún número cumple las dos, la solución es vacía."
    ),
    "definition_symbols": [
        {
            "symbol": r"a<E\le b",
            "reads": "a menor que E, y E menor o igual que b",
            "means": "dos desigualdades pegadas por la expresión del medio",
        },
        {
            "symbol": r"a-c<x\le b-c",
            "reads": "a menos c, menor que equis, menor o igual que b menos c",
            "means": "lo que se resta en el medio se resta en los dos bordes",
        },
        {
            "symbol": r"a\le x<b\iff -a\ge -x>-b",
            "reads": (
                "a menor o igual que equis, menor que b, equivale a menos a mayor o igual que "
                "menos equis, mayor que menos b"
            ),
            "means": "al multiplicar las tres partes por −1, cambian los dos sentidos",
        },
        {
            "symbol": r"\cap",
            "reads": "intersección",
            "means": "los números que cumplen las dos condiciones, no una sola",
        },
        {
            "symbol": r"\varnothing",
            "reads": "conjunto vacío",
            "means": "cuando ningún número cumple las dos condiciones a la vez",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · La regla del piloto",
            "title": "Los dos bordes se mueven juntos",
            "statement": (
                "Bajo la quilla deben quedar más de 2 m y no más de 8 m, y la embarcación se "
                "hunde 1 m. Con $p$ la profundidad que marca la plomada: $2<p-1\\le 8$."
            ),
            "latex": r"2<p-1\le 8",
            "image_slot": False,
            "steps": [
                "Para dejar p sola en el medio hay que sumar 1.",
                "Sumo 1 en las TRES partes: 2 + 1 < p − 1 + 1 ≤ 8 + 1.",
                "Queda 3 < p ≤ 9.",
                "Pruebo los bordes en la regla original: p = 3 da 2 < 2, falso, así que el 3 no cuenta; p = 9 da 8 ≤ 8, cierto, así que el 9 sí.",
                "El piloto cruza donde la plomada marque más de 3 m y no más de 9 m: (3, 9].",
            ],
            "solution": r"$3<p\le 9$, es decir, $p\in(3,\,9]$",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "¿Por qué hay que sumar 1 también en los bordes, si la p solo está en el "
                    "medio?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Con un negativo en el medio",
            "title": "Dividir las tres partes y dar la vuelta a las dos",
            "statement": "Un ejercicio de la libreta del piloto: $-3\\le 1-2x<5$.",
            "latex": r"-3\le 1-2x<5",
            "image_slot": False,
            "steps": [
                "Resto 1 en las tres partes: −4 ≤ −2x < 4.",
                "Divido las tres entre −2. Es negativo: se invierten LOS DOS sentidos: 2 ≥ x > −2.",
                "Lo leo de menor a mayor: −2 < x ≤ 2.",
                "Pruebo x = 2: 1 − 4 = −3, y −3 ≤ −3 < 5 es cierto. El 2 cuenta.",
                "Pruebo x = −2: 1 + 4 = 5, y 5 < 5 es falso. El −2 no cuenta.",
            ],
            "solution": r"$-2<x\le 2$, es decir, $x\in(-2,\,2]$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El borde que se quedó quieto",
            "statement": (
                "Vuelve la cuenta de la apertura. El aprendiz sumó 1 en el medio y a la " "derecha:"
            ),
            "latex": r"2<p-1\le 8",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/13-alg-n6-islas/i03-trampa-boya.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"2<p-1\le 8\ \Rightarrow\ 2<p\le 9",
            "error_note": (
                "Movió el borde de la derecha y dejó quieto el de la izquierda. La mitad "
                "izquierda de la regla quedó resuelta con un número que no le corresponde."
            ),
            "correct_version": {
                "wrong_latex": r"2<p\le 9",
                "right_latex": r"3<p\le 9",
                "rows": [
                    {
                        "wrong": "Basta con mover el borde que importa",
                        "right": "Los dos bordes importan: cada uno es la mitad de la regla",
                    },
                    {
                        "wrong": "Los bordes son números fijos y no se tocan",
                        "right": "Lo que se hace al medio se hace a las tres partes",
                    },
                ],
            },
            "explain_prompt": (
                "Prueba p = 2,5 en la regla original y en el despeje del aprendiz, y explica qué "
                "te dice la diferencia."
            ),
            "steps": [
                "En la regla original: 2,5 − 1 = 1,5, y 2 < 1,5 es falso. Ese sitio está prohibido.",
                "En el despeje del aprendiz: 2 < 2,5 ≤ 9 es cierto. Su despeje lo deja pasar.",
                "Una desigualdad bien despejada acepta y rechaza exactamente los mismos valores que la original. Esta no.",
                "Regla para no volver a caer: lo que haces al medio se lo haces a los DOS bordes. Y después, prueba cada borde en la original.",
            ],
            "solution": (
                "3 < p ≤ 9. Con la plomada en 2,5 m no se cruza; desde algo más de 3 m, sí."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La libreta del piloto va empezada; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Resuelve $5<x+4\le 12$.",
                "given_steps": [r"5-4<x+4-4\le 12-4"],
                "blanks": [{"id": "P1-b1", "label": r"\text{borde izquierdo}=", "answer": "1"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Resuelve $6\le 3x<21$.",
                "given_steps": [r"\dfrac{6}{3}\le x<\dfrac{21}{3}"],
                "blanks": [
                    {"id": "P2-b1", "label": r"\text{borde izquierdo}=", "answer": "2"},
                    {"id": "P2-b2", "label": r"\text{borde derecho}=", "answer": "7"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $-7<5-3x\le 11$. Hay un negativo en el medio; "
                    "despeja y cuenta los enteros que cumplen."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"\text{cantidad de enteros}=", "answer": "6"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de cruzar el mismo canal",
        "intro": r"$1<2x+3\le 9$. Las dos llegan a $-1<x\le 3$; solo una sirve siempre.",
        "methods": [
            {
                "label": "Método 1 · Las tres partes a la vez",
                "steps": [
                    r"1-3<2x\le 9-3",
                    r"-2<2x\le 6",
                    r"-1<x\le 3",
                ],
                "note": (
                    "Es corto, pero exige que la misma expresión esté en el medio de las dos "
                    "desigualdades."
                ),
            },
            {
                "label": "Método 2 · Partir en dos y cruzar",
                "steps": [
                    r"1<2x+3\ \Rightarrow\ x>-1",
                    r"2x+3\le 9\ \Rightarrow\ x\le 3",
                    r"x>-1\ \cap\ x\le 3\ \Rightarrow\ (-1,\,3]",
                ],
                "note": (
                    "Más largo, pero funciona aunque las dos condiciones lleguen sueltas y con "
                    "expresiones distintas."
                ),
            },
        ],
        "question": "¿Cuál sirve también cuando las dos condiciones no comparten el medio?",
        "insight": (
            "El segundo. Si un aviso dice «x + 1 > 3 y además 2x ≤ 10», no hay un medio común "
            "que operar: se resuelve cada una y se cruzan. El primero es un atajo para cuando "
            "las dos comparten la expresión. Con cualquiera de los dos, la comprobación de esta "
            "sala es PROBAR LOS DOS BORDES en la desigualdad original: cada uno tiene que "
            "cumplir lo que su corchete o su paréntesis promete."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"Resuelve $4<x+3\le 10$.",
            "options": [
                {"id": "ok", "text": r"$1<x\le 7$", "latex": r"1<x\le 7"},
                {"id": "right", "text": r"$4<x\le 7$", "latex": r"4<x\le 7"},
                {"id": "left", "text": r"$1<x\le 10$", "latex": r"1<x\le 10"},
                {"id": "add", "text": r"$7<x\le 13$", "latex": r"7<x\le 13"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "right": "fb_i03_e1_right",
                "left": "fb_i03_e1_left",
                "add": "fb_i03_e1_add",
            },
            "misconception_by_option": {
                "right": "opera_solo_un_lado_de_la_doble_desigualdad",
                "left": "opera_solo_un_lado_de_la_doble_desigualdad",
                "add": "suma_cuando_debia_restar_en_la_doble_desigualdad",
            },
            "hints": {
                "n1": "Para dejar la x sola hay que restar 3.",
                "n2": "Resta 3 en el medio Y en los dos bordes.",
                "n3": "4 − 3 y 10 − 3.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuántos números enteros cumplen $1<2x-3\le 9$?",
            "expr": r"1<2x-3\le 9",
            "answer": "4",
            "hints": {
                "n1": "Suma 3 en las tres partes y después divide las tres entre 2.",
                "n2": "Queda 2 < x ≤ 6.",
                "n3": "El 2 no cuenta y el 6 sí: 3; 4; 5 y 6.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuál es el MENOR número entero que cumple $-1\le 2x+5<11$?",
            "expr": r"-1\le 2x+5<11",
            "answer": "-3",
            "hints": {
                "n1": "Resta 5 en las tres partes.",
                "n2": "Queda −6 ≤ 2x < 6, y al dividir entre 2, −3 ≤ x < 3.",
                "n3": "El borde izquierdo lleva igual: cuenta.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Qué números cumplen A LA VEZ $x>-2$ y $x\le 3$?",
            "options": [
                {"id": "ok", "text": r"$-2<x\le 3$", "latex": r"-2<x\le 3"},
                {"id": "first", "text": r"Todos los $x>-2$", "latex": r"x>-2"},
                {"id": "second", "text": r"Todos los $x\le 3$", "latex": r"x\le 3"},
                {"id": "all", "text": "Todos los números: cada uno cumple alguna de las dos"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "first": "fb_i03_e4_one",
                "second": "fb_i03_e4_one",
                "all": "fb_i03_e4_all",
            },
            "misconception_by_option": {
                "first": "se_queda_con_una_sola_condicion",
                "second": "se_queda_con_una_sola_condicion",
                "all": "toma_la_union_en_vez_de_la_interseccion",
            },
            "hints": {
                "n1": "«A la vez» quiere decir que se cumplen las dos.",
                "n2": "Prueba x = 10: cumple la primera, pero ¿y la segunda?",
                "n3": "Lo que está por encima de −2 y, además, no pasa de 3.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"El aprendiz resuelve $-2<-2x\le 6$ dividiendo entre $-2$ y escribe "
                r"$1<x\le -3$. ¿Dónde está el error?"
            ),
            "options": [
                {"id": "ok", "text": r"No invirtió los sentidos: es $-3\le x<1$"},
                {"id": "fine", "text": "No hay error: dividió las tres partes"},
                {"id": "one", "text": "Tenía que invertir solo uno de los dos sentidos"},
                {"id": "middle", "text": "Tenía que dividir solo el medio"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "fine": "fb_i03_e5_fine",
                "one": "fb_i03_e5_one",
                "middle": "fb_i03_e5_middle",
            },
            "misconception_by_option": {
                "fine": "no_invierte_el_sentido_al_multiplicar_por_negativo",
                "one": "invierte_solo_un_sentido_de_la_doble",
                "middle": "opera_solo_un_lado_de_la_doble_desigualdad",
            },
            "hints": {
                "n1": "Lee la respuesta del aprendiz: ¿hay algún número mayor que 1 y menor que −3?",
                "n2": "Un tramo imposible es señal de que un sentido quedó al revés.",
                "n3": "Al dividir entre −2 se invierten los dos: 1 > x ≥ −3.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                r"¿Verdadera o falsa? «$5<x<2$ tiene solución: son los números que hay entre 2 "
                "y 5.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: ningún número es mayor que 5 y menor que 2 a la vez",
                },
                {"id": "true", "text": r"Verdadera: es lo mismo que $2<x<5$"},
                {
                    "id": "union",
                    "text": "Verdadera: la cumplen los menores que 2 y los mayores que 5",
                },
                {"id": "ints", "text": "Verdadera: la cumplen el 3 y el 4"},
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_i03_e6_trap",
                "union": "fb_i03_e6_union",
                "ints": "fb_i03_e6_trap",
            },
            "misconception_by_option": {
                "true": "lee_la_doble_desigualdad_en_cualquier_orden",
                "union": "toma_la_union_en_vez_de_la_interseccion",
                "ints": "lee_la_doble_desigualdad_en_cualquier_orden",
            },
            "hints": {
                "n1": "Pártela en dos: 5 < x y x < 2.",
                "n2": "Prueba con el 3: ¿es cierto que 5 < 3?",
                "n3": "Un número no puede estar por encima de 5 y por debajo de 2 al mismo tiempo.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                r"La regla del piloto es $2<p-1\le 8$. ¿En cuáles de estos sitios del canal se "
                "puede cruzar? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": "La plomada marca 9 m"},
                {"id": "ok2", "text": "La plomada marca 5,5 m"},
                {"id": "no1", "text": "La plomada marca 3 m"},
                {"id": "no2", "text": "La plomada marca 2,5 m"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "lee_intervalo_abierto_como_cerrado",
                "no2": "opera_solo_un_lado_de_la_doble_desigualdad",
            },
            "hints": {
                "n1": "Resta 1 a cada profundidad: eso es lo que queda bajo la quilla.",
                "n2": "Tiene que quedar más de 2 y no más de 8.",
                "n3": "Con 3 m quedan 2 justos, que no es más de 2: dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Se hizo lo mismo a las tres partes?",
        "title": "La libreta del piloto, revisada",
        "intro": (
            "En cada fila hay una doble desigualdad despejada o dos condiciones cruzadas. La "
            "pregunta es si los dos bordes recibieron lo mismo que el medio."
        ),
        "rows": [
            {
                "name": "Sumar 1 a las tres",
                "symbol": r"3<p\le 9",
                "latex": r"2<p-1\le 8",
                "closed": "yes",
                "note": "Los dos bordes se movieron con el medio. El 2,5 queda fuera, como debe.",
            },
            {
                "name": "Sumar 1 al medio y a la derecha",
                "symbol": r"2<p\le 9",
                "latex": r"2<p-1\le 8",
                "closed": "no",
                "note": "El borde izquierdo se quedó quieto y deja pasar sitios donde se roza el coral.",
            },
            {
                "name": "Dividir entre −2 e invertir los dos",
                "symbol": r"-2<x\le 2",
                "latex": r"-4\le -2x<4",
                "closed": "yes",
                "note": "Divisor negativo: cambian los dos sentidos, no uno.",
            },
            {
                "name": "Dividir entre −2 sin invertir",
                "symbol": r"1<x\le -3",
                "latex": r"-2<-2x\le 6",
                "closed": "no",
                "note": "Además de estar mal, no lo cumple ningún número: la señal salta a la vista.",
            },
            {
                "name": "Partir en dos y cruzar",
                "symbol": r"(-1,\,3]",
                "latex": r"x>-1\ \cap\ x\le 3",
                "closed": "yes",
                "note": "No había medio que operar: cada mitad se resolvió entera y se cruzaron.",
            },
            {
                "name": "Dos condiciones que no se cruzan",
                "symbol": r"\varnothing",
                "latex": r"x<1\ \text{y}\ x>3",
                "closed": "partial",
                "note": (
                    "Cada mitad está bien resuelta, pero ningún número cumple las dos. Despejar "
                    "bien no garantiza que haya solución: a veces el canal está cerrado."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **lo que se hace al medio se hace a los dos bordes.** Y "
            "para comprobar, prueba cada borde en la desigualdad original."
        ),
    },
    "abstraction_question": {
        "prompt": "Las tres expresiones de abajo describen el mismo canal. ¿Qué tienen en común?",
        "thumbnails": [
            r"2<p-1\le 8",
            r"3<p\le 9",
            r"p>3\ \text{y}\ p\le 9",
        ],
        "options": [
            {
                "id": "mismos",
                "text": "Las cumplen exactamente los mismos valores de p",
                "correct": True,
            },
            {
                "id": "bordes",
                "text": "Tienen los mismos números en los bordes",
                "correct": False,
            },
            {
                "id": "medio",
                "text": "En las tres la letra está sola en el medio",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "La regla del piloto no cambia: bajo la quilla, más de 2 m y no más de 8 m. Pero "
            "hoy cruza un barco mercante grande, de los que vienen a buscar especias, que cala "
            "3 m. ¿Cuántas profundidades ENTERAS, en metros, permiten cruzar?"
        ),
        "polya": {
            "comprender": "Bajo la quilla quedan p − 3 metros, y eso tiene que estar entre 2 (sin incluir) y 8 (incluido).",
            "planear": "Plantear 2 < p − 3 ≤ 8, sumar 3 en las tres partes y contar los enteros.",
            "ejecutar": "5 < p ≤ 11. Los enteros son 6; 7; 8; 9; 10 y 11.",
            "comprobar": "p = 5 deja 2 m, que no es más de 2 ✗; p = 11 deja 8 m ✓. Son 6.",
        },
        "prompt": "¿Cuántas profundidades enteras permiten cruzar?",
        "answer": "6",
        "hints": {
            "n1": "Plantea 2 < p − 3 ≤ 8.",
            "n2": "Suma 3 en las tres partes: 5 < p ≤ 11.",
            "n3": "El 5 no cuenta y el 11 sí: de 6 a 11.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes cruzar el canal.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya mueves los dos bordes cuando mueves el medio.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo las dobles "
            "desigualdades antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"Resuelve $3x+1<13$. La solución es $x<k$. ¿Cuánto vale $k$?",
                "answer": "4",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuál de estos números cumple A LA VEZ $x\ge -2$ y $x<3$?",
                "options": [
                    {"id": "both", "text": r"$-2$", "latex": r"-2"},
                    {"id": "edge", "text": r"$3$", "latex": r"3"},
                    {"id": "one", "text": r"$4$", "latex": r"4"},
                ],
                "expected": "both",
                "misconception_by_option": {
                    "edge": "lee_intervalo_abierto_como_cerrado",
                    "one": "se_queda_con_una_sola_condicion",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    r"En $1\le x-3\le 6$ el aprendiz suma 3 solo en el medio y escribe "
                    r"$1\le x\le 6$. ¿Está bien?"
                ),
                "options": [
                    {"id": "three", "text": r"No: se suma en las tres partes, $4\le x\le 9$"},
                    {"id": "fixed", "text": "Sí: los bordes son números fijos y no se tocan"},
                    {"id": "left", "text": "No: había que sumar 3 solo al borde izquierdo"},
                ],
                "expected": "three",
                "misconception_by_option": {
                    "fixed": "opera_solo_un_lado_de_la_doble_desigualdad",
                    "left": "opera_solo_un_lado_de_la_doble_desigualdad",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de pasar a la bodega de la canoa.",
            "consolidacion": "Resuelto con ayuda: los dos bordes ya se mueven juntos, falta que salga solo.",
            "sin_ayuda": "Canal cruzado. Ningún borde se quedó atrás.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Los dos bordes recibieron lo mismo que el medio.",
        "default": (
            "Prueba los dos bordes en la desigualdad del principio: cada uno tiene que cumplir "
            "su mitad, la de la izquierda y la de la derecha. Si uno falla, ese borde no se "
            "movió con el medio."
        ),
        "fb_i03_e1_right": (
            "Restaste 3 en el medio y en el borde derecho, pero el izquierdo se quedó en 4. Ese "
            "es el error de la sala: prueba x = 2, que cumple 4 < 2 + 3 y tu despeje lo deja "
            "fuera."
        ),
        "fb_i03_e1_left": (
            "Restaste 3 en el medio y a la izquierda, pero el 10 se quedó quieto. Prueba "
            "x = 9: tu despeje lo acepta y 9 + 3 = 12 no es ≤ 10."
        ),
        "fb_i03_e1_add": (
            "Moviste los tres bordes, pero sumando. Para dejar x sola en x + 3 hay que restar 3."
        ),
        "fb_i03_e4_one": (
            "Esa es solo una de las dos condiciones. «A la vez» pide que se cumplan las dos: "
            "x = 10 cumple x > −2 pero no x ≤ 3."
        ),
        "fb_i03_e4_all": (
            "Eso sería «una u otra». «A la vez» es la intersección: solo los que cumplen las "
            "dos."
        ),
        "fb_i03_e5_fine": (
            "Dividió las tres partes, sí, pero entre −2 sin invertir. Por eso le quedó un tramo "
            "imposible: ningún número es mayor que 1 y menor que −3."
        ),
        "fb_i03_e5_one": (
            "Las tres partes se dividen entre el mismo −2, así que los DOS sentidos se "
            "invierten."
        ),
        "fb_i03_e5_middle": (
            "Dividir solo el medio deja los bordes con números que no corresponden. Lo que se "
            "hace al medio se hace a las tres partes."
        ),
        "fb_i03_e6_trap": (
            "5 < x < 2 pide un número mayor que 5 Y menor que 2 al mismo tiempo, y no existe. "
            "El orden de los bordes importa: 2 < x < 5 es otra cosa."
        ),
        "fb_i03_e6_union": (
            "Eso sería «x < 2 o x > 5». Una doble desigualdad pide las dos condiciones a la vez, "
            "y aquí no se pueden cumplir juntas."
        ),
    },
    "closing": (
        "Ya sabes cruzar el canal: mover los dos bordes con el medio, darles la vuelta a los "
        "dos cuando divides entre un negativo, y reconocer cuándo no hay paso. Fuera del "
        "arrecife empieza el viaje de verdad, y lo que manda ahí es cuánto lleva la canoa en "
        "la bodega. Las cuentas que salen con decimales tienen que convertirse en cantidades "
        "enteras, y no siempre se redondea como en clase."
    ),
    "validation_status": "F6_I03_11bloques",
}

"""Q03 · El puente colgante — todo lo que cruza el igual cambia de signo, también la x.

Tercera sala de la Casa de los quipus (Perú). Guía: Kusi.
Vocabulario propio: puente colgante, soga de ichu, rollo, orilla, trenzador,
cuadrilla. Nada de cuerdas con nudos (cuerda madre), cestos ni mazorcas (depósito
de maíz), andenes ni surcos (terrazas de cultivo).

Error focal: agrupar las incógnitas sin cambiar el signo del término que cruza
(5x − 3 = 2x + 9 → 5x + 2x = 9 + 3). Es la versión con letra del error del
depósito: quien ya invierte los números sigue llevando la x «tal cual», porque
cree que los términos semejantes se juntan como estén. Con paréntesis se suma el
error de la obra de la pirámide: el menos delante afecta a todo lo de dentro.

Ambientación: los incas tendían puentes colgantes de sogas de paja trenzada
(ichu) sobre los ríos de los Andes; uno de ellos, el Q'eswachaka, se sigue
renovando cada año.

Ítems derivados de Hipertexto U7 p180 (A2a, A2d, A2f, A3a, A5c) y p182 (A2c).
"""

NODE_ID = "ALG-N5-Q03-INCOGNITA-A-AMBOS-LADOS"
CONCEPT_SLUG = "ecuaciones_con_incognita_a_ambos_lados"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "ecuaciones_con_incognita_a_ambos_lados",
    "misconception": "agrupa_incognitas_sin_cambiar_signo",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El puente colgante · Incógnita a ambos lados",
    "house": "El puente colgante",
    "guide": "Kusi",
    "finish_label": "Subir a las terrazas de cultivo",
    "title": "Todo término que cruza el igual cambia de signo, también el de la x",
    "intro": (
        "En el depósito la x estaba sola en un lado y los números en el otro. Sobre el río "
        "eso ya no pasa: hay incógnita en las dos orillas, y antes de despejar hay que "
        "reunirla en una. Lo que sabes de los números vale igual para la x, aunque a "
        "primera vista no lo parezca."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de pisar el puente. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"Reduce $5x-2x$. ¿Qué coeficiente queda?",
                "answer": "3",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿A qué equivale $-(x-4)$?",
                "options": [
                    {"id": "ok", "text": r"$-x+4$", "latex": r"-x+4"},
                    {"id": "first", "text": r"$-x-4$", "latex": r"-x-4"},
                    {"id": "none", "text": r"$x-4$", "latex": r"x-4"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "first": "el_menos_solo_afecta_al_primero",
                    "none": "ignora_el_menos_delante_del_parentesis",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    r"En $4x+3=x+9$, ¿qué se hace en los dos lados para que desaparezca la "
                    r"$x$ de la derecha?"
                ),
                "options": [
                    {"id": "minus", "text": r"Restar $x$"},
                    {"id": "plus", "text": r"Sumar $x$"},
                    {"id": "divide", "text": r"Dividir entre $x$"},
                ],
                "expected": "minus",
                "misconception_by_option": {
                    "plus": "agrupa_incognitas_sin_cambiar_signo",
                    "divide": "divide_entre_la_incognita",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/12-alg-n5-peru/q03-puente-katia.webp",
        "eyebrow": "KatIA · En el puente colgante",
        "title": "Las dos orillas que no se encontraron",
        "body": (
            "El puente cuelga de sogas de ichu, una paja trenzada hasta volverse cable. Cada "
            "orilla trenza su mitad con rollos de soga que miden todos lo mismo, y al final "
            "las dos mitades tienen que medir igual o el puente queda torcido.\n\n"
            "Kusi le explica a KatIA el problema de esta mañana:\n\n"
            "«La orilla izquierda tiene 5 rollos y le cortaron 3 brazas, lo que miden unos "
            "brazos abiertos. La derecha tiene 2 rollos y 9 brazas sueltas. En letras: "
            "$5x-3=2x+9$.»\n\n"
            "«El trenzador de la izquierda juntó los rollos: 5x + 2x = 9 + 3, siete rollos "
            "que miden 12. Cortaron la soga según su cuenta, y las dos mitades no se "
            "encontraron en el medio del río.»"
        ),
        "question": (
            "Si el 3 cambió de signo al cruzar, ¿por qué el 2x de la otra orilla no iba a "
            "cambiarlo?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {
                    "id": "cambia",
                    "text": "Sí cambia: todo término que cruza el igual cambia de signo",
                },
                {"id": "letra", "text": "No cambia: las x son semejantes y se juntan como estén"},
                {"id": "lado", "text": "Depende de hacia qué orilla se lleve"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a poder reunir las incógnitas de las dos "
                "orillas sin perder un signo y comprobar que el puente queda parejo."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Quitar dos rollos de cada orilla",
        "body": (
            "Un término con x es una cantidad como cualquier otra. Si la quieres fuera de una "
            "orilla, la quitas de las dos. Veamos las dos cuentas de esta mañana."
        ),
        "cases": [
            {
                "label": "Restando 2x a las dos orillas",
                "context": r"$5x-3=2x+9$",
                "fraction": r"5x-2x-3=2x-2x+9\ \Rightarrow\ 3x-3=9",
                "division": r"3x=12\ \Rightarrow\ x=4\qquad 17=17\ \checkmark",
                "note": (
                    "Cada orilla perdió dos rollos. En la derecha desaparecen; en la "
                    "izquierda quedan tres. El puente cuadra: 17 brazas a cada lado."
                ),
            },
            {
                "label": "Juntando los rollos como estaban",
                "context": r"$5x-3=2x+9$",
                "fraction": r"5x+2x=9+3\ \Rightarrow\ 7x=12",
                "division": r"x=\dfrac{12}{7}\qquad \dfrac{39}{7}\neq\dfrac{87}{7}",
                "note": (
                    "El 3 cruzó bien, cambiando de signo. Los dos rollos cruzaron sin "
                    "cambiarlo: a la izquierda se le sumaron y a la derecha se le quitaron, así "
                    "que cada orilla recibió una operación distinta."
                ),
            },
        ],
        "resolution": (
            "Cruzar el igual es aplicar el opuesto en los dos lados, y eso no distingue entre "
            "números y letras. El +2x de la derecha se quita sumando −2x a las dos orillas, "
            "así que llega a la izquierda como −2x. Los términos semejantes se juntan "
            "DESPUÉS de cruzar, no en lugar de cruzar."
        ),
    },
    "definition_title": "Ecuaciones con la incógnita a ambos lados",
    "definition_katex": r"ax+b=cx+d\ \Rightarrow\ ax-cx=d-b\ \Rightarrow\ (a-c)x=d-b",
    "definition": (
        "Cuando la incógnita aparece en los dos miembros, se reúnen los términos con x en un "
        "miembro y los números en el otro, aplicando a los dos lados el opuesto de lo que se "
        "quiere mover: todo término que cruza el signo igual cambia de signo, tenga letra o "
        "no. Si hay paréntesis, primero se quitan con la propiedad distributiva, y el número "
        "o el signo que está delante multiplica a TODOS los términos de dentro. Después se "
        "despeja como en una ecuación de dos pasos."
    ),
    "definition_symbols": [
        {
            "symbol": r"ax+b=cx+d",
            "reads": "a equis más b igual a c equis más d",
            "means": "la incógnita está en las dos orillas",
        },
        {
            "symbol": r"-cx",
            "reads": "menos c equis",
            "means": "el opuesto del término con x de la derecha: se suma a los dos miembros",
        },
        {
            "symbol": r"(a-c)x=d-b",
            "reads": "a menos c, por equis, igual a d menos b",
            "means": "las x reunidas en un miembro y los números en el otro",
        },
        {
            "symbol": r"3(x-2)=3x-6",
            "reads": "tres por equis menos dos, igual a tres equis menos seis",
            "means": "el número de delante multiplica a cada término del paréntesis",
        },
        {
            "symbol": r"-(x+2)=-x-2",
            "reads": "menos el paréntesis equis más dos, igual a menos equis menos dos",
            "means": "el menos de delante cambia el signo de todo lo de dentro",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Rollos en las dos orillas",
            "title": "Reunir primero, despejar después",
            "statement": (
                "El problema de esta mañana: $5x-3=2x+9$. ¿Cuánto mide cada rollo de soga?"
            ),
            "latex": r"5x-3=2x+9",
            "image_slot": False,
            "steps": [
                "Decido reunir las x a la izquierda, donde hay más.",
                "Resto 2x a las dos orillas: 5x − 2x − 3 = 9, es decir, 3x − 3 = 9.",
                "Sumo 3 a las dos orillas: 3x = 12.",
                "Divido entre 3: x = 4.",
                "Compruebo en cada orilla: 5 · 4 − 3 = 17 y 2 · 4 + 9 = 17 ✓. Cada rollo mide 4 brazas.",
            ],
            "solution": r"$\begin{aligned}5x-3&=2x+9\\3x&=12\\ x&=4\end{aligned}$",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "Al restar 2x a las dos orillas, ¿por qué desaparece la x de la derecha y "
                    "la de la izquierda no?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Un menos delante del paréntesis",
            "title": "Primero se quita el paréntesis, completo",
            "statement": (
                "Otra cuadrilla anota: $10-(x+2)=2x-1$. ¿Qué valor de x hace parejas las dos "
                "orillas?"
            ),
            "latex": r"10-(x+2)=2x-1",
            "image_slot": False,
            "steps": [
                "El menos delante del paréntesis cambia el signo de los DOS términos: 10 − x − 2.",
                "Reduzco la orilla izquierda: 8 − x = 2x − 1.",
                "Sumo x a las dos orillas, para no quedarme con x negativas: 8 = 3x − 1.",
                "Sumo 1 a las dos orillas: 9 = 3x, así que x = 3.",
                "Compruebo: 10 − (3 + 2) = 5 y 2 · 3 − 1 = 5 ✓.",
            ],
            "solution": r"$\begin{aligned}10-(x+2)&=2x-1\\8-x&=2x-1\\ x&=3\end{aligned}$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El trenzador que juntó los rollos como estaban",
            "statement": "Vuelve la cuenta de la apertura. Así la resolvió el trenzador:",
            "latex": r"5x-3=2x+9",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/12-alg-n5-peru/q03-trampa-rollos.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"5x-3=2x+9\ \Rightarrow\ 5x+2x=9+3\ \Rightarrow\ x=\dfrac{12}{7}",
            "error_note": (
                "Al −3 sí le cambió el signo al cruzar. Al 2x no: lo llevó a la izquierda "
                "sumando, como si las x no cruzaran."
            ),
            "correct_version": {
                "wrong_latex": r"5x+2x=9+3",
                "right_latex": r"5x-2x=9+3\ \Rightarrow\ 3x=12\ \Rightarrow\ x=4",
                "rows": [
                    {
                        "wrong": "Al cruzar, solo cambian de signo los números",
                        "right": "Cambia de signo todo término que cruza, con letra o sin ella",
                    },
                    {
                        "wrong": "Las x se juntan sumando porque son semejantes",
                        "right": "Se juntan después de quitar 2x de las dos orillas: 5x − 2x",
                    },
                ],
            },
            "explain_prompt": (
                "Comprueba x = 4 en las dos orillas y explica por qué la cuenta del trenzador, "
                "que movió bien el 3, falla con el 2x."
            ),
            "steps": [
                "Con x = 4 las dos orillas miden 17: esa es la solución.",
                "El trenzador hizo lo correcto con el 3: estaba restando y llegó sumando.",
                "Con el 2x no: estaba sumando a la derecha y llegó sumando a la izquierda.",
                "Regla para no volver a caer: antes de juntar semejantes, pregúntate de qué orilla viene cada término.",
            ],
            "solution": (
                "x = 4. Las x se reúnen con la misma regla que los números: todo término que "
                "cruza el igual cambia de signo."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La cuenta de la cuadrilla va empezada; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Resuelve $7x+2=3x+18$.",
                "given_steps": [r"7x-3x=18-2", r"4x=16"],
                "blanks": [{"id": "P1-b1", "label": r"x=", "answer": "4"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Resuelve $4(x-1)=2x+6$.",
                "given_steps": [r"4x-4=2x+6"],
                "blanks": [
                    {
                        "id": "P2-b1",
                        "label": r"\text{coeficiente de }x\text{ tras reunir a la izquierda}=",
                        "answer": "2",
                    },
                    {"id": "P2-b2", "label": r"x=", "answer": "5"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $5(x-2)=2(x+7)$. Quita los dos paréntesis antes "
                    "de reunir."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"x=", "answer": "8"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "¿En qué orilla se reúnen las x?",
        "intro": r"$2x+11=5x-4$. Las dos maneras llegan a $x=5$; una se ahorra un signo.",
        "methods": [
            {
                "label": "Método 1 · Siempre a la izquierda",
                "steps": [
                    r"2x-5x=-4-11",
                    r"-3x=-15",
                    r"x=\dfrac{-15}{-3}=5",
                ],
                "note": "Correcto, pero hay que dividir entre un negativo y cuidar dos signos.",
            },
            {
                "label": "Método 2 · En la orilla que tiene más x",
                "steps": [
                    r"11+4=5x-2x",
                    r"15=3x",
                    r"x=5",
                ],
                "note": "Llevando el 2x a la derecha el coeficiente queda positivo.",
            },
        ],
        "question": "¿Importa en qué orilla se reúnen las incógnitas?",
        "insight": (
            "Para el resultado, no: las dos llegan a x = 5, y 2 · 5 + 11 = 21 = 5 · 5 − 4. "
            "Para equivocarse, sí: reunir las x donde el coeficiente es mayor evita dividir "
            "entre un negativo. Lo que no cambia en ninguno de los dos métodos es la regla de "
            "cruzar: el 2x llega a la derecha como −2x, el −4 llega a la izquierda como +4."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuál es la solución de $3x+5=2x-8$?",
            "options": [
                {"id": "ok", "text": r"$x=-13$", "latex": r"x=-13"},
                {"id": "sum", "text": r"$x=-\dfrac{13}{5}$", "latex": r"x=-\dfrac{13}{5}"},
                {"id": "number", "text": r"$x=-3$", "latex": r"x=-3"},
                {"id": "sign", "text": r"$x=13$", "latex": r"x=13"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "sum": "fb_q03_e1_sum",
                "number": "fb_q03_e1_number",
                "sign": "fb_q03_e1_sign",
            },
            "misconception_by_option": {
                "sum": "agrupa_incognitas_sin_cambiar_signo",
                "number": "transpone_sin_invertir_la_operacion",
                "sign": "habito_error_de_calculo_no_de_metodo",
            },
            "hints": {
                "n1": "Reúne las x en la izquierda restando 2x a los dos lados.",
                "n2": "Queda x + 5 = −8.",
                "n3": "Resta 5 a los dos lados.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Resuelve $6x-8=3x+7$. ¿Cuánto vale $x$?",
            "expr": r"6x-8=3x+7",
            "answer": "5",
            "hints": {
                "n1": "Resta 3x a las dos orillas.",
                "n2": "Queda 3x − 8 = 7. Ahora suma 8.",
                "n3": "15 ÷ 3.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Resuelve $x-6=3(x+4)$. ¿Cuánto vale $x$?",
            "expr": r"x-6=3(x+4)",
            "answer": "-9",
            "hints": {
                "n1": "Primero el paréntesis: el 3 multiplica a la x y al 4.",
                "n2": "x − 6 = 3x + 12. Lleva la x a la derecha, donde hay más.",
                "n3": "−18 = 2x.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"Al quitar el paréntesis y reducir $7-(2x-3)$, ¿qué queda?",
            "options": [
                {"id": "ok", "text": r"$10-2x$", "latex": r"10-2x"},
                {"id": "first", "text": r"$4-2x$", "latex": r"4-2x"},
                {"id": "all", "text": r"$10+2x$", "latex": r"10+2x"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "first": "fb_q03_e4_first",
                "all": "fb_q03_e4_all",
            },
            "misconception_by_option": {
                "first": "el_menos_solo_afecta_al_primero",
                "all": "el_menos_solo_afecta_al_primero",
            },
            "hints": {
                "n1": "El menos de delante cambia el signo de los dos términos de dentro.",
                "n2": "−(2x − 3) = −2x + 3.",
                "n3": "7 + 3 = 10.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un trenzador resolvió $3(x-4)=7x-8$ así: $3x-12=7x-8\ \Rightarrow\ "
                r"3x+7x=-8+12\ \Rightarrow\ 10x=4\ \Rightarrow\ x=\dfrac{2}{5}$. "
                "¿Dónde está el error?"
            ),
            "options": [
                {
                    "id": "cross",
                    "text": r"Al reunir: el $7x$ debía cruzar restando, $3x-7x$",
                },
                {
                    "id": "paren",
                    "text": r"Al quitar el paréntesis: $3(x-4)$ es $3x-4$",
                },
                {"id": "number", "text": r"Al reunir: el $-12$ no debía cambiar de signo"},
                {"id": "none", "text": r"En ninguno: $x=\dfrac{2}{5}$ está bien"},
            ],
            "expected": "cross",
            "feedback_by_option": {
                "cross": "correct",
                "paren": "fb_q03_e5_paren",
                "number": "fb_q03_e5_number",
                "none": "fb_q03_e5_none",
            },
            "misconception_by_option": {
                "paren": "multiplica_solo_el_primer_termino_del_parentesis",
                "number": "habito_busca_el_error_donde_no_esta",
                "none": "habito_valida_sin_verificar",
            },
            "hints": {
                "n1": "Revisa de qué orilla viene cada término del tercer paso.",
                "n2": "El 7x estaba sumando a la derecha. ¿Cómo llega a la izquierda?",
                "n3": "3x − 7x = −4x, y −4x = 4 da x = −1.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Cuando una x cruza al otro lado no cambia de signo, "
                "porque las x son semejantes y se juntan como estén.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: todo término que cruza el igual cambia de signo, tenga letra o no",
                },
                {"id": "true", "text": "Verdadera: los semejantes se suman sin más"},
                {
                    "id": "true_left",
                    "text": "Verdadera cuando la x se lleva hacia la izquierda",
                },
                {
                    "id": "false_numbers",
                    "text": "Falsa: la x sí cambia; son los números los que cruzan como están",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_q03_e6_trap",
                "true_left": "fb_q03_e6_left",
                "false_numbers": "fb_q03_e6_numbers",
            },
            "misconception_by_option": {
                "true": "agrupa_incognitas_sin_cambiar_signo",
                "true_left": "agrupa_incognitas_sin_cambiar_signo",
                "false_numbers": "transpone_sin_invertir_la_operacion",
            },
            "hints": {
                "n1": "Prueba con x + 6 = 3x + 2: ¿qué pasa si juntas x + 3x?",
                "n2": "Saldría 4x = −4, x = −1, y 5 no es −1.",
                "n3": "Restando 3x a los dos lados queda −2x = −4, x = 2: 8 = 8.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                r"Dos cuadrillas trenzan desde las dos orillas. ¿Cuáles de estas ecuaciones "
                r"tienen solución $x=2$? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$4x+1=x+7$"},
                {"id": "ok2", "text": r"$3(x+1)=5x-1$"},
                {"id": "no1", "text": r"$3x-1=x+7$"},
                {"id": "no2", "text": r"$12-(x-4)=x+4$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "agrupa_incognitas_sin_cambiar_signo",
                "no2": "el_menos_solo_afecta_al_primero",
            },
            "hints": {
                "n1": "No resuelvas: sustituye x = 2 en las dos orillas de cada una.",
                "n2": "En 3x − 1 = x + 7, con x = 2 da 5 y 9.",
                "n3": "Son dos. Las otras dos dan 2 solo si se pierde un signo por el camino.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Cambió de signo todo lo que cruzó?",
        "title": "Las orillas se reúnen con una sola regla",
        "intro": (
            "Cada fila es un paso hecho sobre el puente. La pregunta es la misma para "
            "números, letras y paréntesis: ¿cruzó cambiando de signo?"
        ),
        "rows": [
            {
                "name": "Las x reunidas restando",
                "symbol": r"3x=12",
                "latex": r"5x-3=2x+9\ \Rightarrow\ 5x-2x=9+3",
                "closed": "yes",
                "note": "El 2x y el −3 cruzaron los dos con el signo cambiado.",
            },
            {
                "name": "Las x juntadas como estaban",
                "symbol": r"7x=12",
                "latex": r"5x-3=2x+9\ \Rightarrow\ 5x+2x=9+3",
                "closed": "no",
                "note": "El número cruzó bien y la x no. Es el error de la sala.",
            },
            {
                "name": "Menos delante, todo cambiado",
                "symbol": r"8-x",
                "latex": r"10-(x+2)=10-x-2",
                "closed": "yes",
                "note": "El menos afectó a los dos términos del paréntesis.",
            },
            {
                "name": "Menos delante, solo el primero",
                "symbol": r"12-x",
                "latex": r"10-(x+2)=10-x+2",
                "closed": "no",
                "note": "El menos solo le llegó a la x: el +2 de dentro tenía que salir como −2.",
            },
            {
                "name": "Reunidas en la otra orilla",
                "symbol": r"15=3x",
                "latex": r"2x+11=5x-4\ \Rightarrow\ 11+4=5x-2x",
                "closed": "yes",
                "note": "Da igual la orilla elegida si todo lo que cruza cambia de signo.",
            },
            {
                "name": "Acierta por estar en cero",
                "symbol": r"x=0",
                "latex": r"x+6=3x+6\ \Rightarrow\ x+3x=6-6",
                "closed": "partial",
                "note": (
                    "El 3x cruzó sin cambiar de signo y aun así sale x = 0, la solución "
                    "correcta: con la derecha en cero cualquier coeficiente da 0. Con "
                    "3x + 6 = x + 10 el mismo descuido da 1 en vez de 2."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **todo término que cruza el igual cambia de signo, sea "
            "número o letra.** Los semejantes se juntan después, y la comprobación se hace en "
            "las dos orillas."
        ),
    },
    "abstraction_question": {
        "prompt": (
            "Las tres cuentas parten de la misma ecuación. ¿Qué distingue a la primera de las "
            "otras dos?"
        ),
        "thumbnails": [
            r"4x-1=x+8\ \Rightarrow\ 3x=9",
            r"4x-1=x+8\ \Rightarrow\ 5x=9",
            r"4x-1=x+8\ \Rightarrow\ 3x=7",
        ],
        "options": [
            {
                "id": "all_sign",
                "text": "Solo en la primera cambió de signo todo lo que cruzó el igual",
                "correct": True,
            },
            {
                "id": "left",
                "text": "Solo la primera reunió las x en la izquierda",
                "correct": False,
            },
            {
                "id": "numbers",
                "text": "Solo en la primera se movieron números de orilla",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "En la orilla izquierda hay 3 rollos de soga y 14 brazas sueltas; en la derecha, "
            "5 rollos iguales a esos y 2 brazas sueltas. Para que el puente quede parejo, las "
            "dos mitades tienen que medir lo mismo. ¿Cuántas brazas mide cada rollo?"
        ),
        "polya": {
            "comprender": "Las dos orillas miden lo mismo: 3x + 14 = 5x + 2.",
            "planear": "Reunir las x en la derecha, donde hay más, y los números en la izquierda.",
            "ejecutar": "14 − 2 = 5x − 3x, así que 12 = 2x y x = 6.",
            "comprobar": "3 · 6 + 14 = 32 y 5 · 6 + 2 = 32 ✓.",
        },
        "prompt": "¿Cuántas brazas mide cada rollo?",
        "answer": "6",
        "hints": {
            "n1": "Escribe las dos mitades y pon el signo igual entre ellas.",
            "n2": "Resta 3x y resta 2 en las dos orillas.",
            "n3": "12 = 2x.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes reunir las dos orillas.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: la x ya cruza el igual con el signo cambiado.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo cómo se reúnen las "
            "incógnitas antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"Reduce $7x-3x$. ¿Qué coeficiente queda?",
                "answer": "4",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿A qué equivale $-(x-6)$?",
                "options": [
                    {"id": "ok", "text": r"$-x+6$", "latex": r"-x+6"},
                    {"id": "first", "text": r"$-x-6$", "latex": r"-x-6"},
                    {"id": "none", "text": r"$x-6$", "latex": r"x-6"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "first": "el_menos_solo_afecta_al_primero",
                    "none": "ignora_el_menos_delante_del_parentesis",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    r"En $6x-2=2x+10$, ¿qué se hace en los dos lados para que desaparezca el "
                    r"$2x$ de la derecha?"
                ),
                "options": [
                    {"id": "minus", "text": r"Restar $2x$"},
                    {"id": "plus", "text": r"Sumar $2x$"},
                    {"id": "divide", "text": r"Dividir entre $2x$"},
                ],
                "expected": "minus",
                "misconception_by_option": {
                    "plus": "agrupa_incognitas_sin_cambiar_signo",
                    "divide": "divide_entre_la_incognita",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de subir a las terrazas de cultivo.",
            "consolidacion": (
                "Resuelto con ayuda: la regla de cruzar ya está, falta que la x la siga sola."
            ),
            "sin_ayuda": "Puente parejo. Ningún término cruzó sin cambiar de signo.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Las dos orillas miden lo mismo.",
        "default": (
            "Todo término que cruza el signo igual cambia de signo, tenga x o no. Reúne, "
            "despeja y sustituye en las dos orillas: si dan lo mismo, el puente queda parejo."
        ),
        "fb_q03_e1_sum": (
            "El 2x cruzó a la izquierda sumando: 3x + 2x. Estaba sumando a la derecha, así "
            "que llega restando: 3x − 2x. Ese es el error de la sala."
        ),
        "fb_q03_e1_number": (
            "Las x quedaron bien reunidas, pero el 5 cruzó sumando: −8 + 5. Al cruzar, el +5 "
            "llega como −5."
        ),
        "fb_q03_e1_sign": (
            "Casi: x + 5 = −8 da x = −8 − 5. Sustituye 13 y verás que las orillas dan 44 y " "18."
        ),
        "fb_q03_e4_first": (
            "El menos cambió el signo del 2x y no el del −3. A los dos términos les toca: "
            "−(2x − 3) = −2x + 3."
        ),
        "fb_q03_e4_all": (
            "El menos cambió el signo del −3, pero no el del 2x. Les toca a los dos términos "
            "de dentro: −(2x − 3) = −2x + 3, y queda 10 − 2x."
        ),
        "fb_q03_e5_paren": (
            "Ese paso está bien: el trenzador sí multiplicó el 3 por los dos términos, "
            "3x − 12. El fallo está después."
        ),
        "fb_q03_e5_number": (
            "El −12 cruzó bien: estaba restando y llegó sumando. El que cruzó sin cambiar es "
            "otro término."
        ),
        "fb_q03_e5_none": (
            r"Sustituye $x=\dfrac{2}{5}$: la izquierda da $-\dfrac{54}{5}$ y la derecha "
            r"$-\dfrac{26}{5}$. Las orillas no coinciden."
        ),
        "fb_q03_e6_trap": (
            "Con x + 6 = 3x + 2, juntar x + 3x da x = −1, y con −1 las orillas dan 5 y −1. "
            "La x cruza como cualquier término: cambiando de signo."
        ),
        "fb_q03_e6_left": (
            "La orilla de destino no importa: hacia la izquierda o hacia la derecha, el "
            "término que cruza cambia de signo."
        ),
        "fb_q03_e6_numbers": (
            "Los números también cambian al cruzar: es lo que viste en el depósito de maíz. "
            "La regla es una para todos los términos."
        ),
    },
    "closing": (
        "Ya reúnes las incógnitas de las dos orillas sin perder un signo, y quitas un "
        "paréntesis con el menos delante sin dejar a nadie atrás. Arriba, en las terrazas de "
        "cultivo, la x llega repartida en fracciones, y a veces escondida en un denominador."
    ),
    "validation_status": "F5_Q03_11bloques",
}

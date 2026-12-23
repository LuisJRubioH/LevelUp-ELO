"""D02 · La plaza de los dos calendarios — lo común entra una sola vez.

Segunda sala de la ciudad de los dos calendarios (México, ciudad maya). Guía: Itzel.
Vocabulario propio: rueda, vuelta, cuenta de días, coincidencia, fecha, piedra de la plaza.
Nada de glifos ni pinceles (D01), cacao ni puestos (D03), ni escalones (D04).

El vínculo del lugar es real y es el corazón de la sala: la cuenta de 260 días y la de 365
vuelven a coincidir cada 18 980 días, que son 52 vueltas de 365 y 73 de 260. Es el MCM:
260 = 2²·5·13 y 365 = 5·73 comparten el 5, y el producto 260 · 365 = 94 900 lo cuenta dos
veces. Lo que se trabajó con números en Atenas (MCD) y en Esparta (MCM) se trabaja aquí con
polinomios, que primero hay que abrir.

Error focal: repetir los factores comunes al armar el MCM de polinomios —escribir
(x + 1)³(x − 1) para (x + 1)² y (x + 1)(x − 1)—. Un múltiplo común con factores de sobra
sigue siendo común; deja de ser el mínimo.

Ítems de práctica derivados de Hipertexto 8 U6 p139 (A5i, A7), p142 (A3b, A5b, A6a) y
p166 (A3c).
"""

NODE_ID = "ALG-N4-D02-MCM-POLINOMIOS"
CONCEPT_SLUG = "mcd_y_mcm_de_polinomios"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "mcd_y_mcm_de_polinomios",
    "misconception": "mcm_polinomios_repite_factores_comunes",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "La plaza de los dos calendarios · MCD y MCM de polinomios",
    "house": "La plaza de los dos calendarios",
    "guide": "Itzel",
    "finish_label": "Bajar al mercado del cacao",
    "title": "Lo que comparten dos cuentas se cuenta una sola vez",
    "intro": (
        "En Esparta las rutas de dos barcos coincidían en el mínimo común múltiplo, y el "
        "producto solo acertaba cuando no compartían nada. Aquí las cuentas son polinomios. "
        "Para saber qué comparten hay que abrirlos, y lo que comparten entra una sola vez, "
        "con su potencia más alta."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de cruzar la plaza. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": "¿Cuál es el mínimo común múltiplo de 4 y 6?",
                "answer": "12",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Qué factor comparten $x^{2}+2x$ y $x^{2}-4$?",
                "options": [
                    {"id": "both", "text": r"$(x+2)$"},
                    {"id": "x", "text": r"$x$"},
                    {"id": "none", "text": "Ninguno: no se parecen"},
                ],
                "expected": "both",
                "misconception_by_option": {
                    "x": "mcd_toma_factores_no_comunes",
                    "none": "no_factoriza_antes_de_comparar",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Cuál es el mínimo común múltiplo de $a^{2}$ y $a^{3}$?",
                "options": [
                    {"id": "max", "text": r"$a^{3}$"},
                    {"id": "sum", "text": r"$a^{5}$"},
                    {"id": "min", "text": r"$a^{2}$"},
                ],
                "expected": "max",
                "misconception_by_option": {
                    "sum": "mcm_polinomios_repite_factores_comunes",
                    "min": "confunde_mcm_con_mcd",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/11-alg-n4-mexico/d02-calendarios-katia.webp",
        "eyebrow": "KatIA · En la plaza de los dos calendarios",
        "title": "La fecha que tardó cinco veces más",
        "body": (
            "En la plaza, Itzel ha trazado en el suelo dos ruedas. La pequeña tiene 260 "
            "casillas y la grande 365. Cada día las dos avanzan una casilla, y la pareja de "
            "fechas que marcan juntas no se repite hasta que las dos ruedas vuelven a "
            "empezar a la vez.\n\n"
            "Itzel señala una piedra con una cuenta raspada:\n\n"
            "«Un aprendiz quiso saber cuándo volverían a coincidir. Pensó: si una da vueltas "
            "de 260 y la otra de 365, coinciden cuando pasen 260 × 365 días. Grabó 94 900.»\n\n"
            "«Las ruedas coincidieron mucho antes: a los 18 980 días, 52 vueltas de la grande. "
            "La fecha que grabó él no es falsa, también es una coincidencia, pero tardó cinco "
            "veces más en llegar.»"
        ),
        "question": (
            "Si las dos cuentas comparten un factor, ¿cuántas veces debe aparecer en el día "
            "en que coinciden por primera vez?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "una", "text": "Una sola vez, con su potencia más alta"},
                {"id": "dos", "text": "Dos veces: una por cada rueda"},
                {"id": "ninguna", "text": "Ninguna: lo común se quita"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una prueba para saber si una "
                "coincidencia es la primera o una que llega tarde."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Abrir las dos cuentas antes de juntarlas",
        "body": (
            "Con números se abre en primos; con polinomios, en factores. En los dos casos se "
            "mira qué comparten antes de multiplicar nada."
        ),
        "cases": [
            {
                "label": "Las dos ruedas",
                "context": r"$260=2^{2}\cdot 5\cdot 13$ y $365=5\cdot 73$",
                "fraction": r"260\cdot 365=2^{2}\cdot 5\cdot 5\cdot 13\cdot 73",
                "division": r"2^{2}\cdot 5\cdot 13\cdot 73=18\,980",
                "note": (
                    "El producto mete el 5 dos veces. Con el 5 una sola vez sale 18 980, que "
                    "son 73 vueltas de 260 y 52 de 365."
                ),
            },
            {
                "label": "Dos cuentas con letras",
                "context": r"$(x+1)^{2}$ y $(x+1)(x-1)$",
                "fraction": r"(x+1)^{2}\cdot(x+1)(x-1)=(x+1)^{3}(x-1)",
                "division": r"(x+1)^{2}(x-1)",
                "note": (
                    "El factor (x + 1) está en las dos. Basta con la potencia más alta que "
                    "aparezca, el cuadrado: la primera cuenta ya lo trae completo."
                ),
            },
        ],
        "resolution": (
            "Para coincidir con las dos cuentas basta con contener a cada una. Cada factor "
            "entra una sola vez, con la potencia más alta que tenga en alguna de ellas: ese es "
            "el MCM. Y lo que de verdad comparten, cada factor común con su potencia más "
            "baja, es el MCD. Multiplicar las cuentas enteras solo da el MCM cuando no "
            "comparten nada."
        ),
    },
    "definition_title": "MCD y MCM de polinomios",
    "definition_katex": (
        r"A=(x+1)^{2}(x-1),\ \ B=(x+1)(x+2)"
        r"\ \Rightarrow\ \text{MCD}=x+1,\ \ \text{MCM}=(x+1)^{2}(x-1)(x+2)"
    ),
    "definition": (
        "Para hallar el MCD y el MCM de varios polinomios, primero se FACTORIZA cada uno por "
        "completo, también su parte numérica. El MCD es el producto de los factores COMUNES "
        "a todos, cada uno con su MENOR exponente. El MCM es el producto de TODOS los "
        "factores que aparezcan, comunes o no, cada uno UNA sola vez y con su MAYOR "
        "exponente. Si no comparten ningún factor, el MCD es 1 y el MCM es el producto."
    ),
    "definition_symbols": [
        {
            "symbol": r"\text{MCD}(A,B)",
            "reads": "máximo común divisor de A y B",
            "means": "lo que comparten: factores comunes con su menor exponente, como en Atenas",
        },
        {
            "symbol": r"\text{MCM}(A,B)",
            "reads": "mínimo común múltiplo de A y B",
            "means": "la primera coincidencia: todos los factores, una vez y con su mayor exponente",
        },
        {
            "symbol": r"(x+1)^{2}",
            "reads": "equis más uno, al cuadrado",
            "means": "un factor que se repite: se cuenta por su exponente, no se escribe dos veces",
        },
        {
            "symbol": r"260\cdot 365=5\cdot 18\,980",
            "reads": "doscientos sesenta por trescientos sesenta y cinco, igual a cinco por dieciocho mil novecientos ochenta",
            "means": "el producto es el MCM multiplicado por lo que comparten: el 5 contado dos veces",
        },
        {
            "symbol": r"\text{MCD}=1",
            "reads": "máximo común divisor igual a uno",
            "means": "no comparten nada: solo entonces el MCM es el producto",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Un factor repetido",
            "title": "Comunes con el menor exponente, todos con el mayor",
            "statement": (
                r"Itzel anota dos cuentas en la piedra: $x^{2}-1$ y $x^{2}+2x+1$. Halla su "
                "MCD y su MCM."
            ),
            "latex": r"x^{2}-1,\quad x^{2}+2x+1",
            "image_slot": False,
            "steps": [
                "Abro las dos: x² − 1 = (x + 1)(x − 1) y x² + 2x + 1 = (x + 1)².",
                "Común a las dos: (x + 1). Exponentes 1 y 2; para el MCD tomo el menor. MCD = x + 1.",
                "Todos los factores: (x + 1) y (x − 1). Para el MCM, (x + 1) con su mayor exponente, 2, y (x − 1) con 1.",
                "MCM = (x + 1)²(x − 1). Cada factor aparece una sola vez.",
                "Compruebo que es el mínimo: si le quito un (x + 1), ya no contiene a (x + 1)².",
            ],
            "solution": r"$\text{MCD}=x+1$, $\ \text{MCM}=(x+1)^{2}(x-1)$",
            "self_explanation": {
                "step_index": 2,
                "prompt": (
                    "¿Por qué (x + 1) entra al cuadrado en el MCM y no al cubo, si aparece en "
                    "las dos cuentas?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Números y letras",
            "title": "La parte numérica también se abre",
            "statement": (
                r"Dos cuentas con coeficientes: $4x^{2}-8x$ y $6x^{2}-24$. Halla su MCD y su "
                "MCM."
            ),
            "latex": r"4x^{2}-8x,\quad 6x^{2}-24",
            "image_slot": False,
            "steps": [
                "Abro: 4x² − 8x = 4x(x − 2) y 6x² − 24 = 6(x² − 4) = 6(x − 2)(x + 2).",
                "Números: MCD(4, 6) = 2 y MCM(4, 6) = 12, como en el puerto.",
                "Letras: común a las dos solo (x − 2). La x y el (x + 2) están en una sola.",
                "MCD = 2(x − 2).",
                "MCM = 12x(x − 2)(x + 2): todos los factores, cada uno una vez.",
            ],
            "solution": r"$\text{MCD}=2(x-2)$, $\ \text{MCM}=12x(x-2)(x+2)$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que grabó dos veces la misma vuelta",
            "statement": (
                r"El aprendiz de la piedra busca ahora el MCM de $(x-3)^{2}$ y $x^{2}-9$. "
                "Abre bien las dos cuentas y luego las junta así:"
            ),
            "latex": r"(x-3)^{2},\quad x^{2}-9",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/11-alg-n4-mexico/d02-trampa-piedra.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"\text{MCM}=(x-3)^{2}(x-3)(x+3)=(x-3)^{3}(x+3)",
            "error_note": (
                "Juntó las dos cuentas enteras. El (x − 3) que ya venía en la primera lo volvió "
                "a meter con la segunda."
            ),
            "correct_version": {
                "wrong_latex": r"(x-3)^{3}(x+3)",
                "right_latex": r"(x-3)^{2}(x+3)",
                "rows": [
                    {
                        "wrong": "Cada cuenta aporta todos sus factores",
                        "right": "Cada factor entra una vez, con su exponente más alto",
                    },
                    {
                        "wrong": "Si contiene a las dos, es el MCM",
                        "right": "Si contiene a las dos, es común; además tiene que ser el mínimo",
                    },
                ],
            },
            "explain_prompt": (
                "Comprueba que (x − 3)³(x + 3) contiene a las dos cuentas, y explica entonces "
                "por qué no es su MCM."
            ),
            "steps": [
                "(x − 3)³(x + 3) contiene a (x − 3)² y a (x − 3)(x + 3). Es un múltiplo común.",
                "Pero le sobra un (x − 3): sin él, (x − 3)²(x + 3) sigue conteniendo a las dos.",
                "Exponentes de (x − 3): 2 en la primera, 1 en la segunda. Se toma el 2, no 2 + 1.",
                "Regla para no volver a caer: los exponentes no se suman, se compara cuál es el mayor.",
            ],
            "solution": (
                "MCM = (x − 3)²(x + 3). El del aprendiz es una coincidencia verdadera, pero "
                "llega tarde: no es la primera."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La cuenta va empezada; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Halla el MCM de $x^{2}-4$ y $x+2$.",
                "given_steps": [
                    r"x^{2}-4=(x+2)(x-2)",
                    r"x+2",
                ],
                "blanks": [
                    {
                        "id": "P1-b1",
                        "label": r"\text{exponente de }(x+2)\text{ en el MCM}=",
                        "answer": "1",
                    }
                ],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Halla el MCD de $12x^{2}y$ y $18xy^{3}$.",
                "given_steps": [
                    r"12x^{2}y=2^{2}\cdot 3\cdot x^{2}y",
                    r"18xy^{3}=2\cdot 3^{2}\cdot xy^{3}",
                ],
                "blanks": [
                    {"id": "P2-b1", "label": r"\text{coeficiente del MCD}=", "answer": "6"},
                    {
                        "id": "P2-b2",
                        "label": r"\text{exponente de }y\text{ en el MCD}=",
                        "answer": "1",
                    },
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: el MCM de $x^{2}+x-2$ y $x^{2}-4x+3$. Ábrelos antes "
                    "de contar."
                ),
                "given_steps": [],
                "blanks": [
                    {
                        "id": "P3-b1",
                        "label": r"\text{factores distintos en el MCM}=",
                        "answer": "3",
                    }
                ],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de comprobar que la coincidencia es la primera",
        "intro": (
            r"$(x+1)^{2}$ y $(x+1)(x-1)$. Un aprendiz propone $(x+1)^{3}(x-1)$. Las dos "
            "pruebas lo revisan; solo una lo descarta."
        ),
        "methods": [
            {
                "label": "Método 1 · ¿Contiene a las dos?",
                "steps": [
                    r"(x+1)^{3}(x-1)\div(x+1)^{2}=(x+1)(x-1)",
                    r"(x+1)^{3}(x-1)\div\big[(x+1)(x-1)\big]=(x+1)^{2}",
                    r"\text{divide exacto a las dos}\ \checkmark",
                ],
                "note": "Confirma que es una coincidencia. Cualquier múltiplo común la pasa.",
            },
            {
                "label": "Método 2 · ¿Le sobra algo?",
                "steps": [
                    r"\text{quito un }(x+1):\ (x+1)^{2}(x-1)",
                    r"\text{¿sigue conteniendo a las dos? Sí}",
                    r"\text{entonces sobraba: no es el mínimo}",
                ],
                "note": "Distingue la primera coincidencia de las que llegan tarde.",
            },
        ],
        "question": "¿Cuál de las dos detecta un factor común repetido?",
        "insight": (
            "La segunda. Dividir comprueba que el candidato es múltiplo de las dos cuentas, y "
            "un candidato con factores de sobra también lo es: 94 900 también es múltiplo de "
            "260 y de 365. Por eso la comprobación de esta plaza es quitar un factor y "
            "mirar si todavía coincide. Si coincide sin él, ese factor estaba repetido."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuál es el MCM de $(x+2)^{2}$ y $(x+2)(x-5)$?",
            "options": [
                {"id": "ok", "text": r"$(x+2)^{2}(x-5)$", "latex": r"(x+2)^{2}(x-5)"},
                {"id": "rep", "text": r"$(x+2)^{3}(x-5)$", "latex": r"(x+2)^{3}(x-5)"},
                {"id": "low", "text": r"$(x+2)(x-5)$", "latex": r"(x+2)(x-5)"},
                {"id": "mcd", "text": r"$(x+2)$", "latex": r"(x+2)"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "rep": "fb_d02_e1_rep",
                "low": "fb_d02_e1_low",
                "mcd": "fb_d02_e1_mcd",
            },
            "misconception_by_option": {
                "rep": "mcm_polinomios_repite_factores_comunes",
                "low": "mcm_toma_el_menor_exponente",
                "mcd": "confunde_mcm_con_mcd",
            },
            "hints": {
                "n1": "Los dos ya están abiertos. Haz la lista de factores distintos.",
                "n2": "(x + 2) aparece con exponentes 2 y 1; (x − 5) con exponente 1.",
                "n3": "Cada factor una vez, con su exponente mayor.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuál es el coeficiente del MCM de $9ab^{3}$ y $15a^{3}b^{2}$?",
            "expr": r"\text{MCM}(9,\ 15)",
            "answer": "45",
            "hints": {
                "n1": "La parte numérica del MCM es el MCM de los coeficientes.",
                "n2": "9 = 3² y 15 = 3 · 5.",
                "n3": "3² · 5.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"¿Con qué exponente entra $(x-1)$ en el MCM de $(x-1)^{3}(x+2)$ y "
                r"$(x-1)^{2}(x+4)^{2}$?"
            ),
            "expr": r"(x-1)^{3}\ \text{y}\ (x-1)^{2}",
            "answer": "3",
            "hints": {
                "n1": "En el MCM cada factor entra una sola vez.",
                "n2": "Los exponentes de (x − 1) son 3 y 2.",
                "n3": "Se toma el mayor, no la suma.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuál es el MCD de $2a^{2}+2a-40$ y $4a^{2}-12a-16$?",
            "options": [
                {"id": "ok", "text": r"$2(a-4)$", "latex": r"2(a-4)"},
                {"id": "bare", "text": r"$a-4$", "latex": r"a-4"},
                {"id": "big", "text": r"$4(a-4)$", "latex": r"4(a-4)"},
                {"id": "mcm", "text": r"$4(a-4)(a+5)(a+1)$", "latex": r"4(a-4)(a+5)(a+1)"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "bare": "fb_d02_e4_bare",
                "big": "fb_d02_e4_big",
                "mcm": "fb_d02_e4_mcm",
            },
            "misconception_by_option": {
                "bare": "factor_comun_incompleto",
                "big": "mcd_es_el_mayor_de_los_numeros",
                "mcm": "confunde_mcd_con_mcm",
            },
            "hints": {
                "n1": "Saca primero el factor común numérico de cada uno.",
                "n2": "2(a + 5)(a − 4) y 4(a − 4)(a + 1).",
                "n3": "Común: el MCD de 2 y 4, y el factor (a − 4).",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un aprendiz calcula el MCM de $x^{2}+2x+1$ y $x^{2}-1$ y graba "
                r"$(x+1)^{2}(x+1)(x-1)$. ¿Qué le dice Itzel?"
            ),
            "options": [
                {
                    "id": "rep",
                    "text": r"Repitió $(x+1)$: el MCM es $(x+1)^{2}(x-1)$",
                },
                {"id": "fine", "text": "Está bien: aparecen todos los factores de las dos"},
                {"id": "low", "text": r"Sobra el cuadrado: el MCM es $(x+1)(x-1)$"},
                {
                    "id": "prod",
                    "text": r"Debía dejarlo sin abrir: $(x^{2}+2x+1)(x^{2}-1)$",
                },
            ],
            "expected": "rep",
            "feedback_by_option": {
                "rep": "correct",
                "fine": "fb_d02_e5_fine",
                "low": "fb_d02_e5_low",
                "prod": "fb_d02_e5_prod",
            },
            "misconception_by_option": {
                "fine": "mcm_polinomios_repite_factores_comunes",
                "low": "mcm_toma_el_menor_exponente",
                "prod": "mcm_es_el_producto_de_los_numeros",
            },
            "hints": {
                "n1": "Abre las dos: (x + 1)² y (x + 1)(x − 1).",
                "n2": "¿Cuál es el exponente más alto de (x + 1) en alguna de las dos?",
                "n3": "Es 2. Lo que grabó el aprendiz tiene (x + 1)³.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «El producto de dos polinomios contiene a los dos; por "
                "tanto, es su MCM.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: es múltiplo común, pero solo es el mínimo si no comparten factores",
                },
                {"id": "true", "text": "Verdadera: si contiene a los dos, es el MCM"},
                {
                    "id": "true_open",
                    "text": "Verdadera, siempre que se multipliquen ya factorizados",
                },
                {
                    "id": "false_never",
                    "text": "Falsa: el producto no es múltiplo de ninguno de los dos",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_d02_e6_trap",
                "true_open": "fb_d02_e6_open",
                "false_never": "fb_d02_e6_never",
            },
            "misconception_by_option": {
                "true": "mcm_polinomios_repite_factores_comunes",
                "true_open": "mcm_polinomios_repite_factores_comunes",
                "false_never": "confunde_multiplo_con_divisor",
            },
            "hints": {
                "n1": "Prueba con 260 y 365: ¿es 94 900 su primera coincidencia?",
                "n2": "94 900 contiene a los dos, pero 18 980 también y es menor.",
                "n3": "El producto repite lo que comparten. Solo acierta si no comparten nada.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                r"Itzel prepara el denominador común más pequeño para juntar "
                r"$\dfrac{1}{x^{2}-9}$ y $\dfrac{1}{x^{2}+6x+9}$. ¿Qué factores lleva? Marca "
                "todos los que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$(x-3)$"},
                {"id": "ok2", "text": r"$(x+3)^{2}$"},
                {"id": "no1", "text": r"$(x+3)^{3}$"},
                {"id": "no2", "text": r"$(x-3)^{2}$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "mcm_polinomios_repite_factores_comunes",
                "no2": "aplica_el_mayor_exponente_a_todos_los_factores",
            },
            "hints": {
                "n1": "El denominador común más pequeño es el MCM de los denominadores.",
                "n2": "x² − 9 = (x − 3)(x + 3) y x² + 6x + 9 = (x + 3)².",
                "n3": "(x − 3) con exponente 1 y (x + 3) con exponente 2. Son dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Cada factor entra una sola vez, con su mayor exponente?",
        "title": "La primera coincidencia y las que llegan tarde",
        "intro": (
            "Todas las filas de abajo son múltiplos comunes de verdad. La pregunta es si son "
            "la PRIMERA coincidencia."
        ),
        "rows": [
            {
                "name": "Las dos ruedas, con el 5 una vez",
                "symbol": r"18\,980",
                "latex": r"\text{MCM}(260,\ 365)=2^{2}\cdot 5\cdot 13\cdot 73",
                "closed": "yes",
                "note": "52 vueltas de la grande y 73 de la pequeña.",
            },
            {
                "name": "Las dos ruedas multiplicadas",
                "symbol": r"94\,900",
                "latex": r"260\cdot 365",
                "closed": "no",
                "note": "Coinciden, pero cinco veces más tarde: el 5 entró dos veces.",
            },
            {
                "name": "Factor repetido con su mayor exponente",
                "symbol": r"(x+1)^{2}(x-1)",
                "latex": r"\text{MCM}\big((x+1)^{2},\ (x+1)(x-1)\big)",
                "closed": "yes",
                "note": "Quitar cualquier factor dejaría fuera a una de las dos cuentas.",
            },
            {
                "name": "Exponentes sumados",
                "symbol": r"(x+1)^{3}(x-1)",
                "latex": r"(x+1)^{2}\cdot(x+1)(x-1)",
                "closed": "no",
                "note": "Le sobra un (x + 1): sin él sigue conteniendo a las dos.",
            },
            {
                "name": "Sin nada en común",
                "symbol": r"(x+2)(x-2)",
                "latex": r"\text{MCM}(x+2,\ x-2)",
                "closed": "yes",
                "note": "Aquí el producto SÍ es el MCM, como en Esparta: no comparten nada.",
            },
            {
                "name": "Factores opuestos",
                "symbol": r"x-1\ \text{o}\ 1-x",
                "latex": r"\text{MCM}(x-1,\ 1-x)",
                "closed": "partial",
                "note": (
                    "Parecen dos factores distintos y son el mismo con el signo cambiado: "
                    "(x − 1)(1 − x) lo repite. El MCM es x − 1, o 1 − x; los dos valen, porque "
                    "el MCM de polinomios se fija salvo el signo. Esa libertad se usa en el "
                    "mercado, al juntar fracciones."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **abre, haz la lista de factores y quédate con el exponente "
            "más alto de cada uno.** Si al quitar un factor todavía coincide, sobraba."
        ),
    },
    "abstraction_question": {
        "prompt": "Los tres MCM de abajo son correctos. ¿Qué tienen en común?",
        "thumbnails": [
            r"\text{MCM}(260,\ 365)=2^{2}\cdot 5\cdot 13\cdot 73",
            r"\text{MCM}\big(x^{2}-1,\ x^{2}+2x+1\big)=(x+1)^{2}(x-1)",
            r"\text{MCM}\big(4x^{2}-8x,\ 6x^{2}-24\big)=12x(x-2)(x+2)",
        ],
        "options": [
            {
                "id": "once",
                "text": (
                    "Cada factor aparece una sola vez, con el mayor exponente que tiene en "
                    "alguna de las cuentas"
                ),
                "correct": True,
            },
            {
                "id": "product",
                "text": "Cada uno es el producto de las dos cuentas",
                "correct": False,
            },
            {
                "id": "common",
                "text": "Solo llevan los factores que están en las dos cuentas",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            r"Itzel graba dos cuentas: $(x+2)^{2}(x-1)$ y $(x+2)(x-1)^{3}$. Su MCM es "
            r"$(x+2)^{p}(x-1)^{q}$. ¿Cuánto vale $p+q$?"
        ),
        "polya": {
            "comprender": "Hay que hallar el MCM y sumar los exponentes de sus dos factores.",
            "planear": "Las dos cuentas ya están abiertas: comparar exponentes factor por factor.",
            "ejecutar": "(x + 2): exponentes 2 y 1, tomo 2. (x − 1): exponentes 1 y 3, tomo 3.",
            "comprobar": (
                "(x + 2)²(x − 1)³ contiene a las dos, y sin un factor ya no. 2 + 3 = 5 ✓. "
                "Sumando exponentes habría salido 3 + 4 = 7."
            ),
        },
        "prompt": "¿Cuánto vale p + q?",
        "answer": "5",
        "hints": {
            "n1": "Compara los exponentes de (x + 2) en las dos cuentas.",
            "n2": "p = 2. Ahora los de (x − 1): 1 y 3.",
            "n3": "2 + 3.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes cuándo coinciden dos cuentas.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya no repites lo que comparten las dos cuentas.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo el MCM con su mayor "
            "exponente antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": "¿Cuál es el mínimo común múltiplo de 6 y 9?",
                "answer": "18",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Qué factor comparten $x^{2}-3x$ y $x^{2}-9$?",
                "options": [
                    {"id": "both", "text": r"$(x-3)$"},
                    {"id": "x", "text": r"$x$"},
                    {"id": "none", "text": "Ninguno: no se parecen"},
                ],
                "expected": "both",
                "misconception_by_option": {
                    "x": "mcd_toma_factores_no_comunes",
                    "none": "no_factoriza_antes_de_comparar",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuál es el mínimo común múltiplo de $m^{4}$ y $m^{2}$?",
                "options": [
                    {"id": "max", "text": r"$m^{4}$"},
                    {"id": "sum", "text": r"$m^{6}$"},
                    {"id": "min", "text": r"$m^{2}$"},
                ],
                "expected": "max",
                "misconception_by_option": {
                    "sum": "mcm_polinomios_repite_factores_comunes",
                    "min": "confunde_mcm_con_mcd",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de bajar al mercado.",
            "consolidacion": "Resuelto con ayuda: la prueba de quitar un factor ya está, falta que salga sola.",
            "sin_ayuda": "Las ruedas coinciden en su primera fecha. Ningún factor repetido.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Cada factor entró una sola vez, con su exponente más alto.",
        "default": (
            "Quita un factor de tu MCM y mira si todavía contiene a las dos cuentas: si las "
            "contiene, ese factor sobraba."
        ),
        "fb_d02_e1_rep": (
            "Contiene a las dos, pero le sobra un (x + 2): con (x + 2)² ya basta para la "
            "primera cuenta. Ese es el error de la plaza."
        ),
        "fb_d02_e1_low": (
            "(x + 2)(x − 5) no contiene a (x + 2)²: le falta un (x + 2). En el MCM cada factor "
            "va con su exponente MÁS ALTO."
        ),
        "fb_d02_e1_mcd": (
            "(x + 2) es lo que comparten: ese es el MCD. El MCM tiene que contener a las dos "
            "cuentas enteras."
        ),
        "fb_d02_e4_bare": (
            "Falta la parte numérica: 2(a + 5)(a − 4) y 4(a − 4)(a + 1) también comparten "
            "un 2. Lo común se saca completo."
        ),
        "fb_d02_e4_big": (
            "El 4 no está en la primera cuenta: 2 sí divide a 4, pero 4 no divide a 2. El "
            "coeficiente del MCD es MCD(2, 4) = 2."
        ),
        "fb_d02_e4_mcm": (
            "Ese es un múltiplo de las dos: va hacia el MCM. El MCD es lo que comparten, y "
            "tiene que caber en cada una."
        ),
        "fb_d02_e5_fine": (
            "Aparecen todos, sí, pero (x + 1) aparece tres veces y con dos basta. Le sobra "
            "un factor."
        ),
        "fb_d02_e5_low": (
            "Sin el cuadrado no contiene a x² + 2x + 1 = (x + 1)². El exponente que se queda "
            "es el más alto."
        ),
        "fb_d02_e5_prod": (
            "El producto sin abrir es (x + 1)³(x − 1), el mismo error escondido. Abrir es "
            "justo lo que deja ver qué se repite."
        ),
        "fb_d02_e6_trap": (
            "Contenerlas no basta: 260 · 365 = 94 900 contiene a las dos y la primera "
            "coincidencia es 18 980. El producto repite lo que comparten."
        ),
        "fb_d02_e6_open": (
            "Factorizado o no, el producto mete dos veces lo común: (x + 1)² · (x + 1)(x − 1) "
            "sigue siendo (x + 1)³(x − 1)."
        ),
        "fb_d02_e6_never": (
            "Sí es múltiplo de los dos: A · B se divide entre A y entre B. Lo que no siempre "
            "es, es el mínimo."
        ),
    },
    "closing": (
        "Ya sabes cuándo vuelven a coincidir dos cuentas y qué comparten. En el mercado del "
        "cacao eso sirve para algo muy concreto: juntar cuentas partidas en trozos distintos "
        "sobre un mismo denominador, y restar sin perder de vista lo que se devuelve."
    ),
    "validation_status": "F5_D02_11bloques",
}

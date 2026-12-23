"""D04 · La escalinata del templo — se baja a un solo tramo antes de tachar.

Cuarta y última sala de la ciudad de los dos calendarios (México, ciudad maya). Guía:
Itzel. Vocabulario propio: escalinata, tramo, escalón, descanso, cima, subida.
Nada de glifos ni pinceles (D01), ruedas ni cuentas de días (D02), ni cacao ni puestos
(D03).

Lo que ya traen de Kemet (la era de trilla y el silo de simiente): multiplicar fracciones
y dividir dando la vuelta al divisor, sin factorizar. Lo nuevo aquí: factorizar ANTES de
multiplicar, y la fracción de fracciones, que se resuelve por tramos: se deja cada tramo
como una sola fracción y después se baja todo a un solo tramo —extremos arriba, medios
abajo— antes de tachar.

Error focal: simplificar una fracción compleja cruzando tramos. En
((x − 1)/(x + 3)) / ((x + 3)/(x − 1)) el (x − 1) de arriba del todo y el de abajo del todo
parecen numerador y denominador, pero los dos son extremos: los dos terminan arriba.
Tacharlos da 1; lo correcto es (x − 1)²/(x + 3)².

Ítems de práctica derivados de Hipertexto 8 U6 p156 (A2j, A2k), p159 (A4a, A4d) y p165
(A2a, A3e, A3g, A3i).
"""

NODE_ID = "ALG-N4-D04-FRACCIONES-COMPLEJAS"
CONCEPT_SLUG = "producto_cociente_y_fracciones_complejas"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "producto_cociente_y_fracciones_complejas",
    "misconception": "simplifica_fraccion_compleja_por_pisos_cruzados",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "La escalinata del templo · Producto, cociente y fracciones complejas",
    "house": "La escalinata del templo",
    "guide": "Itzel",
    "finish_label": "Seguir el viaje hacia los Andes",
    "title": "Arriba del todo y abajo del todo terminan en el mismo lado",
    "intro": (
        "En Kemet multiplicabas fracciones y dividías dando la vuelta al divisor. Aquí los "
        "factores son polinomios, así que conviene abrirlos antes de multiplicar. Y en la "
        "escalinata aparece algo nuevo: fracciones apiladas sobre otras fracciones. Se "
        "suben por tramos, y antes de tachar hay que bajarlo todo a un solo tramo."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas al pie de la escalinata. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": (
                    r"¿Cuánto es $\dfrac{2}{3}\div\dfrac{4}{9}$? Escribe el resultado con "
                    "coma decimal."
                ),
                "answer": "1,5",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Cuál es el recíproco de $\dfrac{x+1}{x-3}$?",
                "options": [
                    {"id": "ok", "text": r"$\dfrac{x-3}{x+1}$", "latex": r"\dfrac{x-3}{x+1}"},
                    {
                        "id": "neg",
                        "text": r"$-\dfrac{x+1}{x-3}$",
                        "latex": r"-\dfrac{x+1}{x-3}",
                    },
                    {"id": "pos", "text": r"$\dfrac{x-3}{x+1}$, pero solo si $x$ es positivo"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "neg": "inverso_es_solo_cambiar_el_signo",
                    "pos": "reciproco_solo_para_positivos",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"En $\dfrac{(x+3)(x-3)}{x(x+3)}$, ¿qué se puede tachar?",
                "options": [
                    {"id": "ok", "text": r"El factor $(x+3)$ de arriba con el de abajo"},
                    {"id": "three", "text": "El 3 de arriba con el 3 de abajo"},
                    {"id": "none", "text": "Nada: arriba y abajo hay sumas"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "three": "cancelacion_en_suma",
                    "none": "no_reconoce_factor_comun_real",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/11-alg-n4-mexico/d04-escalinata-katia.webp",
        "eyebrow": "KatIA · En la escalinata del templo",
        "title": "La cuenta que subía sola",
        "body": (
            "El templo sube en cuerpos escalonados, uno sobre otro, y la escalinata los "
            "recorre hasta la cima. Itzel dice que una fracción apilada se le parece: un "
            "tramo de escalones arriba, otro abajo, y entre los dos un descanso, que es la "
            "raya larga de la fracción.\n\n"
            "En el primer escalón hay una cuenta tallada:\n\n"
            "$\\dfrac{\\;\\dfrac{x-1}{x+3}\\;}{\\;\\dfrac{x+3}{x-1}\\;}$\n\n"
            "«Un aprendiz vio $(x-1)$ arriba del todo y $(x-1)$ abajo del todo. Pensó: uno "
            "es numerador y el otro denominador. Tachó, hizo lo mismo con los $(x+3)$ y "
            "talló un 1.»\n\n"
            "«Luego subieron con un número para comprobar. Con $x=0$, la cuenta tallada "
            "daba un noveno, no uno.»"
        ),
        "question": (
            "Lo de arriba del todo y lo de abajo del todo, ¿terminan en lados distintos de la "
            "fracción?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "mismo", "text": "No: los dos terminan en el mismo lado"},
                {"id": "distinto", "text": "Sí: uno es numerador y el otro denominador"},
                {"id": "depende", "text": "Depende de si son números o letras"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a saber a qué lado va a parar cada uno de "
                "los cuatro escalones de una fracción apilada."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Bajar a un solo tramo",
        "body": (
            "Una fracción apilada es una división: el tramo de arriba entre el tramo de "
            "abajo. Y dividir es multiplicar por el recíproco del divisor."
        ),
        "cases": [
            {
                "label": "Con números",
                "context": r"$\dfrac{2/3}{3/2}$",
                "fraction": r"\dfrac{2}{3}\cdot\dfrac{2}{3}=\dfrac{2\cdot 2}{3\cdot 3}=\dfrac{4}{9}",
                "division": r"\text{tachando arriba del todo con abajo del todo}\ \Rightarrow\ 1",
                "note": (
                    "2/3 es menos que 3/2, así que cabe menos de una vez: 1 no puede ser. Al "
                    "bajar a un tramo, los dos 2 quedan arriba y los dos 3 abajo."
                ),
            },
            {
                "label": "Con letras",
                "context": r"$\dfrac{\;\dfrac{x-1}{x+3}\;}{\;\dfrac{x+3}{x-1}\;}$",
                "fraction": r"\dfrac{x-1}{x+3}\cdot\dfrac{x-1}{x+3}=\dfrac{(x-1)^{2}}{(x+3)^{2}}",
                "division": r"x=0\ \Rightarrow\ \dfrac{1}{9}",
                "note": (
                    "El (x − 1) de arriba del todo y el de abajo del todo no se anulan: se "
                    "juntan arriba. Con x = 0 sale 1/9, igual que la cuenta tallada."
                ),
            },
        ],
        "resolution": (
            "En una fracción apilada, a/b sobre c/d, los EXTREMOS —a, arriba del todo, y d, "
            "abajo del todo— terminan los dos en el numerador, y los MEDIOS —b y c— los dos "
            "en el denominador. Por eso no se tacha mirando la posición en el escalón: "
            "primero se baja todo a un solo tramo, extremos arriba y medios abajo, y solo "
            "entonces se tacha."
        ),
    },
    "definition_title": "Producto, cociente y fracción compleja",
    "definition_katex": (
        r"\dfrac{\;\dfrac{a}{b}\;}{\;\dfrac{c}{d}\;}"
        r"=\dfrac{a}{b}\cdot\dfrac{d}{c}=\dfrac{a\cdot d}{b\cdot c}"
    ),
    "definition": (
        "Para MULTIPLICAR fracciones algebraicas se factoriza todo primero, se tachan los "
        "factores comunes de cualquier numerador con cualquier denominador, y se multiplica "
        "lo que queda. Para DIVIDIR se multiplica por el recíproco del divisor. Una FRACCIÓN "
        "COMPLEJA es una fracción cuyos términos contienen fracciones: se resuelve por "
        "tramos, dejando el de arriba y el de abajo como una sola fracción cada uno, y "
        "luego se baja a un solo tramo —producto de extremos sobre producto de medios— "
        "antes de tachar."
    ),
    "definition_symbols": [
        {
            "symbol": r"\dfrac{\;a/b\;}{\;c/d\;}",
            "reads": "a sobre b, todo sobre c sobre d",
            "means": "una fracción apilada: el tramo de arriba entre el tramo de abajo",
        },
        {
            "symbol": r"a,\ d",
            "reads": "a y d",
            "means": "los extremos: arriba del todo y abajo del todo; los dos terminan arriba",
        },
        {
            "symbol": r"b,\ c",
            "reads": "b y c",
            "means": "los medios, junto al descanso; los dos terminan abajo",
        },
        {
            "symbol": r"\dfrac{a\cdot d}{b\cdot c}",
            "reads": "a por d, sobre b por c",
            "means": "el resultado en un solo tramo: ahora sí se puede tachar",
        },
        {
            "symbol": r"\dfrac{c}{d}\rightarrow\dfrac{d}{c}",
            "reads": "c sobre d pasa a d sobre c",
            "means": "solo se da la vuelta al divisor, como en el silo de simiente de Kemet",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Un producto",
            "title": "Abrir antes de multiplicar",
            "statement": (
                r"Itzel mide el primer tramo: $\dfrac{x^{2}-4}{3x+6}\cdot\dfrac{9}{x-2}$."
            ),
            "latex": r"\dfrac{x^{2}-4}{3x+6}\cdot\dfrac{9}{x-2}",
            "image_slot": False,
            "steps": [
                "Abro todo antes de multiplicar: x² − 4 = (x + 2)(x − 2) y 3x + 6 = 3(x + 2).",
                "Queda (x + 2)(x − 2) · 9 sobre 3(x + 2)(x − 2). Todo está en un solo tramo.",
                "Tacho (x + 2) con (x + 2) y (x − 2) con (x − 2).",
                "Queda 9/3 = 3, con x ≠ 2 y x ≠ −2.",
                "Si hubiera multiplicado primero, tendría polinomios de grado 2 arriba y abajo y tendría que volver a abrirlos.",
            ],
            "solution": r"$\dfrac{x^{2}-4}{3x+6}\cdot\dfrac{9}{x-2}=3$, con $x\neq\pm 2$",
        },
        {
            "eyebrow": "Ejemplo 2 · Una fracción apilada",
            "title": "Por tramos, y después a un solo tramo",
            "statement": (
                r"Más arriba hay otra cuenta: $\dfrac{1-\frac{1}{x}}{1-\frac{1}{x^{2}}}$. "
                "Cada tramo tiene una suma dentro."
            ),
            "latex": r"\dfrac{1-\frac{1}{x}}{1-\frac{1}{x^{2}}}",
            "image_slot": False,
            "steps": [
                "Tramo de arriba, como una sola fracción: 1 − 1/x = (x − 1)/x.",
                "Tramo de abajo: 1 − 1/x² = (x² − 1)/x² = (x − 1)(x + 1)/x².",
                "Bajo a un solo tramo: extremos arriba, (x − 1) · x²; medios abajo, x · (x − 1)(x + 1).",
                "Ahora tacho: (x − 1) con (x − 1), y x con x².",
                "Queda x/(x + 1), con x ≠ 0, x ≠ 1 y x ≠ −1.",
            ],
            "solution": (
                r"$\dfrac{1-\frac{1}{x}}{1-\frac{1}{x^{2}}}=\dfrac{x}{x+1}$, con "
                r"$x\neq 0;\ x\neq\pm 1$"
            ),
            "self_explanation": {
                "step_index": 2,
                "prompt": (
                    "¿Por qué la x² del tramo de abajo termina en el numerador, si en la "
                    "cuenta tallada está en un denominador?"
                ),
            },
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que tachó de punta a punta",
            "statement": (
                "Vuelve la cuenta del primer escalón. El aprendiz la simplificó en una línea:"
            ),
            "latex": r"\dfrac{\;\dfrac{x-1}{x+3}\;}{\;\dfrac{x+3}{x-1}\;}",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/11-alg-n4-mexico/d04-trampa-tachado.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": (r"\dfrac{\;\dfrac{x-1}{x+3}\;}{\;\dfrac{x+3}{x-1}\;}=1"),
            "error_note": (
                "Tachó el (x − 1) de arriba del todo con el de abajo del todo, y los dos "
                "(x + 3) del medio. Los cuatro estaban en lados de la fracción que él no miró."
            ),
            "correct_version": {
                "wrong_latex": r"=1",
                "right_latex": r"=\dfrac{x-1}{x+3}\cdot\dfrac{x-1}{x+3}=\dfrac{(x-1)^{2}}{(x+3)^{2}}",
                "rows": [
                    {
                        "wrong": "Arriba del todo contra abajo del todo",
                        "right": "Arriba del todo y abajo del todo terminan los dos arriba",
                    },
                    {
                        "wrong": "Se tacha en la cuenta apilada",
                        "right": "Se tacha después de bajar a un solo tramo",
                    },
                ],
            },
            "explain_prompt": (
                "Da a x el valor 0 en la cuenta tallada y en el resultado del aprendiz. "
                "Explica a qué lado va a parar cada uno de los cuatro factores."
            ),
            "steps": [
                "Con x = 0: (−1/3) entre (3/−1) = (−1/3) · (−1/3) = 1/9. El aprendiz dice 1.",
                "Bajo a un solo tramo: extremos arriba, (x − 1)(x − 1); medios abajo, (x + 3)(x + 3).",
                "No queda nada común arriba y abajo: (x − 1)²/(x + 3)². Con x = 0 da 1/9 ✓.",
                "Regla para no volver a caer: en una fracción apilada no se tacha nada hasta que está en un solo tramo.",
            ],
            "solution": (
                "La cuenta vale (x − 1)²/(x + 3)², con x ≠ 1 y x ≠ −3. Arriba del todo y "
                "abajo del todo se juntan en el mismo lado y se multiplican; no se anulan."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La subida va empezada; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Simplifica $\dfrac{x/(x+2)}{x^{2}/(x+2)}$.",
                "given_steps": [
                    r"\text{extremos: }x\cdot(x+2)",
                    r"\text{medios: }(x+2)\cdot x^{2}",
                ],
                "blanks": [
                    {
                        "id": "P1-b1",
                        "label": r"\text{resultado }\dfrac{1}{x^{k}},\quad k=",
                        "answer": "1",
                    }
                ],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Divide $\dfrac{m+2}{4}\div\dfrac{3m-6}{6}$.",
                "given_steps": [r"\dfrac{m+2}{4}\cdot\dfrac{6}{3(m-2)}"],
                "blanks": [
                    {
                        "id": "P2-b1",
                        "label": r"\text{resultado }\dfrac{m+2}{k(m-2)},\quad k=",
                        "answer": "2",
                    },
                    {
                        "id": "P2-b2",
                        "label": r"\text{valor para }m=4\ \text{(con coma decimal)}=",
                        "answer": "1,5",
                    },
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $\dfrac{\frac{a+1}{a-1}+1}"
                    r"{\frac{1}{a-1}-\frac{1}{a+1}}$. Deja cada tramo como una sola fracción "
                    "antes de bajar."
                ),
                "given_steps": [],
                "blanks": [
                    {
                        "id": "P3-b1",
                        "label": r"\text{valor para }a=2\ =",
                        "answer": "6",
                    }
                ],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de bajar una cuenta apilada",
        "intro": (
            r"$\dfrac{1-\frac{1}{x}}{1-\frac{1}{x^{2}}}$. Las dos llegan a "
            r"$\dfrac{x}{x+1}$ y las dos son legales. Lo que importa es qué tienen en común."
        ),
        "methods": [
            {
                "label": "Método 1 · Por tramos",
                "steps": [
                    r"\dfrac{(x-1)/x}{(x-1)(x+1)/x^{2}}",
                    r"\dfrac{(x-1)\cdot x^{2}}{x\cdot(x-1)(x+1)}",
                    r"\dfrac{x}{x+1}",
                ],
                "note": "Cada tramo como una sola fracción; luego extremos arriba, medios abajo.",
            },
            {
                "label": "Método 2 · Multiplicar los dos tramos por el MCM",
                "steps": [
                    r"\text{MCM de }x\text{ y }x^{2}=x^{2}",
                    r"\dfrac{x^{2}-x}{x^{2}-1}",
                    r"\dfrac{x(x-1)}{(x-1)(x+1)}=\dfrac{x}{x+1}",
                ],
                "note": "Multiplicar arriba y abajo por lo mismo no cambia el valor y borra los pisos internos.",
            },
        ],
        "question": "¿Qué hacen igual los dos métodos antes de tachar?",
        "insight": (
            "Los dos dejan la cuenta en una sola fracción, un numerador y un denominador, "
            "ANTES de tachar nada. El primero lo hace con extremos y medios; el segundo "
            "borrando los denominadores internos con el MCM de la plaza. El método se puede "
            "elegir. Lo que no se puede en ninguno es tachar entre tramos mientras la cuenta "
            "sigue apilada."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿A qué es igual $\dfrac{\;\dfrac{x+3}{x}\;}{\;\dfrac{x^{2}}{x+3}\;}$?",
            "options": [
                {
                    "id": "ok",
                    "text": r"$\dfrac{(x+3)^{2}}{x^{3}}$",
                    "latex": r"\dfrac{(x+3)^{2}}{x^{3}}",
                },
                {"id": "cross", "text": r"$\dfrac{1}{x^{3}}$", "latex": r"\dfrac{1}{x^{3}}"},
                {
                    "id": "first",
                    "text": r"$\dfrac{x^{3}}{(x+3)^{2}}$",
                    "latex": r"\dfrac{x^{3}}{(x+3)^{2}}",
                },
                {"id": "straight", "text": r"$x$", "latex": r"x"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "cross": "fb_d04_e1_cross",
                "first": "fb_d04_e1_first",
                "straight": "fb_d04_e1_straight",
            },
            "misconception_by_option": {
                "cross": "simplifica_fraccion_compleja_por_pisos_cruzados",
                "first": "invierte_la_primera_fraccion",
                "straight": "multiplica_sin_invertir_el_divisor",
            },
            "hints": {
                "n1": "Los dos (x + 3) son extremos: uno arriba del todo y otro abajo del todo.",
                "n2": "Extremos arriba: (x + 3)(x + 3). Medios abajo: x · x².",
                "n3": "No hay nada común entre (x + 3)² y x³.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"Al simplificar $\dfrac{x^{2}-9}{x^{2}+x}\cdot\dfrac{x+1}{x-3}$ queda "
                r"$\dfrac{x+a}{x}$. ¿Cuánto vale $a$?"
            ),
            "expr": r"x^{2}-9=(x-3)(x+3)",
            "answer": "3",
            "hints": {
                "n1": "Abre x² − 9 y x² + x antes de multiplicar.",
                "n2": "(x − 3)(x + 3) arriba, x(x + 1) abajo.",
                "n3": "Tacha (x − 3) y (x + 1): queda (x + 3)/x.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"La cuenta $\dfrac{m-1-\frac{5}{m+3}}{m+5-\frac{35}{m+3}}$ se simplifica a "
                r"$\dfrac{m+4}{m+b}$. ¿Cuánto vale $b$?"
            ),
            "expr": r"m-1-\dfrac{5}{m+3}=\dfrac{(m-1)(m+3)-5}{m+3}",
            "answer": "10",
            "hints": {
                "n1": "Deja cada tramo como una sola fracción sobre m + 3.",
                "n2": "Arriba: (m² + 2m − 8)/(m + 3). Abajo: (m² + 8m − 20)/(m + 3).",
                "n3": "Abre los dos trinomios: (m + 4)(m − 2) y (m + 10)(m − 2).",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                r"Antes de multiplicar $\dfrac{x^{2}-25}{2x}\cdot\dfrac{6x^{2}}{x+5}$, ¿qué "
                "conviene hacer?"
            ),
            "options": [
                {"id": "ok", "text": "Abrir x² − 25 y tachar los factores comunes"},
                {"id": "expand", "text": "Multiplicar numeradores y denominadores desarrollados"},
                {"id": "common", "text": "Buscar un denominador común para las dos"},
                {"id": "terms", "text": "Tachar el 25 con el 5"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "expand": "fb_d04_e4_expand",
                "common": "fb_d04_e4_common",
                "terms": "fb_d04_e4_terms",
            },
            "misconception_by_option": {
                "expand": "habito_desarrolla_antes_de_tachar",
                "common": "busca_comun_denominador_para_multiplicar",
                "terms": "cancelacion_en_suma",
            },
            "hints": {
                "n1": "En un producto todo está ya en un solo tramo: se puede tachar en cruz.",
                "n2": "x² − 25 = (x + 5)(x − 5).",
                "n3": "Tacha (x + 5) y la x con x²: queda 3x(x − 5).",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un aprendiz escribe $\dfrac{\;x/y^{2}\;}{\;x^{3}/y\;}=\dfrac{1}{x^{2}y^{3}}$. "
                "¿Qué le dice Itzel?"
            ),
            "options": [
                {
                    "id": "up",
                    "text": r"La $y$ de abajo del todo es un extremo y sube: queda $\dfrac{1}{x^{2}y}$",
                },
                {
                    "id": "fine",
                    "text": "Está bien: las dos y están en denominadores y se juntan abajo",
                },
                {"id": "both", "text": r"Debía dar la vuelta a las dos: $\dfrac{y^{3}}{x^{4}}$"},
                {"id": "first", "text": r"Debía voltear el tramo de arriba: queda $x^{2}y$"},
            ],
            "expected": "up",
            "feedback_by_option": {
                "up": "correct",
                "fine": "fb_d04_e5_fine",
                "both": "fb_d04_e5_both",
                "first": "fb_d04_e5_first",
            },
            "misconception_by_option": {
                "fine": "simplifica_fraccion_compleja_por_pisos_cruzados",
                "both": "invierte_las_dos_fracciones",
                "first": "invierte_la_primera_fraccion",
            },
            "hints": {
                "n1": "Localiza los extremos: x arriba del todo, y abajo del todo.",
                "n2": "Extremos arriba: x · y. Medios abajo: y² · x³.",
                "n3": "x y / (x³ y²): tacha una x y una y.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «En una fracción apilada, lo de arriba del todo se puede "
                "tachar con lo de abajo del todo, porque uno es numerador y el otro "
                "denominador.»"
            ),
            "options": [
                {"id": "false", "text": "Falsa: los dos son extremos y terminan arriba"},
                {"id": "true", "text": "Verdadera: uno está arriba y el otro abajo"},
                {"id": "true_num", "text": "Verdadera cuando son números y no letras"},
                {
                    "id": "false_never",
                    "text": "Falsa: en una fracción apilada no se tacha nunca nada",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_d04_e6_trap",
                "true_num": "fb_d04_e6_num",
                "false_never": "fb_d04_e6_never",
            },
            "misconception_by_option": {
                "true": "simplifica_fraccion_compleja_por_pisos_cruzados",
                "true_num": "simplifica_fraccion_compleja_por_pisos_cruzados",
                "false_never": "cree_que_la_fraccion_compleja_no_se_simplifica",
            },
            "hints": {
                "n1": "Prueba con 2/3 sobre 3/2.",
                "n2": "Tachando los 2 de punta a punta y los 3 del medio saldría 1.",
                "n3": "Pero 2/3 · 2/3 = 4/9.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                r"¿Cuáles de estas expresiones valen lo mismo que "
                r"$\dfrac{\;\dfrac{x+1}{x}\;}{\;\dfrac{x-3}{x+1}\;}$? Marca todas las que "
                "apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$\dfrac{(x+1)^{2}}{x(x-3)}$"},
                {"id": "ok2", "text": r"$\dfrac{x+1}{x}\cdot\dfrac{x+1}{x-3}$"},
                {"id": "no1", "text": r"$\dfrac{1}{x(x-3)}$"},
                {"id": "no2", "text": r"$\dfrac{x}{x-3}$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "simplifica_fraccion_compleja_por_pisos_cruzados",
                "no2": "invierte_las_dos_fracciones",
            },
            "hints": {
                "n1": "Dividir es multiplicar por el recíproco del tramo de abajo.",
                "n2": "Los dos (x + 1) son extremos: terminan juntos arriba.",
                "n3": "Una de las válidas está a medio camino, todavía sin multiplicar. Son dos.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Se tachó en un solo tramo?",
        "title": "Lo que se puede tachar y lo que solo lo parece",
        "intro": (
            "Todas las filas tachan algo. La pregunta es si, al tacharlo, la cuenta ya "
            "estaba en un solo tramo o si se tachó a dos lados que en realidad eran el mismo."
        ),
        "rows": [
            {
                "name": "Producto abierto antes de multiplicar",
                "symbol": r"3",
                "latex": r"\dfrac{x^{2}-4}{3x+6}\cdot\dfrac{9}{x-2}=3",
                "closed": "yes",
                "note": "Un producto ya está en un solo tramo: se tacha cualquier numerador con cualquier denominador.",
            },
            {
                "name": "Extremos tachados entre sí",
                "symbol": r"1",
                "latex": r"\dfrac{\;\dfrac{x-1}{x+3}\;}{\;\dfrac{x+3}{x-1}\;}=1",
                "closed": "no",
                "note": "Los dos (x − 1) son extremos: terminan juntos arriba. Vale (x − 1)²/(x + 3)².",
            },
            {
                "name": "Por tramos y luego a uno",
                "symbol": r"\dfrac{x}{x+1}",
                "latex": r"\dfrac{1-\frac{1}{x}}{1-\frac{1}{x^{2}}}=\dfrac{x}{x+1}",
                "closed": "yes",
                "note": "Cada tramo como una fracción, extremos arriba y medios abajo, y después se tachó.",
            },
            {
                "name": "Extremo mandado abajo",
                "symbol": r"\dfrac{1}{x^{2}y^{3}}",
                "latex": r"\dfrac{x/y^{2}}{x^{3}/y}",
                "closed": "no",
                "note": "La y de abajo del todo es un extremo y sube. Vale 1/(x²y).",
            },
            {
                "name": "Dos medios tachados entre sí",
                "symbol": r"x(x-1)",
                "latex": r"\dfrac{x/(x+1)}{(x+1)/(x-1)}",
                "closed": "no",
                "note": (
                    "Los medios terminan los dos abajo: no se anulan, se juntan. Vale "
                    "x(x − 1)/(x + 1)²."
                ),
            },
            {
                "name": "Dos «de arriba» que sí se tachan",
                "symbol": r"x",
                "latex": r"\dfrac{x^{2}/(x+1)}{x/(x+1)}=x",
                "closed": "partial",
                "note": (
                    "Parece tachar dos numeradores, x² con x, y es legal: la x de arriba del "
                    "tramo de abajo es un medio y baja. La regla no es mirar si algo está "
                    "arriba o abajo en la página, sino a qué lado termina al bajar a un tramo."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **en una fracción apilada, extremos arriba y medios abajo; "
            "solo después se tacha.** Lo que parece numerador contra denominador puede estar "
            "en el mismo lado."
        ),
    },
    "abstraction_question": {
        "prompt": "Las tres simplificaciones de abajo son correctas. ¿Qué hicieron igual?",
        "thumbnails": [
            r"\dfrac{\;\dfrac{x-1}{x+3}\;}{\;\dfrac{x+3}{x-1}\;}=\dfrac{(x-1)^{2}}{(x+3)^{2}}",
            r"\dfrac{1-\frac{1}{x}}{1-\frac{1}{x^{2}}}=\dfrac{x}{x+1}",
            r"\dfrac{x/y^{2}}{x^{3}/y}=\dfrac{1}{x^{2}y}",
        ],
        "options": [
            {
                "id": "one",
                "text": "Bajaron todo a un solo tramo, extremos arriba y medios abajo, antes de tachar",
                "correct": True,
            },
            {
                "id": "ends",
                "text": "Tacharon lo de arriba del todo con lo de abajo del todo",
                "correct": False,
            },
            {
                "id": "first",
                "text": "Le dieron la vuelta al tramo de arriba",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            r"En la cima, Itzel le deja a KatIA la última cuenta: "
            r"$\dfrac{x+5-\frac{14}{x}}{1+\frac{8}{x}+\frac{7}{x^{2}}}$. Simplificada queda "
            r"$\dfrac{x(x-a)}{x+b}$. ¿Cuánto vale $a+b$?"
        ),
        "polya": {
            "comprender": (
                "Hay que simplificar la cuenta apilada y sumar los dos números que aparecen "
                "en el resultado."
            ),
            "planear": (
                "Dejar cada tramo como una sola fracción, abrir los trinomios, bajar a un "
                "solo tramo y tachar."
            ),
            "ejecutar": (
                "Arriba: (x² + 5x − 14)/x = (x + 7)(x − 2)/x. Abajo: (x² + 8x + 7)/x² = "
                "(x + 7)(x + 1)/x². Extremos y medios: (x + 7)(x − 2) · x² sobre "
                "x · (x + 7)(x + 1) = x(x − 2)/(x + 1)."
            ),
            "comprobar": (
                "Con x = 4: arriba 9 − 3,5 = 5,5; abajo 3 + 7/16 = 55/16; 5,5 · 16/55 = 1,6. "
                "Y 4 · 2/5 = 1,6 ✓. a = 2, b = 1, a + b = 3."
            ),
        },
        "prompt": "¿Cuánto vale a + b?",
        "answer": "3",
        "hints": {
            "n1": "Escribe el tramo de arriba sobre x y el de abajo sobre x².",
            "n2": "Arriba (x + 7)(x − 2)/x; abajo (x + 7)(x + 1)/x².",
            "n3": "Extremos arriba, medios abajo, y tacha (x + 7) y una x.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes bajar una cuenta apilada.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya bajas a un solo tramo antes de tachar.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo los extremos y los "
            "medios antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuánto es $\dfrac{3}{5}\div\dfrac{3}{10}$?",
                "answer": "2",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuál es el recíproco de $\dfrac{x-5}{x+2}$?",
                "options": [
                    {"id": "ok", "text": r"$\dfrac{x+2}{x-5}$", "latex": r"\dfrac{x+2}{x-5}"},
                    {
                        "id": "neg",
                        "text": r"$-\dfrac{x-5}{x+2}$",
                        "latex": r"-\dfrac{x-5}{x+2}",
                    },
                    {"id": "pos", "text": r"$\dfrac{x+2}{x-5}$, pero solo si $x$ es positivo"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "neg": "inverso_es_solo_cambiar_el_signo",
                    "pos": "reciproco_solo_para_positivos",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"En $\dfrac{(x+5)(x-1)}{x(x-1)}$, ¿qué se puede tachar?",
                "options": [
                    {"id": "ok", "text": r"El factor $(x-1)$ de arriba con el de abajo"},
                    {"id": "one", "text": "El 1 de arriba con el 1 de abajo"},
                    {"id": "none", "text": "Nada: arriba y abajo hay sumas"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "one": "cancelacion_en_suma",
                    "none": "no_reconoce_factor_comun_real",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de bajar de la escalinata.",
            "consolidacion": "Resuelto con ayuda: los extremos y los medios ya están, falta que salgan solos.",
            "sin_ayuda": "Cima alcanzada. Ninguna cuenta se tachó entre tramos.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Bajaste a un solo tramo y luego tachaste.",
        "default": (
            "Antes de tachar, baja la cuenta a un solo tramo: arriba del todo y abajo del "
            "todo van al numerador; los dos del medio, al denominador."
        ),
        "fb_d04_e1_cross": (
            "Tachaste el (x + 3) de arriba del todo con el de abajo del todo, pero los dos son "
            "extremos y terminan arriba. Ese es el error de la escalinata."
        ),
        "fb_d04_e1_first": (
            "Le diste la vuelta al tramo de arriba. El que se voltea es el divisor, el tramo "
            "de abajo: x²/(x + 3) pasa a (x + 3)/x²."
        ),
        "fb_d04_e1_straight": (
            "Ahí se multiplicaron los dos tramos tal cual. Una fracción apilada es una "
            "división: el tramo de abajo se voltea antes de multiplicar."
        ),
        "fb_d04_e4_expand": (
            "Desarrollar primero da polinomios más grandes que después hay que volver a "
            "abrir. Abierto ya, se tacha y queda 3x(x − 5)."
        ),
        "fb_d04_e4_common": (
            "El denominador común es para sumar o restar. En un producto cada parte se "
            "multiplica con su pareja, y se tacha en cruz."
        ),
        "fb_d04_e4_terms": (
            "El 25 está en una resta, x² − 25: no multiplica a todo el numerador. Abre "
            "primero en factores y tacha factores enteros."
        ),
        "fb_d04_e5_fine": (
            "La y² está junto al descanso y baja, pero la y de abajo del todo es un extremo: "
            "sube. Queda x · y sobre y² · x³ = 1/(x²y)."
        ),
        "fb_d04_e5_both": (
            "Solo se voltea el divisor, el tramo de abajo. El de arriba se queda como está."
        ),
        "fb_d04_e5_first": (
            "El que se voltea es el divisor, el tramo de abajo. Volteando el de arriba sale "
            "x²y, que ni siquiera tiene la x abajo."
        ),
        "fb_d04_e6_trap": (
            "Estar arriba del todo y abajo del todo no los pone en lados distintos: al bajar "
            "a un tramo, los dos van al numerador. Con 2/3 sobre 3/2 sale 4/9, no 1."
        ),
        "fb_d04_e6_num": (
            "Con números pasa lo mismo: 2/3 sobre 3/2 es 4/9. Tachando de punta a punta "
            "saldría 1, que es falso."
        ),
        "fb_d04_e6_never": (
            "Sí se tacha, pero después de bajar a un solo tramo. En el ejemplo de 1 − 1/x "
            "se tacharon (x − 1) y una x."
        ),
    },
    "closing": (
        "Desde la cima se ve toda la ciudad de los dos calendarios: sabes abrir un glifo y "
        "dejar su margen, encontrar la primera coincidencia de dos cuentas, cuadrar un "
        "saldo y bajar una cuenta apilada. Itzel le señala a KatIA el sur. Por allí siguen "
        "las montañas, y en ellas hay gente que lleva sus cuentas con nudos en cuerdas."
    ),
    "validation_status": "F5_D04_11bloques",
}

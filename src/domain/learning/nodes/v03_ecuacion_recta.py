"""V03 · La oficina de los catastros — la tasa va con la x; la cuota va sola.

Tercera sala del pabellón de las varillas (China). Guía: Lin.
Vocabulario propio: catastro, escribano, registro, mu, tributo, cuota, tasa, sello.
Nada de vasijas (V01), estacas ni murallas (V02), varillas ni tablero (V04).

Ambientación: los registros de tierras y los tributos sobre los campos son muy antiguos en
China, y el mu es una unidad tradicional de superficie. Las reglas de tributo de esta sala
son inventadas: no se afirma ninguna tasa histórica.

Error focal: confundir la pendiente con el intercepto —poner con la x lo que se cobra una
sola vez, o leer como pendiente el número que va solo—. Dos reglas con los mismos números
cambiados de sitio coinciden en un punto y en ninguno más, así que probar con un solo campo
no avisa.

Resignifica la sala de las lámparas de Kemet: la variación directa (cociente constante) es
exactamente la recta con b = 0. La recta con b ≠ 0 no es proporcional aunque sea recta, y
ahí reaparece el error focal de aquella sala, `toda_relacion_es_directa`.

Ítems de práctica derivados de Hipertexto U8 p217 (A2, A5), p222 (A2, A3a, A4) y p227
(A1a, A2a, A3).
"""

NODE_ID = "ALG-N7-V03-ECUACION-DE-LA-RECTA"
CONCEPT_SLUG = "ecuacion_de_la_recta"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "ecuacion_de_la_recta",
    "misconception": "confunde_pendiente_con_intercepto",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "La oficina de los catastros · Ecuación de la recta",
    "house": "La oficina de los catastros",
    "guide": "Lin",
    "finish_label": "Pasar a la mesa de las varillas",
    "title": "La tasa va pegada a la x; la cuota va sola",
    "intro": (
        "En la muralla calculabas cuánto sube un tramo por cada paso. Aquí ese mismo número "
        "se escribe dentro de una regla, al lado de otro que no cambia nunca. Los dos se "
        "parecen mucho en el papel, y el error de esta oficina es copiarlos en el sitio "
        "cambiado."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas en el mostrador. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"Si $y=4x+3$, ¿cuánto vale $y$ cuando $x=0$?",
                "answer": "3",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"En $y=5x+2$, ¿cuánto sube $y$ cada vez que $x$ aumenta 1?",
                "options": [
                    {"id": "five", "text": r"$5$", "latex": r"5"},
                    {"id": "two", "text": r"$2$", "latex": r"2"},
                    {"id": "depends", "text": r"Depende del valor de $x$"},
                ],
                "expected": "five",
                "misconception_by_option": {
                    "two": "confunde_pendiente_con_intercepto",
                    "depends": "pendiente_depende_del_punto_de_partida",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    "Por 2 mu de campo se pagan 9 medidas de arroz, y por 4 mu, 13 medidas. "
                    "¿Pagar por 4 mu cuesta el doble que pagar por 2?"
                ),
                "options": [
                    {"id": "no", "text": "No: 13 no es el doble de 9"},
                    {"id": "yes", "text": "Sí: si los mu se duplican, el pago se duplica"},
                    {"id": "cant", "text": "No se puede saber sin la regla"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "toda_relacion_es_directa",
                    "cant": "habito_evita_decidir",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/14-alg-n7-china/v03-catastro-katia.webp",
        "eyebrow": "KatIA · En la oficina de los catastros",
        "title": "Los dos números en el sitio cambiado",
        "body": (
            "En la oficina de los catastros se guarda un registro de cada campo: de quién es, "
            "cuántos mu mide y cuánto tributo paga. Los escribanos copian las reglas con "
            "pincel y las sellan.\n\n"
            "Lin le enseña a KatIA un registro sellado:\n\n"
            "«La regla de este distrito es una cuota fija de 5 medidas de arroz por "
            "registrarse, más 2 medidas por cada mu. El escribano la copió como $y=5x+2$.»\n\n"
            "«Una familia con 10 mu fue a pagar y le cobraron 52 medidas. Le tocaban 25.»"
        ),
        "question": (
            "Cuando una regla tiene un número que se paga por cada mu y otro que se paga una "
            "sola vez, ¿cómo se sabe cuál va pegado a la $x$?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {
                    "id": "tasa",
                    "text": "El que se paga por cada mu va con la x; el que se paga una vez, solo",
                },
                {"id": "grande", "text": "El número más grande va con la x"},
                {"id": "orden", "text": "El que se nombra primero va con la x"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una prueba de dos sustituciones "
                "que dice si una regla está bien copiada."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Dos reglas que coinciden en un solo campo",
        "body": (
            "Pon en una tabla lo que cobra cada regla. La buena y la del escribano usan los "
            "mismos dos números."
        ),
        "cases": [
            {
                "label": "La regla del distrito",
                "context": "5 de cuota y 2 por mu: 0 mu → 5; 1 mu → 7; 2 mu → 9; 3 mu → 11",
                "fraction": r"y=2x+5",
                "division": r"\text{sube }2\text{ por mu};\ \text{con }0\text{ mu paga }5",
                "note": (
                    "El 2 es lo que crece la tabla en cada fila: la pendiente, como en la "
                    "muralla. El 5 es lo que se paga sin tener campo: donde la recta corta "
                    "al eje y."
                ),
            },
            {
                "label": "La regla del escribano",
                "context": "0 mu → 2; 1 mu → 7; 2 mu → 12; 3 mu → 17",
                "fraction": r"y=5x+2",
                "division": r"\text{coincide solo en }x=1",
                "note": (
                    "Con 1 mu las dos cobran 7, y por eso el escribano no vio nada raro. "
                    "En cualquier otro campo se separan."
                ),
            },
        ],
        "resolution": (
            "En $y=mx+b$, el número que multiplica a la $x$ es la PENDIENTE: lo que cambia "
            "$y$ por cada unidad de $x$. El número que va solo es el INTERCEPTO: lo que vale "
            "$y$ cuando $x=0$. Para no confundirlos, se prueba con $x=0$: la regla tiene que "
            "dar la cuota. Y cuando la cuota es 0, la recta pasa por $(0,0)$ y la relación "
            "es la variación directa que viste en la sala de las lámparas."
        ),
    },
    "definition_title": "Ecuación de la recta",
    "definition_katex": r"y=mx+b",
    "definition": (
        "Toda recta que no es vertical se escribe $y=mx+b$, con la $y$ SOLA a un lado. $m$ "
        "es la pendiente y $b$ el intercepto: la recta pasa por $(0,b)$. Si $b=0$, la "
        "función $y=mx$ es LINEAL: $y$ es proporcional a $x$ y la recta pasa por el origen. "
        "Si $b\\neq 0$, la función es AFÍN: sigue siendo recta, pero ya no es proporcional. "
        "Por dos puntos se halla primero $m=\\dfrac{\\Delta y}{\\Delta x}$ y después "
        "$b=y_1-m\\,x_1$."
    ),
    "definition_symbols": [
        {
            "symbol": r"m",
            "reads": "eme, la pendiente",
            "means": "lo que se suma a y por cada unidad de x: la tasa por mu",
        },
        {
            "symbol": r"b",
            "reads": "be, el intercepto",
            "means": "lo que vale y cuando x es 0: la cuota fija",
        },
        {
            "symbol": r"(0,\,b)",
            "reads": "el punto cero, be",
            "means": "donde la recta corta al eje y",
        },
        {
            "symbol": r"y=mx",
            "reads": "ye igual a eme equis",
            "means": "función lineal: proporcional, pasa por el origen",
        },
        {
            "symbol": r"b=y_{1}-m\,x_{1}",
            "reads": "be igual a ye uno menos eme por equis uno",
            "means": "la cuota que falta cuando ya se conoce la pendiente y un punto",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Leer una regla mal ordenada",
            "title": "Primero la y sola, después leer",
            "statement": (
                "En un registro viejo la regla aparece como $2y=8x+6$. ¿Cuál es la tasa por "
                "mu y cuál la cuota?"
            ),
            "latex": r"2y=8x+6",
            "image_slot": False,
            "steps": [
                "La forma y = mx + b pide la y sola, y aquí hay un 2 pegado a ella.",
                "Para leer m y b, primero divido TODO entre 2: y = 4x + 3.",
                "Ahora sí: la pendiente es m = 4 (tasa por mu) y el intercepto es b = 3 (cuota).",
                "Compruebo con x = 0: 2y = 6, así que y = 3 ✓. Con x = 1: 2y = 14, y = 7 = 4 + 3 ✓.",
            ],
            "solution": r"$m=4,\ b=3$",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "¿Qué habrías leído como pendiente si no dejas la $y$ sola, y por qué "
                    "estaría mal?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · La regla a partir de dos registros",
            "title": "Primero la pendiente, después la cuota",
            "statement": (
                "En otro distrito, una familia con 3 mu pagó 13 medidas y otra con 7 mu pagó "
                "25. La regla es una recta. ¿Cuál es?"
            ),
            "latex": r"(3,13)\ \text{y}\ (7,25)",
            "image_slot": False,
            "steps": [
                "Pendiente, como en la muralla: m = (25 − 13) ÷ (7 − 3) = 12 ÷ 4 = 3.",
                "Cuota: con el primer registro, 13 = 3 · 3 + b, así que b = 13 − 9 = 4.",
                "La regla es y = 3x + 4.",
                "Compruebo con el otro registro: 3 · 7 + 4 = 25 ✓.",
                "¿Es lineal? No: 13/3 y 25/7 no son iguales. Es afín, con cuota 4.",
            ],
            "solution": r"$y=3x+4$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El escribano que cambió los números de sitio",
            "statement": (
                "Vuelve la regla de la apertura: 5 medidas de cuota y 2 por cada mu. El "
                "escribano escribió:"
            ),
            "latex": r"y=5x+2",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/14-alg-n7-china/v03-trampa-sello.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"y=5x+2",
            "error_note": (
                "Puso con la x lo que se cobra una sola vez, y dejó sin x lo que se cobra por "
                "cada mu. Probó con 1 mu, le salieron 7 medidas, y como la regla buena también da "
                "7 ahí, lo selló."
            ),
            "correct_version": {
                "wrong_latex": r"y=5x+2",
                "right_latex": r"y=2x+5",
                "rows": [
                    {
                        "wrong": "El número más grande va con la x",
                        "right": r"Con la $x$ va lo que se paga por cada mu: $2$",
                    },
                    {
                        "wrong": r"Con $x=1$ da $7$ en las dos, así que está bien",
                        "right": r"Con $x=0$ una da $2$ y la otra $5$: la cuota es $5$",
                    },
                ],
            },
            "explain_prompt": (
                "Calcula lo que cobran las dos reglas con 0 mu y con 10 mu, y explica por "
                "qué probar con 1 mu no servía para descubrir el error."
            ),
            "steps": [
                "Con 0 mu: la del escribano cobra 2; la buena, 5. La cuota es 5: el escribano falla.",
                "Con 10 mu: la del escribano cobra 52; la buena, 2 · 10 + 5 = 25.",
                "Con 1 mu las dos dan 7 porque 5 · 1 + 2 = 2 · 1 + 5: con x = 1, multiplicar no cambia nada.",
                "Regla para no volver a caer: prueba con x = 0 —tiene que salir la cuota— y con otro punto que no sea x = 1.",
            ],
            "solution": (
                "La regla es y = 2x + 5. Dos reglas con los números cambiados de sitio son "
                "dos rectas distintas que se cruzan en x = 1."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "El registro va empezado; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Lee la pendiente y el intercepto de $y=-2x+7$.",
                "given_steps": [r"m=-2"],
                "blanks": [{"id": "P1-b1", "label": r"b=", "answer": "7"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"La recta pasa por $(1,5)$ y $(3,11)$. Escribe su regla.",
                "given_steps": [r"m=\dfrac{11-5}{3-1}=3"],
                "blanks": [
                    {"id": "P2-b1", "label": r"b=5-3\cdot 1=", "answer": "2"},
                    {"id": "P2-b2", "label": r"y(10)=3\cdot 10+b=", "answer": "32"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: un registro dice $3y=12x-9$. Deja la $y$ sola y "
                    "di cuánto vale el intercepto $b$."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"b=", "answer": "-3"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de revisar una regla copiada",
        "intro": (
            r"La regla buena es $y=2x+5$ y el escribano copió $y=5x+2$. ¿Qué prueba lo " "descubre?"
        ),
        "methods": [
            {
                "label": "Método 1 · Probar con un mu",
                "steps": [
                    r"y=2\cdot 1+5=7",
                    r"y=5\cdot 1+2=7",
                    r"\text{iguales: el error no se ve}",
                ],
                "note": "Con x = 1 multiplicar no cambia nada, y los números cambiados se esconden.",
            },
            {
                "label": "Método 2 · Probar con cero mu y con otro campo",
                "steps": [
                    r"x=0:\ 5\ \text{contra}\ 2",
                    r"x=10:\ 25\ \text{contra}\ 52",
                    r"\text{la copia no cobra la cuota}",
                ],
                "note": "Con x = 0 queda solo la cuota, y se ve si está en su sitio.",
            },
        ],
        "question": "¿Cuál de las dos pruebas descubre una regla con los números cambiados?",
        "insight": (
            "La segunda. Probar con 1 mu es justo el caso en que las dos reglas coinciden, "
            "así que no puede avisar. Con 0 mu la regla tiene que dar la cuota fija, y eso "
            "dice si el número que va solo es el correcto; un segundo campo confirma la "
            "tasa. Esa es la comprobación de esta oficina: x = 0 y otro punto."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"En $y=-3x+8$, ¿cuál es la pendiente?",
            "options": [
                {"id": "m", "text": r"$-3$", "latex": r"-3"},
                {"id": "b", "text": r"$8$", "latex": r"8"},
                {"id": "unsigned", "text": r"$3$", "latex": r"3"},
                {"id": "cant", "text": "No se puede saber sin otro punto"},
            ],
            "expected": "m",
            "feedback_by_option": {
                "m": "correct",
                "b": "fb_v03_e1_b",
                "unsigned": "fb_v03_e1_unsigned",
                "cant": "fb_v03_e1_cant",
            },
            "misconception_by_option": {
                "b": "confunde_pendiente_con_intercepto",
                "unsigned": "lee_la_pendiente_sin_su_signo",
                "cant": "habito_evita_decidir",
            },
            "hints": {
                "n1": "La pendiente es el número que multiplica a la x.",
                "n2": "Con su signo.",
                "n3": "Lo que va pegado a la x es −3.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"Una recta pasa por $(2,7)$ y $(5,16)$. Si su regla es $y=mx+b$, ¿cuánto "
                r"vale $b$?"
            ),
            "expr": r"m=\dfrac{16-7}{5-2}=3,\ b=7-3\cdot 2",
            "answer": "1",
            "hints": {
                "n1": "Primero la pendiente, como en la muralla.",
                "n2": "m = 9 ÷ 3 = 3. Ahora usa un punto: 7 = 3 · 2 + b.",
                "n3": "b = 7 − 6.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"En un distrito el tributo es $y=2x+5$ medidas de arroz, con $x$ en mu. "
                "¿Cuánto paga una familia con 12 mu?"
            ),
            "expr": r"2\cdot 12+5",
            "answer": "29",
            "hints": {
                "n1": "Sustituye x = 12 en la regla.",
                "n2": "Lo que va por mu: 2 · 12 = 24.",
                "n3": "Más la cuota: 24 + 5.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                "¿Cuál de estas reglas es LINEAL, es decir, hace que el tributo sea "
                "proporcional a los mu?"
            ),
            "options": [
                {"id": "lin", "text": r"$y=4x$", "latex": r"y=4x"},
                {"id": "aff", "text": r"$y=4x+1$", "latex": r"y=4x+1"},
                {"id": "const", "text": r"$y=4$", "latex": r"y=4"},
                {"id": "swap", "text": r"$y=x+4$", "latex": r"y=x+4"},
            ],
            "expected": "lin",
            "feedback_by_option": {
                "lin": "correct",
                "aff": "fb_v03_e4_aff",
                "const": "fb_v03_e4_const",
                "swap": "fb_v03_e4_swap",
            },
            "misconception_by_option": {
                "aff": "toda_relacion_es_directa",
                "const": "toda_relacion_es_directa",
                "swap": "toda_relacion_es_directa",
            },
            "hints": {
                "n1": "Proporcional: si los mu se duplican, el tributo se duplica.",
                "n2": "Eso solo pasa si con 0 mu se paga 0.",
                "n3": "Busca la que no tiene número solo.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un escribano lee la regla $4y=8x+12$ y anota: «pendiente 8, intercepto "
                "12». ¿Qué falló?"
            ),
            "options": [
                {
                    "id": "solo",
                    "text": r"No dejó la $y$ sola: es $y=2x+3$, con $m=2$ y $b=3$",
                },
                {"id": "fine", "text": "Nada: los números se leen tal como están escritos"},
                {"id": "swap", "text": r"Los cambió de sitio: $m=12$ y $b=8$"},
                {"id": "half", "text": r"Dividió mal: es $m=2$ y $b=12$"},
            ],
            "expected": "solo",
            "feedback_by_option": {
                "solo": "correct",
                "fine": "fb_v03_e5_fine",
                "swap": "fb_v03_e5_swap",
                "half": "fb_v03_e5_half",
            },
            "misconception_by_option": {
                "fine": "toma_el_coeficiente_sin_despejar_y",
                "swap": "confunde_pendiente_con_intercepto",
                "half": "divide_solo_un_termino_al_despejar",
            },
            "hints": {
                "n1": "La forma y = mx + b pide la y sola.",
                "n2": "Aquí la y lleva un 4 pegado: divide TODO entre 4.",
                "n3": "8 ÷ 4 y 12 ÷ 4.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «La regla $y=3x+2$ y la regla $y=2x+3$ cobran lo "
                "mismo, porque usan los mismos dos números.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: solo coinciden con 1 mu; en los demás campos se separan",
                },
                {"id": "true", "text": "Verdadera: el orden de los sumandos no cambia el total"},
                {
                    "id": "true_one",
                    "text": "Verdadera: con 1 mu dan 5 las dos, así que son la misma",
                },
                {
                    "id": "false_never",
                    "text": "Falsa: no coinciden en ningún campo",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_v03_e6_trap",
                "true_one": "fb_v03_e6_one",
                "false_never": "fb_v03_e6_never",
            },
            "misconception_by_option": {
                "true": "confunde_pendiente_con_intercepto",
                "true_one": "confunde_pendiente_con_intercepto",
                "false_never": "habito_valida_sin_verificar",
            },
            "hints": {
                "n1": "Prueba las dos con x = 0.",
                "n2": "Una da 2 y la otra 3.",
                "n3": "Y con x = 1, las dos dan 5.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Lin busca en el archivo las reglas cuya cuota fija es 3, es decir, cuya "
                "recta corta al eje y en 3. ¿Cuáles son? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$y=5x+3$"},
                {"id": "ok2", "text": r"$2y=4x+6$"},
                {"id": "no1", "text": r"$y=3x+5$"},
                {"id": "no2", "text": r"$y=3x$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "confunde_pendiente_con_intercepto",
                "no2": "confunde_pendiente_con_intercepto",
            },
            "hints": {
                "n1": "La cuota es lo que vale y cuando x = 0.",
                "n2": "Deja la y sola antes de leer: 2y = 4x + 6 es y = 2x + 3.",
                "n3": "Un 3 pegado a la x es tasa, no cuota. Son dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Duplicar los mu duplica el tributo?",
        "title": "Lineal y afín",
        "intro": (
            "Todas las filas son rectas. La pregunta es si la relación es proporcional, como "
            "las de la sala de las lámparas: si al duplicar $x$ se duplica $y$."
        ),
        "rows": [
            {
                "name": "Sin cuota",
                "symbol": r"y=3x",
                "latex": r"x=2\to 6,\ x=4\to 12",
                "closed": "yes",
                "note": "b = 0: pasa por (0, 0). Es lineal y proporcional.",
            },
            {
                "name": "Con cuota",
                "symbol": r"y=3x+4",
                "latex": r"x=2\to 10,\ x=4\to 16",
                "closed": "no",
                "note": "16 no es el doble de 10: la cuota no se duplica. Es afín.",
            },
            {
                "name": "Pendiente negativa sin cuota",
                "symbol": r"y=-2x",
                "latex": r"x=3\to -6,\ x=6\to -12",
                "closed": "yes",
                "note": "Baja en vez de subir, pero sigue siendo proporcional.",
            },
            {
                "name": "Solo cuota",
                "symbol": r"y=5",
                "latex": r"x=1\to 5,\ x=2\to 5",
                "closed": "no",
                "note": "Recta horizontal: m = 0. Duplicar x no cambia y.",
            },
            {
                "name": "Escrita con la y acompañada",
                "symbol": r"2y=6x",
                "latex": r"y=3x",
                "closed": "yes",
                "note": "Dejando la y sola se ve que b = 0. Es lineal.",
            },
            {
                "name": "Lo que se paga por encima de la cuota",
                "symbol": r"y-4=3x",
                "latex": r"y=3x+4",
                "closed": "partial",
                "note": (
                    "El tributo entero no es proporcional, pero lo que se paga POR ENCIMA de "
                    "la cuota sí: y − 4 se duplica al duplicar x. Toda recta es proporcional "
                    "en sus cambios, aunque no en sus valores."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **prueba con x = 0.** Lo que sale es la cuota b; si es "
            "0, la relación es proporcional; si no, es afín, y el número pegado a la x es la "
            "tasa."
        ),
    },
    "abstraction_question": {
        "prompt": (
            r"Las tres reglas pasan por el punto $(1,7)$. ¿Qué distingue a la primera de las "
            "otras dos?"
        ),
        "thumbnails": [
            r"y=7x",
            r"y=2x+5",
            r"y=5x+2",
        ],
        "options": [
            {
                "id": "origin",
                "text": "Solo la primera duplica y cuando se duplica x",
                "correct": True,
            },
            {
                "id": "point",
                "text": "Solo la primera pasa por el punto (1, 7)",
                "correct": False,
            },
            {
                "id": "line",
                "text": "Solo la primera es una recta",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "En un distrito, una familia con 4 mu pagó 14 medidas de arroz y otra con 9 mu "
            "pagó 29. La regla es $y=mx+b$. ¿Cuánto vale $m+b$?"
        ),
        "polya": {
            "comprender": "Hay que hallar la tasa y la cuota de la regla y sumarlas.",
            "planear": "Pendiente con los dos registros; después la cuota con uno de ellos.",
            "ejecutar": "m = (29 − 14) ÷ (9 − 4) = 15 ÷ 5 = 3. b = 14 − 3 · 4 = 2. m + b = 5.",
            "comprobar": "Con x = 9: 3 · 9 + 2 = 29 ✓. Con x = 0 la cuota es 2. Suman 5.",
        },
        "prompt": "¿Cuánto vale m + b?",
        "answer": "5",
        "hints": {
            "n1": "Primero la pendiente entre los dos registros.",
            "n2": "Es 3. Ahora la cuota: 14 = 3 · 4 + b.",
            "n3": "3 + 2.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes dónde va cada número.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya pruebas con x = 0 antes de sellar una regla.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo la diferencia "
            "entre tasa y cuota antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"Si $y=6x-1$, ¿cuánto vale $y$ cuando $x=0$?",
                "answer": "-1",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"En $y=3x+7$, ¿cuánto sube $y$ cada vez que $x$ aumenta 1?",
                "options": [
                    {"id": "five", "text": r"$3$", "latex": r"3"},
                    {"id": "two", "text": r"$7$", "latex": r"7"},
                    {"id": "depends", "text": r"Depende del valor de $x$"},
                ],
                "expected": "five",
                "misconception_by_option": {
                    "two": "confunde_pendiente_con_intercepto",
                    "depends": "pendiente_depende_del_punto_de_partida",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    "Por 3 mu de campo se pagan 11 medidas de arroz, y por 6 mu, 20 medidas. "
                    "¿Pagar por 6 mu cuesta el doble que pagar por 3?"
                ),
                "options": [
                    {"id": "no", "text": "No: 20 no es el doble de 11"},
                    {"id": "yes", "text": "Sí: si los mu se duplican, el pago se duplica"},
                    {"id": "cant", "text": "No se puede saber sin la regla"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "toda_relacion_es_directa",
                    "cant": "habito_evita_decidir",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de sentarte a la mesa de las varillas.",
            "consolidacion": "Resuelto con ayuda: la prueba de x = 0 ya está, falta que salga sola.",
            "sin_ayuda": "Registro sellado. Cada número quedó en su sitio.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. La tasa con la x y la cuota sola.",
        "default": (
            "Deja la y sola y prueba la regla con x = 0: lo que sale es la cuota b. Luego "
            "pruébala con un segundo punto, distinto de x = 1, para confirmar la tasa m."
        ),
        "fb_v03_e1_b": (
            "El 8 va solo: es lo que vale y con x = 0, el intercepto. La pendiente es el "
            "número pegado a la x. Ese es el error de la oficina."
        ),
        "fb_v03_e1_unsigned": (
            "El signo es parte de la pendiente: −3 dice que la recta baja 3 por cada unidad. "
            "Con 3 subiría."
        ),
        "fb_v03_e1_cant": (
            "Con la regla escrita ya no hace falta otro punto: la pendiente se lee pegada a "
            "la x."
        ),
        "fb_v03_e4_aff": (
            "Con 0 mu esta regla cobra 1: hay cuota, y la cuota no se duplica. Es afín, no "
            "lineal."
        ),
        "fb_v03_e4_const": (
            "Aquí se paga 4 tengas los mu que tengas: duplicar los mu no cambia nada. No es "
            "proporcional."
        ),
        "fb_v03_e4_swap": ("La pendiente es 1, pero el 4 va solo: con 0 mu cobra 4. Es afín."),
        "fb_v03_e5_fine": (
            "La y lleva un 4 pegado, y la forma pide la y sola. Leídos tal cual, los números "
            "salen multiplicados por 4."
        ),
        "fb_v03_e5_swap": (
            "Cambiarlos de sitio no arregla nada: el problema es que la y no está sola. "
            "Dividiendo todo entre 4 sale y = 2x + 3."
        ),
        "fb_v03_e5_half": (
            "Al dividir entre 4 hay que dividir todos los términos, también el 12. La cuota "
            "es 3."
        ),
        "fb_v03_e6_trap": (
            "Los sumandos se pueden reordenar, pero aquí el 3 y el 2 cambian de papel: uno "
            "es tasa y el otro cuota. Con x = 0, una cobra 2 y la otra 3."
        ),
        "fb_v03_e6_one": (
            "Coinciden con 1 mu porque ahí multiplicar por x no cambia nada. Con 10 mu una "
            "cobra 32 y la otra 23."
        ),
        "fb_v03_e6_never": (
            "Sí coinciden en un campo: con 1 mu las dos cobran 5. Por eso probar solo con "
            "1 mu engaña."
        ),
    },
    "closing": (
        "Ya sabes escribir una recta y leer en ella la tasa y la cuota sin cambiarlas de "
        "sitio. Has visto que dos reglas distintas pueden coincidir en un punto. En la mesa "
        "de las varillas ese punto deja de ser un accidente: es justo lo que se busca."
    ),
    "validation_status": "F5_V03_11bloques",
}

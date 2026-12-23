"""I01 · El muelle de las mareas — el extremo se decide sustituyéndolo, no a ojo.

Primera sala del puerto de las canoas (islas del sudeste asiático).
Guía: Malaya. Vocabulario propio: marea, poste de marcas, nivel del agua,
pleamar, bajamar, anillo vacío y punto lleno pintados en el poste.
Nada de tablas ni clavijas (I02), arrecifes ni plomada (I03), sacos ni bodega (I04).

Error focal: leer un intervalo abierto como cerrado — tomar «por encima de 2» como
si el 2 contara, pintar un punto lleno donde va un anillo vacío o escribir corchete
donde va paréntesis. Resignifica la recta sin huecos de los reales: el extremo que no
cuenta no deja un «primer número» que sí cuente.

Ítems de práctica derivados de Hipertexto U7 p199 (A2a, A2d, A3a–A3f) y de
U7 p201 (A1e, A3b); la lectura de la recta sigue la convención del libro: círculo
abierto si el extremo no cuenta, punto cerrado si cuenta.
"""

NODE_ID = "ALG-N6-I01-DESIGUALDADES-E-INTERVALOS"
CONCEPT_SLUG = "desigualdades_e_intervalos"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "desigualdades_e_intervalos",
    "misconception": "lee_intervalo_abierto_como_cerrado",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El muelle de las mareas · Desigualdades e intervalos",
    "house": "El muelle de las mareas",
    "guide": "Malaya",
    "finish_label": "Pasar al astillero",
    "title": "El borde de una marca puede contar o no contar",
    "intro": (
        "En la casa de los quipus buscabas el único valor que deja dos lados iguales. En el "
        "muelle casi nada es exacto: el agua sube y baja, y lo que importa es si está por "
        "encima o por debajo de una marca. Y la pregunta más delicada no es hacia dónde: es "
        "si la marca misma cuenta."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas en la pasarela. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": (
                    "¿Cuántos números enteros hay entre −2 y 3, sin contar ni el −2 ni el 3?"
                ),
                "answer": "4",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Cuál es mayor, $-5$ o $-2$?",
                "options": [
                    {"id": "near", "text": r"$-2$", "latex": r"-2"},
                    {"id": "far", "text": r"$-5$", "latex": r"-5"},
                    {"id": "same", "text": "Valen lo mismo, solo cambia el signo"},
                ],
                "expected": "near",
                "misconception_by_option": {
                    "far": "magnitud_sin_signo",
                    "same": "magnitud_sin_signo",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿El número $3$ cumple $x<3$?",
                "options": [
                    {"id": "no", "text": r"No: $3<3$ es falso"},
                    {"id": "yes", "text": "Sí: el 3 es el límite, así que cuenta"},
                    {"id": "edge", "text": "Sí, pero solo por ser el último que cabe"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "lee_intervalo_abierto_como_cerrado",
                    "edge": "lee_intervalo_abierto_como_cerrado",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/13-alg-n6-islas/i01-mareas-katia.webp",
        "eyebrow": "KatIA · En el muelle de las mareas",
        "title": "La marca pintada de más",
        "body": (
            "Al final del muelle hay un poste clavado en el agua, con marcas cada medio metro. "
            "Dos veces al día la marea lo cubre y lo descubre, y Malaya decide con él quién "
            "sale y quién espera.\n\n"
            "Malaya le muestra a KatIA la regla que el aprendiz tenía que pintar en el poste:\n\n"
            "«Las canoas grandes salen solo cuando el agua está POR ENCIMA de 2 m.»\n\n"
            "«El aprendiz pintó un punto lleno en la marca del 2 y una flecha hacia arriba. "
            "Esta mañana el agua quedó justo en 2 m, vio el agua tocando su punto y dejó "
            "salir una canoa. Rozó el fondo a la salida del muelle.»"
        ),
        "question": "Si la regla dice «por encima de 2 m», ¿el agua en 2 m exactos la cumple?",
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "fuera", "text": "No: en 2 m exactos el agua no está por encima de 2"},
                {"id": "dentro", "text": "Sí: el 2 es el límite, y el límite cuenta"},
                {"id": "marea", "text": "Depende de si la marea está subiendo o bajando"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una prueba de una línea para saber "
                "si una marca cuenta, sin depender de cómo esté redactado el aviso."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Dos avisos y una sola pregunta",
        "body": (
            "Los dos avisos de abajo tienen un número de borde. Para saber si ese número "
            "cuenta, no hace falta interpretar la frase: basta ponerlo en la desigualdad y "
            "ver si queda cierta."
        ),
        "cases": [
            {
                "label": "Aviso de salida",
                "context": "«Las canoas grandes salen con el agua por encima de 2 m»",
                "fraction": r"x>2",
                "division": r"2>2\ \text{es falso}",
                "note": (
                    "El 2 no cumple su propio aviso. En el poste va un anillo vacío: la marca "
                    "señala la frontera, pero no es parte de lo permitido."
                ),
            },
            {
                "label": "Aviso de la pasarela",
                "context": "«La pasarela se cierra con el agua a 4 m o más»",
                "fraction": r"x\ge 4",
                "division": r"4\ge 4\ \text{es cierto}",
                "note": (
                    "El 4 sí cumple su aviso. En el poste va un punto lleno: la marca misma "
                    "ya es parte de lo que cierra la pasarela."
                ),
            },
        ],
        "resolution": (
            "Una desigualdad no tiene una respuesta: tiene un tramo entero de la recta. El "
            "borde del tramo se decide SUSTITUYÉNDOLO. Si con el borde la desigualdad queda "
            "cierta, el borde es solución: punto lleno y corchete. Si queda falsa, no lo es: "
            "anillo vacío y paréntesis. Y como la recta no tiene huecos, cuando el 2 no cuenta "
            "tampoco hay un «primer nivel» que cuente: 2,1 cumple, 2,01 también, y así sin fin."
        ),
    },
    "definition_title": "Desigualdades e intervalos",
    "definition_katex": (r"a<x\le b \iff x\in(a,\,b] \qquad x>a \iff x\in(a,\,+\infty)"),
    "definition": (
        "Una DESIGUALDAD compara dos cantidades con <, >, ≤ o ≥, y su solución es un tramo "
        "de la recta, no un solo número. Ese tramo se escribe como INTERVALO. El paréntesis "
        "dice que el extremo NO es solución y en la recta se dibuja con un anillo vacío; el "
        "corchete dice que SÍ es solución y se dibuja con un punto lleno. El infinito no es "
        "un número que se alcance, así que siempre lleva paréntesis."
    ),
    "definition_symbols": [
        {
            "symbol": r"x<b",
            "reads": "equis menor que b",
            "means": "el b no cuenta: anillo vacío en b",
        },
        {
            "symbol": r"x\le b",
            "reads": "equis menor o igual que b",
            "means": "el b sí cuenta: punto lleno en b",
        },
        {
            "symbol": r"(a,\,b]",
            "reads": "intervalo abierto en a y cerrado en b",
            "means": "paréntesis deja el extremo fuera; corchete lo deja dentro",
        },
        {
            "symbol": r"[a,\,+\infty)",
            "reads": "intervalo cerrado en a, hasta más infinito",
            "means": "no tiene tope; del lado del infinito siempre va paréntesis",
        },
        {
            "symbol": r"\circ\quad\bullet",
            "reads": "anillo vacío, punto lleno",
            "means": "cómo se marca en la recta un extremo que no cuenta y uno que sí",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Un aviso con dos bordes",
            "title": "Un extremo dentro y el otro fuera",
            "statement": (
                "El registro de mareas de Malaya dice: «Mañana el agua no bajará de 1 m y se "
                "quedará por debajo de 3 m». ¿Qué intervalo es?"
            ),
            "latex": r"1\le x<3",
            "image_slot": False,
            "steps": [
                "«No bajará de 1» quiere decir que se queda en 1 o más: x ≥ 1.",
                "«Por debajo de 3» quiere decir menos de 3: x < 3.",
                "Pruebo los bordes: 1 ≥ 1 es cierto, así que el 1 cuenta; 3 < 3 es falso, así que el 3 no cuenta.",
                "En el poste: punto lleno en 1, anillo vacío en 3, y el tramo pintado entre los dos.",
                "Lo escribo: [1, 3). Corchete donde el borde es solución, paréntesis donde no.",
            ],
            "solution": r"$1\le x<3$, es decir, $x\in[1,\,3)$",
            "self_explanation": {
                "step_index": 2,
                "prompt": (
                    "Los dos números son bordes del mismo aviso. ¿Por qué uno va lleno y el "
                    "otro vacío?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Un tramo que no tiene primer número",
            "title": "Del intervalo al poste, y del poste a los enteros",
            "statement": (
                "El cero del poste está en la marca de referencia, y en bajamar el agua "
                "puede quedar por debajo de cero. Malaya anota $x\\in(-2,\\,+\\infty)$. ¿Cuál "
                "es el menor entero que cumple? ¿Y el menor número de todos?"
            ),
            "latex": r"x\in(-2,\,+\infty)",
            "image_slot": False,
            "steps": [
                "Paréntesis en −2: el −2 no cuenta. En el poste, anillo vacío en −2 y el tramo hacia arriba.",
                "Hacia arriba no hay tope: por eso el infinito lleva paréntesis.",
                "Enteros que cumplen: −1; 0; 1; 2; … El menor es −1.",
                "Números de todo tipo: −1,9 cumple; −1,99 también; −1,999 también.",
                "Siempre cabe otro más cerca de −2, así que no hay «menor número»: el tramo empieza en un borde que no le pertenece.",
            ],
            "solution": r"Menor entero: $-1$. Menor número: no existe.",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El punto lleno del aprendiz",
            "statement": (
                "Vuelve el aviso de la apertura, «salen con el agua por encima de 2 m». El "
                "aprendiz lo anota así:"
            ),
            "latex": r"x>2",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/13-alg-n6-islas/i01-trampa-punto.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"x>2\ \Rightarrow\ [2,\,+\infty)",
            "error_note": (
                "Pintó el borde como si contara. El corchete y el punto lleno dicen que el agua "
                "en 2 m exactos cumple el aviso, y no lo cumple."
            ),
            "correct_version": {
                "wrong_latex": r"x>2\ \Rightarrow\ [2,\,+\infty)",
                "right_latex": r"x>2\ \Rightarrow\ (2,\,+\infty)",
                "rows": [
                    {
                        "wrong": "«Por encima de 2» incluye el 2, porque el 2 es el límite",
                        "right": "El límite marca la frontera; $2>2$ es falso, así que queda fuera",
                    },
                    {
                        "wrong": "Lleno o vacío es solo cuestión de dibujo",
                        "right": "Lleno o vacío dice si ese número es solución",
                    },
                ],
            },
            "explain_prompt": (
                "Sustituye x = 2 en x > 2 y explica qué te dice el resultado sobre el punto que "
                "pintó el aprendiz."
            ),
            "steps": [
                "Con x = 2 queda 2 > 2, que es falso: el agua en 2 m no está por encima de 2 m.",
                "Entonces el 2 no es solución: anillo vacío y paréntesis.",
                "Cualquier nivel un poco mayor, como 2,1 o 2,01, sí cumple.",
                "Regla para no volver a caer: antes de pintar un borde, SUSTITÚYELO. Cierto, lleno; falso, vacío.",
            ],
            "solution": (
                "x > 2 es (2, +∞), con anillo vacío en el 2. El agua en 2 m exactos espera; "
                "un poco más arriba, sale."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "El aviso va empezado en el poste; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"¿Cuántos números enteros hay en el intervalo $[-2,\,3)$?",
                "given_steps": [
                    r"-2\ \text{cuenta (corchete)}",
                    r"3\ \text{no cuenta (paréntesis)}",
                ],
                "blanks": [{"id": "P1-b1", "label": r"\text{cantidad de enteros}=", "answer": "5"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": (
                    r"El aviso es $x\ge -1$ y $x<4$. Halla el menor y el mayor entero "
                    "que cumplen."
                ),
                "given_steps": [r"[-1,\,4)"],
                "blanks": [
                    {"id": "P2-b1", "label": r"\text{menor entero que cumple}=", "answer": "-1"},
                    {"id": "P2-b2", "label": r"\text{mayor entero que cumple}=", "answer": "3"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $-4<x\le 2$. Decide primero qué bordes cuentan "
                    "y después cuenta."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"\text{cantidad de enteros}=", "answer": "6"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de decidir si una marca cuenta",
        "intro": (
            r"El aviso es «el agua no supera los 5 m». Las dos maneras llegan a "
            r"$(-\infty,\,5]$; solo una funciona también cuando el aviso viene sin palabras."
        ),
        "methods": [
            {
                "label": "Método 1 · Leer la frase",
                "steps": [
                    r"\text{«no supera 5»}",
                    r"\text{llegar a 5 no es superarlo}",
                    r"x\le 5\ \Rightarrow\ (-\infty,\,5]",
                ],
                "note": (
                    "Sirve si la frase es clara. «Hasta», «entre» o «a partir de» se leen "
                    "distinto según quién las diga."
                ),
            },
            {
                "label": "Método 2 · Sustituir el borde",
                "steps": [
                    r"x\le 5",
                    r"5\le 5\ \text{es cierto}",
                    r"\text{el 5 cuenta: punto lleno}\ \checkmark",
                ],
                "note": "No depende de la redacción: solo de la desigualdad ya escrita.",
            },
        ],
        "question": "¿Cuál sigue funcionando cuando el aviso llega escrito solo con símbolos?",
        "insight": (
            "El segundo. Leer la frase sirve para pasar de palabras a símbolos, pero una vez "
            "escrita la desigualdad, la única prueba que no engaña es poner el borde en ella. "
            "Esa es la comprobación de esta sala: SUSTITUIR EL BORDE. Si queda cierta, el borde "
            "es solución; si queda falsa, no lo es, aunque sea «el límite»."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"«El agua está por encima de 2 m.» ¿Qué intervalo es?",
            "options": [
                {"id": "open", "text": r"$(2,\,+\infty)$", "latex": r"(2,\,+\infty)"},
                {"id": "closed", "text": r"$[2,\,+\infty)$", "latex": r"[2,\,+\infty)"},
                {"id": "flip", "text": r"$(-\infty,\,2)$", "latex": r"(-\infty,\,2)"},
                {"id": "inf", "text": r"$(2,\,+\infty]$", "latex": r"(2,\,+\infty]"},
            ],
            "expected": "open",
            "feedback_by_option": {
                "open": "correct",
                "closed": "fb_i01_e1_closed",
                "flip": "fb_i01_e1_flip",
                "inf": "fb_i01_e1_inf",
            },
            "misconception_by_option": {
                "closed": "lee_intervalo_abierto_como_cerrado",
                "flip": "lee_la_desigualdad_hacia_el_otro_lado",
                "inf": "cierra_el_infinito_con_corchete",
            },
            "hints": {
                "n1": "Escríbelo primero con símbolos: ¿x > 2 o x ≥ 2?",
                "n2": "Sustituye el 2: ¿es cierto que 2 > 2?",
                "n3": "El 2 queda fuera, y hacia arriba no hay tope.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuántos números enteros hay en el intervalo $[-3,\,2)$?",
            "expr": r"[-3,\,2)",
            "answer": "5",
            "hints": {
                "n1": "Decide primero qué bordes cuentan: corchete sí, paréntesis no.",
                "n2": "El −3 entra y el 2 no.",
                "n3": "−3; −2; −1; 0 y 1.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuál es el menor número entero que cumple $x>-4$?",
            "expr": r"x>-4",
            "answer": "-3",
            "hints": {
                "n1": "Sustituye el −4: ¿es cierto que −4 > −4?",
                "n2": "El −4 no cuenta. ¿Qué entero viene justo encima de −4?",
                "n3": "Encima de −4 en la recta está el −3.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                "En el poste hay un punto lleno en −1, un anillo vacío en 3 y el tramo pintado "
                "entre los dos. ¿Qué desigualdad es?"
            ),
            "options": [
                {"id": "ok", "text": r"$-1\le x<3$", "latex": r"-1\le x<3"},
                {"id": "swap", "text": r"$-1<x\le 3$", "latex": r"-1<x\le 3"},
                {"id": "both", "text": r"$-1\le x\le 3$", "latex": r"-1\le x\le 3"},
                {"id": "none", "text": r"$-1<x<3$", "latex": r"-1<x<3"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "swap": "fb_i01_e4_swap",
                "both": "fb_i01_e4_both",
                "none": "fb_i01_e4_none",
            },
            "misconception_by_option": {
                "swap": "intercambia_punto_lleno_y_anillo_vacio",
                "both": "lee_intervalo_abierto_como_cerrado",
                "none": "lee_intervalo_cerrado_como_abierto",
            },
            "hints": {
                "n1": "Punto lleno quiere decir que el número cuenta.",
                "n2": "El −1 cuenta y el 3 no.",
                "n3": "Junto al −1 va «≤» y junto al 3 va «<».",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un aviso dice $x\ge 4$ y el aprendiz lo pasa al poste como $(4,\,+\infty)$. "
                "¿Dónde está el error?"
            ),
            "options": [
                {"id": "ok", "text": r"El 4 sí cuenta: va $[4,\,+\infty)$, con punto lleno"},
                {
                    "id": "same",
                    "text": r"No hay error: $(4,\,+\infty)$ y $[4,\,+\infty)$ son lo mismo",
                },
                {"id": "inf", "text": r"Falta cerrar el infinito: $[4,\,+\infty]$"},
                {"id": "dir", "text": r"Está al revés: es $(-\infty,\,4)$"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "same": "fb_i01_e5_same",
                "inf": "fb_i01_e5_inf",
                "dir": "fb_i01_e5_dir",
            },
            "misconception_by_option": {
                "same": "lee_intervalo_cerrado_como_abierto",
                "inf": "cierra_el_infinito_con_corchete",
                "dir": "lee_la_desigualdad_hacia_el_otro_lado",
            },
            "hints": {
                "n1": "Sustituye el borde en el aviso original.",
                "n2": "4 ≥ 4 es cierto.",
                "n3": "Si el borde es solución, va corchete.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                r"¿Verdadera o falsa? «El intervalo $(2,\,3)$ está vacío: entre 2 y 3, sin "
                "contarlos, no queda ningún número.»"
            ),
            "options": [
                {"id": "false", "text": "Falsa: no queda ningún entero, pero sí números como 2,5"},
                {"id": "true", "text": "Verdadera: 2 y 3 son vecinos, entre ellos no hay nada"},
                {"id": "true_edges", "text": "Verdadera: sin sus dos bordes no le queda nada"},
                {"id": "false_edges", "text": "Falsa: contiene el 2 y el 3"},
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_i01_e6_trap",
                "true_edges": "fb_i01_e6_edges",
                "false_edges": "fb_i01_e6_closed",
            },
            "misconception_by_option": {
                "true": "existe_el_siguiente",
                "true_edges": "existe_el_siguiente",
                "false_edges": "lee_intervalo_abierto_como_cerrado",
            },
            "hints": {
                "n1": "¿Es cierto que 2 < 2,5 < 3?",
                "n2": "Ahora prueba con 2,01 y con 2,99.",
                "n3": "Sin enteros no quiere decir sin números.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Malaya anota cuatro avisos de marea. ¿En cuáles el nivel de 3 m exactos CUMPLE "
                "el aviso? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": "«El agua no supera los 3 m»"},
                {"id": "ok2", "text": "«El agua está al menos en 3 m»"},
                {"id": "no1", "text": "«El agua está por debajo de 3 m»"},
                {"id": "no2", "text": "«El agua pasa de 3 m»"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "lee_intervalo_abierto_como_cerrado",
                "no2": "lee_intervalo_abierto_como_cerrado",
            },
            "hints": {
                "n1": "Escribe cada aviso con un símbolo: <, >, ≤ o ≥.",
                "n2": "Sustituye el 3 en cada uno y mira cuáles quedan ciertos.",
                "n3": "Solo los que llevan igual: dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿El borde es solución?",
        "title": "Cada marca del poste, sustituida",
        "intro": (
            "Todas las filas tienen un número de borde. La pregunta no es hacia dónde va el "
            "tramo: es si ese borde cumple su propio aviso."
        ),
        "rows": [
            {
                "name": "Por encima de 2",
                "symbol": r"(2,\,+\infty)",
                "latex": r"x>2\quad 2>2\ \text{falso}",
                "closed": "no",
                "note": "El 2 marca la frontera pero no la cruza: anillo vacío.",
            },
            {
                "name": "A partir de 4",
                "symbol": r"[4,\,+\infty)",
                "latex": r"x\ge 4\quad 4\ge 4\ \text{cierto}",
                "closed": "yes",
                "note": "El 4 ya cierra la pasarela: punto lleno.",
            },
            {
                "name": "No supera 5",
                "symbol": r"(-\infty,\,5]",
                "latex": r"x\le 5\quad 5\le 5\ \text{cierto}",
                "closed": "yes",
                "note": "Llegar a 5 no es superarlo: el 5 cuenta.",
            },
            {
                "name": "Por debajo de 0",
                "symbol": r"(-\infty,\,0)",
                "latex": r"x<0\quad 0<0\ \text{falso}",
                "closed": "no",
                "note": "El cero del poste no está por debajo de sí mismo.",
            },
            {
                "name": "El lado del infinito",
                "symbol": r"+\infty",
                "latex": r"[4,\,+\infty)",
                "closed": "no",
                "note": "No es un número del poste: no se sustituye ni se alcanza. Siempre paréntesis.",
            },
            {
                "name": "Un aviso con dos bordes",
                "symbol": r"[1,\,3)",
                "latex": r"1\le x<3",
                "closed": "partial",
                "note": (
                    "Un borde sí y el otro no, en el mismo intervalo. Por eso no se decide "
                    "«el intervalo es cerrado»: se decide borde por borde."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **antes de pintar un borde, sustitúyelo.** Cierto, punto "
            "lleno y corchete; falso, anillo vacío y paréntesis."
        ),
    },
    "abstraction_question": {
        "prompt": (
            "En los tres avisos de abajo hay bordes llenos y bordes vacíos. ¿Qué decide cuál "
            "es cuál?"
        ),
        "thumbnails": [
            r"x>2\ \Rightarrow\ (2,\,+\infty)",
            r"x\ge 4\ \Rightarrow\ [4,\,+\infty)",
            r"-1\le x<3\ \Rightarrow\ [-1,\,3)",
        ],
        "options": [
            {
                "id": "sustituir",
                "text": "Si al poner el borde en la desigualdad esta queda cierta o falsa",
                "correct": True,
            },
            {
                "id": "entero",
                "text": "Si el borde es un número entero o no",
                "correct": False,
            },
            {
                "id": "lado",
                "text": "Si el borde está a la izquierda o a la derecha del tramo",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "Malaya avisa: «Mañana el agua estará por encima de −3 m y no pasará de 4 m». "
            "¿Cuántos niveles ENTEROS, en metros, cumplen el aviso?"
        ),
        "polya": {
            "comprender": "Hay que pasar el aviso a una desigualdad doble y contar los enteros del tramo.",
            "planear": "Escribir −3 < x ≤ 4 y sustituir cada borde para saber si cuenta.",
            "ejecutar": "−3 < −3 es falso, así que el −3 no cuenta; 4 ≤ 4 es cierto, así que el 4 sí. Enteros: −2; −1; 0; 1; 2; 3 y 4.",
            "comprobar": "Son 7. El −3 se quedó fuera y el 4 dentro, como dicen sus propias sustituciones ✓.",
        },
        "prompt": "¿Cuántos niveles enteros cumplen el aviso?",
        "answer": "7",
        "hints": {
            "n1": "«Por encima de −3» deja fuera el −3; «no pasará de 4» deja dentro el 4.",
            "n2": "El tramo es (−3, 4]. Empieza a contar en −2.",
            "n3": "De −2 a 4.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes leer el poste.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya sustituyes el borde antes de pintarlo.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo los bordes que "
            "cuentan y los que no antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": (
                    "¿Cuántos números enteros hay entre −1 y 5, sin contar ni el −1 ni el 5?"
                ),
                "answer": "5",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuál es mayor, $-7$ o $-3$?",
                "options": [
                    {"id": "near", "text": r"$-3$", "latex": r"-3"},
                    {"id": "far", "text": r"$-7$", "latex": r"-7"},
                    {"id": "same", "text": "Valen lo mismo, solo cambia el signo"},
                ],
                "expected": "near",
                "misconception_by_option": {
                    "far": "magnitud_sin_signo",
                    "same": "magnitud_sin_signo",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿El número $-1$ cumple $x>-1$?",
                "options": [
                    {"id": "no", "text": r"No: $-1>-1$ es falso"},
                    {"id": "yes", "text": "Sí: el −1 es el límite, así que cuenta"},
                    {"id": "edge", "text": "Sí, pero solo por ser el primero que cabe"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "lee_intervalo_abierto_como_cerrado",
                    "edge": "lee_intervalo_abierto_como_cerrado",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de pasar al astillero.",
            "consolidacion": "Resuelto con ayuda: la sustitución del borde ya está, falta que salga sola.",
            "sin_ayuda": "Poste bien pintado. Cada borde quedó lleno o vacío por lo que dice su aviso.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Cada borde quedó donde lo pone su sustitución.",
        "default": (
            "Pon el número del borde en la desigualdad: si queda cierta, ese borde es solución "
            "y va lleno; si queda falsa, va vacío."
        ),
        "fb_i01_e1_closed": (
            "El corchete mete el 2 en el tramo, y 2 > 2 es falso. Ese es el error de la sala: "
            "tomar el límite como si cumpliera el aviso."
        ),
        "fb_i01_e1_flip": (
            "Ese tramo va hacia abajo: es el agua por DEBAJO de 2 m. «Por encima» va hacia los "
            "números mayores."
        ),
        "fb_i01_e1_inf": (
            "El extremo izquierdo está bien. Pero el infinito no es un número que se alcance: "
            "de ese lado siempre va paréntesis."
        ),
        "fb_i01_e4_swap": (
            "Intercambiaste los bordes: el punto lleno está en −1, así que es el −1 el que "
            "cuenta, no el 3."
        ),
        "fb_i01_e4_both": (
            "El 3 tiene anillo vacío: no es solución. Con «≤» en los dos lados lo estarías "
            "metiendo en el tramo."
        ),
        "fb_i01_e4_none": (
            "El −1 tiene punto lleno: sí es solución. Con «<» lo estarías dejando fuera."
        ),
        "fb_i01_e5_same": (
            "No son lo mismo: [4, +∞) contiene al 4 y (4, +∞) no. Sustituye: 4 ≥ 4 es cierto, "
            "así que el 4 tiene que estar dentro."
        ),
        "fb_i01_e5_inf": (
            "El infinito nunca lleva corchete: no hay un último nivel que se alcance. El error "
            "está en el otro borde."
        ),
        "fb_i01_e5_dir": (
            "El sentido del aprendiz está bien: x ≥ 4 va hacia los mayores. Lo que falla es "
            "cómo trató el 4."
        ),
        "fb_i01_e6_trap": (
            "Entre 2 y 3 no hay enteros, pero la recta no tiene huecos: 2,5; 2,01; 2,999… "
            "Todos están en (2, 3)."
        ),
        "fb_i01_e6_edges": (
            "Quitar los bordes solo quita dos números. Lo que queda entre ellos son infinitos: "
            "2,5 es uno."
        ),
        "fb_i01_e6_closed": (
            "Los paréntesis dejan fuera el 2 y el 3. Aun así, el intervalo no está vacío."
        ),
    },
    "closing": (
        "Ya sabes leer el poste: hacia dónde va un tramo y, sobre todo, si su borde cuenta. "
        "Pero en el puerto los avisos casi nunca llegan tan limpios como x > 2. Llegan como "
        "cuentas, con la incógnita mezclada en ellas, y hay que despejarlas. Eso se hace en el "
        "astillero, donde además hay una regla que no tenían las ecuaciones."
    ),
    "validation_status": "F6_I01_11bloques",
}

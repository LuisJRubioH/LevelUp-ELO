"""Q04 · Las terrazas de cultivo — el número que anula un denominador no es solución.

Cuarta y última sala de la Casa de los quipus (Perú). Guía: Kusi.
Vocabulario propio: andén, terraza, surco, muro de piedra, papa, quinua, oca,
encargado de los andenes. Nada de cuerdas ni nudos (cuerda madre), cestos ni
mazorcas (depósito de maíz), sogas ni orillas (puente colgante).

Error focal: aceptar como solución un valor que anula un denominador de la
ecuación original. Multiplicar por una expresión con x es multiplicar por algo
que puede valer 0, y eso fabrica candidatos que cumplen la ecuación sin fracciones
pero no la original. Error secundario propio: multiplicar por el MCM solo las
fracciones y dejar sin multiplicar los términos enteros.

Se apoya en la plaza de los dos calendarios (MCM de polinomios) y en Esparta
(MCM numérico). Ambientación: los andenes son terrazas de cultivo escalonadas que
los pueblos andinos construyeron en las laderas.

Ítems derivados de Hipertexto U7 p186 (A3b, A4a, A6h, A7b) y p193 (A1e).
"""

NODE_ID = "ALG-N5-Q04-ECUACIONES-CON-FRACCIONES"
CONCEPT_SLUG = "ecuaciones_con_fracciones_y_racionales"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "ecuaciones_con_fracciones_y_racionales",
    "misconception": "acepta_solucion_que_anula_un_denominador",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "Las terrazas de cultivo · Ecuaciones con fracciones",
    "house": "Las terrazas de cultivo",
    "guide": "Kusi",
    "finish_label": "Zarpar hacia el puerto de las canoas",
    "title": "El número que anula un denominador no es solución",
    "intro": (
        "Desde el puente se ven las laderas convertidas en escaleras: andenes de piedra, "
        "uno encima de otro, cada uno con sus surcos. En las cuentas de los andenes la x "
        "llega repartida en mitades y tercios, y a veces metida en un denominador. Quitar "
        "las fracciones ya lo sabes hacer. Lo nuevo es desconfiar de lo que sale."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas al pie de la primera terraza. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"¿Cuál es el mínimo común múltiplo de $4$ y $6$?",
                "answer": "12",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Para qué valor de $x$ la fracción $\dfrac{5}{x-3}$ no existe?",
                "options": [
                    {"id": "three", "text": r"$x=3$", "latex": r"x=3"},
                    {"id": "minus", "text": r"$x=-3$", "latex": r"x=-3"},
                    {"id": "zero", "text": r"$x=0$", "latex": r"x=0"},
                ],
                "expected": "three",
                "misconception_by_option": {
                    "minus": "cambia_el_signo_de_la_restriccion",
                    "zero": "cree_que_solo_x_igual_a_cero_anula_un_denominador",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    r"Al resolver una ecuación que tiene $x-3$ en un denominador sale "
                    r"$x=3$. ¿Qué se hace con ese valor?"
                ),
                "options": [
                    {"id": "discard", "text": "Se descarta: anula un denominador"},
                    {"id": "accept", "text": "Se acepta: salió de las cuentas"},
                    {"id": "flip", "text": r"Se cambia por $x=-3$"},
                ],
                "expected": "discard",
                "misconception_by_option": {
                    "accept": "acepta_solucion_que_anula_un_denominador",
                    "flip": "cambia_el_signo_de_la_restriccion",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/12-alg-n5-peru/q04-terrazas-katia.webp",
        "eyebrow": "KatIA · En las terrazas de cultivo",
        "title": "La cuenta que cuadraba y no servía",
        "body": (
            "Cada andén es una franja de tierra plana sostenida por un muro de piedra. El "
            "encargado de los andenes reparte los surcos de cada uno entre papa, quinua y "
            "oca, y lleva las cuentas con fracciones.\n\n"
            "Kusi le enseña a KatIA una cuenta que el encargado dio por buena:\n\n"
            "«Le salió $\\dfrac{2x}{x-3}-1=\\dfrac{6}{x-3}$. Multiplicó todo por x − 3, "
            "llegó a x + 3 = 6 y anotó x = 3. Lo comprobó en x + 3 = 6 y cuadraba.»\n\n"
            "«Pero con x = 3 los dos denominadores de la cuenta original valen 0. Esa "
            "fracción no existe. La cuenta cuadraba en un renglón que ya no era la "
            "ecuación.»"
        ),
        "question": (
            "Si un valor cumple la ecuación que queda después de quitar los denominadores, "
            "¿cumple también la original?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "siempre", "text": "Sí, siempre: son la misma ecuación"},
                {
                    "id": "no_siempre",
                    "text": "No siempre: puede anular un denominador de la original",
                },
                {"id": "nunca", "text": "Nunca: quitar denominadores cambia la solución"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una lista que se escribe ANTES de "
                "resolver y que decide qué candidatos sobreviven."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Multiplicar por algo que puede valer cero",
        "body": (
            "Para quitar un denominador se multiplica por él. Con un número no hay problema. "
            "Con una expresión que tiene x, sí: hay un valor de x que la convierte en 0."
        ),
        "cases": [
            {
                "label": "Denominador con x que no estorba",
                "context": r"$\dfrac{12}{x}=3$, multiplicando por $x$",
                "fraction": r"12=3x\ \Rightarrow\ x=4",
                "division": r"\dfrac{12}{4}=3\ \checkmark",
                "note": ("El 4 no anula el denominador. La fracción existe y vale 3: es solución."),
            },
            {
                "label": "Denominador con x que se anula",
                "context": r"$\dfrac{x}{x-5}=\dfrac{5}{x-5}$, multiplicando por $x-5$",
                "fraction": r"x=5",
                "division": r"\dfrac{5}{0}\ \text{no existe}",
                "note": (
                    "La cuenta sin fracciones da 5, pero con 5 los dos denominadores valen 0. "
                    "Ninguna fracción de la ecuación original existe."
                ),
            },
        ],
        "resolution": (
            "Multiplicar por x − 5 es multiplicar por 0 cuando x = 5, y multiplicando por 0 "
            "cualquier igualdad se vuelve cierta. Por eso el candidato que sale puede ser "
            "falso. La defensa es escribir ANTES de multiplicar qué valores anulan algún "
            "denominador —las restricciones— y al final comparar cada candidato con esa lista."
        ),
    },
    "definition_title": "Ecuaciones con fracciones",
    "definition_katex": (
        r"\dfrac{x}{2}+\dfrac{x}{3}=5\ \Rightarrow\ 3x+2x=30\qquad"
        r"\dfrac{P}{Q}=R\ \ \text{con}\ \ Q\neq 0"
    ),
    "definition": (
        "Para quitar los denominadores se multiplican TODOS los términos de los dos "
        "miembros por el MCM de los denominadores; la ecuación que queda no tiene fracciones "
        "y se resuelve como las anteriores. Si la incógnita está en algún denominador, la "
        "ecuación es RACIONAL: antes de multiplicar se anotan las RESTRICCIONES (los valores "
        "que anulan un denominador), y al terminar cada candidato se compara con ellas. Un "
        "candidato que anula un denominador se descarta. Si no queda ninguno, la ecuación no "
        "tiene solución."
    ),
    "definition_symbols": [
        {
            "symbol": r"\text{MCM}(2,3)=6",
            "reads": "mínimo común múltiplo de dos y tres, igual a seis",
            "means": "el de Esparta, donde coinciden las rutas: quita los dos denominadores",
        },
        {
            "symbol": r"\dfrac{3}{x-2}",
            "reads": "tres sobre equis menos dos",
            "means": "la x en un denominador: la ecuación es racional",
        },
        {
            "symbol": r"x\neq 2",
            "reads": "equis distinto de dos",
            "means": "restricción: con x = 2 el denominador vale 0 y la fracción no existe",
        },
        {
            "symbol": r"(x-2)(x+2)",
            "reads": "equis menos dos, por equis más dos",
            "means": "MCM de x − 2 y x² − 4, como en la plaza de los dos calendarios",
        },
        {
            "symbol": r"\varnothing",
            "reads": "conjunto vacío",
            "means": "lo que queda si el único candidato anula un denominador: no hay solución",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Un andén repartido",
            "title": "Multiplicar todo por el MCM",
            "statement": (
                "En un andén, la mitad de los surcos tiene papa, la tercera parte quinua y los "
                "10 restantes oca. ¿Cuántos surcos tiene el andén?"
            ),
            "latex": r"\dfrac{x}{2}+\dfrac{x}{3}+10=x",
            "image_slot": False,
            "steps": [
                "Los denominadores son 2 y 3, números: no hay restricciones.",
                "MCM(2, 3) = 6. Multiplico por 6 TODOS los términos, también el 10 y la x: 3x + 2x + 60 = 6x.",
                "Reduzco: 5x + 60 = 6x. Resto 5x en los dos lados: 60 = x.",
                "Compruebo en la original: 30 + 20 + 10 = 60 ✓.",
                "El andén tiene 60 surcos.",
            ],
            "solution": r"$\begin{aligned}\dfrac{x}{2}+\dfrac{x}{3}+10&=x\\3x+2x+60&=6x\\ x&=60\end{aligned}$",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "¿Por qué hay que multiplicar también el 10 y la x, que no tienen "
                    "denominador?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · La x en los denominadores",
            "title": "Restricciones primero, candidato después",
            "statement": (
                "En la cuenta de dos andenes vecinos aparece la incógnita abajo: "
                "$\\dfrac{6}{x-1}=\\dfrac{3}{x-4}$. ¿Qué valor la cumple?"
            ),
            "latex": r"\dfrac{6}{x-1}=\dfrac{3}{x-4}",
            "image_slot": False,
            "steps": [
                "Restricciones antes de nada: x ≠ 1 y x ≠ 4.",
                "Multiplico los dos miembros por (x − 1)(x − 4): 6(x − 4) = 3(x − 1).",
                "6x − 24 = 3x − 3, así que 3x = 21 y x = 7.",
                "Comparo con las restricciones: 7 no es 1 ni 4. El candidato sobrevive.",
                r"Compruebo en la original: $\dfrac{6}{6}=1$ y $\dfrac{3}{3}=1$ ✓.",
            ],
            "solution": r"$x=7$, con $x\neq 1$ y $x\neq 4$.",
        },
        {
            "eyebrow": "Trampa común",
            "title": "Comprobado en el renglón equivocado",
            "statement": "Vuelve la cuenta de la apertura. Así la cerró el encargado:",
            "latex": r"\dfrac{2x}{x-3}-1=\dfrac{6}{x-3}",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/12-alg-n5-peru/q04-trampa-renglon.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"2x-(x-3)=6\ \Rightarrow\ x+3=6\ \Rightarrow\ x=3",
            "error_note": (
                "Las cuentas están bien. El error es aceptar x = 3 sin compararlo con las "
                "restricciones: x = 3 anula los dos denominadores de la original."
            ),
            "correct_version": {
                "wrong_latex": r"x=3",
                "right_latex": r"x\neq 3\ \Rightarrow\ \text{no hay solución}",
                "rows": [
                    {
                        "wrong": "Si cumple la ecuación sin fracciones, cumple la original",
                        "right": "Multiplicar por x − 3 pudo fabricar ese candidato: se compara con las restricciones",
                    },
                    {
                        "wrong": "Toda ecuación de primer grado tiene una solución",
                        "right": "Si el único candidato anula un denominador, no tiene ninguna",
                    },
                ],
            },
            "explain_prompt": (
                "Sustituye x = 3 en la ecuación original y explica qué pasa con los dos "
                "denominadores."
            ),
            "steps": [
                "Restricción que faltó escribir al principio: x ≠ 3.",
                r"Con x = 3, $\dfrac{2x}{x-3}$ es $\dfrac{6}{0}$ y $\dfrac{6}{x-3}$ también. "
                "No existen.",
                "El único candidato era 3, y se descarta.",
                "Regla para no volver a caer: las restricciones se escriben ANTES de multiplicar, y el candidato se compara con ellas al final.",
            ],
            "solution": (
                "La ecuación no tiene solución. La cuenta del encargado cuadraba en x + 3 = 6, "
                "que ya no es la ecuación del andén."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La cuenta del andén va empezada; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Resuelve $\dfrac{x}{4}+\dfrac{x}{6}=5$.",
                "given_steps": [r"\text{MCM}(4,6)=12", r"3x+2x=60"],
                "blanks": [{"id": "P1-b1", "label": r"x=", "answer": "12"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Resuelve $\dfrac{8}{x+2}=2$.",
                "given_steps": [r"8=2(x+2)"],
                "blanks": [
                    {"id": "P2-b1", "label": r"\text{restricción }x\neq", "answer": "-2"},
                    {"id": "P2-b2", "label": r"x=", "answer": "2"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $\dfrac{5}{x-2}-\dfrac{3}{x+4}="
                    r"\dfrac{6}{x^{2}+2x-8}$. Factoriza el último denominador, escribe las "
                    "restricciones y resuelve."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"x=", "answer": "-10"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de comprobar un candidato",
        "intro": (
            r"$\dfrac{x+2}{x-1}=\dfrac{3}{x-1}$ da el candidato $x=1$. Las dos comprobaciones "
            "parecen razonables; solo una lo atrapa."
        ),
        "methods": [
            {
                "label": "Método 1 · Sustituir en la ecuación sin fracciones",
                "steps": [
                    r"x+2=3",
                    r"1+2=3\ \checkmark",
                    r"\text{«es solución»}",
                ],
                "note": (
                    "Siempre pasa: el candidato salió justamente de esa ecuación. No puede "
                    "detectar nada."
                ),
            },
            {
                "label": "Método 2 · Restricciones y ecuación original",
                "steps": [
                    r"x\neq 1\ \text{(escrito antes de multiplicar)}",
                    r"x=1\ \text{anula}\ x-1",
                    r"\text{se descarta: no hay solución}",
                ],
                "note": "Mira la ecuación que de verdad hay que cumplir, con sus denominadores.",
            },
        ],
        "question": "¿Cuál de las dos detecta una solución que anula un denominador?",
        "insight": (
            "La segunda. La ecuación sin fracciones es la que fabricó el candidato, así que "
            "comprobar ahí es preguntarle a la cuenta si está de acuerdo consigo misma. La "
            "comprobación de esta sala tiene dos partes: comparar con las restricciones, y "
            "sustituir en la ecuación ORIGINAL, la que tiene los denominadores."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Resuelve $\dfrac{x}{3}+\dfrac{x}{4}=7$. ¿Cuánto vale $x$?",
            "expr": r"\dfrac{x}{3}+\dfrac{x}{4}=7",
            "answer": "12",
            "hints": {
                "n1": "MCM(3, 4) = 12. Multiplica por 12 los tres términos.",
                "n2": "Queda 4x + 3x = 84.",
                "n3": "84 ÷ 7.",
            },
        },
        {
            "id": "E2",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                r"Al multiplicar por $6$ la ecuación $\dfrac{x}{2}+\dfrac{x}{3}+4=x$, "
                "¿qué queda?"
            ),
            "options": [
                {"id": "ok", "text": r"$3x+2x+24=6x$", "latex": r"3x+2x+24=6x"},
                {"id": "fracs", "text": r"$3x+2x+4=6x$", "latex": r"3x+2x+4=6x"},
                {"id": "left", "text": r"$3x+2x+24=x$", "latex": r"3x+2x+24=x"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "fracs": "fb_q04_e2_fracs",
                "left": "fb_q04_e2_left",
            },
            "misconception_by_option": {
                "fracs": "multiplica_por_el_mcm_solo_las_fracciones",
                "left": "multiplica_por_el_mcm_un_solo_miembro",
            },
            "hints": {
                "n1": "Cada término de los dos miembros se multiplica por 6.",
                "n2": "6 · 4 = 24 y 6 · x = 6x.",
                "n3": "Ninguno de los cuatro términos se queda igual.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"Resuelve $\dfrac{2}{x^{2}-4}-\dfrac{1}{x+2}=0$. Recuerda que "
                r"$x^{2}-4=(x-2)(x+2)$. ¿Cuánto vale $x$?"
            ),
            "expr": r"\dfrac{2}{x^{2}-4}-\dfrac{1}{x+2}=0",
            "answer": "4",
            "hints": {
                "n1": "Restricciones: x ≠ 2 y x ≠ −2. MCM: (x − 2)(x + 2).",
                "n2": "Multiplicando queda 2 − (x − 2) = 0.",
                "n3": "4 − x = 0, y 4 no está en las restricciones.",
            },
        },
        {
            "id": "E4",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Resuelve $\dfrac{x+1}{x-3}=3$. ¿Cuánto vale $x$?",
            "expr": r"\dfrac{x+1}{x-3}=3",
            "answer": "5",
            "hints": {
                "n1": "Restricción: x ≠ 3. Multiplica los dos miembros por x − 3.",
                "n2": "x + 1 = 3x − 9.",
                "n3": "10 = 2x, y el candidato no es 3.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"El encargado resolvió $\dfrac{x}{x-4}=\dfrac{4}{x-4}+2$ así: "
                r"$\begin{aligned}x&=4+2(x-4)\\ x&=2x-4\\ x&=4.\end{aligned}$ «Comprobado en "
                r"$x=2x-4$: $4=4$.» ¿Qué falló?"
            ),
            "options": [
                {
                    "id": "discard",
                    "text": r"$x=4$ anula los denominadores de la original: no hay solución",
                },
                {"id": "fine", "text": "Nada: lo comprobó y dio 4 = 4"},
                {"id": "integer", "text": "El 2 no debía multiplicarse por x − 4"},
                {"id": "sign", "text": r"La solución correcta es $x=-4$"},
            ],
            "expected": "discard",
            "feedback_by_option": {
                "discard": "correct",
                "fine": "fb_q04_e5_fine",
                "integer": "fb_q04_e5_integer",
                "sign": "fb_q04_e5_sign",
            },
            "misconception_by_option": {
                "fine": "acepta_solucion_que_anula_un_denominador",
                "integer": "multiplica_por_el_mcm_solo_las_fracciones",
                "sign": "cambia_el_signo_de_la_restriccion",
            },
            "hints": {
                "n1": "¿Qué valor de x está prohibido en esta ecuación?",
                "n2": "x − 4 vale 0 cuando x = 4.",
                "n3": "El único candidato es el valor prohibido.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Si un valor cumple la ecuación que queda después de "
                "quitar los denominadores, también cumple la original.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: si anula un denominador de la original, no es solución",
                },
                {"id": "true", "text": "Verdadera: son la misma ecuación sin fracciones"},
                {
                    "id": "true_integer",
                    "text": "Verdadera siempre que el valor sea un número entero",
                },
                {
                    "id": "false_always",
                    "text": "Falsa: quitar denominadores cambia siempre la solución",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_q04_e6_trap",
                "true_integer": "fb_q04_e6_integer",
                "false_always": "fb_q04_e6_always",
            },
            "misconception_by_option": {
                "true": "acepta_solucion_que_anula_un_denominador",
                "true_integer": "acepta_solucion_que_anula_un_denominador",
                "false_always": "cree_que_quitar_denominadores_cambia_la_solucion",
            },
            "hints": {
                "n1": "Piensa en la cuenta del encargado: x + 3 = 6 se cumple con 3.",
                "n2": r"¿Existe $\dfrac{6}{x-3}$ cuando x = 3?",
                "n3": "Con un denominador numérico no pasa; con uno que tiene x, puede pasar.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Kusi revisa cuatro cuentas de los andenes. ¿Cuáles NO tienen solución? "
                "Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$\dfrac{x}{x-2}=\dfrac{2}{x-2}$"},
                {"id": "ok2", "text": r"$\dfrac{1}{x-2}+\dfrac{1}{x+2}=\dfrac{4}{x^{2}-4}$"},
                {"id": "no1", "text": r"$\dfrac{x}{2}+\dfrac{x}{3}=5$"},
                {"id": "no2", "text": r"$\dfrac{3}{x-1}=\dfrac{6}{x+1}$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "cree_que_quitar_denominadores_cambia_la_solucion",
                "no2": "cree_que_quitar_denominadores_cambia_la_solucion",
            },
            "hints": {
                "n1": "Resuelve cada una y compara el candidato con sus restricciones.",
                "n2": "Las dos primeras dan x = 2, y las dos tienen x − 2 abajo.",
                "n3": "La tercera da 6 y la cuarta da 3: ninguno anula nada.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Es solución de la ecuación original?",
        "title": "El candidato tiene que pasar por la lista",
        "intro": (
            "Cada fila trae el candidato que salió de quitar denominadores. La pregunta no es "
            "si la cuenta está bien hecha: es si ese número cumple la ecuación de la que "
            "partió."
        ),
        "rows": [
            {
                "name": "Denominadores numéricos",
                "symbol": r"x=60",
                "latex": r"\dfrac{x}{2}+\dfrac{x}{3}+10=x",
                "closed": "yes",
                "note": "No hay restricciones: 2 y 3 nunca valen 0. 30 + 20 + 10 = 60.",
            },
            {
                "name": "MCM aplicado a medias",
                "symbol": r"x=10",
                "latex": r"\dfrac{x}{2}+\dfrac{x}{3}+10=x\ \Rightarrow\ 3x+2x+10=6x",
                "closed": "no",
                "note": r"El 10 no se multiplicó por 6. Con x = 10, $5+\dfrac{10}{3}+10$ no da 10.",
            },
            {
                "name": "Candidato fuera de la lista",
                "symbol": r"x=7",
                "latex": r"\dfrac{6}{x-1}=\dfrac{3}{x-4}",
                "closed": "yes",
                "note": r"Restricciones 1 y 4. El 7 no es ninguna: $\dfrac{6}{6}=\dfrac{3}{3}$.",
            },
            {
                "name": "Candidato en la lista",
                "symbol": r"x=3",
                "latex": r"\dfrac{2x}{x-3}-1=\dfrac{6}{x-3}",
                "closed": "no",
                "note": "Anula los dos denominadores. Se descarta y la ecuación queda sin solución.",
            },
            {
                "name": "Denominador factorizado",
                "symbol": r"x=4",
                "latex": r"\dfrac{2}{x^{2}-4}-\dfrac{1}{x+2}=0",
                "closed": "yes",
                "note": "Restricciones 2 y −2, que se ven al factorizar x² − 4. El 4 pasa.",
            },
            {
                "name": "Dos candidatos, uno se queda",
                "symbol": r"x=-2",
                "latex": r"\dfrac{x^{2}}{x-2}=\dfrac{4}{x-2}",
                "closed": "partial",
                "note": (
                    "x² = 4 da 2 y −2. El 2 anula el denominador y se descarta; el −2 no anula "
                    r"nada y sí es solución: $\dfrac{4}{-4}=\dfrac{4}{-4}$. Descartar no es "
                    "borrar todo: es revisar candidato por candidato."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **restricciones antes, candidatos después.** Lo que anula "
            "un denominador de la ecuación original no es solución, aunque la cuenta cuadre."
        ),
    },
    "abstraction_question": {
        "prompt": (
            "Las tres ecuaciones llegan a x = 5 al quitar los denominadores. ¿En cuál ese 5 "
            "NO es solución?"
        ),
        "thumbnails": [
            r"\dfrac{x}{5}+1=2",
            r"\dfrac{10}{x}=2",
            r"\dfrac{x}{x-5}=\dfrac{5}{x-5}",
        ],
        "options": [
            {
                "id": "third",
                "text": "En la tercera: el 5 anula su denominador",
                "correct": True,
            },
            {
                "id": "first",
                "text": "En la primera: tiene un 5 en el denominador",
                "correct": False,
            },
            {
                "id": "second",
                "text": "En la segunda: la x está en el denominador",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "En otro andén, la mitad de los surcos tiene papa, la quinta parte quinua y los 9 "
            "restantes oca. ¿Cuántos surcos tiene el andén?"
        ),
        "polya": {
            "comprender": r"Las tres partes suman el andén entero: $\dfrac{x}{2}+\dfrac{x}{5}+9=x$.",
            "planear": "Denominadores numéricos, sin restricciones. Multiplicar TODO por MCM(2, 5) = 10.",
            "ejecutar": "5x + 2x + 90 = 10x, así que 90 = 3x y x = 30.",
            "comprobar": "15 + 6 + 9 = 30 ✓.",
        },
        "prompt": "¿Cuántos surcos tiene el andén?",
        "answer": "30",
        "hints": {
            "n1": "Escribe la ecuación con x como el total de surcos.",
            "n2": "Multiplica por 10 los cuatro términos, también el 9 y la x.",
            "n3": "90 = 3x.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que escribes las restricciones antes de multiplicar.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya comparas cada candidato con las restricciones.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo las restricciones de "
            "una ecuación racional antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuál es el mínimo común múltiplo de $6$ y $9$?",
                "answer": "18",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Para qué valor de $x$ la fracción $\dfrac{7}{x-8}$ no existe?",
                "options": [
                    {"id": "eight", "text": r"$x=8$", "latex": r"x=8"},
                    {"id": "minus", "text": r"$x=-8$", "latex": r"x=-8"},
                    {"id": "zero", "text": r"$x=0$", "latex": r"x=0"},
                ],
                "expected": "eight",
                "misconception_by_option": {
                    "minus": "cambia_el_signo_de_la_restriccion",
                    "zero": "cree_que_solo_x_igual_a_cero_anula_un_denominador",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    r"Al resolver una ecuación que tiene $x-5$ en un denominador sale "
                    r"$x=5$. ¿Qué se hace con ese valor?"
                ),
                "options": [
                    {"id": "discard", "text": "Se descarta: anula un denominador"},
                    {"id": "accept", "text": "Se acepta: salió de las cuentas"},
                    {"id": "flip", "text": r"Se cambia por $x=-5$"},
                ],
                "expected": "discard",
                "misconception_by_option": {
                    "accept": "acepta_solucion_que_anula_un_denominador",
                    "flip": "cambia_el_signo_de_la_restriccion",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de zarpar hacia el puerto de las canoas.",
            "consolidacion": (
                "Resuelto con ayuda: la lista de restricciones ya está, falta escribirla sin "
                "que nadie la pida."
            ),
            "sin_ayuda": "Andenes en orden. Ningún candidato pasó sin revisar la lista.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. El candidato cumple la ecuación original.",
        "default": (
            "Anota primero qué valores anulan algún denominador. Multiplica TODOS los "
            "términos por el MCM, resuelve y compara el resultado con lo anotado: si anula un "
            "denominador, no es solución."
        ),
        "fb_q04_e2_fracs": (
            "Multiplicaste las fracciones y dejaste el 4 como estaba. El 4 también es un "
            "término: 6 · 4 = 24."
        ),
        "fb_q04_e2_left": (
            "El primer miembro quedó bien, pero el segundo también se multiplica: 6 · x = 6x. "
            "Si solo se multiplica un lado, deja de valer lo mismo que el otro."
        ),
        "fb_q04_e5_fine": (
            "Lo comprobó en x = 2x − 4, la ecuación que fabricó el candidato. En la original, "
            "x = 4 deja los dos denominadores en 0. Ese es el error de la sala."
        ),
        "fb_q04_e5_integer": (
            "Ese paso estaba bien: el 2 es un término del segundo miembro y se multiplica por "
            "x − 4 como los demás. El problema está al final."
        ),
        "fb_q04_e5_sign": (
            r"Con x = −4 la original da $\dfrac{1}{2}$ por un lado y $\dfrac{3}{2}$ por el "
            "otro. El valor prohibido no se arregla cambiándole el signo."
        ),
        "fb_q04_e6_trap": (
            "En la cuenta del encargado, x = 3 cumple x + 3 = 6 y deja en 0 los denominadores "
            "de la original. Ese es el error de la sala."
        ),
        "fb_q04_e6_integer": (
            "Ser entero no protege: el 3 de la cuenta del encargado es entero y anula los dos "
            "denominadores."
        ),
        "fb_q04_e6_always": (
            r"No siempre: en $\dfrac{x}{2}+\dfrac{x}{3}=5$ multiplicar por 6 no cambia la "
            "solución, que es 6 antes y después. El riesgo aparece solo cuando se multiplica "
            "por algo que puede valer 0."
        ),
    },
    "closing": (
        "Con esto la casa de los quipus queda en orden: sabes cuándo una igualdad pregunta "
        "algo, cómo deshacer lo que se le hizo a la x, cómo reunirla cuando está a los dos lados y "
        "cuándo desconfiar del número que anula un denominador. KatIA sigue rumbo a las islas "
        "del sudeste asiático. En el puerto de las canoas los dos lados ya no tienen que valer "
        "lo mismo: basta con que uno no pase del otro."
    ),
    "validation_status": "F5_Q04_11bloques",
}

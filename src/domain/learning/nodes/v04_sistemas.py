"""V04 · La mesa de las varillas — la solución cumple LAS DOS, no una.

Cuarta y última sala del pabellón de las varillas, y última parada del viaje de Álgebra
de KatIA. Guía: Lin.
Vocabulario propio: tablero, varillas de cálculo, columna, fila, gavilla de mijo, monedas,
exceso y defecto. Nada de vasijas (V01), estacas (V02) ni registros de tributo (V03).

Ambientación: el capítulo 8 de los Nueve capítulos sobre el arte del cálculo (fangcheng)
resuelve problemas de varias cantidades desconocidas colocando sus números con varillas
en columnas sobre un tablero y combinando columnas hasta que una cantidad desaparece: la
eliminación. El capítulo 7 (exceso y defecto) trata compras en grupo en las que, con un
aporte por cabeza, sobra dinero y, con otro, falta. El problema de la compra en grupo de
este nodo (8 por cabeza sobran 3, 7 por cabeza faltan 4: 7 personas y 53 monedas) es el
que abre ese capítulo. Los números de las gavillas son inventados.

Error focal: dar por solución de un sistema una pareja que cumple una sola de las dos
ecuaciones. Cada ecuación por separado tiene muchas soluciones; la del sistema es la que
está en las dos listas a la vez, el cruce de las dos rectas. La comprobación es sustituir
en LAS DOS, y en particular en la que no se usó para despejar.

Reutiliza `el_menos_solo_afecta_al_primero` (focal de la obra de la pirámide) cuando al
restar dos ecuaciones el menos no alcanza a todos los términos: el error ES ese.

Ítems de práctica derivados de Hipertexto U8 p227 (A3c, A4c: dos tarifas que se igualan).
"""

NODE_ID = "ALG-N7-V04-SISTEMAS"
CONCEPT_SLUG = "sistemas_de_ecuaciones"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "sistemas_de_ecuaciones",
    "misconception": "solucion_de_una_ecuacion_resuelve_el_sistema",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "La mesa de las varillas · Sistemas de ecuaciones",
    "house": "La mesa de las varillas",
    "guide": "Lin",
    "finish_label": "Cerrar el viaje de KatIA",
    "title": "Una pareja que cumple una sola condición no es la solución",
    "intro": (
        "En la oficina de los catastros viste dos reglas distintas que coincidían en un "
        "solo punto. Aquí ese punto es lo que se busca. Un problema con dos cantidades "
        "desconocidas trae dos condiciones, y la respuesta tiene que cumplir las dos a la "
        "vez: cumplir una es fácil, y por eso engaña."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de mover ninguna varilla. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"Si $x=3$, ¿cuánto tiene que valer $y$ para que $x+y=10$?",
                "answer": "7",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿La pareja $x=2,\ y=5$ cumple la ecuación $3x-y=1$?",
                "options": [
                    {"id": "yes", "text": r"Sí: $6-5=1$"},
                    {"id": "no", "text": "No"},
                    {"id": "cant", "text": "No se puede saber sin otra ecuación"},
                ],
                "expected": "yes",
                "misconception_by_option": {
                    "no": "habito_error_de_calculo_no_de_metodo",
                    "cant": "habito_evita_decidir",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    r"La pareja $(1,4)$ cumple $x+y=5$. ¿Basta eso para decir que también "
                    r"cumple $2x+y=8$?"
                ),
                "options": [
                    {"id": "no", "text": r"No: hay que comprobarla, y $2+4=6$, no $8$"},
                    {"id": "yes", "text": "Sí: si cumple una, cumple la otra"},
                    {"id": "same", "text": r"Sí, porque las dos tienen $x$ y $y$"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "solucion_de_una_ecuacion_resuelve_el_sistema",
                    "same": "solucion_de_una_ecuacion_resuelve_el_sistema",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/14-alg-n7-china/v04-mesa-varillas-katia.webp",
        "eyebrow": "KatIA · En la mesa de las varillas",
        "title": "La fila que cuadró y la que no",
        "body": (
            "Al fondo del pabellón hay una mesa cubierta por un tablero. Lin coloca encima "
            "varillas de cálculo cortas, en columnas: cada columna es una condición del "
            "problema. Hoy las escribimos en filas, una ecuación debajo de otra.\n\n"
            "Lin le pasa a KatIA la cuenta de un aprendiz:\n\n"
            "«3 gavillas de mijo del campo alto y 2 del campo bajo dan 17 medidas de grano. "
            "2 del alto y 3 del bajo dan 18. ¿Cuánto da una gavilla de cada campo? El "
            "aprendiz contestó: 5 del alto y 1 del bajo.»\n\n"
            "«Lo probó en la primera condición: 15 + 2 = 17. Cuadra. Pero en la segunda da "
            "10 + 3 = 13, y yo tengo anotadas 18.»"
        ),
        "question": (
            "Si una pareja de números cumple la primera condición del problema, ¿ya está "
            "resuelto?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "dos", "text": "No: tiene que cumplir las dos condiciones a la vez"},
                {"id": "una", "text": "Sí: si cumple una, la otra se arregla sola"},
                {"id": "cerca", "text": "Casi: basta con que en la otra se acerque"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener dos maneras de encontrar la "
                "pareja buena y una prueba que no se deja engañar por la que solo cuadra "
                "una fila."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Dos listas de parejas y lo que tienen en común",
        "body": (
            "Llama $a$ a lo que da una gavilla del campo alto y $b$ a lo que da una del "
            "bajo. Cada condición por separado admite muchas parejas."
        ),
        "cases": [
            {
                "label": "Parejas que cumplen la primera",
                "context": "3a + 2b = 17",
                "fraction": r"(1,7),\ (3,4),\ (5,1)",
                "division": r"3+14=17,\ \ 9+8=17,\ \ 15+2=17",
                "note": (
                    "Las tres cumplen. La del aprendiz, (5, 1), está aquí, y por eso le "
                    "cuadró la primera fila."
                ),
            },
            {
                "label": "Parejas que cumplen la segunda",
                "context": "2a + 3b = 18",
                "fraction": r"(0,6),\ (3,4),\ (6,2)",
                "division": r"0+18=18,\ \ 6+12=18,\ \ 12+6=18",
                "note": ("También hay varias. Solo una pareja está en las dos listas: (3, 4)."),
            },
        ],
        "resolution": (
            "Una sola ecuación con dos incógnitas tiene muchas soluciones: toda una recta "
            "de puntos. Un SISTEMA pide las dos ecuaciones a la vez, y su solución es la "
            "pareja que está en las dos listas: el punto donde se cruzan las dos rectas. "
            "Aquí, $a=3$ y $b=4$. Una pareja que cumple una sola ecuación está sobre una "
            "recta, pero no en el cruce."
        ),
    },
    "definition_title": "Sistema de dos ecuaciones con dos incógnitas",
    "definition_katex": (r"\begin{cases}a_{1}x+b_{1}y=c_{1}\\ a_{2}x+b_{2}y=c_{2}\end{cases}"),
    "definition": (
        "Un SISTEMA de dos ecuaciones con dos incógnitas pide una pareja $(x,y)$ que cumpla "
        "LAS DOS a la vez. Se resuelve de dos maneras:\n\n"
        "1. ELIMINACIÓN: se multiplican las ecuaciones por números que igualen (o hagan "
        "opuestos) los coeficientes de una incógnita, y se restan (o se suman) para que "
        "desaparezca. Es lo que hacían las columnas de varillas del tablero.\n"
        "2. SUSTITUCIÓN: se despeja una incógnita en una ecuación y se lleva a la otra.\n\n"
        "La pareja que sale se comprueba en LAS DOS ecuaciones originales. En la gráfica, "
        "es el punto de cruce de las dos rectas."
    ),
    "definition_symbols": [
        {
            "symbol": r"\begin{cases}x+y=10\\2x-y=5\end{cases}",
            "reads": "sistema: equis más ye igual a diez, y dos equis menos ye igual a cinco",
            "means": "la llave dice que las dos se cumplen a la vez",
        },
        {
            "symbol": r"(x,\,y)=(5,\,5)",
            "reads": "la pareja cinco, cinco",
            "means": "la solución: cumple la primera y también la segunda",
        },
        {
            "symbol": r"(7,\,3)",
            "reads": "la pareja siete, tres",
            "means": "cumple x + y = 10, pero no 2x − y = 5: no es solución",
        },
        {
            "symbol": r"3x=15",
            "reads": "tres equis igual a quince",
            "means": "lo que queda al sumar las dos: la y desapareció",
        },
        {
            "symbol": r"y=10-x",
            "reads": "ye igual a diez menos equis",
            "means": "una incógnita despejada, lista para sustituir en la otra",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Eliminación, como en el tablero",
            "title": "Igualar una columna para que desaparezca",
            "statement": (
                "Vuelve el problema de las gavillas: $3a+2b=17$ y $2a+3b=18$. ¿Cuánto da "
                "una gavilla de cada campo?"
            ),
            "latex": r"\begin{cases}3a+2b=17\\2a+3b=18\end{cases}",
            "image_slot": False,
            "steps": [
                "Quiero que la a tenga el mismo número en las dos: multiplico la primera por 2 y la segunda por 3.",
                "Quedan 6a + 4b = 34 y 6a + 9b = 54.",
                "Resto la primera de la segunda: 5b = 20, así que b = 4.",
                "Llevo b = 4 a la primera: 3a + 8 = 17, así que a = 3.",
                "Compruebo en LAS DOS: 3 · 3 + 2 · 4 = 17 ✓ y 2 · 3 + 3 · 4 = 18 ✓.",
            ],
            "solution": r"$a=3,\ b=4$",
            "self_explanation": {
                "step_index": 4,
                "prompt": (
                    "La primera ecuación ya cuadraba con (5, 1). ¿Por qué la comprobación "
                    "tiene que hacerse en las dos y no basta con una?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Exceso y defecto",
            "title": "Sustituir cuando una incógnita ya está sola",
            "statement": (
                "Un grupo compra algo entre todos. Si cada uno pone 8 monedas, sobran 3; si "
                "cada uno pone 7, faltan 4. ¿Cuántas personas son y cuánto cuesta?"
            ),
            "latex": r"\begin{cases}p=8n-3\\ p=7n+4\end{cases}",
            "image_slot": False,
            "steps": [
                "Con n personas y precio p: si sobran 3, p = 8n − 3; si faltan 4, p = 7n + 4.",
                "La p ya está sola en las dos: sustituyo una en la otra, 8n − 3 = 7n + 4.",
                "Despejo: 8n − 7n = 4 + 3, así que n = 7.",
                "Llevo n = 7 a cualquiera: p = 8 · 7 − 3 = 53.",
                "Compruebo en la OTRA: 7 · 7 + 4 = 53 ✓. Son 7 personas y cuesta 53 monedas.",
            ],
            "solution": r"$n=7,\ p=53$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que cuadró una sola fila",
            "statement": (
                "El sistema es $x+y=10$ y $2x-y=5$. El aprendiz prueba parejas hasta que "
                "una cuadra la primera fila, y la anota:"
            ),
            "latex": r"\begin{cases}x+y=10\\2x-y=5\end{cases}",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/14-alg-n7-china/v04-trampa-fila.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"7+3=10\ \checkmark\ \Rightarrow\ (7,3)\ \text{es la solución}",
            "error_note": (
                "La cuenta de la primera ecuación está bien. El fallo es dar el problema "
                "por resuelto sin mirar la segunda, que con (7, 3) da 11, no 5."
            ),
            "correct_version": {
                "wrong_latex": r"(7,3)",
                "right_latex": r"(5,5)",
                "rows": [
                    {
                        "wrong": "Si cumple una ecuación, es la solución",
                        "right": "La solución cumple las dos: está en el cruce de las rectas",
                    },
                    {
                        "wrong": r"$7+3=10$, así que $(7,3)$ resuelve el sistema",
                        "right": r"$2\cdot 7-3=11\neq 5$; con $(5,5)$: $10$ y $5$ ✓",
                    },
                ],
            },
            "explain_prompt": (
                "Explica por qué la primera ecuación sola tiene muchísimas parejas que "
                "cuadran, y qué hace la segunda ecuación con todas ellas."
            ),
            "steps": [
                "Con x + y = 10 cuadran (7, 3), (6, 4), (5, 5), (4, 6)… muchísimas.",
                "La segunda ecuación elige entre ellas: 2 · 7 − 3 = 11 ✗, 2 · 6 − 4 = 8 ✗, 2 · 5 − 5 = 5 ✓.",
                "Sumando las dos ecuaciones sale lo mismo sin probar: 3x = 15, x = 5, y = 5.",
                "Regla para no volver a caer: la comprobación va en LAS DOS ecuaciones. Una sola no avisa de nada.",
            ],
            "solution": (
                "La solución es (5, 5). La pareja (7, 3) está sobre la primera recta, pero "
                "no en el cruce."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "Las columnas van colocadas; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Resuelve $x+y=9$ y $x-y=3$ sumando las dos ecuaciones.",
                "given_steps": [r"2x=12", r"x=6"],
                "blanks": [{"id": "P1-b1", "label": r"y=9-6=", "answer": "3"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Resuelve $y=2x$ y $x+y=12$ por sustitución.",
                "given_steps": [r"x+2x=12"],
                "blanks": [
                    {"id": "P2-b1", "label": r"x=", "answer": "4"},
                    {"id": "P2-b2", "label": r"y=2\cdot x=", "answer": "8"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $2x+3y=19$ y $2x+y=9$. Decide qué hacer con las "
                    r"dos filas para que desaparezca la $x$, y halla $y$."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"y=", "answer": "5"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de resolver el mismo sistema",
        "intro": r"$2x+y=11$ y $x-y=1$. Los dos caminos llegan a la misma pareja.",
        "methods": [
            {
                "label": "Método 1 · Eliminación",
                "steps": [
                    r"(2x+y)+(x-y)=11+1",
                    r"3x=12\Rightarrow x=4",
                    r"4-y=1\Rightarrow y=3",
                ],
                "note": "Rápido cuando una incógnita tiene números iguales u opuestos en las dos filas.",
            },
            {
                "label": "Método 2 · Sustitución",
                "steps": [
                    r"x=1+y",
                    r"2(1+y)+y=11\Rightarrow 3y=9",
                    r"y=3,\ x=4",
                ],
                "note": "Cómodo cuando una incógnita ya está sola o se despeja sin fracciones.",
            },
        ],
        "question": "Si los dos dan $(4,3)$, ¿cuál de los dos ahorra la comprobación final?",
        "insight": (
            "Ninguno. Los dos métodos son correctos y llegan a lo mismo; se elige por "
            "comodidad. Lo que no se elige es la comprobación: la pareja se sustituye en "
            "LAS DOS ecuaciones originales, $2\\cdot 4+3=11$ ✓ y $4-3=1$ ✓. La ecuación que "
            "usaste para despejar casi siempre cuadra, porque de ahí salió el número; la "
            "que avisa de un error es la otra."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Qué pareja $(x,y)$ resuelve el sistema $x+y=8$ y $x-y=2$?",
            "options": [
                {"id": "ok", "text": r"$(5,3)$", "latex": r"(5,3)"},
                {"id": "first", "text": r"$(6,2)$", "latex": r"(6,2)"},
                {"id": "second", "text": r"$(4,2)$", "latex": r"(4,2)"},
                {"id": "swap", "text": r"$(3,5)$", "latex": r"(3,5)"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "first": "fb_v04_e1_first",
                "second": "fb_v04_e1_second",
                "swap": "fb_v04_e1_swap",
            },
            "misconception_by_option": {
                "first": "solucion_de_una_ecuacion_resuelve_el_sistema",
                "second": "solucion_de_una_ecuacion_resuelve_el_sistema",
                "swap": "invierte_x_e_y_en_la_pareja",
            },
            "hints": {
                "n1": "Prueba cada pareja en las DOS ecuaciones.",
                "n2": "Sumando las dos: 2x = 10.",
                "n3": "x = 5, y = 8 − 5.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Resuelve $2x+y=13$ y $x-y=2$. ¿Cuánto vale $x$?",
            "expr": r"(2x+y)+(x-y)=13+2",
            "answer": "5",
            "hints": {
                "n1": "La y aparece con +1 en una y con −1 en la otra.",
                "n2": "Suma las dos ecuaciones: 3x = 15.",
                "n3": "15 ÷ 3. Después comprueba en las dos con y = 3.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                "Un grupo compra algo entre todos. Si cada uno pone 9 monedas, sobran 11; si "
                "cada uno pone 6, faltan 16. ¿Cuántas personas son?"
            ),
            "expr": r"9n-11=6n+16",
            "answer": "9",
            "hints": {
                "n1": "El precio es el mismo en las dos cuentas: 9n − 11 y 6n + 16.",
                "n2": "Iguala: 9n − 11 = 6n + 16.",
                "n3": "3n = 27.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                r"En el sistema $3x+2y=16$ y $x+2y=8$, ¿qué conviene hacer con las dos "
                r"filas para que desaparezca la $y$?"
            ),
            "options": [
                {"id": "sub", "text": "Restarlas: la y tiene el mismo número en las dos"},
                {"id": "add", "text": "Sumarlas: así siempre se va una letra"},
                {"id": "mul", "text": "Multiplicarlas entre sí"},
                {"id": "cant", "text": "Nada: con números distintos no se puede eliminar"},
            ],
            "expected": "sub",
            "feedback_by_option": {
                "sub": "correct",
                "add": "fb_v04_e4_add",
                "mul": "fb_v04_e4_mul",
                "cant": "fb_v04_e4_cant",
            },
            "misconception_by_option": {
                "add": "suma_las_ecuaciones_cuando_hay_que_restar",
                "mul": "multiplica_las_ecuaciones_entre_si",
                "cant": "habito_evita_decidir",
            },
            "hints": {
                "n1": "Mira el número que acompaña a la y en cada fila.",
                "n2": "Es +2y en las dos.",
                "n3": "2y − 2y = 0. Queda 2x = 8.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Para quitar la $y$ de $3x+2y=16$ y $x-2y=0$, un aprendiz resta la segunda "
                r"de la primera, escribe $2x=16$ y concluye $x=8$. ¿Qué pasó?"
            ),
            "options": [
                {
                    "id": "sign",
                    "text": (
                        r"Al restar, el menos no le cambió el signo a $-2y$: "
                        r"había que sumar las dos"
                    ),
                },
                {"id": "fine", "text": r"Nada: $2y-2y=0$ y queda $x=8$"},
                {
                    "id": "check1",
                    "text": r"Nada: con $x=8$ y $y=-4$ la primera ecuación cuadra",
                },
                {
                    "id": "order",
                    "text": "Debió restar al revés: la primera de la segunda",
                },
            ],
            "expected": "sign",
            "feedback_by_option": {
                "sign": "correct",
                "fine": "fb_v04_e5_fine",
                "check1": "fb_v04_e5_check1",
                "order": "fb_v04_e5_order",
            },
            "misconception_by_option": {
                "fine": "el_menos_solo_afecta_al_primero",
                "check1": "solucion_de_una_ecuacion_resuelve_el_sistema",
                "order": "habito_busca_el_error_donde_no_esta",
            },
            "hints": {
                "n1": "Al restar una ecuación entera, el menos alcanza a todos sus términos.",
                "n2": "2y − (−2y) = 4y, no 0.",
                "n3": "Para que la y se vaya, +2y y −2y se suman: 4x = 16.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Para comprobar la solución de un sistema basta con "
                "sustituirla en la ecuación que usaste para despejar.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: esa casi siempre cuadra, porque de ahí salió el número",
                },
                {"id": "true", "text": "Verdadera: si cuadra en una, la solución es buena"},
                {
                    "id": "true_care",
                    "text": "Verdadera, si las cuentas se hicieron con cuidado",
                },
                {
                    "id": "false_none",
                    "text": "Falsa: con eliminación no hace falta comprobar en ninguna",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_v04_e6_trap",
                "true_care": "fb_v04_e6_care",
                "false_none": "fb_v04_e6_none",
            },
            "misconception_by_option": {
                "true": "solucion_de_una_ecuacion_resuelve_el_sistema",
                "true_care": "solucion_de_una_ecuacion_resuelve_el_sistema",
                "false_none": "habito_valida_sin_verificar",
            },
            "hints": {
                "n1": "Si despejaste y = 10 − x, ¿qué pasa al sustituir cualquier x en esa misma ecuación?",
                "n2": "Cuadra siempre: la construiste para que cuadrara.",
                "n3": "La que puede avisar de un error es la otra.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                r"Lin busca los sistemas cuya solución es la pareja $(2,4)$. ¿Cuáles son? "
                "Marca todos los que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$x+2y=10$ y $3x-y=2$"},
                {"id": "ok2", "text": r"$x+y=6$ y $y=2x$"},
                {"id": "no1", "text": r"$x+y=6$ y $x-y=4$"},
                {"id": "no2", "text": r"$2x+y=8$ y $x+y=5$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "solucion_de_una_ecuacion_resuelve_el_sistema",
                "no2": "solucion_de_una_ecuacion_resuelve_el_sistema",
            },
            "hints": {
                "n1": "Sustituye x = 2 y y = 4 en las DOS ecuaciones de cada sistema.",
                "n2": "En dos de los sistemas, la primera cuadra y la segunda no.",
                "n3": "Quédate con los que cuadran en las dos. Son dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Es LA solución?",
        "title": "Una, ninguna o todas",
        "intro": (
            "Cada fila es una pareja puesta sobre el tablero junto a un sistema. La pregunta "
            "no es si cumple alguna ecuación: es si es la solución del sistema."
        ),
        "rows": [
            {
                "name": "Cumple las dos",
                "symbol": r"(3,4)",
                "latex": r"3a+2b=17,\ \ 2a+3b=18",
                "closed": "yes",
                "note": "17 ✓ y 18 ✓. Es el cruce de las dos rectas.",
            },
            {
                "name": "Cumple solo la primera",
                "symbol": r"(5,1)",
                "latex": r"15+2=17\ \checkmark,\ \ 10+3=13\neq 18",
                "closed": "no",
                "note": "Está sobre la primera recta, pero no en el cruce.",
            },
            {
                "name": "Cumple solo la segunda",
                "symbol": r"(0,6)",
                "latex": r"0+12=12\neq 17,\ \ 0+18=18\ \checkmark",
                "closed": "no",
                "note": "Lo mismo desde la otra recta: una sola condición no basta.",
            },
            {
                "name": "Exceso y defecto",
                "symbol": r"(7,53)",
                "latex": r"p=8n-3,\ \ p=7n+4",
                "closed": "yes",
                "note": "56 − 3 = 53 ✓ y 49 + 4 = 53 ✓. Siete personas, 53 monedas.",
            },
            {
                "name": "Rectas paralelas",
                "symbol": r"x+y=5,\ x+y=7",
                "latex": r"\text{ninguna pareja suma 5 y 7 a la vez}",
                "closed": "no",
                "note": "Las dos condiciones se contradicen: no hay solución.",
            },
            {
                "name": "La misma recta dos veces",
                "symbol": r"(1,4)",
                "latex": r"x+y=5,\ \ 2x+2y=10",
                "closed": "partial",
                "note": (
                    "(1, 4) cumple las dos, pero no es LA solución: la segunda ecuación es "
                    "la primera multiplicada por 2, y (2, 3) o (0, 5) también las cumplen. "
                    "Cumplir las dos es necesario; que sea la única depende de que las "
                    "rectas se crucen."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **la pareja va a las dos filas del tablero.** Si cuadra "
            "en una sola, está sobre una recta; si cuadra en las dos, está en el cruce."
        ),
    },
    "abstraction_question": {
        "prompt": (
            r"Las tres parejas se ponen sobre el sistema $x+y=10$ y $2x-y=5$. ¿Qué distingue "
            "a la primera de las otras dos?"
        ),
        "thumbnails": [
            r"(5,5)",
            r"(7,3)",
            r"(0,-5)",
        ],
        "options": [
            {
                "id": "both",
                "text": "Solo la primera cumple las dos ecuaciones a la vez",
                "correct": True,
            },
            {
                "id": "any",
                "text": "Solo la primera cumple alguna de las dos ecuaciones",
                "correct": False,
            },
            {
                "id": "positive",
                "text": "Solo la primera tiene los dos números positivos",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "Un grupo compra una pieza entre todos. Si cada uno pone 7 monedas, sobran 4; si "
            "cada uno pone 5, faltan 6. Si son $n$ personas y la pieza cuesta $p$ monedas, "
            "¿cuánto vale $n+p$?"
        ),
        "polya": {
            "comprender": "Dos maneras de pagar el mismo precio: hay que hallar n y p y sumarlos.",
            "planear": "Escribir p = 7n − 4 y p = 5n + 6, e igualar las dos.",
            "ejecutar": "7n − 4 = 5n + 6, así que 2n = 10 y n = 5. Entonces p = 7 · 5 − 4 = 31.",
            "comprobar": "En la otra: 5 · 5 + 6 = 31 ✓. Cumple las dos. n + p = 5 + 31 = 36.",
        },
        "prompt": "¿Cuánto vale n + p?",
        "answer": "36",
        "hints": {
            "n1": "Si sobran 4, el precio es 7n − 4. Si faltan 6, es 5n + 6.",
            "n2": "Iguala las dos: 2n = 10.",
            "n3": "n = 5 y p = 31. Súmalos.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes llevar la pareja a las dos filas.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya compruebas la pareja en las dos ecuaciones.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo qué significa "
            "resolver las dos a la vez antes de cerrar el viaje."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"Si $x=4$, ¿cuánto tiene que valer $y$ para que $x+y=9$?",
                "answer": "5",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿La pareja $x=3,\ y=2$ cumple la ecuación $2x-y=4$?",
                "options": [
                    {"id": "yes", "text": r"Sí: $6-2=4$"},
                    {"id": "no", "text": "No"},
                    {"id": "cant", "text": "No se puede saber sin otra ecuación"},
                ],
                "expected": "yes",
                "misconception_by_option": {
                    "no": "habito_error_de_calculo_no_de_metodo",
                    "cant": "habito_evita_decidir",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    r"La pareja $(2,3)$ cumple $x+y=5$. ¿Basta eso para decir que también "
                    r"cumple $3x-y=4$?"
                ),
                "options": [
                    {"id": "no", "text": r"No: hay que comprobarla, y $6-3=3$, no $4$"},
                    {"id": "yes", "text": "Sí: si cumple una, cumple la otra"},
                    {"id": "same", "text": r"Sí, porque las dos tienen $x$ y $y$"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "solucion_de_una_ecuacion_resuelve_el_sistema",
                    "same": "solucion_de_una_ecuacion_resuelve_el_sistema",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de recoger las varillas.",
            "consolidacion": "Resuelto con ayuda: ya buscas el cruce, falta que la comprobación salga sola.",
            "sin_ayuda": "Tablero resuelto. Ninguna pareja pasó con una sola fila.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. La pareja cumple las dos ecuaciones a la vez.",
        "default": (
            "Lleva la pareja a las DOS ecuaciones del sistema, también a la que no usaste "
            "para despejar. Si una de las dos no cuadra, no es la solución: busca el cruce "
            "eliminando una incógnita o sustituyendo."
        ),
        "fb_v04_e1_first": (
            "6 + 2 = 8 cuadra, pero 6 − 2 = 4, no 2. Cumple la primera y no la segunda: ese "
            "es el error de la sala."
        ),
        "fb_v04_e1_second": ("4 − 2 = 2 cuadra, pero 4 + 2 = 6, no 8. Cumple una sola de las dos."),
        "fb_v04_e1_swap": (
            "3 + 5 = 8, pero 3 − 5 = −2. La pareja va en orden: primero x, después y."
        ),
        "fb_v04_e4_add": (
            "Sumar quita una letra cuando sus números son opuestos. Aquí la y lleva +2 en "
            "las dos: sumando quedaría 4y."
        ),
        "fb_v04_e4_mul": (
            "Multiplicar una ecuación por otra no conserva las soluciones. Se multiplica cada "
            "fila por un número, y luego se suman o se restan."
        ),
        "fb_v04_e4_cant": (
            "Basta con que la y tenga el mismo número en las dos: 2y. La x puede ser " "distinta."
        ),
        "fb_v04_e5_fine": (
            "Restar la segunda ecuación es restar todos sus términos: 2y − (−2y) = 4y. El "
            "menos no se queda en el primero."
        ),
        "fb_v04_e5_check1": (
            "Con y = −4 la primera cuadra, pero en la segunda 8 − 2 · (−4) = 16, no 0. "
            "Cumple una sola de las dos."
        ),
        "fb_v04_e5_order": (
            "El orden de la resta no cambia nada aquí: el problema es el signo de −2y. Con "
            "esos signos opuestos había que sumar."
        ),
        "fb_v04_e6_trap": (
            "La ecuación de la que despejaste cuadra con casi cualquier error que hagas "
            "después, porque el número salió de ella. La que avisa es la otra."
        ),
        "fb_v04_e6_care": (
            "Hacer las cuentas con cuidado no convierte una ecuación en dos. La pareja tiene "
            "que cumplir también la otra."
        ),
        "fb_v04_e6_none": (
            "Eliminar también puede fallar, por ejemplo en un signo. La comprobación en las "
            "dos se hace siempre."
        ),
    },
    "closing": (
        "Con esto se cierra el viaje. En la Polis, antes de embarcar, aprendiste de qué "
        "están hechos los números; en el Papiro de las Cuatro Casas, a ponerle letra a lo que no se conoce; "
        "en la Casa de la Sabiduría, a estampar y a abrir; en la ciudad de los dos "
        "calendarios, a buscar lo que coincide; en la casa de los quipus, a sostener una "
        "igualdad; en el puerto de las canoas, a medir lo que cabe. Aquí, en el pabellón de "
        "las varillas, todo eso se juntó en una sola pregunta: qué pareja cumple dos "
        "condiciones a la vez. KatIA guarda las varillas. El viaje de Álgebra terminó."
    ),
    "validation_status": "F5_V04_11bloques",
}

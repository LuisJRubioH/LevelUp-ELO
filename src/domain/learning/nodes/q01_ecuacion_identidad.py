"""Q01 · La cuerda madre — no toda igualdad con letras esconde un número.

Primera sala de la Casa de los quipus (Perú, el quipu inca). Guía: Kusi.
Vocabulario propio: cuerda madre, colgante, cuerda del total, nudo, deshilachada,
aprendiz de quipucamayoc. Nada de cestos ni mazorcas (depósito de maíz), sogas ni
orillas (puente colgante), andenes ni surcos (terrazas de cultivo).

Error focal: creer que toda igualdad con una letra es una ecuación, es decir, que
esconde un valor que hay que encontrar. Una identidad se cumple para cualquier
valor y no esconde ninguno; el estudiante que la «resuelve» llega a 0 = 0 y anota
x = 0, o se queda buscando el número que no existe.

Ambientación: en el Tawantinsuyu (s. XV y comienzos del XVI) las cuentas se
guardaban en quipus, y en algunos una cuerda registra el total de un grupo de
colgantes. Aquí solo se usa como imagen de «dos lados que valen lo mismo».

Ítems derivados de Hipertexto U7 p175 (A1a, A2a, A2d, A2g, A4a) y p177 (A5a, A5d).
"""

NODE_ID = "ALG-N5-Q01-ECUACION-E-IDENTIDAD"
CONCEPT_SLUG = "ecuacion_e_identidad"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "ecuacion_e_identidad",
    "misconception": "toda_igualdad_con_letras_es_ecuacion",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "La cuerda madre · Ecuación e identidad",
    "house": "La cuerda madre",
    "guide": "Kusi",
    "finish_label": "Bajar al depósito de maíz",
    "title": "No toda igualdad con letras esconde un número",
    "intro": (
        "En la ciudad de los dos calendarios reescribías expresiones que valían lo mismo "
        "las escribieras como las escribieras. Aquí aparece un signo igual con letras a los "
        "dos lados, y la pregunta cambia: ¿para qué valores es cierta esta igualdad? A veces "
        "la respuesta es «para uno solo». A veces es «para todos». Y a veces, «para ninguno»."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas junto a la cuerda madre. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"Si $x=4$, ¿cuánto vale $3x+2$?",
                "answer": "14",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Es cierta la igualdad $2x+1=9$ cuando $x=4$?",
                "options": [
                    {"id": "yes", "text": "Sí"},
                    {"id": "no", "text": "No"},
                    {"id": "solve", "text": "No se puede saber sin despejar la x"},
                ],
                "expected": "yes",
                "misconception_by_option": {
                    "no": "habito_error_de_calculo_no_de_metodo",
                    "solve": "cree_que_comprobar_exige_despejar",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Qué dice la igualdad $2(x+3)=2x+6$?",
                "options": [
                    {
                        "id": "always",
                        "text": r"Que los dos lados valen lo mismo para cualquier $x$",
                    },
                    {
                        "id": "one",
                        "text": r"Que hay un valor de $x$ escondido que hay que encontrar",
                    },
                    {"id": "zero", "text": r"Que $x$ vale 0"},
                ],
                "expected": "always",
                "misconception_by_option": {
                    "one": "toda_igualdad_con_letras_es_ecuacion",
                    "zero": "toda_igualdad_con_letras_es_ecuacion",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/12-alg-n5-peru/q01-cuerda-madre-katia.webp",
        "eyebrow": "KatIA · Junto a la cuerda madre",
        "title": "El aprendiz que buscaba un nudo que no faltaba",
        "body": (
            "De la cuerda madre cuelgan decenas de cuerdas con nudos. Arriba, aparte, hay "
            "cuerdas que llevan el total de un grupo: lo que marcan tiene que ser igual a lo "
            "que suman las colgantes de abajo.\n\n"
            "Kusi le lee a KatIA dos registros de un aprendiz, y KatIA los pasa a letras y números:\n\n"
            "«En el primero anotó $x+7=19$: una colgante deshilachada, otra de 7 y un total "
            "de 19. Ahí sí falta un valor, y es uno solo.»\n\n"
            "«En el segundo anotó $2(x+3)=2x+6$. Pasó la tarde haciendo cuentas, llegó a "
            "$0=0$ y escribió: la colgante marcaba 0. Esa colgante no estaba deshilachada. "
            "Nunca faltó nada.»"
        ),
        "question": "¿Toda igualdad que tiene una letra esconde un número que hay que encontrar?",
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "si", "text": "Sí: si hay una letra, hay un valor escondido"},
                {"id": "no", "text": "No: algunas igualdades se cumplen con cualquier valor"},
                {"id": "cero", "text": "Sí, y si las cuentas dan 0 = 0, ese valor es 0"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a poder decir, sin adivinar, si una "
                "igualdad pregunta por un número o solo afirma que dos escrituras valen lo "
                "mismo."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Probar valores en los dos registros",
        "body": (
            "Para saber si un número cumple una igualdad no hace falta despejar nada: se "
            "pone en lugar de la letra y se calcula cada lado por separado. Hagámoslo con los "
            "dos registros del aprendiz."
        ),
        "cases": [
            {
                "label": "Registro 1 · Solo un valor",
                "context": r"$x+7=19$ con $x=10$, $x=12$ y $x=20$",
                "fraction": r"17\neq 19;\quad 19=19;\quad 27\neq 19",
                "division": r"\text{solo }x=12\text{ la hace cierta}",
                "note": (
                    "De los tres valores, uno solo cuadra con la cuerda del total. La igualdad "
                    "pregunta algo, y tiene una respuesta."
                ),
            },
            {
                "label": "Registro 2 · Cualquier valor",
                "context": r"$2(x+3)=2x+6$ con $x=0$, $x=5$ y $x=-2$",
                "fraction": r"6=6;\quad 16=16;\quad 2=2",
                "division": r"\text{todos la hacen cierta}",
                "note": (
                    "Pongas lo que pongas, los dos lados dan lo mismo. Y no es casualidad: "
                    "2(x + 3) es 2x + 6 escrito de otra forma. Esta igualdad no pregunta nada."
                ),
            },
        ],
        "resolution": (
            "Las dos tienen letra y signo igual, pero no hacen lo mismo. La primera es una "
            "ECUACIÓN: solo es cierta para algunos valores, y encontrarlos es resolverla. La "
            "segunda es una IDENTIDAD: es cierta para todos, así que no hay nada que "
            "encontrar. Cuando el aprendiz llegó a 0 = 0 no halló que x vale 0: halló que la "
            "igualdad es cierta siempre."
        ),
    },
    "definition_title": "Ecuación, identidad y solución",
    "definition_katex": (
        r"x+7=19\ \text{(solo si }x=12\text{)}\qquad 2(x+3)=2x+6\ \text{(para todo }x\text{)}"
    ),
    "definition": (
        "Una IGUALDAD tiene dos lados, llamados miembros, separados por el signo =. Si es "
        "cierta para cualquier valor de la letra, es una IDENTIDAD: no pregunta nada, solo "
        "dice que dos escrituras valen lo mismo. Si no es cierta para todos los valores, es "
        "una ECUACIÓN: la letra es la INCÓGNITA y los valores que la hacen cierta son sus "
        "SOLUCIONES. Una ecuación puede tener una solución, varias o ninguna. Para saber si "
        "un número es solución se sustituye en los dos miembros y se comparan los resultados."
    ),
    "definition_symbols": [
        {
            "symbol": r"A=B",
            "reads": "A igual a B",
            "means": "una igualdad: A es el primer miembro y B el segundo",
        },
        {
            "symbol": r"x",
            "reads": "equis, la incógnita",
            "means": "el valor que falta, cuando la igualdad es una ecuación",
        },
        {
            "symbol": r"x=12",
            "reads": "equis igual a doce",
            "means": "una solución: el valor que hace cierta la ecuación",
        },
        {
            "symbol": r"2(x+3)=2x+6",
            "reads": "dos por equis más tres, igual a dos equis más seis",
            "means": "una identidad: los dos miembros son la misma expresión escrita distinto",
        },
        {
            "symbol": r"19=19\ \checkmark",
            "reads": "diecinueve igual a diecinueve, comprobado",
            "means": "lo que queda al sustituir una solución: los dos miembros dan lo mismo",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Comprobar sin resolver",
            "title": "Un valor se pone a prueba en los dos miembros",
            "statement": (
                "Dos registros del mismo valle deberían marcar lo mismo: $3x-5=2x+7$. El "
                "aprendiz dice que la colgante deshilachada marcaba 12; otro dice que 10. "
                "¿Quién tiene razón?"
            ),
            "latex": r"3x-5=2x+7",
            "image_slot": False,
            "steps": [
                "Pruebo x = 12 en el primer miembro: 3 · 12 − 5 = 36 − 5 = 31.",
                "Pruebo x = 12 en el segundo miembro, por separado: 2 · 12 + 7 = 24 + 7 = 31.",
                "Los dos dan 31, así que x = 12 es solución.",
                "Pruebo x = 10: el primer miembro da 25 y el segundo da 27. No coinciden.",
                "Tiene razón el aprendiz. Y no hizo falta resolver la ecuación: bastó sustituir.",
            ],
            "solution": r"$x=12$ es solución: $31=31$. $x=10$ no lo es: $25\neq 27$.",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "¿Por qué hay que calcular también el segundo miembro, si el primero ya "
                    "dio un número?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · ¿Pregunta o afirma?",
            "title": "Reducir los dos miembros para decidir",
            "statement": ("Otro registro dice $3(x-2)+x=4x-6$. ¿Es una ecuación o una identidad?"),
            "latex": r"3(x-2)+x=4x-6",
            "image_slot": False,
            "steps": [
                "Pruebo x = 0: el primer miembro da −6 y el segundo −6. Coinciden.",
                "Pruebo x = 1: −2 y −2. También coinciden. Sospecho que es una identidad.",
                "Dos pruebas no lo demuestran. Reduzco el primer miembro: 3x − 6 + x = 4x − 6.",
                "Queda exactamente el segundo miembro: es la misma expresión.",
                "Es una identidad: cierta para cualquier x. No tiene «una solución» que encontrar.",
            ],
            "solution": r"$3(x-2)+x=4x-6$ es una identidad: cierta para todo $x$.",
        },
        {
            "eyebrow": "Trampa común",
            "title": "La colgante que «marcaba cero»",
            "statement": (
                "Vuelve el segundo registro del aprendiz. Así lo trabajó, paso por paso, "
                "hasta darlo por cerrado:"
            ),
            "latex": r"2(x+3)=2x+6",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/12-alg-n5-peru/q01-trampa-cero.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"2x+6=2x+6\ \Rightarrow\ 2x-2x=6-6\ \Rightarrow\ 0=0\ \Rightarrow\ x=0",
            "error_note": (
                "Las cuentas están bien hasta 0 = 0. El error es el último paso: en 0 = 0 ya "
                "no hay ninguna x, así que no puede decir cuánto vale."
            ),
            "correct_version": {
                "wrong_latex": r"0=0\ \Rightarrow\ x=0",
                "right_latex": r"0=0\ \Rightarrow\ \text{cierta para todo }x",
                "rows": [
                    {
                        "wrong": "Toda igualdad con letra esconde un valor",
                        "right": "Una identidad se cumple con cualquier valor: no esconde ninguno",
                    },
                    {
                        "wrong": "Si las cuentas llegan a 0 = 0, la solución es 0",
                        "right": "0 = 0 no menciona la x: dice que la igualdad es cierta siempre",
                    },
                ],
            },
            "explain_prompt": (
                "Sustituye x = 5 en 2(x + 3) = 2x + 6 y explica qué dice ese resultado sobre "
                "la anotación «la colgante marcaba 0»."
            ),
            "steps": [
                "Con x = 5: 2(5 + 3) = 16 y 2 · 5 + 6 = 16. Se cumple, y 5 no es 0.",
                "Con x = −2: 2 y 2. También se cumple.",
                "Si x = 0 fuera «la» solución, los demás valores tendrían que fallar. No falla ninguno.",
                "Regla para no volver a caer: si al reducir llegas a una igualdad sin x que es cierta, tienes una identidad.",
            ],
            "solution": (
                "2(x + 3) = 2x + 6 es una identidad. No había colgante deshilachada: el "
                "registro solo afirmaba que dos escrituras valen lo mismo."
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
                "statement": r"Comprueba si $x=4$ es solución de $5x-3=17$.",
                "given_steps": [r"5\cdot 4-3=20-3"],
                "blanks": [
                    {
                        "id": "P1-b1",
                        "label": r"\text{valor del primer miembro}=",
                        "answer": "17",
                    }
                ],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Decide si $4(x+1)-4=4x$ es una identidad.",
                "given_steps": [r"4x+4-4=4x"],
                "blanks": [
                    {
                        "id": "P2-b1",
                        "label": r"\text{término sin }x\text{ del primer miembro reducido}=",
                        "answer": "0",
                    },
                    {
                        "id": "P2-b2",
                        "label": r"\text{coeficiente de }x\text{ en cada miembro}=",
                        "answer": "4",
                    },
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $2(x-1)+3=2x+1$. Decide si es identidad "
                    "reduciendo el primer miembro, sin probar valores."
                ),
                "given_steps": [],
                "blanks": [
                    {
                        "id": "P3-b1",
                        "label": r"\text{término sin }x\text{ del primer miembro reducido}=",
                        "answer": "1",
                    }
                ],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de decidir si una igualdad es identidad",
        "intro": (
            r"$x^{2}=x$. Las dos maneras parecen razonables; solo una evita llegar a una "
            "conclusión falsa."
        ),
        "methods": [
            {
                "label": "Método 1 · Probar algunos valores",
                "steps": [
                    r"x=0\qquad 0=0\ \checkmark",
                    r"x=1\qquad 1=1\ \checkmark",
                    r"\text{«parece identidad»}",
                ],
                "note": (
                    "Dos aciertos seguidos convencen, pero con x = 2 sale 4 = 2. Probar "
                    "valores puede tumbar una identidad, nunca demostrarla."
                ),
            },
            {
                "label": "Método 2 · Comparar las expresiones",
                "steps": [
                    r"x^{2}\ \text{y}\ x\ \text{no son la misma expresión}",
                    r"x=2\qquad 4\neq 2",
                    r"\text{es una ecuación: soluciones }0\text{ y }1",
                ],
                "note": "Reducir cada miembro decide para todos los valores a la vez.",
            },
        ],
        "question": "¿Cuál de los dos puede DEMOSTRAR que una igualdad es una identidad?",
        "insight": (
            "El segundo. Probar valores sirve para lo contrario: un solo valor que falle "
            "basta para saber que NO es identidad. Pero los aciertos no demuestran nada, "
            "porque una ecuación también se cumple en sus soluciones: x² = x se cumple en 0 y "
            "en 1 y falla en todo lo demás. Para afirmar «para todo x» hay que reducir los "
            "dos miembros y ver que queda la misma expresión."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": "¿Cuál de estas igualdades es una IDENTIDAD?",
            "options": [
                {"id": "ident", "text": r"$3(x-2)=3x-6$", "latex": r"3(x-2)=3x-6"},
                {"id": "lin", "text": r"$3x-2=10$", "latex": r"3x-2=10"},
                {"id": "square", "text": r"$x+x=x^{2}$", "latex": r"x+x=x^{2}"},
                {"id": "double", "text": r"$2x=x+2$", "latex": r"2x=x+2"},
            ],
            "expected": "ident",
            "feedback_by_option": {
                "ident": "correct",
                "lin": "fb_q01_e1_lin",
                "square": "fb_q01_e1_square",
                "double": "fb_q01_e1_double",
            },
            "misconception_by_option": {
                "lin": "toda_igualdad_con_letras_es_identidad",
                "square": "identidad_por_un_valor_que_cumple",
                "double": "identidad_por_un_valor_que_cumple",
            },
            "hints": {
                "n1": "Una identidad no cambia de verdad al cambiar el valor de x.",
                "n2": "Reduce cada miembro y mira si queda la misma expresión a los dos lados.",
                "n3": "3(x − 2) se reparte como 3x − 6.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"La cuerda del total marca 19; cuelgan una de 7 y una deshilachada: "
                r"$x+7=19$. ¿Qué valor de $x$ la hace cierta?"
            ),
            "expr": r"x+7=19",
            "answer": "12",
            "hints": {
                "n1": "¿Qué número, sumado a 7, da 19?",
                "n2": "Prueba con 10: da 17. Te faltan 2.",
                "n3": "Comprueba 12 + 7.",
            },
        },
        {
            "id": "E3",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuál de estos valores es solución de $4x-1=2x+9$?",
            "options": [
                {"id": "five", "text": r"$x=5$", "latex": r"x=5"},
                {"id": "ten", "text": r"$x=10$", "latex": r"x=10"},
                {"id": "four", "text": r"$x=4$", "latex": r"x=4"},
                {"id": "two", "text": r"$x=2$", "latex": r"x=2"},
            ],
            "expected": "five",
            "feedback_by_option": {
                "five": "correct",
                "ten": "fb_q01_e3_ten",
                "four": "fb_q01_e3_four",
                "two": "fb_q01_e3_two",
            },
            "misconception_by_option": {
                "ten": "habito_error_de_calculo_no_de_metodo",
                "four": "comprueba_un_solo_miembro",
                "two": "comprueba_un_solo_miembro",
            },
            "hints": {
                "n1": "No hace falta despejar: sustituye cada valor en los dos miembros.",
                "n2": "Con x = 4 el primer miembro da 15 y el segundo 17. No coinciden.",
                "n3": "Prueba x = 5 en los dos miembros.",
            },
        },
        {
            "id": "E4",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuántas soluciones tiene $3x+2=3x-4$?",
            "expr": r"3x+2=3x-4",
            "answer": "0",
            "hints": {
                "n1": "Compara los dos miembros: los dos tienen 3x.",
                "n2": "Para cualquier x, el primero es 3x más 2 y el segundo, 3x menos 4.",
                "n3": "¿Pueden ser iguales dos cantidades que se diferencian en 6?",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"El aprendiz comprueba si $x=3$ es solución de $2x+5=4x-1$. Calcula "
                r"$2\cdot 3+5=11$ y anota: «da un número, luego es solución». ¿Qué le faltó?"
            ),
            "options": [
                {
                    "id": "other_side",
                    "text": r"Calcular el otro miembro: $4\cdot 3-1=11$. Solo ahí sabe que sí lo es",
                },
                {"id": "nothing", "text": "Nada: si el primer miembro da un número, es solución"},
                {"id": "solve", "text": "Debió despejar la x en vez de sustituir"},
                {"id": "zero", "text": "3 no es solución, porque 11 no es 0"},
            ],
            "expected": "other_side",
            "feedback_by_option": {
                "other_side": "correct",
                "nothing": "fb_q01_e5_nothing",
                "solve": "fb_q01_e5_solve",
                "zero": "fb_q01_e5_zero",
            },
            "misconception_by_option": {
                "nothing": "comprueba_un_solo_miembro",
                "solve": "cree_que_comprobar_exige_despejar",
                "zero": "cree_que_la_solucion_anula_un_miembro",
            },
            "hints": {
                "n1": "Cualquier valor da «un número» en el primer miembro.",
                "n2": "Ser solución es que los DOS miembros den lo mismo.",
                "n3": "Calcula 4 · 3 − 1 y compáralo con 11.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Toda igualdad que tiene una letra es una ecuación: "
                "esconde un valor que hay que encontrar.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: si se cumple con cualquier valor, es una identidad",
                },
                {"id": "true", "text": "Verdadera: si hay letra, hay un valor escondido"},
                {
                    "id": "true_zero",
                    "text": "Verdadera, y si las cuentas llegan a 0 = 0 ese valor es 0",
                },
                {
                    "id": "false_never",
                    "text": "Falsa: las igualdades con letras nunca esconden un valor",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_q01_e6_trap",
                "true_zero": "fb_q01_e6_zero",
                "false_never": "fb_q01_e6_never",
            },
            "misconception_by_option": {
                "true": "toda_igualdad_con_letras_es_ecuacion",
                "true_zero": "toda_igualdad_con_letras_es_ecuacion",
                "false_never": "toda_igualdad_con_letras_es_identidad",
            },
            "hints": {
                "n1": "Piensa en 2(x + 3) = 2x + 6: ¿qué valor esconde?",
                "n2": "Pruébala con 0, con 5 y con −2.",
                "n3": "Se cumple con todos. Y x + 7 = 19 solo con uno.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Kusi revisa cuatro registros. ¿Cuáles son ECUACIONES, ciertas solo para "
                "algunos valores? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$x+7=19$"},
                {"id": "ok2", "text": r"$x^{2}=9$"},
                {"id": "no1", "text": r"$2(x+3)=2x+6$"},
                {"id": "no2", "text": r"$5x-x=4x$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "toda_igualdad_con_letras_es_ecuacion",
                "no2": "toda_igualdad_con_letras_es_ecuacion",
            },
            "hints": {
                "n1": "Reduce cada miembro: si queda la misma expresión, es identidad.",
                "n2": "5x − x es 4x, y 2(x + 3) es 2x + 6.",
                "n3": "Las ecuaciones son dos: una con solución 12 y otra con soluciones 3 y −3.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿La igualdad determina el valor que falta?",
        "title": "Ecuación, identidad o registro imposible",
        "intro": (
            "Todas las filas de abajo son igualdades con una letra. La pregunta no es cómo "
            "se resuelven: es si de verdad preguntan por un valor."
        ),
        "rows": [
            {
                "name": "Un solo valor",
                "symbol": r"x=12",
                "latex": r"x+7=19",
                "closed": "yes",
                "note": "Ecuación con una solución: solo 12 cuadra con la cuerda del total.",
            },
            {
                "name": "Cualquier valor",
                "symbol": r"\text{todo }x",
                "latex": r"2(x+3)=2x+6",
                "closed": "no",
                "note": "Identidad: los dos miembros son la misma expresión. No pregunta nada.",
            },
            {
                "name": "Ningún valor",
                "symbol": r"\varnothing",
                "latex": r"x+5=x+8",
                "closed": "no",
                "note": (
                    "Ecuación sin solución: los dos miembros se diferencian en 3 para "
                    "cualquier x. El registro tiene un error."
                ),
            },
            {
                "name": "La solución es el cero",
                "symbol": r"x=0",
                "latex": r"3x=0",
                "closed": "yes",
                "note": (
                    "Aquí 0 sí es la solución, porque x = 1 da 3 = 0 y falla. No es lo mismo "
                    "que llegar a 0 = 0 sin x."
                ),
            },
            {
                "name": "Reducida, se ve sola",
                "symbol": r"\text{todo }x",
                "latex": r"3(x-2)+x=4x-6",
                "closed": "no",
                "note": "Parecía pedir un valor, pero al reducir queda 4x − 6 a los dos lados.",
            },
            {
                "name": "Dos valores posibles",
                "symbol": r"x=3\ \text{o}\ x=-3",
                "latex": r"x^{2}=9",
                "closed": "partial",
                "note": (
                    "Es una ecuación, pero tiene dos soluciones. Si x cuenta lo que marca una "
                    "colgante, el −3 no tiene sentido y queda 3. La igualdad sola no decide: "
                    "decide la igualdad más lo que significa la letra."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **antes de buscar el valor, mira si la igualdad lo pide.** "
            "Si al reducir quedan dos miembros iguales, es identidad; si quedan distintos, es "
            "ecuación, y cada solución se comprueba en los dos miembros."
        ),
    },
    "abstraction_question": {
        "prompt": (
            "Las tres igualdades de abajo tienen la misma letra. ¿Qué tiene la primera que no "
            "tienen las otras dos?"
        ),
        "thumbnails": [
            r"x+4=10",
            r"x+4=4+x",
            r"2x+8=2(x+4)",
        ],
        "options": [
            {
                "id": "one_value",
                "text": (
                    "Solo la primera es cierta para un único valor; las otras dos, para "
                    "cualquiera"
                ),
                "correct": True,
            },
            {
                "id": "unknown",
                "text": "Solo la primera tiene una incógnita",
                "correct": False,
            },
            {
                "id": "check",
                "text": "Solo la primera se puede comprobar sustituyendo",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "En la cuerda madre, una cuerda del total marca 50. Debajo cuelgan tres: una "
            "marca 18, otra 14 y la tercera está deshilachada. ¿Cuánto marcaba la tercera?"
        ),
        "polya": {
            "comprender": "La cuerda del total vale lo que suman las tres colgantes: 18 + 14 + x = 50.",
            "planear": "Es una ecuación, no una identidad: buscar el único valor que la cumple.",
            "ejecutar": "18 + 14 = 32, y lo que le falta a 32 para llegar a 50 es 18.",
            "comprobar": "18 + 14 + 18 = 50 ✓, y con cualquier otro valor la suma no da 50.",
        },
        "prompt": "¿Cuánto marcaba la colgante deshilachada?",
        "answer": "18",
        "hints": {
            "n1": "Escribe la igualdad: la suma de las tres colgantes es el total.",
            "n2": "Las dos que se leen suman 32.",
            "n3": "50 − 32.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes si una igualdad pregunta algo.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya distingues la igualdad que pregunta de la que solo afirma.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo la diferencia entre "
            "ecuación e identidad antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"Si $x=5$, ¿cuánto vale $2x+7$?",
                "answer": "17",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Es cierta la igualdad $3x-2=10$ cuando $x=4$?",
                "options": [
                    {"id": "yes", "text": "Sí"},
                    {"id": "no", "text": "No"},
                    {"id": "solve", "text": "No se puede saber sin despejar la x"},
                ],
                "expected": "yes",
                "misconception_by_option": {
                    "no": "habito_error_de_calculo_no_de_metodo",
                    "solve": "cree_que_comprobar_exige_despejar",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Qué dice la igualdad $3(x-1)=3x-3$?",
                "options": [
                    {
                        "id": "always",
                        "text": r"Que los dos lados valen lo mismo para cualquier $x$",
                    },
                    {
                        "id": "one",
                        "text": r"Que hay un valor de $x$ escondido que hay que encontrar",
                    },
                    {"id": "zero", "text": r"Que $x$ vale 0"},
                ],
                "expected": "always",
                "misconception_by_option": {
                    "one": "toda_igualdad_con_letras_es_ecuacion",
                    "zero": "toda_igualdad_con_letras_es_ecuacion",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de bajar al depósito de maíz.",
            "consolidacion": (
                "Resuelto con ayuda: la prueba de sustituir en los dos miembros ya está, falta "
                "que salga sola."
            ),
            "sin_ayuda": "Registros en orden. Ya no buscas valores donde no falta ninguno.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Los dos miembros dan lo mismo.",
        "default": (
            "Sustituye el valor en los DOS miembros por separado y compara: si dan lo mismo, "
            "es solución. Si la igualdad se cumple con cualquier valor, es una identidad y no "
            "esconde ninguno."
        ),
        "fb_q01_e1_lin": (
            "3x − 2 = 10 solo se cumple con x = 4: con x = 0 da −2 = 10. Es una ecuación."
        ),
        "fb_q01_e1_square": (
            "x + x = x² se cumple con 0 y con 2, pero con x = 1 da 2 = 1. Que funcione con "
            "un valor no la vuelve identidad."
        ),
        "fb_q01_e1_double": (
            "2x = x + 2 se cumple con x = 2 y con ningún otro: con x = 0 da 0 = 2. Es una "
            "ecuación con una solución."
        ),
        "fb_q01_e3_ten": (
            "Con x = 10 el primer miembro da 39 y el segundo 29. Revisa la cuenta: no " "coinciden."
        ),
        "fb_q01_e3_four": (
            "Con x = 4 el primer miembro da 15, pero el segundo da 17. Hay que calcular los " "dos."
        ),
        "fb_q01_e3_two": (
            "Con x = 2 el primer miembro da 7 y el segundo 13. Calcula siempre los dos "
            "miembros antes de decidir."
        ),
        "fb_q01_e5_nothing": (
            "Cualquier valor da un número en el primer miembro: con x = 100 también. Ser "
            "solución es que los dos miembros den el MISMO número."
        ),
        "fb_q01_e5_solve": (
            "Para comprobar no hace falta despejar: sustituir es más rápido y más seguro. Lo "
            "que faltó fue calcular el segundo miembro."
        ),
        "fb_q01_e5_zero": (
            "Ningún miembro tiene que dar 0. Lo que se compara es un miembro con el otro: 11 "
            "y 11."
        ),
        "fb_q01_e6_trap": (
            "2(x + 3) = 2x + 6 tiene letra y no esconde nada: se cumple con cualquier valor. "
            "Ese es el error de la sala."
        ),
        "fb_q01_e6_zero": (
            "Llegar a 0 = 0 dice lo contrario: la igualdad es cierta siempre, para el 0 y "
            "para todos los demás."
        ),
        "fb_q01_e6_never": (
            "Algunas sí: x + 7 = 19 solo se cumple con 12. Las igualdades con letras pueden "
            "ser ecuaciones o identidades."
        ),
    },
    "closing": (
        "Ya distingues una igualdad que pregunta de una que solo afirma, y sabes comprobar "
        "una respuesta sin resolver nada. Lo que falta es encontrar el valor sin adivinarlo. "
        "Bajando por la ladera, en el depósito de maíz, se aprende a deshacer las cuentas "
        "paso a paso."
    ),
    "validation_status": "F5_Q01_11bloques",
}

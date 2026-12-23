"""I04 · La bodega de la canoa — con un máximo se redondea hacia abajo.

Cuarta y última sala del puerto de las canoas (islas del sudeste asiático).
Guía: Malaya. Vocabulario propio: bodega, carga máxima, saco de clavo, canasto de
nuez moscada, remero, agua dulce, estiba. Nada de poste ni marea (I01), tablas ni
clavijas (I02), arrecifes ni plomada (I03).

Error focal: redondear hacia arriba un máximo — la cuenta da x ≤ 12,8 sacos y se
suben 13 porque 12,8 «está más cerca de 13». En un problema no se redondea al más
cercano: se redondea hacia dentro de la solución. Con un máximo, hacia abajo; con un
mínimo, hacia arriba. Error espejo, también trabajado: redondear hacia abajo un mínimo.

Ítems de práctica derivados de Hipertexto U7 p199 (A2a, A2b) y U7 p201 (A1e, A1f,
A3a, A3b, A3f, A7, A8): traducir «como máximo», «al menos», «más de», y decidir
el entero que responde de verdad.

Las especias son ambientación: el clavo y la nuez moscada crecían en las Molucas y
se comerciaban por todo el archipiélago. No se dan fechas ni cifras históricas.
"""

NODE_ID = "ALG-N6-I04-PROBLEMAS-DE-CARGA"
CONCEPT_SLUG = "problemas_con_inecuaciones"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "problemas_con_inecuaciones",
    "misconception": "redondea_hacia_arriba_un_maximo",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "La bodega de la canoa · Problemas con inecuaciones",
    "house": "La bodega de la canoa",
    "guide": "Malaya",
    "finish_label": "Zarpar hacia China",
    "title": "Lo que cabe no se redondea: se cuenta hacia dentro",
    "intro": (
        "Ya sabes leer un tramo, despejarlo y encerrarlo entre dos bordes. Ahora la canoa "
        "está lista para zarpar y todo eso se junta en una sola pregunta: cuántos sacos "
        "suben. La cuenta casi nunca da un número entero, y lo que hagas con los decimales "
        "decide si la canoa navega o se hunde."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de abrir la bodega. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": (
                    "50 kg de arroz se reparten en bolsas de 8 kg. ¿Cuántas bolsas LLENAS salen?"
                ),
                "answer": "6",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"«Caben como máximo 20 personas.» Con $x$ las personas, ¿qué se escribe?",
                "options": [
                    {"id": "ok", "text": r"$x\le 20$", "latex": r"x\le 20"},
                    {"id": "flip", "text": r"$x\ge 20$", "latex": r"x\ge 20"},
                    {"id": "strict", "text": r"$x<20$", "latex": r"x<20"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "flip": "invierte_el_sentido_al_traducir_el_enunciado",
                    "strict": "excluye_el_limite_al_traducir",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    r"Si $x\le 7{,}5$ y $x$ tiene que ser un número entero, ¿cuál es el MAYOR "
                    "valor posible?"
                ),
                "options": [
                    {"id": "down", "text": r"$7$", "latex": r"7"},
                    {"id": "up", "text": r"$8$", "latex": r"8"},
                    {"id": "dec", "text": r"$7{,}5$", "latex": r"7{,}5"},
                ],
                "expected": "down",
                "misconception_by_option": {
                    "up": "redondea_hacia_arriba_un_maximo",
                    "dec": "deja_el_resultado_decimal_en_un_conteo",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/13-alg-n6-islas/i04-bodega-katia.webp",
        "eyebrow": "KatIA · En la bodega de la canoa",
        "title": "El saco número trece",
        "body": (
            "La canoa de carga tiene una bodega bajo la cubierta y su carga máxima pintada en "
            "el costado: 500 kg. Viene de las Molucas, las islas donde crecen el clavo y la "
            "nuez moscada, y lleva sacos de clavo de 25 kg.\n\n"
            "Malaya le pasa a KatIA la cuenta de estiba del aprendiz:\n\n"
            "«Los remeros pesan 180 kg entre todos. Le pedí que calculara cuántos sacos "
            "podían subir. Escribió 180 + 25x ≤ 500 y le dio x ≤ 12,8.»\n\n"
            "«Como 12,8 está más cerca de 13 que de 12, subió 13 sacos. La canoa quedó con "
            "505 kg y el agua empezó a entrar por la borda antes de salir del puerto.»"
        ),
        "question": (
            "Si la cuenta da x ≤ 12,8 y los sacos solo se suben enteros, ¿cuántos caben de "
            "verdad?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "doce", "text": "12: el 13 ya no cabe, aunque 12,8 esté cerca de 13"},
                {"id": "trece", "text": "13: 12,8 se redondea a 13"},
                {"id": "decimal", "text": "12,8: es lo que dio la cuenta"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a saber hacia dónde se redondea en cada "
                "tipo de aviso, y cómo comprobarlo con dos cuentas cortas."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Dos maneras de pasar de 12,8 a un número de sacos",
        "body": (
            "La cuenta está bien hecha: x ≤ 12,8. Lo que falta es decidir qué número entero "
            "responde a la pregunta. Prueba las dos opciones en la carga de verdad."
        ),
        "cases": [
            {
                "label": "Redondear al más cercano",
                "context": r"$x\le 12{,}8\ \rightarrow\ 13$",
                "fraction": r"180+25\cdot 13",
                "division": r"505>500\ \text{se pasa}",
                "note": (
                    "13 no cumple la desigualdad: 13 ≤ 12,8 es falso. El redondeo de clase "
                    "sacó el número de dentro del tramo."
                ),
            },
            {
                "label": "Quedarse dentro del tramo",
                "context": r"$x\le 12{,}8\ \rightarrow\ 12$",
                "fraction": r"180+25\cdot 12",
                "division": r"480\le 500\ \checkmark",
                "note": (
                    "12 cumple la desigualdad y es el mayor entero que lo hace. Sobran 20 kg, "
                    "pero un saco más no cabe."
                ),
            },
        ],
        "resolution": (
            "En un problema no se redondea al más cercano: se busca el entero que queda DENTRO "
            "de la solución. Si la desigualdad pone un máximo (≤ o <), se redondea hacia abajo. "
            "Si pone un mínimo (≥ o >), hacia arriba. Y la prueba no es la cercanía: es "
            "sustituir el entero elegido y el siguiente en el enunciado."
        ),
    },
    "definition_title": "Problemas con inecuaciones",
    "definition_katex": (
        r"\text{como máximo }b\ \to\ x\le b \qquad \text{al menos }b\ \to\ x\ge b \qquad "
        r"\text{más de }b\ \to\ x>b \qquad \text{menos de }b\ \to\ x<b"
    ),
    "definition": (
        "Resolver un PROBLEMA con inecuaciones tiene tres pasos: TRADUCIR el enunciado al "
        "símbolo que corresponde, RESOLVER la inecuación y RESPONDER con lo que pide la "
        "pregunta. Si la respuesta tiene que ser un número entero (sacos, personas, viajes), "
        "se toma el entero que queda dentro del tramo: hacia abajo con un máximo, hacia "
        "arriba con un mínimo."
    ),
    "definition_symbols": [
        {
            "symbol": r"x\le b",
            "reads": "equis menor o igual que b",
            "means": "«como máximo», «no más de», «no supera»",
        },
        {
            "symbol": r"x\ge b",
            "reads": "equis mayor o igual que b",
            "means": "«al menos», «por lo menos», «como mínimo», «no baja de»",
        },
        {
            "symbol": r"x>b",
            "reads": "equis mayor que b",
            "means": "«más de», «supera»: el b no cuenta",
        },
        {
            "symbol": r"x<b",
            "reads": "equis menor que b",
            "means": "«menos de», «no alcanza»: el b no cuenta",
        },
        {
            "symbol": r"x\le 12{,}8\ \Rightarrow\ x\le 12",
            "reads": "si equis es entero y no pasa de doce coma ocho, no pasa de doce",
            "means": "con un máximo, el entero que responde se busca hacia abajo",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Un máximo",
            "title": "Los sacos de clavo, bien contados",
            "statement": (
                "Carga máxima 500 kg, ya van 180 kg de personas, y cada saco de clavo pesa "
                "25 kg. ¿Cuántos sacos pueden subir?"
            ),
            "latex": r"180+25x\le 500",
            "image_slot": False,
            "steps": [
                "Traduzco: «carga máxima» es ≤. Con x sacos: 180 + 25x ≤ 500.",
                "Resuelvo: 25x ≤ 320, y al dividir entre 25, x ≤ 12,8.",
                "Respondo: los sacos son enteros, y el mayor entero que cumple x ≤ 12,8 es 12.",
                "Compruebo el elegido: 180 + 300 = 480, y 480 ≤ 500. ✓",
                "Compruebo el siguiente: 180 + 325 = 505, y 505 ≤ 500 es falso. Por eso 13 no.",
            ],
            "solution": r"Suben como máximo $12$ sacos.",
            "self_explanation": {
                "step_index": 2,
                "prompt": (
                    "12,8 está más cerca de 13 que de 12. ¿Por qué aquí la respuesta es 12?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Un mínimo",
            "title": "Los canastos que dan estabilidad",
            "statement": (
                "Malaya prefiere que la bodega lleve al menos 150 kg para que la canoa no "
                "cabecee con el oleaje. Ya hay 40 kg de agua dulce y se completa con canastos "
                "de nuez moscada de 15 kg. ¿Cuántos canastos, como mínimo?"
            ),
            "latex": r"40+15x\ge 150",
            "image_slot": False,
            "steps": [
                "Traduzco: «al menos» es ≥. Con x canastos: 40 + 15x ≥ 150.",
                "Resuelvo: 15x ≥ 110, así que x ≥ 7,33…",
                "Respondo: el menor entero que cumple x ≥ 7,33… es 8. Aquí se redondea hacia ARRIBA.",
                "Compruebo el elegido: 40 + 120 = 160, y 160 ≥ 150. ✓",
                "Compruebo el anterior: 40 + 105 = 145, y 145 ≥ 150 es falso. Por eso 7 no.",
            ],
            "solution": r"Como mínimo $8$ canastos.",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que redondeó como en clase",
            "statement": "Vuelve la cuenta de la apertura. El aprendiz respondió así:",
            "latex": r"180+25x\le 500",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/13-alg-n6-islas/i04-trampa-saco.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"x\le 12{,}8\ \Rightarrow\ 13\ \text{sacos}",
            "error_note": (
                "La desigualdad está bien resuelta. El error está en el último paso: redondeó "
                "al más cercano y sacó la respuesta fuera del tramo."
            ),
            "correct_version": {
                "wrong_latex": r"x\le 12{,}8\ \Rightarrow\ 13",
                "right_latex": r"x\le 12{,}8\ \Rightarrow\ 12",
                "rows": [
                    {
                        "wrong": "12,8 está más cerca de 13, así que son 13",
                        "right": "Manda el sentido, no la cercanía: $13\\le 12{,}8$ es falso",
                    },
                    {
                        "wrong": "Redondear es siempre al entero más cercano",
                        "right": "Con un máximo se redondea hacia abajo; con un mínimo, hacia arriba",
                    },
                ],
            },
            "explain_prompt": (
                "Calcula el peso total con 13 sacos y con 12, y explica por qué la cuenta del "
                "aprendiz estaba bien y su respuesta no."
            ),
            "steps": [
                "Con 13 sacos: 180 + 325 = 505 kg, que pasa de 500. No cabe.",
                "Con 12 sacos: 180 + 300 = 480 kg, que no pasa de 500. Cabe.",
                "El 12,8 era correcto: lo que falló fue convertirlo en un número de sacos.",
                "Regla para no volver a caer: después de redondear, PRUEBA el entero elegido y el siguiente en el enunciado.",
            ],
            "solution": (
                "Suben 12 sacos. Sobran 20 kg de capacidad, y eso no alcanza para otro saco de 25."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La cuenta de estiba va empezada; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": (
                    r"Una canoa pequeña lleva como máximo 300 kg. Van 2 remeros de 70 kg y se "
                    r"suben sacos de 20 kg. ¿Cuántos sacos, como máximo?"
                ),
                "given_steps": [r"140+20x\le 300", r"20x\le 160"],
                "blanks": [{"id": "P1-b1", "label": r"x\le", "answer": "8"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": (
                    r"La bodega debe llevar al menos 100 kg. Ya hay 30 kg y se completa con "
                    r"canastos de 12 kg. ¿Cuántos canastos, como mínimo?"
                ),
                "given_steps": [r"30+12x\ge 100"],
                "blanks": [
                    {"id": "P2-b1", "label": r"12x\ge", "answer": "70"},
                    {"id": "P2-b2", "label": r"\text{canastos como mínimo}=", "answer": "6"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: «el triple de un número, disminuido en 8, es menor "
                    r"que 25». ¿Cuál es el MAYOR entero que cumple? Traduce, resuelve y decide."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"\text{mayor entero}=", "answer": "10"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de decidir cuántos sacos suben",
        "intro": (
            r"$180+25x\le 500$. Las dos llegan a 12 sacos; una de ellas te avisa si "
            "redondeaste hacia el lado equivocado."
        ),
        "methods": [
            {
                "label": "Método 1 · Resolver y redondear según el sentido",
                "steps": [
                    r"25x\le 320",
                    r"x\le 12{,}8",
                    r"\le\ \Rightarrow\ \text{hacia abajo}\ \Rightarrow\ 12",
                ],
                "note": "Rápido, pero depende de acordarse de hacia dónde va cada sentido.",
            },
            {
                "label": "Método 2 · Probar los dos enteros vecinos",
                "steps": [
                    r"x=12\qquad 180+300=480\le 500\ \checkmark",
                    r"x=13\qquad 180+325=505>500\ \times",
                    r"\text{el último que cabe}=12",
                ],
                "note": "No hay que acordarse de ninguna regla: el enunciado decide.",
            },
        ],
        "question": "¿Cuál detecta un redondeo hacia el lado equivocado?",
        "insight": (
            "El segundo. Resolver dice dónde está el borde; probar los dos enteros vecinos dice "
            "de qué lado del borde está la respuesta. Esa es la comprobación de esta sala: "
            "el entero que elegiste tiene que cumplir el enunciado, y su vecino del otro lado, "
            "no. Si los dos cumplen o ninguno cumple, el redondeo está mal."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                r"«La carga máxima de la canoa es de 400 kg.» Con $c$ la carga, ¿qué "
                "desigualdad es?"
            ),
            "options": [
                {"id": "ok", "text": r"$c\le 400$", "latex": r"c\le 400"},
                {"id": "flip", "text": r"$c\ge 400$", "latex": r"c\ge 400"},
                {"id": "strict", "text": r"$c<400$", "latex": r"c<400"},
                {"id": "eq", "text": r"$c=400$", "latex": r"c=400"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "flip": "fb_i04_e1_flip",
                "strict": "fb_i04_e1_strict",
                "eq": "fb_i04_e1_eq",
            },
            "misconception_by_option": {
                "flip": "invierte_el_sentido_al_traducir_el_enunciado",
                "strict": "excluye_el_limite_al_traducir",
                "eq": "traduce_una_desigualdad_como_igualdad",
            },
            "hints": {
                "n1": "¿La canoa puede llevar 300 kg? ¿Y 400 exactos? ¿Y 401?",
                "n2": "Sí, sí y no.",
                "n3": "Menor o igual que 400.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                "La canoa carga como máximo 360 kg. Ya van 110 kg de remeros y se suben sacos de "
                "clavo de 30 kg. ¿Cuántos sacos pueden subir, como máximo?"
            ),
            "expr": r"110+30x\le 360",
            "answer": "8",
            "hints": {
                "n1": "Plantea 110 + 30x ≤ 360 y despeja.",
                "n2": "30x ≤ 250, así que x ≤ 8,33…",
                "n3": "Es un máximo: el entero se busca hacia abajo.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                "Para que el viaje compense, Malaya quiere vender por lo menos 200 kg de nuez "
                "moscada. Ya vendió 45 kg y le quedan canastos de 12 kg. ¿Cuántos canastos más "
                "tiene que vender, como mínimo?"
            ),
            "expr": r"45+12x\ge 200",
            "answer": "13",
            "hints": {
                "n1": "Plantea 45 + 12x ≥ 200 y despeja.",
                "n2": "12x ≥ 155, así que x ≥ 12,9…",
                "n3": "Es un mínimo: el entero se busca hacia arriba. Prueba 12 y 13.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                "¿Cuál es el MENOR número entero que, disminuido en 8, es menor que su triple?"
            ),
            "options": [
                {"id": "ok", "text": r"$-3$", "latex": r"-3"},
                {"id": "edge", "text": r"$-4$", "latex": r"-4"},
                {"id": "none", "text": "No hay un menor: se puede bajar sin fin"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "edge": "fb_i04_e4_edge",
                "none": "fb_i04_e4_none",
            },
            "misconception_by_option": {
                "edge": "lee_intervalo_abierto_como_cerrado",
                "none": "no_invierte_el_sentido_al_multiplicar_por_negativo",
            },
            "hints": {
                "n1": "Plantea x − 8 < 3x.",
                "n2": "Resta x a los dos lados: −8 < 2x, así que x > −4.",
                "n3": "El −4 no cuenta. ¿Qué entero viene justo después?",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                "La bodega debe llevar al menos 150 kg. Hay 40 kg y se completa con canastos de "
                "15 kg. El aprendiz obtiene x ≥ 7,33… y sube 7 canastos. ¿Qué falló?"
            ),
            "options": [
                {"id": "ok", "text": "Con un mínimo se redondea hacia arriba: eran 8 canastos"},
                {"id": "fine", "text": "Nada: 7,33… se redondea a 7"},
                {"id": "dec", "text": "Tenía que subir 7,33… canastos exactos"},
                {"id": "sense", "text": "La desigualdad era ≤, no ≥"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "fine": "fb_i04_e5_fine",
                "dec": "fb_i04_e5_dec",
                "sense": "fb_i04_e5_sense",
            },
            "misconception_by_option": {
                "fine": "redondea_hacia_abajo_un_minimo",
                "dec": "deja_el_resultado_decimal_en_un_conteo",
                "sense": "invierte_el_sentido_al_traducir_el_enunciado",
            },
            "hints": {
                "n1": "Calcula la carga con 7 canastos.",
                "n2": "40 + 105 = 145 kg. ¿Llega a 150?",
                "n3": "No llega. Prueba con 8.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Si la cuenta da x ≤ 12,8 sacos, caben 13, porque 12,8 está "
                "más cerca de 13 que de 12.»"
            ),
            "options": [
                {"id": "false", "text": "Falsa: 13 no cumple x ≤ 12,8; caben 12"},
                {"id": "true", "text": "Verdadera: se redondea al entero más cercano"},
                {"id": "true_light", "text": "Verdadera: el decimal pasa de 5, así que se sube"},
                {"id": "false_dec", "text": "Falsa: caben 12,8 sacos exactos"},
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_i04_e6_trap",
                "true_light": "fb_i04_e6_trap",
                "false_dec": "fb_i04_e6_dec",
            },
            "misconception_by_option": {
                "true": "redondea_hacia_arriba_un_maximo",
                "true_light": "redondea_hacia_arriba_un_maximo",
                "false_dec": "deja_el_resultado_decimal_en_un_conteo",
            },
            "hints": {
                "n1": "Sustituye x = 13 en x ≤ 12,8.",
                "n2": "13 ≤ 12,8 es falso: el 13 está fuera del tramo.",
                "n3": "El mayor entero dentro del tramo es 12.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "En cuatro cuentas de la bodega salió 6,4. ¿En cuáles la respuesta entera es 7? "
                "Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": "Hacen falta al menos 6,4 canastos"},
                {"id": "ok2", "text": "Se necesitan más de 6,4 viajes"},
                {"id": "no1", "text": "Caben como máximo 6,4 sacos"},
                {"id": "no2", "text": "Deben ir menos de 6,4 remeros"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "redondea_hacia_arriba_un_maximo",
                "no2": "redondea_hacia_arriba_un_maximo",
            },
            "hints": {
                "n1": "Escribe cada frase con su símbolo: ≥, >, ≤ o <.",
                "n2": "Con un mínimo el entero se busca hacia arriba; con un máximo, hacia abajo.",
                "n3": "Solo en las que piden al menos o más de: dos de las cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Se redondea hacia arriba?",
        "title": "Cada cuenta de estiba, con su entero",
        "intro": (
            "En todas las filas la cuenta está bien resuelta. Lo que cambia es hacia dónde hay "
            "que ir para que el entero quede dentro de la solución."
        ),
        "rows": [
            {
                "name": "Como máximo",
                "symbol": r"12",
                "latex": r"x\le 12{,}8",
                "closed": "no",
                "note": "Hacia abajo: 13 ya se pasa de la carga.",
            },
            {
                "name": "Al menos",
                "symbol": r"8",
                "latex": r"x\ge 7{,}33\ldots",
                "closed": "yes",
                "note": "Hacia arriba: con 7 canastos la bodega no llega a 150 kg.",
            },
            {
                "name": "Más de",
                "symbol": r"7",
                "latex": r"x>6{,}4",
                "closed": "yes",
                "note": "Hacia arriba: el menor entero por encima de 6,4.",
            },
            {
                "name": "Menos de, con borde entero",
                "symbol": r"10",
                "latex": r"x<11",
                "closed": "no",
                "note": "Ni siquiera hay decimales: el 11 queda fuera, y el mayor que cumple es 10.",
            },
            {
                "name": "Un máximo que ya es entero",
                "symbol": r"8",
                "latex": r"x\le 8",
                "closed": "partial",
                "note": (
                    "No hay nada que redondear: 8 cabe justo, porque el borde cuenta. El "
                    "redondeo solo aparece cuando la cuenta no es exacta."
                ),
            },
            {
                "name": "Lo que no se cuenta",
                "symbol": r"4{,}4",
                "latex": r"2L<9\ \Rightarrow\ L<4{,}5",
                "closed": "partial",
                "note": (
                    "Si L es el largo del piso de la bodega, 4,4 m también sirve. Solo se busca "
                    "un entero cuando lo que se cuenta son cosas enteras."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **el entero que responde tiene que quedar dentro de la "
            "solución.** Con un máximo, hacia abajo; con un mínimo, hacia arriba. Y se comprueba "
            "probando el elegido y su vecino."
        ),
    },
    "abstraction_question": {
        "prompt": "¿Qué decide hacia dónde se redondea en cada una de estas cuentas?",
        "thumbnails": [
            r"x\le 12{,}8\ \Rightarrow\ 12",
            r"x\ge 7{,}33\ldots\ \Rightarrow\ 8",
            r"x>6{,}4\ \Rightarrow\ 7",
        ],
        "options": [
            {
                "id": "sentido",
                "text": "El sentido de la desigualdad: el entero tiene que quedar dentro del tramo",
                "correct": True,
            },
            {
                "id": "cifra",
                "text": "La cifra decimal: de 5 en adelante se sube, y si no, se baja",
                "correct": False,
            },
            {
                "id": "tamano",
                "text": "Si el número es grande o pequeño",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "La canoa grande admite como máximo 620 kg. Van 3 remeros de 65 kg y un cántaro de "
            "agua dulce de 20 kg. Los sacos de nuez moscada pesan 35 kg. ¿Cuántos sacos pueden "
            "subir, como máximo?"
        ),
        "polya": {
            "comprender": "Hay que traducir la carga máxima a una inecuación y responder con un número entero de sacos.",
            "planear": "Sumar lo que ya va a bordo, plantear 215 + 35x ≤ 620 y redondear hacia abajo.",
            "ejecutar": "195 + 20 = 215. 35x ≤ 405, así que x ≤ 11,57… El mayor entero que cumple es 11.",
            "comprobar": "Con 11 sacos: 215 + 385 = 600 ≤ 620 ✓. Con 12: 215 + 420 = 635 > 620 ✗. Son 11.",
        },
        "prompt": "¿Cuántos sacos como máximo?",
        "answer": "11",
        "hints": {
            "n1": "Primero suma lo que ya va a bordo: 3 · 65 + 20.",
            "n2": "Son 215 kg. Plantea 215 + 35x ≤ 620.",
            "n3": "x ≤ 11,57…, y con un máximo se redondea hacia abajo.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes contar hacia dentro.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya eliges el entero por el sentido, no por la cercanía.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo el redondeo en los "
            "problemas antes de zarpar."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": (
                    "45 kg de arroz se reparten en bolsas de 7 kg. ¿Cuántas bolsas LLENAS salen?"
                ),
                "answer": "6",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"«Van por lo menos 15 pasajeros.» Con $x$ los pasajeros, ¿qué se escribe?",
                "options": [
                    {"id": "ok", "text": r"$x\ge 15$", "latex": r"x\ge 15"},
                    {"id": "flip", "text": r"$x\le 15$", "latex": r"x\le 15"},
                    {"id": "strict", "text": r"$x>15$", "latex": r"x>15"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "flip": "invierte_el_sentido_al_traducir_el_enunciado",
                    "strict": "excluye_el_limite_al_traducir",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    r"Si $x\le 9{,}6$ y $x$ tiene que ser un número entero, ¿cuál es el MAYOR "
                    "valor posible?"
                ),
                "options": [
                    {"id": "down", "text": r"$9$", "latex": r"9"},
                    {"id": "up", "text": r"$10$", "latex": r"10"},
                    {"id": "dec", "text": r"$9{,}6$", "latex": r"9{,}6"},
                ],
                "expected": "down",
                "misconception_by_option": {
                    "up": "redondea_hacia_arriba_un_maximo",
                    "dec": "deja_el_resultado_decimal_en_un_conteo",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de zarpar hacia China.",
            "consolidacion": "Resuelto con ayuda: el redondeo hacia dentro ya está, falta que salga solo.",
            "sin_ayuda": "Bodega estibada. Ningún saco de más y ninguno de menos.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. El entero quedó dentro de la solución.",
        "default": (
            "Prueba el entero que elegiste y su vecino en el enunciado: el tuyo tiene que "
            "cumplirlo y el vecino del otro lado no. Si no pasa eso, revisa hacia dónde "
            "redondeaste."
        ),
        "fb_i04_e1_flip": ("«Máximo» pone un techo: la carga puede ser 400 o menos, no 400 o más."),
        "fb_i04_e1_strict": (
            "Con 400 kg exactos la canoa está en su máximo, no por encima. El 400 cuenta: va ≤."
        ),
        "fb_i04_e1_eq": (
            "La canoa no tiene que llevar 400 kg exactos: puede llevar menos. Es una "
            "desigualdad, no una igualdad."
        ),
        "fb_i04_e4_edge": (
            "Con x = −4: −4 − 8 = −12 y 3 · (−4) = −12. −12 < −12 es falso, así que el −4 no "
            "cumple. El borde no cuenta."
        ),
        "fb_i04_e4_none": (
            "Eso pasaría si fuera x < −4. Pero de −8 < 2x sale x > −4: el tramo va hacia "
            "arriba y empieza después de −4."
        ),
        "fb_i04_e5_fine": (
            "Con 7 canastos hay 40 + 105 = 145 kg, menos de 150. Con un mínimo, el entero se "
            "busca hacia arriba: 8."
        ),
        "fb_i04_e5_dec": (
            "Los canastos se suben enteros. Hay que elegir un entero, y tiene que cumplir el "
            "mínimo."
        ),
        "fb_i04_e5_sense": (
            "«Al menos 150» sí es ≥: la bodega puede llevar 150 o más. Lo que falló fue el "
            "redondeo."
        ),
        "fb_i04_e6_trap": (
            "13 ≤ 12,8 es falso: el 13 está fuera del tramo y la canoa se pasaría a 505 kg. "
            "Ese es el error de la sala: con un máximo se redondea hacia abajo."
        ),
        "fb_i04_e6_dec": (
            "Bien que no son 13, pero no se suben 12,8 sacos: se suben enteros. Son 12."
        ),
    },
    "closing": (
        "Con esto la canoa zarpa bien estibada. Sabes leer un tramo en el poste, despejarlo "
        "sin perder el sentido, encerrarlo entre dos arrecifes y convertirlo en sacos que "
        "caben de verdad. KatIA sigue el viaje hacia China. En el pabellón de las varillas ya "
        "no se pregunta qué valores caben: se pregunta cómo cambia una cantidad cuando cambia "
        "otra."
    ),
    "validation_status": "F6_I04_11bloques",
}

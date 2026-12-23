"""I02 · El astillero — despejar como en una ecuación, con una regla más.

Segunda sala del puerto de las canoas (islas del sudeste asiático).
Guía: Malaya. Vocabulario propio: astillero, tronco, tabla, clavija de madera,
casco, carpintero, reserva. Nada de poste ni marea (I01), arrecifes ni plomada
(I03), sacos ni bodega (I04).

Error focal: no invertir el sentido al multiplicar o dividir los dos lados por un
número negativo. El número del extremo sale bien y el sentido sale al revés, así que
la respuesta parece correcta y es justo lo contrario. Error espejo, también trabajado
aquí: invertir el sentido por ver un negativo en cualquier parte.

Ítems de práctica derivados de Hipertexto U7 p199 (A1a, A4a, A4b, A5c, A5e, A5f)
y U7 p203 (A20b, A20e). Retoma el despeje del puente colgante de Perú: lo que se hace
a un lado se hace al otro.
"""

NODE_ID = "ALG-N6-I02-INECUACIONES-LINEALES"
CONCEPT_SLUG = "inecuaciones_lineales"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "inecuaciones_lineales",
    "misconception": "no_invierte_el_sentido_al_multiplicar_por_negativo",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El astillero · Inecuaciones lineales",
    "house": "El astillero",
    "guide": "Malaya",
    "finish_label": "Pasar al paso entre arrecifes",
    "title": "Todo lo que sabías de despejar sirve, menos una cosa",
    "intro": (
        "En el puente colgante juntabas la incógnita en un lado y despejabas aplicando lo "
        "mismo a los dos lados hasta dejarla sola. Aquí se despeja igual. La diferencia es "
        "que el resultado no es un número sino un tramo, y hay una operación que, sin "
        "avisar, le da la vuelta."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de entrar al astillero. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"Resuelve $3x+5=20$. ¿Cuánto vale $x$?",
                "answer": "5",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"Es cierto que $2<5$. ¿Qué queda si multiplicas los dos lados por $-1$?",
                "options": [
                    {"id": "flip", "text": r"$-2>-5$", "latex": r"-2>-5"},
                    {"id": "keep", "text": r"$-2<-5$", "latex": r"-2<-5"},
                    {"id": "cant", "text": "No se puede multiplicar una desigualdad"},
                ],
                "expected": "flip",
                "misconception_by_option": {
                    "keep": "no_invierte_el_sentido_al_multiplicar_por_negativo",
                    "cant": "cree_que_una_desigualdad_no_se_opera",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"Si $x=4$, ¿se cumple $10-2x>3$?",
                "options": [
                    {"id": "no", "text": r"No: queda $2>3$, que es falso"},
                    {"id": "yes", "text": "Sí: 10 es mayor que 3"},
                    {"id": "neg", "text": r"Sí: queda $18>3$"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "habito_valida_sin_verificar",
                    "neg": "habito_error_de_calculo_no_de_metodo",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/13-alg-n6-islas/i02-astillero-katia.webp",
        "eyebrow": "KatIA · En el astillero",
        "title": "Las clavijas que no alcanzaron",
        "body": (
            "En el astillero los cascos se arman con tablas unidas por clavijas de madera. Las "
            "clavijas se tallan a mano, una por una, y Malaya lleva la cuenta en una tabla "
            "colgada junto a la puerta.\n\n"
            "«Había 60 clavijas. Cada casco gasta 8, y siempre quiero que queden al menos 12 de "
            "reserva para reparaciones. Le pedí al aprendiz que calculara cuántos cascos podía "
            "armar.»\n\n"
            "«Planteó bien: 60 − 8x ≥ 12. Restó 60 y le quedó −8x ≥ −48. Dividió entre −8 y "
            "escribió x ≥ 6. "
            "Entonces armó 7 cascos, porque 7 es mayor que 6, y la reserva quedó en 4 clavijas.»"
        ),
        "question": (
            "Si el 6 de la cuenta del aprendiz es correcto, ¿por qué con 7 cascos la reserva "
            "quedó por debajo de 12?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "sentido", "text": "Porque el 6 está bien, pero el sentido quedó al revés"},
                {"id": "numero", "text": "Porque la cuenta debía dar otro número, no 6"},
                {"id": "plantear", "text": "Porque planteó mal la desigualdad desde el principio"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a saber exactamente en qué paso se dio la "
                "vuelta, y una manera de despejar en la que nunca tendrás que acordarte."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Una desigualdad cierta, operada de varias maneras",
        "body": (
            "Parte de algo que sabes que es verdad, 4 < 10, y hazle a los dos lados lo mismo. "
            "Después mira si sigue siendo verdad."
        ),
        "cases": [
            {
                "label": "Sumar, restar o multiplicar por positivo",
                "context": r"$4<10$",
                "fraction": r"4+3<10+3\qquad 4\cdot 2<10\cdot 2",
                "division": r"7<13\quad 8<20\ \checkmark",
                "note": (
                    "Todo se mueve igual y el orden se conserva. Hasta aquí, despejar una "
                    "desigualdad es igual que despejar una ecuación."
                ),
            },
            {
                "label": "Multiplicar por negativo",
                "context": r"$4<10$",
                "fraction": r"4\cdot(-2)\ \ ?\ \ 10\cdot(-2)",
                "division": r"-8>-20",
                "note": (
                    "−8 está más arriba que −20 en la recta. El que era menor pasó a ser "
                    "mayor: multiplicar por un negativo, además de estirar, refleja la recta "
                    "alrededor del cero, y el reflejo invierte el orden."
                ),
            },
        ],
        "resolution": (
            "Una inecuación se despeja como una ecuación: lo que se hace a un lado se hace al "
            "otro. Sumar o restar cualquier número conserva el sentido. Multiplicar o dividir "
            "por un positivo también. Pero multiplicar o dividir por un NEGATIVO lo invierte: "
            "< pasa a >, ≤ pasa a ≥. Y fíjate en lo que dice la regla: no importa que haya "
            "negativos en la desigualdad, importa que el número por el que multiplicas o "
            "divides sea negativo."
        ),
    },
    "definition_title": "Inecuaciones lineales",
    "definition_katex": (
        r"a<b\Rightarrow a+c<b+c \qquad a<b,\ c>0\Rightarrow ac<bc \qquad "
        r"a<b,\ c<0\Rightarrow ac>bc"
    ),
    "definition": (
        "Una INECUACIÓN LINEAL es una desigualdad con una incógnita de grado uno, como "
        "3x − 7 > 11. Resolverla es hallar TODOS los valores que la cumplen. Se despeja con "
        "las mismas operaciones que una ecuación, con una sola excepción: al multiplicar o "
        "dividir los dos lados por un número negativo, el sentido de la desigualdad se "
        "invierte."
    ),
    "definition_symbols": [
        {
            "symbol": r"a+c<b+c",
            "reads": "a más c, menor que b más c",
            "means": "sumar o restar lo mismo a los dos lados conserva el sentido",
        },
        {
            "symbol": r"ac<bc,\ c>0",
            "reads": "a por c menor que b por c, con c positivo",
            "means": "multiplicar o dividir por un positivo conserva el sentido",
        },
        {
            "symbol": r"ac>bc,\ c<0",
            "reads": "a por c mayor que b por c, con c negativo",
            "means": "multiplicar o dividir por un negativo invierte el sentido",
        },
        {
            "symbol": r"-x>3\iff x<-3",
            "reads": "menos equis mayor que tres equivale a equis menor que menos tres",
            "means": "el caso más corto: multiplicar por −1 cambia los signos y el sentido",
        },
        {
            "symbol": r"6\ge x\iff x\le 6",
            "reads": "seis mayor o igual que equis equivale a equis menor o igual que seis",
            "means": "la misma frase leída desde el otro lado; no es una operación",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Un despeje sin sorpresas",
            "title": "Tablas buenas de cada tronco",
            "statement": (
                "Cada tronco da 3 tablas. De todo el lote se rajan 7 tablas al secarse, y el "
                "carpintero necesita más de 11 buenas. Con $x$ troncos: $3x-7>11$."
            ),
            "latex": r"3x-7>11",
            "image_slot": False,
            "steps": [
                "Sumo 7 a los dos lados: 3x > 18. Sumar conserva el sentido.",
                "Divido los dos lados entre 3, que es positivo: x > 6. El sentido se conserva.",
                "Compruebo un valor de dentro: con x = 7, 21 − 7 = 14 y 14 > 11. ✓",
                "Compruebo el borde: con x = 6, 18 − 7 = 11 y 11 > 11 es falso. El 6 no cuenta.",
                "La solución es x > 6, el intervalo (6, +∞). Como los troncos se cuentan "
                "enteros, hacen falta al menos 7.",
            ],
            "solution": r"$x>6$, es decir, $x\in(6,\,+\infty)$",
        },
        {
            "eyebrow": "Ejemplo 2 · El despeje que da la vuelta",
            "title": "La reserva de clavijas, bien hecha",
            "statement": (
                "Vuelve la cuenta de la apertura: 60 clavijas, 8 por casco y al menos 12 de "
                "reserva."
            ),
            "latex": r"60-8x\ge 12",
            "image_slot": False,
            "steps": [
                "Resto 60 a los dos lados: −8x ≥ −48. Restar conserva el sentido.",
                "Divido los dos lados entre −8. Es negativo, así que el sentido se invierte: x ≤ 6.",
                "Compruebo un valor de dentro: con x = 5, 60 − 40 = 20 y 20 ≥ 12. ✓",
                "Compruebo uno de fuera: con x = 7, 60 − 56 = 4 y 4 ≥ 12 es falso. ✓",
                "La solución es x ≤ 6: como mucho 6 cascos.",
            ],
            "solution": r"$x\le 6$, es decir, $x\in(-\infty,\,6]$",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "En el paso 1 también aparecen negativos y el sentido no cambió. ¿Qué tiene "
                    "de distinto el paso 2?"
                ),
            },
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que dividió entre −8 como si fuera 8",
            "statement": (
                "Esta es la cuenta que dejó el aprendiz en la tabla de la puerta. El número del "
                "borde está bien:"
            ),
            "latex": r"60-8x\ge 12",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/13-alg-n6-islas/i02-trampa-tablero.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"-8x\ge -48\ \Rightarrow\ x\ge 6",
            "error_note": (
                "Dividió los dos lados entre −8 y dejó el ≥ como estaba. El 6 es correcto; el "
                "sentido, no."
            ),
            "correct_version": {
                "wrong_latex": r"-8x\ge -48\ \Rightarrow\ x\ge 6",
                "right_latex": r"-8x\ge -48\ \Rightarrow\ x\le 6",
                "rows": [
                    {
                        "wrong": "Dividir entre $-8$ es como dividir entre 8",
                        "right": "Dividir entre un negativo invierte el sentido",
                    },
                    {
                        "wrong": "Si el número del borde sale bien, la solución está bien",
                        "right": "El borde puede estar bien y el tramo apuntar al lado contrario",
                    },
                ],
            },
            "explain_prompt": (
                "Prueba x = 7 en 60 − 8x ≥ 12 y explica por qué el aprendiz se equivocó aunque "
                "su 6 sea correcto."
            ),
            "steps": [
                "Con x = 7: 60 − 56 = 4, y 4 ≥ 12 es falso. El 7 no sirve, aunque x ≥ 6 lo daba por bueno.",
                "Con x = 5: 60 − 40 = 20, y 20 ≥ 12 es cierto. El 5 sí sirve, aunque x ≥ 6 lo dejaba fuera.",
                "La solución del aprendiz tenía el borde bien y todo lo demás al revés.",
                "Regla para no volver a caer: cuando divides entre un negativo, el sentido se da la vuelta. Y después, PRUEBA un valor de tu tramo.",
            ],
            "solution": (
                "x ≤ 6. Con 6 cascos quedan 12 clavijas exactas de reserva; con 7, no alcanza."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La cuenta va empezada en la tabla; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Resuelve $5x+4\le 29$.",
                "given_steps": [r"5x\le 25"],
                "blanks": [{"id": "P1-b1", "label": r"x\le", "answer": "5"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Resuelve $-3x+2<14$.",
                "given_steps": [r"-3x<12"],
                "blanks": [
                    {"id": "P2-b1", "label": r"\text{se divide entre}", "answer": "-3"},
                    {"id": "P2-b2", "label": r"x>", "answer": "-4"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $2(x-3)-5x\ge 9$. Quita el paréntesis, agrupa y "
                    "decide si en algún paso cambia el sentido. ¿Cuál es el MAYOR entero que "
                    "cumple?"
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"\text{mayor entero}=", "answer": "-5"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de despejar la reserva de clavijas",
        "intro": (
            r"$60-8x\ge 12$. Las dos llegan a $x\le 6$; una de ellas nunca divide entre un "
            "negativo."
        ),
        "methods": [
            {
                "label": "Método 1 · Dejar la x a la izquierda",
                "steps": [
                    r"-8x\ge 12-60",
                    r"-8x\ge -48",
                    r"x\le 6\quad(\text{se invirtió})",
                ],
                "note": "Funciona si te acuerdas de invertir. Si se te olvida, el error no se ve.",
            },
            {
                "label": "Método 2 · Llevar la x donde quede positiva",
                "steps": [
                    r"60-12\ge 8x",
                    r"48\ge 8x",
                    r"6\ge x\ \Rightarrow\ x\le 6",
                ],
                "note": (
                    "Solo divide entre 8, que es positivo. Al final hay que leer 6 ≥ x desde el "
                    "otro lado: x ≤ 6."
                ),
            },
        ],
        "question": "¿Cuál evita tener que acordarse de invertir el sentido?",
        "insight": (
            "El segundo: si pasas el término con x al lado donde queda positivo, nunca "
            "divides entre un negativo. Lo único que pide es leer bien 6 ≥ x, que dice lo mismo "
            "que x ≤ 6. Con cualquiera de los dos, la comprobación de esta sala es la misma: "
            "PROBAR UN VALOR DE TU TRAMO en la inecuación original. Si no la cumple, el sentido "
            "está al revés."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"Resuelve $-2x>10$.",
            "options": [
                {"id": "ok", "text": r"$x<-5$", "latex": r"x<-5"},
                {"id": "keep", "text": r"$x>-5$", "latex": r"x>-5"},
                {"id": "pos_flip", "text": r"$x<5$", "latex": r"x<5"},
                {"id": "pos_keep", "text": r"$x>5$", "latex": r"x>5"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "keep": "fb_i02_e1_keep",
                "pos_flip": "fb_i02_e1_pos_flip",
                "pos_keep": "fb_i02_e1_pos_keep",
            },
            "misconception_by_option": {
                "keep": "no_invierte_el_sentido_al_multiplicar_por_negativo",
                "pos_flip": "pierde_el_signo_al_despejar_la_inecuacion",
                "pos_keep": "pierde_el_signo_al_despejar_la_inecuacion",
            },
            "hints": {
                "n1": "Hay que dividir los dos lados entre −2.",
                "n2": "10 ÷ (−2) = −5. ¿Y el sentido?",
                "n3": "Dividir entre negativo invierte: > pasa a <.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (r"Resuelve $4x-9<15$. La solución es $x<k$. ¿Cuánto vale $k$?"),
            "expr": r"4x-9<15",
            "answer": "6",
            "hints": {
                "n1": "Primero suma 9 a los dos lados.",
                "n2": "Queda 4x < 24. Divide entre 4, que es positivo.",
                "n3": "24 ÷ 4.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuál es el MAYOR número entero que cumple $7-3x\ge 19$?",
            "expr": r"7-3x\ge 19",
            "answer": "-4",
            "hints": {
                "n1": "Resta 7 a los dos lados: −3x ≥ 12.",
                "n2": "Divide entre −3 e invierte el sentido.",
                "n3": "Queda x ≤ −4, y el −4 cuenta.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"Resuelve $5x+2\ge 3x-8$.",
            "options": [
                {"id": "ok", "text": r"$x\ge -5$", "latex": r"x\ge -5"},
                {"id": "flip", "text": r"$x\le -5$", "latex": r"x\le -5"},
                {"id": "sign", "text": r"$x\ge -3$", "latex": r"x\ge -3"},
                {"id": "strict", "text": r"$x>-5$", "latex": r"x>-5"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "flip": "fb_i02_e4_flip",
                "sign": "fb_i02_e4_sign",
                "strict": "fb_i02_e4_strict",
            },
            "misconception_by_option": {
                "flip": "invierte_el_sentido_por_cualquier_negativo",
                "sign": "traslada_un_termino_sin_cambiar_su_signo",
                "strict": "pierde_el_igual_al_despejar",
            },
            "hints": {
                "n1": "Junta las x a la izquierda y los números a la derecha.",
                "n2": "5x − 3x ≥ −8 − 2, o sea, 2x ≥ −10.",
                "n3": "Se divide entre 2, que es positivo: el sentido se queda.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"El aprendiz resuelve $-4x\le 20$ y escribe $x\le -5$. ¿Dónde está el error?"
            ),
            "options": [
                {"id": "ok", "text": r"Al dividir entre $-4$ debía invertir: $x\ge -5$"},
                {"id": "fine", "text": "No hay error"},
                {"id": "sign", "text": r"El número debía salir positivo: $x\le 5$"},
                {"id": "both", "text": r"Debía invertir y cambiar el número: $x\ge 5$"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "fine": "fb_i02_e5_fine",
                "sign": "fb_i02_e5_sign",
                "both": "fb_i02_e5_both",
            },
            "misconception_by_option": {
                "fine": "no_invierte_el_sentido_al_multiplicar_por_negativo",
                "sign": "pierde_el_signo_al_despejar_la_inecuacion",
                "both": "pierde_el_signo_al_despejar_la_inecuacion",
            },
            "hints": {
                "n1": "Prueba x = 0 en −4x ≤ 20. ¿Lo cumple?",
                "n2": "0 ≤ 20 es cierto, pero x ≤ −5 deja fuera el 0.",
                "n3": "20 ÷ (−4) = −5 está bien; falta invertir.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Cuando en una inecuación aparece un número negativo, hay "
                "que invertir el sentido.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: solo se invierte al multiplicar o dividir por un negativo",
                },
                {"id": "true", "text": "Verdadera: cualquier negativo le da la vuelta"},
                {"id": "true_add", "text": "Verdadera: también al sumar o restar un negativo"},
                {"id": "false_never", "text": "Falsa: el sentido nunca cambia al despejar"},
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_i02_e6_trap",
                "true_add": "fb_i02_e6_add",
                "false_never": "fb_i02_e6_never",
            },
            "misconception_by_option": {
                "true": "invierte_el_sentido_por_cualquier_negativo",
                "true_add": "invierte_el_sentido_por_cualquier_negativo",
                "false_never": "no_invierte_el_sentido_al_multiplicar_por_negativo",
            },
            "hints": {
                "n1": "Resuelve 2x > −8 y prueba tu respuesta.",
                "n2": "Sale x > −4: hay un negativo y el sentido no cambió.",
                "n3": "Lo que importa es el número por el que divides, no los que haya alrededor.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Malaya revisa cuatro despejes del aprendiz. ¿En cuáles TIENE que invertirse el "
                "sentido? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$-3x<12$, dividiendo entre $-3$"},
                {"id": "ok2", "text": r"$-x\ge 4$, multiplicando por $-1$"},
                {"id": "no1", "text": r"$2x>-8$, dividiendo entre $2$"},
                {"id": "no2", "text": r"$x-5<-9$, sumando $5$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "invierte_el_sentido_por_cualquier_negativo",
                "no2": "invierte_el_sentido_por_cualquier_negativo",
            },
            "hints": {
                "n1": "Fíjate en la operación, no en los números que la rodean.",
                "n2": "Sumar nunca invierte, y dividir entre 2 tampoco.",
                "n3": "Solo donde el número que divide o multiplica es negativo: dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Se invierte el sentido?",
        "title": "Cada paso del astillero, con su veredicto",
        "intro": (
            "En casi todas las filas aparece algún negativo. La pregunta es si el paso, el "
            "que se hace a los dos lados, le da la vuelta a la desigualdad."
        ),
        "rows": [
            {
                "name": "Sumar 5",
                "symbol": r"+5",
                "latex": r"x-5<-9\ \Rightarrow\ x<-4",
                "closed": "no",
                "note": "Sumar o restar, sea el número que sea, conserva el sentido.",
            },
            {
                "name": "Dividir entre 2",
                "symbol": r"\div 2",
                "latex": r"2x>-8\ \Rightarrow\ x>-4",
                "closed": "no",
                "note": "El resultado es negativo, pero se dividió entre un positivo.",
            },
            {
                "name": "Dividir entre −3",
                "symbol": r"\div(-3)",
                "latex": r"-3x<12\ \Rightarrow\ x>-4",
                "closed": "yes",
                "note": "Divisor negativo: < pasa a >.",
            },
            {
                "name": "Multiplicar por −1",
                "symbol": r"\cdot(-1)",
                "latex": r"-x\ge 4\ \Rightarrow\ x\le -4",
                "closed": "yes",
                "note": "Cambian los signos de los dos lados y también el sentido.",
            },
            {
                "name": "Llevar la x al otro lado",
                "symbol": r"48\ge 8x",
                "latex": r"60-8x\ge 12\ \Rightarrow\ 6\ge x",
                "closed": "partial",
                "note": (
                    "Ningún paso invierte nada. Pero 6 ≥ x se lee «x ≤ 6»: es la misma frase "
                    "dicha desde el otro lado, no un cambio de sentido."
                ),
            },
            {
                "name": "Multiplicar por 0",
                "symbol": r"\cdot 0",
                "latex": r"4<10\ \Rightarrow\ 0<0\ ?",
                "closed": "partial",
                "note": (
                    "Ni se conserva ni se invierte: 0 < 0 es falso y 0 > 0 también. Por eso "
                    "nunca se multiplica una inecuación por cero."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **multiplicar o dividir por un negativo invierte el "
            "sentido; nada más lo invierte.** Y después de despejar, prueba un valor de tu "
            "tramo."
        ),
    },
    "abstraction_question": {
        "prompt": (
            "De los tres despejes de abajo, dos invirtieron el sentido y uno no. ¿Qué tienen en "
            "común los dos que lo invirtieron?"
        ),
        "thumbnails": [
            r"-2x>10\ \Rightarrow\ x<-5",
            r"2x>-10\ \Rightarrow\ x>-5",
            r"-x\le 3\ \Rightarrow\ x\ge -3",
        ],
        "options": [
            {
                "id": "divisor",
                "text": "Se multiplicó o dividió los dos lados por un número negativo",
                "correct": True,
            },
            {
                "id": "alguno",
                "text": "Había un número negativo en algún lado de la desigualdad",
                "correct": False,
            },
            {
                "id": "resultado",
                "text": "El número del borde salió negativo",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "En otro astillero hay 90 tablas. Cada casco usa 12 y quieren que sobren al menos "
            "18. Con x cascos, $90-12x\\ge 18$. ¿Cuántos cascos pueden armar como máximo?"
        ),
        "polya": {
            "comprender": "Hay que despejar x y quedarse con el mayor valor que cumple la inecuación.",
            "planear": "Restar 90 a los dos lados y dividir entre −12, invirtiendo el sentido.",
            "ejecutar": "−12x ≥ −72, y al dividir entre −12 queda x ≤ 6.",
            "comprobar": "Con 6 cascos sobran 90 − 72 = 18 ✓; con 7 sobran 6, menos de 18 ✗. Son 6.",
        },
        "prompt": "¿Cuántos cascos como máximo?",
        "answer": "6",
        "hints": {
            "n1": "Resta 90 a los dos lados.",
            "n2": "Queda −12x ≥ −72. Divide entre −12 y fíjate en el sentido.",
            "n3": "x ≤ 6, y el 6 cuenta.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes cuándo se da la vuelta.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya miras el signo de lo que divide antes de copiar el sentido.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo el cambio de sentido "
            "antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"Resuelve $4x-3=21$. ¿Cuánto vale $x$?",
                "answer": "6",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"Es cierto que $3<7$. ¿Qué queda si multiplicas los dos lados por $-2$?",
                "options": [
                    {"id": "flip", "text": r"$-6>-14$", "latex": r"-6>-14"},
                    {"id": "keep", "text": r"$-6<-14$", "latex": r"-6<-14"},
                    {"id": "cant", "text": "No se puede multiplicar una desigualdad"},
                ],
                "expected": "flip",
                "misconception_by_option": {
                    "keep": "no_invierte_el_sentido_al_multiplicar_por_negativo",
                    "cant": "cree_que_una_desigualdad_no_se_opera",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"Si $x=5$, ¿se cumple $12-3x>0$?",
                "options": [
                    {"id": "no", "text": r"No: queda $-3>0$, que es falso"},
                    {"id": "yes", "text": "Sí: 12 es mayor que 0"},
                    {"id": "neg", "text": r"Sí: queda $27>0$"},
                ],
                "expected": "no",
                "misconception_by_option": {
                    "yes": "habito_valida_sin_verificar",
                    "neg": "habito_error_de_calculo_no_de_metodo",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de pasar al paso entre arrecifes.",
            "consolidacion": "Resuelto con ayuda: el cambio de sentido ya está, falta que salga solo.",
            "sin_ayuda": "Cuentas del astillero cerradas. Ningún sentido quedó al revés.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. El sentido quedó donde lo deja el último paso.",
        "default": (
            "Prueba un número de tu tramo en la inecuación del principio. Si no la cumple, "
            "busca el paso donde multiplicaste o dividiste por un negativo sin invertir."
        ),
        "fb_i02_e1_keep": (
            "El −5 está bien, pero dividiste entre −2 sin invertir. Prueba x = 0: está en tu "
            "tramo y −2 · 0 > 10 es falso. Ese es el error de la sala."
        ),
        "fb_i02_e1_pos_flip": (
            "Invertiste bien, pero 10 ÷ (−2) es −5, no 5. Prueba x = 0: está en tu tramo y no "
            "cumple."
        ),
        "fb_i02_e1_pos_keep": (
            "Ahí se perdió el signo del −2 y además no se invirtió el sentido. Divide 10 entre "
            "−2 con su signo."
        ),
        "fb_i02_e4_flip": (
            "Aquí no se divide entre un negativo: 2x ≥ −10 se divide entre 2. Que el −10 sea "
            "negativo no le da la vuelta a nada."
        ),
        "fb_i02_e4_sign": (
            "Al pasar el 2 a la derecha cambia de signo: queda −8 − 2 = −10, no −6."
        ),
        "fb_i02_e4_strict": (
            "El despeje está bien, pero se perdió el igual: ≥ sigue siendo ≥. Con x = −5, "
            "5(−5) + 2 = −23 y 3(−5) − 8 = −23: cumple."
        ),
        "fb_i02_e5_fine": (
            "Prueba x = 0: 0 ≤ 20 es cierto, y x ≤ −5 lo deja fuera. Al dividir entre −4 el "
            "sentido tenía que invertirse."
        ),
        "fb_i02_e5_sign": (
            "20 ÷ (−4) sí es −5. Lo que falta no es cambiar el número sino invertir el ≤."
        ),
        "fb_i02_e5_both": (
            "Invertir sí, cambiar el número no: 20 ÷ (−4) = −5. La solución es x ≥ −5."
        ),
        "fb_i02_e6_trap": (
            "2x > −8 tiene un negativo y se resuelve x > −4 sin invertir. Lo que da la vuelta es "
            "multiplicar o dividir POR un negativo."
        ),
        "fb_i02_e6_add": (
            "Sumar o restar nunca invierte: de 4 < 10 sale 4 − 7 < 10 − 7, o sea −3 < 3, y "
            "sigue cierto."
        ),
        "fb_i02_e6_never": (
            "Sí cambia en un caso: de 4 < 10, multiplicando por −2, sale −8 > −20. Ese es el "
            "error de la sala."
        ),
    },
    "closing": (
        "Ya sabes despejar una inecuación y sabes el único paso que le da la vuelta. Los "
        "cascos están listos para salir, pero la salida del puerto no tiene un solo límite: "
        "tiene un arrecife a cada lado. Ahí la incógnita queda encerrada entre dos bordes, y "
        "hay que despejarla sin soltar ninguno."
    ),
    "validation_status": "F6_I02_11bloques",
}

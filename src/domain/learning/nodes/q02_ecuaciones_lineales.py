"""Q02 · El depósito de maíz — lo que se deshace, se deshace al revés y en los dos lados.

Segunda sala de la Casa de los quipus (Perú). Guía: Kusi.
Vocabulario propio: depósito, cesto, mazorca, entrada, guardián del depósito.
Nada de cuerdas ni nudos (cuerda madre), sogas ni orillas (puente colgante),
andenes ni surcos (terrazas de cultivo).

Error focal: trasponer sin invertir la operación — «pasar» un término al otro lado
con la misma operación que tenía (x + 5 = 20 → x = 25; 3x = 12 → x = 12 − 3). El
nodo resignifica los inversos de la Prensa de Contrapesos (fábrica de propiedades):
despejar es aplicar a los dos lados el opuesto (que lleva a 0) o el recíproco (que
lleva a 1), en el orden contrario al que se le aplicaron las operaciones a la x.

Ambientación: los incas guardaban maíz, papa seca y otros víveres en depósitos de
piedra (qollqas) construidos en las laderas.

Ítems derivados de Hipertexto U7 p175 (A4c, A4f) y p177 (A2b, A2h, A3a, A6b).
"""

NODE_ID = "ALG-N5-Q02-ECUACIONES-LINEALES"
CONCEPT_SLUG = "ecuaciones_lineales_de_uno_y_dos_pasos"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "ecuaciones_lineales_de_uno_y_dos_pasos",
    "misconception": "transpone_sin_invertir_la_operacion",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El depósito de maíz · Ecuaciones de uno y dos pasos",
    "house": "El depósito de maíz",
    "guide": "Kusi",
    "finish_label": "Subir al puente colgante",
    "title": "Lo que se deshace, se deshace al revés y en los dos lados",
    "intro": (
        "Bajando de la cuerda madre, la ladera está llena de depósitos de piedra donde se "
        "guarda el maíz del valle. Ya sabes comprobar si un número es solución. Ahora toca "
        "encontrarlo sin adivinar, y la herramienta ya la tienes: la usaste en la Prensa de "
        "Contrapesos, en la fábrica de propiedades."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas en la puerta del depósito. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"¿Qué número sumado a $9$ da $0$?",
                "answer": "-9",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Por cuánto hay que multiplicar $4$ para obtener $1$?",
                "options": [
                    {"id": "quarter", "text": "un cuarto", "latex": r"\dfrac{1}{4}"},
                    {"id": "minus_four", "text": "menos cuatro", "latex": r"-4"},
                    {"id": "one", "text": "uno", "latex": r"1"},
                ],
                "expected": "quarter",
                "misconception_by_option": {
                    "minus_four": "inverso_es_solo_cambiar_el_signo",
                    "one": "confunde_inverso_con_neutro",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (r"En $x+6=10$, ¿qué se hace en los dos lados para dejar la $x$ sola?"),
                "options": [
                    {"id": "minus", "text": r"Restar $6$"},
                    {"id": "plus", "text": r"Sumar $6$"},
                    {"id": "divide", "text": r"Dividir entre $6$"},
                ],
                "expected": "minus",
                "misconception_by_option": {
                    "plus": "transpone_sin_invertir_la_operacion",
                    "divide": "deshace_la_suma_con_el_reciproco",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/12-alg-n5-peru/q02-maiz-katia.webp",
        "eyebrow": "KatIA · En el depósito de maíz",
        "title": "El guardián que pasó el 5 al otro lado",
        "body": (
            "Dentro del depósito, el maíz está en cestos que llevan todos la misma cantidad "
            "de mazorcas. Lo que no cabe en un cesto queda suelto en el suelo.\n\n"
            "Kusi le cuenta a KatIA lo que pasó en la última entrada:\n\n"
            "«Entraron 3 cestos iguales y 5 mazorcas sueltas, 20 en total. KatIA lo escribió "
            "como $3x+5=20$. El guardián quiso saber cuántas llevaba cada cesto y dijo: el 5 "
            "pasa al otro lado, 3x = 25.»\n\n"
            "«Después dijo: el 3 pasa restando, x = 22. Veintidós mazorcas por cesto, cuando "
            "en toda la entrada había 20.»"
        ),
        "question": (
            "Si quitas las 5 mazorcas sueltas de un lado de la cuenta, ¿qué tiene que pasar "
            "con el otro lado?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {
                    "id": "igual",
                    "text": "Hay que quitarle también 5, para que sigan valiendo lo mismo",
                },
                {"id": "sumar", "text": "Hay que sumarle 5: lo que sale de un lado entra al otro"},
                {"id": "nada", "text": "Nada: el otro lado ya es un número fijo"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a poder despejar cualquier ecuación de "
                "uno o dos pasos y explicar por qué cada número cambia de operación."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Quitar lo mismo de los dos lados",
        "body": (
            "Una ecuación es una cuenta que cuadra: los dos lados valen lo mismo. Cualquier "
            "cosa que se le haga a un lado hay que hacérsela al otro, o deja de cuadrar. "
            "Probemos con la ecuación más corta del depósito, $x+5=20$."
        ),
        "cases": [
            {
                "label": "Deshacer con la operación contraria",
                "context": r"$x+5=20$: se resta 5 a los dos lados",
                "fraction": r"x+5-5=20-5",
                "division": r"x=15\quad\Rightarrow\quad 15+5=20\ \checkmark",
                "note": (
                    "Al +5 se le aplicó su opuesto, −5, que lo lleva a 0. Se hizo en los dos "
                    "lados, y la cuenta sigue cuadrando."
                ),
            },
            {
                "label": "«Pasar» con la misma operación",
                "context": r"$x+5=20$: el 5 pasa al otro lado sumando",
                "fraction": r"x=20+5",
                "division": r"x=25\quad\Rightarrow\quad 25+5=30\neq 20",
                "note": (
                    "La comprobación falla. Al lado izquierdo se le quitó el 5 y al derecho se "
                    "le sumó: cada lado recibió una operación distinta y la cuenta dejó de "
                    "cuadrar."
                ),
            },
        ],
        "resolution": (
            "Lo que se le hizo a la x se deshace con el INVERSO de esa operación, en los DOS "
            "lados: lo que se sumó se resta (el opuesto lleva a 0), lo que multiplicó divide "
            "(el recíproco lleva a 1). «Pasar al otro lado» es solo una forma corta de "
            "escribir eso: el número cambia de operación porque se le aplicó su inverso, no "
            "por una regla aparte."
        ),
    },
    "definition_title": "Despejar con inversos",
    "definition_katex": (
        r"ax+b=c\ \Rightarrow\ ax=c-b\ \Rightarrow\ x=\dfrac{c-b}{a}\qquad(a\neq 0)"
    ),
    "definition": (
        "Una ecuación de PRIMER GRADO tiene la incógnita con exponente 1: no aparece x², ni "
        "x³, ni la x en un denominador. Para RESOLVERLA se deja la x sola aplicando a los dos "
        "miembros el inverso de cada operación que tiene encima, en el orden contrario al que "
        "se le aplicaron. En ax + b = c eso quiere decir: primero se deshace la suma o la "
        "resta (con el opuesto), después el producto o el cociente (con el recíproco). Al "
        "final se sustituye el valor para comprobarlo."
    ),
    "definition_symbols": [
        {
            "symbol": r"ax+b=c",
            "reads": "a equis más b igual a c",
            "means": "a la x primero se la multiplicó por a y luego se le sumó b",
        },
        {
            "symbol": r"-b",
            "reads": "menos b, el opuesto de b",
            "means": "lo que se suma a los dos miembros para quitar el +b: lo lleva a 0",
        },
        {
            "symbol": r"\dfrac{1}{a}",
            "reads": "uno sobre a, el recíproco de a",
            "means": "por lo que se multiplican los dos miembros para quitar el a: lo lleva a 1",
        },
        {
            "symbol": r"a\neq 0",
            "reads": "a distinto de cero",
            "means": "el 0 no tiene recíproco, y sin x no habría nada que despejar",
        },
        {
            "symbol": r"x=\dfrac{c-b}{a}",
            "reads": "equis igual a c menos b, sobre a",
            "means": "la x sola en un miembro: la solución",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Dos pasos, al revés",
            "title": "Primero las sueltas, después los cestos",
            "statement": (
                "La entrada de la apertura: 3 cestos iguales y 5 mazorcas sueltas suman 20. "
                "¿Cuántas mazorcas lleva cada cesto?"
            ),
            "latex": r"3x+5=20",
            "image_slot": False,
            "steps": [
                "A la x se le hizo esto, en orden: multiplicar por 3 y luego sumar 5.",
                "Se deshace al revés. Primero el +5: resto 5 en los dos lados, 3x = 15.",
                "Después el ×3: divido los dos lados entre 3, x = 5.",
                "Compruebo en la entrada original: 3 · 5 + 5 = 20 ✓.",
                "Cada cesto lleva 5 mazorcas.",
            ],
            "solution": r"$\begin{aligned}3x+5&=20\\3x&=15\\ x&=5\end{aligned}$",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "¿Por qué se quita primero el 5 y no se divide primero entre 3? ¿Qué "
                    "habría que hacer con el 5 si se dividiera primero?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Cuando se resta la incógnita",
            "title": "El recíproco de un número negativo",
            "statement": (
                "En un rincón había 19 mazorcas. Con ellas se llenaron 4 cestos iguales y "
                "sobraron 3. ¿Cuántas lleva cada cesto?"
            ),
            "latex": r"19-4x=3",
            "image_slot": False,
            "steps": [
                "Primero el 19, que está sumando: resto 19 en los dos lados, −4x = −16.",
                "A la x la multiplica −4, no 4. Divido los dos lados entre −4.",
                "−16 ÷ (−4) = 4, así que x = 4.",
                "Si hubiera dividido entre 4 saldría x = −4, y 19 − 4 · (−4) = 35, no 3.",
                "Compruebo: 19 − 4 · 4 = 3 ✓. Cada cesto lleva 4 mazorcas.",
            ],
            "solution": r"$\begin{aligned}19-4x&=3\\-4x&=-16\\ x&=4\end{aligned}$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "Veintidós mazorcas por cesto",
            "statement": (
                "Vuelve la entrada de la apertura. Así la despejó el guardián del depósito:"
            ),
            "latex": r"3x+5=20",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/12-alg-n5-peru/q02-trampa-cestos.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"3x+5=20\ \Rightarrow\ 3x=20+5\ \Rightarrow\ x=25-3=22",
            "error_note": (
                "Movió los dos números de lado, pero con la misma operación que tenían: el "
                "+5 llegó sumando y el ×3 llegó restando."
            ),
            "correct_version": {
                "wrong_latex": r"3x=20+5\ \Rightarrow\ x=25-3",
                "right_latex": r"3x=20-5\ \Rightarrow\ x=\dfrac{15}{3}=5",
                "rows": [
                    {
                        "wrong": "El 5 pasa al otro lado tal cual, sumando",
                        "right": "Al +5 se le aplica su opuesto en los dos lados: se resta 5",
                    },
                    {
                        "wrong": "El 3 que multiplica pasa restando",
                        "right": "Al ×3 se le aplica su recíproco en los dos lados: se divide entre 3",
                    },
                ],
            },
            "explain_prompt": (
                "Sustituye x = 22 en 3x + 5 y explica qué te dice el resultado sobre cómo "
                "movió el guardián el 5 y el 3."
            ),
            "steps": [
                "3 · 22 + 5 = 71, no 20. El valor no cuadra con la entrada.",
                "El +5 se deshace con −5: 3x = 15.",
                "El ×3 se deshace con ÷3: x = 5.",
                "Regla para no volver a caer: cada número cruza con la operación INVERSA, porque cruzar es aplicar el inverso a los dos lados.",
            ],
            "solution": "x = 5. Y la comprobación, 3 · 5 + 5 = 20, cierra la entrada.",
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La entrada va despejada a medias; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Resuelve $2x+7=19$.",
                "given_steps": [r"2x+7-7=19-7", r"2x=12"],
                "blanks": [{"id": "P1-b1", "label": r"x=", "answer": "6"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Resuelve $\dfrac{x}{3}-4=2$.",
                "given_steps": [r"\dfrac{x}{3}-4+4=2+4"],
                "blanks": [
                    {"id": "P2-b1", "label": r"\dfrac{x}{3}=", "answer": "6"},
                    {"id": "P2-b2", "label": r"x=", "answer": "18"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $-5x+8=33$. Decide qué operación se deshace "
                    "primero y cuál después."
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"x=", "answer": "-5"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de escribir el mismo despeje",
        "intro": r"$4x-6=10$. Las dos llegan a $x=4$; solo una deja ver por qué.",
        "methods": [
            {
                "label": "Método 1 · Inverso en los dos lados",
                "steps": [
                    r"4x-6+6=10+6",
                    r"\dfrac{4x}{4}=\dfrac{16}{4}",
                    r"x=4",
                ],
                "note": "Más largo, pero cada paso dice qué inverso se aplicó y a qué lados.",
            },
            {
                "label": "Método 2 · Trasponer",
                "steps": [
                    r"4x=10+6",
                    r"x=\dfrac{16}{4}",
                    r"x=4",
                ],
                "note": (
                    "Más corto: el −6 «pasa sumando» y el 4 «pasa dividiendo». Funciona solo "
                    "si se recuerda que cada uno cruza con la operación contraria."
                ),
            },
        ],
        "question": "¿Por qué el 6 cruza sumando y el 4 cruza dividiendo?",
        "insight": (
            "Porque trasponer ES el método 1 escrito corto. Sumar 6 a los dos lados hace "
            "desaparecer el −6 de la izquierda y lo deja como +6 a la derecha; dividir los dos "
            "lados entre 4 deja el 4 dividiendo a la derecha. Quien solo recuerda «pasa al "
            "otro lado» y no «con la operación contraria» cae en la trampa del guardián. Si "
            "dudas, escribe el método 1: no deja equivocarse en la dirección."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuál es la solución de $x-8=15$?",
            "options": [
                {"id": "ok", "text": r"$x=23$", "latex": r"x=23"},
                {"id": "same", "text": r"$x=7$", "latex": r"x=7"},
                {"id": "sign", "text": r"$x=-7$", "latex": r"x=-7"},
                {"id": "drop", "text": r"$x=15$", "latex": r"x=15"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "same": "fb_q02_e1_same",
                "sign": "fb_q02_e1_sign",
                "drop": "fb_q02_e1_drop",
            },
            "misconception_by_option": {
                "same": "transpone_sin_invertir_la_operacion",
                "sign": "habito_error_de_calculo_no_de_metodo",
                "drop": "olvida_un_termino_al_despejar",
            },
            "hints": {
                "n1": "A la x se le restó 8. ¿Qué deshace una resta?",
                "n2": "Suma 8 a los dos lados.",
                "n3": "15 + 8.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Resuelve $3a-7=8$. ¿Cuánto vale $a$?",
            "expr": r"3a-7=8",
            "answer": "5",
            "hints": {
                "n1": "Primero se deshace la resta del 7, después el producto por 3.",
                "n2": "Sumando 7 a los dos lados queda 3a = 15.",
                "n3": "15 ÷ 3.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Resuelve $40=5y-75$. ¿Cuánto vale $y$?",
            "expr": r"40=5y-75",
            "answer": "23",
            "hints": {
                "n1": "La incógnita está a la derecha; da igual, se despeja igual.",
                "n2": "Suma 75 a los dos lados: 115 = 5y.",
                "n3": "115 ÷ 5.",
            },
        },
        {
            "id": "E4",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                "El triple de un número, aumentado en 15, es igual a 45. ¿Cuál es el número?"
            ),
            "expr": r"3x+15=45",
            "answer": "10",
            "hints": {
                "n1": "Escribe la ecuación: 3x + 15 = 45.",
                "n2": "Resta 15 a los dos lados: 3x = 30.",
                "n3": "30 ÷ 3.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"El guardián despejó así: $-7m+10=-39\ \Rightarrow\ -7m=-49\ \Rightarrow\ "
                r"m=-7$. ¿Dónde está el error?"
            ),
            "options": [
                {
                    "id": "last",
                    "text": r"En el último paso: $-49\div(-7)=7$, no $-7$",
                },
                {"id": "first", "text": "En el primero: el 10 debía pasar sumando"},
                {"id": "none", "text": r"En ninguno: $m=-7$ es correcto"},
                {"id": "abs", "text": "En el último: había que dividir entre 7, sin el signo"},
            ],
            "expected": "last",
            "feedback_by_option": {
                "last": "correct",
                "first": "fb_q02_e5_first",
                "none": "fb_q02_e5_none",
                "abs": "fb_q02_e5_abs",
            },
            "misconception_by_option": {
                "first": "transpone_sin_invertir_la_operacion",
                "none": "habito_valida_sin_verificar",
                "abs": "pierde_el_signo_del_coeficiente",
            },
            "hints": {
                "n1": "Sustituye m = −7 en el primer miembro: ¿da −39?",
                "n2": "−7 · (−7) + 10 = 59. Algo falló.",
                "n3": "Menos entre menos da más.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Para despejar, un número pasa al otro lado con la "
                "misma operación que tenía.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: cruza con la operación inversa, porque se aplica el inverso a los dos lados",
                },
                {"id": "true", "text": "Verdadera: lo que suma sigue sumando al otro lado"},
                {
                    "id": "true_product",
                    "text": "Verdadera para el que multiplica: pasa multiplicando",
                },
                {
                    "id": "false_never",
                    "text": "Falsa: los números no se pueden mover de lado",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_q02_e6_trap",
                "true_product": "fb_q02_e6_product",
                "false_never": "fb_q02_e6_never",
            },
            "misconception_by_option": {
                "true": "transpone_sin_invertir_la_operacion",
                "true_product": "transpone_sin_invertir_la_operacion",
                "false_never": "cree_que_trasponer_es_una_regla_aparte",
            },
            "hints": {
                "n1": "Prueba con x + 4 = 10: si el 4 pasa sumando, ¿cuánto da x?",
                "n2": "Daría 14, y 14 + 4 no es 10.",
                "n3": "Mover un número es aplicarle su inverso a los dos lados.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                r"Kusi revisa cuatro entradas del depósito. ¿En cuáles la solución es "
                r"$x=6$? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$2x+3=15$"},
                {"id": "ok2", "text": r"$\dfrac{x}{2}-1=2$"},
                {"id": "no1", "text": r"$x+4=2$"},
                {"id": "no2", "text": r"$2x=3$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "transpone_sin_invertir_la_operacion",
                "no2": "transpone_sin_invertir_la_operacion",
            },
            "hints": {
                "n1": "No despejes: sustituye x = 6 en cada una.",
                "n2": "En x + 4 = 2, con x = 6 el primer miembro da 10.",
                "n3": "Las que cumplen son dos. Las otras dos dan 6 solo si el número cruza sin invertirse.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Se deshizo con el inverso, en los dos lados?",
        "title": "Cruzar el igual no es mudarse: es aplicar el inverso",
        "intro": (
            "Cada fila es un despeje. La pregunta no es solo si el resultado sale bien: es si "
            "el número cruzó con la operación que lo deshace."
        ),
        "rows": [
            {
                "name": "Suma deshecha con resta",
                "symbol": r"x=15",
                "latex": r"x+5=20\ \Rightarrow\ x=20-5",
                "closed": "yes",
                "note": "El +5 se deshizo con su opuesto: 15 + 5 = 20.",
            },
            {
                "name": "Suma que cruzó sumando",
                "symbol": r"x=25",
                "latex": r"x+5=20\ \Rightarrow\ x=20+5",
                "closed": "no",
                "note": "La comprobación da 30, no 20. La cuenta dejó de cuadrar.",
            },
            {
                "name": "Producto deshecho con cociente",
                "symbol": r"x=4",
                "latex": r"3x=12\ \Rightarrow\ x=\dfrac{12}{3}",
                "closed": "yes",
                "note": "El ×3 se deshizo con su recíproco: 3 · 4 = 12.",
            },
            {
                "name": "Producto que cruzó restando",
                "symbol": r"x=9",
                "latex": r"3x=12\ \Rightarrow\ x=12-3",
                "closed": "no",
                "note": "3 · 9 = 27. Al 3 que multiplica no lo deshace una resta.",
            },
            {
                "name": "Coeficiente negativo",
                "symbol": r"x=-4",
                "latex": r"-2x=8\ \Rightarrow\ x=\dfrac{8}{-2}",
                "closed": "yes",
                "note": (
                    r"El recíproco de −2 es $-\dfrac{1}{2}$: el signo viaja con el número. "
                    "−2 · (−4) = 8."
                ),
            },
            {
                "name": "Acierta con el método equivocado",
                "symbol": r"x=2",
                "latex": r"2x=4\ \Rightarrow\ x=4-2",
                "closed": "partial",
                "note": (
                    "El resultado es correcto y el método no: 2 · 2 coincide con 2 + 2. Con "
                    "2x = 6 el mismo atajo da 4, que no sirve. Comprobar atrapa el resultado; "
                    "solo revisar el método atrapa el hábito."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **cada número cruza con la operación que lo deshace.** "
            "Primero se deshace lo último que se le hizo a la x, y al final se sustituye para "
            "comprobar."
        ),
    },
    "abstraction_question": {
        "prompt": "Las tres ecuaciones de abajo se despejaron bien. ¿Qué hicieron igual?",
        "thumbnails": [
            r"x+9=4\ \Rightarrow\ x=4-9=-5",
            r"6x=-18\ \Rightarrow\ x=\dfrac{-18}{6}=-3",
            r"\dfrac{x}{5}=2\ \Rightarrow\ x=2\cdot 5=10",
        ],
        "options": [
            {
                "id": "inverse",
                "text": (
                    "A la x le quitaron cada operación con su inversa, aplicada a los dos " "lados"
                ),
                "correct": True,
            },
            {
                "id": "right",
                "text": "Movieron todos los números al lado derecho sin más",
                "correct": False,
            },
            {
                "id": "sign",
                "text": "Le cambiaron el signo a cada número que movieron",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "Al depósito entran 6 cestos iguales y 8 mazorcas sueltas. En total son 128 "
            "mazorcas. ¿Cuántas lleva cada cesto?"
        ),
        "polya": {
            "comprender": "Seis cestos de x mazorcas más 8 sueltas valen 128: 6x + 8 = 128.",
            "planear": "Deshacer al revés: primero el +8, después el ×6.",
            "ejecutar": "Restando 8 a los dos lados, 6x = 120; dividiendo entre 6, x = 20.",
            "comprobar": "6 · 20 + 8 = 128 ✓.",
        },
        "prompt": "¿Cuántas mazorcas lleva cada cesto?",
        "answer": "20",
        "hints": {
            "n1": "Escribe la ecuación con x como el contenido de un cesto.",
            "n2": "Quita primero las 8 sueltas de los dos lados.",
            "n3": "120 ÷ 6.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes deshacer con inversos.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: cada número ya cruza con la operación que lo deshace.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo el despeje con "
            "inversos antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"¿Qué número sumado a $15$ da $0$?",
                "answer": "-15",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Por cuánto hay que multiplicar $6$ para obtener $1$?",
                "options": [
                    {"id": "sixth", "text": "un sexto", "latex": r"\dfrac{1}{6}"},
                    {"id": "minus_six", "text": "menos seis", "latex": r"-6"},
                    {"id": "one", "text": "uno", "latex": r"1"},
                ],
                "expected": "sixth",
                "misconception_by_option": {
                    "minus_six": "inverso_es_solo_cambiar_el_signo",
                    "one": "confunde_inverso_con_neutro",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (r"En $x+8=13$, ¿qué se hace en los dos lados para dejar la $x$ sola?"),
                "options": [
                    {"id": "minus", "text": r"Restar $8$"},
                    {"id": "plus", "text": r"Sumar $8$"},
                    {"id": "divide", "text": r"Dividir entre $8$"},
                ],
                "expected": "minus",
                "misconception_by_option": {
                    "plus": "transpone_sin_invertir_la_operacion",
                    "divide": "deshace_la_suma_con_el_reciproco",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de subir al puente colgante.",
            "consolidacion": (
                "Resuelto con ayuda: el despeje con inversos ya está, falta que salga solo."
            ),
            "sin_ayuda": "Depósito en orden. Cada número cruzó con la operación que lo deshace.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. El valor cuadra con la entrada.",
        "default": (
            "Mira qué operación tiene encima la x y aplícale su inversa a los DOS lados: lo "
            "que se sumó se resta, lo que multiplicó divide. Luego sustituye para comprobar."
        ),
        "fb_q02_e1_same": (
            "El 8 cruzó restando, como estaba. Comprueba: 7 − 8 = −1, no 15. A una resta la "
            "deshace una suma."
        ),
        "fb_q02_e1_sign": (
            "El método va bien encaminado, pero 15 + 8 no es −7. Revisa la cuenta y "
            "comprueba en x − 8."
        ),
        "fb_q02_e1_drop": (
            "Ese es el número del otro lado, sin tocar. Falta deshacer el −8: suma 8 a los "
            "dos lados."
        ),
        "fb_q02_e5_first": (
            "El primer paso está bien: restar 10 a los dos lados da −7m = −49. El fallo está "
            "más adelante."
        ),
        "fb_q02_e5_none": ("Sustituye: −7 · (−7) + 10 = 59, no −39. Antes de firmar, comprueba."),
        "fb_q02_e5_abs": (
            r"A la m la multiplica −7, con su signo. Su recíproco es $-\dfrac{1}{7}$, y "
            "−49 ÷ (−7) = 7."
        ),
        "fb_q02_e6_trap": (
            "Con x + 4 = 10, pasar el 4 sumando da 14, y 14 + 4 no es 10. Ese es el error "
            "de la sala: el número cruza con la operación inversa."
        ),
        "fb_q02_e6_product": (
            "Con 3x = 12, pasar el 3 multiplicando da 36, y 3 · 36 no es 12. Al producto lo "
            "deshace la división."
        ),
        "fb_q02_e6_never": (
            "Sí se pueden mover, y es lo que se hace al trasponer. Solo que al cruzar "
            "cambian de operación, porque se les aplicó su inverso a los dos lados."
        ),
    },
    "closing": (
        "Ya sabes deshacer lo que se le hizo a la x, en orden inverso y en los dos lados, y "
        "sabes por qué cada número cruza con la operación contraria. Pero en el depósito la "
        "x estaba siempre en un solo lado. Más arriba, en el puente colgante, aparece en las "
        "dos orillas a la vez."
    ),
    "validation_status": "F5_Q02_11bloques",
}

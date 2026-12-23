"""V01 · El patio del reloj de agua — a cada entrada, UNA sola salida.

Primera sala del pabellón de las varillas (China). Guía: Lin.
Vocabulario propio: vasija, flecha graduada, marca, vigilia, vigilante, tambor.
Nada de muralla ni estacas (V02), catastros ni tributos (V03), varillas ni tablero (V04).

Ambientación: en China se medía el tiempo con relojes de agua en los que el agua llenaba
una vasija y una flecha graduada que flotaba en ella subía marca a marca; la noche se
repartía en vigilias. Es ambientación: no se da ninguna medida real de esos relojes.

Error focal: aceptar como función una relación en la que una misma entrada tiene dos
salidas. Su gemelo, que se trabaja como tag secundario, es el contrario: rechazar una
función porque dos entradas comparten salida. Lo que no se permite es dudar en la
entrada, no repetir en la salida.

Ítems de práctica derivados de Hipertexto U8 p211 (A3, A7), p215 (A2, A3) y p234 (A1a,
A1b, A5c).
"""

NODE_ID = "ALG-N7-V01-FUNCION"
CONCEPT_SLUG = "funcion"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "funcion",
    "misconception": "relacion_uno_a_muchos_es_funcion",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El patio del reloj de agua · Función",
    "house": "El patio del reloj de agua",
    "guide": "Lin",
    "finish_label": "Pasar a la muralla en la ladera",
    "title": "Una hora no puede marcar dos alturas",
    "intro": (
        "Hasta ahora cada letra esperaba un número: resolvías y salía. Aquí una cantidad "
        "depende de otra y cambia con ella. Antes de escribir reglas hay que saber cuándo "
        "una tabla de datos es una regla de verdad, y la respuesta cabe en una línea: a "
        "cada entrada, una sola salida."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas junto a la vasija. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"Si $y=2x+1$, ¿cuánto vale $y$ cuando $x=4$?",
                "answer": "9",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    "¿En cuál de estos registros cada entrada (el primer número) tiene una "
                    "sola salida (el segundo)?"
                ),
                "options": [
                    {
                        "id": "shared",
                        "text": r"$(1,3),\ (2,3),\ (3,5)$",
                        "latex": r"(1,3),\ (2,3),\ (3,5)",
                    },
                    {
                        "id": "split",
                        "text": r"$(1,3),\ (1,4),\ (2,5)$",
                        "latex": r"(1,3),\ (1,4),\ (2,5)",
                    },
                    {"id": "none", "text": "En ninguno de los dos"},
                ],
                "expected": "shared",
                "misconception_by_option": {
                    "split": "relacion_uno_a_muchos_es_funcion",
                    "none": "muchos_a_uno_no_es_funcion",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    "«El agua de la vasija sube según pasan las horas.» ¿Cuál es la variable "
                    "independiente, la que se escoge primero?"
                ),
                "options": [
                    {"id": "time", "text": "Las horas que han pasado"},
                    {"id": "level", "text": "La altura del agua"},
                    {"id": "both", "text": "Las dos a la vez"},
                ],
                "expected": "time",
                "misconception_by_option": {
                    "level": "invierte_variable_dependiente_e_independiente",
                    "both": "invierte_variable_dependiente_e_independiente",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/14-alg-n7-china/v01-reloj-agua-katia.webp",
        "eyebrow": "KatIA · En el patio del reloj de agua",
        "title": "La vigilia que marcó dos alturas",
        "body": (
            "En medio del patio hay una vasija de bronce. El agua cae gota a gota desde otra "
            "más alta, y dentro flota una flecha graduada que sube marca a marca. Un "
            "vigilante la lee y golpea el tambor al empezar cada vigilia de la noche.\n\n"
            "Lin le pasa a KatIA el registro de anoche:\n\n"
            "«Primera vigilia, marca 6. Segunda vigilia, marca 9. Tercera vigilia, marca 12. "
            "Tercera vigilia, marca 15.»\n\n"
            "«Si mañana alguien me pregunta en qué marca iba el agua en la tercera vigilia, "
            "no sé qué contestarle. El registro tiene dos respuestas para la misma pregunta.»"
        ),
        "question": (
            "Si a la tercera vigilia le tocan dos marcas distintas, ¿el registro sirve para "
            "saber la altura del agua en cada vigilia?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "no", "text": "No: una misma vigilia tiene dos alturas y no sé cuál usar"},
                {"id": "si", "text": "Sí: las dos marcas son de la tercera vigilia, valen las dos"},
                {"id": "mayor", "text": "Sí, si me quedo con la marca más alta"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una prueba de un solo paso para "
                "saber si un registro es una regla, sin dibujar nada."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "La pregunta que el registro tiene que poder contestar",
        "body": (
            "Un registro sirve si, al preguntarle por una entrada, contesta sin dudar. Mira "
            "dos registros del patio y hazles la misma pregunta."
        ),
        "cases": [
            {
                "label": "Registro que contesta",
                "context": "Hora → marca de la flecha: 1 → 4; 2 → 7; 3 → 10; 4 → 13",
                "fraction": r"1\mapsto 4,\ 2\mapsto 7,\ 3\mapsto 10,\ 4\mapsto 13",
                "division": r"\text{cada hora, una sola marca}",
                "note": (
                    "Preguntes por la hora que preguntes, sale una marca y solo una. Además "
                    "sube siempre 3: detrás hay una regla, $m=3t+1$."
                ),
            },
            {
                "label": "Registro que duda",
                "context": "Vigilia → marca: la tercera vigilia aparece con 12 y con 15",
                "fraction": r"3\mapsto 12,\ 3\mapsto 15",
                "division": r"\text{la entrada 3 tiene dos salidas}",
                "note": (
                    "Le preguntas por la tercera vigilia y contesta dos cosas. No es una "
                    "regla: es una lista de lecturas sueltas."
                ),
            },
        ],
        "resolution": (
            "Una FUNCIÓN es una regla que a cada entrada le asigna UNA sola salida. Lo que "
            "la rompe es que una entrada tenga dos salidas. Lo contrario no la rompe: que "
            "dos entradas distintas compartan la misma salida está permitido —dos vigilias "
            "pueden marcar lo mismo si la vasija se detiene—. La prueba es mirar las "
            "ENTRADAS, no las salidas."
        ),
    },
    "definition_title": "Función: entrada, regla y salida",
    "definition_katex": r"x\ \longmapsto\ y=f(x)",
    "definition": (
        "Una FUNCIÓN $f$ asigna a cada valor de entrada $x$ exactamente UN valor de salida "
        "$y=f(x)$. La entrada es la VARIABLE INDEPENDIENTE (la que se escoge) y la salida "
        "es la VARIABLE DEPENDIENTE (la que resulta). Una misma función se puede dar de "
        "tres maneras: con una TABLA de parejas, con una REGLA (una fórmula) o con una "
        "GRÁFICA (las parejas como puntos del plano). En la gráfica, la prueba es "
        "vertical: ninguna línea vertical puede tocar dos puntos."
    ),
    "definition_symbols": [
        {
            "symbol": r"f(x)",
            "reads": "efe de equis",
            "means": "la salida que le toca a x; no es efe por equis",
        },
        {
            "symbol": r"x",
            "reads": "equis, la variable independiente",
            "means": "la entrada: la que tú escoges, como la hora",
        },
        {
            "symbol": r"y=f(x)",
            "reads": "ye igual a efe de equis",
            "means": "la variable dependiente: la que resulta, como la marca",
        },
        {
            "symbol": r"3\mapsto 10",
            "reads": "tres va a diez",
            "means": "a la entrada 3 le toca la salida 10",
        },
        {
            "symbol": r"(x,\,y)",
            "reads": "la pareja equis, ye",
            "means": "un punto de la gráfica: primero la entrada, después la salida",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · De la regla a la tabla",
            "title": "La flecha que sube 3 marcas por hora",
            "statement": (
                "Al empezar, la flecha marca 2 y sube 3 marcas cada hora. Lin lo escribe "
                "como $m(t)=3t+2$, con $t$ en horas. ¿Qué marca tendrá a las 5 horas?"
            ),
            "latex": r"m(t)=3t+2",
            "image_slot": False,
            "steps": [
                "La entrada es la hora t; la salida, la marca m(t).",
                "m(5) se lee «eme de cinco»: la marca que le toca a la hora 5. No es m por 5.",
                "Sustituyo t = 5 en la regla: m(5) = 3 · 5 + 2 = 17.",
                "Hago la tabla para ver la regla entera: t = 0; 1; 2; 3 da m = 2; 5; 8; 11.",
                "Cada hora tiene una marca y solo una: es una función. A las 5 horas, marca 17.",
            ],
            "solution": r"$m(5)=17$",
            "self_explanation": {
                "step_index": 1,
                "prompt": (
                    "¿Por qué $m(5)$ no significa «multiplicar $m$ por 5», si se escribe "
                    "pegado como un producto?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · En una dirección sí, en la otra no",
            "title": "El cuadro de turnos de los vigilantes",
            "statement": (
                "El cuadro del patio dice qué vigilia cubre cada vigilante: Wei la primera, "
                "Mei la segunda y Jun también la segunda. ¿Es una función de vigilante a "
                "vigilia? ¿Y de vigilia a vigilante?"
            ),
            "latex": r"\text{Wei}\mapsto 1,\ \text{Mei}\mapsto 2,\ \text{Jun}\mapsto 2",
            "image_slot": False,
            "steps": [
                "De vigilante a vigilia: pregunto por cada vigilante y cada uno tiene una vigilia.",
                "Que Mei y Jun compartan la segunda no importa: son dos entradas con la misma salida.",
                "Así que de vigilante a vigilia SÍ es función.",
                "De vigilia a vigilante: pregunto por la segunda vigilia y contesta Mei y Jun.",
                "Una entrada con dos salidas: de vigilia a vigilante NO es función.",
            ],
            "solution": (
                "Vigilante → vigilia es función; vigilia → vigilante no lo es. La misma "
                "tabla puede ser función en un sentido y no en el otro."
            ),
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que miró las salidas",
            "statement": (
                "Un aprendiz copia lecturas de la vasija como parejas (hora, marca) y dice "
                "que el registro es una función «porque ninguna marca se repite»:"
            ),
            "latex": r"(1,5),\ (2,7),\ (2,8),\ (3,9)",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/14-alg-n7-china/v01-trampa-columnas.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"\{(1,5),(2,7),(2,8),(3,9)\}\ \text{es función}",
            "error_note": (
                "Miró la columna equivocada. Que las salidas no se repitan no dice nada; lo "
                "que hay que mirar es si alguna entrada aparece con dos salidas, y la hora 2 "
                "aparece con 7 y con 8."
            ),
            "correct_version": {
                "wrong_latex": r"\text{salidas }5,7,8,9\ \text{distintas}\Rightarrow\text{función}",
                "right_latex": r"2\mapsto 7\ \text{y}\ 2\mapsto 8\Rightarrow\text{no es función}",
                "rows": [
                    {
                        "wrong": "Se miran las salidas: si no se repiten, es función",
                        "right": "Se miran las entradas: si una aparece con dos salidas, no lo es",
                    },
                    {
                        "wrong": "Una salida repetida estropea la función",
                        "right": r"Una salida repetida está permitida: $(1,3)$ y $(2,3)$ caben",
                    },
                ],
            },
            "explain_prompt": (
                "Explica qué contestaría este registro si le preguntas por la hora 2, y por "
                "qué eso basta para decir que no es una función."
            ),
            "steps": [
                "Pregunto al registro por cada hora: la 1 contesta 5, la 3 contesta 9.",
                "La hora 2 contesta dos cosas: 7 y 8. El registro duda.",
                "Con una sola entrada que dude, la relación ya no es función.",
                "Regla para no volver a caer: la prueba se hace sobre las ENTRADAS. Las salidas pueden repetirse o no; eso no decide nada.",
            ],
            "solution": (
                "No es función: la hora 2 tiene dos marcas. Mirar si se repiten las salidas "
                "es mirar la columna que no decide."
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
                "statement": r"Con $f(x)=5x-2$, halla $f(3)$.",
                "given_steps": [r"f(3)=5\cdot 3-2"],
                "blanks": [{"id": "P1-b1", "label": r"f(3)=", "answer": "13"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": (r"¿Es función el registro $(0,1),\ (1,3),\ (2,3),\ (4,7)$?"),
                "given_steps": [r"\text{entradas: }0,\ 1,\ 2,\ 4"],
                "blanks": [
                    {
                        "id": "P2-b1",
                        "label": r"\text{entradas con dos salidas}=",
                        "answer": "0",
                    },
                    {
                        "id": "P2-b2",
                        "label": r"\text{veces que sale la marca }3=",
                        "answer": "2",
                    },
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    "Solo el planteamiento: la flecha marca 2 al empezar y sube 4 marcas "
                    "por hora. ¿A qué hora llega a la marca 26?"
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"t=", "answer": "6"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de revisar un registro",
        "intro": (
            r"Registro A: $(1,5),\ (2,5),\ (3,9)$. Registro B: $(1,5),\ (1,6),\ (3,9)$. "
            "Solo uno de los dos es función."
        ),
        "methods": [
            {
                "label": "Método 1 · Buscar salidas repetidas",
                "steps": [
                    r"A:\ 5\ \text{se repite}\Rightarrow\text{¿no es función?}",
                    r"B:\ 5,\ 6,\ 9\ \text{distintas}\Rightarrow\text{¿es función?}",
                    r"\text{las dos conclusiones salen al revés}",
                ],
                "note": "Mira la columna que no decide, y por eso acierta solo por casualidad.",
            },
            {
                "label": "Método 2 · Buscar entradas que duden",
                "steps": [
                    r"A:\ 1\mapsto 5,\ 2\mapsto 5,\ 3\mapsto 9\Rightarrow\text{función}",
                    r"B:\ 1\mapsto 5\ \text{y}\ 1\mapsto 6\Rightarrow\text{no es función}",
                    r"\text{en el plano: una vertical en }x=1\text{ toca dos puntos}",
                ],
                "note": "Pregunta por cada entrada y escucha si contesta una cosa o dos.",
            },
        ],
        "question": "¿Cuál de los dos decide de verdad si un registro es función?",
        "insight": (
            "El segundo. El primero castiga lo que está permitido —dos horas con la misma "
            "marca— y deja pasar lo que está prohibido —una hora con dos marcas—. La "
            "comprobación de este patio es preguntarle al registro por cada entrada: si "
            "alguna contesta dos cosas, no es función. En una gráfica es lo mismo dicho con "
            "una regla: ninguna vertical puede tocar dos puntos."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                "¿Cuál de estos registros (hora, marca) es una función de la hora en la marca?"
            ),
            "options": [
                {
                    "id": "ok",
                    "text": r"$(1,4),\ (2,4),\ (3,6)$",
                    "latex": r"(1,4),\ (2,4),\ (3,6)",
                },
                {
                    "id": "split",
                    "text": r"$(1,4),\ (1,5),\ (2,6)$",
                    "latex": r"(1,4),\ (1,5),\ (2,6)",
                },
                {
                    "id": "double",
                    "text": r"$(2,1),\ (2,3),\ (2,5)$",
                    "latex": r"(2,1),\ (2,3),\ (2,5)",
                },
                {"id": "none", "text": "Ninguno de los tres"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "split": "fb_v01_e1_split",
                "double": "fb_v01_e1_double",
                "none": "fb_v01_e1_none",
            },
            "misconception_by_option": {
                "split": "relacion_uno_a_muchos_es_funcion",
                "double": "relacion_uno_a_muchos_es_funcion",
                "none": "muchos_a_uno_no_es_funcion",
            },
            "hints": {
                "n1": "Pregúntale a cada registro por cada hora.",
                "n2": "Busca una hora que aparezca con dos marcas distintas.",
                "n3": "Que dos horas compartan la marca 4 está permitido.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"Con $g(x)=2x-7$, ¿cuánto vale $g(6)$?",
            "expr": r"g(6)=2\cdot 6-7",
            "answer": "5",
            "hints": {
                "n1": "g(6) es la salida que le toca a la entrada 6.",
                "n2": "Cambia la x por 6 en la regla.",
                "n3": "2 · 6 − 7.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"La flecha sigue la regla $m(t)=3t+4$. ¿A qué hora $t$ llega a la marca 25?"
            ),
            "expr": r"3t+4=25",
            "answer": "7",
            "hints": {
                "n1": "Ahora conoces la salida y buscas la entrada.",
                "n2": "Plantea 3t + 4 = 25.",
                "n3": "3t = 21.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                "«La marca de la flecha depende de las horas que han pasado.» ¿Cuál es la "
                "variable DEPENDIENTE?"
            ),
            "options": [
                {"id": "mark", "text": "La marca de la flecha"},
                {"id": "hours", "text": "Las horas que han pasado"},
                {"id": "both", "text": "Las dos: cada una depende de la otra"},
                {"id": "neither", "text": "Ninguna: las dos son independientes"},
            ],
            "expected": "mark",
            "feedback_by_option": {
                "mark": "correct",
                "hours": "fb_v01_e4_hours",
                "both": "fb_v01_e4_both",
                "neither": "fb_v01_e4_neither",
            },
            "misconception_by_option": {
                "hours": "invierte_variable_dependiente_e_independiente",
                "both": "invierte_variable_dependiente_e_independiente",
                "neither": "invierte_variable_dependiente_e_independiente",
            },
            "hints": {
                "n1": "La frase dice qué depende de qué.",
                "n2": "Lo que tú escoges es la independiente; lo que resulta, la dependiente.",
                "n3": "«La marca depende de las horas.»",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un aprendiz dice: «$(2,1),\ (4,1),\ (6,1)$ no es función, porque todas "
                "las entradas van al mismo número». ¿Tiene razón?"
            ),
            "options": [
                {
                    "id": "no",
                    "text": "No: cada entrada tiene una sola salida, aunque sea la misma",
                },
                {"id": "yes", "text": "Sí: una función no puede repetir la salida"},
                {"id": "yes_rule", "text": "Sí: sin una fórmula no hay función"},
                {"id": "half", "text": "Solo en parte: es función en 2 y 4, pero no en 6"},
            ],
            "expected": "no",
            "feedback_by_option": {
                "no": "correct",
                "yes": "fb_v01_e5_yes",
                "yes_rule": "fb_v01_e5_rule",
                "half": "fb_v01_e5_half",
            },
            "misconception_by_option": {
                "yes": "muchos_a_uno_no_es_funcion",
                "yes_rule": "funcion_solo_si_hay_formula",
                "half": "muchos_a_uno_no_es_funcion",
            },
            "hints": {
                "n1": "Pregúntale al registro por la entrada 2, por la 4 y por la 6.",
                "n2": "Cada una contesta una cosa: 1.",
                "n3": "Ninguna entrada duda. Es una función constante.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                "¿Verdadera o falsa? «Si en un registro ninguna salida se repite, el "
                "registro es una función.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: una entrada puede aparecer con dos salidas distintas",
                },
                {"id": "true", "text": "Verdadera: sin salidas repetidas no hay duda posible"},
                {
                    "id": "true_both",
                    "text": "Verdadera, y si alguna salida se repite ya no es función",
                },
                {
                    "id": "false_table",
                    "text": "Falsa: un registro nunca es función, solo una fórmula",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_v01_e6_trap",
                "true_both": "fb_v01_e6_both",
                "false_table": "fb_v01_e6_table",
            },
            "misconception_by_option": {
                "true": "relacion_uno_a_muchos_es_funcion",
                "true_both": "relacion_uno_a_muchos_es_funcion",
                "false_table": "funcion_solo_si_hay_formula",
            },
            "hints": {
                "n1": "Prueba con el registro (1, 5), (1, 6).",
                "n2": "Las salidas 5 y 6 no se repiten.",
                "n3": "¿Y qué contesta si le preguntas por la entrada 1?",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Lin revisa cuatro registros del patio, siempre como (hora, marca). ¿Cuáles "
                "son una función de la hora? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$(1,3),\ (2,5),\ (3,7)$"},
                {"id": "ok2", "text": r"$(1,6),\ (2,6),\ (3,6)$"},
                {"id": "no1", "text": r"$(1,2),\ (2,4),\ (2,5)$"},
                {"id": "no2", "text": "La hora 4 aparece con las marcas 10 y 11"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "relacion_uno_a_muchos_es_funcion",
                "no2": "relacion_uno_a_muchos_es_funcion",
            },
            "hints": {
                "n1": "En cada registro, pregunta por cada hora.",
                "n2": "Una marca repetida no descarta nada.",
                "n3": "Descarta los que tienen una hora con dos marcas. Son dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Alguna entrada duda?",
        "title": "Lo que se permite y lo que no",
        "intro": (
            "Todas las filas de abajo son registros del patio. La pregunta no es si tienen "
            "salidas repetidas: es si alguna entrada contesta dos cosas."
        ),
        "rows": [
            {
                "name": "Una marca por hora",
                "symbol": r"1\mapsto 4,\ 2\mapsto 7",
                "latex": r"m(t)=3t+1",
                "closed": "yes",
                "note": "Cada hora contesta una sola marca. Es función.",
            },
            {
                "name": "Dos horas, la misma marca",
                "symbol": r"1\mapsto 3,\ 2\mapsto 3",
                "latex": r"(1,3),\ (2,3),\ (3,5)",
                "closed": "yes",
                "note": "Compartir salida está permitido. Sigue siendo función.",
            },
            {
                "name": "Una vigilia, dos marcas",
                "symbol": r"3\mapsto 12,\ 3\mapsto 15",
                "latex": r"(3,12),\ (3,15)",
                "closed": "no",
                "note": "La entrada 3 duda. No es función, aunque ninguna marca se repita.",
            },
            {
                "name": "Siempre la misma marca",
                "symbol": r"f(x)=6",
                "latex": r"(1,6),\ (2,6),\ (3,6)",
                "closed": "yes",
                "note": "Función constante: todas las entradas van a la misma salida.",
            },
            {
                "name": "Vigilia → vigilante",
                "symbol": r"2\mapsto\text{Mei},\ 2\mapsto\text{Jun}",
                "latex": r"\text{vigilante}\mapsto\text{vigilia sí; vigilia}\mapsto\text{vigilante no}",
                "closed": "partial",
                "note": (
                    "El mismo cuadro de turnos es función en un sentido y no en el otro. "
                    "Antes de decidir hay que saber cuál es la entrada: la respuesta depende "
                    "de la dirección, no de la tabla."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **pregunta por cada entrada.** Si alguna contesta dos "
            "cosas, no es función; si todas contestan una, lo es, aunque contesten lo mismo."
        ),
    },
    "abstraction_question": {
        "prompt": (
            "Los tres registros de abajo tienen tres parejas cada uno. ¿Qué distingue al "
            "primero de los otros dos?"
        ),
        "thumbnails": [
            r"(1,8),\ (2,8),\ (3,8)",
            r"(1,8),\ (1,9),\ (3,10)",
            r"(2,8),\ (2,9),\ (2,10)",
        ],
        "options": [
            {
                "id": "inputs",
                "text": "Solo en el primero ninguna entrada aparece con dos salidas",
                "correct": True,
            },
            {
                "id": "outputs",
                "text": "Solo el primero tiene todas las salidas distintas",
                "correct": False,
            },
            {
                "id": "rule",
                "text": "Solo el primero se puede escribir con una fórmula",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "El vigilante sabe que la flecha sigue la regla $m(t)=4t+3$. Lee la marca a "
            "las 2 horas y a las 5 horas. ¿Cuánto suman las dos lecturas?"
        ),
        "polya": {
            "comprender": "Hay que calcular dos salidas de la misma regla y sumarlas.",
            "planear": "Sustituir t = 2 y t = 5 en m(t) = 4t + 3, una por una.",
            "ejecutar": "m(2) = 4 · 2 + 3 = 11 y m(5) = 4 · 5 + 3 = 23. Suman 34.",
            "comprobar": (
                "Cada hora dio una sola marca ✓, y de la hora 2 a la 5 hay 3 horas: "
                "23 − 11 = 12 = 3 · 4 ✓. Suman 34."
            ),
        },
        "prompt": "¿Cuánto suman las dos lecturas?",
        "answer": "34",
        "hints": {
            "n1": "Primero m(2): cambia t por 2.",
            "n2": "Es 11. Ahora m(5).",
            "n3": "11 + 23.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes preguntarle a un registro.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya revisas las entradas antes de llamar función a un registro.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo la prueba de las "
            "entradas antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"Si $y=3x-2$, ¿cuánto vale $y$ cuando $x=5$?",
                "answer": "13",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    "¿En cuál de estos registros cada entrada (el primer número) tiene una "
                    "sola salida (el segundo)?"
                ),
                "options": [
                    {
                        "id": "shared",
                        "text": r"$(2,7),\ (3,7),\ (5,1)$",
                        "latex": r"(2,7),\ (3,7),\ (5,1)",
                    },
                    {
                        "id": "split",
                        "text": r"$(2,7),\ (2,8),\ (5,1)$",
                        "latex": r"(2,7),\ (2,8),\ (5,1)",
                    },
                    {"id": "none", "text": "En ninguno de los dos"},
                ],
                "expected": "shared",
                "misconception_by_option": {
                    "split": "relacion_uno_a_muchos_es_funcion",
                    "none": "muchos_a_uno_no_es_funcion",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    "«Los golpes de tambor de la noche dependen de cuántas vigilias han "
                    "pasado.» ¿Cuál es la variable independiente?"
                ),
                "options": [
                    {"id": "time", "text": "Las vigilias que han pasado"},
                    {"id": "level", "text": "Los golpes de tambor"},
                    {"id": "both", "text": "Las dos a la vez"},
                ],
                "expected": "time",
                "misconception_by_option": {
                    "level": "invierte_variable_dependiente_e_independiente",
                    "both": "invierte_variable_dependiente_e_independiente",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de subir a la muralla.",
            "consolidacion": "Resuelto con ayuda: la prueba de las entradas ya está, falta que salga sola.",
            "sin_ayuda": "Registro revisado. Ninguna entrada te contestó dos cosas sin que lo vieras.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Cada entrada contesta una sola salida.",
        "default": (
            "Pregúntale al registro por cada entrada, una por una: si alguna contesta dos "
            "salidas distintas no es función; si la regla es una fórmula, sustituye la "
            "entrada y calcula la salida."
        ),
        "fb_v01_e1_split": (
            "La hora 1 aparece con 4 y con 5: ese registro duda. Ese es el error de la sala."
        ),
        "fb_v01_e1_double": (
            "La hora 2 contesta tres marcas distintas. Una entrada con varias salidas no es "
            "función."
        ),
        "fb_v01_e1_none": (
            "El primero sí lo es: que las horas 1 y 2 compartan la marca 4 está permitido."
        ),
        "fb_v01_e4_hours": (
            "Las horas son lo que se escoge, la entrada. La que resulta, la que depende, es "
            "la marca."
        ),
        "fb_v01_e4_both": (
            "La frase pone una dirección: la marca depende de las horas. Las horas no "
            "dependen de la marca."
        ),
        "fb_v01_e4_neither": (
            "La frase dice justo lo contrario: una depende de la otra. ¿Cuál es la que " "resulta?"
        ),
        "fb_v01_e5_yes": (
            "Repetir la salida está permitido. Lo prohibido es que una entrada tenga dos "
            "salidas, y aquí cada entrada tiene solo el 1."
        ),
        "fb_v01_e5_rule": (
            "Un registro sin fórmula puede ser función. Además, aquí hay fórmula: $f(x)=1$."
        ),
        "fb_v01_e5_half": (
            "La entrada 6 tiene una sola salida, igual que la 2 y la 4. Ninguna entrada "
            "duda: el registro entero es función."
        ),
        "fb_v01_e6_trap": (
            "El registro $(1,5),\\ (1,6)$ no repite salidas y no es función: la entrada 1 "
            "contesta dos cosas. Las salidas no deciden."
        ),
        "fb_v01_e6_both": (
            "Dos errores juntos: no repetir salidas no basta, y repetirlas no estropea nada. "
            "Lo que decide está en las entradas."
        ),
        "fb_v01_e6_table": (
            "Una tabla puede ser función sin fórmula. La afirmación es falsa por otra razón: "
            "una entrada puede tener dos salidas."
        ),
    },
    "closing": (
        "Ya sabes cuándo un registro es una regla: cada entrada contesta una sola salida. "
        "Las reglas del patio subían siempre lo mismo por hora. En la muralla de la ladera "
        "ese «cuánto sube por cada paso» tiene nombre propio, y hay una manera de "
        "calcularlo que se equivoca muy fácil."
    ),
    "validation_status": "F5_V01_11bloques",
}

"""D01 · El taller de los glifos — la nota al margen no se borra con el factor.

Primera sala de la ciudad de los dos calendarios (México, ciudad maya). Guía: Itzel.
Vocabulario propio: glifo, escriba, pincel, códice, papel de corteza, margen, copia.
Nada de ruedas ni cuentas de días (D02), cacao ni puestos (D03), ni escalones (D04).

Lo que ya traen de Kemet (los campos tras la crecida): simplificar factores que se ven a
simple vista, y que el denominador no puede valer cero. Lo nuevo aquí: abrir numerador y
denominador con la factorización de la caravana de Salim antes de tachar, y escribir las
restricciones (x ≠ …) del denominador ORIGINAL, que siguen en pie aunque el factor que
las produjo ya no se vea.

Error focal: perder la restricción al simplificar. (x² − 9)/(x + 3) y x − 3 dan lo mismo
en todos los valores menos en uno: en x = −3 la primera no existe y la segunda vale −6.
Quien borra la nota cree que son la misma expresión.

Ítems de práctica derivados de Hipertexto 8 U6 p146 (A4a, A4d, A5b: simplificación y
búsqueda del error) y p166 (A5d, A5e). Las restricciones no aparecen en el libro: se
añaden aquí porque son el corazón de la sala.
"""

NODE_ID = "ALG-N4-D01-SIMPLIFICAR-FACTORIZANDO"
CONCEPT_SLUG = "simplificacion_por_factorizacion"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "simplificacion_por_factorizacion",
    "misconception": "olvida_la_restriccion_al_simplificar",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El taller de los glifos · Simplificar factorizando",
    "house": "El taller de los glifos",
    "guide": "Itzel",
    "finish_label": "Salir a la plaza de los dos calendarios",
    "title": "Lo que se tacha desaparece; lo que prohibía, no",
    "intro": (
        "En los campos de Kemet tachabas factores que se veían a simple vista. Aquí los "
        "numeradores y los denominadores llegan como polinomios cerrados, y para encontrar "
        "lo común primero hay que abrirlos, como en la caravana de Salim. Pero tachar tiene "
        "un precio: hay que anotar al margen lo que el factor tachado prohibía."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de mojar el pincel. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"¿Cuánto vale $\dfrac{x^{2}-9}{x+3}$ cuando $x=5$?",
                "answer": "2",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿Cuál es la factorización de $x^{2}-9$?",
                "options": [
                    {"id": "ok", "text": r"$(x+3)(x-3)$", "latex": r"(x+3)(x-3)"},
                    {"id": "sq", "text": r"$(x-3)^{2}$", "latex": r"(x-3)^{2}"},
                    {"id": "none", "text": "No se puede: tiene solo dos términos"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "sq": "abre_la_diferencia_como_cuadrado",
                    "none": "cree_que_dos_terminos_nunca_se_factorizan",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"En $\dfrac{5}{x-2}$, ¿qué valor NO puede tomar $x$?",
                "options": [
                    {"id": "two", "text": r"$x=2$"},
                    {"id": "minus", "text": r"$x=-2$"},
                    {"id": "zero", "text": r"$x=0$"},
                ],
                "expected": "two",
                "misconception_by_option": {
                    "minus": "lee_la_restriccion_con_el_signo_cambiado",
                    "zero": "confunde_x_cero_con_denominador_cero",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/11-alg-n4-mexico/d01-glifos-katia.webp",
        "eyebrow": "KatIA · En el taller de los glifos",
        "title": "La copia que hablaba donde el original callaba",
        "body": (
            "En el taller huele a pigmento. Sobre las mesas se secan hojas de papel de corteza "
            "que, una vez plegadas, forman un códice. Cada escriba copia las cuentas de un "
            "códice viejo a uno nuevo, y Itzel revisa cada copia antes de plegarla.\n\n"
            "Itzel le muestra a KatIA dos hojas:\n\n"
            "«En el códice viejo estaba el glifo $\\dfrac{x^{2}-9}{x+3}$, y al margen, con "
            "pincel fino, decía: aquí $x$ no puede ser −3. El aprendiz lo abrió, tachó lo "
            "común y copió $x-3$. Más corto y más limpio.»\n\n"
            "«Pero no copió el margen. Un lector puso $x=-3$ en la copia y obtuvo −6. En el "
            "original, ese mismo valor deja el denominador en cero: ahí la cuenta no da "
            "nada. La copia contesta una pregunta que el original no tenía permitido "
            "contestar.»"
        ),
        "question": (
            "Si dos expresiones dan lo mismo en casi todos los valores, ¿son la misma " "expresión?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {
                    "id": "margen",
                    "text": "Solo si además dejan de existir en los mismos valores",
                },
                {"id": "casi", "text": "Sí: si coinciden casi siempre, son la misma"},
                {"id": "corta", "text": "Sí, y la más corta es la buena"},
            ],
            "response": (
                "Guarda tu respuesta. Al terminar vas a tener una forma de copiar un glifo "
                "más corto sin que diga nada que el original no decía."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Dos glifos que casi siempre dicen lo mismo",
        "body": (
            "Pon los dos glifos uno al lado del otro y dales valores. Fíjate en el único "
            "valor donde dejan de estar de acuerdo."
        ),
        "cases": [
            {
                "label": "En casi todos los valores",
                "context": r"$x=5$",
                "fraction": r"\dfrac{25-9}{5+3}=\dfrac{16}{8}=2",
                "division": r"x-3=5-3=2",
                "note": (
                    "Coinciden. Y coinciden también en 0, en 1, en 10 y en cualquier otro "
                    "valor que pruebes… salvo uno."
                ),
            },
            {
                "label": "En el valor que anula el denominador",
                "context": r"$x=-3$",
                "fraction": r"\dfrac{9-9}{-3+3}=\dfrac{0}{0}\ \text{no existe}",
                "division": r"x-3=-3-3=-6",
                "note": (
                    "El original no tiene valor; la copia dice −6. Al tachar (x + 3) se "
                    "borró justo el factor que avisaba de ese hueco."
                ),
            },
        ],
        "resolution": (
            "Tachar un factor común no cambia el valor del glifo donde el glifo existe, pero "
            "borra el aviso de dónde no existe. Por eso la copia completa lleva su nota al "
            "margen: $x-3$, con $x\\neq -3$. Las restricciones se leen en el denominador "
            "ORIGINAL ya factorizado, antes de tachar nada, y viajan con el resultado."
        ),
    },
    "definition_title": "Simplificar factorizando, con restricciones",
    "definition_katex": (
        r"\dfrac{A\cdot M}{A\cdot N}=\dfrac{M}{N}" r"\quad\text{con } A\neq 0 \text{ y } N\neq 0"
    ),
    "definition": (
        "Para SIMPLIFICAR una fracción algebraica cuyos términos son polinomios: primero se "
        "FACTORIZAN numerador y denominador por completo; luego se anotan las RESTRICCIONES, "
        "que son los valores que anulan algún factor del denominador original; por último se "
        "tachan los factores comunes enteros. El resultado es igual a la fracción original "
        "solo en los valores permitidos, así que las restricciones forman parte de la "
        "respuesta aunque el factor que las produjo ya no se vea."
    ),
    "definition_symbols": [
        {
            "symbol": r"\dfrac{x^{2}-9}{x+3}",
            "reads": "equis cuadrado menos nueve, sobre equis más tres",
            "means": "el glifo original: su denominador decide las restricciones",
        },
        {
            "symbol": r"\dfrac{(x+3)(x-3)}{x+3}",
            "reads": "equis más tres por equis menos tres, sobre equis más tres",
            "means": "el mismo glifo abierto: ahora se ve qué factor es común",
        },
        {
            "symbol": r"x\neq -3",
            "reads": "equis distinto de menos tres",
            "means": "la nota al margen: el valor que anula el denominador original",
        },
        {
            "symbol": r"x-3,\ \ x\neq -3",
            "reads": "equis menos tres, con equis distinto de menos tres",
            "means": "la copia completa: la expresión y su nota, juntas",
        },
        {
            "symbol": r"\dfrac{3-m}{m-3}=-1",
            "reads": "tres menos eme, sobre eme menos tres, igual a menos uno",
            "means": "factores opuestos: se tachan y dejan un signo menos",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Un glifo con trinomio",
            "title": "Abrir, anotar y después tachar",
            "statement": (
                r"Itzel le da a KatIA el glifo $\dfrac{x^{2}+5x+6}{x^{2}-9}$ para copiarlo "
                "en su forma más corta."
            ),
            "latex": r"\dfrac{x^{2}+5x+6}{x^{2}-9}",
            "image_slot": False,
            "steps": [
                "Abro el numerador: dos números que multiplicados den 6 y sumados 5 son 2 y 3, así que x² + 5x + 6 = (x + 2)(x + 3).",
                "Abro el denominador, que es una diferencia de cuadrados: x² − 9 = (x + 3)(x − 3).",
                "Antes de tachar, anoto al margen: el denominador original se anula en x = −3 y en x = 3.",
                "Tacho el factor común entero, (x + 3), y queda (x + 2)/(x − 3).",
                "Copia completa: (x + 2)/(x − 3), con x ≠ 3 y x ≠ −3.",
            ],
            "solution": (
                r"$\dfrac{x^{2}+5x+6}{x^{2}-9}=\dfrac{x+2}{x-3}$, con $x\neq 3$ y $x\neq -3$"
            ),
            "self_explanation": {
                "step_index": 2,
                "prompt": (
                    "¿Por qué se anota x ≠ −3 ANTES de tachar, si en la copia final el factor "
                    "(x + 3) ya no aparece?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Factores opuestos",
            "title": "Cuando lo común viene al revés",
            "statement": (
                r"Otro glifo: $\dfrac{m^{2}-9}{3-m}$. Arriba aparece $(m-3)$ y abajo "
                r"$(3-m)$. No son iguales… pero tampoco son extraños."
            ),
            "latex": r"\dfrac{m^{2}-9}{3-m}",
            "image_slot": False,
            "steps": [
                "Abro el numerador: m² − 9 = (m − 3)(m + 3).",
                "Anoto al margen: el denominador 3 − m se anula en m = 3.",
                "Escribo el denominador sacando un menos: 3 − m = −(m − 3).",
                "Ahora sí hay un factor común, (m − 3). Lo tacho y el menos se queda: (m + 3)/(−1) = −(m + 3).",
                "Copia completa: −(m + 3), con m ≠ 3.",
            ],
            "solution": r"$\dfrac{m^{2}-9}{3-m}=-(m+3)$, con $m\neq 3$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que copió solo la mitad del margen",
            "statement": (
                r"Un aprendiz copia el glifo $\dfrac{x^{2}-4}{x^{2}-2x}$. Esta vez sí escribe "
                "una nota al margen, y la saca del resultado:"
            ),
            "latex": r"\dfrac{x^{2}-4}{x^{2}-2x}",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/11-alg-n4-mexico/d01-trampa-margen.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"\dfrac{x^{2}-4}{x^{2}-2x}=\dfrac{x+2}{x},\quad x\neq 0",
            "error_note": (
                "Leyó la restricción en el denominador de la copia, x, y no en el del "
                "original, x(x − 2). El factor tachado se llevó consigo el x ≠ 2."
            ),
            "correct_version": {
                "wrong_latex": r"\dfrac{x+2}{x},\quad x\neq 0",
                "right_latex": r"\dfrac{x+2}{x},\quad x\neq 0;\ x\neq 2",
                "rows": [
                    {
                        "wrong": "Las restricciones se leen en el resultado",
                        "right": "Las restricciones se leen en el denominador original, abierto",
                    },
                    {
                        "wrong": "Lo que se tacha deja de importar",
                        "right": "Lo que se tacha deja de verse, pero su prohibición sigue",
                    },
                ],
            },
            "explain_prompt": (
                "Da a x el valor 2 en el glifo original y en la copia del aprendiz. Explica "
                "qué dice cada uno y por qué la copia no puede quedarse así."
            ),
            "steps": [
                "En el original: (4 − 4)/(4 − 4) = 0/0. Ahí el glifo no tiene valor.",
                "En la copia: (2 + 2)/2 = 2. La copia da un número donde el original no daba nada.",
                "Abro el original: (x + 2)(x − 2) / [x(x − 2)]. El denominador se anula en 0 y en 2.",
                "Regla para no volver a caer: las notas se escriben con el original abierto, ANTES de mojar el pincel para tachar.",
            ],
            "solution": (
                "(x² − 4)/(x² − 2x) = (x + 2)/x, con x ≠ 0 y x ≠ 2. La nota al margen no se "
                "copia del resultado: se copia del original."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "La copia va empezada; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Simplifica $\dfrac{x^{2}-25}{x+5}$.",
                "given_steps": [
                    r"\dfrac{(x+5)(x-5)}{x+5}",
                    r"x\neq -5",
                ],
                "blanks": [
                    {
                        "id": "P1-b1",
                        "label": r"\text{copia: }x-\square,\quad \square=",
                        "answer": "5",
                    }
                ],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Simplifica $\dfrac{x^{2}-x-6}{x^{2}-4}$ y anota sus restricciones.",
                "given_steps": [r"\dfrac{(x-3)(x+2)}{(x-2)(x+2)}"],
                "blanks": [
                    {
                        "id": "P2-b1",
                        "label": r"\text{restricciones: }x\neq -2\ \text{y}\ x\neq",
                        "answer": "2",
                    },
                    {
                        "id": "P2-b2",
                        "label": r"\text{número de valores prohibidos}=",
                        "answer": "2",
                    },
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $\dfrac{2x^{2}-8}{x^{2}+4x+4}$. Ábrelo entero "
                    "antes de decidir cuántas notas lleva el margen."
                ),
                "given_steps": [],
                "blanks": [
                    {
                        "id": "P3-b1",
                        "label": r"\text{número de valores prohibidos}=",
                        "answer": "1",
                    }
                ],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de escribir la nota al margen",
        "intro": (
            r"$\dfrac{x^{2}-4}{x^{2}-2x}$. Las dos llegan a la misma copia, "
            r"$\dfrac{x+2}{x}$; solo una llega a la nota completa."
        ),
        "methods": [
            {
                "label": "Método 1 · Mirar la copia terminada",
                "steps": [
                    r"\dfrac{x+2}{x}",
                    r"\text{denominador de la copia: }x",
                    r"x\neq 0",
                ],
                "note": "Rápido, y en muchos glifos acierta. Aquí se le escapa el 2.",
            },
            {
                "label": "Método 2 · Mirar el original abierto",
                "steps": [
                    r"x^{2}-2x=x(x-2)",
                    r"x=0\ \text{o}\ x-2=0",
                    r"x\neq 0;\ x\neq 2",
                ],
                "note": "Encuentra todas, también las del factor que después se tacha.",
            },
        ],
        "question": "¿Cuál de los dos encuentra siempre todas las restricciones?",
        "insight": (
            "El segundo. La copia ya no tiene el factor tachado, así que no puede avisar de "
            "lo que ese factor prohibía. Mirar la copia solo acierta cuando no se tachó nada "
            "del denominador. Por eso en este taller la nota se escribe con el original "
            "abierto y ANTES de tachar: es la única hoja donde todavía están todos los "
            "factores."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuál es la copia COMPLETA de $\dfrac{x^{2}-16}{x+4}$?",
            "options": [
                {"id": "full", "text": r"$x-4$, con $x\neq -4$", "latex": r"x-4,\ x\neq -4"},
                {"id": "bare", "text": r"$x-4$", "latex": r"x-4"},
                {"id": "sign", "text": r"$x+4$, con $x\neq 4$", "latex": r"x+4,\ x\neq 4"},
                {"id": "terms", "text": r"$x^{2}-4$", "latex": r"x^{2}-4"},
            ],
            "expected": "full",
            "feedback_by_option": {
                "full": "correct",
                "bare": "fb_d01_e1_bare",
                "sign": "fb_d01_e1_sign",
                "terms": "fb_d01_e1_terms",
            },
            "misconception_by_option": {
                "bare": "olvida_la_restriccion_al_simplificar",
                "sign": "lee_la_restriccion_con_el_signo_cambiado",
                "terms": "cancelacion_en_suma",
            },
            "hints": {
                "n1": "Abre el numerador: es una diferencia de cuadrados.",
                "n2": "x² − 16 = (x + 4)(x − 4). ¿Qué valor anula el denominador original?",
                "n3": "La copia es x − 4, y la nota sale de x + 4 = 0.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"¿Cuántos valores de $x$ prohíbe la nota al margen de "
                r"$\dfrac{x^{2}+3x}{x^{2}-9}$?"
            ),
            "expr": r"x^{2}-9=0",
            "answer": "2",
            "hints": {
                "n1": "Las restricciones salen del denominador original, no de la copia.",
                "n2": "Abre x² − 9 en dos factores.",
                "n3": "Cada factor del denominador se anula en un valor distinto.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"Al simplificar $\dfrac{x^{2}-x-12}{x^{2}-16}$ queda $\dfrac{x+a}{x+b}$. "
                r"¿Cuánto vale $a+b$?"
            ),
            "expr": r"\dfrac{x^{2}-x-12}{x^{2}-16}=\dfrac{x+a}{x+b}",
            "answer": "7",
            "hints": {
                "n1": "Abre el trinomio: dos números que multiplicados den −12 y sumados −1.",
                "n2": "x² − x − 12 = (x − 4)(x + 3) y x² − 16 = (x − 4)(x + 4).",
                "n3": "Tacha (x − 4): queda (x + 3)/(x + 4).",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿A qué se simplifica $\dfrac{5-x}{x-5}$?",
            "options": [
                {"id": "minus", "text": r"$-1$, con $x\neq 5$"},
                {"id": "plus", "text": r"$1$, con $x\neq 5$"},
                {"id": "zero", "text": r"$0$"},
                {"id": "none", "text": "No se simplifica: los factores son distintos"},
            ],
            "expected": "minus",
            "feedback_by_option": {
                "minus": "correct",
                "plus": "fb_d01_e4_plus",
                "zero": "fb_d01_e4_zero",
                "none": "fb_d01_e4_none",
            },
            "misconception_by_option": {
                "plus": "ignora_el_signo_de_los_factores_opuestos",
                "zero": "cancelar_completo_da_cero",
                "none": "ignora_el_signo_de_los_factores_opuestos",
            },
            "hints": {
                "n1": "Saca un menos del numerador: 5 − x = −(x − 5).",
                "n2": "Ahora arriba y abajo hay un (x − 5).",
                "n3": "Al tachar, el menos se queda.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un escriba copia: $\dfrac{3x-6}{x^{2}-4}=\dfrac{3}{x+2}$, con "
                r"$x\neq -2$. ¿Qué le dice Itzel?"
            ),
            "options": [
                {
                    "id": "missing",
                    "text": r"Falta $x\neq 2$: el factor $(x-2)$ estaba en el denominador original",
                },
                {
                    "id": "fine",
                    "text": r"Está completa: $x\neq -2$ es la única que se ve en la copia",
                },
                {"id": "wrong", "text": r"Tachó mal: la copia debía ser $\dfrac{3}{x-2}$"},
                {"id": "zero", "text": r"Falta $x\neq 0$"},
            ],
            "expected": "missing",
            "feedback_by_option": {
                "missing": "correct",
                "fine": "fb_d01_e5_fine",
                "wrong": "fb_d01_e5_wrong",
                "zero": "fb_d01_e5_zero",
            },
            "misconception_by_option": {
                "fine": "olvida_la_restriccion_al_simplificar",
                "wrong": "tacha_el_factor_equivocado",
                "zero": "confunde_x_cero_con_denominador_cero",
            },
            "hints": {
                "n1": "Abre el original entero: 3x − 6 y x² − 4.",
                "n2": "3(x − 2) arriba y (x + 2)(x − 2) abajo.",
                "n3": "¿En qué valores se anula (x + 2)(x − 2)?",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                r"¿Verdadera o falsa? «Como $\dfrac{x^{2}-9}{x+3}=x-3$, las dos expresiones "
                r"valen lo mismo también cuando $x=-3$.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": "Falsa: en x = −3 la primera no tiene valor",
                },
                {"id": "true", "text": "Verdadera: si son iguales, son iguales siempre"},
                {"id": "true_six", "text": "Verdadera: las dos valen −6"},
                {
                    "id": "false_never",
                    "text": "Falsa: simplificar cambia el valor en todos los puntos",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_d01_e6_trap",
                "true_six": "fb_d01_e6_six",
                "false_never": "fb_d01_e6_never",
            },
            "misconception_by_option": {
                "true": "olvida_la_restriccion_al_simplificar",
                "true_six": "olvida_la_restriccion_al_simplificar",
                "false_never": "cree_que_simplificar_cambia_el_valor",
            },
            "hints": {
                "n1": "Pon x = −3 en el glifo original, sin simplificar.",
                "n2": "Arriba queda 9 − 9 y abajo −3 + 3.",
                "n3": "0/0 no es un número. En la copia, en cambio, sale −6.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                r"Itzel revisa cuatro copias. ¿Cuáles deben llevar la nota $x\neq 1$ al "
                "margen? Marca todas las que apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"$\dfrac{x^{2}-1}{x-1}=x+1$"},
                {"id": "ok2", "text": r"$\dfrac{x-1}{x^{2}-x}=\dfrac{1}{x}$"},
                {"id": "no1", "text": r"$\dfrac{x^{2}-1}{x+1}=x-1$"},
                {"id": "no2", "text": r"$\dfrac{x^{2}-1}{x^{2}+2x+1}=\dfrac{x-1}{x+1}$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "lee_la_restriccion_en_el_factor_de_arriba",
                "no2": "lee_la_restriccion_en_el_factor_de_arriba",
            },
            "hints": {
                "n1": "La nota x ≠ 1 sale de un factor (x − 1) en el DENOMINADOR original.",
                "n2": "Abre los cuatro denominadores: x − 1, x(x − 1), x + 1 y (x + 1)².",
                "n3": "Un (x − 1) en el numerador no prohíbe nada. Son dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿La nota al margen está completa?",
        "title": "La copia más corta y lo que no puede olvidar",
        "intro": (
            "En todas las filas la copia es correcta donde el original existe. La pregunta es "
            "si el margen dice todo lo que el original prohibía."
        ),
        "rows": [
            {
                "name": "Diferencia de cuadrados con su nota",
                "symbol": r"x-3,\ x\neq -3",
                "latex": r"\dfrac{x^{2}-9}{x+3}=x-3,\ \ x\neq -3",
                "closed": "yes",
                "note": "El único valor que anulaba el original quedó anotado.",
            },
            {
                "name": "La misma copia sin margen",
                "symbol": r"x-3",
                "latex": r"\dfrac{x^{2}-9}{x+3}=x-3",
                "closed": "no",
                "note": "En x = −3 la copia dice −6 y el original no dice nada.",
            },
            {
                "name": "Nota leída en la copia",
                "symbol": r"\dfrac{x+2}{x},\ x\neq 0",
                "latex": r"\dfrac{x^{2}-4}{x^{2}-2x}=\dfrac{x+2}{x},\ \ x\neq 0",
                "closed": "no",
                "note": "El factor tachado, (x − 2), se llevó el x ≠ 2 que también debía ir.",
            },
            {
                "name": "Factor repetido",
                "symbol": r"\dfrac{x}{x+2},\ x\neq -2",
                "latex": r"\dfrac{x^{2}+2x}{x^{2}+4x+4}=\dfrac{x}{x+2},\ \ x\neq -2",
                "closed": "yes",
                "note": (
                    "Abajo hay (x + 2)², pero es un solo valor prohibido: el margen lleva "
                    "una sola nota."
                ),
            },
            {
                "name": "Factores opuestos",
                "symbol": r"-(m+3),\ m\neq 3",
                "latex": r"\dfrac{m^{2}-9}{3-m}=-(m+3),\ \ m\neq 3",
                "closed": "yes",
                "note": "Al tachar (m − 3) con (3 − m) queda un menos, y la nota sigue.",
            },
            {
                "name": "Glifo de una medida",
                "symbol": r"x-3,\ x\neq -3",
                "latex": r"\dfrac{x^{2}-9}{x+3}\ \text{con }x>0\text{, una longitud}",
                "closed": "partial",
                "note": (
                    "Si x mide algo, ya es positiva y nunca llega a −3: la nota se cumple "
                    "sola. Sigue siendo parte de la respuesta, aunque en este problema no "
                    "estorbe. Que una restricción no se use no significa que no exista."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **abre el original, anota el margen, y solo entonces "
            "tacha.** El factor tachado deja de verse; lo que prohibía, no."
        ),
    },
    "abstraction_question": {
        "prompt": (
            "Las tres copias de abajo están completas. ¿Qué hizo el escriba igual en las tres?"
        ),
        "thumbnails": [
            r"\dfrac{x^{2}+5x+6}{x^{2}-9}=\dfrac{x+2}{x-3},\ x\neq\pm 3",
            r"\dfrac{x^{2}-4}{x^{2}-2x}=\dfrac{x+2}{x},\ x\neq 0;\ x\neq 2",
            r"\dfrac{m^{2}-9}{3-m}=-(m+3),\ m\neq 3",
        ],
        "options": [
            {
                "id": "original",
                "text": (
                    "Sacó las restricciones del denominador original abierto, antes de tachar"
                ),
                "correct": True,
            },
            {
                "id": "copy",
                "text": "Sacó las restricciones del denominador de la copia",
                "correct": False,
            },
            {
                "id": "short",
                "text": "Dejó la copia con el menor número posible de notas",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            r"Itzel le pide a KatIA la copia de $\dfrac{x^{2}-7x+12}{x^{2}-x-6}$ con su "
            "margen completo. ¿Cuánto suman los valores que $x$ no puede tomar?"
        ),
        "polya": {
            "comprender": (
                "Hay que hallar todos los valores prohibidos del glifo original y sumarlos, "
                "no solo los que se vean en la copia."
            ),
            "planear": "Abrir los dos trinomios y leer las restricciones antes de tachar.",
            "ejecutar": (
                "Arriba (x − 3)(x − 4), abajo (x − 3)(x + 2). El original se anula en x = 3 y "
                "en x = −2. Copia: (x − 4)/(x + 2)."
            ),
            "comprobar": (
                "Si solo hubiera mirado la copia, tendría −2 y olvidaría el 3. Suma: "
                "3 + (−2) = 1 ✓."
            ),
        },
        "prompt": "¿Cuánto suman los valores prohibidos?",
        "answer": "1",
        "hints": {
            "n1": "Abre el denominador original: dos números que multiplicados den −6 y sumados −1.",
            "n2": "x² − x − 6 = (x − 3)(x + 2). ¿Qué valores lo anulan?",
            "n3": "3 + (−2).",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes copiar un glifo con su margen.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya escribes la nota al margen antes de tachar.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo las restricciones "
            "antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuánto vale $\dfrac{x^{2}-16}{x+4}$ cuando $x=7$?",
                "answer": "3",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuál es la factorización de $x^{2}-16$?",
                "options": [
                    {"id": "ok", "text": r"$(x+4)(x-4)$", "latex": r"(x+4)(x-4)"},
                    {"id": "sq", "text": r"$(x-4)^{2}$", "latex": r"(x-4)^{2}"},
                    {"id": "none", "text": "No se puede: tiene solo dos términos"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "sq": "abre_la_diferencia_como_cuadrado",
                    "none": "cree_que_dos_terminos_nunca_se_factorizan",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"En $\dfrac{7}{x-6}$, ¿qué valor NO puede tomar $x$?",
                "options": [
                    {"id": "six", "text": r"$x=6$"},
                    {"id": "minus", "text": r"$x=-6$"},
                    {"id": "zero", "text": r"$x=0$"},
                ],
                "expected": "six",
                "misconception_by_option": {
                    "minus": "lee_la_restriccion_con_el_signo_cambiado",
                    "zero": "confunde_x_cero_con_denominador_cero",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de salir a la plaza.",
            "consolidacion": "Resuelto con ayuda: el margen ya se escribe, falta que salga solo.",
            "sin_ayuda": "Copia aprobada. Ningún glifo salió sin su nota al margen.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. La copia y su margen dicen lo mismo que el original.",
        "default": (
            "Abre el denominador ORIGINAL y anota qué valores lo anulan antes de tachar: esa "
            "nota se queda en la copia aunque el factor desaparezca."
        ),
        "fb_d01_e1_bare": (
            "La expresión está bien, pero la copia no está completa: sin x ≠ −4, en ese valor "
            "dirías −8 donde el original no tiene valor. Ese es el error de la sala."
        ),
        "fb_d01_e1_sign": (
            "Al abrir, x² − 16 = (x + 4)(x − 4): lo que se tacha es (x + 4) y queda x − 4. "
            "Y x + 4 se anula en −4, no en 4."
        ),
        "fb_d01_e1_terms": (
            "Ahí se dividió término a término, 16 entre 4. Solo se tachan factores que "
            "multiplican a todo: primero hay que abrir el numerador."
        ),
        "fb_d01_e4_plus": (
            "5 − x y x − 5 no son iguales: son opuestos. 5 − x = −(x − 5), así que al tachar "
            "queda un menos. Prueba con x = 3: 2/(−2) = −1."
        ),
        "fb_d01_e4_zero": (
            "Tachar un factor completo deja 1 (o −1), no 0: lo tachado es una división, no "
            "una resta."
        ),
        "fb_d01_e4_none": (
            "Sí se simplifica: 5 − x es el mismo factor que x − 5 con el signo cambiado. "
            "Saca el menos y aparece lo común."
        ),
        "fb_d01_e5_fine": (
            "La copia 3/(x + 2) es correcta, pero el margen no: el original tenía (x − 2) "
            "abajo, y en x = 2 se anulaba. Ese valor sigue prohibido."
        ),
        "fb_d01_e5_wrong": (
            "Lo que se tacha es el factor que está arriba Y abajo: 3(x − 2) arriba, "
            "(x + 2)(x − 2) abajo. Es (x − 2), así que queda 3/(x + 2)."
        ),
        "fb_d01_e5_zero": (
            "El denominador (x + 2)(x − 2) en x = 0 vale −4, que no es cero. Las "
            "restricciones salen de lo que anula el denominador, no de la letra sola."
        ),
        "fb_d01_e6_trap": (
            "Son iguales donde el original existe. En x = −3 el original da 0/0 y la copia "
            "da −6: por eso la copia lleva x ≠ −3."
        ),
        "fb_d01_e6_six": (
            "La copia vale −6, sí, pero el original en x = −3 queda 0/0, que no es −6 ni "
            "ningún otro número."
        ),
        "fb_d01_e6_never": (
            "Simplificar no cambia el valor donde el glifo existe: en x = 5 los dos dan 2, en "
            "x = 0 los dos dan −3. Solo difieren en el valor prohibido."
        ),
    },
    "closing": (
        "Ya sabes abrir un glifo, tachar lo común y dejar el margen completo. En la plaza de "
        "al lado hay dos cuentas que avanzan a ritmos distintos y que tarde o temprano "
        "vuelven a coincidir. Para saber cuándo, hace falta algo que ya conoces de Esparta, "
        "ahora con polinomios."
    ),
    "validation_status": "F5_D01_11bloques",
}

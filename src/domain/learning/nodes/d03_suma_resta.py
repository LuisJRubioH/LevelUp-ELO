"""D03 · El mercado del cacao — lo que se devuelve se devuelve entero.

Tercera sala de la ciudad de los dos calendarios (México, ciudad maya). Guía: Itzel.
Vocabulario propio: cacao, almendra, puesto, vendedora, carga, saldo, trato.
Nada de glifos ni pinceles (D01), ruedas ni cuentas de días (D02), ni escalones (D04).

En Kemet (el canal madre) se sumaban fracciones con el mismo denominador o con
denominadores numéricos. Aquí los denominadores son polinomios: el denominador común es el
MCM de la plaza de los dos calendarios, y cada fracción se amplifica por lo que le falta
para llegar a él.

Error focal: no distribuir el menos al restar fracciones. En
(x + 3)/(x − 1) − (x − 2)/(x − 1) el menos resta TODO el segundo numerador; quien escribe
x + 3 − x − 2 solo le restó la x y al 2 le cambió el papel. La comprobación propia de la
sala es probar con un número que no anule ningún denominador.

La ambientación del cacao como medio de pago en los mercados mesoamericanos es un dato
documentado; no se afirma ningún precio ni equivalencia concreta.

Ítems de práctica derivados de Hipertexto 8 U6 p151 (A4e, A4f, A4g), p153 (A1a, A1d) y
p166 (A6a).
"""

NODE_ID = "ALG-N4-D03-SUMA-RESTA"
CONCEPT_SLUG = "suma_y_resta_con_denominador_polinomial"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "suma_y_resta_con_denominador_polinomial",
    "misconception": "no_distribuye_el_menos_al_restar_fracciones",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "El mercado del cacao · Suma y resta de fracciones algebraicas",
    "house": "El mercado del cacao",
    "guide": "Itzel",
    "finish_label": "Subir a la escalinata del templo",
    "title": "El menos de la resta se lleva todo el numerador",
    "intro": (
        "En el canal madre de Kemet juntabas partes del mismo reparto. Aquí los repartos "
        "llegan con denominadores polinomiales distintos, y para juntarlos usas el MCM de la "
        "plaza. Sumar sale casi solo. El peligro está en restar: lo que se devuelve en un "
        "trato se devuelve entero."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas antes de abrir el puesto. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": (
                    r"Completa: $\dfrac{1}{4}+\dfrac{1}{6}=\dfrac{\square}{12}$. "
                    r"¿Cuánto vale $\square$?"
                ),
                "answer": "5",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": r"¿A qué equivale $7-(2-x)$?",
                "options": [
                    {"id": "ok", "text": r"$5+x$", "latex": r"5+x"},
                    {"id": "first", "text": r"$5-x$", "latex": r"5-x"},
                    {"id": "flip", "text": r"$9+x$", "latex": r"9+x"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "first": "el_menos_solo_afecta_al_primero",
                    "flip": "cambia_mal_el_signo_al_quitar_parentesis",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    r"¿Cuál es el denominador común más pequeño de $\dfrac{1}{x+2}$ y "
                    r"$\dfrac{1}{x-2}$?"
                ),
                "options": [
                    {"id": "ok", "text": r"$(x+2)(x-2)$", "latex": r"(x+2)(x-2)"},
                    {"id": "sum", "text": r"$2x$", "latex": r"2x"},
                    {"id": "sq", "text": r"$(x+2)^{2}(x-2)^{2}$", "latex": r"(x+2)^{2}(x-2)^{2}"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "sum": "suma_numeradores_y_denominadores",
                    "sq": "mcm_polinomios_repite_factores_comunes",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/11-alg-n4-mexico/d03-cacao-katia.webp",
        "eyebrow": "KatIA · En el mercado del cacao",
        "title": "El saldo que se quedó corto",
        "body": (
            "El mercado ocupa toda la explanada baja. Entre los puestos se paga con almendras "
            "de cacao, y cada vendedora lleva en una tablilla lo que entra y lo que sale, como "
            "fracciones de una carga.\n\n"
            "Itzel le enseña a KatIA la tablilla de una vendedora:\n\n"
            "«Esta mañana entró $\\dfrac{x+3}{x-1}$ de carga y en un trato devolvió "
            "$\\dfrac{x-2}{x-1}$. Su ayudante anotó el saldo: $x+3-x-2$ arriba, o sea "
            "$\\dfrac{1}{x-1}$.»\n\n"
            "«Al cerrar, contaron las almendras con el número de ese día. Había cinco veces "
            "más de lo que decía la tablilla. Las almendras no estaban mal contadas: el saldo "
            "sí.»"
        ),
        "question": (
            "Cuando se devuelve $\\dfrac{x-2}{x-1}$, ¿qué parte del numerador se está "
            "devolviendo?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "todo", "text": "Todo: la x y también el −2"},
                {"id": "x", "text": "Solo la x: el −2 ya trae su signo"},
                {"id": "depende", "text": "Depende de si los denominadores son iguales"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una prueba de un minuto para "
                "saber si un saldo cuadra, sin volver a hacer la cuenta."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Probar el saldo con el número del día",
        "body": (
            "Una cuenta con letras tiene que funcionar para cualquier número que no anule un "
            "denominador. Así que se puede probar con uno."
        ),
        "cases": [
            {
                "label": "El saldo del ayudante",
                "context": r"$x=3$",
                "fraction": r"\dfrac{6}{2}-\dfrac{1}{2}=\dfrac{5}{2}",
                "division": r"\dfrac{1}{x-1}=\dfrac{1}{2}",
                "note": (
                    "La cuenta de verdad da 5/2 y la tablilla 1/2. No es un error de "
                    "redondeo: el −2 que se devolvía se sumó."
                ),
            },
            {
                "label": "El saldo con paréntesis",
                "context": r"$\begin{aligned}&(x+3)-(x-2)\\&=x+3-x+2\\&=5\end{aligned}$",
                "fraction": r"\dfrac{5}{x-1}",
                "division": r"x=3\ \Rightarrow\ \dfrac{5}{2}",
                "note": (
                    "Ahora coincide. El paréntesis obliga a que el menos llegue a los dos "
                    "términos: −x y +2."
                ),
            },
        ],
        "resolution": (
            "El menos que hay delante de una fracción resta su numerador ENTERO. Por eso, "
            "antes de quitar nada, el numerador que se resta se escribe entre paréntesis. Y "
            "cuando los denominadores no son iguales, primero se llevan todos al MCM: cada "
            "fracción se multiplica, arriba y abajo, por lo que le falta a su denominador "
            "para llegar a él."
        ),
    },
    "definition_title": "Suma y resta de fracciones algebraicas",
    "definition_katex": (
        r"\dfrac{A}{P}-\dfrac{B}{Q}=\dfrac{A\cdot q-(B\cdot p)}{M}"
        r"\qquad M=\text{MCM}(P,Q)=P\cdot q=Q\cdot p"
    ),
    "definition": (
        "Para SUMAR o RESTAR fracciones algebraicas: se factorizan los denominadores y se "
        "busca su MCM, que será el denominador común; cada fracción se AMPLIFICA, arriba y "
        "abajo, por el factor que le falta a su denominador para llegar al MCM; se suman o "
        "se restan los numeradores, con el numerador que se resta ENTRE PARÉNTESIS, y se "
        "simplifica si se puede. Las restricciones son las de todos los denominadores "
        "originales."
    ),
    "definition_symbols": [
        {
            "symbol": r"M=\text{MCM}(P,Q)",
            "reads": "eme igual al mínimo común múltiplo de pe y cu",
            "means": "el denominador común más pequeño, el de la plaza de los dos calendarios",
        },
        {
            "symbol": r"q=\dfrac{M}{P}",
            "reads": "cu igual a eme sobre pe",
            "means": "lo que le falta al primer denominador para llegar a M",
        },
        {
            "symbol": r"\dfrac{A\cdot q}{P\cdot q}",
            "reads": "a por cu, sobre pe por cu",
            "means": "amplificar: arriba y abajo por lo mismo, así que la fracción no cambia",
        },
        {
            "symbol": r"-(B\cdot p)",
            "reads": "menos, abre paréntesis, be por pe, cierra paréntesis",
            "means": "el menos resta el numerador entero: por eso va entre paréntesis",
        },
        {
            "symbol": r"x=3",
            "reads": "equis igual a tres",
            "means": "un número de prueba que no anula ningún denominador, para comprobar el saldo",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Una suma con denominadores distintos",
            "title": "Llevar las dos al MCM",
            "statement": (
                r"Una vendedora junta dos entradas: $\dfrac{x}{x^{2}-4}+\dfrac{1}{x+2}$."
            ),
            "latex": r"\dfrac{x}{x^{2}-4}+\dfrac{1}{x+2}",
            "image_slot": False,
            "steps": [
                "Abro los denominadores: x² − 4 = (x + 2)(x − 2) y x + 2.",
                "MCM = (x + 2)(x − 2). A la primera no le falta nada; a la segunda le falta (x − 2).",
                "Amplifico la segunda arriba y abajo: 1/(x + 2) = (x − 2)/((x + 2)(x − 2)).",
                "Sumo los numeradores: x + (x − 2) = 2x − 2 = 2(x − 1).",
                "Saldo: 2(x − 1)/((x + 2)(x − 2)), con x ≠ 2 y x ≠ −2. Pruebo x = 3: 3/5 + 1/5 = 4/5, y 2 · 2/(5 · 1) = 4/5 ✓.",
            ],
            "solution": (
                r"$\dfrac{x}{x^{2}-4}+\dfrac{1}{x+2}=\dfrac{2(x-1)}{(x+2)(x-2)}$, con "
                r"$x\neq\pm 2$"
            ),
            "self_explanation": {
                "step_index": 2,
                "prompt": (
                    "¿Por qué hay que multiplicar por (x − 2) también el numerador de la "
                    "segunda fracción, y no solo su denominador?"
                ),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Una resta",
            "title": "El paréntesis antes que nada",
            "statement": (r"Ahora un trato con devolución: $\dfrac{x+5}{x^{2}-9}-\dfrac{1}{x-3}$."),
            "latex": r"\dfrac{x+5}{x^{2}-9}-\dfrac{1}{x-3}",
            "image_slot": False,
            "steps": [
                "Abro: x² − 9 = (x − 3)(x + 3). MCM = (x − 3)(x + 3).",
                "A la segunda le falta (x + 3): 1/(x − 3) = (x + 3)/((x − 3)(x + 3)).",
                "Resto con el segundo numerador entre paréntesis: (x + 5) − (x + 3).",
                "Quito el paréntesis repartiendo el menos: x + 5 − x − 3 = 2.",
                "Saldo: 2/((x − 3)(x + 3)), con x ≠ ±3. Pruebo x = 0: 5/(−9) − 1/(−3) = −2/9, y 2/(−9) = −2/9 ✓.",
            ],
            "solution": (
                r"$\dfrac{x+5}{x^{2}-9}-\dfrac{1}{x-3}=\dfrac{2}{(x-3)(x+3)}$, con " r"$x\neq\pm 3$"
            ),
        },
        {
            "eyebrow": "Trampa común",
            "title": "El ayudante que devolvió solo la mitad",
            "statement": (
                r"El ayudante de la tablilla anota otro trato: "
                r"$\dfrac{3}{x-2}-\dfrac{x+1}{x^{2}-2x}$. Lleva bien las dos al MCM y "
                "escribe:"
            ),
            "latex": r"\dfrac{3}{x-2}-\dfrac{x+1}{x^{2}-2x}",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/11-alg-n4-mexico/d03-trampa-tablilla.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"\dfrac{3x-x+1}{x(x-2)}=\dfrac{2x+1}{x(x-2)}",
            "error_note": (
                "El MCM y la amplificación están bien. Pero al restar x + 1 solo le quitó la "
                "x: el +1 lo dejó sumando."
            ),
            "correct_version": {
                "wrong_latex": r"3x-x+1",
                "right_latex": r"3x-(x+1)=3x-x-1",
                "rows": [
                    {
                        "wrong": "El menos va con el primer término",
                        "right": "El menos va con todo el numerador que se resta",
                    },
                    {
                        "wrong": "Repaso la cuenta y me sale igual",
                        "right": "Pruebo con un número y lo comparo con el original",
                    },
                ],
            },
            "explain_prompt": (
                "Prueba con x = 3 en el trato original y en el saldo del ayudante. Explica qué "
                "término cambió de signo sin permiso."
            ),
            "steps": [
                "Original con x = 3: 3/1 − 4/3 = 5/3.",
                "Saldo del ayudante con x = 3: (6 + 1)/(3 · 1) = 7/3. No cuadra.",
                "Con paréntesis: 3x − (x + 1) = 2x − 1, y con x = 3 el saldo da 5/(3 · 1) = 5/3 ✓.",
                "Regla para no volver a caer: el numerador que se resta entra entre paréntesis, siempre, aunque parezca que sobra.",
            ],
            "solution": (
                "3/(x − 2) − (x + 1)/(x² − 2x) = (2x − 1)/(x(x − 2)), con x ≠ 0 y x ≠ 2. Lo que "
                "se devuelve se devuelve entero."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "El saldo va empezado; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Resta $\dfrac{x+4}{x-1}-\dfrac{x+2}{x-1}$.",
                "given_steps": [r"\dfrac{(x+4)-(x+2)}{x-1}", r"\dfrac{x+4-x-2}{x-1}"],
                "blanks": [
                    {
                        "id": "P1-b1",
                        "label": r"\text{numerador del saldo}=",
                        "answer": "2",
                    }
                ],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Suma $\dfrac{1}{x}+\dfrac{1}{x+1}$.",
                "given_steps": [r"\text{MCM}=x(x+1)"],
                "blanks": [
                    {
                        "id": "P2-b1",
                        "label": r"\text{coeficiente de }x\text{ en el numerador}=",
                        "answer": "2",
                    },
                    {
                        "id": "P2-b2",
                        "label": r"\text{término independiente del numerador}=",
                        "answer": "1",
                    },
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: $\dfrac{a-1}{6a+6}-\dfrac{a+3}{9a+9}$. Abre los "
                    "denominadores y no olvides a quién afecta el menos."
                ),
                "given_steps": [],
                "blanks": [
                    {
                        "id": "P3-b1",
                        "label": r"\text{término independiente del numerador}=",
                        "answer": "-9",
                    }
                ],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de comprobar un saldo",
        "intro": (
            r"$\dfrac{x+3}{x-1}-\dfrac{x-2}{x-1}$, y el ayudante dice $\dfrac{1}{x-1}$. Las "
            "dos comprobaciones revisan el saldo; solo una lo pilla."
        ),
        "methods": [
            {
                "label": "Método 1 · Repasar la cuenta",
                "steps": [
                    r"x+3-x-2",
                    r"=1",
                    r"\dfrac{1}{x-1}\ \checkmark",
                ],
                "note": "Repasar con los mismos ojos repite el mismo olvido: el error sale dos veces igual.",
            },
            {
                "label": "Método 2 · Probar con un número",
                "steps": [
                    r"x=3\ \Rightarrow\ \dfrac{6}{2}-\dfrac{1}{2}=\dfrac{5}{2}",
                    r"\dfrac{1}{3-1}=\dfrac{1}{2}",
                    r"\dfrac{5}{2}\neq\dfrac{1}{2}\ \Rightarrow\ \text{el saldo no cuadra}",
                ],
                "note": "No depende de cómo se hizo la cuenta: compara contra el original.",
            },
        ],
        "question": "¿Cuál de las dos detecta un menos que no llegó a todo el numerador?",
        "insight": (
            "La segunda. Repasar la cuenta vuelve a pasar por el mismo sitio donde se olvidó "
            "el paréntesis, así que da el mismo resultado. Probar con un número, uno que no "
            "anule ningún denominador, compara el saldo con el trato original sin pasar por "
            "tu cuenta. Si no coinciden, hay un error; si coinciden en dos números distintos, "
            "es muy poco probable que lo haya."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuánto es $\dfrac{x+3}{x-1}-\dfrac{x-2}{x-1}$?",
            "options": [
                {"id": "ok", "text": r"$\dfrac{5}{x-1}$", "latex": r"\dfrac{5}{x-1}"},
                {"id": "half", "text": r"$\dfrac{1}{x-1}$", "latex": r"\dfrac{1}{x-1}"},
                {"id": "dens", "text": r"$\dfrac{5}{2x-2}$", "latex": r"\dfrac{5}{2x-2}"},
                {"id": "add", "text": r"$\dfrac{2x+1}{x-1}$", "latex": r"\dfrac{2x+1}{x-1}"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "half": "fb_d03_e1_half",
                "dens": "fb_d03_e1_dens",
                "add": "fb_d03_e1_add",
            },
            "misconception_by_option": {
                "half": "no_distribuye_el_menos_al_restar_fracciones",
                "dens": "suma_numeradores_y_denominadores",
                "add": "suma_en_vez_de_restar_fracciones",
            },
            "hints": {
                "n1": "Los denominadores ya son iguales: solo se trabaja arriba.",
                "n2": "Escribe (x + 3) − (x − 2) con el paréntesis.",
                "n3": "El menos llega a la x y al −2: x + 3 − x + 2.",
            },
        },
        {
            "id": "E2",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"Al restar $\dfrac{a-1}{6a+6}-\dfrac{a+3}{9a+9}$ queda "
                r"$\dfrac{a+k}{18(a+1)}$. ¿Cuánto vale $k$?"
            ),
            "expr": r"\text{MCM}\big(6(a+1),\ 9(a+1)\big)=18(a+1)",
            "answer": "-9",
            "hints": {
                "n1": "Abre los denominadores: 6(a + 1) y 9(a + 1). El MCM es 18(a + 1).",
                "n2": "A la primera le falta un 3 y a la segunda un 2: 3(a − 1) − 2(a + 3).",
                "n3": "3a − 3 − 2a − 6.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (
                r"Al sumar $\dfrac{2}{x+1}+\dfrac{3}{x-1}$, el numerador queda $5x+c$. "
                r"¿Cuánto vale $c$?"
            ),
            "expr": r"\text{MCM}=(x+1)(x-1)",
            "answer": "1",
            "hints": {
                "n1": "El MCM es (x + 1)(x − 1).",
                "n2": "A la primera le falta (x − 1) y a la segunda (x + 1).",
                "n3": "2x − 2 + 3x + 3.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                r"Para restar $\dfrac{1}{x^{2}-4}-\dfrac{1}{x+2}$, ¿cómo hay que "
                "amplificar la segunda fracción?"
            ),
            "options": [
                {"id": "ok", "text": r"Por $\dfrac{x-2}{x-2}$, arriba y abajo"},
                {"id": "big", "text": r"Por $\dfrac{x^{2}-4}{x^{2}-4}$, arriba y abajo"},
                {"id": "top", "text": r"Solo su numerador, por $(x-2)$"},
                {"id": "same", "text": r"Por $\dfrac{x+2}{x+2}$, arriba y abajo"},
            ],
            "expected": "ok",
            "feedback_by_option": {
                "ok": "correct",
                "big": "fb_d03_e4_big",
                "top": "fb_d03_e4_top",
                "same": "fb_d03_e4_same",
            },
            "misconception_by_option": {
                "big": "mcm_polinomios_repite_factores_comunes",
                "top": "amplifica_solo_un_piso_de_la_fraccion",
                "same": "no_factoriza_antes_de_comparar",
            },
            "hints": {
                "n1": "Abre x² − 4 para ver cuál es el MCM.",
                "n2": "x² − 4 = (x + 2)(x − 2), y ese ya es el MCM.",
                "n3": "¿Qué le falta a (x + 2) para llegar a (x + 2)(x − 2)?",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Una vendedora anota: $\dfrac{2x}{x^{2}-1}-\dfrac{x+1}{x^{2}-1}="
                r"\dfrac{2x-x+1}{x^{2}-1}=\dfrac{x+1}{x^{2}-1}=\dfrac{1}{x-1}$. ¿Qué le dice "
                "Itzel?"
            ),
            "options": [
                {
                    "id": "sign",
                    "text": r"El menos no llegó al 1: queda $\dfrac{x-1}{x^{2}-1}=\dfrac{1}{x+1}$",
                },
                {"id": "fine", "text": "Está bien: los denominadores eran iguales"},
                {"id": "simp", "text": "El error es simplificar: debía dejarlo sin tachar"},
                {"id": "den", "text": r"El denominador debía ser $(x^{2}-1)^{2}$"},
            ],
            "expected": "sign",
            "feedback_by_option": {
                "sign": "correct",
                "fine": "fb_d03_e5_fine",
                "simp": "fb_d03_e5_simp",
                "den": "fb_d03_e5_den",
            },
            "misconception_by_option": {
                "fine": "no_distribuye_el_menos_al_restar_fracciones",
                "simp": "habito_deja_el_resultado_sin_simplificar",
                "den": "mcm_polinomios_repite_factores_comunes",
            },
            "hints": {
                "n1": "Mira el paso del numerador: 2x − (x + 1).",
                "n2": "El menos tiene que llegar a la x y al 1.",
                "n3": "2x − x − 1 = x − 1. Después sí se simplifica.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                r"¿Verdadera o falsa? «En $\dfrac{a}{m}-\dfrac{b+c}{m}$ basta con restar la "
                r"$b$: la $c$ ya va con su signo.»"
            ),
            "options": [
                {"id": "false", "text": "Falsa: el menos resta b y también c"},
                {"id": "true", "text": "Verdadera: cada término lleva su propio signo"},
                {"id": "true_neg", "text": "Verdadera cuando c es negativo"},
                {
                    "id": "false_den",
                    "text": "Falsa: además hay que restar los denominadores",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_d03_e6_trap",
                "true_neg": "fb_d03_e6_neg",
                "false_den": "fb_d03_e6_den",
            },
            "misconception_by_option": {
                "true": "no_distribuye_el_menos_al_restar_fracciones",
                "true_neg": "no_distribuye_el_menos_al_restar_fracciones",
                "false_den": "suma_numeradores_y_denominadores",
            },
            "hints": {
                "n1": "Prueba con a = 10, b = 3, c = 2 y m = 1.",
                "n2": "10 − (3 + 2) = 5. ¿Cuánto da 10 − 3 + 2?",
                "n3": "Da 9: la c se sumó en vez de restarse.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Itzel revisa cuatro tablillas. ¿Cuáles tienen la resta bien empezada? Marca "
                "todas las que apliquen."
            ),
            "options": [
                {
                    "id": "ok1",
                    "text": r"$\dfrac{x}{x-1}-\dfrac{x+2}{x-1}=\dfrac{x-(x+2)}{x-1}$",
                },
                {
                    "id": "ok2",
                    "text": r"$\dfrac{2}{x}-\dfrac{x-3}{x^{2}}=\dfrac{2x-x+3}{x^{2}}$",
                },
                {
                    "id": "no1",
                    "text": r"$\dfrac{5}{x+1}-\dfrac{x-4}{x+1}=\dfrac{5-x-4}{x+1}$",
                },
                {
                    "id": "no2",
                    "text": r"$\dfrac{1}{x}-\dfrac{1}{x+1}=\dfrac{1-1}{x-(x+1)}$",
                },
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "no_distribuye_el_menos_al_restar_fracciones",
                "no2": "resta_los_denominadores",
            },
            "hints": {
                "n1": "En cada una, busca el numerador que se resta y mira si el menos lo alcanza entero.",
                "n2": "En la segunda, 2x − (x − 3) = 2x − x + 3: está bien repartido.",
                "n3": "Una deja el −4 sin cambiar y otra resta los denominadores. Son dos de las cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿El menos llegó a todo el numerador?",
        "title": "Saldos que cuadran y saldos que se quedan cortos",
        "intro": (
            "En todas las filas el denominador común está bien. La pregunta es si lo que se "
            "devolvía se devolvió entero."
        ),
        "rows": [
            {
                "name": "Resta con paréntesis",
                "symbol": r"\dfrac{5}{x-1}",
                "latex": r"\dfrac{(x+3)-(x-2)}{x-1}=\dfrac{x+3-x+2}{x-1}",
                "closed": "yes",
                "note": "El menos llegó a la x y al −2. Con x = 3 da 5/2, igual que el original.",
            },
            {
                "name": "Resta sin paréntesis",
                "symbol": r"\dfrac{1}{x-1}",
                "latex": r"\dfrac{x+3-x-2}{x-1}",
                "closed": "no",
                "note": "El −2 que se devolvía quedó restando cuando debía sumar.",
            },
            {
                "name": "Denominadores distintos, bien amplificados",
                "symbol": r"\dfrac{2x-1}{x(x-2)}",
                "latex": r"\dfrac{3}{x-2}-\dfrac{x+1}{x^{2}-2x}=\dfrac{3x-(x+1)}{x(x-2)}",
                "closed": "yes",
                "note": "MCM correcto, y el +1 cambió a −1 al quitar el paréntesis.",
            },
            {
                "name": "Una suma",
                "symbol": r"\dfrac{2(x-1)}{(x+2)(x-2)}",
                "latex": r"\dfrac{x}{x^{2}-4}+\dfrac{1}{x+2}",
                "closed": "yes",
                "note": "En una suma no hay menos que repartir: el paréntesis no cambia nada.",
            },
            {
                "name": "Denominadores restados",
                "symbol": r"\dfrac{1-1}{x-(x+1)}",
                "latex": r"\dfrac{1}{x}-\dfrac{1}{x+1}",
                "closed": "no",
                "note": "Los denominadores nombran las partes: se llevan al MCM, no se restan.",
            },
            {
                "name": "Un solo término que se resta",
                "symbol": r"\dfrac{x-3}{x+1}",
                "latex": r"\dfrac{x}{x+1}-\dfrac{3}{x+1}=\dfrac{x-3}{x+1}",
                "closed": "partial",
                "note": (
                    "Sin paréntesis y bien: el numerador restado tenía un solo término, así "
                    "que no había nada más a lo que llegar. El resultado es correcto, pero no "
                    "porque el método lo fuera. Con dos términos, el mismo hábito falla."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **el numerador que se resta entra entre paréntesis, y el "
            "saldo se prueba con un número.** Repasar la cuenta repite el olvido; el número "
            "no."
        ),
    },
    "abstraction_question": {
        "prompt": "Las tres restas de abajo están bien. ¿Qué hicieron igual?",
        "thumbnails": [
            r"\dfrac{x+3}{x-1}-\dfrac{x-2}{x-1}=\dfrac{x+3-x+2}{x-1}",
            r"\dfrac{3}{x-2}-\dfrac{x+1}{x^{2}-2x}=\dfrac{3x-x-1}{x(x-2)}",
            r"\dfrac{x+5}{x^{2}-9}-\dfrac{1}{x-3}=\dfrac{x+5-x-3}{(x-3)(x+3)}",
        ],
        "options": [
            {
                "id": "whole",
                "text": "Cambiaron el signo de TODOS los términos del numerador que se resta",
                "correct": True,
            },
            {
                "id": "first",
                "text": "Cambiaron el signo solo del primer término que se resta",
                "correct": False,
            },
            {
                "id": "same",
                "text": "En las tres los denominadores ya eran iguales desde el principio",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            r"Al cerrar el mercado, una vendedora calcula su saldo: "
            r"$\dfrac{x+7}{x^{2}-4}-\dfrac{2}{x-2}$. El numerador del resultado es "
            r"$-x+k$. ¿Cuánto vale $k$?"
        ),
        "polya": {
            "comprender": (
                "Hay que restar las dos fracciones y leer el término independiente del "
                "numerador."
            ),
            "planear": (
                "Abrir x² − 4, llevar las dos al MCM y restar con el segundo numerador entre "
                "paréntesis."
            ),
            "ejecutar": (
                "MCM = (x − 2)(x + 2). A la segunda le falta (x + 2): "
                "(x + 7) − 2(x + 2) = x + 7 − 2x − 4 = −x + 3."
            ),
            "comprobar": (
                "Con x = 0: 7/(−4) − 2/(−2) = −3/4, y 3/(−4) = −3/4 ✓. Sin repartir el menos "
                "habría salido −x + 11. k = 3."
            ),
        },
        "prompt": "¿Cuánto vale k?",
        "answer": "3",
        "hints": {
            "n1": "Abre x² − 4 y busca qué le falta a x − 2.",
            "n2": "Le falta (x + 2): el segundo numerador queda 2(x + 2) = 2x + 4.",
            "n3": "x + 7 − (2x + 4).",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes cerrar un saldo.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya devuelves el numerador entero.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo el menos de la resta "
            "antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": (
                    r"Completa: $\dfrac{1}{4}+\dfrac{1}{10}=\dfrac{\square}{20}$. "
                    r"¿Cuánto vale $\square$?"
                ),
                "answer": "7",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": r"¿A qué equivale $9-(4-x)$?",
                "options": [
                    {"id": "ok", "text": r"$5+x$", "latex": r"5+x"},
                    {"id": "first", "text": r"$5-x$", "latex": r"5-x"},
                    {"id": "flip", "text": r"$13+x$", "latex": r"13+x"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "first": "el_menos_solo_afecta_al_primero",
                    "flip": "cambia_mal_el_signo_al_quitar_parentesis",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    r"¿Cuál es el denominador común más pequeño de $\dfrac{1}{x+3}$ y "
                    r"$\dfrac{1}{x-3}$?"
                ),
                "options": [
                    {"id": "ok", "text": r"$(x+3)(x-3)$", "latex": r"(x+3)(x-3)"},
                    {"id": "sum", "text": r"$2x$", "latex": r"2x"},
                    {"id": "sq", "text": r"$(x+3)^{2}(x-3)^{2}$", "latex": r"(x+3)^{2}(x-3)^{2}"},
                ],
                "expected": "ok",
                "misconception_by_option": {
                    "sum": "suma_numeradores_y_denominadores",
                    "sq": "mcm_polinomios_repite_factores_comunes",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de subir a la escalinata.",
            "consolidacion": "Resuelto con ayuda: el paréntesis ya está, falta que salga solo.",
            "sin_ayuda": "Saldos cuadrados. Todo lo que se devolvía se devolvió entero.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. El saldo cuadra con el trato original.",
        "default": (
            "Prueba tu saldo con un número que no anule ningún denominador: el trato original "
            "y tu resultado tienen que dar lo mismo."
        ),
        "fb_d03_e1_half": (
            "El menos solo le llegó a la x: el −2 tenía que volverse +2. Con x = 3 el original "
            "da 5/2 y esto da 1/2. Ese es el error de la sala."
        ),
        "fb_d03_e1_dens": (
            "Los denominadores iguales no se suman ni se restan: nombran el tamaño de la "
            "parte. Se quedan como están."
        ),
        "fb_d03_e1_add": (
            "Ahí se sumaron los numeradores. Es una resta: (x + 3) − (x − 2), no "
            "(x + 3) + (x − 2)."
        ),
        "fb_d03_e4_big": (
            "Así el denominador sería (x + 2)(x² − 4) = (x + 2)²(x − 2): repite el (x + 2). "
            "Basta con lo que falta, (x − 2)."
        ),
        "fb_d03_e4_top": (
            "Multiplicar solo arriba cambia el valor de la fracción. Para que no cambie, se "
            "multiplica arriba y abajo por lo mismo."
        ),
        "fb_d03_e4_same": (
            "Así quedaría (x + 2)², que no es x² − 4. Abre x² − 4 = (x + 2)(x − 2) y verás "
            "que lo que falta es (x − 2)."
        ),
        "fb_d03_e5_fine": (
            "Los denominadores eran iguales, sí, pero el numerador está mal: 2x − (x + 1) es "
            "2x − x − 1. Prueba con x = 2: 4/3 − 3/3 = 1/3, y 1/(x − 1) da 1."
        ),
        "fb_d03_e5_simp": (
            "Simplificar estaba bien. El error está antes, en el signo del 1: por eso "
            "simplificó algo que no era el saldo."
        ),
        "fb_d03_e5_den": (
            "Con denominadores iguales, ese ya es el común: (x² − 1)² repetiría todo. El "
            "error está arriba, en el signo del 1."
        ),
        "fb_d03_e6_trap": (
            "La c lleva su signo dentro del paréntesis, y el menos de fuera se lo cambia: "
            "a − (b + c) = a − b − c. Con 10, 3 y 2: 10 − 5 = 5, no 9."
        ),
        "fb_d03_e6_neg": (
            "Sea c positivo o negativo, el menos de fuera le cambia el signo. Con c = −2: "
            "10 − (3 − 2) = 9, pero restando solo la b sale 10 − 3 + (−2) = 5, que no es 9."
        ),
        "fb_d03_e6_den": (
            "La parte de los numeradores es correcta, pero los denominadores iguales no se "
            "restan: se quedan como están."
        ),
    },
    "closing": (
        "El mercado cierra con todos los saldos cuadrados: sabes juntar cuentas con "
        "denominadores distintos y devolver entero lo que se devuelve. Arriba, en la "
        "escalinata del templo, las fracciones se apilan unas sobre otras, y hay que saber "
        "bajarlas a un solo escalón."
    ),
    "validation_status": "F5_D03_11bloques",
}

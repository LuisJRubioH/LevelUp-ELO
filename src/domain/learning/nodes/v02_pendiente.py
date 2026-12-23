"""V02 · La muralla en la ladera — lo que sube, entre lo que avanza.

Segunda sala del pabellón de las varillas (China). Guía: Lin.
Vocabulario propio: muralla, ladera, tramo, estaca, paso, palmo, tierra apisonada.
Nada de vasijas ni vigilias (V01), catastros ni tributos (V03), varillas ni tablero (V04).

Ambientación: muchas murallas antiguas de China se levantaron con tierra apisonada entre
tablones, y al subir una ladera el muro se inclina con el terreno. Es ambientación: no se
nombra ninguna muralla concreta ni se da ninguna medida real.

Error focal: dividir lo que avanza entre lo que sube (Δx/Δy). Da un número creíble y
convierte un tramo empinado en uno tendido. Las dos restas se pueden hacer en el orden que
se quiera, siempre que sea el MISMO arriba y abajo; lo que no se puede cambiar es qué va
arriba.

Ítems de práctica derivados de Hipertexto U8 p220 (A1, A3a, A3e, A3f, A4a, A5) y p235
(A9a–A9d).
"""

NODE_ID = "ALG-N7-V02-PENDIENTE"
CONCEPT_SLUG = "pendiente"

CONTENT = {
    "kind": "eleven_block_node",
    "concept_slug": "pendiente",
    "misconception": "pendiente_es_delta_x_sobre_delta_y",
    "story_contract": {
        "type": "guided_discovery_formalization",
        "practice_position": "after_definition_plus_examples",
        "is_integrated": True,
    },
    # --- Bloque 1 · Encabezado ------------------------------------------------
    "kicker": "La muralla en la ladera · Pendiente",
    "house": "La muralla en la ladera",
    "guide": "Lin",
    "finish_label": "Pasar a la oficina de los catastros",
    "title": "Primero lo que sube, después lo que avanza",
    "intro": (
        "En el patio del reloj de agua, la regla subía siempre lo mismo cada hora. Aquí ese "
        "ritmo se ve en la pared: un tramo de muralla que sube tantos palmos por cada paso. El "
        "número se "
        "calcula con una división, y la trampa de esta sala es que la división al revés "
        "también da un número que parece razonable."
    ),
    # --- Bloque 2 · Mini-diagnóstico -----------------------------------------
    "diagnostic": {
        "intro": "Tres rápidas al pie de la ladera. Sin nota.",
        "items": [
            {
                "id": "D1",
                "kind": "numeric",
                "tipo": "diagnostico",
                "prompt": r"¿Cuánto es $\dfrac{6-2}{5-3}$?",
                "answer": "2",
            },
            {
                "id": "D2",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    "Un tramo de muralla avanza 4 pasos y sube 2 palmos. ¿Cuántos palmos "
                    "sube por cada paso?"
                ),
                "options": [
                    {"id": "half", "text": r"$\dfrac{1}{2}$", "latex": r"\dfrac{1}{2}"},
                    {"id": "two", "text": r"$2$", "latex": r"2"},
                    {"id": "where", "text": "Depende de dónde empiece el tramo"},
                ],
                "expected": "half",
                "misconception_by_option": {
                    "two": "pendiente_es_delta_x_sobre_delta_y",
                    "where": "pendiente_depende_del_punto_de_partida",
                },
            },
            {
                "id": "D3",
                "kind": "single_select",
                "tipo": "diagnostico",
                "prompt": (
                    "Un tramo que va bajando cuando se recorre de izquierda a derecha, ¿qué "
                    "signo tiene su inclinación?"
                ),
                "options": [
                    {"id": "neg", "text": "Negativo"},
                    {"id": "pos", "text": "Positivo"},
                    {"id": "none", "text": "No tiene signo: una inclinación siempre es positiva"},
                ],
                "expected": "neg",
                "misconception_by_option": {
                    "pos": "resta_en_orden_cruzado_en_la_pendiente",
                    "none": "resta_en_orden_cruzado_en_la_pendiente",
                },
            },
        ],
    },
    # --- Bloque 3 · Apertura de KatIA + intento genuino -----------------------
    "katia": {
        "image": "/leccion/14-alg-n7-china/v02-muralla-katia.webp",
        "eyebrow": "KatIA · En la muralla de la ladera",
        "title": "El tramo que quedó tendido",
        "body": (
            "La muralla trepa por la ladera. Los obreros apisonan la tierra entre tablones y, "
            "para saber cuánto inclinar cada tramo, siguen un plano con estacas clavadas en "
            "el suelo.\n\n"
            "Lin le enseña a KatIA un tramo nuevo:\n\n"
            "«El plano decía pendiente 3. El aprendiz lo leyó como tres pasos de avance por "
            "cada palmo de subida, y levantó el tramo así.»\n\n"
            "«Tenía que subir tres palmos por cada paso. El tramo quedó tan tendido que la "
            "muralla no llega a la atalaya de arriba.»"
        ),
        "question": (
            "Si el plano dice «pendiente 3», ¿el tramo sube 3 palmos por cada paso o avanza "
            "3 pasos por cada palmo?"
        ),
        "attempt": {
            "format": "acotado",
            "prompt": "Escoge lo que más se acerque a lo que crees. Cualquiera vale.",
            "options": [
                {"id": "sube", "text": "Sube 3 palmos por cada paso que avanza"},
                {"id": "avanza", "text": "Avanza 3 pasos por cada palmo que sube"},
                {"id": "igual", "text": "Es lo mismo: solo cambia el orden de las palabras"},
            ],
            "response": (
                "Guarda tu respuesta. Al final vas a tener una prueba que se hace caminando "
                "de una estaca a otra y que no se deja engañar por la división al revés."
            ),
        },
    },
    # --- Bloque 4 · Descubrimiento guiado + definición ------------------------
    "discovery": {
        "eyebrow": "Descubrimiento guiado",
        "title": "Los mismos dos números, dos murallas distintas",
        "body": (
            "Dos tramos que arrancan en la misma estaca, en $(0,0)$. Los dos usan un 6 y "
            "un 2, pero no en el mismo papel."
        ),
        "cases": [
            {
                "label": "Tramo empinado",
                "context": "De la estaca (0, 0) a la estaca (2, 6): avanza 2 pasos, sube 6 palmos",
                "fraction": r"\dfrac{\Delta y}{\Delta x}=\dfrac{6}{2}=3",
                "division": r"\text{3 palmos por cada paso}",
                "note": "En cada paso sube tres palmos. Un muro que trepa.",
            },
            {
                "label": "Tramo tendido",
                "context": "De la estaca (0, 0) a la estaca (6, 2): avanza 6 pasos, sube 2 palmos",
                "fraction": r"\dfrac{\Delta y}{\Delta x}=\dfrac{2}{6}=\dfrac{1}{3}",
                "division": r"\text{un tercio de palmo por paso}",
                "note": "Hacen falta tres pasos para subir un solo palmo. Casi plano.",
            },
        ],
        "resolution": (
            "La PENDIENTE dice cuánto sube el tramo por cada paso que avanza: el cambio de "
            "altura dividido entre el cambio de avance, $\\Delta y/\\Delta x$. Si se divide "
            "al revés sale el número del otro tramo, y la muralla queda mal. Si al avanzar "
            "el muro baja, el cambio de altura es negativo y la pendiente también. Un tramo "
            "horizontal no sube nada: su pendiente es 0. Uno vertical no avanza: dividir "
            "entre 0 no se puede, y no tiene pendiente."
        ),
    },
    "definition_title": "Pendiente de una recta",
    "definition_katex": r"m=\dfrac{\Delta y}{\Delta x}=\dfrac{y_{2}-y_{1}}{x_{2}-x_{1}}",
    "definition": (
        "La PENDIENTE $m$ de la recta que pasa por $(x_1,y_1)$ y $(x_2,y_2)$ es el cambio "
        "en $y$ dividido entre el cambio en $x$. Las dos restas se hacen en el MISMO orden "
        "(segundo menos primero arriba y abajo, o primero menos segundo arriba y abajo). "
        "Si $m>0$ la recta sube de izquierda a derecha; si $m<0$, baja; si $m=0$, es "
        "horizontal. Una recta vertical no tiene pendiente."
    ),
    "definition_symbols": [
        {
            "symbol": r"\Delta y=y_{2}-y_{1}",
            "reads": "delta ye, ye dos menos ye uno",
            "means": "cuánto sube (o baja) el muro entre las dos estacas",
        },
        {
            "symbol": r"\Delta x=x_{2}-x_{1}",
            "reads": "delta equis, equis dos menos equis uno",
            "means": "cuántos pasos se avanza entre las dos estacas",
        },
        {
            "symbol": r"m",
            "reads": "eme, la pendiente",
            "means": "palmos que sube por cada paso que avanza",
        },
        {
            "symbol": r"m=0",
            "reads": "pendiente cero",
            "means": "tramo horizontal: avanza y no sube",
        },
        {
            "symbol": r"\dfrac{\Delta x}{\Delta y}",
            "reads": "delta equis sobre delta ye",
            "means": "la división al revés: pasos por palmo, otra cosa",
        },
    ],
    # --- Bloque 5 · Ejemplos resueltos ----------------------------------------
    "worked_examples": [
        {
            "eyebrow": "Ejemplo 1 · Entre dos estacas",
            "title": "Restar en el mismo orden arriba y abajo",
            "statement": (
                "Una estaca está en $(1,2)$ y la siguiente en $(5,10)$. ¿Cuál es la "
                "pendiente del tramo?"
            ),
            "latex": r"m=\dfrac{10-2}{5-1}",
            "image_slot": False,
            "steps": [
                "Cambio de altura: Δy = 10 − 2 = 8 palmos.",
                "Lo que sube va ARRIBA; lo que avanza, abajo: Δx = 5 − 1 = 4 pasos.",
                "m = 8 ÷ 4 = 2: el tramo sube 2 palmos por cada paso.",
                "Con el otro orden: (2 − 10) ÷ (1 − 5) = −8 ÷ (−4) = 2. Sale lo mismo.",
                "Compruebo caminando: desde (1, 2), cuatro pasos subiendo 2 cada uno llevan a la altura 2 + 8 = 10 ✓.",
            ],
            "solution": r"$m=2$",
            "self_explanation": {
                "step_index": 1,
                "prompt": ("¿Por qué lo que sube va arriba y lo que avanza abajo, y no al revés?"),
            },
        },
        {
            "eyebrow": "Ejemplo 2 · Un tramo que baja y uno plano",
            "title": "El signo y el cero también dicen algo",
            "statement": (
                "Bajando hacia el río, una estaca está en $(0,9)$ y otra en $(3,3)$. Más "
                "abajo, el camino de ronda va de $(2,4)$ a $(7,4)$. ¿Qué pendiente tiene "
                "cada tramo?"
            ),
            "latex": r"\dfrac{3-9}{3-0}\qquad\dfrac{4-4}{7-2}",
            "image_slot": False,
            "steps": [
                "Primer tramo: Δy = 3 − 9 = −6 y Δx = 3 − 0 = 3.",
                "m = −6 ÷ 3 = −2: baja 2 palmos por cada paso. El signo menos es el «baja».",
                "Segundo tramo: Δy = 4 − 4 = 0 y Δx = 7 − 2 = 5.",
                "m = 0 ÷ 5 = 0: avanza 5 pasos y no sube nada. Es horizontal.",
                "Ojo: pendiente 0 no es lo mismo que «no tiene pendiente». Eso es un muro vertical, donde Δx = 0.",
            ],
            "solution": r"$m=-2$ y $m=0$",
        },
        {
            "eyebrow": "Trampa común",
            "title": "El aprendiz que dividió al revés",
            "statement": (
                "Las estacas de un tramo están en $(2,1)$ y $(6,9)$. El aprendiz calcula "
                "la pendiente así:"
            ),
            "latex": r"m=\dfrac{6-2}{9-1}=\dfrac{4}{8}=\dfrac{1}{2}",
            "trap": True,
            "image_slot": True,
            "image": "/leccion/14-alg-n7-china/v02-trampa-estacas.webp",
            "confidence_prompt": "¿Qué tan seguro estás de dónde falla?",
            "error_latex": r"m=\dfrac{\Delta x}{\Delta y}=\dfrac{1}{2}",
            "error_note": (
                "Las restas están bien hechas; la división está al revés. Puso los pasos "
                "arriba y los palmos abajo, y salió el número de un tramo casi plano."
            ),
            "correct_version": {
                "wrong_latex": r"\dfrac{6-2}{9-1}=\dfrac{1}{2}",
                "right_latex": r"\dfrac{9-1}{6-2}=\dfrac{8}{4}=2",
                "rows": [
                    {
                        "wrong": "Primero se avanza, así que el avance va arriba",
                        "right": r"La pendiente es lo que sube por paso: $\Delta y$ arriba",
                    },
                    {
                        "wrong": r"$\dfrac{1}{2}$ es un número razonable, así que está bien",
                        "right": r"Desde $(2,1)$, cuatro pasos de $\dfrac{1}{2}$ llegan a $3$, no a $9$",
                    },
                ],
            },
            "explain_prompt": (
                "Camina desde la estaca (2, 1) cuatro pasos con la pendiente del aprendiz y "
                "explica por qué no llegas a la otra estaca."
            ),
            "steps": [
                (
                    r"Con $m=\dfrac{1}{2}$, cuatro pasos suben $4\cdot\dfrac{1}{2}=2$ palmos: "
                    "de la altura 1 a la 3."
                ),
                "Pero la otra estaca está a la altura 9. No se llega.",
                "Con m = 8 ÷ 4 = 2, cuatro pasos suben 8 palmos: de 1 a 9 ✓.",
                "Regla para no volver a caer: después de dividir, camina. Si desde una estaca no llegas a la otra, la división está al revés.",
            ],
            "solution": (
                r"La pendiente es 2. La del aprendiz, $\dfrac{1}{2}$, es la del tramo que se levantó "
                "tendido: pasos por palmo en vez de palmos por paso."
            ),
        },
    ],
    # --- Bloque 6 · Puente ----------------------------------------------------
    "bridge": {
        "intro": "El cálculo del tramo va empezado; completa los huecos.",
        "items": [
            {
                "id": "P1",
                "missing": "last",
                "statement": r"Pendiente del tramo entre $(1,3)$ y $(4,15)$.",
                "given_steps": [r"\Delta y=15-3=12", r"\Delta x=4-1=3"],
                "blanks": [{"id": "P1-b1", "label": r"m=", "answer": "4"}],
            },
            {
                "id": "P2",
                "missing": "middle",
                "statement": r"Pendiente del tramo entre $(-2,7)$ y $(3,-3)$.",
                "given_steps": [r"\Delta y=-3-7=-10"],
                "blanks": [
                    {"id": "P2-b1", "label": r"\Delta x=3-(-2)=", "answer": "5"},
                    {"id": "P2-b2", "label": r"m=", "answer": "-2"},
                ],
            },
            {
                "id": "P3",
                "missing": "statement_only",
                "presentation": "avanzado",
                "statement": (
                    r"Solo el planteamiento: un tramo pasa por la estaca $(0,4)$ con "
                    "pendiente 3. ¿A qué altura está la estaca que queda 5 pasos más adelante?"
                ),
                "given_steps": [],
                "blanks": [{"id": "P3-b1", "label": r"y=", "answer": "19"}],
            },
        ],
    },
    # --- Bloque 7 · Comparación de métodos ------------------------------------
    "method_comparison": {
        "title": "Dos maneras de comprobar una pendiente",
        "intro": (
            r"Estacas $(2,1)$ y $(6,9)$. La pendiente es 2, pero el aprendiz obtuvo "
            r"$\dfrac{1}{2}$. ¿Qué comprobación lo atrapa?"
        ),
        "methods": [
            {
                "label": "Método 1 · Repetir la cuenta en el otro orden",
                "steps": [
                    r"\dfrac{6-2}{9-1}=\dfrac{1}{2}",
                    r"\dfrac{2-6}{1-9}=\dfrac{-4}{-8}=\dfrac{1}{2}",
                    r"\text{coinciden, y los dos están mal}",
                ],
                "note": "Detecta si mezclaste el orden de las restas, pero no si dividiste al revés.",
            },
            {
                "label": "Método 2 · Caminar de una estaca a la otra",
                "steps": [
                    r"\text{de }x=2\text{ a }x=6:\ 4\text{ pasos}",
                    r"m=\dfrac{1}{2}:\ 1+4\cdot\dfrac{1}{2}=3\neq 9",
                    r"m=2:\ 1+4\cdot 2=9\ \checkmark",
                ],
                "note": "Usa la pendiente para lo que significa, y por eso ve si significa otra cosa.",
            },
        ],
        "question": "¿Cuál de los dos avisa si dividiste al revés?",
        "insight": (
            "El segundo. Repetir la división en el otro orden da el mismo número aunque esté "
            "volteada, porque cambiar el orden cambia el signo arriba y abajo a la vez, y la "
            "división sigue al revés. Caminar no: parte de una estaca, "
            "multiplica los pasos por tu pendiente y mira si llegas a la altura de la otra. "
            "Si no llegas, lo que dividiste no eran palmos por paso. Esa es la comprobación "
            "de esta muralla."
        ),
    },
    # --- Bloque 8 · Práctica ---------------------------------------------------
    "practice": [
        {
            "id": "E1",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": r"¿Cuál es la pendiente del tramo entre las estacas $(1,4)$ y $(3,10)$?",
            "expr": r"\dfrac{10-4}{3-1}",
            "answer": "3",
            "hints": {
                "n1": "Lo que sube va arriba.",
                "n2": "Δy = 10 − 4 = 6 y Δx = 3 − 1 = 2.",
                "n3": "6 ÷ 2.",
            },
        },
        {
            "id": "E2",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": r"¿Cuál es la pendiente del tramo entre $(0,1)$ y $(6,3)$?",
            "options": [
                {"id": "third", "text": r"$\dfrac{1}{3}$", "latex": r"\dfrac{1}{3}"},
                {"id": "three", "text": r"$3$", "latex": r"3"},
                {"id": "neg", "text": r"$-\dfrac{1}{3}$", "latex": r"-\dfrac{1}{3}"},
                {"id": "point", "text": r"$\dfrac{1}{2}$", "latex": r"\dfrac{1}{2}"},
            ],
            "expected": "third",
            "feedback_by_option": {
                "third": "correct",
                "three": "fb_v02_e2_three",
                "neg": "fb_v02_e2_neg",
                "point": "fb_v02_e2_point",
            },
            "misconception_by_option": {
                "three": "pendiente_es_delta_x_sobre_delta_y",
                "neg": "resta_en_orden_cruzado_en_la_pendiente",
                "point": "pendiente_como_cociente_de_un_punto",
            },
            "hints": {
                "n1": "Δy = 3 − 1 y Δx = 6 − 0.",
                "n2": "Sube 2 palmos en 6 pasos.",
                "n3": "2 ÷ 6, simplificado.",
            },
        },
        {
            "id": "E3",
            "kind": "numeric",
            "tipo": "estandar",
            "prompt": (r"¿Cuál es la pendiente del tramo entre $(-1,8)$ y $(2,-1)$?"),
            "expr": r"\dfrac{-1-8}{2-(-1)}",
            "answer": "-3",
            "hints": {
                "n1": "El tramo baja: la pendiente tiene que salir negativa.",
                "n2": "Δy = −1 − 8 = −9 y Δx = 2 − (−1) = 3.",
                "n3": "−9 ÷ 3.",
            },
        },
        {
            "id": "E4",
            "kind": "single_select",
            "tipo": "estandar",
            "prompt": (
                r"El camino de ronda va de la estaca $(2,5)$ a la estaca $(7,5)$. ¿Cuál es "
                "su pendiente?"
            ),
            "options": [
                {"id": "zero", "text": r"$0$", "latex": r"0"},
                {"id": "none", "text": "No tiene: es un tramo vertical"},
                {"id": "point", "text": r"$\dfrac{5}{7}$", "latex": r"\dfrac{5}{7}"},
                {"id": "flip", "text": "No se puede: habría que dividir 5 entre 0"},
            ],
            "expected": "zero",
            "feedback_by_option": {
                "zero": "correct",
                "none": "fb_v02_e4_none",
                "point": "fb_v02_e4_point",
                "flip": "fb_v02_e4_flip",
            },
            "misconception_by_option": {
                "none": "pendiente_cero_es_indefinida",
                "point": "pendiente_como_cociente_de_un_punto",
                "flip": "pendiente_es_delta_x_sobre_delta_y",
            },
            "hints": {
                "n1": "¿Cuánto cambia la altura entre las dos estacas?",
                "n2": "Δy = 5 − 5 = 0 y Δx = 7 − 2 = 5.",
                "n3": "0 ÷ 5.",
            },
        },
        {
            "id": "E5",
            "kind": "single_select",
            "tipo": "detecta_error",
            "prompt": (
                r"Un obrero calcula la pendiente entre $(1,2)$ y $(4,11)$ así: "
                r"$\dfrac{11-2}{1-4}=-3$. ¿Qué pasó?"
            ),
            "options": [
                {
                    "id": "order",
                    "text": "Restó las alturas en un orden y los pasos en el otro: es 3",
                },
                {"id": "fine", "text": "Nada: el tramo baja y por eso sale negativa"},
                {"id": "flip", "text": r"Dividió al revés: es $\dfrac{1}{3}$"},
                {"id": "point", "text": r"Debía usar solo la estaca final: $\dfrac{11}{4}$"},
            ],
            "expected": "order",
            "feedback_by_option": {
                "order": "correct",
                "fine": "fb_v02_e5_fine",
                "flip": "fb_v02_e5_flip",
                "point": "fb_v02_e5_point",
            },
            "misconception_by_option": {
                "fine": "resta_en_orden_cruzado_en_la_pendiente",
                "flip": "pendiente_es_delta_x_sobre_delta_y",
                "point": "pendiente_como_cociente_de_un_punto",
            },
            "hints": {
                "n1": "Mira el orden de las restas de arriba y de abajo.",
                "n2": "Arriba es «segunda menos primera»; abajo, «primera menos segunda».",
                "n3": "De 2 a 11 sube: el tramo no baja.",
            },
        },
        {
            "id": "E6",
            "kind": "single_select",
            "tipo": "trampa",
            "confidence": "fija",
            "prompt": (
                r"¿Verdadera o falsa? «Una pendiente de 4 y una de $\dfrac{1}{4}$ describen "
                "el mismo tramo: solo cambia cómo se escribe.»"
            ),
            "options": [
                {
                    "id": "false",
                    "text": (
                        r"Falsa: 4 sube cuatro palmos por paso; $\dfrac{1}{4}$ sube uno cada "
                        "cuatro pasos"
                    ),
                },
                {"id": "true", "text": "Verdadera: los dos usan el 1 y el 4"},
                {"id": "true_pos", "text": "Verdadera, siempre que las dos sean positivas"},
                {
                    "id": "false_sign",
                    "text": "Falsa: para que sean el mismo tramo, una tendría que ser negativa",
                },
            ],
            "expected": "false",
            "feedback_by_option": {
                "false": "correct",
                "true": "fb_v02_e6_trap",
                "true_pos": "fb_v02_e6_pos",
                "false_sign": "fb_v02_e6_sign",
            },
            "misconception_by_option": {
                "true": "pendiente_es_delta_x_sobre_delta_y",
                "true_pos": "pendiente_es_delta_x_sobre_delta_y",
                "false_sign": "resta_en_orden_cruzado_en_la_pendiente",
            },
            "hints": {
                "n1": "Camina 4 pasos con cada pendiente desde la misma estaca.",
                "n2": r"Con 4 subes 16 palmos; con $\dfrac{1}{4}$, uno.",
                "n3": "Un muro que trepa y uno casi plano no son el mismo tramo.",
            },
        },
        {
            "id": "E7",
            "kind": "multi_select",
            "tipo": "transferencia",
            "prompt": (
                "Lin revisa cuatro tramos, de la estaca de la izquierda a la de la derecha. "
                "¿Cuáles suben exactamente 2 palmos por cada paso? Marca todas las que "
                "apliquen."
            ),
            "options": [
                {"id": "ok1", "text": r"De $(0,1)$ a $(3,7)$"},
                {"id": "ok2", "text": r"De $(-2,-5)$ a $(1,1)$"},
                {"id": "no1", "text": r"De $(1,1)$ a $(5,3)$"},
                {"id": "no2", "text": r"De $(1,2)$ a $(2,6)$"},
            ],
            "expected": ["ok1", "ok2"],
            "valid_options": ["ok1", "ok2", "no1", "no2"],
            "trap_options": ["no1", "no2"],
            "feedback_by_option": {"ok1": "correct", "ok2": "correct"},
            "misconception_by_option": {
                "no1": "pendiente_es_delta_x_sobre_delta_y",
                "no2": "pendiente_como_cociente_de_un_punto",
            },
            "hints": {
                "n1": "Calcula Δy ÷ Δx en cada tramo, no la altura de una sola estaca.",
                "n2": "En uno de los que no sirven, Δx ÷ Δy da 2; en el otro, una estaca sola da 2.",
                "n3": "Los que suben 6 en 3 pasos. Son dos de los cuatro.",
            },
        },
    ],
    # --- Bloque 9 · Cierre -----------------------------------------------------
    "closure": {
        "eyebrow": "¿Se puede leer «palmos por paso»?",
        "title": "Qué se divide entre qué",
        "intro": (
            "Cada fila es una cuenta que alguien hizo en la ladera. La pregunta es si el "
            "número que sale se puede leer como «palmos que sube por cada paso»."
        ),
        "rows": [
            {
                "name": "Lo que sube entre lo que avanza",
                "symbol": r"\dfrac{\Delta y}{\Delta x}",
                "latex": r"\dfrac{9-1}{6-2}=2",
                "closed": "yes",
                "note": "Es la pendiente. Caminando desde una estaca se llega a la otra.",
            },
            {
                "name": "Lo que avanza entre lo que sube",
                "symbol": r"\dfrac{\Delta x}{\Delta y}",
                "latex": r"\dfrac{6-2}{9-1}=\dfrac{1}{2}",
                "closed": "no",
                "note": "Son pasos por palmo. El número del tramo que quedó tendido.",
            },
            {
                "name": "Restas en distinto orden",
                "symbol": r"\dfrac{y_{2}-y_{1}}{x_{1}-x_{2}}",
                "latex": r"\dfrac{11-2}{1-4}=-3",
                "closed": "no",
                "note": "El tamaño sale bien, pero el signo dice «baja» cuando el muro sube.",
            },
            {
                "name": "Tramo horizontal",
                "symbol": r"m=0",
                "latex": r"\dfrac{4-4}{7-2}=0",
                "closed": "yes",
                "note": "Cero palmos por paso: la pendiente existe y vale 0.",
            },
            {
                "name": "Tramo vertical",
                "symbol": r"\Delta x=0",
                "latex": r"\dfrac{8-3}{4-4}",
                "closed": "no",
                "note": "No avanza ningún paso: no hay «por paso». No tiene pendiente.",
            },
            {
                "name": "Altura entre avance de una sola estaca",
                "symbol": r"\dfrac{y}{x}",
                "latex": r"(0,0)\ \text{y}\ (3,6):\ \dfrac{6}{3}=2",
                "closed": "partial",
                "note": (
                    "Acierta solo si el tramo arranca en la estaca (0, 0): ahí la altura y "
                    "el avance de un punto son también sus cambios. En cualquier otro tramo "
                    "da un número que no es la pendiente."
                ),
            },
        ],
        "outro": (
            "La regla en una línea: **lo que sube, arriba; lo que avanza, abajo; y después, "
            "camina.** Si desde una estaca no llegas a la otra, la división está al revés."
        ),
    },
    "abstraction_question": {
        "prompt": (
            r"Las tres cuentas usan las estacas $(1,2)$ y $(4,11)$. ¿Qué distingue a la "
            "primera de las otras dos?"
        ),
        "thumbnails": [
            r"\dfrac{11-2}{4-1}=3",
            r"\dfrac{4-1}{11-2}=\dfrac{1}{3}",
            r"\dfrac{11-2}{1-4}=-3",
        ],
        "options": [
            {
                "id": "rise",
                "text": "Solo la primera pone lo que sube arriba y resta los dos en el mismo orden",
                "correct": True,
            },
            {
                "id": "whole",
                "text": "Solo la primera da un número entero",
                "correct": False,
            },
            {
                "id": "points",
                "text": "Solo la primera usa las dos estacas",
                "correct": False,
            },
        ],
    },
    "closing_item": {
        "id": "C1",
        "statement": (
            "Un tramo de muralla pasa por las estacas $(2,5)$ y $(6,17)$. Si sigue con la "
            "misma pendiente, ¿a qué altura estará la estaca del paso 10?"
        ),
        "polya": {
            "comprender": "Hay que hallar la pendiente y usarla para avanzar hasta x = 10.",
            "planear": "Calcular Δy ÷ Δx entre las dos estacas y caminar desde la segunda.",
            "ejecutar": "m = (17 − 5) ÷ (6 − 2) = 12 ÷ 4 = 3. Del paso 6 al 10 hay 4 pasos: 17 + 4 · 3 = 29.",
            "comprobar": "Desde (2, 5) son 8 pasos: 5 + 8 · 3 = 29 ✓. Las dos estacas dan lo mismo.",
        },
        "prompt": "¿A qué altura está la estaca del paso 10?",
        "answer": "29",
        "hints": {
            "n1": "Primero la pendiente: lo que sube entre lo que avanza.",
            "n2": "Es 3. Del paso 6 al paso 10 hay 4 pasos.",
            "n3": "17 + 4 · 3.",
        },
    },
    # --- Bloque 10 · Post-diagnóstico y footer --------------------------------
    "post_diagnostic": {
        "compara_con": "diagnostic",
        "intro": "Las mismas tres, ahora que sabes qué va arriba.",
        "trigger_refuerzo": True,
        "resultados": True,
        "outcome_gain": "Avance: ya pones lo que sube arriba y caminas para comprobar.",
        "outcome_flat": (
            "Sin evidencia de avance todavía. KatIA va a retomar contigo qué se divide "
            "entre qué antes de seguir."
        ),
        "items": [
            {
                "id": "Q1",
                "kind": "numeric",
                "tipo": "postdiagnostico",
                "prompt": r"¿Cuánto es $\dfrac{12-3}{5-2}$?",
                "answer": "3",
            },
            {
                "id": "Q2",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    "Un tramo de muralla avanza 6 pasos y sube 2 palmos. ¿Cuántos palmos "
                    "sube por cada paso?"
                ),
                "options": [
                    {"id": "half", "text": r"$\dfrac{1}{3}$", "latex": r"\dfrac{1}{3}"},
                    {"id": "two", "text": r"$3$", "latex": r"3"},
                    {"id": "where", "text": "Depende de dónde empiece el tramo"},
                ],
                "expected": "half",
                "misconception_by_option": {
                    "two": "pendiente_es_delta_x_sobre_delta_y",
                    "where": "pendiente_depende_del_punto_de_partida",
                },
            },
            {
                "id": "Q3",
                "kind": "single_select",
                "tipo": "postdiagnostico",
                "prompt": (
                    "Un tramo que va subiendo cuando se recorre de izquierda a derecha, "
                    "¿qué signo tiene su inclinación?"
                ),
                "options": [
                    {"id": "pos", "text": "Positivo"},
                    {"id": "neg", "text": "Negativo"},
                    {"id": "none", "text": "No tiene signo: una inclinación siempre es positiva"},
                ],
                "expected": "pos",
                "misconception_by_option": {
                    "neg": "resta_en_orden_cruzado_en_la_pendiente",
                    "none": "resta_en_orden_cruzado_en_la_pendiente",
                },
            },
        ],
    },
    "footer": {
        "label": "Estado de la sala",
        "states": {
            "repasar": "Te falta cerrar la práctica antes de bajar a la oficina de los catastros.",
            "consolidacion": "Resuelto con ayuda: lo que sube ya va arriba, falta que salga solo.",
            "sin_ayuda": "Tramo levantado. Ninguna división al revés llegó al muro.",
        },
        "note": "Zona segura: nada de esto mueve tu ELO.",
    },
    # --- Feedback por distractor ----------------------------------------------
    "feedback": {
        "correct": "Correcto. Lo que sube entre lo que avanza.",
        "default": (
            "Camina para comprobar: parte de una estaca, multiplica los pasos que hay hasta "
            "la otra por tu pendiente y súmalo a su altura. Si no llegas a la altura de la "
            "otra estaca, dividiste al revés o restaste en distinto orden."
        ),
        "fb_v02_e2_three": (
            "Dividiste lo que avanza entre lo que sube: 6 ÷ 2. Ese es el error de la sala; "
            "el tramo sube solo 2 palmos en 6 pasos."
        ),
        "fb_v02_e2_neg": (
            "De la altura 1 a la 3 el muro sube, así que la pendiente es positiva. Revisa el "
            "orden de las restas."
        ),
        "fb_v02_e2_point": (
            "3 ÷ 6 usa solo la segunda estaca. La pendiente usa los cambios: 2 palmos en 6 "
            "pasos."
        ),
        "fb_v02_e4_none": (
            "Vertical sería si no avanzara. Aquí avanza 5 pasos y no sube nada: es "
            "horizontal, con pendiente 0."
        ),
        "fb_v02_e4_point": (
            "5 ÷ 7 es la altura entre el avance de una sola estaca. Entre las dos, la altura "
            "no cambia."
        ),
        "fb_v02_e4_flip": (
            "Dividir entre 0 aparece si se pone el avance arriba. Con lo que sube arriba, "
            "queda 0 ÷ 5, que sí se puede."
        ),
        "fb_v02_e5_fine": (
            "De la altura 2 a la 11 el muro sube: una pendiente negativa no puede ser. El "
            "signo salió de mezclar el orden de las restas."
        ),
        "fb_v02_e5_flip": (
            "Arriba puso lo que sube, eso estaba bien. El fallo es otro: abajo restó en el "
            "orden contrario."
        ),
        "fb_v02_e5_point": (
            "Una estaca sola no da la pendiente, salvo que el tramo arranque en (0, 0). Hacen "
            "falta los cambios entre las dos."
        ),
        "fb_v02_e6_trap": (
            "Usar el 1 y el 4 no las hace iguales. Con 4 se suben 16 palmos en 4 pasos; con "
            r"$\dfrac{1}{4}$, uno solo. Una es la otra dividida al revés."
        ),
        "fb_v02_e6_pos": (
            "Ser positivas dice que las dos suben, no cuánto. Una sube 16 veces más deprisa "
            "que la otra."
        ),
        "fb_v02_e6_sign": (
            "El signo dice si sube o baja; no arregla una división al revés. 4 y −4 tampoco "
            "son el mismo tramo."
        ),
    },
    "closing": (
        "Ya sabes cuánto sube un tramo por cada paso y cómo comprobarlo sin fiarte de la "
        "división. En la oficina de los catastros ese mismo número aparece pegado a la x "
        "de una regla, junto a otro número que va solo. Confundirlos sale caro, porque "
        "con ellos se cobra."
    ),
    "validation_status": "F5_V02_11bloques",
}

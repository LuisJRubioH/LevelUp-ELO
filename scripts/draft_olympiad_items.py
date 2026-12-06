"""Borradores de preguntas para el comité de la olimpiada (spec 008 entrega BR, FR-056 … FR-059).

Los libros de 8.° extraídos en `items/source/` (Caminos del Saber y Hipertexto) traen enunciado,
respuesta y dificultad, pero ninguna opción. Este script toma los que tienen **una respuesta única
que se puede comprobar** (numérica, una ecuación con una sola solución, una expresión simbólica) y
les propone **tres opciones incorrectas**, cada una el resultado de un error concreto que el
borrador nombra («Cambia el signo de un término», «Olvida el exponente», «Omite un término»…).

Los escribe en el formato de importación de preguntas inéditas (`docs/preguntas-ineditas.md`), un
archivo por libro y unidad, en `items/drafts/olimpiada_8/`. Cada pregunta lleva `"borrador": true`,
y el importador rechaza toda pregunta con ese campo (FR-059): el comité revisa cada una — enunciado,
respuesta, distractores, tema y dificultad — y solo entonces borra esa línea.

    python scripts/draft_olympiad_items.py              # escribe los borradores y cuenta
    python scripts/draft_olympiad_items.py --out DIR    # en otra carpeta

Solo lee `items/source/`; no toca el banco, el manifiesto ni la base de datos.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from sympy import Add, Eq, Integer, Mul, Pow, Rational, cancel, latex, solve, sympify, together
from sympy.parsing.sympy_parser import parse_expr

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "items" / "source"
OUT = ROOT / "items" / "drafts" / "olimpiada_8"

GRADE = 8
BOOKS = {
    "caminos8": "Los Caminos del Saber Matemáticas 8 (Santillana)",
    "hipertexto8": "Hipertexto Matemáticas 8 (Santillana)",
}
KINDS = ("numerico", "ecuacion", "simbolico")
DISTRACTORS = 3
MAX_EXPRESSION = 200  # caracteres: más largo, sympy tarda y la opción no cabe en pantalla
MIN_DIFFICULTY, MAX_DIFFICULTY = 400, 2000  # spec 008 FR-010

# Las diez unidades son las mismas en los dos libros. El tema lleva la calificación del estudiante:
# son temas que el curso «Olimpiada 8.°» ya tiene; la sección del libro va como subtema.
UNIT_TOPICS = {
    1: "Pensamiento numérico",
    2: "Expresiones algebraicas",
    3: "Expresiones algebraicas",
    4: "Identidades algebraicas",
    5: "Factorización",
    6: "Expresiones algebraicas",
    7: "Ecuaciones e Inecuaciones",
    8: "Pensamiento variacional",
    9: "Geometría",
    10: "Pensamiento aleatorio",
}

NOTICE = (
    "Borradores generados por scripts/draft_olympiad_items.py a partir de un libro de texto. "
    'Ninguno se importa mientras lleve "borrador": revisa enunciado, respuesta, distractores, '
    "tema y dificultad, cambia los datos si la pregunta debe ser inédita, y borra esa línea."
)

# --- Qué enunciados sirven ------------------------------------------------------------------------

# Remite a algo que el borrador no lleva (una figura, una tabla, otra actividad).
_CONTEXT = re.compile(
    r"\b(figura|gr[áa]fic|tabla|recta num[ée]rica|en la recta|punto [A-Z]\b|p[áa]gina|imagen|"
    r"diagrama|dibuj|plano cartesiano|sombread|anterior|siguiente|el texto|cuadro|"
    r"polinomios dados|expresiones dadas|los datos)",
    re.IGNORECASE,
)
# Pide algo que no tiene una sola respuesta, o que no se elige entre opciones.
_OPEN = re.compile(
    r"\b(inventa|prop[óo]n|explica|justifica|redacta|construye|representa|grafica|"
    r"por ejemplo|escribe (dos|tres)|comprueba si|determina si|v o f|verdadero|falso)\b",
    re.IGNORECASE,
)
# Remite a un juego o una lista del libro.
_PUZZLE = re.compile(r"\b(asocia|relaciona|letra|palabra)\b", re.IGNORECASE)
_BOXES = re.compile(r"□|\\square|\bcompleta\b", re.IGNORECASE)
_FACTORS = re.compile(r"factor|descomp|primos", re.IGNORECASE)
_LINE = re.compile(r"ecuaci[óo]n", re.IGNORECASE)
# A `$…$` pair holding Spanish words: a price («$800.000 y con…»), not a formula.
_PAIR = re.compile(r"(?<!\\)\$([^$]*)\$")
_PROSE = re.compile(r"[a-záéíóúñ]{3,} [a-záéíóúñ]{2,}", re.IGNORECASE)
_OPTIONS = re.compile(r"\bopci[óo]n|\bopciones\b|\(1\)", re.IGNORECASE)


def skip_reason(item: dict) -> str | None:
    """Why a source item cannot become a draft, or None when it can."""
    if item.get("tipo") not in KINDS:
        return "no tiene una respuesta única comprobable"
    if item.get("verificar"):
        return "tiene una duda abierta de la extracción"
    text = item.get("enunciado", "")
    if item.get("figura") or _CONTEXT.search(text):
        return "necesita una figura o un contexto"
    dollars = len(re.findall(r"(?<!\\)\$", text))
    if dollars % 2 or any(_PROSE.search(m) and "\\" not in m for m in _PAIR.findall(text)):
        return "usa $ como signo de pesos"
    if _BOXES.search(text):
        return "pide completar casillas"
    if _OPTIONS.search(text):
        return "ya trae opciones"
    if _OPEN.search(text) or _PUZZLE.search(text):
        return "no se responde eligiendo una opción"
    if item["tipo"] == "numerico" and _FACTORS.search(text):
        return "pide una descomposición, no un número"
    if item["tipo"] == "simbolico" and _LINE.search(text) and "general" in text.lower():
        return "pide la ecuación general de una recta"
    if item["tipo"] == "ecuacion":
        if len(item.get("soluciones") or []) != 1 or "=" not in text:
            return "no es una ecuación escrita con una sola solución"
    return None


# --- Enunciados con símbolos Unicode → LaTeX -----------------------------------------------------

_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_MATH_MARK = set("0123456789+-−*/÷·×=^<>≤≥√∛∞") | set("⁰¹²³⁴⁵⁶⁷⁸⁹⁻₀₁₂₃₄₅₆₇₈₉")
_UNITS = {"km", "cm", "mm", "kg", "min"}
_TRAIL = ".,;:?!"


def _is_math(token: str) -> bool:
    core = token.strip("¿¡").rstrip(_TRAIL)
    if not core or not any(c in _MATH_MARK for c in core):
        return False
    runs = re.findall(r"[^\W\d_]+", core.translate(_SUP).translate(_SUB))
    return all(run.isascii() and len(run) <= 4 and run not in _UNITS for run in runs)


def _sqrt(text: str, mark: str, command: str) -> str:
    out, i = [], 0
    while i < len(text):
        if text[i] != mark:
            out.append(text[i])
            i += 1
            continue
        i += 1
        if i < len(text) and text[i] == "(":
            depth, j = 0, i
            while j < len(text):
                depth += {"(": 1, ")": -1}.get(text[j], 0)
                if depth == 0:
                    break
                j += 1
            out.append(command + "{" + text[i + 1 : j] + "}")
            i = j + 1
        else:
            m = re.match(r"[0-9A-Za-z.,]+", text[i:])
            body = m.group(0) if m else ""
            out.append(command + "{" + body + "}")
            i += len(body)
    return "".join(out)


def _to_latex(span: str) -> str:
    span = span.replace("**", "^")
    span = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", lambda m: "^{" + m.group(0).translate(_SUP) + "}", span)
    span = re.sub(r"[₀₁₂₃₄₅₆₇₈₉]+", lambda m: "_{" + m.group(0).translate(_SUB) + "}", span)
    span = re.sub(r"\^\(([^()]*)\)", r"^{\1}", span)
    span = re.sub(r"\^([A-Za-z0-9]+)", r"^{\1}", span)
    span = re.sub(r"(?<=\d)\*(?=\d)", r"\\cdot ", span)
    span = span.replace("*", "")
    span = _sqrt(_sqrt(span, "√", "\\sqrt"), "∛", "\\sqrt[3]")
    for char, command in (
        ("−", "-"),
        ("÷", "\\div "),
        ("·", "\\cdot "),
        ("×", "\\times "),
        ("≤", "\\le "),
        ("≥", "\\ge "),
        ("∞", "\\infty "),
    ):
        span = span.replace(char, command)
    # A decimal comma, but not the comma of a pair «(4,3)».
    pairs = re.findall(r"\(-?\d+,-?\d+\)", span)
    for i, pair in enumerate(pairs):
        span = span.replace(pair, f"\x00{i}\x00", 1)
    span = re.sub(r"(\d),(\d)", r"\1{,}\2", span)
    for i, pair in enumerate(pairs):
        span = span.replace(f"\x00{i}\x00", pair, 1)
    return span.strip()


def statement_latex(text: str) -> str:
    """A statement written with Unicode symbols, with each formula as LaTeX between `$`. A
    statement that already has `$` is left as it is."""
    if "$" in text:
        return text
    tokens = text.split(" ")
    out, run = [], []

    def flush():
        if not run:
            return
        joined = " ".join(run)
        lead = joined[: len(joined) - len(joined.lstrip("¿¡"))]
        body = joined[len(lead) :]
        trail = body[len(body.rstrip(_TRAIL)) :]
        body = body[: len(body) - len(trail)] if trail else body
        out.append(f"{lead}${_to_latex(body)}${trail}")
        run.clear()

    for token in tokens:
        if _is_math(token):
            run.append(token)
            if token.rstrip() != token.rstrip(_TRAIL):  # a sentence or clause ends here
                flush()
        else:
            flush()
            out.append(token)
    flush()
    return " ".join(out)


# --- Números --------------------------------------------------------------------------------------


def _parse(text: str, evaluate: bool = True):
    return parse_expr(text.replace("^", "**"), evaluate=evaluate)


def _number(value, decimal: bool) -> str:
    """A number as an option shows it: thin-space thousands, decimal comma, `\\dfrac`."""
    if value.is_Integer:
        digits = f"{abs(int(value)):,}".replace(",", "\\,") if abs(value) >= 10000 else None
        return ("-" if value < 0 else "") + (digits or str(abs(int(value))))
    if value.is_Rational:
        p, q = int(value.p), int(value.q)
        if decimal:
            whole, rest = divmod(abs(p), q)
            places = ""
            while rest:
                rest *= 10
                places += str(rest // q)
                rest %= q
            return ("-" if p < 0 else "") + f"{whole}{{,}}{places}"
        return ("-" if p < 0 else "") + f"\\dfrac{{{abs(p)}}}{{{q}}}"
    return latex(value)


def _terminates(value, places: int = 4) -> bool:
    if not value.is_Rational:
        return False
    q = int(value.q)
    for prime in (2, 5):
        while q % prime == 0:
            q //= prime
    return q == 1 and len(_number(value, True).split("{,}")[-1]) <= places


def _with_coefficient(value, rest):
    """`value` times the factors `rest`, written as a student would: no «1 x», no «-1 x»."""
    if not rest:
        return value
    if value == 1:
        return rest[0] if len(rest) == 1 else Mul(*rest, evaluate=False)
    return Mul(value, *rest, evaluate=False)


def _negate(node):
    if node.is_Number:
        return -node
    if node.is_Mul and node.args and node.args[0].is_number:
        return _with_coefficient(-sympify(str(node.args[0])), node.args[1:])
    return Mul(Integer(-1), node, evaluate=False)


def _simple_fraction(node):
    """(p, q) when the node is written as an integer fraction p/q."""
    if node.is_Integer:
        return int(node), 1
    if node.is_Rational:
        return int(node.p), int(node.q)
    if node.is_Mul and len(node.args) == 2:
        a, b = node.args
        if a.is_Integer and b.is_Pow and b.base.is_Integer and b.exp == -1:
            return int(a), int(b.base)
    return None


def _numeric_rules(node):
    """The one-place errors a student makes while computing this node."""
    if node.is_Add:
        for i, arg in enumerate(node.args):
            args = list(node.args)
            args[i] = _negate(arg)
            yield "Cambia el signo de un término", Add(*args, evaluate=False)
        if len(node.args) == 2:
            fractions = [_simple_fraction(a) for a in node.args]
            if all(fractions) and all(q != 1 for _p, q in fractions):
                (p1, q1), (p2, q2) = fractions
                yield "Suma numeradores y denominadores", Rational(p1 + p2, q1 + q2)
    if node.is_Pow and node.exp.is_Number:
        base, exp = node.args
        if exp.is_Integer and exp >= 2:
            yield "Olvida el exponente", base
            yield "Multiplica la base por el exponente", Mul(base, exp, evaluate=False)
        elif exp == Rational(1, 2):
            yield "Olvida la raíz", base
        elif exp == -1 and not base.is_Integer:
            yield "Multiplica en vez de dividir", base


def _everywhere(node, rules):
    """Every tree obtained by applying one rule at one place of `node`."""
    yield from rules(node)
    for i, arg in enumerate(node.args):
        for label, new in _everywhere(arg, rules):
            args = list(node.args)
            args[i] = new
            try:
                yield label, node.func(*args, evaluate=False)
            except Exception:  # noqa: BLE001 — a node that cannot be rebuilt is skipped
                continue


def _round_robin(candidates, rng: random.Random):
    """The candidates grouped by error, one of each error in turn, so three distractors show
    three different errors whenever there are; within an error, the place varies by item, so the
    changed term is not always the first."""
    groups: dict[str, list] = {}
    for label, value in candidates:
        groups.setdefault(label, []).append(value)
    for values in groups.values():
        rng.shuffle(values)
    while any(groups.values()):
        for label in list(groups):
            if groups[label]:
                yield label, groups[label].pop(0)


def _generic_numbers(value, decimal: bool, unit: bool):
    if value.is_Rational and not value.is_Integer and value not in (0, 1, -1):
        yield "Invierte la fracción", 1 / value
    if decimal or unit:
        yield "Corre la coma un lugar", value * 10
        yield "Corre la coma un lugar", value / 10
    if value.is_Integer:
        yield "Se equivoca por uno en la cuenta", value + 1
        yield "Se equivoca por uno en la cuenta", value - 1
    if value != 0 and not unit:
        yield "Cambia el signo del resultado", -value


def _pick_numbers(
    answer, candidates, decimal: bool, render, positive: bool = False
) -> list[tuple[str, str]]:
    shown = {render(answer)}
    picked = []
    for label, value in candidates:
        try:
            value = sympify(value)
            if not (value.is_real and value.is_finite) or value == answer:
                continue
            if positive and value <= 0:
                continue
            if answer.is_Integer and not value.is_Integer:
                continue
            if answer.is_Rational and not value.is_Rational:
                continue
            if decimal and not _terminates(value):
                continue
            text = render(value)
        except Exception:  # noqa: BLE001 — a value sympy cannot settle is not offered
            continue
        if text in shown:
            continue
        shown.add(text)
        picked.append((text, label))
        if len(picked) == DISTRACTORS:
            break
    return picked


def numeric_options(item: dict):
    """(correct option, [(distractor, error)]) for a `numerico` item, or None."""
    answer = sympify(item["respuesta"], rational=True)
    decimal = "." in item["respuesta"] and answer.is_Rational and not answer.is_Integer
    unit = item.get("unidad_respuesta") or item.get("respuesta_unidad")
    suffix = f" {unit}" if unit else ""

    def render(value):
        return f"${_number(value, decimal)}${suffix}"

    tree = _parse(item["expr"], evaluate=False)
    mutated = []
    for label, new in _everywhere(tree, _numeric_rules):
        try:
            mutated.append((label, sympify(str(new), rational=True)))
        except Exception:  # noqa: BLE001
            continue
    candidates = [
        *_round_robin(mutated, random.Random(item["id"])),
        *_generic_numbers(answer, decimal, bool(unit)),
    ]
    positive = bool(unit) and answer > 0  # a measure or a count is never negative
    return render(answer), _pick_numbers(answer, candidates, decimal, render, positive)


def _equation_rules(node):
    yield from _numeric_rules(node)


def equation_options(item: dict):
    """(correct option, [(distractor, error)]) for an `ecuacion` item with one solution."""
    var = sympify(item["incognita"])
    answer = sympify(item["soluciones"][0], rational=True)
    left, right = (_parse(side, evaluate=False) for side in item["ecuacion"].split("=", 1))

    def render(value):
        return f"${latex(var)} = {_number(value, False)}$"

    mutated = []
    for side in (0, 1):
        sides = [left, right]
        if sides[side].is_Add:  # moves a term across without changing its sign
            for term in sides[side].args:
                other = 1 - side
                moved = [None, None]
                moved[side] = Add(*[t for t in sides[side].args if t is not term], evaluate=False)
                moved[other] = Add(sides[other], term, evaluate=False)
                mutated.append(("Transpone un término sin cambiarle el signo", moved))
        for label, new in _everywhere(sides[side], _equation_rules):
            pair = list(sides)
            pair[side] = new
            mutated.append((label, pair))
    solved = []
    for label, (lhs, rhs) in mutated:
        try:
            roots = solve(Eq(sympify(str(lhs)), sympify(str(rhs))), var)
        except Exception:  # noqa: BLE001
            continue
        if len(roots) == 1:
            solved.append((label, roots[0]))
    candidates = [
        *_round_robin(solved, random.Random(item["id"])),
        *_generic_numbers(answer, False, False),
    ]
    return render(answer), _pick_numbers(answer, candidates, False, render)


# --- Expresiones ----------------------------------------------------------------------------------


def _symbolic_rules(node):
    """The one-place errors a student makes while writing this expression."""
    if node.is_Add:
        for i, arg in enumerate(node.args):
            args = list(node.args)
            args[i] = _negate(arg)
            yield "Cambia el signo de un término", Add(*args, evaluate=False)
        if len(node.args) >= 3:
            for i in range(len(node.args)):
                rest = [a for j, a in enumerate(node.args) if j != i]
                yield "Omite un término", Add(*rest, evaluate=False)
    if node.is_Mul:
        head = sympify(str(node.args[0])) if node.args[0].is_number else None
        denominator = any(a.is_Pow and a.base.is_number and a.exp.is_negative for a in node.args)
        if head is not None and head.is_Integer and abs(head) >= 2 and not denominator:
            changed = head / 2 if head % 2 == 0 else head * 2
            if abs(changed) != 1:
                yield "Se equivoca en un coeficiente", _with_coefficient(changed, node.args[1:])
        factors = [a for a in node.args if not a.is_Number]
        if len(factors) >= 2:
            for i, arg in enumerate(node.args):
                whole = arg.is_Add or (arg.is_Pow and (arg.base.is_Add or arg.exp == -1))
                if arg.is_Number or not whole:
                    continue
                rest = [a for j, a in enumerate(node.args) if j != i]
                label = (
                    "Olvida el denominador"
                    if arg.is_Pow and arg.exp == -1
                    else "Deja un factor sin escribir"
                )
                yield label, (rest[0] if len(rest) == 1 else Mul(*rest, evaluate=False))
    if node.is_Pow and node.exp.is_Integer and not node.base.is_Number:
        if node.exp >= 2:
            yield "Se equivoca en un exponente", Pow(node.base, node.exp + 1, evaluate=False)
            if node.base.is_Add:
                yield "Olvida el exponente", node.base


_TIDY = (
    (re.compile(r"\\left\(-1\\right\) ?"), "-"),
    (re.compile(r"(?<![\d.,}])1 \\cdot "), ""),
    (re.compile(r"(?<![\d.,}{])1 (?=[A-Za-z\\])"), ""),
    (re.compile(r"(?<=\{)1 (?=[A-Za-z\\])"), ""),
    (re.compile(r"\+ - "), "- "),
    (re.compile(r"(?<=\{)- - "), ""),
    (re.compile(r"- - "), "+ "),
)


def tidy(text: str) -> str:
    """sympy's printing of an unevaluated tree, as a student writes it: no «1 x», no «(-1)»,
    no «+ -»."""
    for pattern, replacement in _TIDY:
        text = pattern.sub(replacement, text)
    return text


def _monomial_factors(answer):
    """A letter left out of the answer when the answer is one product (a monomial, an mcm): only
    there, never inside a term of a sum, where it would leave a stray number."""
    product = answer
    if answer.is_Mul and any(a.is_Pow and a.exp == -1 for a in answer.args):
        numerators = [a for a in answer.args if not (a.is_Pow and a.exp == -1)]
        product = numerators[0] if len(numerators) == 1 else None
    if product is None or not product.is_Mul:
        return
    for i, arg in enumerate(product.args):
        if arg.is_Symbol or (arg.is_Pow and arg.base.is_Symbol):
            rest = [a for j, a in enumerate(product.args) if j != i]
            if any(not a.is_Number for a in rest):
                new = rest[0] if len(rest) == 1 else Mul(*rest, evaluate=False)
                yield "Deja un factor sin escribir", answer.xreplace({product: new})


def _same(a, b) -> bool:
    try:
        return cancel(together(sympify(str(a)) - sympify(str(b)))) == 0
    except Exception:  # noqa: BLE001 — unknown counts as the same: never offer it
        return True


def symbolic_options(item: dict):
    """(correct option, [(distractor, error)]) for a `simbolico` item."""
    answer = _parse(item["respuesta"], evaluate=False)
    # The answer of a line's equation is the expression of y.
    prefix = "y = " if _LINE.search(item["enunciado"]) and item["unidad"] == 8 else ""
    candidates = [
        *_round_robin(
            [*_everywhere(answer, _symbolic_rules), *_monomial_factors(answer)],
            random.Random(item["id"]),
        ),
        ("Cambia el signo del resultado", _negate(answer)),
    ]
    shown = {tidy(latex(answer))}
    kept, picked = [answer], []
    for label, new in candidates:
        text = tidy(latex(new))
        if text in shown or (answer.free_symbols and not new.free_symbols):
            continue
        if any(_same(new, other) for other in kept):
            continue
        shown.add(text)
        kept.append(new)
        picked.append((f"${prefix}{text}$", label))
        if len(picked) == DISTRACTORS:
            break
    return f"${prefix}{tidy(latex(answer))}$", picked


# --- Borradores -----------------------------------------------------------------------------------

_BUILDERS = {
    "numerico": numeric_options,
    "ecuacion": equation_options,
    "simbolico": symbolic_options,
}


def _subtopic(section: str) -> str:
    return re.sub(r"^(Actividades|Taller \d+)\s+—\s+", "", section).strip()


def draft(item: dict, book: str) -> tuple[dict | None, str | None]:
    """The draft of one source item in the import format, or None with the reason it has none."""
    reason = skip_reason(item)
    if reason:
        return None, reason
    longest = max(len(str(item.get(k) or "")) for k in ("expr", "respuesta", "ecuacion"))
    if longest > MAX_EXPRESSION:
        return None, "la expresión es demasiado larga para una opción"
    try:
        correct, distractors = _BUILDERS[item["tipo"]](item)
    except Exception:  # noqa: BLE001 — what sympy cannot read is counted, never guessed
        return None, "no se pudo leer la expresión"
    if len(distractors) < DISTRACTORS:
        return None, "no salen tres distractores distintos"

    review = []
    content = statement_latex(item["enunciado"])
    if content != item["enunciado"]:
        review.append(
            "El enunciado venía con símbolos Unicode y se pasó a LaTeX: revisa las fórmulas."
        )
    difficulty = int(round(item["dificultad"]))
    if not MIN_DIFFICULTY <= difficulty <= MAX_DIFFICULTY:
        clamped = min(max(difficulty, MIN_DIFFICULTY), MAX_DIFFICULTY)
        review.append(
            f"El libro le da dificultad {difficulty}; se llevó a {clamped}, el borde de la escala."
        )
        difficulty = clamped
    if item.get("erratum"):
        review.append("La extracción corrigió un error del libro: confirma la respuesta.")
    review.append("Viene de un libro de texto: cambia los datos si debe ser inédita.")

    options = [correct, *(text for text, _label in distractors)]
    random.Random(item["id"]).shuffle(options)
    return {
        "borrador": True,
        "grade": GRADE,
        "topic": UNIT_TOPICS[item["unidad"]],
        "subtopic": _subtopic(item["seccion"]),
        "content": content,
        "options": options,
        "correct_option": correct,
        "difficulty": difficulty,
        "distractores": {text: label for text, label in distractors},
        "fuente": {
            "libro": BOOKS[book],
            "id": item["id"],
            "pagina": item.get("pagina_pdf"),
            "referencia": item.get("referencia"),
        },
        "revisar": review,
    }, None


def source_items(source: Path = SOURCE):
    """(book, unit, item) for every extracted item, in file and position order."""
    for book in BOOKS:
        for path in sorted((source / book).glob("u*.json")):
            for item in json.loads(path.read_text(encoding="utf-8")):
                yield book, item["unidad"], item


def build(items) -> tuple[dict[str, dict], Counter, Counter]:
    """{file name: payload}, drafts per book and skip reasons."""
    files: dict[str, list] = {}
    made, skipped = Counter(), Counter()
    for book, unit, item in items:
        result, reason = draft(item, book)
        if result is None:
            skipped[reason] += 1
            continue
        made[book] += 1
        files.setdefault(f"{book}_u{int(unit):02d}.json", []).append(result)
    return (
        {name: {"aviso": NOTICE, "items": rows} for name, rows in sorted(files.items())},
        made,
        skipped,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT, help="carpeta de los borradores")
    parser.add_argument("--source", type=Path, default=SOURCE, help="carpeta de los libros")
    args = parser.parse_args()

    files, made, skipped = build(source_items(args.source))
    args.out.mkdir(parents=True, exist_ok=True)
    for stale in args.out.glob("*_u[0-9][0-9].json"):
        if stale.name not in files:
            stale.unlink()
    for name, payload in files.items():
        assert len(payload["items"]) <= 1500, name  # the import's limit per file
        text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        (args.out / name).write_text(text, encoding="utf-8")

    print(f"Borradores: {sum(made.values())} en {len(files)} archivos ({args.out}).")
    for book, count in sorted(made.items()):
        print(f"  {book}: {count}")
    print(f"Sin borrador: {sum(skipped.values())}.")
    for reason, count in skipped.most_common():
        print(f"  {count:5d}  {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

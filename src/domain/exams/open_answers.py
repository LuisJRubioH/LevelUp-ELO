"""
Spec 006 AB (FR-060 … FR-067): the two kinds of open question.

A **short answer** (a word or a number) is graded on submission against the teacher's accepted
answers, equivalent forms counted, with no AI (FR-062). A **procedure** is a photo of the
student's sheet; a vision model proposes four levels 0–3 — comprensión, estrategia, ejecución,
justificación — so it is worth 0–12, and the teacher decides (FR-064, FR-065). An answer is known
to the AI and the teacher by its code, never by a name. Pure: no I/O.
"""

import json
import re
import unicodedata
from fractions import Fraction

CRITERIA = ("comprension", "estrategia", "ejecucion", "justificacion")
CRITERIA_LABELS = {
    "comprension": "Comprensión del problema",
    "estrategia": "Estrategia",
    "ejecucion": "Ejecución",
    "justificacion": "Justificación",
}
MAX_LEVEL = 3
MAX_SCORE = MAX_LEVEL * len(CRITERIA)  # 12
MAX_OPEN_QUESTIONS = 6
MAX_TEXT = 4000
MAX_SHORT = 200
MAX_ACCEPTED = 10

SHORT = "short"
PROCEDURE = "procedure"
KINDS = (SHORT, PROCEDURE)

# The answer's state (FR-062 … FR-064).
AUTO = "auto"  # a short answer, graded on submission with no AI
PENDING = "pending"  # a procedure photo submitted; the AI has not been asked yet
PROPOSED = "proposed"  # the AI proposed four levels
BLANK = "blank"  # a procedure with no photo: 0 on every criterion, no call
NO_KEY = "no_key"  # no system key: the teacher grades it
FAILED = "failed"  # the provider failed or its reply could not be read

_LEVEL_TEXT = (
    "0 = no aparece; 1 = aparece con errores importantes; 2 = adecuado con fallas menores; "
    "3 = completo y correcto"
)


def answer_code(answer_id: int) -> str:
    """The code an answer goes by with the AI and the teacher: «R-» and its number."""
    return f"R-{int(answer_id):06d}"


def blank_levels() -> dict:
    return {criterion: 0 for criterion in CRITERIA}


def is_blank(text: str | None) -> bool:
    return not (text or "").strip()


def score(levels: dict) -> int:
    """A question's score, 0–12, from its four levels."""
    return sum(int(levels[c]) for c in CRITERIA)


def rubric_prompt(code: str, statement: str, reference: str) -> str:
    """What the vision model reads beside the photo of one procedure: the statement, the
    reference solution and the answer's code — never who wrote it (FR-064)."""
    criteria = "\n".join(f"- {c}: {CRITERIA_LABELS[c]}" for c in CRITERIA)
    keys = ", ".join(f'"{c}": <0-3>' for c in CRITERIA)
    return (
        "Eres evaluador de una olimpiada escolar de matemáticas. La imagen es el procedimiento "
        f"manuscrito de la respuesta {code}. Califícalo con esta rúbrica; cada criterio recibe un "
        f"nivel de 0 a 3 ({_LEVEL_TEXT}). Si la imagen no muestra un procedimiento de este "
        "problema, todos los niveles son 0.\n"
        f"Criterios:\n{criteria}\n\n"
        f"Enunciado:\n{statement}\n\n"
        f"Solución de referencia (puede haber otros caminos válidos):\n{reference or '(no hay)'}\n\n"
        "Responde solo con un objeto JSON, sin texto antes ni después: "
        f'{{{keys}, "comentario": "<una o dos frases sobre el procedimiento>"}}'
    )


def parse_rubric(reply: str | None) -> tuple[dict, str] | None:
    """The four levels and the comment in the AI's reply, or None if it cannot be read: a
    missing criterion, a level outside 0–3 or no JSON object."""
    if not reply:
        return None
    match = re.search(r"\{.*\}", reply, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    levels = {}
    for criterion in CRITERIA:
        value = data.get(criterion)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        if value != int(value) or not 0 <= value <= MAX_LEVEL:
            return None
        levels[criterion] = int(value)
    comment = data.get("comentario")
    return levels, (str(comment).strip()[:500] if comment else "")


def valid_levels(levels: dict) -> bool:
    """Whether a teacher's levels name the four criteria, each 0–3 (FR-064)."""
    if set(levels) != set(CRITERIA):
        return False
    return all(
        isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= MAX_LEVEL
        for v in levels.values()
    )


# ── Short answers (FR-062) ────────────────────────────────────────────────────

_NUMBER = re.compile(r"^[+-]?(\d+([.,]\d+)?|\d+/\d+|[.,]\d+)$")


def normalize_text(text: str) -> str:
    """Case, accents and spaces ignored; a trailing period dropped."""
    decomposed = unicodedata.normalize("NFD", str(text or ""))
    bare = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", "", bare.lower()).rstrip(".")


def as_number(text: str) -> Fraction | None:
    """The value of a number written with a decimal comma or point, or as a fraction; None for
    anything else."""
    compact = normalize_text(text)
    if not _NUMBER.match(compact):
        return None
    try:
        if "/" in compact:
            numerator, denominator = compact.split("/")
            if int(denominator) == 0:
                return None
            return Fraction(int(numerator), int(denominator))
        return Fraction(compact.replace(",", "."))
    except (ValueError, ZeroDivisionError):
        return None


def short_answer_is_right(answer: str, accepted: list[str]) -> bool:
    """Whether a short answer equals one of the accepted ones: the same text once case, accents
    and spaces are ignored, or numbers of equal value (2,5 = 2.5 = 5/2)."""
    given = normalize_text(answer)
    if not given:
        return False
    value = as_number(answer)
    for option in accepted:
        if normalize_text(option) == given:
            return True
        if value is not None and as_number(option) == value:
            return True
    return False


# ── The teacher's decision and the record of manual grades (FR-065 … FR-067) ──

MIN_REASON = 5
MAX_REASON = 500


def automatic_grade(kind: str, auto_correct, ai_status: str) -> dict | None:
    """The grade before any teacher: a short answer's automatic one, and a blank procedure's 0
    on every criterion; any other procedure has none — the AI's levels are only a proposal."""
    if kind == SHORT:
        return {"correct": bool(auto_correct)}
    if ai_status == BLANK:
        return blank_levels()
    return None


def current_grade(kind: str, auto_correct, ai_status: str, teacher_grade) -> dict | None:
    """The grade that counts now: the teacher's when there is one, else the automatic one; None
    while a procedure awaits the teacher."""
    if teacher_grade is not None:
        return dict(teacher_grade)
    return automatic_grade(kind, auto_correct, ai_status)


def valid_grade(kind: str, grade: dict) -> bool:
    """A teacher's grade: `{"correct": bool}` for a short answer, four levels 0–3 for a
    procedure."""
    if kind == SHORT:
        return set(grade) == {"correct"} and isinstance(grade["correct"], bool)
    return valid_levels(grade)


def valid_reason(reason: str) -> bool:
    return MIN_REASON <= len((reason or "").strip()) <= MAX_REASON


def points(kind: str, grade: dict | None) -> tuple[int, int] | None:
    """(points, maximum) of a graded answer: 1 of 1 for a right short answer, 0–12 of 12 for a
    procedure; None while ungraded."""
    if grade is None:
        return None
    if kind == SHORT:
        return (1 if grade.get("correct") else 0, 1)
    return (score(grade), MAX_SCORE)


def open_summary(answers: list[dict]) -> dict:
    """One student's open answers in a template's results (FR-067): short answers right of
    total, procedure points of the decided ones, how many procedures await the teacher, and how
    many grades were set or changed by hand."""
    summary = {
        "short_right": 0,
        "short_total": 0,
        "procedure_points": 0,
        "procedure_max": 0,
        "procedure_pending": 0,
        "manual": 0,
    }
    for a in answers:
        got = points(a["kind"], a["grade"])
        if a["kind"] == SHORT:
            summary["short_total"] += 1
            summary["short_right"] += got[0] if got else 0
        elif got is None:
            summary["procedure_pending"] += 1
        else:
            summary["procedure_points"] += got[0]
            summary["procedure_max"] += got[1]
        summary["manual"] += 1 if a.get("manual") else 0
    return summary


# ── The code on the sheet and the same photo twice (spec 006 CO, FR-082 … FR-084) ──


def same_photo(answers: list[dict]) -> dict[int, list[int]]:
    """For each answer whose photo's fingerprint (`file_hash`) another answer shares, the ids of
    those others, in id order; answers with a photo of their own are left out."""
    by_hash: dict[str, list[int]] = {}
    for a in answers:
        if a.get("file_hash"):
            by_hash.setdefault(a["file_hash"], []).append(a["id"])
    shared: dict[int, list[int]] = {}
    for ids in by_hash.values():
        if len(ids) > 1:
            for answer_id in ids:
                shared[answer_id] = sorted(i for i in ids if i != answer_id)
    return shared

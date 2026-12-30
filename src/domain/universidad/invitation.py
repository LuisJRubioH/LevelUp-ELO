"""Spec 010: the invitation code of a course and the fields typed around it (no I/O)."""

import secrets
import unicodedata

# FR-010: no I, L, O, 0 or 1, which are mistaken for one another.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
LENGTH = 8


def new_invite_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(LENGTH))


def normalize_invite_code(typed: str) -> str:
    return "".join(typed.split()).upper()


def is_invite_code(code: str) -> bool:
    return len(code) == LENGTH and set(code) <= set(ALPHABET)


def _has_control(text: str) -> bool:
    return any(unicodedata.category(c).startswith("C") for c in text)


def clean_student_code(typed: str) -> str | None:
    """FR-056: trimmed, 1–40 characters, no control characters; `None` when refused."""
    text = typed.strip()
    if not 1 <= len(text) <= 40 or _has_control(typed):
        return None
    return text


def course_fields_problem(code: str, name: str, term: str) -> str | None:
    """FR-009: why a course cannot be stored, or `None`. The values arrive trimmed."""
    if _has_control(name) or _has_control(term):
        return "El nombre y el periodo no pueden tener caracteres de control."
    if not (1 <= len(code) <= 20 and code.isascii() and code.isalnum()):
        return "El código del curso debe tener de 1 a 20 letras o números."
    if not 3 <= len(name.strip()) <= 120:
        return "El nombre del curso debe tener de 3 a 120 caracteres."
    if not 1 <= len(term.strip()) <= 20:
        return "Indica el periodo (de 1 a 20 caracteres)."
    return None

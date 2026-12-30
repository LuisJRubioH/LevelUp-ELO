"""Spec 010: the use cases of the University level — courses, invitation code, roster.

Every rule about who may see what is here: a course of another teacher and a course that does not
exist are the same answer (FR-004). Nothing is logged (FR-053).
"""

from datetime import datetime, timezone

from src.domain.universidad import invitation

NO_NAME = "Estudiante sin nombre"
NOT_UNIVERSITY = "Esta función es solo para estudiantes de nivel Universidad."
INVALID_CODE = "Ese código no es válido."
NO_COURSE = "Curso no encontrado."
NO_STUDENT = "Estudiante no encontrado en este curso."
BAD_STUDENT_CODE = "Escribe tu código de estudiante (de 1 a 40 caracteres)."
DUPLICATE_COURSE = "Ya tienes un curso con ese código en ese periodo."
_ATTEMPTS = 5  # a taken invitation code is drawn again; 31^8 codes make one retry rare


class UnivError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class UnivNotFound(UnivError): ...


class UnivForbidden(UnivError): ...


class UnivInvalid(UnivError): ...


class UnivConflict(UnivError): ...


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _course(row: dict) -> dict:
    revoked = row["invite_revoked_at"] is not None
    return {
        "id": row["id"],
        "code": row["code"],
        "name": row["name"],
        "term": row["term"],
        "invite_code": None if revoked else row["invite_code"],
    }


class UnivService:
    def __init__(self, repository):
        self.repository = repository

    # ── Teacher ──

    def create_course(self, teacher_id: int, code: str, name: str, term: str) -> dict:
        code, name, term = code.strip(), name.strip(), term.strip()
        problem = invitation.course_fields_problem(code, name, term)
        if problem:
            raise UnivInvalid(problem)
        for _ in range(_ATTEMPTS):
            course_id = self.repository.univ_create_course(
                teacher_id, code, name, term, invitation.new_invite_code(), _now()
            )
            if course_id is not None:
                return self.teacher_course(teacher_id, course_id)
            if self.repository.univ_course_exists(teacher_id, code, term):
                raise UnivConflict(DUPLICATE_COURSE)
        raise RuntimeError("no free invitation code")

    def teacher_courses(self, teacher_id: int) -> list[dict]:
        return [_course(row) for row in self.repository.univ_get_teacher_courses(teacher_id)]

    def teacher_course(self, teacher_id: int, course_id: int) -> dict:
        row = self.repository.univ_get_teacher_course(course_id, teacher_id)
        if row is None:
            raise UnivNotFound(NO_COURSE)
        return _course(row)

    def regenerate_code(self, teacher_id: int, course_id: int) -> dict:
        self.teacher_course(teacher_id, course_id)
        for _ in range(_ATTEMPTS):
            if self.repository.univ_set_invite_code(
                course_id, teacher_id, invitation.new_invite_code()
            ):
                return self.teacher_course(teacher_id, course_id)
        raise RuntimeError("no free invitation code")

    def deactivate_code(self, teacher_id: int, course_id: int) -> dict:
        self.teacher_course(teacher_id, course_id)
        self.repository.univ_revoke_invite_code(course_id, teacher_id, _now())
        return self.teacher_course(teacher_id, course_id)

    def roster(self, teacher_id: int, course_id: int) -> list[dict]:
        self.teacher_course(teacher_id, course_id)
        rows = self.repository.univ_get_roster(course_id)
        codes = [row["student_code"] for row in rows]
        return [
            {
                "user_id": row["user_id"],
                "display_name": row["display_name"] or NO_NAME,
                "student_code": row["student_code"],
                "enrolled_at": str(row["enrolled_at"])[:19],
                "duplicate_code": codes.count(row["student_code"]) > 1,
            }
            for row in rows
        ]

    def correct_student_code(self, teacher_id: int, course_id: int, user_id: int, typed: str):
        self.teacher_course(teacher_id, course_id)
        student_code = invitation.clean_student_code(typed)
        if student_code is None:
            raise UnivInvalid(BAD_STUDENT_CODE)
        if not self.repository.univ_set_student_code(course_id, user_id, student_code):
            raise UnivNotFound(NO_STUDENT)

    def remove_student(self, teacher_id: int, course_id: int, user_id: int):
        self.teacher_course(teacher_id, course_id)
        if not self.repository.univ_remove_student(course_id, user_id, _now()):
            raise UnivNotFound(NO_STUDENT)

    # ── Student ──

    def _university_student(self, user_id: int) -> dict:
        """The signed-in student's own row; refused unless the level is University, read as the
        catalogue reads it: a missing level counts as University (FR-012, FR-057)."""
        user = self.repository.univ_get_own_user(user_id)
        if not user or (user["education_level"] or "universidad").lower() != "universidad":
            raise UnivForbidden(NOT_UNIVERSITY)
        return user

    def enroll(self, user_id: int, code: str, student_code: str) -> dict:
        user = self._university_student(user_id)  # before the code is looked up (FR-012)
        cleaned = invitation.clean_student_code(student_code)
        if cleaned is None:
            raise UnivInvalid(BAD_STUDENT_CODE)
        invite_code = invitation.normalize_invite_code(code)
        if not invitation.is_invite_code(invite_code):
            raise UnivNotFound(INVALID_CODE)
        course = self.repository.univ_redeem_code(
            invite_code,
            user_id,
            (user["display_name"] or "").strip()[:120] or None,
            cleaned,
            _now(),
        )
        if course is None:
            raise UnivNotFound(INVALID_CODE)
        return course

    def student_courses(self, user_id: int) -> list[dict]:
        user = self._university_student(user_id)
        self.repository.univ_refresh_display_name(
            user_id, (user["display_name"] or "").strip()[:120] or None
        )
        return self.repository.univ_get_student_courses(user_id)

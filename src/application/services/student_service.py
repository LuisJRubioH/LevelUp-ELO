import logging

from src.domain.elo.model import (
    expected_score,
    is_valid_response_time,
    item_difficulty_delta,
    next_rd,
    procedure_grading,
    rating_delta,
)
from src.domain.procedures import classify_upload
from src.domain.selector.item_selector import AdaptiveItemSelector, selection_band
from src.domain.entities import (
    LEVEL_SEMILLERO,
    LEVEL_UNIVERSIDAD,
    VALID_LEVELS,
    catalogue_enrolment_group,
    valid_semillero_grade,
)
from src.domain.invitations import normalise_token
from src.application.interfaces.repositories import IStudentRepository
from src.application.services.rating_read_service import RatingReadService


logger = logging.getLogger(__name__)


class NoTeacherForCourse(PermissionError):
    """Spec 001 FR-028v: the teacher of the student's group does not review the course."""


class StudentService:
    """
    Servicio de aplicación que orquesta los casos de uso del estudiante.
    """

    def __init__(
        self,
        repository: IStudentRepository,
        ai_client=None,
        calibrator=None,
        ratings=None,
    ):
        """El calibrador se inyecta desde la composición (R2).

        `calibrator` es cualquier objeto con `predict(p_raw) -> float`; vive en
        infrastructure/ml porque carga un pickle de disco. Sin él —tests, o
        despliegue sin modelo entrenado— se usa p_raw, que es exactamente lo
        que hacía el calibrador sin modelo. El delta ELO siempre usa p_raw:
        el valor calibrado solo alimenta los dashboards.
        """
        self.repository = repository
        self.ai_client = ai_client
        self._calibrator = calibrator
        # Every current rating, rank and ranking is read through here (spec 001).
        self.ratings = ratings or RatingReadService(repository)

    def get_next_question(
        self,
        student_id,
        course_id,
        topic_filter=None,
        session_correct_ids=None,
        session_wrong_timestamps=None,
        session_questions_count=0,
        block=None,
        subtopic_filter=None,
    ):
        """Choose the next practice item of `course_id` (FR-016–019).

        `block` narrows the pool to a thematic block (concursos); `topic_filter` to one topic
        (practice from the map) when that topic has items. The selection rating is the topic's
        rating with a filter, otherwise the course rating (spec 001, FR-029a). `subtopic_filter`
        narrows a topic's pool to one subtopic while it has items (spec 008 FR-095, a step of the
        10.° and 11.° route); the rating stays the topic's.
        """
        session_correct_ids = session_correct_ids or set()
        session_wrong_timestamps = session_wrong_timestamps or {}

        pool = self.repository.get_items_from_db(course_id=course_id, block=block)
        narrowed_to_subtopic = False
        # Refuerzo desde el mapa: restringir a un tópico del curso.
        # Solo si quedan ítems — evita un pool vacío por un tópico inexistente.
        if topic_filter:
            by_topic = [i for i in pool if i.get("topic") == topic_filter]
            if by_topic:
                pool = by_topic
                if subtopic_filter:
                    by_subtopic = [i for i in pool if i.get("subtopic") == subtopic_filter]
                    if by_subtopic:
                        pool = by_subtopic
                        narrowed_to_subtopic = True

        answered_ids = set(self.repository.get_answered_item_ids(student_id))
        current_elo, current_rd = self.ratings.selection_state(student_id, course_id, topic_filter)

        # Excluir siempre las respondidas correctamente en esta sesión
        eligible = [i for i in pool if i["id"] not in session_correct_ids]

        # Prioridad 1: no vistas (no en DB histórica ni en sesión fallida)
        unseen = [
            i
            for i in eligible
            if i["id"] not in answered_ids and i["id"] not in session_wrong_timestamps
        ]

        # Prioridad 2: falladas en sesión con intervalo ≥ 3 preguntas
        wrong_available = [
            i
            for i in eligible
            if i["id"] in session_wrong_timestamps
            and session_questions_count - session_wrong_timestamps[i["id"]] >= 3
        ]

        # Prioridad 3: históricas no de esta sesión (ni en cooldown)
        historical = [
            i
            for i in eligible
            if i["id"] in answered_ids and i["id"] not in session_wrong_timestamps
        ]

        filtered = unseen or wrong_available or historical

        # Si no hay candidatos, reiniciar o declarar maestría
        if not filtered:
            if current_elo < 1800:
                filtered = eligible or pool
                if narrowed_to_subtopic:
                    filtered = self._rotate_step_items(
                        student_id, course_id, topic_filter, subtopic_filter, filtered
                    )
            else:
                return None, "mastery"

        # Seleccionar óptima
        from src.domain.elo.model import Item

        selector = AdaptiveItemSelector(*selection_band(current_rd))
        items_objs = [Item(difficulty=i["difficulty"]) for i in filtered]
        target_item_obj = selector.select_optimal_item(current_elo, items_objs)

        if target_item_obj:
            # Dos ítems pueden tener la misma dificultad: conservar la identidad
            # sorteada, sin volver a escoger el primero que tenga ese valor.
            item_data = next(
                data for obj, data in zip(items_objs, filtered) if obj is target_item_obj
            )
            return item_data, "ok"
        return None, "empty"

    def _rotate_step_items(self, student_id, course_id, topic, subtopic, candidates):
        """Spec 008 FR-129 (delivery VE): a route step whose items the student has all seen
        serves, of `candidates`, none of the items of its last answers to the step — up to three,
        and never all of them — so the same question does not come back twice in a row."""
        if len(candidates) < 2:
            return candidates
        recent = [
            row["item_id"]
            for row in self.repository.get_subtopic_answer_sequence(student_id, course_id)
            if row["topic"] == topic and row["subtopic"] == subtopic
        ]
        held = set(recent[-min(3, len(candidates) - 1) :])
        return [i for i in candidates if i["id"] not in held] or candidates

    def submit_procedure(
        self, student_id, item_id, item_content, image_data, mime_type, file_hash
    ) -> dict:
        """Spec 001 block 7: one upload, classified by the domain — a copy of another student's
        file is graded 0 in the same transaction; the student's own file again is refused
        (FR-024i … FR-024k). Returns {"outcome", "submission_id", "grading"}."""
        return self.repository.submit_procedure(
            student_id,
            item_id,
            item_content,
            image_data,
            mime_type,
            file_hash,
            classify_upload,
            lambda contribution, rating: procedure_grading(0.0, contribution, rating),
        )

    def process_answer(
        self,
        user_id,
        item_data,
        selected_option,
        reasoning,
        time_taken,
        request_id=None,
        request_fingerprint=None,
    ):
        """Process one practice answer (spec 001, FR-001…FR-010, FR-015, FR-029).

        The rating moved is the item's own (course, topic); the repository reads it under lock
        and calls `compute`. An attempt outside 3–600 s (or an explicit 0 s) is recorded with
        before = after and moves nothing (FR-008, FR-008a, FR-009). Returns
        `(is_correct, result)` with `elo_before`, `elo_after`, `rd_after` and `elo_valid`.
        """
        is_correct = selected_option == item_data["correct_option"]
        score = 1.0 if is_correct else 0.0
        valid = is_valid_response_time(time_taken)
        result = {"confidence_score": None, "error_type": "none"}

        def compute(state):
            """Domain calculation on the state read under lock (no I/O)."""
            rating, rd, difficulty = state["elo"], state["rd"], state["item_difficulty"]
            item_rd = state["item_rd"]
            if valid:
                rating_after = rating + rating_delta(rating, rd, difficulty, score)
                rd_after = next_rd(rd)
                if state.get("is_test_user"):
                    # FR-008b: a test account's answer moves its own rating, never the item.
                    difficulty_after, item_rd_after = difficulty, item_rd
                else:
                    # FR-005a: a new item (high uncertainty) learns faster from real answers.
                    difficulty_after = difficulty + item_difficulty_delta(
                        rating, difficulty, score, item_rd
                    )
                    item_rd_after = next_rd(item_rd)
            else:
                rating_after, rd_after, difficulty_after = rating, rd, difficulty
                item_rd_after = item_rd

            # The calibrated value only feeds dashboards; the delta always uses the raw P.
            p_success = expected_score(rating, difficulty)
            p_display = self._calibrator.predict(p_success) if self._calibrator else p_success

            result.update(
                elo_before=rating, elo_after=rating_after, rd_after=rd_after, elo_valid=valid
            )
            attempt_data = {
                "is_correct": is_correct,
                "difficulty": difficulty,
                "topic": state.get("topic", item_data.get("topic")),
                "elo_before": rating,
                "elo_after": rating_after,
                "rating_deviation": rd_after,
                "elo_valid": valid,
                "prob_failure": 1.0 - p_display,
                "expected_score": p_display,
                "time_taken": time_taken,
                "confidence_score": result["confidence_score"],
                "error_type": result["error_type"],
            }
            return attempt_data, difficulty_after, item_rd_after

        save_kwargs = dict(user_id=user_id, item_id=item_data["id"], compute=compute)
        if request_id is not None:
            save_kwargs.update(request_id=request_id, request_fingerprint=request_fingerprint)
        if self.repository.save_answer_transaction(**save_kwargs) is False:
            result["idempotent_replay"] = True
            return is_correct, result

        # Achievements never block the answer, but a failure is logged (FR-015).
        try:
            new_badges = self._check_and_award_achievements(
                user_id=user_id, is_correct=is_correct, new_elo=result["elo_after"]
            )
            if new_badges:
                result["new_badges"] = new_badges
        except Exception:
            logger.exception("Awarding achievements failed for user %s", user_id)

        return is_correct, result

    # ── CATÁLOGO DE BADGES ────────────────────────────────────────────────────
    # Definición: (badge_id, label, descripción, check_fn(user_id, is_correct, new_elo, repo))

    _BADGE_CATALOG = [
        {
            "badge_id": "first_correct",
            "label": "Primera respuesta correcta",
            "icon": "⭐",
            "desc": "Respondiste correctamente tu primera pregunta",
        },
        {
            "badge_id": "elo_1000",
            "label": "ELO 1000",
            "icon": "🥈",
            "desc": "Alcanzaste ELO 1000 en un tópico",
        },
        {
            "badge_id": "elo_1500",
            "label": "ELO 1500",
            "icon": "🥇",
            "desc": "Alcanzaste ELO 1500 en un tópico",
        },
        {
            "badge_id": "elo_2000",
            "label": "ELO 2000",
            "icon": "🏆",
            "desc": "Alcanzaste ELO 2000 en un tópico — Maestro",
        },
        {
            "badge_id": "streak_5",
            "label": "Racha de 5 días",
            "icon": "🔥",
            "desc": "Estudiaste 5 días seguidos",
        },
        {
            "badge_id": "streak_10",
            "label": "Racha de 10 días",
            "icon": "🔥🔥",
            "desc": "Estudiaste 10 días seguidos",
        },
        {
            "badge_id": "attempts_100",
            "label": "100 respuestas",
            "icon": "💯",
            "desc": "Respondiste 100 preguntas en total",
        },
        {
            "badge_id": "attempts_500",
            "label": "500 respuestas",
            "icon": "🚀",
            "desc": "Respondiste 500 preguntas en total",
        },
    ]

    def _check_and_award_achievements(
        self, user_id: int, is_correct: bool, new_elo: float
    ) -> list[dict]:
        """Verifica qué badges debe recibir el usuario y los otorga si aplica.

        Retorna la lista de badges recién desbloqueados (vacía si ninguno nuevo).
        """
        repo = self.repository
        awarded_now = []

        # ─ first_correct
        if is_correct:
            if repo.award_achievement(user_id, "first_correct"):
                awarded_now.append("first_correct")

        # ─ ELO thresholds (basado en el ELO de este tópico)
        for threshold, badge_id in [(2000, "elo_2000"), (1500, "elo_1500"), (1000, "elo_1000")]:
            if new_elo >= threshold:
                if repo.award_achievement(user_id, badge_id):
                    awarded_now.append(badge_id)
                break  # Solo otorgar el más alto nuevo

        # ─ Rachas
        streak = repo.get_study_streak(user_id)
        for days, badge_id in [(10, "streak_10"), (5, "streak_5")]:
            if streak >= days:
                if repo.award_achievement(user_id, badge_id):
                    awarded_now.append(badge_id)
                break  # Solo otorgar el más alto nuevo

        # ─ Total de intentos
        total = repo.get_total_attempts_count(user_id)
        for count, badge_id in [(500, "attempts_500"), (100, "attempts_100")]:
            if total >= count:
                if repo.award_achievement(user_id, badge_id):
                    awarded_now.append(badge_id)
                break  # Solo otorgar el más alto nuevo

        # Mapear badge_ids a info completa
        catalog_map = {b["badge_id"]: b for b in self._BADGE_CATALOG}
        return [catalog_map[bid] for bid in awarded_now if bid in catalog_map]

    def get_groups_for_course(self, course_id: str) -> list:
        """Devuelve los grupos disponibles para inscribirse en un curso específico."""
        return self.repository.get_available_groups_for_course(course_id)

    def enroll_from_catalogue(self, user_id: int, course_id: str) -> None:
        """Enrol only in a course of the student's catalogue (spec 001 FR-028m) that the teacher
        of the student's group reviews (FR-028v, delivery TCH).

        Raises PermissionError for a course outside the catalogue and NoTeacherForCourse (a
        PermissionError) when the group's teacher does not review it. The enrolment is recorded
        with the student's own group and joins no other: other groups, and courses outside the
        catalogue, are reached through `enroll_by_invitation`. A course already enrolled is left
        as it is, so an enrolment made through an invitation keeps its group.
        """
        if course_id not in {c["id"] for c in self.get_available_courses(user_id)}:
            raise PermissionError("The course is not in the student's catalogue.")
        if course_id in {e["id"] for e in self.repository.get_user_enrollments(user_id)}:
            return
        group_id = catalogue_enrolment_group(self.repository.get_student_group(user_id), course_id)
        if group_id is None:
            raise NoTeacherForCourse("No teacher of the student's group reviews this course.")
        self.repository.enroll_user(user_id, course_id, group_id)

    def catalogue_enrolment_allowed(self, user_id: int) -> set:
        """The catalogue courses `enroll_from_catalogue` would enrol the student in (FR-028w)."""
        group = self.repository.get_student_group(user_id)
        return {
            c["id"]
            for c in self.get_available_courses(user_id)
            if catalogue_enrolment_group(group, c["id"]) is not None
        }

    def enroll_by_invitation(self, user_id: int, code: str) -> dict:
        """Redeem a single-use invitation: enrol in its group's course, at any level (spec 001
        FR-028l, FR-028q … FR-028s).

        A semillero student needs a grade, checked before the invitation is touched
        (PermissionError otherwise), so a refused student leaves it unused. What the student
        typed is normalised (letter case, spaces and hyphens ignored); the repository consumes
        the invitation and enrols in one transaction and returns {"status", "course_id",
        "group_id"} — only "ok" consumed it. Neither the level nor the grade changes, and the
        course does not join the catalogue: it is accessible but never current for the overall
        rating.
        """
        level = (self.repository.get_education_level(user_id) or "").lower()
        if level == LEVEL_SEMILLERO and not valid_semillero_grade(
            self.repository.get_grade(user_id)
        ):
            raise PermissionError("A semillero student needs a grade to use an invitation.")
        return self.repository.redeem_group_invitation(user_id, normalise_token(code))

    def ensure_enrolled(self, user_id: int, course_id: str) -> None:
        """Practice, answers and diagnostics only in an enrolled course (spec 001 FR-037, FR-037a).

        An enrolment from the student's level and one made through an invitation are both rows
        of the student's enrolments, so both pass. Raises PermissionError otherwise, including
        for a course that does not exist.
        """
        enrolled = {e["id"] for e in self.repository.get_user_enrollments(user_id)}
        if course_id not in enrolled:
            raise PermissionError("The student is not enrolled in that course.")

    def get_available_courses(self, user_id: int) -> list:
        """Devuelve los cursos disponibles para el nivel educativo del estudiante.

        El nivel se lee desde la base de datos (fuente de verdad), nunca
        desde la sesión, garantizando el filtro estricto de catálogo.
        Un estudiante de Colegio NUNCA recibe cursos de Universidad y viceversa.
        """
        level = self.repository.get_education_level(user_id) or LEVEL_UNIVERSIDAD
        if level.lower() not in VALID_LEVELS:
            level = LEVEL_UNIVERSIDAD
        grade = None
        if level == LEVEL_SEMILLERO:
            grade = self.repository.get_grade(user_id)
        return self.repository.get_available_courses_by_level(level, grade=grade)

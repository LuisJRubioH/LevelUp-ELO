"""
api/schemas/teacher.py
======================
Pydantic schemas para los endpoints del docente y admin.
"""

from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import BaseModel, Field, model_validator

from src.domain.invitations import MAX_INVITATIONS_PER_REQUEST


# ── Grupos ────────────────────────────────────────────────────────────────────


class CreateGroupRequest(BaseModel):
    course_id: str
    group_name: str = Field(..., min_length=1, max_length=80)


class GroupResponse(BaseModel):
    # No reusable invitation code: groups are joined with single-use invitations (spec 001
    # FR-028u).
    group_id: int
    name: str
    course_id: str | None
    student_count: int = 0


# ── Invitaciones de un solo uso (spec 001, delivery INV) ──────────────────────


class CreateInvitationsRequest(BaseModel):
    count: int = Field(1, ge=1, le=MAX_INVITATIONS_PER_REQUEST)


class CreatedInvitationsResponse(BaseModel):
    tokens: list[str]  # XXXXX-XXXXX
    ttl_days: int


class InvitationView(BaseModel):
    id: int
    token: str  # XXXXX-XXXXX
    status: str  # unused | used | expired | revoked (FR-028t)
    created_at: str
    expires_at: str
    used_at: str | None = None
    used_by_name: str | None = None  # the student's public name (spec 004 FR-023)


class InvitationsResponse(BaseModel):
    ttl_days: int
    invitations: list[InvitationView]


# ── Dashboard ─────────────────────────────────────────────────────────────────


class StudentSummary(BaseModel):
    user_id: int
    username: str
    global_elo: float
    total_attempts: int
    accuracy: float  # 0.0–1.0
    last_activity: str | None


class StudentAIAnalysisRequest(BaseModel):
    api_key: str = ""
    # Campos para filtros cascada (opcionales para compatibilidad)
    group_id: int | None = None
    group_name: str | None = None
    education_level: str | None = None


class DashboardResponse(BaseModel):
    teacher_id: int
    groups: list[GroupResponse]
    students: list[StudentSummary]


# ── Procedimientos ────────────────────────────────────────────────────────────


class GradeRequest(BaseModel):
    submission_id: int
    teacher_score: float = Field(..., ge=0, le=100)
    teacher_feedback: str | None = None
    # Spec 001 FR-024g: the review being graded, as the queue gave it; a retry with the same
    # round returns the recorded result. Absent: the current review.
    review_round: int | None = Field(default=None, ge=1)


class GradeResponse(BaseModel):
    submission_id: int
    teacher_score: float
    # Spec 001 FR-024f: the amount applied to the rating, never the computed delta.
    elo_delta: float
    status: str
    computed_delta: float | None = None
    # None when the contribution of a procedure graded before block 7 is unknown (FR-024h).
    contribution: float | None = None
    review_round: int | None = None


class ProcedureGradingEntry(BaseModel):
    """One grading of a procedure (spec 001 FR-024e, US9-AS8)."""

    review_round: int
    grade: float
    computed_delta: float
    correction: float | None
    applied: float
    contribution_after: float | None
    grader_name: str | None  # None: the system, for a copy (FR-024i)
    reason: str
    created_at: str | None


class ProcedureCopy(BaseModel):
    """A procedure graded 0 automatically as a copy (spec 001 FR-024i). Never names the
    student who sent the file first."""

    submission_id: int
    student_id: int
    student_name: str
    item_id: str
    item_content: str | None
    reviewed_at: str | None


class PendingProcedure(BaseModel):
    submission_id: int
    student_id: int
    # Spec 004 FR-023: the display name, else the username (N5).
    student_name: str
    item_id: str
    item_content: str | None
    ai_score: float | None
    ai_feedback: str | None = None  # spec 006 FR-051: shown beside the AI score
    status: str
    created_at: str
    has_image: bool = False  # True si hay imagen disponible para ver
    review_round: int = 1  # spec 001 FR-024g: sent back with the grade


# ── Reporte por estudiante ────────────────────────────────────────────────────


class StudentReportResponse(BaseModel):
    user_id: int
    username: str
    global_elo: float
    topic_breakdown: dict  # topic → {rating, rd, attempts}
    recent_attempts: list[dict]
    procedure_history: list[dict]


# ── Admin ─────────────────────────────────────────────────────────────────────


class UserAdminRow(BaseModel):
    user_id: int
    username: str
    role: str
    approved: bool
    active: bool
    education_level: str | None
    group_name: str | None


class ApproveTeacherRequest(BaseModel):
    user_id: int
    action: str = Field(..., pattern="^(approve|reject)$")


class ChangeGroupRequest(BaseModel):
    student_id: int
    new_group_id: int | None


# ── Sprint C: Plantillas de examen del docente ───────────────────────────────


class OpenQuestionIn(BaseModel):
    """Spec 006 FR-060: an open question of a template — a short answer with its accepted
    answers, or a procedure with its reference solution; neither reaches a student (FR-061)."""

    kind: Literal["short", "procedure"]
    statement: str = Field(..., min_length=1, max_length=4000)
    accepted_answers: list[Annotated[str, Field(min_length=1, max_length=200)]] = Field(
        default_factory=list, max_length=10
    )
    reference_solution: str = Field(default="", max_length=4000)

    @model_validator(mode="after")
    def _short_needs_an_answer(self):
        if self.kind == "short" and not any(a.strip() for a in self.accepted_answers):
            raise ValueError("Una pregunta de respuesta corta necesita al menos una respuesta.")
        return self


class OpenQuestionOut(OpenQuestionIn):
    id: int


class OpenGradeRequest(BaseModel):
    """Spec 006 FR-066: a teacher's grade for one open answer — `{"correct": bool}` for a short
    answer, the four levels 0–3 for a procedure — and the reason, always required."""

    grade: dict
    reason: str = Field(..., min_length=5, max_length=500)


class ExamTemplateCreateRequest(BaseModel):
    course_id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1, max_length=140)
    time_limit_min: int = Field(default=20, ge=5, le=180)
    item_ids: list[str] = Field(..., min_length=1, max_length=60)
    open_questions: list[OpenQuestionIn] = Field(default_factory=list, max_length=6)
    # Spec 006 IN (FR-068, FR-071, FR-072): attempts (0 = unlimited), practice test, weight of
    # the open questions in an attempt's grade.
    max_attempts: int = Field(default=1, ge=0, le=5)
    practice: bool = False
    open_weight: int = Field(default=0, ge=0, le=100)
    # Spec 006 SO (FR-074): items each attempt draws (0 = every item of the template).
    draw_count: int = Field(default=0, ge=0, le=60)
    # Spec 006 CL (FR-096): how many of each institution and grade go on (0 = a ranking only),
    # how a tie at the cut is settled, and the previous phase's template.
    quota: int = Field(default=0, ge=0, le=50)
    tie_rule: Literal["all", "break"] = "all"
    previous_template_id: int | None = None


class ExamTemplatePatchRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=140)
    time_limit_min: int | None = Field(default=None, ge=5, le=180)
    item_ids: list[str] | None = Field(default=None, min_length=1, max_length=60)
    # Spec 006 FR-060: replaces every open question; locked once a student started (FR-031).
    open_questions: list[OpenQuestionIn] | None = Field(default=None, max_length=6)
    # Spec 006 IN: locked once a student started, like the items (FR-031).
    max_attempts: int | None = Field(default=None, ge=0, le=5)
    practice: bool | None = None
    open_weight: int | None = Field(default=None, ge=0, le=100)
    draw_count: int | None = Field(default=None, ge=0, le=60)
    # Spec 006 CL: they change at any time; `previous_template_id` sent as null removes it.
    quota: int | None = Field(default=None, ge=0, le=50)
    tie_rule: Literal["all", "break"] | None = None
    previous_template_id: int | None = None


class ExamTemplateResponse(BaseModel):
    id: int
    teacher_id: int
    course_id: str
    title: str
    time_limit_min: int
    item_ids: list[str]
    archived: bool
    created_at: str
    # Spec 006 X2: a template with no assignment is a draft (FR-030); once a student has started
    # it, its items are locked (FR-031).
    assigned: bool = False
    locked: bool = False
    open_questions: list[OpenQuestionOut] = []
    max_attempts: int = 1
    practice: bool = False
    open_weight: int = 0
    draw_count: int = 0
    quota: int = 0
    tie_rule: str = "all"
    previous_template_id: int | None = None
    # Spec 006 OR (FR-114): "author" for the teacher's own template, "organizer" for one they
    # co-organise — then `author_name` names its author.
    role: str = "author"
    author_name: str | None = None


class OrganizersRequest(BaseModel):
    """Spec 006 OR (FR-112): the teachers to add as co-organisers of each of the templates."""

    template_ids: list[int] = Field(..., min_length=1, max_length=30)
    teacher_ids: list[int] = Field(..., min_length=1, max_length=20)


class ExamAssignmentCreateRequest(BaseModel):
    """Asigna una plantilla a uno o varios grupos con ventana de tiempo opcional."""

    group_ids: list[int] = Field(..., min_length=1, max_length=50)
    starts_at: datetime | None = Field(
        default=None,
        description="ISO 8601; sin zona = UTC. None = abierto desde ya.",
    )
    ends_at: datetime | None = Field(
        default=None,
        description="ISO 8601; sin zona = UTC. None = sin fecha de cierre.",
    )

    @model_validator(mode="after")
    def _ends_after_it_starts(self):
        if self.starts_at and self.ends_at and _utc(self.ends_at) <= _utc(self.starts_at):
            raise ValueError("La fecha de cierre debe ser posterior a la de apertura.")
        return self


def _utc(value: datetime) -> datetime:
    """A time with no zone is UTC."""
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


class ExamAssignmentResponse(BaseModel):
    id: int
    template_id: int
    group_id: int
    group_name: str
    starts_at: str | None
    ends_at: str | None
    created_at: str


class ItemCatalogEntry(BaseModel):
    """Resumen de item para que el docente lo seleccione al armar el examen."""

    id: str
    content: str
    difficulty: float
    topic: str
    tags: list[str] = []
    own: bool = False  # spec 008 FR-172: written by the teacher who reads the catalogue
    image_url: str | None = None  # of the teacher's own questions only


# ── Spec 003 L4: a student's learning path, read only ───────────────────────


class PathAnswer(BaseModel):
    """One answer as the teacher reads it: where, right or wrong, the tag (N11: no value)."""

    label: str
    is_expected: bool | None = None
    misconception_tag: str | None = None
    answered_at: str


class PathOutcome(BaseModel):
    diagnostic_correct: int
    post_correct: int
    items: int
    outcome: str  # gain | flat


class PathRecordNode(BaseModel):
    node_id: str
    title: str
    state: str | None = None  # None = not started
    answers: list[PathAnswer]
    outcome: PathOutcome | None = None


class StudentPathResponse(BaseModel):
    student_id: int
    course_id: str
    nodes: list[PathRecordNode]


class TeacherRouteStep(BaseModel):
    """Spec 008 FR-131: a step of a student's 10.° and 11.° route as the teacher reads it — no
    objective, card or lesson, only where the student is."""

    step_id: str
    kind: str  # subtopic | lesson
    unit: str
    unit_title: str
    title: str
    answers: int = 0
    correct: int = 0
    state: str  # completed | current | available | blocked


class StudentRouteResponse(BaseModel):
    """Spec 008 FR-131: one student's route in a course with a route."""

    student_id: int
    course_id: str
    done: int
    total: int
    steps: list[TeacherRouteStep]


class GroupRouteStudent(BaseModel):
    """Spec 008 FR-132: a student of the group — steps done and the step they are on."""

    user_id: int
    name: str
    done: int
    current: str | None = None  # the title of the first step not done; None when all are
    stuck: bool = False  # spec 006 FR-133: stuck on that step (STUCK_ANSWERS answers, not done)


class GroupRouteStep(BaseModel):
    """Spec 008 FR-132: a step of the course — how many of the group did it and are on it."""

    step_id: str
    unit: str
    unit_title: str
    title: str
    completed: int
    current: int


class GroupRouteResponse(BaseModel):
    """Spec 008 FR-132: the route of a group whose course has one."""

    group_id: int
    course_id: str
    total: int
    students: list[GroupRouteStudent]
    steps: list[GroupRouteStep]

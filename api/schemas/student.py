"""
api/schemas/student.py
======================
Pydantic schemas para los endpoints del estudiante.
"""

from typing import Literal

from pydantic import BaseModel, Field

# ── Preguntas ─────────────────────────────────────────────────────────────────


class NextQuestionRequest(BaseModel):
    course_id: str = Field(..., description="Curso activo del estudiante")
    topic: str | None = Field(default=None, description="Tópico específico (opcional)")
    # Spec 008 FR-095: a step of the 10.° and 11.° route narrows practice to its subtopic.
    subtopic: str | None = Field(default=None, description="Subtema del tópico (opcional)")
    block: str | None = Field(default=None, description="Bloque temático (DIAN/SENA)")
    session_correct_ids: list[str] = Field(
        default_factory=list,
        description="IDs de ítems respondidos correctamente en esta sesión",
    )
    session_wrong_timestamps: dict[str, int] = Field(
        default_factory=dict,
        description="item_id → pregunta_num en que fue fallada en sesión",
    )
    session_questions_count: int = Field(default=0, ge=0)


class FichaRef(BaseModel):
    """Spec 008 FC (FR-086, FR-088): a content card named where it can be opened."""

    id: str
    title: str
    subtopic: str
    kind: str = "ficha"  # spec 008 FR-091: «lesson» for an entry lesson (no subtopic)


class ItemResponse(BaseModel):
    id: str
    content: str
    difficulty: float
    topic: str
    options: list[str]
    image_url: str | None = None
    image_alt: str | None = None  # spec 008 FR-173: how its teacher describes the image
    image_size: str | None = None  # small, medium or wide; None = as the bank's
    tags: list[str] = []
    ficha: FichaRef | None = None  # spec 008 FR-088: the card of the item's subtopic


class AnswerPreview(BaseModel):
    """The change the engine will apply to the item's topic rating (FR-030)."""

    on_correct: float
    on_wrong: float


class NextQuestionResponse(BaseModel):
    item: ItemResponse | None
    status: str  # "ok", "empty", "course_empty"
    preview: AnswerPreview | None = None


# ── Respuestas ────────────────────────────────────────────────────────────────


class AnswerRequest(BaseModel):
    item_id: str = Field(..., description="ID del ítem respondido")
    item_data: dict | None = Field(
        default=None,
        description="Compatibilidad con clientes anteriores; el servidor ignora estos datos.",
        deprecated=True,
    )
    selected_option: str = Field(..., description="Opción elegida por el estudiante")
    reasoning: str | None = Field(
        default="", description="Razonamiento del estudiante (para KatIA)"
    )
    time_taken: float | None = Field(
        default=None,
        ge=0,
        description="Segundos en responder. Ausente = 30 s; un 0 explícito es inválido (FR-008a).",
    )
    elo_topic: str | None = Field(
        default=None,
        description="Ignorado: el rating es siempre el (curso, tópico) del ítem (spec 001).",
        deprecated=True,
    )


class AnswerResponse(BaseModel):
    is_correct: bool
    elo_before: float
    elo_after: float
    rd_after: float
    delta_elo: float
    elo_valid: bool  # whether this attempt moved any rating (FR-008, FR-008a, FR-009)
    cog_data: dict
    # Spec 001 FR-014 (delivery UZ): the item's correct option, sent only once the student has
    # answered it, so practice can show it before the next question; None for a reserved item.
    correct_option: str | None = None


# ── Stats y ELO ──────────────────────────────────────────────────────────────


class TopicELO(BaseModel):
    topic: str
    rating: float
    rd: float
    approximate: bool = False  # True = a reconciled baseline, not exact history (FR-034a)
    origin: str | None = None


class CourseRatingView(BaseModel):
    """One course of the student (spec 001): derived rating, shown value and label (FR-028j)."""

    course_id: str
    course_name: str
    rating: float | None
    display_rating: int | None
    rank_label: str | None
    current_context: bool  # False = an earlier level/grade, shown as history (FR-028c)
    topics: list[TopicELO]


class SubtopicResult(BaseModel):
    """Spec 008 FR-042: one subtopic of the study report — never a rating."""

    course_id: str
    course_name: str
    topic: str
    subtopic: str
    attempts: int
    correct: int
    share_correct: float


class LeagueTopicResult(BaseModel):
    """Spec 007 FR-070: one topic of the League's answers — for study, never a rating."""

    course_id: str
    course_name: str
    topic: str
    answers: int
    correct: int
    share_correct: float
    source: Literal["league"] = "league"


class LeagueItemResult(BaseModel):
    """Spec 007 FR-070, O-S3: an item missed in the League, with its statement to study — never
    the key or the difficulty (FR-032)."""

    item_id: str
    course_id: str
    topic: str
    answers: int
    missed: int
    last_answered_at: str
    source: Literal["league"] = "league"
    content: str
    options: list[str]
    image_url: str | None = None


class LeagueStatsResponse(BaseModel):
    """Spec 007 FR-070 (O-S6): the League's answers beside the practice figures, not inside
    them; the same shape for the student and for their teacher."""

    answers: int
    correct: int
    topics: list[LeagueTopicResult]  # weakest first
    items: list[LeagueItemResult]  # the most missed, at most 5


class StudentStatsResponse(BaseModel):
    user_id: int
    global_elo: float | None  # None while the diagnostic is pending (FR-028b)
    display_rating: int | None = None  # what screens show next to rank_label (FR-028j)
    overall_status: str = "rated"  # "rated" | "pending_diagnostic"
    topic_elos: list[TopicELO]
    course_ratings: list[CourseRatingView] = []
    total_attempts: int
    study_streak: int
    rank_label: str | None = None
    subtopics: list[SubtopicResult] = []  # spec 008 FR-042, weakest first


# ── Cursos y matrículas ───────────────────────────────────────────────────────


class CourseResponse(BaseModel):
    id: str
    name: str
    block: str
    enrolled: bool
    group_id: int | None = None
    diagnostic_done: bool = False
    # False for a course the student reached by invitation outside their catalogue (FR-028l).
    in_catalogue: bool = True
    # True for a catalogue course the teacher of the student's group reviews: `POST /enroll`
    # accepts it (spec 001 FR-028v, FR-028w). Any other needs an invitation.
    enrollable: bool = False


class EnrollRequest(BaseModel):
    """Catalogue enrolment, recorded with the student's own group (spec 001 FR-028v). It joins no
    other group: a group is joined only through its invitation code (`EnrollByCodeRequest`), so a
    `group_id` sent here is ignored."""

    course_id: str


class EnrollByCodeRequest(BaseModel):
    invite_code: str


# ── Procedimientos ────────────────────────────────────────────────────────────


class ProcedureSubmitResponse(BaseModel):
    submission_id: int
    ai_score: float | None
    ai_feedback: str | None
    status: str
    # Spec 001 FR-024i: a file another student uploaded first is graded 0 at once, as a copy;
    # `elo_delta` is then the amount applied to the rating (FR-024f).
    is_copy: bool = False
    teacher_score: float | None = None
    elo_delta: float | None = None


# ── Modo Examen ───────────────────────────────────────────────────────────────


class ExamStartRequest(BaseModel):
    # Required: an empty id selects no course, and the bank query would return every course.
    course_id: str = Field(..., min_length=1, description="Curso para el examen")
    n_questions: int = Field(default=10, ge=1, le=30, description="Número de preguntas (máx 30)")
    time_limit_minutes: int = Field(
        default=20, ge=5, le=180, description="Minutos disponibles para el examen"
    )
    template_id: int | None = Field(
        default=None,
        description=(
            "ID de plantilla de examen creada por el docente. Si se proporciona, "
            "se usa esa lista de items y se ignoran n_questions y time_limit_minutes. "
            "Si es None, se genera un examen estándar con curva de dificultad."
        ),
    )


class ExamTemplateSummary(BaseModel):
    """Resumen visible al estudiante: solo título + nº de preguntas + tiempo."""

    id: int
    title: str
    course_id: str
    n_questions: int
    time_limit_min: int
    created_at: str
    window_ends_at: str | None = None  # si la asignación tiene ends_at, lo expone
    # Spec 006 IN (FR-069, FR-071): the attempts the template allows (0 = unlimited), how many
    # the student still has (None = unlimited) and whether it is a practice test.
    max_attempts: int = 1
    attempts_left: int | None = 1
    practice: bool = False


class PendingExam(BaseModel):
    """Resumen para el badge de notificación en el sidebar."""

    template_id: int
    title: str
    course_id: str
    course_name: str
    time_limit_min: int
    # Spec 006 IN (FR-069, FR-071): the attempts the template allows (0 = unlimited), how many
    # the student still has (None = unlimited) and whether it is a practice test.
    max_attempts: int = 1
    attempts_left: int | None = 1
    practice: bool = False


class ExamOpenQuestion(BaseModel):
    """Spec 006 FR-061: what a student sees of an open question — its statement and kind, never
    an accepted answer or a reference solution; on a resume, whether its photo is in."""

    id: int
    statement: str
    kind: str
    has_photo: bool = False
    # Spec 006 CO (FR-082): a procedure's answer code, the only thing the student writes on the
    # sheet they photograph; None for a short answer.
    code: str | None = None


class ExamStartResponse(BaseModel):
    session_id: str
    items: list[ItemResponse]
    n_questions: int
    time_limit_seconds: int
    course_id: str
    # Spec 006 FR-025: true when the start resumed a session the student had already begun.
    resumed: bool = False
    open_questions: list[ExamOpenQuestion] = []
    # Spec 006 GU (FR-080): on a resume, the answers the server saved as they were marked — the
    # option per item and the text per short open question (keyed by its id).
    saved_answers: dict[str, str] = {}
    saved_open_answers: dict[str, str] = {}


class ExamSavedAnswerRequest(BaseModel):
    """Spec 006 GU (FR-078): the option a student just marked for an item, or None to clear it."""

    session_id: str = Field(..., min_length=1, max_length=64)
    item_id: str = Field(..., min_length=1, max_length=200)
    selected_option: str | None = Field(default=None, max_length=4000)


class ExamSavedOpenRequest(BaseModel):
    """Spec 006 GU (FR-079): the text typed so far for a short open question."""

    session_id: str = Field(..., min_length=1, max_length=64)
    question_id: int
    text: str = Field(default="", max_length=200)


class ExamAnswerItem(BaseModel):
    item_id: str
    selected_option: str
    time_taken: float | None = None


class ExamOpenAnswer(BaseModel):
    """Spec 006 FR-062: a typed short answer; empty when none was typed."""

    question_id: int
    text: str = Field(default="", max_length=200)


class ExamSubmitRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=64)
    answers: list[ExamAnswerItem] = Field(..., description="Respuestas del estudiante")
    total_time_taken: float | None = Field(None, description="Tiempo total en segundos")
    course_id: str = Field(default="", description="ID del curso examinado")
    course_name: str = Field(default="", description="Nombre del curso examinado")
    template_id: int | None = Field(
        default=None, description="Plantilla del docente (para análisis de resultados)"
    )
    open_answers: list[ExamOpenAnswer] = Field(default_factory=list, max_length=6)


class ExamSubmitResponse(BaseModel):
    results: list[dict]
    correct_count: int
    total_questions: int
    score_pct: float
    global_elo_after: float | None  # overall rating at submission; None while pending
    # Spec 006 FR-062: the short answers graded on submission (right or wrong, never the accepted
    # answers), and the procedure answers awaiting review (a teacher decides them, FR-065).
    open_results: list[dict] = []
    open_pending: int = 0


class ExamOpenPhotoResponse(BaseModel):
    """Spec 006 FR-063: the procedure question whose photo was kept."""

    question_id: int
    has_photo: bool = True


# ── Examen diagnóstico (inicio de materia) ────────────────────────────────────


class DiagnosticQuestion(BaseModel):
    id: str
    content: str
    topic: str | None = None
    difficulty: int = 1000
    options: list[str] = Field(default_factory=list)
    image_url: str | None = None


class DiagnosticStatusResponse(BaseModel):
    completed: bool
    course_id: str
    course_name: str = ""
    questions: list[DiagnosticQuestion] | None = None
    result: dict | None = None


class DiagnosticAnswerItem(BaseModel):
    item_id: str
    selected_option: str = ""  # "" = no contestada / "no lo sé"


class DiagnosticSubmitRequest(BaseModel):
    answers: list[DiagnosticAnswerItem] = Field(default_factory=list)
    course_name: str = ""


class DiagnosticResultResponse(BaseModel):
    # The diagnostic's own estimate and placement league: a record, never shown (FR-020a, FR-031a).
    initial_elo: float
    score_pct: float
    league: dict
    themes: list[dict]  # breakdown + `outcome` per topic: "initialized" | "kept" (FR-020b, c)
    correct_total: int
    answered: int
    completed: bool = True
    course_rating: dict | None = None  # the one figure shown: the current rating (FR-020a)
    outcome_summary: str | None = None  # "initialized" | "kept" | "mixed" (FR-020c)


# ── Mapa de contenido (nodos = tópicos del curso) ─────────────────────────────


class MapNode(BaseModel):
    topic: str
    label: str = ""
    label_key: str | None = None
    node_id: str | None = None
    node_type: str = "practice"
    elo: float | None  # None = topic not rated yet: shown as pending, never as 1000
    rd: float | None
    approximate: bool = False  # the topic rating is a reconciled baseline (FR-034a)
    item_count: int
    state: str  # completed | current | available | blocked
    fichas: list[FichaRef] = []  # spec 008 FR-086: the cards of this topic's subtopics


class FichaBlock(BaseModel):
    """A paragraph or display formula (`text`) or a list (`items`) of a ficha (spec 008 FC)."""

    kind: str  # p | math | ul | ol | table | image
    text: str | None = None
    items: list[str] | None = None
    header: list[str] | None = None  # table (delivery LE)
    rows: list[list[str]] | None = None
    src: str | None = None  # image (delivery LI): the served art's URL path
    alt: str | None = None


class FichaErrorSection(BaseModel):
    title: str
    quote: str
    body: list[FichaBlock]


class FichaResponse(BaseModel):
    """Spec 008 FR-087: a content card for the student — never its error's catalogue tag."""

    id: str
    course_id: str
    title: str
    topic: str
    subtopic: str
    purpose: str
    prerequisites: str
    idea: list[FichaBlock]
    example: list[FichaBlock]
    error: FichaErrorSection


class LessonSection(BaseModel):
    title: str
    blocks: list[FichaBlock]


class WarmupQuestion(BaseModel):
    """Spec 008 FR-178: an opening question of an entry lesson. It is not rated, so the screen
    gets the answer and its reason and checks the choice itself."""

    stem: str
    options: list[str]
    answer: int
    why: str


class LessonResponse(BaseModel):
    """Spec 008 FR-092: an entry lesson without a rating — never a catalogue tag."""

    id: str
    course_id: str
    title: str
    topic: str
    purpose: str
    prerequisites: str
    intro: list[FichaBlock]
    sections: list[LessonSection]
    warmup: list[WarmupQuestion] = []


class RouteStep(BaseModel):
    """Spec 008 FR-094: a step of the 10.° and 11.° route — a subtopic or an entry lesson."""

    step_id: str  # the map's id, used as a key only: the screen never shows it
    kind: str  # subtopic | lesson
    unit: str  # N1 … N4
    unit_title: str
    title: str
    topic: str
    subtopic: str = ""
    objective: str
    prerequisites: list[str] = []
    item_count: int = 0
    answers: int = 0
    correct: int = 0
    state: str  # completed | current | available | blocked (spec 008 FR-117)
    ficha: FichaRef | None = None  # a subtopic's card
    lesson: FichaRef | None = None  # a lesson step's lesson


class CourseMapResponse(BaseModel):
    course_id: str
    course_name: str = ""
    diagnostic_done: bool
    nodes: list[MapNode]
    # Spec 008 FR-094: the 10.° and 11.° courses walk the map's route; others carry none.
    route: list[RouteStep] = []
    # Spec 003 L1: a teacher of the course (or an admin) reads the path without progress.
    preview: bool = False


class LessonEventRequest(BaseModel):
    event: str = Field(
        ...,
        description=("node_viewed | objectives_viewed | math_convention_viewed | node_completed"),
    )


class LessonInteractionRequest(BaseModel):
    interaction_id: str = Field(..., min_length=1, max_length=80)
    selected_option: str = Field(..., min_length=1, max_length=160)


class LessonInteractionResponse(BaseModel):
    interaction_id: str
    selected_option: str
    is_expected: bool | None = None
    misconception_tag: str | None = None
    feedback_key: str
    # Spec 003 L4: «gain» or «flat» when this answer finished the post-diagnostic.
    outcome: str | None = None


class LessonDetailResponse(BaseModel):
    node_id: str
    node_type: str
    course_id: str
    i18n_prefix: str
    next_node_id: str | None = None
    state: str
    presentation: str
    explored_complex_branch: bool = False
    affects_elo: bool
    is_safe_zone: bool
    optional_branch: bool
    objectives: list[str]
    optional_objectives: list[str]
    interactions: list[dict] = Field(default_factory=list)
    staircase: dict | None = None
    content: dict | None = None
    unlock_after: str | None = None
    progress: dict
    # Spec 003 L1: read only — nothing the viewer sends is stored.
    preview: bool = False


class PathReviewNode(BaseModel):
    node_id: str
    label_key: str


class PathSummaryResponse(BaseModel):
    """The student's path summary (spec 003 N6)."""

    course_id: str
    completed_nodes: int
    total_nodes: int
    overall_status: str
    review: list[PathReviewNode]


# ── Socrático ─────────────────────────────────────────────────────────────────


class SocraticRequest(BaseModel):
    item_id: str
    item_content: str | None = Field(default=None, deprecated=True)
    student_message: str = Field(..., min_length=1, max_length=1000)
    # Spec 005 FR-020: the option the student marked, if any; ignored unless it is one of the
    # item's options. `item_content` is kept for older clients and not used: the statement is
    # read from the item.
    selected_option: str | None = Field(default=None, max_length=500)
    course_id: str | None = None
    api_key: str = Field(
        default="",
        description="API key del proveedor de IA (opcional — usa la del sistema si vacía)",
    )
    lang: str = Field(default="es", description="Idioma de la respuesta de KatIA: 'es' o 'en'.")

"""
api/routers/teacher.py
======================
Endpoints del panel del docente:
  GET  /teacher/dashboard         → resumen de grupos y estudiantes
  GET  /teacher/groups            → grupos del docente
  POST /teacher/groups            → crear grupo
  POST /teacher/groups/{id}/invitations → invitaciones de un solo uso (spec 001 INV)
  GET  /teacher/groups/{id}/invitations → invitaciones del grupo y su estado
  DELETE /teacher/invitations/{id}      → anular una invitación sin usar
  GET  /teacher/procedures        → cola de procedimientos pendientes
  POST /teacher/procedures/grade  → calificar procedimiento
  GET  /teacher/student/{id}      → reporte detallado de un estudiante
  GET  /teacher/export            → descarga CSV/XLSX de datos
"""

import io
import re
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, Response, status
from pydantic import BaseModel, Field
from fastapi.responses import StreamingResponse

from api.ai_target import TIMED_OUT, UNAVAILABLE, ai_target
from api.dependencies import CurrentUser, RepoDep, refuse_observer, require_role
from api.exam_attempts import graded, graded_attempts
from api.classification import template_classification
from api.exam_record import FORMATS as RECORD_FORMATS
from api.exam_record import build_record, record_file
from api.exam_record import filename as record_filename
from api.exam_submission import finish_ran_out
from api.final_board import awards_board, live_board
from src.domain.bank.catalogue import bank_only
from src.domain.exams.board import CRITERIA as BOARD_CRITERIA
from api.institution_report import FORMATS as REPORT_FORMATS
from api.institution_report import institution_report, institutions_of, report_file
from src.domain.identity import comparable_key
from src.domain.pvp.exhibition import valid_minutes as valid_exhibition_minutes
from api.schemas.student import LeagueStatsResponse
from api.schemas.teacher import (
    ApproveTeacherRequest,
    OpenGradeRequest,
    OrganizersRequest,
    ChangeGroupRequest,
    CreateGroupRequest,
    CreateInvitationsRequest,
    CreatedInvitationsResponse,
    ExamAssignmentCreateRequest,
    ExamAssignmentResponse,
    ExamTemplateCreateRequest,
    ExamTemplatePatchRequest,
    ExamTemplateResponse,
    GradeRequest,
    GradeResponse,
    GroupResponse,
    InvitationsResponse,
    InvitationView,
    ItemCatalogEntry,
    PendingProcedure,
    ProcedureCopy,
    ProcedureGradingEntry,
    GroupRouteResponse,
    StudentPathResponse,
    StudentReportResponse,
    StudentRouteResponse,
    StudentAIAnalysisRequest,
    UserAdminRow,
)
from src.application.services.study_report_service import StudyReportService
from src.application.services.teacher_service import TeacherService
from src.domain.exams.open_answers import (
    PROCEDURE,
    SHORT,
    answer_code,
    current_grade,
    open_summary,
    points,
    same_photo,
    valid_grade,
    valid_reason,
)
from src.domain.exams.attempts import rules_or_default
from src.domain.exams.draw import valid_draw
from src.domain.exams.results import template_results
from src.domain.entities import LEVEL_SEMILLERO, valid_semillero_grade
from src.domain.invitations import format_token
from src.infrastructure.security.hashing_service import generate_temporary_password
from api.websocket.connections import close_user_sync
from src.domain.learning.prealgebra import lesson_course, path_record
from src.domain.procedures import ReviewRoundSuperseded
from api.config import settings
from api.rate_limit import limiter
from api.routers.student import _course_route
from api.ruta import route_of
from src.domain.elo.console import STUCK_ANSWERS

router = APIRouter(
    prefix="/teacher",
    tags=["teacher"],
    # Spec 006 FR-042; OB (FR-085): a read-only account is refused too.
    dependencies=[require_role("teacher"), refuse_observer],
)


def _svc(repo) -> TeacherService:
    """Composición: la capa de entrada es la que conoce infrastructure (R2)."""
    from src.infrastructure.external_api.ai_client import get_pedagogical_analysis

    return TeacherService(repository=repo, pedagogical_analysis=get_pedagogical_analysis)


def _require_teacher_student(repo, student_id: int, user: dict) -> dict:
    """The student as this teacher sees them, with `group_id` set to the teacher's group.

    Same students as the dashboard: those whose main group is the teacher's, and those enrolled
    through one of the teacher's groups (joining a second group by code replaces the main one).
    """
    student = repo.get_user_by_id(student_id)
    if not student or student.get("role") != "student":
        raise HTTPException(status_code=404, detail="Estudiante no encontrado.")
    own = {group["group_id"] for group in repo.get_groups_by_teacher(user["user_id"])}
    candidates = [student.get("group_id")] + [
        enrolment.get("group_id") for enrolment in repo.get_user_enrollments(student_id)
    ]
    group_id = next((group for group in candidates if group in own), None)
    if group_id is None:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado.")
    return {**student, "group_id": group_id}


# ── Dashboard ─────────────────────────────────────────────────────────────────


Window = Literal["7", "30", "all"]


def _days(window: str) -> int | None:
    """Spec 006 FR-043: the last 7 or 30 days, or the whole history (None)."""
    return None if window == "all" else int(window)


def _stuck_step(rows: list[dict]) -> str | None:
    """Spec 006 FR-133: the title of the route step the student is on when it is a practice step
    with `STUCK_ANSWERS` answers or more and still not completed; else None."""
    current = next((r for r in rows if r["state"] == "current"), None)
    if current and current["kind"] == "subtopic" and current["answers"] >= STUCK_ANSWERS:
        return current["title"]
    return None


def _stuck_steps(repo, links: list[dict]) -> dict:
    """Spec 006 FR-133: student id → {course id → the step they are stuck on}, for the courses
    with a 10.° and 11.° route that link them to the teacher. Each course's items are read once."""
    items, stuck = {}, {}
    for link in links:
        course_id = link["course_id"]
        if not course_id or not route_of(course_id):
            continue
        if course_id in stuck.get(link["user_id"], {}):
            continue
        if course_id not in items:
            items[course_id] = repo.get_items_from_db(course_id=course_id)
        step = _stuck_step(_route_rows(repo, link["user_id"], course_id, items[course_id]))
        stuck.setdefault(link["user_id"], {})[course_id] = step
    return {uid: {c: t for c, t in steps.items() if t} for uid, steps in stuck.items()}


@router.get("/dashboard")
def dashboard(user: CurrentUser, repo: RepoDep, days: Window = "30"):
    """The teacher's students (spec 006 FR-040) with their attempts in the window (FR-043), the
    groups and the server's summary (FR-041), each set on its own basis (FR-041a, FR-041b)."""
    svc = _svc(repo)
    students = repo.get_teacher_dashboard_stats(user["user_id"], days=_days(days))
    groups = repo.get_groups_by_teacher(user["user_id"])
    links = repo.get_teacher_student_links(user["user_id"])
    stuck = _stuck_steps(repo, links)
    summary = svc.ratings.console_summary(
        [
            {
                "user_id": s["user_id"],
                "accuracy": s["accuracy"],
                "total_attempts": s["total_attempts"],
                "stuck": stuck.get(s["user_id"], {}),
            }
            for s in students
        ],
        links,
        {g["group_id"]: g["course_id"] for g in groups},
    )
    # FR-041c: each row carries its «Todos» rating and no other — not the overall rating, which
    # counts courses of other teachers (FR-040, N7).
    places = {entry["user_id"]: entry for entry in summary["ranking"]}
    for s in students:
        s.update(
            display_rating=places[s["user_id"]]["display_rating"],
            rank_label=places[s["user_id"]]["rank_label"],
        )
    # The group's reusable code (V1 still reads it) is not sent: spec 001 FR-028u.
    groups = [{k: v for k, v in g.items() if k != "invite_code"} for g in groups]
    return {"students": students, "groups": groups, "summary": summary}


# ── Grupos ────────────────────────────────────────────────────────────────────


@router.get("/groups", response_model=list[GroupResponse])
def get_groups(user: CurrentUser, repo: RepoDep):
    """Lista de grupos del docente con contador de estudiantes."""
    rows = repo.get_groups_by_teacher(user["user_id"])
    result = []
    for r in rows:
        row = (
            dict(r)
            if isinstance(r, dict)
            else {
                "id": r[0],
                "name": r[1],
                "course_id": r[2] if len(r) > 2 else None,
                "student_count": r[4] if len(r) > 4 else 0,
            }
        )
        result.append(
            GroupResponse(
                group_id=row.get("group_id") or row.get("id"),  # both keys present
                name=row["name"],
                course_id=row.get("course_id"),
                student_count=row.get("student_count", 0),
            )
        )
    return result


@router.get("/groups/{group_id}/route", response_model=GroupRouteResponse)
def group_route(group_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 008 FR-132: the 10.° and 11.° route of the teacher's group — each student's steps
    done and the step they are on, and per step how many did it and are on it. The group's
    students are those the dashboard lists for it, by main group or enrolment (spec 006 FR-040).
    404 for a group not of this teacher or whose course has no route."""
    group = next(
        (g for g in repo.get_groups_by_teacher(user["user_id"]) if g["group_id"] == group_id),
        None,
    )
    course_id = group.get("course_id") if group else None
    if not course_id or not route_of(course_id):
        raise HTTPException(status_code=404, detail="Este grupo no tiene ruta de pasos")
    members = {
        link["user_id"]
        for link in repo.get_teacher_student_links(user["user_id"])
        if link["group_id"] == group_id
    }
    names = {
        row["user_id"]: row["name"]
        for row in repo.get_teacher_dashboard_stats(user["user_id"], days=None)
        if row["user_id"] in members
    }
    items = repo.get_items_from_db(course_id=course_id)
    students, steps = [], []
    for student_id in sorted(names, key=lambda uid: names[uid].lower()):
        rows = _route_rows(repo, student_id, course_id, items)
        if not steps:
            steps = [
                {k: row[k] for k in ("step_id", "unit", "unit_title", "title")}
                | {"completed": 0, "current": 0}
                for row in rows
            ]
        for step, row in zip(steps, rows):
            step["completed"] += row["state"] == "completed"
            step["current"] += row["state"] == "current"
        students.append(
            {
                "user_id": student_id,
                "name": names[student_id],
                "done": sum(1 for row in rows if row["state"] == "completed"),
                "current": next((r["title"] for r in rows if r["state"] == "current"), None),
                # Spec 006 FR-133: stuck on the step they are on.
                "stuck": _stuck_step(rows) is not None,
            }
        )
    if not steps:  # a group with no student yet still names its steps
        steps = [
            {k: row[k] for k in ("step_id", "unit", "unit_title", "title")}
            | {"completed": 0, "current": 0}
            for row in _route_rows(repo, None, course_id, items)
        ]
    return {
        "group_id": group_id,
        "course_id": course_id,
        "total": len(steps),
        "students": students,
        "steps": steps,
    }


@router.post("/groups", status_code=status.HTTP_201_CREATED, response_model=GroupResponse)
def create_group(body: CreateGroupRequest, user: CurrentUser, repo: RepoDep):
    """Crea un nuevo grupo para el docente."""
    if bank_only(body.course_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta materia es solo un banco de preguntas; elige otra para el grupo.",
        )
    svc = _svc(repo)
    ok, msg, group_id = svc.create_new_group(user["user_id"], body.course_id, body.group_name)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)
    return GroupResponse(
        group_id=group_id,
        name=body.group_name,
        course_id=body.course_id,
        student_count=0,
    )


# ── Invitaciones de un solo uso (spec 001, delivery INV) ──────────────────────
# The repository answers None / "not_found" for a group or an invitation that is not this
# teacher's (an admin has none): 404, revealing nothing about it (FR-028p, FR-028t).


@router.post(
    "/groups/{group_id}/invitations",
    status_code=status.HTTP_201_CREATED,
    response_model=CreatedInvitationsResponse,
)
def create_invitations(
    group_id: int, body: CreateInvitationsRequest, user: CurrentUser, repo: RepoDep
):
    """FR-028p: 1–50 single-use invitations to the teacher's own group."""
    ttl_days = settings.invitation_ttl_days
    tokens = repo.create_group_invitations(user["user_id"], group_id, body.count, ttl_days)
    if tokens is None:
        raise HTTPException(status_code=404, detail="Grupo no encontrado.")
    return CreatedInvitationsResponse(tokens=[format_token(t) for t in tokens], ttl_days=ttl_days)


@router.post("/groups/{group_id}/members/from/{source_group_id}")
def add_members_from_group(group_id: int, source_group_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 001 FR-028x: the students of one of the teacher's groups (main group or enrolment
    through it) join another of the teacher's groups — enrolled in its course with it, as a
    redeemed invitation enrols them — and keep the first. A semillero student without a grade is
    skipped, as an invitation refuses them. 404 when either group is not this teacher's or the
    target has no course."""
    own = {g["group_id"]: g for g in repo.get_groups_by_teacher(user["user_id"])}
    target = own.get(group_id)
    if source_group_id not in own or not target or not target.get("course_id"):
        raise HTTPException(status_code=404, detail="Grupo no encontrado.")
    if source_group_id == group_id:
        raise HTTPException(status_code=400, detail="Elige otro grupo.")
    members = sorted(
        {
            link["user_id"]
            for link in repo.get_teacher_student_links(user["user_id"])
            if link["group_id"] == source_group_id
        }
    )
    counts = {"added": 0, "already": 0, "skipped": 0}
    for student_id in members:
        level = (repo.get_education_level(student_id) or "").lower()
        if level == LEVEL_SEMILLERO and not valid_semillero_grade(repo.get_grade(student_id)):
            counts["skipped"] += 1
            continue
        result = repo.enroll_in_teacher_group(user["user_id"], student_id, group_id)
        if result == "invalid":
            raise HTTPException(status_code=404, detail="Grupo no encontrado.")
        counts["added" if result == "ok" else "already"] += 1
    return counts


@router.get("/groups/{group_id}/invitations", response_model=InvitationsResponse)
def list_invitations(group_id: int, user: CurrentUser, repo: RepoDep):
    """FR-028t: the group's invitations, newest first, with their state."""
    rows = repo.get_group_invitations(user["user_id"], group_id)
    if rows is None:
        raise HTTPException(status_code=404, detail="Grupo no encontrado.")
    return InvitationsResponse(
        ttl_days=settings.invitation_ttl_days,
        invitations=[InvitationView(**{**r, "token": format_token(r["token"])}) for r in rows],
    )


@router.delete("/invitations/{invitation_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_invitation(invitation_id: int, user: CurrentUser, repo: RepoDep):
    """FR-028t: revoke an unused, unexpired invitation of the teacher's own group."""
    outcome = repo.revoke_group_invitation(user["user_id"], invitation_id)
    if outcome == "not_found":
        raise HTTPException(status_code=404, detail="Invitación no encontrada.")
    if outcome != "revoked":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Solo se puede anular una invitación sin usar y vigente.",
        )


# ── Procedimientos ────────────────────────────────────────────────────────────


@router.get("/procedures", response_model=list[PendingProcedure])
def pending_procedures(user: CurrentUser, repo: RepoDep):
    """Cola de procedimientos pendientes de calificación."""
    rows = repo.get_pending_submissions_for_teacher(user["user_id"])
    result = []
    for r in rows:
        row = dict(r) if isinstance(r, dict) else {}
        if not row:
            continue
        has_image = bool(
            row.get("storage_url") or row.get("image_data") or row.get("procedure_image_path")
        )
        result.append(
            PendingProcedure(
                submission_id=row.get("id", 0),
                student_id=row.get("student_id") or row.get("user_id", 0),
                student_name=row.get("student_name") or "",
                item_id=row.get("item_id", ""),
                item_content=row.get("item_content"),
                ai_score=row.get("ai_proposed_score"),
                ai_feedback=row.get("ai_feedback"),
                status=row.get("status", "pending"),
                created_at=str(row.get("submitted_at") or row.get("created_at", "")),
                has_image=has_image,
                review_round=row.get("review_round") or 1,
            )
        )
    return result


@router.get("/procedures/copies", response_model=list[ProcedureCopy])
def procedure_copies(user: CurrentUser, repo: RepoDep):
    """Spec 001 FR-024i: procedures graded 0 automatically as copies in this teacher's groups,
    last 30 days. Never the student who sent the file first."""
    return [
        ProcedureCopy(
            submission_id=r["submission_id"],
            student_id=r["student_id"],
            student_name=r["student_name"] or "",
            item_id=r["item_id"],
            item_content=r.get("item_content"),
            reviewed_at=str(r["reviewed_at"]) if r.get("reviewed_at") else None,
        )
        for r in repo.get_recent_procedure_copies_for_teacher(user["user_id"])
    ]


@router.get("/procedures/{submission_id}/gradings", response_model=list[ProcedureGradingEntry])
def procedure_gradings(submission_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 001 FR-024e: every grading of a procedure, for the teacher of the student's group."""
    rows = repo.get_procedure_gradings(submission_id, teacher_id=user["user_id"])
    if rows is None:
        raise HTTPException(status_code=404, detail="Procedimiento no encontrado.")
    fields = ProcedureGradingEntry.model_fields
    return [ProcedureGradingEntry(**{k: r[k] for k in fields}) for r in rows]


@router.get("/procedures/{submission_id}/image")
def procedure_image(submission_id: int, user: CurrentUser, repo: RepoDep):
    """Retorna la imagen de un procedimiento (desde Supabase Storage o BYTEA)."""
    from fastapi.responses import Response as FastAPIResponse

    rows = repo.get_pending_submissions_for_teacher(user["user_id"])
    row = next(
        (
            dict(r)
            for r in rows
            if (dict(r) if isinstance(r, dict) else {}).get("id") == submission_id
        ),
        None,
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Procedimiento no encontrado."
        )

    image_bytes: bytes | None = None
    mime = row.get("mime_type") or "image/jpeg"

    # Intentar desde Supabase Storage primero
    storage_url = row.get("storage_url")
    if storage_url and hasattr(repo, "resolve_storage_image"):
        try:
            image_bytes = repo.resolve_storage_image(storage_url)
        except Exception:
            pass

    # Fallback a BYTEA en DB. The queue leaves image_data out when the row has a storage_url
    # (so it does not load every image); read it for this one submission if Storage failed.
    if not image_bytes:
        image_bytes = row.get("image_data") or repo.get_submission_image_data(submission_id)

    if not image_bytes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Imagen no disponible.")

    return FastAPIResponse(content=bytes(image_bytes), media_type=mime)


@router.post("/procedures/grade", response_model=GradeResponse)
def grade_procedure(body: GradeRequest, user: CurrentUser, repo: RepoDep):
    """Califica un procedimiento y aplica al rating solo la diferencia con su contribución
    anterior (spec 001 bloque 7, FR-024d). Un reintento con la misma `review_round` devuelve el
    mismo resultado sin aplicar nada (FR-024g); una ronda que el estudiante reemplazó al reenviar
    responde 409 (FR-024l)."""
    # Usar la misma cola autorizada que el panel/visor; no confiar en el ID enviado por el
    # cliente. Fuera de la cola solo se admite el reintento de una ronda ya calificada, que el
    # repositorio comprueba contra el grupo del docente.
    submission = next(
        (
            row
            for row in repo.get_pending_submissions_for_teacher(user["user_id"])
            if row["id"] == body.submission_id
        ),
        None,
    )
    if submission is None and body.review_round is None:
        raise HTTPException(status_code=404, detail="Procedimiento pendiente no encontrado.")

    svc = _svc(repo)
    try:
        result = svc.grade_procedure(
            submission_id=body.submission_id,
            teacher_score=body.teacher_score,
            feedback=body.teacher_feedback or "",
            teacher_id=user["user_id"],
            review_round=body.review_round,
        )
    except ReviewRoundSuperseded as exc:
        # FR-024l: the student resubmitted while this review was open; nothing was graded.
        raise HTTPException(
            status_code=409,
            detail="El estudiante reenvió este procedimiento; revisa el envío nuevo antes de calificar.",
        ) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    # Notificar al estudiante en tiempo real (WebSocket), una sola vez por calificación.
    try:
        if submission and result["created"]:
            from api.websocket.notifications import notify_sync

            notify_sync(
                room=f"student_{submission['student_id']}",
                event="procedure_graded",
                data={
                    "submission_id": body.submission_id,
                    "teacher_score": result["grade"],
                    "elo_delta": result["applied"],
                    "computed_delta": result["computed_delta"],
                    "feedback": body.teacher_feedback or "",
                },
            )
    except Exception:
        pass  # No fallar el endpoint si la notificación falla

    return GradeResponse(
        submission_id=body.submission_id,
        teacher_score=result["grade"],
        elo_delta=result["applied"],
        status="graded",
        computed_delta=result["computed_delta"],
        contribution=result["contribution_after"],
        review_round=result["review_round"],
    )


# ── Reporte por estudiante ────────────────────────────────────────────────────


@router.get("/student/{student_id}")
def student_report(student_id: int, user: CurrentUser, repo: RepoDep):
    """Reporte detallado de un estudiante (ELO, intentos, procedimientos)."""
    _require_teacher_student(repo, student_id, user)
    svc = _svc(repo)
    return svc.get_student_dashboard(student_id)


@router.get("/student/{student_id}/path/{course_id}", response_model=StudentPathResponse)
def student_path(student_id: int, course_id: str, user: CurrentUser, repo: RepoDep):
    """Spec 003 L4 (FR-042): the student's learning path — state, every answer in order and the
    post-diagnostic outcomes. Right or wrong and the tag; never the chosen value (N11)."""
    _require_teacher_student(repo, student_id, user)
    store = lesson_course(course_id)  # spec 003 OL (FR-066): an olympiad course shares it
    if store is None:
        raise HTTPException(status_code=404, detail="Esta materia no tiene ruta de aprendizaje")
    return {
        "student_id": student_id,
        "course_id": course_id,
        "nodes": path_record(
            repo.get_lesson_states(student_id, store),
            repo.get_lesson_answers(student_id, store),
            repo.get_lesson_outcomes(student_id, store),
        ),
    }


@router.post("/student/{student_id}/reset-password")
def reset_student_password(student_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 004 FR-097: a temporary password, shown once to the teacher, that the student changes at
    sign-in; every session of the student ends; recorded with the teacher as actor, never the
    password. Only for the teacher's own students (404 otherwise, revealing nothing)."""
    _require_teacher_student(repo, student_id, user)
    temporary = generate_temporary_password()
    ok, _ = repo.teacher_reset_student_password(user["user_id"], student_id, temporary)
    if not ok:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado.")
    close_user_sync(student_id)
    return {"user_id": student_id, "temporary_password": temporary}


def _route_rows(repo, student_id: int, course_id: str, items: list[dict]) -> list[dict]:
    """Spec 008 FR-131: the student's route as the student's own map computes it (FR-094, FR-117,
    FR-128), so the teacher reads the same states the student sees."""
    return [
        {
            "step_id": step.step_id,
            "kind": step.kind,
            "unit": step.unit,
            "unit_title": step.unit_title,
            "title": step.title,
            "answers": step.answers,
            "correct": step.correct,
            "state": step.state,
        }
        for step in _course_route(repo, student_id, course_id, items)
    ]


@router.get("/student/{student_id}/route/{course_id}", response_model=StudentRouteResponse)
def student_route(student_id: int, course_id: str, user: CurrentUser, repo: RepoDep):
    """Spec 008 FR-131: a student's steps of the 10.° and 11.° route — each step's state and
    answers, and how many are done. 404 for a student not of this teacher or a course without a
    route."""
    _require_teacher_student(repo, student_id, user)
    if not route_of(course_id):
        raise HTTPException(status_code=404, detail="Esta materia no tiene ruta de pasos")
    steps = _route_rows(repo, student_id, course_id, repo.get_items_from_db(course_id=course_id))
    return {
        "student_id": student_id,
        "course_id": course_id,
        "done": sum(1 for s in steps if s["state"] == "completed"),
        "total": len(steps),
        "steps": steps,
    }


@router.get("/student/{student_id}/elo-history")
def student_elo_history(
    student_id: int, user: CurrentUser, repo: RepoDep, limit: int = Query(20, ge=1, le=200)
):
    """Historial de ELO del estudiante para el gráfico temporal."""
    _require_teacher_student(repo, student_id, user)
    attempts = repo.get_latest_attempts(student_id, limit=limit)
    return {"attempts": list(reversed(attempts))}


@router.get("/student/{student_id}/katia-history")
def student_katia_history(student_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 005 FR-033: the student's closed KatIA conversations — topic, item, turns, outcome,
    kind of difficulty and tag; never what was written."""
    _require_teacher_student(repo, student_id, user)
    return {"conversations": repo.get_katia_conversations(student_id)}


@router.get("/student/{student_id}/league", response_model=LeagueStatsResponse)
def student_league(student_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 007 FR-070 (O-S5, O-S6): the student's League answers per topic and the items they
    miss most, in the courses that link them to this teacher — study evidence, not the matches,
    opponents or results."""
    _require_teacher_student(repo, student_id, user)
    return StudyReportService(repo).teacher_league_report(user["user_id"], student_id)


@router.post("/student/{student_id}/ai-analysis")
@limiter.limit(settings.rate_limit_socratic)
def student_ai_analysis(
    student_id: int,
    request: Request,
    user: CurrentUser,
    repo: RepoDep,
    body: StudentAIAnalysisRequest = Body(default_factory=StudentAIAnalysisRequest),
):
    """Genera un análisis pedagógico del estudiante. Key: docente > AI_KEY_TEACHER_ANALYSIS > general."""
    _require_teacher_student(repo, student_id, user)
    from api.config import settings

    svc = _svc(repo)
    effective_key = settings.get_ai_key("teacher_analysis", body.api_key)
    # Igual que KatIA y la revisión de procedimientos: sin key no hay proveedor. Antes
    # caía al servidor local (localhost:1234), su ConnectionError llegaba como 500 sin
    # cabeceras CORS y el navegador lo mostraba como un error de red.
    if not effective_key:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No hay API key de IA configurada. Pide al administrador que configure "
            "SYSTEM_AI_API_KEY.",
        )
    # Spec 005 FR-010 … FR-013: the key's prefix picks the provider, settings the model.
    target = ai_target("teacher_analysis", effective_key)
    global_elo = svc.ratings.ratings_view(student_id)["overall"]
    # FR-015: the student's graded procedures (0-100), overall and per course.
    scores = [row["score"] for row in repo.get_student_procedure_scores(student_id)]
    procedure_stats = (
        {"count": len(scores), "avg_score": sum(scores) / len(scores), "scores": scores}
        if scores
        else None
    )

    try:
        analysis = svc.generate_ai_analysis(
            student_id=student_id,
            global_elo=global_elo,
            api_key=target.api_key,
            provider=target.provider,
            base_url=target.base_url,
            model_name=target.model,
            timeout=target.timeout,
            procedure_stats=procedure_stats,
            procedure_stats_by_course=repo.get_procedure_stats_by_course(student_id),
        )
    except TimeoutError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=TIMED_OUT)
    except ConnectionError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=UNAVAILABLE)
    # FR-016: a provider's error text («ERROR_401: …», «❌ …») is not an analysis.
    if not (analysis or "").strip() or analysis.lstrip().startswith(("ERROR_", "❌")):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="La IA no pudo generar el análisis. Intenta de nuevo.",
        )
    return {"analysis": analysis}


@router.get("/metrics")
def teacher_metrics(user: CurrentUser, repo: RepoDep, days: Window = "30"):
    """Time per question, abandonment, top topics and activity of the teacher's students, in the
    window (spec 006 FR-040, FR-043)."""
    return repo.get_teacher_metrics(user["user_id"], days=_days(days))


@router.get("/student/{student_id}/ranking")
def student_group_ranking(student_id: int, user: CurrentUser, repo: RepoDep):
    """Ranking del grupo al que pertenece el estudiante."""
    from api.routers.student import ranking_response

    student = _require_teacher_student(repo, student_id, user)
    group_id = student.get("group_id")
    if not group_id:
        return {"basis": None, "ranking": [], "my_rank": None}
    # No requested course here: the group's course, else the overall rating (FR-028d).
    view = _svc(repo).ratings.ranking_view("group", group_id=group_id)
    return ranking_response(repo, view, student_id)


# ── Exportación ───────────────────────────────────────────────────────────────

# Exported cells hold text students typed (usernames, KatIA messages). A spreadsheet runs a cell
# that starts like a formula, so text starting with one of these is written as text (OWASP CSV
# injection); in the workbook only "=" makes a formula.
_FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")


def _csv_cell(value):
    """Text that would start a formula gets a leading apostrophe, which Excel shows as text."""
    if isinstance(value, str) and value.startswith(_FORMULA_STARTS):
        return "'" + value
    return value


def _append_xlsx_row(ws, values) -> None:
    """Append a row as data: characters a workbook cannot hold are dropped, and text starting
    with "=" is stored as text instead of a formula."""
    from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

    ws.append(
        [ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v for v in values]
    )
    for cell in ws[ws.max_row]:
        if cell.data_type == "f":
            cell.data_type = "s"


@router.get("/export/csv")
def export_csv(user: CurrentUser, repo: RepoDep):
    """Exporta los datos de intentos de los estudiantes del docente como CSV."""
    import csv
    import io

    rows = repo.export_teacher_student_data(user["user_id"])
    if not rows:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Sin datos para exportar."
        )

    output = io.StringIO()
    # The byte-order mark tells Excel the file is UTF-8, so accents read correctly.
    output.write("\ufeff")
    keys = list(rows[0].keys()) if isinstance(rows[0], dict) else []
    writer = csv.DictWriter(output, fieldnames=keys)
    writer.writeheader()
    writer.writerows([{k: _csv_cell(v) for k, v in dict(r).items()} for r in rows])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=levelup_data.csv"},
    )


@router.get("/export/xlsx")
def export_xlsx(user: CurrentUser, repo: RepoDep):
    """Exporta los datos de los estudiantes como Excel con 6 hojas."""
    try:
        import openpyxl
    except ImportError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="openpyxl no instalado en el servidor.",
        )
    finish_ran_out(repo)  # spec 006 GS (FR-089): attempts that ran out, graded first

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    datasets = {
        "Intentos": repo.export_teacher_student_data(user["user_id"]),
        "Matrículas": repo.export_teacher_enrollments(user["user_id"]),
        "Procedimientos": repo.export_teacher_procedures(user["user_id"]),
        # Spec 005 FR-033: conversations counted per course, topic and outcome; no text.
        "KatIA": repo.export_teacher_katia_summary(user["user_id"]),
        # Spec 007 FR-070 (O-S4): the League's answers per student, topic and item.
        "Liga": StudyReportService(repo).teacher_league_export(user["user_id"]),
        # Spec 006 FR-067: every open answer with its grade and whether and why it was set by hand.
        "Abiertas": _open_export_rows(repo, user["user_id"]),
    }

    for sheet_name, rows in datasets.items():
        ws = wb.create_sheet(title=sheet_name)
        if rows:
            headers = list(rows[0].keys()) if isinstance(rows[0], dict) else []
            ws.append(headers)
            for row in rows:
                _append_xlsx_row(ws, list(dict(row).values()))

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=levelup_data.xlsx"},
    )


# ── Sprint C: Plantillas de examen del docente ───────────────────────────────


_LOCKED = (
    "Ya hay estudiantes que empezaron este examen: sus preguntas no cambian. "
    "Duplica la plantilla para cambiarlas."
)
_RULES_LOCKED = (
    "Ya hay estudiantes que empezaron este examen: sus intentos, el peso de las abiertas y si es "
    "simulacro no cambian. Duplica la plantilla para cambiarlos."
)


def _template_to_response(
    t: dict, repo=None, author_name: str | None = None
) -> ExamTemplateResponse:
    """With `repo`, also whether the template is assigned (else a draft, spec 006 FR-030) and
    whether its items are locked (FR-031). With `author_name`, a template the teacher
    co-organises (spec 006 OR, FR-114)."""
    return ExamTemplateResponse(
        role="organizer" if author_name is not None else "author",
        author_name=author_name,
        id=t["id"],
        teacher_id=t["teacher_id"],
        course_id=t["course_id"],
        title=t["title"],
        time_limit_min=t["time_limit_min"],
        item_ids=t["item_ids"],
        archived=t["archived"],
        created_at=t["created_at"],
        assigned=bool(repo and repo.list_assignments_for_template(t["id"])),
        locked=bool(repo and repo.template_has_sessions(t["id"])),
        open_questions=(repo.get_template_open_questions(t["id"]) if repo else []),
        **_rules_out(repo, t["id"]),
    )


# Spec 006 IN, SO: what a started template keeps; CL: what changes at any time.
_ATTEMPT_RULES = ("max_attempts", "practice", "open_weight", "draw_count")
_CLASSIFICATION_RULES = ("quota", "tie_rule", "previous_template_id")


def _rules_out(repo, template_id: int) -> dict:
    """Spec 006 IN, SO, CL: the template's attempts, practice mark, open weight, draw and how its
    classification is settled."""
    rules = rules_or_default(repo.get_template_rules(template_id) if repo else None)
    return {k: rules[k] for k in _ATTEMPT_RULES + _CLASSIFICATION_RULES}


def _store_rules(repo, template_id: int, rules: dict) -> None:
    repo.set_template_rules(
        template_id, **{k: rules[k] for k in _ATTEMPT_RULES + _CLASSIFICATION_RULES}
    )


_ALL_DELETED = "Borraste de tu banco todas las preguntas de este examen: no hay qué duplicar."
_BAD_PREVIOUS = "La fase anterior debe ser otra plantilla tuya, sin formar un ciclo."


def _check_previous(repo, user: dict, template_id: int | None, previous_id: int | None) -> None:
    """Spec 006 CL (FR-096): the previous phase is another of the teacher's templates, and
    following the phases back never comes round to this one."""
    if previous_id is None:
        return
    seen = {template_id}
    current = previous_id
    for _ in range(20):
        if current is None:
            return
        if current in seen:
            raise HTTPException(status_code=422, detail=_BAD_PREVIOUS)
        template = repo.get_exam_template(current)
        if not template or template["teacher_id"] != user["user_id"]:
            raise HTTPException(status_code=422, detail=_BAD_PREVIOUS)
        seen.add(current)
        current = rules_or_default(repo.get_template_rules(current))["previous_template_id"]
    raise HTTPException(status_code=422, detail=_BAD_PREVIOUS)


_DRAW_TOO_LARGE = "No se pueden sortear más preguntas de las que tiene la plantilla."


def _open_questions(questions) -> list[dict]:
    """Spec 006 FR-060: the stored form of a template's open questions, in the teacher's order:
    a short answer keeps its accepted answers, a procedure its reference solution."""
    return [
        {
            "kind": q.kind,
            "statement": q.statement,
            "accepted_answers": (
                [a.strip() for a in q.accepted_answers if a.strip()] if q.kind == "short" else []
            ),
            "reference_solution": q.reference_solution if q.kind == "procedure" else "",
        }
        for q in questions
    ]


def _same_open_questions(stored: list[dict], given: list[dict]) -> bool:
    def key(q):
        return (q["kind"], q["statement"], list(q["accepted_answers"]), q["reference_solution"])

    return [key(q) for q in stored] == [key(q) for q in given]


@router.get("/exam-templates", response_model=list[ExamTemplateResponse])
def list_exam_templates(
    user: CurrentUser,
    repo: RepoDep,
    course_id: str | None = None,
    include_archived: bool = False,
):
    """Lista las plantillas creadas por el docente actual (filtrable por curso), y después las que
    co-organiza, con el nombre de su autora (spec 006 OR, FR-114)."""
    templates = repo.list_exam_templates(
        course_id=course_id,
        teacher_id=user["user_id"],
        include_archived=include_archived,
    )
    own = [_template_to_response(t, repo) for t in templates]
    organised = []
    names = None
    for template_id in repo.organized_template_ids(user["user_id"]):
        template = repo.get_exam_template(template_id)
        if not template or (template["archived"] and not include_archived):
            continue
        if course_id is not None and template["course_id"] != course_id:
            continue
        if names is None:
            names = _teacher_names(repo)
        author = names.get(template["teacher_id"], "—")
        organised.append(_template_to_response(template, repo, author_name=author))
    return own + organised


@router.post(
    "/exam-templates",
    response_model=ExamTemplateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_exam_template(body: ExamTemplateCreateRequest, user: CurrentUser, repo: RepoDep):
    """Crea una plantilla de examen manual."""
    if len(body.item_ids) != len(set(body.item_ids)):
        raise HTTPException(status_code=400, detail="La plantilla contiene items duplicados.")
    # Validar que todos los item_ids existan en el curso indicado
    # Spec 008 FR-035: a template may hold items reserved for templates.
    # Spec 008 FR-172: and its author's own questions, never another teacher's nor a draft.
    bank_items = repo.get_items_from_db(
        course_id=body.course_id, include_reserved=True, owner_id=user["user_id"]
    )
    valid_ids = {it["id"] for it in bank_items}
    invalid = [i for i in body.item_ids if i not in valid_ids]
    if invalid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ítems no encontrados en la materia: {invalid[:5]}",
        )
    if not valid_draw(body.draw_count, len(body.item_ids)):
        raise HTTPException(status_code=422, detail=_DRAW_TOO_LARGE)
    _check_previous(repo, user, None, body.previous_template_id)
    template_id = repo.create_exam_template(
        teacher_id=user["user_id"],
        course_id=body.course_id,
        title=body.title,
        time_limit_min=body.time_limit_min,
        item_ids=body.item_ids,
    )
    if body.open_questions:
        repo.set_template_open_questions(template_id, _open_questions(body.open_questions))
    # Spec 006 IN (FR-068, FR-071, FR-072), SO (FR-074), CL (FR-096).
    _store_rules(repo, template_id, body.model_dump())
    created = repo.get_exam_template(template_id)
    return _template_to_response(created, repo)


def _own_deleted(repo, template: dict, in_bank: set[str]) -> set[str]:
    """Spec 008 FR-177: the template's questions that its author deleted from their bank."""
    missing = (repo.get_item_by_id(i) for i in template["item_ids"] if i not in in_bank)
    return {it["id"] for it in missing if it and it["owner_id"] == template["teacher_id"]}


@router.patch("/exam-templates/{template_id}", response_model=ExamTemplateResponse)
def update_exam_template(
    template_id: int,
    body: ExamTemplatePatchRequest,
    user: CurrentUser,
    repo: RepoDep,
):
    """Actualiza campos puntuales de una plantilla propia."""
    template = repo.get_exam_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Plantilla no encontrada.")
    if template["teacher_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="No es tu plantilla.")
    if body.item_ids is not None:
        if body.item_ids != template["item_ids"] and repo.template_has_sessions(template_id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_LOCKED)
        if len(body.item_ids) != len(set(body.item_ids)):
            raise HTTPException(status_code=400, detail="La plantilla contiene items duplicados.")
        bank_items = repo.get_items_from_db(
            course_id=template["course_id"], include_reserved=True, owner_id=user["user_id"]
        )
        valid_ids = {it["id"] for it in bank_items}
        # Spec 008 FR-177: a question of theirs deleted since stays in the exam that carries it.
        valid_ids |= _own_deleted(repo, template, valid_ids)
        invalid = [i for i in body.item_ids if i not in valid_ids]
        if invalid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ítems no encontrados en la materia: {invalid[:5]}",
            )
    open_questions = None
    if body.open_questions is not None:
        # Spec 006 FR-060: a started template keeps its open questions, like its items (FR-031).
        open_questions = _open_questions(body.open_questions)
        stored = repo.get_template_open_questions(template_id)
        if not _same_open_questions(stored, open_questions) and repo.template_has_sessions(
            template_id
        ):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_LOCKED)
    # Spec 006 IN: a started template keeps its attempts, practice mark and weight (FR-031).
    stored_rules = rules_or_default(repo.get_template_rules(template_id))
    new_rules = {
        **stored_rules,
        **{
            k: v
            for k, v in (
                ("max_attempts", body.max_attempts),
                ("practice", body.practice),
                ("open_weight", body.open_weight),
                ("draw_count", body.draw_count),
                ("quota", body.quota),
                ("tie_rule", body.tie_rule),
            )
            if v is not None
        },
    }
    if "previous_template_id" in body.model_fields_set:
        new_rules["previous_template_id"] = body.previous_template_id
        _check_previous(repo, user, template_id, body.previous_template_id)
    item_count = len(body.item_ids if body.item_ids is not None else template["item_ids"])
    if not valid_draw(new_rules["draw_count"], item_count):
        raise HTTPException(status_code=422, detail=_DRAW_TOO_LARGE)
    # CL (FR-096): how the classification is settled changes at any time.
    if any(new_rules[k] != stored_rules[k] for k in _ATTEMPT_RULES) and repo.template_has_sessions(
        template_id
    ):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_RULES_LOCKED)
    repo.update_exam_template(
        template_id,
        title=body.title,
        time_limit_min=body.time_limit_min,
        item_ids=body.item_ids,
    )
    if open_questions is not None:
        repo.set_template_open_questions(template_id, open_questions)
    if new_rules != stored_rules:
        _store_rules(repo, template_id, new_rules)
    return _template_to_response(repo.get_exam_template(template_id), repo)


@router.post(
    "/exam-templates/{template_id}/duplicate",
    response_model=ExamTemplateResponse,
    status_code=status.HTTP_201_CREATED,
)
def duplicate_exam_template(template_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 006 FR-031: a copy, unassigned and unlocked, to change a template already taken."""
    template = _ensure_owns_template(repo, template_id, user)
    # Spec 008 FR-177: a question its author deleted goes in no new exam.
    in_bank = repo.get_items_from_db(
        course_id=template["course_id"], include_reserved=True, owner_id=user["user_id"]
    )
    deleted = _own_deleted(repo, template, {it["id"] for it in in_bank})
    item_ids = [i for i in template["item_ids"] if i not in deleted]
    if deleted and not item_ids:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_ALL_DELETED)
    copy_id = repo.create_exam_template(
        teacher_id=user["user_id"],
        course_id=template["course_id"],
        title=f"{template['title']} (copia)",
        time_limit_min=template["time_limit_min"],
        item_ids=item_ids,
    )
    # Spec 006 FR-060: a duplicate carries the open questions.
    questions = repo.get_template_open_questions(template_id)
    if questions:
        repo.set_template_open_questions(copy_id, questions)
    # Spec 006 IN: and its rules.
    rules = rules_or_default(repo.get_template_rules(template_id))
    if deleted:
        rules = {**rules, "draw_count": min(rules["draw_count"], len(item_ids))}
    _store_rules(repo, copy_id, rules)
    # Spec 006 OR (FR-112): and its co-organisers.
    organisers = [o["teacher_id"] for o in repo.list_template_organizers(template_id)]
    if organisers:
        repo.add_template_organizers([copy_id], organisers, user["user_id"])
    return _template_to_response(repo.get_exam_template(copy_id), repo)


@router.delete("/exam-templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def archive_exam_template(template_id: int, user: CurrentUser, repo: RepoDep):
    """Archiva (soft delete) una plantilla propia."""
    template = repo.get_exam_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Plantilla no encontrada.")
    if template["teacher_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="No es tu plantilla.")
    repo.archive_exam_template(template_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Asignación de plantillas a grupos + ventana de tiempo ────────────────────


def _as_utc(value: datetime) -> datetime:
    """A time with no zone is UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _stored_utc(value: datetime | None) -> str | None:
    """A window bound as naive UTC text: what both engines compare with their own clock
    (`datetime('now')` on SQLite, `NOW()` on PostgreSQL)."""
    return None if value is None else _as_utc(value).strftime("%Y-%m-%d %H:%M:%S")


def _utc_iso(value) -> str | None:
    """A stored time (naive UTC, or ISO text from older rows) as ISO 8601 with its zone, so a
    browser reads it as UTC and shows it in the teacher's time."""
    if value in (None, ""):
        return None
    if not isinstance(value, datetime):
        try:
            value = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except ValueError:
            return str(value)
    return _as_utc(value).strftime("%Y-%m-%dT%H:%M:%SZ")


def _assignment_response(row: dict) -> ExamAssignmentResponse:
    return ExamAssignmentResponse(
        **{
            **row,
            "starts_at": _utc_iso(row.get("starts_at")),
            "ends_at": _utc_iso(row.get("ends_at")),
            "created_at": _utc_iso(row.get("created_at")) or "",
        }
    )


def _ensure_owns_template(repo, template_id: int, user: dict) -> dict:
    """Carga la plantilla y verifica autoría. Lanza HTTPException."""
    template = repo.get_exam_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Plantilla no encontrada.")
    if template["teacher_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="No es tu plantilla.")
    return template


def _is_organiser(repo, template_id: int, user: dict) -> bool:
    return template_id in repo.organized_template_ids(user["user_id"])


def _ensure_sees_template(repo, template_id: int, user: dict) -> dict:
    """Spec 006 OR (FR-115): the template's author or one of its co-organisers — who grade its
    open answers and read its results, classification, record and board; editing, assigning,
    archiving and choosing the co-organisers stay with the author (`_ensure_owns_template`)."""
    template = repo.get_exam_template(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Plantilla no encontrada.")
    if template["teacher_id"] != user["user_id"] and not _is_organiser(repo, template_id, user):
        raise HTTPException(status_code=403, detail="No es tu plantilla.")
    return template


def _teacher_names(repo) -> dict:
    return {t["teacher_id"]: t["name"] for t in repo.list_colleague_teachers()}


@router.get("/colleagues")
def colleagues(user: CurrentUser, repo: RepoDep):
    """Spec 006 OR (FR-112): the approved, active teachers who may co-organise a template — never
    an observer, never oneself — by the name colleagues see."""
    return [t for t in repo.list_colleague_teachers() if t["teacher_id"] != user["user_id"]]


@router.get("/exam-templates/{template_id}/organizers")
def template_organizers(template_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 006 OR (FR-113): the template's co-organisers, for its author and for them."""
    _ensure_sees_template(repo, template_id, user)
    return repo.list_template_organizers(template_id)


@router.post("/exam-templates/organizers")
def add_organizers(body: OrganizersRequest, user: CurrentUser, repo: RepoDep):
    """Spec 006 OR (FR-112): the author makes approved colleagues co-organisers of one or several
    of their templates — the tests of a phase or of the final — in one transaction."""
    template_ids = list(dict.fromkeys(body.template_ids))
    for template_id in template_ids:
        _ensure_owns_template(repo, template_id, user)
    allowed = {t["teacher_id"] for t in repo.list_colleague_teachers()} - {user["user_id"]}
    teacher_ids = list(dict.fromkeys(body.teacher_ids))
    if any(t not in allowed for t in teacher_ids):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Solo se puede agregar a docentes aprobados y activos, distintos de ti.",
        )
    added = repo.add_template_organizers(template_ids, teacher_ids, user["user_id"])
    return {"added": added}


@router.delete(
    "/exam-templates/{template_id}/organizers/{teacher_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_organizer(template_id: int, teacher_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 006 OR (FR-112): the author removes a co-organiser, or a co-organiser leaves."""
    if teacher_id == user["user_id"]:
        _ensure_sees_template(repo, template_id, user)
    else:
        _ensure_owns_template(repo, template_id, user)
    if not repo.remove_template_organizer(template_id, teacher_id):
        raise HTTPException(status_code=404, detail="No es coorganizador de esta plantilla.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/exam-templates/{template_id}/assignments",
    response_model=list[ExamAssignmentResponse],
)
def list_template_assignments(template_id: int, user: CurrentUser, repo: RepoDep):
    """Lista a qué grupos está asignada esta plantilla y sus ventanas de tiempo."""
    _ensure_owns_template(repo, template_id, user)
    rows = repo.list_assignments_for_template(template_id)
    return [_assignment_response(r) for r in rows]


@router.post(
    "/exam-templates/{template_id}/assignments",
    response_model=list[ExamAssignmentResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_template_assignments(
    template_id: int,
    body: ExamAssignmentCreateRequest,
    user: CurrentUser,
    repo: RepoDep,
):
    """Asigna la plantilla a uno o varios grupos. Upsert por (template, group).

    Spec 006 FR-032: the groups are the template author's and of the template's course; all of
    them are assigned in one transaction, or none."""
    template = _ensure_owns_template(repo, template_id, user)
    group_courses = {
        g["group_id"]: g["course_id"] for g in repo.get_groups_by_teacher(template["teacher_id"])
    }
    invalid = [gid for gid in body.group_ids if gid not in group_courses]
    if invalid:
        raise HTTPException(
            status_code=400,
            detail=f"Grupos no autorizados: {invalid}",
        )
    other_course = [gid for gid in body.group_ids if group_courses[gid] != template["course_id"]]
    if other_course:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Un examen se asigna solo a grupos de su materia; no se asignó a ninguno.",
        )
    repo.assign_template_to_groups(
        template_id,
        list(body.group_ids),
        starts_at=_stored_utc(body.starts_at),
        ends_at=_stored_utc(body.ends_at),
    )
    rows = repo.list_assignments_for_template(template_id)
    return [_assignment_response(r) for r in rows]


@router.delete(
    "/exam-templates/{template_id}/assignments/{assignment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_template_assignment(
    template_id: int,
    assignment_id: int,
    user: CurrentUser,
    repo: RepoDep,
):
    """Elimina una asignación específica."""
    _ensure_owns_template(repo, template_id, user)
    if not repo.delete_exam_assignment(assignment_id, template_id=template_id):
        raise HTTPException(status_code=404, detail="Asignación no encontrada.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/exam-templates/{template_id}/results")
def exam_template_results(template_id: int, user: CurrentUser, repo: RepoDep):
    """Análisis de resultados del examen: por pregunta, por tópico, mejor/peor
    pregunta y tema a reforzar. Los exámenes se califican automáticamente; este
    endpoint solo agrega las respuestas ya guardadas (no afecta ELO)."""
    template = _ensure_sees_template(repo, template_id, user)
    # Spec 006 FR-033: the template author's students, each on their first submission.
    students = {
        s["user_id"]: s["name"] for s in repo.get_teacher_dashboard_stats(template["teacher_id"])
    }
    # Spec 006 FR-067: each attempt's open answers — short ones on submission, procedures once a
    # teacher decided them. IN (FR-070, FR-072): every submitted attempt's grade, weighted as the
    # template says; the one that counts per student — the first with one attempt, else the best.
    state = graded_attempts(repo, template_id, students)
    rows, by_session = state["rows"], state["by_session"]
    attempts, counted = state["attempts"], state["counted"]
    analysis = template_results(
        rows, students, counted={u: a["session_id"] for u, a in counted.items()}
    )
    analysis["title"] = template["title"]
    analysis.update(_rules_out(repo, template_id))
    for student in analysis.get("students", []):
        attempt = counted[student["user_id"]]
        student["open"] = open_summary(by_session.get(attempt["attempt_id"], []))
        student["grade"] = attempt["grade"]
        student["grade_pending"] = attempt["pending"]
        student["attempts"] = len(attempts[student["user_id"]])
    return analysis


@router.get("/exam-templates/{template_id}/classification")
def exam_template_classification(template_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 006 CL (FR-092 … FR-097): the template's classification per institution and grade, on
    the attempt that counts, with its quota, tie rule and tie-breaks; a block stays provisional
    while a grade in it is pending; a practice test has none."""
    template = _ensure_sees_template(repo, template_id, user)
    return template_classification(repo, template)


@router.get("/exam-templates/{template_id}/record")
def exam_template_record(template_id: int, user: CurrentUser, repo: RepoDep, format: str = "pdf"):
    """Spec 006 AC (FR-099 … FR-101): the template's record — a printable PDF with room for the
    signatures, or an Excel sheet — with the students' display names, never an identification;
    marked as a draft while a block is provisional."""
    template = _ensure_sees_template(repo, template_id, user)
    return _record_response(repo, template, format, with_identifications=False)


def _board_templates(repo, user: dict, templates: str) -> list[dict]:
    """Spec 006 TB (FR-111): the final's tests named in `templates` (ids, comma-separated) —
    1 to 12 of the teacher's own or co-organised (spec 006 OR), else 400/403/404."""
    try:
        ids = list(dict.fromkeys(int(t) for t in templates.split(",") if t.strip()))
    except ValueError:
        raise HTTPException(status_code=400, detail="Pruebas inválidas.")
    if not 1 <= len(ids) <= 12:
        raise HTTPException(status_code=400, detail="Elige de 1 a 12 pruebas para el tablero.")
    return [_ensure_sees_template(repo, template_id, user) for template_id in ids]


@router.get("/board/live")
def final_board_live(user: CurrentUser, repo: RepoDep, templates: str = Query(...)):
    """Spec 006 TB (FR-107, FR-108): the final's board while the finalists answer — by
    institution, each finalist by code, with the multiple choice right so far and each test's
    weights; no name, no grade of school, no open result."""
    return live_board(repo, _board_templates(repo, user, templates))


@router.get("/board/awards")
def final_board_awards(
    user: CurrentUser,
    repo: RepoDep,
    templates: str = Query(...),
    criterion: str = "percentage",
):
    """Spec 006 TB (FR-109 … FR-111): the first three of each test and the main prize by the
    chosen criterion (`percentage`, option A; `standardized`, option B) — only once every grade is
    decided; before that, how many are pending and no name."""
    if criterion not in BOARD_CRITERIA:
        raise HTTPException(status_code=400, detail="Criterio: percentage o standardized.")
    return awards_board(repo, _board_templates(repo, user, templates), criterion)


class ExhibitionRequest(BaseModel):
    """Spec 007 EX (FR-080): a subject, how long it stays open, a name for the screen."""

    course_id: str = Field(..., min_length=1)
    minutes: int = Field(default=120)
    title: str = Field(default="Exhibición de la Liga", max_length=120)


@router.post("/league/exhibitions", status_code=status.HTTP_201_CREATED)
def open_exhibition(body: ExhibitionRequest, user: CurrentUser, repo: RepoDep):
    """Spec 007 EX (FR-080): opens an exhibition of a subject of one of the teacher's groups for
    10 to 480 minutes; one open per subject at a time (409)."""
    if not valid_exhibition_minutes(body.minutes):
        raise HTTPException(status_code=422, detail="La exhibición dura de 10 a 480 minutos.")
    courses = {g.get("course_id") for g in repo.get_groups_by_teacher(user["user_id"])}
    if body.course_id not in courses:
        raise HTTPException(status_code=403, detail="Ninguno de tus grupos es de esa materia.")
    if repo.get_open_pvp_exhibition(body.course_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya hay una exhibición abierta en esa materia.",
        )
    title = " ".join(body.title.split()) or "Exhibición de la Liga"
    return repo.create_pvp_exhibition(body.course_id, user["user_id"], title, body.minutes)


@router.get("/league/exhibitions")
def list_exhibitions(user: CurrentUser, repo: RepoDep):
    """Spec 007 EX (FR-080): the teacher's exhibitions, the latest first, each saying if open."""
    return {"exhibitions": repo.list_pvp_exhibitions(user["user_id"])}


@router.delete("/league/exhibitions/{exhibition_id}", status_code=status.HTTP_204_NO_CONTENT)
def close_exhibition(exhibition_id: int, user: CurrentUser, repo: RepoDep):
    """Spec 007 EX (FR-080): ends the teacher's open exhibition now; matches already playing
    finish as they are."""
    if not repo.close_pvp_exhibition(exhibition_id, user["user_id"]):
        raise HTTPException(status_code=404, detail="No tienes esa exhibición abierta.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/institutions")
def teacher_institutions(user: CurrentUser, repo: RepoDep):
    """Spec 006 IF (FR-106): the institutions of the teacher's groups, to pick a report."""
    return {"institutions": institutions_of(repo, user["user_id"])}


@router.get("/institution-report")
def teacher_institution_report(
    user: CurrentUser,
    repo: RepoDep,
    institution: str = Query(..., min_length=1),
    format: str = "json",
):
    """Spec 006 IF (FR-103 … FR-106): an institution's report on the teacher's tests and groups —
    on screen, as a PDF or as an Excel sheet."""
    if format not in REPORT_FORMATS:
        raise HTTPException(status_code=400, detail="Formato: json, pdf o xlsx.")
    if comparable_key(institution) not in {
        comparable_key(i) for i in institutions_of(repo, user["user_id"])
    }:
        raise HTTPException(status_code=404, detail="Ninguno de tus grupos es de esa institución.")
    data = institution_report(repo, institution, teacher_id=user["user_id"])
    if format == "json":
        return data
    content, media_type = report_file(data, format)
    name = re.sub(r"[^a-z0-9]+", "-", institution.lower()).strip("-") or "institucion"
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="informe-{name}.{format}"'},
    )


def _record_response(repo, template: dict, fmt: str, with_identifications: bool) -> Response:
    if fmt not in RECORD_FORMATS:
        raise HTTPException(status_code=400, detail="Formato: pdf o xlsx.")
    content, media_type = record_file(build_record(repo, template, with_identifications), fmt)
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{record_filename(template, fmt)}"'
        },
    )


# ── Spec 006 AB3: the teacher decides, on record (FR-065 … FR-067) ─────────────────


_graded = graded  # an open answer with the grade that counts now (FR-067)


@router.get("/exam-templates/{template_id}/open-answers")
def list_open_answers(template_id: int, user: CurrentUser, repo: RepoDep):
    """FR-065: the template's open answers by code, never by name — a procedure with its photo
    and the AI's proposal, a short answer with what was typed and its automatic grade — each with
    the record of its manual grades."""
    _ensure_sees_template(repo, template_id, user)
    finish_ran_out(repo, template_id=template_id)  # spec 006 GS (FR-089)
    answers = [_graded(a) for a in repo.list_template_open_answers(template_id)]
    changes: dict[int, list[dict]] = {}
    for change in repo.list_open_grade_changes([a["id"] for a in answers]):
        changes.setdefault(change["answer_id"], []).append(
            {
                "changed_at": change["changed_at"],
                "grade_before": change["grade_before"],
                "grade_after": change["grade_after"],
                "reason": change["reason"],
            }
        )
    answers.sort(key=lambda a: (a["position"], a["id"]))
    # Spec 006 CO (FR-083): a photo whose fingerprint another answer of the template shares.
    shared = same_photo(answers)
    return [
        {
            "id": a["id"],
            "code": answer_code(a["id"]),
            "question_id": a["question_id"],
            "position": a["position"],
            "kind": a["kind"],
            "statement": a["statement"],
            "accepted_answers": a["accepted_answers"] if a["kind"] == SHORT else [],
            "reference_solution": a["reference_solution"] if a["kind"] == PROCEDURE else "",
            "answer_text": a["answer_text"] if a["kind"] == SHORT else "",
            "has_photo": a["has_photo"],
            "same_photo_as": [answer_code(i) for i in shared.get(a["id"], [])],
            "auto_correct": a["auto_correct"],
            "ai_status": a["ai_status"],
            "ai_levels": a["ai_levels"],
            "ai_feedback": a["ai_feedback"],
            "grade": a["grade"],
            "manual": a["manual"],
            "changes": changes.get(a["id"], []),
        }
        for a in answers
    ]


def _owned_answer(repo, answer_id: int, user: dict) -> dict:
    """FR-065: an open answer of one of this teacher's templates, or of one they co-organise
    (spec 006 OR, FR-115); 404 for anything else, so an answer of another teacher's template is
    not told apart from one that does not exist."""
    answer = repo.get_open_answer(answer_id)
    template = repo.get_exam_template(answer["template_id"]) if answer else None
    if (
        not answer
        or not template
        or (
            template["teacher_id"] != user["user_id"]
            and not _is_organiser(repo, template["id"], user)
        )
    ):
        raise HTTPException(status_code=404, detail="Respuesta no encontrada.")
    return answer


@router.get("/open-answers/{answer_id}/photo")
def open_answer_photo(answer_id: int, user: CurrentUser, repo: RepoDep):
    """FR-065: a procedure's photo, served as bytes from the private store (R9)."""
    _owned_answer(repo, answer_id, user)
    photo = repo.get_open_answer_photo(answer_id)
    if not photo:
        raise HTTPException(status_code=404, detail="Esta respuesta no tiene foto.")
    data, mime = photo
    return Response(content=data, media_type=mime, headers={"Cache-Control": "private, no-store"})


@router.put("/open-answers/{answer_id}/grade")
def grade_open_answer(answer_id: int, body: OpenGradeRequest, user: CurrentUser, repo: RepoDep):
    """FR-066: the teacher's grade, with its reason, recorded with who, when, before and after."""
    answer = _owned_answer(repo, answer_id, user)
    if not valid_grade(answer["kind"], body.grade):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "La calificación de una respuesta corta es correcta o incorrecta."
                if answer["kind"] == SHORT
                else "Cada criterio de la rúbrica va de 0 a 3."
            ),
        )
    if not valid_reason(body.reason):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Escribe el motivo de la calificación (entre 5 y 500 caracteres).",
        )
    before = current_grade(
        answer["kind"], answer["auto_correct"], answer["ai_status"], answer["teacher_grade"]
    )
    repo.grade_open_answer(answer_id, user["user_id"], before, body.grade, body.reason.strip())
    return {"id": answer_id, "code": answer_code(answer_id), "grade": body.grade, "manual": True}


def _open_export_rows(repo, teacher_id: int) -> list[dict]:
    """FR-067: every open answer of this teacher's templates with its grade and its record, for
    the workbook's «Abiertas» sheet (the institution's report reads it)."""
    names = {s["user_id"]: s["name"] for s in repo.get_teacher_dashboard_stats(teacher_id)}
    rows = []
    for template in repo.list_exam_templates(teacher_id=teacher_id, include_archived=True):
        answers = [_graded(a) for a in repo.list_template_open_answers(template["id"])]
        shared = same_photo(answers)
        last: dict[int, dict] = {}
        for change in repo.list_open_grade_changes([a["id"] for a in answers]):
            last[change["answer_id"]] = change
        for a in answers:
            got = points(a["kind"], a["grade"])
            change = last.get(a["id"])
            rows.append(
                {
                    "plantilla": template["title"],
                    "estudiante": names.get(a["user_id"], ""),
                    "codigo": answer_code(a["id"]),
                    "tipo": "respuesta corta" if a["kind"] == SHORT else "procedimiento",
                    "pregunta": a["statement"],
                    "respuesta": a["answer_text"] if a["kind"] == SHORT else (
                        "foto" if a["has_photo"] else "sin foto"
                    ),
                    "calificacion": f"{got[0]}/{got[1]}" if got else "pendiente",
                    "a_mano": "sí" if a["manual"] else "no",
                    "motivo": change["reason"] if change else "",
                    "fecha_cambio": change["changed_at"] if change else "",
                    # Spec 006 CO (FR-084): the same photo sent in another answer of the template.
                    "misma_foto_que": ", ".join(answer_code(i) for i in shared.get(a["id"], [])),
                }
            )
    return rows


@router.get("/courses")
def list_all_courses(repo: RepoDep, user: CurrentUser):
    """Lista todos los cursos del banco — para que el docente arme exámenes."""
    courses = repo.get_courses()
    rows = []
    for c in courses:
        course_id = c["id"] if isinstance(c, dict) else c[0]
        rows.append(
            {
                "id": course_id,
                "name": c["name"] if isinstance(c, dict) else c[1],
                "block": c["block"] if isinstance(c, dict) else c[2],
                # Exams may draw on it; a group may not be opened on it.
                "bank_only": bank_only(course_id),
            }
        )
    return rows


@router.get("/items", response_model=list[ItemCatalogEntry])
def list_items_catalog(
    repo: RepoDep,
    user: CurrentUser,
    course_id: str,
):
    """Catálogo de items de un curso — para que el docente arme exámenes."""
    # Spec 008 FR-035: the catalogue a template is built from includes the reserved items.
    # Spec 008 FR-172: and the teacher's own questions, marked as theirs.
    items = repo.get_items_from_db(
        course_id=course_id, include_reserved=True, owner_id=user["user_id"]
    )
    items.sort(key=lambda it: it["difficulty"])
    return [
        ItemCatalogEntry(
            id=it["id"],
            content=it["content"],
            difficulty=it["difficulty"],
            topic=it["topic"],
            tags=it.get("tags") or [],
            own=it.get("owner_id") is not None,
            image_url=it.get("image_url") if it.get("owner_id") is not None else None,
        )
        for it in items
    ]

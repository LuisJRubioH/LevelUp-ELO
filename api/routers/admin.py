"""
api/routers/admin.py
====================
Endpoints del panel de administración:
  GET  /admin/users              → lista de todos los usuarios
  GET  /admin/teachers/pending   → docentes pendientes de aprobación
  POST /admin/teachers/approve   → aprobar o rechazar docente
  PATCH /admin/users/{id}/deactivate → desactivar usuario
  PATCH /admin/users/{id}/reactivate → reactivar usuario
  PATCH /admin/students/group    → reasignar estudiante a otro grupo
  GET  /admin/groups             → todos los grupos
  DELETE /admin/groups/{id}      → eliminar grupo
  GET  /admin/reports            → reportes de problemas técnicos pendientes
  PATCH /admin/reports/{id}/resolve → marcar reporte como resuelto
  GET  /admin/audit              → log de reasignaciones de grupo
  Spec 004 E2:
  POST /admin/users/{id}/reset-password → contraseña temporal; cierra todas sus sesiones
  POST /admin/teachers                  → crea un docente aprobado con contraseña temporal
  GET  /admin/account-audit             → operaciones sobre cuentas (sin contraseñas)
  Spec 004 E3:
  POST /admin/students                  → crea un estudiante con contraseña temporal y grupo
  PUT  /admin/users/{id}/access-until   → fija, cambia, amplía o quita el último día de acceso
  Spec 009 EA:
  POST /admin/access-until/batch        → un último día para las cuentas de varias instituciones
  Spec 009 GI:
  PUT  /admin/groups/{id}/institution   → institución y grado de un grupo existente (auditado)
  GET  /admin/groups?without_institution=true → solo los grupos sin institución, con su número
  GET  /admin/institutions              → las instituciones registradas, una por clave
  Spec 006 OB:
  POST /admin/observers                 → crea una cuenta de solo lectura de una institución
  Spec 006 AC:
  GET  /admin/exam-templates            → las pruebas no archivadas, con su docente
  GET  /admin/exam-templates/{id}/record → el acta, con la identificación de cada estudiante
"""

import re
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, Field

from api.config import settings
from api.dependencies import CurrentUser, RepoDep, require_role
from api.rate_limit import limiter
from api.schemas.auth import DisplayNameRequest
from api.schemas.teacher import ChangeGroupRequest
from api.websocket.connections import EXPIRED_CODE, EXPIRED_REASON, close_user_sync
from src.domain.identity import access_expired, colombia_today, comparable_key
from src.domain.student_import import access_batch_plan
from src.infrastructure.security.hashing_service import generate_temporary_password

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[require_role("admin")],
)


# ── Usuarios ──────────────────────────────────────────────────────────────────


@router.get("/users")
def all_users(user: CurrentUser, repo: RepoDep):
    """Estudiantes y docentes con rol, estado, grupo y si deben cambiar una contraseña temporal
    (spec 004 E2: el admin restablece el acceso de ambos), y su último día de acceso con si ya
    venció, en hora de Colombia (E3, FR-046)."""
    now = datetime.now(timezone.utc)
    return {
        "users": [
            {
                **r,
                "approved": bool(r.get("approved")),
                "active": bool(r.get("active")),
                "must_change_password": bool(r.get("must_change_password")),
                "access_until": r.get("access_until") or None,
                "access_expired": access_expired(r.get("access_until"), now),
                "created_at": str(r["created_at"]) if r.get("created_at") else None,
            }
            for r in repo.get_accounts_admin()
        ]
    }


# ── Spec 004 E2: acceso de las cuentas ────────────────────────────────────────

_USERNAME = re.compile(r"^[A-Za-z0-9._@-]{3,50}$")


class CreateTeacherRequest(BaseModel):
    username: str = Field(..., max_length=50)
    email: str | None = Field(default=None, max_length=254)


class CreateObserverRequest(BaseModel):
    """Spec 006 OB (FR-085). The institution is checked by the handler: a 422 would echo it."""

    username: str = Field(..., max_length=50)
    institution: str = Field(default="", max_length=200)


class CreateStudentRequest(BaseModel):
    """Spec 004 FR-040. Name, level, grade and last day are checked by the account rules; a 422
    here would echo the body back, so the fields are loose on purpose."""

    username: str = Field(..., max_length=50)
    display_name: str = Field(default="", max_length=200)
    group_id: int
    education_level: str | None = Field(default=None, max_length=20)
    grade: str | None = Field(default=None, max_length=10)
    access_until: str | None = Field(default=None, max_length=20)


class AccessUntilRequest(BaseModel):
    """Spec 004 FR-050: `YYYY-MM-DD`, inclusive and in Colombian time; null removes it."""

    access_until: str | None = Field(default=None, max_length=20)


class AccessBatchRequest(BaseModel):
    """Spec 009 EA (FR-028 … FR-030): the institutions and the last day; `dry_run` returns the
    plan, and the confirmation carries the plan's `digest`."""

    institutions: list[str] = Field(..., max_length=200)
    access_until: str | None = Field(default=None, max_length=20)
    include_observers: bool = True
    dry_run: bool = True
    digest: str | None = Field(default=None, max_length=64)


@router.post("/users/{user_id}/reset-password")
def reset_password(user_id: int, user: CurrentUser, repo: RepoDep):
    """FR-029: contraseña temporal aleatoria que la persona debe cambiar al entrar; todas sus
    sesiones terminan. Se audita quién, a quién y cuándo — nunca la contraseña. La respuesta la
    muestra una sola vez al administrador."""
    temporary = generate_temporary_password()
    ok, message = repo.reset_user_password(user["user_id"], user_id, temporary)
    if not ok:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND if "no existe" in message else status.HTTP_400_BAD_REQUEST
            ),
            detail=message,
        )
    close_user_sync(user_id)
    return {"user_id": user_id, "temporary_password": temporary}


@router.post("/teachers", status_code=status.HTTP_201_CREATED)
def create_teacher(body: CreateTeacherRequest, user: CurrentUser, repo: RepoDep):
    """FR-031 (P1): docente aprobado, con contraseña temporal aleatoria que cambia en su primer
    acceso; queda registrado quién lo creó."""
    username = body.username.strip()
    if not _USERNAME.match(username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario de 3 a 50 caracteres: letras, números, punto, guion, guion bajo o @.",
        )
    temporary = generate_temporary_password()
    ok, message, teacher_id = repo.create_teacher_account(
        user["user_id"], username, temporary, email=body.email
    )
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"user_id": teacher_id, "username": username, "temporary_password": temporary}


@router.post("/observers", status_code=status.HTTP_201_CREATED)
def create_observer(body: CreateObserverRequest, user: CurrentUser, repo: RepoDep):
    """Spec 006 OB (FR-085): a read-only account for a teacher of `institution` — a temporary
    password changed at first access, like a teacher's (FR-031); recorded with who created it and
    the institution. It sees its institution's students and uses no teacher route."""
    username = body.username.strip()
    if not _USERNAME.match(username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario de 3 a 50 caracteres: letras, números, punto, guion, guion bajo o @.",
        )
    institution = " ".join(body.institution.split())
    if comparable_key(institution) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Escribe la institución que va a observar.",
        )
    temporary = generate_temporary_password()
    ok, message, observer_id = repo.create_teacher_account(
        user["user_id"], username, temporary, observer_institution=institution
    )
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {
        "user_id": observer_id,
        "username": username,
        "institution": institution,
        "temporary_password": temporary,
    }


@router.get("/exam-templates")
def exam_templates(user: CurrentUser, repo: RepoDep):
    """Spec 006 AC (FR-102): every template not archived, with its teacher, to pick a record."""
    teachers = {r["id"]: r["username"] for r in repo.get_accounts_admin() if r["role"] == "teacher"}
    return {
        "templates": [
            {
                "id": t["id"],
                "title": t["title"],
                "course_id": t["course_id"],
                "teacher": teachers.get(t["teacher_id"]),
                "created_at": str(t["created_at"]),
            }
            for t in repo.list_exam_templates()
        ]
    }


@router.get("/exam-templates/{template_id}/record")
def exam_template_record(template_id: int, user: CurrentUser, repo: RepoDep, format: str = "pdf"):
    """Spec 006 AC (FR-102): the record of any template, with each student's identification
    beside the name — the admin's alone (spec 009 FR-013)."""
    from api.exam_record import FORMATS, build_record, filename, record_file

    template = repo.get_exam_template(template_id)
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prueba no encontrada.")
    if format not in FORMATS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Formato: pdf o xlsx.")
    content, media_type = record_file(build_record(repo, template, True), format)
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename(template, format)}"'},
    )


@router.post("/students", status_code=status.HTTP_201_CREATED)
@limiter.limit(lambda: settings.rate_limit_admin_creations)
def create_student(request: Request, body: CreateStudentRequest, user: CurrentUser, repo: RepoDep):
    """Spec 004 FR-040, FR-043 … FR-045 (N13, N15): un estudiante con su propio usuario, nombre
    visible, un grupo existente, nivel y grado, y último día opcional. La contraseña temporal
    aleatoria se muestra una sola vez y se cambia en el primer acceso; queda registrado quién lo
    creó, nunca la contraseña. Limitado por administrador (30 por minuto, configurable)."""
    username = body.username.strip()
    if not _USERNAME.match(username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario de 3 a 50 caracteres: letras, números, punto, guion, guion bajo o @.",
        )
    temporary = generate_temporary_password()
    ok, message, student_id = repo.create_student_account(
        user["user_id"],
        username,
        temporary,
        body.display_name,
        body.group_id,
        body.education_level,
        grade=body.grade,
        access_until=body.access_until,
    )
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"user_id": student_id, "username": username, "temporary_password": temporary}


@router.put("/users/{user_id}/access-until")
def change_access_until(user_id: int, body: AccessUntilRequest, user: CurrentUser, repo: RepoDep):
    """Spec 004 FR-046, FR-050: el admin fija, cambia, amplía o quita el último día de acceso de un
    estudiante o docente; ampliarlo reactiva una cuenta vencida sin borrar nada. Queda registrado.
    Una fecha ya pasada cierra las conexiones abiertas de la cuenta."""
    ok, message = repo.set_access_until(user["user_id"], user_id, body.access_until)
    if not ok:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND if "no existe" in message else status.HTTP_400_BAD_REQUEST
            ),
            detail=message,
        )
    access_until = (repo.get_user_by_id(user_id) or {}).get("access_until")
    expired = access_expired(access_until, datetime.now(timezone.utc))
    if expired:
        close_user_sync(user_id, code=EXPIRED_CODE, reason=EXPIRED_REASON)
    return {"user_id": user_id, "access_until": access_until, "access_expired": expired}


@router.post("/access-until/batch")
def access_until_batch(body: AccessBatchRequest, user: CurrentUser, repo: RepoDep):
    """Spec 009 EA (FR-028 … FR-031): el último día de acceso de todas las cuentas de las
    instituciones elegidas — los estudiantes por la institución de su grupo principal y, si se
    pide, las cuentas de solo lectura de esas instituciones —, nunca un usuario de prueba ni una
    cuenta que ya termina ese día o antes. Primero la vista previa, con cuentas por institución
    y nunca un nombre; la confirmación lleva su huella y se rechaza si la lista cambió. Cada cambio
    queda registrado como el de una cuenta."""
    plan, problems = access_batch_plan(
        repo.get_access_batch_accounts(),
        body.institutions,
        body.access_until,
        colombia_today(datetime.now(timezone.utc)),
        include_observers=body.include_observers,
    )
    if problems:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=" ".join(problems))
    user_ids = plan.pop("user_ids")
    if body.dry_run:
        return {"dry_run": True, **plan}
    if body.digest != plan["digest"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Las cuentas cambiaron desde la vista previa: revísalas de nuevo.",
        )
    ok, message, changed = repo.set_access_until_batch(
        user["user_id"], user_ids, plan["access_until"]
    )
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"dry_run": False, **plan, "changed": changed}


@router.put("/users/{user_id}/display-name")
def change_display_name(user_id: int, body: DisplayNameRequest, user: CurrentUser, repo: RepoDep):
    """Spec 004 FR-025 (N17): el admin corrige el nombre visible de cualquier estudiante, con el
    mismo filtro; queda registrado quién, a quién y cuándo."""
    ok, message = repo.set_display_name(user["user_id"], user_id, body.display_name)
    if not ok:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"user_id": user_id, "display_name": message}


@router.get("/account-audit")
def account_audit(user: CurrentUser, repo: RepoDep, limit: int = 100):
    """FR-029, FR-031: quién hizo qué sobre qué cuenta y cuándo, sin contraseñas."""
    rows = repo.get_account_audit(limit=max(1, min(limit, 500)))
    return {
        "events": [
            {**r, "created_at": str(r["created_at"]) if r.get("created_at") else None}
            for r in rows
        ]
    }


@router.get("/teachers/pending")
def pending_teachers(user: CurrentUser, repo: RepoDep):
    """Docentes pendientes de aprobación."""
    rows = repo.get_pending_teachers()
    return {"teachers": [dict(r) if isinstance(r, dict) else _row_to_dict(r) for r in rows]}


@router.post("/teachers/approve")
def approve_teacher(body: dict, user: CurrentUser, repo: RepoDep):
    """Aprueba o rechaza un docente. Body: {user_id, action: approve|reject}"""
    teacher_id = body.get("user_id")
    action = body.get("action")
    if not teacher_id or action not in ("approve", "reject"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Se requiere user_id y action (approve/reject).",
        )
    if action == "approve":
        repo.approve_teacher(teacher_id)
        return {"message": f"Docente {teacher_id} aprobado."}
    repo.reject_teacher(teacher_id)
    return {"message": f"Docente {teacher_id} rechazado."}


@router.patch("/users/{user_id}/deactivate", status_code=status.HTTP_204_NO_CONTENT)
def deactivate(user_id: int, user: CurrentUser, repo: RepoDep):
    """Desactiva un usuario (no lo borra)."""
    repo.deactivate_user(user_id)


@router.patch("/users/{user_id}/reactivate", status_code=status.HTTP_204_NO_CONTENT)
def reactivate(user_id: int, user: CurrentUser, repo: RepoDep):
    """Reactiva un usuario."""
    repo.reactivate_user(user_id)


# ── Reasignación de grupos ────────────────────────────────────────────────────


@router.patch("/students/group", status_code=status.HTTP_204_NO_CONTENT)
def change_group(body: ChangeGroupRequest, user: CurrentUser, repo: RepoDep):
    """Reasigna a un estudiante a otro grupo (auditado en audit_group_changes)."""
    ok, message = repo.change_student_group(
        student_id=body.student_id,
        new_group_id=body.new_group_id,
        admin_id=user["user_id"],
        allow_null=body.new_group_id is None,
    )
    if not ok:
        # The repository explains a refusal (unknown student or group, same group); a database
        # error carries its own text, which stays out of the response.
        if message.startswith("Error crítico"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No se pudo reasignar el grupo.",
            )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)


# ── Grupos ────────────────────────────────────────────────────────────────────


def _without_institution(group: dict) -> bool:
    return not (group.get("institution") or "").strip()


@router.get("/groups")
def all_groups(user: CurrentUser, repo: RepoDep, without_institution: bool = False):
    """Todos los grupos del sistema, con su institución y grado. Spec 009 GI (FR-022):
    `without_institution=true` deja solo los que no la tienen; `without_institution` en la
    respuesta es siempre cuántos quedan sin ella."""
    rows = [dict(r) if isinstance(r, dict) else _row_to_dict(r) for r in repo.get_all_groups()]
    missing = [g for g in rows if _without_institution(g)]
    groups = missing if without_institution else rows
    return {"groups": groups, "count": len(groups), "without_institution": len(missing)}


class GroupInstitutionRequest(BaseModel):
    institution: str | None = None
    grade: int | None = None
    confirm_same: bool = False


@router.put("/groups/{group_id}/institution")
def set_group_institution(
    group_id: int, body: GroupInstitutionRequest, user: CurrentUser, repo: RepoDep
):
    """Spec 009 GI (FR-019 … FR-021, FR-023, FR-024): el admin fija la institución y el grado de
    un grupo existente; queda auditado y ninguna cuenta cambia. Otro grupo con la misma
    institución (por clave) y el mismo grado pide confirmación: 409 con esos grupos, y de nuevo
    con `confirm_same` (O-GI5 (a))."""
    ok, code, result = repo.set_group_institution(
        user["user_id"], group_id, body.institution, body.grade, confirm_same=body.confirm_same
    )
    if ok:
        return result
    if code == "same_institution_and_grade":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail={"code": code, "groups": result}
        )
    raise HTTPException(
        status_code={
            "not_found": status.HTTP_404_NOT_FOUND,
            "forbidden": status.HTTP_403_FORBIDDEN,
        }.get(code, status.HTTP_400_BAD_REQUEST),
        detail=result,
    )


@router.get("/institutions")
def recorded_institutions(user: CurrentUser, repo: RepoDep):
    """Spec 009 GI (FR-024): las instituciones ya registradas, una por clave (spec 004), con la
    escritura de su grupo más antiguo y cuántos grupos la llevan — las sugerencias del
    formulario."""
    entries: dict = {}
    for row in repo.get_recorded_institutions():
        key = comparable_key(row["institution"])
        if key is None:
            continue
        entry = entries.setdefault(key, {"institution": row["institution"], "groups": 0})
        entry["groups"] += 1
    return {
        "institutions": sorted(entries.values(), key=lambda e: comparable_key(e["institution"]))
    }


@router.delete("/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(group_id: int, user: CurrentUser, repo: RepoDep):
    """Elimina un grupo (mueve estudiantes a sin grupo)."""
    ok, message = repo.delete_group(group_id, admin_id=user["user_id"])
    if not ok:
        # As in change_group: the repository explains a refusal; a database error carries its own
        # text, which stays out of the response.
        if message.startswith("Error al eliminar grupo"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No se pudo eliminar el grupo.",
            )
        if message == "El grupo no existe.":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=message)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)


# ── Reportes técnicos ─────────────────────────────────────────────────────────


@router.get("/reports")
def problem_reports(user: CurrentUser, repo: RepoDep):
    """Reportes de problemas técnicos pendientes."""
    rows = repo.get_problem_reports(status="pending")
    return {"reports": [dict(r) if isinstance(r, dict) else _row_to_dict(r) for r in rows]}


@router.patch("/reports/{report_id}/resolve", status_code=status.HTTP_204_NO_CONTENT)
def resolve_report(report_id: int, user: CurrentUser, repo: RepoDep):
    """Marca un reporte técnico como resuelto."""
    repo.mark_problem_resolved(report_id)


# ── Auditoría ─────────────────────────────────────────────────────────────────


@router.get("/audit")
def audit_group_changes(user: CurrentUser, repo: RepoDep, limit: int = 100):
    """Log de reasignaciones de grupo (admin_id, student_id, old/new, timestamp)."""
    rows = repo.get_audit_group_changes(limit=limit)
    return {"entries": [dict(r) if isinstance(r, dict) else _row_to_dict(r) for r in rows]}


# ── helper ────────────────────────────────────────────────────────────────────


def _row_to_dict(row) -> dict:
    """Convierte una row de sqlite3 (tuple) a dict genérico."""
    if hasattr(row, "keys"):
        return dict(row)
    return {f"col_{i}": v for i, v in enumerate(row)}

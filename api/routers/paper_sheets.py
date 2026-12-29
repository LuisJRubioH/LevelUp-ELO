"""
api/routers/paper_sheets.py
===========================
Spec 006 delivery PA (FR-117 … FR-122): the final's sheets on paper — an extraordinary plan,
kept available in case the room cannot take the test in Oulad.

The author of a test, or one of its co-organisers, prepares one sheet per finalist. A sheet is an
attempt drawn as an online start draws it (SO, AL) — or the finalist's running attempt, continued
on paper with the same items in the same order — printed with the finalist's board code, each
option lettered in the session's order and each procedure on a page of its own carrying only its
answer code. While a sheet waits, the finalist cannot take the test online, no sweep grades it,
it is no attempt yet, and the classification stays provisional. After the test the teacher
captures the sheet — the option marked per item, the short answers, each procedure's photo or
its blank mark — and it is graded and recorded as any submission, marked «en papel», with who
captured it. A captured sheet is corrected with a reason, the correction logged with who, when,
before and after.
"""

import asyncio
import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field

from api.classification import template_classification
from api.dependencies import CurrentUser, RepoDep, refuse_observer, require_role
from api.exam_submission import (
    course_name_for,
    finish_ran_out,
    grade_session,
    needs_proposal,
    session_open_questions,
)
from api.routers.student import _attempt_state, _make_service, draw_template_attempt
from api.routers.teacher import _ensure_sees_template, _teacher_names
from api.upload_validation import read_validated_upload
from src.domain.exams.attempts import may_start, rules_or_default
from src.domain.exams.board import unique_codes
from src.domain.exams.classification import admitted
from src.domain.exams.open_answers import AUTO, PROCEDURE, SHORT, answer_code
from src.domain.exams.order import option_order

router = APIRouter(
    prefix="/teacher",
    tags=["teacher"],
    dependencies=[require_role("teacher"), refuse_observer],
)

# A sheet has no clock: its stored deadline moves this far ahead, so no sweep counts, grades or
# deletes it while it waits for its capture (FR-119).
SHEET_HOLD = timedelta(days=365)
MAX_SHEETS = 200

AVAILABLE, ONLINE, SHEET, DONE = "available", "online", "sheet", "done"

_NOT_A_FINALIST = "No está entre los estudiantes de esta prueba."
_NO_ATTEMPT_LEFT = "Ya usó sus intentos de esta prueba."
_CAPTURED = "Esta hoja ya se digitó: corrígela si hace falta."
_NOT_CAPTURED = "Esta hoja todavía no se ha digitado."


class SheetsRequest(BaseModel):
    student_ids: list[int] = Field(min_length=1, max_length=MAX_SHEETS)


class PaperAnswer(BaseModel):
    item_id: str = Field(min_length=1, max_length=64)
    selected_option: str | None = Field(default=None, max_length=2000)


class PaperOpenAnswer(BaseModel):
    question_id: int
    text: str = Field(default="", max_length=500)


class CaptureRequest(BaseModel):
    answers: list[PaperAnswer] = Field(max_length=200)
    open_answers: list[PaperOpenAnswer] = Field(default_factory=list, max_length=20)
    blank_procedures: list[int] = Field(default_factory=list, max_length=20)


class CorrectionRequest(BaseModel):
    answers: list[PaperAnswer] = Field(max_length=200)
    open_answers: list[PaperOpenAnswer] = Field(default_factory=list, max_length=20)
    reason: str = Field(min_length=5, max_length=500)


# ── Who the sheets are for ───────────────────────────────────────────────────────────────


def _finalists(repo, template: dict) -> list[dict]:
    """The students of the template's groups (by main group, as the classification and the board
    read them) who may take it — for a later phase, its previous phase's qualifiers in a closed
    block (CL, FR-098) — each with their display name, institution and board code."""
    group_ids = {a["group_id"] for a in repo.list_assignments_for_template(template["id"])}
    groups = {g["id"]: g for g in repo.get_all_groups() if g["id"] in group_ids}
    students = repo.list_group_students_activity(list(groups), days=1)
    previous_id = rules_or_default(repo.get_template_rules(template["id"]))["previous_template_id"]
    if previous_id:
        previous = repo.get_exam_template(previous_id)
        allowed = set()
        if previous:
            for block in template_classification(repo, previous)["blocks"]:
                if block["closed"]:
                    allowed |= {r["user_id"] for r in block["rows"] if admitted(r["status"])}
        students = [s for s in students if s["user_id"] in allowed]
    codes = unique_codes([(template["id"], s["user_id"]) for s in students])
    return sorted(
        (
            {
                "user_id": s["user_id"],
                "name": s.get("display_name") or f"Estudiante {s['user_id']}",
                "institution": groups[s["group_id"]].get("institution") or "Sin institución",
                "code": codes[(template["id"], s["user_id"])],
            }
            for s in students
        ),
        key=lambda f: (f["institution"].casefold(), f["name"].casefold(), f["user_id"]),
    )


def _make_sheet(repo, template: dict, student_id: int, teacher_id: int) -> dict:
    """FR-117: the finalist's sheet — the one already waiting, their running attempt continued
    on paper, or a new attempt drawn as an online start draws it. Refused when no attempt is
    left."""
    course_id = template["course_id"]
    state = _attempt_state(repo, student_id, template["id"], course_id)
    hold = (datetime.now(timezone.utc) + SHEET_HOLD).isoformat()
    if state["paper"]:
        latest = repo.get_open_template_session(student_id, template["id"], course_id)
        return {"session_id": latest["id"], "made": "existing"}
    if state["running"] is not None:
        if repo.mark_paper_sheet(state["running"]["id"], teacher_id, hold):
            return {"session_id": state["running"]["id"], "made": "continued"}
    if not may_start(state["max_attempts"], state["used"]):
        return {"refused": _NO_ATTEMPT_LEFT}
    items, open_ids = draw_template_attempt(repo, template, student_id, state["draw_count"])
    session_id = uuid.uuid4().hex
    repo.create_active_exam_session(
        session_id=session_id,
        user_id=student_id,
        course_id=course_id,
        template_id=template["id"],
        item_ids=[it["id"] for it in items],
        expires_at=hold,
        open_question_ids=open_ids,
    )
    repo.mark_paper_sheet(session_id, teacher_id, hold)
    return {"session_id": session_id, "made": "new"}


# ── What a sheet shows ────────────────────────────────────────────────────────────────────


def _sheet_content(repo, sheet: dict, finalist: dict | None) -> dict:
    """FR-118: a sheet as it is printed and captured — its items in the session's order with
    their options in the session's order (lettered A, B, … on paper), its short questions, and
    each procedure with its answer code. Never the correct option."""
    items = []
    for number, item_id in enumerate(sheet["item_ids"], start=1):
        item = repo.get_item_by_id(item_id)
        items.append(
            {
                "number": number,
                "item_id": item_id,
                "content": item["content"] if item else "Esta pregunta ya no está disponible.",
                "image_url": item.get("image_url") if item else None,
                "image_size": item.get("image_size") if item else None,
                "options": option_order(item["options"], sheet["id"], item_id) if item else [],
            }
        )
    questions = session_open_questions(repo, sheet["template_id"], sheet["open_question_ids"])
    procedures = [q for q in questions if q["kind"] == PROCEDURE]
    codes = repo.ensure_open_answer_codes(
        sheet["id"], sheet["template_id"], sheet["user_id"], [q["id"] for q in procedures]
    )
    with_photo = set(repo.get_session_open_photos(sheet["id"])) if procedures else set()
    return {
        "session_id": sheet["id"],
        "user_id": sheet["user_id"],
        "name": finalist["name"] if finalist else f"Estudiante {sheet['user_id']}",
        "institution": finalist["institution"] if finalist else "",
        "code": finalist["code"] if finalist else "",
        "captured": sheet["submitted"],
        "items": items,
        "short_questions": [
            {"id": q["id"], "statement": q["statement"]} for q in questions if q["kind"] == SHORT
        ],
        "procedures": [
            {
                "id": q["id"],
                "statement": q["statement"],
                "code": answer_code(codes[q["id"]]),
                "has_photo": q["id"] in with_photo,
            }
            for q in procedures
        ],
    }


def _sheet_for(repo, session_id: str, user: dict) -> tuple[dict, dict]:
    sheet = repo.get_paper_sheet(session_id)
    if not sheet:
        raise HTTPException(status_code=404, detail="Hoja no encontrada.")
    template = _ensure_sees_template(repo, sheet["template_id"], user)
    return sheet, template


def _finalist(repo, template: dict, user_id: int) -> dict | None:
    return next((f for f in _finalists(repo, template) if f["user_id"] == user_id), None)


# ── Routes ────────────────────────────────────────────────────────────────────────────────


@router.get("/exam-templates/{template_id}/paper")
def paper_overview(template_id: int, user: CurrentUser, repo: RepoDep):
    """FR-117, FR-120, FR-121: the template's finalists — by display name, institution and board
    code — each with what a sheet would do for them, their sheets, and every capture and
    correction with who made it."""
    template = _ensure_sees_template(repo, template_id, user)
    finish_ran_out(repo, template_id=template_id)
    sheets_by_user: dict = {}
    for sheet in repo.list_template_paper_sheets(template_id):
        sheets_by_user.setdefault(sheet["user_id"], []).append(sheet)
    names = _teacher_names(repo)
    log: dict = {}
    for entry in repo.list_paper_captures(template_id):
        log.setdefault(entry["session_id"], []).append(
            {
                "kind": entry["kind"],
                "by": names.get(entry["captured_by"], f"Docente {entry['captured_by']}"),
                "at": entry["created_at"],
                "reason": entry["reason"],
            }
        )
    finalists = []
    for f in _finalists(repo, template):
        state = _attempt_state(repo, f["user_id"], template_id, template["course_id"])
        if state["paper"]:
            kind = SHEET
        elif state["running"] is not None:
            kind = ONLINE
        elif may_start(state["max_attempts"], state["used"]):
            kind = AVAILABLE
        else:
            kind = DONE
        finalists.append(
            {
                **f,
                "state": kind,
                "attempts_used": state["used"],
                "sheets": [
                    {
                        "session_id": s["id"],
                        "captured": s["submitted"],
                        "printed_at": s["paper_at"],
                        "log": log.get(s["id"], []),
                    }
                    for s in sheets_by_user.get(f["user_id"], [])
                ],
            }
        )
    return {
        "template_id": template_id,
        "title": template["title"],
        "time_limit_min": template["time_limit_min"],
        "finalists": finalists,
    }


@router.post("/exam-templates/{template_id}/paper/sheets")
def prepare_sheets(template_id: int, body: SheetsRequest, user: CurrentUser, repo: RepoDep):
    """FR-117: one sheet per chosen finalist — waiting, continued from their running attempt, or
    newly drawn — and, for each finalist it cannot serve, why."""
    template = _ensure_sees_template(repo, template_id, user)
    finish_ran_out(repo, template_id=template_id)
    finalists = {f["user_id"]: f for f in _finalists(repo, template)}
    sheets, refused = [], []
    for student_id in dict.fromkeys(body.student_ids):
        finalist = finalists.get(student_id)
        if finalist is None:
            refused.append({"user_id": student_id, "name": None, "reason": _NOT_A_FINALIST})
            continue
        try:
            made = _make_sheet(repo, template, student_id, user["user_id"])
        except HTTPException as exc:  # the template cannot be drawn (an item gone): say why
            made = {"refused": exc.detail}
        if "refused" in made:
            refused.append(
                {"user_id": student_id, "name": finalist["name"], "reason": made["refused"]}
            )
        else:
            sheets.append({"user_id": student_id, **made})
    return {"sheets": sheets, "refused": refused}


@router.get("/exam-templates/{template_id}/paper/print")
def print_sheets(
    template_id: int,
    user: CurrentUser,
    repo: RepoDep,
    sessions: str = Query(..., min_length=1, max_length=MAX_SHEETS * 40),
):
    """FR-118: the sheets to print, in the finalists' order."""
    template = _ensure_sees_template(repo, template_id, user)
    wanted = [s for s in dict.fromkeys(x.strip() for x in sessions.split(",")) if s]
    if len(wanted) > MAX_SHEETS:
        raise HTTPException(status_code=422, detail="Demasiadas hojas a la vez.")
    finalists = {f["user_id"]: f for f in _finalists(repo, template)}
    found = {s["id"]: s for s in repo.list_template_paper_sheets(template_id)}
    order = {uid: k for k, uid in enumerate(finalists)}
    chosen = sorted(
        (found[s] for s in wanted if s in found),
        key=lambda s: order.get(s["user_id"], len(order)),
    )
    return {
        "template_id": template_id,
        "title": template["title"],
        "time_limit_min": template["time_limit_min"],
        "sheets": [_sheet_content(repo, s, finalists.get(s["user_id"])) for s in chosen],
    }


@router.get("/paper-sheets/{session_id}")
def paper_sheet(session_id: str, user: CurrentUser, repo: RepoDep):
    """FR-120, FR-121: a sheet to capture — with the options already marked on the phone when
    it continued an online attempt — or, once captured, to correct, with what it holds now."""
    sheet, template = _sheet_for(repo, session_id, user)
    content = _sheet_content(repo, sheet, _finalist(repo, template, sheet["user_id"]))
    if sheet["submitted"]:
        held = repo.get_paper_capture(session_id)
        prefill, source = held, "capture"
    else:
        saved = repo.get_saved_exam_answers(session_id)
        prefill = {"items": saved["items"], "open": saved["open"]}
        source = "phone" if (saved["items"] or saved["open"]) else None
    return {
        **content,
        "title": template["title"],
        "prefill": {
            "items": prefill["items"],
            "open": {str(k): v for k, v in prefill["open"].items()},
        },
        "prefill_source": source,
    }


@router.post("/paper-sheets/{session_id}/photo")
async def paper_photo(
    session_id: str,
    user: CurrentUser,
    repo: RepoDep,
    question_id: int = Form(...),
    file: UploadFile = File(...),
):
    """FR-120: the photo of a procedure's page, before the sheet is captured; a new one replaces
    the last. It goes to the AI and the queue by its code, as a photo sent online does."""
    sheet, _template = await asyncio.to_thread(_sheet_for, repo, session_id, user)
    if sheet["submitted"]:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_CAPTURED)
    questions = await asyncio.to_thread(
        session_open_questions, repo, sheet["template_id"], sheet["open_question_ids"]
    )
    if not any(q["id"] == question_id and q["kind"] == PROCEDURE for q in questions):
        raise HTTPException(
            status_code=400, detail="Esa pregunta no recibe la foto de un procedimiento."
        )
    image_data, mime = await read_validated_upload(file)
    if not mime.startswith("image/"):
        raise HTTPException(status_code=415, detail="Sube una foto (JPEG, PNG o WebP).")
    await asyncio.to_thread(
        repo.save_open_photo,
        session_id,
        sheet["template_id"],
        question_id,
        sheet["user_id"],
        image_data,
        mime,
        hashlib.sha256(image_data).hexdigest(),
    )
    return {"question_id": question_id}


def _checked_answers(sheet: dict, answers: list[PaperAnswer]) -> list[tuple[str, str | None]]:
    """Every item of the sheet once, in the sheet's order; an empty option is a blank."""
    given = {}
    for a in answers:
        if a.item_id in given:
            raise HTTPException(status_code=400, detail="Hay preguntas repetidas en la hoja.")
        given[a.item_id] = a.selected_option or None
    if set(given) != set(sheet["item_ids"]):
        raise HTTPException(
            status_code=400, detail="Las respuestas no corresponden a las preguntas de la hoja."
        )
    return [(item_id, given[item_id]) for item_id in sheet["item_ids"]]


def _checked_texts(questions: list[dict], open_answers: list[PaperOpenAnswer]) -> dict:
    short_ids = {q["id"] for q in questions if q["kind"] == SHORT}
    typed = {}
    for a in open_answers:
        if a.question_id in typed or a.question_id not in short_ids:
            raise HTTPException(
                status_code=400, detail="Una respuesta abierta no corresponde a la hoja."
            )
        typed[a.question_id] = a.text.strip()
    return typed


def _written(answers, typed: dict) -> dict:
    return {
        "items": {item_id: option for item_id, option in answers},
        "open": {str(k): v for k, v in sorted(typed.items())},
    }


@router.post("/paper-sheets/{session_id}/capture")
def capture_sheet(
    session_id: str,
    body: CaptureRequest,
    user: CurrentUser,
    repo: RepoDep,
    background_tasks: BackgroundTasks,
):
    """FR-120: the sheet captured — graded as any submission (the short answers with no AI, a
    procedure with its photo for the AI's proposal, a blank one 0), recorded marked «en papel»
    with who captured it."""
    sheet, template = _sheet_for(repo, session_id, user)
    if sheet["submitted"]:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_CAPTURED)
    answers = _checked_answers(sheet, body.answers)
    questions = session_open_questions(repo, sheet["template_id"], sheet["open_question_ids"])
    typed = _checked_texts(questions, body.open_answers)
    procedures = {q["id"] for q in questions if q["kind"] == PROCEDURE}
    with_photo = set(repo.get_session_open_photos(session_id)) if procedures else set()
    blank = set(body.blank_procedures)
    if not blank <= procedures - with_photo:
        raise HTTPException(
            status_code=400, detail="Solo un procedimiento sin foto se marca en blanco."
        )
    if procedures - with_photo - blank:
        raise HTTPException(
            status_code=422,
            detail="Cada procedimiento lleva su foto o la marca «en blanco».",
        )
    rules = rules_or_default(repo.get_template_rules(sheet["template_id"]))
    if not may_start(
        rules["max_attempts"], repo.count_template_attempts(sheet["user_id"], template["id"])
    ):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_NO_ATTEMPT_LEFT)
    run = {"template_id": sheet["template_id"], "open_question_ids": sheet["open_question_ids"]}
    graded = grade_session(repo, run, session_id, answers, typed)
    result = graded["result"]
    result["paper"] = True
    result["global_elo_after"] = _make_service(repo).ratings.ratings_view(sheet["user_id"])[
        "overall"
    ]
    after = {**_written(answers, typed), "blank_procedures": sorted(blank)}
    stored = repo.complete_active_exam_session(
        session_id,
        sheet["user_id"],
        course_name_for(repo, sheet["user_id"], sheet["course_id"]),
        result,
        graded["responses"],
        graded["open_answers"],
        allow_expired=True,
        paper_capture={"by": user["user_id"], "after": after},
    )
    if not stored:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_CAPTURED)
    if needs_proposal(graded["open_answers"]):
        from api.open_answer_review import propose_for_session

        background_tasks.add_task(propose_for_session, repo, session_id)
    return {
        "correct_count": result["correct_count"],
        "total_questions": result["total_questions"],
        "score_pct": result["score_pct"],
        "open_pending": result["open_pending"],
    }


@router.post("/paper-sheets/{session_id}/correction")
def correct_sheet(session_id: str, body: CorrectionRequest, user: CurrentUser, repo: RepoDep):
    """FR-121: a captured sheet corrected — an item's option or a short answer typed wrong — with
    a reason; the grade follows, and the correction is logged with who, when, before and after.
    A procedure's grade is never changed here: it is the queue's."""
    sheet, _template = _sheet_for(repo, session_id, user)
    if not sheet["submitted"]:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_NOT_CAPTURED)
    answers = _checked_answers(sheet, body.answers)
    questions = session_open_questions(repo, sheet["template_id"], sheet["open_question_ids"])
    typed = _checked_texts(questions, body.open_answers)
    short_ids = {q["id"] for q in questions if q["kind"] == SHORT}
    held = repo.get_paper_capture(session_id)
    before = {
        "items": {item_id: held["items"].get(item_id) for item_id in sheet["item_ids"]},
        "open": {str(q): held["open"].get(q, "") for q in sorted(short_ids)},
    }
    after = {
        "items": dict(answers),
        "open": {str(q): typed.get(q, "") for q in sorted(short_ids)},
    }
    if before == after:
        raise HTTPException(status_code=422, detail="La corrección no cambia nada de la hoja.")
    run = {"template_id": sheet["template_id"], "open_question_ids": sheet["open_question_ids"]}
    graded = grade_session(repo, run, session_id, answers, typed)
    result = {**(sheet["result"] or {}), **graded["result"], "paper": True}
    result["global_elo_after"] = (sheet["result"] or {}).get("global_elo_after")
    shorts = [a for a in graded["open_answers"] if a["ai_status"] == AUTO]
    if not repo.correct_paper_capture(
        session_id,
        user["user_id"],
        body.reason.strip(),
        result,
        graded["responses"],
        shorts,
        before,
        after,
    ):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=_NOT_CAPTURED)
    return {
        "correct_count": result["correct_count"],
        "total_questions": result["total_questions"],
        "score_pct": result["score_pct"],
    }

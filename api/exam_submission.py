"""
api/exam_submission.py
======================
An exam session's submission: grading its answers and recording them, in one place.

The student's `/exam/submit` grades what the request carries. Spec 006 GS (FR-089 … FR-091): a
template session whose time and grace ran out unsubmitted is submitted the same way from the
answers saved as the student marked them (GU) — the option per item, the text per short open
question, the photo per procedure if one was sent (else blank, 0) — so a dropped connection never
throws away what the student answered.
"""

import asyncio
import json
import logging

from fastapi import HTTPException

from src.domain.exams.open_answers import (
    AUTO,
    BLANK,
    PENDING,
    PROCEDURE,
    SHORT,
    blank_levels,
    short_answer_is_right,
)

logger = logging.getLogger(__name__)


def session_open_questions(repo, template_id: int | None, open_ids) -> list[dict]:
    """Spec 006 SO (FR-076): the open questions of a session — those it drew, or every one of
    the template's when it drew none (`open_ids` None)."""
    if template_id is None:
        return []
    questions = repo.get_template_open_questions(template_id)
    if open_ids is None:
        return questions
    drawn = set(open_ids)
    return [q for q in questions if q["id"] in drawn]


def grade_session(repo, run: dict, session_id: str, answers, typed: dict) -> dict:
    """Grades a session's answers. `answers`: (item_id, selected_option or None) in the session's
    order; `typed`: short question id → text. Returns the result, the responses and the open
    answers to record. Raises 400 for an option outside its item, 409 when no item is left."""
    # Spec 006 FR-062, FR-063: every open question of the session (SO: those it drew) gets an
    # answer row — a short answer graded now, with no AI; a procedure pending the AI if its photo
    # is in, else blank.
    questions = session_open_questions(repo, run["template_id"], run.get("open_question_ids"))
    with_photo = set(repo.get_session_open_photos(session_id)) if questions else set()
    open_answers = []
    open_results = []
    for q in questions:
        if q["kind"] == SHORT:
            right = short_answer_is_right(typed.get(q["id"], ""), q["accepted_answers"])
            open_answers.append(
                {
                    "question_id": q["id"],
                    "text": typed.get(q["id"], ""),
                    "auto_correct": 1 if right else 0,
                    "ai_status": AUTO,
                }
            )
            open_results.append({"question_id": q["id"], "correct": right})
        elif q["kind"] == PROCEDURE:
            photo = q["id"] in with_photo
            open_answers.append(
                {
                    "question_id": q["id"],
                    "text": "",
                    "ai_status": PENDING if photo else BLANK,
                    "ai_levels": None if photo else json.dumps(blank_levels()),
                }
            )

    results = []
    correct_count = 0
    responses = []  # por pregunta, para análisis del docente
    for item_id, selected in answers:
        item_db = repo.get_item_by_id(item_id)
        if not item_db:
            # FR-024: an item removed after the start is reported and not counted.
            results.append(
                {
                    "item_id": item_id,
                    "graded": False,
                    "is_correct": False,
                    "selected_option": selected,
                    "elo_delta": 0.0,
                }
            )
            continue
        if selected and selected not in item_db["options"]:
            raise HTTPException(status_code=400, detail="Una opción seleccionada no es válida.")
        is_correct = selected == item_db["correct_option"]
        if is_correct:
            correct_count += 1
        results.append(
            {
                "item_id": item_id,
                "graded": True,
                "is_correct": is_correct,
                "selected_option": selected,
                "elo_delta": 0.0,  # examen no afecta ELO
            }
        )
        responses.append(
            {
                "item_id": item_id,
                "topic": item_db.get("topic"),
                "is_correct": is_correct,
                "selected_option": selected or None,  # spec 006 FR-033
            }
        )

    graded = len(responses)
    if graded == 0:
        raise HTTPException(status_code=409, detail="Ninguna pregunta del examen sigue disponible.")
    result = {
        "results": results,
        "correct_count": correct_count,
        "total_questions": graded,
        "score_pct": round(correct_count / graded * 100, 1),
        "open_results": open_results,
        "open_pending": sum(1 for q in questions if q["kind"] == PROCEDURE),
    }
    return {"result": result, "responses": responses, "open_answers": open_answers}


def course_name_for(repo, user_id: int, course_id: str) -> str:
    """FR-023: the course's own name, not the request's."""
    return next(
        (e["name"] for e in repo.get_user_enrollments(user_id) if e["id"] == course_id),
        course_id,
    )


def needs_proposal(open_answers: list[dict]) -> bool:
    return any(a["ai_status"] == PENDING for a in open_answers)


def propose_in_background(repo):
    """A `then` for `finish_ran_out_sessions`: the AI's proposal for a session's photos, in a
    thread of its own, so no response waits for the vision model (FR-063)."""
    import threading

    from api.open_answer_review import propose_for_session

    def start(session_id: str) -> None:
        threading.Thread(
            target=propose_for_session, args=(repo, session_id), daemon=True
        ).start()

    return start


def finish_ran_out(repo, *, template_id=None, user_id=None) -> int:
    """`finish_ran_out_sessions` with the AI's proposal in the background: what a read calls
    before it shows attempts, so a session that ran out shows its grade."""
    return finish_ran_out_sessions(
        repo, template_id=template_id, user_id=user_id, then=propose_in_background(repo)
    )


def finish_ran_out_sessions(repo, *, template_id=None, user_id=None, then=None) -> int:
    """Spec 006 GS (FR-089 … FR-091): submits, from their saved answers, the template sessions
    whose time and grace ran out unsubmitted — of one template, of one student, or all. Each is
    recorded as any submission, marked `ran_out`; `then(session_id)` is called for one with a
    procedure photo, for the AI's proposal. A session that cannot be graded (no item left) stays
    as it was: a used attempt with no grade. Returns how many were submitted. Never raises."""
    from api.routers.student import _make_service

    try:
        sessions = repo.list_ran_out_template_sessions(template_id=template_id, user_id=user_id)
    except Exception as exc:
        logger.warning("Ran-out sessions: listing failed: %s", type(exc).__name__)
        return 0
    finished = 0
    for run in sessions:
        try:
            saved = repo.get_saved_exam_answers(run["id"])
            answers = [(item_id, saved["items"].get(item_id)) for item_id in run["item_ids"]]
            graded = grade_session(repo, run, run["id"], answers, saved["open"])
        except HTTPException:
            continue
        except Exception as exc:
            logger.warning("Ran-out sessions: grading failed: %s", type(exc).__name__)
            continue
        result = graded["result"]
        result["ran_out"] = True
        try:
            result["global_elo_after"] = _make_service(repo).ratings.ratings_view(
                run["user_id"]
            )["overall"]
            stored = repo.complete_active_exam_session(
                run["id"],
                run["user_id"],
                course_name_for(repo, run["user_id"], run["course_id"]),
                result,
                graded["responses"],
                graded["open_answers"],
                allow_expired=True,
            )
        except Exception as exc:
            logger.warning("Ran-out sessions: recording failed: %s", type(exc).__name__)
            continue
        if not stored:
            continue  # submitted meanwhile: the student's own submission won
        finished += 1
        if then is not None and needs_proposal(graded["open_answers"]):
            then(run["id"])
    return finished


RAN_OUT_SWEEP_EVERY_S = 60


async def sweep_ran_out_sessions(repo, every_seconds: float = RAN_OUT_SWEEP_EVERY_S) -> None:
    """Spec 006 GS (FR-090): submits the sessions that ran out, every minute while the API runs,
    in a thread (R17). A failed pass is logged and the sweep goes on."""
    while True:
        await asyncio.sleep(every_seconds)
        try:
            await asyncio.to_thread(finish_ran_out, repo)
        except Exception as exc:
            logger.warning("Ran-out sweep failed: %s", type(exc).__name__)

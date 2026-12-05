"""
api/exam_attempts.py
====================
Spec 006 IN (FR-070, FR-072) and OB (FR-087): every submitted attempt of a template, graded as
its rules say, and the attempt that counts per student. The teacher's results and the observer's
view read the same figures from here.
"""

from api.exam_submission import finish_ran_out
from src.domain.exams.attempts import attempt_grade, counted_attempt, rules_or_default
from src.domain.exams.open_answers import current_grade


def graded(answer: dict) -> dict:
    """An open answer with the grade that counts now and whether a teacher set it (FR-067)."""
    return {
        **answer,
        "grade": current_grade(
            answer["kind"], answer["auto_correct"], answer["ai_status"], answer["teacher_grade"]
        ),
        "manual": answer["teacher_grade"] is not None,
    }


def graded_attempts(repo, template_id: int, student_ids) -> dict:
    """The template's responses, rules and open answers, and — for `student_ids` only — each
    student's submitted attempts (session id → attempt, with its grade and whether a procedure is
    still undecided) and the one that counts: the first with one attempt allowed, else the best.
    Spec 006 GS (FR-089): a session that ran out unsubmitted is submitted from its saved answers
    first, so it counts as the attempt it was."""
    finish_ran_out(repo, template_id=template_id)
    rows = repo.get_exam_template_responses(template_id)
    rules = rules_or_default(repo.get_template_rules(template_id))
    open_answers = [graded(a) for a in repo.list_template_open_answers(template_id)]
    by_session: dict[str, list[dict]] = {}
    for answer in open_answers:
        by_session.setdefault(answer["session_id"], []).append(answer)
    attempts: dict[int, dict[str, dict]] = {}
    for r in rows:
        if r["user_id"] not in student_ids:
            continue
        attempt = attempts.setdefault(r["user_id"], {}).setdefault(
            r["session_id"],
            {
                "session_id": r["session_id"],
                "attempt_id": r.get("attempt_id"),
                "submitted_at": r["submitted_at"],
                "ran_out": bool(r.get("ran_out")),  # spec 006 GS, AC
                "paper": bool(r.get("paper")),  # spec 006 PA
                "mc": [0, 0],
            },
        )
        attempt["mc"][0] += 1 if r["is_correct"] else 0
        attempt["mc"][1] += 1
    counted: dict[int, dict] = {}
    for user_id, sessions in attempts.items():
        for attempt in sessions.values():
            attempt["grade"], attempt["pending"] = attempt_grade(
                attempt["mc"][0],
                attempt["mc"][1],
                by_session.get(attempt["attempt_id"], []),
                rules["open_weight"],
            )
        counted[user_id] = counted_attempt(list(sessions.values()), rules["max_attempts"])
    # Spec 006 PA (FR-119): a finalist whose sheet on paper waits for its capture.
    paper_waiting = {
        s["user_id"] for s in repo.list_template_paper_sheets(template_id) if not s["submitted"]
    }
    return {
        "rows": rows,
        "rules": rules,
        "open_answers": open_answers,
        "by_session": by_session,
        "attempts": attempts,
        "counted": counted,
        "paper_waiting": paper_waiting,
    }

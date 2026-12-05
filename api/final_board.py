"""
api/final_board.py
==================
Spec 006 TB (FR-107 … FR-111): the board of the olympiad's final, from the stored data.

`live_board` — each finalist (an active, non-test student whose main group is assigned one of the
final's tests) under their institution, by code: the multiple-choice items right so far, from the
options saved as they mark them (GU) or, once submitted, from the attempt that counts; with each
test's weights. No name, no grade of school, no open-question result.

`awards_board` — once every grade of the chosen tests is decided, the first three of each test
(grade) and the main prize by the chosen criterion; before that, how many grades are pending and
no name at all. The arithmetic is `src/domain/exams/board.py`'s.
"""

from datetime import datetime, timezone

from api.classification import template_classification
from api.exam_attempts import graded_attempts
from src.domain.exams.attempts import rules_or_default
from src.domain.exams.board import main_prize, podium, right_so_far, unique_codes
from src.domain.exams.open_answers import PROCEDURE, SHORT

NOT_STARTED, ANSWERING, SUBMITTED = "not_started", "answering", "submitted"
PAPER = "paper"  # spec 006 PA (FR-119): the finalist answers on paper; nothing to count yet


def _finalists(repo, template: dict) -> tuple[list[dict], dict]:
    group_ids = {a["group_id"] for a in repo.list_assignments_for_template(template["id"])}
    groups = {g["id"]: g for g in repo.get_all_groups() if g["id"] in group_ids}
    return repo.list_group_students_activity(list(groups), days=1), groups


def _weights(repo, template: dict) -> dict:
    rules = rules_or_default(repo.get_template_rules(template["id"]))
    kinds = {q["kind"] for q in repo.get_template_open_questions(template["id"])}
    open_weight = rules["open_weight"] if kinds else 0
    return {
        "multiple_choice": 100 - open_weight,
        "open": open_weight,
        "open_kinds": [k for k in (SHORT, PROCEDURE) if k in kinds],
    }


def live_board(repo, templates: list[dict]) -> dict:
    """FR-107, FR-108: the board while the finalists answer."""
    rows, tests = [], []
    for template in templates:
        students, groups = _finalists(repo, template)
        ids = {s["user_id"] for s in students}
        state = graded_attempts(repo, template["id"], ids)
        answers: dict = {}
        for r in state["rows"]:
            answers.setdefault(r["session_id"], []).append(bool(r["is_correct"]))
        sessions = {}
        for s in repo.list_template_live_sessions(template["id"]):
            if not s["submitted"] and not s["expired"] and not s["paper"]:
                sessions[s["user_id"]] = s  # the latest running session per student
        correct: dict = {}
        for session in sessions.values():
            for item_id in session["item_ids"]:
                if item_id not in correct:
                    item = repo.get_item_by_id(item_id)
                    correct[item_id] = item["correct_option"] if item else None
        tests.append(
            {
                "template_id": template["id"],
                "title": template["title"],
                "weights": _weights(repo, template),
            }
        )
        for student in students:
            user_id = student["user_id"]
            counted = state["counted"].get(user_id)
            if counted:
                marks = answers.get(counted["session_id"], [])
                right, answered, total, status = sum(marks), len(marks), len(marks), SUBMITTED
            elif user_id in state["paper_waiting"]:
                right, answered, total, status = 0, 0, 0, PAPER
            elif user_id in sessions:
                session = sessions[user_id]
                right, answered, total = right_so_far(
                    session["item_ids"], session["saved"], correct
                )
                status = ANSWERING
            else:
                right, answered, total, status = 0, 0, 0, NOT_STARTED
            rows.append(
                {
                    "key": (template["id"], user_id),
                    "institution": groups[student["group_id"]].get("institution")
                    or "Sin institución",
                    "template_id": template["id"],
                    "right": right,
                    "answered": answered,
                    "total": total,
                    "status": status,
                }
            )
    codes = unique_codes([r["key"] for r in rows])
    institutions: dict = {}
    for r in rows:
        finalist = {k: v for k, v in r.items() if k not in ("key", "institution")}
        institutions.setdefault(r["institution"], []).append({"code": codes[r["key"]], **finalist})
    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tests": tests,
        "institutions": [
            {"institution": name, "finalists": sorted(found, key=lambda f: f["code"])}
            for name, found in sorted(institutions.items(), key=lambda kv: kv[0].casefold())
        ],
    }


def awards_board(repo, templates: list[dict], criterion: str) -> dict:
    """FR-109, FR-110, FR-111: the first three of each test and the main prize, only once every
    grade of the tests is decided; before that, the number of pending grades and no name."""
    grades, pending = [], 0
    for template in templates:
        classification = template_classification(repo, template)
        entries = [
            {
                **row,
                "institution": block["institution"],
                "level": block["level"],
                "title": template["title"],
            }
            for block in classification["blocks"]
            for row in block["rows"]
        ]
        pending += sum(1 for e in entries if e.get("pending"))
        level = next((e["level"] for e in entries if e.get("level") is not None), None)
        grades.append({"template_id": template["id"], "title": template["title"], "level": level,
                       "entries": entries})  # fmt: skip
    if pending:
        return {"ready": False, "pending": pending, "criterion": criterion, "grades": [],
                "prize": []}  # fmt: skip

    def public(entry: dict, **extra) -> dict:
        return {"name": entry["name"], "institution": entry["institution"],
                "grade": entry["grade"], **extra}  # fmt: skip

    return {
        "ready": True,
        "pending": 0,
        "criterion": criterion,
        "grades": [
            {
                "template_id": g["template_id"],
                "title": g["title"],
                "level": g["level"],
                "podium": [
                    public(p, position=p["position"], tied=p["tied"]) for p in podium(g["entries"])
                ],
            }
            for g in grades
        ],
        "prize": [
            public(w, score=w["score"], title=w["title"])
            for w in main_prize([g["entries"] for g in grades], criterion)
        ],
    }

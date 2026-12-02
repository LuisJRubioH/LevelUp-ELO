"""
api/routers/observer.py
=======================
Spec 006 OB (FR-085 … FR-088): the read-only account of an institution's teacher, who follows the
olympiad of their own students without changing anything.

  GET /observer/summary → the institution's groups and students, each one's participation, the
                          results of every test assigned to those groups and the record of the
                          grades changed by hand

Who sees what: only an observer account (403 for anyone else), and only the students whose main
group belongs to its institution — compared by spec 009's key, so «I. E. Los Andes» and
«ie los andes» are one institution. Students are named by their display name, never their
username (spec 009); a manual change says when, from what, to what and why — never who.
"""

from fastapi import APIRouter

from api.dependencies import CurrentUser, RepoDep, require_observer
from api.classification import template_classification
from api.exam_attempts import graded_attempts
from api.institution_report import institution_report
from src.domain.identity import comparable_key

router = APIRouter(prefix="/observer", tags=["observer"], dependencies=[require_observer])

PARTICIPATION_DAYS = 30


def _name(student: dict) -> str:
    return student.get("display_name") or f"Estudiante {student['user_id']}"


def _institution_groups(repo, institution: str) -> list[dict]:
    key = comparable_key(institution)
    if key is None:
        return []
    return [
        g
        for g in repo.get_all_groups()
        if g.get("institution") and comparable_key(g["institution"]) == key
    ]


def _test_summary(
    repo, template: dict, students: list[dict], names: dict[int, str], institution: str
) -> tuple:
    """One test's rows for the institution's students and its manual changes."""
    state = graded_attempts(repo, template["template_id"], names)
    rules = state["rules"]
    assigned = [s for s in students if s["group_id"] in template["group_ids"]]
    taking = {s["user_id"] for s in assigned} | set(state["attempts"])
    rows = []
    for student in students:
        user_id = student["user_id"]
        if user_id not in taking:
            continue
        counted = state["counted"].get(user_id)
        rows.append(
            {
                "user_id": user_id,
                "name": names[user_id],
                "group_id": student["group_id"],
                "attempts": len(state["attempts"].get(user_id, {})),
                "grade": counted["grade"] if counted else None,
                "grade_pending": bool(counted and counted["pending"]),
                "submitted_at": str(counted["submitted_at"]) if counted else None,
            }
        )
    rows.sort(key=lambda r: (r["name"].casefold(), r["user_id"]))
    answers = {a["id"]: a for a in state["open_answers"] if a["user_id"] in names}
    changes = [
        {
            "template_id": template["template_id"],
            "template_title": template["title"],
            "student": names[answers[c["answer_id"]]["user_id"]],
            "question_position": answers[c["answer_id"]]["position"],
            "kind": answers[c["answer_id"]]["kind"],
            "changed_at": c["changed_at"],
            "grade_before": c["grade_before"],
            "grade_after": c["grade_after"],
            "reason": c["reason"],
        }
        for c in repo.list_open_grade_changes(list(answers))
    ]
    stored = repo.get_exam_template(template["template_id"])
    classification = (
        template_classification(repo, stored, institution=institution) if stored else None
    )
    test = {
        "template_id": template["template_id"],
        "title": template["title"],
        "course_id": template["course_id"],
        "practice": bool(rules["practice"]),
        "max_attempts": rules["max_attempts"],
        "group_ids": sorted(template["group_ids"]),
        "taking": len(rows),
        "submitted": sum(1 for r in rows if r["attempts"]),
        "students": rows,
        # Spec 006 CL (FR-097): the observer's institution's blocks of the classification.
        "quota": classification["quota"] if classification else 0,
        "classification": classification["blocks"] if classification else [],
    }
    return test, changes


@router.get("/report")
def observer_report(user: CurrentUser, repo: RepoDep):
    """Spec 006 IF (FR-106): the institution's report — every test given to its groups, by
    thinking and by question beside the municipality, and its students' use of the platform."""
    return institution_report(repo, user["observer_institution"])


@router.get("/summary")
def observer_summary(user: CurrentUser, repo: RepoDep):
    """FR-086 … FR-088: what the observer's institution's students did — read only, no export."""
    institution = user["observer_institution"]
    groups = _institution_groups(repo, institution)
    group_ids = [g["id"] for g in groups]
    students = repo.list_group_students_activity(group_ids, days=PARTICIPATION_DAYS)
    names = {s["user_id"]: _name(s) for s in students}

    templates: dict[int, dict] = {}
    for row in repo.list_templates_for_groups(group_ids):
        entry = templates.setdefault(
            row["template_id"],
            {
                "template_id": row["template_id"],
                "title": row["title"],
                "course_id": row["course_id"],
                "group_ids": set(),
            },
        )
        entry["group_ids"].add(row["group_id"])
    tests, changes = [], []
    for template in templates.values():
        test, template_changes = _test_summary(repo, template, students, names, institution)
        tests.append(test)
        changes.extend(template_changes)
    changes.sort(key=lambda c: c["changed_at"], reverse=True)

    return {
        "institution": institution,
        "participation_days": PARTICIPATION_DAYS,
        "groups": [
            {
                "id": g["id"],
                "name": g["name"],
                "grade": g.get("grade"),
                "students": sum(1 for s in students if s["group_id"] == g["id"]),
            }
            for g in groups
        ],
        "students": sorted(
            (
                {
                    "user_id": s["user_id"],
                    "name": names[s["user_id"]],
                    "grade": s["grade"],
                    "group_id": s["group_id"],
                    "answers": s["answers"],
                    "active_days": s.get("active_days", 0),  # spec 006 IF (FR-105)
                    "last_activity": s["last_activity"],
                }
                for s in students
            ),
            key=lambda s: (s["name"].casefold(), s["user_id"]),
        ),
        "tests": tests,
        "changes": changes,
    }

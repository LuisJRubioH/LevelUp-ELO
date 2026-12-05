"""
api/classification.py
=====================
Spec 006 CL (FR-092 … FR-097): a template's classification from the stored data.

The students are those whose main group is assigned the template; each one's block is their
group's institution (compared by spec 009's key) and grade. Each is placed on the grade of the
attempt that counts (`graded_attempts`, the same figures as the teacher's results), with the
tie-breaks' scores: the open part of that attempt, its score on the items of the template's
highest difficulty level, and the grade that counts in the previous phase's template. The
arithmetic is `src/domain/exams/classification.py`'s.
"""

from api.exam_attempts import graded_attempts
from src.domain.exams.attempts import open_part, rules_or_default
from src.domain.exams.classification import (
    DIFFICULTY_LEVELS,
    admitted,
    classify,
    top_level_score,
)
from src.domain.exams.draw import bands
from src.domain.identity import comparable_key


def _level(group: dict, student: dict):
    for value in (group.get("grade"), student.get("grade")):
        try:
            return int(value)
        except (TypeError, ValueError):
            continue
    return None


def _top_ids(repo, template: dict) -> set:
    items = [it for it in (repo.get_item_by_id(i) for i in template["item_ids"]) if it]
    if not items:
        return set()
    return {it["id"] for it in bands(items, min(DIFFICULTY_LEVELS, len(items)))[-1]}


def _counted_grades(repo, template_id: int, student_ids) -> dict:
    state = graded_attempts(repo, template_id, student_ids)
    return {u: a["grade"] for u, a in state["counted"].items() if a}


def template_classification(repo, template: dict, institution: str | None = None) -> dict:
    """The template's classification, every block or only `institution`'s (by key): its rules
    and its blocks, each row with the student's display name, grade, tie-break scores, rank and
    status. A practice test has none (`practice` true, no blocks)."""
    rules = rules_or_default(repo.get_template_rules(template["id"]))
    out = {
        "template_id": template["id"],
        "title": template["title"],
        "practice": bool(rules["practice"]),
        "quota": rules["quota"],
        "tie_rule": rules["tie_rule"],
        "previous_template_id": rules["previous_template_id"],
        "blocks": [],
    }
    if rules["practice"]:
        return out  # FR-097: a practice test never classifies
    group_ids = {a["group_id"] for a in repo.list_assignments_for_template(template["id"])}
    groups = {g["id"]: g for g in repo.get_all_groups() if g["id"] in group_ids}
    wanted = comparable_key(institution) if institution is not None else None
    if wanted is not None:
        groups = {
            gid: g for gid, g in groups.items() if comparable_key(g.get("institution")) == wanted
        }
    students = repo.list_group_students_activity(list(groups))
    ids = {s["user_id"] for s in students}
    state = graded_attempts(repo, template["id"], ids)
    top_ids = _top_ids(repo, template)
    previous = (
        _counted_grades(repo, rules["previous_template_id"], ids)
        if rules["previous_template_id"]
        else {}
    )
    answers_by_session: dict = {}
    for r in state["rows"]:
        answers_by_session.setdefault(r["session_id"], []).append(
            (r["item_id"], bool(r["is_correct"]))
        )
    corrections: dict = {}  # spec 006 PA (FR-122): typing corrections per captured sheet
    for entry in repo.list_paper_captures(template["id"]):
        if entry["kind"] == "correction":
            corrections[entry["session_id"]] = corrections.get(entry["session_id"], 0) + 1
    entries = []
    for student in students:
        group = groups[student["group_id"]]
        counted = state["counted"].get(student["user_id"])
        entry = {
            "user_id": student["user_id"],
            "name": student.get("display_name") or f"Estudiante {student['user_id']}",
            "institution_key": comparable_key(group.get("institution")),
            "institution": group.get("institution") or "Sin institución",
            "level": _level(group, student),
            "grade": None,
            "pending": False,
            "open_score": None,
            "top_score": None,
            "previous": previous.get(student["user_id"]),
            "attempts": len(state["attempts"].get(student["user_id"], {})),
            # Spec 006 AC (FR-100): what the record marks on the attempt that counts.
            "ran_out": False,
            "manual": 0,
            # Spec 006 PA (FR-119, FR-122): a sheet on paper waiting for its capture keeps the
            # block provisional; a captured one is marked, with its typing corrections.
            "paper": False,
            "paper_waiting": student["user_id"] in state["paper_waiting"],
            "paper_corrections": 0,
        }
        if entry["paper_waiting"]:
            entry["pending"] = True
        if counted:
            entry["grade"] = counted["grade"]
            entry["pending"] = entry["pending"] or bool(counted["pending"])
            entry["ran_out"] = bool(counted.get("ran_out"))
            entry["paper"] = bool(counted.get("paper"))
            entry["paper_corrections"] = corrections.get(counted["attempt_id"], 0)
            entry["manual"] = sum(
                1 for a in state["by_session"].get(counted["attempt_id"], []) if a["manual"]
            )
            entry["open_score"] = round(
                open_part(state["by_session"].get(counted["attempt_id"], []))[0], 1
            )
            entry["top_score"] = round(
                top_level_score(answers_by_session.get(counted["session_id"], []), top_ids), 1
            )
        entries.append(entry)
    out["blocks"] = [
        {
            **block,
            "rows": [
                {k: v for k, v in row.items() if k not in ("institution_key", "institution")}
                for row in block["rows"]
            ],
        }
        for block in classify(entries, rules["quota"], rules["tie_rule"])
    ]
    return out


def admitted_to(repo, template: dict, user_id: int) -> bool:
    """Spec 006 CL (FR-098): whether a student may take a template whose previous phase is set —
    they qualify, or are in an unresolved tie at the cut, in a closed block of the previous
    phase's classification. True for a template with no previous phase."""
    previous_id = rules_or_default(repo.get_template_rules(template["id"]))["previous_template_id"]
    if not previous_id:
        return True
    previous = repo.get_exam_template(previous_id)
    if not previous:
        return False
    classification = template_classification(repo, previous)
    for block in classification["blocks"]:
        for row in block["rows"]:
            if row["user_id"] == user_id:
                return block["closed"] and admitted(row["status"])
    return False

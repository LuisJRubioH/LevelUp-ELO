"""
api/institution_report.py
=========================
Spec 006 IF (FR-103 … FR-106): an institution's report — each test given to its groups, with its
students' results on the attempt that counts beside the municipality's, per mathematical thinking
and per question, and each student's use of the platform. The comparison is
`src/domain/exams/report.py`'s; no other institution is named and no statement is shown.
"""

import html
import io
from datetime import datetime, timezone

from api.classification import template_classification
from api.exam_attempts import graded_attempts
from api.pdf_render import html_pdf
from src.domain.exams.attempts import rules_or_default
from src.domain.exams.classification import QUALIFIES
from src.domain.exams.report import compare_results, item_meta, mean
from src.domain.identity import comparable_key

USAGE_DAYS = 90
FORMATS = ("json", "pdf", "xlsx")


def institution_groups(repo, institution: str, teacher_id: int | None = None) -> dict:
    """The groups of `institution` (by spec 009's key) — only the teacher's when given."""
    key = comparable_key(institution)
    if key is None:
        return {}
    return {
        g["id"]: g
        for g in repo.get_all_groups()
        if g.get("institution")
        and comparable_key(g["institution"]) == key
        and (teacher_id is None or g["teacher_id"] == teacher_id)
    }


def institutions_of(repo, teacher_id: int) -> list[str]:
    """The institutions of the teacher's groups, one per key, as first written."""
    seen: dict = {}
    for g in repo.get_all_groups():
        key = comparable_key(g.get("institution"))
        if g["teacher_id"] == teacher_id and key is not None and key not in seen:
            seen[key] = g["institution"]
    return sorted(seen.values(), key=comparable_key)


def institution_templates(repo, groups: dict, teacher_id: int | None = None) -> list[dict]:
    """The tests assigned to the institution's groups, not archived nor practice — only the
    teacher's when `teacher_id` is given — oldest first."""
    ids = []
    for row in repo.list_templates_for_groups(list(groups)):
        if row["template_id"] not in ids:
            ids.append(row["template_id"])
    templates = []
    for template_id in ids:
        template = repo.get_exam_template(template_id)
        if not template or (teacher_id is not None and template["teacher_id"] != teacher_id):
            continue
        if rules_or_default(repo.get_template_rules(template_id))["practice"]:
            continue
        templates.append(template)
    return templates


def _test_section(repo, template: dict, institution: str, inst_groups: dict) -> dict:
    assigned = {a["group_id"] for a in repo.list_assignments_for_template(template["id"])}
    students = repo.list_group_students_activity(list(assigned), days=1)
    everyone = {s["user_id"] for s in students}
    mine = {s["user_id"] for s in students if s["group_id"] in inst_groups}
    state = graded_attempts(repo, template["id"], everyone)
    answers: dict = {}
    for r in state["rows"]:
        answers.setdefault(r["session_id"], []).append((r["item_id"], bool(r["is_correct"])))
    counted = {u: a for u, a in state["counted"].items() if a}
    inst_answers = [x for u, a in counted.items() if u in mine for x in answers[a["session_id"]]]
    all_answers = [x for a in counted.values() for x in answers[a["session_id"]]]
    items = [it for it in (repo.get_item_by_id(i) for i in template["item_ids"]) if it]
    comparison = compare_results(inst_answers, all_answers, item_meta(items))
    rules = rules_or_default(repo.get_template_rules(template["id"]))
    qualified = None
    if rules["quota"]:
        classification = template_classification(repo, template, institution=institution)
        qualified = sum(
            1 for b in classification["blocks"] for r in b["rows"] if r["status"] == QUALIFIES
        )
    return {
        "template_id": template["id"],
        "title": template["title"],
        "assigned": len(mine),
        "presented": sum(1 for u in mine if u in counted),
        "mean_grade": mean([a["grade"] for u, a in counted.items() if u in mine]),
        "municipal_mean_grade": mean([a["grade"] for a in counted.values()]),
        "qualified": qualified,
        **comparison,
    }


def institution_report(
    repo, institution: str, teacher_id: int | None = None, days: int = USAGE_DAYS
) -> dict:
    """The report of `institution` (by spec 009's key): its tests and its students' use of the
    platform in the last `days` days — for a teacher (`teacher_id`), their groups and tests
    only; for an observer, every group of the institution."""
    groups = institution_groups(repo, institution, teacher_id)
    usage = repo.list_group_students_activity(list(groups), days=days)
    return {
        "institution": institution,
        "usage_days": days,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "tests": [
            _test_section(repo, template, institution, groups)
            for template in institution_templates(repo, groups, teacher_id)
        ],
        "usage": sorted(
            (
                {
                    "name": s.get("display_name") or f"Estudiante {s['user_id']}",
                    "grade": s.get("grade"),
                    "group": groups[s["group_id"]]["name"],
                    "answers": s["answers"],
                    "active_days": s.get("active_days", 0),
                    "last_activity": s["last_activity"],
                }
                for s in usage
            ),
            key=lambda u: (u["group"], u["name"].casefold()),
        ),
    }


# ── Files ──────────────────────────────────────────────────────────────────


def _pct(share: dict) -> str:
    return "—" if share["pct"] is None else f"{share['pct']:g} %"


def _num(value) -> str:
    return "—" if value is None else f"{value:g}" if isinstance(value, float) else str(value)


def report_xlsx(data: dict) -> bytes:
    import openpyxl
    from openpyxl.styles import Font

    book = openpyxl.Workbook()
    summary = book.active
    summary.title = "Resumen"
    summary.append([f"Informe · {data['institution']}"])
    summary["A1"].font = Font(bold=True, size=14)
    summary.append([f"Generado: {data['generated_at']}"])
    questions = book.create_sheet("Preguntas")
    questions.append(
        [
            "prueba",
            "pregunta",
            "tema",
            "pensamiento",
            "nivel",
            "acierto_institucion",
            "acierto_municipio",
        ]
    )
    for test in data["tests"]:
        summary.append([])
        summary.append([test["title"]])
        summary.cell(row=summary.max_row, column=1).font = Font(bold=True)
        summary.append(["Inscritos", test["assigned"], "Presentaron", test["presented"]])
        summary.append(
            [
                "Nota media",
                _num(test["mean_grade"]),
                "Nota media del municipio",
                _num(test["municipal_mean_grade"]),
            ]
        )
        if test["qualified"] is not None:
            summary.append(["Clasificados", test["qualified"]])
        summary.append(["Pensamiento", "Acierto institución", "Acierto municipio"])
        for row in test["by_pensamiento"]:
            summary.append([row["pensamiento"], _pct(row["institution"]), _pct(row["municipal"])])
        for q in test["by_question"]:
            questions.append(
                [
                    test["title"],
                    q["label"],
                    q["topic"],
                    q["pensamiento"],
                    q["level"],
                    q["institution"]["pct"],
                    q["municipal"]["pct"],
                ]
            )
    usage = book.create_sheet("Uso")
    usage.append(
        [
            "estudiante",
            "grado",
            "grupo",
            f"respuestas_{data['usage_days']}_dias",
            "dias_con_practica",
            "ultima_actividad",
        ]
    )
    for u in data["usage"]:
        usage.append(
            [u["name"], u["grade"], u["group"], u["answers"], u["active_days"], u["last_activity"]]
        )
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


_CSS = """
body { font-family: sans-serif; font-size: 9pt; }
h1 { font-size: 15pt; margin: 0 0 4pt 0; }
h2 { font-size: 12pt; margin: 14pt 0 3pt 0; }
h3 { font-size: 10pt; margin: 8pt 0 2pt 0; }
p { margin: 2pt 0; }
table { border-collapse: collapse; width: 100%; }
th { text-align: left; border-bottom: 1px solid #444; padding: 2pt 3pt; font-size: 8pt; }
td { border-bottom: 1px solid #bbb; padding: 2pt 3pt; }
.note { color: #555; }
"""


def _table(head: list[str], rows: list[list]) -> str:
    e = html.escape
    return (
        "<table><tr>"
        + "".join(f"<th>{e(h)}</th>" for h in head)
        + "</tr>"
        + "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in row) + "</tr>" for row in rows)
        + "</table>"
    )


def report_pdf(data: dict) -> bytes:
    e = html.escape
    parts = [
        f"<h1>Informe · {e(data['institution'])}</h1>",
        f"<p class='note'>Generado: {e(data['generated_at'])}. Cada resultado de la institución "
        "va junto al de todo el municipio, sin nombrar otras instituciones; las preguntas van por "
        "su número en la prueba, sin su enunciado.</p>",
    ]
    for test in data["tests"]:
        parts.append(f"<h2>{e(test['title'])}</h2>")
        line = (
            f"Inscritos: {test['assigned']} · Presentaron: {test['presented']} · Nota media: "
            f"{_num(test['mean_grade'])} (municipio: {_num(test['municipal_mean_grade'])})"
        )
        if test["qualified"] is not None:
            line += f" · Clasificados: {test['qualified']}"
        parts.append(f"<p>{e(line)}</p>")
        parts.append("<h3>Por pensamiento matemático</h3>")
        parts.append(
            _table(
                ["Pensamiento", "Acierto institución", "Acierto municipio"],
                [
                    [r["pensamiento"], _pct(r["institution"]), _pct(r["municipal"])]
                    for r in test["by_pensamiento"]
                ],
            )
        )
        parts.append("<h3>Por pregunta</h3>")
        parts.append(
            _table(
                ["Pregunta", "Tema", "Pensamiento", "Nivel", "Institución", "Municipio"],
                [
                    [
                        q["label"],
                        q["topic"],
                        q["pensamiento"],
                        q["level"] or "—",
                        _pct(q["institution"]),
                        _pct(q["municipal"]),
                    ]
                    for q in test["by_question"]
                ],
            )
        )
    parts.append(f"<h2>Uso de la plataforma (últimos {data['usage_days']} días)</h2>")
    parts.append(
        _table(
            ["Estudiante", "Grado", "Grupo", "Respuestas", "Días con práctica", "Última actividad"],
            [
                [
                    u["name"],
                    u["grade"] or "—",
                    u["group"],
                    u["answers"],
                    u["active_days"],
                    u["last_activity"] or "sin actividad",
                ]
                for u in data["usage"]
            ],
        )
    )
    return html_pdf("".join(parts), _CSS)


def report_file(data: dict, fmt: str) -> tuple[bytes, str]:
    if fmt == "pdf":
        return report_pdf(data), "application/pdf"
    return (
        report_xlsx(data),
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

"""
Spec 006 delivery OR (US20; FR-112 … FR-116): a template's co-organisers. The author makes
approved colleagues co-organisers of one or several templates; they grade its open answers and
read its results, classification, record and board, and never edit, assign or archive it. Both
engines.
"""

import pytest

from tests.integration.conftest import headers_for, make_teacher, sql
from tests.integration.test_spec006_cl_classification import PROCEDURE, Olympiad


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _colleague(repo, approved=True, observer=None) -> int:
    teacher = make_teacher(repo)
    sql(
        repo,
        "UPDATE users SET approved = ?, display_name = ?, observer_institution = ? WHERE id = ?",
        (1 if approved else 0, f"Docente {teacher}", observer, teacher),
    )
    return teacher


def _add(client, o, templates, teachers):
    return client.post(
        "/api/teacher/exam-templates/organizers",
        headers=o.teacher_headers,
        json={"template_ids": [t["id"] for t in templates], "teacher_ids": teachers},
    )


def test_spec006_or_the_author_adds_colleagues_to_several_templates(repo, client):
    """US20-AS1, FR-112, FR-113, FR-114: the colleagues are the approved, active teachers but
    oneself and the observers; the author adds one to two templates at once; both list them; the
    co-organiser lists those templates as an organiser with the author's name; a duplicate keeps
    them; nobody else adds, and neither oneself nor an observer can be added."""
    o = Olympiad(repo, client)
    phase, final = o.template(title="Fase 1"), o.template(title="Final")
    author = phase["teacher_id"]
    sql(repo, "UPDATE users SET display_name = 'Autora Olimpiada' WHERE id = ?", (author,))
    ana = _colleague(repo)
    pending, observer = _colleague(repo, approved=False), _colleague(repo, observer="I. E. X")

    listed = client.get("/api/teacher/colleagues", headers=o.teacher_headers).json()

    ids = {c["teacher_id"] for c in listed}
    assert ana in ids and author not in ids and pending not in ids and observer not in ids
    assert _add(client, o, [phase, final], [ana]).json() == {"added": 2}
    assert _add(client, o, [phase], [ana]).json() == {"added": 0}
    organisers = client.get(
        f"/api/teacher/exam-templates/{final['id']}/organizers", headers=headers_for(repo, ana)
    ).json()
    assert [(x["teacher_id"], x["name"]) for x in organisers] == [(ana, f"Docente {ana}")]
    mine = client.get("/api/teacher/exam-templates", headers=headers_for(repo, ana)).json()
    assert {(t["title"], t["role"], t["author_name"]) for t in mine} == {
        ("Fase 1", "organizer", "Autora Olimpiada"),
        ("Final", "organizer", "Autora Olimpiada"),
    }
    copy = client.post(
        f"/api/teacher/exam-templates/{final['id']}/duplicate", headers=o.teacher_headers
    ).json()
    copied = client.get(
        f"/api/teacher/exam-templates/{copy['id']}/organizers", headers=o.teacher_headers
    ).json()
    assert [x["teacher_id"] for x in copied] == [ana]
    assert _add(client, o, [phase], [author]).status_code == 422
    assert _add(client, o, [phase], [observer]).status_code == 422
    assert _add(client, o, [phase], [pending]).status_code == 422
    stranger = headers_for(repo, _colleague(repo))
    foreign = client.post(
        "/api/teacher/exam-templates/organizers",
        headers=stranger,
        json={"template_ids": [phase["id"]], "teacher_ids": [ana]},
    )
    assert foreign.status_code == 403


def test_spec006_or_a_coorganiser_grades_and_sees_but_never_edits(repo, client):
    """US20-AS2, US20-AS3, FR-115: a co-organiser grades a procedure — the change recorded with
    them — and reads the results, the classification, the record and the board; editing,
    assigning, duplicating and archiving stay the author's; a teacher who is not one sees
    nothing."""
    o = Olympiad(repo, client)
    final = o.template(title="Final · 8.°", open_questions=[PROCEDURE], open_weight=50)
    ana = o.student(o.andes, "Ana Torres")
    o.take(ana, final, right=2, photo=True)
    helper = _colleague(repo)
    assert _add(client, o, [final], [helper]).status_code == 200
    as_helper, stranger = headers_for(repo, helper), headers_for(repo, _colleague(repo))
    base = f"/api/teacher/exam-templates/{final['id']}"

    queue = client.get(f"{base}/open-answers", headers=as_helper)

    assert queue.status_code == 200
    (answer,) = [a for a in queue.json() if a["has_photo"]]
    assert (
        client.get(f"/api/teacher/open-answers/{answer['id']}/photo", headers=as_helper).status_code
        == 200
    )
    graded = client.put(
        f"/api/teacher/open-answers/{answer['id']}/grade",
        headers=as_helper,
        json={
            "grade": {"comprension": 3, "estrategia": 2, "ejecucion": 3, "justificacion": 2},
            "reason": "Revisado por la mesa.",
        },
    )
    assert graded.status_code == 200, graded.text
    changes = sql(
        repo, "SELECT changed_by FROM exam_open_grade_changes WHERE answer_id = ?", (answer["id"],)
    )
    assert [tuple(c) for c in changes] == [(helper,)]
    results = client.get(f"{base}/results", headers=as_helper)
    assert results.status_code == 200 and "Ana Torres" in results.text
    classification = client.get(f"{base}/classification", headers=as_helper)
    assert classification.status_code == 200
    assert (
        client.get(f"{base}/record", params={"format": "xlsx"}, headers=as_helper).status_code
        == 200
    )
    board = client.get(
        "/api/teacher/board/live", params={"templates": str(final["id"])}, headers=as_helper
    )
    assert board.status_code == 200

    assert client.patch(base, json={"title": "Otra"}, headers=as_helper).status_code == 403
    assert client.post(f"{base}/duplicate", headers=as_helper).status_code == 403
    assert client.get(f"{base}/assignments", headers=as_helper).status_code == 403
    assert (
        client.post(
            f"{base}/assignments",
            headers=as_helper,
            json={"group_ids": list(o.groups.values()), "starts_at": None, "ends_at": None},
        ).status_code
        == 403
    )
    assert client.delete(base, headers=as_helper).status_code == 403
    assert sql(repo, "SELECT title FROM exam_templates WHERE id = ?", (final["id"],)) == [
        ("Final · 8.°",)
    ]
    for path in ("/open-answers", "/results", "/classification", "/organizers"):
        assert client.get(base + path, headers=stranger).status_code == 403
    assert (
        client.get(f"/api/teacher/open-answers/{answer['id']}/photo", headers=stranger).status_code
        == 404
    )


def test_spec006_or_removing_a_coorganiser_and_leaving(repo, client):
    """FR-112, FR-116: the author removes a co-organiser, who then sees nothing of the template; a
    co-organiser may leave on their own; a co-organiser cannot remove another."""
    o = Olympiad(repo, client)
    final = o.template(title="Final")
    ana, beto = _colleague(repo), _colleague(repo)
    _add(client, o, [final], [ana, beto])
    base = f"/api/teacher/exam-templates/{final['id']}"

    assert (
        client.delete(f"{base}/organizers/{beto}", headers=headers_for(repo, ana)).status_code
        == 403
    )
    assert client.delete(f"{base}/organizers/{ana}", headers=o.teacher_headers).status_code == 204

    assert client.get(f"{base}/results", headers=headers_for(repo, ana)).status_code == 403
    assert client.get("/api/teacher/exam-templates", headers=headers_for(repo, ana)).json() == []
    assert (
        client.delete(f"{base}/organizers/{beto}", headers=headers_for(repo, beto)).status_code
        == 204
    )
    assert client.get(f"{base}/organizers", headers=o.teacher_headers).json() == []
    assert client.delete(f"{base}/organizers/{beto}", headers=o.teacher_headers).status_code == 404

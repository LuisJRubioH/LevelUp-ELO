"""
Spec 006 delivery TB (US19; FR-107 … FR-111): the board of the olympiad's final. Both engines.
"""

import uuid

import pytest

from tests.integration.conftest import headers_for, make_teacher, sql
from tests.integration.test_spec006_cl_classification import PROCEDURE, SHORT, Olympiad


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _live(client, o, *templates):
    response = client.get(
        "/api/teacher/board/live",
        params={"templates": ",".join(str(t["id"]) for t in templates)},
        headers=o.teacher_headers,
    )
    assert response.status_code == 200, response.text
    return response


def _awards(client, o, *templates, criterion="percentage"):
    return client.get(
        "/api/teacher/board/awards",
        params={"templates": ",".join(str(t["id"]) for t in templates), "criterion": criterion},
        headers=o.teacher_headers,
    )


def test_spec006_tb_the_live_board_by_code(repo, client):
    """US19-AS1, FR-107, FR-108: each institution with its finalists by code — one answering
    with the options saved so far, one who submitted, one not started — and the test's weights;
    no name nor username anywhere."""
    o = Olympiad(repo, client)
    ana, bruno = o.student(o.andes, "Ana Torres"), o.student(o.andes, "Bruno Díaz")
    eva = o.student(o.urab, "Eva Mena")
    final = o.template(title="Final · 8.°", open_questions=[SHORT], open_weight=60)
    o.take(bruno, final, right=2, short_text="5/2")
    exam = o.start(ana, final).json()
    first = exam["items"][0]["id"]
    saved = client.put(
        "/api/student/exam/saved-answer",
        headers=headers_for(repo, ana),
        json={
            "session_id": exam["session_id"],
            "item_id": first,
            "selected_option": repo.get_item_by_id(first)["correct_option"],
        },
    )
    assert saved.status_code == 204

    response = _live(client, o, final)

    body = response.json()
    (test,) = body["tests"]
    assert test["weights"] == {"multiple_choice": 40, "open": 60, "open_kinds": ["short"]}
    by_institution = {i["institution"]: i["finalists"] for i in body["institutions"]}
    assert set(by_institution) == {o.andes, o.urab}
    andes = sorted(
        (f["status"], f["right"], f["answered"], f["total"]) for f in by_institution[o.andes]
    )
    assert andes == [("answering", 1, 1, 2), ("submitted", 2, 2, 2)]
    assert [(f["status"], f["right"]) for f in by_institution[o.urab]] == [("not_started", 0)]
    codes = [f["code"] for found in by_institution.values() for f in found]
    assert len(set(codes)) == 3
    usernames = [
        r[0]
        for r in sql(repo, "SELECT username FROM users WHERE id IN (?, ?, ?)", (ana, bruno, eva))
    ]
    for hidden in ("Ana Torres", "Bruno Díaz", "Eva Mena", *usernames):
        assert hidden not in response.text


def test_spec006_tb_the_awards_wait_for_every_grade_then_reveal(repo, client):
    """US19-AS2, US19-AS3, FR-109, FR-111: with a procedure undecided the awards say how many
    grades are pending and name no one; once decided, the first three of the grade in order, and
    the main prize."""
    o = Olympiad(repo, client)
    ana, bruno = o.student(o.andes, "Ana Torres"), o.student(o.andes, "Bruno Díaz")
    eva, fabio = o.student(o.urab, "Eva Mena"), o.student(o.urab, "Fabio Ruiz")
    final = o.template(title="Final · 8.°", open_questions=[PROCEDURE], open_weight=50)
    o.take(ana, final, right=2, photo=True)
    o.take(bruno, final, right=1)
    o.take(eva, final, right=0)
    o.take(fabio, final, right=1)

    waiting = _awards(client, o, final)

    assert waiting.status_code == 200
    assert waiting.json() == {
        "ready": False,
        "pending": 1,
        "criterion": "percentage",
        "grades": [],
        "prize": [],
    }
    for answer in client.get(
        f"/api/teacher/exam-templates/{final['id']}/open-answers", headers=o.teacher_headers
    ).json():
        if answer["has_photo"]:
            client.put(
                f"/api/teacher/open-answers/{answer['id']}/grade",
                headers=o.teacher_headers,
                json={
                    "grade": {
                        "comprension": 3,
                        "estrategia": 3,
                        "ejecucion": 3,
                        "justificacion": 3,
                    },
                    "reason": "Revisado por la mesa.",
                },
            )

    body = _awards(client, o, final).json()

    assert body["ready"] is True
    (grade,) = body["grades"]
    assert grade["level"] == 8 and grade["title"] == "Final · 8.°"
    places = [(p["position"], p["name"], p["institution"]) for p in grade["podium"]]
    assert places[0] == (1, "Ana Torres", o.andes)
    # Equal grades; the hardest item each got right (their own order of items) may settle it.
    assert {p[1] for p in places[1:]} == {"Bruno Díaz", "Fabio Ruiz"}
    assert {p[0] for p in places[1:]} <= {2, 3}
    assert "Eva Mena" not in {p[1] for p in places}
    (prize,) = body["prize"]
    assert (prize["name"], prize["title"]) == ("Ana Torres", "Final · 8.°")


def test_spec006_tb_the_main_prize_by_the_standardized_criterion(repo, client):
    """FR-110: option B compares each finalist with their own grade's: the one farthest above
    their grade's mean wins, even with a lower percentage."""
    o = Olympiad(repo, client)
    easy = o.template(title="Final · fácil")
    hard = o.template(title="Final · difícil")
    for name, right in (("Ana", 2), ("Bruno", 2), ("Carla", 2), ("Diana", 1)):
        o.take(o.student(o.andes, f"{name} {uuid.uuid4().hex[:3]}"), easy, right=right)
    leader = o.student(o.urab, "Eva Líder")
    o.take(leader, hard, right=1)
    for name in ("Fabio", "Gina", "Hugo"):
        o.take(o.student(o.urab, f"{name} {uuid.uuid4().hex[:3]}"), hard, right=0)

    percentage = _awards(client, o, easy, hard).json()
    standardized = _awards(client, o, easy, hard, criterion="standardized").json()

    assert all(w["grade"] == 100 for w in percentage["prize"]) and len(percentage["prize"]) == 3
    assert [w["name"] for w in standardized["prize"]] == ["Eva Líder"]
    assert standardized["prize"][0]["score"] > 1.5


def test_spec006_tb_what_is_refused(repo, client):
    """FR-111: another teacher's test is refused; no test or more than twelve is 400; an unknown
    criterion is 400."""
    o = Olympiad(repo, client)
    final = o.template(title="Final")
    other = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (other,))

    foreign = client.get(
        "/api/teacher/board/live",
        params={"templates": str(final["id"])},
        headers=headers_for(repo, other),
    )
    assert foreign.status_code == 403
    assert (
        client.get(
            "/api/teacher/board/live", params={"templates": ""}, headers=o.teacher_headers
        ).status_code
        == 400
    )
    many = ",".join(str(n) for n in range(1, 14))
    assert (
        client.get(
            "/api/teacher/board/live", params={"templates": many}, headers=o.teacher_headers
        ).status_code
        == 400
    )
    assert _awards(client, o, final, criterion="votes").status_code == 400

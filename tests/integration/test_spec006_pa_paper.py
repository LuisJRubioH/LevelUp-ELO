"""
Spec 006 delivery PA (US21; FR-117 … FR-122): the final's sheets on paper, an extraordinary plan.
The author, or a co-organiser, prepares one sheet per finalist — a new attempt drawn as online, or
the running one continued — prints it with the finalist's code and lettered options, captures it
after the test, and corrects a typing mistake with a reason. While a sheet waits, the finalist
cannot take the test online and the classification stays provisional. Both engines.
"""

import pytest

from src.domain.exams.order import option_order
from tests.integration.conftest import headers_for, make_teacher, sql
from tests.integration.test_spec006_cl_classification import PROCEDURE, SHORT, Olympiad, _png


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _overview(client, o, template, headers=None):
    response = client.get(
        f"/api/teacher/exam-templates/{template['id']}/paper",
        headers=headers or o.teacher_headers,
    )
    assert response.status_code == 200, response.text
    return {f["user_id"]: f for f in response.json()["finalists"]}


def _prepare(client, o, template, students, headers=None):
    return client.post(
        f"/api/teacher/exam-templates/{template['id']}/paper/sheets",
        headers=headers or o.teacher_headers,
        json={"student_ids": students},
    )


def _sheet(client, o, session_id):
    response = client.get(f"/api/teacher/paper-sheets/{session_id}", headers=o.teacher_headers)
    assert response.status_code == 200, response.text
    return response.json()


def _marks(repo, sheet, right):
    """The options marked on the sheet: the first `right` items right, the rest wrong."""
    answers = []
    for k, item in enumerate(sheet["items"]):
        stored = repo.get_item_by_id(item["item_id"])
        wrong = next(x for x in stored["options"] if x != stored["correct_option"])
        answers.append(
            {
                "item_id": item["item_id"],
                "selected_option": stored["correct_option"] if k < right else wrong,
            }
        )
    return answers


def _photo(client, o, session_id, question_id):
    return client.post(
        f"/api/teacher/paper-sheets/{session_id}/photo",
        headers=o.teacher_headers,
        data={"question_id": str(question_id)},
        files={"file": ("hoja.png", _png(), "image/png")},
    )


def test_spec006_pa_one_sheet_per_finalist_blocks_the_test_online(repo, client):
    """US21-AS1, FR-117, FR-118, FR-119: a finalist with no attempt gets a new sheet, one with an
    attempt running gets it continued on paper with the same items, one who already took it is
    refused; preparing again gives the same sheet. The printed sheet carries the board code, the
    options in the session's order and never the correct one, and each procedure's code. While it
    waits the finalist cannot start, resume or submit online, the test leaves their list, the
    board shows them on paper and their block is provisional, noted in the record. A co-organiser
    prepares sheets too; any other teacher sees nothing."""
    o = Olympiad(repo, client)
    template = o.template(title="Final", quota=1, open_questions=[SHORT, PROCEDURE])
    ana, bruno, carla = (o.student(o.andes, n) for n in ("Ana", "Bruno", "Carla"))
    running = o.start(bruno, template).json()
    o.take(carla, template, right=2, short_text="5/2", photo=True)

    made = _prepare(client, o, template, [ana, bruno, carla])

    assert made.status_code == 200, made.text
    by_user = {s["user_id"]: s for s in made.json()["sheets"]}
    assert by_user[ana]["made"] == "new" and by_user[bruno]["made"] == "continued"
    assert by_user[bruno]["session_id"] == running["session_id"]
    assert [(r["user_id"], r["name"]) for r in made.json()["refused"]] == [(carla, "Carla")]
    again = _prepare(client, o, template, [ana]).json()["sheets"]
    assert again == [{"user_id": ana, "session_id": by_user[ana]["session_id"], "made": "existing"}]
    overview = _overview(client, o, template)
    assert (overview[ana]["state"], overview[bruno]["state"], overview[carla]["state"]) == (
        "sheet",
        "sheet",
        "done",
    )

    printed = client.get(
        f"/api/teacher/exam-templates/{template['id']}/paper/print",
        headers=o.teacher_headers,
        params={"sessions": f"{by_user[bruno]['session_id']},{by_user[ana]['session_id']}"},
    ).json()
    assert [s["name"] for s in printed["sheets"]] == ["Ana", "Bruno"]
    sheet = printed["sheets"][1]
    assert sheet["code"] == overview[bruno]["code"] and sheet["institution"] == o.andes
    assert [i["item_id"] for i in sheet["items"]] == [i["id"] for i in running["items"]]
    for item, online in zip(sheet["items"], running["items"]):
        assert item["options"] == online["options"]
        stored = repo.get_item_by_id(item["item_id"])
        assert item["options"] == option_order(stored["options"], sheet["session_id"], stored["id"])
    assert "correct_option" not in str(printed)
    assert [p["code"][:2] for p in sheet["procedures"]] == ["R-"]
    assert [q["statement"] for q in sheet["short_questions"]] == [SHORT["statement"]]

    student = headers_for(repo, bruno)
    start = o.start(bruno, template)
    assert start.status_code == 409 and "papel" in start.json()["detail"]
    saved = client.put(
        "/api/student/exam/saved-answer",
        headers=student,
        json={"session_id": running["session_id"], "item_id": running["items"][0]["id"],
              "selected_option": None},
    )  # fmt: skip
    assert saved.status_code == 409
    listed = client.get(
        "/api/student/exam/templates", headers=student, params={"course_id": o.course}
    ).json()
    assert template["id"] not in {t["id"] for t in listed}
    board = client.get(
        "/api/teacher/board/live",
        headers=o.teacher_headers,
        params={"templates": str(template["id"])},
    ).json()
    statuses = {f["status"] for i in board["institutions"] for f in i["finalists"]}
    assert "paper" in statuses
    block = o.block(template, o.andes)
    assert block["closed"] is False
    record = client.get(
        f"/api/teacher/exam-templates/{template['id']}/record",
        headers=o.teacher_headers,
        params={"format": "xlsx"},
    )
    assert record.status_code == 200

    ana_co = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (ana_co,))
    client.post(
        "/api/teacher/exam-templates/organizers",
        headers=o.teacher_headers,
        json={"template_ids": [template["id"]], "teacher_ids": [ana_co]},
    )
    assert _prepare(client, o, template, [ana], headers_for(repo, ana_co)).status_code == 200
    stranger = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (stranger,))
    assert _prepare(client, o, template, [ana], headers_for(repo, stranger)).status_code == 403
    assert (
        client.get(
            f"/api/teacher/paper-sheets/{by_user[ana]['session_id']}",
            headers=headers_for(repo, stranger),
        ).status_code
        == 403
    )


def test_spec006_pa_a_captured_sheet_is_an_attempt_marked_on_paper(repo, client):
    """US21-AS2, FR-120, FR-122: a sheet is captured only with each procedure's photo or its blank
    mark; then it is graded as any submission — the short answer with no AI, the procedure pending
    the queue — recorded marked «en papel» with who captured it, the block waits for the
    procedure's grade and the record notes it; a second capture is refused."""
    o = Olympiad(repo, client)
    template = o.template(title="Final", quota=1, open_questions=[SHORT, PROCEDURE], open_weight=50)
    ana = o.student(o.andes, "Ana")
    session_id = _prepare(client, o, template, [ana]).json()["sheets"][0]["session_id"]
    sheet = _sheet(client, o, session_id)
    short, procedure = sheet["short_questions"][0], sheet["procedures"][0]
    body = {
        "answers": _marks(repo, sheet, right=1),
        "open_answers": [{"question_id": short["id"], "text": "2,5"}],
    }
    url = f"/api/teacher/paper-sheets/{session_id}/capture"

    missing = client.post(url, headers=o.teacher_headers, json=body)

    assert missing.status_code == 422
    assert _photo(client, o, session_id, procedure["id"]).status_code == 200
    assert _sheet(client, o, session_id)["procedures"][0]["has_photo"] is True
    captured = client.post(url, headers=o.teacher_headers, json=body)
    assert captured.status_code == 200, captured.text
    assert captured.json() == {
        "correct_count": 1,
        "total_questions": 2,
        "score_pct": 50.0,
        "open_pending": 1,
    }
    assert client.post(url, headers=o.teacher_headers, json=body).status_code == 409
    overview = _overview(client, o, template)
    assert overview[ana]["state"] == "done"
    assert overview[ana]["sheets"][0]["captured"] is True
    assert [e["kind"] for e in overview[ana]["sheets"][0]["log"]] == ["capture"]
    row = next(r for r in o.block(template, o.andes)["rows"] if r["name"] == "Ana")
    assert row["paper"] is True and row["pending"] is True and row["grade"] is not None
    answers = client.get(
        f"/api/teacher/exam-templates/{template['id']}/open-answers", headers=o.teacher_headers
    ).json()
    assert procedure["code"] in {a["code"] for a in answers}
    short_row = sql(
        repo,
        "SELECT auto_correct FROM exam_open_answers WHERE session_id = ? AND question_id = ?",
        (session_id, short["id"]),
    )
    assert short_row[0][0] == 1


def test_spec006_pa_a_blank_procedure_and_a_correction_with_its_reason(repo, client):
    """US21-AS3, FR-120, FR-121, FR-122: a procedure left blank on paper is marked so and counts 0,
    which closes the block; a typing mistake is corrected with a reason — the grade follows, the
    correction is logged with who, why, before and after, and the record counts it; a correction
    that changes nothing, a short reason or one before the capture is refused."""
    o = Olympiad(repo, client)
    template = o.template(title="Final", quota=1, open_questions=[PROCEDURE])
    ana = o.student(o.andes, "Ana")
    session_id = _prepare(client, o, template, [ana]).json()["sheets"][0]["session_id"]
    sheet = _sheet(client, o, session_id)
    url = f"/api/teacher/paper-sheets/{session_id}/correction"
    early = client.post(
        url,
        headers=o.teacher_headers,
        json={"answers": _marks(repo, sheet, right=2), "reason": "Se digitó mal la 2"},
    )
    assert early.status_code == 409

    captured = client.post(
        f"/api/teacher/paper-sheets/{session_id}/capture",
        headers=o.teacher_headers,
        json={
            "answers": _marks(repo, sheet, right=1),
            "blank_procedures": [sheet["procedures"][0]["id"]],
        },
    )

    assert captured.status_code == 200, captured.text
    assert o.block(template, o.andes)["closed"] is True
    held = _sheet(client, o, session_id)
    assert held["captured"] is True and held["prefill_source"] == "capture"
    assert held["prefill"]["items"] == {a["item_id"]: a["selected_option"] for a in
                                        _marks(repo, sheet, right=1)}  # fmt: skip
    same = client.post(
        url,
        headers=o.teacher_headers,
        json={"answers": _marks(repo, sheet, right=1), "reason": "Revisión de la hoja"},
    )
    assert same.status_code == 422
    short_reason = client.post(
        url,
        headers=o.teacher_headers,
        json={"answers": _marks(repo, sheet, right=2), "reason": "x"},
    )
    assert short_reason.status_code == 422
    corrected = client.post(
        url,
        headers=o.teacher_headers,
        json={"answers": _marks(repo, sheet, right=2), "reason": "La 2 se digitó con otra letra"},
    )
    assert corrected.status_code == 200, corrected.text
    assert corrected.json()["correct_count"] == 2
    log = _overview(client, o, template)[ana]["sheets"][0]["log"]
    assert [(e["kind"], e["reason"]) for e in log] == [
        ("capture", None),
        ("correction", "La 2 se digitó con otra letra"),
    ]
    stored = sql(
        repo,
        "SELECT correct_count, paper FROM exam_sessions WHERE active_session_id = ?",
        (session_id,),
    )
    assert tuple(stored[0]) == (2, 1)
    row = next(r for r in o.block(template, o.andes)["rows"] if r["name"] == "Ana")
    assert row["paper_corrections"] == 1 and row["grade"] == 100.0
    from src.domain.exams.record import record

    classification = client.get(
        f"/api/teacher/exam-templates/{template['id']}/classification",
        headers=o.teacher_headers,
    ).json()
    notes = record(classification)["blocks"][0]["rows"][0][-1]
    assert "hoja en papel" in notes and "1 corrección de digitación" in notes


def test_spec006_pa_a_waiting_sheet_is_never_swept_nor_counted(repo, client):
    """FR-119: a sheet waiting for its capture is never graded by the sweep of attempts that ran
    out, nor counted as an attempt used — even were its stored deadline over."""
    from api.exam_submission import finish_ran_out_sessions

    o = Olympiad(repo, client)
    template = o.template(title="Final")
    ana = o.student(o.andes, "Ana")
    session_id = _prepare(client, o, template, [ana]).json()["sheets"][0]["session_id"]
    sql(
        repo,
        "UPDATE active_exam_sessions SET expires_at = ? WHERE id = ?",
        ("2020-01-01T00:00:00+00:00", session_id),
    )

    swept = finish_ran_out_sessions(repo, template_id=template["id"])

    assert swept == 0
    assert repo.count_template_attempts(ana, template["id"]) == 0
    assert repo.get_paper_sheet(session_id)["submitted"] is False
    assert _overview(client, o, template)[ana]["state"] == "sheet"

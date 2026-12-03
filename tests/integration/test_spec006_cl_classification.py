"""
Spec 006 delivery CL (US15, US16; FR-092 … FR-098): a phase's classification per institution and
grade, and the next phase for its classified students only. Both engines; the shared PostgreSQL
database keeps groups between tests, so each test names its own institutions.
"""

import io
import uuid

import pytest
from PIL import Image

from tests.integration.conftest import (
    enroll,
    headers_for,
    make_course,
    make_group,
    make_student,
    make_teacher,
    sql,
)

SHORT = {"kind": "short", "statement": "¿Cuánto es 10 ÷ 4?", "accepted_answers": ["5/2"]}
PROCEDURE = {
    "kind": "procedure",
    "statement": "Demuestra que 2a + 2b es par.",
    "reference_solution": "x",
}


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "white").save(buffer, format="PNG")
    return buffer.getvalue()


class Olympiad:
    """A teacher, a course with two items, and groups of grade 8 at two institutions."""

    def __init__(self, repo, client):
        self.repo, self.client = repo, client
        tag = uuid.uuid4().hex[:6]
        self.andes, self.urab = f"I. E. Los Andes {tag}", f"I. E. Urabá {tag}"
        self.course, items = make_course(repo, ["cl_a", "cl_b"])
        self.items = [ids[0] for ids in items.values()]
        teacher = make_teacher(repo)
        sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
        self.teacher_headers = headers_for(repo, teacher)
        self.groups = {}
        for institution in (self.andes, self.urab):
            group = make_group(repo, teacher, self.course)
            sql(
                repo,
                "UPDATE groups SET institution = ?, grade = 8 WHERE id = ?",
                (institution, group),
            )
            self.groups[institution] = group

    def student(self, institution, name):
        student = make_student(repo=self.repo)
        sql(
            self.repo,
            "UPDATE users SET group_id = ?, display_name = ? WHERE id = ?",
            (self.groups[institution], name, student),
        )
        enroll(self.repo, student, self.course, self.groups[institution])
        return student

    def template(self, title="Fase 1", **rules):
        created = self.client.post(
            "/api/teacher/exam-templates",
            headers=self.teacher_headers,
            json={
                "course_id": self.course,
                "title": title,
                "time_limit_min": 30,
                "item_ids": self.items,
                **rules,
            },
        )
        assert created.status_code == 201, created.text
        template = created.json()
        self.client.post(
            f"/api/teacher/exam-templates/{template['id']}/assignments",
            headers=self.teacher_headers,
            json={"group_ids": list(self.groups.values()), "starts_at": None, "ends_at": None},
        )
        return template

    def start(self, student, template):
        return self.client.post(
            "/api/student/exam/start",
            headers=headers_for(self.repo, student),
            json={"course_id": self.course, "template_id": template["id"]},
        )

    def take(self, student, template, right: int, short_text=None, photo=False):
        """Answers `right` of the two items correctly (in the session's order)."""
        exam = self.start(student, template).json()
        headers = headers_for(self.repo, student)
        answers = []
        for k, item in enumerate(exam["items"]):
            stored = self.repo.get_item_by_id(item["id"])
            wrong = next(o for o in stored["options"] if o != stored["correct_option"])
            answers.append(
                {
                    "item_id": item["id"],
                    "selected_option": stored["correct_option"] if k < right else wrong,
                }
            )
        open_answers = []
        for q in exam["open_questions"]:
            if q["kind"] == "short" and short_text is not None:
                open_answers.append({"question_id": q["id"], "text": short_text})
            if q["kind"] == "procedure" and photo:
                sent = self.client.post(
                    "/api/student/exam/open-photo",
                    headers=headers,
                    data={"session_id": exam["session_id"], "question_id": str(q["id"])},
                    files={"file": ("hoja.png", _png(), "image/png")},
                )
                assert sent.status_code == 200, sent.text
        submitted = self.client.post(
            "/api/student/exam/submit",
            headers=headers,
            json={
                "session_id": exam["session_id"],
                "answers": answers,
                "open_answers": open_answers,
            },
        )
        assert submitted.status_code == 200, submitted.text

    def classification(self, template):
        response = self.client.get(
            f"/api/teacher/exam-templates/{template['id']}/classification",
            headers=self.teacher_headers,
        )
        assert response.status_code == 200, response.text
        return response.json()

    def block(self, template, institution):
        return next(
            b for b in self.classification(template)["blocks"] if b["institution"] == institution
        )


def _status(block):
    return {r["name"]: r["status"] for r in block["rows"]}


def test_spec006_cl_each_institution_and_grade_classifies_its_best(repo, client):
    """US15-AS1, FR-092, FR-093: each institution's grade 8 is its own competition; a tie at the
    last place lets every tied student in; who did not take it is listed and does not qualify."""
    o = Olympiad(repo, client)
    ana, bruno, carla = (o.student(o.andes, n) for n in ("Ana", "Bruno", "Carla"))
    o.student(o.andes, "Diego")
    eva = o.student(o.urab, "Eva")
    template = o.template(quota=1)
    o.take(ana, template, right=2)
    o.take(bruno, template, right=1)
    o.take(carla, template, right=1)
    o.take(eva, template, right=0)

    andes = o.block(template, o.andes)
    assert (andes["level"], andes["closed"]) == (8, True)
    assert _status(andes) == {
        "Ana": "qualifies",
        "Bruno": "out",
        "Carla": "out",
        "Diego": "absent",
    }
    assert _status(o.block(template, o.urab)) == {"Eva": "qualifies"}

    widened = client.patch(
        f"/api/teacher/exam-templates/{template['id']}",
        headers=o.teacher_headers,
        json={"quota": 2},
    )
    assert widened.status_code == 200, widened.text
    assert _status(o.block(template, o.andes))["Carla"] == "qualifies"


def test_spec006_cl_break_settles_a_tie_by_the_open_questions(repo, client):
    """US15-AS2, FR-094: equal grades, settled by the open questions' score."""
    o = Olympiad(repo, client)
    ana, bruno = o.student(o.andes, "Ana"), o.student(o.andes, "Bruno")
    template = o.template(quota=1, tie_rule="break", open_questions=[SHORT])
    o.take(ana, template, right=1, short_text="3")
    o.take(bruno, template, right=1, short_text="5/2")

    andes = o.block(template, o.andes)

    assert [r["name"] for r in andes["rows"]] == ["Bruno", "Ana"]
    assert andes["rows"][0]["grade"] == andes["rows"][1]["grade"]
    assert _status(andes) == {"Bruno": "qualifies", "Ana": "out"}


def test_spec006_cl_a_pending_procedure_keeps_the_block_provisional(repo, client):
    """US15-AS3, FR-095: until the teacher decides the procedure the block is provisional."""
    o = Olympiad(repo, client)
    ana = o.student(o.andes, "Ana")
    template = o.template(quota=1, open_questions=[PROCEDURE], open_weight=50)
    o.take(ana, template, right=2, photo=True)

    assert o.block(template, o.andes)["closed"] is False
    (answer,) = client.get(
        f"/api/teacher/exam-templates/{template['id']}/open-answers", headers=o.teacher_headers
    ).json()
    graded = client.put(
        f"/api/teacher/open-answers/{answer['id']}/grade",
        headers=o.teacher_headers,
        json={
            "grade": {"comprension": 3, "estrategia": 3, "ejecucion": 2, "justificacion": 2},
            "reason": "Revisado por la mesa.",
        },
    )
    assert graded.status_code == 200, graded.text
    assert o.block(template, o.andes)["closed"] is True


def test_spec006_cl_practice_tests_and_the_observer(repo, client):
    """FR-097: a practice test classifies no one; an observer sees its institution's blocks only."""
    o = Olympiad(repo, client)
    ana, eva = o.student(o.andes, "Ana"), o.student(o.urab, "Eva")
    practice = o.template(title="Simulacro", quota=1, practice=True, max_attempts=0)
    o.take(ana, practice, right=2)
    assert o.classification(practice)["blocks"] == []

    template = o.template(quota=1)
    o.take(ana, template, right=2)
    o.take(eva, template, right=2)
    admin = make_teacher(repo)
    sql(repo, "UPDATE users SET role = 'admin', approved = 1 WHERE id = ?", (admin,))
    observer = client.post(
        "/api/admin/observers",
        headers=headers_for(repo, admin),
        json={"username": f"obs_{uuid.uuid4().hex[:8]}", "institution": o.andes},
    ).json()
    sql(repo, "UPDATE users SET must_change_password = 0 WHERE id = ?", (observer["user_id"],))

    summary = client.get(
        "/api/observer/summary", headers=headers_for(repo, observer["user_id"])
    ).json()

    test = next(t for t in summary["tests"] if t["template_id"] == template["id"])
    assert [b["institution"] for b in test["classification"]] == [o.andes]
    assert test["classification"][0]["rows"][0]["name"] == "Ana"
    simulacro = next(t for t in summary["tests"] if t["template_id"] == practice["id"])
    assert simulacro["classification"] == []


def test_spec006_cl_the_next_phase_is_for_the_classified(repo, client):
    """US16-AS1, US16-AS2, FR-098: phase 2 names phase 1 — its qualifier sees and starts it, the
    others neither see it nor start it; while phase 1's block is provisional, no one does."""
    o = Olympiad(repo, client)
    ana, bruno = o.student(o.andes, "Ana"), o.student(o.andes, "Bruno")
    phase1 = o.template(quota=1, open_questions=[PROCEDURE], open_weight=50)
    o.take(ana, phase1, right=2, photo=True)
    o.take(bruno, phase1, right=0)
    phase2 = o.template(title="Fase 2", quota=1, previous_template_id=phase1["id"])

    def listed(student):
        return [
            t["id"]
            for t in client.get(
                f"/api/student/exam/templates?course_id={o.course}",
                headers=headers_for(repo, student),
            ).json()
        ]

    assert phase2["id"] not in listed(ana)  # phase 1 still provisional
    assert o.start(ana, phase2).status_code == 403
    for answer in client.get(
        f"/api/teacher/exam-templates/{phase1['id']}/open-answers", headers=o.teacher_headers
    ).json():
        client.put(
            f"/api/teacher/open-answers/{answer['id']}/grade",
            headers=o.teacher_headers,
            json={
                "grade": {"comprension": 3, "estrategia": 3, "ejecucion": 3, "justificacion": 3},
                "reason": "Revisado por la mesa.",
            },
        )

    assert phase2["id"] in listed(ana)
    assert o.start(ana, phase2).status_code == 200
    assert phase2["id"] not in listed(bruno)
    refused = o.start(bruno, phase2)
    assert refused.status_code == 403 and "fase anterior" in refused.json()["detail"]


def test_spec006_cl_the_rules_of_the_classification(repo, client):
    """FR-096: quota, tie rule and previous phase are template rules; they change after the
    start; the previous phase is another of the teacher's templates, without a cycle."""
    o = Olympiad(repo, client)
    ana = o.student(o.andes, "Ana")
    phase1 = o.template(quota=3)
    phase2 = o.template(title="Fase 2", tie_rule="break", previous_template_id=phase1["id"])
    assert (phase2["tie_rule"], phase2["previous_template_id"]) == ("break", phase1["id"])
    o.take(ana, phase1, right=1)
    path = f"/api/teacher/exam-templates/{phase1['id']}"

    assert client.patch(path, headers=o.teacher_headers, json={"quota": 2}).status_code == 200
    cycle = client.patch(
        path, headers=o.teacher_headers, json={"previous_template_id": phase2["id"]}
    )
    assert cycle.status_code == 422
    assert (
        client.patch(path, headers=o.teacher_headers, json={"previous_template_id": phase1["id"]})
    ).status_code == 422
    other = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (other,))
    foreign = client.post(
        "/api/teacher/exam-templates",
        headers=headers_for(repo, other),
        json={
            "course_id": o.course,
            "title": "Ajena",
            "item_ids": o.items,
            "previous_template_id": phase1["id"],
        },
    )
    assert foreign.status_code == 422
    cleared = client.patch(
        f"/api/teacher/exam-templates/{phase2['id']}",
        headers=o.teacher_headers,
        json={"previous_template_id": None},
    )
    assert cleared.json()["previous_template_id"] is None
    copy = client.post(
        f"/api/teacher/exam-templates/{phase1['id']}/duplicate", headers=o.teacher_headers
    ).json()
    assert copy["quota"] == 2

"""
Spec 008 deliveries MB, MC and MD (US33; FR-170 … FR-177): a teacher writes their own questions, one by one,
and draws their exams from them. Both engines; the shared PostgreSQL database keeps its rows
between tests, so every test makes its own teachers and courses.
"""

import io
import json

import pytest
from PIL import Image

from tests.integration.conftest import (
    enroll,
    headers_for,
    is_postgres,
    make_course,
    make_group,
    make_student,
    make_teacher,
    sql,
)

URL = "/api/teacher/my-items"


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _teacher(repo, course_id=None) -> dict:
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1, active = 1 WHERE id = ?", (teacher,))
    group = make_group(repo, teacher, course_id) if course_id else None
    return {"id": teacher, "headers": headers_for(repo, teacher), "group": group}


def _question(course_id, **over) -> dict:
    return {
        "course_id": course_id,
        "topic": "Razones",
        "content": r"Si $\cos\theta = \frac{3}{5}$, ¿cuánto vale $\sin\theta$?",
        "options": [r"$\frac{4}{5}$", r"$\frac{3}{4}$", r"$\frac{5}{3}$"],
        "correct_index": 0,
        "difficulty": 1200,
        **over,
    }


def _image(color=(0, 0, 0, 0), size=(2000, 1000), kind="PNG") -> bytes:
    out = io.BytesIO()
    Image.new("RGBA", size, color).save(out, kind)
    return out.getvalue()


def _send(client, teacher, question, image=None, item_id=None, option_images=()):
    files = [("question", (None, json.dumps(question)))]
    if image is not None:
        files.append(("image", ("figura.png", image, "image/png")))
    files += [("option_images", ("opcion.png", option, "image/png")) for option in option_images]
    call, url = (client.put, f"{URL}/{item_id}") if item_id else (client.post, URL)
    return call(url, headers=teacher["headers"], files=files)


def _template(client, teacher, course_id, item_ids):
    return client.post(
        "/api/teacher/exam-templates",
        headers=teacher["headers"],
        json={
            "course_id": course_id,
            "title": "Quiz 1",
            "time_limit_min": 20,
            "item_ids": item_ids,
        },
    )


def _student_of(repo, teacher, course_id) -> dict:
    student = make_student(repo)
    enroll(repo, student, course_id, teacher["group"])
    return headers_for(repo, student)


def _assign(client, teacher, template_id):
    answer = client.post(
        f"/api/teacher/exam-templates/{template_id}/assignments",
        headers=teacher["headers"],
        json={"group_ids": [teacher["group"]], "starts_at": None, "ends_at": None},
    )
    assert answer.status_code in (200, 201), answer.text


def test_spec008_mb_the_bank_is_its_teachers_alone(repo, client):
    """US33-AS1, FR-170: a teacher's question is in their bank, under a course of their groups,
    with that course's topics to choose from; no other teacher reads, changes or deletes it, nor
    finds it in the catalogue, and practice never serves it."""
    course, _ = make_course(repo, ["Razones", "Identidades"])
    owner, other = _teacher(repo, course), _teacher(repo, course)

    empty = client.get(URL, headers=owner["headers"]).json()
    assert empty["items"] == []
    assert [(c["id"], c["topics"]) for c in empty["courses"]] == [
        (course, ["Identidades", "Razones"])
    ]

    made = _send(client, owner, _question(course))
    assert made.status_code == 201, made.text
    item = made.json()
    assert (item["draft"], item["missing"], item["exams"], item["used"]) == (False, [], [], False)
    assert client.get(URL, headers=owner["headers"]).json()["items"] == [item]

    assert client.get(URL, headers=other["headers"]).json()["items"] == []
    assert _send(client, other, _question(course), item_id=item["id"]).status_code == 404
    assert client.delete(f"{URL}/{item['id']}", headers=other["headers"]).status_code == 404

    def catalogue(teacher):
        rows = client.get(
            "/api/teacher/items", params={"course_id": course}, headers=teacher["headers"]
        ).json()
        return {r["id"]: r["own"] for r in rows}

    assert catalogue(owner)[item["id"]] is True
    assert sum(catalogue(owner).values()) == 1
    assert item["id"] not in catalogue(other)
    assert item["id"] not in {i["id"] for i in repo.get_items_from_db(course_id=course)}
    reserved = repo.get_items_from_db(course_id=course, include_reserved=True)
    assert item["id"] not in {i["id"] for i in reserved}
    assert _template(client, other, course, [item["id"]]).status_code == 400

    student = make_student(repo)
    assert client.get(URL, headers=headers_for(repo, student)).status_code == 403


def test_spec008_mb_only_the_courses_of_their_groups(repo, client):
    """FR-170: a teacher writes for the courses of their groups, with that course's topics."""
    course, _ = make_course(repo, ["Razones"])
    foreign, _ = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)

    assert _send(client, teacher, _question(foreign)).status_code == 422
    assert _send(client, teacher, _question(course, topic="Inventado")).status_code == 422
    assert _send(client, teacher, _question(course, content="", options=[])).status_code == 422
    broken = client.post(URL, headers=teacher["headers"], files={"question": (None, "{")})
    assert broken.status_code == 422


def test_spec008_mb_a_draft_waits_out_of_the_exams(repo, client):
    """US33-AS2, FR-171: an incomplete question is kept as a draft that says what it lacks; no
    exam may carry it until it is complete."""
    course, _ = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)

    draft = _send(client, teacher, _question(course, correct_index=None)).json()
    assert draft["draft"] and draft["missing"] == ["falta marcar la respuesta correcta"]
    assert _template(client, teacher, course, [draft["id"]]).status_code == 400

    # What only the browser can tell: a formula it could not draw.
    undrawn = _send(client, teacher, _question(course, undrawn=True), item_id=draft["id"]).json()
    assert undrawn["draft"]
    assert undrawn["missing"] == ["hay una fórmula que no se puede dibujar"]

    whole = _send(client, teacher, _question(course), item_id=draft["id"])
    assert whole.status_code == 200, whole.text
    assert not whole.json()["draft"]
    assert _template(client, teacher, course, [draft["id"]]).status_code == 201


def test_spec008_mb_the_image_travels_with_the_question(repo, client):
    """US33-AS3, FR-173: the image is stored as WebP on white with the question, keeps its
    description and size, stays when the text changes, and goes when it is replaced or removed."""
    course, _ = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)
    described = _question(course, image_alt="Triángulo de catetos 3 y 4", image_size="wide")

    made = _send(client, teacher, described, _image()).json()
    assert made["image_url"].startswith("api/item-images/")
    assert (made["image_alt"], made["image_size"]) == ("Triángulo de catetos 3 y 4", "wide")
    served = client.get("/" + made["image_url"])
    assert served.headers["content-type"] == "image/webp"
    with Image.open(io.BytesIO(served.content)) as picture:
        assert picture.size == (1600, 800)
        assert picture.convert("RGB").getpixel((5, 5)) == (255, 255, 255)

    kept = {**described, "content": "Otro enunciado", "image_url": made["image_url"]}
    assert _send(client, teacher, kept, item_id=made["id"]).json()["image_url"] == made["image_url"]
    copy = _send(client, teacher, kept).json()
    assert copy["id"] != made["id"] and copy["image_url"] == made["image_url"]

    # Two questions show it: it goes with the last one.
    gone = _send(client, teacher, described, item_id=made["id"]).json()
    assert (gone["image_url"], gone["image_alt"]) == (None, None)
    assert client.get("/" + made["image_url"]).status_code == 200
    replaced = _send(client, teacher, described, _image((9, 9, 9, 255)), item_id=copy["id"]).json()
    assert replaced["image_url"] != made["image_url"]
    assert client.get("/" + made["image_url"]).status_code == 404

    foreign = {**described, "image_url": replaced["image_url"]}
    other = _teacher(repo, course)
    assert _send(client, other, foreign).status_code == 422
    assert _send(client, teacher, described, b"not a picture").status_code == 422


def test_spec008_mb_an_exam_of_the_bank_and_their_own(repo, client):
    """US33-AS4, FR-172, FR-174: an exam mixes Oulad's questions with the teacher's; a student
    takes it and is graded, the image with its size and description; once met, the question is
    locked, and a copy may be changed."""
    course, bank = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)
    own = _send(
        client,
        teacher,
        _question(course, image_alt="Triángulo", image_size="small"),
        _image((1, 2, 3, 255)),
    ).json()

    template = _template(client, teacher, course, [bank["Razones"][0], own["id"]])
    assert template.status_code == 201, template.text
    template_id = template.json()["id"]
    listed = client.get(URL, headers=teacher["headers"]).json()["items"][0]
    assert (listed["exams"], listed["used"]) == (["Quiz 1"], False)

    # In an exam nobody has started: it may change, but not end incomplete, nor leave the bank.
    changed = _question(course, content="Enunciado nuevo", image_url=own["image_url"])
    changed.update(image_alt="Triángulo", image_size="small")
    assert _send(client, teacher, changed, item_id=own["id"]).status_code == 200
    incomplete = _send(client, teacher, {**changed, "correct_index": None}, item_id=own["id"])
    assert incomplete.status_code == 409 and "Quiz 1" in incomplete.json()["detail"]
    assert client.delete(f"{URL}/{own['id']}", headers=teacher["headers"]).status_code == 409

    _assign(client, teacher, template_id)
    student = _student_of(repo, teacher, course)
    started = client.post(
        "/api/student/exam/start",
        headers=student,
        json={"course_id": course, "template_id": template_id},
    )
    assert started.status_code == 200, started.text
    exam = started.json()
    shown = next(i for i in exam["items"] if i["id"] == own["id"])
    assert (shown["content"], shown["image_url"], shown["image_alt"], shown["image_size"]) == (
        "Enunciado nuevo",
        own["image_url"],
        "Triángulo",
        "small",
    )
    assert "correct_option" not in shown and "correct_index" not in shown
    chosen = {own["id"]: own["options"][0], bank["Razones"][0]: "B"}
    answers = [{"item_id": i["id"], "selected_option": chosen[i["id"]]} for i in exam["items"]]
    result = client.post(
        "/api/student/exam/submit",
        headers=student,
        json={"session_id": exam["session_id"], "course_id": course, "answers": answers},
    )
    assert result.status_code == 200, result.text
    assert (result.json()["correct_count"], result.json()["total_questions"]) == (1, 2)

    assert client.get(URL, headers=teacher["headers"]).json()["items"][0]["used"] is True
    locked = _send(client, teacher, changed, item_id=own["id"])
    assert locked.status_code == 409 and "copia" in locked.json()["detail"]
    assert _send(client, teacher, changed).status_code == 201


def test_spec008_mb_a_question_leaves_the_bank(repo, client):
    """FR-174: a question no exam carries leaves the bank and the catalogue; the repair that
    retires what no bank file carries never touches a teacher's own."""
    course, _ = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)
    kept, dropped = (_send(client, teacher, _question(course)).json() for _ in range(2))

    assert client.delete(f"{URL}/{dropped['id']}", headers=teacher["headers"]).status_code == 204
    left = client.get(URL, headers=teacher["headers"]).json()["items"]
    assert [i["id"] for i in left] == [kept["id"]]
    assert _template(client, teacher, course, [dropped["id"]]).status_code == 400

    if not is_postgres(repo):  # the shared database holds other tests' orphans
        repo.retire_orphan_items(apply=True)
        left = client.get(URL, headers=teacher["headers"]).json()["items"]
        assert [i["id"] for i in left] == [kept["id"]]


def test_spec008_mc_the_options_are_images(repo, client):
    """US33-AS5, FR-176: an option may be an image, stored as the statement's; it goes when no
    question shows it, and only an image of the teacher's own bank may be named by its address."""
    course, _ = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)
    graphs = [_image((shade, 0, 0, 255), (60, 40)) for shade in (10, 90, 200)]
    drawn = ["![Una recta](nueva:0)", "![](nueva:1)", "Ninguna"]

    made = _send(client, teacher, _question(course, options=drawn), option_images=graphs[:2])
    assert made.status_code == 201, made.text
    item = made.json()
    assert (item["draft"], item["options"][2]) == (False, "Ninguna")
    line, curve = item["options"][:2]
    assert line.startswith("![Una recta](api/item-images/") and curve.startswith("![](api/item-")

    def served(option):
        return client.get("/" + option[option.index("(") + 1 : -1])

    assert served(line).headers["content-type"] == "image/webp"

    # One replaced, one kept by its address: the image nobody shows any more is dropped.
    again = _send(
        client,
        teacher,
        _question(course, options=["![](nueva:0)", curve]),
        item_id=item["id"],
        option_images=graphs[2:],
    )
    assert again.status_code == 200, again.text
    assert again.json()["options"][1] == curve
    assert (served(line).status_code, served(curve).status_code) == (404, 200)

    twice = _question(course, options=["![Una](nueva:0)", "![Otra](nueva:1)"])
    same = _send(client, teacher, twice, option_images=[graphs[0], graphs[0]]).json()
    assert same["missing"] == ["hay dos opciones iguales"]

    absent = _question(course, options=["![](nueva:1)", "2"])
    assert _send(client, teacher, absent, option_images=graphs[:1]).status_code == 422
    broken = _question(course, options=["![](nueva:0)", "2"])
    assert _send(client, teacher, broken, option_images=[b"not a picture"]).status_code == 422
    other = _teacher(repo, course)
    assert _send(client, other, _question(course, options=[curve, "2"])).status_code == 422


def test_spec008_mc_an_exam_with_images_in_the_options(repo, client):
    """US33-AS5, FR-176: the student is served the option's image and its answer is saved, graded
    and reported as any other."""
    course, _ = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)
    own = _send(
        client,
        teacher,
        _question(course, options=["![Una recta](nueva:0)", "![Una curva](nueva:1)"]),
        option_images=[_image((s, 7, 7, 255), (60, 40)) for s in (20, 120)],
    ).json()
    template_id = _template(client, teacher, course, [own["id"]]).json()["id"]
    _assign(client, teacher, template_id)
    student = _student_of(repo, teacher, course)
    exam = client.post(
        "/api/student/exam/start",
        headers=student,
        json={"course_id": course, "template_id": template_id},
    ).json()
    assert sorted(exam["items"][0]["options"]) == sorted(own["options"])

    answer = {"item_id": own["id"], "selected_option": own["options"][0]}
    saved = client.put(
        "/api/student/exam/saved-answer",
        headers=student,
        json={"session_id": exam["session_id"], **answer},
    )
    assert saved.status_code in (200, 204), saved.text
    result = client.post(
        "/api/student/exam/submit",
        headers=student,
        json={"session_id": exam["session_id"], "course_id": course, "answers": [answer]},
    )
    assert result.status_code == 200, result.text
    assert result.json()["correct_count"] == 1


def test_spec008_md_a_met_question_is_deleted(repo, client):
    """US33-AS6, FR-177: a question students have met leaves the bank while its exam goes on: the
    exam still serves it and keeps its results, no other exam takes it, and a copy goes without
    it."""
    course, bank = make_course(repo, ["Razones"])
    teacher = _teacher(repo, course)
    own = _send(client, teacher, _question(course)).json()
    mixed = [bank["Razones"][0], own["id"]]
    template_id = _template(client, teacher, course, mixed).json()["id"]
    alone_id = _template(client, teacher, course, [own["id"]]).json()["id"]
    _assign(client, teacher, template_id)
    _assign(client, teacher, alone_id)

    def start(student, template):
        return client.post(
            "/api/student/exam/start",
            headers=student,
            json={"course_id": course, "template_id": template},
        )

    first = _student_of(repo, teacher, course)
    exam = start(first, template_id).json()

    # An exam nobody has started still holds it, and the bank says which.
    listed = client.get(URL, headers=teacher["headers"]).json()["items"][0]
    assert (listed["used"], listed["held_by"]) == (True, ["Quiz 1"])
    item_url = f"{URL}/{own['id']}"
    assert client.delete(item_url, headers=teacher["headers"]).status_code == 409
    assert start(_student_of(repo, teacher, course), alone_id).status_code == 200
    assert client.delete(item_url, headers=teacher["headers"]).status_code == 204

    assert client.get(URL, headers=teacher["headers"]).json()["items"] == []
    assert _template(client, teacher, course, [own["id"]]).status_code == 400
    catalogue = client.get(
        "/api/teacher/items", params={"course_id": course}, headers=teacher["headers"]
    )
    assert own["id"] not in {i["id"] for i in catalogue.json()}

    # Who was answering finishes, and who had not started still gets it.
    chosen = {own["id"]: own["options"][0], mixed[0]: "B"}
    answers = [{"item_id": i["id"], "selected_option": chosen[i["id"]]} for i in exam["items"]]
    result = client.post(
        "/api/student/exam/submit",
        headers=first,
        json={"session_id": exam["session_id"], "course_id": course, "answers": answers},
    )
    assert (result.json()["correct_count"], result.json()["total_questions"]) == (1, 2)
    later = start(_student_of(repo, teacher, course), template_id)
    assert later.status_code == 200, later.text
    assert {i["id"] for i in later.json()["items"]} == set(mixed)

    template_url = f"/api/teacher/exam-templates/{template_id}"
    results = client.get(f"{template_url}/results", headers=teacher["headers"])
    assert results.status_code == 200, results.text
    assert own["content"] in {q["content"] for q in results.json()["questions"]}
    renamed = client.patch(
        template_url, headers=teacher["headers"], json={"title": "Quiz", "item_ids": mixed}
    )
    assert renamed.status_code == 200, renamed.text

    copy = client.post(f"{template_url}/duplicate", headers=teacher["headers"])
    assert copy.status_code == 201 and copy.json()["item_ids"] == [mixed[0]]
    empty = client.post(
        f"/api/teacher/exam-templates/{alone_id}/duplicate", headers=teacher["headers"]
    )
    assert empty.status_code == 409

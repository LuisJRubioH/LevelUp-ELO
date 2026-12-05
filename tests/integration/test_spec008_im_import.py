"""
Spec 008 delivery IM (US8; FR-050 … FR-055): the admin imports the olympiad's unseen questions from
a JSON file with their images. Both engines; the shared PostgreSQL database keeps items between
tests, so every statement carries its own marker (an id comes from grade, statement and options).
"""

import io
import json
import uuid

import pytest
from PIL import Image

from tests.integration.conftest import headers_for, is_postgres, make_student, make_teacher, sql


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _admin(repo) -> dict:
    admin = make_teacher(repo)
    sql(repo, "UPDATE users SET role = 'admin', approved = 1, active = 1 WHERE id = ?", (admin,))
    return {"id": admin, "headers": headers_for(repo, admin)}


def _question(marker: str, **over) -> dict:
    return {
        "grade": 8,
        "topic": "Ecuaciones lineales",
        "content": f"Si $2x + 3 = 11$ ({marker}), ¿cuánto vale $x$?",
        "options": ["3", "4", "5", "7"],
        "correct_option": "4",
        "difficulty": 1250,
        **over,
    }


def _png(color=(200, 30, 30), size=(2400, 1200)) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", size, color).save(out, "PNG")
    return out.getvalue()


def _send(client, headers, questions, images=(), apply=False, raw=None):
    files = [
        ("file", ("preguntas.json", raw or json.dumps(questions).encode(), "application/json"))
    ]
    files += [("images", (name, data, "image/png")) for name, data in images]
    return client.post(
        "/api/admin/items/import",
        headers=headers,
        files=files,
        data={"apply": "true" if apply else "false"},
    )


def test_spec008_im_review_then_import_reserved(repo, client):
    """US8-AS1, FR-050, FR-052, FR-053, FR-054: the review stores nothing; the import stores each
    new question reserved in its grade's olympiad course, marked as imported by the admin, with
    its image as WebP behind a token; the template catalogue shows it, practice never; the same
    file again stores nothing."""
    admin, marker = _admin(repo), uuid.uuid4().hex
    questions = {
        "items": [
            _question(marker, image="figura.png", subtopic="Despeje"),
            _question(marker, grade=11, topic="Trigonometría", difficulty=1700),
        ]
    }
    images = [("figura.png", _png()), ("sobra.png", _png((0, 90, 0), (40, 40)))]

    review = _send(client, admin["headers"], questions, images)

    assert review.status_code == 200, review.text
    body = review.json()
    assert body["counts"] == {"create": 2, "exists": 0, "error": 0} and body["stored"] is None
    assert [(r["grade"], r["course"]) for r in body["rows"]] == [
        ("8", "Olimpiada 8.°"),
        ("11", "Olimpiada 11.°"),
    ]
    assert body["unused_images"] == ["sobra.png"]
    ids = [r["id"] for r in body["rows"]]
    assert not sql(repo, "SELECT id FROM items WHERE id IN (?, ?)", tuple(ids))

    applied = _send(client, admin["headers"], questions, images, apply=True)

    assert applied.status_code == 200, applied.text
    assert applied.json()["stored"] == 2
    row = sql(
        repo,
        "SELECT course_id, topic, subtopic, difficulty, correct_option, image_url, imported_by,"
        " reserved_at, imported_at, retired_at FROM items WHERE id = ?",
        (ids[0],),
    )[0]
    assert tuple(row[:5]) == ("olimpiada_8", "Ecuaciones lineales", "Despeje", 1250, "4")
    assert row[6] == admin["id"] and row[7] is not None and row[8] is not None and row[9] is None
    image = client.get("/" + row[5])
    assert image.status_code == 200 and image.headers["content-type"] == "image/webp"
    with Image.open(io.BytesIO(image.content)) as served:
        assert max(served.size) == 1600
    assert client.get("/api/item-images/" + "0" * 32).status_code == 404
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    catalogue = client.get(
        "/api/teacher/items",
        params={"course_id": "olimpiada_8"},
        headers=headers_for(repo, teacher),
    )
    assert ids[0] in {i["id"] for i in catalogue.json()}
    assert ids[0] not in {i["id"] for i in repo.get_items_from_db(course_id="olimpiada_8")}

    again = _send(client, admin["headers"], questions, images, apply=True)

    assert again.json()["counts"] == {"create": 0, "exists": 2, "error": 0}
    assert again.json()["stored"] == 0


def test_spec008_im_errors_stop_the_import(repo, client):
    """US8-AS2, FR-051, FR-053: a question with an error is named with its reason, and with any
    error the import stores nothing; an image that cannot be read is named; a file that is not
    the expected JSON is refused; only the admin imports."""
    admin, marker = _admin(repo), uuid.uuid4().hex
    questions = [
        _question(marker),
        _question(marker, correct_option="cuatro"),
        _question(marker + "b", image="rota.png"),
    ]

    response = _send(
        client, admin["headers"], questions, [("rota.png", b"not an image")], apply=True
    )

    assert response.status_code == 422
    review = _send(client, admin["headers"], questions, [("rota.png", b"not an image")]).json()
    assert [r["result"] for r in review["rows"]] == ["create", "error", "error"]
    assert "correct_option" in review["rows"][1]["message"]
    assert "rota.png" in review["rows"][2]["message"]
    assert not sql(repo, "SELECT id FROM items WHERE content LIKE ?", (f"%{marker}%",))
    assert _send(client, admin["headers"], None, raw=b"{no es json").status_code == 422
    assert _send(client, admin["headers"], {"preguntas": []}).status_code == 422
    student = make_student(repo)
    assert _send(client, headers_for(repo, student), questions).status_code == 403


def test_spec008_im_list_and_retire(repo, client):
    """US8-AS3, FR-055: the admin lists the imported questions — never their correct option —
    retires one and serves it again; a bank item cannot be retired here; the orphan sweep leaves
    imported questions alone (FR-034)."""
    admin, marker = _admin(repo), uuid.uuid4().hex
    created = _send(client, admin["headers"], [_question(marker)], apply=True).json()
    item_id = created["rows"][0]["id"]

    listed = client.get("/api/admin/items/imported", headers=admin["headers"])

    assert listed.status_code == 200
    (mine,) = [i for i in listed.json()["items"] if i["id"] == item_id]
    assert mine["course"] == "Olimpiada 8.°" and mine["retired"] is False
    assert "correct_option" not in mine
    url = f"/api/admin/items/imported/{item_id}/retired"
    assert client.put(url, json={"retired": True}, headers=admin["headers"]).status_code == 204
    assert sql(repo, "SELECT retired_at FROM items WHERE id = ?", (item_id,))[0][0] is not None
    assert client.put(url, json={"retired": False}, headers=admin["headers"]).status_code == 204
    assert sql(repo, "SELECT retired_at FROM items WHERE id = ?", (item_id,))[0][0] is None
    bank_item = sql(repo, "SELECT id FROM items WHERE imported_at IS NULL LIMIT 1")[0][0]
    assert (
        client.put(
            f"/api/admin/items/imported/{bank_item}/retired",
            json={"retired": True},
            headers=admin["headers"],
        ).status_code
        == 404
    )
    if not is_postgres(repo):  # the shared database holds other tests' orphans
        repo.retire_orphan_items(apply=True)
        assert sql(repo, "SELECT retired_at FROM items WHERE id = ?", (item_id,))[0][0] is None

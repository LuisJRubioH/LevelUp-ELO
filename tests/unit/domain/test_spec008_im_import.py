"""Spec 008 IM (FR-050, FR-051): reading the committee's file of unseen questions. Pure."""

from src.domain.bank.item_import import (
    CREATE,
    ERROR,
    EXISTS,
    file_items,
    import_plan,
    imported_id,
)


def _q(**over):
    base = {
        "grade": 8,
        "topic": "Ecuaciones lineales",
        "content": "Si $2x + 3 = 11$, ¿cuánto vale $x$?",
        "options": ["3", "4", "5", "7"],
        "correct_option": "4",
        "difficulty": 1100,
    }
    return {**base, **over}


def test_spec008_im_a_valid_question_goes_to_its_grades_olympiad_course_reserved():
    """FR-050: the grade's olympiad course, its fields kept, an id from grade, statement and
    options — stable whatever the spacing."""
    (row,) = import_plan([_q(subtopic="Despeje")], set(), set())

    assert row["result"] == CREATE
    item = row["item"]
    assert item["course_id"] == "olimpiada_8" and item["subtopic"] == "Despeje"
    assert item["id"].startswith("OLI8-IN-")
    assert item["id"] == imported_id(
        "8", "Si  $2x + 3 = 11$,  ¿cuánto vale $x$?", ["3", "4", "5", "7"]
    )
    assert item["id"] != imported_id("9", item["content"], item["options"])


def test_spec008_im_what_a_question_needs():
    """FR-051: grade 6–11, topic, statement, 2–6 distinct options, the correct one among them,
    an integer difficulty in 400–2000, and an image only if it was sent."""
    bad = [
        _q(grade=5),
        _q(topic=" "),
        _q(content=""),
        _q(options=["4"]),
        _q(options=["4", "4"]),
        _q(correct_option="cuatro"),
        _q(difficulty=1100.5),
        _q(difficulty=2500),
        _q(image="figura.png"),
        _q(image="figura.pdf"),
        "no es un objeto",
    ]

    rows = import_plan(bad, set(), set())

    assert [r["result"] for r in rows] == [ERROR] * len(bad)
    assert all(r["message"] for r in rows)
    with_image = import_plan([_q(image="figura.png")], {"figura.png"}, set())
    assert with_image[0]["result"] == CREATE and with_image[0]["item"]["image"] == "figura.png"


def test_spec008_im_a_repeated_or_known_question():
    """FR-052: a question already in the bank exists; the same question twice in the file is an
    error after the first."""
    known = imported_id("8", _q()["content"], _q()["options"])

    rows = import_plan([_q(), _q(), _q(grade=9)], set(), {known})

    assert [r["result"] for r in rows] == [EXISTS, ERROR, CREATE]


def test_spec008_im_the_files_shape():
    """FR-050: a list, or an object with `items`."""
    assert file_items([1]) == [1]
    assert file_items({"items": [2]}) == [2]
    assert file_items({"preguntas": []}) is None and file_items("x") is None

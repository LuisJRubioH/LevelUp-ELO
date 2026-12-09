"""
Spec 003 G1 (US10; FR-071, FR-073, FR-075; SC-006): a graph item through the API — graded on the
server, stored as numbers, counted for completion like any item, moving no rating, and sent to the
browser without its keys. Both engines. The items are the tests' own (`tests/graph_items.py`),
added to a real node for the length of each test.
"""

import pytest

from src.domain.learning import prealgebra
from tests.graph_items import NODE, add_graph_items
from tests.integration.conftest import enroll, headers_for, make_student, sql

COURSE = "algebra_basica"
ROUTE = list(prealgebra._LESSONS)
RIGHT = {"G01": "3;-2", "G02": "3;0;-1;0", "G03": "2;2;3.1416;1", "G04": "2"}
WRONG = {"G01": "-2;3", "G02": "1;0;3;0", "G03": "2;0.5;0;1", "G04": "3"}


@pytest.fixture
def graph_ids(monkeypatch):
    return add_graph_items(monkeypatch)


def _student_at(repo):
    user = make_student(repo)
    enroll(repo, user, COURSE)
    for done in ROUTE[: ROUTE.index(NODE)]:
        sql(
            repo,
            "INSERT INTO lesson_progress (user_id, course_id, node_id, state) "
            "VALUES (?, ?, ?, 'completed')",
            (user, COURSE, done),
        )
    return user, headers_for(repo, user)


def _right(interaction_id):
    rule = prealgebra._INTERACTION_RULES[interaction_id]
    if rule.get("input_kind") == "graph":
        return RIGHT[interaction_id.rsplit("-", 1)[-1]]
    expected = rule["expected"]
    if isinstance(expected, (set, frozenset, list)):
        return ",".join(sorted(expected))
    return str(expected)


def _answer(client, headers, interaction_id, option):
    return client.post(
        f"/api/student/lessons/{COURSE}/{NODE}/interactions",
        headers=headers,
        json={"interaction_id": interaction_id, "selected_option": option},
    )


def _complete(client, headers):
    return client.post(
        f"/api/student/lessons/{COURSE}/{NODE}/events",
        headers=headers,
        json={"event": "node_completed"},
    )


def test_a_graph_answer_is_graded_stored_and_counted(repo, client, graph_ids):
    """US10-AS1, US10-AS2, US10-AS4, US10-AS5, FR-071, FR-075: wrong graph answers keep the node
    open, naming them; right ones complete it; the last answer comes back with the lesson."""
    user, headers = _student_at(repo)
    required = [i["interaction_id"] for i in prealgebra._LESSONS[NODE]["interactions"]]
    assert set(graph_ids) <= set(required)
    for interaction_id in required:
        if interaction_id in graph_ids:
            sent = WRONG[interaction_id.rsplit("-", 1)[-1]]
        else:
            sent = _right(interaction_id)
        response = _answer(client, headers, interaction_id, sent)
        assert response.status_code == 200, response.text

    swapped = _answer(client, headers, graph_ids[0], "-2.0;3.00").json()
    assert swapped["is_expected"] is False
    assert swapped["selected_option"] == "-2;3"
    assert swapped["feedback_key"] == "coordenadas_invertidas"
    stored = sql(
        repo,
        "SELECT selected_option, misconception_tag FROM lesson_answers "
        "WHERE user_id = ? AND interaction_id = ? ORDER BY id DESC",
        (user, graph_ids[0]),
    )
    assert tuple(stored[0]) == ("-2;3", "invierte_coordenadas_punto")

    refused = _complete(client, headers)
    assert refused.status_code == 409
    practice = len(prealgebra._LESSONS[NODE]["content"]["practice"])
    labels = [f"Práctica {n}" for n in range(practice - 3, practice + 1)]
    assert refused.json()["detail"] == f"Te falta acertar: {', '.join(labels[:-1])} y {labels[-1]}."

    for interaction_id in graph_ids:
        graded = _answer(client, headers, interaction_id, _right(interaction_id)).json()
        assert graded["is_expected"] is True, interaction_id
        assert graded["feedback_key"] == "correct"

    responses = client.get(f"/api/student/lessons/{COURSE}/{NODE}", headers=headers).json()[
        "progress"
    ]["responses"]
    assert responses[graph_ids[2]]["selected_option"] == "2;2;3.1416;1"
    assert responses[graph_ids[2]]["is_expected"] in (True, 1)

    assert _complete(client, headers).status_code == 200


def test_a_malformed_graph_answer_is_refused_and_stores_nothing(repo, client, graph_ids):
    """FR-071: not the format, not the count, outside the view → 422, nothing stored."""
    user, headers = _student_at(repo)
    for sent in ("tres;dos", "3;-2;1", "9;0", "3,-2"):
        response = _answer(client, headers, graph_ids[0], sent)
        assert response.status_code == 422, sent
    rows = sql(repo, "SELECT COUNT(*) FROM lesson_answers WHERE user_id = ?", (user,))
    assert rows[0][0] == 0


def _keys(value, found):
    if isinstance(value, dict):
        for key, child in value.items():
            found.add(key)
            _keys(child, found)
    elif isinstance(value, list):
        for child in value:
            _keys(child, found)
    return found


def test_no_lesson_response_holds_a_graph_key(repo, client, graph_ids):
    """US10-AS3, FR-073, SC-006: the graph is sent; its reference, tolerance and errors are not."""
    _, headers = _student_at(repo)
    lesson = client.get(f"/api/student/lessons/{COURSE}/{NODE}", headers=headers)
    assert lesson.status_code == 200, lesson.text
    content = lesson.json()["content"]
    graphs = [i for i in content["practice"] if i.get("kind") == "graph"]
    assert [g["graph"]["variant"] for g in graphs] == ["point", "point", "curve", "tangent"]
    assert content["explore_graph"]["variant"] == "explore"
    assert not {"reference", "tolerance", "named_errors"} & _keys(lesson.json(), set())


def test_a_graph_answer_moves_no_rating(repo, client, graph_ids):
    """US10-AS5, FR-001: answering a graph writes no rating and no attempt."""
    user, headers = _student_at(repo)
    for interaction_id in graph_ids:
        assert _answer(client, headers, interaction_id, _right(interaction_id)).status_code == 200
    for table in ("student_course_topic_elo", "attempts"):
        rows = sql(repo, f"SELECT COUNT(*) FROM {table} WHERE user_id = ?", (user,))
        assert rows[0][0] == 0, table

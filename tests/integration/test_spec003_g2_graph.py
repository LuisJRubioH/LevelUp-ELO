"""
Spec 003 G2 (US14; FR-082 … FR-084): the conic, the model and the derivative through the API —
graded on the server, their keys never sent. Both engines.
"""

import pytest

from src.domain.learning import prealgebra
from tests.graph_items import G2_ITEMS, NODE, add_graph_items
from tests.integration.conftest import enroll, headers_for, make_student, sql

COURSE = "algebra_basica"
ROUTE = list(prealgebra._LESSONS)
ANSWERS = {
    "G05": [("1;-1;4;2", "correct"), ("1;-1;2;4", "semiejes_intercambiados")],
    "G06": [("0;0;0.25", "correct"), ("0;0;1", "p_y_4p")],
    "G07": [("2;1.1", "correct"), ("1;2", "pendiente_y_corte"), ("0;0", "default")],
    "G08": [("-4;-2;0;2;4", "correct"), ("3;0;-1;0;3", "eso_es_f")],
}


@pytest.fixture
def graph_ids(monkeypatch):
    return add_graph_items(monkeypatch, items=G2_ITEMS, explore=None)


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
    return headers_for(repo, user)


def test_each_g2_variant_is_graded_on_the_server(repo, client, graph_ids):
    """US14-AS1 … AS3, FR-082 … FR-084: right, the named error, and a plain miss."""
    headers = _student_at(repo)
    feedback = client.get(f"/api/student/lessons/{COURSE}/{NODE}", headers=headers).json()[
        "content"
    ]["feedback"]
    for interaction_id in graph_ids:
        for sent, key in ANSWERS[interaction_id.rsplit("-", 1)[-1]]:
            response = client.post(
                f"/api/student/lessons/{COURSE}/{NODE}/interactions",
                headers=headers,
                json={"interaction_id": interaction_id, "selected_option": sent},
            )
            assert response.status_code == 200, response.text
            graded = response.json()
            assert graded["feedback_key"] == key, (interaction_id, sent)
            assert graded["is_expected"] is (key == "correct")
            assert key in feedback


def test_a_conic_without_size_is_refused(repo, client, graph_ids):
    """FR-082: a size of zero is no conic → 422."""
    headers = _student_at(repo)
    response = client.post(
        f"/api/student/lessons/{COURSE}/{NODE}/interactions",
        headers=headers,
        json={"interaction_id": graph_ids[0], "selected_option": "1;-1;0;2"},
    )
    assert response.status_code == 422


def test_no_lesson_response_holds_a_g2_key(repo, client, graph_ids):
    """FR-073 over G2: the conic type, the abscissas and the data travel; the keys do not."""
    headers = _student_at(repo)
    content = client.get(f"/api/student/lessons/{COURSE}/{NODE}", headers=headers).json()["content"]
    sent = {i["id"]: i for i in content["practice"] if i.get("kind") == "graph"}
    for item in G2_ITEMS:
        assert sent[item["id"]]["graph"] == item["graph"]
        assert not {"reference", "tolerance", "named_errors"} & set(sent[item["id"]])

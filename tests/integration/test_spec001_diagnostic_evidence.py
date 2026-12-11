"""
Spec 001 FR-020d (US3-AS9, US3-AS10): a topic with fewer than two questions in the diagnostic is
not rated as a strength, intermediate or gap, but as «insufficient»; from two questions on, the
strength of FR-020b applies. The starting rating of FR-020 is set as before. A result stored
before FR-020d shows the same rule. On both engines.

[CHANGE] tests: written before the code they test.
"""

import json

from tests.integration.conftest import enroll, headers_for, make_course, rating_of


def _submit(client, repo, student, course, answers):
    response = client.post(
        f"/api/student/diagnostic/{course}/submit",
        headers=headers_for(repo, student),
        json={"answers": [{"item_id": i, "selected_option": o} for i, o in answers]},
    )
    assert response.status_code == 200, response.text
    return {t["topic"]: t for t in response.json()["themes"]}


def _shown(client, repo, student, course):
    response = client.get(f"/api/student/diagnostic/{course}", headers=headers_for(repo, student))
    assert response.status_code == 200, response.text
    return {t["topic"]: t for t in response.json()["result"]["themes"]}


def test_spec001_one_question_is_not_a_gap_nor_a_strength(repo, student, client):
    """US3-AS9, FR-020d, FR-020: 0/1 and 1/1 are «insufficient»; the starting rating still moves."""
    course, items = make_course(repo, ["Fracciones", "Decimales"], difficulty=1200.0)
    enroll(repo, student, course)

    themes = _submit(
        client,
        repo,
        student,
        course,
        [(items["Fracciones"][0], "A"), (items["Decimales"][0], "B")],
    )

    assert themes["Fracciones"]["status"] == "insufficient"
    assert themes["Decimales"]["status"] == "insufficient"
    assert rating_of(repo, student, course, "Fracciones") == 1022.0
    assert rating_of(repo, student, course, "Decimales") == 988.0
    assert _shown(client, repo, student, course)["Decimales"]["status"] == "insufficient"


def test_spec001_two_questions_are_rated(repo, student, client):
    """US3-AS10, FR-020b, FR-020d: from two questions the topic is a gap, intermediate or strength."""
    topics = ["Fracciones", "Decimales", "Potencias"]
    course, items = make_course(repo, topics, difficulty=1200.0, items_per_topic=2)
    enroll(repo, student, course)

    themes = _submit(
        client,
        repo,
        student,
        course,
        [
            (items["Fracciones"][0], "B"),
            (items["Fracciones"][1], "B"),
            (items["Decimales"][0], "A"),
            (items["Decimales"][1], "B"),
            (items["Potencias"][0], "A"),
            (items["Potencias"][1], "A"),
        ],
    )

    assert {t: themes[t]["status"] for t in topics} == {
        "Fracciones": "gap",
        "Decimales": "mid",
        "Potencias": "strong",
    }


def test_spec001_a_stored_one_question_gap_is_shown_as_insufficient(repo, student, client):
    """Edge case (FR-020d): a result stored before the rule with «gap» on 0/1 is shown as
    «insufficient»; a stored 0/2 stays a gap."""
    course, _ = make_course(repo, ["Fracciones", "Decimales"], difficulty=1200.0)
    enroll(repo, student, course)
    old = {
        "themes": [
            {"topic": "Fracciones", "correct": 0, "total": 1, "ratio": 0.0, "status": "gap"},
            {"topic": "Decimales", "correct": 0, "total": 2, "ratio": 0.0, "status": "gap"},
        ],
        "league": {"name": "Bronce", "rank": "Inicial", "color": "#d8975a"},
        "correct_total": 0,
        "answered": 3,
    }
    repo.save_diagnostic(student, course, 960.0, 0.0, json.dumps(old))

    shown = _shown(client, repo, student, course)

    assert shown["Fracciones"]["status"] == "insufficient"
    assert shown["Decimales"]["status"] == "gap"

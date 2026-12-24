"""
Spec 004, delivery UC — the sign-in screen before class (FR-098), on both engines.

[CHANGE] test: on the base branch a user name with a space before or after it is refused, which a
phone's autofill or a pasted list of document numbers produces.
"""

from tests.integration.conftest import make_student, sql


def _username(repo, user_id) -> str:
    return sql(repo, "SELECT username FROM users WHERE id = ?", (user_id,))[0][0]


def test_spec004_uc_spaces_around_the_user_name_are_not_part_of_it(repo, client):
    username = _username(repo, make_student(repo))

    response = client.post(
        "/api/auth/login", json={"username": f"  {username} ", "password": "password123"}
    )

    assert response.status_code == 200, response.text
    assert response.json()["username"] == username


def test_spec004_uc_the_password_is_sent_as_typed(repo, client):
    username = _username(repo, make_student(repo))

    response = client.post(
        "/api/auth/login", json={"username": username, "password": " password123 "}
    )

    assert response.status_code == 401

"""Spec 010 U1b: courses, the invitation code, enrolment and the roster over the API."""

import uuid

import pytest

API = "/api/universidad"
TEACH = f"{API}/teacher/courses"


@pytest.fixture
def account(api_client):
    """A new account → its headers and id. Signed with a token, so no login limit applies."""
    from api.dependencies import create_access_token, get_repository

    repo = get_repository()

    def make(role="student", level="universidad", display_name="Ana Pérez", approved=True):
        username = "u1b_" + uuid.uuid4().hex[:12]
        ok, message = repo.register_user(
            username, "clave-1234", role, education_level=level, display_name=display_name,
            grade="11" if level == "semillero" else None,
        )
        assert ok, message
        conn = repo.get_connection()
        user_id = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()[0]
        if approved:
            conn.execute("UPDATE users SET approved = 1 WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        token = create_access_token(user_id, username, role)
        return {"headers": {"Authorization": f"Bearer {token}"}, "id": user_id, "name": username}

    return make


def _sql(statement, params=()):
    from api.dependencies import get_repository

    conn = get_repository().get_connection()
    rows = conn.execute(statement, params).fetchall()
    conn.commit()
    conn.close()
    return rows


def _course(api_client, teacher, code=None, term="2027-1"):
    body = {"code": code or uuid.uuid4().hex[:8], "name": "Electromagnetismo", "term": term}
    response = api_client.post(TEACH, json=body, headers=teacher["headers"])
    assert response.status_code == 201, response.text
    return response.json()


def _join(api_client, student, code, student_code="1001"):
    return api_client.post(
        f"{API}/enroll",
        json={"code": code, "student_code": student_code},
        headers=student["headers"],
    )


def _roster(api_client, teacher, course):
    response = api_client.get(f"{TEACH}/{course['id']}/roster", headers=teacher["headers"])
    assert response.status_code == 200, response.text
    return response.json()


def test_a_teacher_creates_a_course_with_an_invitation_code(api_client, account):
    """US1-AS1, FR-009, FR-010."""
    teacher = account("teacher")
    course = _course(api_client, teacher, code="2092610")
    assert len(course["invite_code"]) == 8
    assert api_client.get(TEACH, headers=teacher["headers"]).json() == [course]
    again = {"code": "2092610", "name": "Otro nombre", "term": "2027-1"}
    assert api_client.post(TEACH, json=again, headers=teacher["headers"]).status_code == 409
    assert _course(api_client, teacher, code="2092610", term="2027-2")["id"] != course["id"]
    assert _course(api_client, account("teacher"), code="2092610")["id"] != course["id"]
    bad = {"code": "no-valid", "name": "Curso", "term": "2027-1"}
    assert api_client.post(TEACH, json=bad, headers=teacher["headers"]).status_code == 422


def test_one_code_enrols_many_students_once_each(api_client, account):
    """US1-AS2, FR-010, FR-012, FR-056."""
    teacher, ana, luis = account("teacher"), account(), account(display_name="Luis Gómez")
    course = _course(api_client, teacher)
    typed = f"  {course['invite_code'].lower()} "
    joined = _join(api_client, ana, typed, "  111 ")
    assert joined.status_code == 200, joined.text
    assert "invite_code" not in joined.json()
    assert _join(api_client, ana, course["invite_code"], "999").status_code == 200
    assert _join(api_client, luis, course["invite_code"], "222").status_code == 200
    roster = _roster(api_client, teacher, course)
    assert [(r["display_name"], r["student_code"], r["duplicate_code"]) for r in roster] == [
        ("Ana Pérez", "111", False),
        ("Luis Gómez", "222", False),
    ]
    assert ana["name"] not in str(roster)
    mine = api_client.get(f"{API}/courses", headers=ana["headers"]).json()
    assert [c["id"] for c in mine] == [course["id"]]


@pytest.mark.parametrize("student_code", [None, "", "   ", "x" * 41, "1\n2"])
def test_the_student_code_is_required(api_client, account, student_code):
    """FR-056."""
    teacher, student = account("teacher"), account()
    course = _course(api_client, teacher)
    body = {"code": course["invite_code"]}
    if student_code is not None:
        body["student_code"] = student_code
    response = api_client.post(f"{API}/enroll", json=body, headers=student["headers"])
    assert response.status_code == 422
    assert _roster(api_client, teacher, course) == []


def test_unknown_deactivated_and_replaced_codes_are_one_refusal(api_client, account):
    """US1-AS3, FR-011, FR-013."""
    teacher, student = account("teacher"), account()
    course = _course(api_client, teacher)
    base = f"{TEACH}/{course['id']}/invite"
    unknown = _join(api_client, student, "ZZZZZZZZ")

    off = api_client.delete(base, headers=teacher["headers"]).json()
    assert off["invite_code"] is None
    deactivated = _join(api_client, student, course["invite_code"])

    new = api_client.post(f"{base}/regenerate", headers=teacher["headers"]).json()["invite_code"]
    assert new != course["invite_code"]
    replaced = _join(api_client, student, course["invite_code"])

    for refusal in (unknown, deactivated, replaced):
        assert (refusal.status_code, refusal.json()) == (404, unknown.json())
    assert _roster(api_client, teacher, course) == []
    assert _join(api_client, student, new).status_code == 200


def test_another_teachers_course_does_not_exist(api_client, account):
    """US1-AS4, FR-004."""
    owner, other, student = account("teacher"), account("teacher"), account()
    course = _course(api_client, owner)
    assert _join(api_client, student, course["invite_code"]).status_code == 200
    base = f"{TEACH}/{course['id']}"
    mine = other["headers"]
    missing = api_client.get(f"{TEACH}/999999", headers=mine)
    for response in (
        api_client.get(base, headers=mine),
        api_client.delete(f"{base}/invite", headers=mine),
        api_client.post(f"{base}/invite/regenerate", headers=mine),
        api_client.get(f"{base}/roster", headers=mine),
        api_client.patch(f"{base}/roster/{student['id']}", json={"student_code": "7"}, headers=mine),
        api_client.delete(f"{base}/roster/{student['id']}", headers=mine),
    ):
        assert (response.status_code, response.json()) == (404, missing.json())
    assert api_client.get(TEACH, headers=mine).json() == []
    assert api_client.get(base, headers=owner["headers"]).json() == course
    assert [r["student_code"] for r in _roster(api_client, owner, course)] == ["1001"]


def test_roster_correction_removal_and_return(api_client, account):
    """US1-AS5, FR-014, FR-056."""
    teacher, ana, luis = account("teacher"), account(), account(display_name="Luis Gómez")
    course = _course(api_client, teacher)
    code = course["invite_code"]
    _join(api_client, ana, code, "111")
    _join(api_client, luis, code, "111")
    assert [r["duplicate_code"] for r in _roster(api_client, teacher, course)] == [True, True]
    base = f"{TEACH}/{course['id']}/roster/{luis['id']}"
    body = {"student_code": "222"}
    assert api_client.patch(base, json=body, headers=teacher["headers"]).status_code == 204
    assert [r["duplicate_code"] for r in _roster(api_client, teacher, course)] == [False, False]

    _sql("UPDATE univ_enrollments SET enrolled_at = '2027-01-01 00:00:00'")
    _sql(
        "INSERT INTO univ_responses (user_id, item_id, context, selected_index, answered_at) "
        "VALUES (?, 1, 'practice', 0, '2027-01-02 00:00:00')",
        (luis["id"],),
    )
    assert api_client.delete(base, headers=teacher["headers"]).status_code == 204
    assert api_client.delete(base, headers=teacher["headers"]).status_code == 404
    assert [r["user_id"] for r in _roster(api_client, teacher, course)] == [ana["id"]]
    assert api_client.get(f"{API}/courses", headers=luis["headers"]).json() == []
    assert _sql("SELECT COUNT(*) FROM univ_responses WHERE user_id = ?", (luis["id"],))[0][0] == 1

    assert _join(api_client, luis, code, "333").status_code == 200
    back = _roster(api_client, teacher, course)[-1]
    assert (back["student_code"], back["enrolled_at"]) == ("333", "2027-01-01 00:00:00")


def test_names_come_from_the_enrolment_copy(api_client, account):
    """FR-006: never the username; refreshed when the student lists their courses."""
    teacher, student = account("teacher"), account(display_name=None)
    course = _course(api_client, teacher)
    _join(api_client, student, course["invite_code"])
    assert [r["display_name"] for r in _roster(api_client, teacher, course)] == [
        "Estudiante sin nombre"
    ]
    _sql("UPDATE users SET display_name = 'Marta Ruiz' WHERE id = ?", (student["id"],))
    assert _roster(api_client, teacher, course)[0]["display_name"] == "Estudiante sin nombre"
    api_client.get(f"{API}/courses", headers=student["headers"])
    assert _roster(api_client, teacher, course)[0]["display_name"] == "Marta Ruiz"


@pytest.mark.parametrize("level", ["colegio", "semillero", "concursos"])
def test_other_levels_are_refused_before_the_code_is_looked_up(api_client, account, level):
    """FR-003, FR-012, FR-057."""
    teacher, student = account("teacher"), account(level=level)
    course = _course(api_client, teacher)
    live = _join(api_client, student, course["invite_code"])
    unknown = _join(api_client, student, "ZZZZZZZZ")
    assert (live.status_code, unknown.status_code) == (403, 403)
    assert live.json() == unknown.json()
    assert api_client.get(f"{API}/courses", headers=student["headers"]).status_code == 403
    assert _roster(api_client, teacher, course) == []


def test_a_missing_level_counts_as_university(api_client, account):
    """FR-012."""
    teacher, student = account("teacher"), account()
    _sql("UPDATE users SET education_level = NULL WHERE id = ?", (student["id"],))
    course = _course(api_client, teacher)
    assert _join(api_client, student, course["invite_code"]).status_code == 200


def test_each_route_asks_for_its_role(api_client, account):
    """FR-003: no token, the other role, an unapproved teacher and an observer."""
    teacher, student = account("teacher"), account()
    body = {"code": "A1", "name": "Curso", "term": "2027-1"}
    assert api_client.get(f"{API}/courses").status_code == 401
    assert api_client.get(TEACH).status_code == 401
    assert api_client.get(f"{API}/courses", headers=teacher["headers"]).status_code == 403
    assert _join(api_client, teacher, "ZZZZZZZZ").status_code == 403
    assert api_client.get(TEACH, headers=student["headers"]).status_code == 403
    pending = account("teacher", approved=False)
    observer = account("teacher")
    _sql("UPDATE users SET observer_institution = 'IE Prueba' WHERE id = ?", (observer["id"],))
    routes = [
        ("get", TEACH, None),
        ("post", TEACH, body),
        ("get", f"{TEACH}/1", None),
        ("post", f"{TEACH}/1/invite/regenerate", None),
        ("delete", f"{TEACH}/1/invite", None),
        ("get", f"{TEACH}/1/roster", None),
        ("patch", f"{TEACH}/1/roster/1", {"student_code": "1"}),
        ("delete", f"{TEACH}/1/roster/1", None),
    ]
    for headers in (student["headers"], pending["headers"], observer["headers"]):
        for method, url, payload in routes:
            options = {"headers": headers} | ({"json": payload} if payload else {})
            assert api_client.request(method.upper(), url, **options).status_code == 403, url


def test_redeeming_is_limited_per_account(api_client, account):
    """FR-052 (the redemption part)."""
    student, other = account(), account()
    codes = [_join(api_client, student, "ZZZZZZZZ").status_code for _ in range(11)]
    assert codes == [404] * 10 + [429]
    assert _join(api_client, other, "ZZZZZZZZ").status_code == 404


@pytest.mark.parametrize("code", ["AB\u0000", "ABC", "ABCD234O"])
def test_a_malformed_code_is_the_same_refusal(api_client, account, code):
    """FR-013."""
    student = account()
    refusal = _join(api_client, student, code)
    assert (refusal.status_code, refusal.json()) == (
        404,
        _join(api_client, student, "ZZZZZZZZ").json(),
    )

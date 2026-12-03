"""
Spec 007 delivery EX (US8; FR-080 … FR-084): the League's exhibition.

A teacher opens an exhibition of a subject for some minutes; while it is open, the subject's
enrolled students may enter its queue, where students of different institutions meet — a test
user still meets only test users — no rating in the subject is needed, and no match moves a
rating (reason `exhibition`). The ordinary queue is untouched. Both engines; the matches through
the app's real WebSocket endpoint (uvicorn, see test_pvp_enrolment.py).
"""

import json

import pytest

from tests.integration.conftest import (
    enroll,
    headers_for,
    league_player,
    make_course,
    make_group,
    make_student,
    make_teacher,
    rating_of,
    sql,
)
from tests.integration.test_pvp_enrolment import (  # noqa: F401 — live_api is a fixture
    _token,
    _until,
    live_api,
)
from tests.integration.test_spec007_f_match_flow import _none_of
from tests.integration.test_spec007_g_admission import _first_close
from tests.integration.test_spec007_m_fair_matches import RIGHT, WRONG, _play

TOPIC = "Fracciones"


@pytest.fixture(autouse=True)
def _fresh_limits():
    from api.rate_limit import limiter

    limiter.reset()


def _setup(repo):
    course_id, _ = make_course(repo, [TOPIC], items_per_topic=5)
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    make_group(repo, teacher, course_id)
    return course_id, headers_for(repo, teacher)


def _open(client, headers, course_id, minutes=60):
    return client.post(
        "/api/teacher/league/exhibitions",
        headers=headers,
        json={"course_id": course_id, "minutes": minutes, "title": "Final · exhibición"},
    )


def _enter(repo, connect, url, student, exhibition=True):
    socket = connect(url)
    frame = {"token": _token(repo, student)}
    if exhibition:
        frame["exhibition"] = True
    socket.send(json.dumps(frame))
    return socket


def test_spec007_ex_the_teacher_opens_and_closes_an_exhibition(repo, client):
    """US8-AS1, FR-080, FR-082: a subject of the teacher's groups, 10 to 480 minutes, one open at
    a time; the students of the subject see it open, and closed once the teacher ends it."""
    course_id, headers = _setup(repo)
    student = make_student(repo)
    enroll(repo, student, course_id)
    student_headers = headers_for(repo, student)

    def status_now():
        return client.get(
            f"/api/student/league/exhibition?course_id={course_id}", headers=student_headers
        ).json()

    assert status_now() == {"open": False, "title": None, "ends_at": None}
    opened = _open(client, headers, course_id)
    assert opened.status_code == 201, opened.text
    exhibition = opened.json()
    assert exhibition["open"] is True and exhibition["title"] == "Final · exhibición"
    assert status_now()["open"] is True and status_now()["title"] == "Final · exhibición"
    assert _open(client, headers, course_id).status_code == 409
    listed = client.get("/api/teacher/league/exhibitions", headers=headers).json()
    assert listed["exhibitions"][0]["id"] == exhibition["id"]

    path = f"/api/teacher/league/exhibitions/{exhibition['id']}"
    assert client.delete(path, headers=headers).status_code == 204
    assert status_now()["open"] is False
    assert client.delete(path, headers=headers).status_code == 404


def test_spec007_ex_what_is_refused(repo, client):
    """FR-080, FR-082: a subject of no group of the teacher is 403; minutes outside 10–480 are
    422; a student not enrolled in the subject cannot ask (403)."""
    course_id, headers = _setup(repo)
    other_course, _ = make_course(repo, ["Otro"], items_per_topic=5)

    assert _open(client, headers, other_course).status_code == 403
    assert _open(client, headers, course_id, minutes=5).status_code == 422
    assert _open(client, headers, course_id, minutes=600).status_code == 422
    stranger = headers_for(repo, make_student(repo))
    response = client.get(f"/api/student/league/exhibition?course_id={course_id}", headers=stranger)
    assert response.status_code == 403


def test_spec007_ex_two_institutions_meet_and_no_rating_moves(repo, client, live_api):
    """US8-AS2, FR-081, FR-083: in the exhibition two students of different institutions meet;
    `game_start` says the match is not rated (`exhibition`); `game_end` applies 0 with that
    reason; no rating moves; the history says why."""
    from websockets.sync.client import connect

    from src.application.services.rating_read_service import RatingReadService

    course_id, headers = _setup(repo)
    here = league_player(repo, course_id, institution="Colegio San José")
    there = league_player(repo, course_id, institution="Instituto Técnico")
    assert _open(client, headers, course_id).status_code == 201
    url = f"{live_api}/api/ws/pvp/{course_id}"

    with _enter(repo, connect, url, here) as sa:
        _until(sa, "waiting")
        with _enter(repo, connect, url, there) as sb:
            starts = [_until(s, "game_start") for s in (sa, sb)]
            for start in starts:
                assert (start["rated"], start["unrated_reason"]) == (False, "exhibition")
            _play(sa, starts[0]["items"], RIGHT)
            _play(sb, starts[1]["items"], WRONG)
            ends = [_until(s, "game_end") for s in (sa, sb)]

    assert ends[0]["won"] is True
    for end in ends:
        assert (end["elo_delta"], end["elo_delta_display"], end["elo_reason"]) == (
            0.0, 0, "exhibition",
        )  # fmt: skip
    assert rating_of(repo, here, course_id, TOPIC) == 1000.0
    assert rating_of(repo, there, course_id, TOPIC) == 1000.0
    row = RatingReadService(repo).pvp_history(here)["matches"][0]
    assert (row["reason"], row["elo_delta_display"]) == ("exhibition", 0)


def test_spec007_ex_its_own_queue_and_who_may_enter_it(repo, client, live_api):
    """US8-AS3, FR-081, FR-082, FR-084: with no exhibition open the request is refused (4415); in
    one, a student with no rating nor institution may wait; the ordinary queue does not meet the
    exhibition's; a test user still meets only test users."""
    from websockets.sync.client import connect

    course_id, headers = _setup(repo)
    url = f"{live_api}/api/ws/pvp/{course_id}"
    newcomer = make_student(repo)
    enroll(repo, newcomer, course_id)
    with _enter(repo, connect, url, newcomer) as refused:
        assert _first_close(refused) == 4415

    assert _open(client, headers, course_id).status_code == 201
    ordinary = league_player(repo, course_id, institution="Colegio San José")
    tester = league_player(repo, course_id, test_user=True)
    with _enter(repo, connect, url, newcomer) as exhibition_socket:
        assert _until(exhibition_socket, "waiting")["type"] == "waiting"
        with _enter(repo, connect, url, ordinary, exhibition=False) as ordinary_socket:
            _until(ordinary_socket, "waiting")
            assert _none_of(ordinary_socket, "game_start", 1.0)
        with _enter(repo, connect, url, tester) as tester_socket:
            _until(tester_socket, "waiting")
            assert _none_of(tester_socket, "game_start", 1.0)
            assert _none_of(exhibition_socket, "game_start", 0.1)

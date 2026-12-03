"""Spec 007 EX (FR-081, FR-084): who meets whom in an exhibition, and its own queue. Pure."""

from types import SimpleNamespace

from src.domain.pvp.admission import may_meet
from src.domain.pvp.exhibition import queue_key, valid_minutes


def _entrant(institution, test_user=False):
    return SimpleNamespace(is_test_user=test_user, institution=institution)


def test_spec007_ex_two_institutions_meet_only_in_an_exhibition():
    """FR-081: real students of two institutions — or with none — meet in an exhibition, never
    in the ordinary queue; a test user still meets only test users."""
    a, b, none = _entrant("colegio a"), _entrant("colegio b"), _entrant(None)
    tester = _entrant(None, test_user=True)

    assert not may_meet(a, b) and may_meet(a, b, exhibition=True)
    assert may_meet(a, none, exhibition=True)
    assert not may_meet(a, tester, exhibition=True)
    assert may_meet(tester, _entrant("x", test_user=True), exhibition=True)


def test_spec007_ex_its_own_queue_and_its_length():
    """FR-080, FR-084: the exhibition waits apart from the subject's queue; 10 to 480 minutes."""
    assert queue_key("algebra", False) == "algebra"
    assert queue_key("algebra", True) != "algebra"
    assert valid_minutes(10) and valid_minutes(480)
    assert not valid_minutes(9) and not valid_minutes(481)

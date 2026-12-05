"""Spec 009 EA (FR-028, FR-029): the plan of an institution's end of access, as a pure rule."""

from datetime import date

from src.domain.student_import import access_batch_plan

TODAY = date(2027, 6, 1)


def _account(id_, role="student", institution="I. E. Los Andes", **extra):
    return {
        "id": id_,
        "role": role,
        "is_test_user": 0,
        "access_until": None,
        "institution": institution,
        "observer_institution": None,
        **extra,
    }


ACCOUNTS = [
    _account(4),
    _account(2, access_until="2027-12-31"),
    _account(3, access_until="2027-06-10"),
    _account(5, access_until="2027-06-30"),
    _account(6, is_test_user=1),
    _account(7, institution="i. e. LOS ANDES"),
    _account(8, institution="Colegio Diocesano"),
    _account(9, institution=None),
    _account(10, role="teacher", institution=None, observer_institution="I.E. los  andes"),
    _account(11, role="teacher", institution="I. E. Los Andes"),
]


def test_spec009_ea_who_takes_the_day_and_who_keeps_an_earlier_one():
    """FR-028: students of the chosen institution by key, its read-only account, test users only
    counted; an account ending that day or before keeps its day."""
    plan, problems = access_batch_plan(
        ACCOUNTS, ["I. E. Los Andes", "Liceo Sin Cuentas"], "2027-06-30", TODAY
    )

    assert problems == []
    assert plan["institutions"] == [
        {
            "institution": "I. E. Los Andes",
            "students": 5,
            "observers": 0,
            "test_users": 1,
            "change": 3,
            "kept": 2,
        },
        {
            "institution": "Liceo Sin Cuentas",
            "students": 0,
            "observers": 0,
            "test_users": 0,
            "change": 0,
            "kept": 0,
        },
    ]
    assert plan["user_ids"] == [2, 4, 7] and plan["change"] == 3 and plan["kept"] == 2


def test_spec009_ea_read_only_accounts_go_by_the_institution_they_observe():
    """FR-028: the observed institution counts by key; off, they are left out."""
    plan, _ = access_batch_plan(ACCOUNTS, ["I. E. Los Andes"], "2027-06-30", TODAY)
    assert plan["institutions"][0]["observers"] == 0  # "I.E." and "I. E." are two keys

    plan, _ = access_batch_plan(ACCOUNTS, ["I.E. LOS ANDES"], "2027-06-30", TODAY)
    assert plan["institutions"][0]["institution"] == "I.E. LOS ANDES"
    assert plan["institutions"][0]["observers"] == 1 and plan["user_ids"] == [10]
    plan, _ = access_batch_plan(
        ACCOUNTS, ["I.E. los andes"], "2027-06-30", TODAY, include_observers=False
    )
    assert plan["user_ids"] == []


def test_spec009_ea_the_digest_names_the_accounts_and_the_day():
    """FR-029: the same accounts and day, the same digest; another day or one more account, another."""
    first, _ = access_batch_plan(ACCOUNTS, ["I. E. Los Andes"], "2027-06-30", TODAY)
    same, _ = access_batch_plan(list(reversed(ACCOUNTS)), ["i. e. los andes"], "2027-06-30", TODAY)
    other_day, _ = access_batch_plan(ACCOUNTS, ["I. E. Los Andes"], "2027-07-01", TODAY)
    more, _ = access_batch_plan(ACCOUNTS + [_account(12)], ["I. E. Los Andes"], "2027-06-30", TODAY)
    assert first["digest"] == same["digest"]
    assert len({first["digest"], other_day["digest"], more["digest"]}) == 3


def test_spec009_ea_what_the_plan_refuses():
    """FR-029: no institution, more than 40, one too long, no day, a malformed day, a past day;
    today itself is allowed."""
    cases = [
        (["", "   "], "2027-06-30", "al menos una institución"),
        ([f"I. E. {n}" for n in range(41)], "2027-06-30", "más de 40"),
        (["x" * 201], "2027-06-30", "200 caracteres"),
        (["I. E. Los Andes"], None, "último día"),
        (["I. E. Los Andes"], "30/06/2027", "AAAA-MM-DD"),
        (["I. E. Los Andes"], "2027-05-31", "anterior a hoy"),
    ]
    for institutions, day, message in cases:
        plan, problems = access_batch_plan(ACCOUNTS, institutions, day, TODAY)
        assert plan is None and any(message in p for p in problems), (institutions, day, problems)
    plan, problems = access_batch_plan(ACCOUNTS, ["I. E. Los Andes"], "2027-06-01", TODAY)
    assert problems == [] and plan["access_until"] == "2027-06-01"

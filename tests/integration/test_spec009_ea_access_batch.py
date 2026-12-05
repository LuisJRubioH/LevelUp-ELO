"""
Spec 009 delivery EA (US6; FR-028 … FR-031): at the olympiad's close the admin gives the accounts
of the other institutions one last day of access in one step, after a preview. Both engines; the
shared PostgreSQL database keeps accounts between tests, so each test names its own institutions.
"""

import uuid
from datetime import date, datetime, timedelta, timezone

from src.domain.identity import colombia_today
from tests.integration.conftest import headers_for, make_student, make_teacher, sql

ROUTE = "/api/admin/access-until/batch"


def _admin(repo) -> int:
    admin = make_teacher(repo)
    sql(repo, "UPDATE users SET role = 'admin', approved = 1, active = 1 WHERE id = ?", (admin,))
    return admin


def _today() -> date:
    return colombia_today(datetime.now(timezone.utc))


def _day(offset: int) -> str:
    return (_today() + timedelta(days=offset)).isoformat()


def _student(repo, group_id, access_until=None, test_user=False) -> int:
    student = make_student(repo)
    sql(
        repo,
        "UPDATE users SET group_id = ?, access_until = ?, is_test_user = ? WHERE id = ?",
        (group_id, access_until, 1 if test_user else 0, student),
    )
    return student


def _observer(repo, institution, access_until=None) -> int:
    observer = make_teacher(repo)
    sql(
        repo,
        "UPDATE users SET approved = 1, observer_institution = ?, access_until = ? WHERE id = ?",
        (institution, access_until, observer),
    )
    return observer


def _olympiad(repo):
    """Three institutions: two that close (A, B) and the organiser's (C), which stays open."""
    tag = uuid.uuid4().hex[:6]
    teacher = make_teacher(repo)
    names = {k: f"I. E. {k} {tag}" for k in ("Andes", "Bosque", "Casa")}
    groups = {}
    for key, name in names.items():
        ok, msg, groups[key] = repo.create_group(
            f"{name} · 9.°", teacher, None, institution=name, grade=9
        )
        assert ok, msg
    people = {
        "a_none": _student(repo, groups["Andes"]),
        "a_later": _student(repo, groups["Andes"], _day(200)),
        "a_earlier": _student(repo, groups["Andes"], _day(5)),
        "a_test": _student(repo, groups["Andes"], test_user=True),
        "b_none": _student(repo, groups["Bosque"]),
        "c_none": _student(repo, groups["Casa"]),
        "a_observer": _observer(repo, names["Andes"]),
        "c_observer": _observer(repo, names["Casa"]),
        "teacher": teacher,
    }
    return names, people


def _last_days(repo, people) -> dict:
    out = {}
    for key, user_id in people.items():
        value = sql(repo, "SELECT access_until FROM users WHERE id = ?", (user_id,))[0][0]
        out[key] = None if value is None else str(value)[:10]
    return out


def test_spec009_ea_the_preview_counts_each_institution_and_changes_nothing(repo, client):
    """US6-AS1, FR-028, FR-029: per chosen institution (by key), its students and read-only
    accounts, its test users apart, how many take the day and how many keep an earlier one —
    never a name — and nothing changes."""
    names, people = _olympiad(repo)
    headers = headers_for(repo, _admin(repo))
    before = _last_days(repo, people)

    preview = client.post(
        ROUTE,
        headers=headers,
        json={
            "institutions": [names["Andes"].upper(), f"  {names['Bosque']} ", ""],
            "access_until": _day(30),
        },
    )

    assert preview.status_code == 200, preview.text
    body = preview.json()
    assert body["dry_run"] is True and body["access_until"] == _day(30)
    assert body["institutions"] == [
        {
            "institution": names["Andes"].upper(),
            "students": 3,
            "observers": 1,
            "test_users": 1,
            "change": 3,
            "kept": 1,
        },
        {
            "institution": names["Bosque"],
            "students": 1,
            "observers": 0,
            "test_users": 0,
            "change": 1,
            "kept": 0,
        },
    ]
    assert body["change"] == 4 and body["kept"] == 1 and len(body["digest"]) == 16
    assert "user_ids" not in body and "username" not in preview.text
    assert _last_days(repo, people) == before


def test_spec009_ea_confirming_gives_the_day_and_records_each_change(repo, client):
    """US6-AS2, FR-030, FR-031: confirmed with the preview's digest, every chosen account without a
    last day or with a later one takes it, each change recorded «en bloque»; an earlier day, a
    test user, the organiser's institution and an ordinary teacher stay as they were."""
    names, people = _olympiad(repo)
    admin = _admin(repo)
    headers = headers_for(repo, admin)
    body = {"institutions": [names["Andes"], names["Bosque"]], "access_until": _day(30)}
    before = _last_days(repo, people)
    digest = client.post(ROUTE, headers=headers, json=body).json()["digest"]

    done = client.post(ROUTE, headers=headers, json={**body, "dry_run": False, "digest": digest})

    assert done.status_code == 200, done.text
    assert done.json()["changed"] == 4 and done.json()["dry_run"] is False
    after = _last_days(repo, people)
    for key in ("a_none", "a_later", "b_none", "a_observer"):
        assert after[key] == _day(30), key
    for key in ("a_earlier", "a_test", "c_none", "c_observer", "teacher"):
        assert after[key] == before[key], key
    audit = sql(
        repo,
        "SELECT user_id, detail FROM audit_account_events"
        " WHERE actor_id = ? AND action = 'access_until_changed' ORDER BY user_id",
        (admin,),
    )
    changed = sorted(people[k] for k in ("a_none", "a_later", "b_none", "a_observer"))
    assert [(r[0], r[1]) for r in audit] == [(u, f"{_day(30)} (en bloque)") for u in changed]

    # Run again: nothing left to change.
    again = client.post(ROUTE, headers=headers, json=body).json()
    assert again["change"] == 0 and again["kept"] == 5


def test_spec009_ea_without_observers_only_students(repo, client):
    """FR-028: with `include_observers` off, the read-only accounts are neither counted nor
    changed."""
    names, people = _olympiad(repo)
    headers = headers_for(repo, _admin(repo))
    body = {
        "institutions": [names["Andes"]],
        "access_until": _day(10),
        "include_observers": False,
    }
    preview = client.post(ROUTE, headers=headers, json=body).json()
    assert preview["institutions"][0]["observers"] == 0 and preview["change"] == 2

    done = client.post(
        ROUTE, headers=headers, json={**body, "dry_run": False, "digest": preview["digest"]}
    )
    assert done.status_code == 200 and done.json()["changed"] == 2
    assert _last_days(repo, people)["a_observer"] is None


def test_spec009_ea_what_is_refused(repo, client):
    """US6-AS3, FR-029, FR-030: a confirmation whose accounts changed since the preview (409), a
    day before today, no institution or no day (400), and anyone but the admin (403) — each
    changing nothing; an earlier day set between the preview and the change is kept."""
    names, people = _olympiad(repo)
    admin = _admin(repo)
    headers = headers_for(repo, admin)
    body = {"institutions": [names["Andes"]], "access_until": _day(30)}
    digest = client.post(ROUTE, headers=headers, json=body).json()["digest"]
    before = _last_days(repo, people)

    # A student joins the institution after the preview: the admin did not see them.
    group = sql(repo, "SELECT group_id FROM users WHERE id = ?", (people["a_none"],))[0][0]
    _student(repo, group)
    stale = client.post(ROUTE, headers=headers, json={**body, "dry_run": False, "digest": digest})
    assert stale.status_code == 409 and "vista previa" in stale.json()["detail"]
    missing = client.post(ROUTE, headers=headers, json={**body, "dry_run": False})
    assert missing.status_code == 409
    assert _last_days(repo, people) == before

    for bad in (
        {**body, "access_until": _day(-1)},
        {**body, "access_until": "31/12/2027"},
        {**body, "access_until": None},
        {"institutions": ["   "], "access_until": _day(30)},
        {"institutions": [f"I. E. {n}" for n in range(41)], "access_until": _day(30)},
    ):
        assert client.post(ROUTE, headers=headers, json=bad).status_code == 400, bad

    teacher_headers = headers_for(repo, people["teacher"])
    assert client.post(ROUTE, headers=teacher_headers, json=body).status_code == 403

    # Between the preview and the change an earlier day was given by hand: the batch keeps it.
    ok, _ = repo.set_access_until(admin, people["a_later"], _day(2))
    assert ok
    ok, _message, changed = repo.set_access_until_batch(
        admin, [people["a_later"], people["a_none"]], _day(30)
    )
    assert ok and changed == 1
    after = _last_days(repo, people)
    assert after["a_later"] == _day(2) and after["a_none"] == _day(30)
    ok, message, changed = repo.set_access_until_batch(
        people["teacher"], [people["b_none"]], _day(30)
    )
    assert not ok and changed == 0 and "administrador" in message

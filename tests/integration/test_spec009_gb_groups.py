"""
Spec 009 delivery GB (US5; FR-025 … FR-027): the admin creates many groups for one teacher in one
step — one per institution × grade, named and labelled as the import pairs them, with the grade's
olympiad course. Both engines; the shared PostgreSQL database keeps groups between tests, so each
test names its own institutions.
"""

import uuid

from tests.integration.conftest import headers_for, make_teacher, sql


def _admin(repo) -> int:
    admin = make_teacher(repo)
    sql(repo, "UPDATE users SET role = 'admin', approved = 1, active = 1 WHERE id = ?", (admin,))
    return admin


def _teacher(repo) -> int:
    teacher = make_teacher(repo)
    sql(repo, "UPDATE users SET approved = 1 WHERE id = ?", (teacher,))
    return teacher


def _names():
    tag = uuid.uuid4().hex[:6]
    return [f"I. E. Los Andes {tag}", f"I. E. Chigorodó {tag}"]


def _batch(client, headers, teacher, **body):
    return client.post(f"/api/admin/teachers/{teacher}/groups/batch", headers=headers, json=body)


def _groups_of(repo, teacher):
    return sql(
        repo,
        "SELECT name, institution, grade, course_id FROM groups WHERE teacher_id = ? ORDER BY name",
        (teacher,),
    )


def test_spec009_gb_the_preview_lists_every_institution_and_grade(repo, client):
    """US5-AS1, FR-025: the plan — one row per institution × grade, its name, institution, grade
    and olympiad course — and nothing created."""
    headers = headers_for(repo, _admin(repo))
    teacher = _teacher(repo)
    andes, chigorodo = _names()

    preview = _batch(
        client, headers, teacher, institutions=[andes, f"  {chigorodo}  ", ""], grades=[8, 6]
    )

    assert preview.status_code == 200, preview.text
    body = preview.json()
    assert body["dry_run"] is True and body["to_create"] == 4
    assert [(r["name"], r["grade"], r["course_id"]) for r in body["rows"]] == [
        (f"{andes} · 6.°", 6, "olimpiada_6"),
        (f"{andes} · 8.°", 8, "olimpiada_8"),
        (f"{chigorodo} · 6.°", 6, "olimpiada_6"),
        (f"{chigorodo} · 8.°", 8, "olimpiada_8"),
    ]
    assert _groups_of(repo, teacher) == []


def test_spec009_gb_confirming_creates_them_for_the_teacher(repo, client):
    """US5-AS2, FR-026: confirmed, each group is the teacher's, with its institution, grade and
    course — what the import pairs a row with."""
    headers = headers_for(repo, _admin(repo))
    teacher = _teacher(repo)
    andes, _ = _names()

    created = _batch(client, headers, teacher, institutions=[andes], grades=[6, 7], dry_run=False)

    assert created.status_code == 200, created.text
    assert created.json()["created"] == 2
    rows = [tuple(r) for r in _groups_of(repo, teacher)]
    assert rows == [
        (f"{andes} · 6.°", andes, 6, "olimpiada_6"),
        (f"{andes} · 7.°", andes, 7, "olimpiada_7"),
    ]


def test_spec009_gb_a_pair_that_has_a_group_is_skipped(repo, client):
    """US5-AS3, FR-027: run again — or with the institution written another way — nothing is
    duplicated; without the olympiad, no course."""
    headers = headers_for(repo, _admin(repo))
    teacher = _teacher(repo)
    andes, chigorodo = _names()
    _batch(client, headers, teacher, institutions=[andes], grades=[6], dry_run=False)

    again = _batch(
        client,
        headers,
        teacher,
        institutions=[andes.upper(), chigorodo],
        grades=[6],
        olympiad=False,
        dry_run=False,
    )

    results = {r["institution"]: r for r in again.json()["rows"]}
    assert results[andes.upper()]["result"] == "exists"
    assert results[chigorodo]["result"] == "created"
    assert results[chigorodo]["course_id"] is None
    assert len(_groups_of(repo, teacher)) == 2


def test_spec009_gb_what_is_refused(repo, client):
    """FR-025: no institution, no grade or a grade outside 6–11 is 400; a teacher not approved is
    a row error; only the admin may ask (403)."""
    admin_headers = headers_for(repo, _admin(repo))
    teacher = _teacher(repo)
    andes, _ = _names()

    assert _batch(client, admin_headers, teacher, institutions=[" "], grades=[6]).status_code == 400
    assert (
        _batch(client, admin_headers, teacher, institutions=[andes], grades=[]).status_code == 400
    )
    assert (
        _batch(client, admin_headers, teacher, institutions=[andes], grades=[5]).status_code == 400
    )

    pending = make_teacher(repo)
    refused = _batch(
        client, admin_headers, pending, institutions=[andes], grades=[6], dry_run=False
    )
    assert refused.json()["rows"][0]["result"] == "error"
    assert _groups_of(repo, pending) == []

    as_teacher = _batch(
        client, headers_for(repo, teacher), teacher, institutions=[andes], grades=[6]
    )
    assert as_teacher.status_code == 403

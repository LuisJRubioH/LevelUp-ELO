"""Spec 008 delivery RG, FR-069: the ratings on a regrouped topic are split by a repair, never at
start (spec 002 FR-018). Each student's rating on the old topic becomes the starting point of every
new topic — same rating and RD, approximate, the old key as provenance — so the course rating does
not move; a new-topic row the student already has is never touched; the old row is archived. Counts
by default; writes only with `apply=True`. Both engines."""

import json
import uuid

from src.domain.elo.aggregation import course_rating
from tests.integration.conftest import make_student, set_rating, sql

OLD, NEW = "Trigonometría", ["Ángulos y su medida", "Triángulo rectángulo", "Funciones"]


def _course(repo):
    course_id = f"spec008_split_{uuid.uuid4().hex[:10]}"
    sql(
        repo,
        "INSERT INTO courses (id, name, block, description) VALUES (?, ?, 'Colegio', '')",
        (course_id, course_id),
    )
    return course_id


def _rows(repo, table, student, course_id):
    return {
        r[0]: (float(r[1]), float(r[2]), r[3])
        for r in sql(
            repo,
            f"SELECT topic, current_elo, rd, origin FROM {table}"
            " WHERE user_id = ? AND course_id = ?",
            (student, course_id),
        )
    }


def _seeded(repo):
    course_id = _course(repo)
    student, other = make_student(repo), make_student(repo)
    set_rating(repo, student, course_id, OLD, 1240.0, rd=90.0, origin="practice")
    set_rating(repo, other, course_id, OLD, 980.0, rd=200.0, origin="diagnostic")
    set_rating(repo, other, course_id, NEW[1], 1100.0, rd=120.0, origin="practice")
    return course_id, student, other


def test_spec008_rg_counting_writes_nothing(repo):
    course_id, student, _ = _seeded(repo)
    before = _rows(repo, "student_course_topic_elo", student, course_id)
    assert repo.split_topic_ratings({course_id: {OLD: NEW}}, apply=False) == 2
    assert _rows(repo, "student_course_topic_elo", student, course_id) == before


def test_spec008_rg_the_split_keeps_the_course_rating_and_archives_the_old_row(repo):
    course_id, student, other = _seeded(repo)
    sql(
        repo,
        "INSERT INTO attempts (user_id, item_id, is_correct, elo_before, elo_after)"
        " VALUES (?, 'spec008_any', TRUE, 1000, 1010)",
        (student,),
    )

    assert repo.split_topic_ratings({course_id: {OLD: NEW}}, apply=True) == 2

    live = _rows(repo, "student_course_topic_elo", student, course_id)
    assert live == {topic: (1240.0, 90.0, "legacy_topic_row") for topic in NEW}
    assert course_rating([elo for elo, _, _ in live.values()]) == 1240.0
    flags = sql(
        repo,
        "SELECT approximate, legacy_source_key, reconciled_at FROM student_course_topic_elo"
        " WHERE user_id = ? AND course_id = ?",
        (student, course_id),
    )
    assert all(bool(f[0]) and OLD in f[1] and f[2] is not None for f in flags)
    # the other student's row already on a new topic is untouched
    assert _rows(repo, "student_course_topic_elo", other, course_id)[NEW[1]] == (
        1100.0,
        120.0,
        "practice",
    )
    archived = sql(
        repo,
        "SELECT topic, merged_into FROM student_course_topic_elo_archive"
        " WHERE user_id = ? AND course_id = ?",
        (student, course_id),
    )
    assert [(a[0], json.loads(a[1])) for a in archived] == [(OLD, NEW)]
    assert sql(repo, "SELECT COUNT(*) FROM attempts WHERE user_id = ?", (student,))[0][0] == 1


def test_spec008_rg_a_second_run_finds_nothing(repo):
    course_id, student, _ = _seeded(repo)
    repo.split_topic_ratings({course_id: {OLD: NEW}}, apply=True)
    after = _rows(repo, "student_course_topic_elo", student, course_id)
    assert repo.split_topic_ratings({course_id: {OLD: NEW}}, apply=True) == 0
    assert _rows(repo, "student_course_topic_elo", student, course_id) == after

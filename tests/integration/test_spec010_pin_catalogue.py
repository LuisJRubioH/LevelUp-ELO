"""Spec 010 FR-007 (task T004), passes on unchanged code: a Colegio student is offered no
University course."""


def test_spec010_a_colegio_student_is_offered_no_university_course(repo):
    university = {c["id"] for c in repo.get_available_courses_by_level("universidad")}
    colegio = {c["id"] for c in repo.get_available_courses_by_level("colegio")}

    assert university and colegio
    assert not university & colegio

"""
api/routers/universidad.py
==========================
Spec 010: the University level under `/api/universidad`.

Students (role student, level University — checked in the service):
  POST /universidad/enroll                                  redeem an invitation code
  GET  /universidad/courses                                 my courses
Teachers (role teacher, approved, not an observer; a course of another teacher is a 404):
  POST|GET /universidad/teacher/courses
  GET      /universidad/teacher/courses/{id}
  POST     /universidad/teacher/courses/{id}/invite/regenerate
  DELETE   /universidad/teacher/courses/{id}/invite
  GET      /universidad/teacher/courses/{id}/roster
  PATCH|DELETE /universidad/teacher/courses/{id}/roster/{user_id}
"""

from contextlib import contextmanager

from fastapi import APIRouter, HTTPException, Request, Response

from api.dependencies import RepoDep, refuse_observer, require_role
from api.rate_limit import limiter
from api.schemas.universidad import (
    CourseCreate,
    EnrollRequest,
    RosterEntry,
    StudentCodeUpdate,
    StudentCourse,
    TeacherCourse,
)
from src.application.services.univ_service import (
    UnivConflict,
    UnivForbidden,
    UnivInvalid,
    UnivNotFound,
    UnivService,
)

router = APIRouter(prefix="/universidad", tags=["universidad"])

Student = require_role("student")
Teacher = require_role("teacher")
_STATUS = {UnivNotFound: 404, UnivForbidden: 403, UnivInvalid: 422, UnivConflict: 409}


@contextmanager
def _refusals():
    try:
        yield
    except tuple(_STATUS) as exc:
        raise HTTPException(status_code=_STATUS[type(exc)], detail=exc.message) from None


# FR-052, per account: a whole classroom shares one address.
ENROLL_LIMIT = "10/minute"


@router.post("/enroll", response_model=StudentCourse)
@limiter.limit(ENROLL_LIMIT)
def enroll(request: Request, body: EnrollRequest, repo: RepoDep, user: dict = Student):
    with _refusals():
        return UnivService(repo).enroll(user["user_id"], body.code, body.student_code)


@router.get("/courses", response_model=list[StudentCourse])
def my_courses(repo: RepoDep, user: dict = Student):
    with _refusals():
        return UnivService(repo).student_courses(user["user_id"])


teacher = APIRouter(prefix="/teacher/courses", dependencies=[Teacher, refuse_observer])


@teacher.post("", response_model=TeacherCourse, status_code=201)
def create_course(body: CourseCreate, repo: RepoDep, user: dict = Teacher):
    with _refusals():
        return UnivService(repo).create_course(user["user_id"], body.code, body.name, body.term)


@teacher.get("", response_model=list[TeacherCourse])
def teacher_courses(repo: RepoDep, user: dict = Teacher):
    return UnivService(repo).teacher_courses(user["user_id"])


@teacher.get("/{course_id}", response_model=TeacherCourse)
def teacher_course(course_id: int, repo: RepoDep, user: dict = Teacher):
    with _refusals():
        return UnivService(repo).teacher_course(user["user_id"], course_id)


@teacher.post("/{course_id}/invite/regenerate", response_model=TeacherCourse)
def regenerate_code(course_id: int, repo: RepoDep, user: dict = Teacher):
    with _refusals():
        return UnivService(repo).regenerate_code(user["user_id"], course_id)


@teacher.delete("/{course_id}/invite", response_model=TeacherCourse)
def deactivate_code(course_id: int, repo: RepoDep, user: dict = Teacher):
    with _refusals():
        return UnivService(repo).deactivate_code(user["user_id"], course_id)


@teacher.get("/{course_id}/roster", response_model=list[RosterEntry])
def roster(course_id: int, repo: RepoDep, user: dict = Teacher):
    with _refusals():
        return UnivService(repo).roster(user["user_id"], course_id)


@teacher.patch("/{course_id}/roster/{student_id}", status_code=204)
def correct_student_code(
    course_id: int, student_id: int, body: StudentCodeUpdate, repo: RepoDep, user: dict = Teacher
):
    with _refusals():
        UnivService(repo).correct_student_code(
            user["user_id"], course_id, student_id, body.student_code
        )
    return Response(status_code=204)


@teacher.delete("/{course_id}/roster/{student_id}", status_code=204)
def remove_student(course_id: int, student_id: int, repo: RepoDep, user: dict = Teacher):
    with _refusals():
        UnivService(repo).remove_student(user["user_id"], course_id, student_id)
    return Response(status_code=204)


router.include_router(teacher)

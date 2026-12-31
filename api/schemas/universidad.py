"""Spec 010: the bodies and answers of `/api/universidad`."""

from pydantic import BaseModel, ConfigDict, Field


class CourseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(max_length=100)
    name: str = Field(max_length=500)
    term: str = Field(max_length=100)


class EnrollRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(max_length=40)
    student_code: str = Field(max_length=200)


class StudentCodeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    student_code: str = Field(max_length=200)


class StudentCourse(BaseModel):
    id: int
    code: str
    name: str
    term: str


class TeacherCourse(StudentCourse):
    invite_code: str | None


class RosterEntry(BaseModel):
    user_id: int
    display_name: str
    student_code: str
    enrolled_at: str
    duplicate_code: bool

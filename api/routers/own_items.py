"""
api/routers/own_items.py
========================
Spec 008 deliveries MB and MC (FR-170 … FR-177): a teacher's own question bank.

  GET    /teacher/my-items        → the teacher's questions, and the courses of their groups with
                                    each course's topics
  POST   /teacher/my-items        → a new question (multipart: `question` as JSON, `image`,
                                    and `option_images` for the options that are a new image)
  PUT    /teacher/my-items/{id}   → changes one no student has met yet
  DELETE /teacher/my-items/{id}   → takes one out of the bank; the exams already started keep it

A question belongs to who wrote it: no other teacher reads it, no practice, diagnostic or League
serves it (it is reserved, FR-035), and only its author's exams carry it.
"""

import uuid

from fastapi import APIRouter, File, Form, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, Field, ValidationError

from api.dependencies import CurrentUser, RepoDep, refuse_observer, require_role
from api.item_images import MAX_IMAGE_BYTES, image_token, read_upload, webp
from src.domain.bank.own_items import (
    DEFAULT_IMAGE_SIZE,
    MAX_OPTIONS,
    image_option,
    is_blank,
    missing,
    new_image,
    option_image,
    refusal,
)

router = APIRouter(
    prefix="/teacher/my-items",
    tags=["teacher"],
    dependencies=[require_role("teacher"), refuse_observer],
)

_NOT_YOURS = "Esa pregunta no está en tu banco."
_USED = "Esta pregunta ya salió en un examen. Crea una copia para cambiarla."
_UNDRAWN = "hay una fórmula que no se puede dibujar"
_BAD_IMAGE = "No pudimos leer la imagen. Prueba con un PNG, JPG o WebP de hasta 5 MB."


class OwnQuestion(BaseModel):
    """A question as its teacher writes it. `image_url` keeps an image already in their bank;
    a new one travels as the request's file."""

    course_id: str = Field(max_length=100)
    topic: str = Field(default="", max_length=200)
    content: str = ""
    options: list[str] = []
    correct_index: int | None = None
    difficulty: int = 1200
    image_url: str | None = None
    image_alt: str = ""
    image_size: str = DEFAULT_IMAGE_SIZE
    undrawn: bool = False  # the browser could not draw one of its formulas


def _question(raw: str) -> dict:
    try:
        # PostgreSQL stores no NUL character, and no keyboard writes one.
        return OwnQuestion.model_validate_json(raw.replace("\\u0000", "")).model_dump()
    except ValidationError:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "La pregunta no llegó completa."
        ) from None


def _courses(repo, user: dict, own: list[dict]) -> list[dict]:
    """The courses of the teacher's groups, and those their questions are already in."""
    names = {
        g["course_id"]: g["course_name"]
        for g in repo.get_groups_by_teacher(user["user_id"])
        if g["course_id"]
    }
    rest = {q["course_id"] for q in own} - set(names)
    if rest:
        for course in repo.get_courses():
            if course["id"] in rest:
                names[course["id"]] = course["name"]
    return [
        {"id": course_id, "name": name, "topics": repo.list_course_topics(course_id)}
        for course_id, name in sorted(names.items(), key=lambda pair: pair[1])
    ]


def _entry(question: dict, uses: list[dict]) -> dict:
    """A question as its teacher reads it: what it lacks, the exams that carry it, those nobody
    has started — they keep it from being deleted (FR-177) — and whether a student has already
    met it."""
    carrying = [t for t in uses if question["id"] in t["item_ids"]]
    lacks = missing(question)
    if question["draft"] and not lacks:
        lacks = [_UNDRAWN]  # only the browser can tell, so it is not worked out again here
    return {
        **question,
        "missing": lacks,
        "exams": [t["title"] for t in carrying if not t["archived"]],
        "held_by": [t["title"] for t in carrying if not t["archived"] and not t["started"]],
        "used": any(t["started"] for t in carrying),
    }


def _find(repo, user: dict, item_id: str) -> tuple[dict, list[dict]]:
    own = repo.list_own_items(user["user_id"])
    question = next((q for q in own if q["id"] == item_id), None)
    if question is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, _NOT_YOURS)
    return _entry(question, repo.list_template_item_uses(user["user_id"])), own


def _stored(upload: UploadFile) -> tuple[str, str, bytes]:
    """(token, content type, bytes) of a new image, as the bank keeps it."""
    data = webp(read_upload(upload, MAX_IMAGE_BYTES, "La imagen pasa de 5 MB."), on_white=True)
    if data is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, _BAD_IMAGE)
    return image_token(data), "image/webp", data


def _take_option_images(question: dict, uploads: list[UploadFile], own: list[dict]) -> list[tuple]:
    """FR-176: gives each option that is a new image its address and returns those images; an
    address already written must be an image of this teacher's bank."""
    if len(uploads) > MAX_OPTIONS:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, _BAD_IMAGE)
    kept = {q["image_url"] for q in own}
    kept |= {image[1] for q in own for image in map(option_image, q["options"]) if image}
    images = [_stored(upload) for upload in uploads]
    options = []
    for option in question["options"]:
        fresh, known = new_image(option), option_image(option)
        if (fresh and fresh[1] >= len(images)) or (known and known[1] not in kept):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, _BAD_IMAGE)
        if fresh:
            option = image_option(fresh[0], f"api/item-images/{images[fresh[1]][0]}")
        options.append(option)
    question["options"] = options
    return images


def _save(
    repo,
    user: dict,
    raw: str,
    image: UploadFile | None,
    option_images: list[UploadFile],
    current: dict | None,
    own: list[dict],
) -> dict:
    """Checks and stores a question; an incomplete one is kept as a draft (FR-171)."""
    question = _question(raw)
    course = next((c for c in _courses(repo, user, own) if c["id"] == question["course_id"]), None)
    if course is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "Elige una materia de tus grupos."
        )
    images = _take_option_images(question, option_images, own)
    problem = refusal(question, course["topics"])
    if problem is None and is_blank(question) and image is None and not question["image_url"]:
        problem = "Escribe el enunciado antes de guardar."
    if problem is None and question["image_url"] not in {None, *(q["image_url"] for q in own)}:
        problem = _BAD_IMAGE
    if problem:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, problem)

    lacks = missing(question)
    if question.pop("undrawn") and not lacks:
        lacks = [_UNDRAWN]
    if current and current["exams"]:
        title = current["exams"][0]
        if lacks:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Está en el examen «{title}», así que no puede quedar incompleta: {lacks[0]}.",
            )
        if question["course_id"] != current["course_id"]:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Está en el examen «{title}»: quítala de ahí antes de cambiarle la materia.",
            )

    if image is not None:
        images.append(_stored(image))
        question["image_url"] = f"api/item-images/{images[-1][0]}"
    if not question["image_url"]:
        question["image_alt"], question["image_size"] = "", DEFAULT_IMAGE_SIZE

    options = [option.strip() for option in question["options"]]
    correct = question["correct_index"]
    item = {
        **question,
        "id": current["id"] if current else f"DOC-{uuid.uuid4().hex[:16]}",
        "content": question["content"].strip(),
        "options": options,
        "correct_option": options[correct] if correct is not None else "",
        "image_alt": question["image_alt"].strip() or None,
        "draft": bool(lacks),
    }
    if not repo.save_own_item(user["user_id"], item, images, create=current is None):
        raise HTTPException(status.HTTP_404_NOT_FOUND, _NOT_YOURS)
    return _find(repo, user, item["id"])[0]


@router.get("")
def my_items(user: CurrentUser, repo: RepoDep):
    """FR-170: the teacher's bank — every question with its key, what a draft lacks and the exams
    that carry it — and the courses they may write for."""
    own = repo.list_own_items(user["user_id"])
    uses = repo.list_template_item_uses(user["user_id"])
    return {"courses": _courses(repo, user, own), "items": [_entry(q, uses) for q in own]}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_my_item(
    user: CurrentUser,
    repo: RepoDep,
    question: str = Form(max_length=20_000),
    image: UploadFile | None = File(None),
    option_images: list[UploadFile] = File([]),
):
    """FR-170, FR-171, FR-173: a new question; an incomplete one is kept as a draft."""
    own = repo.list_own_items(user["user_id"])
    return _save(repo, user, question, image, option_images, None, own)


@router.put("/{item_id}")
def update_my_item(
    item_id: str,
    user: CurrentUser,
    repo: RepoDep,
    question: str = Form(max_length=20_000),
    image: UploadFile | None = File(None),
    option_images: list[UploadFile] = File([]),
):
    """FR-174: changes a question of the teacher's, unless a student has already met it."""
    current, own = _find(repo, user, item_id)
    if current["used"]:
        raise HTTPException(status.HTTP_409_CONFLICT, _USED)
    return _save(repo, user, question, image, option_images, current, own)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_item(item_id: str, user: CurrentUser, repo: RepoDep):
    """FR-174, FR-177: takes a question out of the bank. One in an exam nobody has started stays:
    the teacher takes it out of that exam first. An exam already started keeps it, and its
    results."""
    current, _ = _find(repo, user, item_id)
    if current["held_by"]:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Está en el examen «{current['held_by'][0]}»: quítala de ahí o archiva el examen.",
        )
    if not repo.retire_own_item(user["user_id"], item_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, _NOT_YOURS)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

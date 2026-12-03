"""
api/routers/item_import.py
==========================
Spec 008 delivery IM (FR-050 … FR-055): the olympiad's unseen questions, imported by the admin.

  POST /admin/items/import                  → each question's result; with `apply=true` and no
                                              error, the new ones are stored (reserved)
  GET  /admin/items/imported                → every imported question, never its answer
  PUT  /admin/items/imported/{id}/retired   → retires an imported question, or serves it again
  GET  /item-images/{token}                 → an imported question's image (public, like the
                                              bank's `/items/images`: an <img> sends no token)

The file and the images are read in memory and never kept as sent: each image is stored once,
converted to WebP (D6), under a token derived from its content.
"""

import hashlib
import io
import json
import posixpath
import re

from fastapi import APIRouter, File, Form, HTTPException, Response, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel

from api.dependencies import CurrentUser, RepoDep, require_role
from src.domain.bank.catalogue import COURSES
from src.domain.bank.item_import import CREATE, ERROR, EXISTS, MAX_ITEMS, file_items, import_plan
from src.domain.bank.olympiad import olympiad_grade, olympiad_name

router = APIRouter(prefix="/admin/items", tags=["admin"], dependencies=[require_role("admin")])
public_router = APIRouter(tags=["items"])

MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGES = 400
MAX_IMAGE_PIXELS = 25_000_000
MAX_SIDE = 1600  # px: a statement's figure, never a poster
WEBP_QUALITY = 90  # D6
_TOKEN = re.compile(r"^[0-9a-f]{32}$")


def _read(upload: UploadFile, limit: int, too_large: str) -> bytes:
    data = upload.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, too_large)
    return data


def _webp(data: bytes) -> bytes | None:
    """The image as WebP, at most MAX_SIDE on its longer side; None when it cannot be read."""
    try:
        with Image.open(io.BytesIO(data)) as image:
            if image.width * image.height > MAX_IMAGE_PIXELS:
                return None
            image = ImageOps.exif_transpose(image)
            image.thumbnail((MAX_SIDE, MAX_SIDE))
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA" if "transparency" in image.info else "RGB")
            out = io.BytesIO()
            image.save(out, "WEBP", quality=WEBP_QUALITY, method=4)
            return out.getvalue()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return None


def _images(uploads: list[UploadFile]) -> tuple[dict, set[str]]:
    """{file name: (token, content type, WebP bytes)} for those that could be read, and the names
    of those that could not."""
    if len(uploads) > MAX_IMAGES:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"Se admiten hasta {MAX_IMAGES} imágenes."
        )
    read, unreadable = {}, set()
    for upload in uploads:
        name = posixpath.basename((upload.filename or "").replace("\\", "/"))
        if not name:
            continue
        webp = _webp(_read(upload, MAX_IMAGE_BYTES, f"La imagen «{name}» pasa de 5 MB."))
        if webp is None:
            unreadable.add(name)
        else:
            read[name] = (hashlib.sha256(webp).hexdigest()[:32], "image/webp", webp)
    return read, unreadable


def _course_name(course_id: str) -> str:
    grade = olympiad_grade(course_id)
    if grade:
        return olympiad_name(grade)
    return COURSES.get(course_id, ("", course_id))[1]


@router.post("/import")
def import_items(
    user: CurrentUser,
    repo: RepoDep,
    file: UploadFile = File(...),
    images: list[UploadFile] = File([]),
    apply: bool = Form(False),
):
    """FR-050 … FR-053: reads the committee's JSON file and the images it names; answers one row
    per question (`create`, `exists`, `error` with the reason) and the counts. With `apply` and
    no error, stores the new questions in one transaction — reserved for templates, in the
    olympiad course of their grade — and answers how many were stored. Importing the same file
    again stores nothing."""
    data = _read(file, MAX_FILE_BYTES, "El archivo pasa de 5 MB.")
    try:
        parsed = json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "El archivo no es un JSON válido en UTF-8."
        ) from None
    raw = file_items(parsed)
    if raw is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "El archivo debe ser una lista de preguntas, o un objeto con la lista en «items».",
        )
    if not raw:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "El archivo no trae preguntas.")
    if len(raw) > MAX_ITEMS:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"Se admiten hasta {MAX_ITEMS} preguntas por archivo.",
        )
    read, unreadable = _images(images)
    plan = import_plan(raw, set(read), set(), unreadable)
    existing = repo.existing_item_ids([r["id"] for r in plan if r.get("id")])
    plan = import_plan(raw, set(read), existing, unreadable)
    counts = {kind: sum(1 for r in plan if r["result"] == kind) for kind in (CREATE, EXISTS, ERROR)}
    stored = None
    if apply:
        if counts[ERROR]:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT,
                "Hay preguntas con errores: corrígelas en el archivo y vuelve a revisarlo.",
            )
        stored = repo.import_reserved_items(
            user["user_id"], [r["item"] for r in plan if r["result"] == CREATE], read
        )
    used = {r["item"]["image"] for r in plan if r.get("item") and r["item"]["image"]}
    return {
        "rows": [
            {
                **{k: v for k, v in r.items() if k != "item"},
                "course": _course_name(r["item"]["course_id"]) if r.get("item") else None,
            }
            for r in plan
        ],
        "counts": counts,
        "unused_images": sorted(set(read) - used),
        "stored": stored,
    }


@router.get("/imported")
def imported_items(user: CurrentUser, repo: RepoDep):
    """FR-055: every imported question — its course, topic, statement, difficulty and image —
    never its correct option."""
    return {
        "items": [
            {**item, "course": _course_name(item["course_id"])}
            for item in repo.list_imported_items()
        ]
    }


class RetiredRequest(BaseModel):
    retired: bool


@router.put("/imported/{item_id}/retired", status_code=status.HTTP_204_NO_CONTENT)
def set_retired(item_id: str, body: RetiredRequest, user: CurrentUser, repo: RepoDep):
    """FR-055: an imported question with a mistake is retired (no new template nor attempt
    serves it; its history stays, FR-030), or served again."""
    if not repo.set_imported_item_retired(item_id, body.retired):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No es una pregunta importada.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_router.get("/item-images/{token}")
def item_image(token: str, repo: RepoDep):
    """FR-054: an imported question's image by its token, cacheable for good (the token is its
    content's hash, so it never changes). No rate limit: a whole room answers the final from one
    network address."""
    if not _TOKEN.match(token):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Imagen no encontrada.")
    image = repo.get_imported_item_image(token)
    if image is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Imagen no encontrada.")
    return Response(
        content=image["data"],
        media_type=image["content_type"],
        headers={"Cache-Control": "public, max-age=31536000, immutable"},
    )

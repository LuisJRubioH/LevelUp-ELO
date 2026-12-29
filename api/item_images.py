"""
A question's image as the API keeps it (spec 008, deliveries IM and MB): read in memory with a
size limit, converted to WebP (D6) and named by a token derived from its content.
"""

import hashlib
import io

from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
MAX_SIDE = 1600  # px: a statement's figure, never a poster
WEBP_QUALITY = 90  # D6


def read_upload(upload: UploadFile, limit: int, too_large: str) -> bytes:
    data = upload.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, too_large)
    return data


def webp(data: bytes, on_white: bool = False) -> bytes | None:
    """The image as WebP, at most MAX_SIDE on its longer side; None when it cannot be read.
    `on_white` lays a transparent one on white: black lines would vanish on a dark card."""
    try:
        with Image.open(io.BytesIO(data)) as image:
            if image.width * image.height > MAX_IMAGE_PIXELS:
                return None
            image = ImageOps.exif_transpose(image)
            image.thumbnail((MAX_SIDE, MAX_SIDE))
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA" if "transparency" in image.info else "RGB")
            if on_white and image.mode == "RGBA":
                paper = Image.new("RGB", image.size, "white")
                paper.paste(image, mask=image.getchannel("A"))
                image = paper
            out = io.BytesIO()
            image.save(out, "WEBP", quality=WEBP_QUALITY, method=4)
            return out.getvalue()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        return None


def image_token(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:32]

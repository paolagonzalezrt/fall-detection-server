from pathlib import Path
from uuid import UUID

from fastapi import HTTPException, UploadFile

from app.config import INCIDENTS_DIR, MAX_IMAGE_SIZE


async def save_evidence(event_id: str, image: UploadFile) -> Path:
    try:
        UUID(event_id)
    except ValueError:
        raise HTTPException(400, "Invalid event ID")

    if image.content_type not in ("image/jpeg", "image/jpg"):
        raise HTTPException(415, "Only JPEG images are supported")

    content = await image.read(MAX_IMAGE_SIZE + 1)

    if not content:
        raise HTTPException(400, "Empty image")

    if len(content) > MAX_IMAGE_SIZE:
        raise HTTPException(413, "Image exceeds the maximum allowed size")

    if not content.startswith(b"\xff\xd8\xff"):
        raise HTTPException(400, "Invalid JPEG image")

    image_path = INCIDENTS_DIR / f"{event_id}.jpg"

    image_path.write_bytes(content)

    return image_path
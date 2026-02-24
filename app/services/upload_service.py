import hashlib
from pathlib import Path

from fastapi import UploadFile
from PIL import Image as PILImage
from sqlalchemy.orm import Session

from app.config import settings
from app.models.image import Image


ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VALID_ANGLES = {
    "front", "rear", "left", "right",
    "front_left", "front_right", "rear_left", "rear_right",
}


def validate_file(file: UploadFile) -> str | None:
    if not file.filename:
        return "No filename provided"
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return f"Invalid file type: {ext}. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
    return None


async def save_upload(
    db: Session,
    inspection_id: int,
    file: UploadFile,
    angle: str,
) -> Image:
    if angle not in VALID_ANGLES:
        angle = "unknown"

    content = await file.read()
    file_hash = hashlib.sha256(content).hexdigest()

    upload_dir = Path(settings.UPLOAD_DIR) / str(inspection_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename).suffix.lower() if file.filename else ".jpg"
    filename = f"{angle}_{file_hash[:8]}{ext}"
    filepath = upload_dir / filename

    filepath.write_bytes(content)

    try:
        with PILImage.open(filepath) as img:
            width, height = img.size
    except Exception:
        width, height = 0, 0

    image = Image(
        inspection_id=inspection_id,
        angle=angle,
        storage_path=str(filepath),
        file_hash=file_hash,
        width=width,
        height=height,
    )
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


def get_images_for_inspection(db: Session, inspection_id: int) -> list[Image]:
    return db.query(Image).filter(Image.inspection_id == inspection_id).all()

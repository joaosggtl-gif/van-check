from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.image import ImageResponse
from app.services import inspection_service, upload_service

router = APIRouter(tags=["upload"])


@router.post("/inspections/{inspection_id}/upload", response_model=list[ImageResponse])
async def upload_images(
    inspection_id: int,
    files: list[UploadFile],
    angles: str = "",
    db: Session = Depends(get_db),
):
    inspection = inspection_service.get_inspection(db, inspection_id)
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    angle_list = [a.strip() for a in angles.split(",") if a.strip()] if angles else []

    results = []
    for i, file in enumerate(files):
        error = upload_service.validate_file(file)
        if error:
            raise HTTPException(status_code=400, detail=error)

        angle = angle_list[i] if i < len(angle_list) else "unknown"
        image = await upload_service.save_upload(db, inspection_id, file, angle)
        results.append(image)

    return results

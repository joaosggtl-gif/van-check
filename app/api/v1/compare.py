import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, get_db
from app.models.damage import Damage
from app.models.image import Image
from app.schemas.damage import ComparisonResult, DamageResponse
from app.services import comparison_service, inspection_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["compare"])


def _run_comparison_bg(inspection_id: int):
    db = SessionLocal()
    try:
        comparison_service.run_comparison(db, inspection_id)
    except Exception:
        logger.exception("Comparison failed for inspection %d", inspection_id)
        inspection_service.update_inspection_status(db, inspection_id, "failed")
    finally:
        db.close()


@router.post("/inspections/{inspection_id}/compare")
def trigger_comparison(
    inspection_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    inspection = inspection_service.get_inspection(db, inspection_id)
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    if inspection.status == "processing":
        raise HTTPException(status_code=409, detail="Comparison already in progress")

    background_tasks.add_task(_run_comparison_bg, inspection_id)
    return {"detail": "Comparison started", "inspection_id": inspection_id}


@router.post("/inspections/{inspection_id}/redo")
def redo_inspection(inspection_id: int, db: Session = Depends(get_db)):
    inspection = inspection_service.get_inspection(db, inspection_id)
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")
    if inspection.status not in ("completed", "failed"):
        raise HTTPException(
            status_code=409,
            detail="Can only redo completed or failed inspections",
        )
    inspection_service.redo_inspection(db, inspection_id)
    return {"detail": "Inspection reset to pending", "inspection_id": inspection_id}


@router.get("/inspections/{inspection_id}/results", response_model=ComparisonResult)
def get_comparison_results(inspection_id: int, db: Session = Depends(get_db)):
    inspection = inspection_service.get_inspection(db, inspection_id)
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    damages = db.query(Damage).filter(Damage.inspection_id == inspection_id).all()
    images = db.query(Image).filter(Image.inspection_id == inspection_id).all()
    annotated = [img.annotated_path for img in images if img.annotated_path]

    damage_responses = [DamageResponse.model_validate(d) for d in damages]
    new_count = sum(1 for d in damages if d.is_new)

    return ComparisonResult(
        inspection_id=inspection_id,
        vehicle_id=inspection.vehicle_id,
        total_damages=len(damages),
        new_damages=new_count,
        existing_damages=len(damages) - new_count,
        damages=damage_responses,
        annotated_images=annotated,
    )

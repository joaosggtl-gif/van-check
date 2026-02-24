import shutil
from pathlib import Path

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.damage import Damage
from app.models.image import Image
from app.models.inspection import Inspection
from app.schemas.inspection import InspectionCreate

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


def create_inspection(db: Session, vehicle_id: int, data: InspectionCreate) -> Inspection:
    inspection = Inspection(vehicle_id=vehicle_id, **data.model_dump())
    db.add(inspection)
    db.commit()
    db.refresh(inspection)
    return inspection


def get_inspection(db: Session, inspection_id: int) -> Inspection | None:
    return db.query(Inspection).filter(Inspection.id == inspection_id).first()


def get_inspections_for_vehicle(db: Session, vehicle_id: int) -> list[Inspection]:
    return (
        db.query(Inspection)
        .filter(Inspection.vehicle_id == vehicle_id)
        .order_by(Inspection.created_at.desc())
        .all()
    )


def get_previous_inspection(
    db: Session, vehicle_id: int, current_inspection_id: int
) -> Inspection | None:
    return (
        db.query(Inspection)
        .filter(
            Inspection.vehicle_id == vehicle_id,
            Inspection.id < current_inspection_id,
            Inspection.status == "completed",
        )
        .order_by(Inspection.created_at.desc())
        .first()
    )


def update_inspection_status(db: Session, inspection_id: int, status: str) -> Inspection | None:
    inspection = get_inspection(db, inspection_id)
    if not inspection:
        return None
    inspection.status = status
    db.commit()
    db.refresh(inspection)
    return inspection


def redo_inspection(db: Session, inspection_id: int) -> Inspection:
    inspection = get_inspection(db, inspection_id)
    if not inspection:
        raise ValueError("Inspection not found")
    if inspection.status not in ("completed", "failed"):
        raise ValueError("Can only redo completed or failed inspections")

    # Delete all damage records
    db.query(Damage).filter(Damage.inspection_id == inspection_id).delete()

    # Clear annotated_path on all images
    db.query(Image).filter(Image.inspection_id == inspection_id).update(
        {"annotated_path": None}
    )

    # Delete annotated image files from disk
    annotated_dir = DATA_DIR / "annotated" / str(inspection_id)
    if annotated_dir.exists():
        shutil.rmtree(annotated_dir)

    # Reset status
    inspection.status = "pending"
    db.commit()
    db.refresh(inspection)
    return inspection


def get_inspection_with_counts(db: Session, inspection_id: int) -> dict | None:
    inspection = get_inspection(db, inspection_id)
    if not inspection:
        return None
    image_count = db.query(func.count(Image.id)).filter(
        Image.inspection_id == inspection_id
    ).scalar()
    damage_count = db.query(func.count(Damage.id)).filter(
        Damage.inspection_id == inspection_id
    ).scalar()
    new_damage_count = db.query(func.count(Damage.id)).filter(
        Damage.inspection_id == inspection_id, Damage.is_new == True  # noqa: E712
    ).scalar()
    return {
        "id": inspection.id,
        "vehicle_id": inspection.vehicle_id,
        "inspector_name": inspection.inspector_name,
        "status": inspection.status,
        "notes": inspection.notes,
        "created_at": inspection.created_at,
        "updated_at": inspection.updated_at,
        "image_count": image_count or 0,
        "damage_count": damage_count or 0,
        "new_damage_count": new_damage_count or 0,
    }

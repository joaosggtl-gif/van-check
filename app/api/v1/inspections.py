from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.inspection import InspectionCreate, InspectionResponse
from app.services import inspection_service, vehicle_service

router = APIRouter(tags=["inspections"])


@router.post("/vehicles/{vehicle_id}/inspections", response_model=InspectionResponse)
def create_inspection(
    vehicle_id: int, data: InspectionCreate, db: Session = Depends(get_db)
):
    vehicle = vehicle_service.get_vehicle(db, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    inspection = inspection_service.create_inspection(db, vehicle_id, data)
    info = inspection_service.get_inspection_with_counts(db, inspection.id)
    return info


@router.get("/vehicles/{vehicle_id}/inspections", response_model=list[InspectionResponse])
def list_inspections(vehicle_id: int, db: Session = Depends(get_db)):
    inspections = inspection_service.get_inspections_for_vehicle(db, vehicle_id)
    result = []
    for insp in inspections:
        info = inspection_service.get_inspection_with_counts(db, insp.id)
        if info:
            result.append(info)
    return result


@router.get("/inspections/{inspection_id}", response_model=InspectionResponse)
def get_inspection(inspection_id: int, db: Session = Depends(get_db)):
    info = inspection_service.get_inspection_with_counts(db, inspection_id)
    if not info:
        raise HTTPException(status_code=404, detail="Inspection not found")
    return info

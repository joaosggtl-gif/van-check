from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.vehicle import VehicleCreate, VehicleResponse, VehicleUpdate
from app.services import vehicle_service

router = APIRouter(tags=["vehicles"])


@router.post("/vehicles", response_model=VehicleResponse)
def create_vehicle(data: VehicleCreate, db: Session = Depends(get_db)):
    vehicle = vehicle_service.create_vehicle(db, data)
    info = vehicle_service.get_vehicle_with_counts(db, vehicle.id)
    return info


@router.get("/vehicles", response_model=list[VehicleResponse])
def list_vehicles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    vehicles = vehicle_service.get_vehicles(db, skip, limit)
    result = []
    for v in vehicles:
        info = vehicle_service.get_vehicle_with_counts(db, v.id)
        if info:
            result.append(info)
    return result


@router.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    info = vehicle_service.get_vehicle_with_counts(db, vehicle_id)
    if not info:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return info


@router.put("/vehicles/{vehicle_id}", response_model=VehicleResponse)
def update_vehicle(vehicle_id: int, data: VehicleUpdate, db: Session = Depends(get_db)):
    vehicle = vehicle_service.update_vehicle(db, vehicle_id, data)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    info = vehicle_service.get_vehicle_with_counts(db, vehicle.id)
    return info


@router.delete("/vehicles/{vehicle_id}")
def delete_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    if not vehicle_service.delete_vehicle(db, vehicle_id):
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return {"detail": "Vehicle deleted"}

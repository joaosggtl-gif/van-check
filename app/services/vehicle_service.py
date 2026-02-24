from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.inspection import Inspection
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleUpdate


def create_vehicle(db: Session, data: VehicleCreate) -> Vehicle:
    vehicle = Vehicle(**data.model_dump())
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


def get_vehicle(db: Session, vehicle_id: int) -> Vehicle | None:
    return db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()


def get_vehicles(db: Session, skip: int = 0, limit: int = 100) -> list[Vehicle]:
    return db.query(Vehicle).offset(skip).limit(limit).all()


def update_vehicle(db: Session, vehicle_id: int, data: VehicleUpdate) -> Vehicle | None:
    vehicle = get_vehicle(db, vehicle_id)
    if not vehicle:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(vehicle, key, value)
    db.commit()
    db.refresh(vehicle)
    return vehicle


def delete_vehicle(db: Session, vehicle_id: int) -> bool:
    vehicle = get_vehicle(db, vehicle_id)
    if not vehicle:
        return False
    db.delete(vehicle)
    db.commit()
    return True


def get_vehicle_with_counts(db: Session, vehicle_id: int) -> dict | None:
    vehicle = get_vehicle(db, vehicle_id)
    if not vehicle:
        return None
    count = db.query(func.count(Inspection.id)).filter(
        Inspection.vehicle_id == vehicle_id
    ).scalar()
    return {
        "id": vehicle.id,
        "name": vehicle.name,
        "plate_number": vehicle.plate_number,
        "make": vehicle.make,
        "model": vehicle.model,
        "year": vehicle.year,
        "status": vehicle.status,
        "created_at": vehicle.created_at,
        "updated_at": vehicle.updated_at,
        "inspection_count": count or 0,
    }

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.damage import Damage
from app.models.inspection import Inspection
from app.models.vehicle import Vehicle
from app.schemas.dashboard import DashboardStats

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/stats", response_model=DashboardStats)
def get_stats(db: Session = Depends(get_db)):
    total_vehicles = db.query(func.count(Vehicle.id)).scalar() or 0
    total_inspections = db.query(func.count(Inspection.id)).scalar() or 0
    total_damages = db.query(func.count(Damage.id)).scalar() or 0

    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    new_damages_30d = (
        db.query(func.count(Damage.id))
        .filter(Damage.is_new == True, Damage.created_at >= thirty_days_ago)  # noqa: E712
        .scalar()
        or 0
    )

    vehicle_statuses = (
        db.query(Vehicle.status, func.count(Vehicle.id)).group_by(Vehicle.status).all()
    )
    vehicles_by_status = {status: count for status, count in vehicle_statuses}

    damage_types = (
        db.query(Damage.damage_type, func.count(Damage.id)).group_by(Damage.damage_type).all()
    )
    damage_type_counts = {dtype: count for dtype, count in damage_types}

    recent = (
        db.query(Inspection).order_by(Inspection.created_at.desc()).limit(10).all()
    )
    recent_inspections = []
    for insp in recent:
        vehicle = db.query(Vehicle).filter(Vehicle.id == insp.vehicle_id).first()
        damage_count = (
            db.query(func.count(Damage.id))
            .filter(Damage.inspection_id == insp.id)
            .scalar()
            or 0
        )
        recent_inspections.append({
            "id": insp.id,
            "vehicle_name": vehicle.name if vehicle else "Unknown",
            "status": insp.status,
            "date": insp.created_at.isoformat(),
            "damage_count": damage_count,
        })

    return DashboardStats(
        total_vehicles=total_vehicles,
        total_inspections=total_inspections,
        total_damages=total_damages,
        new_damages_last_30_days=new_damages_30d,
        vehicles_by_status=vehicles_by_status,
        damage_type_counts=damage_type_counts,
        recent_inspections=recent_inspections,
    )

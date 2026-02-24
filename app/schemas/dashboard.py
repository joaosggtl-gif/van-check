from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_vehicles: int
    total_inspections: int
    total_damages: int
    new_damages_last_30_days: int
    vehicles_by_status: dict[str, int]
    damage_type_counts: dict[str, int]
    recent_inspections: list[dict]

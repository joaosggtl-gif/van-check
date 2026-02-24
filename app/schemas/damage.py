from datetime import datetime

from pydantic import BaseModel


class DamageResponse(BaseModel):
    id: int
    inspection_id: int
    image_id: int
    damage_type: str
    is_new: bool
    severity: str
    confidence: float
    bbox_x1: float
    bbox_y1: float
    bbox_x2: float
    bbox_y2: float
    location_description: str
    matched_previous_damage_id: int | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ComparisonResult(BaseModel):
    inspection_id: int
    vehicle_id: int
    total_damages: int
    new_damages: int
    existing_damages: int
    damages: list[DamageResponse]
    annotated_images: list[str]

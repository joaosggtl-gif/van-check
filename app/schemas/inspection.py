from datetime import datetime

from pydantic import BaseModel


class InspectionCreate(BaseModel):
    inspector_name: str = ""
    notes: str = ""


class InspectionResponse(BaseModel):
    id: int
    vehicle_id: int
    inspector_name: str
    status: str
    notes: str
    created_at: datetime
    updated_at: datetime
    image_count: int = 0
    damage_count: int = 0
    new_damage_count: int = 0

    model_config = {"from_attributes": True}

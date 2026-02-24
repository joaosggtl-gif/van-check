from datetime import datetime

from pydantic import BaseModel


class VehicleCreate(BaseModel):
    name: str
    plate_number: str
    make: str = ""
    model: str = ""
    year: int | None = None


class VehicleUpdate(BaseModel):
    name: str | None = None
    plate_number: str | None = None
    make: str | None = None
    model: str | None = None
    year: int | None = None
    status: str | None = None


class VehicleResponse(BaseModel):
    id: int
    name: str
    plate_number: str
    make: str
    model: str
    year: int | None
    status: str
    created_at: datetime
    updated_at: datetime
    inspection_count: int = 0

    model_config = {"from_attributes": True}

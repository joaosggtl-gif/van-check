from datetime import datetime

from pydantic import BaseModel


class ImageResponse(BaseModel):
    id: int
    inspection_id: int
    angle: str
    storage_path: str
    annotated_path: str
    file_hash: str
    width: int
    height: int
    created_at: datetime

    model_config = {"from_attributes": True}

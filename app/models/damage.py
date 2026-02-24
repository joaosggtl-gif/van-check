from datetime import datetime

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Damage(Base):
    __tablename__ = "damages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    inspection_id: Mapped[int] = mapped_column(ForeignKey("inspections.id"), index=True)
    image_id: Mapped[int] = mapped_column(ForeignKey("images.id"), index=True)
    damage_type: Mapped[str] = mapped_column(String(50))
    is_new: Mapped[bool] = mapped_column(default=True)
    severity: Mapped[str] = mapped_column(String(20), default="minor")
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    bbox_x1: Mapped[float] = mapped_column(Float, default=0.0)
    bbox_y1: Mapped[float] = mapped_column(Float, default=0.0)
    bbox_x2: Mapped[float] = mapped_column(Float, default=0.0)
    bbox_y2: Mapped[float] = mapped_column(Float, default=0.0)
    location_description: Mapped[str] = mapped_column(String(255), default="")
    matched_previous_damage_id: Mapped[int | None] = mapped_column(default=None)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    inspection: Mapped["Inspection"] = relationship(back_populates="damages")  # noqa: F821
    image: Mapped["Image"] = relationship(back_populates="damages")  # noqa: F821

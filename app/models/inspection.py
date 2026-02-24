from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Inspection(Base):
    __tablename__ = "inspections"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"), index=True)
    inspector_name: Mapped[str] = mapped_column(String(255), default="")
    status: Mapped[str] = mapped_column(String(20), default="pending")
    notes: Mapped[str] = mapped_column(String(1000), default="")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

    vehicle: Mapped["Vehicle"] = relationship(back_populates="inspections")  # noqa: F821
    images: Mapped[list["Image"]] = relationship(  # noqa: F821
        back_populates="inspection", cascade="all, delete-orphan"
    )
    damages: Mapped[list["Damage"]] = relationship(  # noqa: F821
        back_populates="inspection", cascade="all, delete-orphan"
    )

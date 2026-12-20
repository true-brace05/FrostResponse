"""Field domain model - SQLAlchemy 2.x Mapped style."""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Float,
    Index,
    String,
    UUID,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base


class Field(Base):
    __tablename__ = "field"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    farmer_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(nullable=True)
    area_hectares: Mapped[float | None] = mapped_column(nullable=True)
    center_latitude: Mapped[float | None] = mapped_column(nullable=True)
    center_longitude: Mapped[float | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=False)

    farmer = relationship("Farmer", back_populates="fields", lazy="selectin")
    field_seasons = relationship("FieldSeason", back_populates="field", lazy="selectin")
    weather_records = relationship("WeatherRecord", back_populates="field", lazy="selectin")
    action_items = relationship("ActionItem", back_populates="field", lazy="selectin")
    notifications = relationship("Notification", back_populates="field", lazy="selectin")

    __table_args__ = (
        Index("ix_field_farmer_id", "farmer_id"),
        Index("ix_field_center_lat", "center_latitude"),
        Index("ix_field_center_lon", "center_longitude"),
        CheckConstraint(
            "center_latitude IS NULL OR (center_latitude >= -90 AND center_latitude <= 90)",
            name="ck_field_latitude_range",
        ),
        CheckConstraint(
            "center_longitude IS NULL OR (center_longitude >= -180 AND center_longitude <= 180)",
            name="ck_field_longitude_range",
        ),
        CheckConstraint(
            "area_hectares IS NULL OR area_hectares > 0",
            name="ck_field_area_positive",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Field id={self.id} name={self.name} "
            f"farmer_id={self.farmer_id} area_hectares={self.area_hectares}>"
        )
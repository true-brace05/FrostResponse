"""WeatherRecord domain model - SQLAlchemy 2.x Mapped style."""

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


class WeatherRecord(Base):
    __tablename__ = "weather_record"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    field_season_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False
    )
    recorded_at: Mapped[datetime] = mapped_column(nullable=False)
    temperature_celsius: Mapped[float] = mapped_column(nullable=False)
    relative_humidity_percent: Mapped[int] = mapped_column(nullable=False)
    rainfall_mm: Mapped[float | None] = mapped_column(nullable=True)
    dew_point_celsius: Mapped[float | None] = mapped_column(nullable=True)
    wind_speed_m_s: Mapped[float | None] = mapped_column(nullable=True)
    wind_direction_deg: Mapped[int | None] = mapped_column(nullable=True)
    atmospheric_hpa: Mapped[int | None] = mapped_column(nullable=True)

    field_season = relationship("FieldSeason", back_populates="weather_records", lazy="selectin")

    __table_args__ = (
        Index("ix_weatherrecord_field_season_id", "field_season_id"),
        Index("ix_weatherrecord_recorded_at", "recorded_at"),
        CheckConstraint(
            "relative_humidity_percent BETWEEN 0 AND 100",
            name="ck_weatherrecord_humidity_range",
        ),
        CheckConstraint(
            "temperature_celsius >= -50",
            name="ck_weatherrecord_temp_range",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<WeatherRecord id={self.id} field_season_id={self.field_season_id} "
            f"recorded_at={self.recorded_at} temp={self.temperature_celsius}>"
        )
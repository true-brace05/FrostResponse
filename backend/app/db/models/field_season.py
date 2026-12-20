"""FieldSeason domain model - SQLAlchemy 2.x Mapped style."""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    UUID,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base


class FieldSeason(Base):
    __tablename__ = "field_season"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    field_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("field.id", ondelete="CASCADE"), nullable=False
    )
    farmer_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False
    )
    crop: Mapped[str] = mapped_column(String(100), nullable=False)
    variety: Mapped[str | None] = mapped_column(String(100), nullable=True)
    sowing_date: Mapped[datetime | None] = mapped_column(
        nullable=True
    )
    estimated_growth_stage: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    farmer_confirmed_growth_stage: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    stage_confirmed_at: Mapped[datetime | None] = mapped_column(
        nullable=True
    )
    season: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="active"
    )

    field = relationship("Field", back_populates="field_seasons", lazy="selectin")
    farmer = relationship("Farmer", back_populates="field_seasons", lazy="selectin")
    risk_assessments = relationship(
        "RiskAssessment", back_populates="field_season", lazy="selectin"
    )
    action_plan = relationship(
        "ActionPlan", back_populates="field_season", lazy="selectin"
    )
    assessment_evidences = relationship(
        "AssessmentEvidence", back_populates="field_season", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_fieldseason_field_id", "field_id"),
        Index("ix_fieldseason_farmer_id", "farmer_id"),
        Index("ix_fieldseason_crop", "crop"),
        Index("ix_fieldseason_season", "season"),
        Index("ix_fieldseason_status", "status"),
    )

    def __repr__(self) -> str:
        return (
            f"<FieldSeason id={self.id} field_id={self.field_id} "
            f"crop={self.crop} season={self.season} status={self.status}>"
        )
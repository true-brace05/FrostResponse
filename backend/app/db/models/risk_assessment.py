"""RiskAssessment domain model - SQLAlchemy 2.x Mapped style."""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    JSON,
    String,
    UUID,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base


class RiskAssessment(Base):
    __tablename__ = "risk_assessment"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    field_season_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False
    )
    assessed_at: Mapped[datetime] = mapped_column(nullable=False)
    cold_risk_level: Mapped[str | None] = mapped_column(String(20), nullable=True)
    frost_risk_level: Mapped[str | None] = mapped_column(String(20), nullable=True)
    vulnerability_level: Mapped[str | None] = mapped_column(String(20), nullable=True)
    overall_risk_level: Mapped[str | None] = mapped_column(String(20), nullable=True)
    confidence: Mapped[float | None] = mapped_column(nullable=True)
    rule_set_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
    input_snapshot: Mapped[dict] = mapped_column(JSON, nullable=False)
    explanation: Mapped[str | None] = mapped_column(nullable=True)
    limitations: Mapped[dict] = mapped_column(JSON, nullable=False)
    assessment_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending"
    )

    field_season = relationship(
        "FieldSeason", back_populates="risk_assessments", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_riskassessment_field_season_id", "field_season_id"),
        Index("ix_riskassessment_assessed_at", "assessed_at"),
        Index("ix_riskassessment_overall_risk_level", "overall_risk_level"),
        Index("ix_riskassessment_assessment_status", "assessment_status"),
        CheckConstraint(
            "confidence IS NULL OR (confidence >= 0.0 AND confidence <= 1.0)",
            name="ck_riskassessment_confidence_range",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<RiskAssessment id={self.id} field_season_id={self.field_season_id} "
            f"overall_risk_level={self.overall_risk_level} status={self.assessment_status}>"
        )
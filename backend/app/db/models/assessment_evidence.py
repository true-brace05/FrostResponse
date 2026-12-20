"""AssessmentEvidence domain model - SQLAlchemy 2.x Mapped style."""

import uuid
from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    Index,
    String,
    UUID,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base


class AssessmentEvidence(Base):
    __tablename__ = "assessment_evidence"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    field_season_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False
    )
    risk_rule_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID, ForeignKey("risk_rule.id", ondelete="SET NULL"), nullable=True
    )
    evidence_type: Mapped[str] = mapped_column(String(50), nullable=False)
    source: Mapped[str | None] = mapped_column(nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(nullable=False)
    data_summary: Mapped[str | None] = mapped_column(nullable=True)
    storage_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    field_season = relationship("FieldSeason", back_populates="assessment_evidences", lazy="selectin")
    risk_rule = relationship(
        "RiskRule", back_populates="assessment_evidences", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_assessmentevidence_field_season_id", "field_season_id"),
        Index("ix_assessmentevidence_risk_rule_id", "risk_rule_id"),
    )

    def __repr__(self) -> str:
        return (
            f"<AssessmentEvidence id={self.id} field_season_id={self.field_season_id} "
            f"evidence_type={self.evidence_type}>"
        )
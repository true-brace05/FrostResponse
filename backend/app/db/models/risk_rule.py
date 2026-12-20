"""RiskRule domain model - SQLAlchemy 2.x Mapped style."""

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


class RiskRule(Base):
    __tablename__ = "risk_rule"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    description: Mapped[str | None] = mapped_column(nullable=True)
    condition_type: Mapped[str] = mapped_column(String(50), nullable=False)
    condition_value: Mapped[float] = mapped_column(nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    version: Mapped[str] = mapped_column(String(20), nullable=False)

    __table_args__ = (
        Index("ix_riskrule_name_version", "name", "version"),
        Index("ix_riskrule_risk_level", "risk_level"),
        CheckConstraint(
            "risk_level IN ('low', 'medium', 'high', 'critical')",
            name="ck_riskrule_risk_level",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<RiskRule id={self.id} name={self.name} risk_level={self.risk_level} "
            f"version={self.version}>"
        )
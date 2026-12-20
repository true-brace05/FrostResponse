"""ActionPlan domain model - SQLAlchemy 2.x Mapped style."""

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


class ActionPlan(Base):
    __tablename__ = "action_plan"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    field_season_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(nullable=True)
    overall_status: Mapped[str] = mapped_column(
        String(50), nullable=False, default="planned"
    )
    created_at: Mapped[datetime] = mapped_column(nullable=False)
    updated_at: Mapped[datetime] = mapped_column(nullable=False)

    field_season = relationship("FieldSeason", back_populates="action_plan", lazy="selectin")
    action_items = relationship("ActionItem", back_populates="action_plan", lazy="selectin")
    farmer_feedback = relationship("FarmerFeedback", back_populates="action_plan", lazy="selectin")
    notifications = relationship("Notification", back_populates="action_plan", lazy="selectin")

    __table_args__ = (
        Index("ix_actionplan_field_season_id", "field_season_id"),
        Index("ix_actionplan_overall_status", "overall_status"),
        CheckConstraint(
            "overall_status IN ('planned', 'in_progress', 'completed', 'cancelled')",
            name="ck_actionplan_status",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<ActionPlan id={self.id} title={self.title} "
            f"overall_status={self.overall_status}>"
        )
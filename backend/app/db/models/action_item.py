"""ActionItem domain model - SQLAlchemy 2.x Mapped style."""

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


class ActionItem(Base):
    __tablename__ = "action_item"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    action_plan_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("action_plan.id", ondelete="CASCADE"), nullable=False
    )
    field_season_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID, ForeignKey("field_season.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(nullable=True)
    action_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    target_date: Mapped[datetime | None] = mapped_column(nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="pending")

    action_plan = relationship("ActionPlan", back_populates="action_items", lazy="selectin")
    field_season = relationship("FieldSeason", back_populates="action_items", lazy="selectin")
    action_item_evidences = relationship("ActionItemEvidence", back_populates="action_item", lazy="selectin")

    __table_args__ = (
        Index("ix_actionitem_action_plan_id", "action_plan_id"),
        Index("ix_actionitem_field_season_id", "field_season_id"),
        Index("ix_actionitem_status", "status"),
        CheckConstraint(
            "status IN ('pending', 'in_progress', 'completed')",
            name="ck_actionitem_status",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<ActionItem id={self.id} action_plan_id={self.action_plan_id} "
            f"title={self.title} status={self.status}>"
        )
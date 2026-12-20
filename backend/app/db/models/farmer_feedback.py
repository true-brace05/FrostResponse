"""FarmerFeedback domain model - SQLAlchemy 2.x Mapped style."""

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


class FarmerFeedback(Base):
    __tablename__ = "farmer_feedback"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    action_plan_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("action_plan.id", ondelete="CASCADE"), nullable=False
    )
    action_item_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID, ForeignKey("action_item.id", ondelete="SET NULL"), nullable=True
    )
    farmer_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False
    )
    implementation_status: Mapped[str] = mapped_column(
        String(50), nullable=False
    )
    observed_at: Mapped[datetime | None] = mapped_column(
        nullable=True
    )
    notes: Mapped[str | None] = mapped_column(
        nullable=True
    )
    photo_storage_key: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )
    submitted_at: Mapped[datetime] = mapped_column(
        nullable=False,
    )

    action_plan = relationship(
        "ActionPlan", back_populates="farmer_feedback", lazy="selectin"
    )
    action_item = relationship(
        "ActionItem",
        back_populates="farmer_feedback",
        lazy="selectin",
    )
    farmer = relationship(
        "Farmer", back_populates="farmer_feedbacks", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_farmerfeedback_action_plan_id", "action_plan_id"),
        Index("ix_farmerfeedback_farmer_id", "farmer_id"),
        Index("ix_farmerfeedback_implementation_status", "implementation_status"),
        CheckConstraint(
            "implementation_status IN ('implemented', 'partial', 'not_implemented')",
            name="ck_farmerfeedback_implementation_status",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<FarmerFeedback id={self.id} farmer_id={self.farmer_id} "
            f"implementation_status={self.implementation_status}>"
        )
"""Notification domain model - SQLAlchemy 2.x Mapped style."""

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


class Notification(Base):
    __tablename__ = "notification"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    farmer_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False
    )
    field_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID, ForeignKey("field.id", ondelete="SET NULL"), nullable=True
    )
    action_plan_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID, ForeignKey("action_plan.id", ondelete="SET NULL"), nullable=True
    )
    channel: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    message: Mapped[str] = mapped_column(
        nullable=False
    )
    scheduled_at: Mapped[datetime | None] = mapped_column(
        nullable=True
    )
    sent_at: Mapped[datetime | None] = mapped_column(
        nullable=True
    )
    delivery_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending"
    )
    provider_message_id: Mapped[str | None] = mapped_column(
        String(200), nullable=True
    )
    retry_count: Mapped[int] = mapped_column(
        nullable=False, default=0
    )

    farmer = relationship(
        "Farmer", back_populates="notifications", lazy="selectin"
    )
    field = relationship(
        "Field", back_populates="notifications", lazy="selectin"
    )
    action_plan = relationship(
        "ActionPlan", back_populates="notifications", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_notification_farmer_id", "farmer_id"),
        Index("ix_notification_channel", "channel"),
        Index("ix_notification_delivery_status", "delivery_status"),
        Index("ix_notification_scheduled_at", "scheduled_at"),
        CheckConstraint(
            "channel IN ('sms', 'email', 'push', 'web')",
            name="ck_notification_channel",
        ),
        CheckConstraint(
            "delivery_status IN ('pending', 'sent', 'failed', 'bounced')",
            name="ck_notification_delivery_status",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Notification id={self.id} farmer_id={self.farmer_id} "
            f"channel={self.channel} status={self.delivery_status}>"
        )
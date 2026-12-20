"""Farmer domain model - SQLAlchemy 2.x Mapped style."""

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


class Farmer(Base):
    __tablename__ = "farmer"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    full_name: Mapped[str] = mapped_column(
        String(200), nullable=False
    )
    email: Mapped[str] = mapped_column(
        String(200), nullable=False, unique=True
    )
    phone: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    farm_name: Mapped[str | None] = mapped_column(
        String(200), nullable=True
    )
    farm_type: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    location: Mapped[str | None] = mapped_column(
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        nullable=False
    )

    __table_args__ = (
        Index("ix_farmer_email", "email"),
    )

    fields = relationship("Field", back_populates="farmer", lazy="selectin")
    field_seasons = relationship(
        "FieldSeason", back_populates="farmer", lazy="selectin"
    )
    action_plans = relationship(
        "ActionPlan", back_populates="farmer", lazy="selectin"
    )
    farmer_feedbacks = relationship(
        "FarmerFeedback", back_populates="farmer", lazy="selectin"
    )
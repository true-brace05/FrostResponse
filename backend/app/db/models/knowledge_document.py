"""KnowledgeDocument domain model - SQLAlchemy 2.x Mapped style."""

import uuid
from datetime import datetime

from sqlalchemy import (
    Index,
    String,
    UUID,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_document"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(nullable=True)
    source: Mapped[str | None] = mapped_column(nullable=True)
    storage_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    knowledge_chunks = relationship(
        "KnowledgeChunk", back_populates="document", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_knowledgedocument_title", "title"),
    )

    def __repr__(self) -> str:
        return (
            f"<KnowledgeDocument id={self.id} title={self.title} "
            f"created_at={self.created_at}>"
        )
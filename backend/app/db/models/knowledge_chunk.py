"""KnowledgeChunk domain model - SQLAlchemy 2.x Mapped style."""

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


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunk"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID, primary_key=True, default=uuid.uuid4, nullable=False
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("knowledge_document.id", ondelete="CASCADE"), nullable=False
    )
    content_summary: Mapped[str] = mapped_column(nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    token_count: Mapped[int] = mapped_column(nullable=False)
    chunk_index: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    document = relationship("KnowledgeDocument", back_populates="knowledge_chunks", lazy="selectin")

    __table_args__ = (
        Index("ix_knowledgechunk_document_id", "document_id"),
        Index("ix_knowledgechunk_content_hash", "content_hash"),
    )

    def __repr__(self) -> str:
        return (
            f"<KnowledgeChunk id={self.id} document_id={self.document_id} "
            f"chunk_index={self.chunk_index}>"
        )
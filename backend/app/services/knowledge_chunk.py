"""KnowledgeChunk service module - database operations for KnowledgeChunk domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
import uuid

from app.db.models import KnowledgeChunk
from app.api.schemas.knowledge_chunk import KnowledgeChunkCreate, KnowledgeChunkUpdate, KnowledgeChunkSchema


async def create_knowledge_chunk(
    db: AsyncSession, chunk_in: KnowledgeChunkCreate
) -> KnowledgeChunk:
    """Create a new knowledge chunk."""
    # Check for duplicate chunk index per document
    result = await db.execute(
        select(KnowledgeChunk).where(
            and_(
                KnowledgeChunk.document_id == chunk_in.document_id,
                KnowledgeChunk.chunk_index == chunk_in.chunk_index,
            )
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("Knowledge chunk with this index already exists for this document")

    db_chunk = KnowledgeChunk(
        document_id=chunk_in.document_id,
        content_summary=chunk_in.content_summary,
        content_hash=chunk_in.content_hash,
        token_count=chunk_in.token_count,
        chunk_index=chunk_in.chunk_index,
    )
    db.add(db_chunk)
    await db.commit()
    await db.refresh(db_chunk)
    return db_chunk


async def get_knowledge_chunk(
    db: AsyncSession, chunk_id: uuid.UUID
) -> Optional[KnowledgeChunk]:
    """Get a knowledge chunk by ID."""
    result = await db.execute(select(KnowledgeChunk).where(KnowledgeChunk.id == chunk_id))
    return result.scalar_one_or_none()


async def list_knowledge_chunks(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    document_id: Optional[uuid.UUID] = None,
    min_token_count: Optional[int] = None,
) -> List[KnowledgeChunk]:
    """List knowledge chunks with pagination and filtering."""
    query = select(KnowledgeChunk)
    if document_id is not None:
        query = query.where(KnowledgeChunk.document_id == document_id)
    if min_token_count is not None:
        query = query.where(KnowledgeChunk.token_count >= min_token_count)
    query = query.order_by(KnowledgeChunk.chunk_index.asc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_knowledge_chunk(
    db: AsyncSession,
    chunk_id: uuid.UUID,
    chunk_in: KnowledgeChunkUpdate,
) -> Optional[KnowledgeChunk]:
    """Update a knowledge chunk."""
    result = await db.execute(
        select(KnowledgeChunk).where(KnowledgeChunk.id == chunk_id)
    )
    chunk = result.scalar_one_or_none()
    if not chunk:
        return None
    update_data = chunk_in.model_dump(exclude_unset=True)
    for chunk_attr, value in update_data.items():
        setattr(chunk, chunk_attr, value)
    await db.commit()
    await db.refresh(chunk)
    return chunk


async def delete_knowledge_chunk(
    db: AsyncSession, chunk_id: uuid.UUID
) -> bool:
    """Delete a knowledge chunk."""
    result = await db.execute(
        select(KnowledgeChunk).where(KnowledgeChunk.id == chunk_id)
    )
    chunk = result.scalar_one_or_none()
    if not chunk:
        return False
    await db.delete(chunk)
    await db.commit()
    return True
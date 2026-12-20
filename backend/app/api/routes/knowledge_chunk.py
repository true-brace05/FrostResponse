"""KnowledgeChunk API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import KnowledgeChunk
from app.api.schemas.knowledge_chunk import KnowledgeChunkCreate, KnowledgeChunkUpdate, KnowledgeChunkSchema

router = APIRouter(tags=["knowledge_chunks"], prefix="/knowledge_chunks")


@router.get(
    "/",
    summary="List knowledge chunks with pagination",
    response_model=List[KnowledgeChunkSchema],
)
async def list_knowledge_chunks(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    document_id: Optional[uuid.UUID] = Query(
        None, description="Filter by document ID"
    ),
    min_token_count: Optional[int] = Query(
        None, ge=1, description="Minimum token count"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List knowledge chunks with pagination and optional filtering."""
    query = select(KnowledgeChunk)

    if document_id is not None:
        query = query.where(KnowledgeChunk.document_id == document_id)
    if min_token_count is not None:
        query = query.where(KnowledgeChunk.token_count >= min_token_count)

    query = query.order_by(KnowledgeChunk.chunk_index.asc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    chunks = result.scalars().all()
    return chunks


@router.post(
    "/",
    summary="Create a new knowledge chunk",
    response_model=KnowledgeChunkSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_knowledge_chunk(
    chunk_in: KnowledgeChunkCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new knowledge chunk."""
    # Check if chunk index already exists for this document
    result = await db.execute(
        select(KnowledgeChunk).where(
            and_(
                KnowledgeChunk.document_id == chunk_in.document_id,
                KnowledgeChunk.chunk_index == chunk_in.chunk_index,
            )
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Knowledge chunk with this index already exists for this document",
        )

    chunk = KnowledgeChunk(
        document_id=chunk_in.document_id,
        content_summary=chunk_in.content_summary,
        content_hash=chunk_in.content_hash,
        token_count=chunk_in.token_count,
        chunk_index=chunk_in.chunk_index,
    )
    db.add(chunk)
    await db.commit()
    await db.refresh(chunk)
    return chunk


@router.get(
    "/{chunk_id}",
    summary="Get knowledge chunk by ID",
    response_model=KnowledgeChunkSchema,
)
async def get_knowledge_chunk(
    chunk_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific knowledge chunk by ID."""
    result = await db.execute(
        select(KnowledgeChunk).where(KnowledgeChunk.id == chunk_id)
    )
    chunk = result.scalar_one_or_none()
    if not chunk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge chunk not found",
        )
    return chunk
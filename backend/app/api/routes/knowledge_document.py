"""KnowledgeDocument API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import KnowledgeDocument
from app.api.schemas.knowledge_document import KnowledgeDocumentCreate, KnowledgeDocumentUpdate, KnowledgeDocumentSchema

router = APIRouter(tags=["knowledge_documents"], prefix="/knowledge_documents")


@router.get(
    "/",
    summary="List knowledge documents with pagination",
    response_model=List[KnowledgeDocumentSchema],
)
async def list_knowledge_documents(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    source: Optional[str] = Query(
        None, max_length=200, description="Filter by source"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List knowledge documents with pagination and optional filtering."""
    query = select(KnowledgeDocument)

    if source is not None:
        query = query.where(KnowledgeDocument.source == source)

    query = query.order_by(KnowledgeDocument.created_at.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    documents = result.scalars().all()
    return documents


@router.post(
    "/",
    summary="Create a new knowledge document",
    response_model=KnowledgeDocumentSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_knowledge_document(
    doc_in: KnowledgeDocumentCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new knowledge document."""
    # Check if title already exists
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.title == doc_in.title)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Knowledge document with this title already exists",
        )

    document = KnowledgeDocument(
        title=doc_in.title,
        description=doc_in.description,
        source=doc_in.source,
        storage_key=doc_in.storage_key,
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)
    return document


@router.get(
    "/{doc_id}",
    summary="Get knowledge document by ID",
    response_model=KnowledgeDocumentSchema,
)
async def get_knowledge_document(
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific knowledge document by ID."""
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge document not found",
        )
    return document


@router.put(
    "/{doc_id}",
    summary="Update a knowledge document",
    response_model=KnowledgeDocumentSchema,
)
async def update_knowledge_document(
    doc_id: uuid.UUID,
    doc_in: KnowledgeDocumentUpdate,
    db: AsyncSession = Depends(get_async_session),
):
    """Update a knowledge document."""
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge document not found",
        )

    update_data = doc_in.model_dump(exclude_unset=True)
    for doc_attr, value in update_data.items():
        setattr(document, doc_attr, value)

    await db.commit()
    await db.refresh(document)
    return document
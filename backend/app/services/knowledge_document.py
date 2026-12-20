"""KnowledgeDocument service module - database operations for KnowledgeDocument domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
import uuid

from app.db.models import KnowledgeDocument
from app.api.schemas.knowledge_document import KnowledgeDocumentCreate, KnowledgeDocumentUpdate, KnowledgeDocumentSchema


async def create_knowledge_document(
    db: AsyncSession, doc_in: KnowledgeDocumentCreate
) -> KnowledgeDocument:
    """Create a new knowledge document."""
    # Check for duplicate title
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.title == doc_in.title)
    )
    if result.scalar_one_or_none():
        raise ValueError("Knowledge document with this title already exists")

    db_doc = KnowledgeDocument(
        title=doc_in.title,
        description=doc_in.description,
        source=doc_in.source,
        storage_key=doc_in.storage_key,
    )
    db.add(db_doc)
    await db.commit()
    await db.refresh(db_doc)
    return db_doc


async def get_knowledge_document(
    db: AsyncSession, doc_id: uuid.UUID
) -> Optional[KnowledgeDocument]:
    """Get a knowledge document by ID."""
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
    )
    return result.scalar_one_or_none()


async def list_knowledge_documents(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    source: Optional[str] = None,
) -> List[KnowledgeDocument]:
    """List knowledge documents with pagination and filtering."""
    query = select(KnowledgeDocument)
    if source is not None:
        query = query.where(KnowledgeDocument.source == source)
    query = query.order_by(KnowledgeDocument.created_at.desc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_knowledge_document(
    db: AsyncSession,
    doc_id: uuid.UUID,
    doc_in: KnowledgeDocumentUpdate,
) -> Optional[KnowledgeDocument]:
    """Update a knowledge document."""
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        return None
    update_data = doc_in.model_dump(exclude_unset=True)
    for doc_attr, value in update_data.items():
        setattr(doc, doc_attr, value)
    await db.commit()
    await db.refresh(doc)
    return doc


async def delete_knowledge_document(
    db: AsyncSession, doc_id: uuid.UUID
) -> bool:
    """Delete a knowledge document."""
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        return False
    await db.delete(doc)
    await db.commit()
    return True
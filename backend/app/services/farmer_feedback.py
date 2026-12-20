"""FarmerFeedback service module - database operations for FarmerFeedback domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import  List, Optional
import uuid

from app.db.models import FarmerFeedback
from app.api.schemas.farmer_feedback import FarmerFeedbackCreate, FarmerFeedbackUpdate, FarmerFeedbackSchema


async def create_farmer_feedback(
    db: AsyncSession, feedback_in: FarmerFeedbackCreate
) -> FarmerFeedback:
    """Create farmer feedback."""
    # Check for duplicate action_plan + farmer combination
    result = await db.execute(
        select(FarmerFeedback).where(
            and_(
                FarmerFeedback.action_plan_id == feedback_in.action_plan_id,
                FarmerFeedback.farmer_id == feedback_in.farmer_id,
            )
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("Farmer feedback for this action plan and farmer already exists")

    db_feedback = FarmerFeedback(
        action_plan_id=feedback_in.action_plan_id,
        action_item_id=feedback_in.action_item_id,
        farmer_id=feedback_in.farmer_id,
        implementation_status=feedback_in.implementation_status,
        observed_at=feedback_in.observed_at,
        notes=feedback_in.notes,
        photo_storage_key=feedback_in.photo_storage_key,
        submitted_at=feedback_in.submitted_at,
    )
    db.add(db_feedback)
    await db.commit()
    await db.refresh(db_feedback)
    return db_feedback


async def get_farmer_feedback(
    db: AsyncSession, feedback_id: uuid.UUID
) -> Optional[FarmerFeedback]:
    """Get farmer feedback by ID."""
    result = await db.execute(
        select(FarmerFeedback).where(FarmerFeedback.id == feedback_id)
    )
    return result.scalar_one_or_none()


async def list_farmer_feedback(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    farmer_id: Optional[uuid.UUID] = None,
    action_plan_id: Optional[uuid.UUID] = None,
    implementation_status: Optional[str] = None,
) -> List[FarmerFeedback]:
    """List farmer feedback with pagination and filtering."""
    query = select(FarmerFeedback)
    if farmer_id is not None:
        query = query.where(FarmerFeedback.farmer_id == farmer_id)
    if action_plan_id is not None:
        query = query.where(FarmerFeedback.action_plan_id == action_plan_id)
    if implementation_status is not None:
        query = query.where(
            FarmerFeedback.implementation_status == implementation_status
        )
    query = query.order_by(FarmerFeedback.submitted_at.desc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_farmer_feedback(
    db: AsyncSession,
    feedback_id: uuid.UUID,
    feedback_in: FarmerFeedbackUpdate,
) -> Optional[FarmerFeedback]:
    """Update farmer feedback."""
    result = await db.execute(
        select(FarmerFeedback).where(FarmerFeedback.id == feedback_id)
    )
    feedback = result.scalar_one_or_none()
    if not feedback:
        return None
    update_data = feedback_in.model_dump(exclude_unset=True)
    for feedback_attr, value in update_data.items():
        setattr(feedback, feedback_attr, value)
    await db.commit()
    await db.refresh(feedback)
    return feedback


async def delete_farmer_feedback(
    db: AsyncSession, feedback_id: uuid.UUID
) -> bool:
    """Delete farmer feedback."""
    result = await db.execute(
        select(FarmerFeedback).where(FarmerFeedback.id == feedback_id)
    )
    feedback = result.scalar_one_or_none()
    if not feedback:
        return False
    await db.delete(feedback)
    await db.commit()
    return True
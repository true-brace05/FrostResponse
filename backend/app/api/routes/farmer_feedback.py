"""FarmerFeedback API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import  List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import FarmerFeedback
from app.api.schemas.farmer_feedback import FarmerFeedbackCreate, FarmerFeedbackUpdate, FarmerFeedbackSchema

router = APIRouter(tags=["farmer_feedback"], prefix="/farmer_feedback")


@router.get(
    "/",
    summary="List farmer feedback with pagination",
    response_model=List[FarmerFeedbackSchema],
)
async def list_farmer_feedback(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    farmer_id: Optional[uuid.UUID] = Query(
        None, description="Filter by farmer ID"
    ),
    action_plan_id: Optional[uuid.UUID] = Query(
        None, description="Filter by action plan ID"
    ),
    implementation_status: Optional[str] = Query(
        None, max_length=50, description="Filter by implementation status"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List farmer feedback with pagination and optional filtering."""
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
    feedbacks = result.scalars().all()
    return feedbacks


@router.post(
    "/",
    summary="Create farmer feedback",
    response_model=FarmerFeedbackSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_farmer_feedback(
    feedback_in: FarmerFeedbackCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create farmer feedback."""
    # Check if action_plan_id + farmer_id combination exists
    result = await db.execute(
        select(FarmerFeedback).where(
            and_(
                FarmerFeedback.action_plan_id == feedback_in.action_plan_id,
                FarmerFeedback.farmer_id == feedback_in.farmer_id,
            )
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Farmer feedback for this action plan and farmer already exists",
        )

    feedback = FarmerFeedback(
        action_plan_id=feedback_in.action_plan_id,
        action_item_id=feedback_in.action_item_id,
        farmer_id=feedback_in.farmer_id,
        implementation_status=feedback_in.implementation_status,
        observed_at=feedback_in.observed_at,
        notes=feedback_in.notes,
        photo_storage_key=feedback_in.photo_storage_key,
        submitted_at=feedback_in.submitted_at,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)
    return feedback


@router.get(
    "/{feedback_id}",
    summary="Get farmer feedback by ID",
    response_model=FarmerFeedbackSchema,
)
async def get_farmer_feedback(
    feedback_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific farmer feedback by ID."""
    result = await db.execute(
        select(FarmerFeedback).where(FarmerFeedback.id == feedback_id)
    )
    feedback = result.scalar_one_or_none()
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farmer feedback not found",
        )
    return feedback
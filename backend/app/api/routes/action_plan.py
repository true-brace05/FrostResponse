"""ActionPlan API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import  List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import ActionPlan
from app.api.schemas.action_plan import ActionPlanCreate, ActionPlanUpdate, ActionPlanSchema

router = APIRouter(tags=["action_plans"], prefix="/action_plans")


@router.get(
    "/",
    summary="List action plans with pagination",
    response_model=List[ActionPlanSchema],
)
async def list_action_plans(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    field_season_id: Optional[uuid.UUID] = Query(
        None, description="Filter by field season ID"
    ),
    overall_status: Optional[str] = Query(
        None, max_length=50, description="Filter by overall status"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List action plans with pagination and optional filtering."""
    query = select(ActionPlan)

    if field_season_id is not None:
        query = query.where(ActionPlan.field_season_id == field_season_id)
    if overall_status is not None:
        query = query.where(ActionPlan.overall_status == overall_status)

    query = query.order_by(ActionPlan.created_at.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    plans = result.scalars().all()
    return plans


@router.post(
    "/",
    summary="Create a new action plan",
    response_model=ActionPlanSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_action_plan(
    plan_in: ActionPlanCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new action plan."""
    # Check if title already exists for this field season
    result = await db.execute(
        select(ActionPlan).where(
            and_(
                ActionPlan.field_season_id == plan_in.field_season_id,
                ActionPlan.title == plan_in.title,
            )
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Action plan with this title already exists for this field season",
        )

    plan = ActionPlan(
        field_season_id=plan_in.field_season_id,
        title=plan_in.title,
        description=plan_in.description,
        overall_status=plan_in.overall_status,
    )
    db.add(plan)
    await db.commit()
    await db.refresh(plan)
    return plan


@router.get(
    "/{plan_id}",
    summary="Get action plan by ID",
    response_model=ActionPlanSchema,
)
async def get_action_plan(
    plan_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific action plan by ID."""
    result = await db.execute(
        select(ActionPlan).where(ActionPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action plan not found",
        )
    return plan


@router.put(
    "/{plan_id}",
    summary="Update an action plan",
    response_model=ActionPlanSchema,
)
async def update_action_plan(
    plan_id: uuid.UUID,
    plan_in: ActionPlanUpdate,
    db: AsyncSession = Depends(get_async_session),
):
    """Update an action plan."""
    result = await db.execute(
        select(ActionPlan).where(ActionPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action plan not found",
        )

    update_data = plan_in.model_dump(exclude_unset=True)
    for plan_attr, value in update_data.items():
        setattr(plan, plan_attr, value)

    await db.commit()
    await db.refresh(plan)
    return plan
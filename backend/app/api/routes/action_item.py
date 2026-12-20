"""ActionItem API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import  List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import ActionItem
from app.api.schemas.action_item import ActionItemCreate, ActionItemUpdate, ActionItemSchema

router = APIRouter(tags=["action_items"], prefix="/action_items")


@router.get(
    "/",
    summary="List action items with pagination",
    response_model=List[ActionItemSchema],
)
async def list_action_items(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    action_plan_id: Optional[uuid.UUID] = Query(
        None, description="Filter by action plan ID"
    ),
    field_season_id: Optional[uuid.UUID] = Query(
        None, description="Filter by field season ID"
    ),
    status: Optional[str] = Query(
        None, max_length=20, description="Filter by status"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List action items with pagination and optional filtering."""
    query = select(ActionItem)

    if action_plan_id is not None:
        query = query.where(ActionItem.action_plan_id == action_plan_id)
    if field_season_id is not None:
        query = query.where(ActionItem.field_season_id == field_season_id)
    if status is not None:
        query = query.where(ActionItem.status == status)

    query = query.order_by(ActionItem.created_at.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    items = result.scalars().all()
    return items


@router.post(
    "/",
    summary="Create a new action item",
    response_model=ActionItemSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_action_item(
    item_in: ActionItemCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new action item."""
    # Check if title already exists for this action plan
    result = await db.execute(
        select(ActionItem).where(
            and_(
                ActionItem.action_plan_id == item_in.action_plan_id,
                ActionItem.title == item_in.title,
            )
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Action item with this title already exists for this action plan",
        )

    item = ActionItem(
        action_plan_id=item_in.action_plan_id,
        field_season_id=item_in.field_season_id,
        title=item_in.title,
        description=item_in.description,
        action_type=item_in.action_type,
        target_date=item_in.target_date,
        status=item_in.status,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.get(
    "/{item_id}",
    summary="Get action item by ID",
    response_model=ActionItemSchema,
)
async def get_action_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific action item by ID."""
    result = await db.execute(
        select(ActionItem).where(ActionItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action item not found",
        )
    return item


@router.put(
    "/{item_id}",
    summary="Update an action item",
    response_model=ActionItemSchema,
)
async def update_action_item(
    item_id: uuid.UUID,
    item_in: ActionItemUpdate,
    db: AsyncSession = Depends(get_async_session),
):
    """Update an action item."""
    result = await db.execute(
        select(ActionItem).where(ActionItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action item not found",
        )

    update_data = item_in.model_dump(exclude_unset=True)
    for item_attr, value in update_data.items():
        setattr(item, item_attr, value)

    await db.commit()
    await db.refresh(item)
    return item
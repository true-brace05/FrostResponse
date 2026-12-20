"""ActionItem service module - database operations for ActionItem domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import  List, Optional
import uuid

from app.db.models import ActionItem
from app.api.schemas.action_item import ActionItemCreate, ActionItemUpdate, ActionItemSchema


async def create_action_item(
    db: AsyncSession, item_in: ActionItemCreate
) -> ActionItem:
    """Create a new action item."""
    # Check for duplicate title per action plan
    result = await db.execute(
        select(ActionItem).where(
            and_(
                ActionItem.action_plan_id == item_in.action_plan_id,
                ActionItem.title == item_in.title,
            )
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("Action item with this title already exists for this action plan")

    db_item = ActionItem(
        action_plan_id=item_in.action_plan_id,
        field_season_id=item_in.field_season_id,
        title=item_in.title,
        description=item_in.description,
        action_type=item_in.action_type,
        target_date=item_in.target_date,
        status=item_in.status,
    )
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item


async def get_action_item(db: AsyncSession, item_id: uuid.UUID) -> Optional[ActionItem]:
    """Get an action item by ID."""
    result = await db.execute(select(ActionItem).where(ActionItem.id == item_id))
    return result.scalar_one_or_none()


async def list_action_items(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    action_plan_id: Optional[uuid.UUID] = None,
    field_season_id: Optional[uuid.UUID] = None,
    status: Optional[str] = None,
) -> List[ActionItem]:
    """List action items with pagination and filtering."""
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
    return result.scalars().all()


async def update_action_item(
    db: AsyncSession,
    item_id: uuid.UUID,
    item_in: ActionItemUpdate,
) -> Optional[ActionItem]:
    """Update an action item."""
    result = await db.execute(select(ActionItem).where(ActionItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        return None
    update_data = item_in.model_dump(exclude_unset=True)
    for item_attr, value in update_data.items():
        setattr(item, item_attr, value)
    await db.commit()
    await db.refresh(item)
    return item


async def delete_action_item(
    db: AsyncSession, item_id: uuid.UUID
) -> bool:
    """Delete an action item."""
    result = await db.execute(select(ActionItem).where(ActionItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        return False
    await db.delete(item)
    await db.commit()
    return True
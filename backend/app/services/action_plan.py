"""ActionPlan service module - database operations for ActionPlan domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import  List, Optional
import uuid

from app.db.models import ActionPlan
from app.api.schemas.action_plan import ActionPlanCreate, ActionPlanUpdate, ActionPlanSchema


async def create_action_plan(
    db: AsyncSession, plan_in: ActionPlanCreate
) -> ActionPlan:
    """Create a new action plan."""
    # Check for duplicate title per field season
    result = await db.execute(
        select(ActionPlan).where(
            and_(
                ActionPlan.field_season_id == plan_in.field_season_id,
                ActionPlan.title == plan_in.title,
            )
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("Action plan with this title already exists for this field season")

    db_plan = ActionPlan(
        field_season_id=plan_in.field_season_id,
        title=plan_in.title,
        description=plan_in.description,
        overall_status=plan_in.overall_status,
    )
    db.add(db_plan)
    await db.commit()
    await db.refresh(db_plan)
    return db_plan


async def get_action_plan(db: AsyncSession, plan_id: uuid.UUID) -> Optional[ActionPlan]:
    """Get an action plan by ID."""
    result = await db.execute(select(ActionPlan).where(ActionPlan.id == plan_id))
    return result.scalar_one_or_none()


async def list_action_plans(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    field_season_id: Optional[uuid.UUID] = None,
    overall_status: Optional[str] = None,
) -> List[ActionPlan]:
    """List action plans with pagination and filtering."""
    query = select(ActionPlan)
    if field_season_id is not None:
        query = query.where(ActionPlan.field_season_id == field_season_id)
    if overall_status is not None:
        query = query.where(ActionPlan.overall_status == overall_status)
    query = query.order_by(ActionPlan.created_at.desc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_action_plan(
    db: AsyncSession,
    plan_id: uuid.UUID,
    plan_in: ActionPlanUpdate,
) -> Optional[ActionPlan]:
    """Update an action plan."""
    result = await db.execute(select(ActionPlan).where(ActionPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        return None
    update_data = plan_in.model_dump(exclude_unset=True)
    for plan_attr, value in update_data.items():
        setattr(plan, plan_attr, value)
    await db.commit()
    await db.refresh(plan)
    return plan


async def delete_action_plan(db: AsyncSession, plan_id: uuid.UUID) -> bool:
    """Delete an action plan."""
    result = await db.execute(select(ActionPlan).where(ActionPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        return False
    await db.delete(plan)
    await db.commit()
    return True
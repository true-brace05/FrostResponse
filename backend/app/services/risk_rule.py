"""RiskRule service module - database operations for RiskRule domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
import uuid

from app.db.models import RiskRule
from app.api.schemas.risk_rule import RiskRuleCreate, RiskRuleUpdate, RiskRuleSchema


async def create_risk_rule(db: AsyncSession, rule_in: RiskRuleCreate) -> RiskRule:
    """Create a new risk rule."""
    # Check for duplicate name+version
    result = await db.execute(
        select(RiskRule).where(
            and_(RiskRule.name == rule_in.name, RiskRule.version == rule_in.version)
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("Risk rule with this name and version already exists")

    db_rule = RiskRule(
        name=rule_in.name,
        description=rule_in.description,
        condition_type=rule_in.condition_type,
        condition_value=rule_in.condition_value,
        risk_level=rule_in.risk_level,
        is_active=rule_in.is_active,
        version=rule_in.version,
    )
    db.add(db_rule)
    await db.commit()
    await db.refresh(db_rule)
    return db_rule


async def get_risk_rule(db: AsyncSession, rule_id: uuid.UUID) -> Optional[RiskRule]:
    """Get a risk rule by ID."""
    result = await db.execute(select(RiskRule).where(RiskRule.id == rule_id))
    return result.scalar_one_or_none()


async def list_risk_rules(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    risk_level: Optional[str] = None,
    is_active: Optional[bool] = None,
    version: Optional[str] = None,
) -> List[RiskRule]:
    """List risk rules with pagination and filtering."""
    query = select(RiskRule)
    if risk_level is not None:
        query = query.where(RiskRule.risk_level == risk_level)
    if is_active is not None:
        query = query.where(RiskRule.is_active == is_active)
    if version is not None:
        query = query.where(RiskRule.version == version)
    query = query.order_by(RiskRule.created_at.desc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_risk_rule(
    db: AsyncSession,
    rule_id: uuid.UUID,
    rule_in: RiskRuleUpdate,
) -> Optional[RiskRule]:
    """Update a risk rule."""
    result = await db.execute(select(RiskRule).where(RiskRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        return None
    update_data = rule_in.model_dump(exclude_unset=True)
    for rule_attr, value in update_data.items():
        setattr(rule, rule_attr, value)
    await db.commit()
    await db.refresh(rule)
    return rule


async def delete_risk_rule(db: AsyncSession, rule_id: uuid.UUID) -> bool:
    """Delete a risk rule."""
    result = await db.execute(select(RiskRule).where(RiskRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        return False
    await db.delete(rule)
    await db.commit()
    return True
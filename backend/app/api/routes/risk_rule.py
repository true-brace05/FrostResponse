"""RiskRule API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import RiskRule
from app.api.schemas.risk_rule import RiskRuleCreate, RiskRuleUpdate, RiskRuleSchema

router = APIRouter(tags=["risk_rules"], prefix="/risk_rules")


@router.get(
    "/",
    summary="List risk rules with pagination",
    response_model=List[RiskRuleSchema],
)
async def list_risk_rules(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    risk_level: Optional[str] = Query(
        None, max_length=20, description="Filter by risk level"
    ),
    is_active: Optional[bool] = Query(
        None, description="Filter by active status"
    ),
    version: Optional[str] = Query(
        None, max_length=20, description="Filter by rule version"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List risk rules with pagination and optional filtering."""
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
    rules = result.scalars().all()
    return rules


@router.post(
    "/",
    summary="Create a new risk rule",
    response_model=RiskRuleSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_risk_rule(
    rule_in: RiskRuleCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new risk rule."""
    # Check if rule name+version already exists
    result = await db.execute(
        select(RiskRule).where(
            and_(RiskRule.name == rule_in.name, RiskRule.version == rule_in.version)
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Risk rule with this name and version already exists",
        )

    rule = RiskRule(
        name=rule_in.name,
        description=rule_in.description,
        condition_type=rule_in.condition_type,
        condition_value=rule_in.condition_value,
        risk_level=rule_in.risk_level,
        is_active=rule_in.is_active,
        version=rule_in.version,
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.get(
    "/{rule_id}",
    summary="Get risk rule by ID",
    response_model=RiskRuleSchema,
)
async def get_risk_rule(
    rule_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific risk rule by ID."""
    result = await db.execute(
        select(RiskRule).where(RiskRule.id == rule_id)
    )
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Risk rule not found",
        )
    return rule


@router.put(
    "/{rule_id}",
    summary="Update a risk rule",
    response_model=RiskRuleSchema,
)
async def update_risk_rule(
    rule_id: uuid.UUID,
    rule_in: RiskRuleUpdate,
    db: AsyncSession = Depends(get_async_session),
):
    """Update a risk rule."""
    result = await db.execute(
        select(RiskRule).where(RiskRule.id == rule_id)
    )
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Risk rule not found",
        )

    update_data = rule_in.model_dump(exclude_unset=True)
    for rule_attr, value in update_data.items():
        setattr(rule, rule_attr, value)

    await db.commit()
    await db.refresh(rule)
    return rule
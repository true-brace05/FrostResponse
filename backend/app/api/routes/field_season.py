"""FieldSeason API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import FieldSeason
from app.api.schemas.field_season import FieldSeasonCreate, FieldSeasonUpdate, FieldSeasonSchema

router = APIRouter(tags=["field_seasons"], prefix="/field_seasons")


@router.get(
    "/",
    summary="List field seasons with pagination",
    response_model=List[FieldSeasonSchema],
)
async def list_field_seasons(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    field_id: Optional[uuid.UUID] = Query(
        None, description="Filter by field ID"
    ),
    farmer_id: Optional[uuid.UUID] = Query(
        None, description="Filter by farmer ID"
    ),
    crop: Optional[str] = Query(
        None, max_length=100, description="Filter by crop name"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List field seasons with pagination and optional filtering."""
    query = select(FieldSeason)

    if field_id is not None:
        query = query.where(FieldSeason.field_id == field_id)
    if farmer_id is not None:
        query = query.where(FieldSeason.farmer_id == farmer_id)
    if crop:
        query = query.where(FieldSeason.crop.ilike(f"%{crop}%"))

    query = query.order_by(FieldSeason.created_at.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    field_seasons = result.scalars().all()
    return field_seasons


@router.post(
    "/",
    summary="Create a new field season",
    response_model=FieldSeasonSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_field_season(
    season_in: FieldSeasonCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new field season."""
    # Check if crop already exists for this field
    result = await db.execute(
        select(FieldSeason).where(
            and_(
                FieldSeason.field_id == season_in.field_id,
                FieldSeason.crop == season_in.crop,
            )
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Field season with this crop already exists for this field",
        )

    field_season = FieldSeason(
        field_id=season_in.field_id,
        farmer_id=season_in.farmer_id,
        crop=season_in.crop,
        variety=season_in.variety,
        sowing_date=season_in.sowing_date,
        season=season_in.season,
        status=season_in.status,
    )
    db.add(field_season)
    await db.commit()
    await db.refresh(field_season)
    return field_season


@router.get(
    "/{season_id}",
    summary="Get field season by ID",
    response_model=FieldSeasonSchema,
)
async def get_field_season(
    season_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific field season by ID."""
    result = await db.execute(
        select(FieldSeason).where(FieldSeason.id == season_id)
    )
    field_season = result.scalar_one_or_none()
    if not field_season:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field season not found",
        )
    return field_season


@router.put(
    "/{season_id}",
    summary="Update a field season",
    response_model=FieldSeasonSchema,
)
async def update_field_season(
    season_id: uuid.UUID,
    season_in: FieldSeasonUpdate,
    db: AsyncSession = Depends(get_async_session),
):
    """Update a field season."""
    result = await db.execute(
        select(FieldSeason).where(FieldSeason.id == season_id)
    )
    field_season = result.scalar_one_or_none()
    if not field_season:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field season not found",
        )

    update_data = season_in.model_dump(exclude_unset=True)
    for field_attr, value in update_data.items():
        setattr(field_season, field_attr, value)

    await db.commit()
    await db.refresh(field_season)
    return field_season
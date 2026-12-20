"""FieldSeason service module - database operations for FieldSeason domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
import uuid

from app.db.models import FieldSeason
from app.api.schemas.field_season import FieldSeasonCreate, FieldSeasonUpdate, FieldSeasonSchema


async def create_field_season(
    db: AsyncSession, season_in: FieldSeasonCreate
) -> FieldSeason:
    """Create a new field season."""
    # Check for duplicate crop per field
    result = await db.execute(
        select(FieldSeason).where(
            and_(
                FieldSeason.field_id == season_in.field_id,
                FieldSeason.crop == season_in.crop,
            )
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("Field season with this crop already exists for this field")

    db_season = FieldSeason(
        field_id=season_in.field_id,
        farmer_id=season_in.farmer_id,
        crop=season_in.crop,
        variety=season_in.variety,
        sowing_date=season_in.sowing_date,
        season=season_in.season,
        status=season_in.status,
    )
    db.add(db_season)
    await db.commit()
    await db.refresh(db_season)
    return db_season


async def get_field_season(db: AsyncSession, season_id: uuid.UUID) -> Optional[FieldSeason]:
    """Get a field season by ID."""
    result = await db.execute(select(FieldSeason).where(FieldSeason.id == season_id))
    return result.scalar_one_or_none()


async def list_field_seasons(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    field_id: Optional[uuid.UUID] = None,
    farmer_id: Optional[uuid.UUID] = None,
    crop: Optional[str] = None,
) -> List[FieldSeason]:
    """List field seasons with pagination and filtering."""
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
    return result.scalars().all()


async def update_field_season(
    db: AsyncSession,
    season_id: uuid.UUID,
    season_in: FieldSeasonUpdate,
) -> Optional[FieldSeason]:
    """Update a field season."""
    result = await db.execute(select(FieldSeason).where(FieldSeason.id == season_id))
    season = result.scalar_one_or_none()
    if not season:
        return None
    update_data = season_in.model_dump(exclude_unset=True)
    for season_attr, value in update_data.items():
        setattr(season, season_attr, value)
    await db.commit()
    await db.refresh(season)
    return season


async def delete_field_season(db: AsyncSession, season_id: uuid.UUID) -> bool:
    """Delete a field season."""
    result = await db.execute(select(FieldSeason).where(FieldSeason.id == season_id))
    season = result.scalar_one_or_none()
    if not season:
        return False
    await db.delete(season)
    await db.commit()
    return True
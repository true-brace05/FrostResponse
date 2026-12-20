"""Field service module - database operations for Field domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy import Float
from typing import List, Optional
import uuid

from app.db.models import Field
from app.api.schemas.field import FieldCreate, FieldUpdate, FieldSchema


async def create_field(db: AsyncSession, field_in: FieldCreate) -> Field:
    """Create a new field."""
    db_field = Field(
        name=field_in.name,
        description=field_in.description,
        area_hectares=field_in.area_hectares,
        center_latitude=field_in.center_latitude,
        center_longitude=field_in.center_longitude,
        farmer_id=field_in.farmer_id,
    )
    db.add(db_field)
    await db.commit()
    await db.refresh(db_field)
    return db_field


async def get_field(db: AsyncSession, field_id: uuid.UUID) -> Optional[Field]:
    """Get a field by ID."""
    result = await db.execute(select(Field).where(Field.id == field_id))
    return result.scalar_one_or_none()


async def get_field_by_name_and_farmer(
    db: AsyncSession, name: str, farmer_id: uuid.UUID
) -> Optional[Field]:
    """Get a field by name and farmer."""
    result = await db.execute(
        select(Field).where(and_(Field.name == name, Field.farmer_id == farmer_id))
    )
    return result.scalar_one_or_none()


async def list_fields(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    farmer_id: Optional[uuid.UUID] = None,
    name: Optional[str] = None,
    min_area: Optional[float] = None,
) -> List[Field]:
    """List fields with pagination and filtering."""
    query = select(Field)
    if farmer_id is not None:
        query = query.where(Field.farmer_id == farmer_id)
    if name:
        query = query.where(Field.name.ilike(f"%{name}%"))
    if min_area is not None:
        query = query.where(Field.area_hectares >= min_area)
    query = query.order_by(Field.created_at.desc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_field(
    db: AsyncSession,
    field_id: uuid.UUID,
    field_in: FieldUpdate,
) -> Optional[Field]:
    """Update a field."""
    result = await db.execute(select(Field).where(Field.id == field_id))
    field = result.scalar_one_or_none()
    if not field:
        return None
    update_data = field_in.model_dump(exclude_unset=True)
    for field_attr, value in update_data.items():
        setattr(field, field_attr, value)
    await db.commit()
    await db.refresh(field)
    return field


async def delete_field(db: AsyncSession, field_id: uuid.UUID) -> bool:
    """Delete a field."""
    result = await db.execute(select(Field).where(Field.id == field_id))
    field = result.scalar_one_or_none()
    if not field:
        return False
    await db.delete(field)
    await db.commit()
    return True
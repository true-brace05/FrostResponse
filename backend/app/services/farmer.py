"""Farmer service module - database operations for Farmer domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import uuid

from app.db.models import Farmer
from app.api.schemas.farmer import FarmerCreate, FarmerUpdate, FarmerSchema


async def create_farmer(db: AsyncSession, farmer_in: FarmerCreate) -> Farmer:
    """Create a new farmer."""
    db_farmer = Farmer(
        full_name=farmer_in.full_name,
        email=farmer_in.email,
        phone=farmer_in.phone,
        farm_name=farmer_in.farm_name,
        farm_type=farmer_in.farm_type,
        location=farmer_in.location,
    )
    db.add(db_farmer)
    await db.commit()
    await db.refresh(db_farmer)
    return db_farmer


async def get_farmer(db: AsyncSession, farmer_id: uuid.UUID) -> Optional[Farmer]:
    """Get a farmer by ID."""
    result = await db.execute(select(Farmer).where(Farmer.id == farmer_id))
    return result.scalar_one_or_none()


async def get_farmer_by_email(db: AsyncSession, email: str) -> Optional[Farmer]:
    """Get a farmer by email."""
    result = await db.execute(select(Farmer).where(Farmer.email == email))
    return result.scalar_one_or_none()


async def list_farmers(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    name: Optional[str] = None,
    email: Optional[str] = None,
) -> List[Farmer]:
    """List farmers with pagination and filtering."""
    query = select(Farmer)
    if name:
        query = query.where(Farmer.full_name.ilike(f"%{name}%"))
    if email:
        query = query.where(Farmer.email == email)
    query = query.order_by(Farmer.created_at.desc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_farmer(
    db: AsyncSession,
    farmer_id: uuid.UUID,
    farmer_in: FarmerUpdate,
) -> Optional[Farmer]:
    """Update a farmer."""
    result = await db.execute(select(Farmer).where(Farmer.id == farmer_id))
    farmer = result.scalar_one_or_none()
    if not farmer:
        return None
    update_data = farmer_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(farmer, field, value)
    await db.commit()
    await db.refresh(farmer)
    return farmer


async def delete_farmer(db: AsyncSession, farmer_id: uuid.UUID) -> bool:
    """Delete a farmer (soft delete not implemented - use CASCADE)."""
    result = await db.execute(select(Farmer).where(Farmer.id == farmer_id))
    farmer = result.scalar_one_or_none()
    if not farmer:
        return False
    await db.delete(farmer)
    await db.commit()
    return True
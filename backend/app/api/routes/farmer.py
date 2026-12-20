import uuid
"""Farmer API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.db.session import get_async_session
from app.db.models import Farmer
from app.api.schemas.farmer import FarmerCreate, FarmerUpdate, FarmerSchema

router = APIRouter(tags=["farmers"], prefix="/farmers")


@router.get(
    "/",
    summary="List farmers with pagination",
    response_model=List[FarmerSchema],
)
async def list_farmers(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    name: Optional[str] = Query(None, description="Filter by full_name contains"),
    email: Optional[str] = Query(None, description="Filter by exact email"),
    db: AsyncSession = Depends(get_async_session),
):
    """List farmers with pagination and optional filtering."""
    query = select(Farmer)

    if name:
        query = query.where(Farmer.full_name.ilike(f"%{name}%"))
    if email:
        query = query.where(Farmer.email == email)

    query = query.order_by(Farmer.created_at.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    farmers = result.scalars().all()
    return farmers


@router.post(
    "/",
    summary="Create a new farmer",
    response_model=FarmerSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_farmer(
    farmer_in: FarmerCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new farmer."""
    # Check if email already exists
    result = await db.execute(
        select(Farmer).where(Farmer.email == farmer_in.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Farmer with this email already exists",
        )

    farmer = Farmer(
        full_name=farmer_in.full_name,
        email=farmer_in.email,
        phone=farmer_in.phone,
        farm_name=farmer_in.farm_name,
        farm_type=farmer_in.farm_type,
        location=farmer_in.location,
    )
    db.add(farmer)
    await db.commit()
    await db.refresh(farmer)
    return farmer


@router.get(
    "/{farmer_id}",
    summary="Get farmer by ID",
    response_model=FarmerSchema,
)
async def get_farmer(
    farmer_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific farmer by ID."""
    result = await db.execute(
        select(Farmer).where(Farmer.id == farmer_id)
    )
    farmer = result.scalar_one_or_none()
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farmer not found",
        )
    return farmer


@router.put(
    "/{farmer_id}",
    summary="Update a farmer",
    response_model=FarmerSchema,
)
async def update_farmer(
    farmer_id: uuid.UUID,
    farmer_in: FarmerUpdate,
    db: AsyncSession = Depends(get_async_session),
):
    """Update a farmer."""
    result = await db.execute(
        select(Farmer).where(Farmer.id == farmer_id)
    )
    farmer = result.scalar_one_or_none()
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farmer not found",
        )

    update_data = farmer_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(farmer, field, value)

    await db.commit()
    await db.refresh(farmer)
    return farmer

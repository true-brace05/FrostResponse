"""Field API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import Field
from app.api.schemas.field import FieldCreate, FieldUpdate, FieldSchema

router = APIRouter(tags=["fields"], prefix="/fields")


@router.get(
    "/",
    summary="List fields with pagination",
    response_model=List[FieldSchema],
)
async def list_fields(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    farmer_id: Optional[uuid.UUID] = Query(
        None, description="Filter by farmer ID"
    ),
    name: Optional[str] = Query(
        None, description="Filter by field name contains"
    ),
    min_area: Optional[float] = Query(
        None, ge=0, description="Minimum area in hectares"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List fields with pagination and optional filtering."""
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
    fields = result.scalars().all()
    return fields


@router.post(
    "/",
    summary="Create a new field",
    response_model=FieldSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_field(
    field_in: FieldCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new field."""
    # Check if field name already exists for this farmer
    result = await db.execute(
        select(Field).where(
            and_(Field.farmer_id == field_in.farmer_id, Field.name == field_in.name)
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Field with this name already exists for this farmer",
        )

    field = Field(
        name=field_in.name,
        description=field_in.description,
        area_hectares=field_in.area_hectares,
        center_latitude=field_in.center_latitude,
        center_longitude=field_in.center_longitude,
        farmer_id=field_in.farmer_id,
    )
    db.add(field)
    await db.commit()
    await db.refresh(field)
    return field


@router.get(
    "/{field_id}",
    summary="Get field by ID",
    response_model=FieldSchema,
)
async def get_field(
    field_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific field by ID."""
    result = await db.execute(
        select(Field).where(Field.id == field_id)
    )
    field = result.scalar_one_or_none()
    if not field:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field not found",
        )
    return field


@router.put(
    "/{field_id}",
    summary="Update a field",
    response_model=FieldSchema,
)
async def update_field(
    field_id: uuid.UUID,
    field_in: FieldUpdate,
    db: AsyncSession = Depends(get_async_session),
):
    """Update a field."""
    result = await db.execute(
        select(Field).where(Field.id == field_id)
    )
    field = result.scalar_one_or_none()
    if not field:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Field not found",
        )

    update_data = field_in.model_dump(exclude_unset=True)
    for field_attr, value in update_data.items():
        setattr(field, field_attr, value)

    await db.commit()
    await db.refresh(field)
    return field
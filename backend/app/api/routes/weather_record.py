"""WeatherRecord API routes with CRUD and pagination."""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import WeatherRecord
from app.api.schemas.weather_record import WeatherRecordCreate, WeatherRecordUpdate, WeatherRecordSchema

router = APIRouter(tags=["weather_records"], prefix="/weather_records")


@router.get(
    "/",
    summary="List weather records with pagination",
    response_model=List[WeatherRecordSchema],
)
async def list_weather_records(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    field_season_id: Optional[uuid.UUID] = Query(
        None, description="Filter by field season ID"
    ),
    start_date: Optional[datetime] = Query(
        None, description="Filter records from this date"
    ),
    end_date: Optional[datetime] = Query(
        None, description="Filter records up to this date"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List weather records with pagination and optional filtering."""
    query = select(WeatherRecord)

    if field_season_id is not None:
        query = query.where(WeatherRecord.field_season_id == field_season_id)
    if start_date is not None:
        query = query.where(WeatherRecord.recorded_at >= start_date)
    if end_date is not None:
        query = query.where(WeatherRecord.recorded_at <= end_date)

    query = query.order_by(WeatherRecord.recorded_at.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    records = result.scalars().all()
    return records


@router.post(
    "/",
    summary="Create a new weather record",
    response_model=WeatherRecordSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_weather_record(
    record_in: WeatherRecordCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new weather record."""
    weather_record = WeatherRecord(
        field_season_id=record_in.field_season_id,
        recorded_at=record_in.recorded_at,
        temperature_celsius=record_in.temperature_celsius,
        relative_humidity_percent=record_in.relative_humidity_percent,
        rainfall_mm=record_in.rainfall_mm,
        dew_point_celsius=record_in.dew_point_celsius,
        wind_speed_m_s=record_in.wind_speed_m_s,
        wind_direction_deg=record_in.wind_direction_deg,
        atmospheric_hpa=record_in.atmospheric_hpa,
    )
    db.add(weather_record)
    await db.commit()
    await db.refresh(weather_record)
    return weather_record


@router.get(
    "/{record_id}",
    summary="Get weather record by ID",
    response_model=WeatherRecordSchema,
)
async def get_weather_record(
    record_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific weather record by ID."""
    result = await db.execute(
        select(WeatherRecord).where(WeatherRecord.id == record_id)
    )
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Weather record not found",
        )
    return record
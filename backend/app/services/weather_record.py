"""WeatherRecord service module - database operations for WeatherRecord domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
import uuid
from datetime import datetime

from app.db.models import WeatherRecord
from app.api.schemas.weather_record import WeatherRecordCreate, WeatherRecordUpdate, WeatherRecordSchema


async def create_weather_record(
    db: AsyncSession, record_in: WeatherRecordCreate
) -> WeatherRecord:
    """Create a new weather record."""
    db_record = WeatherRecord(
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
    db.add(db_record)
    await db.commit()
    await db.refresh(db_record)
    return db_record


async def get_weather_record(
    db: AsyncSession, record_id: uuid.UUID
) -> Optional[WeatherRecord]:
    """Get a weather record by ID."""
    result = await db.execute(
        select(WeatherRecord).where(WeatherRecord.id == record_id)
    )
    return result.scalar_one_or_none()


async def list_weather_records(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    field_season_id: Optional[uuid.UUID] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> List[WeatherRecord]:
    """List weather records with pagination and filtering."""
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
    return result.scalars().all()


async def update_weather_record(
    db: AsyncSession,
    record_id: uuid.UUID,
    record_in: WeatherRecordUpdate,
) -> Optional[WeatherRecord]:
    """Update a weather record."""
    result = await db.execute(
        select(WeatherRecord).where(WeatherRecord.id == record_id)
    )
    record = result.scalar_one_or_none()
    if not record:
        return None
    update_data = record_in.model_dump(exclude_unset=True)
    for record_attr, value in update_data.items():
        setattr(record, record_attr, value)
    await db.commit()
    await db.refresh(record)
    return record


async def delete_weather_record(db: AsyncSession, record_id: uuid.UUID) -> bool:
    """Delete a weather record."""
    result = await db.execute(
        select(WeatherRecord).where(WeatherRecord.id == record_id)
    )
    record = result.scalar_one_or_none()
    if not record:
        return False
    await db.delete(record)
    await db.commit()
    return True
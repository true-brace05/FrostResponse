"""Pydantic schemas for WeatherRecord domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class WeatherRecordCreate(BaseSchema):
    field_season_id: uuid.UUID = Field(..., description="Field season ID")
    recorded_at: datetime = Field(..., description="Timestamp of record")
    temperature_celsius: float = Field(..., description="Temperature in Celsius")
    relative_humidity_percent: int = Field(..., ge=0, le=100, description="Relative humidity %")
    rainfall_mm: Optional[float] = Field(None, ge=0, description="Rainfall in mm")
    dew_point_celsius: Optional[float] = Field(None, description="Dew point in Celsius")
    wind_speed_m_s: Optional[float] = Field(None, ge=0, description="Wind speed m/s")
    wind_direction_deg: Optional[int] = Field(None, ge=0, le=360, description="Wind direction degrees")
    atmospheric_hpa: Optional[int] = Field(None, ge=870, le=1080, description="Atmospheric pressure hPa")

    @validator("relative_humidity_percent")
    def validate_humidity(cls, v):
        if v < 0 or v > 100:
            raise ValueError("Relative humidity must be between 0 and 100")
        return v


class WeatherRecordUpdate(BaseSchema):
    recorded_at: Optional[datetime] = Field(None)
    temperature_celsius: Optional[float] = Field(None)
    relative_humidity_percent: Optional[int] = Field(None, ge=0, le=100)
    rainfall_mm: Optional[float] = Field(None, ge=0)
    dew_point_celsius: Optional[float] = Field(None)
    wind_speed_m_s: Optional[float] = Field(None, ge=0)
    wind_direction_deg: Optional[int] = Field(None, ge=0, le=360)
    atmospheric_hpa: Optional[int] = Field(None, ge=870, le=1080)


class WeatherRecordSchema(BaseSchema):
    id: uuid.UUID
    field_season_id: uuid.UUID
    recorded_at: datetime
    temperature_celsius: float
    relative_humidity_percent: int
    rainfall_mm: Optional[float] = None
    dew_point_celsius: Optional[float] = None
    wind_speed_m_s: Optional[float] = None
    wind_direction_deg: Optional[int] = None
    atmospheric_hpa: Optional[int] = None

    class Config:
        from_attributes = True
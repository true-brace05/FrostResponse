"""Pydantic schemas for Field domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class FieldCreate(BaseSchema):
    name: str = Field(..., max_length=200, description="Field name")
    description: Optional[str] = Field(None, description="Field description")
    area_hectares: float = Field(..., gt=0, description="Field area in hectares")
    center_latitude: float = Field(..., ge=-90, le=90, description="Field center latitude")
    center_longitude: float = Field(..., ge=-180, le=180, description="Field center longitude")
    farmer_id: uuid.UUID = Field(..., description="Owner farmer ID")

    @validator("center_latitude")
    def validate_latitude(cls, v):
        if v < -90 or v > 90:
            raise ValueError("Latitude must be between -90 and 90")
        return v

    @validator("center_longitude")
    def validate_longitude(cls, v):
        if v < -180 or v > 180:
            raise ValueError("Longitude must be between -180 and 180")
        return v


class FieldUpdate(BaseSchema):
    name: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None)
    area_hectares: Optional[float] = Field(None, gt=0)
    center_latitude: Optional[float] = Field(None, ge=-90, le=90)
    center_longitude: Optional[float] = Field(None, ge=-180, le=180)

    @validator("center_latitude", pre=True, )
    def validate_latitude_optional(cls, v):
        if v is not None and (v < -90 or v > 90):
            raise ValueError("Latitude must be between -90 and 90")
        return v

    @validator("center_longitude", pre=True, )
    def validate_longitude_optional(cls, v):
        if v is not None and (v < -180 or v > 180):
            raise ValueError("Longitude must be between -180 and 180")
        return v


class FieldSchema(BaseSchema):
    id: uuid.UUID
    name: str
    description: Optional[str] = None
    area_hectares: float
    center_latitude: float
    center_longitude: float
    farmer_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
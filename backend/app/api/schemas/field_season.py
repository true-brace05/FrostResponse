"""Pydantic schemas for FieldSeason domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class FieldSeasonCreate(BaseSchema):
    field_id: uuid.UUID = Field(..., description="Field ID")
    farmer_id: uuid.UUID = Field(..., description="Farmer ID")
    crop: str = Field(..., max_length=100, description="Crop name")
    variety: Optional[str] = Field(None, max_length=100, description="Variety")
    sowing_date: Optional[datetime] = Field(None, description="Sowing date")
    season: str = Field(..., description="Season name e.g. 'Kharif', 'Rabi'")
    status: str = Field("active", max_length=20, description="Field season status")

    @validator("status")
    def validate_status(cls, v):
        allowed = {"active", "completed", "cancelled"}
        if v not in allowed:
            raise ValueError(f"Status must be one of {allowed}")
        return v


class FieldSeasonUpdate(BaseSchema):
    crop: Optional[str] = Field(None, max_length=100)
    variety: Optional[str] = Field(None, max_length=100)
    sowing_date: Optional[datetime] = Field(None)
    season: Optional[str] = Field(None, description="Season name")
    status: Optional[str] = Field(None, max_length=20)

    @validator("status", pre=True, )
    def validate_status_optional(cls, v):
        if v is not None:
            allowed = {"active", "completed", "cancelled"}
            if v not in allowed:
                raise ValueError(f"Status must be one of {allowed}")
        return v


class FieldSeasonSchema(BaseSchema):
    id: uuid.UUID
    field_id: uuid.UUID
    farmer_id: uuid.UUID
    crop: str
    variety: Optional[str] = None
    sowing_date: Optional[datetime] = None
    season: str
    status: str
    risk_assessments: list = Field(default_factory=list)
    action_plan: Optional[str] = Field(default=None, )

    class Config:
        from_attributes = True
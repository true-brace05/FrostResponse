"""Pydantic schemas for Farmer domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class FarmerCreate(BaseSchema):
    full_name: str = Field(..., max_length=200, description="Farmer's full name")
    email: str = Field(..., max_length=200, description="Farmer's email address")
    phone: Optional[str] = Field(None, max_length=50, description="Farmer's phone number")
    farm_name: Optional[str] = Field(None, max_length=200, description="Farm name")
    farm_type: Optional[str] = Field(None, max_length=100, description="Type of farm")
    location: Optional[str] = Field(None, description="Farm location description")

    @validator("email")
    def validate_email_format(cls, v):
        if "@" not in v:
            raise ValueError("Invalid email format")
        return v


class FarmerUpdate(BaseSchema):
    full_name: Optional[str] = Field(None, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    farm_name: Optional[str] = Field(None, max_length=200)
    farm_type: Optional[str] = Field(None, max_length=100)
    location: Optional[str] = Field(None)

    @validator("full_name", pre=True, )
    def ensure_not_empty(cls, v):
        if v is not None and str(v).strip() == "":
            return None
        return v


class FarmerSchema(BaseSchema):
    id: uuid.UUID
    full_name: str
    email: str
    phone: Optional[str] = None
    farm_name: Optional[str] = None
    farm_type: Optional[str] = None
    location: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
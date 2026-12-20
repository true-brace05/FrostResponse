"""Pydantic schemas for ActionPlan domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class ActionPlanCreate(BaseSchema):
    field_season_id: uuid.UUID = Field(..., description="Field season ID")
    title: str = Field(..., max_length=200, description="Action plan title")
    description: Optional[str] = Field(None, description="Action plan description")
    overall_status: str = Field(
        "planned", max_length=50, description="Overall status"
    )

    @validator("overall_status")
    def validate_status(cls, v):
        allowed = {"planned", "in_progress", "completed", "cancelled"}
        if v not in allowed:
            raise ValueError(f"Status must be one of {allowed}")
        return v


class ActionPlanUpdate(BaseSchema):
    field_season_id: Optional[uuid.UUID] = Field(None)
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None)
    overall_status: Optional[str] = Field(None, max_length=50)

    @validator("overall_status", pre=True, )
    def validate_status_optional(cls, v):
        if v is not None:
            allowed = {"planned", "in_progress", "completed", "cancelled"}
            if v not in allowed:
                raise ValueError(f"Status must be one of {allowed}")
        return v


class ActionPlanSchema(BaseSchema):
    id: uuid.UUID
    field_season_id: uuid.UUID
    title: str
    description: Optional[str] = None
    overall_status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
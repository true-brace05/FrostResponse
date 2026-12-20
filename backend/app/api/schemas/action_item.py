"""Pydantic schemas for ActionItem domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class ActionItemCreate(BaseSchema):
    action_plan_id: uuid.UUID = Field(..., description="Action plan ID")
    field_season_id: Optional[uuid.UUID] = Field(None, description="Field season ID")
    title: str = Field(..., max_length=200, description="Action item title")
    description: Optional[str] = Field(None, description="Action item description")
    action_type: Optional[str] = Field(None, max_length=100, description="Type of action")
    target_date: Optional[datetime] = Field(None, description="Target completion date")
    status: str = Field("pending", max_length=20, description="Action item status")

    @validator("status")
    def validate_status(cls, v):
        allowed = {"pending", "in_progress", "completed"}
        if v not in allowed:
            raise ValueError(f"Status must be one of {allowed}")
        return v


class ActionItemUpdate(BaseSchema):
    action_plan_id: Optional[uuid.UUID] = Field(None)
    field_season_id: Optional[uuid.UUID] = Field(None)
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None)
    action_type: Optional[str] = Field(None, max_length=100)
    target_date: Optional[datetime] = Field(None)
    status: Optional[str] = Field(None, max_length=20)

    @validator("status", pre=True, )
    def validate_status_optional(cls, v):
        if v is not None:
            allowed = {"pending", "in_progress", "completed"}
            if v not in allowed:
                raise ValueError(f"Status must be one of {allowed}")
        return v


class ActionItemSchema(BaseSchema):
    id: uuid.UUID
    action_plan_id: uuid.UUID
    field_season_id: Optional[uuid.UUID] = None
    title: str
    description: Optional[str] = None
    action_type: Optional[str] = None
    target_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: str

    class Config:
        from_attributes = True
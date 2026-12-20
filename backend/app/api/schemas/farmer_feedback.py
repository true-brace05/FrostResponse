"""Pydantic schemas for FarmerFeedback domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class FarmerFeedbackCreate(BaseSchema):
    action_plan_id: uuid.UUID = Field(..., description="Associated action plan ID")
    action_item_id: Optional[uuid.UUID] = Field(
        None, description="Associated action item ID (optional)"
    )
    farmer_id: uuid.UUID = Field(..., description="Farmer ID")
    implementation_status: str = Field(
        ...,
        description="Implementation status",
    )

    @validator("implementation_status")
    def validate_implementation_status(cls, v):
        allowed = {"implemented", "partial", "not_implemented"}
        if v not in allowed:
            raise ValueError(
                f"Implementation status must be one of {allowed}"
            )
        return v


class FarmerFeedbackUpdate(BaseSchema):
    action_plan_id: Optional[uuid.UUID] = Field(None)
    action_item_id: Optional[uuid.UUID] = Field(None)
    farmer_id: Optional[uuid.UUID] = Field(None)
    implementation_status: Optional[str] = Field(None, max_length=50)

    @validator("implementation_status", pre=True, )
    def validate_implementation_status_optional(cls, v):
        if v is not None:
            allowed = {"implemented", "partial", "not_implemented"}
            if v not in allowed:
                raise ValueError(
                    f"Implementation status must be one of {allowed}"
                )
        return v


class FarmerFeedbackSchema(BaseSchema):
    id: uuid.UUID
    action_plan_id: uuid.UUID
    action_item_id: Optional[uuid.UUID] = None
    farmer_id: uuid.UUID
    implementation_status: str
    observed_at: Optional[datetime] = None
    notes: Optional[str] = None
    photo_storage_key: Optional[str] = Field(None, max_length=500)
    submitted_at: datetime

    class Config:
        from_attributes = True
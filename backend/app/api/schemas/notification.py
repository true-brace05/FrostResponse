"""Pydantic schemas for Notification domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class NotificationCreate(BaseSchema):
    farmer_id: uuid.UUID = Field(..., description="Farmer ID")
    field_id: Optional[uuid.UUID] = Field(
        None, description="Associated field ID (optional)"
    )
    action_plan_id: Optional[uuid.UUID] = Field(
        None, description="Associated action plan ID (optional)"
    )
    channel: str = Field(
        ...,
        max_length=30,
        description="Delivery channel: sms, email, push, web",
    )
    message: str = Field(..., description="Notification message")
    scheduled_at: Optional[datetime] = Field(None, description="When to send")
    delivery_status: str = Field(
        "pending", max_length=30, description="Delivery status"
    )

    @validator("channel")
    def validate_channel(cls, v):
        allowed = {"sms", "email", "push", "web"}
        if v not in allowed:
            raise ValueError(f"Channel must be one of {allowed}")
        return v

    @validator("delivery_status")
    def validate_delivery_status(cls, v):
        allowed = {"pending", "sent", "failed", "bounced"}
        if v not in allowed:
            raise ValueError(f"Delivery status must be one of {allowed}")
        return v


class NotificationUpdate(BaseSchema):
    farmer_id: Optional[uuid.UUID] = Field(None)
    field_id: Optional[uuid.UUID] = Field(None)
    action_plan_id: Optional[uuid.UUID] = Field(None)
    channel: Optional[str] = Field(None, max_length=30)
    message: Optional[str] = Field(None)
    scheduled_at: Optional[datetime] = Field(None)
    delivery_status: Optional[str] = Field(None, max_length=30)

    @validator("channel", pre=True, )
    def validate_channel_optional(cls, v):
        if v is not None:
            allowed = {"sms", "email", "push", "web"}
            if v not in allowed:
                raise ValueError(f"Channel must be one of {allowed}")
        return v

    @validator("delivery_status", pre=True, )
    def validate_delivery_status_optional(cls, v):
        if v is not None:
            allowed = {"pending", "sent", "failed", "bounced"}
            if v not in allowed:
                raise ValueError(f"Delivery status must be one of {allowed}")
        return v


class NotificationSchema(BaseSchema):
    id: uuid.UUID
    farmer_id: uuid.UUID
    field_id: Optional[uuid.UUID] = None
    action_plan_id: Optional[uuid.UUID] = None
    channel: str
    message: str
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    delivery_status: str
    provider_message_id: Optional[str] = Field(None, max_length=200)
    retry_count: int = Field(0, ge=0)

    class Config:
        from_attributes = True
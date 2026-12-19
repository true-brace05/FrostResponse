from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class BaseSchema(BaseModel):
    """Base schema with common fields."""

    model_config = {"from_attributes": True}

    def dict(self, *args, **kwargs):
        return super().dict(*args, **kwargs)


class TimestampedSchema(BaseSchema):
    """Schema with created_at and updated_at fields."""

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class IdSchema(TimestampedSchema):
    """Schema with id field."""

    id: int = Field(default=None)
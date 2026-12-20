"""Base Pydantic schema with common fields - Pydantic v2 compatible."""

from pydantic import BaseModel
from typing import Optional, TypeVar, Generic
from datetime import datetime
import uuid

T = TypeVar("T")


class BaseSchema(BaseModel):
    """Base schema with common fields for all models."""

    model_config = {
        "from_attributes": True,
    }
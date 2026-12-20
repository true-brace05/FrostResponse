"""Pydantic schemas for KnowledgeDocument domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class KnowledgeDocumentCreate(BaseSchema):
    title: str = Field(..., max_length=200, description="Document title")
    description: Optional[str] = Field(None, description="Document description")
    source: Optional[str] = Field(None, max_length=200, description="Source of document")
    storage_key: Optional[str] = Field(None, max_length=500, description="S3/ storage key")

    @validator("title")
    def validate_title_not_empty(cls, v):
        if v.strip() == "":
            raise ValueError("Title cannot be empty")
        return v


class KnowledgeDocumentUpdate(BaseSchema):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None)
    source: Optional[str] = Field(None, max_length=200)
    storage_key: Optional[str] = Field(None, max_length=500)


class KnowledgeDocumentSchema(BaseSchema):
    id: uuid.UUID
    title: str
    description: Optional[str] = None
    source: Optional[str] = None
    storage_key: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
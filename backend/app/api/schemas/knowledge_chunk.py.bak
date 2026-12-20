"""Pydantic schemas for KnowledgeChunk domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class KnowledgeChunkCreate(BaseSchema):
    document_id: uuid.UUID = Field(..., description="Knowledge document ID")
    content_summary: str = Field(..., description="Content summary/extract")
    content_hash: str = Field(..., max_length=64, description="SHA-256 hash of content")
    token_count: int = Field(..., ge=1, description="Number of tokens")
    chunk_index: int = Field(..., ge=0, description="Chunk index within document")

    @validator("content_hash")
    def validate_content_hash_length(cls, v):
        if len(v) != 64:
            raise ValueError("Content hash must be 64 characters (SHA-256)")
        return v


class KnowledgeChunkUpdate(BaseSchema):
    document_id: Optional[uuid.UUID] = Field(None)
    content_summary: Optional[str] = Field(None)
    content_hash: Optional[str] = Field(None, max_length=64)
    token_count: Optional[int] = Field(None, ge=1)
    chunk_index: Optional[int] = Field(None, ge=0)


class KnowledgeChunkSchema(BaseSchema):
    id: uuid.UUID
    document_id: uuid.UUID
    content_summary: str
    content_hash: str
    token_count: int
    chunk_index: int
    created_at: datetime

    class Config:
        from_attributes = True
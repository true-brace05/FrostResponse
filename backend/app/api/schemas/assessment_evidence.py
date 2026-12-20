"""Pydantic schemas for AssessmentEvidence domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class AssessmentEvidenceCreate(BaseSchema):
    field_season_id: uuid.UUID = Field(..., description="Field season ID")
    risk_rule_id: Optional[uuid.UUID] = Field(None, description="Associated risk rule ID")
    evidence_type: str = Field(..., max_length=50, description="Type of evidence")
    source: Optional[str] = Field(None, max_length=200, description="Evidence source")
    recorded_at: datetime = Field(..., description="When evidence was recorded")
    data_summary: Optional[str] = Field(None, description="Summary of evidence data")
    storage_key: Optional[str] = Field(None, max_length=500, description="Storage key for assets")


class AssessmentEvidenceUpdate(BaseSchema):
    field_season_id: Optional[uuid.UUID] = Field(None)
    risk_rule_id: Optional[uuid.UUID] = Field(None)
    evidence_type: Optional[str] = Field(None, max_length=50)
    source: Optional[str] = Field(None, max_length=200)
    recorded_at: Optional[datetime] = Field(None)
    data_summary: Optional[str] = Field(None)
    storage_key: Optional[str] = Field(None, max_length=500)


class AssessmentEvidenceSchema(BaseSchema):
    id: uuid.UUID
    field_season_id: uuid.UUID
    risk_rule_id: Optional[uuid.UUID] = None
    evidence_type: str
    source: Optional[str] = None
    recorded_at: datetime
    data_summary: Optional[str] = None
    storage_key: Optional[str] = None

    class Config:
        from_attributes = True
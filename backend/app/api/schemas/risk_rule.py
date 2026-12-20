"""Pydantic schemas for RiskRule domain model - Pydantic v2 compatible."""

from pydantic import Field, validator
from typing import Optional
from datetime import datetime
import uuid

from .base import BaseSchema


class RiskRuleCreate(BaseSchema):
    name: str = Field(..., max_length=200, description="Risk rule name")
    description: Optional[str] = Field(None, description="Risk rule description")
    condition_type: str = Field(..., max_length=50, description="Type of condition")
    condition_value: float = Field(..., description="Threshold value for condition")
    risk_level: str = Field(..., max_length=20, description="Risk level")
    is_active: bool = Field(True, description="Whether rule is active")
    version: str = Field(..., max_length=20, description="Rule version")

    @validator("risk_level")
    def validate_risk_level(cls, v):
        allowed = {"low", "medium", "high", "critical"}
        if v not in allowed:
            raise ValueError(f"Risk level must be one of {allowed}")
        return v


class RiskRuleUpdate(BaseSchema):
    name: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None)
    condition_type: Optional[str] = Field(None, max_length=50)
    condition_value: Optional[float] = Field(None)
    risk_level: Optional[str] = Field(None, max_length=20)
    is_active: Optional[bool] = Field(None)
    version: Optional[str] = Field(None, max_length=20)

    @validator("risk_level", pre=True, )
    def validate_risk_level_optional(cls, v):
        if v is not None:
            allowed = {"low", "medium", "high", "critical"}
            if v not in allowed:
                raise ValueError(f"Risk level must be one of {allowed}")
        return v


class RiskRuleSchema(BaseSchema):
    id: uuid.UUID
    name: str
    description: Optional[str] = None
    condition_type: str
    condition_value: float
    risk_level: str
    is_active: bool
    version: str
    created_at: datetime

    class Config:
        from_attributes = True